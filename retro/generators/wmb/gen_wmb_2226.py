#!/usr/bin/env python3
"""Extend retro/facts/WMB.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_wmb.py, gen_wmb_1013.py, gen_wmb_1417.py and gen_wmb_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are read,
and one earlier one: the Q3 2021 release (WB100, already in the sheet), whose nine months the Q4 2021 quarter is derived from. The
downloads (keep them outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 107263 <dir>
    python3 retro/tools/edgar.py fetch 107263 <dir> --from 2022-01-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 107263 <dir> --from 2021-11-01 --to 2021-11-01 --forms 8-K

    python3 -I retro/generators/wmb/gen_wmb_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/WMB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wmb_2226.json

--facts-in is the 2008-2021 sheet gen_wmb_1821.py writes (default: retro/facts/WMB.json, which must then hold 2008-2021 only). What
the batch reads and decides is in retro/README.md, "WMB 2022-2026".

The releases come in two layouts, each read by its own tables (exhibit 99.1 alone throughout):
  B. Q1 to Q3 of each year: the statement of income has the quarter and the year-ago quarter (and the year to date from Q2), the
     reconciliation of income to adjusted income quarterly columns (the prior year's four quarters and year, then this year's);
  C. Q4 of each year: the statement of income has the three years only, so the fourth quarter's revenues, operating income and
     pre-tax income are the year less the nine months the Q3 release prints (both years; the 2018-2021 reading), the reconciliation's
     quarterly columns giving its EPS and diluted shares.
Share counts are in thousands to the Q2 2025 release and in millions from the Q3 2025 release (and in the FY2025 10-K): each read by
its own label.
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
START, CUT = "2022-01-01", "2026-11-27"
PREV_CUT = "2021-12-31"
CIK = 107263
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WMB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WMB.json"), encoding="utf-8"))
assert all(s["published"] <= PREV_CUT for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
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


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (`n` of them when given); returns (numbers, the row's text).
    The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls) if stop is None else min(len(ls), i + stop)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


def pub(acc, lo=START):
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
    assert lo <= day <= CUT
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

# ── prints: the twenty earnings releases of Q4 2021 to Q3 2026, each against the year-ago quarter as the release shows it. Every one is
# on B4 (WPX Energy discontinued; the 2023 loss from discontinued operations, litigation-related charges of former operations, restates no
# earlier year, and the EPS read is from continuing operations from the Q2 2023 release, as its reconciliation labels it), and every EPS
# is the company's adjusted diluted EPS, the history's measure on B4. The releases report no Midstream Gas & Liquids or Exploration &
# Production segment profit (n/r, scored at BASE) ──
PR, REC, RP, RX = [], [], {}, {}
NEXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)",
        3: "Q4 and full-year print (mid February), then the 10-K", 4: "Q1 print (early May)"}
ST_A = r"^Consolidated Statement of (Operations|Income)$"
REC_H = r"^Reconciliation of Income \(Loss\)( from Continuing Operations)? Attributable to The Williams Companies, Inc\. to( Non-GAAP)? Adjusted Income$"
R_REV = r"Total revenues"
R_OI = r"Operating income( \(loss\))?"
R_PTI = r"Income( \(loss\))?( from continuing operations)? before income taxes"
R_TAX = r"(Less: )?Provision( \(benefit\))? for income taxes"
R_GE = r"Income \(loss\)( from continuing operations)? - diluted earnings \(loss\) per common share( \(\d\))?"
R_ADJ = r"(Adjusted diluted earnings per common share|Adjusted income( from continuing operations)? - diluted earnings per common share)( \(\d\))?"
R_SH = r"Weighted-average shares - diluted \((thousands|millions)\)"
NR_MID = ("Midstream Gas & Liquids segment profit n/r: from the Q1 2010 release the Williams Partners segment holds the midstream business "
          "with the gas pipelines, and no release reports Midstream Gas & Liquids segment profit (scored at BASE)")
NR_EP = ("Exploration & Production segment profit n/r: WPX Energy, the former segment, is in discontinued operations from the Q4 2011 "
         "release (spun off 2011-12-31; scored at BASE)")
LAYOUT = {}


def shares_m(vals, row_txt):
    """A share count in millions, from its row's own unit (thousands to the Q2 2025 release, millions from the Q3 2025 release)."""
    unit = re.search(r"\((thousands|millions)\)", row_txt).group(1)
    return [round(v / 1000, 3) if unit == "thousands" else v for v in vals], unit


def rec(year, eps, gaap, sid, row_txt):
    REC.append({"fy": year, "basis": "B4", "eps": eps, "eps_gaap": gaap, "source": sid, "published": SOURCES[sid]["published"],
                "row": row_txt})


# the Q3 2021 release (WB100, in the sheet since 2021-11-02): its nine months, for the Q4 2021 quarter
_p321 = path("0000107263-21-000026", "EX-99.1__*.rows.txt")
_rv, _t1 = row(_p321, R_REV, ST_A, n=4)
_oi, _t2 = row(_p321, R_OI, ST_A, n=4)
_pti, _t3 = row(_p321, R_PTI, ST_A, n=4)
RX["Q3 2021"] = {"rev": _rv, "oi": _oi, "pti": _pti, "rows": [_t1, _t2, _t3]}
_old321 = next(p for p in old["prints"] if p["quarter"] == "Q3 2021")
assert (_old321["raw"]["rev_m"], _old321["raw"]["oi_m"], _old321["raw"]["pti_m"]) == (_rv[0], _oi[0], _pti[0]), "the Q3 2021 release"


def prt(sid, acc, quarter, fy, q, release, layout):
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Williams {quarter} results (8-K exhibit 99.1)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": (f"{quarter}: revenues, operating income, income before income taxes, adjusted and GAAP diluted EPS, "
                                 "diluted shares")}
    LAYOUT[quarter] = layout
    n = 5 + q + (1 if q > 1 else 0)          # the reconciliation: the prior year's four quarters and year, then this year's
    c, pr = 5 + q - 1, q - 1
    er, t_er = row(p, R_ADJ, REC_H, n=n)
    eg, t_eg = row(p, R_GE, REC_H, n=n)
    sh0, t_s = row(p, R_SH, REC_H, n=n)
    sh, unit = shares_m(sh0, t_s)
    rows = {"eps_adjusted": t_er, "eps_gaap": t_eg, "shares": t_s}
    if layout == "B":
        k = 2 if q == 1 else 4
        rv, rows["revenues"] = row(p, R_REV, ST_A, n=k)
        oi, rows["operating_income"] = row(p, R_OI, ST_A, n=k)
        pti, rows["pretax"] = row(p, R_PTI, ST_A, n=k)
        cash, rows["cash"] = row(p, r"Cash and cash equivalents", r"^Consolidated Balance Sheet$", n=2)
        cur = {"rev": rv[0], "oi": oi[0], "pti": pti[0]}
        pri = {"rev": rv[1], "oi": oi[1], "pti": pti[1]}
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
    raw = {"rev_m": cur["rev"], "rev_prior_m": pri["rev"], "oi_m": cur["oi"], "oi_prior_m": pri["oi"], "pti_m": cur["pti"],
           "pti_prior_m": pri["pti"], "ep_m": None, "ep_prior_m": None, "mid_m": None, "mid_prior_m": None,
           "eps_q": er[c], "eps_q_prior": er[pr], "eps_gaap_q": eg[c], "eps_gaap_q_prior": eg[pr], "dil_sh_m": sh[c]}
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
              "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M at the quarter's end (consolidated)",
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


prt("WB101", "0000107263-22-000004", "Q4 2021", 2021, 4, "Feb 22", "C")
vsrc("F2021", "WB102", "0000107263-22-000007", "Williams FY2021 10-K", "history vintage FY2021; the 'why'", "10-K__*.rows.txt")
prt("WB103", "0000107263-22-000012", "Q1 2022", 2022, 1, "May 2", "B")
vsrc("R2022", "WB104", "0000107263-22-000016", "Williams 8-K: Items 7, 7A and 8 of the FY2021 10-K recast for the segment change (Item "
     "8.01)", "history vintage FY2021 (recast for the segment change)", "EX-99.1__*.rows.txt")
prt("WB105", "0000107263-22-000022", "Q2 2022", 2022, 2, "Aug 1", "B")
prt("WB106", "0000107263-22-000028", "Q3 2022", 2022, 3, "Oct 31", "B")
prt("WB107", "0000107263-23-000003", "Q4 2022", 2022, 4, "Feb 21", "C")
vsrc("F2022", "WB108", "0000107263-23-000007", "Williams FY2022 10-K", "history vintage FY2022; the 'why'", "10-K__*.rows.txt")
prt("WB109", "0000107263-23-000011", "Q1 2023", 2023, 1, "May 3", "B")
prt("WB110", "0000107263-23-000020", "Q2 2023", 2023, 2, "Aug 2", "B")
prt("WB111", "0000107263-23-000025", "Q3 2023", 2023, 3, "Nov 1", "B")
prt("WB112", "0000107263-24-000015", "Q4 2023", 2023, 4, "Feb 14", "C")
vsrc("F2023", "WB113", "0000107263-24-000019", "Williams FY2023 10-K", "history vintage FY2023; the 'why'", "10-K__*.rows.txt")
prt("WB114", "0000107263-24-000062", "Q1 2024", 2024, 1, "May 6", "B")
prt("WB115", "0000107263-24-000075", "Q2 2024", 2024, 2, "Aug 5", "B")
prt("WB116", "0000107263-24-000094", "Q3 2024", 2024, 3, "Nov 6", "B")
prt("WB117", "0000107263-25-000005", "Q4 2024", 2024, 4, "Feb 12", "C")
vsrc("F2024", "WB118", "0000107263-25-000031", "Williams FY2024 10-K", "history vintage FY2024; the 'why'", "10-K__*.rows.txt")
prt("WB119", "0000107263-25-000100", "Q1 2025", 2025, 1, "May 5", "B")
prt("WB120", "0000107263-25-000121", "Q2 2025", 2025, 2, "Aug 4", "B")
prt("WB121", "0000107263-25-000143", "Q3 2025", 2025, 3, "Nov 3", "B")
prt("WB122", "0000107263-26-000003", "Q4 2025", 2025, 4, "Feb 10", "C")
vsrc("F2025", "WB123", "0000107263-26-000006", "Williams FY2025 10-K", "history vintage FY2025; the 'why'", "10-K__*.rows.txt")
prt("WB124", "0000107263-26-000015", "Q1 2026", 2026, 1, "May 4", "B")
prt("WB125", "0000107263-26-000024", "Q2 2026", 2026, 2, "Aug 3", "B")
prt("WB126", "0000107263-26-000035", "Q3 2026", 2026, 3, "Nov 2", "B")
pubs = [s["published"] for s in SOURCES.values()]
assert pubs == sorted(pubs), "sources out of publication order"
for p in PR:          # Q1-Q3 releases after the close; the Q4 releases before the open, except Q4 2024's (after the close)
    want = "after the close" if p["q"] != 4 or p["quarter"] == "Q4 2024" else "before the open"
    assert want in p["release_time"], (p["quarter"], p["release_time"])
# the Q4 derivation reproduces the year-ago fourth quarter the earlier Q4 derivation gives (both read the same years and nine months)
for a, b in (("Q4 2021", "Q4 2022"), ("Q4 2022", "Q4 2023"), ("Q4 2023", "Q4 2024"), ("Q4 2024", "Q4 2025")):
    x, y = (next(p for p in PR if p["quarter"] == q)["raw"] for q in (a, b))
    assert (y["rev_prior_m"], y["oi_prior_m"], y["pti_prior_m"]) == (x["rev_m"], x["oi_m"], x["pti_m"]), (a, b, x, y)
_q420 = next(p for p in old["prints"] if p["quarter"] == "Q4 2020")["raw"]
_q421 = next(p for p in PR if p["quarter"] == "Q4 2021")["raw"]
assert (_q421["rev_prior_m"], _q421["oi_prior_m"], _q421["pti_prior_m"]) == (_q420["rev_m"], _q420["oi_m"], _q420["pti_m"]), (_q420, _q421)
# the history's measure in the releases' own words
Q_ADJ = {q: quote(RP[q], "Adjusted EBITDA further excludes items of income or loss that we characterize as unrepresentative of our "
                  "ongoing operations.") for q in ("Q4 2021", "Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025", "Q3 2026")}
# the adjusted EPS of a year is the same in every release that prints it (no recast in the range), and equals the earlier sheet's
for y in sorted({r["fy"] for r in REC}):
    vals = {r["eps"] for r in REC if r["fy"] == y}
    assert len(vals) == 1, (y, vals)
assert {r["fy"]: r["eps"] for r in REC} == {2020: 1.1, 2021: 1.36, 2022: 1.82, 2023: 1.91, 2024: 1.92, 2025: 2.1}, \
    {r["fy"]: r["eps"] for r in REC}
assert [r for r in old["recurring_eps"] if r["fy"] == 2020][-1]["eps"] == 1.1

# ── vintages: each year from the latest filing that reports it; the ten fiscal years to the latest one. Every 10-K of the range reserves
# Item 6, so each takes the three years of its statement of income and carries the earlier years (the FY2020 10-K's reading) ──
ST = r"^Consolidated Statement of (Income|Operations)$"
CF = r"^Consolidated Statement of Cash Flows$"


def stmt_rows(key):
    p = D[key]
    rv, t1 = row(p, R_REV, ST)
    oi, t2 = row(p, r"(Total operating income( \(loss\))?|Operating income( \(loss\))?)", ST)
    pti, t3 = row(p, R_PTI, ST)
    tax, t4 = row(p, R_TAX, ST)
    eps, t8 = row(p, r"(Income \(loss\) from continuing operations|Net income \(loss\)( available to common stockholders)?)", ST,
                  after=r"^Diluted earnings \(loss\) per common share")
    sh0, t5 = row(p, r"Weighted-average shares \((thousands|millions)\)", ST, after=r"^Diluted earnings \(loss\) per common share")
    sh, _ = shares_m(sh0, t5)
    cfo, t6 = row(p, r"Net cash provided( \(used\))? by operating activities", CF)
    cx, t7 = row(p, r"Capital expenditures ?(\*|\(1\))?", CF)
    try:
        tre, t9 = row(p, r"Purchases? of treasury stock", CF, n=3, stop=80)
        teq = None
    except AssertionError:   # (FY2022) no such line in the statement of cash flows: the statement of changes in equity's one row
        tre, t9 = None, None
        eqr = [l for l in lines(p) if re.match(r"Purchases? of treasury stock \|", l)]
        assert len(eqr) <= 1, (key, eqr)
        teq = None
        if eqr:
            teq = num(cells_of(eqr[0])[-1])
            CHECK.setdefault(p, []).append(eqr[0])
            t9 = eqr[0]
    out = {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "eps": eps, "sh": sh, "cfo": cfo, "capex": [abs(x) for x in cx],
           "treasury": tre, "treasury_equity": teq, "rows": [t1, t2, t3, t4, t8, t5, t6, t7] + ([t9] if t9 else [])}
    return out


SEGS = {"Transmission&GulfofMexico": "Transmission & Gulf of Mexico", "Transmission&GulfofAmerica": "Transmission & Gulf of America",
        "Transmission,Power&Gulf": "Transmission, Power & Gulf", "NortheastG&P": "Northeast G&P", "West": "West",
        "Sequent": "Sequent", "Gas&NGLMarketingServices": "Gas & NGL Marketing Services", "Other": "Other"}


def groups(key, fy):
    """Segment revenues: the segment note's reconciliation table (FY2021-FY2023) or, from the FY2024 10-K, the revenue note's table by
    segment ('Total revenues' rows of the latest two year blocks, under the header that names the segments; Other and eliminations left
    out)."""
    p = D[key]
    ls = lines(p)
    k = next(i for i, l in enumerate(ls) if l.startswith("The following table reflects the reconciliation of Segment revenues")
             or re.match(r"The following tables? presents? Williams’ revenue disaggregated by major service line", l))
    hdr = ls[k + 1]
    names = [SEGS[re.sub(r" \(\d\)$", "", c).replace(" ", "")] for c in cells_of(hdr) if c not in ("Eliminations", "Total")]
    blk = lambda y: next(i for i in range(k, len(ls)) if ls[i].strip() == str(y) and
                         (ls[i + 1].startswith("Segment revenues") or ls[i + 1].startswith("Revenues from contracts with customers")))
    n = len(names) + 2
    cur, t1 = row(p, r"Total revenues", start=blk(fy), n=n)
    pri, t2 = row(p, r"Total revenues", start=blk(fy - 1), n=n)
    CHECK[p].append(hdr)
    out = [[nm, round(cur[i] / 1000, 3), pct1(pri[i], cur[i]) if pri[i] > 0 else None] for i, nm in enumerate(names)
           if nm != "Other" and cur[i] > 0]
    # a segment whose total revenues are negative (Sequent in 2021, its marketing revenues net of the other adjustments) cannot carry a
    # pro-rata share of the bridge: left out, and named in the basis
    neg = [f"{nm} {fm(cur[i])}" for i, nm in enumerate(names) if nm != "Other" and cur[i] < 0]
    return out, [hdr, t1, t2], neg


NORM = old["history_vintages"][-1]["normalization"]
LBL = {"F2021": "the FY2021 10-K", "R2022": "the 8-K of 2022-05-02", "F2022": "the FY2022 10-K", "F2023": "the FY2023 10-K",
       "F2024": "the FY2024 10-K", "F2025": "the FY2025 10-K"}
TENK = {"R2022": "F2021"}     # the recast 8-K re-files Items 7, 7A and 8 only: the 10-K's own words
LAST = {"F2021": 2021, "R2022": 2021, "F2022": 2022, "F2023": 2023, "F2024": 2024, "F2025": 2025}
ABSENT = ("cyclical", "e-commerce", "streaming", "electric vehicle", "electrification", "crypto", "bitcoin", "blockchain",
          "digital currenc", "generative", "glp-1", "obesity")
AI_WORDS = {   # the only 10-K sentences of the range with 'artificial intelligence', 'AI' or 'cloud' (asserted; the cybersecurity sentence
    # to the page break the FY2024 10-K prints inside it), and the data center words
    "F2024": ["The new CIO brings over 20 years of experience in information technology and leadership within the energy industry and "
              "has extensive expertise in digital transformation, cloud strategies, enterprise AI initiatives, and cybersecurity, as well as "
              "managing large-scale system implementations and integrations.",
              "Williams regularly faces cybersecurity and other security threats to its information technology infrastructure, including "
              "risks that may be enhanced through the use of artificial intelligence, which could include threats to operational industrial "
              "control systems and safety systems that",
              "Williams continues to pursue projects to support the power demands created by new data center development."],
    "F2025": ["Williams regularly faces cybersecurity and other security threats to its information technology infrastructure, including "
              "risks that may be enhanced through the use of artificial intelligence, which could include threats to operational industrial "
              "control systems and safety systems that",
              "He has extensive expertise in digital transformation, cloud strategies, enterprise artificial intelligence initiatives, and "
              "cybersecurity, as well as managing large-scale system implementations and integrations.",
              "Williams is investing in construction projects to support the power demands created by new data center and industrial "
              "development in power grid-constrained markets, including agreements with a large, investment-grade company to provide onsite "
              "natural gas and power generation infrastructure."]}
GHG = ("Our operations are subject to environmental laws and regulations, including laws and regulations relating to climate change and "
       "greenhouse gas emissions, which may expose us to significant costs, liabilities, and expenditures that could exceed our expectations.",
       "Williams’, Transco’s, and NWP’s operations are subject to environmental laws and regulations, including laws and regulations "
       "relating to climate change and greenhouse gas emissions, which may expose them to significant costs, liabilities, and expenditures "
       "that could exceed expectations.")
RES = ("We do not obtain independent evaluations of natural gas reserves connected to our systems and processing facilities.",
       "Williams, Transco, and NWP do not obtain independent evaluations of natural gas reserves, and thus, do not have independent "
       "estimates of total reserves dedicated to, or the anticipated life of reserves connected to, Williams’, Transco’s, and NWP’s systems "
       "and processing facilities.")


def theme_quotes(key):
    """The 10-K's words the live themes are read on (text only): its greenhouse gas risk factor and the reserves its systems connect (its
    producers', never its own); the words no FY2021-FY2025 10-K uses (asserted: cyclical, e-commerce, streaming, electric vehicles, crypto,
    generative AI, GLP-1); and the FY2024 and FY2025 10-Ks' only 'cloud', 'AI' and 'artificial intelligence' sentences (an officer's
    biography, a cybersecurity risk) and their data center words (Williams' own customers' power demand)."""
    p = D[TENK.get(key, key)]
    lo = joined(p).lower()
    for w in ABSENT:
        assert w not in lo, (key, w)
    k10 = TENK.get(key, key)
    if k10 not in AI_WORDS:
        for w in ("cloud", "artificial intelligence", "data center"):
            assert w not in lo, (key, w)
        assert not re.search(r"\bAI\b", joined(p)), key
    else:     # every 'cloud', 'AI' and 'artificial intelligence' of the 10-K is in a quoted sentence
        qs = " ".join(AI_WORDS[k10]).lower()
        assert lo.count("cloud") == qs.count("cloud") and lo.count("artificial intelligence") == qs.count("artificial intelligence"), key
        assert len(re.findall(r"\bAI\b", joined(p))) == len(re.findall(r"\bAI\b", " ".join(AI_WORDS[k10]))), key
    tq = {"ENERGY_TRANSITION_ghg": quote(p, next(s for s in GHG if norm(s) in joined(p))),
          "ENERGY_TRANSITION_reserves": quote(p, next(s for s in RES if norm(s) in joined(p))),
          "absent_words": (f"no 10-K of FY2017-FY{LAST[key]} uses the words e-commerce, streaming, electric vehicle, electrification, "
                           "crypto, bitcoin, blockchain or digital currency"),
          "genai_words": (f"no 10-K of FY2021-FY{LAST[key]} uses the words generative, GLP-1 or obesity"
                          + ("" if k10 in AI_WORDS else ", artificial intelligence, AI, cloud or data center"))}
    if k10 in AI_WORDS:
        tq["ai_words"] = [quote(p, s) for s in AI_WORDS[k10]]
    return tq


def why(key, lead, price):
    q = [quote(D[TENK.get(key, key)], lead), quote(D[TENK.get(key, key)], price)]
    label = {"F2021": "FY2021 10-K", "R2022": "FY2021 10-K, as the 8-K of 2022-05-02 recasts it", "F2022": "FY2022 10-K",
             "F2023": "FY2023 10-K", "F2024": "FY2024 10-K", "F2025": "FY2025 10-K"}[key]
    return " ".join(f"'{x}'" for x in q) + (f" (the {label}'s own words; no Williams 10-K of FY2006-FY{LAST[key]} uses the word cyclical, "
                                            "so DURABLE, the MU rule)")


OLDV = f["history_vintages"]
VV = []
OLDREC = [dict(r) for r in f["recurring_eps"]]


def vintage(key, fy, lead, price, kind_text, business_line):
    pubd = SOURCES[SID[key]]["published"]
    st = stmt_rows(key)
    years = [fy, fy - 1, fy - 2]                     # no Item 6: the statement's three years, the earlier years carried
    gaap, rev = dict(zip(years, st["eps"])), dict(zip(years, st["rev"]))
    prev = VV[-1]["out"] if VV else OLDV[-1]
    eps, src_ = {}, {}
    for y in years:
        same = [r for r in REC + OLDREC if r["fy"] == y and r["basis"] == "B4" and r["published"] <= pubd]
        assert same, (key, y)
        r = max(same, key=lambda r: r["published"])
        assert r["eps_gaap"] == gaap[y], (key, y, "the adjusted figure's GAAP twin must equal the vintage's", r["eps_gaap"], gaap[y])
        eps[y], src_[y] = r["eps"], r["source"]
    pe = {int(k): v for k, v in prev["eps_normalized"].items()}
    for y in sorted(pe):                           # earlier years from the latest earlier vintage, the ten fiscal years to the latest
        if y not in years and y >= fy - 9:
            eps[y], src_[y] = pe[y], prev["eps_sources"][str(y)]
            gaap[y] = prev["eps_gaap"][str(y)]
    sh, sh_src = {}, {}
    for y, val in zip(years, st["sh"]):
        sh[y], sh_src[y] = val, SID[key]
    for y in [int(k) for k in prev["diluted_shares_m"]]:
        if y not in sh and y >= fy - 9:
            sh[y], sh_src[y] = prev["diluted_shares_m"][str(y)], prev["shares_sources"][str(y)]
    revs, rsrc = {y: round(rev[y] / 1000, 6) for y in years}, {y: SID[key] for y in years}
    for y in [int(k) for k in prev["revenue_usd_b"]]:
        if y not in revs and y >= fy - 9:
            revs[y], rsrc[y] = prev["revenue_usd_b"][str(y)], prev["revenue_sources"][str(y)]
    gr, grows, neg = groups(key, fy)
    kept = sorted(y for y in eps if y >= fy - 9)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    tre = st["treasury"]
    teq = st["treasury_equity"]
    cash_ret = (f"purchases of treasury stock ${-tre[0]:,.0f}M in {fy} (the statement of cash flows)" if tre and tre[0] else
                f"purchases of treasury stock ${-teq:,.0f}M in {fy} (the statement of changes in equity; the statement of cash flows "
                "has no such line)" if teq else f"no purchases of treasury stock in {fy} (the statement of cash flows)")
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
                     "(consolidated)"),
        "cash_return_text": cash_ret,
        "groups": gr, "groups_basis": (f"FY{fy % 100:02d} segment revenues (the segment or revenue note; Other and eliminations left out"
                                       + "".join(f"; {x} total revenues, negative, left out" for x in neg) + ")"),
        "margin_signal_name": "Pre-tax margin change",
        "kind": "DURABLE", "kind_text": kind_text,
        "why": why(key, lead, price), "theme_quotes": theme_quotes(key), "rows": grows + st["rows"],
        "statement_years": (f"{LBL[key]} has no Item 6 (Selected Financial Data)" if key != "R2022" else
                            f"{LBL[key]} re-files Items 7, 7A and 8 only") +
                           f", so {fy - 2}-{fy} come from its statement of income and the earlier years are carried from the latest "
                           "earlier vintage",
    }
    VV.append({"key": key, "out": out})
    return out


for key in ("F2021", "F2022", "F2023", "F2024", "F2025"):   # no 10-K of the range has selected financial data (Item 6)
    assert "selected financial data" not in joined(D[key]).lower(), key
L21 = ("We are an energy company committed to being the leader in providing infrastructure that safely delivers natural gas products to "
       "reliably fuel the clean energy economy.")
L24 = ("Williams is an energy company committed to being the leader in providing infrastructure that safely delivers natural gas products "
       "to reliably fuel the clean energy economy.")
P21 = ("Prices for natural gas, NGLs, oil, and other commodities, are volatile and this volatility has and could continue to adversely "
       "affect our financial condition, results of operations, cash flows, access to capital, and ability to maintain or grow our "
       "businesses.")
P24 = ("Prices for natural gas, NGLs, oil, and other commodities are volatile, and this volatility has and could continue to adversely "
       "affect Williams’ financial condition, results of operations, cash flows, access to capital, and ability to maintain or grow its "
       "business.")
P25 = ("Prices for natural gas, NGLs, oil, LNG, and other commodities are volatile, and this volatility has and could continue to adversely "
       "affect Williams’ financial condition, results of operations, cash flows, access to capital, and ability to maintain or grow its "
       "business.")
K_INF = "An energy infrastructure company: interstate gas pipelines, gathering and processing, NGL services and gas and NGL marketing"
BL21 = ("interstate gas pipelines (Transco, Northwest Pipeline), gathering and processing, NGL services and gas and NGL marketing "
        "(Sequent from 2021-07-01)")
BL25 = ("interstate gas pipelines (Transco, Northwest Pipeline), gathering and processing, NGL services, gas and NGL marketing, and "
        "power generation projects for large customers")
V = []
V.append(vintage("F2021", 2021, L21, P21, K_INF, BL21))
V.append(vintage("R2022", 2021, L21, P21, K_INF, BL21))
V.append(vintage("F2022", 2022, L21, P21, K_INF, BL21))
V.append(vintage("F2023", 2023, L21, P21, K_INF, BL21))
V.append(vintage("F2024", 2024, L24, P24, K_INF, BL21))
V.append(vintage("F2025", 2025, L24, P25, K_INF, BL25))
# the recast: the 2022 segment change moves the NGL and natural gas marketing services between segments; every consolidated figure the
# models read equals the 10-K's (asserted)
for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "prev_fy_op_margin", "check_pretax_margin", "tax_rate",
          "prev_fy_sales_growth", "fcf_b"):
    assert V[0][k] == V[1][k], (k, V[0][k], V[1][k])
Q_SEG = quote(path("0000107263-22-000016", "8-K__*.rows.txt"), "All segment disclosures have been recast for this segment change.")
V[1]["recast_note"] = Q_SEG

# ── a Q4 print's full year extends the history from its release until the 10-K: a weekly date falls between each Q4 release and its 10-K;
# the release's statement years (layout C) ──
for q, key in (("Q4 2021", "F2021"), ("Q4 2022", "F2022"), ("Q4 2023", "F2023"), ("Q4 2024", "F2024"), ("Q4 2025", "F2025")):
    pp = next(x for x in PR if x["quarter"] == q)
    p = RP[q]
    days = [d for d in TDAYS if pp["published"] <= d < SOURCES[SID[key]]["published"]]
    assert days, (q, "no trading day between the Q4 print and its 10-K")
    er, t6 = row(p, R_ADJ, REC_H, n=10)
    eg, t7 = row(p, R_GE, REC_H, n=10)
    rv, t1 = row(p, R_REV, ST_A, n=3)
    oi, t2 = row(p, R_OI, ST_A, n=3)
    pti, t3 = row(p, R_PTI, ST_A, n=3)
    tax, t4 = row(p, R_TAX, ST_A, n=3)
    ssh0, t5 = row(p, r"Weighted-average shares \((thousands|millions)\)", ST_A, after=r"^Diluted earnings \(loss\) per common share", n=3)
    ssh, _ = shares_m(ssh0, t5)
    Y, Y1 = 0, 1
    fy = pp["fy"]
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": er[9], "eps_gaap": eg[9], "revenue_usd_b": round(rv[Y] / 1000, 6),
        "diluted_shares_m": ssh[Y], "margin": m(oi[Y], rv[Y]),
        "margin_note": f"FY{fy % 100:02d} operating income {fm(oi[Y])} / revenues ${rv[Y]:,.0f}M (the {q} release)",
        "pretax_margin": m(pti[Y], rv[Y]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes {fm(pti[Y])} / revenues ${rv[Y]:,.0f}M (the {q} release)",
        "tax_rate": round(tax[Y] / pti[Y], 4),
        "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes {fm(tax[Y])} / pre-tax income {fm(pti[Y])} (the {q} release)",
        "sales_growth": pct1(rv[Y1], rv[Y]), "rows": [t1, t2, t3, t4, t5, t6, t7],
        "note": (f"the {q} release's full year, used until the year's 10-K is public; EPS the company's adjusted diluted EPS "
                 f"${er[9]:.2f} (GAAP {fmt(eg[9])}); the release prints no cash flow statement for the year read here, so free cash flow "
                 "stays the vintage's; diluted shares the statement's")}
assert [x["fy_actual"]["eps"] for x in PR if "fy_actual" in x] == [1.36, 1.82, 1.91, 1.92, 2.1]
for x in [x for x in PR if "fy_actual" in x]:       # the release's year equals its 10-K's (revenues, GAAP EPS, diluted shares)
    v = next(v for v in V if v["fy_label"] == x["fy_actual"]["fy_label"])
    y = str(x["fy"])
    assert (v["revenue_usd_b"][y], v["eps_gaap"][y], v["diluted_shares_m"][y]) == \
        (x["fy_actual"]["revenue_usd_b"], x["fy_actual"]["eps_gaap"], x["fy_actual"]["diluted_shares_m"]), \
        (x["quarter"], (v["revenue_usd_b"][y], v["eps_gaap"][y], v["diluted_shares_m"][y]), x["fy_actual"])

# ── EPS guides on the history's measure ('eps_guides', midpoint): each guidance reconciliation's 'Adjusted diluted earnings per common
# share' (from Q3 2023 'Adjusted income from continuing operations - diluted earnings per common share'), its low, midpoint and high, or
# from the Q2 2026 release its midpoint alone (a point); the Q4 2023 to Q3 2024 releases also give a 2025 range ──
EG = []
GQ = [("Q4 2021", "WB101", 2022, "Adjusted diluted earnings per common share | 1.29 | 1.41 | 1.54"),
      ("Q1 2022", "WB103", 2022, "Adjusted diluted earnings per common share | 1.47 | 1.56 | 1.64"),
      ("Q2 2022", "WB105", 2022, "Adjusted diluted earnings per common share | 1.59 | 1.67 | 1.76"),
      ("Q3 2022", "WB106", 2022, "Adjusted diluted earnings per common share | 1.59 | 1.67 | 1.76"),
      ("Q4 2022", "WB107", 2023, "Adjusted diluted earnings per common share | 1.67 | 1.80 | 1.92"),
      ("Q1 2023", "WB109", 2023, "Adjusted diluted earnings per common share | 1.67 | 1.80 | 1.92"),
      ("Q2 2023", "WB110", 2023, "Adjusted diluted earnings per common share | 1.67 | 1.80 | 1.92"),
      ("Q3 2023", "WB111", 2023, "Adjusted income from continuing operations - diluted earnings per common share | 1.78 | 1.84 | 1.90"),
      ("Q4 2023", "WB112", (2024, 2025),
       "Adjusted income from continuing operations - diluted earnings per common share | 1.65 | 1.76 | 1.86 | 1.85 | 1.97 | 2.10"),
      ("Q1 2024", "WB114", (2024, 2025),
       "Adjusted income from continuing operations - diluted earnings per common share | 1.65 | 1.76 | 1.86 | 1.85 | 1.97 | 2.10"),
      ("Q2 2024", "WB115", (2024, 2025),
       "Adjusted income from continuing operations - diluted earnings per common share | 1.65 | 1.76 | 1.86 | 1.85 | 1.97 | 2.10"),
      ("Q3 2024", "WB116", (2024, 2025),
       "Adjusted income from continuing operations - diluted earnings per common share | 1.83 | 1.88 | 1.93 | 1.85 | 1.97 | 2.10"),
      ("Q4 2024", "WB117", 2025, "Adjusted income from continuing operations - diluted earnings per common share | 1.94 | 2.06 | 2.18"),
      ("Q1 2025", "WB119", 2025, "Adjusted income from continuing operations - diluted earnings per common share | 1.94 | 2.06 | 2.18"),
      ("Q2 2025", "WB120", 2025, "Adjusted income from continuing operations - diluted earnings per common share | 2.01 | 2.10 | 2.19"),
      ("Q3 2025", "WB121", 2025, "Adjusted income from continuing operations - diluted earnings per common share | 2.01 | 2.10 | 2.19"),
      ("Q4 2025", "WB122", 2026, "Adjusted income from continuing operations - diluted earnings per common share | 2.20 | 2.29 | 2.38"),
      ("Q1 2026", "WB124", 2026, "Adjusted income from continuing operations - diluted earnings per common share | 2.20 | 2.29 | 2.38"),
      ("Q2 2026", "WB125", 2026, "Adjusted income from continuing operations - diluted earnings per common share | 2.35"),
      ("Q3 2026", "WB126", 2026, "Adjusted income from continuing operations - diluted earnings per common share | 2.35")]
for q, sid, ys, rw in GQ:
    p = RP[q]
    qt = quote(p, rw)
    vals = [num(c) for c in cells_of(rw)[1:]]
    ys = ys if isinstance(ys, tuple) else (ys,)
    ls = lines(p)
    k = max(i for i, l in enumerate(ls) if l == rw)
    j = max(i for i in range(k) if re.search(r"^Reconciliation of .*Adjusted Income", ls[i]))
    hi_ = [i for i in range(j, k) if re.search(r"^20\d\d Guidance", ls[i])]
    hdr = [ls[i] for i in hi_]
    assert len(hdr) == 1 and re.findall(r"20\d\d", hdr[0]) == [str(y) for y in ys], (q, hdr, ys)
    cols = [ls[i] for i in range(hi_[0], k) if ls[i].startswith("(Dollars in millions")]
    assert len(cols) == 1, (q, cols)
    bq = quote(p, "Adjusted EBITDA further excludes items of income or loss that we characterize as unrepresentative of our ongoing "
                  "operations.")
    if len(vals) == 1:          # (from Q2 2026) the midpoint alone: a point (the OKE rule)
        assert cols[0].endswith("| Midpoint"), (q, cols)
        parts = [(ys[0], vals[0], vals[0])]
    else:
        assert cols[0].endswith(" | ".join(["Low | Mid | High"] * len(ys))), (q, cols)
        parts = [(y, vals[3 * i], vals[3 * i + 2]) for i, y in enumerate(ys)]
        for i in range(len(ys)):     # the table rounds its midpoint
            assert abs((vals[3 * i] + vals[3 * i + 2]) / 2 - vals[3 * i + 1]) <= 0.0051, (q, vals)
    for y, lo, hi in parts:
        EG.append({"fy": y, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release", "eps_guide": [lo, hi],
                   "basis": "B4", "quote": qt, "basis_quote": bq, "label": cells_of(rw)[0]})
    CHECK[p].append(cols[0])
# no release or other 8-K of the range withdraws or suspends a guide, and the Q2 2026 point is the table's midpoint column
assert all("withdraw" not in joined(RP[q]).lower() and "suspend" not in joined(RP[q]).lower() for q in RP), "a withdrawal"
Q_26 = quote(path("0001193125-26-301533", "EX-99.1__*.rows.txt"), "All other per-share guidance ranges remain unchanged.")

# ── dividends: the quarterly rate in force from the first filing that states it (the WFC and OKE rule): each 10-K's sentence on the
# regular quarterly dividend its board approved before it was filed, and, from the Q4 2022 release, each Q4 release's sentence that the
# dividend has been increased to an annualized rate (a quarter of it; the board's approval predates the release, as the 10-K states). The
# Q4 2021 release's 'Dividend guidance increased' is guidance, a plan (the 2019-2021 reading) ──
DV = []
for q, s in (("Q4 2022", "The dividend has been increased by 5.3% on an annualized basis to $1.79 in 2023 from $1.70 in 2022."),
             ("Q4 2023", "has increased the dividend by 6.1% on an annualized basis to $1.90 in 2024 from $1.79 in 2023."),
             ("Q4 2024", "has increased the dividend by 5.3% on an annualized basis to $2.00 in 2025 from $1.90 in 2024."),
             ("Q4 2025", "has increased the dividend by 5% on an annualized basis to $2.10 in 2026 from $2.00 in 2025.")):
    pp = next(x for x in PR if x["quarter"] == q)
    a = float(re.search(r"to \$(\d\.\d\d) in", s).group(1))
    DV.append({"published": pp["published"], "quarterly": round(a / 4, 4), "source": pp["source"],
               "note": f"${a / 4:g} a quarter, ${a:.2f} a year: the {q} release's '{quote(RP[q], s)}'"})
Q_DG21 = quote(RP["Q4 2021"], "Dividend guidance increased 3.7% on an annualized basis to $1.70 in 2022 from $1.64 in 2021.")
for key, s in (("F2021", "On February 1, 2022, our board of directors approved a regular quarterly dividend of $0.425 per share payable on "
                         "March 28, 2022."),
               ("F2022", "On January 31, 2023, our board of directors approved a regular quarterly dividend of $0.4475 per share payable "
                         "on March 27, 2023."),
               ("F2023", "On January 30, 2024, our board of directors approved a regular quarterly dividend of $0.4750 per share payable "
                         "on March 25, 2024."),
               ("F2024", "On January 28, 2025, Williams’ board of directors approved a regular quarterly dividend of $0.5000 per share "
                         "payable on March 31, 2025."),
               ("F2025", "On January 27, 2026, Williams’ board of directors approved a regular quarterly dividend of $0.525 per share "
                         "payable on March 30, 2026.")):
    qd = float(re.search(r"dividend of \$(\d\.\d+) per share", s).group(1))
    DV.append({"published": SOURCES[SID[key]]["published"], "quarterly": qd, "source": SID[key],
               "note": f"${qd:g} a quarter, ${qd * 4:.2f} a year: the {LBL[key][4:]}'s '{quote(D[key], s)}'"})
DV.sort(key=lambda x: x["published"])
assert [d["quarterly"] for d in DV] == [0.425, 0.4475, 0.4475, 0.475, 0.475, 0.5, 0.5, 0.525, 0.525], [d["quarterly"] for d in DV]

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "recurring_eps", "eps_guides", "display_guides", "dividends"):
    assert all(x["published"] <= PREV_CUT for x in old[k]), k
assert not [y for y in f["distributions"] if y["effective"] > PREV_CUT]
assert not old["guides"] and not old["company_names"] and not old["events"]
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["recurring_eps"] = sorted(old["recurring_eps"] + REC, key=lambda r: (r["published"], r["fy"]))
f["eps_guides"] = sorted(old["eps_guides"] + EG, key=lambda g: (g["published"], g["fy"]))
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("gen_wmb_1417.py (2014-2017) and gen_wmb_1821.py (2018-2021) from",
                                "gen_wmb_1417.py (2014-2017), gen_wmb_1821.py (2018-2021) and gen_wmb_2226.py (2022-2026) from")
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
ck = A.checklist or os.path.join(SP, "checklist_wmb_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DV)} dividends, {len(SOURCES)} new sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
