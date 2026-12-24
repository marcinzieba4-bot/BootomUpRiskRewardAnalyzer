#!/usr/bin/env python3
"""Extend retro/facts/UPS.json with 2014-2017 (filings accepted 2013-12-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_ups.py and gen_ups_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1090727 <dir>
    python3 retro/tools/edgar.py fetch 1090727 <dir> --from 2013-12-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/ups/gen_ups_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/UPS.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ups_1417.json

--facts-in is the 2008-2013 sheet gen_ups_1013.py writes (default: retro/facts/UPS.json, which must then hold 2008-2013 only).
What the batch reads and decides is in retro/README.md, "UPS 2014-2017".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 1090727
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("UPS")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "UPS.json"), encoding="utf-8"))
assert all(s["published"] <= "2013-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2013 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        TEXT[p] = open(p, encoding="utf-8", errors="replace").read().splitlines()
    return TEXT[p]


def joined(p):
    return norm(" ".join(lines(p)))


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert norm(s) in joined(p), (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").rstrip("%").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\$?\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]%?$")
FN = r"( \(\d\)(, \(\d\))*)?"          # a footnote marker after a label: ' (1)', ' (1), (2)'


def row(p, label, anchor=None, after=None, n=None, until=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`) and before the next line matching `until`, whose other cells are numbers; returns (numbers,
    the row's text). A change column the converter splits ('(13.7 | )%') is joined for parsing only; 'N/A' and 'NA' cells are
    dropped. The row's own text goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    end = next((k for k in range(i + 1, len(ls)) if until and re.search(until, ls[k])), len(ls))
    for k in range(i, end):
        cells = [c.strip() for c in ls[k].replace(" | )%", ")%").split("|")]
        cells = cells[:1] + [c for c in cells[1:] if c not in ("N/A", "NA")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}
NEXT_ID = [max(int(k[2:]) for k in old["sources"]) + 1]
assert NEXT_ID[0] == 48, NEXT_ID


def src(acc, title, supports):
    sid = f"UP{NEXT_ID[0]}"
    NEXT_ID[0] += 1
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)

# ── the four 10-Ks of the range (history vintages; Item 6 five years, newest first) and the release accessions ───────────────────────
K = {2013: "0001090727-14-000009", 2014: "0001090727-15-000008", 2015: "0001090727-16-000053", 2016: "0001090727-17-000011"}
DK = {y: path(a, "10-K__*.rows.txt") for y, a in K.items()}
REL = {"Q4 2013": ("0001090727-14-000007", "January 30, 2014"), "Q1 2014": ("0001090727-14-000014", "April 24, 2014"),
       "Q2 2014": ("0001090727-14-000026", "July 29, 2014"), "Q3 2014": ("0001090727-14-000033", "October 24, 2014"),
       "Q4 2014": ("0001090727-15-000005", "February 3, 2015"), "Q1 2015": ("0001090727-15-000015", "April 28, 2015"),
       "Q2 2015": ("0001090727-15-000031", "July 28, 2015"), "Q3 2015": ("0001090727-15-000039", "October 27, 2015"),
       "Q4 2015": ("0001090727-16-000048", "February 2, 2016"), "Q1 2016": ("0001090727-16-000058", "April 28, 2016"),
       "Q2 2016": ("0001090727-16-000070", "July 29, 2016"), "Q3 2016": ("0001090727-16-000082", "October 27, 2016"),
       "Q4 2016": ("0001090727-17-000005", "January 31, 2017"), "Q1 2017": ("0001090727-17-000016", "April 27, 2017"),
       "Q2 2017": ("0001090727-17-000026", "July 27, 2017"), "Q3 2017": ("0001090727-17-000032", "October 26, 2017")}
DR = {q: path(a, "EX-99.1__*.rows.txt") for q, (a, _) in REL.items()}
PRE14, PRE15 = "0001090727-14-000002", "0001090727-15-000003"          # the pre-announcement 8-Ks (no tables: a point for the year)
CONF14, CONF17 = "0001090727-14-000040", "0001090727-17-000013"        # the investor conference 8-Ks (Item 7.01)

I6 = r"^Item 6\. \| Selected Financial Data$"
I6_END = r"^Item 7\. \|"


def item6(y):
    """The five-year Item 6 rows of a 10-K (labels capitalised differently from the FY2015 10-K on: matched case-insensitively)."""
    p = DK[y]
    ls = lines(p)
    k6 = [k for k, l in enumerate(ls) if re.search(I6, l)]
    assert len(k6) == 1, (y, k6)           # the table of contents line carries a page number, so only the heading matches
    out = {"rows": []}
    tmp = ls[k6[0]:]
    endk = next(k for k in range(1, len(tmp)) if re.search(I6_END, tmp[k]))
    for key, lab, after in (("rev", r"Total revenue", None), ("oi", r"Total operating profit", None),
                            ("intl", r"International Package", r"(?i)^Operating profit"), ("pti", r"Income before income taxes", None),
                            ("tax", r"Income tax expense", None), ("eps", r"Diluted earnings per share", None),
                            ("sh", r"Diluted", r"(?i)^Weighted average shares outstanding"),
                            ("seg_us", r"U\.S\. Domestic Package", None), ("seg_intl", r"International Package", None),
                            ("seg_scf", r"Supply Chain & Freight", None)):
        vals, t = None, None
        j = next(k for k in range(len(tmp)) if re.search(after, tmp[k])) if after else 0
        for k in range(j, endk):
            cells = [c.strip() for c in tmp[k].split("|")]
            if re.fullmatch(lab, cells[0], re.I) and len(cells) == 6 and all(NUMCELL.match(c) for c in cells[1:]):
                vals, t = [num(c) for c in cells[1:]], tmp[k]
                break
        assert vals, (y, key)
        CHECK.setdefault(p, []).append(t)
        out[key] = vals
        out["rows"].append(t)
    out["tax"] = [abs(x) for x in out["tax"]]
    return out


IT = {y: item6(y) for y in K}
col = lambda y, yr: y - yr

SK = {}
SQ = {}


def prt_src(q):
    acc, rel = REL[q]
    return src(acc, f"UPS {q} results (8-K exhibit 99.1, the press release of {rel})",
               f"{q}: revenue, U.S. Domestic Package average daily volume, International Package operating profit, operating profit, "
               "income before income taxes, diluted EPS and diluted shares (the 'As adjusted income data' rows where the quarter's table "
               "prints them)")


# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), the quarter's own table, each figure against the year-ago quarter
# as the release shows it; the 'As adjusted income data' rows where the quarter's table prints them (the ACN rule), else as reported ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January or early February)",
        4: "Q1 print (late April)"}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def prt(q):
    """One print: the first 'Selected Financial Data - <n> Quarter' table and the first 'Average Daily Package Volume' table after it.
    From the Q4 2016 release a reconciliation of non-GAAP measures precedes the tables; the quarter's table is still read."""
    acc, rel = REL[q]
    sid = prt_src(q)
    SQ[q] = sid
    p = DR[q]
    day, when = pub(acc)
    qq, fy = int(q[1]), int(q[3:])
    qa = rf"^Selected Financial( Data)? [—–-] {QN[qq]} Quarter$"
    nxt = r"^Selected (Financial|Operating) Data"
    ls = lines(p)
    i0 = next(k for k, l in enumerate(ls) if re.search(qa, l))
    i1 = next(k for k in range(i0 + 1, len(ls)) if re.search(nxt, ls[k]))
    a0 = re.escape(ls[i0]) + "$"

    def r(label, after=None):
        return row(p, label, a0, after, until=nxt)

    rv, t_rv = r(r"Total revenue")
    intl, t_i = r(r"International Package", r"^Operating profit")
    oi, t_oi = r(r"Total operating profit( \(loss\))?")
    pti, t_pt = r(r"Income( \(loss\))? before income taxes")
    eps, t_e = r(r"Diluted earnings( \(loss\))? per share")
    sh, t_s = r(r"Diluted", r"^Weighted-average shares outstanding")
    adv, t_a = row(p, r"Total U\.S\. Domestic Package", a0, r"^Average Daily Package Volume")
    assert i0 < ls.index(t_a), q
    rows = {"revenue": t_rv, "intl": t_i, "operating_profit": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "adv": t_a}
    adj = {}
    has_adj = any(re.search(r"^As adjusted income data", ls[k]) for k in range(i0, i1))
    if has_adj:
        aa = r"^As adjusted income data"
        intl_a, t_ia = r(r"International Package" + FN, aa)
        oi_a, t_oa = r(r"Total operating profit" + FN, aa)
        pti_a, t_pa = r(r"Income before income taxes" + FN, aa)
        eps_a, t_ea = r(r"Diluted earnings per share" + FN, aa)
        rows.update(intl_adjusted=t_ia, operating_profit_adjusted=t_oa, pretax_adjusted=t_pa, eps_adjusted=t_ea)
        fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
        f2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
        if intl_a[:2] != intl[:2]:
            adj["intl"] = f" as adjusted (reported {fm(intl[0])} vs {fm(intl[1])})"
        adj["margin"] = f" as adjusted (reported {fm(oi[0])} and {fm(pti[0])}; a year earlier {fm(oi[1])} and {fm(pti[1])})"
        adj["eps"] = f" as adjusted (reported {f2(eps[0])} vs {f2(eps[1])})"
        intl, oi, pti, eps = intl_a, oi_a, pti_a, eps_a
    else:
        adj["margin"] = " (as reported: the quarter's table prints no 'As adjusted' rows)"
    d = {"quarter": q, "fy": fy, "q": qq, "published": day, "source": sid, "release": rel, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "adv_k": adv[0], "adv_prior_k": adv[1], "intl_m": intl[0], "intl_prior_m": intl[1],
                 "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1],
                 "dil_sh_m": sh[0]},
         "rows": rows, "_adj": adj}
    return d, p


def finish(d):
    r = d["raw"]
    mg = lambda x, rv: round(x / rv * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    adj = d.pop("_adj")
    fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct1(r["rev_prior_m"], r["rev_m"]),
              "adv_pct": pct1(r["adv_prior_k"], r["adv_k"]), "intl_pct": g1(r["intl_prior_m"], r["intl_m"]),
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"revenue ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "adv_note": f"U.S. Domestic Package average daily volume {r['adv_k']:,.0f}K vs {r['adv_prior_k']:,.0f}K",
              "intl_note": f"International Package operating profit {fm(r['intl_m'])} vs {fm(r['intl_prior_m'])}" + adj.get("intl", ""),
              "margin_note": (f"operating profit {fm(r['oi_m'])}, income before income taxes {fm(r['pti_m'])}" + adj.get("margin", "")),
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])}" + adj.get("eps", ""),
              "next_print": NEXT[d["q"]], "source_title": SOURCES[d["source"]]["title"]})
    PR.append(d)


def ytd_adjusted(p):
    """A Q4 release's year: total revenue, diluted shares and the 'As adjusted income data' rows of its 'Year to Date' table."""
    ya = r"^Selected Financial Data [—–-] Year to Date$"
    ls = lines(p)
    i0 = next(k for k, l in enumerate(ls) if re.search(ya, l))
    a = re.escape(ls[i0]) + "$"
    nxt = r"^Selected (Financial|Operating) Data"
    rv, _ = row(p, r"Total revenue", a, until=nxt)
    sh, _ = row(p, r"Diluted", a, r"(?i)^Weighted[- ]average shares outstanding", until=nxt)
    aop, _ = row(p, r"Total operating profit" + FN, a, r"^As adjusted income data", until=nxt)
    apt, _ = row(p, r"Income before income taxes" + FN, a, r"^As adjusted income data", until=nxt)
    ani, _ = row(p, r"Net income" + FN, a, r"^As adjusted income data", until=nxt)
    aeps, _ = row(p, r"Diluted earnings per share" + FN, a, r"^As adjusted income data", until=nxt)
    geps, _ = row(p, r"Diluted earnings( \(loss\))? per share", a, until=nxt)
    return {"rev": rv, "sh": sh, "aop": aop, "apt": apt, "ani": ani, "aeps": aeps, "geps": geps}


def fy_actual(d, p, fy, note):
    """A Q4 release's full year, which extends the history from the release until the 10-K vintage (the NEM 2022-2026 encoding)."""
    y = ytd_adjusted(p)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    rv, sh, aop, apt, ani, aeps = (y[k] for k in ("rev", "sh", "aop", "apt", "ani", "aeps"))
    lab = f"FY{fy % 100:02d}"
    d["fy_actual"] = {"fy": fy, "fy_label": lab, "eps": aeps[0], "revenue_usd_b": round(rv[0] / 1000, 3),
                      "diluted_shares_m": float(sh[0]), "sales_growth": pct1(rv[1], rv[0]),
                      "margin": m(aop[0], rv[0]),
                      "margin_note": (f"{lab} operating profit ${aop[0]:,.0f}M excluding the listed items / revenue ${rv[0]:,.0f}M "
                                      f"({d['source']}, the Q4 {fy} release)"),
                      "pretax_margin": m(apt[0], rv[0]),
                      "pretax_note": (f"{lab} income before income taxes ${apt[0]:,.0f}M excluding the listed items / revenue "
                                      f"${rv[0]:,.0f}M ({d['source']})"),
                      "tax_rate": round(1 - ani[0] / apt[0], 4),
                      "tax_note": (f"{lab} 1 - net income ${ani[0]:,.0f}M / income before income taxes ${apt[0]:,.0f}M, both "
                                   f"excluding the listed items ({d['source']})"),
                      "note": note}
    return y


# ── history: EPS each year from the latest filing that reports it, at the company's diluted EPS excluding the items it lists where a
# filing prints it (the ACN rule) ──
V12 = old["history_vintages"][-1]                     # the FY2012 vintage (2008-2013 sheet)
assert V12["published"] == "2013-02-28" and V12["eps_normalized"]["2012"] == 4.53
EPS = {int(k): v for k, v in V12["eps_normalized"].items()}
EPS_SRC = {int(k): v for k, v in V12["eps_sources"].items()}
REV = {int(k): round(v * 1000) for k, v in V12["revenue_usd_b"].items()}
REV_SRC = {int(k): v for k, v in V12["revenue_sources"].items()}
SH = {int(k): v for k, v in V12["diluted_shares_m"].items()}
SH_SRC = {int(k): v for k, v in V12["shares_sources"].items()}
REV0 = dict(REV)
assert [EPS[y] for y in range(2004, 2013)] == [2.93, 3.47, 3.86, 4.23, 3.58, 2.13, 3.48, 4.35, 4.53]
SRC_RCA = EPS_SRC[2007]
assert SRC_RCA == "UP36" and all(EPS_SRC[y] == SRC_RCA for y in (2007, 2008, 2009, 2010))
assert (EPS_SRC[2011], EPS_SRC[2012]) == ("UP35", "UP41")

CF = r"^STATEMENTS OF CONSOLIDATED CASH FLOWS$"
LEAD = {2013: "Today, UPS is the world’s largest package delivery company, a leader in the U.S. less-than-truckload industry and the premier "
              "provider of global supply chain management solutions.",
        2015: "Today, we are the world’s largest package delivery company, a leader in the U.S. less-than-truckload industry and the premier "
              "provider of global supply chain management solutions."}
LEAD[2014], LEAD[2016] = LEAD[2013], LEAD[2015]
# ECOMMERCE (live from 2015-01-01) names e-commerce displacing physical retail, malls, grocery and distribution; each 10-K names
# e-commerce as a source of UPS's own package volume (its overview's heading on retail e-commerce growth), quoted as text only
ECOM = {2013: "Throughout much of the world, e-commerce growth continues to outpace traditional lines of business. Our integrated network "
              "puts UPS in an ideal position to capitalize on this shift towards residential deliveries.",
        2014: "Throughout much of the world, e-commerce growth continues to outpace traditional lines of business. Our integrated network "
              "puts UPS in an ideal position to capitalize on the shift towards residential deliveries.",
        2015: "Throughout much of the world, e-commerce growth continues to outpace traditional lines of business. Our integrated network "
              "puts us in an ideal position to capitalize on the shift towards residential deliveries.",
        2016: "E-commerce continues to drive significant growth in package delivery volume. Our integrated network puts us in an ideal "
              "position to capitalize on the shift towards residential deliveries."}


def why(y):
    """The 10-K's own words: its overview sentence and the risk factor on cyclical changes to its business (CYCLICAL, the CB rule)."""
    p = DK[y]
    head = quote(p, "General economic conditions, both in the U.S. and internationally, may adversely affect our results of operations.")
    cyc = quote(p, "The factors that create cyclical changes to the economy and to our business are beyond our control, and it may be "
                   "difficult for us to adjust our business model to mitigate the impact of these factors.")
    q = [quote(p, LEAD[y]), head, cyc]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{y} 10-K's own words: its risk factors name cyclical changes to its business, so "
                                            "CYCLICAL, the CB rule)")


NORM_HEAD = ("diluted EPS, each year from the latest filing that reports it, at the company's diluted EPS excluding non-recurring items "
             "where a filing prints it (the ACN rule)")
assert V12["normalization"].startswith(NORM_HEAD)
CL = {   # the clause each year carries while it is in the ten years (the earlier years' wording as the 2010-2013 sheet gives it)
    "gaap": "{yrs} GAAP as first reported (no item listed; before the change in pension accounting, a seam, as published)",
    "rc": ("2007-2010 as adjusted inclusive of the change in pension accounting (the 8-K/A of 2012-02-02, which repeats the 8-K of "
           "2012-01-27's figures for the years): 2007 $4.23, 2008 $3.58, 2009 $2.13, 2010 $3.48, each without the pension mark-to-market "
           "loss recognized outside the 10% corridor and the items listed before (the CAT and F reading: the remeasurement is a one-off the "
           "company figure excludes)"),
    2011: "2011 $4.35 without the $827 million mark-to-market loss and the real estate gains and losses (GAAP $3.84), from the Q4 2011 release",
    2012: ("2012 $4.53 without the $4.831 billion mark-to-market loss and the $896 million multiemployer pension plan withdrawal charge "
           "(GAAP $0.83), from the Q4 2012 release"),
}
assert CL["rc"] in V12["normalization"] and CL[2011] in V12["normalization"] and CL[2012] in V12["normalization"]


def norm_text(y, extra):
    """The normalization of the FY`y` vintage: a clause for each kind of year among the ten fiscal years to `y`."""
    yrs = [k for k in range(y - 9, y + 1)]
    gaap = [k for k in yrs if k <= 2006]
    parts = []
    if gaap:
        parts.append(CL["gaap"].format(yrs=f"{gaap[0]}-{gaap[-1]}" if len(gaap) > 1 else str(gaap[0])))
    parts += [CL["rc"], CL[2011], CL[2012]] + [extra[k] for k in sorted(extra) if k <= y]
    return NORM_HEAD + ": " + "; ".join(parts)


def vintage(y, sources, eps, eps_src, adj, adj_src, div_q, div_quote, extra):
    """A 10-K vintage: the ten fiscal years to the latest one. `adj` gives the latest year's operating profit, income before income
    taxes and net income excluding the listed items, from `adj_src`."""
    it = IT[y]
    lab = f"FY{y % 100:02d}"
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    rv = it["rev"][0]
    aop, apt, ani = adj
    gop, gpt = it["oi"][0], it["pti"][0]
    keep = lambda d: {str(k): v for k, v in sorted(d.items()) if y - 10 < k <= y}
    cfo, _ = row(DK[y], r"Net cash from operating activities", CF, n=3)
    cx, _ = row(DK[y], r"Capital expenditures", CF, n=3)
    rp, _ = row(DK[y], r"Purchases of common stock", CF, n=3)
    segs = [(n, it[k][0], it[k][1]) for n, k in (("U.S. Domestic Package", "seg_us"), ("International Package", "seg_intl"),
                                                   ("Supply Chain & Freight", "seg_scf"))]
    prim = sources[0]
    pool = {x for k, x in [*eps_src.items(), *REV_SRC.items(), *SH_SRC.items()] if y - 10 < k <= y} | set(sources[1:])
    v = {
        "published": SOURCES[SK[y]]["published"],
        "sources": list(dict.fromkeys([prim] + sorted(pool - {prim}, key=lambda x: -int(x[2:])))),
        "company": "United Parcel Service, Inc.", "exchange": "NYSE", "symbol": "UPS",
        "business_line": V12["business_line"],
        "fy_label": lab, "fiscal_year_ends": {str(k): f"{k}-12-31" for k in eps if y - 10 < k <= y},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src), "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": {k: round(x / 1000, 3) for k, x in keep(REV).items()}, "revenue_sources": keep(REV_SRC),
        "diluted_shares_m": {k: float(x) for k, x in keep(SH).items()}, "shares_sources": keep(SH_SRC),
        "shares_note": V12["shares_note"],
        "normalization": norm_text(y, extra),
        "pe_window_start": V12["pe_window_start"],
        "prev_fy_op_margin": m(aop, rv),
        "prev_fy_op_margin_note": (f"{lab} operating profit ${aop:,.0f}M excluding the listed items / revenue ${rv:,.0f}M ({adj_src}; GAAP "
                                   f"${gop:,.0f}M, {m(gop, rv):.2f}%)"),
        "check_pretax_margin": m(apt, rv),
        "check_pretax_note": (f"{lab} income before income taxes ${apt:,.0f}M excluding the listed items / revenue ${rv:,.0f}M ({adj_src}; "
                              f"GAAP ${gpt:,.0f}M)"),
        "tax_rate": round(1 - ani / apt, 4),
        "tax_note": f"{lab} 1 - net income ${ani:,.0f}M / income before income taxes ${apt:,.0f}M, both excluding the listed items ({adj_src})",
        "prev_fy_sales_growth": pct1(it["rev"][1], rv),
        "dividend_annual": round(div_q * 4, 2),
        "dividend_note": f"${div_q:.2f} a quarter, ${div_q * 4:.2f} a year: '{div_quote}' (FY{y} 10-K)",
        "fcf_label": lab, "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": f"net cash from operating activities ${cfo[0]:,.0f}M less capital expenditures ${-cx[0]:,.0f}M (FY{y} 10-K)",
        "cash_return_text": f"purchases of common stock ${-rp[0]:,.0f}M in {y} (FY{y} 10-K's statement of cash flows)",
        "groups": [[n, round(c / 1000, 3), pct1(pv, c)] for n, c, pv in segs],
        "groups_basis": f"{lab} segment revenue (FY{y} 10-K, Item 6)",
        "margin_signal_name": V12["margin_signal_name"], "kind": "CYCLICAL", "kind_text": V12["kind_text"], "why": why(y),
        # (UPS 2014-2017) the 10-K's own e-commerce words, quoted in the 'why' from ECOMMERCE's live date (text only)
        "ecommerce_quote": quote(DK[y], ECOM[y]),
    }
    assert len(v["eps_normalized"]) == 10 and set(v["eps_normalized"]) == set(v["revenue_usd_b"]) == set(v["diluted_shares_m"]), y
    return v


def take_item6(y, years):
    """Revenue and diluted shares of `years` from the FY`y` 10-K's Item 6 (the latest filing that reports them)."""
    for yr in years:
        REV[yr], REV_SRC[yr] = IT[y]["rev"][col(y, yr)], SK[y]
        SH[yr], SH_SRC[yr] = IT[y]["sh"][col(y, yr)], SK[y]


V = []
EXTRA = {}
GAAP = {2013: 4.61, 2014: 3.28, 2015: 5.35, 2016: 3.87}


def year(y, q4, why_items, eps_adj, src_quote):
    """A year's figure from its Q4 release (the company's adjusted diluted EPS), with the clause the normalization carries."""
    d, p = prt(q4)
    Y = fy_actual(d, p, y, f"the company's adjusted diluted EPS ${eps_adj:.2f} excluding {why_items} (GAAP ${GAAP[y]:.2f}), until the 10-K")
    assert Y["aeps"][0] == eps_adj and Y["geps"][0] == GAAP[y], (y, Y["aeps"], Y["geps"])
    x = quote(p, src_quote)
    finish(d)
    EPS[y], EPS_SRC[y] = eps_adj, SQ[q4]
    EXTRA[y] = f"{y} ${eps_adj:.2f} without {why_items} (GAAP ${GAAP[y]:.2f}), from the {q4} release ('{x}')"
    return Y


def tenk(y, div_q, div_quote, adj, adj_src, extra_sources):
    SK[y] = src(K[y], f"UPS FY{y} 10-K", f"history vintage FY{y} (Item 6: {y - 4}-{y} revenue, diluted shares, GAAP EPS); the 'why'; "
                "the e-commerce words")
    take_item6(y, range(y - 4, y + 1))
    assert IT[y]["eps"][0] == GAAP[y], (y, IT[y]["eps"][0])
    # the latest filing that reports 2009-2012's GAAP EPS restates none of the company's figures the history keeps
    for yr in range(y - 4, y + 1):
        assert EPS_SRC[yr] != SK[y]
    # only the latest year's clause names its quote; earlier years keep their figure and release
    ex = {k: (v if k == y else v.split(" ('")[0]) for k, v in EXTRA.items()}
    V.append(vintage(y, [SK[y]] + extra_sources, EPS, EPS_SRC, adj, adj_src, div_q, quote(DK[y], div_quote), ex))


# ── Q4 2013 (2014-01-31) and the FY2013 10-K ──
Y13 = year(2013, "Q4 2013", "the TNT Express termination penalty and transaction costs and the realized currency gain on liquidating a foreign "
           "subsidiary, a combined $36 million after-tax gain", 4.57,
           "(2) 2013 net income and earnings per share amounts exclude the after-tax impact of the International Package segment "
           "transactions described in (1), which total a combined $36 million after-tax gain.")
tenk(2013, 0.67, "On February 13, 2014, our Board declared a dividend of $0.67 per share, which is payable on March 11, 2014 to shareowners of "
     "record on February 24, 2014.", (Y13["aop"][0], Y13["apt"][0], Y13["ani"][0]), "the Q4 2013 release", [SQ["Q4 2013"]])
# ── 2014 prints, the FY2014 10-K ──
for q in ("Q1 2014", "Q2 2014", "Q3 2014"):
    d, p = prt(q)
    finish(d)
Y14 = year(2014, "Q4 2014", "the $1.062 billion mark-to-market loss and the $1.066 billion charge for transferring postretirement benefit "
           "obligations to multiemployer healthcare plans", 4.75,
           "(2) 2014 net income and earnings per share amounts exclude the after-tax impact of the adjustments described in (1), which "
           "combined to a decrease in net income by $1.357 billion.")
tenk(2014, 0.73, "On February 11, 2015, our Board declared a dividend of $0.73 per share, which is payable on March 10, 2015 to shareowners of "
     "record on February 23, 2015.", (Y14["aop"][0], Y14["apt"][0], Y14["ani"][0]), "the Q4 2014 release", [SQ["Q4 2014"]])
# ── 2015 prints, the FY2015 10-K ──
for q in ("Q1 2015", "Q2 2015", "Q3 2015"):
    d, p = prt(q)
    finish(d)
Y15 = year(2015, "Q4 2015", "the $118 million mark-to-market loss", 5.43,
           "(2) 2015 net income and earnings per share amounts exclude the after-tax impact of the adjustments described in (1), which "
           "decreased net income by $79 million.")
tenk(2015, 0.78, "On February 10, 2016, our Board declared a dividend of $0.78 per share, which is payable on March 9, 2016 to shareowners of "
     "record on February 22, 2016.", (Y15["aop"][0], Y15["apt"][0], Y15["ani"][0]), "the Q4 2015 release", [SQ["Q4 2015"]])
# ── 2016 prints, the FY2016 10-K ──
for q in ("Q1 2016", "Q2 2016", "Q3 2016"):
    d, p = prt(q)
    finish(d)
Y16 = year(2016, "Q4 2016", "the $2.651 billion mark-to-market loss", 5.75,
           "(2) 2016 net income and earnings per share amounts exclude the after-tax impact of the adjustments described in (1), which "
           "decreased net income by $1.673 billion.")
tenk(2016, 0.83, "On February 8, 2017, our Board declared a dividend of $0.83 per share, which is payable on March 8, 2017 to shareowners of "
     "record on February 21, 2017.", (Y16["aop"][0], Y16["apt"][0], Y16["ani"][0]), "the Q4 2016 release", [SQ["Q4 2016"]])
for q in ("Q1 2017", "Q2 2017", "Q3 2017"):
    d, p = prt(q)
    finish(d)

for v in V:
    for k, s in v["eps_sources"].items():
        sp = SOURCES.get(s, old["sources"].get(s))
        assert sp["published"] <= v["published"], (v["published"], k, s)
# a weekly date falls between each Q4 print and its 10-K, so each Q4 print carries its full year (fy_actual)
for q, y in (("Q4 2013", 2013), ("Q4 2014", 2014), ("Q4 2015", 2015), ("Q4 2016", 2016)):
    pq = next(x for x in PR if x["quarter"] == q)
    assert pq["published"] < SOURCES[SK[y]]["published"] and pq.get("fy_actual"), q
# the 10-Ks' revenue and diluted shares for the years before agree with the earlier vintages' (no restatement in the range)
for y in K:
    for yr in range(y - 4, y):
        want = IT[yr]["rev"][0] if yr in IT else REV0[yr]
        assert IT[y]["rev"][col(y, yr)] == want, (y, yr)

# ── EPS guides: UPS's diluted EPS guidance for the fiscal year (the releases, two pre-announcement 8-Ks and the 2014 investor conference
# 8-K; the figures exclude the items the company lists, as its adjusted EPS does); current-FY EPS is the latest range's midpoint; a
# reaffirmation in words or a one-sided bound keeps the last range; a single figure for the year is a point (the LLY and OKE rule) ──
EG = []


def eguide(fy, sid, acc, doc, s, lo=None, hi=None, title=None, words=False, point=None):
    day, when = pub(acc)
    if sid is None:
        sid = src(acc, title, f"the FY{fy} EPS guide")
    cands = sorted(glob.glob(os.path.join(SP, "*", acc, "EX-99*.rows.txt")))
    hits = [c for c in cands if norm(s) in joined(c)]
    assert hits, (doc, s[:80])
    qt = quote(hits[0], s)
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "quote": qt}
    if words:
        g["words"] = True
    elif point is not None:
        assert f"${point:.2f}" in qt, (doc, point)
        g["eps_guide"] = [point, point]
        g["point"] = True
    else:
        assert f"{lo:.2f}" in qt and f"{hi:.2f}" in qt, (doc, lo, hi)
        g["eps_guide"] = [lo, hi]
    EG.append(g)
    return sid


SPRE14 = eguide(2013, None, PRE14, "8-K of 2014-01-17", "Full-year 2013 adjusted diluted earnings per share are expected to be $4.57, below the "
                "previously provided guidance of $4.65 to $4.85.", point=4.57,
                title="UPS 8-K: fourth quarter 2013 earnings guidance (Item 2.02; press release of January 17, 2014)")
eguide(2014, SPRE14, PRE14, "8-K of 2014-01-17", "UPS expects full-year 2014 diluted earnings per share to grow in line with its long term "
       "targets of 10-to-15%, compared to 2013 adjusted results.", words=True)
eguide(2014, SQ["Q4 2013"], REL["Q4 2013"][0], "Q4 2013 release", "The company expects full-year diluted earnings per share to be within a "
       "range of $5.05 to $5.30, an increase of 11%-to-16% over 2013 adjusted results.", 5.05, 5.30)
eguide(2014, SQ["Q1 2014"], REL["Q1 2014"][0], "Q1 2014 release", "However, due to the challenging start to 2014, we anticipate diluted "
       "earnings per share to be at the low end of our full-year guidance range of $5.05 to $5.30.", words=True)
eguide(2014, SQ["Q2 2014"], REL["Q2 2014"][0], "Q2 2014 release", "As a result, we have lowered our expectations for adjusted diluted "
       "earnings per share to be in a range of $4.90 to $5.00, a 7-to-9% increase over 2013 adjusted results.", 4.90, 5.00)
eguide(2014, SQ["Q3 2014"], REL["Q3 2014"][0], "Q3 2014 release", "As a result, we are reiterating our expectations for adjusted diluted "
       "earnings per share to be in a range of $4.90 to $5.00, a 7-to-9% increase over 2013 adjusted results.", 4.90, 5.00)
SCONF14 = eguide(2014, None, CONF14, "8-K of 2014-11-13", "At the conference, the company confirmed its outlook for 2014 for full-year "
                 "adjusted diluted earnings per share in a range of $4.90 to $5.00.", 4.90, 5.00,
                 title="UPS 8-K: investor conference, 2015 guidance and long-term financial goals (Item 7.01; press release of November "
                       "13, 2014)")
eguide(2015, SCONF14, CONF14, "8-K of 2014-11-13", "Earnings per share up 10% to 15%* to between $5.45 to $5.70", 5.45, 5.70)
SPRE15 = eguide(2014, None, PRE15, "8-K of 2015-01-23", "Full-year 2014 adjusted diluted earnings per share is expected to be $4.75, up 3.9% "
                "over 2013 adjusted diluted earnings per share of $4.57.", point=4.75,
                title="UPS 8-K: fourth quarter 2014 earnings guidance (Item 2.02; press release of January 23, 2015)")
eguide(2015, SPRE15, PRE15, "8-K of 2015-01-23", "The company now anticipates 2015 diluted earnings per share growth to be slightly less than "
       "its long-term target of 9%-to-13%.", words=True)
eguide(2015, SQ["Q4 2014"], REL["Q4 2014"][0], "Q4 2014 release", "We anticipate full-year 2015 diluted earnings per share of $5.05 to $5.30, "
       "a 6%-to-12% increase over our 2014 adjusted results.", 5.05, 5.30)
eguide(2015, SQ["Q1 2015"], REL["Q1 2015"][0], "Q1 2015 release", "We remain on plan to meet our guidance for full-year 2015 diluted earnings "
       "per share of $5.05 to $5.30, a 6%-to-12% increase over our 2014 adjusted results.", 5.05, 5.30)
eguide(2015, SQ["Q2 2015"], REL["Q2 2015"][0], "Q2 2015 release", "The company’s guidance for 2015 full-year diluted earnings per share is "
       "$5.05 to $5.30, a 6% to 12% increase over adjusted 2014 results.", 5.05, 5.30)
eguide(2015, SQ["Q3 2015"], REL["Q3 2015"][0], "Q3 2015 release", "The company’s guidance for 2015 full-year diluted earnings per share is "
       "$5.05 to $5.30, an increase of 6% to 12% over adjusted 2014 results.", 5.05, 5.30)
eguide(2016, SQ["Q4 2015"], REL["Q4 2015"][0], "Q4 2015 release", "Our guidance for 2016 full-year diluted earnings per share is $5.70 to "
       "$5.90 an increase of 5% to 9% over adjusted 2015 results.", 5.70, 5.90)
eguide(2016, SQ["Q1 2016"], REL["Q1 2016"][0], "Q1 2016 release", "We expect this momentum to continue, and therefore reaffirm our guidance "
       "for 2016 full-year diluted earnings per share of $5.70 to $5.90, an increase of 5% to 9% over adjusted 2015 results.", 5.70, 5.90)
eguide(2016, SQ["Q2 2016"], REL["Q2 2016"][0], "Q2 2016 release", "We reaffirm our guidance for 2016 full-year diluted earnings per share "
       "of $5.70 to $5.90.", 5.70, 5.90)
eguide(2016, SQ["Q3 2016"], REL["Q3 2016"][0], "Q3 2016 release", "The company’s adjusted earnings guidance for full-year 2016 remains at "
       "$5.70 to $5.90 per diluted share.", 5.70, 5.90)
eguide(2017, SQ["Q4 2016"], REL["Q4 2016"][0], "Q4 2016 release", "UPS expects 2017 adjusted diluted EPS to be $5.80 to $6.10, which "
       "includes $400 million of pre-tax currency headwinds.", 5.80, 6.10)
eguide(2017, SQ["Q1 2017"], REL["Q1 2017"][0], "Q1 2017 release", "UPS reaffirms 2017 adjusted diluted EPS guidance to be between $5.80 "
       "and $6.10, which includes more than $400 million, or $0.30 per share of pre-tax currency headwinds.", 5.80, 6.10)
eguide(2017, SQ["Q2 2017"], REL["Q2 2017"][0], "Q2 2017 release", "UPS reaffirms 2017 adjusted diluted EPS guidance to be between $5.80 "
       "and $6.10, which includes about $400 million, or $0.30 per share of pre-tax currency headwinds.", 5.80, 6.10)
eguide(2017, SQ["Q3 2017"], REL["Q3 2017"][0], "Q3 2017 release", "UPS moves 2017 adjusted diluted EPS guidance range to between $5.85 and "
       "$6.10, which includes about $400 million, or $0.30 per share of pre-tax currency headwinds.", 5.85, 6.10)
EG.sort(key=lambda g: (g["published"], g["fy"]))
# the 2017 investor conference (8-K of 2017-02-21) restates no 2017 range in numbers and targets 2018-2019 only: display only
SCONF17 = src(CONF17, "UPS 8-K: investor conference, 2018 and 2019 financial targets (Item 7.01; press release of February 21, 2017)",
              "display only: multi-year targets for 2018 and 2019, no fiscal-year guide for 2017 in numbers")

# ── revenue guides: a fiscal-year revenue growth range in numbers (only the 2014 investor conference gives one, for 2015) ──
RG = [{"fy": 2015, "published": pub(CONF14)[0], "source": SCONF14, "doc": "8-K of 2014-11-13",
       "quote": quote(path(CONF14, "EX-99.1__*.rows.txt"), "Revenue growth 5% to 6% higher than 2014"), "rev_growth_pct": [5.0, 6.0]}]
# display only: the multi-year goals (2015-2019, 2018-2019), the half-year and quarter remarks
Q_ONLY = [quote(path(CONF14, "EX-99.1__*.rows.txt"), "Revenue growth of 5% to 7% average annual rate"),
          quote(path(CONF17, "EX-99.1__*.rows.txt"), "Revenue growth 4% to 6% over the period")]

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides"):
    assert all(x["published"] <= "2013-12-31" for x in f[k]), k
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["guides"] = old["guides"] + RG
f["quarter_guides_display"] = old["quarter_guides_display"] + Q_ONLY
f["_doc"] = old["_doc"].replace("and gen_ups_1013.py (2010-2013)", "gen_ups_1013.py (2010-2013) and gen_ups_1417.py (2014-2017)")
assert "gen_ups_1417.py" in f["_doc"]
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in ("rule_t", "listings", "company_names", "events", "dividends", "price_basis"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "UPS.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ups_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(RG)} revenue guide, +{len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["adv_pct"], p["intl_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"],
          p["diluted_shares_m"], "fy_actual" if p.get("fy_actual") else "")
for v in V:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["dividend_annual"])
for g in EG:
    print(g["fy"], g["published"], g["doc"], g.get("eps_guide") or "words")
