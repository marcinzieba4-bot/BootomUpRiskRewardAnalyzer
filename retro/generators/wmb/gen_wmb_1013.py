#!/usr/bin/env python3
"""Extend retro/facts/WMB.json with 2010-2013 (filings accepted 2009-09-10 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wmb.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its
own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the
session scratchpad), beside the ones gen_wmb.py lists:

    python3 retro/tools/edgar.py fetch 107263 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/wmb/gen_wmb_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/WMB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wmb_1013.json

--facts-in is the 2008-2009 sheet gen_wmb.py writes (default: retro/facts/WMB.json, which must then hold 2008-2009 only). The batch
adds facts dated 2009 too: the 2010 and 2011 ranges of the 8-K of 2009-09-10 and of the Q3 2009 release (source ids WB26 and WB28, read
already), which only a date with 2010 or 2011 current can use. What the batch reads and decides is in retro/README.md, "WMB 2010-2013".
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
START, CUT = "2010-01-01", "2013-12-31"
CIK = 107263
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WMB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WMB.json"), encoding="utf-8"))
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
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]$")


def cells_of(line):
    """A converted row's cells; html2rows splits '($0.10)' or '($ 444)' into '($ | 444)' in some releases, which is joined back."""
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the
    checklist."""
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
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, r: round(x / r * 100 + 0.0, 2)
fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"

# ── the vintages' filings ─────────────────────────────────────────────────────────────────────────────────────────────────────────
F2009 = src("WB30", "0000950123-10-017267", "Williams FY2009 10-K", "history vintage FY2009; the 'why'")
R2010 = src("WB32", "0000950123-10-053287", "Williams 8-K: Items 6, 7 and 8 of the FY2009 10-K recast for the new segments (Williams "
            "Partners, Exploration & Production, Other) (Item 8.01)", "history vintage FY2009 (recast for the segment change)")
F2010 = src("WB37", "0000950123-11-018126", "Williams FY2010 10-K", "history vintage FY2010; the 'why'")
R2011 = src("WB39", "0000950123-11-055801", "Williams 8-K: Items 6, 7 and 8 of the FY2010 10-K recast for the Midstream Canada & "
            "Olefins segment and the Arkoma operations as discontinued operations (Item 8.01)",
            "history vintage FY2010 (recast for the Arkoma operations as discontinued operations)")
F2011 = src("WB45", "0001193125-12-082513", "Williams FY2011 10-K", "history vintage FY2011 (WPX Energy discontinued); the 'why'")
F2012 = src("WB52", "0001193125-13-080025", "Williams FY2012 10-K", "history vintage FY2012; the 'why'")
D = {"F2009": path("0000950123-10-017267", "10-K__*.rows.txt"), "R2010": path("0000950123-10-053287", "EX-99.1__*.rows.txt"),
     "F2010": path("0000950123-11-018126", "10-K__*.rows.txt"), "R2011": path("0000950123-11-055801", "EX-99.1__*.rows.txt"),
     "F2011": path("0001193125-12-082513", "10-K__*.rows.txt"), "F2012": path("0001193125-13-080025", "10-K__*.rows.txt")}
SID = {"F2009": F2009, "R2010": R2010, "F2010": F2010, "R2011": R2011, "F2011": F2011, "F2012": F2012}
# the recasts in their own words
Q_R2010 = quote(path("0000950123-10-053287", "8-K__*.rows.txt"), "As a result, we have revised our segment reporting structure.")
Q_R2011 = quote(path("0000950123-11-055801", "8-K__*.rows.txt"), "As these assets are currently held for sale, will be eliminated "
                "from our ongoing operations, and we will not have any significant continuing involvement, we reported the results of "
                "operations and financial position of the Arkoma operations as discontinued operation")
# the two 10-K/As of 2012 change no figure the models read (the 8-K of 2012-05-01: no impact on the statement of operations or cash
# flows); neither is a vintage (the NEM 10-K/A reading)
Q_KA = quote(path("0001193125-12-200767", "8-K__*.rows.txt"), "The accounting correction reflected in the restated financial "
             "statements has no impact on our Consolidated Statement of Operations, Consolidated Statement of Cash Flows or previously "
             "announced earnings, cash flows and dividend guidance.")
_ka1 = path("0001193125-12-158872", "10-K_A__*.rows.txt")
Q_KA1 = quote(_ka1, "Amendment No. 1")

# ── the company's adjusted EPS (income from continuing operations excluding the items it lists), with the GAAP figure beside it and the
# basis it is on. B3 (power and the Venezuela operations discontinued), B3a (the Arkoma operations too), B4 (WPX Energy too). Only a
# figure that removes the listed items alone counts: 'recurring' and, from the Q3 2010 release, 'adjusted' EPS before the mark-to-market
# adjustment (to the Q3 2010 release), and the adjusted EPS of the Q4 2011 release on (no mark-to-market adjustment: its footnote names
# only 'items considered unrepresentative of ongoing operations'). The Q4 2010 to Q3 2011 releases print an adjusted EPS that also
# removes the recurring mark-to-market effect only (the NEE and PEP 2008 core rule): shown, never used ──
REC = []


def rec(year, basis, eps, gaap, sid, p, row_txt):
    REC.append({"fy": year, "basis": basis, "eps": eps, "eps_gaap": gaap, "source": sid, "published": SOURCES[sid]["published"],
                "row": row_txt})
    CHECK.setdefault(p, [])


# ── prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
PR = []
NEXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)",
        3: "Q4 and full-year print (mid to late February), then the 10-K", 4: "Q1 print (late April or early May)"}
REL_ST = r"^Consolidated Statement of (Income|Operations)$"
REL_REC = r"^Reconciliation of Income"
REL_SEG = r"^Reconciliation of (Segment Profit|GAAP .Segment Profit)"
BASIS_TXT = {"B3": "the power business and certain Venezuela operations discontinued",
             "B3a": "E&P's Arkoma operations discontinued too",
             "B4": "WPX Energy (the former Exploration & Production segment) discontinued"}


def prt(sid, acc, quarter, fy, q, release, basis, measure, mid=False, ep=True):
    """A release's figures, each against the year-ago quarter as the release shows it. measure: 'recurring' or 'adjusted' (the
    company's EPS without the listed items, before any mark-to-market adjustment: the history's measure) or 'mtm' (the release's only
    adjusted EPS also removes the mark-to-market effect: eps_q is then GAAP from continuing operations)."""
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Williams {quarter} results (8-K exhibit 99.1)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": (f"{quarter}: revenues, operating income, income from continuing operations before income taxes, "
                                 + ("the Exploration & Production and Midstream Gas & Liquids segment profit, " if mid else
                                    "the Exploration & Production segment profit, " if ep else "")
                                 + "adjusted and GAAP diluted EPS, diluted shares, the quarter's common dividend")}
    n = 5 + q + (1 if q > 1 else 0)
    c, pr = 5 + q - 1, q - 1
    rv, t_rv = row(p, r"(Total revenues|Revenues)( \(1\))?", REL_ST, n=n)
    oi, t_oi = row(p, r"Operating income( \(loss\))?", REL_ST, n=n)
    pti, t_pt = row(p, r"Income( \(loss\))? from continuing operations before income taxes", REL_ST, n=n)
    sh, t_s = row(p, r"Weighted-average number of shares used in computations? \(thousands\)", REL_ST, n=n)
    dv, t_dv = row(p, r"Common dividends per share", REL_ST, n=n)
    eg, t_eg = row(p, r"Income (\(loss\) )?from continuing operations", REL_ST, after=r"^Diluted earnings \(loss\) per common share", n=n)
    if measure == "recurring":
        er, t_er = row(p, r"Recurring diluted earnings( \(loss\))? per common share", REL_REC, n=n)
    elif measure == "adjusted":
        er, t_er = row(p, r"Adjusted diluted earnings per common share( \[2\]| \[1\])?", REL_REC, n=n)
    else:
        er, t_er = row(p, r"Adjusted diluted earnings per common share, including mark-to-market adjustments \[2\]", REL_REC, n=n)
    if mid:
        m_, t_mid = row(p, r"Midstream Gas & Liquids", REL_SEG, r"^Segment profit", n=n)
    if ep:
        e_, t_ep = row(p, r"Exploration & Production", REL_SEG, r"^Segment profit", n=n)
    cash, t_c = row(p, r"Cash and cash equivalents\*?", n=n)
    post = "Operations" in next(l for l in lines(p) if re.match(REL_ST, l)) or True
    eps_q, eps_q_prior = (er[c], er[pr]) if measure != "mtm" else (eg[c], eg[pr])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when, "basis": basis,
         "eps_measure": {"recurring": "recurring", "adjusted": "adjusted", "mtm": "gaap"}[measure],
         "raw": {"rev_m": rv[c], "rev_prior_m": rv[pr], "oi_m": oi[c], "oi_prior_m": oi[pr], "pti_m": pti[c], "pti_prior_m": pti[pr],
                 "ep_m": e_[c] if ep else None, "ep_prior_m": e_[pr] if ep else None,
                 "mid_m": m_[c] if mid else None, "mid_prior_m": m_[pr] if mid else None,
                 "eps_q": eps_q, "eps_q_prior": eps_q_prior, "eps_gaap_q": eg[c], "eps_gaap_q_prior": eg[pr],
                 "dil_sh_m": round(sh[c] / 1000, 3), "dividend_q": dv[c]},
         "rows": {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "shares": t_s, "dividend": t_dv, "eps_gaap": t_eg,
                  "eps_adjusted": t_er, "cash": t_c, **({"midstream": t_mid} if mid else {}), **({"ep": t_ep} if ep else {})}}
    r = d["raw"]
    nr_mid = ("Midstream Gas & Liquids segment profit n/r: from the Q1 2010 release the Williams Partners segment holds the midstream "
              "business with the gas pipelines, and no release reports Midstream Gas & Liquids segment profit (scored at BASE)")
    nr_ep = ("Exploration & Production segment profit n/r: WPX Energy, the former segment, is in discontinued operations from this "
             "release (spun off 2011-12-31; scored at BASE)")
    eps_word = {"recurring": "recurring diluted", "adjusted": "adjusted diluted",
                "mtm": "GAAP diluted from continuing operations (the release's adjusted EPS also removes the mark-to-market effect, so "
                       "it is shown only)"}[measure]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "mid_pct": g1(r["mid_prior_m"], r["mid_m"]) if mid else None, "ep_pct": g1(r["ep_prior_m"], r["ep_m"]) if ep else None,
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": eps_q, "eps_q_prior": eps_q_prior, "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "mid_note": ((f"Midstream Gas & Liquids segment profit {fm(r['mid_m'])} vs {fm(r['mid_prior_m'])}"
                            + ("; growth over the year-ago loss's absolute value (the CAT rule)" if r["mid_prior_m"] < 0 else ""))
                           if mid else nr_mid),
              "ep_note": ((f"Exploration & Production segment profit {fm(r['ep_m'])} vs {fm(r['ep_prior_m'])}"
                           + ("; growth over the year-ago loss's absolute value (the CAT rule)" if r["ep_prior_m"] < 0 else ""))
                          if ep else nr_ep),
              "margin_note": (f"operating income {fm(r['oi_m'])}, income from continuing operations before income taxes {fm(r['pti_m'])}"
                              " (before the noncontrolling interests, SFAS No. 160; the year-ago quarter as the release recasts it)"),
              "eps_note": (f"{eps_word} {fmt(eps_q)} vs {fmt(eps_q_prior)}"
                           + (f" (GAAP from continuing operations {fmt(r['eps_gaap_q'])} vs {fmt(r['eps_gaap_q_prior'])})"
                              if measure != "mtm" else "")),
              "cash_note": f"cash and cash equivalents ${cash[c]:,.0f}M at the quarter's end (consolidated)",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    if measure != "mtm":
        rec(fy - 1, basis, er[4], eg[4], sid, p, t_er)
        if q == 4:
            rec(fy, basis, er[9], eg[9], sid, p, t_er)
    return p


RP = {}
RP["Q4 2009"] = prt("WB29", "0000950123-10-013944", "Q4 2009", 2009, 4, "Feb 18", "B3", "recurring", mid=True)
RP["Q1 2010"] = prt("WB31", "0000950123-10-044057", "Q1 2010", 2010, 1, "May 5", "B3", "recurring")
RP["Q2 2010"] = prt("WB33", "0000950123-10-069418", "Q2 2010", 2010, 2, "Jul 29", "B3", "recurring")
RP["Q3 2010"] = prt("WB35", "0000950123-10-097065", "Q3 2010", 2010, 3, "Oct 28", "B3", "adjusted")
RP["Q4 2010"] = prt("WB36", "0000950123-11-014944", "Q4 2010", 2010, 4, "Feb 17", "B3", "mtm")
RP["Q1 2011"] = prt("WB38", "0000950123-11-044894", "Q1 2011", 2011, 1, "May 4", "B3a", "mtm")
RP["Q2 2011"] = prt("WB40", "0000950123-11-072359", "Q2 2011", 2011, 2, "Aug 3", "B3a", "mtm")
RP["Q3 2011"] = prt("WB42", "0001193125-11-291306", "Q3 2011", 2011, 3, "Nov 1", "B3a", "mtm")
RP["Q4 2011"] = prt("WB44", "0001193125-12-073016", "Q4 2011", 2011, 4, "Feb 22", "B4", "adjusted", ep=False)
RP["Q1 2012"] = prt("WB47", "0001193125-12-182393", "Q1 2012", 2012, 1, "Apr 25", "B4", "adjusted", ep=False)
RP["Q2 2012"] = prt("WB49", "0001193125-12-329201", "Q2 2012", 2012, 2, "Aug 1", "B4", "adjusted", ep=False)
RP["Q3 2012"] = prt("WB50", "0001193125-12-444017", "Q3 2012", 2012, 3, "Oct 31", "B4", "adjusted", ep=False)
RP["Q4 2012"] = prt("WB51", "0001193125-13-067480", "Q4 2012", 2012, 4, "Feb 20", "B4", "adjusted", ep=False)
RP["Q1 2013"] = prt("WB53", "0001193125-13-204847", "Q1 2013", 2013, 1, "May 7", "B4", "adjusted", ep=False)
RP["Q2 2013"] = prt("WB54", "0001193125-13-312905", "Q2 2013", 2013, 2, "Jul 31", "B4", "adjusted", ep=False)
RP["Q3 2013"] = prt("WB55", "0001193125-13-419011", "Q3 2013", 2013, 3, "Oct 30", "B4", "adjusted", ep=False)
for q in ("Q4 2009", "Q1 2010", "Q2 2010", "Q3 2010", "Q4 2010"):
    assert "before the open" in next(p for p in PR if p["quarter"] == q)["release_time"], q
for p in PR[5:]:
    assert "after the close" in p["release_time"], p["quarter"]
# the measures in their own words
Q_ADJ_MTM = quote(RP["Q4 2010"], "Adjusted income from continuing operations reflects the removal of items considered unrepresentative of "
                  "ongoing operations and the effect of mark-to-market accounting and is a non-GAAP measure.")
for q in ("Q1 2011", "Q2 2011", "Q3 2011"):
    quote(RP[q], "Adjusted income from continuing operations reflects the removal of items considered unrepresentative of ongoing "
          "operations and the effect of mark-to-market accounting and is a non-GAAP measure.")
Q_ADJ_Q310 = quote(RP["Q3 2010"], "Adjusted income from continuing operations reflects the removal of items considered unrepresentative "
                   "of ongoing operations and is a non-GAAP measure.")
Q_ADJ_B4 = quote(RP["Q4 2011"], "Adjusted net income and adjusted income from continuing operations reflect the removal of items "
                 "considered unrepresentative of ongoing operations and are non-GAAP measures.")
Q_MID_NR = quote(RP["Q1 2010"], "Beginning with reporting in first-quarter 2010, Williams’ business segments for financial reporting "
                 "will be Exploration & Production, Williams Partners and Other.") if False else quote(
    RP["Q3 2010"], "Williams’ business segments for financial reporting are Williams Partners, Exploration & Production, and Other.")
Q_SEG09 = quote(RP["Q4 2009"], "For Williams Partners’ reporting beginning first-quarter 2010, its business segments will be Gas "
                "Pipeline and Midstream.")
Q_WPX_DISC = quote(RP["Q4 2011"], "This measure reflects reporting WPX Energy’s results in discontinued operations.")
assert [r["fy"] for r in REC if r["source"] == "WB29"] == [2008, 2009]
# the Q3 2010 release's adjusted EPS before the mark-to-market adjustment is the recurring measure renamed: its year to date ($0.89)
# is the sum of the recurring Q1 2010 ($0.37), Q2 2010 ($0.28) and the adjusted Q3 2010 ($0.24)
_q310 = next(p for p in PR if p["quarter"] == "Q3 2010")
assert round(0.37 + 0.28 + _q310["eps_q"], 2) == 0.89

# ── vintages: each year from the latest filing that reports it; the ten fiscal years to the latest one ────────────────────────────
I6 = r"^Item 6\. (\| )?Selected Financial Data$"


def item6(key):
    p = D[key]
    rv, t1 = row(p, r"Revenues ?(\(1\))?", I6)
    inc, t2 = row(p, r"Income (\(loss\) )?from continuing operations", I6, after=r"^Amounts attributable to The Williams Companies")
    eps, t3 = row(p, r"Income (\(loss\) )?from continuing operations", I6, after=r"^Diluted earnings \(loss\) per common share")
    return rv, inc, eps, [t1, t2, t3]


ST = r"^(CONSOLIDATED STATEMENT OF (INCOME|OPERATIONS)|Consolidated Statement of (Income|Operations))$"
CF = r"^CONSOLIDATED STATEMENT OF CASH FLOWS$"


def stmt_rows(key):
    p = D[key]
    rv, t1 = row(p, r"Total revenues", ST)
    oi, t2 = row(p, r"(Total operating income( \(loss\))?|Operating income( \(loss\))?)", ST)
    pti, t3 = row(p, r"Income( \(loss\))? from continuing operations before income taxes", ST)
    tax, t4 = row(p, r"Provision( \(benefit\))? for income taxes", ST)
    sh, t5 = row(p, r"Weighted-average shares \(thousands\)", ST, after=r"^Diluted earnings \(loss\) per common share")
    cfo, t6 = row(p, r"Net cash provided( \(used\))? by operating activities", CF)
    cx, t7 = row(p, r"Capital expenditures ?(\*|\(1\))?", CF)
    try:
        rp, _ = row(p, r"Purchase of treasury stock", CF, n=3)
    except AssertionError:
        rp = [0.0, 0.0, 0.0]
    return {"rev": rv, "oi": oi, "pti": pti, "tax": tax, "sh": sh, "cfo": cfo, "capex": [abs(x) for x in cx], "rp": [abs(x) for x in rp],
            "rows": [t1, t2, t3, t4, t5, t6, t7]}


SEGS = {"F2009": ["Exploration & Production", "Gas Pipeline", "Midstream Gas & Liquids", "Gas Marketing Services", "Other"],
        "R2010": ["Williams Partners", "Exploration & Production", "Other"],
        "F2010": ["Williams Partners", "Exploration & Production", "Other"],
        "R2011": ["Williams Partners", "Exploration & Production", "Midstream Canada & Olefins", "Other"],
        "F2011": ["Williams Partners", "Midstream Canada & Olefins", "Other"],
        "F2012": ["Williams Partners", "Williams NGL & Petchem Services", "Access Midstream Partners", "Other"]}


def _seg_block(p, blk):
    ls = lines(p)
    ks = [i for i, l in enumerate(ls) if l.strip() == blk and i > 0 and any(
        re.match(r"^(Total revenues|Segment profit|Segment revenues:|Revenues:)", ls[j]) for j in range(i + 1, min(i + 4, len(ls))))]
    assert ks, (p, blk)
    return ks[0]


def groups(key, fy):
    """Segment revenues (the segment note's 'Total revenues' rows of the last two year blocks; Other and eliminations left out)."""
    p = D[key]
    names = SEGS[key]
    k = len(names) + 2
    cur, t1 = row(p, r"Total revenues", start=_seg_block(p, str(fy)), n=k)
    pri, t2 = row(p, r"Total revenues", start=_seg_block(p, str(fy - 1)), n=len(cur))
    out = [[nm, round(cur[i] / 1000, 3), pct1(pri[i], cur[i]) if pri[i] else None] for i, nm in enumerate(names)
           if nm != "Other" and cur[i]]          # a segment with no revenues (Access Midstream Partners, an equity investment) left out
    return out, [t1, t2]


def why(key, lead, price):
    key0 = {"R2010": "F2009", "R2011": "F2010"}.get(key, key)      # a recast 8-K re-files Items 6-8 only: the 10-K's own words
    lo = joined(D[key0]).lower()
    assert "cyclical" not in lo and "cloud" not in lo, (key, "a 10-K that calls the business cyclical or names the cloud")
    q = [quote(D[key0], lead), quote(D[key0], price)]
    label = {"F2009": "FY2009 10-K", "R2010": "FY2009 10-K, as the 8-K of 2010-05-26 recasts it", "F2010": "FY2010 10-K",
             "R2011": "FY2010 10-K, as the 8-K of 2011-06-01 recasts it", "F2011": "FY2011 10-K", "F2012": "FY2012 10-K"}[key]
    return " ".join(f"'{x}'" for x in q) + (f" (the {label}'s own words; no Williams 10-K of FY2006-FY{2009 if key in ('F2009', 'R2010') else 2010 if key in ('F2010', 'R2011') else 2011 if key == 'F2011' else 2012} uses the word cyclical, "
                                            "so DURABLE, the MU rule)")


def excluded_test():
    """Each GAAP year a B3a or B4 vintage keeps faces the AAPL FY2002 test and its mirror on the items the latest release on any basis
    lists for it (the recurring or adjusted income against the GAAP income from continuing operations of that release), against the
    vintage's own income: none is distorted (asserted below)."""


NORM = ("diluted EPS from continuing operations, each year from the latest filing that reports it, at the company's recurring or adjusted "
        "EPS (income from continuing operations excluding the items it lists as nonrecurring or unrepresentative of ongoing operations) "
        "where a filing on the vintage's basis prints it (the ACN rule), GAAP otherwise; the company's figures 'after' or 'including' "
        "mark-to-market adjustments also remove the recurring mark-to-market effect of its derivatives, so they are not used (the NEE and "
        "PEP 2008 core rule); a year that is a loss on the vintage's basis is excluded (the MU and NEM rule)")
LBL = {"F2009": "the FY2009 10-K", "R2010": "the 8-K of 2010-05-26", "F2010": "the FY2010 10-K", "R2011": "the 8-K of 2011-06-01",
       "F2011": "the FY2011 10-K", "F2012": "the FY2012 10-K"}
OLDV = f["history_vintages"]
VV = []


def vintage(key, fy, basis, lead, price, kind_text, business_line):
    pubd = SOURCES[SID[key]]["published"]
    rv6, inc6, eps6, t6 = item6(key)
    years = list(range(fy, fy - 5, -1))
    gaap, inc, rev = dict(zip(years, eps6)), dict(zip(years, inc6)), dict(zip(years, rv6))
    st = stmt_rows(key)
    prev = VV[-1]["out"] if VV else OLDV[-1]
    eps, src_, excl = {}, {}, {}
    for y in years:
        same = [r for r in REC + [dict(r) for r in f["recurring_eps"]] if r["fy"] == y and r["basis"] == basis and r["published"] <= pubd]
        if same:
            r = max(same, key=lambda r: r["published"])
            assert r["eps_gaap"] == gaap[y], (key, y, "the recurring figure's GAAP twin must equal the vintage's", r["eps_gaap"], gaap[y])
            eps[y], src_[y] = r["eps"], r["source"]
        elif gaap[y] < 0:
            excl[y] = (f"a loss: ${gaap[y]:.2f} a diluted share from continuing operations ({LBL[key]}, the latest filing that reports "
                       "the year), and no figure excluding only its listed items on this basis is published (the releases' adjusted EPS "
                       "also removes the mark-to-market effect), so it is excluded (the MU and NEM rule)").replace(f"${gaap[y]:.2f}",
                                                                                                                f"$({-gaap[y]:.2f})")
            src_[y] = SID[key]
        else:
            eps[y], src_[y] = gaap[y], SID[key]
    # earlier years from the latest earlier vintage, the ten fiscal years to the latest one (2005 on: FY2004 excluded, FY2003 a loss)
    pe = {int(k): v for k, v in prev["eps_normalized"].items()}
    for y in sorted(pe):
        if y not in years and y >= max(2005, fy - 9):
            eps[y], src_[y] = pe[y], prev["eps_sources"][str(y)]
            gaap[y] = prev["eps_gaap"][str(y)]
    sh = {}
    sh_src = {}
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
    kept = sorted(y for y in eps if y >= 2005)
    v = {"key": key, "fy": fy, "basis": basis, "pub": pubd, "gaap": gaap, "inc": inc, "eps": eps, "eps_src": src_, "excl": excl,
         "st": st, "sh": sh, "sh_src": sh_src, "rev": revs, "rsrc": rsrc, "rows": t6 + grows, "groups": gr, "prev": prev}
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    allyears = sorted(set(kept) | set(excl))
    out = {
        "published": pubd, "basis": basis,
        "sources": sorted({SID[key]} | {s for s in src_.values()} | set(sh_src.values()) | set(rsrc.values()) | {"WB15", "WB16"},
                          key=lambda s: -int(s[2:])),
        "company": "The Williams Companies, Inc.", "exchange": "NYSE", "symbol": "WMB", "business_line": business_line,
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in allyears},
        "eps_normalized": {str(y): eps[y] for y in kept}, "eps_gaap": {str(y): gaap[y] for y in allyears},
        "eps_sources": {str(y): src_[y] for y in allyears}, "eps_excluded": {str(y): t for y, t in excl.items()},
        "eps_first_excluded": prev["eps_first_excluded"],
        "revenue_usd_b": {str(y): revs[y] for y in allyears}, "revenue_sources": {str(y): rsrc[y] for y in allyears},
        "diluted_shares_m": {str(y): sh[y] for y in allyears if y in sh}, "shares_sources": {str(y): sh_src[y] for y in allyears if y in sh},
        "shares_note": "diluted weighted-average shares, millions (each statement of income or operations)",
        "normalization": NORM, "pe_window_start": "2005-01-01",
        "prev_fy_op_margin": m(st["oi"][0], st["rev"][0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} operating income ${st['oi'][0]:,.1f}M / total revenues ${st['rev'][0]:,.1f}M "
                                   f"({LBL[key]}), the operating margin"),
        "check_pretax_margin": m(st["pti"][0], st["rev"][0]),
        "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes ${st['pti'][0]:,.1f}M / revenues "
                              f"${st['rev'][0]:,.1f}M (before the noncontrolling interests, SFAS No. 160), so the check overstates "
                              "Williams' own EPS"),
        "tax_rate": round(st["tax"][0] / st["pti"][0], 4),
        "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes ${st['tax'][0]:,.1f}M / pre-tax income ${st['pti'][0]:,.1f}M",
        "prev_fy_sales_growth": pct1(st["rev"][1], st["rev"][0]),
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((st["cfo"][0] - st["capex"][0]) / 1000, 3),
        "fcf_note": (f"net cash provided by operating activities ${st['cfo'][0]:,.1f}M less capital expenditures ${st['capex'][0]:,.1f}M "
                     "(consolidated, Williams Partners included)"),
        "cash_return_text": (f"purchases of treasury stock ${st['rp'][0]:,.0f}M in {fy}" if st["rp"][0] else
                             f"no purchases of treasury stock in {fy}") + " (the statement of cash flows)",
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the segment note; Other and eliminations left out)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "DURABLE", "kind_text": kind_text,
        "why": why(key, lead, price), "rows": t6 + grows + st["rows"],
    }
    v["out"] = out
    VV.append(v)
    return out


L09 = ("We are a natural gas company originally incorporated under the laws of the state of Nevada in 1949 and reincorporated under the "
       "laws of the state of Delaware in 1987.")
P09 = ("Prices for NGLs, natural gas and other commodities are volatile and this volatility could adversely affect our financial results, "
       "cash flows, access to capital and ability to maintain existing businesses.")
L10 = ("We are primarily an integrated natural gas company originally incorporated under the laws of the state of Nevada in 1949 and "
       "reincorporated under the laws of the state of Delaware in 1987.")
P10 = ("Prices for NGLs, natural gas and other commodities, including oil, are volatile and this volatility could adversely affect our "
       "financial results, cash flows, access to capital and ability to maintain existing businesses.")
L11 = ("We are an energy infrastructure company focused on connecting North America’s hydrocarbon resource plays to growing markets for "
       "natural gas, NGLs, and olefins.")
P11 = ("Prices for NGLs, natural gas and other commodities, including oil, are volatile and this volatility could adversely affect our "
       "financial results, cash flows, access to capital and ability to maintain our existing businesses.")
L12 = ("We are primarily an energy infrastructure company focused on connecting North America’s significant hydrocarbon resource plays to "
       "growing markets for natural gas, NGLs, and olefins.")
P12 = ("Prices for NGLs, olefins, natural gas, oil and other commodities, are volatile and this volatility could adversely affect our "
       "financial results, cash flows, access to capital and ability to maintain our existing businesses.")
K_EP = "A natural gas producer, gatherer, processor and pipeline company"
K_INF = "An energy infrastructure company: interstate gas pipelines, gathering and processing, NGLs and olefins"
BL_EP = ("natural gas exploration and production (Exploration & Production) and, through Williams Partners L.P. (consolidated), interstate "
         "gas pipelines and midstream gathering and processing; Canadian midstream and olefins")
BL_INF = ("interstate gas pipelines, gathering and processing, NGLs and olefins, mostly through Williams Partners L.P. (consolidated, "
          "Williams its general partner)")
V = []
V.append(vintage("F2009", 2009, "B3", L09, P09, K_EP, BL_EP))
V.append(vintage("R2010", 2009, "B3", L09, P09, K_EP, BL_EP))
V.append(vintage("F2010", 2010, "B3", L10, P10, K_EP, BL_EP))
V.append(vintage("R2011", 2010, "B3a", L10, P10, K_EP, BL_EP))
V.append(vintage("F2011", 2011, "B4", L11, P11, K_INF, BL_INF + "; WPX Energy, Inc. spun off on 2011-12-31"))
V.append(vintage("F2012", 2012, "B4", L12, P12, K_INF, BL_INF + "; an equity interest in Access Midstream Partners from 2012-12-20"))
# the R2010 recast changes the segments only: every consolidated figure the models read equals the FY2009 10-K's (asserted)
for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "prev_fy_op_margin", "check_pretax_margin", "tax_rate",
          "prev_fy_sales_growth", "fcf_b"):
    assert V[0][k] == V[1][k], k
assert V[1]["eps_excluded"] == {}
# the published figures of each vintage, as the README states them
assert V[0]["eps_normalized"] == {"2005": 0.75, "2006": 0.55, "2007": 1.37, "2008": 2.18, "2009": 0.9}, V[0]["eps_normalized"]
assert set(V[2]["eps_excluded"]) == {"2010"} and V[2]["eps_normalized"]["2009"] == 0.9, V[2]
assert set(V[3]["eps_excluded"]) == {"2010"} and V[3]["eps_normalized"] == {"2005": 0.75, "2006": 0.54, "2007": 1.37, "2008": 2.37,
                                                                          "2009": 0.76}, V[3]["eps_normalized"]
assert V[4]["eps_normalized"] == {"2005": 0.75, "2006": 0.54, "2007": 1.0, "2008": 0.9, "2009": 0.35, "2010": 0.91, "2011": 1.23}, V[4]
assert V[5]["eps_normalized"] == {"2005": 0.75, "2006": 0.54, "2007": 1.0, "2008": 0.9, "2009": 0.35, "2010": 0.91, "2011": 1.23,
                                  "2012": 1.11}, V[5]
for v in V:
    assert min(v["eps_gaap"]) == "2005"

# the GAAP years the B3a and B4 vintages keep face the AAPL FY2002 test and its mirror on the items the year's latest Q4 release lists
# (its recurring income against its GAAP income from continuing operations, attributable to Williams, millions), against the vintage's
# own income from continuing operations: none is distorted (2006 on B3a; 2007, 2008 and 2009 on B4)
TEST = {}
for y, acc, col in ((2006, "0000950134-08-003133", 4), (2007, "0000950134-08-003133", 9), (2008, "0000950134-09-003256", 9),
                    (2009, "0000950123-10-013944", 9)):
    p = path(acc, "EX-99.1__*.rows.txt")
    gi, tg = row(p, r"Income( \(loss\))? from continuing operations( attributable to The Williams Companies, Inc\.)?( available to common "
                 r"stockholders)?", REL_REC, n=10)
    ri, tr = row(p, r"Recurring income from continuing operations available to common stockholders", REL_REC, n=10)
    items = round(ri[col] - gi[col], 1)                 # net charges (positive) or net gains (negative) after tax
    for v in VV:
        if v["basis"] in ("B3a", "B4") and y in v["inc"] and v["eps"].get(y) == v["gaap"].get(y):
            own = v["inc"][y]
            assert items < own and -items < own + items, (v["key"], y, items, own)
            TEST[(v["key"], y)] = {"items_after_tax_m": items, "income_m": own, "rows": [tg, tr]}
assert {k for k in TEST} >= {("R2011", 2006), ("F2011", 2007), ("F2011", 2008), ("F2011", 2009)}, sorted(TEST)

# ── a Q4 print's full year extends the history from its release until the 10-K: a weekly date falls between each Q4 release and its
# 10-K (2010-02-19, 2011-02-18, 2012-02-24, 2013-02-22); the release's year columns. FY2010 is a loss on B3 (excluded, no figure
# without only its items: the adjusted EPS also removes the mark-to-market effect); the Q4 2011 release is on B4 and restates 2010 ──
for q, key in (("Q4 2009", "F2009"), ("Q4 2010", "F2010"), ("Q4 2011", "F2011"), ("Q4 2012", "F2012")):
    pp = next(x for x in PR if x["quarter"] == q)
    p = RP[q]
    days = [d for d in TDAYS if pp["published"] < d < SOURCES[SID[key]]["published"]]
    assert days, (q, "no trading day between the Q4 print and its 10-K")
    rv, t1 = row(p, r"(Total revenues|Revenues)", REL_ST, n=10)
    oi, t2 = row(p, r"Operating income( \(loss\))?", REL_ST, n=10)
    pti, t3 = row(p, r"Income( \(loss\))? from continuing operations before income taxes", REL_ST, n=10)
    tax, t4 = row(p, r"Provision( \(benefit\))? for income taxes", REL_ST, n=10)
    sh, t5 = row(p, r"Weighted-average number of shares used in computations? \(thousands\)", REL_ST, n=10)
    eg, t7 = row(p, r"Income (\(loss\) )?from continuing operations", REL_ST, after=r"^Diluted earnings \(loss\) per common share", n=10)
    fy = pp["fy"]
    if pp["eps_measure"] == "gaap":
        er, t6 = [None] * 10, pp["rows"]["eps_adjusted"]
    else:
        er, t6 = row(p, r"(Recurring|Adjusted) diluted earnings( \(loss\))? per common share( \[2\])?", REL_REC, n=10)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    word = "recurring" if pp["eps_measure"] == "recurring" else "adjusted"
    a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": er[9], "eps_gaap": eg[9], "revenue_usd_b": round(rv[9] / 1000, 6),
         "diluted_shares_m": round(sh[9] / 1000, 3), "margin": m(oi[9], rv[9]),
         "margin_note": f"FY{fy % 100:02d} operating income ${oi[9]:,.0f}M / revenues ${rv[9]:,.0f}M (the {q} release)",
         "pretax_margin": m(pti[9], rv[9]),
         "pretax_note": f"FY{fy % 100:02d} income from continuing operations before income taxes ${pti[9]:,.0f}M / revenues ${rv[9]:,.0f}M (the {q} release)",
         "tax_rate": round(tax[9] / pti[9], 4),
         "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes ${tax[9]:,.0f}M / pre-tax income ${pti[9]:,.0f}M (the {q} release)",
         "sales_growth": pct1(rv[4], rv[9]), "rows": [t1, t2, t3, t4, t5, t6, t7]}
    if er[9] is None:
        a["note"] = (f"the {q} release's full year, used until the year's 10-K is public; GAAP from continuing operations "
                     f"$({-eg[9]:.2f}) a diluted share, a loss, and the release's only adjusted EPS also removes the mark-to-market "
                     "effect, so the year is excluded; the release prints no cash flow statement, so free cash flow stays the vintage's")
        a["excluded"] = (f"a loss: $({-eg[9]:.2f}) a diluted share from continuing operations (the {q} release, until the 10-K), and no "
                         "figure excluding only its listed items on this basis is published (the release's adjusted EPS also removes "
                         "the mark-to-market effect), so it is excluded (the MU and NEM rule)")
    else:
        a["note"] = (f"the {q} release's full year, used until the year's 10-K is public; EPS the company's {word} diluted EPS "
                     f"${er[9]:.2f} (GAAP from continuing operations ${eg[9]:.2f}); the release prints no cash flow statement, so free "
                     "cash flow stays the vintage's")
    if q == "Q4 2011":                         # B4: the release restates 2010 (WPX discontinued) until the FY2011 10-K
        a["restates"] = {"2010": {"eps": er[4], "eps_gaap": eg[4], "revenue_usd_b": round(rv[4] / 1000, 6),
                                  "diluted_shares_m": round(sh[4] / 1000, 3),
                                  "note": (f"FY10 restated by the {q} release with WPX Energy in discontinued operations (B4): adjusted "
                                           f"diluted EPS ${er[4]:.2f} (GAAP from continuing operations ${eg[4]:.2f}), revenues "
                                           f"${rv[4]:,.0f}M")}}
        a["note"] += (f"; it restates FY10 on its basis (WPX Energy discontinued), adjusted ${er[4]:.2f}; the years before keep the "
                      "vintage's figures (a seam, as published)")
    pp["fy_actual"] = a
assert [x["fy_actual"]["eps"] for x in PR if "fy_actual" in x] == [0.9, None, 1.23, 1.11]
assert next(x for x in PR if x["quarter"] == "Q4 2011")["fy_actual"]["restates"]["2010"]["eps"] == 0.91

# ── EPS guides on the history's measure ('eps_guides', midpoint) and ranges shown only ('display_guides') ───────────────────────────
EG, DG = [], []
G0910 = path("0000950123-09-042261", "EX-99.1__*.rows.txt")
Q309 = path("0000950123-09-054485", "EX-99.1__*.rows.txt")


def eguide(fy, sid, p, row_txt, lo, hi, basis, doc, basis_quote, label="Recurring EPS"):
    qt = quote(p, row_txt)
    g = {"fy": fy, "published": (SOURCES.get(sid) or old["sources"][sid])["published"], "source": sid, "doc": doc, "eps_guide": [lo, hi],
         "basis": basis, "quote": qt, "basis_quote": basis_quote}
    if label != "Recurring EPS":
        g["label"] = label
    EG.append(g)


def dguide(fy, sid, p, s, lo, hi, doc):
    qt = quote(p, s)
    DG.append({"fy": fy, "published": (SOURCES.get(sid) or old["sources"][sid])["published"], "source": sid, "doc": doc,
               "eps_guide": [lo, hi], "quote": qt, "basis_note": "adjusted for the effect of mark-to-market accounting"})


_bq = "Amounts have been recast to reflect certain Venezuela operations as discontinued operations."
eguide(2010, "WB28", G0910, "Recurring EPS | 0.82 – $1.92 | 1.09 – $2.64", 0.82, 1.92, "B3", "8-K of 2009-09-10", _bq)
eguide(2011, "WB28", G0910, "Recurring EPS | 0.82 – $1.92 | 1.09 – $2.64", 1.09, 2.64, "B3", "8-K of 2009-09-10", _bq)
dguide(2010, "WB28", G0910, "Recurring Adj. Earnings Per Share* | 0.75 - $0.90 | 0.80 - $1.90 | 1.10 - $2.65", 0.80, 1.90, "8-K of 2009-09-10")
dguide(2011, "WB28", G0910, "Recurring Adj. Earnings Per Share* | 0.75 - $0.90 | 0.80 - $1.90 | 1.10 - $2.65", 1.10, 2.65, "8-K of 2009-09-10")
dguide(2010, "WB26", Q309, "Recurring Adj. Earnings Per Share* | $0.95 - $1.00 | $0.80 - $1.90 | $1.10 - $2.65", 0.80, 1.90, "Q3 2009 release")
dguide(2011, "WB26", Q309, "Recurring Adj. Earnings Per Share* | $0.95 - $1.00 | $0.80 - $1.90 | $1.10 - $2.65", 1.10, 2.65, "Q3 2009 release")
_r = RP["Q4 2009"]
dguide(2010, "WB29", _r, "Recurring Adj. Earnings Per Share(2) | 0.80 | 1.35 | 1.90 | 1.10 | 1.87 | 2.65", 0.80, 1.90, "Q4 2009 release")
dguide(2011, "WB29", _r, "Recurring Adj. Earnings Per Share(2) | 0.80 | 1.35 | 1.90 | 1.10 | 1.87 | 2.65", 1.10, 2.65, "Q4 2009 release")
_r = RP["Q1 2010"]
_bq10 = quote(_r, "Recurring income from continuing ops | 610 – 940 | 685 – 1,495 | 845 – 2,025")
eguide(2010, "WB31", _r, "Recurring EPS | 1.02 – 1.57 | 1.14 – 2.49 | 1.40 – 3.35", 1.02, 1.57, "B3", "Q1 2010 release", _bq10)
eguide(2011, "WB31", _r, "Recurring EPS | 1.02 – 1.57 | 1.14 – 2.49 | 1.40 – 3.35", 1.14, 2.49, "B3", "Q1 2010 release", _bq10)
dguide(2010, "WB31", _r, "Recurring Adj. Earnings Per Share (4) | 1.00 | 1.28 | 1.55 | 1.15 | 1.83 | 2.50 | 1.40 | 2.38 | 3.35", 1.00, 1.55, "Q1 2010 release")
dguide(2011, "WB31", _r, "Recurring Adj. Earnings Per Share (4) | 1.00 | 1.28 | 1.55 | 1.15 | 1.83 | 2.50 | 1.40 | 2.38 | 3.35", 1.15, 2.50, "Q1 2010 release")
_r = RP["Q2 2010"]
dguide(2010, "WB33", _r, "Recurring Adj. Earnings Per Share (4) | 1.00 | 1.23 | 1.45 | 1.15 | 1.83 | 2.50 | 1.40 | 2.38 | 3.35", 1.00, 1.45, "Q2 2010 release")
dguide(2011, "WB33", _r, "Recurring Adj. Earnings Per Share (4) | 1.00 | 1.23 | 1.45 | 1.15 | 1.83 | 2.50 | 1.40 | 2.38 | 3.35", 1.15, 2.50, "Q2 2010 release")
G1009 = path("0000950123-10-086524", "EX-99.1__*.rows.txt")
src("WB34", "0000950123-10-086524", "Williams 8-K: earnings and capital expenditure guidance updated for the current and the next two "
    "years (Item 7.01)", "EPS guides: adjusted EPS before mark-to-market adjustments (used) and after them (shown)")
_bq = quote(G1009, "Adjusted income from continuing ops | 615 - 735 | 505 - 985 | 575 - 1,210")
eguide(2010, "WB34", G1009, "Adjusted EPS before MTM | 1.03 - 1.23 | 0.84 - 1.64 | 0.95 - 2.00", 1.03, 1.23, "B3", "8-K of 2010-09-16", _bq,
       "Adjusted EPS before MTM")
eguide(2011, "WB34", G1009, "Adjusted EPS before MTM | 1.03 - 1.23 | 0.84 - 1.64 | 0.95 - 2.00", 0.84, 1.64, "B3", "8-K of 2010-09-16", _bq,
       "Adjusted EPS before MTM")
dguide(2010, "WB34", G1009, "Adjusted Diluted EPS | 1.00 - 1.20 | 0.85 - 1.65 | 0.95 - 2.00", 1.00, 1.20, "8-K of 2010-09-16")
dguide(2011, "WB34", G1009, "Adjusted Diluted EPS | 1.00 - 1.20 | 0.85 - 1.65 | 0.95 - 2.00", 0.85, 1.65, "8-K of 2010-09-16")
_r = RP["Q3 2010"]
_bq = quote(_r, "Adjusted income from continuing ops | 615 - 735 | 535 - 955 | 605 - 1,210")
eguide(2010, "WB35", _r, "Adjusted EPS | $1.03 - 1.23 | $0.89 - 1.59 | $1.00 - 2.00", 1.03, 1.23, "B3", "Q3 2010 release", _bq, "Adjusted EPS")
eguide(2011, "WB35", _r, "Adjusted EPS | $1.03 - 1.23 | $0.89 - 1.59 | $1.00 - 2.00", 0.89, 1.59, "B3", "Q3 2010 release", _bq, "Adjusted EPS")
dguide(2010, "WB35", _r, "Adjusted Inc. from cont ops incl. MTM adj. EPS | $1.00 - 1.20 | $0.90 - 1.60 | $1.00 - 2.00", 1.00, 1.20, "Q3 2010 release")
dguide(2011, "WB35", _r, "Adjusted Inc. from cont ops incl. MTM adj. EPS | $1.00 - 1.20 | $0.90 - 1.60 | $1.00 - 2.00", 0.90, 1.60, "Q3 2010 release")
# FY2011 from the Q4 2010 release on: the adjusted ranges also remove the mark-to-market effect (each release's footnote): shown only
for q, sid, s, lo, hi in (("Q4 2010", "WB36", "Adjusted Diluted Earnings Per Share (3) | 1.05 | 1.40 | 1.75 | 1.20 | 1.75 | 2.30", 1.05, 1.75),
                          ("Q1 2011", "WB38", "Adjusted Diluted Earnings Per Share (3) | 1.25 | 1.55 | 1.85 | 1.45 | 1.95 | 2.45", 1.25, 1.85),
                          ("Q2 2011", "WB40", "Adjusted Diluted Earnings Per Share (4) | 1.35 | 1.60 | 1.85 | 1.45 | 1.95 | 2.45", 1.35, 1.85),
                          ("Q3 2011", "WB42", "Adjusted Diluted Earnings Per Share (4) | 1.40 | 1.53 | 1.65", 1.40, 1.65)):
    dguide(2011, sid, RP[q], s, lo, hi, f"{q} release")
quote(RP["Q4 2010"], "Adjusted Segment Profit and Adjusted Diluted EPS are adjusted to remove items considered unrepresentative of ongoing "
      "operations and the effect of mark-to-market accounting and are non- GAAP m") if False else None
G1109 = path("0000950123-11-085254", "EX-99.1__*.rows.txt")
src("WB41", "0000950123-11-085254", "Williams 8-K: guidance updated for the current year and given for the next two, the latter "
    "assuming the separation of Exploration & Production (Item 7.01)", "EPS guides: adjusted EPS (2011 shown; 2012-2013 after the "
    "separation, used)")
dguide(2011, "WB41", G1109, "Adjusted Diluted Earnings Per Share (1) | 1.35 | 1.60 | 1.85", 1.35, 1.85, "8-K of 2011-09-19")
# 2012-2013 after the separation (B4): the reconciliation's adjusted EPS, with no mark-to-market adjustment (none is applicable once
# Exploration & Production is out; the adjustments are '—'), so the history's measure on B4
_bq = quote(G1109, "PRE E&P SEPARATION | POST E&P SEPARATION — DOES NOT INCLUDE EXPL. & PROD.")
_rw = "Adjusted diluted EPS | 1.35 | 1.60 | 1.85 | 1.15 | 1.38 | 1.60 | 1.15 | 1.48 | 1.80"
eguide(2012, "WB41", G1109, _rw, 1.15, 1.60, "B4", "8-K of 2011-09-19", _bq, "Adjusted diluted EPS")
eguide(2013, "WB41", G1109, _rw, 1.15, 1.80, "B4", "8-K of 2011-09-19", _bq, "Adjusted diluted EPS")
_r = RP["Q3 2011"]
_rw = "Adjusted diluted EPS | 1.40 | 1.53 | 1.65 | 1.15 | 1.35 | 1.55 | 1.20 | 1.45 | 1.70"
eguide(2012, "WB42", _r, _rw, 1.15, 1.55, "B4", "Q3 2011 release", quote(_r, "POST E&P SEPARATION"), "Adjusted diluted EPS")
eguide(2013, "WB42", _r, _rw, 1.20, 1.70, "B4", "Q3 2011 release", "POST E&P SEPARATION", "Adjusted diluted EPS")
for q, sid, rw, rng in (("Q4 2011", "WB44", "Adjusted diluted EPS | 1.15 | 1.38 | 1.60 | 1.30 | 1.55 | 1.80", {2012: (1.15, 1.60), 2013: (1.30, 1.80)}),):
    for y, (lo, hi) in rng.items():
        eguide(y, sid, RP[q], rw, lo, hi, "B4", f"{q} release", Q_ADJ_B4, "Adjusted diluted EPS")
G1203 = path("0001193125-12-122122", "EX-99.1__*.rows.txt")
src("WB46", "0001193125-12-122122", "Williams 8-K: guidance updated for the current and the next year and given for the one after "
    "(Item 7.01)", "EPS guides: adjusted EPS")
_bq = quote(G1203, "This press release includes certain financial measures – adjusted segment profit, adjusted earnings and adjusted "
            "earnings per share – that are non-GAAP financial measures as defined under the rules of the Securities and Exchange "
            "Commission.")
for y, lo, hi in ((2012, 1.15, 1.55), (2013, 1.35, 1.75)):
    eguide(y, "WB46", G1203, "Adjusted diluted EPS | 1.15 | 1.35 | 1.55 | 1.35 | 1.55 | 1.75 | 1.55 | 1.80 | 2.05", lo, hi, "B4",
           "8-K of 2012-03-20", _bq, "Adjusted diluted EPS")
for y, lo, hi in ((2012, 1.20, 1.60), (2013, 1.35, 1.75)):
    eguide(y, "WB47", RP["Q1 2012"], "Adjusted diluted EPS | 1.20 | 1.40 | 1.60 | 1.35 | 1.55 | 1.75 | 1.55 | 1.83 | 2.10", lo, hi, "B4",
           "Q1 2012 release", quote(RP["Q1 2012"], "Adjusted income from continuing operations reflects the removal of items considered "
                                    "unrepresentative of ongoing operations and are non-GAAP measures."), "Adjusted diluted EPS")
G1207 = path("0001193125-12-310220", "EX-99.1__*.rows.txt")
src("WB48", "0001193125-12-310220", "Williams 8-K: guidance and preliminary estimates for the second quarter (Item 2.02; the estimates "
    "are no print)", "EPS guides: adjusted EPS")
_bq = quote(G1207, "Adjusted Segment Profit and Adjusted Diluted EPS are adjusted to remove items considered unrepresentative of ongoing "
            "operations and are non-GAAP measures.")
for y, lo, hi in ((2012, 1.05, 1.25), (2013, 1.20, 1.55)):
    eguide(y, "WB48", G1207, "Adjusted diluted EPS | 1.05 | 1.15 | 1.25 | 1.20 | 1.38 | 1.55 | 1.70 | 1.95 | 2.20", lo, hi, "B4",
           "8-K of 2012-07-23", _bq, "Adjusted diluted EPS")
    eguide(y, "WB49", RP["Q2 2012"], "Adjusted diluted EPS | 1.05 | 1.15 | 1.25 | 1.20 | 1.38 | 1.55 | 1.70 | 1.95 | 2.20", lo, hi, "B4",
           "Q2 2012 release", quote(RP["Q2 2012"], "Adjusted income from continuing operations reflects the removal of items "
                                     "considered unrepresentative of ongoing operations and is a non-GAAP measure."), "Adjusted diluted EPS")
for y, lo, hi in ((2012, 1.05, 1.25), (2013, 1.05, 1.45)):
    eguide(y, "WB50", RP["Q3 2012"], "Adjusted diluted EPS | 1.05 | 1.15 | 1.25 | 1.05 | 1.25 | 1.45 | 1.45 | 1.70 | 1.95", lo, hi, "B4",
           "Q3 2012 release", quote(RP["Q3 2012"], "Adjusted income from continuing operations reflects the removal of items considered "
                                    "unrepresentative of ongoing operations and is a non-GAAP measure."), "Adjusted diluted EPS")
eguide(2013, "WB51", RP["Q4 2012"], "Adjusted diluted EPS | 0.75 | 0.95 | 1.15 | 1.20 | 1.45 | 1.70", 0.75, 1.15, "B4", "Q4 2012 release",
       quote(RP["Q4 2012"], "Adjusted income from continuing operations reflects the removal of items considered unrepresentative of "
             "ongoing operations and is a non-GAAP measure."), "Adjusted diluted EPS")
# the Q1 2013 release states midpoints only ('Guidance ranges for 2013-14 are available in the Data Book', not filed): a point
_bq = quote(RP["Q1 2013"], "Guidance ranges for 2013-14 are available in the Data Book.")
eguide(2013, "WB53", RP["Q1 2013"], "Adjusted diluted EPS | 0.73 | 1.30", 0.73, 0.73, "B4", "Q1 2013 release", _bq, "Adjusted diluted EPS")
eguide(2013, "WB54", RP["Q2 2013"], "Adjusted Diluted Earnings Per Share (5) | 0.70 | 0.75 | 0.80 | 1.00 | 1.15 | 1.30 | 1.35 | 1.55 | 1.75",
       0.70, 0.80, "B4", "Q2 2013 release", quote(RP["Q2 2013"], "Adjusted income from continuing operations reflects the removal of "
                                                  "items considered unrepresentative of ongoing operations and is a non-GAAP measure."),
       "Adjusted Diluted Earnings Per Share")
eguide(2013, "WB55", RP["Q3 2013"], "Adjusted Earnings Per Share (5)(6) | 0.80 | 0.83 | 0.85 | 1.00 | 1.10 | 1.20 | 1.35 | 1.50 | 1.65",
       0.80, 0.85, "B4", "Q3 2013 release", quote(RP["Q3 2013"], "Adjusted income from continuing operations reflects the removal of "
                                                  "items considered unrepresentative of ongoing operations and is a non-GAAP measure."),
       "Adjusted Earnings Per Share")
EG.sort(key=lambda g: (g["published"], g["fy"]))
DG.sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends: each print's quarterly common dividend (the release's statement row) ──
DV = [{"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
       "note": f"${p['raw']['dividend_q']:g} a quarter, ${p['raw']['dividend_q'] * 4:.2f} a year: the {p['quarter']} release's 'Common "
               f"dividends per share' for the quarter"} for p in PR]

# ── the WPX Energy spin-off: Yahoo's 10000:8152 factor of 2012-01-03 (the first day Williams traded without WPX); its source is the 8-K
# of 2011-12-01, which set the ratio, the record date and the distribution date before it (the completion 8-K came after the close on
# 2012-01-06, after the factor's date, and is not used) ──
SP11 = path("0001193125-11-327408", "EX-99.1__*.rows.txt")
src("WB43", "0001193125-11-327408", "Williams 8-K: the spin-off of WPX Energy, Inc. approved, with its distribution ratio, record "
    "date and distribution date (Item 8.01)", "the distribution of WPX Energy common stock (one share for every three Williams shares)")
_q = quote(SP11, "The Williams Board has declared a dividend of one share of WPX Energy common stock for every three shares of Williams "
           "common stock held by its stockholders as of 5 p.m. EST on Dec. 14, 2011. Subject to the satisfaction of certain conditions, "
           "the distribution will occur on Dec. 31, 2011.")
_q2 = quote(SP11, "On Jan. 3, 2012, WPX will begin trading “regular way” under the symbol “WPX.”")
y = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
     for v in chart["events"]["splits"].values()}
assert round(y["2012-01-03"], 4) == 1.2267 and SOURCES["WB43"]["published"] < "2012-01-03"
DIST = [{"effective": "2012-01-03", "yahoo_factor": 1.2267, "source": "WB43", "kind": "spin-off",
         "note": (f"the spin-off of WPX Energy, Inc. (NYSE: WPX): '{_q}' '{_q2}' (8-K {SOURCES['WB43']['filed']}, WB43); Yahoo books "
                  "it as a 10000:8152 split on 2012-01-03, the first day the stock traded without WPX; it is not a split, so from that "
                  "date its factor is undone for the days before it and prices stay as traded (the window's days before it with WPX, "
                  "the SO Mirant and OKE ONE Gas reading); per-share facts are not restated, and the history keeps WPX until a filing "
                  "restates it (the Q4 2011 release, B4)")}]

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "recurring_eps", "eps_guides", "display_guides", "dividends"):
    assert all(x["published"] <= "2009-12-31" for x in old[k]), k
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["recurring_eps"] = sorted(old["recurring_eps"] + REC, key=lambda r: (r["published"], r["fy"]))
f["eps_guides"] = sorted(old["eps_guides"] + EG, key=lambda g: (g["published"], g["fy"]))
f["display_guides"] = sorted(old["display_guides"] + DG, key=lambda g: (g["published"], g["fy"]))
f["dividends"] = old["dividends"] + DV
f["distributions"] = DIST
f["price_basis"] = ("Yahoo WMB, adjusted for its later factors: the 1000:918 factor of 2001-04-24 (the Williams Communications "
                    "distribution) precedes the P/E window (2005-01-01 on); the 10000:8152 factor of 2012-01-03 (the WPX Energy spin-off) "
                    "is the 'distributions' record: before it the builder multiplies Yahoo's close by it, and from it the factor is undone "
                    "for the days before it, so every close is as traded")
f["_doc"] = old["_doc"].replace("gen_wmb.py from", "gen_wmb.py (2008-2009) and gen_wmb_1013.py (2010-2013) from")
for k, v in old.items():                     # every earlier fact unchanged
    if k in ("sources",):
        assert all(f[k][s] == v[s] for s in v), k
    elif isinstance(v, list):
        assert f[k][:len(v)] == v or sorted(map(json.dumps, v)) == sorted(map(json.dumps, [x for x in f[k] if x["published"] <= "2009-12-31" and x in v])), k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "WMB.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wmb_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DG)} new display guides, {len(DV)} dividends, "
      f"{len(SOURCES)} new sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["basis"], p["sales_pct"], p["mid_pct"], p["ep_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"],
          p["eps_q_prior"], p["raw"]["dividend_q"], p["eps_measure"])
for v in V:
    print(v["published"], v["basis"], v["eps_normalized"], v["eps_excluded"].keys(), v["revenue_usd_b"], v["diluted_shares_m"],
          v["groups"])
for g in EG:
    print("EG", g["fy"], g["published"], g["basis"], g["eps_guide"], g["doc"])
for k, t in TEST.items():
    print("TEST", k, t["items_after_tax_m"], t["income_m"])
