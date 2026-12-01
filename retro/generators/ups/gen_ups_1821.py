#!/usr/bin/env python3
"""Extend retro/facts/UPS.json with 2018-2021 (filings accepted 2017-12-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_ups.py, gen_ups_1013.py and gen_ups_1417.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 1090727 <dir>
    python3 retro/tools/edgar.py fetch 1090727 <dir> --from 2017-12-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/ups/gen_ups_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/UPS.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ups_1821.json

--facts-in is the 2008-2017 sheet gen_ups_1417.py writes (default: retro/facts/UPS.json, which must then hold 2008-2017 only).
What the batch reads and decides is in retro/README.md, "UPS 2018-2021".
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 1090727
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("UPS")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "UPS.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
FN = r"( ?\(\d\)(,? \(\d\))*)?"      # a footnote marker after a label: ' (1)', ' (1), (2)', ' (1) (2)', '(2)'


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
assert NEXT_ID[0] == 72, NEXT_ID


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
K = {2017: "0001090727-18-000009", 2018: "0001090727-19-000006", 2019: "0001090727-20-000005", 2020: "0001090727-21-000013"}
DK = {y: path(a, "10-K__*.rows.txt") for y, a in K.items()}
REL = {"Q4 2017": "0001090727-18-000004", "Q1 2018": "0001090727-18-000018", "Q2 2018": "0001090727-18-000029",
       "Q3 2018": "0001090727-18-000037", "Q4 2018": "0001090727-19-000003", "Q1 2019": "0001090727-19-000008",
       "Q2 2019": "0001090727-19-000042", "Q3 2019": "0001090727-19-000055", "Q4 2019": "0001090727-20-000003",
       "Q1 2020": "0001090727-20-000019", "Q2 2020": "0001090727-20-000034", "Q3 2020": "0001090727-20-000044",
       "Q4 2020": "0001090727-21-000010", "Q1 2021": "0001090727-21-000016", "Q2 2021": "0001090727-21-000033",
       "Q3 2021": "0001090727-21-000040"}
D1 = {q: path(a, "EX-99.1__*.rows.txt") for q, a in REL.items()}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def tables(q):
    """The exhibit that holds the quarter's 'Selected Financial Data' table: the release (exhibit 99.1) to Q3 2018, from Q4 2018 the
    financial schedules filed beside it (exhibit 99.2)."""
    qa = rf"^Selected Financial( Data)? [—–-] {QN[int(q[1])]} Quarter$"
    hits = [c for c in sorted(glob.glob(os.path.join(SP, "*", REL[q], "EX-99.*.rows.txt"))) if any(re.search(qa, l) for l in lines(c))]
    assert len(hits) == 1, (q, hits)
    return hits[0], qa


def release_date(q):
    """The release's own dateline ('ATLANTA - February 1, 2018 - UPS ...', from 2020 'ATLANTA – April 28, 2020 – UPS')."""
    m = re.search(r"ATLANTA\s*[-–—]\s*([A-Z][a-z]+ \d{1,2}, \d{4})\s*[-–—]", joined(D1[q]))
    assert m, q
    return m.group(1)


I6 = r"^Item 6\.( \|)? Selected Financial Data$"
I6_END = r"^Item 7\."


def item6(y):
    """The five-year Item 6 rows of a 10-K (labels matched case-insensitively)."""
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
    p, _ = tables(q)
    ex = "8-K exhibit 99.1" if p == D1[q] else "8-K exhibits 99.1 and 99.2"
    return src(REL[q], f"UPS {q} results ({ex}, the press release of {release_date(q)} and its financial schedules)",
               f"{q}: revenue, U.S. Domestic Package average daily volume, International Package operating profit, operating profit, "
               "income before income taxes, diluted EPS and diluted shares (the 'As adjusted income data' rows where the quarter's table "
               "prints them)")


# ── the quarterly prints: the earnings releases' own tables (exhibit 99.1, from Q4 2018 exhibit 99.2), each figure against the year-ago
# quarter as the release shows it; the 'As adjusted income data' rows where the quarter's table prints them (the ACN rule) ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January or early February)",
        4: "Q1 print (late April)"}
ADJ = r"(?i)^As adjusted income data"


def prt(q):
    """One print: the first 'Selected Financial Data - <n> Quarter' table and the first 'Average Daily Package Volume' table after it."""
    sid = prt_src(q)
    SQ[q] = sid
    p, qa = tables(q)
    day, when = pub(REL[q])
    qq, fy = int(q[1]), int(q[3:])
    nxt = r"^Selected (Financial|Operating) Data"
    ls = lines(p)
    i0 = next(k for k, l in enumerate(ls) if re.search(qa, l))
    i1 = next(k for k in range(i0 + 1, len(ls)) if re.search(nxt, ls[k]))
    a0 = re.escape(ls[i0]) + "$"

    def r(label, after=None):
        return row(p, label, a0, after, until=nxt)

    rv, t_rv = r(r"Total revenue")
    intl, t_i = r(r"International Package( \(\d\))?", r"(?i)^Operating profit")
    oi, t_oi = r(r"Total operating profit( \(loss\))?")
    pti, t_pt = r(r"Income( \(loss\))? before income taxes")
    eps, t_e = r(r"Diluted earnings( \(loss\))? per share")
    sh, t_s = r(r"Diluted", r"(?i)^Weighted[- ]average shares outstanding")
    adv, t_a = row(p, r"Total U\.S\. Domestic Package", a0, r"^Average Daily Package Volume")
    assert i0 < ls.index(t_a), q
    rows = {"revenue": t_rv, "intl": t_i, "operating_profit": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "adv": t_a}
    adj = {}
    has_adj = any(re.search(ADJ, ls[k]) for k in range(i0, i1))
    if has_adj:
        intl_a, t_ia = r(r"International Package" + FN, ADJ)
        oi_a, t_oa = r(r"Total operating profit" + FN, ADJ)
        pti_a, t_pa = r(r"Income before income taxes" + FN, ADJ)
        eps_a, t_ea = r(r"Diluted earnings per share" + FN, ADJ)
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
    d = {"quarter": q, "fy": fy, "q": qq, "published": day, "source": sid, "release": release_date(q), "release_time": when,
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
    aop, _ = row(p, r"Total operating profit" + FN, a, ADJ, until=nxt)
    apt, _ = row(p, r"Income before income taxes" + FN, a, ADJ, until=nxt)
    ani, _ = row(p, r"Net income" + FN, a, ADJ, until=nxt)
    aeps, _ = row(p, r"Diluted earnings per share" + FN, a, ADJ, until=nxt)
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
V16 = old["history_vintages"][-1]                     # the FY2016 vintage (2008-2017 sheet)
assert V16["published"] == "2017-02-21" and V16["eps_normalized"]["2016"] == 5.75
EPS = {int(k): v for k, v in V16["eps_normalized"].items()}
EPS_SRC = {int(k): v for k, v in V16["eps_sources"].items()}
REV = {int(k): round(v * 1000) for k, v in V16["revenue_usd_b"].items()}
REV_SRC = {int(k): v for k, v in V16["revenue_sources"].items()}
SH = {int(k): v for k, v in V16["diluted_shares_m"].items()}
SH_SRC = {int(k): v for k, v in V16["shares_sources"].items()}
assert [EPS[y] for y in range(2007, 2017)] == [4.23, 3.58, 2.13, 3.48, 4.35, 4.53, 4.57, 4.75, 5.43, 5.75]
RESTATED_REV = {}                                     # (year, FY of the 10-K that restates it): (before, after)

CF = r"^STATEMENTS OF CONSOLIDATED CASH FLOWS$"
LEAD = {y: ("Today, we are the world’s largest package delivery company, a leader in the U.S. less-than-truckload industry and a premier "
            "provider of global supply chain management solutions.") for y in (2017, 2018, 2019)}
LEAD[2020] = ("United Parcel Service, Inc. (“UPS”), founded in 1907, is the world’s largest package delivery company and a premier provider "
              "of global supply chain management solutions.")
RISK = {y: ("General economic conditions, both in the U.S. and internationally, may adversely affect our results of operations.",
            "The factors that create cyclical changes to the economy and to our business are beyond our control, may adversely impact our "
            "credit rating and it may be difficult for us to adjust our business model to mitigate the impact of these factors.")
        for y in (2017, 2018)}
RISK.update({y: ("Changes in general economic conditions, in the U.S. and internationally, may adversely affect us.",
                 "Our operations are subject to cyclicality affecting national and international economies in general, as well as the local "
                 "economic environments in which we operate.") for y in (2019, 2020)})
# ECOMMERCE (live from 2015-01-01) names e-commerce displacing physical retail, malls, grocery and distribution; each 10-K names
# e-commerce as a source of UPS's own package volume, quoted as text only (the 2014-2017 reading)
ECOM = {2017: "Our overall volume increased across all products in 2017, largely due to continued growth in overall retail sales, of which "
              "e-commerce continues to represent a larger percentage of the total growth.",
        2018: "Our overall volume increased across all products in 2018 despite one less operating day, largely due to continued growth in "
              "overall retail sales, of which e-commerce continues to represent a larger percentage of the total growth.",
        2019: "Growth in residential ground volume was driven by changes in customer mix resulting from the continued growth in e-commerce, "
              "while growth in commercial ground products was primarily driven by an increase in retail return services.",
        2020: "Volume growth was primarily driven by business-to-consumer e-commerce, which grew by approximately 33%, partly due to the "
              "impact of the COVID-19 pandemic."}
# from the FY2019 10-K the competition paragraph names e-commerce companies among UPS's competitors (text only: the frozen reading of
# ECOMMERCE's 'distribution' as retail distribution, not the carriers that deliver its parcels)
ECOM_COMP = {y: "large transportation and e-commerce companies that are making significant investments in their capabilities"
             for y in (2019, 2020)}
# EV (live 2020-01-01) names ICE powertrains, auto parts suppliers and fuel retail: the FY2019 10-K names electric vehicles only as UPS's
# own purchase commitment; the FY2017, FY2018 and FY2020 10-Ks name none (text only)
EVQ = {2019: "(1) Purchase commitments includes amounts due under aircraft leases that we entered into in 2019 and our January 29, 2020 "
             "announced commitment to purchase 10,000 electric vehicles."}


def why(y):
    """The 10-K's own words: its overview sentence and the risk factor on cyclical changes to its business (CYCLICAL, the CB rule)."""
    p = DK[y]
    head, cyc = (quote(p, x) for x in RISK[y])
    q = [quote(p, LEAD[y]), head, cyc]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{y} 10-K's own words: its risk factors name the cyclicality of its business, so "
                                            "CYCLICAL, the CB rule)")


NORM_HEAD = ("diluted EPS, each year from the latest filing that reports it, at the company's diluted EPS excluding non-recurring items "
             "where a filing prints it (the ACN rule)")
assert V16["normalization"].startswith(NORM_HEAD + ": ")
OLD_CL = V16["normalization"][len(NORM_HEAD) + 2:].split("; ")
RC_HEAD = "2007-2010 as adjusted inclusive of the change in pension accounting"
RC = next(c for c in OLD_CL if c.startswith(RC_HEAD))
assert RC.endswith("(the CAT and F reading: the remeasurement is a one-off the company figure excludes)")
RC_FIG = {2007: "2007 $4.23", 2008: "2008 $3.58", 2009: "2009 $2.13", 2010: "2010 $3.48"}
assert all(v in RC for v in RC_FIG.values())
CL = {y: next(c for c in OLD_CL if c.startswith(f"{y} $")).split(" ('")[0] for y in range(2011, 2017)}
assert len(OLD_CL) == 1 + len(CL), OLD_CL      # the 2007-2010 clause and one clause a year for 2011-2016


def rc_text(yrs):
    """The 2007-2010 clause, naming only the recast years the vintage still holds."""
    held = [y for y in range(2007, 2011) if y in yrs]
    if not held:
        return None
    t = RC.replace(RC_HEAD, f"{held[0]}-{held[-1]}" + RC_HEAD[9:] if len(held) > 1 else f"{held[0]}" + RC_HEAD[9:])
    for y in range(2007, 2011):
        if y not in held:
            t = t.replace(RC_FIG[y] + ", ", "")
    return t if len(held) > 1 else t.replace(", each without", ", without").replace("for the years)", "for the year)")


def norm_text(y, extra):
    """The normalization of the FY`y` vintage: a clause for each kind of year among the ten fiscal years to `y`."""
    yrs = list(range(y - 9, y + 1))
    parts = [c for c in [rc_text(yrs)] if c] + [CL[k] for k in sorted(CL) if k in yrs] + [extra[k] for k in sorted(extra) if k in yrs]
    return NORM_HEAD + ": " + "; ".join(parts)


def vintage(y, sources, adj, adj_src, div_q, div_quote, extra):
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
    pool = {x for k, x in [*EPS_SRC.items(), *REV_SRC.items(), *SH_SRC.items()] if y - 10 < k <= y} | set(sources[1:])
    low = joined(DK[y]).lower()
    v = {
        "published": SOURCES[SK[y]]["published"],
        "sources": list(dict.fromkeys([prim] + sorted(pool - {prim}, key=lambda x: -int(x[2:])))),
        "company": "United Parcel Service, Inc.", "exchange": "NYSE", "symbol": "UPS",
        "business_line": V16["business_line"],
        "fy_label": lab, "fiscal_year_ends": {str(k): f"{k}-12-31" for k in EPS if y - 10 < k <= y},
        "eps_normalized": keep(EPS), "eps_sources": keep(EPS_SRC), "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": {k: round(x / 1000, 3) for k, x in keep(REV).items()}, "revenue_sources": keep(REV_SRC),
        "diluted_shares_m": {k: float(x) for k, x in keep(SH).items()}, "shares_sources": keep(SH_SRC),
        "shares_note": V16["shares_note"],
        "normalization": norm_text(y, extra),
        "pe_window_start": V16["pe_window_start"],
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
        "margin_signal_name": V16["margin_signal_name"], "kind": "CYCLICAL", "kind_text": V16["kind_text"], "why": why(y),
        # (UPS 2014-2017) the 10-K's own e-commerce words, quoted in the 'why' from ECOMMERCE's live date (text only)
        "ecommerce_quote": quote(DK[y], ECOM[y]),
        # (UPS 2018-2021) the competition paragraph's e-commerce companies (FY2019 on), the 10-K's electric vehicle words (EV, live
        # 2020-01-01) and the words EV and CRYPTO name that the 10-K does not contain (text only, the OKE and FANG encodings)
        "ecommerce_competitor_quote": quote(DK[y], ECOM_COMP[y]) if y in ECOM_COMP else None,
        "ev_quote": quote(DK[y], EVQ[y]) if y in EVQ else None,
        "theme_absent": [w for w in ("electric vehicle", "crypto", "blockchain") if w not in low],
    }
    assert ("electric vehicle" in v["theme_absent"]) == (y not in EVQ), y
    assert "crypto" in v["theme_absent"] and "blockchain" in v["theme_absent"], y
    assert len(v["eps_normalized"]) == 10 and set(v["eps_normalized"]) == set(v["revenue_usd_b"]) == set(v["diluted_shares_m"]), y
    return v


def take_item6(y, years):
    """Revenue and diluted shares of `years` from the FY`y` 10-K's Item 6 (the latest filing that reports them); a figure the 10-K
    restates (the FY2018 10-K's 2014-2017 revenue, on the accounting standards adopted in 2018) is recorded."""
    for yr in years:
        new = IT[y]["rev"][col(y, yr)]
        if yr in REV and REV[yr] != new:
            RESTATED_REV[(yr, y)] = (REV[yr], new)
        REV[yr], REV_SRC[yr] = new, SK[y]
        assert SH.get(yr, IT[y]["sh"][col(y, yr)]) == IT[y]["sh"][col(y, yr)], (y, yr, "diluted shares restated")
        SH[yr], SH_SRC[yr] = IT[y]["sh"][col(y, yr)], SK[y]


V = []
EXTRA = {}
GAAP_REL = {2017: 5.61, 2018: 5.51, 2019: 5.11, 2020: 1.64}     # GAAP diluted EPS as each Q4 release prints the year
GAAP_10K = {2017: 5.61, 2018: 5.51, 2019: 5.11, 2020: 1.54}     # as the 10-K's Item 6 prints it (FY2020: the impairment revised)


def year(y, q4, why_items, eps_adj, src_quote, rel_items=None):
    """A year's figure from its Q4 release (the company's adjusted diluted EPS), with the clause the normalization carries.
    `rel_items` words the items as the release alone states them (the fy_actual note, public from the release), where the 10-K's
    clause adds what only the 10-K states."""
    d, p = prt(q4)
    Y = fy_actual(d, p, y, f"the company's adjusted diluted EPS ${eps_adj:.2f} excluding {rel_items or why_items} (GAAP "
                           f"${GAAP_REL[y]:.2f}), until the 10-K")
    assert Y["aeps"][0] == eps_adj and Y["geps"][0] == GAAP_REL[y], (y, Y["aeps"], Y["geps"])
    x = quote(p, src_quote)
    if Y["aeps"][1] != EPS[y - 1]:       # the release restates the year before (the JPM, CB and FANG rule: from the first filing that prints it)
        d["fy_actual"]["prior_eps"] = {"fy": y - 1, "eps": Y["aeps"][1], "was": EPS[y - 1],
                                       "note": (f"FY{(y - 1) % 100:02d}'s adjusted diluted EPS as the {q4} release prints it on the "
                                                "accounting standards adopted in 2018")}
        EPS[y - 1], EPS_SRC[y - 1] = Y["aeps"][1], SQ[q4]
        EXTRA[y - 1] = EXTRA[y - 1].split(" (GAAP")[0].replace(f"{y - 1} ${d['fy_actual']['prior_eps']['was']:.2f}",
                                                                f"{y - 1} ${Y['aeps'][1]:.2f}") + \
            f" (GAAP $5.61), as the {q4} release restates it on the accounting standards adopted in 2018"
    finish(d)
    EPS[y], EPS_SRC[y] = eps_adj, SQ[q4]
    EXTRA[y] = f"{y} ${eps_adj:.2f} without {why_items} (GAAP ${GAAP_10K[y]:.2f}), from the {q4} release ('{x}')"
    return Y


def tenk(y, div_q, div_quote, adj, adj_src, extra_sources):
    SK[y] = src(K[y], f"UPS FY{y} 10-K", f"history vintage FY{y} (Item 6: {y - 4}-{y} revenue, diluted shares, GAAP EPS); the 'why'; "
                "the e-commerce, competition and electric vehicle words")
    take_item6(y, range(y - 4, y + 1))
    assert IT[y]["eps"][0] == GAAP_10K[y], (y, IT[y]["eps"][0])
    for yr in range(y - 4, y + 1):       # the 10-Ks print GAAP only: no company figure comes from them
        assert EPS_SRC[yr] != SK[y]
    ex = {k: (v if k == y else v.split(" ('")[0]) for k, v in EXTRA.items()}
    V.append(vintage(y, [SK[y]] + extra_sources, adj, adj_src, div_q, quote(DK[y], div_quote), ex))


# ── Q4 2017 (2018-02-01) and the FY2017 10-K ──
Y17 = year(2017, "Q4 2017", "the $800 million mark-to-market loss and the $258 million income tax benefit of the Tax Cuts and Jobs Act", 6.01,
           "2017 net income also excludes income tax benefits of $258 million attributable to the 2017 Tax Cuts and Jobs Act.")
tenk(2017, 0.91, "On February 8, 2018, our Board declared a dividend of $0.91 per share, which is payable on March 7, 2018 to shareowners of "
     "record on February 20, 2018.", (Y17["aop"][0], Y17["apt"][0], Y17["ani"][0]), "the Q4 2017 release", [SQ["Q4 2017"]])
# ── 2018 prints, the FY2018 10-K ──
for q in ("Q1 2018", "Q2 2018", "Q3 2018"):
    d, p = prt(q)
    finish(d)
Y18 = year(2018, "Q4 2018", "the $360 million of transformation strategy costs and the $1.627 billion mark-to-market loss", 7.24,
           "2018 net income and earnings per share amounts exclude the after-tax impact of the adjustments described in (1) and (2), which "
           "decreased net income by $1.510 billion.")
tenk(2018, 0.96, "On February 15, 2019, our Board declared a dividend of $0.96 per share, which is payable on March 12, 2019 to shareowners of "
     "record on February 26, 2019.", (Y18["aop"][0], Y18["apt"][0], Y18["ani"][0]), "the Q4 2018 release", [SQ["Q4 2018"]])
# ── 2019 prints, the FY2019 10-K ──
for q in ("Q1 2019", "Q2 2019", "Q3 2019"):
    d, p = prt(q)
    finish(d)
Y19 = year(2019, "Q4 2019", "the $255 million of transformation strategy costs, the $97 million increase in reserves for legal contingencies "
           "and expenses and the $2.387 billion mark-to-market loss", 7.53,
           "2019 net income and earnings per share amounts exclude the after-tax impact of the adjustments described in (1) and (2), which "
           "decreased net income by $2.103 billion.")
tenk(2019, 1.01, "On February 13, 2020, our Board declared a dividend of $1.01 per share, which is payable on March 10, 2020 to shareowners of "
     "record on February 25, 2020.", (Y19["aop"][0], Y19["apt"][0], Y19["ani"][0]), "the Q4 2019 release", [SQ["Q4 2019"]])
# ── 2020 prints, the FY2020 10-K ──
for q in ("Q1 2020", "Q2 2020", "Q3 2020"):
    d, p = prt(q)
    finish(d)
Y20 = year(2020, "Q4 2020", "the transformation and other costs ($904 million in the release, the UPS Freight goodwill and other asset "
           "impairment charges among them; the FY2020 10-K's impairment is $686 million) and the $6.484 billion mark-to-market loss", 8.23,
           "(1) Transformation & other of $904 million reflects goodwill and other asset impairment charges of $556 million related to the "
           "planned divestiture of UPS Freight, other employee benefits costs of $211 million and other costs of $137 million",
           rel_items="the $904 million of transformation and other costs (the UPS Freight goodwill and other asset impairment charges "
                     "among them) and the $6.484 billion mark-to-market loss")
assert "Adjusted diluted earnings per share was $8.23" in joined(DK[2020])
quote(DK[2020], "Adjusted diluted earnings per share was $8.23 after adjusting for the after-tax impacts of:")
tenk(2020, 1.02, "On February 10, 2021, our Board declared a dividend of $1.02 per share, which is payable on March 10, 2021 to shareowners of "
     "record on February 22, 2021.", (Y20["aop"][0], Y20["apt"][0], Y20["ani"][0]), "the Q4 2020 release", [SQ["Q4 2020"]])
for q in ("Q1 2021", "Q2 2021", "Q3 2021"):
    d, p = prt(q)
    finish(d)

for v in V:
    for k, s in v["eps_sources"].items():
        sp = SOURCES.get(s, old["sources"].get(s))
        assert sp["published"] <= v["published"], (v["published"], k, s)
# a weekly date falls between each Q4 print and its 10-K, so each Q4 print carries its full year (fy_actual)
for q, y in (("Q4 2017", 2017), ("Q4 2018", 2018), ("Q4 2019", 2019), ("Q4 2020", 2020)):
    pq = next(x for x in PR if x["quarter"] == q)
    assert pq["published"] < SOURCES[SK[y]]["published"] and pq.get("fy_actual"), q
# the FY2018 10-K restates 2014-2017 revenue (the accounting standards adopted in 2018, applied retrospectively), and no other
# 10-K of the range restates a year's revenue or diluted shares
assert {k[1] for k in RESTATED_REV} == {2018} and sorted(k[0] for k in RESTATED_REV) == [2014, 2015, 2016, 2017], RESTATED_REV
quote(DK[2018], "This table reflects the impact of the adoption of new accounting standards in 2018. Refer to note 1 to the audited "
      "consolidated financial statements.")
# the Q4 2020 release's GAAP year ($1.64) is revised by the FY2020 10-K ($1.54: the impairment $686 million, not $556 million); the
# adjusted figures the models read are the same in both
quote(DK[2020], "We reported net income of $1.3 billion and diluted earnings per share of $1.54.")

# ── EPS guides: UPS's adjusted diluted EPS guidance for the fiscal year (the releases; the figures exclude the items the company lists,
# as its adjusted EPS does); current-FY EPS is the latest range's midpoint; a reaffirmation in words keeps the last range; a guide
# withdrawn leaves no range for its year ('withdrawn', the SPGI, V and UNH encoding); a statement that no guide is given is text only
# ('none_given') ──
EG = []


def eguide(fy, q, s, lo=None, hi=None, words=False, withdrawn=False, none_given=False):
    acc = REL[q]
    day, _ = pub(acc)
    cands = sorted(glob.glob(os.path.join(SP, "*", acc, "EX-99*.rows.txt")))
    hits = [c for c in cands if norm(s) in joined(c)]
    assert hits, (q, s[:80])
    qt = quote(hits[0], s)
    g = {"fy": fy, "published": day, "source": SQ[q], "doc": f"{q} release", "quote": qt}
    if words:
        g["words"] = True
    elif withdrawn:
        g["withdrawn"] = True
    elif none_given:
        g["none_given"] = True
    else:
        assert f"{lo:.2f}" in qt and f"{hi:.2f}" in qt, (q, lo, hi)
        g["eps_guide"] = [lo, hi]
    EG.append(g)


eguide(2018, "Q4 2017", "UPS expects 2018 adjusted diluted earnings per share to be in a range of $7.03 to $7.37", 7.03, 7.37)
eguide(2018, "Q1 2018", "UPS expects 2018 adjusted diluted earnings per share to be in a range of $7.03 to $7.37.", 7.03, 7.37)
eguide(2018, "Q2 2018", "UPS expects 2018 adjusted diluted earnings per share in a range of $7.03 to $7.37.", 7.03, 7.37)
eguide(2018, "Q3 2018", "UPS expects 2018 adjusted, diluted earnings per share in a range of $7.03 to $7.37.", 7.03, 7.37)
eguide(2019, "Q4 2018", "Adjusted, diluted earnings per share to be in a range of $7.45 to $7.75", 7.45, 7.75)
eguide(2019, "Q1 2019", "The company reaffirms adjusted diluted EPS will be in the range of $7.45 to $7.75.", 7.45, 7.75)
eguide(2019, "Q2 2019", "The company’s full-year adjusted diluted EPS will be in the range of $7.45 to $7.75.", 7.45, 7.75)
eguide(2019, "Q3 2019", "The company reaffirms full-year adjusted diluted EPS in the range of $7.45 to $7.75.", 7.45, 7.75)
eguide(2020, "Q4 2019", "Adjusted, diluted earnings per share are expected to be in a range of $7.76 to $8.06", 7.76, 8.06)
eguide(2020, "Q1 2020", "As a result, the company is withdrawing its previously issued 2020 revenue and diluted earnings per share growth "
       "guidance.", withdrawn=True)
eguide(2020, "Q2 2020", "UPS is not providing revenue and diluted earnings per share guidance due to the uncertainty around the timing and "
       "pace of the economic recovery.", none_given=True)
eguide(2020, "Q3 2020", "UPS is not providing consolidated revenue and diluted earnings per share guidance due to the uncertainty around the "
       "timing and pace of the economic recovery.", none_given=True)
eguide(2021, "Q4 2020", "Given continued economic uncertainty due to the global pandemic, the Company is not providing revenue or diluted "
       "earnings per share guidance.", none_given=True)
eguide(2021, "Q1 2021", "Given continued economic uncertainty, the Company is not providing 2021 revenue or diluted earnings per share "
       "guidance; however, it is re-affirming its full-year capital allocation plans.", none_given=True)
EG.sort(key=lambda g: (g["published"], g["fy"]))

# ── margin guides (new for UPS): a fiscal-year consolidated operating margin in numbers, method r2's guided margin step. The Q2 2021
# release states the margin without a basis; UPS's outlooks had been on an adjusted basis since 2018 (each release to Q4 2019: "The
# company provides guidance on an adjusted (non-GAAP) basis ..."), so it is read against the vintage's FY2020 operating margin
# excluding the listed items, as the Q3 2021 release's adjusted target is ──
MG = []
for q, s, x in (("Q2 2021", "For 2021, the company is projecting consolidated operating margin of approximately 12.7% and return on invested "
                 "capital of approximately 28%.", 12.7),
                ("Q3 2021", "For the full year in 2021, the company is raising its consolidated adjusted operating margin target to "
                 "approximately 13.0% and expects adjusted return on invested capital to be around 29%.", 13.0)):
    qt = quote(D1[q], s)
    assert f"{x:.1f}%" in qt
    MG.append({"fy": 2021, "published": pub(REL[q])[0], "source": SQ[q], "doc": f"{q} release", "quote": qt, "op_margin_pct": x})
quote(D1["Q4 2017"], "The company provides guidance on an adjusted (non-GAAP) basis because it is not possible to predict or provide a "
      "reconciliation reflecting the impact of future pension mark-to-market adjustments or other unanticipated events, which would be "
      "included in reported (GAAP) results and could be material.")

# display only: quarter and multi-year outlooks, outlooks in words
SCONF18 = src("0001090727-18-000035", "UPS 8-K: transformation conference (Item 7.01; press release of September 13, 2018)",
              "display only: the transformation program's incremental adjusted EPS by 2022, no fiscal-year guide")
Q_ONLY = [quote(D1["Q3 2018"], "As previously guided, UPS expects 4Q18 adjusted EPS to increase about 15 percent, despite anticipated currency "
                "headwinds in emerging markets and one less operating day during peak season."),
          quote(path("0001090727-18-000035", "EX-99.1__*.rows.txt"), "The company expects these actions to result in an incremental "
                "increase to adjusted earnings per share in the range of $1.00 to $1.20 by 2022."),
          quote(D1["Q4 2018"], "UPS expects total adjusted operating profit growth in the low-teens with all segments up double-digits."),
          quote(D1["Q1 2019"], "Adjusted EPS is anticipated to be relatively flat to last year driven by planned pension financing costs.")]

# ── assemble ──
for k in ("history_vintages", "prints", "eps_guides"):
    assert all(x["published"] <= "2017-12-31" for x in f[k]), k
assert "margin_guides" not in old
f["sources"] = {**old["sources"], **dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))}
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["margin_guides"] = MG
f["quarter_guides_display"] = old["quarter_guides_display"] + Q_ONLY
f["_doc"] = old["_doc"].replace("gen_ups_1013.py (2010-2013) and gen_ups_1417.py (2014-2017)",
                                "gen_ups_1013.py (2010-2013), gen_ups_1417.py (2014-2017) and gen_ups_1821.py (2018-2021)")
assert "gen_ups_1821.py" in f["_doc"]
assert all(s["published"] <= CUT for s in f["sources"].values())
for k in ("rule_t", "listings", "company_names", "events", "dividends", "price_basis", "guides"):
    assert f[k] == old[k], k
out = A.out or os.path.join(REPO, "retro", "facts", "UPS.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ups_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: +{len(V)} vintages, +{len(PR)} prints, +{len(EG)} EPS guides, +{len(MG)} margin guides, +{len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["adv_pct"], p["intl_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"],
          p["diluted_shares_m"], "fy_actual" if p.get("fy_actual") else "", p["fy_actual"].get("prior_eps", "") if p.get("fy_actual") else "")
for v in V:
    print(v["published"], v["eps_normalized"], v["prev_fy_op_margin"], v["tax_rate"], v["dividend_annual"])
for (yr, y), (a, b) in sorted(RESTATED_REV.items()):
    print("revenue restated", yr, "by the FY", y, "10-K:", a, "->", b)
for g in EG:
    print(g["fy"], g["published"], g["doc"], g.get("eps_guide") or [k for k in ("words", "withdrawn", "none_given") if k in g])
