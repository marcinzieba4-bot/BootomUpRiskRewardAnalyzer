#!/usr/bin/env python3
"""
Build CVX retrospective models from the dated fact sheet (retro/facts/CVX.json).

The CVX sibling of build_xom.py: the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, with Chevron's signals (retro/templates/cvx_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, outlooks, interim updates and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis (Chevron last split two
     for one on 2004-09-13, so for every date from then Yahoo's split-adjusted series is the price as traded; the split
     restates the per-share facts published before it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Chevron's fiscal year is the calendar year. No filing of 2007-2026 gives earnings, revenue or margin guidance in numbers, so the
no-guide rules of method r2 apply on every date (retro/README.md, "CVX"):
  - current-FY EPS: the last full year's EPS stands (the rollover rule),
  - forward revenue growth: the latest quarter's revenue growth, as reported (no filing states a currency effect on revenue),
  - guided margin step: none; the margin signal uses the latest quarter's change in pre-tax margin.
Two statements of the company are shown and feed nothing: each 10-K's production outlook for its next year, as a 10-Q later revises it
(a level in barrels a day or a growth range: method r2 has no volume input) and the interim update filed about three weeks before each release, whose words on the
quarter's earnings carry no field ('interim_updates': public the trading day after its after-the-close filing, dropped once the
quarter's release is out).
Revenue is total revenues and other income, the one total the releases and the 10-Ks share. EPS is diluted EPS from continuing
operations before extraordinary items and the cumulative effect of accounting changes, each year from the latest filing that
reports it; the company's earnings per share excluding special items and merger effects replace it where a filing publishes them
(the ACN rule; 1999-2002). A year whose company figure is excluded ('eps_excluded', 'excluded_note') leaves the EPS history and
the P/E window alone with its own days (the NKE FY2018 rule): FY2016, a net loss with no company figure excluding its items, and
FY2020, a loss even on the company's adjusted figure (the XOM FY2020 rule); none before them. The release of 2020-01-31 is the first to
publish full-year earnings per share excluding special items and foreign currency effects: they replace GAAP from that date for the two
years it gives (2019, and 2018 by the print's 'restates', the XOM encoding), never before it; each Q4 release after it does the same for its
year (2021 to 2025). The Q4 2021 release recasts 2020's figure to $0.09, so FY2020 returns to the history from its date (an excluded year 'restates' names comes back).
From 2010 (gen_cvx_2010.py) the durability 'why' also quotes the company's own words on a deal, a disposal, an accident or a
judgment ('company_matters'), text only: from the first filing that states them until the next 10-K, the latest statement of each
matter (the r2 scope of events). From CLOUD's live date (2012-10-30) it names every live theme's registered scope and what the
10-K in force says of cloud (the FCX and MRK 2010-2013 encoding), and from 2015 of e-commerce and streaming. From ENERGY_TRANSITION's
live date (2015-12-12) the greenhouse-gas risk factor of the 10-K in force puts that theme on the watch list ('events', text only: the
XOM 2013-2017 encoding); it stays there after the theme's market-pricing date (2020-08-31), whose evidence names ExxonMobil and not
Chevron (the KMI and SO reading). From FY2017 the 10-Ks use the word cloud of their own computer systems ('theme_own_words'). EV
(2020-01-01) names fuel retail, but no 10-K in force names electric vehicles, so it is not recorded; CRYPTO (2020-10-21) is read like
CLOUD. From the FY2022 10-K electric vehicles are among the climate-policy effects in its demand forecasts ('ev_words'): the risk ENERGY_TRANSITION
already covers, so EV is still not recorded apart (the XOM 2021-2023 reading). GENAI (2022-11-30) and GLP1 (2023-08-08) are read like CLOUD on the
words of the 10-K in force; from FY2023 it speaks of artificial intelligence as a tool of its own operations. The builder refuses a date on which
any other theme is live.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release,
where it is the first trading day after it. Every Chevron release of 2007-2026 came before the open on a Friday, the week's last
trading day, so it meets that day's close (release_time; the AAPL 2011 rule).

Output goes to staging/retrospective/CVX until the series is added to the archive (--out archive/retrospective/CVX).

Usage
  python3 retro/build_cvx.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_cvx.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_cvx.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_cvx.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_cvx.py --weekly 2022-01-01 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/CVX/20*/ --no-index
"""
import argparse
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "CVX.json")
ENGINE = os.path.join(HERE, "templates", "cvx_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "CVX")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"production": (-8, -5, -2, 6), "product_sales": (-16, -9, -1, 7), "revenue": (-74, -28, 17, 39),
                     "refinery": (-15, -9, -2, 6), "pretax_margin": (-1270, -510, 250, 630)}
# the guide fields this builder has an encoding for: a production outlook in numbers ('production_quote'), display only
GUIDE_KEYS = {"fy", "published", "source", "doc", "production_quote", "note"}
RULE_T_KEYS = {"production": (1, False), "product_sales": (1, False), "revenue": (1, False), "refinery": (1, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Chevron's fiscal year n is the calendar year n."""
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
            "product_sales_pct": round(pct(r["pps_prior_kbd"], r["pps_kbd"]), 1),
            "refinery_pct": round(pct(r["ref_prior_kbd"], r["ref_kbd"]), 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart("CVX")
    fx = retro_tool.split_factor(chart, as_of)
    assert fx == 1.0, "a split after 2004-09-13 needs its encoding first (prices on the AS_OF share basis, the UNP rule)"
    off = chart["meta"]["gmtoffset"]
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts["splits"] if s["effective"] <= as_of), "a split's effective date must match the price data"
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
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it
    # stays in scope after the 10-K that follows it)
    # a year excluded from the EPS history ('eps_excluded': a loss year, or a distorted year, with no positive published figure excluding
    # its one-offs) is still reported (the NKE FY2018 rule)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for an oil and gas producer to 2015-12-11 (ENERGY_TRANSITION, which carries
    # oil, gas and refining, is live from 2015-12-12); until then the 10-K's greenhouse-gas risk factor stays in the durability 'why' (the
    # PEP obesity rule)
    # CLOUD (live from 2012-10-30) is read as out of scope: its registered scope names no oil and gas producer, and no Chevron 10-K,
    # 10-Q or release of 2010-2013 contains the word cloud
    # ECOMMERCE (2015-01-01) and STREAMING (2015-08-04) are read the same way (no oil and gas producer in scope, no such word in the 10-K in
    # force). ENERGY_TRANSITION (2015-12-12) names oil, gas and refining: the 10-K's own greenhouse-gas risk factor puts it on the watch
    # list, company-acknowledged, no market read (the XOM 2013-2017 encoding)
    # EV (2020-01-01) names fuel retail, a part of Chevron's Downstream, but no 10-K in force names electric vehicles: not recorded (the XOM
    # 2021-2023 and F 2018-2020 readings). CRYPTO (2020-10-21) names no oil and gas producer, nor do GENAI (2022-11-30) and GLP1 (2023-08-08)
    themes = retro_tool.load_taxonomy()["themes"]
    live = sorted((t["live_from"], k, t["scope"]) for k, t in themes.items() if t["live_from"] <= as_of)
    if {k for _, k, _ in live} - {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}:
        sys.exit(f"{as_of}: live themes {[k for _, k, _ in live]} need their reading for Chevron decided first")
    # a 10-K's words on a theme hold until the next 10-K and count from the theme's live date
    events = [e for e in facts["events"] if h["published"] <= e["published"] <= as_of]
    if any(e["kind"] != "transition_company_acknowledged" for e in events) or [n for n in facts["company_names"] if n["published"] <= as_of]:
        sys.exit(f"{as_of}: the CVX builder has no encoding for this kind of event or a change of company name; decide one first")
    events = [e for e in events if themes[e["theme"]]["live_from"] <= as_of]
    assert bool(events) == ("ENERGY_TRANSITION" in {k for _, k, _ in live}), (as_of, "ENERGY_TRANSITION's reading needs the 10-K's words")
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
    # the interim update on the quarter not yet released, the company's words only (no field)
    iu = next((u for u in reversed(facts["interim_updates"]) if latest["published"] < u["published"] <= as_of), None)
    words = f"; its interim update for {iu['quarter']}, in words: '{iu['quote']}' (no field)" if iu else ""
    # the latest production outlook for the current year, display only (the UNP volume-guide rule)
    gp = next((g for g in reversed(facts["guides"]) if g["published"] <= as_of and g["fy"] == cur_fy), None)
    if gp:
        guide_text = (f"{fy_now}: no earnings, revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); production "
                      f"outlook ({gp['doc']}): '{gp['production_quote']}' ({gp['note']}; display only: method r2 has no volume input)" + words)
    else:
        guide_text = (f"{fy_now}: no guide in numbers in any filing yet (BASE takes {latest['quarter']} revenue growth)" + words)
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest declared rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h.get("dividend_published", h["published"]), h["dividend_annual"], h["dividend_note"], None))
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
    key_tail = ("Prices drive earnings, by the company's own account; the bear needs crude oil\n"
                "  and gas realizations to fall, not only volumes.")
    theme_summary = "no disruption theme has dated evidence"
    why = h["why"]
    if h.get("why_theme_tail") and not events:     # from the FY2013 vintage the theme clause follows the theme's status on AS_OF
        why += "; no disruption theme is live for an oil and gas producer, so the greenhouse-gas wording stays here"
    if len(live) > 1:                              # from CLOUD's 2012-10-30: every live theme with its registered scope
        out_of_scope = [(k, sc) for _, k, sc in live if k not in ("ENERGY_TRANSITION", "EV")]
        if h.get("theme_words"):                   # from the FY2013 vintage: the words of the live themes only
            own = h.get("theme_own_words", {})     # from the FY2017 10-K: a word it uses of its own business only
            ws = [h["theme_words"][k] for k, _ in out_of_scope if k != "OFFSHORE" and k not in own]
            tenk = "the last 10-K" if h["extended"] else f"the FY20{h['fy_label'][2:]} 10-K"
            words_say = f"{tenk} does not contain the word{'s' if len(ws) > 1 else ''} " + (", ".join(ws[:-1]) + " or " if len(ws) > 1 else "") + ws[-1]
            live_own = [own[k] for k, _ in out_of_scope if k in own]     # [word, its words] or [word, its words, what it speaks of] (2022-2026)
            words_say += "".join(f" and uses the word{'s' if ' ' in w else ''} {w} {of[0] if of else 'only of its own computer systems'} ('{q}')" for w, q, *of in live_own)
        else:
            assert h.get("cloud_words") and len(out_of_scope) == 2, (as_of, "a theme's reading states what the vintage's 10-K says of it")
            words_say = h["cloud_words"]
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (k, sc) in enumerate(out_of_scope))
        why += (f"; of the live themes, {scopes}: none names an oil and gas producer, and {words_say}"
                + ("" if events else ", so the watch list is empty"))
        for sc in [sc for _, k, sc in live if k == "EV"]:
            if h.get("ev_words"):                  # from the FY2022 10-K
                why += (f"; EV is scoped to '{sc}', and Chevron sells fuel at retail ('{h['fuel_retail_words']}'), but {tenk} names electric vehicles only among "
                        f"the effects its long-range price and demand forecasts reflect ('{h['ev_words']}'), so EV is not recorded apart: that demand risk is what "
                        "ENERGY_TRANSITION already covers")
                continue
            why += (f"; EV is scoped to '{sc}', and Chevron sells fuel at retail ('{h['fuel_retail_words']}'), but {tenk} does not contain the words "
                    "electric vehicle, so EV is not recorded: what the 10-K says of demand for its fuels is under ENERGY_TRANSITION")
    for e in events[-1:]:
        # the factor pair nets to zero and the theme signal stays at 2/4, so only text changes; re-filing needs dated evidence of market pricing
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "transition"
        says = f"names as a risk factor '{e['heading']}'" + (f" and says '{e['risk_quote']}'" if e["risk_quote"] != e["heading"] else ".")
        watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Chevron's own {e['doc']} {says} Of its lower-carbon businesses: '{e['offering']}' The stock trades at "
                             f"{close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated "
                             "evidence shows the market pricing decarbonisation of Chevron's reserves and refining specifically.")}]
        factors = [(f"Lower-carbon businesses ({e['doc']}): {e['offering_short']}", 0.2, 0.10),
                   (f"Greenhouse-gas rules ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
        sig_name = "Energy transition: net effect on hydrocarbon demand"
        trigger = "Greenhouse-gas rules cut hydrocarbon demand faster than Chevron's own lower-carbon businesses grow"
        theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
        assert h.get("why_theme_tail"), (as_of, "this vintage's text states that no theme is live")
        why += (f"; ENERGY_TRANSITION is live from {themes[e['theme']]['live_from']} and scoped to '{themes[e['theme']]['scope']}': the greenhouse-gas risk "
                "factor puts it on the watch list, company-acknowledged, with no dated evidence that the market prices it for Chevron")
        # from the theme's market-pricing date: the registry's evidence names ExxonMobil, so Chevron is not re-filed (the KMI and SO reading)
        mp = themes[e["theme"]]["market_pricing_from"]
        if mp <= as_of:
            ev = next(x["event"] for x in themes[e["theme"]]["pit_evidence"] if x["date"] == mp)
            why += f" (the registry's market evidence, of {mp}, is '{ev}': it does not name Chevron)"
    # company matters public since the vintage (the r2 scope of events), the latest statement of each, text only
    matters = {}
    for m in [m for m in facts.get("company_matters", []) if h["published"] <= m["published"] <= as_of]:
        matters.pop(m["key"], None)
        matters[m["key"]] = m
    if matters:
        why += "; shown only, no field: " + "; ".join(f"{k}: '{m['quote']}' ({m['doc']})" for k, m in matters.items())
    kind, pit_risk = "CYCLICAL", 2
    cat3 = (f"(3) The {fy_now} production outlook — '{gp['production_quote']}' ({gp['doc']}; display only): no earnings or revenue guide"
            if gp else f"(3) A {fy_now} guide — none in numbers yet: no filing gives earnings or revenue guidance")
    cat4 = f"(4) {latest.get('capex_name', 'Capital and exploratory expenditures')} — {latest['capex_note']} in {latest['quarter']}: the projects the volumes need"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before the open (the week's last trading day)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + ([dividend_src] if dividend_src else [])
           + ([gp["source"]] if gp else []) + ([iu["source"]] if iu else [])
           + [m["source"] for m in matters.values()] + split_ids + [e["id"] for e in events])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "C0", "published": as_of, "title": "Yahoo Finance daily prices, CVX and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/CVX/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "pretax_margin", "pretax_margin_bp", "production_pct",
                   "product_sales_pct", "refinery_pct", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    volumes = (f"Volumes: oil-equivalent production {latest['production_pct']:+.1f}% ('{latest['production_note']}'); "
               f"refined product sales {latest['product_sales_pct']:+.1f}%; refinery crude input {latest['refinery_pct']:+.1f}%; "
               f"revenue {latest['sales_pct']:+.1f}% as reported ({latest['sales_note']})" + (f"; {latest['eps_note']}" if latest["eps_note"] else ""))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
CVX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: CVX)  ·  {h["business_line"]}
Generated by retro/build_cvx.py from retro/facts/CVX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "CVX"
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
    "evidence": {R([e["id"] for e in events])},
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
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
REVENUE_HIST  = {R(rev)}   # total revenues and other income, USD bn
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # diluted, millions, on the AS_OF share basis
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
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
BALANCE_TEXT    = {R(f"Cash and cash equivalents ${latest['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/CVX)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("CVX"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
