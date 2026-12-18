#!/usr/bin/env python3
"""
Build EIX retrospective models from the dated fact sheet (retro/facts/EIX.json).

Edison International, NYSE: EIX (CIK 827052): the holding company of Southern California Edison (SCE, a regulated electric utility)
and Edison Mission Group (EMG: Edison Mission Energy's competitive generation and Edison Capital's investments). The WMB sibling for
a utility holding company with a regulated and a nonregulated business: the same frozen rules (retro method r2), the same weekly
dates and the same market statistics, with Edison International's own signals and rule-T thresholds
(retro/templates/eix_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's EIX series has one factor, the 2:1 split of
     1993-06-22, which precedes every P/E window, so its close is the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "EIX"; decided before any EIX model was built or scored):
  - EPS: basic EPS, as Edison International publishes and guides it, at the company's core EPS (earnings excluding discontinued
    operations and the items it lists as non-core) where a filing prints the year, each year from the latest filing that prints it
    (the ACN rule: core earnings keep the recurring SFAS No. 133 marks, so they exclude only one-offs), GAAP basic EPS from continuing
    operations otherwise. FY2000 is a loss and FY2001 fails the mirror of the AAPL FY2002 test (SCE's PROACT benefit), so the history
    and the P/E window start with FY2002 ('pe_window_start' 2002-01-01);
  - every Q4 release and its 10-K were public the same morning (2008-02-27, 2009-03-02), so no Q4 print extends a vintage;
  - current-FY EPS: the midpoint of the latest core EPS range for the year ('eps_guides': the releases and the investor-presentation
    8-K of 2009-03-16), else the last full year's core EPS (the rollover rule: FY2009 had no guide until 2009-03-16); the GAAP ranges
    are shown only ('display_guides'); words ('at the high end', 'near the middle') keep the last numeric range;
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth as reported stands in (the UNP, OKE and
    WMB rule); the segment EPS ranges are components (the MSFT segment rule): no field;
  - guided margin step: none (no margin guide); the fifth signal is core EPS growth (the NEE and SO set);
  - dividend: the latest print's quarterly dividend declared (each release's statement row).
The kind is DURABLE: no Edison International 10-K of FY2006-FY2008 uses the word cyclical. No disruption theme in taxonomy_eras.json is
live for an electric utility in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of name and any
other live theme until an encoding is decided. Southern California Edison's own securities (its preferred and preference stock) are
never priced; its consolidation is in as published.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open; the five released on a Friday
(2008-08-08, 2008-11-07, 2009-05-08, 2009-08-07, 2009-11-06) date their own week (the ACN Good Friday and AVGO rule).

2010-2013 (retro/README.md, "EIX 2010-2013"): the same rules on the FY2009-FY2012 10-Ks and the sixteen releases of Q4 2009 to Q3
2013. The Q3 2011 release prints no statements (its 10-Q of the same morning gives them) and the Q4 2010 release's give years only (the
FY2010 10-K's quarterly data and the year less the nine months give the quarter): 'figures_source'. Edison Mission Energy is
deconsolidated from 2012-12-17 (its Chapter 11 filing) and a discontinued operation from the Q4 2012 release, which restates FY2011's core
EPS without it: EMG's signal is n/r (BASE) from that print, and the 8-K of 2012-12-17 is text from its date ('notes'). FY2012 has no
guide in numbers ('guide_words', text: the company waited for SCE's 2012 general rate case decision), so FY11's core EPS stands. From
CLOUD's 2012-10-30 the 'why' quotes every live theme's scope; no Edison International 10-K names the cloud, so CLOUD is out of scope.

2014-2017 (retro/README.md, "EIX 2014-2017"): the same rules on the FY2013-FY2016 10-Ks, the sixteen releases of Q4 2013 to Q3 2017
and the 8-K of 2015-11-09. FY2015 had no guide in numbers until the Q3 2015 release ('guide_words', text), so FY14's core EPS stands to
it; a numeric guide published after a year's guide words supersedes them. EME emerged from Chapter 11 on 2014-04-01: the vintages from
FY2014 carry their own key-trigger tail ('key_tail'). ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12)
are read on each 10-K's words: no 10-K names e-commerce or streaming, and Edison International holds no oil, gas or coal reserves and
refines nothing (SCE sold its Four Corners coal plant interest in December 2013), so ENERGY_TRANSITION is out of scope, its greenhouse gas
risk factor quoted ('theme_quotes', text only); the FY2015-FY2016 10-Ks name the cloud only in an accounting standard (quoted).

2018-2021 (retro/README.md, "EIX 2018-2021"): the same rules on the FY2017-FY2020 10-Ks, the sixteen releases of Q4 2017 to Q3 2021
and the guidance 8-Ks of 2019-05-28, 2020-09-23 and 2021-09-16. From the Q3 2019 release the company's core earnings also exclude the
amortization of SCE's Wildfire Insurance Fund contributions, an expense of each year of the fund's estimated ten-year life, so core no
longer excludes only one-offs: from that print the history (FY2019 on), the prints' SCE earnings and EPS signals ('basis': GAAP, run
through templates/eix2_engine.py.tmpl, which names them) and the guides are GAAP basic EPS; no range from that release gives a field
('no_field': the core range removes the amortization, the basic range includes non-core items recorded to date only), so the last
full year's EPS stands (FY2018 also had none: 'guide_words'). The Q3 2019 release prints the nine months only, so its quarter is the
same-evening 10-Q's ('figures_source'). EV (2020-01-01) and CRYPTO (2020-10-21) are read on each 10-K's words, out of scope.

2022-2026 (retro/README.md, "EIX 2022-2026"): the same rules on the FY2021-FY2025 10-Ks (Item 6 reserved: three statement years each, the
rest carried), the twenty releases of Q4 2021 to Q3 2026 and the 8-K of 2025-12-18. The amortization stays non-core, so GAAP basic EPS
stands and no range gives a field. Each year faces the one-off tests on its Q4 release's non-core items less the amortization: FY2021
and FY2022 are distorted ('eps_excluded', their reasons printed beside EPS_FIRST_EXCLUDED, their days out of the window), so FY20's EPS
stands to the FY2023 10-K. From Q4 2022 the Q4 releases print years only: the quarter is the year less the Q3 release's nine months
('figures_source'). GENAI (2022-11-30) and GLP1 (2023-08-08) are read on each 10-K's words, out of scope.

Output goes to staging/retrospective/EIX until the series is added to the archive (--out archive/retrospective/EIX).

Usage
  python3 retro/build_eix.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_eix.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_eix.py 2008-02-28
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/EIX/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "EIX.json")
ENGINE = os.path.join(HERE, "templates", "eix_engine.py.tmpl")
ENGINE2 = os.path.join(HERE, "templates", "eix2_engine.py.tmpl")   # (EIX 2018-2021) the prints from the Q3 2019 release: GAAP signals
OUT = os.path.join(ROOT, "staging", "retrospective", "EIX")
SYMBOL = "EIX"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sce": (-1036, -524, -11, 216), "emg": (-113, -19, 75, 168), "revenue": (-14, -5, 4, 17),
                     "op_margin": (-7320, -3750, -190, 7110), "eps": (-69, -32, 4, 109)}
RULE_T_KEYS = {"sce": (1, False), "emg": (1, False), "revenue": (1, False), "op_margin": (10, False), "eps": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "sce_pct", "emg_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m",
              "sales_note", "sce_note", "emg_note", "margin_note", "eps_note", "cash_note", "next_print", "source_title",
              "figures_source", "figures_sources",   # (EIX 2010-2013) a print whose statements come from another filing of the same day
              "basis", "basis_note"}                # (EIX 2018-2021) from the Q3 2019 release the SCE and EPS signals are GAAP
RAW_KEYS = {"rev_m", "rev_prior_m", "oi_m", "oi_prior_m", "pti_m", "pti_prior_m", "sce_m", "sce_prior_m", "emg_m", "emg_prior_m",
            "eps_q", "eps_q_prior", "eps_gaap_q", "eps_gaap_q_prior", "dil_sh_m", "dividend_q",
            "core_sce_m", "core_sce_prior_m", "core_eps_q", "core_eps_q_prior"}   # (EIX 2018-2021) the core figures beside GAAP, display
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote"}
NO_FIELD = "no_field"     # (EIX 2018-2021) a range published from the Q3 2019 release: shown, no field (its reason in the fact)
DISPLAY_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote", "basis_note"}
# Yahoo's factor: the 2:1 split of 1993-06-22 precedes the P/E window (2002-01-01 on); any later factor refuses the dates from it
YAHOO_FACTORS = {"1993-06-22": 2.0}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars; EPS in dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k in ("sce", "emg"):
        return pct(*r[f"{k}_m"])
    if k == "eps":
        return pct(*r["eps"])
    (x0, x1), (s0, s1), (e0, e1) = r["oi_m"], r["revenue_m"], r["opex_m"]
    assert (x0, x1) == (s0 - e0, s1 - e1), ("operating income is revenue less operating expenses", r)
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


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


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) <= RAW_KEYS, (p["quarter"], sorted(set(r) - RAW_KEYS), "a raw field with no encoding yet")
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value|
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    assert ("figures_source" in p) == ("figures_sources" in p), (p["quarter"], "a figures note names its sources")
    # (EIX 2018-2021) a GAAP-basis print: the EPS signal is the GAAP basic EPS from continuing operations, the core figures display
    assert p.get("basis") in (None, "GAAP") and ("basis" in p) == ("basis_note" in p) == ("core_eps_q" in r), (p["quarter"], "basis")
    assert p.get("basis") != "GAAP" or (r["eps_q"], r["eps_q_prior"]) == (r["eps_gaap_q"], r["eps_gaap_q_prior"]), (p["quarter"], "GAAP EPS")
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "sce_pct": g(r["sce_prior_m"], r["sce_m"]),
            # (EIX 2010-2013) EMG n/r from the Q4 2012 release: Edison Mission Energy deconsolidated from 2012-12-17
            "emg_pct": None if r["emg_m"] is None else g(r["emg_prior_m"], r["emg_m"]),
            "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g(r["eps_q_prior"], r["eps_q"]),
            "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (p[k] is not None and v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"0\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    dists = facts.get("distributions", [])
    assert not dists, (as_of, "a distribution needs its encoding first")
    encoded = set()
    unencoded = sorted(d for d in yahoo if d >= "2002-01-01")
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of and d not in encoded], \
            (as_of, "an unencoded split or distribution inside the P/E window")
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) in (GUIDE_KEYS, GUIDE_KEYS | {NO_FIELD}), (g["doc"], "a guide field with no encoding yet; decide one first")
    for g in [g for g in facts["display_guides"] if g["published"] <= as_of]:
        assert set(g) == DISPLAY_KEYS, (g["doc"], "a display guide field with no encoding yet; decide one first")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        check_print(p)
    bc = facts.get("basis_change")                     # (EIX 2018-2021) GAAP-basis prints only from the basis change's publication
    assert all(bool(p.get("basis")) == bool(bc and p["published"] >= bc["published"]) for p in public), (as_of, "a print's basis")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # every Q4 release and its 10-K were public the same morning, so no Q4 print extends a vintage (a print with full-year actuals
    # needs its encoding first)
    assert not [p for p in public if p.get("fy_actual")], (as_of, "a Q4 print's full-year actuals need their encoding first")
    fy_ids = []
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the EIX builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["sce_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest core EPS range for the year (midpoint), else the last full year's core EPS ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # (EIX 2018-2021) the latest range for the year is shown but gives no field: the year has no guide (the last full year stands)
    nf = egs[-1] if egs and egs[-1].get(NO_FIELD) else None
    if nf:
        egs = []
    dgs = [g for g in facts["display_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s core EPS range ${money(lo)}-{money(hi)}, midpoint"
        eps_label = f"{fy_e}: core EPS guide, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no core EPS guide for the year in scope, FY{last_fy % 100:02d}'s core ${money(eps_now)} stands"
        guide_ids = []
        if nf:       # (EIX 2018-2021)
            meas = "core" if last_fy <= 2018 else "GAAP basic"
            eps_label = (f"{fy_e}: no GAAP EPS guide for the year in scope (the {nf['doc']}'s core range ${money(nf['eps_guide'][0])}-"
                         f"{money(nf['eps_guide'][1])} gives no field: {nf[NO_FIELD]}), FY{last_fy % 100:02d}'s {meas} "
                         f"${money(eps_now)} stands")
            guide_ids = [nf["source"]]
    # (EIX 2010-2013) a year whose guide the company withholds in words: the latest such words, text only (FY2012)
    gws = [g for g in facts.get("guide_words", []) if g["published"] <= as_of and g["fy"] == cur_fy]
    if gws:
        # (EIX 2014-2017) a numeric guide published after the year's guide words supersedes them (FY2015)
        assert not egs or egs[-1]["published"] > gws[-1]["published"], (as_of, "guide words after a numeric guide need an encoding first")
        if not egs and not nf:
            guide_ids.append(gws[-1]["source"])
    if dgs:       # the GAAP ranges, with the non-core items: shown only
        dg = dgs[-1]
        eps_label += (f"; the {dg['doc']}'s ${money(dg['eps_guide'][0])}-{money(dg['eps_guide'][1])} is {dg['basis_note']}, so it is "
                      "shown only")
        guide_ids.append(dg["source"])
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported); "
                  + (f"core EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" if eg else
                     f"no GAAP EPS guide for the year: the {nf['doc']}'s core range ${money(nf['eps_guide'][0])}-"
                     f"{money(nf['eps_guide'][1])}, '{nf['quote']}' (no field)" if nf else "no core EPS guide for the year"
                     + (f": '{gws[-1]['quote']}' (words, no field)" if gws else ""))
                  + (f"; shown only: '{dgs[-1]['quote']}' ({dgs[-1]['doc']}, {dgs[-1]['basis_note']})" if dgs else ""))
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest print's quarterly common dividend ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: EIX ──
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
    eps = {**eps_hist, cur_fy: eps_now}                                # + current-FY EPS, for the P/E series
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, from the day after the distorted FY2004 that took the years before it
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    gone = sorted({fy(d) for d in window} & set(excluded))       # an excluded year's own days leave the window
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for an electric utility on these dates
    # (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],   # (EIX 2014-2017)
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],    # (EIX 2018-2021)
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",    # (EIX 2022-2026)
                                        "GENAI"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                        "GLP1"]), \
        (as_of, "a live theme needs its scope reading for EIX first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for an electric utility holding company on this date; none has dated evidence"
    key_tail = ("SCE's rate-regulated earnings carry most of the cash, EMG's merchant power margins\n"
                "  the rest; the bear needs both to give way.")
    why = h["why"]
    if len(live) > 1:   # (EIX 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the UNH, CB, NEE, OKE and
        # WMB wording); no Edison International 10-K names the cloud (the generator asserts it), so CLOUD is out of scope
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        tq = h["theme_quotes"]
        cloud = (tq["CLOUD_absent"] if "CLOUD_absent" in tq else          # (EIX 2014-2017) the FY2015-FY2016 10-Ks' accounting standard
                 f"the {h['fy_label'].replace('FY', 'FY20')} 10-K names the cloud only in an accounting standard update ('{tq['CLOUD_words']}')")
        why += (f"; no disruption theme in the registry is live for an electric utility holding company on this date (of the live "
                f"themes, {scopes}: none names electric utilities or power generation, and {cloud}), so "
                "the watch list is empty")
        keys = [k for _, k, _ in live]
        if len(live) > 2:    # (EIX 2014-2017) ECOMMERCE, STREAMING and ENERGY_TRANSITION read on the vintage 10-K's own words
            why += f"; {tq['ECOMMERCE_STREAMING_absent']}"
        if "ENERGY_TRANSITION" in keys and "ENERGY_TRANSITION_text" in tq:    # (EIX 2018-2021) the FY2017 on vintages' own words
            why += (f"; ENERGY_TRANSITION's reserves and refining are out of scope: {tq['ENERGY_TRANSITION_text']}; its greenhouse gas "
                    f"words: '{tq['ENERGY_TRANSITION_ghg']}' (text only)")
        elif "ENERGY_TRANSITION" in keys:
            why += ("; ENERGY_TRANSITION's reserves and refining are out of scope: no Edison International 10-K names oil, gas or coal "
                    "reserves of its own or a refinery, and SCE sold its interest in the coal-fired Four Corners Generating Station in "
                    f"December 2013 ('{tq['ENERGY_TRANSITION_coal']}'); its greenhouse gas risk factor: '{tq['ENERGY_TRANSITION_ghg']}' "
                    "(text only)")
        if "EV" in keys:      # (EIX 2018-2021) EV's ICE powertrains, auto parts and fuel retail: an electric utility serves the vehicles
            why += (f"; EV's ICE powertrains, auto parts suppliers and fuel retail are out of scope: the {h['fy_label'].replace('FY', 'FY20')} "
                    f"10-K names electric vehicles among the technologies the utility's grid serves ('{tq['EV_words']}') (text only)")
        if "CRYPTO" in keys:  # (EIX 2018-2021) CRYPTO's payments networks, banks and exchanges
            why += f"; CRYPTO's payments networks, banks and exchanges are out of scope ({tq['CRYPTO_absent']})"
        if "GENAI" in keys:   # (EIX 2022-2026) GENAI's software seats, IT services and content: an electric utility sells none
            why += f"; GENAI's software seats, IT services, BPO hours and content are out of scope ({tq['GENAI_text']}; text only)"
        if "GLP1" in keys:    # (EIX 2022-2026) GLP1's snacks, beverages and devices
            why += f"; GLP1's snacks, beverages and medical devices are out of scope ({tq['GLP1_absent']})"
        theme_summary = ("no theme in the registry is live for an electric utility holding company on this date (CLOUD and OFFSHORE are "
                         "scoped to IT" + (", ECOMMERCE to retail" if len(live) > 2 else "")
                         + (", STREAMING to TV" if "STREAMING" in keys else "")
                         + (", ENERGY_TRANSITION to reserves and refining" if "ENERGY_TRANSITION" in keys else "")
                         + (", EV to ICE powertrains and fuel retail" if "EV" in keys else "")
                         + (", CRYPTO to payments and banks" if "CRYPTO" in keys else "")
                         + (", GENAI to software, IT services and content" if "GENAI" in keys else "")      # (EIX 2022-2026)
                         + (", GLP1 to snacks, beverages and devices" if "GLP1" in keys else "") + ")")
    if "Edison Mission Group" not in h["business_line"]:     # (EIX 2010-2013) the FY2012 vintage: EME deconsolidated
        key_tail = ("SCE's rate-regulated earnings carry the cash; EME, deconsolidated in\n"
                    "  its Chapter 11, no longer reports (EMG n/r).")
    if h.get("key_tail"):        # (EIX 2014-2017) from the FY2014 vintage: EME emerged from Chapter 11 on 2014-04-01
        key_tail = h["key_tail"]
    notes = [n for n in facts.get("notes", []) if n["published"] <= as_of
             and not any(n["until_vintage"] in v["sources"] for v in vintages)]
    spun = []
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — no GAAP EPS guide for the year in scope: the {nf['doc']}'s core range excludes a "
            "recurring cost and its basic range the year's later non-core items" if nf else
            f"(3) The {fy_now} outlook — core EPS "
            f"${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — no core EPS guide for the year in scope: Edison International guides core and GAAP EPS, "
            "not revenue or a margin (FY2009's waited for SCE's general rate case decision)" if not gws else
            f"(3) The {fy_now} outlook — no core EPS guide for the year in scope: '{gws[-1]['quote']}' ({facts['sources'][gws[-1]['source']]['title']})")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                         "released on AS_OF, not before the open")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + fy_ids + [p["source"] for p in prints] + [public[i - 1]["source"]]
           + [x for p in prints + [public[i - 1]] for x in p.get("figures_sources", [])] + guide_ids
           + [dividend_src, listing[-1]["source"]] + [x["source"] for x in spun] + [n["source"] for n in notes])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct",
                   "sce_pct", "emg_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    # (EIX 2022-2026) a year excluded by the one-off tests (FY2021, FY2022): its reason, beside the first excluded year's
    first_excl = "; ".join([x for x in [first_excl] if x] + [f"excluded {t}" for _, t in sorted(h.get("eps_excluded", {}).items())])
    gaap_note = ", ".join(f"{y} ${v:.2f}" if v >= 0 else f"{y} $({-v:.2f})" for y, v in sorted(h["eps_gaap"].items()))
    activity = (f"Activity: {latest['sales_note']}; {latest['sce_note']}; {latest['emg_note']}; {latest['margin_note']}; "
                f"{latest['cash_note']}; EPS {latest['eps_note']}"
                + (f" ({latest['figures_source']})" if latest.get("figures_source") else "")
                + "".join(f"; {facts['sources'][n['source']]['title']}: '{n['text']}' (text only)" for n in notes))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    bp_txt = f"{latest['opm_bp']:+.0f}"
    if re.fullmatch(r"\+(19|20)\d\d", bp_txt) and bp_txt[1:] > as_of[:4]:     # +2095bp would read as a later year
        bp_txt = f"{latest['opm_bp']:+,.0f}"
    franchise_q = (f"{latest['quarter'].split()[0]} SCE {'earnings (GAAP)' if latest.get('basis') == 'GAAP' else 'core earnings'} "
                   f"{latest['sce_pct']:+.1f}%, operating margin "
                   f"{latest['opm']:.2f}% ({bp_txt}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    # (EIX 2018-2021) a GAAP-basis print: its EPS signal's name, and the engine copy that names the SCE signal GAAP
    sig_eps = "EPS growth (GAAP basic)" if latest.get("basis") == "GAAP" else h["margin_signal_name"]
    if latest.get("basis") == "GAAP":
        with open(ENGINE2, encoding="utf-8") as fh:
            engine = fh.read()
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_eix.py from retro/facts/EIX.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); electric utility and "
               "competitive generation signals with Edison International's rule-T thresholds")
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]} (GAAP basic from continuing operations: {gaap_note})
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total operating revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(sig_eps)}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's SCE core earnings growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # the latest quarter's weighted-average shares including dilutive securities, bn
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
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/EIX)")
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
