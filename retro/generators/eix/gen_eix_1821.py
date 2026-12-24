#!/usr/bin/env python3
"""Extend retro/facts/EIX.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_eix.py, gen_eix_1013.py and gen_eix_1417.py: each raw figure is read from its own labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is computed, and
every quote is asserted present in its own filing word for word. Only filings accepted on or before 2021-12-31 are read. The
downloads (keep them outside the repo, e.g. the session scratchpad), beside the ones the earlier generators list:

    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2018-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2019-10-29 --to 2019-10-29 --forms 10-Q

    python3 -I retro/generators/eix/gen_eix_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/EIX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_eix_1821.json

--facts-in is the 2008-2017 sheet gen_eix_1417.py writes (default: retro/facts/EIX.json, which must then hold 2008-2017 only). What the
batch reads and decides is in retro/README.md, "EIX 2018-2021". Later ranges append the same way (a gen_eix_2226.py reading this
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
START, CUT = "2018-01-01", "2021-12-31"
CIK = 827052
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EIX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EIX.json"), encoding="utf-8"))
assert all(s["published"] <= "2017-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2017 sheet"
f = copy.deepcopy(old)
CHECK = {}
TEXT = {}
norm = lambda s: re.sub(r"\s+", " ", s).strip()
ZW = "​﻿"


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
    if t in ("—", "--", "–", "-", "", "�"):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


# a number cell: '1,234', '(0.12)', '$ 0.76', '$(0.12)', '$ (0.25)', '—', '--' or the converter's replacement character for a dash
NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]{1,2}$|^�$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip().strip(ZW).strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, minval=None, absmin=None, stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line matching
    `anchor` (and then `after`), and before the first line matching `stop` after it, whose other cells are numbers (blank cells, the
    2021 releases' spacer columns, are skipped); returns (numbers, the row's text, its line index). The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(ls)) if re.search(a, ls[k]))
    end = len(ls)
    if stop:
        end = next((k for k in range(i + 1, len(ls)) if re.search(stop, ls[k])), len(ls))
    for k in range(i, end):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and any(cells[1:]) and all(NUMCELL.match(c) for c in cells[1:] if c):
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
    if (t.hour, t.minute) >= (16, 0) or day not in TDAYS:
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

# ── sources (EI69 on; EI1-EI68 are the earlier generators') ─────────────────────────────────────────────────────────────────────────
NXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)", 3: "Q4 print (late February)",
       4: "Q1 print (late April or early May)"}
REL = [  # sid, accession, quarter, fy, q, release label
    ("EI69", "0000827052-18-000045", "Q4 2017", 2017, 4, "Feb 22"),
    ("EI71", "0000827052-18-000114", "Q1 2018", 2018, 1, "May 1"),
    ("EI72", "0000827052-18-000135", "Q2 2018", 2018, 2, "Jul 26"),
    ("EI73", "0000827052-18-000152", "Q3 2018", 2018, 3, "Oct 30"),
    ("EI74", "0000827052-19-000033", "Q4 2018", 2018, 4, "Feb 28"),
    ("EI76", "0000827052-19-000107", "Q1 2019", 2019, 1, "Apr 30"),
    ("EI78", "0000827052-19-000134", "Q2 2019", 2019, 2, "Jul 25"),
    ("EI79", "0000827052-19-000167", "Q3 2019", 2019, 3, "Oct 29"),
    ("EI81", "0000827052-20-000025", "Q4 2019", 2019, 4, "Feb 27"),
    ("EI83", "0000827052-20-000090", "Q1 2020", 2020, 1, "Apr 30"),
    ("EI84", "0000827052-20-000110", "Q2 2020", 2020, 2, "Jul 28"),
    ("EI86", "0000827052-20-000133", "Q3 2020", 2020, 3, "Oct 27"),
    ("EI87", "0000827052-21-000018", "Q4 2020", 2020, 4, "Feb 25"),
    ("EI89", "0001558370-21-004913", "Q1 2021", 2021, 1, "Apr 27"),
    ("EI90", "0001558370-21-009596", "Q2 2021", 2021, 2, "Jul 29"),
    ("EI92", "0001558370-21-014092", "Q3 2021", 2021, 3, "Nov 2")]
TENK = [  # sid, accession, fiscal year
    ("EI70", "0000827052-18-000046", 2017),
    ("EI75", "0000827052-19-000034", 2018),
    ("EI82", "0000827052-20-000026", 2019),
    ("EI88", "0000827052-21-000019", 2020)]
for sid, acc, qtr, fy, qn, rel in REL:
    src(sid, acc, f"Edison International {qtr} results (8-K exhibit 99.1)", f"the {qtr} print and its EPS outlook")
for sid, acc, fy in TENK:
    src(sid, acc, f"Edison International FY{fy} 10-K", f"history vintage FY{fy}; the 'why'")
G19 = src("EI77", "0000827052-19-000117", "Edison International 8-K: SCE's 2018 General Rate Case decision and 2019 earnings guidance "
          "(Items 2.06, 7.01 and 8.01, exhibit 99.1 business update supplement)", "the FY2019 core and basic EPS guidance as of 2019-05-28")
Q319 = src("EI80", "0000827052-19-000166", "Edison International Q3 2019 10-Q", "the Q3 2019 quarter's statement of income (the release "
           "prints the nine months only)")
G20 = src("EI85", "0000827052-20-000124", "Edison International 8-K: SCE's subrogation settlement for the Thomas and Koenigstein fires "
          "and Montecito Mudslides and the reaffirmed 2020 earnings guidance (Items 7.01 and 8.01, exhibit 99.1)",
          "the FY2020 core and basic EPS guidance as of 2020-09-22")
G21 = src("EI91", "0001558370-21-012568", "Edison International 8-K: SCE's 2021 General Rate Case track 1 decision and 2021 earnings "
          "guidance (Items 7.01 and 8.01, exhibit 99.1 business update supplement)", "the FY2021 core and basic EPS guidance as of 2021-09-16")
RP = {sid: path(acc, "EX-99.1__*.rows.txt") for sid, acc, *_ in REL}
KP = {sid: path(acc, "10-K__*.rows.txt") for sid, acc, fy in TENK}
for sid, acc, *_ in REL:
    assert "after the close" in SOURCES[sid]["filed"], (sid, SOURCES[sid]["filed"])      # every release of the range after the close
# each Q4 release and its 10-K count from the same day, so still no Q4 print extends a vintage (the 2008-2009 reading)
for q4, k in (("EI69", "EI70"), ("EI74", "EI75"), ("EI81", "EI82"), ("EI87", "EI88")):
    assert SOURCES[q4]["published"] == SOURCES[k]["published"], (q4, k)
assert SOURCES[Q319]["published"] == SOURCES["EI79"]["published"], "the Q3 2019 10-Q counts from the release's day"

# ── the basis change: from the Q3 2019 release, core earnings also exclude the amortization of SCE's Wildfire Insurance Fund
# contributions, an expense of every year of the fund's estimated ten-year life, which recurs; so core no longer excludes only
# one-offs, and from that release the history, the prints' EPS and SCE signals and the guides are on GAAP basic EPS (the AVGO, PFE, V,
# SPGI, HON and SBUX rule) ──
GAAP_FROM = SOURCES["EI79"]["published"]
WIF_Q = quote(RP["EI79"], "Includes a charge of $67 million ($48 million after-tax) recorded in the third quarter of 2019 from the "
              "amortization of SCE’s contributions to the Wildfire Insurance Fund.")
_bu = path("0000827052-19-000167", "EX-99.2__*.rows.txt")     # the release 8-K's exhibit 99.2: the prepared remarks
WIF_LIFE = quote(_bu, "Based on a number of assumptions, including recent wildfire activity, we estimate the life to be 10 years.")
WIF_NONCORE = quote(_bu, "Since our wildfire fund contributions relate to a change in law and are not tied to our ongoing operational "
                    "decisions, we are classifying this expense as a non-core item.")
WIF_ANNUAL = quote(RP["EI78"], "SCE will make its initial contribution of approximately $2.4 billion to the wildfire insurance fund by "
                   "September 10, 2019 and its annual contributions of approximately $95 million on each January 1 for the subsequent 10 "
                   "years.")
BASIS_NOTE = ("core earnings from the Q3 2019 release also exclude the amortization of SCE's Wildfire Insurance Fund contributions, an "
              "expense of each year of the fund's estimated ten-year life (it recurs), so GAAP basic EPS stands")

# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
STMT = r"^Consolidated Statements of Income"
REVL = r"(Total operating revenue|Operating revenue)"
OIL = r"Operating income( \(loss\))?|Operating \(loss\) income"
PTIL = (r"(Income|\(Loss\) income|Income \(loss\))( from continuing operations)? before (income )?taxes")
SHL = r"Weighted[- ]average shares of common stock outstanding, including effect of dilutive securities"
CORE_H = r"^Core earnings( \(losses\))?( \|.*)?$"
STOP = r"^Consolidated Balance Sheets"
PR = []


def stmt_rows(p, anchor=STMT):
    rev, rrev, _ = row(p, REVL, anchor=anchor, stop=STOP)
    oi, roi, _ = row(p, OIL, anchor=anchor, stop=STOP)
    pti, rpti, _ = row(p, PTIL, anchor=anchor, stop=STOP)
    sh, rsh, _ = row(p, SHL, anchor=anchor, stop=STOP)
    try:
        dv, rdv, _ = row(p, "Dividends declared per common share", anchor=anchor, stop=STOP)
    except AssertionError:
        dv, rdv = None, None                     # from the Q4 2018 release the statements carry no dividend row
    try:   # basic EPS from continuing operations: the 'Continuing operations' row under the basic heading, else the single basic row
        eg, reg, _ = row(p, "Continuing operations", anchor=anchor, after=r"^Basic (\(loss\) )?earnings( \(loss\))?", stop=r"^Diluted")
    except AssertionError:
        eg, reg, _ = row(p, r"Basic (\(loss\) )?earnings( \(loss\))? per common share attributable to Edison International common "
                         r"shareholders:?", anchor=anchor, stop=STOP)
    return (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg)


def recon(p, per_share):
    """The release's reconciliation of core to basic earnings, per share or in millions: the basic (GAAP) SCE and Edison International
    rows, then the core rows under 'Core earnings (losses)'. Returns {key: (numbers, row text)}."""
    ls = lines(p)
    title = r"Earnings Per Share$" if per_share else r"Earnings \(in millions\)$"
    t = next(i for i, x in enumerate(ls) if re.search(title, x.strip(ZW + " ")) and "Guidance" not in x)
    c = next(i for i in range(t, t + 40) if re.match(CORE_H, ls[i].strip(ZW + " ")))
    out = {}
    for key, lab, s in (("sce_g", "SCE", t), ("eix_g", "Edison International", t), ("sce", "SCE", c), ("eix", "Edison International", c)):
        v, r, k = row(p, lab, start=s)
        assert (k < c) == key.endswith("_g"), (os.path.basename(p), key, "a basic row after the core heading")
        out[key] = (v, r)
    return out


for sid, acc, qtr, fy, qn, rel in REL:
    p = RP[sid]
    fsrc = None
    if sid == "EI79":       # the Q3 2019 release's statement of income gives the nine months only; the quarter is the 10-Q's
        assert row(p, REVL, anchor=STMT)[0] == [9377.0, 9648.0], "the Q3 2019 release's statement is the nine months"
        quote(p, "Nine months ended September 30,")
        qp = path("0000827052-19-000166", "10-Q__*.rows.txt")
        (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg) = stmt_rows(qp)
        assert rev[2:] == [9377.0, 9648.0], "the 10-Q's nine months equal the release's"
        fsrc = ("the release prints the nine months only, so revenue, operating and pre-tax income, shares and basic EPS are the "
                "Q3 2019 10-Q's (accepted the same evening, after the close)")
    else:
        (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (dv, rdv), (eg, reg) = stmt_rows(p)
    cash, rcash, _ = row(p, r"Cash and (cash )?equivalents", anchor=r"^Consolidated Balance Sheets")
    ps, mm = recon(p, True), recon(p, False)
    ce, rce = ps["eix"]
    sce, rsce = mm["sce"]
    sce_g, rsce_g = mm["sce_g"]
    gm, rgm = mm["eix_g"]
    cm, rcm = mm["eix"]
    gaap = SOURCES[sid]["published"] >= GAAP_FROM
    if gaap:        # the EPS and SCE signals on GAAP (basic EPS from continuing operations; SCE's net income available for common)
        s_now, s_prior, e_now, e_prior = sce_g[0], sce_g[1], eg[0], eg[1]
    else:
        s_now, s_prior, e_now, e_prior = sce[0], sce[1], ce[0], ce[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "sce_m": s_now, "sce_prior_m": s_prior, "emg_m": None, "emg_prior_m": None,
           "eps_q": e_now, "eps_q_prior": e_prior, "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0],
           "dividend_q": dv[0] if dv else None}
    if gaap:
        raw.update(core_sce_m=sce[0], core_sce_prior_m=sce[1], core_eps_q=ce[0], core_eps_q_prior=ce[1])
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": rdv, "eps_gaap": reg,
                 "eps_core": rce, "core_total": rcm, "sce": rsce, "emg": None, "cash": rcash, "gaap_total": rgm, "sce_gaap": rsce_g,
                 "emg_gaap": None},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "sce_pct": g1(s_prior, s_now), "emg_pct": None,
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e_now, "eps_q_prior": e_prior, "eps_pct": g1(e_prior, e_now), "diluted_shares_m": sh[0],
        "sales_note": f"total operating revenue {m(rev[0])} vs {m(rev[1])} a year earlier",
        "sce_note": (f"SCE earnings (GAAP, net income available for common stock) {m(sce_g[0])} vs {m(sce_g[1])} (core {m(sce[0])} vs "
                     f"{m(sce[1])}: {BASIS_NOTE})" if gaap else f"SCE core earnings {m(sce[0])} vs {m(sce[1])}"),
        "emg_note": ("EMG core earnings n/r: Edison Mission Energy is deconsolidated from 2012-12-17 (its Chapter 11 filing) and its "
                     "results are non-core discontinued operations, so the release reports SCE and EIX parent & other only"),
        "margin_note": f"operating income {m(oi[0])}, income from continuing operations before income taxes {m(pti[0])}",
        "eps_note": (f"GAAP basic {usd(eg[0])} vs {usd(eg[1])} (core {usd(ce[0])} vs {usd(ce[1])})" if gaap else
                     f"core {usd(ce[0])} vs {usd(ce[1])} (GAAP basic {usd(eg[0])} vs {usd(eg[1])})"),
        "cash_note": f"cash and cash equivalents {m(cash[0])} at the quarter's end (consolidated)",
        "next_print": NXT[qn], "source_title": f"Edison International {qtr} results (8-K exhibit 99.1)"}
    if gaap:
        pr["basis"] = "GAAP"
        pr["basis_note"] = BASIS_NOTE
    if fsrc:
        pr["figures_source"], pr["figures_sources"] = fsrc, [Q319]
    PR.append(pr)
quote(RP["EI69"], "Edison International adopted this accounting standard during the fourth quarter of 2016, effective January 1, 2016.")
# the Q3 2019 print's SCE year-ago figure is GAAP: Q3 2018 had no non-core items at SCE (the release's own column)
assert [p["quarter"] for p in PR if p.get("basis")] == ["Q3 2019", "Q4 2019", "Q1 2020", "Q2 2020", "Q3 2020", "Q4 2020", "Q1 2021",
                                                        "Q2 2021", "Q3 2021"]

# ── the history vintages: the FY2017-FY2020 10-Ks (integrated with SCE's: Item 6's five years, the statements) ─────────────────────
HOLD = "Edison International is a holding company and, as such, it has no operations of its own."
SCE14 = ("SCE's financial results depend upon its ability to recover its costs and to earn a reasonable rate of return on capital "
         "investments in a timely manner from its customers through regulated rates.")
TECH = {2017: ("The electric power industry is undergoing transformative change driven by technological advances such as customer-owned "
               "generation and energy storage, which is altering the nature of energy generation and delivery."),
        2018: ('In addition to responding to the "new normal" of increased wildfire-activity in California, the electric power industry is '
               "also undergoing transformative change driven by technological advances, such as customer-owned generation, electric "
               "vehicles and energy storage, which is altering the nature of energy generation and delivery."),
        2019: ('In addition to responding to the "new normal" of increased wildfire-activity in California, the electric power industry is '
               "also undergoing transformative change driven by technological advances, such as customer-owned generation, electric "
               "vehicles and energy storage, which are altering the nature of energy generation and delivery."),
        2020: ("The electric power industry is undergoing transformative change driven by technological advances, such as customer-owned "
               "generation, electric vehicles and energy storage, which are altering the nature of energy generation and delivery.")}
WHY = {y: [HOLD, SCE14, TECH[y]] for y in TECH}
LISTING = 'Edison International Common Stock is traded on the New York Stock Exchange under the symbol "EIX."'
BUSINESS = ("the holding company of Southern California Edison (a regulated electric utility) and of smaller competitive businesses; "
            "Edison Mission Energy emerged from Chapter 11 on 2014-04-01 free of liabilities, kept only for income taxes")
GHG = "California is committed to reducing its GHG emissions, improving local air quality and supporting continued economic growth."
COAL = {2018: ("SCE does not expect the impact of the Affordable Clean Energy Rule to be material because it does not own or purchase power "
               "from coal-fired generating facilities and a significant portion of the power it delivers to its customers comes from "
               "renewable resources."),
        2019: ("SCE does not expect the impact of the Affordable Clean Energy Rule to be material because it does not own or purchase power "
               "from coal-fired generating facilities.")}
EV_WORDS = {y: TECH[y] for y in (2018, 2019, 2020)}
EV_WORDS[2017] = ("In addition, enabling California’s clean energy economy goals will require sustained investments in grid modernization, "
                  "renewable integration projects, energy efficiency programs, energy storage options and electric vehicle infrastructures.")
# the company's core EPS of the latest year and the year before, from the Q4 release published with each 10-K (the latest filing that
# prints each)
COREY = {}
for q4, fy in (("EI69", 2017), ("EI74", 2018), ("EI81", 2019), ("EI87", 2020)):
    v_, r_ = recon(RP[q4], True)["eix"]
    assert len(v_) == 6, (q4, v_)
    COREY[fy] = (v_[3], v_[4], q4, r_)
assert COREY[2017][:2] == (4.50, 3.97) and COREY[2018][:2] == (4.15, 4.50) and COREY[2019][:2] == (4.70, 4.15), COREY
assert COREY[2020][:2] == (4.52, 4.70), COREY
# the one-off tests on the GAAP years (FY2019 on): every non-core item each Q4 release lists, summed after tax, less the Wildfire
# Insurance Fund amortization (recurring), against the year's net income attributable to common shareholders (the AAPL FY2002 test and
# its mirror, all lines summed: the NEM and TMO reading)
ONEOFF = {}
for q4, fy, amort_re in (("EI81", 2019, r"Includes amortization of SCE.s Wildfire Insurance Fund expenses of \$85 million \(\$61 million "
                                        r"after-tax\) and \$152 million \(\$109 million after-tax\)"),
                         ("EI87", 2020, r"Includes amortization of SCE.s Wildfire Insurance Fund expenses of \$84 million \(\$61 million "
                                        r"after-tax\) and \$336 million \(\$242 million after-tax\)")):
    p = RP[q4]
    mm = recon(p, False)
    tot, rtot, _ = row(p, "Total non-core items", anchor=r"Core Earnings \(in millions\)$")
    ni = mm["eix_g"][0][3]
    am = re.search(amort_re, joined(p))
    assert am, (q4, "the amortization footnote")
    CHECK.setdefault(p, []).append(am.group(0))
    amort = float(re.findall(r"\$(\d+) million after-tax", am.group(0))[-1])
    one = tot[3] + amort                          # the listed one-offs net of tax (negative: charges)
    ONEOFF[fy] = {"net_income_m": ni, "non_core_m": tot[3], "wif_amortization_m": -amort, "one_offs_m": one, "row": rtot}
    assert -one < ni, (fy, "a distorted year by the AAPL FY2002 test needs its encoding first")
    assert not (one > 0 and one > ni - one), (fy, "the mirror test")
assert ONEOFF[2019]["one_offs_m"] == -202 and ONEOFF[2019]["net_income_m"] == 1284, ONEOFF[2019]
assert ONEOFF[2020]["one_offs_m"] == -705 and ONEOFF[2020]["net_income_m"] == 739, ONEOFF[2020]

V = []
prev = old["history_vintages"][-1]
for sid, acc, fy in TENK:
    k = KP[sid]
    sel = r"^Selected Financial Data: " + str(fy - 4)
    rev, rrev, _ = row(k, r"Operating revenue1?", anchor=sel)
    sh, rsh, _ = row(k, r"Weighted[- ]average shares of common stock outstanding( \(in millions\))?", anchor=sel)
    cont, rcont, _ = row(k, "Continuing operations", anchor=sel)
    srev, rsrev, _ = row(k, r"Operating revenue1?", anchor=sel, after=r"^Southern California Edison Company$")
    assert len(rev) == len(sh) == len(cont) == len(srev) == 5
    stmt = r"^Consolidated Statements of Income \| Edison International"
    oi, roi, _ = row(k, OIL, anchor=stmt)
    trev, rtrev, _ = row(k, "Total operating revenue", anchor=stmt)
    pti, rpti, _ = row(k, PTIL, anchor=stmt)
    tax, rtax, _ = row(k, r"Income tax (expense \(benefit\)|\(benefit\) expense|expense|benefit)", anchor=stmt)
    cf = r"^Consolidated Statements of Cash Flows \| Edison International"
    ocf, rocf, _ = row(k, "Net cash provided by operating activities", anchor=cf)
    capex, rcapex, _ = row(k, "Capital expenditures", anchor=cf)
    divp, rdivp, _ = row(k, "Dividends paid", anchor=cf)
    assert trev[0] == rev[0] and trev[1] == rev[1], (fy, "the statement's revenue equals the selected data's")
    for s_ in WHY[fy]:
        quote(k, s_)
    quote(k, LISTING)
    quote(k, GHG)
    quote(k, EV_WORDS[fy])
    if fy in COAL:
        quote(k, COAL[fy])
    jl = joined(k).lower()
    assert "cyclical" not in jl, (fy, "a 10-K that says cyclical")
    for w in ("e-commerce", "ecommerce", "streaming", "oil and gas", "coal reserves", "natural gas reserves", "refiner", "cloud",
              "crypto", "blockchain", "bitcoin", "four corners"):
        assert w not in jl, (fy, w)
    tq = {"ECOMMERCE_STREAMING_absent": f"no Edison International 10-K of FY2013-FY{fy} contains the words e-commerce or streaming",
          "CLOUD_absent": f"the FY{fy} 10-K does not contain the word cloud",
          "ENERGY_TRANSITION_ghg": GHG,
          "ENERGY_TRANSITION_text": ("no Edison International 10-K names oil, gas or coal reserves of its own or a refinery (SCE sold its "
                                     "Four Corners coal plant interest in December 2013" + (f"; '{COAL[fy]}'" if fy in COAL else "") + ")"),
          "EV_words": EV_WORDS[fy],
          "CRYPTO_absent": f"the FY{fy} 10-K contains none of the words crypto, cryptocurrency, blockchain or bitcoin"}
    # the quarterly data: the Q4 dividend declared (from the Q4 2018 release the statements carry no dividend row)
    qd, rqd, qk = row(k, "Dividends declared per share", anchor=r"^Edison International's quarterly financial data is as follows:$")
    qhead = next(cells_of(lines(k)[j]) for j in range(qk, 0, -1) if "Fourth" in lines(k)[j])
    CHECK.setdefault(k, []).append(" | ".join(qhead))
    q4i = qhead[1:].index("Fourth")             # the FY2017-FY2018 tables lead with the year's total, the FY2019-FY2020 tables do not
    assert len(qd) == len(qhead) - 1, (fy, qhead, qd)
    yrs = list(range(fy, fy - 5, -1))
    keep = [str(y) for y in range(fy - 9, fy + 1)]          # the ten fiscal years to the latest one
    eps_n = {y: prev["eps_normalized"][y] for y in keep if y in prev["eps_normalized"]}
    eps_s = {y: prev["eps_sources"][y] for y in keep if y in prev["eps_sources"]}
    gaap = {y: prev["eps_gaap"][y] for y in keep if y in prev["eps_gaap"]}
    revs = {y: prev["revenue_usd_b"][y] for y in keep if y in prev["revenue_usd_b"]}
    shs = {y: prev["diluted_shares_m"][y] for y in keep if y in prev["diluted_shares_m"]}
    rsrc = {y: prev["revenue_sources"][y] for y in keep if y in prev["revenue_sources"]}
    for i, y in enumerate(yrs):
        gaap[str(y)] = cont[i]
        revs[str(y)] = round(rev[i] / 1000, 4)
        shs[str(y)] = sh[i]
        rsrc[str(y)] = sid
    cy, cy0, q4, rq4 = COREY[fy]
    # core to FY2018 (the latest Q4 release that prints each year); FY2019 on at GAAP basic EPS from continuing operations (the 10-K)
    for y, v_ in ((fy, cy), (fy - 1, cy0)):
        if y <= 2018:
            eps_n[str(y)], eps_s[str(y)] = v_, q4
        else:
            eps_n[str(y)], eps_s[str(y)] = gaap[str(y)], sid
    assert sorted(eps_n) == sorted(gaap) == sorted(revs) == sorted(shs) == keep, (fy, sorted(eps_n), keep)
    srcs = sorted({sid} | set(eps_s.values()) | set(rsrc.values()), key=lambda x: int(x[2:]))
    oth, oth0 = rev[0] - srev[0], rev[1] - srev[1]
    groups = [["Electric utility (SCE)", round(srev[0] / 1000, 3), round((srev[0] / srev[1] - 1) * 100, 1)],
              ["Other (Edison International less SCE)", round(oth / 1000, 3), round((oth / oth0 - 1) * 100, 1)]]
    why = " ".join(f"'{s_}'" for s_ in WHY[fy]) + (
        f" (the FY{fy} 10-K's own words; no Edison International 10-K of FY2006-FY{fy} uses the word cyclical, so DURABLE, the MU rule; "
        "the technology sentence names no theme of the registry as a threat to the utility: text only)")
    normalization = prev["normalization"]
    if fy >= 2019:
        normalization = (prev["normalization"] + "; from FY2019 GAAP basic EPS from continuing operations (the 10-K's selected data), "
                         "as the company's core earnings from the Q3 2019 release also exclude the amortization of SCE's Wildfire "
                         "Insurance Fund contributions, which recurs (FY2018 and earlier keep their core figures: a seam, as published)")
    v = {"published": SOURCES[sid]["published"], "sources": srcs,
         "company": "Edison International", "exchange": "NYSE", "symbol": "EIX", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(gaap.items())), "eps_sources": dict(sorted(eps_s.items())),
         "eps_first_excluded": {},
         "revenue_usd_b": dict(sorted(revs.items())), "revenue_sources": dict(sorted(rsrc.items())),
         "diluted_shares_m": dict(sorted(shs.items())), "shares_sources": dict(sorted(rsrc.items())),
         "shares_note": prev["shares_note"],
         "normalization": normalization,
         "pe_window_start": f"{keep[0]}-01-01",
         "prev_fy_op_margin": mg(oi[0], trev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income {m(oi[0])} / total operating revenue ${trev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], trev[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes "
                               f"{m(pti[0])} / revenue ${trev[0]:,.0f}M"),
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax {m(tax[0])} / pre-tax income {m(pti[0])}",
         "prev_fy_sales_growth": round((trev[0] / trev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(consolidated: SCE's utility investment above all)"),
         "cash_return_text": f"dividends paid ${-divp[0]:,.0f}M in {fy}, no repurchase program (the statement of cash flows)",
         "groups": groups,
         "groups_basis": f"FY{fy % 100:02d} operating revenue, SCE and the rest (the selected financial data)",
         "margin_signal_name": "EPS growth (core)" if fy < 2019 else "EPS growth (GAAP basic)",
         "kind": "DURABLE",
         "kind_text": "An electric utility holding company",
         "why": why,
         "theme_quotes": tq,
         "key_tail": prev["key_tail"],
         "rows": [rrev, rcont, rsh, rsrev, roi, rtrev, rpti, rtax, rocf, rcapex, rdivp, rq4, rqd]}
    if fy >= 2019:
        v["one_off_test"] = (f"FY{fy}: the Q4 release's non-core items {m(ONEOFF[fy]['non_core_m'])} after tax, less the recurring Wildfire "
                             f"Insurance Fund amortization {m(ONEOFF[fy]['wif_amortization_m'])}, leave {m(ONEOFF[fy]['one_offs_m'])} of "
                             f"listed one-offs against {m(ONEOFF[fy]['net_income_m'])} of net income attributable to common "
                             "shareholders: under it, so the year is kept at GAAP (the AAPL FY2002 test, all lines summed)")
        v["rows"].append(ONEOFF[fy]["row"])
    V.append(v)
    prev = v
    if fy >= 2018:
        Q4DIV = globals().setdefault("Q4DIV", {})
        Q4DIV[fy] = (qd[q4i], rqd, sid)
assert V[-1]["eps_normalized"] == {"2011": 3.31, "2012": 3.92, "2013": 3.8, "2014": 4.59, "2015": 4.1, "2016": 3.97, "2017": 4.5,
                                   "2018": 4.15, "2019": 3.78, "2020": 1.98}, V[-1]["eps_normalized"]

# ── EPS guides: the core ranges (the history's measure) to the Q2 2019 release; from the Q3 2019 release no range gives a field (the
# core range removes the recurring amortization, and the basic range 'only incorporates non-core items' recorded to date, so it omits
# the rest of the year's amortization: the SPGI and SYK eps_guide_amort reading) ──
EG, DG, GW = [], [], []


def guide(fy, sid, doc, rng, q_, gaap=None, gq=None, no_field=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": q_}
    if no_field:
        g["no_field"] = no_field
    EG.append(g)
    if gaap:
        DG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gaap, "quote": gq,
                   "basis_note": ("GAAP basic EPS, with the non-core items recorded to date only" if SOURCES[sid]["published"] >= GAAP_FROM
                                  else "GAAP basic EPS, with the non-core items")})


def tvals(line):
    return [float(x) for x in re.findall(r"\$?\s?(\d+\.\d\d)", line)]


def trng(p, label, start=0):
    """A guidance table row's ranges: every dollar figure in it, in order (asserted 2 to 6; the latest range is the last two, or
    the last three when the latest column has a midpoint)."""
    ls = lines(p)
    for k in range(start, len(ls)):
        if re.match(label, ls[k].strip(ZW + " |")):
            xs = tvals(ls[k])
            assert len(xs) in (2, 3, 4, 5, 6), (os.path.basename(p), ls[k])
            CHECK.setdefault(p, []).append(ls[k])
            return xs, ls[k]
    raise AssertionError((os.path.basename(p), label))


def gtab(p, start_pat=r"Earnings Guidance$"):
    t = [i for i, x in enumerate(lines(p)) if re.search(start_pat, x.strip(ZW + " |"))][-1]
    c, rc = trng(p, r"EIX Core EPS", t)
    b, rb = trng(p, r"EIX Basic EPS", t)
    return c, rc, b, rb


lohi = lambda xs: [xs[-3], xs[-1]] if len(xs) in (3, 6) else [xs[-2], xs[-1]]   # 2, 4, 5: the latest column is low and high
Q = lambda sid, s: quote(RP[sid], s)
NF = ("from the Q3 2019 release Edison International's core EPS range excludes the amortization of SCE's Wildfire Insurance Fund "
      "contributions, which recurs, and its basic EPS range includes non-core items recorded to date only, so it omits the rest of the "
      "year's amortization: neither is a GAAP EPS guide, so no field (the last full year's EPS stands, the SPGI and SYK reading)")
# FY2018: no guide in numbers (words: the company waited for SCE's 2018 General Rate Case decision, which came in May 2019), so FY17's
# core EPS stands for FY2018E (the rollover rule; the FY2009, FY2012 and FY2015 reading); the Q3 2018 release says nothing of 2018 guidance
W18 = ("Edison International will provide 2018 earnings guidance after a final decision has been issued by the CPUC on the Southern "
       "California Edison 2018 GRC.")
for sid in ("EI69", "EI71", "EI72"):
    GW.append({"fy": 2018, "published": SOURCES[sid]["published"], "source": sid, "quote": Q(sid, W18)})
assert "guidance" not in " ".join(l for l in lines(RP["EI73"]) if "2018 earnings" in l.lower()), "the Q3 2018 release's 2018 guidance words"
W19 = ("Edison International will provide 2019 earnings guidance after a final decision has been issued by the CPUC on the Southern "
       "California Edison 2018 GRC.")
for sid in ("EI74", "EI76"):
    GW.append({"fy": 2019, "published": SOURCES[sid]["published"], "source": sid, "quote": Q(sid, W19)})
# FY2019: the 8-K of 2019-05-28 (the GRC decision) gives the first range, core $4.72-4.92, basic $4.57-4.77; the Q2 2019 release lowers
# it to $4.61-4.81 (basic $4.46-4.66); the Q3 2019 release's $4.70-4.90 (basic $4.41-4.61) is the first after the basis change
GP = path("0000827052-19-000117", "EX-99.1__*.rows.txt")
_seg = re.search(r"Basic EPS1 \$4\.57 \$4\.67 \$4\.77 .{0,160}?Core EPS1 \$4\.72 \$4\.82 \$4\.92", joined(GP))
assert _seg, "the 2019-05-28 guidance table"
_g = quote(GP, _seg.group(0))
quote(path("0000827052-19-000117", "8-K__*.rows.txt"), "Edison International announced earnings per share guidance for 2019.")
guide(2019, G19, "8-K of 2019-05-28", [4.72, 4.92], _g, [4.57, 4.77], _g)
c, rc, b, rb = gtab(RP["EI78"])
assert lohi(c) == [4.61, 4.81] and lohi(b) == [4.46, 4.66], (c, b)
guide(2019, "EI78", "Q2 2019 release", lohi(c), Q("EI78", "The company lowered its earnings guidance for 2019 as summarized in the "
      "following chart due to the increased financing needs at both Edison International and SCE related to the initial contribution to "
      "the wildfire insurance fund."), lohi(b), rb)
c, rc, b, rb = gtab(RP["EI79"])
assert lohi(c) == [4.70, 4.90] and lohi(b) == [4.41, 4.61], (c, b)
guide(2019, "EI79", "Q3 2019 release", lohi(c), rc, lohi(b), rb, no_field=NF)
# FY2020: the Q4 2019 release's basic and core $4.32-4.62, the Q1 2020 basic $4.19-4.49 (core $4.32-4.62), the Q2 2020 $4.37-4.62
# (basic $4.09-4.34), reaffirmed by the 8-K of 2020-09-23 (as of 2020-09-22), the Q3 2020 $4.47-4.62 (basic $1.73-1.88): no field
c, rc, b, rb = gtab(RP["EI81"], r"Earnings Guidance$")
assert lohi(c) == [4.32, 4.62] and lohi(b) == [4.32, 4.62], (c, b)
guide(2020, "EI81", "Q4 2019 release", lohi(c), Q("EI81", "The company announced basic and core earnings guidance of $4.32 to $4.62 per "
      "share for 2020."), lohi(b), rb, no_field=NF)
for sid, wc, wb in (("EI83", [4.32, 4.62], [4.19, 4.49]), ("EI84", [4.37, 4.62], [4.09, 4.34])):
    c, rc, b, rb = gtab(RP[sid])
    assert lohi(c) == wc and lohi(b) == wb, (sid, c, b)
    guide(2020, sid, f"{dict((s, q) for s, _, q, *_ in REL)[sid]} release", wc, rc, wb, rb, no_field=NF)
GP20 = path("0000827052-20-000124", "EX-99.1__*.rows.txt")
_q20 = quote(GP20, "Additionally, Edison International reaffirms its previously provided 2020 earnings guidance range of $4.37 to $4.62 "
             "per share.")
c, rc, b, rb = gtab(GP20, r"Earnings Guidance\s*as of Sept\. 22, 2020$")
assert lohi(c) == [4.37, 4.62] and lohi(b) == [4.09, 4.34], (c, b)
guide(2020, G20, "8-K of 2020-09-23", [4.37, 4.62], _q20, [4.09, 4.34], rb, no_field=NF)
c, rc, b, rb = gtab(RP["EI86"])
assert lohi(c) == [4.47, 4.62] and lohi(b) == [1.73, 1.88], (c, b)
guide(2020, "EI86", "Q3 2020 release", [4.47, 4.62], Q("EI86", "The company raised the low end of its earnings guidance range for 2020 as "
      "summarized in the following chart."), [1.73, 1.88], rb, no_field=NF)
# FY2021: words until track 1 of SCE's 2021 GRC was decided; the 8-K of 2021-09-16 gives core $4.42-4.62 (basic $4.21-4.41), the Q3 2021
# release narrows it to $4.42-4.52 (basic $1.62-1.72): no field
for sid, q_ in (("EI87", "Edison International will provide 2021 earnings guidance after a final decision has been adopted by the CPUC on "
                 "the Southern California Edison 2021 GRC, consistent with the company's prior practice."),
                ("EI89", "Edison International will provide 2021 earnings guidance after a final decision has been adopted by the CPUC on "
                 "the Southern California Edison 2021 GRC, consistent with the company's prior practice."),
                ("EI90", "Edison International will provide 2021 earnings guidance after a final decision has been adopted by the CPUC on "
                 "track 1 of the Southern California Edison 2021 GRC, consistent with the company's prior practice.")):
    GW.append({"fy": 2021, "published": SOURCES[sid]["published"], "source": sid, "quote": Q(sid, q_)})
GP21 = path("0001558370-21-012568", "EX-99.1__*.rows.txt")
_s21 = re.search(r"Low High Basic EIX EPS2 \$4\.21 \$4\.41 Total Non-Core Items2 \(0\.21\) ?\(0\.21\) Core EIX EPS \$4\.42 \$4\.62", joined(GP21))
assert _s21, "the 2021-09-16 guidance table"
_q21 = quote(GP21, _s21.group(0))
quote(GP21, "Basic EIX EPS guidance only incorporates non-core items to June 30, 2021")
quote(path("0001558370-21-012568", "8-K__*.rows.txt"), "Edison International announced earnings per share guidance for 2021.")
guide(2021, G21, "8-K of 2021-09-16", [4.42, 4.62], _q21, [4.21, 4.41], _q21, no_field=NF)
c, rc, b, rb = gtab(RP["EI92"], r"2021 Earnings Guidance$")
assert lohi(c) == [4.42, 4.52] and lohi(b) == [1.62, 1.72], (c, b)
guide(2021, "EI92", "Q3 2021 release", [4.42, 4.52], Q("EI92", "The company narrowed its earnings guidance range for 2021 as summarized in "
      "the following chart."), [1.62, 1.72], rb, no_field=NF)
quote(RP["EI92"], "Basic EIX EPS guidance only incorporates non-core items")

# ── dividends: each print's 'Dividends declared per common share' for the quarter where its statement has the row (to Q3 2018); from
# the Q4 2018 release no statement carries it, so each Q4 rate comes from the 10-K's quarterly data, public the same afternoon (the
# Q4 2013 reading), and the Q1-Q3 prints add no dividend fact (each 10-K's quarterly data shows the rate unchanged within the year) ──
DV = []
for p in PR:
    if p["raw"]["dividend_q"] is not None:
        DV.append({"published": p["published"], "quarterly": p["raw"]["dividend_q"], "source": p["source"],
                   "note": (f"${p['raw']['dividend_q']:g} a quarter, ${p['raw']['dividend_q'] * 4:.4g} a year: the {p['quarter']} release's "
                            "'Dividends declared per common share' for the quarter")})
    elif p["q"] == 4:
        d_, r_, ks = Q4DIV[p["fy"]]
        assert SOURCES[ks]["published"] == p["published"]
        DV.append({"published": p["published"], "quarterly": d_, "source": ks,
                   "note": (f"${d_:g} a quarter, ${d_ * 4:.4g} a year: the FY{p['fy']} 10-K's quarterly data ('Dividends declared per "
                            "share', fourth quarter); the release's statements carry no dividend row")})
assert [d["quarterly"] for d in DV] == [0.605, 0.605, 0.605, 0.605, 0.6125, 0.6375, 0.6625], [d["quarterly"] for d in DV]
for sid, s_ in (("EI74", "Today, the Board of Directors of Edison International declared a quarterly common stock dividend of $0.6125 per share"),
                ("EI81", "$0.6375 per share, payable on April 20, 2020"),
                ("EI87", "Today, the Board of Directors of Edison International declared a quarterly common stock dividend of $0.6625 per share")):
    Q(sid, s_)

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "eps_guides", "display_guides", "dividends", "guide_words", "notes"):
    assert all(x["published"] <= "2017-12-31" for x in old[k]), k
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["display_guides"] = old["display_guides"] + DG
f["dividends"] = old["dividends"] + DV
f["guide_words"] = old["guide_words"] + GW
f["basis_change"] = {"published": GAAP_FROM, "source": "EI79", "sources": ["EI79", "EI78"], "text": BASIS_NOTE,
                     "quotes": [WIF_Q, WIF_LIFE, WIF_NONCORE, WIF_ANNUAL]}
f["_doc"] = old["_doc"].replace(", gen_eix_1013.py (2010-2013) and gen_eix_1417.py (2014-2017) from",
                                ", gen_eix_1013.py (2010-2013), gen_eix_1417.py (2014-2017) and gen_eix_1821.py (2018-2021) from")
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
ck = A.checklist or os.path.join(SP, "checklist_eix_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DG)} new display guides, {len(DV)} dividends, "
      f"{len(GW)} guide words, {len(SOURCES)} new sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p.get("basis", "core"), p["sales_pct"], p["sce_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"],
          p["eps_q_prior"], p["eps_pct"], p["raw"]["dividend_q"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["eps_gaap"], v["diluted_shares_m"], v["groups"], v["tax_rate"],
          v["pe_window_start"])
for g in EG:
    print("EG", g["fy"], g["published"], g["eps_guide"], g["doc"], "no field" if g.get("no_field") else "")
for g in DG:
    print("DG", g["fy"], g["published"], g["eps_guide"], g["doc"])
for d in DV:
    print("DV", d["published"], d["quarterly"], d["source"])
