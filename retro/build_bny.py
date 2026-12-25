#!/usr/bin/env python3
"""
Build BNY retrospective models from the dated fact sheet (retro/facts/BNY.json).

The BNY sibling of build_usb.py and build_schw.py: the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, with a fee business's signal set and The Bank of New York Mellon Corporation's own rule-T thresholds
(retro/templates/bny_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage and prints whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's BNY series: The Bank of New York Company's stock to
     2007-06-29, the merged company's since; Yahoo divides the earlier closes by the merger's exchange ratio, 0.9434, so prices and EPS are
     on the merged company's share; proved against 199 printed prices by the generator),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "BNY"; decided before any BNY model was built
or scored):
  - revenue: total revenue, fee and other revenue plus net interest revenue, securities gains and losses in, as reported; the merger with
    Mellon Financial Corporation (2007-07-01) in as published, never pro forma (the WFC and PFE rule);
  - EPS: diluted EPS from continuing operations before extraordinary items, each year from the latest 10-K that reports it, at the company's
    figure where that filing prints one without merger and integration costs alone (the ACN rule); The Bank of New York Company's figures
    are divided by the exchange ratio; a Q4 release's full year is the release's own figure without its one-off items, until the 10-K;
  - current-FY EPS: no filing of the period gives an EPS guide, so the last full year in the history stands (the rollover rule);
  - forward revenue growth: no filing guides revenue in numbers, so the latest quarter's revenue growth stands in (the UNP rule), with no cap
    (the MS and AIG reading: below -100% the two-year formula squares a negative factor, and the model says so);
  - guided margin step: none; a ratio needs a positive base (the RCL, MS and AIG rule): over negative revenue a margin is n/r and scores BASE;
  - a Q4 release that prints the year before's revenue on a new basis restates it from its own date ('restates_revenue');
  - dividend: the latest declared quarterly rate, each from the first filing that states it ('dividends');
  - the government's preferred stock and warrant and the common stock offering are text ('capital', the latest public).
The kind is DURABLE. No disruption theme in taxonomy_eras.json is live for a custody bank before 2012-10-30: the builder refuses any live
theme it has no reading for, and any guide, event, listing, company name, split or distribution until its encoding is decided.

From 2010 (retro/README.md, "BNY 2010-2013"; no 2008-2009 model changes):
  - revenue holds the income of consolidated investment management funds, a line of its own from Q1 2010, as published;
  - FY2009 is a loss with no company figure without one-off items, so it is excluded, its days out of the P/E window, and FY08's EPS stands
    until the Q4 2010 print (the MU, NEM and C rule);
  - a growth rate against a negative quarter has no value (Q3 2010, and the sequential rate of Q4 2009); where the quarter's year-on-year
    revenue growth has none, BASE takes the same report's year to date ('ytd_sales_pct', the AIG rule);
  - a quarter its own 10-Q restates takes the 10-Q's figures from its date ('restated', the JPM encoding);
  - deals, litigation and tax filings are text ('notices': those since the latest 10-K); CLOUD, live from 2012-10-30, is read on the 10-K in force.

From 2014 (retro/README.md, "BNY 2014-2017"; no 2008-2013 model changes):
  - from FY2013 on the company prints diluted EPS for the year without the items it names, in the Q4 release and the 10-K: those figures stand;
  - a Q4 release the company adjusts itself (Q4 2014, for litigation expense) takes the adjusted figures, the full year's too, from that filing;
  - growth goals over three years ('goals') guide no quarter and no year: named in the texts, never an input;
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on the 10-K in force ('theme_notes'), as CLOUD is: their scopes name no bank.

From 2018 (retro/README.md, "BNY 2018-2021"; no 2008-2017 model changes):
  - an 8-K that first prints the last year's EPS without its one-off items is a vintage from its own day (2018-03-08); notices still count
    from the 10-K ('tenk_published');
  - goals and outlook words end with the report on the year they speak of (a 'goals' entry with 'closed'); a later entry brings its own words;
  - EV is read like the other era themes; CRYPTO, live from 2020-10-21, names banks in its scope: the 10-K's words on cryptocurrencies
    ('crypto_quote') put it on the watch list, with no factor and no market read (the USB encoding), so only text changes.

From 2022 (retro/README.md, "BNY 2022-2026"; no 2008-2021 model changes):
  - the releases print one line of investment services fees, treasury services in, and no line for asset, issuer and clearing services: the fee
    signal reads that line, against the same line a year earlier ('fee_line' on the print), on the thresholds as they are;
  - from 2026-01-13 the slides guide the year's total revenue in numbers ('guides'): method r2's full-year fallback, since no filing guides a
    quarter. Guides of components, expenses, operating leverage and medium-term targets are text ('goals');
  - the common stock's symbol changes from the first company filing that prints the new one ('symbols');
  - Q4 2023 is restated twice ('restated'), and the revised supplement of 2024-03-26 is a vintage from its own day, as the investor day's was;
  - GENAI and GLP1 are read on the 10-K in force like the other era themes whose scopes name no bank.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings print, where it is the
first trading day after it. The company filed each release with an 8-K one day or more after it was issued, and a print counts from
EDGAR's acceptance time. A print dated on a week's last trading day dates its own week and meets that day's close: it was accepted during
the session (2008-01-18, 2008-04-18) or after the previous day's close (2009-07-24), the SCHW rule.

Output goes to staging/retrospective/BNY until the series is added to the archive (--out overrides).
Usage: python3 retro/build_bny.py --weekly 2008-01-01 2008-12-31
       python3 retro/build_bny.py 2008-01-18 ...
"""
import argparse
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "BNY.json")
ENGINE = os.path.join(HERE, "templates", "bny_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "BNY")
SYMBOL = "BNY"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-25, -8, 8, 32), "custody": (-20, -1, 17, 31), "expense_gap": (43, 24, 4, -23), "fee": (-8, 6, 20, 33),
                     "pretax_margin": (-2300, -1070, 160, 660)}
RULE_T_KEYS = {"revenue": (1, False), "custody": (1, False), "expense_gap": (1, True), "fee": (1, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (prior, current)."""
    pct = lambda a, b: (b / a - 1) * 100
    if k in ("revenue", "custody", "fee"):
        return round(pct(*r[{"revenue": "revenue_m", "custody": "custody_t", "fee": "fees_m"}[k]]) + 0.0, 2)
    if k == "expense_gap":
        return round(pct(*r["expense_m"]) - pct(*r["revenue_m"]) + 0.0, 2)
    (o0, o1), (a0, a1) = r["pretax_m"], r["revenue_m"]
    return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)


def neg_m(x):
    """A $ million figure as the filings print it: a negative one in parentheses."""
    return f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


def rule_t(rt):
    """Re-derive every annual value and the thresholds; the fact sheet must agree with both."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        vals = {y: rule_t_value(k, r) for y, r in rt[k]["raw"].items()}
        assert vals == rt[k]["values"], (k, "stored values differ from the raw figures")
        v = sorted(vals.values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(r):
    """A print's growth rates, margins and gaps from its raw published figures. A ratio needs a positive base: over negative revenue a
    margin, and against a negative figure a growth rate, has no value (None)."""
    r1, r2 = (lambda x: None if x is None else round(x + 0.0, 1)), (lambda x: round(x + 0.0, 2))
    pct = lambda a, b: (b / a - 1) * 100 if a > 0 else None
    g = lambda m: pct(r[f"{m}_prior"], r[m])
    gap = lambda a, b: None if b is None else a - b
    pm = lambda i, v: i / v * 100 if v > 0 else None
    m1, m0 = pm(r["pretax_m"], r["revenue_m"]), pm(r["pretax_m_prior"], r["revenue_m_prior"])
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(g("revenue_m")), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])),
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=r1(gap(g("expense_m"), g("revenue_m"))),
                fee_pct=r1(g("fees_m")), pretax_margin=None if m1 is None else r2(m1), pretax_margin_bp=None if None in (m1, m0) else r1((m1 - m0) * 100))


def check_print(p, as_of="9999"):
    """Re-derive a print's rates (and its restatement's, once public) from its raw figures; they must match the fact sheet. A quarter whose
    revenue growth has no value needs the same report's year-to-date growth."""
    for x in [p] + [r for r in p.get("restated", []) if r["published"] <= as_of]:
        for k, v in derived(x["raw"]).items():
            assert x[k] == v, (p["quarter"], k, x[k], v)
        if x["sales_pct"] is None:
            r = x["raw"]
            assert r["ytd_revenue_m_prior"] > 0 and p["ytd_sales_pct"] == round((r["ytd_revenue_m"] / r["ytd_revenue_m_prior"] - 1) * 100 + 0.0, 1), p["quarter"]


def as_restated(p, as_of):
    """A print with its restatements applied, in order, once each is public (a quarter from the latest filing that reports it)."""
    q = p
    for rs in p.get("restated", []):
        if rs["published"] <= as_of:
            q = {**q, **{k: v for k, v in rs.items() if k not in ("published", "source", "rows")}}
            q["extra_sources"] = list(q.get("extra_sources", [])) + [rs["source"]]
    return q


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert retro_tool.split_factor(chart, as_of) == 1.0, "a split after AS_OF needs an encoding ('splits')"
    px = raw
    for kind in ("listings", "company_names", "events", "distributions", "splits"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the BNY builder has no encoding for {kind}; decide one first")
    guides = [g for g in facts.get("guides", []) if g["published"] <= as_of]       # (from 2026) a year's total revenue in numbers
    for g in guides:
        assert g["kind"] == "fy_revenue" and len(g["growth"]) == 2, (as_of, "a guide of an unknown kind: decide its encoding first")
    for p in facts["prints"]:                          # a print public on AS_OF must match its raw figures
        if p["published"] <= as_of:
            check_print(p, as_of)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    public = [as_restated(p, as_of) for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    adj = lambda p: f' as adjusted in {p["extra_sources"][-1]}' if p.get("extra_sources") else ""     # a full year the company adjusted itself
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):           # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:            # a loss year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]}{adj(p)})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]}){adj(p)}')
            if a.get("restates_revenue"):              # the year before's revenue the same release prints on a new basis
                h.update(revenue_usd_b={**h["revenue_usd_b"], **a["restates_revenue"]},
                         extended=f'{h["extended"]}; {a["restates_revenue_note"]}')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing of the period, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    # ── forward revenue growth: no revenue guide in any filing, so the latest quarter's revenue growth (the UNP rule) ──
    # a quarter whose growth has no value (negative revenue a year earlier) takes the same report's year to date (the AIG rule)
    ytd = latest["sales_pct"] is None
    modern = latest["published"] >= "2010-01-01"       # the later range's wording; the 2008-2009 texts stay as they were built
    fwd = [latest["ytd_sales_pct"] if ytd else latest["sales_pct"]] * 2
    basis = "year-to-date revenue growth" if ytd else "revenue growth"
    fwd_label = f"{latest['quarter']} {basis} (no {next_q} guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} {'year-to-date ' if ytd else ''}revenue YoY", latest["quarter"]
    guide_text = (f"{next_q}: no revenue, EPS or margin guide in numbers in any filing; the latest quarter's {basis} stands in "
                  + ("(the UNP rule); the expected effects of single items are components, which method r2 has no input for" if modern else
                     "(the UNP rule); the merger's synergy targets and the effects of single items are components, which method r2 has no input for"))
    if ytd:
        guide_text += (f". The quarter's own growth has no value, because revenue was {neg_m(latest['raw']['revenue_m_prior'])} a year earlier; the nine months it stands "
                       "for compare with that quarter too, so the BASE line carries a rebound from securities losses, not a pace of growth (the AIG rule: no cap)")
    elif latest["sales_pct"] < -100:
        guide_text += (". Revenue turned negative: the two-year formula squares a negative growth factor, so the positive scenario EPS of the "
                       "BASE line has no economic meaning (the MS rule: no cap)")
    cat3 = (f"(3) A {next_q} revenue guide — none: the company gives no company-wide revenue, EPS or margin outlook in numbers in any filing; "
            "fees, net interest revenue and securities " + ("gains and losses" if modern else "losses") + " are in each release")
    goals = [x for x in facts.get("goals", []) if x["published"] <= as_of][-1:]     # goals and outlook words: text only, no input
    goals = [x for x in goals if not x.get("closed")]                                # they end with the report on the last year they speak of
    no_guide = "no revenue guide in any filing"
    if goals:
        for a_, b_ in (("no revenue, EPS or margin guide in numbers in any filing",
                        goals[0].get("guide_words", "no revenue, EPS or margin guide for the quarter or the year in any filing")),):
            assert guide_text.count(a_) == 1
            guide_text = guide_text.replace(a_, b_) + f"; {goals[0]['text']}"
        a_ = "gives no company-wide revenue, EPS or margin outlook in numbers in any filing"
        assert cat3.count(a_) == 1
        cat3 = cat3.replace(a_, goals[0].get("cat3_words", "gives no company-wide revenue, EPS or margin outlook for a quarter or a year, only growth goals over three years"))
        no_guide = goals[0].get("no_guide", "no revenue guide for a quarter or a year in any filing")
    fwd_comment = f"{no_guide}: the latest quarter's revenue growth (the UNP rule)"
    fy_label = f"the {fwd_label}, YoY, applied to the year"
    fg = [g for g in guides if g["fy"] == cur_fy][-1:]                               # the latest total revenue guide for the current year
    if fg:                                             # no filing guides a quarter: method r2's full-year fallback
        fg = fg[0]
        fwd = [float(x) for x in fg["growth"]]
        rng = f"+{fwd[0]:g}%" if fwd[0] == fwd[1] else f"+{fwd[0]:g}% to +{fwd[1]:g}%"
        fwd_label, fwd_short, fwd_period = f"FY{cur_fy} revenue guide (no {next_q} guide)", f"FY{cur_fy} revenue guide", f"FY{cur_fy}"
        guide_text = (f"{next_q}: no revenue guide for the quarter; the company guides {fg['basis']}, at {rng} for {cur_fy} ('{fg['quote']}', slides of {fg['published']}), and the "
                      "full-year guide stands in (method r2's fallback); no EPS or margin guide in numbers for the quarter or the year" + "".join(f"; {x['text']}" for x in goals))
        cat3 = (f"(3) A new FY{cur_fy} revenue guide — the last one is {rng} ({fg['published']}); the company guides no quarter, and no EPS or margin for the year")
        fwd_comment = f"the full-year total revenue guide of {fg['published']} (no filing guides a quarter; method r2's fallback)"
        fy_label = f"the FY{cur_fy} revenue guide of {fg['published']}, {rng}, applied to the last year's revenue"
    margin_guided = False                              # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared quarterly rate, each from the first filing that states it ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    exchange = h["exchange"]
    cap = [c for c in facts.get("capital", []) if c["published"] <= as_of][-1:]     # the latest public capital action, text only
    notices = [x for x in facts.get("notices", []) if h.get("tenk_published", h["published"]) <= x["published"] <= as_of]     # deals, litigation, tax: since the latest 10-K, text only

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
    fy = lambda d: min(fiscal_year(d), cur_fy)         # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, from the first year in the history
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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
    key_tail = ("A market downturn shows up in client assets and asset-based fees first;\n"
                "  the bear needs it in net interest revenue and the securities book as well.")
    theme_summary = "no disruption theme has dated evidence"
    fee_line = latest.get("fee_line", "Securities servicing fees")      # the line's name in the latest release (a renamed reporting line)
    cat4 = (f"(4) {fee_line} — {latest['fee_pct']:+.1f}% in {latest['quarter']} against revenue {'n/r' if ytd else format(latest['sales_pct'], '+.1f') + '%'}: "
            "lost clients or repricing would show here first")
    themes = retro_tool.load_taxonomy()["themes"]
    readings = {"OFFSHORE"}                            # OFFSHORE is scoped to IT services
    why = h["why"]
    if "CLOUD" in themes and themes["CLOUD"]["live_from"] <= as_of and h.get("cloud_note"):      # read on the 10-K in force (the USB encoding)
        readings.add("CLOUD")
        old_scope = "(OFFSHORE is scoped to IT services)"
        assert why.count(old_scope) == 1, (as_of, "the vintage's why must name the live themes' scopes once")
        why = why.replace(old_scope, f"(OFFSHORE is scoped to IT services; CLOUD, live from {themes['CLOUD']['live_from']}, is scoped to '{themes['CLOUD']['scope']}', "
                                     f"which names no bank, and {h['cloud_note']})")
    for k, note in h.get("theme_notes", {}).items():             # the other era themes, read on the 10-K in force in the same way
        if k in themes and themes[k]["live_from"] <= as_of:
            readings.add(k)
            tail_ = f"and {h['cloud_note']})" if k == "ECOMMERCE" else f"and {h['theme_notes'][last_read]})"
            assert why.count(tail_) == 1, (as_of, k)
            why = why.replace(tail_, tail_[:-1] + f"; {k}, live from {themes[k]['live_from']}, is scoped to '{themes[k]['scope']}', which names no bank, and {note})")
            last_read = k
    if "CRYPTO" in themes and themes["CRYPTO"]["live_from"] <= as_of and h.get("crypto_quote"):      # its scope names banks (the USB encoding)
        readings.add("CRYPTO")
        fy_10k = max(int(y) for y in vintages[-1]["eps_normalized"])      # the 10-K in force, not the year a Q4 print adds
        own = f" It also says of its own plans: '{h['crypto_own_quote']}'" if h.get("crypto_own_quote") else ""
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "crypto"
        watch = [{"theme": "CRYPTO", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the company's FY{fy_10k} annual report says '{h['crypto_quote']}'{own} The stock trades at {close / eps_now:.1f}x {fy_e_s} EPS, "
                             f"{val_word}. Re-file as DISRUPTION_EXPOSED (CRYPTO) only if dated evidence shows the market pricing a loss of custody or payments "
                             "business to cryptocurrencies at this company.")}]
        sig_name = "Crypto: disintermediation of custody and payments"
        trigger = "Clients hold and move assets in cryptocurrencies outside banks faster than the company adapts its services"
        theme_summary = "crypto is live and company-acknowledged; no dated evidence ties the multiple to it"
        tail_ = f"and {h['theme_notes'][last_read]})"
        for a_, b_ in (("no theme in taxonomy_eras.json is live for a custody bank and asset manager on these dates (", "the themes live on these dates are read on its filings ("),
                       (tail_, tail_[:-1] + f"; CRYPTO, live from {themes['CRYPTO']['live_from']}, is scoped to '{themes['CRYPTO']['scope']}': on the watch list)"),
                       (", so the watch list is empty and these words stay here (the PEP obesity rule)",
                        "; CRYPTO names banks, so the words on cryptocurrencies put it on the watch list, company-acknowledged, with no dated evidence that the market prices "
                        "it for this company")):
            assert why.count(a_) == 1, (as_of, a_)
            why = why.replace(a_, b_)
    unread = [k for k, t in themes.items() if t["live_from"] <= as_of and k not in readings]
    if unread:
        sys.exit(f"{as_of}: the BNY builder has no reading of the live theme(s) {unread} on the company's filings; decide one first")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF occurs only in a week with no trading day after it, and must be public before that day's close: accepted before
    # the open, after the previous day's close, or during the session (the SCHW rule)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1]["release_time"]
        early = "before the open" in rt or "(after the close), so dated the next trading day" in rt
        assert early or "during market hours" in rt, (as_of, same_day[-1]["quarter"], "not public before the close")
        tag = f"(day of the {same_day[-1]['quarter']} print, " + ("public before the open)" if early else "public during the session)")

    company, symbol = h["company"], h["symbol"]
    syms = [x for x in facts.get("symbols", []) if x["published"] <= as_of][-1:]     # a new trading symbol, from the first company filing that prints it
    symbol = syms[0]["symbol"] if syms else symbol
    ids = (list(h["sources"]) + ([h["ratio_source"]] if h.get("ratio_source") else []) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"], dividend_src] + [c["source"] for c in cap] + [x["source"] for x in notices]
           + [x["source"] for x in goals] + ([fg["source"]] if fg else []) + [x["source"] for x in syms])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {symbol}) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/BNY/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_pct", "expense_gap_pp", "fee_pct",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['custody_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + "".join(f"; {x['text']}" for x in notices))
    cash_return = (f"dividend {dividend_note}; Tier 1 capital ratio {latest['tier1']:.1f}% at the end of {latest['quarter']}"
                   + "".join(f"; {c['text']}" for c in cap))
    # display strings of the engine only (no rule, threshold or weight), replaced only where one applies
    swap = {}
    if excluded:
        swap["(no year is excluded), long enough"] = "(" + ", ".join(f"FY{y % 100:02d}" for y in sorted(excluded)) + " is excluded, a gap), long enough"
    if latest["sales_pct"] is None or prev[0] is None:
        swap.update({"{PREV_SALES[0]:+.1f}%": "{_now(PREV_SALES[0], '%')}", "to {L['sales_pct']:+.1f}% YoY": "to {_now(L['sales_pct'], '%')} YoY",
                     "B {L['sales_pct']:+.1f}% YoY": "B {_now(L['sales_pct'], '%')} YoY",
                     'f"revenue {L[\'sales_pct\']:+.1f}% YoY in': 'f"revenue {_now(L[\'sales_pct\'], \'%\')} YoY in'})
    if latest["seq_pct"] is None:
        swap.update({"{L['seq_pct']:+.1f}% on the quarter before": "{_now(L['seq_pct'], '%')} on the quarter before",
                     "({L['seq_pct']:+.1f}% QoQ)": "({_now(L['seq_pct'], '%')} QoQ)"})
    if any(g[2] is None for g in h["groups"]):
        swap.update({"# a segment new that year:": "# a line negative in either year:", 'f"new in {GROUPS_BASIS.split()[0]}, no prior-year revenue"': 'f"no growth rate in {GROUPS_BASIS.split()[0]} (n/r)"'})
    if fee_line != "Securities servicing fees":
        swap.update({'("Securities servicing fees growth",': f'("{fee_line} growth",', "Servicing fees fall with volumes and values": "Fees fall with volumes and values",
                     'print(f"  securities servicing fees {L': f'print(f"  {fee_line.lower()} {{L', "and securities servicing fees ({L": f"and {fee_line.lower()} ({{L"})
    for a_, b_ in swap.items():
        assert engine.count(a_) == 1, a_
        engine = engine.replace(a_, b_)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{symbol} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_bny.py from retro/facts/BNY.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BNY"        # the repository's folder; the stock's symbol on AS_OF is LISTED_SYMBOL
LISTED_SYMBOL = {R(symbol)}
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); revenue, assets under custody, expense, "
               "{fee_line.lower().removesuffix("s")} and pre-tax margin signals with the company's own rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded; before 2007-07-02 over the merger's exchange ratio) ──
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions, on the merged company's share
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # pre-tax margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({**{k: latest.get(k) for k in latest_keys}, "custody_t": latest["raw"]["custody_t"]})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 200):.4f}
FY_REVENUE_LABEL = {R(fy_label)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}   # the latest 10-K's components
GROUPS_BASIS    = {R(h["groups_basis"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%; {latest['quarter'].split()[0]} {fee_line.lower()} {latest['fee_pct']:+.1f}%, assets under management ${latest['raw']['aum_b']:,.0f}B")}
BALANCE_TEXT    = {R(f"Tier 1 capital ratio {latest['tier1']:.1f}% at the end of {latest['quarter']}, dividend ${dividend:.2f} a year")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
NEXT_PRINT      = {R(latest["next_print"])}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/BNY)")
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
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
