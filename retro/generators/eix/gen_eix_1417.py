#!/usr/bin/env python3
"""Extend retro/facts/EIX.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_eix.py and gen_eix_1013.py: each raw figure is read from its own labelled row of a named table (the
row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and every quote is
asserted present in its own filing word for word. Only filings accepted on or before 2017-12-31 are read. The downloads (keep them
outside the repo, e.g. the session scratchpad), beside the ones gen_eix.py and gen_eix_1013.py list:

    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2013-10-29 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/eix/gen_eix_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/EIX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_eix_1417.json

--facts-in is the 2008-2013 sheet gen_eix_1013.py writes (default: retro/facts/EIX.json, which must then hold 2008-2013 only). What the
batch reads and decides is in retro/README.md, "EIX 2014-2017". Later ranges append the same way (a gen_eix_1821.py reading this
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
START, CUT = "2014-01-01", "2017-12-31"
CIK = 827052
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EIX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EIX.json"), encoding="utf-8"))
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

# ── sources (EI48 on; EI1-EI47 are gen_eix.py's and gen_eix_1013.py's) ────────────────────────────────────────────────────────────
NXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)", 3: "Q4 print (late February)",
       4: "Q1 print (late April or early May)"}
REL = [  # sid, accession, quarter, fy, q, release label
    ("EI48", "0000827052-14-000029", "Q4 2013", 2013, 4, "Feb 25"),
    ("EI50", "0000827052-14-000134", "Q1 2014", 2014, 1, "Apr 29"),
    ("EI51", "0000827052-14-000153", "Q2 2014", 2014, 2, "Jul 31"),
    ("EI52", "0000827052-14-000187", "Q3 2014", 2014, 3, "Oct 28"),
    ("EI53", "0000827052-15-000034", "Q4 2014", 2014, 4, "Feb 24"),
    ("EI55", "0000827052-15-000114", "Q1 2015", 2015, 1, "Apr 28"),
    ("EI56", "0000827052-15-000143", "Q2 2015", 2015, 2, "Jul 30"),
    ("EI57", "0000827052-15-000179", "Q3 2015", 2015, 3, "Oct 27"),
    ("EI59", "0000827052-16-000221", "Q4 2015", 2015, 4, "Feb 23"),
    ("EI61", "0000827052-16-000320", "Q1 2016", 2016, 1, "May 2"),
    ("EI62", "0000827052-16-000362", "Q2 2016", 2016, 2, "Jul 28"),
    ("EI63", "0000827052-16-000397", "Q3 2016", 2016, 3, "Nov 1"),
    ("EI64", "0000827052-17-000032", "Q4 2016", 2016, 4, "Feb 21"),
    ("EI66", "0000827052-17-000127", "Q1 2017", 2017, 1, "May 1"),
    ("EI67", "0000827052-17-000162", "Q2 2017", 2017, 2, "Jul 27"),
    ("EI68", "0000827052-17-000195", "Q3 2017", 2017, 3, "Oct 30")]
TENK = [  # sid, accession, fiscal year, Note number of the quarterly financial data
    ("EI49", "0000827052-14-000030", 2013, 19),
    ("EI54", "0000827052-15-000035", 2014, 18),
    ("EI60", "0000827052-16-000222", 2015, 18),
    ("EI65", "0000827052-17-000033", 2016, 18)]
for sid, acc, qtr, fy, qn, rel in REL:
    src(sid, acc, f"Edison International {qtr} results (8-K exhibit 99.1)", f"the {qtr} print and its EPS outlook")
for sid, acc, fy, _ in TENK:
    src(sid, acc, f"Edison International FY{fy} 10-K", f"history vintage FY{fy}; the 'why'")
N15 = src("EI58", "0000827052-15-000188", "Edison International 8-K: SCE's 2015 General Rate Case final decision and the updated 2015 "
          "earnings guidance (Items 8.01, 2.06 and 7.01, exhibit 99.1)", "the FY2015 core and basic EPS guidance as of 2015-11-09")
RP = {sid: path(acc, "EX-99.1__*.rows.txt") for sid, acc, *_ in REL}
KP = {sid: path(acc, "10-K__*.rows.txt") for sid, acc, fy, _ in TENK}
for sid, acc, *_ in REL:
    assert "after the close" in SOURCES[sid]["filed"], (sid, SOURCES[sid]["filed"])      # every release of the range after the close
# each Q4 release and its 10-K count from the same day, so still no Q4 print extends a vintage (the 2008-2009 reading)
for q4, k in (("EI48", "EI49"), ("EI53", "EI54"), ("EI59", "EI60"), ("EI64", "EI65")):
    assert SOURCES[q4]["published"] == SOURCES[k]["published"], (q4, k)

# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
STMT = r"^Consolidated Statements of Income"
REVL = r"(Total operating revenue|Operating revenue)"
OIL = r"Operating income( \(loss\))?"
PTIL = r"Income( \(loss\))? from continuing operations before income taxes"
SHL = r"Weighted-average shares of common stock outstanding, including effect of dilutive securities"
CORE_H = r"^Core earnings( \(losses\))?$"
PR = []


def stmt_rows(p, anchor=STMT):
    rev, rrev, _ = row(p, REVL, anchor=anchor)
    oi, roi, _ = row(p, OIL, anchor=anchor)
    pti, rpti, _ = row(p, PTIL, anchor=anchor)
    sh, rsh, _ = row(p, SHL, anchor=anchor)
    dv, rdv, _ = row(p, "Dividends declared per common share", anchor=anchor)
    eg, reg, _ = row(p, "Total", anchor=anchor, after=r"^Basic (\(loss\) )?earnings")
    return (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg)


def recon(p, per_share):
    """The release's reconciliation of core to basic earnings, per share or in millions: the basic (GAAP) SCE and Edison International
    rows, then the core rows under 'Core earnings (losses)'. Returns {key: (numbers, row text)}."""
    ls = lines(p)
    title = r"Earnings Per Share$" if per_share else r"Earnings \(in millions\)$"
    t = next(i for i, x in enumerate(ls) if re.search(title, x) and "Guidance" not in x)
    c = next(i for i in range(t, t + 40) if re.match(CORE_H, ls[i]))
    out = {}
    for key, lab, s in (("sce_g", "SCE", t), ("eix_g", "Edison International", t), ("sce", "SCE", c), ("eix", "Edison International", c)):
        v, r, k = row(p, lab, start=s)
        assert (k < c) == key.endswith("_g"), (os.path.basename(p), key, "a basic row after the core heading")
        out[key] = (v, r)
    return out


for sid, acc, qtr, fy, qn, rel in REL:
    p = RP[sid]
    (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg) = stmt_rows(p)
    cash, rcash, _ = row(p, r"Cash and (cash )?equivalents", anchor=r"^Consolidated Balance Sheets")
    ps, mm = recon(p, True), recon(p, False)
    ce, rce = ps["eix"]
    cm, rcm = mm["eix"]
    sce, rsce = mm["sce"]
    sce_g, rsce_g = mm["sce_g"]
    gm, rgm = mm["eix_g"]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "sce_m": sce[0], "sce_prior_m": sce[1], "emg_m": None, "emg_prior_m": None,
           "eps_q": ce[0], "eps_q_prior": ce[1], "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0], "dividend_q": dv[0]}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv, "eps_gaap": reg,
                 "eps_core": rce, "core_total": rcm, "sce": rsce, "emg": None, "cash": rcash, "gaap_total": rgm, "sce_gaap": rsce_g,
                 "emg_gaap": None},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "sce_pct": g1(sce[1], sce[0]), "emg_pct": None,
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": ce[0], "eps_q_prior": ce[1], "eps_pct": g1(ce[1], ce[0]), "diluted_shares_m": sh[0],
        "sales_note": f"total operating revenue {m(rev[0])} vs {m(rev[1])} a year earlier",
        "sce_note": f"SCE core earnings {m(sce[0])} vs {m(sce[1])}",
        "emg_note": ("EMG core earnings n/r: Edison Mission Energy is deconsolidated from 2012-12-17 (its Chapter 11 filing) and its "
                     "results are non-core discontinued operations, so the release reports SCE and EIX parent & other only"),
        "margin_note": f"operating income {m(oi[0])}, income from continuing operations before income taxes {m(pti[0])}",
        "eps_note": f"core {usd(ce[0])} vs {usd(ce[1])} (GAAP basic {usd(eg[0])} vs {usd(eg[1])})",
        "cash_note": f"cash and cash equivalents {m(cash[0])} at the quarter's end (consolidated)",
        "next_print": NXT[qn], "source_title": f"Edison International {qtr} results (8-K exhibit 99.1)"}
    PR.append(pr)
# the 2017 releases show the 2016 year-ago quarters as restated for the share-based payments standard adopted in the fourth quarter of
# 2016 effective January 1, 2016 (as published: each print against the year-ago column of its own release)
quote(RP["EI66"], "Edison International adopted this accounting standard during the fourth quarter of 2016, effective January 1, 2016.")

# ── the history vintages: the FY2013-FY2016 10-Ks (integrated: Item 6's five years, the statements; no exhibit 13) ─────────────────
HOLD = "Edison International is a holding company and, as such, it has no operations of its own."
SCE14 = ("SCE's financial results depend upon its ability to recover its costs and to earn a reasonable rate of return on capital "
         "investments in a timely manner from its customers through regulated rates.")
WHY = {
    2013: [HOLD, "SCE's financial results depend upon its ability to recover its costs in a timely manner from its customers through "
           "regulated rates.",
           "The entire electricity industry is undergoing extensive change, including technological advancements such as self-generation, "
           "energy storage and distributed generation that may change the nature of energy generation and delivery."],
    2014: [HOLD, SCE14,
           "The electricity industry is undergoing extensive change, including technological advancements such as energy storage and "
           "customer-owned generation that may change the nature of energy generation and delivery."],
    2015: [HOLD, SCE14,
           "The electricity industry is undergoing change, including technological advancements such as customer-owned generation and "
           "energy storage that could alter the nature of energy generation and delivery."],
    2016: [HOLD, SCE14,
           "California utilities are experiencing increasing deployment by customers and third parties of DERs, such as solar generation, "
           "energy storage, energy efficiency and demand response technologies."]}
LISTING = 'Edison International Common Stock is traded on the New York Stock Exchange under the symbol "EIX."'
EME_OUT = ("On April 1, 2014, under the Amended Plan of Reorganization, EME emerged from bankruptcy free of liabilities but remained an "
           "indirect wholly-owned subsidiary of Edison International, which will continue to be consolidated with Edison International for "
           "income tax purposes.")
BUSINESS = {2013: ("the holding company of Southern California Edison (a regulated electric utility); Edison Mission Energy, in Chapter 11 "
                   "from 2012-12-17, is deconsolidated and reported as a discontinued operation")}
for y in (2014, 2015, 2016):
    BUSINESS[y] = ("the holding company of Southern California Edison (a regulated electric utility) and of smaller competitive businesses; "
                   "Edison Mission Energy emerged from Chapter 11 on 2014-04-01 free of liabilities, kept only for income taxes")
KEY_TAIL = ("SCE's rate-regulated earnings carry the cash; EME emerged from Chapter 11\n"
            "  on 2014-04-01 under its plan, and EMG no longer reports (n/r).")
GHG = ("Any climate change regulation or other legal obligation that would require substantial reductions in GHG emissions or that would "
       "impose additional costs or charges for the emission of GHGs could significantly increase the cost of generating electricity from "
       "fossil fuels, as well as the cost of purchased power.")
COAL = {2013: ("In December 2013, SCE completed the sale of its ownership interest in Units 4 and 5 of the Four Corners Generating Station, "
              "a coal-fired electric generating facility in New Mexico, to the operator of the facility"),
        2014: "due to the sale of SCE's ownership interest in the Four Corners Generating Station in December 2013",
        2015: "due to the sale of SCE's ownership interest in the Four Corners Generating Station in December 2013",
        2016: "related to the sale of Four Corners, an electric generating facility in which SCE held a 48% ownership interest, in December 2013"}
CLOUDW = "This new standard provides guidance about whether a cloud computing arrangement includes a software license which may be capitalized in certain circumstances."
# the company's core EPS of the latest year and the year before, from the Q4 release published with each 10-K (the latest filing
# that prints each)
COREY = {}
for q4, fy in (("EI48", 2013), ("EI53", 2014), ("EI59", 2015), ("EI64", 2016)):
    v_, r_ = recon(RP[q4], True)["eix"]
    assert len(v_) == 6, (q4, v_)
    COREY[fy] = (v_[3], v_[4], q4, r_)
assert COREY[2013][1] == 3.92 and COREY[2014][1] == COREY[2013][0] and COREY[2015][1] == COREY[2014][0], COREY
assert COREY[2016][1] == COREY[2015][0], COREY
V = []
prev = old["history_vintages"][-1]
for sid, acc, fy, note_n in TENK:
    k = KP[sid]
    sel = r"^Selected Financial Data: " + str(fy - 4)
    rev, rrev, _ = row(k, "Operating revenue", anchor=sel)
    sh, rsh, _ = row(k, r"Weighted-average shares of common stock outstanding \(in millions\)", anchor=sel)
    cont, rcont, _ = row(k, "Continuing operations", anchor=sel)
    srev, rsrev, _ = row(k, "Operating revenue", anchor=sel, after=r"^Southern California Edison Company$")
    assert len(rev) == len(sh) == len(cont) == len(srev) == 5
    stmt = r"^Consolidated Statements of Income \| Edison International"
    oi, roi, _ = row(k, "Operating income", anchor=stmt)
    trev, rtrev, _ = row(k, "Total operating revenue", anchor=stmt)
    pti, rpti, _ = row(k, PTIL, anchor=stmt)
    tax, rtax, _ = row(k, r"Income tax expense( \(benefit\))?", anchor=stmt)
    cf = r"^Consolidated Statements of Cash Flows \| Edison International"
    ocf, rocf, _ = row(k, "Net cash provided by operating activities", anchor=cf)
    capex, rcapex, _ = row(k, "Capital expenditures", anchor=cf)
    divp, rdivp, _ = row(k, "Dividends paid", anchor=cf)
    assert trev[0] == rev[0] and trev[1] == rev[1], (fy, "the statement's revenue equals the selected data's")
    for s_ in WHY[fy]:
        quote(k, s_)
    quote(k, LISTING)
    quote(k, GHG)
    quote(k, COAL[fy])
    if fy >= 2014:
        quote(k, EME_OUT)
    jl = joined(k).lower()
    assert "cyclical" not in jl, (fy, "a 10-K that says cyclical")
    for w in ("e-commerce", "ecommerce", "streaming", "oil and gas", "coal reserves", "natural gas reserves", "refiner"):
        assert w not in jl, (fy, w)
    tq = {"ECOMMERCE_STREAMING_absent": (f"no Edison International 10-K of FY2013-FY{fy} contains the words e-commerce or streaming"),
          "ENERGY_TRANSITION_ghg": GHG, "ENERGY_TRANSITION_coal": COAL[fy]}
    if fy <= 2014:
        assert "cloud" not in jl, (fy, "a 10-K that names the cloud")
        tq["CLOUD_absent"] = f"no Edison International 10-K of FY2009-FY{fy} contains the word cloud"
    else:
        assert jl.count("cloud") == 2, (fy, "the cloud only in the accounting standard update's two sentences")
        tq["CLOUD_words"] = quote(k, CLOUDW)
    # the quarterly data: the Q4 dividend declared (the Q4 2013 release misprints it, see below)
    qd, rqd, _ = row(k, "Dividends declared per share", anchor=rf"^Note {note_n}\. Quarterly Financial Data \(Unaudited\)$")
    yrs = list(range(fy, fy - 5, -1))
    keep = [str(y) for y in range(fy - 9, fy + 1) if y >= 2002]          # the ten fiscal years to the latest one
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
    oth, oth0 = rev[0] - srev[0], rev[1] - srev[1]
    groups = [["Electric utility (SCE)", round(srev[0] / 1000, 3), round((srev[0] / srev[1] - 1) * 100, 1)],
              ["Other (Edison International less SCE)", round(oth / 1000, 3), round((oth / oth0 - 1) * 100, 1)]]
    why = " ".join(f"'{s_}'" for s_ in WHY[fy]) + (
        f" (the FY{fy} 10-K's own words; no Edison International 10-K of FY2006-FY{fy} uses the word cyclical, so DURABLE, the MU rule; "
        "the technology sentence names no theme of the registry: text only)")
    v = {"published": SOURCES[sid]["published"], "sources": srcs,
         "company": "Edison International", "exchange": "NYSE", "symbol": "EIX", "business_line": BUSINESS[fy],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(gaap.items())), "eps_sources": dict(sorted(eps_s.items())),
         "eps_first_excluded": {},
         "revenue_usd_b": dict(sorted(revs.items())), "revenue_sources": dict(sorted(rsrc.items())),
         "diluted_shares_m": dict(sorted(shs.items())), "shares_sources": dict(sorted(rsrc.items())),
         "shares_note": prev["shares_note"],
         "normalization": prev["normalization"],
         "pe_window_start": f"{keep[0]}-01-01",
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
         "groups_basis": f"FY{fy % 100:02d} operating revenue, SCE and the rest (the selected financial data)",
         "margin_signal_name": "EPS growth (core)",
         "kind": "DURABLE",
         "kind_text": "An electric utility holding company",
         "why": why,
         "theme_quotes": tq,
         "rows": [rrev, rcont, rsh, rsrev, roi, rtrev, rpti, rtax, rocf, rcapex, rdivp, rq4, rqd]}
    if fy >= 2014:
        v["key_tail"] = KEY_TAIL
    V.append(v)
    prev = v
    if fy == 2013:
        Q4DIV13 = (qd[1], rqd)
assert V[-1]["eps_normalized"] == {"2007": 3.69, "2008": 3.84, "2009": 3.25, "2010": 3.48, "2011": 3.31, "2012": 3.92, "2013": 3.8,
                                   "2014": 4.59, "2015": 4.1, "2016": 3.97}, V[-1]["eps_normalized"]

# ── EPS guides: the core ranges (the history's measure); the basic (GAAP) ranges shown only ──
EG, DG, GW = [], [], []


def guide(fy, sid, doc, rng, q_, gaap=None, gq=None):
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": q_})
    if gaap:
        DG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gaap, "quote": gq,
                   "basis_note": "GAAP basic EPS, with the non-core items"})


def trng(p, label, start=0):
    """The latest 'Low - Mid - High' range of a guidance table row (pipe-separated or not): its last three dollar figures."""
    ls = lines(p)
    for k in range(start, len(ls)):
        if re.match(label, ls[k]):
            xs = [float(x) for x in re.findall(r"\$?(\d+\.\d\d)", ls[k])]
            assert len(xs) in (3, 6), (os.path.basename(p), ls[k])
            CHECK.setdefault(p, []).append(ls[k])
            return [xs[-3], xs[-1]], ls[k]
    raise AssertionError((os.path.basename(p), label))


def gtab(sid):
    p = RP[sid]
    t = next(i for i, x in enumerate(lines(p)) if re.search(r"Earnings Guidance", x) and i > 10)
    c, rc = trng(p, r"^EIX Core EPS", t)
    b, rb = trng(p, r"^EIX Basic EPS", t)
    return c, rc, b, rb


Q = lambda sid, s: quote(RP[sid], s)
# FY2014: $3.60-3.80 (the Q4 2013 release, "basic and core"), the Q1 2014 basic range, the Q2 2014 words ("above the high end": words
# keep the last numeric range, the 2008 rule; its table restates the range as of 4/29/14), raised to $4.25-4.35 by the Q3 2014 release
guide(2014, "EI48", "Q4 2013 release", [3.60, 3.80],
      Q("EI48", "The company announced 2014 basic and core earnings guidance of $3.60 to $3.80 per share."), [3.60, 3.80],
      "The company announced 2014 basic and core earnings guidance of $3.60 to $3.80 per share.")
guide(2014, "EI50", "Q1 2014 release", [3.60, 3.80],
      Q("EI50", "The company reaffirmed its 2014 core earnings guidance of $3.60 to $3.80 per share and updated its basic earnings "
        "guidance to $3.24 to $3.44 per share to reflect first quarter non-core items."), [3.24, 3.44],
      "The company reaffirmed its 2014 core earnings guidance of $3.60 to $3.80 per share and updated its basic earnings guidance to "
      "$3.24 to $3.44 per share to reflect first quarter non-core items.")
c, rc, b, rb = gtab("EI51")
assert c == [3.60, 3.80] and b == [3.24, 3.44], (c, b)
guide(2014, "EI51", "Q2 2014 release", c, Q("EI51", "Based on the company’s year-to-date results, full-year earnings are expected to be "
      "above the high end of the guidance range due to several items not included in guidance."), b, rb)
c, rc, b, rb = gtab("EI52")
assert c == [4.25, 4.35] and b == [4.41, 4.51], (c, b)
guide(2014, "EI52", "Q3 2014 release", c, Q("EI52", "The company increased its 2014 core earnings guidance to $4.25 to $4.35 per share "
      "and its basic earnings guidance to $4.41 to $4.51 per share."), b, rb)
# FY2015: no guide in numbers until the Q3 2015 release (words: the company waited for SCE's 2015 General Rate Case decision), so FY14's
# core EPS stands (the rollover rule; the FY2009 and FY2012 reading); then the Q3 2015 range, and the 8-K of 2015-11-09 (the final
# decision) keeps the core range and lowers the basic range for the tax repair write-off
for sid, q_ in (("EI53", "Edison International will provide 2015 earnings guidance after a final decision has been issued by the "
                 "California Public Utilities Commission on the Southern California Edison 2015 General Rate Case."),
                ("EI55", "Edison International will provide 2015 earnings guidance after a final decision has been issued by the CPUC on "
                 "the Southern California Edison 2015 GRC."),
                ("EI56", "Edison International will provide 2015 earnings guidance after a final decision has been issued by the CPUC on "
                 "the Southern California Edison 2015 General Rate Case.")):
    GW.append({"fy": 2015, "published": SOURCES[sid]["published"], "source": sid, "quote": Q(sid, q_)})
c, rc, b, rb = gtab("EI57")
assert c == [3.77, 3.87] and b == [3.92, 4.02], (c, b)
guide(2015, "EI57", "Q3 2015 release", c, Q("EI57", "The company announced core earnings guidance of $3.77 to $3.87 per share and basic "
      "earnings guidance of $3.92 to $4.02 per share for 2015."), b, rb)
NB = path("0000827052-15-000188", "EX-99.1__*.rows.txt")
_nq = quote(NB, "As of October 27, 2015 As of November 9, 2015 Low Mid High Low Mid High SCE $3.97 $3.97 EIX Parent & Other (0.15) "
            "(0.15) EIX Core EPS1 $3.77 $3.82 $3.87 $3.77 $3.82 $3.87 Non-Core Items2 0.15 0.15 0.15 (0.98) (0.98) (0.98) EIX Basic EPS "
            "$3.92 $3.97 $4.02 $2.79 $2.84 $2.89")
quote(NB, "Non-core items as of November 9, 2015 also include ($1.17) per share write off of regulatory asset and $0.04 per share of NEIL "
      "settlement recovery")
quote(path("0000827052-15-000188", "8-K__*.rows.txt"), "As a result of the rate base offset included in the final decision, SCE expects "
      "to record an after tax impairment charge of $382 million during the fourth quarter of 2015 to write off the net regulatory asset "
      "for recovery of deferred income taxes related to 2012 – 2014 incremental tax repair deductions.")
guide(2015, N15, "8-K of 2015-11-09", [3.77, 3.87], _nq, [2.79, 2.89], _nq)
# FY2016: $3.81-4.01 (the Q4 2015 release, core and basic), reaffirmed, narrowed to $3.86-3.96 by the Q3 2016 release
c, rc, b, rb = gtab("EI59")
assert c == b == [3.81, 4.01], (c, b)
guide(2016, "EI59", "Q4 2015 release", c, Q("EI59", "The company announced core and basic earnings guidance of $3.81 to $4.01 per share "
      "for 2016."), b, rb)
c, rc, b, rb = gtab("EI61")
assert c == [3.81, 4.01] and b == [3.82, 4.02], (c, b)
guide(2016, "EI61", "Q1 2016 release", c, Q("EI61", "The company reaffirmed core earnings guidance of $3.81 to $4.01 per share for 2016 and "
      "updated its basic earnings guidance to $3.82 to $4.02 per share for a first quarter non-core item."), b, rb)
c, rc, b, rb = gtab("EI62")
assert c == [3.81, 4.01] and b == [3.82, 4.02], (c, b)
guide(2016, "EI62", "Q2 2016 release", c, rc, b, rb)
c, rc, b, rb = gtab("EI63")
assert c == [3.86, 3.96] and b == [3.87, 3.97], (c, b)
guide(2016, "EI63", "Q3 2016 release", c, rc, b, rb)
# FY2017: $4.04-4.24 (the Q4 2016 release, basic and core), reaffirmed, raised to $4.13-4.33 and $4.27-4.37
c, rc, b, rb = gtab("EI64")
assert c == b == [4.04, 4.24], (c, b)
guide(2017, "EI64", "Q4 2016 release", c, Q("EI64", "The company announced basic and core earnings guidance of $4.04 to $4.24 per share "
      "for 2017."), b, rb)
for sid, want in (("EI66", [4.04, 4.24]), ("EI67", [4.13, 4.33]), ("EI68", [4.27, 4.37])):
    c, rc, b, rb = gtab(sid)
    assert c == b == want, (sid, c, b)
    guide(2017, sid, f"{dict((s, q) for s, _, q, *_ in REL)[sid]} release", c, rc, b, rb)
# the business update and investor presentation 8-Ks of the range restate the releases' ranges (add nothing); asserted where they hold
# a table (the 8-K of 2015-11-09 above is the one that changes a range: the basic range)
for acc, s_ in (("0000827052-14-000086", "2014 Earnings Guidance as of 2/25/14 Low $3.60 Mid $3.70 High $3.80"),
                ("0000827052-15-000183", "Low Midpoint High SCE $3.97 EIX Parent & Other (0.15) EIX Core EPS1 $3.77 $3.82 $3.87"),
                ("0000827052-15-000192", "EIX Core EPS1 $3.77 $3.82 $3.87 $3.77 $3.82 $3.87"),
                ("0000827052-16-000331", "EIX Core EPS1 $3.81 $3.91 $4.01 $3.81 $3.91 $4.01")):
    quote(path(acc, "EX-99.1__*.rows.txt"), s_)

# ── dividends: each print's 'Dividends declared per common share' for the quarter; the Q4 2013 release prints $0.3350 beside its
# year's $1.3675 (the nine months' $1.0125 plus $0.355), so its quarter comes from the FY2013 10-K's quarterly data, the same afternoon ──
assert PR[0]["quarter"] == "Q4 2013" and PR[0]["raw"]["dividend_q"] == 0.335 and Q4DIV13[0] == 0.355
DV = []
for p in PR:
    if p["quarter"] == "Q4 2013":
        DV.append({"published": p["published"], "quarterly": Q4DIV13[0], "source": "EI49",
                   "note": ("$0.355 a quarter, $1.42 a year: the FY2013 10-K's quarterly data (Note 19, 'Dividends declared per share', "
                            "Fourth); the Q4 2013 release, the same afternoon, prints $0.3350 for the quarter beside $1.3675 for the year")})
        continue
    DV.append({"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
               "note": (f"${p['raw']['dividend_q']:g} a quarter, ${p['raw']['dividend_q'] * 4:.2f} a year: the {p['quarter']} release's "
                        "'Dividends declared per common share' for the quarter")})

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "eps_guides", "display_guides", "dividends", "guide_words", "notes"):
    assert all(x["published"] <= "2013-12-31" for x in old[k]), k
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["display_guides"] = old["display_guides"] + DG
f["dividends"] = old["dividends"] + DV
f["guide_words"] = old["guide_words"] + GW
f["_doc"] = old["_doc"].replace(" and gen_eix_1013.py (2010-2013) from", ", gen_eix_1013.py (2010-2013) and gen_eix_1417.py (2014-2017) from")
assert f["_doc"] != old["_doc"]
for k, v in old.items():                     # every earlier fact unchanged
    if k == "sources":
        assert all(f[k][s] == v[s] for s in v), k
    elif isinstance(v, list):
        assert f[k][:len(v)] == v, k
    else:
        assert f[k] == v or k == "_doc", k
for k in ("history_vintages", "prints", "eps_guides", "display_guides", "dividends", "guide_words"):
    assert [x["published"] for x in f[k]] == sorted(x["published"] for x in f[k]), k
assert all(s["published"] <= CUT for s in f["sources"].values())
out = A.out or os.path.join(REPO, "retro", "facts", "EIX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_eix_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DG)} new display guides, {len(DV)} dividends, "
      f"{len(GW)} guide words, {len(SOURCES)} new sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["sce_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"],
          p["eps_q_prior"], p["eps_pct"], p["raw"]["dividend_q"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["eps_gaap"], v["groups"], v["tax_rate"], v["pe_window_start"])
for g in EG:
    print("EG", g["fy"], g["published"], g["eps_guide"], g["doc"])
for g in DG:
    print("DG", g["fy"], g["published"], g["eps_guide"], g["doc"])
