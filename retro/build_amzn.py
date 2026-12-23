#!/usr/bin/env python3
"""
Build AMZN retrospective models from the dated fact sheet (retro/facts/AMZN.json).

Amazon.com, Inc., Nasdaq: AMZN (CIK 1018724). The NFLX sibling (build_nflx.py) with the MU and NVDA signal set: the same frozen rules (retro
method r2), the same weekly dates and market statistics, with Amazon.com's own rule-T thresholds (retro/templates/amzn_engine.py.tmpl).
For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded on AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "AMZN"; decided before any AMZN outcome was computed):
  - EPS: GAAP diluted EPS before the cumulative effect of accounting changes, each year from the latest 10-K that reports it. 1997-2002 are
    losses; FY2003 is distorted by a one-off gain (the mirror of the AAPL FY2002 test) and leaves with them, so the history and the P/E
    window start with FY2004 (2004-01-01).
  - current-FY EPS: no filing guides EPS in numbers, so the last full year's EPS stands (the rollover rule).
  - BASE growth and the growth factor: the next-quarter net sales guide, a dollar range in every release, as growth on the year-ago quarter
    from that quarter's own release (the CRM level rule).
  - no margin step: the operating income guides, for the quarter and the year, are dollar ranges and display only (no margin is derived from
    two guided figures: the MSFT, AAPL and AVGO rule); the fiscal-year net sales range sets the segment bridge's total only.
  - no dividend. A Q4 release's twelve-month columns extend the history until the next 10-K.
  - a year that is a loss with no published figure without its one-offs, as the latest year, leaves the EPS history and the P/E window alone
    ('excluded_note' on the Q4 print, 'eps_excluded' in the vintage: the NKE FY2018 and XOM FY2020 encoding); its net sales, shares and
    margins stay, and the last full year in the history stands for the current one.
  - CLOUD (live from 2012-10-30, scoped to public cloud displacing on-premise systems) is out of scope: the 10-K's own words put the company
    on the side that sells the service ('cloud_quote', text only). So are ECOMMERCE, STREAMING and ENERGY_TRANSITION from their live dates in
    2015: the company runs the online shop and the streaming service, and names energy only as a cost (text only). So are EV (from 2020-01-01)
    and CRYPTO (from 2020-10-21): the 10-K in force names no electric vehicle and no crypto, and the company pays the card fees (text only).
  - a guide that states the guided quarter's own currency effect ('fx_bp') enters BASE and the growth factor without it, method r2's local
    currency; the segment bridge keeps the reported growth.
  - a split after the first per-share fact (the 20-for-1 split effective 2022-06-06): from its first trading day every per-share figure
    published before it is divided by its ratio and every share count multiplied by it (on_basis, the NFLX and GOOG helper); every earlier date
    keeps the figures and the prices as published and as traded.
  - GENAI (from 2022-11-30) and GLP1 (from 2023-08-08) are out of scope too: GENAI's scope names no online shop and no cloud service, and the
    10-Ks put the company on the side that sells the technology; no 10-K names the drugs (text only).
  - a segment change that moves no consolidated figure is a vintage of its own from its filing (the segment lines only).

    python3 retro/build_amzn.py 2008-07-03 [...] [--out DIR]
    python3 retro/build_amzn.py --weekly 2008-01-01 2009-12-31
    python3 retro/build_amzn.py --weekly 2010-01-04 2013-12-31
    python3 retro/build_amzn.py --weekly 2014-01-01 2017-12-31
    python3 retro/build_amzn.py --weekly 2018-01-01 2021-12-31
    python3 retro/build_amzn.py --weekly 2022-01-03 2026-12-18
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

FACTS = os.path.join(HERE, "facts", "AMZN.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "amzn_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "AMZN")
SYMBOL = "AMZN"
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "prior_label", "prior_sales_m", "prior_source",
              "prior_row", "yoy_pct", "quote", "rev_guide_usd_b", "rev_quote", "op_income_m", "op_income_quote", "note", "note_source",
              "fx_bp", "fx_quote", "yoy_lc_pct"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-7, 13, 33, 839), "gross_margin": (-790, -420, -50, 600), "opex_gap": (143, 61, -20, -328),
                     "inventory_gap": (1252, 633, 13, -89), "op_margin": (-4200, -1910, 380, 1890)}
RULE_T_KEYS = {"sales": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """Amazon.com's fiscal year is the calendar year (each 10-K: 'Year Ended December 31')."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current))."""
    a0, a1 = r["sales"]
    if k == "sales":
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    if k in ("opex_gap", "inventory_gap"):
        x0, x1 = r["opex" if k == "opex_gap" else "inventories"]
        return round((x1 / x0 - a1 / a0) * 100 + 0.0, 2)
    x0, x1 = r["gross_profit" if k == "gross_margin" else "op_income"]
    return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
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
    """Re-derive a print's growth rates, margins, gaps and changes from its raw published figures ($ millions; they must match)."""
    r = p["raw"]
    r1 = lambda x: round(x + 0.0, 1)
    pct = lambda k, k0: (r[k] / r[k0] - 1) * 100
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    s, o, v = pct("sales_m", "sales_prior_m"), pct("opex_m", "opex_prior_m"), pct("inventories_m", "inventories_prior_m")
    want = dict(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=r1(s), seq_pct=r1(pct("sales_m", "sales_prev_q_m")),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), opex_pct=r1(o), opex_gap_pp=r1(o - s),
                inventory_pct=r1(v), inventory_gap_pp=r1(v - s), op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100),
                cash_b=round((r["cash_m"] + r["securities_m"]) / 1000, 4), debt_b=round(r["debt_m"] / 1000, 4))
    for k, x in want.items():
        assert abs(p[k] - x) < 1e-9, (p["quarter"], k, p[k], x)


def check_guide(g):
    if g.get("level_stated"):     # a dollar range for the next quarter, read against the year-ago quarter
        lv = g["level_m"]
        assert lv[0] <= lv[1], (g["doc"], lv)
        assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")
        if g.get("fx_bp") is not None:       # the guided quarter's currency effect, favorable above zero: growth without it
            assert [round((x / g["prior_sales_m"] - 1) * 100 - g["fx_bp"] / 100 + 0.0, 1) for x in lv] == g["yoy_lc_pct"], (g["doc"], "yoy_lc")


def check_splits(facts, as_of, yahoo_splits):
    """Every split of the price data on or before AS_OF is encoded. The three of 1998-1999 precede every per-share fact a model reads; a
    later one is applied by on_basis, from a filing public before it."""
    encoded = {s["effective"] for s in facts["splits"]}
    if any(d <= as_of and d not in encoded for d in yahoo_splits):
        sys.exit(f"{as_of}: the price data has a split on or before AS_OF that the fact sheet does not encode; encode it first")
    assert encoded <= yahoo_splits, "a split's effective date must match the price data"
    first = min(x["published"] for x in facts["history_vintages"] + facts["prints"] + facts["guides"])
    for s in facts["splits"]:
        if s["effective"] <= as_of:
            assert s["effective"] < min(first, facts["history_vintages"][0]["pe_window_start"]) or s["published"] < s["effective"], s


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis (the NFLX and GOOG helper): a split effective on or before AS_OF
    divides the per-share figures published before it by its ratio and multiplies the share counts by it. A figure's basis is its filing's date (a
    history year's, the filing it comes from: 'eps_sources', 'shares_sources'). A figure whose factor is 1 is left untouched, so a model
    dated before the split does not change. Only facts public on AS_OF are read. Returns the sheet and the splits in force."""
    splits = [s for s in facts["splits"] if facts["history_vintages"][0]["pe_window_start"] < s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = {**facts, **{kind: copy.deepcopy([x for x in facts[kind] if x["published"] <= as_of]) for kind in ("history_vintages", "prints")}}
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    when = lambda v, src, y: f["sources"][v[src][y]]["published"]
    for v in f["history_vintages"]:
        for s in splits:
            ys = [y for y in sorted(v["eps_normalized"]) if when(v, "eps_sources", y) < s["effective"]]
            if ys:
                v["normalization"] += (f"; per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']} ({s['source']}) on FY{ys[0][2:]}-FY{ys[-1][2:]}, "
                                       "as first published")
            if v["published"] < s["effective"]:       # the words of a 10-K that precedes the split keep its share basis
                v["eps_excluded"] = {y: f"{t} (the EPS as first published, before the {s['label']} split)" for y, t in v["eps_excluded"].items()}
                v["cash_return_text"] += f" (share counts as published, before the {s['label']} split)"
        for kind, src, up in (("eps_normalized", "eps_sources", False), ("diluted_shares_m", "shares_sources", True)):
            for y in v[kind]:
                q = k(when(v, src, y))
                if q != 1:
                    v[kind][y] = v[kind][y] * q if up else v[kind][y] / q
    for p in f["prints"]:
        q = k(p["published"])
        if q == 1:
            continue
        p.update(eps_q=p["eps_q"] / q, eps_q_prior=p["eps_q_prior"] / q, diluted_shares_m=p["diluted_shares_m"] * q)
        p["shares_note"] += "; the per-share figures and share count in this note are as published, before the " + " and the ".join(
            f"{s['label']} split effective {s['effective']}" for s in splits if p["published"] < s["effective"])
        a = p.get("fy_actual")
        if a:
            a["diluted_shares_m"] *= q
            if a["eps_normalized"] is not None:
                a["eps_normalized"] /= q
            a["normalization_note"] += f" (÷{q:g} for the split)"
    return f, splits


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _usd_m(v):
    if min(v) < 0:       # a range that reaches into losses: each end on its own, a loss in parentheses
        return " to ".join(f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M" for x in v)
    return f"${v[0]:,.0f}-{v[1]:,.0f}M"


def _usd_rng(v):
    b = lambda x: f"{x:.3f}".rstrip("0").rstrip(".")
    return f"${b(v[0])}B" if v[0] == v[1] else f"${b(v[0])}-{b(v[1])}B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price of the window on the AS_OF share basis: Yahoo's split-adjusted series times the splits after AS_OF
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    check_splits(facts, as_of, yahoo_splits)
    for kind in ("events", "company_names", "dividends"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the AMZN builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends December 31"
    facts, splits = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        # only a year after the history: one already in it is the 10-K's, one older than the vintage's years stays out
        if a and a["fy"] > max(reported(h)):
            y = str(a["fy"])
            if a["eps_normalized"] is None:      # a year out of the EPS history: reported, with no EPS
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            else:
                assert a["eps_normalized"] > 0, (p["quarter"], "a loss year needs its excluded_note")
                h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]})
            h.update(fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── guides for the current fiscal year: the latest net sales and operating income ranges public on AS_OF (both display only) ──
    fy_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and not g.get("quarter")]
    gr = fy_guides[-1] if fy_guides else None
    # no filing guides EPS in numbers: the last full year's EPS stands (the rollover rule)
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in any filing, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if last_fy != cur_fy - 1:
        assert set(range(last_fy + 1, cur_fy)) <= set(excluded), (as_of, "a year without EPS that is not excluded")
        eps_label += " (" + ", ".join(f"FY{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + ", a loss, is excluded)"
    # ── forward revenue growth: the latest net sales guide for the quarter after the latest print, as growth on the year-ago quarter ──
    qg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("level_stated")]
    if not qg:
        sys.exit(f"{as_of}: no {next_q} net sales guide in numbers is in the fact sheet; decide the fallback's encoding first")
    g = qg[-1]
    fwd = list(g["yoy_pct"])
    fwd_label = f"{next_q} net sales guide ({g['doc']})"
    fwd_short, fwd_period = f"{next_q} guide YoY", next_q
    fx_text = fwd_note = ""
    if g.get("fx_bp") is not None:       # the release states the guided quarter's currency effect: local-currency growth (method r2)
        fwd = list(g["yoy_lc_pct"])
        fwd_label = f"{next_q} net sales guide excluding the currency effect it states ({g['doc']})"
        fwd_short, fwd_note = f"{next_q} guide YoY ex-FX", ", less the currency effect it states"
        fx_text = f", {_range(fwd)} excluding the currency effect ('{g['fx_quote']}')"
    q_text = (f"{next_q} net sales {_usd_m(g['level_m'])} ('{g['quote']}') against {g['prior_label']}'s ${g['prior_sales_m']:,.0f}M: "
              f"{_range(g['yoy_pct'])} YoY{fx_text}; operating income {_usd_m(g['op_income_m'])}, display only ('{g['op_income_quote']}')"
              + (f"; {g['note']}" if g.get("note") else ""))
    guide_ids = [g["source"], g["prior_source"]]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    if gr:      # the fiscal-year net sales guide sets the segment bridge's total only (display)
        fy_rev_b = sum(gr["rev_guide_usd_b"]) / 2
        fy_rev_label = f"{fy_now} net sales guide midpoint ({_usd_rng(gr['rev_guide_usd_b'])}, {gr['doc']})"
        fy_text = (f"{fy_now} guide ({gr['doc']}): net sales {_usd_rng(gr['rev_guide_usd_b'])} (the segment bridge only), operating income "
                   f"{_usd_m(gr['op_income_m'])}, display only" + (f"; {gr['note']}" if gr.get("note") else ""))
        cat3 = f"(3) The {fy_now} operating income guide — {_usd_m(gr['op_income_m'])} ({gr['doc']})"
    else:
        fy_rev_b = last_rev * (1 + sum(g["yoy_pct"]) / 2 / 100)       # dollars, so the guide's growth as reported
        fy_rev_label = f"the {next_q} net sales guide ({g['doc']}), YoY, applied to the year (no {fy_now} net sales guide)"
        fy_text = f"{fy_now}: no full-year guide in numbers"
        cat3 = f"(3) The {next_q} operating income guide — {_usd_m(g['op_income_m'])} ({g['doc']})"
    guide_text = f"{next_q} outlook: {q_text}; {fy_text}; no EPS guide; no margin guide (none is derived from two guided figures)"
    fy_margin_base = h["prev_fy_op_margin"]
    guide_src = [x for g0 in fy_guides[-1:] for x in (g0["source"], g0.get("note_source")) if x]

    # ── dividend: none ('We have never declared or paid cash dividends on our common stock.') ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]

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
    # the window: ten years, not before the day after the excluded years (2004-01-01)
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

    # ── era-dependent text, from facts only: no disruption theme is live for an online retailer on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Lower prices, free shipping and fulfillment\n"
                "  costs reach the margins first; the EPS follows.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of))
    THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
    assert [k for _, k, _ in live] == THEMES_READ[:len(live)], (as_of, live, "a theme with no encoding is live: decide its encoding first")
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for an online retailer on this date (OFFSHORE, the one theme live, is "
           "scoped to IT services), so the watch list is empty and the 10-K's words on competition stay here (the PEP obesity rule)")
    if len(live) > 1:      # CLOUD, read on the 10-K's own words: the company sells the service the theme says displaces others' systems
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live against an online retailer on this date: OFFSHORE is scoped to IT services, and "
               f"CLOUD, live from {live[1][0]}, to '{live[1][2]}', where the 10-K puts the company on the side that sells the service ('{h['cloud_quote']}', the "
               f"{h['cloud_doc']}). So the watch list is empty and the 10-K's words on competition stay here (the PEP obesity rule)")
    if len(live) > 2:      # from 2015: every live theme with its registered scope, each read on the 10-K's own words
        keys = [k for _, k, _ in live]
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        reads = [f"'{h['cloud_quote']}' puts the company on the side that sells the cloud service",
                 f"'{h['ecommerce_quote']}' puts it on the side of online retail, which displaces physical retail"
                 + (f" ({h['stores_note']})" if h.get("stores_note") else "")]
        if "STREAMING" in keys:
            reads.append(f"'{h['streaming_quote']}' names its own streaming service, the displacing side")
        if "ENERGY_TRANSITION" in keys:
            reads.append(h.get("energy_note") or f"the filing names fuel and energy as a cost ('{h['energy_quote']}'), not as reserves or refining it owns")
        if "EV" in keys:
            reads.append(h["ev_note"])
        if "CRYPTO" in keys:
            reads.append(f"it names no cryptocurrency, and the company pays the card networks' fees ('{h['crypto_quote']}') rather than living on them")
        reads += [h[n] for key, n in (("GENAI", "genai_note"), ("GLP1", "glp1_note")) if key in keys]
        why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live against an online retailer on this date (of the live themes, {scopes}). In the "
               f"{h['cloud_doc']}, " + "; ".join(reads) + ". So the watch list is empty and the 10-K's words on competition stay here (the PEP obesity rule)")
    cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.0f}bp YoY): what growth, "
            "lower prices and technology spending leave")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: Amazon.com released after the previous day's close, so a print dated
    # AS_OF occurs only in a week with no trading day after it
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + guide_src
    ids += [s["source"] for s in splits]
    ids += [latest["inventories_prior_source"]] if latest.get("inventories_prior_source") else []      # the year-ago balance sheet
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, AMZN and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/AMZN/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "sales_lc_pct", "seq_pct", "gross_margin", "gross_margin_bp", "opex_pct",
                   "opex_gap_pp", "inventory_pct", "inventory_gap_pp", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    excl_line = "".join(f"# FY{y % 100:02d}: {t}\n" for y, t in sorted(excluded.items()))
    rev_text = (f"{latest['quarter']}: {latest['sales_note']}; {latest['opex_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    share_gain = (f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; "
                  f"{latest['quarter'].split()[0]} net sales {latest['sales_pct']:+.1f}% YoY ({latest['sales_lc_pct']:+.0f}% excluding exchange rates)")
    first_year = min(eps_hist)
    pe_from = "the P/E window from FY2004" if window[0] < "2005" else "the P/E window over ten years"
    if first_year > 2004:       # the ten years no longer reach the first year of the history: the engine's comment says so (no rule changes)
        old = ("Amazon.com's history\n# starts with FY2004 (1997-2002 are losses and FY2003 is distorted by a one-off gain and takes them with it).")
        assert engine.count(old) == 1, "the engine's history comment moved"
        engine = engine.replace(old, f"Amazon.com's history\n# holds the ten fiscal years to the latest one, from FY{first_year}, without its loss years.")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
AMZN Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: AMZN)  ·  {h["business_line"]}
Generated by retro/build_amzn.py from retro/facts/AMZN.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "AMZN"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); online retail signals with "
               "Amazon.com's rule-T thresholds; {pe_from}")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ───────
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
{excl_line}REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} outlook and the {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # the next-quarter net sales guide as growth on the year-ago quarter{fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(share_gain)}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and marketable securities ${latest['cash_b']:.3f}B and {latest.get('debt_label', 'long-term debt')} ${latest['debt_b']:.3f}B ({latest['quarter']}), {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), no dividend")}
REVENUE_TEXT    = {R(rev_text)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/AMZN)")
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
