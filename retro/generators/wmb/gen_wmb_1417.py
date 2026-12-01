#!/usr/bin/env python3
"""Extend retro/facts/WMB.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_wmb.py and gen_wmb_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad):

    python3 retro/tools/edgar.py index 107263 <dir>
    python3 retro/tools/edgar.py fetch 107263 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/wmb/gen_wmb_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/WMB.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wmb_1417.json

--facts-in is the 2008-2013 sheet gen_wmb_1013.py writes (default: retro/facts/WMB.json, which must then hold 2008-2013 only). What
the batch reads and decides is in retro/README.md, "WMB 2014-2017".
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
CIK = 107263
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WMB")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "WMB.json"), encoding="utf-8"))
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
fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
m2 = lambda a, b: round(a / b * 100 + 0.0, 2)

# ── prints: the sixteen earnings releases of Q4 2013 to Q3 2017 (8-K exhibit 99.1), each against the year-ago quarter as the release
# shows it. Every one is on B4 (WPX Energy discontinued; no later discontinued operation to 2017), and every EPS is the company's
# adjusted diluted EPS, which 'reflects the removal of items considered unrepresentative of ongoing operations' (no mark-to-market
# adjustment: the derivatives went with WPX), the history's measure on B4. The releases report no Midstream Gas & Liquids or
# Exploration & Production segment profit (n/r, scored at BASE, as from 2010 and the Q4 2011 release) ──
PR, REC, RP = [], [], {}
NEXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)",
        3: "Q4 and full-year print (mid to late February), then the 10-K", 4: "Q1 print (late April or early May)"}
REL_ST = r"^Consolidated Statement of (Income|Operations)$"
REL_REC = r"^Reconciliation of Income"
R_PTI = r"Income( \(loss\))?( from continuing operations)? before income taxes"
R_SH = r"Weighted-average number of shares( used in computations?)? \(thousands\)"
R_DV = r"(Common dividends per share|Cash dividends declared per share)"
R_EG = r"(Income (\(loss\) )?from continuing operations|Net income \(loss\)( \(1\))?)"
R_ADJ = r"Adjusted diluted earnings per common share( \[2\]| \[1\]| \(2\))?"
NR_MID = ("Midstream Gas & Liquids segment profit n/r: from the Q1 2010 release the Williams Partners segment holds the midstream business "
          "with the gas pipelines, and no release reports Midstream Gas & Liquids segment profit (scored at BASE)")
NR_EP = ("Exploration & Production segment profit n/r: WPX Energy, the former segment, is in discontinued operations from the Q4 2011 "
         "release (spun off 2011-12-31; scored at BASE)")


def rec(year, eps, gaap, sid, p, row_txt):
    REC.append({"fy": year, "basis": "B4", "eps": eps, "eps_gaap": gaap, "source": sid, "published": SOURCES[sid]["published"],
                "row": row_txt})
    CHECK.setdefault(p, [])


def prt(sid, acc, quarter, fy, q, release):
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Williams {quarter} results (8-K exhibit 99.1)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": (f"{quarter}: revenues, operating income, income before income taxes, adjusted and GAAP diluted EPS, "
                                 "diluted shares, the quarter's common dividend")}
    n = 5 + q + (1 if q > 1 else 0)
    c, pr = 5 + q - 1, q - 1
    rv, t_rv = row(p, r"Total revenues", REL_ST, n=n)
    oi, t_oi = row(p, r"Operating income( \(loss\))?", REL_ST, n=n)
    pti, t_pt = row(p, R_PTI, REL_ST, n=n)
    sh, t_s = row(p, R_SH, REL_ST, n=n)
    dv, t_dv = row(p, R_DV, REL_ST, n=n)
    eg, t_eg = row(p, R_EG, REL_ST, after=r"^Diluted earnings \(loss\) per common share", n=n)
    er, t_er = row(p, R_ADJ, REL_REC, n=n)
    cash, t_c = row(p, r"Cash and cash equivalents")
    # the balance-sheet row: its last cell is the quarter's end (from 2017 the row has no year-end column for the current year)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when, "basis": "B4",
         "eps_measure": "adjusted",
         "raw": {"rev_m": rv[c], "rev_prior_m": rv[pr], "oi_m": oi[c], "oi_prior_m": oi[pr], "pti_m": pti[c], "pti_prior_m": pti[pr],
                 "ep_m": None, "ep_prior_m": None, "mid_m": None, "mid_prior_m": None,
                 "eps_q": er[c], "eps_q_prior": er[pr], "eps_gaap_q": eg[c], "eps_gaap_q_prior": eg[pr],
                 "dil_sh_m": round(sh[c] / 1000, 3), "dividend_q": dv[c]},
         "rows": {"revenues": t_rv, "operating_income": t_oi, "pretax": t_pt, "shares": t_s, "dividend": t_dv, "eps_gaap": t_eg,
                  "eps_adjusted": t_er, "cash": t_c}}
    r = d["raw"]
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]), "mid_pct": None, "ep_pct": None,
              "opm": m2(r["oi_m"], r["rev_m"]), "opm_bp": round((m2(r["oi_m"], r["rev_m"]) - m2(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": m2(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((m2(r["pti_m"], r["rev_m"]) - m2(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"revenues ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "mid_note": NR_MID, "ep_note": NR_EP,
              "margin_note": (f"operating income {fm(r['oi_m'])}, income before income taxes {fm(r['pti_m'])} (before the noncontrolling "
                              "interests; the year-ago quarter as the release recasts it)"),
              "eps_note": (f"adjusted diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])} (GAAP {fmt(r['eps_gaap_q'])} vs "
                           f"{fmt(r['eps_gaap_q_prior'])})"),
              "cash_note": f"cash and cash equivalents ${cash[-1]:,.0f}M at the quarter's end (consolidated)",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    PR.append(d)
    RP[quarter] = p
    rec(fy - 1, er[4], eg[4], sid, p, t_er)
    if q == 4:
        rec(fy, er[9], eg[9], sid, p, t_er)
    return p


# ── the vintages' filings, the prints and the sources, in the order they were published ──
SID = {}


def vsrc(key, sid, acc, title, supports, doc):
    src(sid, acc, title, supports)
    SID[key] = sid
    D[key] = path(acc, doc)


D = {}
prt("WB56", "0001193125-14-059013", "Q4 2013", 2013, 4, "Feb 19")
vsrc("F2013", "WB57", "0000107263-14-000003", "Williams FY2013 10-K", "history vintage FY2013; the 'why'", "10-K__*.rows.txt")
prt("WB58", "0001193125-14-172320", "Q1 2014", 2014, 1, "Apr 30")
vsrc("R2014", "WB59", "0000107263-14-000009", "Williams 8-K: Items 6, 7, 7A and 8 of the FY2013 10-K recast for the Canada dropdown "
     "(Item 8.01)", "history vintage FY2013 (recast for the segment change)", "EX-99.1__*.rows.txt")
prt("WB60", "0001193125-14-287321", "Q2 2014", 2014, 2, "Jul 30")
prt("WB61", "0001193125-14-387477", "Q3 2014", 2014, 3, "Oct 29")
prt("WB62", "0001193125-15-052850", "Q4 2014", 2014, 4, "Feb 18")
vsrc("F2014", "WB63", "0000107263-15-000003", "Williams FY2014 10-K", "history vintage FY2014; the 'why'", "10-K__*.rows.txt")
prt("WB64", "0001193125-15-157071", "Q1 2015", 2015, 1, "Apr 29")
vsrc("R2015", "WB65", "0000107263-15-000009", "Williams 8-K: Items 6, 7, 7A and 8 of the FY2014 10-K recast for the merger of "
     "Williams Partners and Access Midstream Partners (Item 8.01)", "history vintage FY2014 (recast for the segment change)",
     "EX-99.1__*.rows.txt")
prt("WB66", "0001193125-15-268503", "Q2 2015", 2015, 2, "Jul 29")
prt("WB67", "0001193125-15-356461", "Q3 2015", 2015, 3, "Oct 28")
prt("WB68", "0001193125-16-467289", "Q4 2015", 2015, 4, "Feb 17")
vsrc("F2015", "WB69", "0000107263-16-000021", "Williams FY2015 10-K", "history vintage FY2015; the 'why'", "10-K__*.rows.txt")
prt("WB70", "0001193125-16-577973", "Q1 2016", 2016, 1, "May 4")
prt("WB71", "0001193125-16-666833", "Q2 2016", 2016, 2, "Aug 1")
prt("WB72", "0001193125-16-752458", "Q3 2016", 2016, 3, "Oct 31")
prt("WB73", "0001193125-17-045325", "Q4 2016", 2016, 4, "Feb 15")
vsrc("F2016", "WB74", "0000107263-17-000003", "Williams FY2016 10-K", "history vintage FY2016; the 'why'", "10-K__*.rows.txt")
prt("WB75", "0001193125-17-156570", "Q1 2017", 2017, 1, "May 3")
vsrc("R2017", "WB76", "0000107263-17-000009", "Williams 8-K: Items 6, 7, 7A and 8 of the FY2016 10-K recast for the segment change and "
     "ASU 2016-09 (Item 8.01)", "history vintage FY2016 (recast for the segment change)", "EX-99.1__*.rows.txt")
prt("WB77", "0001193125-17-246006", "Q2 2017", 2017, 2, "Aug 2")
prt("WB78", "0000107263-17-000020", "Q3 2017", 2017, 3, "Nov 1")
pubs = [s["published"] for s in SOURCES.values()]
assert pubs == sorted(pubs), "sources out of publication order"
for p in PR:                                # every release after the close but Q3 2016 (before the open)
    assert ("before the open" if p["quarter"] == "Q3 2016" else "after the close") in p["release_time"], (p["quarter"], p["release_time"])
# the measure in its own words, release by release
Q_ADJ = {q: quote(RP[q], "Adjusted income from continuing operations reflects the removal of items considered unrepresentative of "
                   "ongoing operations and is a non-GAAP measure.") for q in ("Q4 2013", "Q1 2014")}
Q_ADJ["Q4 2016"] = quote(RP["Q4 2016"], "Adjusted EBITDA further excludes items of income or loss that we characterize as "
                         "unrepresentative of our ongoing operations and may include assumed business interruption insurance related to the "
                         "Geismar plant.")
# from the Q1 2015 release the 2014 quarters are recast (the merger and the estimated minimum volume commitments normalized across the
# year): the year's adjusted EPS is $0.80 in the Q4 2014 release and $0.71 from the Q1 2015 release
Q_MVC = quote(RP["Q1 2015"], "Recast due to the merger between Williams Partners L.P. and Access Midstream Partners, L.P. and the change "
              "to Modified EBITDA as our measure of segment performance in first quarter 2015.")
_r14 = {r["source"]: r["eps"] for r in REC if r["fy"] == 2014}
assert _r14["WB62"] == 0.8 and _r14["WB64"] == 0.71, _r14

# ── vintages: each year from the latest filing that reports it; the ten fiscal years to the latest one ──
I6 = r"^Item 6\. (\| )?Selected Financial Data$"
ST = r"^(CONSOLIDATED STATEMENT OF (INCOME|OPERATIONS)|Consolidated Statement of (Income|Operations))$"
CF = r"^(CONSOLIDATED STATEMENT OF CASH FLOWS|Consolidated Statement of Cash Flows)$"


def item6(key):
    p = D[key]
    rv, t1 = row(p, r"Revenues ?(\(1\))?", I6)
    inc, t2 = row(p, r"Income (\(loss\) )?from continuing operations ?(\(\d\))?", I6, after=r"^Amounts attributable to The Williams Companies")
    eps, t3 = row(p, r"Income (\(loss\) )?from continuing operations ?(\(\d\))?", I6, after=r"^Diluted earnings \(loss\) per common share")
    return rv, inc, eps, [t1, t2, t3]


def stmt_rows(key):
    p = D[key]
    rv, t1 = row(p, r"Total revenues", ST)
    oi, t2 = row(p, r"(Total operating income( \(loss\))?|Operating income( \(loss\))?)", ST)
    pti, t3 = row(p, R_PTI, ST)
    tax, t4 = row(p, r"Provision( \(benefit\))? for income taxes", ST)
    sh, t5 = row(p, r"Weighted-average shares \(thousands\)", ST, after=r"^Diluted earnings \(loss\) per common share")
    cfo, t6 = row(p, r"Net cash provided( \(used\))? by operating activities", CF)
    cx, t7 = row(p, r"Capital expenditures ?(\*|\(1\))?", CF)
    return {"rev": rev_ for rev_ in [rv]} | {"oi": oi, "pti": pti, "tax": tax, "sh": sh, "cfo": cfo, "capex": [abs(x) for x in cx],
                                            "rows": [t1, t2, t3, t4, t5, t6, t7]}


def groups(key, fy):
    """Segment revenues: the segment note's reconciliation table ('Total revenues' rows of the latest two year blocks, under the
    header that names the segments; Other and eliminations left out)."""
    p = D[key]
    ls = lines(p)
    k = next(i for i, l in enumerate(ls) if l.startswith("The following table reflects the reconciliation of Segment revenues"))
    hdr = ls[k + 1]
    names = [re.sub(r" \(\d\)$", "", c).replace(" ", "") for c in cells_of(hdr) if c not in ("Eliminations", "Total")]
    sp = {"WilliamsPartners": "Williams Partners", "WilliamsNGL&PetchemServices": "Williams NGL & Petchem Services",
          "AccessMidstreamPartners": "Access Midstream Partners", "AccessMidstream": "Access Midstream", "Other": "Other"}
    names = [sp[c] for c in names]
    blk = lambda y: next(i for i in range(k, len(ls)) if ls[i].strip() == str(y) and ls[i + 1].startswith("Segment revenues"))
    n = len(names) + 2
    cur, t1 = row(p, r"Total revenues", start=blk(fy), n=n)
    pri, t2 = row(p, r"Total revenues", start=blk(fy - 1), n=n)
    CHECK[p].append(hdr)
    out = [[nm, round(cur[i] / 1000, 3), pct1(pri[i], cur[i]) if pri[i] else None] for i, nm in enumerate(names)
           if nm != "Other" and cur[i]]          # a segment with no revenues (Access Midstream Partners, an equity investment) left out
    return out, [hdr, t1, t2]


NORM = ("diluted EPS from continuing operations, each year from the latest filing that reports it, at the company's recurring or adjusted "
        "EPS (income from continuing operations excluding the items it lists as nonrecurring or unrepresentative of ongoing operations) "
        "where a filing on the vintage's basis prints it (the ACN rule), GAAP otherwise; the company's figures 'after' or 'including' "
        "mark-to-market adjustments also remove the recurring mark-to-market effect of its derivatives, so they are not used (the NEE and "
        "PEP 2008 core rule); a year that is a loss on the vintage's basis is excluded (the MU and NEM rule)")
LBL = {"F2013": "the FY2013 10-K", "R2014": "the 8-K of 2014-05-22", "F2014": "the FY2014 10-K", "R2015": "the 8-K of 2015-05-06",
       "F2015": "the FY2015 10-K", "F2016": "the FY2016 10-K", "R2017": "the 8-K of 2017-05-25"}
TENK = {"R2014": "F2013", "R2015": "F2014", "R2017": "F2016"}     # a recast 8-K re-files Items 6-8 only: the 10-K's own words


def theme_quotes(key):
    """The 10-K's words the live themes are read on (text only): its greenhouse gas risk factor, the reserves its systems connect (its
    producers', never its own), and any cloud or e-commerce words (names in directors' biographies)."""
    p = D[TENK.get(key, key)]
    lo = joined(p).lower()
    assert "cyclical" not in lo and "cloud computing" not in lo and "streaming" not in lo, key
    tq = {"ENERGY_TRANSITION_ghg": quote(p, next(s for s in (
        "In addition, climate change regulations and the costs associated with the regulation of emissions of greenhouse gases (GHGs) "
        "have the potential to affect our business.",
        "In addition, climate change regulations and the costs associated with the regulation of emissions of greenhouse gases (“GHGs”) "
        "have the potential to affect our business.") if norm(s) in joined(p)))}
    for s in ("We do not obtain independent evaluations of natural gas and NGL reserves connected to our systems and processing "
              "facilities.", "We do not obtain independent evaluations of natural gas reserves connected to our systems and processing "
              "facilities."):
        if norm(s) in joined(p):
            tq["ENERGY_TRANSITION_reserves"] = quote(p, s)
    if "cloud" in lo:
        tq["CLOUD_words"] = quote(p, "He has also served as a director of Cloud Peak Energy, Inc.")
    if "e-commerce" in lo:
        tq["ECOMMERCE_words"] = quote(p, "Cleveland was responsible for Lockheed Martin’s information technology vision, consolidating "
                                      "its resources, implementing e-commerce initiatives, leveraging economies of scale, and "
                                      "supporting its businesses.")
    return tq


def why(key, lead, price):
    q = [quote(D[TENK.get(key, key)], lead), quote(D[TENK.get(key, key)], price)]
    label = {"F2013": "FY2013 10-K", "R2014": "FY2013 10-K, as the 8-K of 2014-05-22 recasts it", "F2014": "FY2014 10-K",
             "R2015": "FY2014 10-K, as the 8-K of 2015-05-06 recasts it", "F2015": "FY2015 10-K", "F2016": "FY2016 10-K",
             "R2017": "FY2016 10-K, as the 8-K of 2017-05-25 recasts it"}[key]
    last = {"F2013": 2013, "R2014": 2013, "F2014": 2014, "R2015": 2014, "F2015": 2015, "F2016": 2016, "R2017": 2016}[key]
    return " ".join(f"'{x}'" for x in q) + (f" (the {label}'s own words; no Williams 10-K of FY2006-FY{last} uses the word cyclical, "
                                            "so DURABLE, the MU rule)")


OLDV = f["history_vintages"]
VV = []
OLDREC = [dict(r) for r in f["recurring_eps"]]


def vintage(key, fy, lead, price, kind_text, business_line, first_excluded=True, gaap_note=None):
    pubd = SOURCES[SID[key]]["published"]
    rv6, inc6, eps6, t6 = item6(key)
    years = list(range(fy, fy - 5, -1))
    gaap, inc, rev = dict(zip(years, eps6)), dict(zip(years, inc6)), dict(zip(years, rv6))
    st = stmt_rows(key)
    prev = VV[-1]["out"] if VV else OLDV[-1]
    eps, src_ = {}, {}
    for y in years:
        same = [r for r in REC + OLDREC if r["fy"] == y and r["basis"] == "B4" and r["published"] <= pubd]
        if same:
            r = max(same, key=lambda r: r["published"])
            if r["eps_gaap"] != gaap[y]:             # the 10-K's GAAP figure differs from the release's (stated, asserted below)
                assert (r["eps_gaap"], gaap[y]) == gaap_note[y][:2], (key, y, r["eps_gaap"], gaap[y])
            else:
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
        "eps_sources": {str(y): src_[y] for y in kept}, "eps_excluded": {},
        "eps_first_excluded": prev["eps_first_excluded"] if first_excluded else {},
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
                     "(consolidated, Williams Partners included)"),
        "cash_return_text": f"no purchases of treasury stock in {fy} (the statement of cash flows)",
        "groups": gr, "groups_basis": f"FY{fy % 100:02d} segment revenues (the segment note; Other and eliminations left out)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "DURABLE", "kind_text": kind_text,
        "why": why(key, lead, price), "theme_quotes": theme_quotes(key), "rows": t6 + grows + st["rows"],
    }
    assert not re.search(r"Purchase of treasury stock", " ".join(lines(D[key]))), key
    VV.append({"key": key, "out": out})
    return out


L13 = ("We are primarily an energy infrastructure company focused on connecting North America’s significant hydrocarbon resource plays to "
       "growing markets for natural gas, NGLs, and olefins.")
P13 = ("Prices for NGLs, olefins, natural gas, oil and other commodities, are volatile and this volatility could adversely affect our "
       "financial results, cash flows, access to capital and ability to maintain our existing businesses.")
L15 = ("We are primarily an energy infrastructure company focused on connecting North America’s significant hydrocarbon resource plays to "
       "markets for natural gas, NGLs, and olefins.")
P15 = ("Prices for NGLs, olefins, natural gas, oil and other commodities, are volatile and this volatility has and could continue to "
       "adversely affect our financial results, cash flows, access to capital and ability to maintain our existing businesses.")
P16 = ("Prices for NGLs, olefins, natural gas, oil, and other commodities, are volatile and this volatility has and could continue to "
       "adversely affect our financial results, cash flows, access to capital, and ability to maintain our existing businesses.")
K_INF = "An energy infrastructure company: interstate gas pipelines, gathering and processing, NGLs and olefins"
BL = ("interstate gas pipelines, gathering and processing, NGLs and olefins, mostly through Williams Partners L.P. (consolidated, Williams "
      "its general partner)")
BL13 = BL + "; an equity interest in Access Midstream Partners"
BL14 = BL + "; Access Midstream Partners consolidated from 2014-07-01"
BL15 = BL + "; Access Midstream Partners merged into Williams Partners on 2015-02-02"
# the FY2015 10-K's GAAP 2015 ($(0.76), $(571)M) is below the Q4 2015 release's ($(0.74), $(557)M): the 10-K's equity-method
# impairments are $1,359M against the release's $1,320M (both statements asserted below); the release's adjusted $0.54 excludes them
GN15 = {2015: (-0.74, -0.76)}
V = []
V.append(vintage("F2013", 2013, L13, P13, K_INF, BL13))
V.append(vintage("R2014", 2013, L13, P13, K_INF, BL13))
V.append(vintage("F2014", 2014, L13, P13, K_INF, BL14, first_excluded=False))
V.append(vintage("R2015", 2014, L13, P13, K_INF, BL15, first_excluded=False))
V.append(vintage("F2015", 2015, L15, P15, K_INF, BL15, first_excluded=False, gaap_note=GN15))
V.append(vintage("F2016", 2016, L15, P16, K_INF, BL15, first_excluded=False))
V.append(vintage("R2017", 2016, L15, P16, K_INF, BL15, first_excluded=False))
_imp10k, _ = row(D["F2015"], r"Impairment of equity-method investments", ST)
_imprel, _ = row(RP["Q4 2015"], r"Impairment of equity-method investments", REL_ST, n=10)
assert (_imp10k[0], _imprel[9]) == (-1359.0, -1320.0), (_imp10k, _imprel)
# the recasts change the segments only (and ASU 2016-09 in 2017): every consolidated figure the models read equals the 10-K's, but the
# FY2014 adjusted EPS, which the Q1 2015 release recast before the 8-K of 2015-05-06 ($0.80 to $0.71)
for a, b in ((0, 1), (2, 3), (5, 6)):
    for k in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "prev_fy_op_margin", "check_pretax_margin", "tax_rate", "prev_fy_sales_growth"):
        assert V[a][k] == V[b][k], (a, b, k, V[a][k], V[b][k])
    assert V[a]["eps_normalized"] == V[b]["eps_normalized"] or (a, V[a]["eps_normalized"]["2014"], V[b]["eps_normalized"]["2014"]) == (2, 0.8, 0.71)

# ── a Q4 print's full year extends the history from its release until the 10-K: a weekly date falls between each Q4 release and its
# 10-K (2014-02-20, 2015-02-19, 2016-02-18 and 2016-02-26, 2017-02-16); the release's year columns ──
for q, key in (("Q4 2013", "F2013"), ("Q4 2014", "F2014"), ("Q4 2015", "F2015"), ("Q4 2016", "F2016")):
    pp = next(x for x in PR if x["quarter"] == q)
    p = RP[q]
    days = [d for d in TDAYS if pp["published"] <= d < SOURCES[SID[key]]["published"]]
    assert days, (q, "no trading day between the Q4 print and its 10-K")
    rv, t1 = row(p, r"Total revenues", REL_ST, n=10)
    oi, t2 = row(p, r"Operating income( \(loss\))?", REL_ST, n=10)
    pti, t3 = row(p, R_PTI, REL_ST, n=10)
    tax, t4 = row(p, r"Provision( \(benefit\))? for income taxes", REL_ST, n=10)
    sh, t5 = row(p, R_SH, REL_ST, n=10)
    eg, t7 = row(p, R_EG, REL_ST, after=r"^Diluted earnings \(loss\) per common share", n=10)
    er, t6 = row(p, R_ADJ, REL_REC, n=10)
    fy = pp["fy"]
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    pp["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": er[9], "eps_gaap": eg[9], "revenue_usd_b": round(rv[9] / 1000, 6),
        "diluted_shares_m": round(sh[9] / 1000, 3), "margin": m(oi[9], rv[9]),
        "margin_note": f"FY{fy % 100:02d} operating income {fm(oi[9])} / revenues ${rv[9]:,.0f}M (the {q} release)",
        "pretax_margin": m(pti[9], rv[9]),
        "pretax_note": f"FY{fy % 100:02d} income before income taxes {fm(pti[9])} / revenues ${rv[9]:,.0f}M (the {q} release)",
        "tax_rate": round(tax[9] / pti[9], 4),
        "tax_note": f"FY{fy % 100:02d} provision (benefit) for income taxes {fm(tax[9])} / pre-tax income {fm(pti[9])} (the {q} release)",
        "sales_growth": pct1(rv[4], rv[9]), "rows": [t1, t2, t3, t4, t5, t6, t7],
        "note": (f"the {q} release's full year, used until the year's 10-K is public; EPS the company's adjusted diluted EPS "
                 f"${er[9]:.2f} (GAAP {fmt(eg[9])}); the release prints no cash flow statement, so free cash flow stays the vintage's")}
assert [x["fy_actual"]["eps"] for x in PR if "fy_actual" in x] == [0.81, 0.8, 0.54, 0.6]
assert [x["fy_actual"]["eps_gaap"] for x in PR if "fy_actual" in x] == [0.64, 2.91, -0.74, -0.57]

# ── EPS guides on the history's measure ('eps_guides', midpoint): the Q4 2013 and Q1 2014 releases' 'Adjusted Earnings Per Share' for
# 2014 and 2015 (the history's measure: 'Adjusted Diluted EPS ... adjusted to remove items considered unrepresentative of ongoing
# operations'). From the Q2 2014 release the guidance tables give no EPS row (dividends, cash flow, segment profit, capital spending,
# then Adjusted EBITDA), and no filing withdraws the ranges, so the last range for a year stands (the ACN words rule and the MSFT
# guide_on_call reading); 2016 and 2017 have none, so the last full year's EPS stands (the rollover rule) ──
EG = []
_bq = ("Adjusted Segment Profit and Adjusted Diluted EPS are adjusted to remove items considered unrepresentative of ongoing operations "
       "and are non-GAAP measures.")
for q, sid, rw in (("Q4 2013", "WB56", "Adjusted Earnings Per Share (1)(2) | 1.00 | 1.10 | 1.20 | 1.35 | 1.50 | 1.65"),
                   ("Q1 2014", "WB58", "Adjusted Earnings Per Share (1) | 1.00 | 1.10 | 1.20 | 1.35 | 1.50 | 1.65")):
    qt, bq = quote(RP[q], rw), quote(RP[q], _bq)
    for y, lo, hi in ((2014, 1.00, 1.20), (2015, 1.35, 1.65)):
        EG.append({"fy": y, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release", "eps_guide": [lo, hi],
                   "basis": "B4", "quote": qt, "basis_quote": bq, "label": "Adjusted Earnings Per Share"})
# the guidance tables from the Q2 2014 release on, in their own words: no EPS row
NOEPS = {}
for q, s in (("Q2 2014", "Updating Financial Guidance Primarily to Reflect Acquisition of Additional Interests in Access Midstream "
                         "Partners"),
             ("Q4 2014", "Updating Guidance to Reflect Sharply Lower Commodity Price Assumptions; 2015 Commodity Margins Lower by 44% "
                         "(Assumes $55 WTI, $3 Henry Hub Gas)"),
             ("Q4 2016", "Williams’ and Williams Partners’ Guidance for 2017 (as previously announced on Jan. 9) is unchanged."),
             ("Q2 2017", "The Guidance previously provided at our Analyst Day event on May 11, 2017, remains unchanged.")):
    NOEPS[q] = quote(RP[q], s)
for q in PR[2:]:
    assert not re.search(r"^Adjusted (Diluted )?(Earnings Per Share|EPS)\b.*\| \d", "\n".join(lines(RP[q["quarter"]])), re.M | re.I), q["quarter"]
assert re.search(r"^Adjusted (Diluted )?(Earnings Per Share|EPS)\b.*\| \d", "\n".join(lines(RP["Q1 2014"])), re.M | re.I)

# ── dividends: each print's quarterly common dividend (the release's statement row) ──
DV = [{"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
       "note": f"${p['raw']['dividend_q']:g} a quarter, ${p['raw']['dividend_q'] * 4:.2f} a year: the {p['quarter']} release's "
               f"'{p['rows']['dividend'].split(' |')[0]}' for the quarter"} for p in PR]

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "recurring_eps", "eps_guides", "display_guides", "dividends"):
    assert all(x["published"] <= "2013-12-31" for x in old[k]), k
assert not [y for y in f["distributions"] if y["effective"] > "2013-12-31"]
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["recurring_eps"] = sorted(old["recurring_eps"] + REC, key=lambda r: (r["published"], r["fy"]))
f["eps_guides"] = sorted(old["eps_guides"] + EG, key=lambda g: (g["published"], g["fy"]))
f["dividends"] = old["dividends"] + DV
f["_doc"] = old["_doc"].replace("gen_wmb_1013.py (2010-2013) from", "gen_wmb_1013.py (2010-2013) and gen_wmb_1417.py (2014-2017) from")
assert f["_doc"] != old["_doc"], old["_doc"]
for k, v in old.items():                     # every earlier fact unchanged
    if k == "sources":
        assert all(f[k][s] == v[s] for s in v), k
    elif k in ("_doc",):
        continue
    elif isinstance(v, list):
        assert f[k][:len(v)] == v or [x for x in f[k] if x["published"] <= "2013-12-31"] == v, k
    else:
        assert f[k] == v, k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "WMB.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wmb_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DV)} dividends, {len(SOURCES)} new sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
