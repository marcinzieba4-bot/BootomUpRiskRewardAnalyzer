#!/usr/bin/env python3
"""
Build ENI retrospective models from the dated fact sheet (retro/facts/ENI.json).

Eni S.p.A. (Borsa Italiana: ENI, euros; Yahoo ENI.MI): the CVX builder's integrated-oil rules (retro method r2) on Milan trading
days (the SNW, IBE and BMW reading of a European listing). For each as-of date the builder
  1. selects only the history vintage, prints, production outlooks and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/eni_engine.py.tmpl), which derives every
     scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "ENI"):
  - EPS is reported net profit per share, basic and diluted. The company's adjusted net profit leaves out special items and also the
    inventory holding gains and losses, which recur every year: shown, never used (the PFE, MRK and SNW rule),
  - the history is the ten fiscal years to the latest one, a Q4 release's year included (the IBE rule), across the change from Italian
    GAAP (to 2003) to IFRS (from 2004), as published (the BAS, NOV, SGO and OR reading),
  - current-FY EPS: no document guides it, so the last full year's stands (the rollover rule),
  - forward revenue growth: no sales guide, so the latest quarter's growth in net sales as reported (no document states a currency
    effect on sales; the XOM and CVX rule),
  - guided margin step: none; the margin signal takes the latest quarter's change in the pre-tax margin,
  - the production outlook is shown and feeds nothing (method r2 has no volume input),
  - the dividend is the latest full-year dividend proposed; an interim dividend is a part of a year's and is not used.
From 2010 (gen_eni_2010.py):
  - the statements the Board approves in March change a year the Q4 release gave, before the 20-F does ('recasts', the MSFT recast rule),
  - from the first Eni document that prints Snam as a discontinued operation, sales, margins and EPS are those of continuing operations (the
    UNP, LOW and COP rule): the prints from the Q2 2012 release, FY2011 from the interim report, 2008-2012 from the 20-F for FY2012,
  - company matters (a disposal, a stoppage, a buyback program) are quoted in the durability 'why', text only ('company_matters'), from the
    first document that states them until the next 20-F, the latest statement of each (the CVX encoding),
  - CLOUD (live from 2012-10-30) is out of scope: its registered scope names no oil and gas producer, and no Eni document used says the word.
From 2014 (gen_eni_2014.py):
  - a year that is a loss, or whose one-offs exceed its profit, with no published figure excluding only them is excluded ('eps_excluded',
    'excluded_note'; the NKE FY2018, XOM FY2020 and CVX FY2016 encoding): it leaves the EPS history and its own days leave the P/E window, its sales,
    shares and margin stay, and the last year in the history stands. The generator tests each year on the figures of each filing that reports it
    and lists its items (the DVN, WFC, D and ABT reading), so FY2014 is out from its Q4 release and back from the 20-F for FY2016,
  - ECOMMERCE (2015-01-01) and STREAMING (2015-08-04) are out of scope like CLOUD; ENERGY_TRANSITION (2015-12-12) names oil and gas reserves and
    refining, so the 20-F's own risk factor puts it on the watch list, company-acknowledged, with no market read (the COP encoding: text only).
From 2018 (gen_eni_2018.py):
  - FY2019 (special items above the profit) and FY2020 (a loss with and without them) are excluded like FY2015 and FY2016, so FY2018 stands,
  - refining throughputs in Q1 and Q2 2020 are the releases' own comparison without the 20% of ADNOC Refining acquired in 2019 (the production rows' rule),
  - from 2020 a release that states the year's own dividend sets the rate (the r2 rule); a plan's intention for a year not ended still does not,
  - EV (2020-01-01) names fuel retail, and the 20-F's own risk factor names electric vehicles, so it goes on the watch list, company-acknowledged,
    with no market read (the PSX reading); CRYPTO (2020-10-21) is out of scope; from a theme's market-pricing date the text says whom its registered
    evidence names; the word cloud, in the 20-Fs from FY2017, is of the company's own computer systems ('cloud_quote').
From 2022 (gen_eni_2022.py):
  - the shareholders' meeting of each May resolves the whole year's dividend and its four payments, so the rate changes with that resolution, from
    the next trading day; an extraordinary dividend is quoted and is no part of the rate,
  - from the Q1 2026 release Plenitude is a discontinued operation: sales, margin and EPS of the quarter are those of continuing operations (the Snam
    encoding); no document restates FY2025, so its EPS stands with Plenitude,
  - GENAI (2022-11-30) and GLP1 (2023-08-08) are out of scope: neither registered scope names an oil and gas producer,
  - where the excluded years leave no two-year run (2023-02-24 to 2024-02-09), XBULL is BULL's rate (the bounds rule; eni2_engine.py.tmpl),
  - an excluded year older than the ten leaves them like any other (FY2015 with the FY2025 history), and its sentence with it.
A release counts from its own dateline, not from the 6-K that collects it weeks later. One made on the last trading day of a week
meets that day's close only on the company's own evidence of the hour ('release_time').

Output goes to staging/retrospective/ENI until the series is added to the archive (--out archive/retrospective/ENI).

Usage
  python3 retro/build_eni.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_eni.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_eni.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_eni.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_eni.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ENI/20*/ --no-index
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "ENI.json")
ENGINE = os.path.join(HERE, "templates", "eni_engine.py.tmpl")
ENGINE2 = os.path.join(HERE, "templates", "eni2_engine.py.tmpl")      # a history with no two-year run (from the Q4 2022 release to the Q4 2023 one)
OUT = os.path.join(ROOT, "staging", "retrospective", "ENI")
SYMBOL = "ENI.MI"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# the one factor Yahoo lists: the grouping of two shares into one on 2001-06-18; the fact sheet's documents already restate for it
YAHOO_FACTORS = {"2001-06-18": 0.5}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"production": (-3, 2, 6, 15), "gas": (0, 2, 4, 14), "revenue": (-29, -10, 9, 55),
                     "refining": (-10, -6, -2, 10), "pretax_margin": (-630, -280, 70, 470)}
RULE_T_KEYS = {"production": (1, False), "gas": (1, False), "revenue": (1, False), "refining": (1, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "production_quote"}      # a production outlook, display only


def no_run_engine(engine):
    """The bounds rule of method r2 ("No two-year run: XBULL is BULL's rate"; the BSX, PPG and JNJ encoding): the excluded years leave 2013, 2014, 2017,
    2018, 2021 and 2022, no two of them two years apart. Every other line is the engine's own, so the earlier dates keep theirs; an edited copy (a
    sensitivity's) is transformed the same way, and templates/eni2_engine.py.tmpl must equal no_run_engine(ENGINE)."""
    for a, b in (('''    "XBULL": max(_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[2:] if y - 2 in EPS_NORM),   # best 2-yr run of the history
''', '''    "XBULL": -math.inf,                                                 # no 2-yr run in the history (method r2, the bounds rule): BULL's rate, below
'''), ("(best 2-yr run {_SPAN})", "(no 2-yr run in {_SPAN}: BULL's rate)")):
        assert engine.count(a) == 1, a
        engine = engine.replace(a, b)
    return engine


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            x = round((r[3] / r[1] - r[2] / r[0]) * 10000, 1) if k == "pretax_margin" else round((r[1] / r[0] - 1) * 100, 2)
            assert x == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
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
    """Re-derive a print's growth rates and margin from its raw published figures (they must match the fact sheet)."""
    r = p["raw"]
    pct = lambda a, b: round((b / a - 1) * 100, 1)
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": r["rev_m"] / 1000, "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "pretax_margin": round(m, 2),
            "pretax_margin_bp": round((m - m0) * 100, 1), "production_pct": pct(r["oe_prior_kbd"], r["oe_kbd"]),
            "gas_pct": pct(r["gas_prior_bcm"], r["gas_bcm"]), "refining_pct": pct(r["ref_prior_mt"], r["ref_mt"])}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def check_price_basis(facts, raw, as_of):
    """The closes used must give each full year's highest and lowest reference price as the 20-Fs public on AS_OF print them."""
    pb = facts["price_basis"]
    for y, (hi, lo) in pb["yearly_high_low"].items():
        if facts["sources"][pb["sources"][y]]["published"] <= as_of:
            c = [v[2] for d, v in raw.items() if d[:4] == y]
            tol = 0.003 if y >= "2002" else 0.0125
            assert abs(max(c) / hi - 1) < tol and abs(min(c) / lo - 1) < tol, (y, "the ENI.MI closes are not as traded")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Milan trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
               for v in chart.get("events", {}).get("splits", {}).values()}
    assert factors == YAHOO_FACTORS, (as_of, "the price series' factors differ from the encoded one", factors)
    assert retro_tool.split_factor(chart, as_of) == 1.0, (as_of, "a date before the grouping of 2001 needs its encoding first")
    px = dict(raw)
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    for k in ("events", "splits", "company_names"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the ENI builder has no encoding for {k} yet; decide one first")
    # OFFSHORE, scoped to IT services, CLOUD (from 2012-10-30), ECOMMERCE and STREAMING are out of scope; ENERGY_TRANSITION is on the watch list,
    # and so is EV (from 2020-01-01); CRYPTO (from 2020-10-21), GENAI (from 2022-11-30) and GLP1 (from 2023-08-08) are out of scope
    themes = retro_tool.load_taxonomy()["themes"]
    live = sorted((k for k, t in themes.items() if t["live_from"] <= as_of), key=lambda k: themes[k]["live_from"])
    if set(live) - {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}:
        sys.exit(f"{as_of}: live themes {live} need their reading for Eni decided first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}     # an excluded year is still reported
    vintage_fy = max(reported(h))
    first_fy = max(reported(h)) + 1
    # prints that report a fiscal year after the history (a Q4 print counts for the next year, so it stays in scope after the 20-F)
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 20-F
    h["extended"] = ""
    # and a later document that changes such a year, or the year of the 20-F, counts from its own date ('recasts')
    recasts = [r for r in facts.get("recasts", []) if h["published"] < r["published"] <= as_of]
    for p in sorted(prints + recasts, key=lambda x: x["published"]):
        if p in recasts:
            y = str(p["fy"])
            assert p["fy"] == max(reported(h)), (as_of, p["source"], "a recast of another year than the latest needs its encoding first")
            if p["eps_normalized"] is None:         # an excluded year restated: its note changes, its EPS stays out
                assert y in h["eps_excluded"], (as_of, p["source"], "a recast excludes a year the history holds")
                h["eps_excluded"] = {**h["eps_excluded"], y: p["excluded_note"]}
            else:
                assert y in h["eps_normalized"], (as_of, p["source"], "a recast returns an excluded year")
            h.update(eps_normalized={**h["eps_normalized"], **({y: p["eps_normalized"]} if p["eps_normalized"] is not None else {})}, revenue_eur_b={**h["revenue_eur_b"], y: p["revenue_eur_b"]},
                     normalization=f'{h["normalization"]}; {p["normalization_note"]}', eps_basis=p["eps_basis"],
                     prev_fy_pretax_margin=p["pretax_margin"], prev_fy_pretax_margin_note=p["pretax_margin_note"], tax_rate=p["tax_rate"],
                     tax_note=f'{p["tax_note"]}', extended=f'{h["extended"]}, FY{y[2:]} restated in {p["source"]} ({p["published"]})')
            continue
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):           # the 20-F, once out, wins; a year older than its ten stays out
            y = str(a["fy"])
            if a["eps_normalized"] is None:        # an excluded year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]}, normalization=h["normalization"].replace("; no year is excluded", ""))
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_production_pct=a["production_pct"],
                     prev_fy_production_note=a["production_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})', eps_basis=a.get("eps_basis", ""))
            for yy, x in a.get("restates", {}).items():        # the year before on the same basis, in the same release
                assert int(yy) in reported(h), (p["quarter"], yy, "restates a year outside the history")
                for k, z in x.items():
                    if k == "excluded_note":
                        h["eps_excluded"] = {**h["eps_excluded"], yy: z}
                    else:
                        h[k] = {**h[k], yy: z}
    while len(reported(h)) > 10:                       # the ten fiscal years to the latest one (the IBE rule), an excluded year counted
        y0, gone_too = str(min(reported(h))), ""
        if y0 in h.get("eps_excluded", {}):            # an excluded year: its note and its sentence leave with it
            seg = [z for z in h["normalization"].split("; ") if z.startswith(f"FY{y0[2:]} ") and " is excluded: " in z]
            text = f"{seg[0].split(' is excluded: ')[0]} is excluded: {h['eps_excluded'][y0]}; "
            assert len(seg) == 1 and h["normalization"].count(text) == 1, (as_of, y0, "the sentence on the excluded year is not where it is expected")
            h.update(normalization=h["normalization"].replace(text, ""), eps_excluded={y: v for y, v in h["eps_excluded"].items() if y != y0})
            gone_too = ", an excluded year,"
        for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
            h[k] = {y: v for y, v in h[k].items() if y != y0}
        h["extended"] += f" (FY{y0[2:]}{gone_too} leaves: the ten fiscal years to the latest one)"
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["production_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    if not any(y - 2 in eps_hist for y in eps_hist):
        engine = no_run_engine(engine)
    last_fy = max(eps_hist)                            # the last full year in the history: cur_fy - 1 unless that year is excluded
    cur_fy = max(reported(h)) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (nq == 4)}"

    # ── no guide in numbers: the last full year's EPS stands, and BASE takes the latest quarter's growth in net sales ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s €{money(eps_now)} {h['eps_basis'] + ' ' if h.get('eps_basis') else ''}stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {next_q} sales guide, {latest['quarter']} net sales as reported",
                                        f"{latest['quarter'][:2]} net sales", latest["quarter"])
    gp = next((g for g in reversed(facts["guides"]) if g["published"] <= as_of and g["fy"] == cur_fy), None)
    if gp:
        guide_text = (f"{fy_now}: no earnings, sales or margin guide (BASE takes {latest['quarter']} net sales growth); production "
                      f"outlook ({gp['doc']}): '{gp['production_quote']}' (display only: method r2 has no volume input)")
    else:
        guide_text = f"{fy_now}: no guide yet (BASE takes {latest['quarter']} net sales growth)"
    margin_guided = False                          # no pre-tax margin guide: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest full-year dividend proposed ──
    divs = [(d["published"], d["annual"], d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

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
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))         # an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Prices drive earnings, by the company's own account; the bear needs crude oil\n"
                "  and gas prices to fall, not only volumes.")
    theme_summary = "no disruption theme has dated evidence"
    why = h["why"]
    transition = "ENERGY_TRANSITION" in live
    if h.get("why_theme_tail") and not transition:  # from the 20-F for FY2013 the theme clause follows the theme's status on AS_OF
        why += f"; {h['why_theme_tail']}"
    if h.get("theme_words") and len(live) > 1:     # and the words of every live theme out of scope are read in the 20-F in force and the latest release
        far = [k for k in live if k not in ("ENERGY_TRANSITION", "EV")]
        ws = [h["theme_words"][k] for k in far if k in h["theme_words"]]
        words = f"the word {ws[0]}" if len(ws) == 1 else f"the words {', '.join(ws[:-1])} or {ws[-1]}"
        why += ("; of the live themes, " + " and ".join(f"{k} is scoped to '{themes[k]['scope']}'" for k in far)
                + f": none names an oil and gas producer, and neither its own 20-F for FY{vintage_fy} nor the {latest['quarter']} release contains {words}"
                + ("" if transition else ", so the watch list is empty"))
        if h.get("cloud_uses", 1) > 1:             # the 20-Fs from FY2023 use it five times
            why += f"; that 20-F uses the word cloud of computer systems only, never of a product it sells ('{h['cloud_quote']}')"
        elif h.get("cloud_quote"):                 # the 20-Fs from FY2017 use the word cloud once, in the risk factor on cyber attacks
            why += f"; that 20-F's one use of the word cloud is of the company's own computer systems ('{h['cloud_quote']}')"
        if transition:
            t = h["transition"]
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            stage = "transition"
            watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Eni's own {t['doc']} names as a risk factor '{t['risk_quote']}'" + (f" and says '{t['more']}'" + ("" if t["more"].endswith(".") else ".") if t["more"] else ".")
                                 + f" The stock trades at {close / eps_now:.1f}x {fy_e_s}: {val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated "
                                 "evidence shows the market pricing decarbonisation of Eni's reserves and refining specifically.")}]
            sig_name, trigger = "Energy transition: oil and gas reserves, refining", "Decarbonisation strands oil and gas reserves and refining"
            theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
            why += (f"; ENERGY_TRANSITION is live from {themes['ENERGY_TRANSITION']['live_from']} and scoped to '{themes['ENERGY_TRANSITION']['scope']}': that risk factor puts it "
                    "on the watch list, company-acknowledged, with no dated evidence that the market prices it for Eni")
            # from a theme's registered market-pricing date: whom that evidence names (the CVX, KMI and SO reading)
            def priced(k):
                x = themes[k]["market_pricing_from"]
                if x > as_of:
                    return ""
                ev = [z["event"] for z in themes[k]["pit_evidence"] if z["date"] == x]
                return f" The registered market evidence, of {x}, is '{ev[0]}': it does not name Eni."
            watch[0]["reason"] += priced("ENERGY_TRANSITION")
            if t.get("sector"):
                watch[0]["reason"] += f" The {t['doc']} also explains its own cost of capital by '{t['sector']}': a premium on the whole sector."
            if "EV" in live:
                v = h["ev"]
                watch.append({"theme": "EV", "status": "live, company-acknowledged; no market read",
                              "reason": (f"Live: scoped to '{themes['EV']['scope']}'. Eni had {v['stations']}, and its own {v['doc']} names '{v['risk_quote']}' among its risk factors. Re-file only if "
                                         "dated evidence shows the market pricing the loss of fuel sales to electric vehicles for Eni specifically." + priced("EV"))})
                why += (f"; EV is live from {themes['EV']['live_from']} and scoped to '{themes['EV']['scope']}': the company sells motor fuel and names electric vehicles as a risk, so it is on the watch list too, "
                        "with no dated evidence that the market prices it for Eni")
    elif len(live) > 1:                            # from CLOUD's 2012-10-30: every live theme with its registered scope (the CVX encoding)
        why += ("; of the live themes, " + " and ".join(f"{k} is scoped to '{themes[k]['scope']}'" for k in live)
                + f": none names an oil and gas producer, and neither its own 20-F for FY{vintage_fy} "
                f"nor the {latest['quarter']} release contains the word cloud, so the watch list is empty")
    # company matters public since the 20-F (the r2 scope of events), the latest statement of each, text only
    matters = {}
    for m in [m for m in facts.get("company_matters", []) if h["published"] <= m["published"] <= as_of]:
        matters.pop(m["key"], None)
        matters[m["key"]] = m
    if matters:
        why += "; shown only, no field: " + "; ".join(f"{k}: '{m['quote']}' ({m['doc']})" for k, m in matters.items())
    cat3 = (f"(3) The {fy_now} production outlook — '{gp['production_quote']}' ({gp['doc']}; display only): no earnings or sales guide"
            if gp else f"(3) A {fy_now} outlook — none yet")
    cat4 = f"(4) Capital expenditures — {latest['capex_note']} in {latest['quarter']}: the projects the volumes need"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "public by that day's Milan close" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, no evidence of the hour")
        tag = f"(day of the {same_day[-1]['quarter']} release, public by the close)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + ([dividend_src] if dividend_src else []) + ([gp["source"]] if gp else [])
           + [r["source"] for r in recasts] + [m["source"] for m in matters.values()])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "E0", "published": as_of, "title": "Yahoo Finance daily prices, ENI.MI (Borsa Italiana, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/ENI.MI/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "pretax_margin", "pretax_margin_bp", "production_pct",
                   "gas_pct", "refining_pct", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r = latest["raw"]
    volumes = (f"Volumes: oil-equivalent production {latest['production_pct']:+.1f}% ('{latest['production_note']}'); natural gas sales "
               f"{r['gas_bcm']:.2f} vs {r['gas_prior_bcm']:.2f} billion cubic metres; refining throughputs {r['ref_mt']:.2f} vs {r['ref_prior_mt']:.2f} "
               f"million tonnes{' (' + latest['refining_note'] + ')' if latest.get('refining_note') else ''}; {latest['sales_note']}; {latest['pretax_margin_note']}; {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{latest['quarter']} net sales growth, applied to the year (no {fy_now} sales guide)"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
ENI Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_eni.py from retro/facts/ENI.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "ENI"
YAHOO_SYMBOL = "ENI.MI"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); integrated oil and gas signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # EUR, {exchange} close {as_of}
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
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # net sales from operations, EUR bn
SHARES_HIST   = {R(shares)}   # average shares outstanding, millions, fully diluted where the 20-F prints them so
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_PRODUCTION = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no sales guide: the latest quarter's growth in net sales, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, oil-equivalent production {h['prev_fy_production_pct']:+.1f}% ({h['prev_fy_production_note']}); {latest['quarter'].split()[0]} pre-tax margin {latest['pretax_margin']:.2f}% ({latest['pretax_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and cash equivalents €{h['cash_b']:.2f}B, {h['fcf_label']} free cash flow €{h['fcf_b']:.2f}B, dividend €{dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(f"dividend €{dividend:.2f} a year; {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ENI)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE2, encoding="utf-8") as fh:
        assert fh.read() == no_run_engine(engine), "templates/eni2_engine.py.tmpl must equal no_run_engine(eni_engine.py.tmpl)"
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<46}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
