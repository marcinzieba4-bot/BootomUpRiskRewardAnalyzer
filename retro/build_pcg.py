#!/usr/bin/env python3
"""
Build PCG retrospective models from the dated fact sheet (retro/facts/PCG.json).

PG&E Corporation, NYSE: PCG (CIK 1004980): the holding company of Pacific Gas and Electric Company (the Utility, a regulated electric
and natural gas utility in northern and central California), which files a combined 10-K with it. The EIX sibling for a utility holding
company: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with PG&E Corporation's own
signals and rule-T thresholds (retro/templates/pcg_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's PCG series records no split or distribution
     factor, so its close is the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "PCG"; decided before any PCG model was built or scored):
  - EPS: diluted EPS, as PG&E Corporation publishes and guides it, at the company's earnings from operations per share where every item
    impacting comparability of the year is a one-off (2004 on: the ACN rule), each year from the latest filing that prints it; GAAP diluted
    EPS from continuing operations for 2001-2003, whose earnings from operations (as the latest releases printing them define them) also
    leave out headroom, the Utility's generation revenues over its generation costs under the frozen rates, a recurring result (the ETR
    2004/2006 and NEE/PEP 2008 core rule). FY2000 is a loss and takes the years before it, so the history and the P/E window start with
    FY2001 ('pe_window_start' 2001-01-01);
  - every Q4 release and its 10-K were public by the first weekly date after the release (2008-02-22, a Friday release before the open
    with the 10-K accepted during the session; 2009-02-25, the 10-K accepted after the close of the release day), so no Q4 print extends
    a vintage; the Q4 releases print the year only, so the fourth quarter is the year less the Q3 release's nine months
    ('figures_source');
  - current-FY EPS: the midpoint of the latest earnings-from-operations EPS range for the year ('eps_guides'), else the last full year's;
    the GAAP ranges with the estimated items impacting comparability are shown only ('display_guides'); words ('upper half') keep the last
    numeric range;
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth as reported stands in (the UNP, OKE, WMB and
    EIX rule);
  - guided margin step: none (no margin guide); the fifth signal is EPS from operations growth (the NEE, SO and EIX set);
  - dividend: the latest declared quarterly rate (each release's statement row; the Q4 2007 release's raised rate).
The kind is DURABLE: no PG&E Corporation 10-K of FY2006-FY2008 uses the word cyclical. No disruption theme in taxonomy_eras.json is live
for an electric and gas utility in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of name and
any other live theme until an encoding is decided. Pacific Gas and Electric Company's own securities (its preferred stock) are never
priced; its consolidation is in as published.

2018-2021 (retro/README.md, "PCG 2018-2021"): earnings from operations, named non-GAAP core earnings from the Q4 2019 release, stand for
2017-2019 (their listed items are one-offs: the wildfires' claims, the Chapter 11 costs, the electric asset inspections); from the Q2 2020
release the non-core items hold the amortization of the Wildfire Fund contribution, a recurring expense (the EIX 2019 reading), so the
prints' EPS is GAAP ('eps_basis', the GAAP-worded engine pcg2_engine.py.tmpl), FY2020 is GAAP, a loss, excluded ('eps_excluded'), the
GAAP ranges are the year's guide ('gaap_guides', a loss midpoint giving no field) and the core ranges are shown only ('core_guides');
the releases of 2018-2020 give no range in words ('guide_words'); EV and CRYPTO join the live themes, each read on the 10-K's words.

2022-2026 (retro/README.md, "PCG 2022-2026"): GAAP still (every release keeps the Wildfire Fund amortization among its non-core items);
FY2021 a GAAP loss, excluded like FY2020; FY2022 on GAAP, each kept by the one-off tests the generator runs; the GAAP ranges stay the
year's guide to the Q2 2025 release; from the Q3 2025 release the releases guide non-GAAP core EPS only ('unable to provide GAAP
guidance', 'guide_words'), so the last GAAP range stands for 2025 and FY2026 has no field; releases after the close from Q4 2022 (each
counts from the next trading day); the dividend reinstated ($0.01 from the FY2023 10-K); GENAI and GLP1 join the live themes, each read on
the 10-K's words.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open; the one released on a Friday
(2008-02-22) dates its own week (the ACN Good Friday and AVGO rule).

Output goes to staging/retrospective/PCG until the series is added to the archive (--out archive/retrospective/PCG).

Usage
  python3 retro/build_pcg.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_pcg.py 2008-02-22
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PCG/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "PCG.json")
ENGINE = os.path.join(HERE, "templates", "pcg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PCG")
SYMBOL = "PCG"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"utility": (-1123, -560, 4, 340), "electric": (-17, -7, 2, 12), "revenue": (-16, -5, 6, 59),
                     "op_margin": (-14390, -7420, -450, 7780), "eps": (-125, -57, 10, 60)}
RULE_T_KEYS = {"utility": (1, False), "electric": (1, False), "revenue": (1, False), "op_margin": (10, False), "eps": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "util_pct", "elec_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m",
              "shares_note", "sales_note", "util_note", "elec_note", "margin_note", "eps_note", "div_note", "next_print", "source_title",
              "figures_source", "figures_sources",     # a Q4 print: the year less the Q3 release's nine months
              "fy_actual",     # (PCG 2010-2013) a Q4 print whose 10-K comes after the first weekly date: the year's actuals
              "eps_basis"}     # (PCG 2018-2021) the quarter's EPS: EFO (from operations), CORE (non-GAAP core, its new name) or GAAP
RAW_KEYS = {"rev_m", "rev_prior_m", "elec_m", "elec_prior_m", "oi_m", "oi_prior_m", "pti_m", "pti_prior_m", "util_m", "util_prior_m",
            "eps_q", "eps_q_prior", "eps_gaap_q", "eps_gaap_q_prior", "dil_sh_m", "dividend_q"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote"}
WORDS_KEYS = {"fy", "published", "source", "doc", "quote"}     # (PCG 2014-2017) 'guide_words': no range given for the year, text only
DISPLAY_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote", "basis_note"}
# (PCG 2018-2021) from the Q2 2020 release the non-GAAP core range also excludes the recurring Wildfire Fund amortization, so it is shown
# only ('core_guides', DISPLAY_KEYS) and the GAAP range, a full-year estimate with the non-core items in, is the year's guide
# ('gaap_guides'; the SPGI 2017, SYK and UNH rule); a range whose midpoint is a loss has no P/E, so it gives no field (the LLY 2008 rule)
GAAP_GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote", "why"}
ENGINE2 = os.path.join(HERE, "templates", "pcg2_engine.py.tmpl")
BASIS_WORDS = {"EFO": "from operations", "CORE": "non-GAAP core", "GAAP": "GAAP"}
# Yahoo's PCG series records no split or distribution factor; any factor refuses the dates from it until it is encoded
YAHOO_FACTORS = {}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars; EPS in dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k == "utility":
        return pct(*r["utility_m"])
    if k == "electric":
        return pct(*r["electric"])
    if k == "eps":
        return pct(*r["eps"])
    (x0, x1), (s0, s1) = r["oi_m"], r["revenue_m"]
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
    assert ("figures_source" in p) == ("figures_sources" in p) == (p["q"] == 4), (p["quarter"], "a Q4 print's figures note")
    # (PCG 2010-2013) from the Q1 2013 release the Utility's earnings from operations are not reported: None (n/r, scored at BASE)
    assert (r["util_m"] is None) == (r["util_prior_m"] is None) == (p["fy"] >= 2013), (p["quarter"], "an n/r Utility figure")
    util = None if r["util_m"] is None else g(r["util_prior_m"], r["util_m"])
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "util_pct": util, "elec_pct": g(r["elec_prior_m"], r["elec_m"]),
            "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g(r["eps_q_prior"], r["eps_q"]),
            "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (p[k] is not None and v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    assert p.get("eps_basis", "EFO") in BASIS_WORDS, p["quarter"]
    a = p.get("fy_actual")
    if a:                                              # (PCG 2010-2013) the Q4 release's year, its EPS from operations
        assert p["q"] == 4 and a["fy"] == p["fy"] and a["eps_basis"] == "EFO", p["quarter"]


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


def engine2(engine):
    """(PCG 2018-2021) the engine for a print whose EPS is GAAP: pcg2_engine.py.tmpl, which must equal pcg_engine.py.tmpl with the EPS
    signal's trigger and comment worded for GAAP EPS (no threshold or rule changes)."""
    a, b = '"Earnings from operations per share fall"),', '"GAAP earnings per share fall"),'
    with open(ENGINE, encoding="utf-8") as fh:
        base = fh.read()
    with open(ENGINE2, encoding="utf-8") as fh:
        e2 = fh.read()
    assert base.count(a) == 1 and e2 == base.replace(a, b), "pcg2_engine.py.tmpl must equal pcg_engine.py.tmpl with the GAAP trigger wording"
    assert engine.count(a) == 1, "the engine's EPS trigger"
    return engine.replace(a, b)      # the engine passed in (a sensitivity's variant), worded for GAAP EPS


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    assert not facts.get("distributions"), (as_of, "a distribution needs its encoding first")
    unencoded = sorted(yahoo)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    assert fx == 1.0, (as_of, "no factor is encoded, so Yahoo's close must be the price as traded")
    px = dict(raw)
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of], (as_of, "an unencoded split inside the P/E window")
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    for g in [g for g in facts["display_guides"] if g["published"] <= as_of]:
        assert set(g) == DISPLAY_KEYS, (g["doc"], "a display guide field with no encoding yet; decide one first")
    for g in [g for g in facts.get("guide_words", []) if g["published"] <= as_of]:
        assert set(g) == WORDS_KEYS, (g["doc"], "a guide-words field with no encoding yet; decide one first")
    for g in [g for g in facts.get("gaap_guides", []) if g["published"] <= as_of]:
        assert set(g) == GAAP_GUIDE_KEYS, (g["doc"], "a GAAP guide field with no encoding yet; decide one first")
    for g in [g for g in facts.get("core_guides", []) if g["published"] <= as_of]:
        assert set(g) == DISPLAY_KEYS, (g["doc"], "a core guide field with no encoding yet; decide one first")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        check_print(p)
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # every Q4 release's year but FY2009's is in a 10-K public by the first weekly date after the release; the Q4 2009 release came on
    # Friday 2010-02-19 before the open and its 10-K after that day's close, so its year extends the FY2008 vintage on that one date
    # (PCG 2010-2013: the WM, UPS and ETR 'fy_actual' encoding); the history keeps the ten fiscal years to the latest one
    first_fy = max(reported(h)) + 1
    h["extended"] = ""
    for p in [p for p in public if p.get("fy_actual") and p["fy"] + 1 >= first_fy]:
        a = p["fy_actual"]
        if a["fy"] in reported(h):                     # the 10-K vintage, once out, wins
            continue
        y = str(a["fy"])
        keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
        h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], y: a["eps_normalized"]}),
                 eps_gaap=keep({**h["eps_gaap"], y: a["eps_gaap"]}), eps_basis=keep({**h["eps_basis"], y: a["eps_basis"]}),
                 revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                 diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                 normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                 prev_fy_op_margin=a["prev_fy_op_margin"], prev_fy_op_margin_note=a["prev_fy_op_margin_note"],
                 check_pretax_margin=a["check_pretax_margin"], check_pretax_note=a["check_pretax_note"],
                 tax_rate=a["tax_rate"], tax_note=a["tax_note"], prev_fy_sales_growth=a["prev_fy_sales_growth"],
                 groups=a["groups"], groups_basis=a["groups_basis"], sources=h["sources"] + [p["source"]],
                 extended=f'{h["extended"]}, FY{y[2:]} from the {p["quarter"]} release ({p["source"]}, {p["published"]})')
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the PCG builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["util_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest earnings-from-operations EPS range for the year (midpoint), else the last full year's ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    dgs = [g for g in facts["display_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s earnings from operations EPS range ${money(lo)}-{money(hi)}, midpoint"
        eps_label = f"{fy_e}: EPS from operations guide, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = (f"{fy_e}: no EPS guide for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} "
                     f"({BASIS_WORDS.get(h['eps_basis'][str(last_fy)], 'GAAP')}) stands")
        guide_ids = []
    # (PCG 2018-2021) the GAAP range, where the year's non-GAAP core range excludes a recurring item; a loss midpoint gives no field
    ggs = [g for g in facts.get("gaap_guides", []) if g["published"] <= as_of and g["fy"] == cur_fy]
    cgs = [g for g in facts.get("core_guides", []) if g["published"] <= as_of and g["fy"] == cur_fy]
    gg = None
    if ggs and not eg:
        lo, hi = ggs[-1]["eps_guide"]
        mid = round((lo + hi) / 2, 3)
        dl = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
        rng = f"{dl(lo)} to {dl(hi)}"
        if mid > 0:
            gg = ggs[-1]
            eps_now = mid
            how = f"the {gg['doc']}'s GAAP EPS range {rng}, midpoint"
            eps_label = f"{fy_e}: GAAP EPS guide, {how} = ${money(eps_now)} ({gg['why']})"
        else:
            eps_label += (f" (the {ggs[-1]['doc']}'s GAAP EPS range {rng} has a loss midpoint, which has no P/E, so it gives no field; "
                          f"{ggs[-1]['why']})")
        guide_ids.append(ggs[-1]["source"])
    # (PCG 2014-2017) a release that gives no range for the year says so in words ('not at this time providing guidance'): text only
    gws = [g for g in facts.get("guide_words", []) if g["published"] <= as_of and g["fy"] == cur_fy]
    if gws and not eg and not ggs:
        eps_label += f" (the {gws[-1]['doc']}: '{gws[-1]['quote']}')"
        guide_ids.append(gws[-1]["source"])
    if cgs:       # (PCG 2018-2021) the non-GAAP core range: shown only
        eps_label += (f"; the {cgs[-1]['doc']}'s non-GAAP core ${money(cgs[-1]['eps_guide'][0])}-{money(cgs[-1]['eps_guide'][1])} is "
                      f"{cgs[-1]['basis_note']}, so it is shown only")
        guide_ids.append(cgs[-1]["source"])
    if dgs:       # the GAAP ranges, with the estimated items impacting comparability: shown only
        dg = dgs[-1]
        eps_label += (f"; the {dg['doc']}'s ${money(dg['eps_guide'][0])}-{money(dg['eps_guide'][1])} is {dg['basis_note']}, so it is "
                      "shown only")
        guide_ids.append(dg["source"])
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported); "
                  + (f"EPS from operations ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" if eg else
                     f"GAAP EPS ${money(eps_now)} from the {gg['doc']}: '{gg['quote']}'" if gg else
                     f"no EPS guide in a field for the year (the {ggs[-1]['doc']}: '{ggs[-1]['quote']}', a loss midpoint)" if ggs else
                     "no EPS guide for the year" + (f" (the {gws[-1]['doc']}: '{gws[-1]['quote']}')" if gws else ""))
                  + (f"; shown only: '{dgs[-1]['quote']}' ({dgs[-1]['doc']}, {dgs[-1]['basis_note']})" if dgs else "")
                  + (f"; shown only: '{cgs[-1]['quote']}' ({cgs[-1]['doc']}, {cgs[-1]['basis_note']})" if cgs else ""))
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared quarterly rate ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: PCG ──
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
    # the window: up to ten years, from the start of FY2001 (FY2000, a loss, took the years before it)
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for an electric and gas utility on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (PCG 2014-2017) ECOMMERCE, STREAMING and ENERGY_TRANSITION join from 2015, each read on the vintage 10-K's own words (theme_reads)
    # (PCG 2018-2021) EV (2020-01-01) and CRYPTO (2020-10-21) join, each read on the vintage 10-K's own words
    # (PCG 2022-2026) GENAI (2022-11-30) and GLP1 (2023-08-08) join, each read on the vintage 10-K's own words
    order = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
    assert [k for _, k, _ in live] in [order[:n] for n in range(1, 10)], (as_of, "a live theme needs its scope reading for PCG first", live)
    assert len(live) <= 2 or "theme_reads" in h, (as_of, "a theme live from 2015 needs the vintage's reading")
    assert len(live) <= 5 or all(k in h["theme_reads"] for _, k, _ in live if k != "OFFSHORE"), (as_of, "a theme live from 2020 needs the vintage's reading")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for an electric and natural gas utility holding company on this date; none has dated evidence"
    key_tail = ("the Utility's rate-regulated earnings on its rate base carry almost\n"
                "  all of it; the bear needs the rate cases to give way.")
    why = h["why"]
    if "theme_reads" in h:   # (PCG 2014-2017) each live theme with its registered scope and the vintage 10-K's own words on it
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        reads = "; ".join(f"{k}: {h['theme_reads'][k]}" for _, k, _ in live if k in h["theme_reads"])
        why += (f"; no disruption theme in the registry is live for an electric and natural gas utility holding company on this date (of "
                f"the live themes, {scopes}: none names utilities; {reads}), so the watch list is empty")
        theme_summary = ("no theme in the registry is live for an electric and natural gas utility holding company on this date (each live "
                         "theme's scope names other businesses, and the 10-K's words give none a reading for the Utility); none has dated "
                         "evidence")
    elif len(live) > 1:   # (PCG 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the UNH, CB, NEE, OKE, WMB and
        # EIX wording); no PG&E Corporation 10-K of FY2009-FY2012 contains the word cloud (the generator asserts it), so CLOUD is out of scope
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for an electric and natural gas utility holding company on this date (of "
                f"the live themes, {scopes}: none names utilities, and {h['theme_quotes']['CLOUD_absent']}), so the watch list is empty")
        theme_summary = ("no theme in the registry is live for an electric and natural gas utility holding company on this date (CLOUD and "
                         "OFFSHORE are scoped to IT); none has dated evidence")
    notes = []
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS from operations ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — GAAP EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if gg else
            # (PCG 2022-2026) a year guided on the non-GAAP core basis only ('unable to provide GAAP guidance')
            f"(3) The {fy_now} outlook — no GAAP EPS guide for the year: PG&E Corporation guides non-GAAP core EPS only (shown), not "
            "revenue or a margin" if cgs and not ggs else
            f"(3) The {fy_now} outlook — no EPS guide for the year in scope: PG&E Corporation guides EPS from operations, not revenue or a margin")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]]
           + [x for p in prints + [public[i - 1]] for x in p.get("figures_sources", [])] + guide_ids
           + [dividend_src, listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct",
                   "util_pct", "elec_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    basis_note = ", ".join(f"{y} {BASIS_WORDS.get(b, 'GAAP')}" for y, b in sorted(h["eps_basis"].items()))
    gaap_note = ", ".join(f"{y} ${v:.2f}" if v >= 0 else f"{y} $({-v:.2f})" for y, v in sorted(h["eps_gaap"].items()))
    activity = (f"Activity: {latest['sales_note']}; {latest['util_note']}; {latest['elec_note']}; {latest['margin_note']}; "
                f"{latest['div_note']}; EPS {latest['eps_note']}"
                + (f" ({latest['figures_source']})" if latest.get("figures_source") else ""))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    bp_txt = f"{latest['opm_bp']:+.0f}"
    if re.fullmatch(r"\+(19|20)\d\d", bp_txt) and bp_txt[1:] > as_of[:4]:     # +2095bp would read as a later year
        bp_txt = f"{latest['opm_bp']:+,.0f}"
    util_txt = f"{latest['util_pct']:+.1f}%" if latest["util_pct"] is not None else "n/r (not reported from Q1 2013)"
    franchise_q = (f"{latest['quarter'].split()[0]} Utility earnings from operations {util_txt}, operating margin "
                   f"{latest['opm']:.2f}% ({bp_txt}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    # (PCG 2018-2021) the EPS signal's name follows the latest print's basis; a GAAP print takes the GAAP-worded engine (pcg2)
    lb = latest.get("eps_basis", "EFO")
    margin_name = {"EFO": h["margin_signal_name"], "CORE": "EPS growth (non-GAAP core)", "GAAP": "EPS growth (GAAP)"}[lb]
    if lb == "GAAP":
        engine = engine2(engine)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_pcg.py from retro/facts/PCG.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); electric and natural gas "
               "utility signals with PG&E Corporation's rule-T thresholds")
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]} ({basis_note}; GAAP diluted from continuing operations: {gaap_note})
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(margin_name)}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's Utility earnings growth (from operations)
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # the latest quarter's weighted average shares ({latest["shares_note"]}), bn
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/PCG)")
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
