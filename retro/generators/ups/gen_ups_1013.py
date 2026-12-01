#!/usr/bin/env python3
"""Extend retro/facts/UPS.json with 2010-2013 (filings accepted 2009-12-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_ups.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its
own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the
session scratchpad):

    python3 retro/tools/edgar.py index 1090727 <dir>
    python3 retro/tools/edgar.py fetch 1090727 <dir> --from 2009-12-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/ups/gen_ups_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/UPS.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ups_1013.json

--facts-in is the 2008-2009 sheet gen_ups.py writes (default: retro/facts/UPS.json, which must then hold 2008-2009 only).
What the batch reads and decides is in retro/README.md, "UPS 2010-2013".
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = 1090727
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("UPS")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "UPS.json"), encoding="utf-8"))
assert all(s["published"] <= "2009-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2009 sheet"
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


NUMCELL = re.compile(r"^\$?\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]$")
FN = r"( \(\d\)(, \(\d\))*)?"          # a footnote marker after a label: ' (1)', ' (1), (2)'


def row(p, label, anchor=None, after=None, n=None, until=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`) and before the next line matching `until`, whose other cells are numbers; returns (numbers,
    the row's text). A change column the converter splits ('(13.7 | )%') is joined for parsing only; 'N/A' cells are dropped. The
    row's own text goes to the checklist."""
    ls = lines(p)
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    end = next((k for k in range(i + 1, len(ls)) if until and re.search(until, ls[k])), len(ls))
    for k in range(i, end):
        cells = [c.strip() for c in ls[k].replace(" | )%", ")%").split("|")]
        cells = cells[:1] + [c for c in cells[1:] if c != "N/A"]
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
assert NEXT_ID[0] == 24, NEXT_ID


def src(acc, title, supports):
    sid = f"UP{NEXT_ID[0]}"
    NEXT_ID[0] += 1
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
cents = lambda x: float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

# ── the four 10-Ks of the range (history vintages; Item 6 five years, newest first) and the release accessions ───────────────────────
K = {2009: "0001193125-10-042908", 2010: "0001193125-11-049356", 2011: "0001193125-12-081067", 2012: "0001090727-13-000005"}
DK = {y: path(a, "10-K__*.rows.txt") for y, a in K.items()}
REL = {"Q4 2009": ("0000950123-10-007701", "February 2, 2010"), "Q1 2010": ("0000950123-10-038801", "April 27, 2010"),
       "Q2 2010": ("0000950123-10-067290", "July 22, 2010"), "Q3 2010": ("0000950123-10-094785", "October 21, 2010"),
       "Q4 2010": ("0000950123-11-007768", "February 1, 2011"), "Q1 2011": ("0000950123-11-039031", "April 26, 2011"),
       "Q2 2011": ("0000950123-11-068742", "July 26, 2011"), "Q3 2011": ("0001193125-11-279789", "October 25, 2011"),
       "Q4 2011": ("0001193125-12-031604", "January 31, 2012"), "Q1 2012": ("0001193125-12-185890", "April 26, 2012"),
       "Q2 2012": ("0001090727-12-000012", "July 24, 2012"), "Q3 2012": ("0001090727-12-000024", "October 23, 2012"),
       "Q4 2012": ("0001090727-13-000002", "January 31, 2013"), "Q1 2013": ("0001090727-13-000010", "April 25, 2013"),
       "Q2 2013": ("0001090727-13-000026", "July 23, 2013"), "Q3 2013": ("0001090727-13-000030", "October 25, 2013")}
DR = {q: path(a, "EX-99.1__*.rows.txt") for q, (a, _) in REL.items()}
RECAST, RECAST_A = "0001193125-12-026405", "0001193125-12-035866"     # the pension accounting change: 8-K and its 8-K/A
PRE10, PRE13 = "0000950123-10-034860", "0001090727-13-000024"          # the pre-announcement 8-Ks (no tables: guides only)

I6 = r"^Item 6\. \| Selected Financial Data$"
I6_END = r"^Item 7\. \|"


def item6(y):
    """The five-year Item 6 rows of a 10-K."""
    p = DK[y]
    ls = lines(p)
    k6 = [k for k, l in enumerate(ls) if re.search(I6, l)]
    assert len(k6) == 1, (y, k6)           # the table of contents line carries a page number, so only the heading matches
    out = {"rows": []}
    for key, lab, after in (("rev", r"Total revenue", None), ("oi", r"Total operating profit", None),
                            ("intl", r"International Package", r"^Operating profit"), ("pti", r"Income before income taxes", None),
                            ("tax", r"Income tax expense", None), ("eps", r"Diluted earnings per share", None),
                            ("sh", r"Diluted", r"^Weighted average shares outstanding"),
                            ("seg_us", r"U\.S\. Domestic Package", None), ("seg_intl", r"International Package", None),
                            ("seg_scf", r"Supply Chain & Freight", None)):
        # anchor on the second Item 6 heading: skip to it by counting
        i0 = k6[0]
        tmp = ls[i0:]
        vals, t = None, None
        j = 0
        if after:
            j = next(k for k in range(len(tmp)) if re.search(after, tmp[k]))
        endk = next(k for k in range(1, len(tmp)) if re.search(I6_END, tmp[k]))
        for k in range(j, endk):
            cells = [c.strip() for c in tmp[k].split("|")]
            if re.fullmatch(lab, cells[0]) and len(cells) == 6 and all(NUMCELL.match(c) for c in cells[1:]):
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


# ── sources ──
SK = {}
SK[2009] = src(K[2009], "UPS FY2009 10-K", "history vintage FY2009 (Item 6: 2005-2009 revenue, diluted shares, GAAP EPS); the 'why'")
SQ = {}
SQ["Q4 2009"] = None   # set by prt()


def prt_src(q):
    acc, rel = REL[q]
    return src(acc, f"UPS {q} results (8-K exhibit 99.1, the press release of {rel})",
               f"{q}: revenue, U.S. Domestic Package average daily volume, International Package operating profit, operating profit, "
               "income before income taxes, diluted EPS and diluted shares (the 'As adjusted income data' rows where the quarter's table "
               "prints them)")


# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), the quarter's own table, each figure against the year-ago quarter
# as the release shows it; operating profit, International Package operating profit, income before income taxes and diluted EPS from
# the release's 'As adjusted income data' rows where the quarter's table prints them (the ACN rule), else as reported ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January or early February)",
        4: "Q1 print (late April)"}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def prt(q):
    """One print. The quarter's financial table is the first 'Selected Financial ... Quarter' table (the Q3 2011 release titles it
    'Selected Financial — Third Quarter'; the Q4 2011 release prints three, the first 'inclusive of change in pension accounting', the
    company's own basis for its headline figures); the volume is the first 'Average Daily Package Volume' table after it."""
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
    rng = (re.escape(ls[i0]) + "$",)

    def r(label, after=None):
        vals, t = row(p, label, rng[0], after, until=nxt)
        return vals, t

    rv, t_rv = r(r"Total revenue")
    intl, t_i = r(r"International Package", r"^Operating profit")
    oi, t_oi = r(r"Total operating profit( \(loss\))?")
    pti, t_pt = r(r"Income( \(loss\))? before income taxes")
    eps, t_e = r(r"Diluted earnings( \(loss\))? per share")
    sh, t_s = r(r"Diluted", r"^Weighted-average shares outstanding")
    adv, t_a = row(p, r"Total U\.S\. Domestic Package", rng[0], r"^Average Daily Package Volume")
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


def ytd_adjusted(p, first=True):
    """A Q4 release's year: total revenue, diluted shares and the 'As adjusted income data' rows of its first 'Year to Date' table
    (the Q4 2011 release prints three: the first is 'inclusive of change in pension accounting')."""
    ls = lines(p)
    ya = r"^Selected Financial Data [—–-] Year to Date$"
    i0 = next(k for k, l in enumerate(ls) if re.search(ya, l))
    a = re.escape(ls[i0]) + "$"
    nxt = r"^Selected (Financial|Operating) Data"
    rv, _ = row(p, r"Total revenue", a, until=nxt)
    sh, _ = row(p, r"Diluted", a, r"(?i)^Weighted[- ]average shares outstanding", until=nxt)
    aop, _ = row(p, r"Total operating profit" + FN, a, r"^As adjusted income data", until=nxt)
    apt, _ = row(p, r"Income before income taxes" + FN, a, r"^As adjusted income data", until=nxt)
    ani, _ = row(p, r"Net income" + FN, a, r"^As adjusted income data", until=nxt)
    aeps, _ = row(p, r"Diluted earnings per share" + FN, a, r"^As adjusted income data", until=nxt)
    return {"rev": rv, "sh": sh, "aop": aop, "apt": apt, "ani": ani, "aeps": aeps}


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
V8 = old["history_vintages"][-1]                     # the FY2008 vintage (2008-2009 sheet)
assert V8["published"] == "2009-03-02" and V8["eps_normalized"]["2008"] == 3.5
EPS = {int(k): v for k, v in V8["eps_normalized"].items()}
EPS_SRC = {int(k): v for k, v in V8["eps_sources"].items()}
REV = {int(k): round(v * 1000) for k, v in V8["revenue_usd_b"].items()}
REV_SRC = {int(k): v for k, v in V8["revenue_sources"].items()}
SH = {int(k): v for k, v in V8["diluted_shares_m"].items()}
SH_SRC = {int(k): v for k, v in V8["shares_sources"].items()}
for y in range(1999, 2004):
    assert EPS_SRC[y] == "UP5"                        # the FY2003 10-K's 'As Adjusted Net Income Data' (1999-2003)

CF = r"^STATEMENTS OF CONSOLIDATED CASH FLOWS$"


def why(y, lead):
    """The 10-K's own words: its overview sentence and the risk factor on cyclical changes to its business (CYCLICAL, the CB rule)."""
    p = DK[y]
    head = quote(p, "General economic conditions, both in the U.S. and internationally, may adversely affect our results of operations.")
    cyc = quote(p, "The factors that create cyclical changes to the economy and to our business are beyond our control, and it may be "
                   "difficult for us to adjust our business model to mitigate the impact of these factors.")
    q = [quote(p, lead), head, cyc]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{y} 10-K's own words: its risk factors name cyclical changes to its business, so "
                                            "CYCLICAL, the CB rule)")


NORM_BASE = old["history_vintages"][-1]["normalization"]
assert NORM_BASE.startswith("diluted EPS, each year from the latest filing that reports it")


def vintage(y, published, sources, eps, eps_src, adj, adj_src, lead, div_q, div_quote, norm_tail, base=None, gaap=None):
    """A 10-K vintage (or the recast 8-K's, `base` the vintage it revises): the ten fiscal years to the latest one. `adj` gives the
    latest year's operating profit, income before income taxes and net income excluding the listed items, from `adj_src`."""
    it = IT[y]
    lab = f"FY{y % 100:02d}"
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    rv = it["rev"][0]
    aop, apt, ani = adj
    gop, gpt = gaap or (it["oi"][0], it["pti"][0])    # the GAAP figures on the vintage's own basis (the recast's for the 8-K)
    keep = lambda d: {str(k): v for k, v in sorted(d.items()) if y - 10 < k <= y}
    if base is None:
        cfo, _ = row(DK[y], r"Net cash from operating activities", CF, n=3)
        cx, _ = row(DK[y], r"Capital expenditures", CF, n=3)
        rp, _ = row(DK[y], r"Purchases of common stock", CF, n=3)
        segs = [(n, it[k][0], it[k][1]) for n, k in (("U.S. Domestic Package", "seg_us"), ("International Package", "seg_intl"),
                                                       ("Supply Chain & Freight", "seg_scf"))]
        extra = {"dividend_annual": round(div_q * 4, 2),
                 "dividend_note": f"${div_q:.2f} a quarter, ${div_q * 4:.2f} a year: '{div_quote}' (FY{y} 10-K)",
                 "fcf_label": lab, "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
                 "fcf_note": f"net cash from operating activities ${cfo[0]:,.0f}M less capital expenditures ${-cx[0]:,.0f}M (FY{y} 10-K)",
                 "cash_return_text": f"purchases of common stock ${-rp[0]:,.0f}M in {y} (FY{y} 10-K's statement of cash flows)",
                 "groups": [[n, round(c / 1000, 3), pct1(pv, c)] for n, c, pv in segs],
                 "groups_basis": f"{lab} segment revenue (FY{y} 10-K, Item 6)",
                 "why": why(y, lead)}
    else:
        extra = {k: base[k] for k in ("dividend_annual", "dividend_note", "fcf_label", "fcf_b", "fcf_note", "cash_return_text", "groups",
                                      "groups_basis", "why")}
    prim = sources[0]
    pool = {x for k, x in [*eps_src.items(), *REV_SRC.items(), *SH_SRC.items()] if y - 10 < k <= y} | set(sources[1:])
    v = {
        "published": published,
        "sources": list(dict.fromkeys([prim] + sorted(pool - {prim}, key=lambda x: -int(x[2:])))),
        "company": "United Parcel Service, Inc.", "exchange": "NYSE", "symbol": "UPS",
        "business_line": V8["business_line"],
        "fy_label": lab, "fiscal_year_ends": {str(k): f"{k}-12-31" for k in eps if y - 10 < k <= y},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src), "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": {k: round(x / 1000, 3) for k, x in keep(REV).items()}, "revenue_sources": keep(REV_SRC),
        "diluted_shares_m": {k: float(x) for k, x in keep(SH).items()}, "shares_sources": keep(SH_SRC),
        "shares_note": V8["shares_note"],
        "normalization": NORM_BASE.split("; 2007 $4.11")[0] + norm_tail,
        "pe_window_start": V8["pe_window_start"],
        "prev_fy_op_margin": m(aop, rv),
        "prev_fy_op_margin_note": (f"{lab} operating profit ${aop:,.0f}M excluding the listed items / revenue ${rv:,.0f}M ({adj_src}; GAAP "
                                   f"${gop:,.0f}M, {m(gop, rv):.2f}%)"),
        "check_pretax_margin": m(apt, rv),
        "check_pretax_note": (f"{lab} income before income taxes ${apt:,.0f}M excluding the listed items / revenue ${rv:,.0f}M ({adj_src}; "
                              f"GAAP ${gpt:,.0f}M)"),
        "tax_rate": round(1 - ani / apt, 4),
        "tax_note": f"{lab} 1 - net income ${ani:,.0f}M / income before income taxes ${apt:,.0f}M, both excluding the listed items ({adj_src})",
        "prev_fy_sales_growth": pct1(it["rev"][1], rv),
        **{k: extra[k] for k in ("dividend_annual", "dividend_note", "fcf_label", "fcf_b", "fcf_note", "cash_return_text")},
        "groups": extra["groups"], "groups_basis": extra["groups_basis"],
        "margin_signal_name": V8["margin_signal_name"], "kind": "CYCLICAL", "kind_text": V8["kind_text"], "why": extra["why"],
    }
    assert len(v["eps_normalized"]) == 10 and set(v["eps_normalized"]) == set(v["revenue_usd_b"]) == set(v["diluted_shares_m"]), y
    return v


def take_item6(y, years):
    """Revenue and diluted shares of `years` from the FY`y` 10-K's Item 6 (the latest filing that reports them)."""
    for yr in years:
        REV[yr], REV_SRC[yr] = IT[y]["rev"][col(y, yr)], SK[y]
        SH[yr], SH_SRC[yr] = IT[y]["sh"][col(y, yr)], SK[y]


V = []
LEAD09 = ("United Parcel Service, Inc. (“UPS”) is the world’s largest package delivery company, a leader in the U.S. less-than-truckload "
          "industry, and a global leader in supply chain management.")
LEAD11 = ("Today, UPS is the world’s largest package delivery company, a leader in the U.S. less-than-truckload industry and the premier "
          "provider of global supply chain management solutions.")

# ── Q4 2009 (2010-02-02) and the FY2009 10-K ──
d, p = prt("Q4 2009")
Y09 = fy_actual(d, p, 2009, "the company's adjusted diluted EPS $2.31 excluding the DC-8 aircraft impairment and the currency "
                "remeasurement charge (GAAP $2.14), until the 10-K")
X09 = quote(p, "For 2009, UPS generated free cash flow of $4.1 billion and posted adjusted operating profit of $4.0 billion. On a reported "
            "basis, operating profit was $3.8 billion. Adjusted earnings per share were $2.31 and $2.14 on a reported basis.")
assert Y09["aeps"][:2] == [2.31, 3.50] and IT[2009]["eps"][0] == 2.14
finish(d)
take_item6(2009, range(2005, 2010))
for yr in (2005, 2006):
    EPS[yr], EPS_SRC[yr] = IT[2009]["eps"][col(2009, yr)], SK[2009]
assert (EPS[2005], EPS[2006]) == (3.47, 3.86)
EPS[2009], EPS_SRC[2009] = 2.31, SQ["Q4 2009"]
T09 = ("; 2007 $4.11 without the Central States pension withdrawal charge, the aircraft impairment, the voluntary separation charge and "
       "the France restructuring charge (GAAP $0.36), from the 8-K of 2008-02-29; 2008 $3.50 without the UPS Freight goodwill and the "
       "intangible impairments (GAAP $2.94), from the Q4 2008 release; 2009 $2.31 without the $181 million DC-8 aircraft impairment and "
       "the $77 million currency remeasurement charge (GAAP $2.14), from the Q4 2009 release ('" + X09 + "')")
assert NORM_BASE.split("; 2007 $4.11")[1].startswith(" without the Central States")
V.append(vintage(2009, SOURCES[SK[2009]]["published"], [SK[2009], SQ["Q4 2009"], "UP18", "UP11", "UP10", "UP9", "UP8", "UP7", "UP6", "UP5"],
                 EPS, EPS_SRC, (Y09["aop"][0], Y09["apt"][0], Y09["ani"][0]), "the Q4 2009 release", LEAD09, 0.47,
                 quote(DK[2009], "On February 4, 2010, our Board declared a dividend of $0.47 per share, which is payable on March 3, 2010 to "
                       "shareowners of record on February 16, 2010."), T09))

# ── 2010 prints, the FY2010 10-K ──
for q in ("Q1 2010", "Q2 2010", "Q3 2010"):
    d, p = prt(q)
    finish(d)
d, p = prt("Q4 2010")
Y10 = fy_actual(d, p, 2010, "the company's adjusted diluted EPS $3.56 excluding the restructuring charge, the gains and losses on "
                "business sales and real estate and the German tax filing charge (GAAP $3.48), until the 10-K")
assert Y10["aeps"][:2] == [3.56, 2.31]
finish(d)
SK[2010] = src(K[2010], "UPS FY2010 10-K", "history vintage FY2010 (Item 6: 2006-2010 revenue, diluted shares, GAAP EPS); the 'why'")
take_item6(2010, range(2006, 2011))
assert IT[2010]["eps"][col(2010, 2006)] == 3.86 and IT[2010]["eps"][0] == 3.48
EPS[2006], EPS_SRC[2006] = 3.86, SK[2010]
EPS[2010], EPS_SRC[2010] = 3.56, SQ["Q4 2010"]
X10 = quote(DR["Q4 2010"], "UPS (NYSE:UPS) today announced adjusted diluted earnings per share of $1.08 for the fourth quarter of 2010, a 44% "
            "improvement over the prior-year period.")
T10 = T09.split(" ('")[0] + ("; 2010 $3.56 without the $98 million restructuring charge, the gains and losses on the sales of businesses "
                             "and real estate and the $76 million German tax filing status charge (GAAP $3.48), from the Q4 2010 release")
V.append(vintage(2010, SOURCES[SK[2010]]["published"], [SK[2010], SQ["Q4 2010"], SQ["Q4 2009"], SK[2009], "UP18", "UP11", "UP10", "UP8",
                                                        "UP7", "UP6", "UP5"],
                 EPS, EPS_SRC, (Y10["aop"][0], Y10["apt"][0], Y10["ani"][0]), "the Q4 2010 release", LEAD09, 0.52,
                 quote(DK[2010], "On February 3, 2011, our Board declared a dividend of $0.52 per share, which is payable on March 2, 2011 to "
                       "shareowners of record on February 14, 2011."), T10))

# ── 2011 prints, the pension accounting change (8-K of 2012-01-27, a vintage of its own: the CAT and F mark-to-market precedent, the
# MSFT recast rule), the Q4 2011 print, the FY2011 10-K ──
for q in ("Q1 2011", "Q2 2011", "Q3 2011"):
    d, p = prt(q)
    finish(d)
SRC_RC = src(RECAST, "UPS 8-K: change in pension accounting method (Item 2.02; press release of January 27, 2012 and the restated summary "
             "financial statement data, 2007-2011)", "2007-2010 diluted EPS as adjusted, inclusive of the change in pension accounting (the "
             "mark-to-market loss and the listed items excluded); FY2010 operating profit, income before income taxes and net income as "
             "adjusted")
prc = path(RECAST, "EX-99.1__*.rows.txt")
p99 = path(RECAST, "EX-99.2__*.rows.txt")
XRC = quote(prc, "The adoption of the new methodology must be applied retrospectively to prior periods.")
XRC2 = quote(prc, "This improved methodology records actuarial gains and losses, on the income statement, in the year incurred rather than "
             "amortizing them over time.")
RC = {}
for yr in (2010, 2009, 2008, 2007):
    a = rf"^Selected Financial Data[—-]Quarterly {yr}$"
    e, _ = row(p99, r"Diluted earnings per share" + FN, a, r"^As Adjusted Income Data")
    rv, _ = row(p99, r"Total revenue", a)
    sh, _ = row(p99, r"Diluted", a, r"^Weighted-Average Shares Outstanding")
    op, _ = row(p99, r"Total operating profit", a, r"^As Adjusted Income Data")
    pt, _ = row(p99, r"Income before income taxes" + FN, a, r"^As Adjusted Income Data")
    ni, _ = row(p99, r"Net income" + FN, a, r"^As Adjusted Income Data")
    gop, _ = row(p99, r"Total operating profit( \(loss\))?", a)
    gpt, _ = row(p99, r"Income( \(loss\))? before income taxes", a)
    RC[yr] = {"eps": e[4], "rev": rv[4], "sh": sh[4], "op": op[4], "pt": pt[4], "ni": ni[4], "gop": gop[4], "gpt": gpt[4]}
    assert rv[4] == REV[yr] and sh[4] == SH[yr], (yr, "the recast changes no revenue or share count")
assert [RC[y]["eps"] for y in (2007, 2008, 2009, 2010)] == [4.23, 3.58, 2.13, 3.48]
EPS_RC, EPS_RC_SRC = dict(EPS), dict(EPS_SRC)
for yr in (2007, 2008, 2009, 2010):
    EPS_RC[yr], EPS_RC_SRC[yr] = RC[yr]["eps"], SRC_RC
TRC = (T10.split("; 2007 $4.11")[0] + "; 2007-2010 as adjusted inclusive of the change in pension accounting (the 8-K of 2012-01-27, a "
       "recast of the FY2010 vintage: '" + XRC + "'): 2007 $4.23, 2008 $3.58, 2009 $2.13, 2010 $3.48, each without the pension "
       "mark-to-market loss recognized outside the 10% corridor and the items listed before (the CAT and F reading: the remeasurement "
       "is a one-off the company figure excludes); 2004-2006 GAAP as first reported, before the change (a seam, as published)")
V.append(vintage(2010, SOURCES[SRC_RC]["published"], [SRC_RC] + V[-1]["sources"], EPS_RC, EPS_RC_SRC,
                 (RC[2010]["op"], RC[2010]["pt"], RC[2010]["ni"]), "the 8-K of 2012-01-27, as adjusted inclusive of the change in pension "
                 "accounting", None, None, None, TRC, base=V[-1], gaap=(RC[2010]["gop"], RC[2010]["gpt"])))
assert (RC[2010]["gop"], RC[2010]["gpt"]) == (5641, 5290)
d, p = prt("Q4 2011")
Y11 = fy_actual(d, p, 2011, "the company's adjusted diluted EPS $4.35, inclusive of the change in pension accounting, excluding the "
                "$827 million mark-to-market loss and the real estate gains and losses (GAAP $3.84), until the 10-K")
assert Y11["aeps"][:2] == [4.35, 3.48]
X11 = quote(DR["Q4 2011"], "For the full year 2011, UPS achieved a new high in adjusted diluted earnings per share at $4.35.")
finish(d)
SRC_RCA = src(RECAST_A, "UPS 8-K/A: restated summary financial statement data for 2007-2011 (revised February 2, 2012)",
              "2007-2011 diluted EPS as adjusted, inclusive of the change in pension accounting (unchanged for the years; it revises "
              "2008's adjusted income before income taxes and Q4 2007's adjusted EPS)")
pra = path(RECAST_A, "EX-99.1__*.rows.txt")
XRCA = quote(path(RECAST_A, "8-K_A__*.rows.txt"), "The revisions impacted as-adjusted income before income taxes for the fourth quarter "
             "and full year 2008, as well as the as-adjusted diluted earnings per share for the fourth quarter of 2007.")
for yr in (2011, 2010, 2009, 2008, 2007):
    a = rf"^Selected Financial Data - Quarterly {yr}$"
    e, _ = row(pra, r"Diluted earnings per share" + FN, a, r"^As Adjusted Income Data")
    want = 4.35 if yr == 2011 else RC[yr]["eps"]
    assert e[4] == want, (yr, e)
SK[2011] = src(K[2011], "UPS FY2011 10-K", "history vintage FY2011 (Item 6: 2007-2011 revenue, diluted shares, GAAP EPS, revised for the "
               "change in pension accounting); the 'why'")
take_item6(2011, range(2007, 2012))
assert IT[2011]["eps"][0] == 3.84
EPS11, EPS11_SRC = dict(EPS_RC), dict(EPS_RC_SRC)
for yr in (2007, 2008, 2009, 2010):
    EPS11_SRC[yr] = SRC_RCA
EPS11[2011], EPS11_SRC[2011] = 4.35, SQ["Q4 2011"]
T11 = (TRC.replace("(the 8-K of 2012-01-27, a recast of the FY2010 vintage: '" + XRC + "')",
                   "(the 8-K/A of 2012-02-02, which repeats the 8-K of 2012-01-27's figures for the years)")
       + "; 2011 $4.35 without the $827 million mark-to-market loss and the real estate gains and losses (GAAP $3.84), from the Q4 2011 "
       "release ('" + X11 + "')")
V.append(vintage(2011, SOURCES[SK[2011]]["published"], [SK[2011], SQ["Q4 2011"], SRC_RCA, SRC_RC, SK[2010], SK[2009], "UP10", "UP8", "UP7",
                                                        "UP6", "UP5"],
                 EPS11, EPS11_SRC, (Y11["aop"][0], Y11["apt"][0], Y11["ani"][0]), "the Q4 2011 release, inclusive of the change in "
                 "pension accounting", LEAD11, 0.57,
                 quote(DK[2011], "On February 9, 2012, our Board declared a dividend of $0.57 per share, which is payable on March 7, 2012 to "
                       "shareowners of record on February 21, 2012."), T11))

# ── 2012 prints, the FY2012 10-K ──
for q in ("Q1 2012", "Q2 2012", "Q3 2012"):
    d, p = prt(q)
    finish(d)
d, p = prt("Q4 2012")
Y12 = fy_actual(d, p, 2012, "the company's adjusted diluted EPS $4.53 excluding the $4.831 billion mark-to-market loss and the $896 "
                "million multiemployer pension withdrawal charge (GAAP $0.83), until the 10-K")
assert Y12["aeps"][:2] == [4.53, 4.35]
X12 = quote(DR["Q4 2012"], "(2) 2012 net income and earnings per share amounts exclude the after tax impact of the adjustments described in "
            "(1), which combined to a decrease in net income by $3.582 billion.")
finish(d)
SK[2012] = src(K[2012], "UPS FY2012 10-K", "history vintage FY2012 (Item 6: 2008-2012 revenue, diluted shares, GAAP EPS); the 'why'")
take_item6(2012, range(2008, 2013))
assert IT[2012]["eps"][0] == 0.83
EPS12, EPS12_SRC = dict(EPS11), dict(EPS11_SRC)
EPS12[2012], EPS12_SRC[2012] = 4.53, SQ["Q4 2012"]
T12 = T11.split(" ('" + X11)[0] + ("; 2012 $4.53 without the $4.831 billion mark-to-market loss and the $896 million multiemployer pension "
                                  "plan withdrawal charge (GAAP $0.83), from the Q4 2012 release ('" + X12 + "')")
V.append(vintage(2012, SOURCES[SK[2012]]["published"], [SK[2012], SQ["Q4 2012"], SQ["Q4 2011"], SRC_RCA, SK[2011], SK[2010], SK[2009],
                                                        "UP10", "UP8", "UP5"],
                 EPS12, EPS12_SRC, (Y12["aop"][0], Y12["apt"][0], Y12["ani"][0]), "the Q4 2012 release", LEAD11, 0.62,
                 quote(DK[2012], "On February 14, 2013, our Board declared a dividend of $0.62 per share, which is payable on March 12, 2013 to "
                       "shareowners of record on February 25, 2013."), T12))
for q in ("Q1 2013", "Q2 2013", "Q3 2013"):
    d, p = prt(q)
    finish(d)

for v in V:
    for k, s in v["eps_sources"].items():
        sp = SOURCES.get(s, old["sources"].get(s))
        assert sp["published"] <= v["published"], (v["published"], k, s)
# a weekly date falls between each Q4 print and its 10-K, so each Q4 print carries its full year (fy_actual)
for q, y in (("Q4 2009", 2009), ("Q4 2010", 2010), ("Q4 2011", 2011), ("Q4 2012", 2012)):
    pq = next(x for x in PR if x["quarter"] == q)
    assert pq["published"] < SOURCES[SK[y]]["published"] and pq.get("fy_actual"), q

# ── EPS guides: UPS's diluted EPS guidance for the fiscal year (the releases and two pre-announcement 8-Ks; the figures exclude the
# items the company lists, as its adjusted EPS does); current-FY EPS is the latest range's midpoint; a reaffirmation in words or a
# one-sided bound keeps the last range; a range stated as growth on the last year's adjusted EPS is converted on that figure (the SPGI
# FY2008 and V FY2013 rule) ──
EG = []


def eguide(fy, sid, acc, doc, s, lo=None, hi=None, title=None, words=False, growth=None):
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
    elif growth:
        (a, b), base, base_src = growth
        assert f"{a}%" in qt.replace("%-to-", "%").replace(" to ", "% ") or f"{a}" in qt, (doc, a)
        lo, hi = cents(base * (1 + a / 100)), cents(base * (1 + b / 100))
        g["eps_guide"] = [lo, hi]
        g["eps_growth"] = {"pct": [a, b], "base": base, "base_source": base_src}
    else:
        assert f"{lo:.2f}" in qt and f"{hi:.2f}" in qt, (doc, lo, hi)
        g["eps_guide"] = [lo, hi]
    EG.append(g)
    return sid


eguide(2010, SQ["Q4 2009"], REL["Q4 2009"][0], "Q4 2009 release", "As a result, we anticipate that diluted earnings per share should be "
       "within a range of $2.70 to $3.05, an increase of 17% to 32% over 2009 results.", 2.70, 3.05)
eguide(2010, None, PRE10, "8-K of 2010-04-14", "As a result of the strong earnings for the first quarter and an improved outlook for the "
       "remainder of the year, UPS has increased its expectations for full-year adjusted diluted earnings to a range of $3.05 to $3.30 per "
       "share, a significant increase over the $2.70 to $3.05 provided in February.", 3.05, 3.30,
       title="UPS 8-K: first quarter 2010 pre-announcement (Item 2.02; press release of April 14, 2010)")
eguide(2010, SQ["Q1 2010"], REL["Q1 2010"][0], "Q1 2010 release", "Therefore, UPS recently raised adjusted earnings guidance for the year to "
       "a range of $3.05 to $3.30 per diluted share, an increase of 32% to 43% over adjusted 2009 results.", 3.05, 3.30)
eguide(2010, SQ["Q2 2010"], REL["Q2 2010"][0], "Q2 2010 release", "Therefore we are raising our full year 2010 guidance with expected "
       "adjusted earnings growth of 45%-to-50% per share.", growth=((45, 50), 2.31, SQ["Q4 2009"]))
eguide(2010, SQ["Q3 2010"], REL["Q3 2010"][0], "Q3 2010 release", "We are raising our full-year 2010 guidance with adjusted earnings per "
       "share expected to grow more than 50% over last year.", words=True)
eguide(2011, SQ["Q4 2010"], REL["Q4 2010"][0], "Q4 2010 release", "As a result, we expect to exceed previous peak earnings level with 2011 "
       "diluted earnings per share within a range of $4.12 to $4.35, an increase of 16% to 22% over adjusted 2010 results.", 4.12, 4.35)
eguide(2011, SQ["Q1 2011"], REL["Q1 2011"][0], "Q1 2011 release", "Confidence in our ability to execute leads UPS to raise guidance for 2011 "
       "diluted earnings per share to a range of $4.15-to-$4.40, an increase of 17-to-24% over adjusted 2010 results.", 4.15, 4.40)
eguide(2011, SQ["Q2 2011"], REL["Q2 2011"][0], "Q2 2011 release", "Although economic conditions will impact our performance, we reiterate "
       "guidance for 2011 adjusted diluted earnings per share to a range of $4.15-to-$4.40.", 4.15, 4.40)
eguide(2011, SQ["Q3 2011"], REL["Q3 2011"][0], "Q3 2011 release", "We are reiterating our 2011 guidance for UPS adjusted diluted earnings "
       "per share to a range of $4.15-to-$4.40,", 4.15, 4.40)
eguide(2012, SQ["Q4 2011"], REL["Q4 2011"][0], "Q4 2011 release", "We expect diluted earnings per share to be within a range of $4.75 to "
       "$5.00, an increase of 9% to 15% over adjusted 2011 results.", 4.75, 5.00)
eguide(2012, SQ["Q1 2012"], REL["Q1 2012"][0], "Q1 2012 release", "Therefore, we remain confident in our previous guidance for 2012 diluted "
       "earnings per share of $4.75 to $5.00, an increase of 9%-to-15% over 2011 adjusted results.", 4.75, 5.00)
eguide(2012, SQ["Q2 2012"], REL["Q2 2012"][0], "Q2 2012 release", "Consequently, we are reducing our guidance for 2012 diluted earnings per "
       "share to a range of $4.50 to $4.70, an increase of 3%-to-8% over 2011 adjusted results.", 4.50, 4.70)
eguide(2012, SQ["Q3 2012"], REL["Q3 2012"][0], "Q3 2012 release", "We anticipate 2012 adjusted diluted earnings per share to be within a "
       "range of $4.55 to $4.65, an increase of 5%-to-7% over 2011 adjusted results.", 4.55, 4.65)
eguide(2013, SQ["Q4 2012"], REL["Q4 2012"][0], "Q4 2012 release", "Despite $350 million in headwinds from unfavorable foreign exchange "
       "comparisons and increased pension expense, UPS anticipates full year diluted earnings per share to increase 6% to 12% over 2012 "
       "adjusted results.", growth=((6, 12), 4.53, SQ["Q4 2012"]))
eguide(2013, SQ["Q1 2013"], REL["Q1 2013"][0], "Q1 2013 release", "Although macro uncertainty remains; we are reaffirming our 2013 guidance "
       "for full year adjusted diluted earnings per share to be within a range of $4.80 to $5.06.", 4.80, 5.06)
eguide(2013, None, PRE13, "8-K of 2013-07-12", "However, we are reducing guidance for 2013 adjusted diluted EPS to a range of $4.65 to "
       "$4.85, a 3 - 7% increase over last year.", 4.65, 4.85,
       title="UPS 8-K: second quarter 2013 expected results (Items 2.02 and 8.01; press release of July 12, 2013)")
eguide(2013, SQ["Q2 2013"], REL["Q2 2013"][0], "Q2 2013 release", "As previously reported, UPS expects 2013 adjusted diluted earnings per "
       "share to be in a range of $4.65 to $4.85, compared to $4.53 the prior year.", 4.65, 4.85)
eguide(2013, SQ["Q3 2013"], REL["Q3 2013"][0], "Q3 2013 release", "Therefore, we reiterate our full-year guidance of adjusted diluted "
       "earnings per share of $4.65 to $4.85, a 3% to 7% increase over 2012.", 4.65, 4.85)
EG.sort(key=lambda g: (g["published"], g["fy"]))
# the growth bases are the company's own adjusted figures for the year before, public before each guide
for g in EG:
    if "eps_growth" in g:
        b = g["eps_growth"]
        assert SOURCES[b["base_source"]]["published"] <= g["published"]
# the half-year growth outlook of the Q2 2013 release and the first-quarter remarks are display only
Q_ONLY = [quote(DR["Q2 2013"], "The company anticipates EPS growth of 4-13% for the second half of the year.")]

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides"):
    assert all(x["published"] <= "2009-12-31" for x in f[k]), k
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["quarter_guides_display"] = old["quarter_guides_display"] + Q_ONLY
f["_doc"] = old["_doc"].replace("Generated by retro/generators/ups/gen_ups.py", "Generated by retro/generators/ups/gen_ups.py (2008-2009) "
                                "and gen_ups_1013.py (2010-2013)")
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in ("rule_t", "listings", "company_names", "events", "guides", "dividends", "price_basis"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "UPS.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ups_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["adv_pct"], p["intl_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"],
          p["diluted_shares_m"], "fy_actual" if p.get("fy_actual") else "")
for v in V:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["dividend_annual"])
for g in EG:
    print(g["fy"], g["published"], g["doc"], g.get("eps_guide") or "words")
