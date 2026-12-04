#!/usr/bin/env python3
"""Extend retro/facts/EIX.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_eix.py: each raw figure is read from its own labelled row of a named table (the row text is kept in
the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is asserted present in its
own filing word for word. Only filings accepted on or before 2013-12-31 are read. The downloads (keep them outside the repo, e.g. the
session scratchpad), beside the ones gen_eix.py lists:

    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2009-09-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2011-11-01 --to 2011-11-03 --forms 10-Q

    python3 -I retro/generators/eix/gen_eix_1013.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/EIX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_eix_1013.json

--facts-in is the 2008-2009 sheet gen_eix.py writes (default: retro/facts/EIX.json, which must then hold 2008-2009 only). What the
batch reads and decides is in retro/README.md, "EIX 2010-2013". Later ranges append the same way (a gen_eix_1417.py reading this
sheet), keeping every source id and fact written here.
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
CIK = 827052
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EIX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EIX.json"), encoding="utf-8"))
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


# a number cell: '1,234', '(0.12)', '$ 0.76', '$(0.12)', '$ (0.25)', '—' or '--'
NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]{1,2}$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, minval=None, absmin=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (the first at least `minval`, or at least `absmin` in absolute value);
    returns (numbers, the row's text, its line index). The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    for k in range(i, len(ls)):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if ((n is None or len(vals) == n) and (minval is None or vals[0] >= minval)
                    and (absmin is None or abs(vals[0]) >= absmin)):
                CHECK.setdefault(p, []).append(ls[k])
                return vals, ls[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after, n))


def before(p, k, label, reach=12):
    """The nearest row above line k whose label matches `label`, with numeric cells; None if there is none within `reach` lines."""
    ls = lines(p)
    for j in range(k - 1, max(0, k - reach), -1):
        cells = cells_of(ls[j])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            CHECK.setdefault(p, []).append(ls[j])
            return [num(c) for c in cells[1:] if c], ls[j]
    return None, None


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
    assert START <= day <= CUT, (acc, day)
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources (EI25 on; EI1-EI24 are gen_eix.py's) ──────────────────────────────────────────────────────────────────────────────────
REL = [  # sid, accession, quarter, fy, q, release label, next print
    ("EI25", "0001193125-10-043924", "Q4 2009", 2009, 4, "Mar 1", "Q1 print (early May)"),
    ("EI27", "0001193125-10-111972", "Q1 2010", 2010, 1, "May 7", "Q2 print (early August)"),
    ("EI28", "0001193125-10-178345", "Q2 2010", 2010, 2, "Aug 5", "Q3 print (late October or early November)"),
    ("EI29", "0001193125-10-240622", "Q3 2010", 2010, 3, "Oct 29", "Q4 print (late February or early March)"),
    ("EI30", "0001193125-11-048724", "Q4 2010", 2010, 4, "Feb 28", "Q1 print (early May)"),
    ("EI32", "0001193125-11-120152", "Q1 2011", 2011, 1, "May 2", "Q2 print (early August)"),
    ("EI33", "0001193125-11-209400", "Q2 2011", 2011, 2, "Aug 4", "Q3 print (late October or early November)"),
    ("EI34", "0001193125-11-291973", "Q3 2011", 2011, 3, "Nov 2", "Q4 print (late February or early March)"),
    ("EI36", "0001193125-12-089065", "Q4 2011", 2011, 4, "Feb 29", "Q1 print (early May)"),
    ("EI38", "0000827052-12-000049", "Q1 2012", 2012, 1, "May 2", "Q2 print (late July or early August)"),
    ("EI39", "0000827052-12-000082", "Q2 2012", 2012, 2, "Jul 31", "Q3 print (late October or early November)"),
    ("EI40", "0000827052-12-000095", "Q3 2012", 2012, 3, "Nov 1", "Q4 print (late February or early March)"),
    ("EI41", "0000827052-13-000023", "Q4 2012", 2012, 4, "Feb 26", "Q1 print (late April or early May)"),
    ("EI43", "0000827052-13-000106", "Q1 2013", 2013, 1, "Apr 30", "Q2 print (late July or early August)"),
    ("EI45", "0000827052-13-000131", "Q2 2013", 2013, 2, "Aug 1", "Q3 print (late October or early November)"),
    ("EI46", "0000827052-13-000165", "Q3 2013", 2013, 3, "Oct 29", "Q4 print (late February or early March)")]
TENK = [  # sid, accession, fiscal year, document
    ("EI26", "0001047469-10-001604", 2009, "10-K__a2196047z10-k.rows.txt"),
    ("EI31", "0001047469-11-001484", 2010, "10-K__a2201615z10-k.rows.txt"),
    ("EI37", "0000827052-12-000013", 2011, "10-K__eix201110k.rows.txt"),
    ("EI42", "0000827052-13-000024", 2012, "10-K__eix201210k.rows.txt")]
for sid, acc, qtr, fy, qn, rel, nxt in REL:
    src(sid, acc, f"Edison International {qtr} results (8-K exhibit 99.1)", f"the {qtr} print and its EPS outlook")
for sid, acc, fy, doc in TENK:
    src(sid, acc, f"Edison International FY{fy} 10-K", f"history vintage FY{fy}; the 'why'")
Q311 = src("EI35", "0001445305-11-003160", "Edison International Q3 2011 10-Q",
           "the Q3 2011 print's statement of income and balance sheet (the release prints none)")
J13 = src("EI44", "0000827052-13-000115", "Edison International 8-K: the San Onofre retirement and the revised 2013 earnings guidance "
          "(Item 7.01, exhibits 99.1 and 99.2)", "the FY2013 core and basic EPS guidance as of 2013-06-07")
E12 = src("EI47", "0000827052-12-000108", "Edison International 8-K: Edison Mission Energy's Chapter 11 filing and its deconsolidation "
          "(Items 1.01 and 2.01)", "text: EME deconsolidated from the petition date (the pro forma statements of exhibit 99.1 unused)")
# no 8-K/A of the range changes a number the models read: the 8-K/As of 2010-03-01 and 2010-05-10 correct teleconference slides only
for acc, why_ in (("0001193125-10-044927", "slide 13's EIX core earnings per share (Low and Mid) for the 2010 Earnings Guidance column"),
                  ("0001193125-10-114347", "the calendar years under the SCE capital investment and rate base forecast slides")):
    quote(path(acc, "8-K_A__d8ka.rows.txt"), "Edison International is furnishing this Form 8-K/A for the sole purpose of providing "
          "corrections to the presentation used in connection with the financial teleconference")
RP = {sid: path(acc, "EX-99.1__*.rows.txt") for sid, acc, *_ in REL}
KP = {sid: path(acc, doc) for sid, acc, fy, doc in TENK}
for sid, acc, *_ in REL:
    assert "before the open" in SOURCES[sid]["filed"] or "after the close" in SOURCES[sid]["filed"], (sid, SOURCES[sid]["filed"])
# each Q4 release and its 10-K count from the same day, so no Q4 print extends a vintage (the 2008-2009 reading)
for q4, k in (("EI25", "EI26"), ("EI30", "EI31"), ("EI36", "EI37"), ("EI41", "EI42")):
    assert SOURCES[q4]["published"] == SOURCES[k]["published"], (q4, k)

# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
STMT = r"^Consolidated Statements of Income"
REVL = r"(Total operating revenue|Operating revenue)"
OIL = r"Operating income( \(loss\))?"
PTIL = r"Income( \(loss\))? from continuing operations before (tax and minority interest|income taxes)"
SHL = r"Weighted-average shares( of common stock outstanding)?, including ?effect of dilutive securities"
CORE = r"(EIX core earnings|Core earnings)( \(loss\))?"
GAAPH = r"^(First|Second|Third|Fourth) Quarter (Basic|GAAP) Earnings( \(Loss\))?$"
GAAPL = r"(EIX )?[Ee]arnings( \(loss\))? from continuing operations"
PR = []


def stmt_rows(p, anchor=STMT):
    rev, rrev, _ = row(p, REVL, anchor=anchor)
    oi, roi, _ = row(p, OIL, anchor=anchor)
    pti, rpti, _ = row(p, PTIL, anchor=anchor)
    sh, rsh, _ = row(p, SHL, anchor=anchor)
    dv, rdv, _ = row(p, "Dividends declared per common share", anchor=anchor)
    eg, reg, _ = row(p, "Total", anchor=anchor, after=r"^Basic earnings")
    return (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg)


for sid, acc, qtr, fy, qn, rel, nxt in REL:
    p = RP[sid]
    note = None
    if sid == "EI34":       # the Q3 2011 release prints no statements: its 10-Q, accepted the same morning (09:33 ET), holds them
        q = path("0001445305-11-003160", "10-Q__eix930201110q.rows.txt")
        assert not [x for x in lines(p) if re.match(STMT, x)], "the Q3 2011 release prints no statement of income"
        (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg) = stmt_rows(q, r"^Consolidated Statements of Income \| Edison")
        cash, rcash, _ = row(q, r"Cash and (cash )?equivalents", anchor=r"^Consolidated Balance Sheets \| Edison")
        note = (f"the release prints no statements, so revenue, operating and pre-tax income, shares, the dividend, basic EPS and cash "
                f"come from the Q3 2011 10-Q ({SOURCES[Q311]['filed']}, EI35), public before any weekly date that reads the print")
        src_ids = [Q311]
    elif sid == "EI30":     # the Q4 2010 release's statements give years only: the quarter is the FY2010 10-K's quarterly data
        # (accepted 08:56 ET the same morning), pre-tax income the year less the Q3 2010 release's nine months
        k = KP["EI31"]
        rq, rrq, kq = row(k, r"Operating revenue", anchor=r"^Note 18\. Quarterly Financial Data \(Unaudited\)$")
        oq, roq, _ = row(k, r"Operating income( \(loss\))?", start=kq)
        dq, rdq, _ = row(k, r"Dividends declared per share", start=kq)
        rq0, rrq0, kq0 = row(k, r"Operating revenue", start=kq + 5)
        oq0, roq0, _ = row(k, r"Operating income( \(loss\))?", start=kq0)
        assert len(rq) == len(rq0) == 5 and rq[0] == 12409 and rq0[0] == 12361, (rq, rq0)
        (yrev, ryrev), (yoi, ryoi), (ypti, rypti), (sh, rsh), (ydv, rydv), (eg, reg) = stmt_rows(p)
        assert yrev[:2] == [rq[0], rq0[0]] and yoi[:2] == [oq[0], oq0[0]], "the release's years equal the 10-K's"
        nine, rnine, _ = row(RP["EI29"], PTIL, anchor=STMT)
        rev, oi = [rq[1], rq0[1]], [oq[1], oq0[1]]
        pti = [ypti[0] - nine[2], ypti[1] - nine[3]]
        dv = [dq[1]]
        rrev, roi, rpti, rdv = (f"{rrq} / {rrq0}", f"{roq} / {roq0}", f"{rypti} less {rnine}", rdq)
        cash, rcash, _ = row(p, r"Cash and (cash )?equivalents", anchor=r"^Consolidated Balance Sheets")
        sh = [sh[0]]
        note = ("the release's statements give years only: the quarter's revenue, operating income and dividend come from the FY2010 "
                f"10-K's quarterly data ({SOURCES['EI31']['filed']}, EI31), pre-tax income is the year less the Q3 2010 release's nine "
                "months (both years), shares are the year's weighted average including dilutive securities")
        src_ids = ["EI31", "EI29"]
        eg = [eg[0], eg[1]]
    else:
        (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg) = stmt_rows(p)
        cash, rcash, _ = row(p, r"Cash and (cash )?equivalents", anchor=r"^Consolidated Balance Sheets")
        src_ids = []
    if sid == "EI30":
        # the quarter's basic EPS from the release's per-share table (its statement gives the year)
        eg, reg, _ = row(p, r"EIX basic earnings( \(loss\))?1?", anchor=r"^Fourth Quarter Basic Earnings Per Share")
    ce, rce, _ = row(p, CORE + r"( per share)?")
    cm, rcm, kcm = row(p, CORE, minval=20)
    sce, rsce = before(p, kcm, r"(SCE|Southern California Edison Company)")
    emg, remg = before(p, kcm, r"(EMG|Edison Mission Group)")
    assert sce is not None, (qtr, "SCE's core row")
    assert (emg is None) == ((fy, qn) >= (2012, 4)), (qtr, "EMG reported to Q3 2012, deconsolidated (EME) from the Q4 2012 release")
    kg = next(i for i, x in enumerate(lines(p)) if re.match(GAAPH, x))
    gm, rgm, kgm = row(p, GAAPL, start=kg)
    sce_g, rsce_g = before(p, kgm, r"(SCE|Southern California Edison Company)")
    emg_g, remg_g = before(p, kgm, r"(EMG|Edison Mission Group)")
    assert kgm < kcm, (qtr, "the GAAP table precedes the core reconciliation")
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "sce_m": sce[0], "sce_prior_m": sce[1], "emg_m": emg[0] if emg else None, "emg_prior_m": emg[1] if emg else None,
           "eps_q": ce[0], "eps_q_prior": ce[1], "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0], "dividend_q": dv[0]}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv, "eps_gaap": reg,
                 "eps_core": rce, "core_total": rcm, "sce": rsce, "emg": remg, "cash": rcash, "gaap_total": rgm, "sce_gaap": rsce_g,
                 "emg_gaap": remg_g},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "sce_pct": g1(sce[1], sce[0]), "emg_pct": g1(emg[1], emg[0]) if emg else None,
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": ce[0], "eps_q_prior": ce[1], "eps_pct": g1(ce[1], ce[0]), "diluted_shares_m": sh[0],
        "sales_note": f"total operating revenue {m(rev[0])} vs {m(rev[1])} a year earlier",
        "sce_note": f"SCE core earnings {m(sce[0])} vs {m(sce[1])}",
        "emg_note": (f"EMG core earnings {m(emg[0])} vs {m(emg[1])}" if emg else
                     "EMG core earnings n/r: Edison Mission Energy is deconsolidated from 2012-12-17 (its Chapter 11 filing) and its "
                     "results are non-core discontinued operations, so the release reports SCE and EIX parent & other only"),
        "margin_note": f"operating income {m(oi[0])}, income from continuing operations before income taxes {m(pti[0])}",
        "eps_note": f"core {usd(ce[0])} vs {usd(ce[1])} (GAAP basic {usd(eg[0])} vs {usd(eg[1])})",
        "cash_note": f"cash and cash equivalents {m(cash[0])} at the quarter's end (consolidated)",
        "next_print": nxt, "source_title": f"Edison International {qtr} results (8-K exhibit 99.1)"}
    if note:
        pr["figures_source"] = note
        pr["figures_sources"] = src_ids
    PR.append(pr)

# the year-ago figures of the 2012 prints are restated without Homer City (from Q3 2012) and EME (from Q4 2012) as each release shows
# them (as published)

# ── the history vintages: the FY2009-FY2012 10-Ks (integrated: Item 6's five years, the statements; no exhibit 13) ─────────────────
WHY = {
    2009: ["Edison International is a holding company and, as such, it has no operations of its own.",
           "SCE's financial viability depends upon its ability to recover its costs in a timely manner from its customers through "
           "regulated rates.",
           "EME has substantial interests in merchant energy power plants which are subject to market risks related to wholesale energy "
           "prices."],
    2010: ["Edison International is a holding company and, as such, it has no operations of its own.",
           "SCE's financial results depend upon its ability to recover its costs in a timely manner from its customers through regulated "
           "rates.",
           "EMG has substantial interests in merchant energy power plants which are subject to market risks related to wholesale energy "
           "prices because they operate without long-term power purchase agreements."],
    2011: ["Edison International is a holding company and, as such, it has no operations of its own.",
           "SCE's financial results depend upon its ability to recover its costs in a timely manner from its customers through regulated "
           "rates.",
           "EMG has substantial interests in merchant energy power plants which are subject to market risks related to wholesale energy "
           "prices because they operate without long-term power purchase agreements.",
           "Technological advancements such as energy storage or self generation via solar panels may adversely affect the economics of "
           "SCE's business as a regulated utility."],
    2012: ["Edison International is a holding company and, as such, it has no operations of its own.",
           "SCE's financial results depend upon its ability to recover its costs in a timely manner from its customers through regulated "
           "rates.",
           "SCE faces increased competition from distributed power generation alternatives, such as roof-top solar facilities, becoming "
           "available to its customers as a result of technological developments, federal and state subsidies, and declining costs of "
           "such alternatives."]}
LISTING = 'Edison International Common Stock is traded on the New York Stock Exchange under the symbol "EIX."'
BUSINESS = {y: ("the holding company of Southern California Edison (a regulated electric utility) and Edison Mission Group (competitive "
                "power generation through Edison Mission Energy, and Edison Capital's infrastructure and energy investments)")
            for y in (2009, 2010, 2011)}
BUSINESS[2012] = ("the holding company of Southern California Edison (a regulated electric utility); Edison Mission Energy, in Chapter 11 "
                  "from 2012-12-17, is deconsolidated and reported as a discontinued operation")
# the company's core EPS of the latest year and the year before, from the Q4 release published with each 10-K (the latest filing
# that prints each); FY2011 is restated without Edison Mission Energy by the Q4 2012 release (its results a discontinued operation)
COREY = {}
for q4, fy in (("EI25", 2009), ("EI30", 2010), ("EI36", 2011), ("EI41", 2012)):
    v_, r_, _ = row(RP[q4], CORE, anchor=r"^Full-Year Reconciliation of Core Earnings( \(Loss\))? Per Share")
    COREY[fy] = (v_[0], v_[1], q4, r_)
assert COREY[2009][1] == 3.84 and COREY[2010][1] == COREY[2009][0] and COREY[2011][1] == COREY[2010][0], COREY
q11 = quote(RP["EI41"], "Note: Basic losses include results from Edison Mission Energy.")
quote(RP["EI41"], "Effective December 17, 2012, Edison International no longer consolidates the earnings and losses of Edison Mission "
      "Energy (EME) or its subsidiaries due to EME and certain of its subsidiaries filing voluntary petitions for relief under Chapter 11 "
      "of the Bankruptcy Code.")
assert "cyclical" not in joined(KP["EI26"]).lower()
V = []
prev = old["history_vintages"][-1]
for sid, acc, fy, doc in TENK:
    k = KP[sid]
    sel = r"^Selected Financial Data: " + str(fy - 4)
    rev, rrev, _ = row(k, "Operating revenue", anchor=sel)
    sh, rsh, _ = row(k, r"Weighted-average shares of common stock outstanding \(in millions\)", anchor=sel)
    cont, rcont, _ = row(k, "Continuing operations", anchor=sel)
    assert len(rev) == len(sh) == len(cont) == 5
    stmt = r"^Consolidated Statements of Income \| Edison International"
    oi, roi, _ = row(k, "Operating income", anchor=stmt)
    trev, rtrev, _ = row(k, "Total operating revenue", anchor=stmt)
    pti, rpti, _ = row(k, PTIL, anchor=stmt)
    tax, rtax, _ = row(k, r"Income tax expense( \(benefit\))?", anchor=stmt)
    eu, reu, _ = row(k, "Electric utility", anchor=stmt)
    if fy <= 2011:
        cp, rcp, _ = row(k, "Competitive power generation", anchor=stmt)
    else:
        cp, rcp, _ = row(k, "Other", anchor=stmt)
    fs = rfs = None
    if fy == 2009:
        fs, rfs, _ = row(k, "Financial services and other", anchor=stmt)
    cf = r"^Consolidated Statements of Cash Flows \| Edison International"
    ocf, rocf, _ = row(k, "Net cash provided by operating activities", anchor=cf)
    capex, rcapex, _ = row(k, "Capital expenditures", anchor=cf)
    divp, rdivp, _ = row(k, "Dividends paid", anchor=cf)
    assert trev[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    for s_ in WHY[fy]:
        quote(k, s_)
    quote(k, LISTING)
    jl = joined(k).lower()
    assert "cyclical" not in jl, (fy, "a 10-K that says cyclical")
    assert "cloud" not in jl, (fy, "a 10-K that names the cloud")
    yrs = list(range(fy, fy - 5, -1))
    keep = [str(y) for y in range(fy - 9, fy + 1) if y >= 2002]          # the ten fiscal years to the latest one, from FY2002
    eps_n = {y: prev["eps_normalized"][y] for y in keep if y in prev["eps_normalized"]}
    eps_s = {y: prev["eps_sources"][y] for y in keep if y in prev["eps_sources"]}
    cy, cy0, q4, rq4 = COREY[fy]
    eps_n[str(fy)], eps_n[str(fy - 1)] = cy, cy0
    eps_s[str(fy)] = eps_s[str(fy - 1)] = q4
    gaap = {y: prev["eps_gaap"][y] for y in keep if y in prev["eps_gaap"]}
    revs = {y: prev["revenue_usd_b"][y] for y in keep if y in prev["revenue_usd_b"]}
    shs = {y: prev["diluted_shares_m"][y] for y in keep if y in prev["diluted_shares_m"]}
    rsrc = {y: prev["revenue_sources"][y] for y in keep if y in prev["revenue_sources"]}
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 4)
        shs[str(y)] = sh[i]
        rsrc[str(y)] = sid
    assert sorted(eps_n) == sorted(gaap) == sorted(revs) == sorted(shs) == keep, (fy, sorted(eps_n), keep)
    srcs = sorted({sid} | set(eps_s.values()) | set(rsrc.values()), key=lambda x: int(x[2:]))
    first_excl = {y: t for y, t in prev["eps_first_excluded"].items()} if "2002" in keep else {}
    groups = [["Electric utility (SCE)", round(eu[0] / 1000, 3), round((eu[0] / eu[1] - 1) * 100, 1)]]
    if fy <= 2011:
        groups.append(["Competitive power generation (EMG)", round(cp[0] / 1000, 3), round((cp[0] / cp[1] - 1) * 100, 1)])
    else:
        groups.append(["Other", round(cp[0] / 1000, 3), round((cp[0] / cp[1] - 1) * 100, 1)])
    if fs:
        groups.append(["Financial services and other", round(fs[0] / 1000, 3), round((fs[0] / fs[1] - 1) * 100, 1)])
    why = " ".join(f"'{s_}'" for s_ in WHY[fy]) + (
        f" (the FY{fy} 10-K's own words; no Edison International 10-K of FY2006-FY{fy} uses the word cyclical, so DURABLE, the MU rule"
        + ("; the technology sentence names no theme of the registry: text only" if fy >= 2011 else "") + ")")
    v = {"published": SOURCES[sid]["published"], "sources": srcs,
         "company": "Edison International", "exchange": "NYSE", "symbol": "EIX", "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(gaap.items())), "eps_sources": dict(sorted(eps_s.items())),
         "eps_first_excluded": first_excl,
         "revenue_usd_b": dict(sorted(revs.items())), "revenue_sources": dict(sorted(rsrc.items())),
         "diluted_shares_m": dict(sorted(shs.items())), "shares_sources": dict(sorted(rsrc.items())),
         "shares_note": prev["shares_note"],
         "normalization": prev["normalization"] + (
             "; FY2011 and FY2012 without Edison Mission Energy (deconsolidated 2012-12-17, a discontinued operation from the Q4 2012 "
             "release, which restates FY2011's core EPS), FY2010 and earlier with it as last printed: a seam, as published"
             if fy == 2012 else ""),
         "pe_window_start": "2002-01-01" if "2002" in keep else f"{keep[0]}-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.0f}M / total operating revenue ${trev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes "
                               f"{m(pti[0])} / revenue ${trev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax expense {m(tax[0])} / pre-tax income {m(pti[0])}",
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(consolidated: SCE's utility investment above all)"),
         "cash_return_text": f"dividends paid ${-divp[0]:,.0f}M in {fy}, no repurchase program (the statement of cash flows)",
         "groups": groups,
         "groups_basis": f"FY{fy % 100:02d} operating revenue by line (the statement of income)",
         "margin_signal_name": "EPS growth (core)",
         "kind": "DURABLE",
         "kind_text": ("An electric utility holding company with a competitive generation business" if fy <= 2011 else
                       "An electric utility holding company"),
         "why": why,
         "theme_quotes": {"CLOUD_absent": f"no Edison International 10-K of FY2009-FY{fy} contains the word cloud"},
         "rows": [rrev, rcont, rsh, roi, rtrev, rpti, rtax, reu, rcp] + ([rfs] if rfs else []) + [rocf, rcapex, rdivp, rq4]}
    V.append(v)
    prev = v
assert [v["eps_normalized"] for v in V][-1] == {"2003": 2.22, "2004": 1.5, "2005": 3.13, "2006": 3.07, "2007": 3.69, "2008": 3.84,
                                               "2009": 3.25, "2010": 3.48, "2011": 3.31, "2012": 3.92}, V[-1]["eps_normalized"]

# ── EPS guides: the core ranges (the history's measure); the basic (GAAP) ranges shown only ──
EG, DG, GW = [], [], []


def guide(fy, sid, doc, rng, q_, gaap=None, gq=None):
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": q_})
    if gaap:
        DG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gaap, "quote": gq,
                   "basis_note": "GAAP basic EPS, with the non-core items"})


def rng(p, label, anchor, col):
    """A guidance range from a reconciliation table: the `col`-th 'lo – hi' cell of the row."""
    ls = lines(p)
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
    for k in range(i, min(i + 12, len(ls))):
        c = [x.strip() for x in ls[k].split("|")]
        if re.fullmatch(label, c[0]):
            cell = c[1 + col]
            lo, hi = [float(x) for x in re.findall(r"\d+\.\d+", cell)]
            CHECK.setdefault(p, []).append(ls[k])
            return [lo, hi], ls[k]
    raise AssertionError((os.path.basename(p), label, anchor))


ANC = r"^Reconciliation of .*Guidance"
guide(2010, "EI25", "Q4 2009 release", [3.15, 3.45],
      quote(RP["EI25"], "The company announced its 2010 basic and core earnings guidance range of $3.15 to $3.45 per share."),
      [3.15, 3.45], "The company announced its 2010 basic and core earnings guidance range of $3.15 to $3.45 per share.")
for sid, doc, q_ in (("EI27", "Q1 2010 release", "Previously announced annual core earnings guidance of $3.15 - $3.45 per share is reaffirmed."),
                     ("EI28", "Q2 2010 release", "Edison International reaffirmed its 2010 core earnings guidance of $3.15 to $3.45 per share and "
                      "updated its basic earnings per share guidance to reflect year-to-date non-core items."),
                     ("EI29", "Q3 2010 release", "Edison International increased its 2010 core earnings guidance range from $3.15 to $3.45 per "
                      "share to $3.45 to $3.60 per share.")):
    c, _ = rng(RP[sid], r"EIX core earnings1?", ANC, 1)
    b, rb = rng(RP[sid], r"EIX basic earnings", ANC, 1)
    guide(2010, sid, doc, c, quote(RP[sid], q_), b, rb)
c, rc = rng(RP["EI30"], r"EIX core earnings1?", ANC, 0)
b, rb = rng(RP["EI30"], r"EIX basic earnings", ANC, 0)
guide(2011, "EI30", "Q4 2010 release", c,
      quote(RP["EI30"], "The company announced 2011 core earnings guidance of $2.60 to $2.90 per share."), b, rb)
for sid, doc, q_ in (("EI32", "Q1 2011 release", "Previously announced annual core earnings guidance of $2.60–$2.90 per share is reaffirmed."),
                     ("EI33", "Q2 2011 release", "Edison International reaffirmed its 2011 core earnings guidance of $2.60 to $2.90 per share"),
                     ("EI34", "Q3 2011 release", "Edison International increased its 2011 core earnings guidance to $2.90 to $3.00 per share, "
                      "and increased its basic earnings per share guidance to $2.89 to $2.99 per share.")):
    c, _ = rng(RP[sid], r"EIX core earnings1?", ANC, 1)
    b, rb = rng(RP[sid], r"EIX basic earnings( per share)?", ANC, 1)
    guide(2011, sid, doc, c, quote(RP[sid], q_), b, rb)
# FY2012: no guide in numbers in any filing (words only, until the 2012 General Rate Case decision; none came before the Q4 2012
# release's FY2013 guide), so FY11's core EPS stands (the rollover rule; the FY2009 reading)
for sid, q_ in (("EI36", "The company will provide 2012 earnings guidance after SCE has received a final decision on its 2012 General Rate "
                 "Case from the California Public Utilities Commission."),
                ("EI38", "The company will provide 2012 earnings guidance after SCE has received a final decision on its 2012 General Rate "
                 "Case from the CPUC."),
                ("EI39", "The company will not provide 2012 earnings guidance until SCE receives a final decision on its 2012 CPUC General "
                 "Rate Case.")):
    GW.append({"fy": 2012, "published": SOURCES[sid]["published"], "source": sid, "quote": quote(RP[sid], q_)})
assert "guidance" not in " ".join(x for x in lines(RP["EI40"]) if "2012" in x and "Earnings Guidance" in x)
BU = path("0000827052-12-000016", "EX-99.1__finalmarch2012businessup.rows.txt")
quote(BU, "Due to pending SCE regulatory and financial decisions impacting 2012 earnings, 2012 guidance will not be provided at this time")
guide(2013, "EI41", "Q4 2012 release", [3.45, 3.65],
      quote(RP["EI41"], "The company announced 2013 basic and core earnings guidance of $3.45 to $3.65 per share."), [3.45, 3.65],
      "The company announced 2013 basic and core earnings guidance of $3.45 to $3.65 per share.")
c, rc = rng(RP["EI43"], r"EIX Core EPS", ANC, 1)
b, rb = rng(RP["EI43"], r"EIX Basic EPS", ANC, 1)
assert c == [3.45, 3.65] and b == [3.51, 3.71]
guide(2013, "EI43", "Q1 2013 release", c, quote(RP["EI43"], "The company reaffirmed its 2013 core earnings guidance of $3.45 to $3.65 "
      "per share and updated its basic earnings guidance to a range of $3.51 to $3.71 per share based on first quarter results."), b, rb)
JS = path("0000827052-13-000115", "EX-99.2__*.rows.txt")
_jq = quote(JS, "EIX Core EPS $3.45 $3.55 $3.65 $3.25 $3.35 $3.45")
_jb = quote(JS, "EIX Basic EPS .51 $3.61 $3.71 $2.01 $2.59")
quote(JS, "$(0.92) to $(1.30) per share non-core charge range")
quote(path("0000827052-13-000115", "8-K__*.rows.txt"), "SCE\") issued a press release reporting plans for the permanent retirement "
      "of Units 2 and 3 of its San Onofre Nuclear Generating Station.")
guide(2013, J13, "8-K of 2013-06-07", [3.25, 3.45], _jq, [2.01, 2.59], _jb)
c, rc = rng(RP["EI45"], r"EIX Core EPS", ANC, 1)
b, rb = rng(RP["EI45"], r"EIX Basic EPS", ANC, 1)
assert c == [3.25, 3.45] and b == [2.22, 2.42]
guide(2013, "EI45", "Q2 2013 release", c, quote(RP["EI45"], "The company reaffirmed its 2013 core earnings guidance of $3.25 to $3.45 per "
      "share and updated its basic earnings guidance to $2.22 to $2.42 per share."), b, rb)
c, rc = rng(RP["EI46"], r"EIX Core EPS", ANC, 1)
b, rb = rng(RP["EI46"], r"EIX Basic EPS", ANC, 1)
assert c == [3.60, 3.70] and b == [2.50, 2.60]
guide(2013, "EI46", "Q3 2013 release", c, quote(RP["EI46"], "The company increased its 2013 core earnings guidance to $3.60 to $3.70 per "
      "share and its basic earnings guidance to $2.50 to $2.60 per share."), b, rb)
# the investor presentations of the range restate the releases' ranges (add nothing): 2010-06-01, 2010-06-04, 2011-06-02, 2013-08-26,
# 2013-09-23; asserted where they hold a table
for acc, s_ in (("0000950130-10-002730", "EIX core earnings per share1 $3.15 $3.30 $3.45 $3.15 $3.30 $3.45"),
                ("0001193125-10-133142", "EIX core earnings per share1 $3.15 $3.30 $3.45 $3.15 $3.30 $3.45"),
                ("0001193125-11-157386", "EIX core earnings per share1 $2.60 $2.75 $2.90 $2.60 $2.75 $2.90"),
                ("0000827052-13-000142", "EIX Core EPS $3.25 $3.35 $3.45 $3.25 $3.35 $3.45"),
                ("0000827052-13-000155", "EIX Core EPS $3.25 $3.35 $3.45 $3.25 $3.35 $3.45")):
    quote(path(acc, "EX-99.1__*.rows.txt"), s_)

# ── dividends: each print's 'Dividends declared per common share' for the quarter ──
DV = [{"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
       "note": (f"${p['raw']['dividend_q']:g} a quarter, ${p['raw']['dividend_q'] * 4:.2f} a year: the {p['quarter']} "
                + ("release's" if p["source"] != "EI30" else "print's (the FY2010 10-K's quarterly data)")
                + " 'Dividends declared per common share' for the quarter")} for p in PR]

# ── text only: Edison Mission Energy's Chapter 11 filing and deconsolidation (8-K of 2012-12-17), shown from its date until the
# FY2012 vintage reports EME as a discontinued operation; the 8-K's pro forma statements (exhibit 99.1) are unused ──
E8 = path("0000827052-12-000108", "8-K__*.rows.txt")
NOTES = [{"published": SOURCES[E12]["published"], "source": E12, "until_vintage": "EI42",
          "text": quote(E8, "Edison International has determined that, as a result of the bankruptcy filing and beginning on the Petition "
                        "Date, EME and the other Debtor Entities will be deconsolidated from Edison International's financial statements.")}]

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "eps_guides", "display_guides", "dividends"):
    assert all(x["published"] <= "2009-12-31" for x in old[k]), k
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["display_guides"] = old["display_guides"] + DG
f["dividends"] = old["dividends"] + DV
f["guide_words"] = GW
f["notes"] = NOTES
f["_doc"] = old["_doc"].replace("gen_eix.py (2008-2009) from", "gen_eix.py (2008-2009) and gen_eix_1013.py (2010-2013) from")
for k, v in old.items():                     # every earlier fact unchanged
    if k == "sources":
        assert all(f[k][s] == v[s] for s in v), k
    elif isinstance(v, list):
        assert f[k][:len(v)] == v, k
    else:
        assert f[k] == v or k == "_doc", k
for k in ("history_vintages", "prints", "eps_guides", "display_guides", "dividends"):
    assert [x["published"] for x in f[k]] == sorted(x["published"] for x in f[k]), k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "EIX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_eix_1013.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DG)} new display guides, {len(DV)} dividends, "
      f"{len(SOURCES)} new sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["sce_pct"], p["emg_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"],
          p["eps_q_prior"], p["eps_pct"], p["raw"]["dividend_q"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["eps_gaap"], v["groups"], v["tax_rate"], list(v["eps_first_excluded"]))
for g in EG:
    print("EG", g["fy"], g["published"], g["eps_guide"], g["doc"])
for g in DG:
    print("DG", g["fy"], g["published"], g["eps_guide"], g["doc"])
