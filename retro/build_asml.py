#!/usr/bin/env python3
"""
Build ASML retrospective models from the dated fact sheet (retro/facts/ASML.json).

ASML Holding N.V. (Euronext Amsterdam: ASML, euros; Yahoo ASML.AS): retro method r2 with the encodings of the LRCX and MU builders (chip equipment:
signals, loss years, next-quarter outlooks) and of the European ones (SAP, SNW: Amsterdam days, 20-F and 6-K dates). For each date the builder
  1. selects only the history vintage, prints, outlooks, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any ASML model was built; retro/README.md, "ASML"):
  - EPS: U.S. GAAP diluted EPS, each year from the latest 20-F public on the date. FY2003, a loss, is excluded and takes the years before it (the
    PFE 2003, MU and LRCX rule): the history starts with FY2004 and the P/E window on 2004-01-01,
  - current-year EPS: no report guides it, so the last full year's stands (the rollover rule); a Q4 release extends the history,
  - forward sales growth: the outlook for the next quarter's net sales as a level in euros against the year-ago quarter (the NVDA level rule); else
    the year's net sales given as a growth rate; else the latest quarter's growth (the UNP rule). A one-sided bound ("above EUR 500 million") gives
    no figure and ends the quarter's earlier outlook (the SAP and CAT rule). Shipments, selling prices and gross margins guided are words.
    A one-sided bound given beside a figure for the whole year leaves the year's figure (Q4 2011),
  - an outlook the company withholds (April 2020) gives no figure for the quarter or the year: the latest quarter's growth (the UNP rule),
  - a year that a Q4 release's own filing prints restated ('restates': FY2016 and FY2017 for ASC 606, 2019-01-23) counts restated from that day,
  - an interim dividend (from October 2019) states no rate for the year: the last full year's stands until the next is proposed,
  - margins: the company's own without a one-off charge where a release gives them (the ACN rule); no margin step, as no outlook gives a year's margin,
  - dividend: the latest rate a report states, from the release that proposes it,
  - a loss year that is the latest (FY2009) leaves the history and the P/E window alone (the XOM FY2020 rule); the EPS of the year before it stands,
  - prices: 'price_series_fix' undoes the vendor's factor for the exchange of nine shares for eight of 2007-10-01, for which no EPS was restated;
    'later_price_series_fixes' does the same for 77 for 100 on 2012-11-26, from that day.
The kind is CYCLICAL on each 20-F's own words (label only). OFFSHORE is scoped to IT services; a later theme needs its reading first ('theme_reads').
Events, changes of name, excluded years without a text and any other factor in the price data are refused until their encoding is decided.

Weekly dates (--weekly START END): the last Amsterdam trading day of each ISO week, but the trading day after a release in a release's week. A release's
hour is unknown, so no model may be dated on the day of one.

Usage
  python3 retro/build_asml.py --weekly 2008-01-01 2009-12-31      # 105 dates
  python3 retro/build_asml.py --weekly 2010-01-04 2013-12-31      # 209 dates
  python3 retro/build_asml.py --weekly 2014-01-06 2017-12-31      # 208 dates
  python3 retro/build_asml.py --weekly 2018-01-01 2021-12-31      # 209 dates
  python3 retro/build_asml.py --weekly 2022-01-03 2026-12-18      # 259 dates
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ASML/20*/ --no-index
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "ASML.json")
ENGINE = os.path.join(HERE, "templates", "asml_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ASML")
SYMBOL = "ASML.AS"                    # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
TICKER = "ASML"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-111, -41, 30, 76), "gross_margin": (-8040, -3920, 200, 2190), "opex_gap": (104, 44, -16, -53),
                     "inventory_gap": (41, 6, -29, -39), "op_margin": (-11930, -5750, 440, 3240)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "quote", "display", "level_m", "prior_sales_m", "prior_source", "prior_label", "yoy_pct",
              "fy_growth_pct", "bound", "withheld", "fy_level_m", "fy_prior_sales_m", "year_words"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "raw", "sales_b", "sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
              "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior", "sales_note", "margin_note",
              "inventory_note", "eps_note", "activity_note", "diluted_shares_m", "cash_text", "debt_note", "next_print", "cash_return_text", "note", "outlook",
              "fy_actual"}
NOTE_KEYS = {"published", "source", "topic", "text"}
HISTORY_STARTS = ("ASML's history starts with\n# FY2004 (FY2003, a loss, takes the years before it), long enough to measure every rule, so each line is r2's.")
HISTORY_TEN = "ASML's history holds\n# the ten fiscal years to the latest, long enough to measure every rule, so each line is r2's."


def fiscal_year(day):
    """The fiscal year is the calendar year (each 20-F: 'Year ended December 31')."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR thousands, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "revenue":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    if k == "gross_margin":
        (g0, g1), (a0, a1) = r["gross_profit_k"], r["revenue_k"]
        return round((g1 / a1 - g0 / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_k"], r["revenue_k"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1), (a0, a1) = r["rd_net_k"], r["sga_k"], r["revenue_k"]
        return round(pct(d0 + s0, d1 + s1) - pct(a0, a1) + 0.0, 2)
    (i0, i1), (a0, a1) = r["inventory_k"], r["revenue_k"]
    return round(pct(i0, i1) - pct(a0, a1) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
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
    """Re-derive a print's margins, growth and gaps from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    gm, om = (r.get(k + "_ex", r[x] / r["sales_k"] * 100) for k, x in (("gross_margin", "gross_profit_k"), ("op_margin", "op_income_k")))
    # the year-ago quarter's margins, on the basis its own print was given (without a one-off charge the company stripped out)
    gm0, om0 = (r.get(k + "_prior_ex", r[x] / r["sales_prior_k"] * 100) for k, x in (("gross_margin", "gross_profit_prior_k"), ("op_margin", "op_income_prior_k")))
    ox, g = pct(r["rd_prior_k"] + r["sga_prior_k"], r["rd_k"] + r["sga_k"]), pct(r["sales_prior_k"], r["sales_k"])
    inv = pct(r["inventory_prior_m"], r["inventory_m"])
    want = dict(sales_pct=r1(g), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=round(gm, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om, 2),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(ox), opex_gap_pp=r1(ox - g), inventory_pct=r1(inv), inventory_gap_pp=r1(inv - g))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and a["fy"] == p["fy"] and (a["eps_normalized"] is None) == ("excluded_note" in a), (p["quarter"], "fy_actual")
        assert a["eps_normalized"] is None or a["eps_normalized"] > 0, (p["quarter"], "a loss is excluded, with its reason")
        assert ("restates" in a) == ("restates_note" in a) and all(int(y) < p["fy"] and set(x) == {"eps", "revenue_eur_b"} and x["eps"] > 0 for y, x in a.get("restates", {}).items()), (p["quarter"], "restates")


def check_guide(g):
    """An outlook: next-quarter net sales as a level, a year's net sales as a growth rate, a one-sided bound, or words."""
    assert set(g) <= GUIDE_KEYS, (g["doc"], "an outlook field with no encoding yet; decide one first")
    assert sum(k in g for k in ("level_m", "fy_growth_pct", "bound", "withheld")) <= 1, (g["doc"], "one form at a time")
    if "level_m" in g:
        assert g["level_m"][0] <= g["level_m"][1] and [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]] == g["yoy_pct"], (g["doc"], "yoy")
    if "fy_growth_pct" in g:
        assert g["fy_growth_pct"][0] <= g["fy_growth_pct"][1], g["doc"]
    if "fy_level_m" in g:                          # a year's net sales as a level: growth on the year before
        assert [round((x / g["fy_prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["fy_level_m"]] == g["fy_growth_pct"], (g["doc"], "year")


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _eur_b(x):
    return f"€{x:.3f}B" if x >= 0 else f"€({-x:.3f})B"


def price_fixes(facts, as_of):
    """The exchanges of shares in effect on AS_OF for which the company restated no EPS or price."""
    return [f for f in [facts["price_series_fix"]] + facts.get("later_price_series_fixes", []) if f["before"] <= as_of]


def as_traded(raw, facts, as_of):
    """The vendor's series on AS_OF's share basis, and the days before an exchange of shares for which no EPS was restated back on the price as traded."""
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for v in chart.get("events", {}).get("splits", {}).values()}
    fixes = price_fixes(facts, as_of)
    assert {d for d in booked if "2003-12-31" < d <= as_of} == {f["before"] for f in fixes}, (as_of, "a factor in the price data without an encoding")
    assert all(facts["sources"][f["source"]]["published"] <= as_of for f in fixes)
    k = lambda d: math.prod(f["factor"][0] / f["factor"][1] for f in fixes if d < f["before"])
    px = {d: tuple(v * fx * k(d) for v in hlc) for d, hlc in raw.items() if d <= as_of}
    for y, v in facts["price_basis"]["high_low"].items():          # the highest and lowest close of each full year a public 20-F prints, to the cent
        if len(y) == 4 and facts["sources"][v["source"]]["published"] <= as_of:
            z = [x[2] for d, x in px.items() if d[:4] == y]
            assert abs(max(z) - v["high"]) < 0.0061 and abs(min(z) - v["low"]) < 0.0061, (y, "the prices are not as traded", max(z), min(z))
    return px


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    px = as_traded(raw, facts, as_of)
    for k in ("events", "company_names"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (as_of, k, "needs its encoding first")
    assert as_of not in {p["published"] for p in facts["prints"]}, (as_of, "the day of a release whose hour is unknown")
    guides = [g for g in facts["guides"] if g["published"] <= as_of]
    for g in guides:
        check_guide(g)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 20-F that follows it); a year excluded from the EPS history ('eps_excluded') is still reported
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 20-F; the ten fiscal years to the latest stay
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 20-F vintage, once out, wins; never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
                d = {**h[k], **({y: a[k]} if a[k] is not None else {})}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int) if int(yy) > a["fy"] - 10}
            if a["eps_normalized"] is None:           # a loss year: reported, but out of the EPS history
                h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
            h.update(fy_label=a["fy_label"], normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})',
                     eps_excluded={k: t for k, t in h["eps_excluded"].items() if int(k) > a["fy"] - 10})      # an excluded year older than the ten leaves too
            for yy, x in a.get("restates", {}).items():       # earlier years the release's own filing prints restated, until the 20-F (the HON and D rule)
                assert yy in h["eps_normalized"], (p["quarter"], yy, "restates a year outside the history")
                h["eps_normalized"][yy], h["revenue_eur_b"][yy] = x["eps"], x["revenue_eur_b"]
            if "restates" in a:
                h["normalization"] += f"; {a['restates_note']}"
    latest = prints[-1]
    i = [p["quarter"] for p in public].index(latest["quarter"])
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (nq == 4)) % 100:02d}"

    # ── current-FY EPS: no full-year EPS guide in any filing, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s €{money(eps_now)} stands"
    if cur_fy > last_fy + 1:
        eps_label += " (" + ", ".join(f"FY{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + " excluded, a loss)"
    # ── forward net sales growth: the next quarter's level against the year-ago quarter; else the year's growth rate; else the latest quarter's growth ──
    live_g = [g for g in guides if g["quarter"] == next_q]
    g = live_g[-1] if live_g else None             # the latest outlook given with or after the latest print
    year_g = [x for x in guides if "fy_growth_pct" in x and x["fy"] == cur_fy]
    disp = f"; display only: '{g['display']}'" if g and g["display"] else ""
    none_fy = "no fiscal-year EPS or margin outlook"
    guide_ids = [g["source"]] if g else []
    if g and "level_m" in g:
        fwd, basis = list(g["yoy_pct"]), "the outlook for the next quarter's net sales as growth on the year-ago quarter (the NVDA level rule)"
        lo, hi = g["level_m"]
        lvl = f"about €{lo:,}M" if lo == hi else f"€{lo:,}M-€{hi:,}M"
        fwd_label, fwd_short, fwd_period = f"{next_q} net sales outlook ({g['doc']})", f"{next_q} outlook YoY", next_q
        guide_text = f"{next_q} outlook ({g['doc']}): '{g['quote']}' Against {g['prior_label']}'s €{g['prior_sales_m']:,.1f}M: {_range(fwd)} YoY{disp}; {none_fy}"
        cat3 = f"(3) The {next_q} outlook — net sales of {lvl} ({_range(fwd)} YoY), one quarter only"
        guide_ids.append(g["prior_source"])
    elif year_g and not (g and "bound" in g and year_g[-1]["published"] < g["published"]):      # a one-sided bound ends an older outlook, not the year's beside it
        x = year_g[-1]
        fwd, basis = list(x["fy_growth_pct"]), "no outlook for the next quarter's net sales: the year's, as a growth rate"
        fwd_label, fwd_short, fwd_period = f"FY{cur_fy % 100:02d} net sales outlook ({x['doc']})", f"FY{cur_fy % 100:02d} sales outlook", f"FY{cur_fy % 100:02d}"
        guide_text = f"FY{cur_fy % 100:02d} outlook ({x['doc']}): '{x['quote']}', read as {_range(fwd)}{disp}; {none_fy}"
        if g and "bound" in g:
            basis = "the outlook for the next quarter's net sales is one-sided, so no figure: the year's net sales, given beside it, as growth on the year before"
            guide_text = (f"FY{cur_fy % 100:02d} outlook ({x['doc']}): '{x['quote']}' Against FY{(cur_fy - 1) % 100:02d}'s €{x['fy_prior_sales_m']:,.1f}M: {_range(fwd)}; "
                          f"{next_q} outlook: '{g['quote']}' (one-sided, so no figure){disp}; {none_fy}")
        cat3 = f"(3) The FY{cur_fy % 100:02d} outlook — net sales {_range(fwd)}, and new orders to fill the backlog"
        guide_ids.append(x["source"])
    else:
        fwd, basis = [latest["sales_pct"]] * 2, "no figure for the next quarter's or the year's net sales: the latest quarter's growth (the UNP rule)"
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} net sales growth (no {next_q} net sales figure)", f"{latest['quarter'].split()[0]} sales YoY", latest["quarter"]
        what = ("one-sided, so no figure, and it replaces the one before" if g and "bound" in g else "withheld, so no figure" if g and "withheld" in g else
                "shipments and prices, no figure for net sales")
        guide_text = (f"{next_q} outlook ({g['doc']}): '{g['quote']}' ({what}){disp}" if g else f"{next_q}: no outlook in figures") + f"; the latest quarter's growth stands in; {none_fy}"
        cat3 = f"(3) New orders — the {next_q} outlook " + ("is withheld" if g and "withheld" in g else "gives " + (
            "net sales as a lower bound" if g and "bound" in g else "systems and prices, not net sales" if g else "no figure"))

    # 'year_words': the release also gives the year's net sales, which stay words beside the next quarter's level; the bridge's label says so (from 2022)
    year_note = f"the {fy_now} outlook beside it is words" if g and g.get("year_words") else f"no {fy_now} net sales outlook"

    # the dividend: the latest rate a report states, the 20-F's or a release's
    divs = [d for d in facts["dividends"] if h["published"] < d["published"] <= as_of]
    dividend, dividend_note, cash_text = h["dividend_annual"], h["dividend_note"], f"the {vintages[-1]['fy_label']} 20-F: '{h['cash_return_text']}'"
    if divs:
        dividend, dividend_note = divs[-1]["annual"], f"{divs[-1]['note']} ({divs[-1]['source']})"
    notes = [n for n in facts["notes"] if h["published"] < n["published"] <= as_of]      # a note stands until the next 20-F
    assert all(set(n) <= NOTE_KEYS and n["topic"] in ("history", "action") for n in notes), (as_of, "a note with no encoding yet")
    history_note = "; ".join(n["text"] for n in notes if n["topic"] == "history")
    history_note = f"On the history: {history_note}" if history_note else ""
    cash_return = (f"dividend €{dividend:.2f} a year; " if dividend else "no dividend; ") + (f"the {latest['quarter']} release: '{latest['cash_return_text']}'" if latest["cash_return_text"] else cash_text)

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
    # the window: up to ten years, from the day after the last excluded year that took the years before it (FY2003)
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

    # ── era-dependent text: no disruption theme in scope for a maker of lithography systems ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 20-F's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of ASML's own reports first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers lithography systems on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    key_tail = ("A downturn shows up in orders first,\n"
                "  then in the backlog and in net sales; the bear needs it in gross margin as well.")
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against net sales {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['inventory_gap_pp']:+.1f}pp): write-downs follow if orders stay slow")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    company, exchange, symbol = h["company"], h["exchange"], h["symbol"]
    fixes = price_fixes(facts, as_of)
    undone = (f"the exchange of shares of {fixes[0]['before']} undone on the days before it" if len(fixes) == 1 else
              f"the exchanges of shares of {' and '.join(f['before'] for f in fixes)} undone on the days before each")
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + [n["source"] for n in notes] + [d["source"] for d in divs[-1:]] + [f["source"] for f in fixes])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {SYMBOL} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF ({undone}), 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h["eps_first_excluded"].items()) if int(y) + 1 == min(reported(h)))
    rev_text = "; ".join([latest["sales_note"][0].upper() + latest["sales_note"][1:], latest["margin_note"], latest["inventory_note"], latest["eps_note"], latest["activity_note"]]
                         + [f"company action: {n['text']}" for n in notes if n["topic"] == "action"]
                         + [f"the {latest['quarter']} release: '{latest[k]}'" for k in ("note", "outlook") if latest[k]])
    R = repr
    head = f'''#!/usr/bin/env python3
"""
ASML Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_asml.py from retro/facts/ASML.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{TICKER}"
YAHOO_SYMBOL = "{SYMBOL}"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); semiconductor signals with "
               "ASML's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # EUR, {exchange} close {as_of}, as traded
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average diluted shares, millions{h.get("shares_note", "")}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {basis}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
HISTORY_NOTE    = {R(history_note)}   # what a later filing says of the figures above, until the next 20-F
MARGIN_GUIDED   = False   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year ({year_note})" if fwd_period != fy_now else f"the {fwd_label}")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"{latest['cash_text'][0].upper() + latest['cash_text'][1:]}, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_eur_b(h['fcf_b'])} ({h['fcf_note']}), " + (f"dividend €{dividend:.2f} a year" if dividend else "no dividend"))}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none live"
THEME_SIGNAL_TRIGGER = "No live disruption theme"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    if min(reported(h)) > 2004:                        # the ten-year cut has passed FY2004: the template's sentence on where the history starts gives way
        assert engine.count(HISTORY_STARTS) == 1
        engine = engine.replace(HISTORY_STARTS, HISTORY_TEN)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ASML)")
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
