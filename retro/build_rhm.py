#!/usr/bin/env python3
"""
Build RHM retrospective models from the dated fact sheet (retro/facts/RHM.json).

Rheinmetall (Xetra: RHM, euros; Yahoo RHM.DE, the ordinary share): retro method r2, the BAS builder (Xetra days, next-trading-day dates) with the
sectors of a defence and automotive group. For each as-of date the builder
  1. selects only the history vintage, prints, outlooks and events whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "RHM"):
  - EPS is the reported earnings per share of the ordinary share; 2002 is excluded (a sale gain) and takes the years before it, so the history and
    the P/E window start with 2003,
  - current-FY EPS: no outlook gives one, so the last full year's stands (the rollover rule),
  - an annual report is the Q4 print and the vintage at once (the RHO reading),
  - forward revenue growth: the 2007 group sales figure of the 3Q/2007 report ('around €4 billion') until the year is reported; later outlooks give
    EBIT or one sector's sales, which are text, so the latest quarter's sales growth as reported stands (no report states a currency effect),
    From the Annual Report 2009 every outlook gives group sales, a point or a range: BASE takes it against the last year's sales,
  - 2009 is a loss with no figure per share without its one-offs: excluded as the latest year and a gap after (the MU loss rule),
  - 2013 and 2014 are distorted (special items above net income, no company figure per share without them): each is excluded with its own days as
    the latest year and stays a gap after (the NKE FY2018 rule); FY2012's EPS stands until the Annual Report 2015,
  - guided margin step: none while the outlooks give EBIT in euros; from the Annual Report 2014 they give the group's operating margin in percent,
    and the step runs from the operating margin of the last full year, the year whose EPS stands (the V and BMW rule),
  - 2020 is a loss as reported; the company gives its EPS without the special items, which stands (a figure without one-offs published by the company),
  - the press release of 2020-03-02 is a Q4 print before the annual report: its full-year EPS and sales join the history (`fy_actual`), and what it
    leaves out stays None and scores BASE,
  - an outlook the company gives up is void for the fields it names (`withdrawn`, the LOW, AAPL and SHW rule), and an outlook measured from a pro forma
    year steps from that stated base (`sales_base_b`, `op_margin_base`, the ACN FY19 rule),
  - from the Annual Report 2021 EPS is from continuing operations where a report prints it (from 2020 on), diluted from 2023, each year from the latest annual
    report (the LOW and UNP rule); the pistons (2022) and the civil business (2026) leave as seams,
  - from the Annual Report 2025 no report gives an Automotive figure (`civil_out`, `no_automotive`): the signal is n/r and scores BASE, and the engine's
    sentences speak of defence alone,
  - price rows without volume (days Xetra was closed) are dropped (the RHO reading).

Output goes to staging/retrospective/RHM until the series is added to the archive (--out archive/retrospective/RHM).

Usage
  python3 retro/build_rhm.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_rhm.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_rhm.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_rhm.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_rhm.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/RHM/20*/ --no-index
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
from build_acn import MONTHS, load_series as _load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "RHM.json")
ENGINE = os.path.join(HERE, "templates", "rhm_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "RHM")
SYMBOL = "RHM.DE"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"defence_ebit": (-23, -4, 14, 26), "auto_ebit": (-51, -23, 6, 35), "sales": (-40, -20, 1, 9),
                     "ebit_margin": (-580, -280, 20, 200), "defence_backlog": (-55, -25, 5, 10)}
RULE_T_KEYS = {"defence_ebit": 1, "auto_ebit": 1, "sales": 1, "ebit_margin": 10, "defence_backlog": 1}      # rounding unit; higher is better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "less_source", "release", "release_time", "raw", "sales_b", "sales_pct", "df_pct", "au_pct",
              "bl_pct", "ebit_margin", "ebit_margin_bp", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "eps_how", "shares_m",
              "shares_basis", "lc_pct", "lc_note", "factors_note", "next_print", "fy_actual", "no_automotive"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "sales_b", "sales_growth", "sales_quote", "sales_word", "sales_range_b", "sales_growth_range",
              "sales_growth_stated", "op_margin", "op_margin_quote", "op_margin_range", "op_margin_base", "sales_base_b", "base_note", "withdrawn", "withdrawn_quote"}
FLOWS = ("sales_m", "ebit_m", "ebt_m", "net_m", "df_sales_m", "df_ebit_m", "au_sales_m", "au_ebit_m")


def load_series(symbol):
    """{date: (high, low, close)}; for RHM.DE only the days with volume: the other rows repeat the last close on days Xetra was closed."""
    s = _load_series(symbol)
    if symbol != SYMBOL:
        return s
    c = retro_tool.chart(symbol)
    off, vol = c["meta"]["gmtoffset"], c["indicators"]["quote"][0]["volume"]
    traded = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() for t, v in zip(c["timestamp"], vol) if v}
    return {d: hlc for d, hlc in s.items() if d in traded}


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions: the year before, the year)."""
    if k != "ebit_margin":
        a, b = r["v_m"]
        return round((b / a - 1) * 100, 2)
    (s0, s1), (e0, e1) = r["sales_m"], r["ebit_m"]
    return round((e1 / s1 - e0 / s0) * 10000, 1)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, unit in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, False), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        assert n >= 2, (k, "rule T needs at least two annual values")
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's quarter, growth and margins from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    for k in FLOWS:                                     # the quarter is the reported period less the one before it, this year and last
        if r[k] is None:                                # a release before the annual report leaves this figure out
            assert ("fy_actual" in p or ("no_automotive" in p and k.startswith("au_"))) and r["period"][k] is None and (not r["less"] or r["less"][k] is None), (p["quarter"], k)
            continue
        assert r[k] == [r["period"][k][i] - (r["less"][k][i] if r["less"] else 0.0) for i in (0, 1)], (p["quarter"], k)
    # growth over a year-ago loss is measured on the loss's absolute value (the CAT rule)
    g = lambda x: None if x is None else round(((x[0] / x[1] - 1) if x[1] > 0 else (x[0] - x[1]) / abs(x[1])) * 100 + 0.0, 1)
    m = lambda k: (r[k][0] / r["sales_m"][0] * 100, r[k][1] / r["sales_m"][1] * 100)
    (e, e0), (t, t0) = m("ebit_m"), m("ebt_m") if r["ebt_m"] else (None, None)
    want = {"sales_b": round(r["sales_m"][0] / 1000, 3), "sales_pct": g(r["sales_m"]), "df_pct": g(r["df_ebit_m"]), "au_pct": g(r["au_ebit_m"]),
            "bl_pct": g(r["backlog_m"]), "ebit_margin": round(e, 2), "ebit_margin_bp": round((e - e0) * 100, 1), "pretax_margin": None if t is None else round(t, 2),
            "pretax_margin_bp": None if t is None else round((t - t0) * 100, 1), "lc_pct": g(r["sales_m"])}
    for k, v in want.items():
        assert p[k] is v is None or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def check_price_basis(facts, px, as_of):
    """The closes must give the yearly high, low and last close that the reports public on AS_OF print for the ordinary share."""
    pb = facts["price_basis"]
    done = {"RM2": ["2003"], "RM9": ["2003", "2004", "2005", "2006", "2007"], "RM14": list(pb["yearly_close_high_low_last"])}
    later = [facts[k] for k in ("price_basis_2010_2013", "price_basis_2014_2017", "price_basis_2018_2021", "price_basis_2022_2026") if k in facts]
    for sid, ys, table in [(s, done[s], pb) for s in pb["sources"]] + [(s, ys, x) for x in later for s, ys in x["sources"].items()]:
        if facts["sources"][sid]["published"] > as_of:
            continue
        for y in ys:
            c = [v[2] for d, v in sorted(px.items()) if d[:4] == y]
            have = [max(c), min(c), c[-1]]
            assert all(abs(a - b) < 0.0051 for a, b in zip(have, table["yearly_close_high_low_last"][y])), (y, "the RHM.DE prices are not the traded ones", have)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Xetra trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    unencoded = sorted(d for d in yahoo if d <= as_of)
    if unencoded or [x for x in facts["splits"] if x["published"] <= as_of]:
        sys.exit(f"{as_of}: a split or price factor ({unencoded}) needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the splits after AS_OF: the price as traded
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for k in ("events", "company_names", "distributions", "dividends"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the RHM builder has no encoding for {k} yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    dividend = h["dividend_annual"]
    excluded = {int(y) for y in h["excluded_years"]}
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["excluded_years"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # the annual report is the Q4 print and the vintage at once; a release before it that gives the year's EPS extends the history until the report
    # (`fy_actual`, the BAS encoding), and what it leaves out keeps the vintage's figure under the vintage's label; the ten fiscal years to the latest one stay
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):
            y = str(a["fy"])
            h["eps_normalized"], h["revenue_eur_b"] = {**h["eps_normalized"], y: a["eps_normalized"]}, {**h["revenue_eur_b"], y: a["revenue_eur_b"]}
            h.update(fy_label=a["fy_label"], normalization=f'{h["normalization"]}; {a["normalization_note"]}', prev_fy_ebit_margin=a["ebit_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_df_pct=None, prev_fy_au_pct=None, groups=a["groups"], groups_basis=a["groups_basis"], extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
            h["operating_margin"]["by_year"][y] = a["op_margin"]
    y1 = max(reported(h))
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        h[k] = {y: v for y, v in h[k].items() if int(y) > y1 - 10}
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    before = [p for p in public[:i] if p["quarter"] != latest["quarter"]][-1]      # the quarter before (a release and the annual report give the same one)
    prev = (before["au_pct"], before["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlooks for the current fiscal year: words give no field; a sales figure in numbers gives BASE (method r2) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "an outlook field with no encoding yet")
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS outlook, FY{last_fy % 100:02d}'s €{money(round(eps_now, 3))} stands"
    if last_fy + 1 in excluded:                        # the latest year is a loss: the last full year in the history stands
        eps_label = f"{fy_e}: no EPS outlook and FY{(last_fy + 1) % 100:02d} is a loss, FY{last_fy % 100:02d}'s €{money(round(eps_now, 3))} stands"
        gone = [y for y in range(last_fy + 1, cur_fy)]
        assert set(gone) <= excluded, (as_of, gone, "a year between the last full year and the current one is not excluded")
        if any(h["excluded_years"][str(y)].get("kind") == "distorted" for y in gone):
            assert all(h["excluded_years"][str(y)]["kind"] == "distorted" for y in gone)
            names = " and ".join(f"FY{y % 100:02d}" for y in gone)
            eps_label = (f"{fy_e}: no EPS outlook and {names} {'are' if len(gone) > 1 else 'is'} excluded (special items above net income), "
                         f"FY{last_fy % 100:02d}'s €{money(round(eps_now, 3))} stands")
    q2 = latest["quarter"][:2]
    # an outlook that gives up a field voids it in every outlook before (`withdrawn`); a new figure of its own would stand
    since = lambda field: guides[max((i for i, g in enumerate(guides) if field in g.get("withdrawn", [])), default=0):]
    sg = [g for g in since("sales") if g.get("sales_growth") is not None]
    if sg:
        sg = sg[-1]
        base_rev = sg.get("sales_base_b", last_rev)                   # an outlook on a pro forma year is measured from the base it states
        assert abs(sg["sales_growth"] - round((sg["sales_b"] / base_rev - 1) * 100, 1)) < 1e-9, (sg["doc"], "the sales figure's growth")
        g_now, g_range = sg["sales_growth"], sg.get("sales_growth_range")
        if g_range:                                    # a range: its midpoint is BASE's input, its ends are printed
            assert abs(sum(sg["sales_range_b"]) / 2 - sg["sales_b"]) < 1e-9 and g_range == [round((x / base_rev - 1) * 100, 1) for x in sg["sales_range_b"]], sg["doc"]
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales outlook", f"{fy_now} sales outlook", fy_now
        fwd_kind = f"the {sg['doc']}: '{sg['sales_quote']}' against " + (sg["base_note"] if "base_note" in sg else f"FY{max(rev) % 100:02d}'s €{last_rev:.2f}B")
        fy_rev_label = f"{fy_now} sales outlook of {sg['sales_word']} €{sg['sales_b']:g}B"
        if g_range:
            fy_rev_label = f"midpoint of the {fy_now} sales outlook of €{sg['sales_range_b'][0]:g}B to €{sg['sales_range_b'][1]:g}B"
        if "sales_growth_stated" in sg:                # an outlook that states growth: the sales it implies on the last year's
            lo, hi = sg["sales_growth_stated"]
            assert (g_range or [g_now] * 2) == [lo, hi], (sg["doc"], "the stated growth")
            fy_rev_label = f"{fy_now} sales outlook of " + (f"{lo:g}% to {hi:g}% growth, its midpoint" if hi > lo else f"{sg['sales_word']} {lo:g}% growth")
            if "sales_base_b" in sg:
                fy_rev_label += f", on the pro forma €{sg['sales_base_b']:.2f}B the outlook states"
    else:
        g_range, base_rev = None, last_rev
        g_now = latest["lc_pct"]
        how = "as reported"
        fwd_label, fwd_short, fwd_period = f"no {fy_now} group sales figure, {latest['quarter']} sales growth {how}", f"{q2} sales growth", latest["quarter"]
        fwd_kind = f"no group sales figure in the outlook: {latest['quarter']} {latest['lc_note']}"
        fy_rev_label = f"{latest['quarter']} sales growth {how}, applied to the year"
    fwd = g_range or [g_now] * 2
    fy_rev_b = base_rev * (1 + g_now / 100) if not g_range else sg["sales_b"]
    if ga:
        guide_text = (f"{fy_now} outlook ({ga['doc']}): " + (f"'{sg['sales_quote']}', used for BASE; " if sg else "") + f"'{ga['words']}' — text, no field")
    else:
        guide_text = f"{fy_now}: no outlook yet"
    void = [g for g in guides if g.get("withdrawn")]
    if void:                                           # said while a field it names has no newer figure
        fields = {"sales": ("sales_growth", "group sales"), "op_margin": ("op_margin", "the operating margin")}
        left = [fields[x][1] for x in void[-1]["withdrawn"] if not [g for g in since(x) if fields[x][0] in g]]
        if left:
            guide_text += f". The {void[-1]['doc']}: '{void[-1]['withdrawn_quote']}', so no earlier figure for {' or '.join(left)} stands"
    plans = [e for e in facts.get("strategy_events", []) if h["published"] <= e["published"] <= as_of < e.get("until", "9999")]      # since the annual report, or until the report that replaces it: text only
    if plans:
        guide_text += f". Rheinmetall {plans[-1]['text']}"
    mg = [g for g in since("op_margin") if "op_margin" in g]   # an operating margin in numbers: the guided step from the last full year's (the last numeric one stands)
    margin_guided = bool(mg)
    fy_margin_base, margin_from, margin_from_note = h["prev_fy_pretax_margin"], h["prev_fy_pretax_margin"], "pre-tax margin, " + h["prev_fy_pretax_margin_note"]
    margin_comment = "False: no margin guide in numbers, so no guided step"
    if margin_guided:
        mg = mg[-1]
        fy_margin_base, margin_from = mg["op_margin"], h["operating_margin"]["by_year"][str(last_fy)]
        margin_from_note = f"FY{last_fy % 100:02d} {h['operating_margin']['note']}: the last full year, whose EPS stands"
        margin_comment = f"the {mg['doc']}: '{mg['op_margin_quote']}'"
        mid = f"its midpoint {fy_margin_base:g}% " if "op_margin_range" in mg else ""
        if "op_margin_base" in mg:                     # the base the outlook states (the ACN FY19 rule)
            margin_from = mg["op_margin_base"]
            margin_from_note = f"FY{last_fy % 100:02d}: {mg['base_note']}"
        guide_text += (f". Operating margin ({mg['doc']}): '{mg['op_margin_quote']}', {mid}the guided step from FY{last_fy % 100:02d}'s "
                       + ("pro forma " if "op_margin_base" in mg else "") + f"{margin_from:g}%")
        # the margin signal takes the guided step, as in the frozen engine; the quarter's own change stays in the print's line
        old = '("EBIT margin change", "bp YoY", -580.0, -280.0, 20.0, 200.0, float(LATEST["ebit_margin_bp"]), True,'
        assert engine.count(old) == 1
        engine = engine.replace(old, f'("Operating margin, guided step", "bp vs FY{last_fy % 100:02d}", -580.0, -280.0, 20.0, 200.0, round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1), True,')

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
    span = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    window = [d for d in span if fy(d) not in excluded]                # an excluded year's days leave the P/E window
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    out_years = sorted({fy(d) for d in span} & excluded)
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in out_years)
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
    key_tail = ("Defence hedges the car cycle only\n"
                "  while its orders are billed on time and its budgets hold.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    reads = h.get("theme_reads", {})                                # by theme, on the words of the annual report in force
    unread = [k for _, k, _ in live if k != "OFFSHORE" and k not in reads]
    if unread:
        sys.exit(f"{as_of}: read the live themes {unread} on Rheinmetall's own reports first")
    why = (h["why"] + "; no disruption theme in the registry is live for a defence and automotive company on this date (OFFSHORE is scoped to IT "
           "services), so the watch list is empty")
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = (h["why"] + "; no disruption theme in the registry is live for a defence and automotive company on this date (of the live themes, "
               f"{scopes}: " + "; ".join(f"{k} {reads[k]}" for _, k, _ in live if k in reads) + "), so the watch list is empty")
    if h.get("ev_watch") and "EV" in [k for _, k, _ in live]:      # Rheinmetall names the change of drives among its own risks: on the watch list, text only (the BAS and LYB encoding)
        ew = h["ev_watch"]
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        watch = [{"theme": "EV", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the {ew['doc']} says '{ew['quote']}' It adds: '{ew['view']}' The stock trades at {close / eps_now:.1f}x {fy_e_s}: {val_word}. "
                             "Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence shows the market pricing electric-vehicle substitution of Rheinmetall's combustion-engine parts specifically.")}]
        sig_name, trigger = "EV shift: combustion-engine parts", "Electric drives displace engine parts faster than new products grow"
        theme_summary = "EV is live and company-acknowledged for the car parts business; no dated evidence ties the multiple to it"
        for a, b in (("no disruption theme in the registry is live for a defence and automotive company on this date", "of the live disruption themes only EV has Rheinmetall's own evidence on this date"),
                     (", so the watch list is empty", ", so EV is on the watch list: company-acknowledged, with no dated evidence that the market prices it for Rheinmetall")):
            assert why.count(a) == 1, a
            why = why.replace(a, b)
    if latest["pretax_margin"] is None:                             # the release gives no pre-tax earnings: the report's line says so
        old = "pre-tax margin {L['pretax_margin']:.2f}% ({L['pretax_margin_bp']:+.1f}bp)"
        assert engine.count(old) == 1
        engine = engine.replace(old, "pre-tax margin n/r")
    if h.get("civil_out"):                                          # the civil business is for sale and in no report's figures: the sentences speak of defence alone
        prev = (before["df_pct"], before["quarter"])
        key_tail = "The car parts business is\n  for sale, so nothing stands beside the defence budgets and the orders billed."
        for a, b in (("_pr_move = f\"Automotive EBIT growth went from {_now(PREV_AU[0], '%')} ({PREV_AU[1]}) to {_now(L['au_pct'], '%')} ({L['quarter']})\"",
                      "_pr_move = f\"Defence EBIT growth went from {_now(PREV_DF[0], '%')} ({PREV_DF[1]}) to {_now(L['df_pct'], '%')} ({L['quarter']})\""),
                     ("# the sector whose market moves with the economy in the text", "# the one sector left in the reports"),
                     ("the bear case needs Defence EBIT ({_now(L['df_pct'], '%')} now) to fall as well.", "the bear case needs Defence EBIT to fall."),
                     ("A defence and automotive group with a", "A defence group with a"),
                     ("the next read on Automotive EBIT ({_now(L['au_pct'], '%')} now) and the forecast", "the next read on Defence EBIT ({_now(L['df_pct'], '%')} now) and the forecast"),
                     ("plant utilization in Automotive against the mix of Defence orders billed", "the mix of Defence orders billed")):
            assert engine.count(a) == 1, a
            engine = engine.replace(a, b)
    cat3 = f"(3) The {fy_now} outlook: '{ga['words']}' ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "EBIT after interest") if latest["pretax_margin"] is not None else f"(4) Pre-tax margin — not in the {latest['quarter']} release: EBIT after interest"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "public by that day's Xetra close" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "no evidence of the hour")
        tag = f"(the {same_day[-1]['quarter']} print, released the trading day before)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    groups = [tuple(g) for g in h["groups"]]
    rt_ids = sorted({r["source"] for v in facts["rule_t"].values() for r in v["raw"].values()}, key=lambda s: int(s[2:]))
    prior = public[i - 1]
    events = [e for e in facts["capital_events"] if h["published"] <= e["published"] <= as_of]          # since the vintage: text only
    ids = (rt_ids + list(h["sources"]) + [x["source"] for x in h["excluded_before_start"].values()] + [x for p in prints + [prior] for x in (p["source"], p["less_source"]) if x]
           + [g["source"] for g in guides] + [e["source"] for e in events + plans] + [x["source"] for x in h["excluded_years"].values()])
    sources = [dict(id=i, **{k: v for k, v in facts["sources"][i].items() if k != "file"}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, RHM.DE (Xetra, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/RHM.DE/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "df_pct", "au_pct", "bl_pct", "ebit_margin", "ebit_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    volumes = f"Sales by sector: {latest['factors_note']}"
    lead_name, lead_v = groups[0][0], groups[0][1]
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    cash_return = "; ".join([h["cash_return_text"]] + [f"Rheinmetall {e['text']}" for e in events[-1:]])
    R = repr
    nr = lambda x: "n/r" if x is None else f"{x:+.1f}%"
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_rhm.py from retro/facts/RHM.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "RHM"
LISTED_SYMBOL = {R(listed)}          # {exchange}
YAHOO_SYMBOL = "RHM.DE"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); defence and automotive signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF) ──────────
CURRENT_PRICE   = {close:.2f}   # EUR, {exchange} close {as_of}, as traded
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h.get("shares_note", "weighted average, both classes to 2005, millions")}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {margin_from}   # {margin_from_note}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {"the same" if not margin_guided else "pre-tax margin, " + h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {h["dividend_note"]}
VOL_DIVIDEND  = CONS_DIVIDEND

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
{"PREV_DF" if h.get("civil_out") else "PREV_AU"}         = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 4)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["shares_m"] / 1000:.4f}   # {latest["shares_basis"]}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}% (EBIT: Defence {nr(h['prev_fy_df_pct'])}, Automotive {nr(h['prev_fy_au_pct'])}), {lead_name} {lead:.0f}% of {h['groups_basis'].split()[0]} sales; {q2} EBIT margin {latest['ebit_margin']:.2f}% ({latest['ebit_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash €{h['cash_m']:,.0f}M, {h['fcf_label']} free cash flow €{h['fcf_m']:,.0f}M, dividend €{dividend:.2f} a year, {cash_return}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(f"dividend €{dividend:.2f} a year; {cash_return}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/RHM)")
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
