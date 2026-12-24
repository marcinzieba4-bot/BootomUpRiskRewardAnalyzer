#!/usr/bin/env python3
"""Extend retro/facts/WMB.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wmb.py, gen_wmb_1013.py and gen_wmb_1417.py: each raw figure is read from its own labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The downloads
(keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 107263 <dir>
    python3 retro/tools/edgar.py fetch 107263 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/wmb/gen_wmb_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/WMB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wmb_1821.json

--facts-in is the 2008-2017 sheet gen_wmb_1417.py writes (default: retro/facts/WMB.json, which must then hold 2008-2017 only). What
the batch reads and decides is in retro/README.md, "WMB 2018-2021".

The releases come in three layouts, each read by its own tables:
  A. Q4 2017 to Q4 2018: exhibit 99.1 holds the reconciliation of income to adjusted income (quarterly columns), exhibit 99.2 (the
     analyst package, filed with the 8-K) the consolidated statement of operations (quarterly columns) and the guidance tables;
  B. Q1 2019 to Q3 2021: exhibit 99.1 alone; its statement of operations has the quarter and the year-ago quarter (and the year to
     date from Q2), its reconciliation quarterly columns;
  C. Q4 2019 and Q4 2020: exhibit 99.1's statement of operations has the three years only, so the fourth quarter's revenues,
     operating income and pre-tax income are the year less the nine months the Q3 release prints (both years), the reconciliation
     quarterly columns giving its EPS and diluted shares (the NEM and OKE 'source_10k' reading, the year less the nine months).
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
PREV_CUT = "2017-12-31"
CIK = 107263
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WMB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WMB.json"), encoding="utf-8"))
assert all(s["published"] <= PREV_CUT for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (`n` of them when given); returns (numbers, the row's text).
    The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert START <= day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
m2 = lambda a, b: round(a / b * 100 + 0.0, 2)

# ── prints: the sixteen earnings releases of Q4 2017 to Q3 2021, each against the year-ago quarter as the release shows it. Every one
# is on B4 (WPX Energy discontinued; the Q4 2019 release's $15 million loss from discontinued operations restates no earlier year, and
# the EPS read is from continuing operations), and every EPS is the company's adjusted diluted EPS, the history's measure on B4. The
# releases report no Midstream Gas & Liquids or Exploration & Production segment profit (n/r, scored at BASE) ──
PR, REC, RP, RX = [], [], {}, {}
NEXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)",
        3: "Q4 and full-year print (mid to late February), then the 10-K", 4: "Q1 print (late April or early May)"}
ST_A = r"^Consolidated Statement of (Operations|Income)$"
REC_H = r"^Reconciliation of Income \(Loss\)( from Continuing Operations)? Attributable to The Williams Companies, Inc\. to( Non-GAAP)? Adjusted Income$"
R_REV = r"Total revenues"
R_OI = r"Operating income( \(loss\))?"
R_PTI = r"Income( \(loss\))?( from continuing operations)? before income taxes"
R_TAX = r"(Less: )?Provision( \(benefit\))? for income taxes"
R_DV = r"Cash dividends declared per share"
R_GE = r"Income \(loss\)( from continuing operations)? - diluted earnings \(loss\) per common share( \(\d\))?"
R_ADJ = r"(Adjusted diluted earnings per common share|Adjusted income( from continuing operations)? - diluted earnings per common share)( \(\d\))?"
R_SH = r"Weighted-average shares - diluted \(thousands\)"
NR_MID = ("Midstream Gas & Liquids segment profit n/r: from the Q1 2010 release the Williams Partners segment holds the midstream business "
          "with the gas pipelines, and no release reports Midstream Gas & Liquids segment profit (scored at BASE)")
NR_EP = ("Exploration & Production segment profit n/r: WPX Energy, the former segment, is in discontinued operations from the Q4 2011 "
         "release (spun off 2011-12-31; scored at BASE)")
LAYOUT = {}


def rec(year, eps, gaap, sid, row_txt):
    REC.append({"fy": year, "basis": "B4", "eps": eps, "eps_gaap": gaap, "source": sid, "published": SOURCES[sid]["published"],
                "row": row_txt})


def prt(sid, acc, quarter, fy, q, release, layout):
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when,
                    "title": f"Williams {quarter} results (8-K exhibit 99.1" + (" and the analyst package, exhibit 99.2)" if layout == "A" else ")"),
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": (f"{quarter}: revenues, operating income, income before income taxes, adjusted and GAAP diluted EPS, "
                                 "diluted shares" + (", the quarter's common dividend" if layout == "A" else ""))}
    LAYOUT[quarter] = layout
    n = 5 + q + (1 if q > 1 else 0)          # the reconciliation: the prior year's four quarters and year, then this year's
    c, pr = 5 + q - 1, q - 1
    er, t_er = row(p, R_ADJ, REC_H, n=n)
    eg, t_eg = row(p, R_GE, REC_H, n=n)
    sh, t_s = row(p, R_SH, REC_H, n=n)
    rows = {"eps_adjusted": t_er, "eps_gaap": t_eg, "shares": t_s}
    if layout == "A":
        p2 = path(acc, "EX-99.2__*.rows.txt")
        rv, rows["revenues"] = row(p2, R_REV, ST_A, n=n)
        oi, rows["operating_income"] = row(p2, R_OI, ST_A, n=n)
        pti, rows["pretax"] = row(p2, R_PTI, ST_A, n=n)
        dv, rows["dividend"] = row(p2, R_DV, ST_A, n=n)
        cash, rows["cash"] = row(p2, r"Cash and cash equivalents", r"^Other selected financial data:$|^Selected financial information:$")
        er2, _ = row(p2, R_ADJ, REC_H, n=n)        # the analyst package repeats the reconciliation: the same figures
        assert er2 == er, (quarter, er, er2)
        cur = {"rev": rv[c], "oi": oi[c], "pti": pti[c]}
        pri = {"rev": rv[pr], "oi": oi[pr], "pti": pti[pr]}
        cash_q, dividend = cash[-1], dv[c]
        RX[quarter] = p2
    elif layout == "B":
        k = 2 if q == 1 else 4
        rv, rows["revenues"] = row(p, R_REV, ST_A, n=k)
        oi, rows["operating_income"] = row(p, R_OI, ST_A, n=k)
        pti, rows["pretax"] = row(p, R_PTI, ST_A, n=k)
        cash, rows["cash"] = row(p, r"Cash and cash equivalents", r"^Consolidated Balance Sheet$", n=2)
        cur = {"rev": rv[0], "oi": oi[0], "pti": pti[0]}
        pri = {"rev": rv[1], "oi": oi[1], "pti": pti[1]}
        cash_q, dividend = cash[0], None
        if q == 3:
            RX[quarter] = {"rev": rv, "oi": oi, "pti": pti, "rows": [rows["revenues"], rows["operating_income"], rows["pretax"]]}
    else:                                          # C: the year less the nine months of the Q3 release (both years)
        assert q == 4
        rv, t1 = row(p, R_REV, ST_A, n=3)
        oi, t2 = row(p, R_OI, ST_A, n=3)
        pti, t3 = row(p, R_PTI, ST_A, n=3)
        nine = RX[f"Q3 {fy}"]
        cur = {"rev": rv[0] - nine["rev"][2], "oi": oi[0] - nine["oi"][2], "pti": pti[0] - nine["pti"][2]}
        pri = {"rev": rv[1] - nine["rev"][3], "oi": oi[1] - nine["oi"][3], "pti": pti[1] - nine["pti"][3]}
        rows.update(revenues=f"{t1} less the Q3 {fy} release's nine months: {nine['rows'][0]}",
                    operating_income=f"{t2} less the Q3 {fy} release's nine months: {nine['rows'][1]}",
                    pretax=f"{t3} less the Q3 {fy} release's nine months: {nine['rows'][2]}")
        cash, rows["cash"] = row(p, r"Cash and cash equivalents", r"^Consolidated Balance Sheet$", n=2)
        cash_q, dividend = cash[0], None
    raw = {"rev_m": cur["rev"], "rev_prior_m": pri["rev"], "oi_m": cur["oi"], "oi_prior_m": pri["oi"], "pti_m": cur["pti"],
           "pti_prior_m": pri["pti"], "ep_m": None, "ep_prior_m": None, "mid_m": None, "mid_prior_m": None,
           "eps_q": er[c], "eps_q_prior": er[pr], "eps_gaap_q": eg[c], "eps_gaap_q_prior": eg[pr], "dil_sh_m": round(sh[c] / 1000, 3)}
    if dividend is not None:
        raw["dividend_q"] = dividend
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when, "basis": "B4",
         "eps_measure": "adjusted", "raw": raw, "rows": rows}
    r = raw
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]), "mid_pct": None, "ep_pct": None,
              "opm": m2(r["oi_m"], r["rev_m"]), "opm_bp": round((m2(r["oi_m"], r["rev_m"]) - m2(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": m2(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((m2(r["pti_m"], r["rev_m"]) - m2(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": (f"revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier"
                             + (" (each the year less the nine months, the release printing the years only)" if layout == "C" else "")),
              "mid_note": NR_MID, "ep_note": NR_EP,
              "margin_note": (f"operating income {fm(r['oi_m'])}, income before income taxes {fm(r['pti_m'])} (before the noncontrolling "
                              "interests; the year-ago quarter as the release shows it"
                              + ("; each the year less the nine months)" if layout == "C" else ")")),
              "eps_note": (f"adjusted diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP {fmt(r['eps_gaap_q'])} vs "
                           f"{fmt(r['eps_gaap_q_prior'])})"),
              "cash_note": f"cash and cash equivalents ${cash_q:,.0f}M at the quarter's end (consolidated)",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    RP[quarter] = p
    rec(fy - 1, er[4], eg[4], sid, t_er)
    if q == 4:
        rec(fy, er[9], eg[9], sid, t_er)
    return p


SID = {}
D = {}


def vsrc(key, sid, acc, title, supports, doc):
    src(sid, acc, title, supports)
    SID[key] = sid
    D[key] = path(acc, doc)


prt("WB79", "0000107263-18-000003", "Q4 2017", 2017, 4, "Feb 14", "A")
vsrc("F2017", "WB80", "0000107263-18-000006", "Williams FY2017 10-K", "history vintage FY2017; the 'why'", "10-K__*.rows.txt")
prt("WB81", "0000107263-18-000011", "Q1 2018", 2018, 1, "May 2", "A")
vsrc("R2018", "WB82", "0000107263-18-000015", "Williams 8-K: Items 6, 7, 7A and 8 of the FY2017 10-K recast for ASU 2017-07 and ASU "
     "2016-15 (Item 8.01)", "history vintage FY2017 (recast for the pension cost presentation)", "EX-99.1__*.rows.txt")
prt("WB83", "0000107263-18-000022", "Q2 2018", 2018, 2, "Aug 1", "A")
prt("WB84", "0000107263-18-000028", "Q3 2018", 2018, 3, "Oct 31", "A")
prt("WB85", "0000107263-19-000003", "Q4 2018", 2018, 4, "Feb 13", "A")
vsrc("F2018", "WB86", "0000107263-19-000007", "Williams FY2018 10-K", "history vintage FY2018; the 'why'", "10-K__*.rows.txt")
prt("WB87", "0000107263-19-000012", "Q1 2019", 2019, 1, "May 1", "B")
prt("WB88", "0000107263-19-000022", "Q2 2019", 2019, 2, "Jul 31", "B")
prt("WB89", "0000107263-19-000028", "Q3 2019", 2019, 3, "Oct 30", "B")
prt("WB90", "0000107263-20-000002", "Q4 2019", 2019, 4, "Feb 19", "C")
vsrc("F2019", "WB91", "0000107263-20-000005", "Williams FY2019 10-K", "history vintage FY2019; the 'why'", "10-K__*.rows.txt")
prt("WB92", "0000107263-20-000015", "Q1 2020", 2020, 1, "May 4", "B")
vsrc("R2020", "WB93", "0000107263-20-000018", "Williams 8-K: Items 6, 7, 7A and 8 of the FY2019 10-K recast for the segment change "
     "(Item 8.01)", "history vintage FY2019 (recast for the segment change)", "EX-99.1__*.rows.txt")
prt("WB94", "0000107263-20-000025", "Q2 2020", 2020, 2, "Aug 3", "B")
prt("WB95", "0000107263-20-000033", "Q3 2020", 2020, 3, "Nov 2", "B")
prt("WB96", "0000107263-21-000004", "Q4 2020", 2020, 4, "Feb 22", "C")
vsrc("F2020", "WB97", "0000107263-21-000006", "Williams FY2020 10-K", "history vintage FY2020; the 'why'", "10-K__*.rows.txt")
prt("WB98", "0000107263-21-000011", "Q1 2021", 2021, 1, "May 3", "B")
prt("WB99", "0000107263-21-000019", "Q2 2021", 2021, 2, "Aug 2", "B")
prt("WB100", "0000107263-21-000026", "Q3 2021", 2021, 3, "Nov 1", "B")
pubs = [s["published"] for s in SOURCES.values()]
assert pubs == sorted(pubs), "sources out of publication order"
for p in PR:                                # every release of the range after the close
    assert "after the close" in p["release_time"], (p["quarter"], p["release_time"])
# the Q4 derivation reproduces the year-ago fourth quarter the earlier layout printed (Q4 2018 from the Q4 2019 release's years)
_q418 = next(p for p in PR if p["quarter"] == "Q4 2018")["raw"]
_q419 = next(p for p in PR if p["quarter"] == "Q4 2019")["raw"]
assert (_q419["rev_prior_m"], _q419["oi_prior_m"], _q419["pti_prior_m"]) == (_q418["rev_m"], _q418["oi_m"], _q418["pti_m"]), (_q418, _q419)
_q420 = next(p for p in PR if p["quarter"] == "Q4 2020")["raw"]
assert (_q420["rev_prior_m"], _q420["oi_prior_m"], _q420["pti_prior_m"]) == (_q419["rev_m"], _q419["oi_m"], _q419["pti_m"]), (_q419, _q420)
# the history's measure in the releases' own words
Q_ADJ = {q: quote(RP[q], "Adjusted EBITDA further excludes items of income or loss that we characterize as unrepresentative of our "
                  "ongoing operations.") for q in ("Q4 2017", "Q4 2018", "Q4 2019", "Q4 2020", "Q3 2021")}
Q_ADJ["Q4 2020 income"] = quote(RP["Q4 2020"], "Such items are excluded from net income to determine adjusted income.")
# the adjusted EPS of a year is the same in every release that prints it (no recast in the range), and equals the earlier sheet's
for y in sorted({r["fy"] for r in REC}):
    vals = {r["eps"] for r in REC if r["fy"] == y}
    assert len(vals) == 1, (y, vals)
assert {r["fy"]: r["eps"] for r in REC} == {2016: 0.6, 2017: 0.63, 2018: 0.79, 2019: 0.99, 2020: 1.1}, {r["fy"]: r["eps"] for r in REC}
assert [r for r in old["recurring_eps"] if r["fy"] == 2016][-1]["eps"] == 0.6

# ── vintages: each year from the latest filing that reports it; the ten fiscal years to the latest one ──
I6 = r"^Item 6\. (\| )?Selected Financial Data$"
ST = r"^Consolidated Statement of Operations$"
CF = r"^Consolidated Statement of Cash Flows$"


def item6(key):
    p = D[key]
    rv, t1 = row(p, r"Revenues ?(\(1\))?", I6, n=5)
    inc, t2 = row(p, r"(Net )?[Ii]ncome \(loss\) from continuing operations ?(\(\d\))?", I6, after=r"^Amounts attributable to The Williams Companies", n=5)
    k6 = next(i for i, l in enumerate(lines(p)) if re.search(I6, l))
    if any(l.startswith("Diluted income (loss) from continuing operations per common share") for l in lines(p)[k6:k6 + 20]):
        eps, t3 = row(p, r"Diluted income \(loss\) from continuing operations per common share", I6, n=5)
    else:
        eps, t3 = row(p, r"(Net )?[Ii]ncome \(loss\) from continuing operations ?(\(\d\))?", I6, after=r"^Diluted earnings \(loss\) per common share", n=5)
    return rv, inc, eps, [t1, t2, t3]


def stmt_rows(key):
    p = D[key]
    rv, t1 = row(p, R_REV, ST)
    oi, t2 = row(p, r"(Total operating income( \(loss\))?|Operating income( \(loss\))?)", ST)
    pti, t3 = row(p, R_PTI, ST)
    tax, t4 = row(p, R_TAX, ST)
    eps, t8 = row(p, r"(Income \(loss\) from continuing operations|Net income \(loss\))", ST, after=r"^Diluted earnings \(loss\) per common share")
    sh, t5 = row(p, r"Weighted-average shares \(thousands\)", ST, after=r"^Diluted earnings \(loss\) per common share")
    cfo, t6 = row(p, r"Net cash provided( \(used\))? by operating activities", CF)
    cx, t7 = row(p, r"Capital expenditures ?(\*|\(1\))?", CF)
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "eps": eps, "sh": sh, "cfo": cfo, "capex": [abs(x) for x in cx],
            "rows": [t1, t2, t3, t4, t8, t5, t6, t7]}


SEGS = {"WilliamsPartners": "Williams Partners", "NortheastG&P": "Northeast G&P", "Atlantic-Gulf": "Atlantic-Gulf", "West": "West",
        "Transmission&GulfofMexico": "Transmission & Gulf of Mexico", "Other": "Other"}


def groups(key, fy):
    """Segment revenues: the segment note's reconciliation table ('Total revenues' rows of the latest two year blocks, under the
    header that names the segments; Other and eliminations left out)."""
    p = D[key]
    ls = lines(p)
    k = next(i for i, l in enumerate(ls) if l.startswith("The following table reflects the reconciliation of Segment revenues"))
    hdr = ls[k + 1]
    names = [SEGS[re.sub(r" \(\d\)$", "", c).replace(" ", "")] for c in cells_of(hdr) if c not in ("Eliminations", "Total")]
    blk = lambda y: next(i for i in range(k, len(ls)) if ls[i].strip() == str(y) and ls[i + 1].startswith("Segment revenues"))
    n = len(names) + 2
    cur, t1 = row(p, r"Total revenues", start=blk(fy), n=n)
    pri, t2 = row(p, r"Total revenues", start=blk(fy - 1), n=n)
    CHECK[p].append(hdr)
    out = [[nm, round(cur[i] / 1000, 3), pct1(pri[i], cur[i]) if pri[i] else None] for i, nm in enumerate(names) if nm != "Other" and cur[i]]
    return out, [hdr, t1, t2]


NORM = ("diluted EPS from continuing operations, each year from the latest filing that reports it, at the company's recurring or adjusted "
        "EPS (income from continuing operations excluding the items it lists as nonrecurring or unrepresentative of ongoing operations) "
        "where a filing on the vintage's basis prints it (the ACN rule), GAAP otherwise; the company's figures 'after' or 'including' "
        "mark-to-market adjustments also remove the recurring mark-to-market effect of its derivatives, so they are not used (the NEE and "
        "PEP 2008 core rule); a year that is a loss on the vintage's basis is excluded (the MU and NEM rule)")
LBL = {"F2017": "the FY2017 10-K", "R2018": "the 8-K of 2018-05-03", "F2018": "the FY2018 10-K", "F2019": "the FY2019 10-K",
       "R2020": "the 8-K of 2020-05-04", "F2020": "the FY2020 10-K"}
TENK = {"R2018": "F2017", "R2020": "F2019"}     # a recast 8-K re-files Items 6-8 only: the 10-K's own words
ABSENT = ("cyclical", "cloud", "e-commerce", "streaming", "electric vehicle", "electrification", "crypto", "bitcoin", "blockchain",
          "digital currenc")


def theme_quotes(key):
    """The 10-K's words the live themes are read on (text only): its greenhouse gas risk factor, the reserves its systems connect (its
    producers', never its own); and the words no FY2017-FY2020 10-K uses (asserted): cyclical, cloud, e-commerce, streaming, electric
    vehicles, crypto."""
    p = D[TENK.get(key, key)]
    lo = joined(p).lower()
    for w in ABSENT:
        assert w not in lo, (key, w)
    tq = {"ENERGY_TRANSITION_ghg": quote(p, next(s for s in (
        "In addition, climate change regulations and the costs associated with the regulation of emissions of greenhouse gases (GHGs) "
        "have the potential to affect our business.",
        "In addition, climate change regulations and the costs associated with the regulation of emissions of greenhouse gases have the "
        "potential to affect our business.",
        "In addition, climate change regulations and the costs that may be associated with such regulations and with the regulation of "
        "emissions of GHGs have the potential to affect our business.") if norm(s) in joined(p))),
          "ENERGY_TRANSITION_reserves": quote(p, "We do not obtain independent evaluations of natural gas reserves connected to our "
                                                 "systems and processing facilities."),
          "absent_words": ("no 10-K of FY2017-FY" + {"F2017": "2017", "R2018": "2017", "F2018": "2018", "F2019": "2019", "R2020": "2019",
                                                    "F2020": "2020"}[key]
                           + " uses the words cloud, e-commerce, streaming, electric vehicle, electrification, crypto, bitcoin, "
                             "blockchain or digital currency")}
    return tq


def why(key, lead, price):
    q = [quote(D[TENK.get(key, key)], lead), quote(D[TENK.get(key, key)], price)]
    label = {"F2017": "FY2017 10-K", "R2018": "FY2017 10-K, as the 8-K of 2018-05-03 recasts it", "F2018": "FY2018 10-K",
             "F2019": "FY2019 10-K", "R2020": "FY2019 10-K, as the 8-K of 2020-05-04 recasts it", "F2020": "FY2020 10-K"}[key]
    last = {"F2017": 2017, "R2018": 2017, "F2018": 2018, "F2019": 2019, "R2020": 2019, "F2020": 2020}[key]
    return " ".join(f"'{x}'" for x in q) + (f" (the {label}'s own words; no Williams 10-K of FY2006-FY{last} uses the word cyclical, "
                                            "so DURABLE, the MU rule)")


OLDV = f["history_vintages"]
VV = []
OLDREC = [dict(r) for r in f["recurring_eps"]]


def vintage(key, fy, lead, price, kind_text, business_line, stmt_only=False):
    pubd = SOURCES[SID[key]]["published"]
    st = stmt_rows(key)
    if stmt_only:                   # (FY2020) no Item 6: the statement's three years, the earlier years carried
        years = [fy, fy - 1, fy - 2]
        gaap, rev = dict(zip(years, st["eps"])), dict(zip(years, st["rev"]))
        t6 = []
    else:
        rv6, inc6, eps6, t6 = item6(key)
        years = list(range(fy, fy - 5, -1))
        gaap, rev = dict(zip(years, eps6)), dict(zip(years, rv6))
        for y, a, b in zip(years, st["eps"], eps6):    # the statement's three years equal Item 6's
            assert a == b, (key, y, a, b)
    prev = VV[-1]["out"] if VV else OLDV[-1]
    eps, src_ = {}, {}
    for y in years:
        same = [r for r in REC + OLDREC if r["fy"] == y and r["basis"] == "B4" and r["published"] <= pubd]
        if same:
            r = max(same, key=lambda r: r["published"])
            assert r["eps_gaap"] == gaap[y], (key, y, "the adjusted figure's GAAP twin must equal the vintage's", r["eps_gaap"], gaap[y])
            eps[y], src_[y] = r["eps"], r["source"]
        else:
            assert gaap[y] > 0, (key, y)
            eps[y], src_[y] = gaap[y], SID[key]
    pe = {int(k): v for k, v in prev["eps_normalized"].items()}
    for y in sorted(pe):                           # earlier years from the latest earlier vintage, the ten fiscal years to the latest
        if y not in years and y >= max(2005, fy - 9):
            eps[y], src_[y] = pe[y], prev["eps_sources"][str(y)]
            gaap[y] = prev["eps_gaap"][str(y)]
    sh, sh_src = {}, {}
    for y, val in zip((fy, fy - 1, fy - 2), st["sh"]):
        sh[y], sh_src[y] = round(val / 1000, 3), SID[key]
    for y in [int(k) for k in prev["diluted_shares_m"]]:
        if y not in sh and y >= max(2005, fy - 9):
            sh[y], sh_src[y] = prev["diluted_shares_m"][str(y)], prev["shares_sources"][str(y)]
    revs, rsrc = {y: round(rev[y] / 1000, 6) for y in years}, {y: SID[key] for y in years}
    for y in [int(k) for k in prev["revenue_usd_b"]]:
        if y not in revs and y >= max(2005, fy - 9):
            revs[y], rsrc[y] = prev["revenue_usd_b"][str(y)], prev["revenue_sources"][str(y)]
    gr, grows = groups(key, fy)
    kept = sorted(y for y in eps if y >= max(2005, fy - 9))
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    out = {
        "published": pubd, "basis": "B4",
        "sources": sorted({SID[key]} | set(src_.values()) | set(sh_src.values()) | set(rsrc.values()), key=lambda s: -int(s[2:])),
        "company": "The Williams Companies, Inc.", "exchange": "NYSE", "symbol": "WMB", "business_line": business_line,
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in kept},
        "eps_normalized": {str(y): eps[y] for y in kept}, "eps_gaap": {str(y): gaap[y] for y in kept},
        "eps_sources": {str(y): src_[y] for y in kept}, "eps_excluded": {}, "eps_first_excluded": {},
        "revenue_usd_b": {str(y): revs[y] for y in kept}, "revenue_sources": {str(y): rsrc[y] for y in kept},
        "diluted_shares_m": {str(y): sh[y] for y in kept if y in sh}, "shares_sources": {str(y): sh_src[y] for y in kept if y in sh},
        "shares_note": "diluted weighted-average shares, millions (each statement of income or operations)",
        "normalization": NORM, "pe_window_start": "2005-01-01",
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${st['oi'][0]:,.1f}M / total revenues ${st['rev'][0]:,.1f}M "
                                   f"({LBL[key]}), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": (f"FY{fy % 100:02d} income before income taxes ${st['pti'][0]:,.1f}M / revenues ${st['rev'][0]:,.1f}M "
                              "(before the noncontrolling interests), so the check overstates Williams' own EPS"),
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes ${st['tax'][0]:,.1f}M / pre-tax income ${st['pti'][0]:,.1f}M",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.1f}M less capital expenditures ${st['capex'][0]:,.1f}M "
                     "(consolidated" + (", Williams Partners included)" if fy <= 2017 else ")")),
        "cash_return_text": f"no purchases of treasury stock in {fy} (the statement of cash flows)",
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the segment note; Other and eliminations left out)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "DURABLE", "kind_text": kind_text,
        "why": why(key, lead, price), "theme_quotes": theme_quotes(key), "rows": t6 + grows + st["rows"],
    }
    if stmt_only:
        out["statement_years"] = (f"{LBL[key]} has no Item 6 (Selected Financial Data), so {fy - 2}-{fy} come from its statement of "
                                  f"operations and the earlier years are carried from the latest earlier vintage")
    assert not re.search(r"Purchase of treasury stock|Purchases of treasury stock|Repurchase of common stock", " ".join(lines(D[key]))), key
    VV.append({"key": key, "out": out})
    return out


L17 = ("We are an energy infrastructure company focused on connecting North America’s significant hydrocarbon resource plays to growing "
       "markets for natural gas and NGLs.")
L18 = ("We are an energy infrastructure company focused on connecting North America’s significant hydrocarbon resource plays to growing "
       "markets for natural gas and NGLs through our gas pipeline and midstream business.")
P17 = ("Prices for natural gas, NGLs, oil, and other commodities, are volatile and this volatility has and could continue to adversely "
       "affect our financial results, cash flows, access to capital, and ability to maintain our existing businesses.")
P20 = ("Prices for natural gas, NGLs, oil, and other commodities, are volatile and this volatility has and could continue to adversely "
       "affect our financial condition, results of operations, cash flows, access to capital, and ability to maintain or grow our "
       "businesses.")
K_INF = "An energy infrastructure company: interstate gas pipelines, gathering and processing, NGLs and olefins"
BL17 = ("interstate gas pipelines, gathering and processing, NGLs and olefins, mostly through Williams Partners L.P. (consolidated, Williams "
        "its general partner)")
BL18 = ("interstate gas pipelines (Transco, Northwest Pipeline), gathering and processing; Williams Partners L.P. merged into Williams on "
        "2018-08-10")
V = []
V.append(vintage("F2017", 2017, L17, P17, K_INF, BL17))
V.append(vintage("R2018", 2017, L17, P17, K_INF, BL17))
V.append(vintage("F2018", 2018, L18, P17, K_INF, BL18))
V.append(vintage("F2019", 2019, L18, P17, K_INF, BL18))
V.append(vintage("R2020", 2019, L18, P17, K_INF, BL18))
V.append(vintage("F2020", 2020, L18, P20, K_INF, BL18, stmt_only=True))
# the recasts: ASU 2017-07 moves the other components of net benefit cost out of operating income (the operating margin moves); the
# 2020 segment change moves Northwest Pipeline between segments: every other consolidated figure the models read equals the 10-K's
for a, b, moved in ((0, 1, {"prev_fy_op_margin", "fcf_b"}), (3, 4, set())):
    for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "prev_fy_op_margin", "check_pretax_margin", "tax_rate",
              "prev_fy_sales_growth", "fcf_b"):
        if k in moved:
            continue
        assert V[a][k] == V[b][k], (a, b, k, V[a][k], V[b][k])
assert V[0]["prev_fy_op_margin"] != V[1]["prev_fy_op_margin"], "ASU 2017-07 moves the FY2017 operating margin"
assert V[0]["fcf_b"] != V[1]["fcf_b"], "ASU 2016-15 moves the FY2017 operating cash flow"
Q_ASU = quote(path("0000107263-18-000015", "8-K__*.rows.txt"),
              "The following items of our Annual Report on Form 10-K for the year ended December 31, 2017, have been recast to reflect "
              "the previously described implementations of ASU 2017-07 and ASU 2016-15 and are filed as exhibits to this Current Report "
              "on Form 8-K and incorporated herein by reference:")
Q_SEG = quote(path("0000107263-20-000018", "8-K__*.rows.txt"),
              "All segment disclosures have been recast for this segment change.")
V[1]["recast_note"] = Q_ASU
V[4]["recast_note"] = Q_SEG

# ── a Q4 print's full year extends the history from its release until the 10-K: a weekly date falls between each Q4 release and its
# 10-K (2018-02-15, 2019-02-14, 2020-02-20, 2021-02-23); the release's year columns (layout A: quarterly columns, the year in the tenth;
# layout C: the statement's years) ──
for q, key in (("Q4 2017", "F2017"), ("Q4 2018", "F2018"), ("Q4 2019", "F2019"), ("Q4 2020", "F2020")):
    pp = next(x for x in PR if x["quarter"] == q)
    p = RP[q]
    days = [d for d in TDAYS if pp["published"] <= d < SOURCES[SID[key]]["published"]]
    assert days, (q, "no trading day between the Q4 print and its 10-K")
    er, t6 = row(p, R_ADJ, REC_H, n=10)
    eg, t7 = row(p, R_GE, REC_H, n=10)
    if LAYOUT[q] == "A":
        p2 = RX[q]
        rv, t1 = row(p2, R_REV, ST_A, n=10)
        oi, t2 = row(p2, R_OI, ST_A, n=10)
        pti, t3 = row(p2, R_PTI, ST_A, n=10)
        tax, t4 = row(p2, R_TAX, ST_A, n=10)
        ssh, t5 = row(p2, r"Weighted-average number of shares \(thousands\)", ST_A, after=r"^Diluted earnings \(loss\) per common share", n=10)
        Y, Y1 = 9, 4
    else:
        rv, t1 = row(p, R_REV, ST_A, n=3)
        oi, t2 = row(p, R_OI, ST_A, n=3)
        pti, t3 = row(p, R_PTI, ST_A, n=3)
        tax, t4 = row(p, R_TAX, ST_A, n=3)
        ssh, t5 = row(p, r"Weighted-average shares \(thousands\)", ST_A, after=r"^Diluted earnings \(loss\) per common share", n=3)
        Y, Y1 = 0, 1
    fy = pp["fy"]
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": er[9], "eps_gaap": eg[9], "revenue_usd_b": round(rv[Y] / 1000, 6),
        "diluted_shares_m": round(ssh[Y] / 1000, 3), "margin": m(oi[Y], rv[Y]),
        "margin_note": f"FY{fy % 100:02d} operating income {fm(oi[Y])} / revenues ${rv[Y]:,.0f}M (the {q} release)",
        "pretax_margin": m(pti[Y], rv[Y]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes {fm(pti[Y])} / revenues ${rv[Y]:,.0f}M (the {q} release)",
        "tax_rate": round(tax[Y] / pti[Y], 4),
        "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes {fm(tax[Y])} / pre-tax income {fm(pti[Y])} (the {q} release)",
        "sales_growth": pct1(rv[Y1], rv[Y]), "rows": [t1, t2, t3, t4, t5, t6, t7],
        "note": (f"the {q} release's full year, used until the year's 10-K is public; EPS the company's adjusted diluted EPS "
                 f"${er[9]:.2f} (GAAP {fmt(eg[9])}); the release prints no cash flow statement for the year read here, so free cash flow "
                 "stays the vintage's; diluted shares the statement's (the reconciliation's adjusted count differs where the year is a GAAP loss)")}
assert [x["fy_actual"]["eps"] for x in PR if "fy_actual" in x] == [0.63, 0.79, 0.99, 1.1]
assert [x["fy_actual"]["eps_gaap"] for x in PR if "fy_actual" in x] == [2.62, -0.16, 0.71, 0.17]
for x in [x for x in PR if "fy_actual" in x]:       # the release's year equals its 10-K's (revenues, GAAP EPS, diluted shares)
    v = next(v for v in V if v["fy_label"] == x["fy_actual"]["fy_label"])
    y = str(x["fy"])
    assert (v["revenue_usd_b"][y], v["eps_gaap"][y], v["diluted_shares_m"][y]) == \
        (x["fy_actual"]["revenue_usd_b"], x["fy_actual"]["eps_gaap"], x["fy_actual"]["diluted_shares_m"]), (x["quarter"], v["fy_label"], (v["revenue_usd_b"][y], v["eps_gaap"][y], v["diluted_shares_m"][y]), x["fy_actual"]["revenue_usd_b"], x["fy_actual"]["eps_gaap"], x["fy_actual"]["diluted_shares_m"])

# ── EPS guides on the history's measure ('eps_guides', midpoint): the guidance reconciliations' 'Adjusted diluted earnings per common
# share' (2019: the Q2 and Q3 2018 analyst packages' midpoint alone, then the Q4 2018 package's and each 2019 release's range; 2020: the
# Q4 2019 to Q3 2020 releases'; 2021: the Q4 2020 to Q3 2021 releases'); no filing gives a 2018 EPS figure (the Q4 2017 and Q1 2018
# releases guide Williams Partners' measures and Williams' dividend growth and coverage, and the Analyst Day guidance of 2018-05-17 was
# not filed) ──
EG = []
GQ = [("Q2 2018", "WB83", 2019, "x", "Adjusted diluted earnings per common share | 0.89"),
      ("Q3 2018", "WB84", 2019, "x", "Adjusted diluted earnings per common share | 0.89"),
      ("Q4 2018", "WB85", 2019, "x", "Adjusted diluted earnings per common share | 0.77 | 0.89 | 1.01"),
      ("Q1 2019", "WB87", 2019, "", "Adjusted diluted earnings per common share | 0.83 | 0.95 | 1.07"),
      ("Q2 2019", "WB88", 2019, "", "Adjusted diluted earnings per common share | 0.83 | 0.95 | 1.07"),
      ("Q3 2019", "WB89", 2019, "", "Adjusted diluted earnings per common share | 0.83 | 0.95 | 1.07"),
      ("Q4 2019", "WB90", 2020, "", "Adjusted diluted earnings per common share | 0.95 | 1.08 | 1.20"),
      ("Q1 2020", "WB92", 2020, "", "Adjusted diluted earnings per common share | 0.95 | 1.08 | 1.20"),
      ("Q2 2020", "WB94", 2020, "", "Adjusted diluted earnings per common share | 0.95 | 1.08 | 1.20"),
      ("Q3 2020", "WB95", 2020, "", "Adjusted diluted earnings per common share | 0.95 | 1.08 | 1.20"),
      ("Q4 2020", "WB96", 2021, "", "Adjusted diluted earnings per common share | 0.99 | 1.11 | 1.23"),
      ("Q1 2021", "WB98", 2021, "", "Adjusted diluted earnings per common share | 1.09 | 1.17 | 1.25"),
      ("Q2 2021", "WB99", 2021, "", "Adjusted diluted earnings per common share | 1.09 | 1.17 | 1.25"),
      ("Q3 2021", "WB100", 2021, "", "Adjusted diluted earnings per common share | 1.24 | 1.26 | 1.28")]
HDR = {2019: r"^2019 Guidance$|^2019$", 2020: r"^2020 Guidance$", 2021: r"^2021 Guidance$"}
for q, sid, y, pkg, rw in GQ:
    p = RX[q] if pkg else RP[q]
    qt = quote(p, rw)
    vals = [num(c) for c in cells_of(rw)[1:]]
    lo, hi = (vals[0], vals[0]) if len(vals) == 1 else (vals[0], vals[2])
    assert len(vals) == 1 or abs((lo + hi) / 2 - vals[1]) <= 0.0051, (q, vals)     # the table rounds its midpoint (1.075 as 1.08)
    # the row sits in its year's guidance reconciliation: a 'NNNN Guidance' heading (or the year over 'Guidance') above it, after the
    # 'Reconciliation of ... Adjusted Income' title
    ls = lines(p)
    k = max(i for i, l in enumerate(ls) if l == rw)
    j = max(i for i in range(k) if re.search(r"^Reconciliation of .*Adjusted Income", ls[i]))
    assert any(re.search(HDR[y], ls[i]) for i in range(j, k)), (q, y)
    assert not any(re.search(r"^20\d\d Guidance$", ls[i]) and not re.search(HDR[y], ls[i]) for i in range(j, k)), (q, y)
    bq = quote(p, "Adjusted EBITDA further excludes items of income or loss that we characterize as unrepresentative of our ongoing "
                  "operations.") if not pkg else quote(RP[q], "Adjusted EBITDA further excludes items of income or loss that we "
                                                              "characterize as unrepresentative of our ongoing operations.")
    EG.append({"fy": y, "published": SOURCES[sid]["published"], "source": sid,
               "doc": f"{q} analyst package" if pkg else f"{q} release", "eps_guide": [lo, hi], "basis": "B4", "quote": qt,
               "basis_quote": bq, "label": "Adjusted diluted earnings per common share"})
# the Q1 2019 release's summary table restates the range and the prior one ('Prior Guidance: $0.77 to $1.01')
Q_PRIOR = quote(RP["Q1 2019"], "Adjusted EPS | $0.83 - $1.07 (2)")
Q_PRIOR2 = quote(RP["Q1 2019"], "(2) Prior Guidance: $0.77 to $1.01")
# no 2018 EPS figure in any filing of the range: no guidance reconciliation row for 2018, and the Q4 2017 release's Williams guidance
# is its dividend growth and coverage
Q_18 = quote(RP["Q4 2017"], "For Williams, the above-described 2018 guidance for Williams Partners will support 10 to 15 percent dividend "
             "growth and at least 1.35x dividend-coverage ratio.")
Q_18b = quote(RP["Q1 2018"], "Williams' guidance remains unchanged.")
for q in ("Q4 2017", "Q1 2018", "Q2 2018", "Q3 2018"):
    for p in (RP[q], RX[q]):
        assert "2018 Guidance Midpoint" not in joined(p) or q in ("Q2 2018", "Q3 2018"), q
# the words that keep 2020's range standing through COVID-19 (no filing withdraws it; the reconciliation keeps the numbers)
Q_20 = {q: quote(RP[q], s) for q, s in (
    ("Q1 2020", "As stated during Williams' investor update call on March 25, the company continues to expect 2020 Adjusted EBITDA toward "
                "the lower end of its previously stated range of between $4.95 billion and $5.25 billion."),
    ("Q3 2020", "The company continues to expect 2020 Adjusted EBITDA in the lower half of its guidance range of between $4.95 billion "
                "and $5.25 billion."))}
assert all("withdraw" not in joined(RP[q]).lower() and "suspend" not in joined(RP[q]).lower()
           for q in ("Q1 2020", "Q2 2020", "Q3 2020")), "a 2020 release withdraws or suspends guidance"

# ── dividends: the quarterly rate in force from the first filing that states it: each layout-A release's statement row (the quarter's
# 'Cash dividends declared per share'), and each 10-K's sentence on the regular quarterly dividend its board approved before it was filed
# (the 2019-2021 releases print no dividend per share but the year's guided total, a plan) ──
DV = [{"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
       "note": f"${p['raw']['dividend_q']:g} a quarter, ${p['raw']['dividend_q'] * 4:.2f} a year: the {p['quarter']} release's "
               f"'{p['rows']['dividend'].split(' |')[0]}' for the quarter"} for p in PR if "dividend_q" in p["raw"]]
for key, s in (("F2017", "On February 21, 2018, our board of directors approved a regular quarterly dividend of $0.34 per share payable "
                         "on March 26, 2018."),
               ("F2018", "On February 20, 2019, our board of directors approved a regular quarterly dividend of $0.38 per share payable "
                         "on March 25, 2019."),
               ("F2019", "On January 28, 2020, our board of directors approved a regular quarterly dividend of $0.40 per share payable "
                         "on March 30, 2020."),
               ("F2020", "On January 26, 2021, our board of directors approved a regular quarterly dividend of $0.41 per share payable "
                         "on March 29, 2021.")):
    qd = float(re.search(r"dividend of \$(\d\.\d\d) per share", s).group(1))
    DV.append({"published": SOURCES[SID[key]]["published"], "quarterly": qd, "source": SID[key],
               "note": f"${qd:g} a quarter, ${qd * 4:.2f} a year: the {LBL[key][4:]}'s '{quote(D[key], s)}'"})
DV.sort(key=lambda x: x["published"])
assert [d["quarterly"] for d in DV] == [0.3, 0.34, 0.34, 0.34, 0.34, 0.34, 0.38, 0.4, 0.41], [d["quarterly"] for d in DV]

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "recurring_eps", "eps_guides", "display_guides", "dividends"):
    assert all(x["published"] <= PREV_CUT for x in old[k]), k
assert not [y for y in f["distributions"] if y["effective"] > PREV_CUT]
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["recurring_eps"] = sorted(old["recurring_eps"] + REC, key=lambda r: (r["published"], r["fy"]))
f["eps_guides"] = sorted(old["eps_guides"] + EG, key=lambda g: (g["published"], g["fy"]))
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("and gen_wmb_1417.py (2014-2017) from", "gen_wmb_1417.py (2014-2017) and gen_wmb_1821.py (2018-2021) from")
assert f["_doc"] != old["_doc"], old["_doc"]
for k, v in old.items():                     # every earlier fact unchanged
    if k == "sources":
        assert all(f[k][s] == v[s] for s in v), k
    elif k in ("_doc",):
        continue
    elif isinstance(v, list):
        assert f[k][:len(v)] == v or [x for x in f[k] if x["published"] <= PREV_CUT] == v, k
    else:
        assert f[k] == v, k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "WMB.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wmb_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DV)} dividends, {len(SOURCES)} new sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
