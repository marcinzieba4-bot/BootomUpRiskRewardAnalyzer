#!/usr/bin/env python3
"""
Build SHEL retrospective models from the dated fact sheet (retro/facts/SHEL.json).

SHEL is the series key (the folder, TICKER and Yahoo's symbol for the whole history). In 2008-2021 the company is Royal Dutch Shell plc and
the US line its Class A ADR, NYSE: RDS.A; each model prints the name and symbol its own annual report gives (LISTED_SYMBOL). In January 2022 the
company becomes Shell plc and its two lines of shares one: a changed name ('company_names') counts from its filing, a changed listing ('listings')
from its effective date once published, each until an annual report carries it (the CB and SPGI encoding).

The sibling of build_cvx.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with this
company's signals (retro/templates/shel_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, outlooks and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (US dollars, as traded: Yahoo's series runs through the Royal Dutch
     New York shares, exchanged one for one for Class A ADRs in 2005, and books no factor after 1997),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Share basis: one ADR is two ordinary shares ('ads_ratio' in the fact sheet, where every per-share fact is already on the ADR).
The fiscal year is the calendar year. No filing of 2007-2026 gives group earnings, revenue or margin guidance in numbers, so the no-guide rules of
method r2 apply on every date (retro/README.md, "SHEL"):
  - current-FY EPS: the last full year's EPS stands (the rollover rule),
  - forward revenue growth: the latest quarter's revenue growth, as reported,
  - guided margin step: none; the margin signal uses the latest quarter's change in pre-tax margin.
Each annual report's production outlook for its next year is shown and feeds nothing (method r2 has no volume input).
From the Q4 2009 release a year beyond ten drops the earliest: the history holds the ten fiscal years to the latest one (the IBE, HON, UPS,
WM and TMO rule; no date of 2008-2009 holds more). Company matters (deals and charges, 'company_matters') are text only: from the first
filing that states them until the next annual report, the latest statement of each (the CVX encoding). From CLOUD's live date (2012-10-30)
the durability 'why' states that theme's registered scope and that this company's filings do not use the word; it is on no list. The builder
stops at the next theme it has no reading for: ECOMMERCE (2015-01-01) and STREAMING (2015-08-04) are read like CLOUD, on the words of the report in
force ('theme_words'); ENERGY_TRANSITION (2015-12-12) names oil, gas and refining, so the report's own climate risk factor ('events') puts it on
the watch list, company-acknowledged, no market read (the XOM and CVX encoding). EV (2020-01-01) names fuel retail and each report from FY2018 on names
electric vehicles among the risks to demand, so it joins the watch list (the PSX and MPC encoding); CRYPTO (2020-10-21) is read like CLOUD. The registry's
market evidence on ENERGY_TRANSITION (2020-08-31) names ExxonMobil, not this company, so nothing is re-filed (the CVX, KMI and SO reading). GENAI
(2022-11-30) and GLP1 (2023-08-08) are read like CLOUD (the CVX and PSX reading); a later theme needs a reading.
From the Q1 2024 release the company gives no volumes for Refining & Trading, so oil products sales have no total: the signal is None and scores
BASE (the BKR, NKE and AAPL rule for a figure a company stops publishing), with retro/templates/shel2_engine.py.tmpl.
A correction of a results release ('corrected' in the print: the notice of 2015-01-30 and the 6-K/A of 2015-02-02 on Q4 2014) is laid over the
print from its own date. It is no results release, so it moves no weekly date.
FY2015 is distorted by one-off charges and FY2020 is a loss; neither has a published figure without only the one-offs, so each leaves the history and its
days the window ('eps_excluded').
EPS is reported diluted EPS from continuing operations; the current-cost-of-supplies EPS and the identified items are shown, not used.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with a results release, where it is the
first trading day after it, or its own day when it is the week's last (2025-05-02). Releases count from their own day (the 6-K follows the same day).

Output goes to staging/retrospective/SHEL until the series is added to the archive (--out archive/retrospective/SHEL).

Usage
  python3 retro/build_shel.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SHEL/20*/ --no-index
"""
import argparse
import datetime as dt
import functools
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "SHEL.json")
ENGINE = os.path.join(HERE, "templates", "shel_engine.py.tmpl")
# the same engine for a print whose release gives no total of oil products sales (from Q1 2024): None scores BASE and prints "n/r"
ENGINE_NR = os.path.join(HERE, "templates", "shel2_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SHEL")
SYMBOL = "SHEL"            # the series key and Yahoo's symbol; the models print the listing's own symbol
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"production": (-12, -7, -1, 6), "product_sales": (-18, -8, 2, 20), "revenue": (-42, -10, 21, 42),
                     "chemical_sales": (-15, -7, 1, 13), "pretax_margin": (-960, -460, 40, 260)}
# the guide fields this builder has an encoding for: a production outlook ('production_quote'), display only
GUIDE_KEYS = {"fy", "published", "source", "doc", "production_quote", "note"}
RULE_T_KEYS = {"production": (1, False), "product_sales": (1, False), "revenue": (1, False), "chemical_sales": (1, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t(rt):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        for y, r in rt[k]["raw"].items():              # each annual change re-derived from its raw figures
            x = (round((r[3] / r[1] - r[2] / r[0]) * 10000, 1) if k == "pretax_margin" else round((r[1] / r[0] - 1) * 100, 2))
            assert x == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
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
    pct = lambda a, b: (b / a - 1) * 100
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": r["rev_m"] / 1000, "sales_pct": round(pct(r["rev_prior_m"], r["rev_m"]), 1),
            "pretax_margin": round(m + 0.0, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
            "production_pct": round(pct(r["oe_prior_kbd"], r["oe_kbd"]), 1),
            "product_sales_pct": None if r["pps_kbd"] is None else round(pct(r["pps_prior_kbd"], r["pps_kbd"]), 1),
            "chemical_sales_pct": round(pct(r["chem_prior_kt"], r["chem_kt"]), 1)}
    for k, v in want.items():
        if v is None:                                  # not reported: no figure, no rate
            assert p[k] is None and r["pps_prior_kbd"] is None, (p["quarter"], k)
            continue
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def corrected(p, as_of):
    """The print as corrected by the filings public on AS_OF (the latest correction of each field wins); its release date stays."""
    for c in [c for c in p.get("corrected", []) if c["published"] <= as_of]:
        p = {**p, **{k: v for k, v in c.items() if k not in ("published", "source", "fy_actual")},
             **({"fy_actual": {**p["fy_actual"], **c["fy_actual"]}} if "fy_actual" in c else {}), "extra_sources": p.get("extra_sources", []) + [c["source"]],
             "corrected_by": f", as corrected by {c['source']} of {c['published']}"}
    return p


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    facts = {**facts, "prints": [corrected(p, as_of) for p in facts["prints"]]}
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    assert fx == 1.0, "a split or other factor after AS_OF needs its encoding first (prices on the AS_OF share basis, the UNP rule)"
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
               for v in chart.get("events", {}).get("splits", {}).values()}
    booked = {s["effective"] for s in facts["splits"] if s["effective"] <= as_of}
    assert booked == {d for d in factors if minus_years(as_of, 10) < d <= as_of}, "each factor in the price data needs its split record, and the reverse"
    px = dict(raw)
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    # no filing gives earnings, revenue or margin guidance in numbers; a guide public on AS_OF may carry only encoded fields
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    # on_basis (the shared split helper) divides every Q4 print's full-year EPS; an excluded year has none, so a NaN stands in for it
    # there and None comes back after (the NKE encoding; no split follows an excluded year in the fact sheet)
    held = {p["quarter"] for p in facts["prints"] if "fy_actual" in p and p["fy_actual"]["eps_normalized"] is None}
    facts = {**facts, "prints": [{**p, "fy_actual": {**p["fy_actual"], "eps_normalized": math.nan}} if p["quarter"] in held else p
                                 for p in facts["prints"]]}
    facts, split_ids = on_basis(facts, as_of)      # the 2004 split: EPS of 1997-2002 and diluted shares to 2001
    for p in facts["prints"]:
        if p["quarter"] in held:
            p["fy_actual"]["eps_normalized"] = None
            assert not any(p["published"] < sp["effective"] <= as_of for sp in facts.get("splits", [])), \
                (as_of, "a split after an excluded year: decide how its GAAP figure is restated first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # a name changed since the vintage applies from its publication, a listing from its effective date once published (the CB encoding)
    renames = [n for n in facts["company_names"] if h["published"] < n["published"] <= as_of]
    moved = [x for x in facts.get("listings", []) if h["published"] < x["published"] <= as_of and x["effective"] <= as_of]
    if renames:
        h = {**h, "company": renames[-1]["name"]}
    if moved:
        h = {**h, "exchange": moved[-1]["exchange"], "listed_symbol": moved[-1]["symbol"]}
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it
    # stays in scope after the 10-K that follows it)
    # a year excluded from the EPS history ('eps_excluded': a loss year, or a distorted year, with no positive published figure excluding
    # its one-offs) is still reported (the NKE FY2018 rule)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # CLOUD (live from 2012-10-30) is read as out of scope: its registered scope names no oil and gas producer, and no filing of this company
    # from 2010 to 2013 contains the word cloud (the FCX, MRK and CVX encoding).
    # no disruption theme in taxonomy_eras.json is live for an oil and gas producer on these dates (ENERGY_TRANSITION, which carries oil, gas
    # and refining, starts later): the annual report's climate risk factor stays in the durability 'why' (the PEP obesity rule). A later live
    # theme, an event or a change of name needs its reading decided first.
    live = [k for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of]
    # ECOMMERCE (2015-01-01) and STREAMING (2015-08-04) are read like CLOUD: no oil and gas producer in scope, no such word in the report in force.
    # ENERGY_TRANSITION (2015-12-12) names oil, gas and refining: the report's climate risk factor puts it on the watch list (XOM, CVX)
    # EV (2020-01-01) names fuel retail: the report's words on electric vehicles put it on the watch list (PSX, MPC); CRYPTO (2020-10-21) is read like CLOUD
    # GENAI (2022-11-30) and GLP1 (2023-08-08) are read like CLOUD too: neither scope names an oil and gas producer or fuel retail
    if set(live) - {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}:
        sys.exit(f"{as_of}: live themes {live} need their reading for this company decided first")
    # a report's words on a theme hold until the next report and count from the theme's live date
    events = [e for e in facts["events"] if h["published"] <= e["published"] <= as_of]
    if any(e["kind"] not in ("transition_company_acknowledged", "ev_company_acknowledged") for e in events):
        sys.exit(f"{as_of}: no encoding yet for this kind of event; decide one first")
    themes = retro_tool.load_taxonomy()["themes"]
    events = [e for e in events if themes[e["theme"]]["live_from"] <= as_of]
    evs, events = [e for e in events if e["theme"] == "EV"], [e for e in events if e["theme"] == "ENERGY_TRANSITION"]
    assert bool(events) == ("ENERGY_TRANSITION" in live), (as_of, "ENERGY_TRANSITION's reading needs the report's words")
    assert bool(evs) == ("EV" in live), (as_of, "EV's reading needs the report's words")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        # the 10-K vintage, once out, wins; a year older than its ten stays out
        if a and a["fy"] > max(reported(h)):
            y = str(a["fy"])
            eps_n = {**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})}
            if a["eps_normalized"] is None:           # an excluded year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]},
                         normalization=h["normalization"].replace("; no year is excluded", ""))
            for yy, e in a.get("restates", {}).items():   # an earlier year's company figure, first published in this release (XOM 2021-2023)
                gone_yy = h.get("eps_excluded", {})
                assert yy in eps_n or yy in gone_yy, (p["quarter"], yy, "restates a year outside the history")
                if yy in gone_yy:                     # an excluded year returns once the company's figure for it is no loss (CVX FY2020)
                    assert e > 0, (p["quarter"], yy, "a year returns on a positive figure only")
                    h["eps_excluded"] = {k: x for k, x in gone_yy.items() if k != yy}
                eps_n[yy] = e
            eps_n = dict(sorted(eps_n.items(), key=lambda kv: int(kv[0])))
            h.update(fy_label=a["fy_label"],
                     eps_normalized=eps_n,
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_production_pct=a["production_pct"],
                     prev_fy_production_note=f'{a["production_note"]}',
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # the history holds the ten fiscal years to the latest one: a Q4 print's year beyond ten drops the earliest (the IBE, HON, UPS, WM and
    # TMO rule); no date of 2008-2009 holds more than ten years, so none changes
    while len(reported(h)) > 10:
        y0 = str(min(reported(h)))
        for k in ("eps_normalized", "eps_excluded", "revenue_usd_b", "diluted_shares_m"):
            if k in h:
                h[k] = {y: x for y, x in h[k].items() if y != y0}
        h["extended"] += f" (FY{y0[2:]} leaves: the ten fiscal years to the latest one)"
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope); before the
    # first print in the fact sheet, the vintage names it
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    prev = (public[i - 1]["production_pct"], public[i - 1]["quarter"]) if i > 0 else (h["prev_q_production_pct"], h["prev_q_label"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── no guide in numbers: the last full year's EPS stands, and BASE takes the latest quarter's revenue growth ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    # the latest production outlook for the current year, display only (the UNP volume-guide rule)
    gp = next((g for g in reversed(facts["guides"]) if g["published"] <= as_of and g["fy"] == cur_fy), None)
    if gp:
        guide_text = (f"{fy_now}: no earnings, revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); production "
                      f"outlook ({gp['doc']}): '{gp['production_quote']}' ({gp['note']}; display only: method r2 has no volume input)")
    else:
        guide_text = (f"{fy_now}: no earnings, revenue or margin guide in numbers in the filings so far (BASE takes {latest['quarter']} revenue growth)")
    if latest.get("outlook_quote"):                # from the Q4 2017 release: its outlook for the next quarter, display only
        guide_text += (f"; the {latest['quarter']} release's outlook for {next_q} gives numbers for the segments' operations and the Corporate segment's costs, "
                       f"none for the group's revenue, margin or earnings; among them '{latest['outlook_quote']}' (display only)")
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest declared rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h.get("dividend_published", h["published"]), h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    dividend_s = next(f"{dividend:.{n}f}" for n in (2, 3, 4) if abs(dividend - round(dividend, n)) < 1e-9)   # $0.1665 a share x 2 x 4 is $1.332, $0.3906 is $3.1248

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
    # an excluded year's own days leave the window (the r2 rule's "the window starts after it", for a year that is not the first)
    gone = sorted({fy(d) for d in window} & set(excluded))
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
    key_tail = "Prices,\n  not only volumes, move these earnings."
    theme_summary = "no disruption theme has dated evidence"
    why = h["why"]
    if h.get("why_theme_tail") and not events:     # from the FY2013 vintage the theme clause follows the themes' status on AS_OF
        why += "; no disruption theme is live for an oil and gas producer, so the climate wording stays here"
    if h.get("theme_words"):                       # from the FY2013 vintage: the live themes only, on the words of the report in force
        out_of_scope = [k for k in sorted(live, key=lambda k: themes[k]["live_from"]) if k in h["theme_words"]]
        own = {k: x for k, x in h.get("theme_own_words", {}).items() if k in out_of_scope}   # a word the report uses, but not of the theme (FY2020)
        ws = [h["theme_words"][k] for k in out_of_scope if k not in own]
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{themes[k]['scope']}'" for i, k in enumerate(out_of_scope))
        why += (f"; of the live themes, {scopes}: none names an oil and gas producer, and the {h['theme_doc']} does not contain "
                f"the word{'s' if len(ws) > 1 else ''} " + (", ".join(ws[:-1]) + " or " if len(ws) > 1 else "") + ws[-1]
                + "".join(f" and uses the word {w} {of} ('{q}')" for w, q, of in own.values())
                + ("; GENAI's 'mobility' is the ride itself, not the fuel stations this company calls Mobility" if "GENAI" in out_of_scope else "") + ("" if events else ", so the watch list is empty"))
    elif "CLOUD" in live:                          # out of scope: the reading, text only
        scope = retro_tool.load_taxonomy()["themes"]["CLOUD"]["scope"]
        why += (f"; CLOUD, live from {retro_tool.load_taxonomy()['themes']['CLOUD']['live_from']}, is scoped to '{scope}': it names no oil and gas producer, and the "
                "company's annual reports and results releases since 2010 do not use the word cloud")
    for e in events[-1:]:
        # the factor pair nets to zero and the theme signal stays at 2/4, so only text changes; re-filing needs dated evidence of market pricing
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "transition"
        watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Shell's own {e['doc']} names as a risk factor '{e['heading']}' and says '{e['risk_quote']}' Of its lower-carbon businesses: "
                             f"'{e['offering']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) "
                             "only if dated evidence shows the market pricing decarbonisation of Shell's reserves and refining specifically.")}]
        factors = [(f"Lower-carbon businesses ({e['doc']}): {e['offering_short']}", 0.2, 0.10),
                   (f"Climate rules ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
        sig_name = "Energy transition: net effect on hydrocarbon demand"
        trigger = "Climate rules cut hydrocarbon demand faster than Shell's own lower-carbon businesses grow"
        theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
        why += (f"; ENERGY_TRANSITION is live from {themes[e['theme']]['live_from']} and scoped to '{themes[e['theme']]['scope']}': the climate risk "
                "factor puts it on the watch list, company-acknowledged, with no dated evidence that the market prices it for Shell")
        mp = themes[e["theme"]]["market_pricing_from"]
        if mp <= as_of:                            # the registry's market evidence names ExxonMobil, so Shell is not re-filed (the CVX, KMI and SO reading)
            ev = next(x["event"] for x in themes[e["theme"]]["pit_evidence"] if x["date"] == mp)
            why += (f" (the registry's market evidence, of {mp}, is '{ev}': it does not name Shell; the {e['doc']} says of its own shares what could happen, not "
                    f"that it has: '{e['pricing_words']}')")
    for e in evs[-1:]:                             # EV from 2020-01-01: on the watch list beside the energy transition, no factor of its own
        watch.append({"theme": "EV", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: the theme's scope names fuel retail, and Shell's own {e['doc']} says '{e['retail_quote']}' and, {e.get('ev_lead', 'of its risks')}, '{e['ev_quote']}' "
                                 "Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence shows the market pricing electric vehicles into Shell's fuel sales specifically.")})
        theme_summary = "the energy transition and electric vehicles are live and company-acknowledged; no dated evidence ties the multiple to either"
        why += (f"; EV is live from {themes['EV']['live_from']} and scoped to '{themes['EV']['scope']}': the same report's words on electric vehicles put it on the watch "
                "list, with no dated evidence that the market prices it for Shell")
    # company matters public since the vintage (the r2 scope of events), the latest statement of each, text only
    matters = {}
    for m in [m for m in facts.get("company_matters", []) if h["published"] <= m["published"] <= as_of]:
        matters.pop(m["key"], None)
        matters[m["key"]] = m
    if matters:
        why += "; shown only, no field: " + "; ".join(f"{k}: '{m['quote']}' ({m['doc']})" for k, m in matters.items())
    kind, pit_risk = h["kind"], 2
    cat3 = (f"(3) The {fy_now} production outlook — '{gp['production_quote']}' ({gp['doc']}; display only): no earnings or revenue guide"
            if gp else f"(3) A {fy_now} guide — none in numbers: no filing gives earnings or revenue guidance")
    cat4 = f"(4) {latest.get('capex_name', 'Capital investment')} — {latest['capex_note']} in {latest['quarter']}: the projects the volumes need"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a release counts from its own day; the weekly rule dates its week the next trading day. Only a release on the week's last trading day
    # (Friday 2025-05-02) meets its own day's close, and it must have been public before the open (the ACN, UNP and CVX rule)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + ([dividend_src] if dividend_src else [])
           + ([gp["source"]] if gp else []) + [e["source"] for e in events[-1:]]
           + [n["source"] for n in renames[-1:]] + [x[k] for x in moved[-1:] for k in ("source", "symbol_source")]
           + latest.get("extra_sources", []) + [m["source"] for m in matters.values()] + split_ids)
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "C0", "published": as_of, "title": f"Yahoo Finance daily prices, the {exchange}: {listed} history and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "pretax_margin", "pretax_margin_bp", "production_pct",
                   "product_sales_pct", "chemical_sales_pct", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    # the 2017 releases print the group's production in a table only: the note is then the sheet's own words, not a quotation
    production_words = latest["production_note"] if latest.get("production_own_words") else f"'{latest['production_note']}'"
    volumes = (f"Volumes: oil-equivalent production, oil sands included, {latest['production_pct']:+.1f}% ({production_words}); "
               + ("oil products sales not reported" if latest["product_sales_pct"] is None else f"oil products sales {latest['product_sales_pct']:+.1f}%") + f"; chemicals sales {latest['chemical_sales_pct']:+.1f}%; "
               f"revenue {latest['sales_pct']:+.1f}% as reported ({latest['sales_note']})" + (f"; {latest['eps_note']}" if latest["eps_note"] else ""))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_shel.py from retro/facts/SHEL.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # the series key of the folder, not a listing
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF ({exchange}), as the company's own {"filings give it since the last annual report" if moved else "annual report prints it"}
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); integrated oil and gas signals")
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
CURRENT_PRICE   = {close:.2f}   # USD per ADR, {exchange} close {as_of}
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{"; " + h["split_note"] if h.get("split_note") else ""}
REVENUE_HIST  = {R(rev)}   # revenue net of sales taxes and excise duties, USD bn
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # diluted, millions of ADR equivalents (ordinary shares / 2)
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend_s}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}{latest.get("corrected_by", "")}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_PRODUCTION = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, oil-equivalent production {h['prev_fy_production_pct']:+.1f}% ({h['prev_fy_production_note']}); {latest['quarter'].split()[0]} pre-tax margin {latest['pretax_margin']:.2f}% ({latest['pretax_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"Cash and cash equivalents ${latest['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend_s} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(latest["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    if latest["product_sales_pct"] is None:        # no total of oil products sales in the latest release
        with open(ENGINE_NR, encoding="utf-8") as fh:
            engine = fh.read()
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SHEL)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    # read only: the price data and the theme registry are parsed once a run instead of once a date (the models are the same)
    retro_tool.chart, retro_tool.load_taxonomy = functools.cache(retro_tool.chart), functools.cache(retro_tool.load_taxonomy)
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
