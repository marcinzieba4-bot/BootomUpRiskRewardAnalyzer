#!/usr/bin/env python3
"""
Build BAS retrospective models from the dated fact sheet (retro/facts/BAS.json).

BASF (Xetra: BAS, euros; Yahoo BAS.DE): retro method r2 with the encodings of the European precedents (BMW's Xetra days and next-trading-day
dates, IBE's split record, SNW's sales growth without the exchange-rate points) and of the chemicals ones (LYB's two segments, two margins).
For each as-of date the builder
  1. selects only the history vintage, prints and outlooks whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "BAS"):
  - EPS is the reported earnings per share of BASF's ten-year summary (IFRS from 2004, German GAAP before); 2001 is excluded (its extraordinary
    income exceeds the year's earnings, and the company's figure without it is a loss), and its days leave the P/E window,
  - current-FY EPS: no outlook gives one, so the last full year's stands (the rollover rule),
  - forward revenue growth: the 2007 sales figure of the Q3 2007 outlook ('close to €58 billion') until the year is reported; every other outlook is
    words, so the latest quarter's sales growth less the currency points its report states (as reported where it states none),
  - (BAS 2010-2013) the 2010 sales figure of the Q3 2010 outlook ('around €63 billion') is read the same way; the 2012 figures BASF restated in
    March 2013 are a vintage of their own; CLOUD, live from 2012-10-30, is read on the annual report in force (the vintage's theme_reads),
  - (BAS 2014-2017) BASF's preliminary 2015 sales (release of 2016-01-27, 'EUR 70.4 billion') are read as a sales figure until the Report 2015; 2013
    as BASF restated it comes with the Report 2014; ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on the annual report in force,
  - (BAS 2018-2021) from the Q3 2018 statement EPS is the figure from continuing operations and no report prints the Oil & Gas segment: its signal is
    n/r (BASE); a sales outlook given as a range is read as the range; a withdrawn outlook voids the ones before it (the LOW 2020 rule); a loss
    as the latest year (2020) leaves the EPS history and the window, and the year before it stands (the NKE FY2018 and XOM FY2020 rules),
  - (BAS 2022-2026) the years 2022 (a loss), 2023 and 2024 (one-off test) leave the EPS history and the window like 2020; a print without EBIT by
    segment scores Chemicals n/r (BASE); the 2024 figures restated without the coatings business are a vintage of their own; EV is on the watch list
    from the Report 2021, whose goodwill note expects the decline of automotive catalysts (company-acknowledged, no market read: text only),
  - guided margin step: none,
  - the two-for-one split of 2008-06-27: per-share figures published before it are divided by two, share counts doubled.

Output goes to staging/retrospective/BAS until the series is added to the archive (--out archive/retrospective/BAS).

Usage
  python3 retro/build_bas.py --weekly 2008-01-01 2009-12-31      # and 2010-01-01 2013-12-31, 2014-01-01 2017-12-31, 2018-01-01 2021-12-31, 2022-01-01 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/BAS/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "BAS.json")
ENGINE = os.path.join(HERE, "templates", "bas_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "BAS")
SYMBOL = "BAS.DE"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"oil_gas": (-103, -42, 20, 168), "chemicals": (-84, -43, -3, 216), "sales": (-26, -10, 7, 23),
                     "ebit_margin": (-940, -480, -20, 500), "pretax_margin": (-1100, -600, -100, 630)}
RULE_T_KEYS = {"oil_gas": 1, "chemicals": 1, "sales": 1, "ebit_margin": 10, "pretax_margin": 10}      # rounding unit; higher is better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "og_pct", "ch_pct",
              "ebit_margin", "ebit_margin_bp", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "shares_m", "shares_basis",
              "lc_pct", "lc_note", "factors_note", "next_print", "fy_actual"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "sales_b", "sales_growth", "sales_quote", "sales_word",
              "sales_range_b", "sales_range_growth", "withdrawn"}


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions: the year before, the year)."""
    if k in ("oil_gas", "chemicals", "sales"):
        a, b = r["sales_m" if k == "sales" else "ebit_m"]
        return round((b / a - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["sales_m"], r["income_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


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
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda x: round((x[0] / x[1] - 1) * 100 + 0.0, 1)
    m = lambda k: (r[k][0] / r["sales_m"][0] * 100, r[k][1] / r["sales_m"][1] * 100)
    # (BAS 2014-2017) growth over a year-ago loss is measured on the loss's absolute value (the CAT rule)
    g_seg = lambda x: None if x is None else g(x) if x[1] > 0 else round((x[0] - x[1]) / abs(x[1]) * 100, 1)
    (e, e0), (t, t0) = m("ebit_m"), m("pretax_m")
    want = {"sales_b": round(r["sales_m"][0] / 1000, 3), "sales_pct": g(r["sales_m"]), "og_pct": g_seg(r["og_ebit_m"]), "ch_pct": g_seg(r["ch_ebit_m"]),
            "ebit_margin": round(e, 2), "ebit_margin_bp": round((e - e0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "lc_pct": round(g(r["sales_m"]) - (r["fx_points"] or 0.0), 1)}
    for k, v in want.items():
        assert (p[k] is None and v is None and k in ("og_pct", "ch_pct")) if None in (p[k], v) else abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def check_price_basis(facts, raw, as_of):
    """Twice Yahoo's closes must give the yearly high, low and last close that the reports public on AS_OF print (before the split)."""
    pb = facts["price_basis"]
    if facts["sources"][pb["sources"][-1]]["published"] > as_of:                    # to 2006 only until the 2007 report is public
        ys = [y for y in pb["yearly_close_high_low_last"] if y <= "2006"]
    else:
        ys = list(pb["yearly_close_high_low_last"])
    for y in ys:
        c = [2 * v[2] for d, v in sorted(raw.items()) if d[:4] == y]
        have = [max(c), min(c), c[-1]]
        assert all(abs(a - b) < 0.011 for a, b in zip(have, pb["yearly_close_high_low_last"][y])), (y, "the BAS.DE prices are not the traded ones", have)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Xetra trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    splits = [x for x in facts["splits"] if x["effective"] <= as_of]
    assert all(yahoo.get(x["effective"]) == x["ratio"] and x["published"] <= x["effective"] for x in splits), "a split must match the price data"
    unencoded = sorted(d for d in yahoo if d <= as_of and d not in {x["effective"] for x in splits})
    if unencoded:
        sys.exit(f"{as_of}: the price series' factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the splits after AS_OF: the price as traded
    check_price_basis(facts, raw, as_of)
    ratio = lambda pub: math.prod(x["ratio"] for x in splits if pub < x["effective"])       # a fact published before a split
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for k in ("events", "distributions", "dividends"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the BAS builder has no encoding for {k} yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    k_ = ratio(h["published"])                         # its per-share figures on AS_OF's share basis
    h["eps_normalized"] = {y: v / k_ for y, v in h["eps_normalized"].items()}
    h["shares_m"] = {y: v * k_ for y, v in h["shares_m"].items()}
    dividend = h["dividend_annual"] / k_
    split_note = f"; ÷{k_:g} for the {k_:g}-for-1 split of {splits[-1]['effective']}, published before it" if k_ != 1 else ""
    pre_split = " (share counts before the split)" if k_ != 1 else ""
    excluded = {int(y) for y in h["excluded_years"]}
    # (BAS 2018-2021) an excluded year is a reported one: as the latest year (2020) it leaves the EPS history, not the calendar
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["excluded_years"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next annual report
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the annual report's vintage, once out, wins
            y, r_ = str(a["fy"]), ratio(p["published"])
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"] / r_}
            h.update(fy_label=a["fy_label"], revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     shares_m={**h["shares_m"], y: a["shares_m"] * r_}, normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_ebit_margin=a["ebit_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_og_pct=a["og_pct"], prev_fy_ch_pct=a["ch_pct"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # the ten fiscal years to the latest one: a Q4 report's year beyond ten drops the earliest (the SNW and IBE rule); an excluded year counts
    y1 = max(reported(h))
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        h[k] = {y: v for y, v in h[k].items() if int(y) > y1 - 10}
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["og_pct"], public[i - 1]["quarter"])
    r_ = ratio(latest["published"])
    latest.update(eps_q=latest["eps_q"] / r_, eps_q_prior=latest["eps_q_prior"] / r_, shares_m=latest["shares_m"] * r_)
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
    q2 = latest["quarter"][:2]
    void = max((i for i, g in enumerate(guides) if g.get("withdrawn")), default=-1)      # (BAS 2018-2021) a withdrawal voids the outlooks before it
    sg = [g for g in guides[void + 1:] if g.get("sales_growth") is not None]
    if sg:
        sg = sg[-1]
        assert abs(sg["sales_growth"] - round((sg["sales_b"] / last_rev - 1) * 100, 1)) < 1e-9, (sg["doc"], "the sales figure's growth")
        rng = sg.get("sales_range_b")                               # (BAS 2018-2021) a range: BASE takes its midpoint
        if rng:
            assert abs(sum(rng) / 2 - sg["sales_b"]) < 1e-9 and sg["sales_range_growth"] == [round((x / last_rev - 1) * 100, 1) for x in rng], sg["doc"]
        g_now = sg["sales_growth"]
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales outlook", f"{fy_now} sales outlook", fy_now
        fwd_kind = f"the {sg['doc']}: '{sg['sales_quote']}' against FY{max(rev) % 100:02d}'s €{last_rev:.2f}B"
        fy_rev_label = f"{fy_now} sales outlook of {sg.get('sales_word', 'close to')} €{sg['sales_b']:g}B"
    else:
        g_now = latest["lc_pct"]
        how = "ex-currency" if latest["raw"]["fx_points"] is not None else "as reported"
        fwd_label, fwd_short, fwd_period = f"no {fy_now} sales figure, {latest['quarter']} sales growth {how}", f"{q2} sales growth", latest["quarter"]
        fwd_kind = f"no sales figure in the outlook: {latest['quarter']} {latest['lc_note']}"
        fy_rev_label = f"{latest['quarter']} sales growth {how}, applied to the year"
    fwd = [g_now] * 2
    fy_rev_b = last_rev * (1 + g_now / 100)
    if sg and sg.get("sales_range_b"):
        fwd = list(sg["sales_range_growth"])
        fy_rev_b = sg["sales_b"]
        fy_rev_label = f"midpoint of the {fy_now} sales outlook of €{sg['sales_range_b'][0]:g}B to €{sg['sales_range_b'][1]:g}B"
    if ga:
        guide_text = (f"{fy_now} outlook ({ga['doc']}): " + (f"'{sg['sales_quote']}', used for BASE; " if sg else "") + f"'{ga['words']}' — words, no figure")
    else:
        guide_text = f"{fy_now}: no outlook yet"
    margin_guided = False                          # no margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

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
    key_tail = ("BASF's own reports describe its industry as cyclical;\n"
                "  the bear needs the less cyclical businesses to stop covering for it.")
    if "does not use the word" in h["why"]:         # (BAS 2018-2021) the report in force no longer speaks of cyclicality
        key_tail = ("BASF's Report 2017 still set out to reduce the cyclicality of its\n"
                    "  earnings; the bear needs the steadier businesses to stop covering for it.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    reads = h.get("theme_reads", {})                                # (BAS 2010-2013) by theme, on the words of the annual report in force
    unread = [k for _, k, _ in live if k != "OFFSHORE" and k not in reads]
    if unread:
        sys.exit(f"{as_of}: read the live themes {unread} on BASF's own reports first")
    why = (h["why"] + "; no disruption theme in the registry is live for a chemicals company on this date (OFFSHORE is scoped to IT "
           "services), so the watch list is empty")
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = (h["why"] + f"; no disruption theme in the registry is live for a chemicals company on this date (of the live themes, {scopes}: "
               + "; ".join(f"{k} {reads[k]}" for _, k, _ in live if k in reads) + "), so the watch list is empty")
    if "ENERGY_TRANSITION" in [k for _, k, _ in live]:              # (BAS 2014-2017) its scope reaches the oil and gas segment: live, no evidence
        why = why.replace("no disruption theme in the registry is live for a chemicals company on this date", "no live disruption theme has dated "
                          "evidence for BASF on this date")
        assert "has dated evidence for BASF" in why
        sig_name, trigger = "Disruption theme: none with dated evidence", "No disruption theme with dated evidence"
    if h.get("ev_watch"):                          # (BAS 2022-2026) BASF names the loss itself: on the watch list, no factor pair, so only text changes (the LYB encoding)
        ew = h["ev_watch"]
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        watch = [{"theme": "EV", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the {ew['doc']} says of the demand for automotive catalysts '{ew['quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s}: "
                             f"{val_word}. Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence shows the market pricing electric-vehicle substitution "
                             "of BASF's catalysts specifically.")}]
        sig_name, trigger = "EV shift: automotive catalysts only", "Electric cars displace catalysts faster than planned"
        theme_summary = "EV is live and company-acknowledged for one business; no dated evidence ties the multiple to it"
        for a, b in (("no live disruption theme has dated evidence for BASF on this date", "of the live disruption themes only EV has BASF's own evidence on this date"),
                     (", so the watch list is empty", ", so EV is on the watch list: company-acknowledged, with no dated evidence that the market prices it for BASF")):
            assert why.count(a) == 1, a
            why = why.replace(a, b)
    cat3 = f"(3) The {fy_now} outlook in words: '{ga['words']}' ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where restructuring costs and interest land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "public by that day's Xetra close" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "no evidence of the hour")
        tag = f"(the {same_day[-1]['quarter']} print, released the trading day before)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    # the name from the day it changed, until a later vintage carries it (the ACN, SPGI and SNW encoding)
    renames = [x for x in facts["company_names"] if h["published"] < x["published"] <= as_of]
    if renames:
        company = renames[-1]["name"]
    groups = [tuple(g) for g in h["groups"]]
    if latest["og_pct"] is None:                   # (BAS 2018-2021) the segment is no longer reported: the text must not announce its next figure
        for a, b in (("the next read on Oil & Gas EBIT ({_now(L['og_pct'], '%')} now)", "the next read on Chemicals EBIT ({_now(L['ch_pct'], '%')} now)"),
                     ("""_pr_move = f"Oil & Gas EBIT growth went from {_now(PREV_OG[0], '%')} ({PREV_OG[1]}) to {_now(L['og_pct'], '%')} ({L['quarter']})\"""",
                      """_pr_move = f"Oil & Gas EBIT is no longer reported (n/r, scored BASE); Chemicals EBIT growth is {_now(L['ch_pct'], '%')} ({L['quarter']})\"""")):
            assert engine.count(a) == 1, a
            engine = engine.replace(a, b)
    rt_ids = sorted({r["source"] for v in facts["rule_t"].values() for r in v["raw"].values()}, key=lambda s: int(s[2:]))
    ids = (rt_ids + list(h["sources"]) + [x["source"] for x in h["excluded_years"].values()] + [p["source"] for p in prints]
           + [public[i - 1]["source"]] + [g["source"] for g in guides] + [x["source"] for x in renames[-1:] + splits])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, BAS.DE (Xetra, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/BAS.DE/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "og_pct", "ch_pct", "ebit_margin", "ebit_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    og_text = f"Oil & Gas {h['prev_fy_og_pct']:+.1f}%, " if h["prev_fy_og_pct"] is not None else ""
    ch_text = f"Chemicals {h['prev_fy_ch_pct']:+.1f}%" if h["prev_fy_ch_pct"] is not None else "by segment not reported yet"      # (BAS 2022-2026)
    cash_text = f"{h['fcf_label']} year-end cash and cash equivalents €{h['cash_b']:.2f}B, " if h["cash_b"] is not None else ""
    volumes = f"Factors influencing sales: {latest['factors_note']}"
    lead_name, lead_v = groups[0][0], groups[0][1]
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    cash_return = h["cash_return_text"] + pre_split
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_bas.py from retro/facts/BAS.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BAS"
LISTED_SYMBOL = {R(listed)}          # {exchange}
YAHOO_SYMBOL = "BAS.DE"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); chemicals and oil & gas signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{split_note}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # outstanding at year-end after buybacks, millions{split_note.replace("÷", "×")}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {h["dividend_note"]}{split_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_OG         = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 4)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["shares_m"] / 1000:.4f}   # {latest["shares_basis"]}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}% (EBIT: {og_text}{ch_text}), {lead_name} {lead:.0f}% of {h['groups_basis'].split()[0]} sales; {q2} EBIT margin {latest['ebit_margin']:.2f}% ({latest['ebit_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{cash_text}{h['fcf_label']} free cash flow €{h['fcf_b']:.2f}B, dividend €{dividend:.2f} a year, {cash_return}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/BAS)")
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
