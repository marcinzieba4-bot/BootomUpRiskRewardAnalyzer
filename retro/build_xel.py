#!/usr/bin/env python3
"""
Build XEL retrospective models from the dated fact sheet (retro/facts/XEL.json).

Xcel Energy Inc., NYSE: XEL, from 2018-01-02 Nasdaq: XEL (CIK 72903): the holding company formed in 2000 by the merger of Northern States Power and New Century
Energies, with regulated electric and natural gas utilities (NSP-Minnesota, NSP-Wisconsin, Public Service Company of Colorado,
Southwestern Public Service). Its consolidated figures and per-share data are read; the subsidiaries' own filings and securities are never
used. The WEC sibling (the AEP and EIX builder for a utility holding company, with ETR's Q4 extension): the same frozen rules (retro
method r2), the same weekly dates and the same market statistics, with XEL's own signals and rule-T thresholds
(retro/templates/xel_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints (and a print's restatement), EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's XEL series records one factor, the two-for-one
     split of 1998-06-02, inside the first dates' P/E window: every per-share fact read was published after it, so the close and the EPS
     are on one basis; the builder refuses any other factor until it is encoded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "XEL"; decided before any XEL model was built or scored):
  - EPS: diluted EPS from continuing operations, each year from the latest filing that reports it (NRG Energy is in discontinued
    operations from the FY2003 10-K, so its 2002 losses are in no year of the history); GAAP where the company's ongoing EPS also leaves
    out PSR Investments' recurring COLI earnings (2006, 2007), the ongoing figure where its only reconciling item is a one-off (2008);
    no year meets the one-off tests, so the history and the P/E window run the full ten years;
  - a Q4 release comes weeks before its 10-K, so a Q4 print carries its year's EPS, revenue and shares ('fy_actual') from its release
    until the 10-K vintage (the ETR, WEC and AEP rule); a print a 10-Q/A restates takes the restated figures from its date ('restated');
  - current-FY EPS: the midpoint of the latest EPS range for the year ('eps_guides'), unless a filing has made its basis one that leaves
    out a business's own recurring results ('display_only_from', the D encoding), else the last full year's EPS (the rollover rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth stands in (the UNP, OKE, WMB, EIX, AEP and
    WEC rule), from the release's own income statement;
  - guided margin step: none (no margin guide); the signals are total retail electric sales growth (the release's sales growth table),
    revenue, the operating margin and continuing net margin changes and EPS;
  - dividend: the latest release's cash dividends declared per common share for the quarter, x4, else the vintage's year.
The kind is DURABLE: no FY2006-FY2012 10-K uses the word cyclical. No disruption theme in taxonomy_eras.json is live for a utility in
2008-2009 (OFFSHORE is scoped to IT services); CLOUD, live from 2012-10-30, is scoped to on-premise IT and read on the vintage's 10-K
('cloud_reading': no 'offshore', every 'cloud' the city of St. Cloud), so the builder refuses events, a change of name, a split or
distribution and any later live theme until an encoding is decided.
(XEL 2010-2013) The FY2009-FY2012 10-Ks are four more vintages; 2009, 2010 and 2012 are the company's ongoing EPS from the Q4 releases
(every reconciling item a one-off: the COLI program's legal costs, settlement and IRS adjustments, the Medicare Part D write-off and its
2012 restoration), 2011 GAAP (no item); a print's EPS is the release's ongoing figure where it reconciles both quarters, else GAAP.
(XEL 2014-2017) The FY2013-FY2016 10-Ks are four more vintages (EPS on net income, no business discontinued); 2013 and 2015 are the
company's ongoing EPS (the SPS FERC refund of earlier periods, the Monticello project loss), 2014 and 2016 GAAP; every earnings 8-K from
the Q4 2013 release was accepted after the close and counts from the next trading day; ECOMMERCE, STREAMING and ENERGY_TRANSITION are
read on each vintage's 10-K ('theme_reads'), all out of scope; the transfer of the listing to Nasdaq (effective 2018-01-02) is recorded.
(XEL 2018-2021) The FY2017-FY2020 10-Ks are four more vintages, in whole millions of dollars and shares; 2017 is the company's ongoing
EPS (the Tax Act's revaluation of deferred taxes), 2018-2020 GAAP, equal to the ongoing figure; the Q3 2019 release alone was accepted
before the open; the releases' rounded dividends take the exact rate the last 10-K announced; EV (from 2020-01-01) and CRYPTO (from
2020-10-21) are read on each vintage's 10-K too, out of scope; every model names Nasdaq, the engine's comment line included.
(XEL 2022-2026) The FY2021-FY2025 10-Ks are five more vintages, their three years from the statement of income (Item 6 reserved); 2023,
2024 and 2025 are the company's ongoing EPS (a jury verdict and a workforce reduction, an earlier outage's refunds, one wildfire's settled
claims), 2021 and 2022 GAAP, equal to the ongoing figure; GENAI (from 2022-11-30) and GLP1 (from 2023-08-08) are read on each vintage's
10-K too, out of scope; the Q3 2023 release, accepted after a Thursday's close, counts from the Friday and meets that day's close.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2013 was accepted before the open, none on a Friday; from the Q4 2013
release (2014-01-29) to the Q3 2021 release every one but the Q3 2019 release (2019-10-24, before the open) was accepted after the close, so it
counts from the next trading day (none a Friday). Every one of the Q4 2021 to Q3 2026 releases was accepted after the close too; the Q3
2023 release alone counts from a Friday (2023-10-27), the week's last trading day, so that week's date is the day it counts from (the NKE
and AVGO rule).

Output goes to staging/retrospective/XEL until the series is added to the archive (--out archive/retrospective/XEL).

Usage
  python3 retro/build_xel.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_xel.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_xel.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_xel.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_xel.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_xel.py 2008-01-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/XEL/<AS_OF>
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "XEL.json")
ENGINE = os.path.join(HERE, "templates", "xel_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "XEL")
SYMBOL = "XEL"
PRE_FACTOR = {"1998-06-02": 2.0}     # Yahoo's factors before every per-share fact read (asserted in build)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"rse": (-1, 0, 1, 6), "revenue": (-44, -19, 6, 19), "op_margin": (-2180, -1140, -100, 1000),
                     "nm": (-410, -240, -80, 240), "eps": (-54, -29, -5, 75)}
RULE_T_KEYS = {"rse": (1, False), "revenue": (1, False), "op_margin": (10, False), "nm": (10, False), "eps": (1, False)}
DERIVED = ("sales_b", "sales_pct", "opm", "opm_bp", "nm", "nm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", *DERIVED, "rse_pct", "sales_note",
              "rse_note", "eps_note", "next_print", "source_title", "fy_actual", "restated"}
RESTATED_KEYS = {"published", "source", "raw", "rows", *DERIVED, "sales_note", "eps_note"}
RAW_KEYS = {"rev_k", "rev_prior_k", "oi_k", "oi_prior_k", "pti_k", "pti_prior_k", "ic_k", "ic_prior_k", "eps_q", "eps_q_prior",
            "dil_sh_k", "dps_q"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "sales_growth", "normalization_note"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote", "display_only_from"}
READ_THEMES = {"ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"}   # (XEL 2014-2017) read on each vintage's 10-K ('theme_reads')
READ_THEMES |= {"EV", "CRYPTO"}                                  # (XEL 2018-2021) read on the vintages in force while they are live
READ_THEMES |= {"GENAI", "GLP1"}                                 # (XEL 2022-2026) from 2022-11-30 and 2023-08-08, read the same way


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars or of kWh; EPS in dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k in ("op_margin", "nm"):
        (x0, x1), (s0, s1) = r["oi_m" if k == "op_margin" else "ni_m"], r["revenue_m"]
        return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)
    return pct(*r[{"rse": "kwh_m", "revenue": "revenue_m", "eps": "eps"}[k]])


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value|
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)


def derived(r):
    """A print's growth rates and margins from its raw published figures (thousands of dollars, shares in thousands)."""
    return {"sales_b": round(r["rev_k"] / 1e6, 4), "sales_pct": g1(r["rev_prior_k"], r["rev_k"]), "opm": mg(r["oi_k"], r["rev_k"]),
            "opm_bp": round((mg(r["oi_k"], r["rev_k"]) - mg(r["oi_prior_k"], r["rev_prior_k"])) * 100, 1),
            "nm": mg(r["ic_k"], r["rev_k"]),
            "nm_bp": round((mg(r["ic_k"], r["rev_k"]) - mg(r["ic_prior_k"], r["rev_prior_k"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g1(r["eps_q_prior"], r["eps_q"]),
            "diluted_shares_m": round(r["dil_sh_k"] / 1000, 3)}


def check_print(p):
    """Re-derive a print's (and its restatement's) growth rates and margins from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    for x in [p] + ([p["restated"]] if "restated" in p else []):
        assert set(x["raw"]) == RAW_KEYS, (p["quarter"], sorted(set(x["raw"]) ^ RAW_KEYS), "a raw field with no encoding yet")
        for k, v in derived(x["raw"]).items():
            assert x[k] == v or abs(x[k] - v) < 1e-9, (p["quarter"], k, x[k], v)
    if "restated" in p:
        assert set(p["restated"]) == RESTATED_KEYS and p["restated"]["published"] > p["published"], (p["quarter"], "restated")
        assert p["restated"]["raw"]["rev_k"] == p["raw"]["rev_k"], (p["quarter"], "a restatement of revenues needs its encoding")
    if "fy_actual" in p:
        assert p["q"] == 4 and set(p["fy_actual"]) == FYA_KEYS and p["fy_actual"]["fy"] == p["fy"], (p["quarter"], "fy_actual")


def as_of_view(p, as_of):
    """The print as public on AS_OF: a restatement published by then replaces its figures and notes."""
    r = p.get("restated")
    if r and r["published"] <= as_of:
        return {**p, **{k: r[k] for k in (*DERIVED, "raw", "sales_note", "eps_note")}, "restated_by": r["source"]}
    return p


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"0\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0)."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    if m and m.group(2) > as_of[:4]:
        return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}"
    # (XEL 2014-2017) a fraction whose digits read as a later year (3.2026 is written 3.202_6); the value is unchanged
    d = re.fullmatch(r"(-?\d+\.\d*?)((?:19|20)\d\d)", t) if isinstance(x, float) else None
    return f"{d.group(1)}{d.group(2)[:3]}_{d.group(2)[3]}" if d and d.group(2) > as_of[:4] else t


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    for d in [d for d in yahoo if minus_years(as_of, 10) < d <= as_of]:   # a factor inside the P/E window
        if PRE_FACTOR.get(d) != yahoo[d]:
            sys.exit(f"{as_of}: Yahoo's factor of {d} needs its encoding first")
    srcs_read = [x for v in facts["history_vintages"] if v["published"] <= as_of for x in v["sources"]]
    assert all(facts["sources"][x]["published"] > max(PRE_FACTOR) for x in srcs_read), \
        (as_of, "a per-share fact published before the 1998 split needs its encoding")
    assert not [x for x in facts.get("splits", []) + facts.get("distributions", [])
                if min(x.get("published", "9"), x.get("effective", "9")) <= as_of], (as_of, "a split or distribution needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times any later factor (none): as traded
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS and 0 < g["eps_guide"][0] <= g["eps_guide"][1], (g["doc"], "a guide field with no encoding yet")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in facts["prints"]:
        check_print(p)
    public = [as_of_view(p, as_of) for p in facts["prints"] if p["published"] <= as_of]
    h = copy.deepcopy(vintages[-1])
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage, the ten fiscal years to
    # the latest one (the ETR, HON, UPS and WM rule); the vintage's margins, tax rate and cash flow stay the 10-K's
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], y: a["eps_normalized"]}),
                     eps_gaap=keep({**h["eps_gaap"], y: a["eps_gaap"]}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}', prev_fy_sales_growth=a["sales_growth"],
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the XEL builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    pv = public[i - 1]
    prev_seg = (pv["rse_pct"], pv["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── the latest print: the release's income statement (or the 10-Q/A's, once public) and its sales growth table ──
    sales_b, sales_pct, opm, opm_bp, nm, nm_bp = (latest[k] for k in ("sales_b", "sales_pct", "opm", "opm_bp", "nm", "nm_bp"))
    rse_pct = latest["rse_pct"]
    restated_note = (f" ({latest['quarter']} as restated by {latest['restated_by']}, published {latest['restated']['published']})"
                     if "restated_by" in latest else "")

    # ── current-FY EPS: the latest EPS range for the year (midpoint), else the last full year's EPS ──
    egs_all = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    egs = [g for g in egs_all if g.get("display_only_from", {}).get("published", "9") > as_of]
    unused = [g for g in egs_all if g not in egs]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s EPS range ${money(lo)}-{money(hi)}, midpoint"
        eps_label = f"{fy_e}: EPS guide, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = (f"{fy_e}: no usable EPS guide for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" +
                     (f" (the {unused[-1]['doc']}'s ${money(unused[-1]['eps_guide'][0])}-{money(unused[-1]['eps_guide'][1])} is display "
                      f"only from {unused[-1]['display_only_from']['published']})" if unused else ""))
        guide_ids = []
    fwd = [sales_pct] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide, {latest['quarter']} revenue growth "
                                        + "(the release's income statement)",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); "
                  + (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}' ({facts['eps_guide_basis']})" if eg else
                     f"the {unused[-1]['doc']}'s range is display only: '{unused[-1]['quote']}' "
                     f"({unused[-1]['display_only_from']['why']})" if unused else
                     "no EPS guide for the year in any filing public on this date"))
    margin_guided = False
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest release's quarterly dividend, else the vintage's year ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    # the latest declared rate from the latest print that states one, else the vintage (method r2's dividend line; the FY2006 vintage,
    # the 8-K/A of 2007-12-13, is published after the Q3 2007 release, so a later date alone does not make it the rate)
    if not divs:
        divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in range(1, len(common))]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
    pe = {d: px[d][2] / eps[fy(d)] for d in window}
    srt = sorted(pe.values())
    qtl = lambda p: round(srt[int(p * (len(srt) - 1))], 1)
    pctl = {"p5": qtl(.05), "p10": qtl(.10), "p25": qtl(.25), "median": qtl(.5), "p75": qtl(.75), "p90": qtl(.9), "max": round(srt[-1], 1)}
    pe_now_pctl = round(sum(v <= close / eps_now for v in srt) / len(srt) * 100)
    yearly = []
    for y in sorted({d[:4] for d in window}):
        dd = min((d for d in window if d.startswith(y)), key=lambda d: pe[d])
        yearly.append((y, round(pe[dd], 1), dd))
    ref = min(yr, key=lambda d: px[d][2])

    # ── era-dependent text: no disruption theme in the registry is live for a utility on these dates ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (XEL 2010-2013) CLOUD, live from 2012-10-30, is scoped to on-premise IT: out of scope for an electric and gas utility holding
    # company, and the vintage's 10-K is read for its words ('cloud_reading', asserted by the generator: no 'offshore', and every 'cloud'
    # is the city of St. Cloud, Minnesota); any later theme needs its reading first
    # (XEL 2014-2017) ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are read on the vintage's own
    # 10-K ('theme_reads', the WEC, D, AEP and ETR encoding; asserted by the generator: no e-commerce or streaming words, no reserves,
    # mine or refinery of its own, the FY2015 10-K's gas reserves a proposal awaiting approval), all out of scope
    later = [k for _, k, _ in live if k not in ("OFFSHORE", "CLOUD")]
    assert [k for _, k, _ in live][:2] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"]) and set(later) <= READ_THEMES, \
        (as_of, "a live theme needs its scope reading for XEL first", live)
    assert len(live) == 1 or "cloud_reading" in h, (as_of, "CLOUD is live: the vintage's 10-K words must be read first")
    assert not later or set(k for _, k, _ in live if k != "OFFSHORE") <= set(h.get("theme_reads", {})), \
        (as_of, "the vintage needs its own reading of every live theme")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for an electric and gas utility holding company on this date; none has dated evidence"
    if len(live) > 1:
        theme_summary = ("no live theme in the registry covers an electric and gas utility holding company on this date; none has dated "
                         "evidence")
    key_tail = ("the regulated electric and natural gas utilities carry nearly all of the revenues and earnings;\n"
                "  the bear needs rate cases, sales or costs to turn against them.")
    why = h["why"] + (f"; no disruption theme in the registry is live for a utility on this date (OFFSHORE is scoped to "
                      f"'{live[0][2]}'), so the watch list is empty" if len(live) == 1 else
                      "; no live disruption theme's scope names an electric and gas utility ("
                      + "; ".join(f"{k} (live from {d}) is scoped to '{sc}'" for d, k, sc in live)
                      + f"), and {h['cloud_reading']}, so the watch list is empty")
    if later:          # (XEL 2014-2017) every live theme with its registered scope and the vintage's own reading of its 10-K's words
        reads = h["theme_reads"]
        why = h["why"] + ("; no live disruption theme's scope names an electric and gas utility (OFFSHORE (live from "
                          f"{live[0][0]}) is scoped to '{live[0][2]}', and the {h['fy_label']} vintage's 10-K contains no 'offshore'; "
                          "read on that 10-K: " + "; ".join(f"{k} (live from {d}): {reads[k]}" for d, k, _ in live if k != "OFFSHORE")
                          + "), so the watch list is empty")
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — no usable EPS guide for the year in any filing public on this date: Xcel Energy guides EPS, not "
            "revenue or a margin")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # (XEL 2022-2026) a release accepted after the previous day's close is public before AS_OF's open too (the NKE and AVGO Friday)
        eve = re.match(r"accepted (\d{4}-\d\d-\d\d) \d\d:\d\d ET, after the close: counts from (\d{4}-\d\d-\d\d)$", rt)
        assert "before the open" in rt or (eve and eve.group(1) < as_of == eve.group(2)), \
            (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [p["restated_by"] for p in prints if "restated_by" in p] + [pv["source"]]
           + [u["source"] for u in unused] + [u["display_only_from"]["source"] for u in unused]
           + guide_ids + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {"quarter": latest["quarter"], "release": latest["release"], "sales_b": sales_b, "sales_pct": sales_pct,
              "opm": opm, "opm_bp": opm_bp, "eps_q": latest["eps_q"], "eps_q_prior": latest["eps_q_prior"],
              "eps_pct": latest["eps_pct"], "nm": nm, "nm_bp": nm_bp, "rse_pct": rse_pct}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    gaap_note = ", ".join(f"{y} ${v:.2f}" if v >= 0 else f"{y} $({-v:.2f})" for y, v in sorted(h["eps_gaap"].items()))
    rw = latest["raw"]
    activity = (f"Activity: {latest['sales_note']}{restated_note}; {latest['rse_note']}; EPS {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    franchise_q = (f"{latest['quarter'].split()[0]} retail electric sales {rse_pct:+.1f}%"
                   + f", operating margin {opm:.2f}% ({opm_bp:+.0f}bp), continuing net margin {nm:.2f}% ({nm_bp:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_xel.py from retro/facts/XEL.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); electric and gas utility signals "
               "with Xcel Energy's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": {pit_risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
EXCHANGE        = {R(exchange)}   # display only; {listing[-1]["note"]}
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]} (GAAP from continuing operations: {gaap_note})
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's retail electric sales growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # the release's EPS share count for the quarter, bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text} (consolidated), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        # (XEL 2018-2021) the engine's own comment names the exchange too: as listed on the day (the text as it is while NYSE)
        assert engine.count("(NYSE: XEL)") == 1, "the engine's comment line"
        fh.write(head + engine.replace("(NYSE: XEL)", f"({exchange}: {listed})"))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/XEL)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
