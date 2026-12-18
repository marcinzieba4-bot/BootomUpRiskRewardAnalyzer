#!/usr/bin/env python3
"""Extend retro/facts/EIX.json with 2022-2026 (filings accepted 2022-01-01 to 2026-11-27), asserting that every earlier fact is
unchanged. Same discipline as gen_eix.py, gen_eix_1013.py, gen_eix_1417.py and gen_eix_1821.py: each raw figure is read from its own
labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist), every rate, margin and change is
computed, and every quote is asserted present in its own filing word for word. Only filings accepted on or before 2026-11-27 are read.
The downloads (keep them outside the repo, e.g. the session scratchpad), beside the ones the earlier generators list:

    python3 retro/tools/edgar.py fetch 827052 <dir> --from 2022-01-01 --to 2026-11-30 --forms 8-K 8-K/A 10-K 10-K/A

    python3 -I retro/generators/eix/gen_eix_2226.py --filings <dir> [--facts-in <2008-2021 sheet>] [--out retro/facts/EIX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_eix_2226.json

--facts-in is the 2008-2021 sheet gen_eix_1821.py writes (default: retro/facts/EIX.json, which must then hold 2008-2021 only). What the
batch reads and decides is in retro/README.md, "EIX 2022-2026". This is EIX's last range.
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
CIK = 827052
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("EIX")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
old = json.load(open(A.facts_in or os.path.join(REPO, "retro", "facts", "EIX.json"), encoding="utf-8"))
assert all(s["published"] <= "2021-12-31" for s in old["sources"].values()), "--facts-in must be the 2008-2021 sheet"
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


NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]{1,2}$|^�$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    return [c.strip().strip(ZW).strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0, stop=None):
    """The first row of a converted filing whose label matches `label` (a regex on the first cell), at or after the first line matching
    `anchor` (and then `after`), and before the first line matching `stop` after it, whose other cells are numbers (blank spacer cells
    skipped); returns (numbers, the row's text, its line index). The row goes to the checklist."""
    ls = lines(p)
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next((k for k in range(i, len(ls)) if re.search(a, ls[k])), None)
        if i is None:
            raise AssertionError((os.path.basename(p), "no line", a))
    end = len(ls)
    if stop:
        end = next((k for k in range(i + 1, len(ls)) if re.search(stop, ls[k])), len(ls))
    for k in range(i, end):
        cells = cells_of(ls[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and any(cells[1:]) and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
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
    return day, when, t


SOURCES = {}


def src(sid, acc, title, supports):
    day, when, _ = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources (EI93 on; EI1-EI92 are the earlier generators') ─────────────────────────────────────────────────────────────────────────
NXT = {1: "Q2 print (late July or early August)", 2: "Q3 print (late October or early November)", 3: "Q4 print (late February)",
       4: "Q1 print (late April or early May)"}
REL = [  # sid, accession, quarter, fy, q
    ("EI93", "0001558370-22-001929", "Q4 2021", 2021, 4),
    ("EI95", "0000827052-22-000030", "Q1 2022", 2022, 1),
    ("EI96", "0000827052-22-000052", "Q2 2022", 2022, 2),
    ("EI97", "0000827052-22-000075", "Q3 2022", 2022, 3),
    ("EI98", "0000827052-23-000009", "Q4 2022", 2022, 4),
    ("EI100", "0000827052-23-000036", "Q1 2023", 2023, 1),
    ("EI101", "0000827052-23-000064", "Q2 2023", 2023, 2),
    ("EI102", "0000827052-23-000083", "Q3 2023", 2023, 3),
    ("EI103", "0000827052-24-000012", "Q4 2023", 2023, 4),
    ("EI105", "0000827052-24-000034", "Q1 2024", 2024, 1),
    ("EI106", "0000827052-24-000054", "Q2 2024", 2024, 2),
    ("EI107", "0000827052-24-000074", "Q3 2024", 2024, 3),
    ("EI108", "0000827052-25-000021", "Q4 2024", 2024, 4),
    ("EI110", "0000827052-25-000042", "Q1 2025", 2025, 1),
    ("EI111", "0000827052-25-000073", "Q2 2025", 2025, 2),
    ("EI112", "0000827052-25-000099", "Q3 2025", 2025, 3),
    ("EI114", "0000827052-26-000010", "Q4 2025", 2025, 4),
    ("EI116", "0000827052-26-000041", "Q1 2026", 2026, 1),
    ("EI117", "0000827052-26-000058", "Q2 2026", 2026, 2),
    ("EI118", "0000827052-26-000072", "Q3 2026", 2026, 3)]
TENK = [  # sid, accession, fiscal year
    ("EI94", "0000827052-22-000006", 2021),
    ("EI99", "0000827052-23-000010", 2022),
    ("EI104", "0000827052-24-000013", 2023),
    ("EI109", "0000827052-25-000022", 2024),
    ("EI115", "0000827052-26-000012", 2025)]
REL_LABEL = {}
for sid, acc, qtr, fy, qn in REL:
    src(sid, acc, f"Edison International {qtr} results (8-K exhibit 99.1)", f"the {qtr} print and its EPS outlook")
    t = pub(acc)[2]
    REL_LABEL[sid] = f"{t:%b} {t.day}"
for sid, acc, fy in TENK:
    src(sid, acc, f"Edison International FY{fy} 10-K", f"history vintage FY{fy}; the 'why'")
G25 = src("EI113", "0000827052-25-000112", "Edison International 8-K: the CPUC's cost of capital decision and the reaffirmed 2025 earnings "
          "guidance (Item 8.01)", "the FY2025 core and basic EPS guidance as of 2025-12-18")
RP = {sid: path(acc, "EX-99.1__*.rows.txt") for sid, acc, *_ in REL}
KP = {sid: path(acc, "10-K__*.rows.txt") for sid, acc, fy in TENK}
for sid, acc, *_ in REL:
    assert "after the close" in SOURCES[sid]["filed"], (sid, SOURCES[sid]["filed"])      # every release of the range after the close
# each Q4 release and its 10-K count from the same day, so still no Q4 print extends a vintage (the 2008-2009 reading)
for q4, k in (("EI93", "EI94"), ("EI98", "EI99"), ("EI103", "EI104"), ("EI108", "EI109"), ("EI114", "EI115")):
    assert SOURCES[q4]["published"] == SOURCES[k]["published"], (q4, k)
BASIS_NOTE = old["basis_change"]["text"]
# the Wildfire Insurance Fund amortization stays a non-core item in every release of the range (each release's footnote), so the basis
# decided in 2019 holds: GAAP basic EPS
WIF_FOOT = (r"Includes amortization of SCE.s (Wildfire (Insurance )?Fund expenses|contribution to the Wildfire Insurance Fund) of \$\d+ million"
            r"|Includes charges of \$\d+ million \(\$\d+ million after-tax\) and \$\d+ million \(\$\d+ million after-tax\) from the "
            r"amortization of SCE.s contribution to the Wildfire Insurance Fund")
for sid, *_ in REL:
    assert re.search(WIF_FOOT, joined(RP[sid])), (sid, "the Wildfire Insurance Fund amortization footnote")

# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
STMT = r"^(Condensed )?Consolidated Statements of Income"
STOP = r"^(Condensed )?Consolidated Balance Sheets"
REVL = r"(Total operating revenue|Operating revenue)"
OIL = r"Operating income( \(loss\))?|Operating \(loss\) income"
PTIL = r"(Income|\(Loss\) income|Income \(loss\))( from continuing operations)? before (income )?taxes"
SHL = r"Weighted[- ]average shares of common stock outstanding, including effect of dilutive securities"
EPSL = (r"Basic (\((loss|losses)\) )?earnings( \(loss\))? per common share (attributable|available) to Edison International common "
        r"shareholders:?")
CORE_H = r"^Core earnings( \((losses|loss)\))?( per share)?( \|.*)?$"
PR = []


def stmt_rows(p):
    rev, rrev, _ = row(p, REVL, anchor=STMT, stop=STOP)
    oi, roi, _ = row(p, OIL, anchor=STMT, stop=STOP)
    pti, rpti, _ = row(p, PTIL, anchor=STMT, stop=STOP)
    sh, rsh, _ = row(p, SHL, anchor=STMT, stop=STOP)
    eg, reg, _ = row(p, EPSL, anchor=STMT, stop=STOP)
    return (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (eg, reg)


def recon(p, per_share):
    """The release's reconciliation of basic to core earnings, per share or in millions: the basic (GAAP) SCE and Edison International
    rows, then the core rows under the core heading. Returns {key: (numbers, row text)}."""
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


NINE = {}      # the Q3 releases' nine months (the Q4 releases from 2022 print years only)
for sid, acc, qtr, fy, qn in REL:
    p = RP[sid]
    fsrc = None
    (rev, rrev), (oi, roi), (pti, rpti), (sh, rsh), (eg, reg) = stmt_rows(p)
    ps, mm = recon(p, True), recon(p, False)
    if qn == 3:
        assert len(rev) == len(oi) == len(pti) == 4, (qtr, "three and nine months")
        NINE[fy] = {"rev": rev[2:], "oi": oi[2:], "pti": pti[2:], "sid": sid}
    if qn == 4 and len(rev) != 4:
        # the statement of income gives years only: the quarter is the year less the Q3 release's nine months, the quarter's basic EPS
        # the reconciliation's three months, the shares the year's (display)
        quote(p, "Year ended")
        nm = NINE[fy]
        yr = lambda xs, k: [xs[0] - nm[k][0], xs[1] - nm[k][1]]
        rev, oi, pti = yr(rev, "rev"), yr(oi, "oi"), yr(pti, "pti")
        eg = ps["eix_g"][0][:2]
        reg = ps["eix_g"][1]
        fsrc = (f"the release's statement of income gives years only, so revenue, operating and pre-tax income are the year less the "
                f"Q3 {fy} release's nine months, basic EPS the reconciliation's three months and the shares the year's weighted average")
        fsrcs = [nm["sid"]]
    else:
        assert len(rev) in (2, 4), (qtr, rev)
    cash, rcash, _ = row(p, r"Cash and (cash )?equivalents", anchor=STOP)
    ce, rce = ps["eix"]
    sce, rsce = mm["sce"]
    sce_g, rsce_g = mm["sce_g"]
    gm, rgm = mm["eix_g"]
    cm, rcm = mm["eix"]
    assert abs(ps["eix_g"][0][0] - eg[0]) < 0.005 and abs(ps["eix_g"][0][1] - eg[1]) < 0.005, (qtr, "basic EPS", ps["eix_g"][0], eg)
    s_now, s_prior, e_now, e_prior = sce_g[0], sce_g[1], eg[0], eg[1]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1],
           "sce_m": s_now, "sce_prior_m": s_prior, "emg_m": None, "emg_prior_m": None,
           "eps_q": e_now, "eps_q_prior": e_prior, "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0],
           "dividend_q": None, "core_sce_m": sce[0], "core_sce_prior_m": sce[1], "core_eps_q": ce[0], "core_eps_q_prior": ce[1]}
    opm, opm0 = mg(oi[0], rev[0]), mg(oi[1], rev[1])
    ptm, ptm0 = mg(pti[0], rev[0]), mg(pti[1], rev[1])
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": REL_LABEL[sid],
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenues": rrev, "operating_income": roi, "pretax": rpti, "shares": rsh, "dividend": None, "eps_gaap": reg,
                 "eps_core": rce, "core_total": rcm, "sce": rsce, "emg": None, "cash": rcash, "gaap_total": rgm, "sce_gaap": rsce_g,
                 "emg_gaap": None},
        "sales_b": round(rev[0] / 1000, 3), "sales_pct": g1(rev[1], rev[0]),
        "sce_pct": g1(s_prior, s_now), "emg_pct": None,
        "opm": opm, "opm_bp": round((opm - opm0) * 100, 1), "ptm": ptm, "ptm_bp": round((ptm - ptm0) * 100, 1),
        "eps_q": e_now, "eps_q_prior": e_prior, "eps_pct": g1(e_prior, e_now), "diluted_shares_m": sh[0],
        "sales_note": f"total operating revenue {m(rev[0])} vs {m(rev[1])} a year earlier",
        "sce_note": (f"SCE earnings (GAAP, net income available for common stock) {m(sce_g[0])} vs {m(sce_g[1])} (core {m(sce[0])} vs "
                     f"{m(sce[1])}: {BASIS_NOTE})"),
        "emg_note": ("EMG core earnings n/r: Edison Mission Energy is deconsolidated from 2012-12-17 (its Chapter 11 filing) and its "
                     "results are non-core discontinued operations, so the release reports SCE and EIX parent & other only"),
        "margin_note": f"operating income {m(oi[0])}, income before income taxes {m(pti[0])}",
        "eps_note": f"GAAP basic {usd(eg[0])} vs {usd(eg[1])} (core {usd(ce[0])} vs {usd(ce[1])})",
        "cash_note": f"cash and cash equivalents {m(cash[0])} at the quarter's end (consolidated)",
        "next_print": NXT[qn], "source_title": f"Edison International {qtr} results (8-K exhibit 99.1)",
        "basis": "GAAP", "basis_note": BASIS_NOTE}
    if fsrc:
        pr["figures_source"], pr["figures_sources"] = fsrc, fsrcs
    PR.append(pr)
assert [p["quarter"] for p in PR if p.get("figures_source")] == ["Q4 2022", "Q4 2023", "Q4 2024", "Q4 2025"], \
    [p["quarter"] for p in PR if p.get("figures_source")]

# ── the one-off tests (the AAPL FY2002 test and its mirror, all lines summed: the NEM and TMO reading, as for FY2019-FY2020): each Q4
# release's non-core items, less the recurring Wildfire Insurance Fund amortization, against the year's net income available to common ──
AMORT = {  # fy: (Q4 release, the footnote fragment that states the year's after-tax amortization, that amount)
    2021: ("EI93", "$215 million ($155 million after-tax) for the quarter and year-ended December 31, 2021, respectively", 155),
    2022: ("EI98", "$214 million ($154 million after-tax) and $215 million ($155 million after-tax) for the twelve months ended "
                   "December 31, 2022 and 2021, respectively", 154),
    2023: ("EI103", "$213 million ($153 million after-tax) and $214 million ($154 million after-tax) for the twelve months ended "
                    "December 31, 2023 and 2022, respectively", 153),
    2024: ("EI108", "$146 million ($105 million after-tax) and $213 million ($153 million after-tax) for the twelve months ended "
                    "December 31, 2024 and 2023, respectively", 105),
    2025: ("EI114", "$144 million ($104 million after-tax) and $146 million ($105 million after-tax) for the twelve months ended "
                    "December 31, 2025 and 2024, respectively", 104)}
ONEOFF = {}
for fy, (q4, frag, amort) in AMORT.items():
    p = RP[q4]
    quote(p, frag)
    mm = recon(p, False)
    tot, rtot, _ = row(p, "Total non-core items", anchor=r"Core Earnings \(in millions\)$")
    ni = mm["eix_g"][0][3]
    one = tot[3] + amort                          # the listed one-offs net of tax (negative: charges)
    if -one > ni:
        verdict = "distorted"                    # the AAPL FY2002 test: the listed charges exceed the year's income
    elif one > 0 and one > ni - one:
        verdict = "distorted (mirror)"           # the mirror: the listed benefits exceed the year's income without them
    else:
        verdict = "kept"
    ONEOFF[fy] = {"net_income_m": ni, "non_core_m": tot[3], "wif_amortization_m": -amort, "one_offs_m": one, "row": rtot,
                  "verdict": verdict, "source": q4}
assert {y: (o["one_offs_m"], o["net_income_m"], o["verdict"]) for y, o in ONEOFF.items()} == {
    2021: (-827, 759, "distorted"), 2022: (-999, 612, "distorted"), 2023: (-475, 1197, "kept"), 2024: (-511, 1284, "kept"),
    2025: (2043, 4459, "kept")}, ONEOFF


def oneoff_text(fy):
    o = ONEOFF[fy]
    head = (f"FY{fy}: the Q4 release's non-core items {m(o['non_core_m'])} after tax, less the recurring Wildfire Insurance Fund "
            f"amortization {m(o['wif_amortization_m'])}, leave {m(o['one_offs_m'])} of listed one-offs against "
            f"{m(o['net_income_m'])} of net income available to common shareholders")
    if o["verdict"] == "distorted":
        return head + (": the listed charges exceed the year's income, so the year is distorted by the AAPL FY2002 test (all lines "
                       "summed) and excluded, its own days out of the P/E window (no filing prints the year's EPS excluding only them)")
    if o["one_offs_m"] > 0:
        return head + (f": benefits, under the {m(o['net_income_m'] - o['one_offs_m'])} without them, so the mirror of the AAPL FY2002 "
                       "test is not met and the year is kept at GAAP")
    return head + ": under it, so the year is kept at GAAP (the AAPL FY2002 test, all lines summed)"


# ── the history vintages: the FY2021-FY2025 10-Ks (Item 6 reserved: three years from each statement of income, the rest carried) ────
HOLD = "Edison International is a holding company and, as such, it has no material operations of its own."
SCE14 = ("SCE's financial results depend upon its ability to recover its costs and to earn a reasonable rate of return on capital "
         "investments in a timely manner from its customers through regulated rates.")
TECH = {2021: ("The electric power industry is undergoing transformative change driven by technological advances, such as customer-owned "
               "generation, electric vehicles and energy storage, which are altering the nature of energy generation and delivery."),
        2022: ("The electric power industry is undergoing transformative change driven by federal and state government actions to reduce "
               "GHG emissions, as well as technological advances, such as customer-owned generation, electric vehicles and energy storage."),
        2023: ("The electric power industry is undergoing urgent and fundamental changes to how energy infrastructure is planned and built, "
               "driven by federal and state government actions to reduce GHG emissions, new sources of demand, such as electric vehicles "
               "and building electrification, and technological innovations that support clean energy adoption, such as customer-owned "
               "generation and energy storage."),
        2024: ("The electric power industry is undergoing urgent and fundamental changes to how energy infrastructure is planned and built, "
               "driven by: state government actions to reduce GHG emissions; new sources of demand, such as electric vehicles, data "
               "centers, and building electrification; and technological innovations that support clean energy adoption, such as "
               "distributed generation and energy storage."),
        2025: ("The electric power industry is undergoing urgent and fundamental changes in how energy infrastructure is planned and built, "
               "driven by new sources of demand, such as electric vehicles, data centers, and building electrification; technological "
               "innovations that support clean energy adoption, such as distributed generation and energy storage; and government "
               "actions to reduce GHG emissions.")}
WHY = {y: [HOLD, SCE14, TECH[y]] for y in TECH}
LISTING = 'Edison International Common Stock is traded on the New York Stock Exchange under the symbol "EIX."'
GHG = "California is committed to reducing its GHG emissions, improving local air quality and supporting continued economic growth."
AI_WORDS = ("SCE's current security controls and defenses may also not protect against insider threats, including deliberate and "
            "unintentional actions (e.g., human error) and other emerging cybersecurity risks created by artificial intelligence, quantum "
            "computing, cyber skills shortages, and regulatory constraints.")
STATEMENT_NOTE = ("from the FY2021 10-K (Item 6 reserved) each vintage takes three years from its statement of income (operating revenue, "
                  "basic EPS, the basic weighted-average shares), the earlier years carried from the latest earlier vintage (no year "
                  "restated); each year from FY2021 faces the AAPL FY2002 test and its mirror on its Q4 release's non-core items less the "
                  "recurring Wildfire Insurance Fund amortization, all lines summed (FY2021 and FY2022 excluded, their days out of the P/E "
                  "window)")

V = []
prev = old["history_vintages"][-1]
for sid, acc, fy in TENK:
    k = KP[sid]
    stmt = r"^Consolidated Statements of Income \| Edison International"
    yrs = [fy, fy - 1, fy - 2]
    hdr_line = next(x for x in lines(k)[next(i for i, x in enumerate(lines(k)) if re.search(stmt, x)):] if "(in millions" in x)
    hdr = cells_of(hdr_line)
    assert [c for c in hdr[1:] if c] == [str(y) for y in yrs], (fy, hdr)
    CHECK.setdefault(k, []).append(hdr_line)
    rev, rrev, _ = row(k, REVL, anchor=stmt, n=3)
    oi, roi, _ = row(k, OIL, anchor=stmt, n=3)
    pti, rpti, _ = row(k, PTIL, anchor=stmt, n=3)
    tax, rtax, _ = row(k, r"Income tax (expense \(benefit\)|\(benefit\) expense|expense|benefit)", anchor=stmt, n=3)
    sh, rsh, _ = row(k, r"Weighted[- ]average shares of common stock outstanding", anchor=stmt, n=3)
    eb, reb, _ = row(k, EPSL, anchor=stmt, n=3)
    ni, rni, _ = row(k, r"Net income (attributable|available) to Edison International common shareholders", anchor=stmt, n=3)
    sstmt = r"^Consolidated Statements of Income \| Southern California Edison Company"
    srev, rsrev, _ = row(k, REVL, anchor=sstmt, n=3)
    cf = r"^Consolidated Statements of Cash Flows \| (​ \| )?Edison International"
    ocf, rocf, _ = row(k, r"Net cash provided by( \(used in\))? operating activities", anchor=cf)
    capex, rcapex, _ = row(k, "Capital expenditures", anchor=cf)
    divp, rdivp, _ = row(k, r"(Common stock )?[Dd]ividends paid", anchor=cf)
    assert ni[0] == ONEOFF[fy]["net_income_m"], (fy, "the statement's net income equals the Q4 release's")
    for s_ in WHY[fy]:
        quote(k, s_)
    quote(k, LISTING)
    quote(k, GHG)
    if fy >= 2023:
        quote(k, AI_WORDS)
    jl = joined(k).lower()
    assert "cyclical" not in jl, (fy, "a 10-K that says cyclical")
    for w in ("e-commerce", "ecommerce", "streaming", "oil and gas", "coal reserves", "natural gas reserves", "refiner", "cloud",
              "crypto", "blockchain", "bitcoin", "four corners", "coal-fired", "generative", "glp-1", "obesity", "weight-loss",
              "weight loss"):
        assert w not in jl, (fy, w)
    assert ("artificial intelligence" in jl) == (fy >= 2023), (fy, "AI words")
    tq = {"ECOMMERCE_STREAMING_absent": f"no Edison International 10-K of FY2013-FY{fy} contains the words e-commerce or streaming",
          "CLOUD_absent": f"the FY{fy} 10-K does not contain the word cloud",
          "ENERGY_TRANSITION_ghg": GHG,
          "ENERGY_TRANSITION_text": ("no Edison International 10-K names oil, gas or coal reserves of its own or a refinery (SCE sold its "
                                     "Four Corners coal plant interest in December 2013)"),
          "EV_words": TECH[fy],
          "CRYPTO_absent": f"the FY{fy} 10-K contains none of the words crypto, cryptocurrency, blockchain or bitcoin",
          "GENAI_text": (f"the FY{fy} 10-K names artificial intelligence only among emerging cybersecurity risks ('{AI_WORDS}') and never "
                         "generative AI" if fy >= 2023 else
                         f"the FY{fy} 10-K contains none of the words artificial intelligence or generative"),
          "GLP1_absent": f"the FY{fy} 10-K contains none of the words GLP-1, obesity or weight-loss"}
    keep = [str(y) for y in range(fy - 9, fy + 1)]          # the ten fiscal years to the latest one
    gaap = {y: prev["eps_gaap"][y] for y in keep if y in prev["eps_gaap"]}
    revs = {y: prev["revenue_usd_b"][y] for y in keep if y in prev["revenue_usd_b"]}
    shs = {y: prev["diluted_shares_m"][y] for y in keep if y in prev["diluted_shares_m"]}
    rsrc = {y: prev["revenue_sources"][y] for y in keep if y in prev["revenue_sources"]}
    eps_n = {y: prev["eps_normalized"][y] for y in keep if y in prev["eps_normalized"]}
    eps_s = {y: prev["eps_sources"][y] for y in keep if y in prev["eps_sources"]}
    excl = {y: t for y, t in prev.get("eps_excluded", {}).items() if y in keep}
    for i, y in enumerate(yrs):
        y_ = str(y)
        if y_ in gaap:      # no year restated: the later statement equals the earlier filing's figure
            assert (gaap[y_], round(revs[y_], 3), shs[y_]) == (eb[i], round(rev[i] / 1000, 3), sh[i]), (fy, y, gaap[y_], eb[i])
        gaap[y_] = eb[i]
        revs[y_] = round(rev[i] / 1000, 4)
        shs[y_] = sh[i]
        rsrc[y_] = sid
    if ONEOFF[fy]["verdict"] == "kept":
        eps_n[str(fy)], eps_s[str(fy)] = gaap[str(fy)], sid
    else:
        excl[str(fy)] = oneoff_text(fy)
    assert sorted(set(eps_n) | set(excl)) == sorted(gaap) == sorted(revs) == sorted(shs) == keep, (fy, sorted(eps_n), keep)
    assert not set(eps_n) & set(excl)
    srcs = sorted({sid} | set(eps_s.values()) | set(rsrc.values()), key=lambda x: int(x[2:]))
    oth, oth0 = rev[0] - srev[0], rev[1] - srev[1]
    groups = [["Electric utility (SCE)", round(srev[0] / 1000, 3), round((srev[0] / srev[1] - 1) * 100, 1)],
              ["Other (Edison International less SCE)", round(oth / 1000, 3), round((oth / oth0 - 1) * 100, 1) if oth0 else None]]
    why = " ".join(f"'{s_}'" for s_ in WHY[fy]) + (
        f" (the FY{fy} 10-K's own words; no Edison International 10-K of FY2006-FY{fy} uses the word cyclical, so DURABLE, the MU rule; "
        "the technology sentence names no theme of the registry as a threat to the utility: text only)")
    normalization = prev["normalization"] if fy > 2021 else prev["normalization"] + "; " + STATEMENT_NOTE
    v = {"published": SOURCES[sid]["published"], "sources": srcs,
         "company": "Edison International", "exchange": "NYSE", "symbol": "EIX", "business_line": prev["business_line"],
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": dict(sorted(eps_n.items())), "eps_gaap": dict(sorted(gaap.items())), "eps_sources": dict(sorted(eps_s.items())),
         "eps_first_excluded": {}, "eps_excluded": dict(sorted(excl.items())),
         "revenue_usd_b": dict(sorted(revs.items())), "revenue_sources": dict(sorted(rsrc.items())),
         "diluted_shares_m": dict(sorted(shs.items())), "shares_sources": dict(sorted(rsrc.items())),
         "shares_note": ("weighted-average shares of common stock outstanding, millions (basic, the count under EIX's basic and core EPS; "
                         "the five-year selected data to FY2020, each 10-K's statement of income from FY2021)"),
         "normalization": normalization,
         "pe_window_start": f"{keep[0]}-01-01",
         "prev_fy_op_margin": mg(oi[0], rev[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income {m(oi[0])} / operating revenue ${rev[0]:,.0f}M (the statement of income)",
         "check_pretax_margin": mg(pti[0], rev[0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes {m(pti[0])} / revenue ${rev[0]:,.0f}M",
         "tax_rate": round(tax[0] / pti[0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax {m(tax[0])} / pre-tax income {m(pti[0])}",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"net cash provided by operating activities ${ocf[0]:,.0f}M less capital expenditures ${-capex[0]:,.0f}M "
                      "(consolidated: SCE's utility investment above all)"),
         "cash_return_text": (f"common dividends paid ${-divp[0]:,.0f}M in {fy}" + (
             ", a $200 million common stock repurchase program authorized 2024-06-26, effective 2024-07-29, to offset dilution from compensation plans"
             if fy in (2024, 2025) else ", no repurchase program") + " (the statement of cash flows)"),
         "groups": groups,
         "groups_basis": f"FY{fy % 100:02d} operating revenue, SCE and the rest (the statements of income)",
         "margin_signal_name": "EPS growth (GAAP basic)",
         "kind": "DURABLE",
         "kind_text": "An electric utility holding company",
         "why": why,
         "theme_quotes": tq,
         "key_tail": prev["key_tail"],
         "rows": [hdr_line, rrev, reb, rsh, rni, rsrev, roi, rpti, rtax, rocf, rcapex, rdivp, ONEOFF[fy]["row"]],
         "one_off_test": oneoff_text(fy)}
    V.append(v)
    prev = v
assert V[-1]["eps_normalized"] == {"2016": 3.97, "2017": 4.5, "2018": 4.15, "2019": 3.78, "2020": 1.98, "2023": 3.12, "2024": 3.33,
                                   "2025": 11.58}, V[-1]["eps_normalized"]
assert sorted(V[-1]["eps_excluded"]) == ["2021", "2022"]
_rp = quote(path("0000827052-24-000054", "8-K__*.rows.txt"), "On June 26, 2024, the Edison International Board of Directors authorized a stock repurchase program effective "
            "July 29, 2024 for repurchase of up to $200 million of its common stock until December 31, 2025 (")

# ── EPS guides: every range of the range gives no field (the Q3 2019 reading): the core range removes the recurring Wildfire Insurance
# Fund amortization, and the basic range includes the non-core items recorded to date only ──
EG, DG, GW = [], [], []
NF = old["eps_guides"][-1]["no_field"]


def guide(fy, sid, doc, rng, q_, gaap, gq):
    EG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": rng, "quote": q_, "no_field": NF})
    DG.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": gaap, "quote": gq,
               "basis_note": "GAAP basic EPS, with the non-core items recorded to date only"})


def tvals(line):
    return [float(x) for x in re.findall(r"\$?\s?(\d+\.\d\d)", line)]


def trow(p, label, start):
    ls = lines(p)
    for k in range(start, len(ls)):
        if re.match(label, ls[k].strip(ZW + " |")):
            xs = tvals(ls[k])
            assert len(xs) in (2, 4), (os.path.basename(p), ls[k])
            CHECK.setdefault(p, []).append(ls[k])
            return xs, ls[k]
    raise AssertionError((os.path.basename(p), label))


def gtab(p, year):
    ls = lines(p)
    t = next(i for i, x in enumerate(ls) if re.search(rf"{year} Earnings Guidance", x) and "following" not in x)
    c, rc = trow(p, r"EIX Core EPS", t)
    b, rb = trow(p, r"EIX Basic EPS", t)
    return c, rc, b, rb


GUIDES = [  # sid, the year, the latest core range, the latest basic range, which pair of a four-value row is the year's (the last, or
            # the first where the Q4 2025 release gives 2026 and 2027 side by side)
    ("EI93", 2022, [4.40, 4.70], [4.40, 4.70]), ("EI95", 2022, [4.40, 4.70], [3.55, 3.85]),
    ("EI96", 2022, [4.40, 4.70], [3.25, 3.55]), ("EI97", 2022, [4.48, 4.68], [1.51, 1.71]),
    ("EI98", 2023, [4.55, 4.85], [4.55, 4.85]), ("EI100", 2023, [4.55, 4.85], [4.27, 4.57]),
    ("EI101", 2023, [4.55, 4.85], [4.18, 4.48]), ("EI102", 2023, [4.55, 4.85], [3.21, 3.51]),
    ("EI103", 2024, [4.75, 5.05], [4.75, 5.05]), ("EI105", 2024, [4.75, 5.05], [3.59, 3.89]),
    ("EI106", 2024, [4.75, 5.05], [3.49, 3.79]), ("EI107", 2024, [4.80, 5.00], [3.37, 3.57]),
    ("EI108", 2025, [5.94, 6.34], [5.94, 6.34]), ("EI110", 2025, [5.94, 6.34], [8.30, 8.70]),
    ("EI111", 2025, [5.94, 6.34], [8.22, 8.62]), ("EI112", 2025, [5.95, 6.20], [8.05, 8.30]),
    ("EI113", 2025, [5.95, 6.20], [8.05, 8.30]),
    ("EI114", 2026, [5.90, 6.20], [5.90, 6.20]), ("EI116", 2026, [5.90, 6.20], [5.86, 6.16]),
    ("EI117", 2026, [5.90, 6.20], [5.70, 6.00]), ("EI118", 2026, [5.90, 6.20], [5.66, 5.96])]
for sid, year, wc, wb in GUIDES:
    p = path("0000827052-25-000112", "8-K__*.rows.txt") if sid == G25 else RP[sid]
    c, rc, b, rb = gtab(p, year)
    pick = (lambda xs: xs[:2]) if sid == "EI114" else (lambda xs: xs[-2:])
    assert pick(c) == wc and pick(b) == wb, (sid, c, b)
    doc = "8-K of 2025-12-18" if sid == G25 else f"{dict((s, q) for s, _, q, *_ in REL)[sid]} release"
    guide(year, sid, doc, wc, rc, wb, rb)
quote(RP["EI114"], "*Non-core items are presented as they are recorded.")
for sid, frag in (("EI95", "Basic EIX EPS guidance only incorporates non-core items t"), ("EI118", "Basic EPS guidance incorporates only "
                  "non-core items recorded through Sept. 30, 2026.")):
    quote(RP[sid], frag)
# the 2027 range of the Q4 2025 release, the FY2025 range of the 8-K of 2023-05-12 and the 2024 timing words of the 8-K of 2023-12-26
# concern a year after each date's current year: text only (retro/README.md, "EIX 2022-2026")
quote(path("0000827052-23-000043", "8-K__*.rows.txt"), "The starting point will be the midpoint of Edison International’s 2025 core EPS "
      "guidance of $5.50 to $5.90.")
quote(path("0000827052-23-000106", "8-K__*.rows.txt"), "Consistent with its past practice, Edison International will provide 2024 EPS "
      "guidance on its fourth quarter 2023 earnings call.")

# ── dividends: each Q4 release's declaration sentence (the statements carry no dividend row; no 10-K of the range has quarterly data) ──
DV = []
for sid, d_ in (("EI93", 0.70), ("EI98", 0.7375), ("EI103", 0.78), ("EI108", 0.8275), ("EI114", 0.8775)):
    s_ = re.search(r"[Dd]eclared a quarterly common stock dividend of \$(\d\.\d+) per share", joined(RP[sid]))
    assert s_ and float(s_.group(1)) == d_, (sid, s_)
    CHECK.setdefault(RP[sid], []).append(s_.group(0))
    DV.append({"published": SOURCES[sid]["published"], "quarterly": d_, "source": sid,
               "note": f"${d_:g} a quarter, ${d_ * 4:.4g} a year: the {dict((s, q) for s, _, q, *_ in REL)[sid]} release ('{s_.group(0)}')"})
for sid, *_ in REL:
    if sid not in {d["source"] for d in DV}:
        assert "declared a quarterly common stock dividend" not in joined(RP[sid]), (sid, "a dividend declaration outside a Q4 release")

# ── assemble: every earlier fact unchanged (asserted), the new ones appended ──
for k in ("history_vintages", "prints", "eps_guides", "display_guides", "dividends", "guide_words", "notes"):
    assert all(x["published"] <= "2021-12-31" for x in old[k]), k
f["sources"].update(SOURCES)
f["sources"] = dict(sorted(f["sources"].items(), key=lambda kv: int(kv[0][2:])))
f["history_vintages"] = old["history_vintages"] + V
f["prints"] = old["prints"] + PR
f["eps_guides"] = old["eps_guides"] + EG
f["display_guides"] = old["display_guides"] + DG
f["dividends"] = old["dividends"] + DV
f["guide_words"] = old["guide_words"] + GW
f["_doc"] = old["_doc"].replace(", gen_eix_1417.py (2014-2017) and gen_eix_1821.py (2018-2021) from",
                                ", gen_eix_1417.py (2014-2017), gen_eix_1821.py (2018-2021) and gen_eix_2226.py (2022-2026) from")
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
ck = A.checklist or os.path.join(SP, "checklist_eix_2226.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} new vintages, {len(PR)} new prints, {len(EG)} new EPS guides, {len(DG)} new display guides, {len(DV)} dividends, "
      f"{len(SOURCES)} new sources; {sum(len(v) for v in CHECK.values())} quotes in {ck}")
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["sce_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"],
          p["eps_pct"], p["diluted_shares_m"])
for v in V:
    print(v["published"], v["eps_normalized"], sorted(v["eps_excluded"]), v["revenue_usd_b"], v["diluted_shares_m"], v["groups"],
          v["tax_rate"], v["pe_window_start"])
for y, o in ONEOFF.items():
    print("ONEOFF", y, o["one_offs_m"], o["net_income_m"], o["verdict"])
for d in DV:
    print("DV", d["published"], d["quarterly"], d["source"])
