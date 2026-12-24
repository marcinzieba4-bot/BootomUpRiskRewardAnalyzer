#!/usr/bin/env python3
"""
Build MBG retrospective models from the dated fact sheet (retro/facts/MBG.json).

Daimler AG (DaimlerChrysler AG to October 2007; Xetra: DAI, euros; Yahoo MBG.DE): retro method r2 with the encodings of the European precedents
(BMW's Xetra days, BAS's year-on-year signals and excluded years, SNW's sales growth without exchange rates and dates by EDGAR's acceptance).
For each as-of date the builder
  1. selects only the history vintage, prints and outlooks whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "MBG"):
  - EPS is basic EPS from continuing operations: U.S. GAAP to 2004 (without one-time effects as the company printed it for 1997-2002), IFRS from
    2005. 2003 (a loss without a published figure excluding its write-down) and 2008 (more than half of it taken by listed special items) are
    excluded, and their days leave the P/E window; the last full year in the history is then the one before (the NKE FY2018 rule),
  - current-FY EPS: no outlook gives one, so the last full year's stands (the rollover rule),
  - forward revenue growth: the 2007 revenue figure of the Q3 2007 report ('the same magnitude as in 2006 (EUR 99 billion)') until the year is
    reported; every other outlook is words or an EBIT bound (text), so the latest quarter's revenue growth on the company's own adjusted basis
    (exchange rates, in some reports also the consolidated group), or as reported where the release states the effect for the year only,
  - guided margin step: none (EBIT outlooks in euros are text),
  - a results release is an annual vintage of its own, replaced by the 20-F two weeks later,
  - preliminary quarterly figures (2009-10-19, 2010-04-19, 2010-07-16) are text until the full report: they hold no unit sales,
  - from the second quarter of 2010 (the company left the SEC) the releases print revenue to EUR 0.1 billion and unit sales to hundreds, with the car
    division's return on sales, which the signal uses as printed; a fourth quarter after 2009 is the year less its three quarters as published,
  - 2009 is a loss, also without its special items, and leaves the history like 2003 and 2008,
  - CLOUD, live from 2012-10-30, is read on the company's annual reports: they do not name it, so the watch list stays empty,
  - a date on which a year's results are out but its earnings per share are in no permitted source is refused (the fact sheet's 'refused', GATE.md),
  - a later report of the same quarter that changes its figures replaces the earlier print from its own day (Q4 2015),
  - ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are read on the annual reports like CLOUD,
  - an ad hoc release beside the outlook (the group's structure, a tax reform) is text,
  - from 2020 the cars' return on sales is that of the division that took them over with the vans ('ros_name'); unit sales keep their own lines,
  - 2019 is excluded like 2008 (listed items take more than half of its EPS), so 2018's EPS stands until the 2020 results,
  - a spin-off ('distributions') leaves the price on its first day: closes before it stay as traded, the last full year's EPS stands (the PFE and Upjohn
    seam, for a business of about a fifth of EPS), and volatility, beta and the 52-week range start on that day,
  - EV (2020-01-01) is in scope for a carmaker and read on each annual report's own words; it joins the watch list (text, a factor pair that nets to
    zero) when a report names a loss of demand for conventional vehicles (the F and BMW reading). CRYPTO (2020-10-21) is read like CLOUD,
  - a new company name and symbol ('company_names') show from the day their release is public,
  - from the Q4 2021 print the reports hold the operations that stay: truck unit sales are no longer reported, so that signal has no value, prints n/r
    and scores BASE (the rule for a figure that a company stops publishing); the return on sales is that of Mercedes-Benz Cars again from Q1 2022,
  - no report from 2022 on gives a figure for the currency effect, so BASE takes revenue growth as reported,
  - GENAI (2022-11-30) and GLP1 (2023-08-08) are read like CLOUD.

Output goes to staging/retrospective/MBG until the series is added to the archive (--out archive/retrospective/MBG).

Usage
  python3 retro/build_mbg.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_mbg.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_mbg.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_mbg.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_mbg.py --weekly 2022-01-01 2026-12-18
  python3 retro/build_mbg.py --gate-md                          # staging/retrospective/MBG/GATE.md
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MBG/20*/ --no-index
"""
import argparse
import copy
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "MBG.json")
ENGINE = os.path.join(HERE, "templates", "mbg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MBG")
SYMBOL = "MBG.DE"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"cars": (-5, -1, 3, 29), "trucks": (-24, -10, 3, 42), "revenue": (-19, -7, 4, 14),
                     "cars_ros": (-860, -440, -10, 540), "ebit_margin": (-1360, -690, -10, 540)}
RULE_T_KEYS = {"cars": 1, "trucks": 1, "revenue": 1, "cars_ros": 10, "ebit_margin": 10}      # rounding unit; higher is better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "revenue_b", "revenue_pct", "cars_pct", "trucks_pct",
              "cars_ros", "cars_ros_bp", "ebit_margin", "ebit_margin_bp", "eps_q", "eps_q_prior", "shares_m", "shares_basis", "lc_pct", "lc_note",
              "divisions_note", "next_print", "ros_name"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "revenue_b", "revenue_growth", "revenue_quote", "preliminary", "notice"}
THEME_SCOPES = {"CLOUD": "IT hardware, software and data centers", "ECOMMERCE": "physical retail", "STREAMING": "linear television",
                "ENERGY_TRANSITION": "oil, gas and coal", "CRYPTO": "payment networks, banks and exchanges",
                "GENAI": "software seats, IT services, information and content", "GLP1": "food, drink and medical devices"}             # what each live theme beside OFFSHORE displaces


@functools.lru_cache(maxsize=None)
def price_file(symbol):
    """The decoded price file, read once per run (nothing here changes it)."""
    return retro_tool.chart(symbol)


def money_eur(x):
    return f"{'-' if x < 0 else ''}€{abs(x):.2f}B"


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (the year before, the year)."""
    if k in ("cars", "trucks", "revenue"):
        a, b = r["units"]
        return round((b / a - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["revenue_m"], r["profit_m"]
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
    m = lambda e, s: [r[e][i] / r[s][i] * 100 for i in (0, 1)]
    (c, c0), (e, e0) = r.get("cars_ros_printed") or m("cars_ebit_m", "cars_revenue_m"), m("ebit_m", "revenue_m")   # the release's own return on sales first
    if r["trucks_units"][0] is None:                                   # the truck business has left the reports: no figure, no signal value
        assert p["trucks_pct"] is None, (p["quarter"], "a truck figure without its units")
    want = {"revenue_b": round(r["revenue_m"][0] / 1000, 3), "revenue_pct": g(r["revenue_m"]), "cars_pct": g(r["cars_units"]), "trucks_pct": g(r["trucks_units"]) if r["trucks_units"][0] is not None else None,
            "cars_ros": round(c, 2), "cars_ros_bp": round((c - c0) * 100, 1), "ebit_margin": round(e, 2), "ebit_margin_bp": round((e - e0) * 100, 1),
            "lc_pct": float(r["adjusted_growth"]) if r["adjusted_growth"] is not None else g(r["revenue_m"])}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def check_price_basis(facts, px, as_of):
    """The closes as traded must give the yearly high and low that the 20-Fs public on AS_OF print."""
    for y, x in facts["price_basis"]["yearly_close_high_low"].items():
        if facts["sources"][x["source"]]["published"] <= as_of:
            c = [v[2] for d, v in px.items() if d[:4] == y]
            assert abs(max(c) - x["high"]) < 0.006 and abs(min(c) - x["low"]) < 0.006, (y, "the MBG.DE prices are not the traded ones", max(c), min(c))
    for d, x in facts["price_basis"].get("period_end_close", {}).items():                       # from 2021 the fact sheets print the quarters' last closes
        if facts["sources"][x["source"]]["published"] <= as_of:
            assert abs(px[d][2] - x["close"]) < 0.006, (d, "the MBG.DE prices are not the traded ones", px[d][2])


def refused(as_of, facts):
    """The reason a date cannot be built (None: it passes the gate)."""
    return next((x["why"] for x in facts.get("refused", []) if x["from"] <= as_of < x["before"]), None)


def write_gate_md(facts, days, out):
    """GATE.md: the weekly dates of each refused stretch, with the reason and the document that would reopen them."""
    with open(os.path.join(out, "GATE.md"), "w", encoding="utf-8") as fh:
        fh.write("# MBG: the buildability gate\n\nGenerated by `retro/build_mbg.py --gate-md` (retro/README.md, \"MBG 2014-2017\"). Every weekly date not listed here is built.\n")
        for x in facts["refused"]:
            ds = [d for d in weekly_dates(x["from"], x["before"], days, facts["prints"]) if refused(d, facts)]
            fh.write(f"\nRefused: {', '.join(ds)} ({len(ds)} dates).\n\nReason: {x['why']}.\n\nWhat would reopen them: {x['reopens']}.\n")


def build(as_of, facts, raw, spx, engine, out):
    if refused(as_of, facts):
        sys.exit(f"{as_of}: refused, {refused(as_of, facts)}")
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Xetra trading day")
    chart = price_file(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    listed = sorted(dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values())
    spun = [x for x in facts["distributions"] if x["published"] <= as_of and x["effective"] <= as_of]      # a business that has left the share
    if [x for x in facts["splits"] if x["published"] <= as_of] or [d for d in listed if d <= as_of] != [x["effective"] for x in spun]:
        sys.exit(f"{as_of}: a split or another factor of the price series needs its encoding first")
    fx = {d: retro_tool.split_factor(chart, d) for d in (as_of, *[max(d for d in raw if d < x["effective"]) for x in spun])}
    factor = lambda d: next((fx[b] for b in sorted(fx) if d <= b), fx[as_of])
    one = fx[as_of]
    px = {d: tuple(v * one for v in hlc) for d, hlc in raw.items()} if not spun else {
        d: tuple(v * factor(d) for v in hlc) for d, hlc in raw.items()}   # the price as traded on the day
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for k in ("events", "dividends"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the MBG builder has no encoding for {k} yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    names = [x for x in facts["company_names"] if x["published"] <= as_of]                      # a new name and symbol, from their release
    if names:
        h.update(company=names[-1]["name"], listed_symbol=names[-1]["listed_symbol"])
    me = "Mercedes-Benz" if names else "Daimler"                       # the company in the model's own sentences
    dividend = h["dividend_annual"]
    excluded = {int(y) for y in h["excluded_years"]}
    # an excluded year is a reported one: as the latest year it leaves the EPS history, not the calendar
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["excluded_years"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    # a later report of the same quarter replaces the earlier print from its own day
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    public = [p for i, p in enumerate(public) if p["quarter"] not in [q["quarter"] for q in public[i + 1:]]]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    y1 = max(reported(h))                              # a results release is a vintage of its own, so no print extends the history
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        assert all(y1 - 10 < int(y) <= y1 for y in h[k]), (as_of, k, "the ten fiscal years to the latest one")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["cars_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlooks for the current fiscal year: words and EBIT bounds give no field; a revenue figure gives BASE (method r2) ──
    every = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in every:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "an outlook field with no encoding yet")
    guides = [g for g in every if "preliminary" not in g and "notice" not in g]
    notices = [g for g in every if "notice" in g]                      # ad hoc releases beside the outlook: text
    early = [g for g in every if "preliminary" in g and g["published"] > latest["published"]]      # preliminary figures of a quarter not yet reported
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS outlook, FY{last_fy % 100:02d}'s €{money(round(eps_now, 3))} stands"
    q2 = latest["quarter"][:2]
    sg = [g for g in guides if g.get("revenue_growth") is not None]
    if sg:
        sg = sg[-1]
        assert abs(sg["revenue_growth"] - round((sg["revenue_b"] / last_rev - 1) * 100, 1)) < 1e-9, (sg["doc"], "the revenue figure's growth")
        g_now = sg["revenue_growth"]
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue outlook", f"{fy_now} revenue outlook", fy_now
        fwd_kind = f"the {sg['doc']}: '{sg['revenue_quote']}'"
        fy_rev_label = f"{fy_now} revenue outlook of about €{sg['revenue_b']:g}B"
    else:
        g_now = latest["lc_pct"]
        how = "on the company's adjusted basis" if latest["raw"]["adjusted_growth"] is not None else "as reported"
        fwd_label, fwd_short, fwd_period = f"no {fy_now} revenue figure, {latest['quarter']} revenue growth {how}", f"{q2} revenue growth", latest["quarter"]
        fwd_kind = f"no revenue figure in the outlook: {latest['quarter']} {latest['lc_note']}"
        fy_rev_label = f"{latest['quarter']} revenue growth {how}, applied to the year"
    fwd = [g_now] * 2
    fy_rev_b = last_rev * (1 + g_now / 100)
    if ga:
        guide_text = (f"{fy_now} outlook ({ga['doc']}): " + (f"'{sg['revenue_quote']}', used for BASE; " if sg else "") + f"'{ga['words']}' — text, no EPS figure")
    else:
        guide_text = f"{fy_now}: no outlook yet"
    if early:
        guide_text += f". Preliminary {early[-1]['preliminary']} figures ({early[-1]['doc']}): '{early[-1]['words']}'; the full report is due"
    for g in notices:
        guide_text += f". Also: the {g['doc']}: '{g['words']}'"
    spun_notes = {x["name"]: x for x in facts.get("distribution_notes", []) if x["published"] <= as_of}     # what a later report says of a spin-off
    for x in spun:
        guide_text += f". {x['name']} has left the share: {spun_notes.get(x['name'], x)['note']}"
    margin_guided = False                          # no margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_ebit_margin"]

    # ── market statistics, prices truncated at AS_OF ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    yr = [d for d in days if d > minus_years(as_of, 1)]
    if spun and spun[-1]["effective"] in yr:          # the drop on a spin-off's first day is no return, and the range starts there
        since = yr.index(spun[-1]["effective"])
    else:
        since = 0
    low52, high52 = min(px[d][1] for d in yr[since:]), max(px[d][0] for d in yr[since:])
    common = [d for d in yr if d in spx]
    steps = [i for i in range(1, len(common)) if not any(common[i - 1] < x["effective"] <= common[i] for x in spun)]
    ra = [math.log(px[common[i]][2] / px[common[i - 1]][2]) for i in steps]
    rm = [math.log(spx[common[i]][2] / spx[common[i - 1]][2]) for i in steps]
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
    ref = min(yr[since:], key=lambda d: px[d][2])

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Daimler's own reports describe its truck markets as cyclical;\n"
                "  the bear needs cars and trucks to turn down together.")
    trucks = latest["trucks_pct"] is not None                          # the reports still hold the truck business
    if spun and not trucks:
        key_tail = ("The truck business has left the Group: the bear needs\n"
                    "  car demand and margins to turn down together.")
    elif spun:
        key_tail = ("The truck business has left the share; the last reported quarter still\n"
                    "  holds it. The bear needs car demand and margins to turn down together.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    readings = {r["theme"]: r for r in facts.get("theme_readings", []) if r["published"] <= as_of}     # the latest reading of each theme
    ev = next((sc for _, k, sc in live if k == "EV"), None)            # in scope for a carmaker: its own sentences below
    if [k for _, k, _ in live if k != "OFFSHORE" and k not in readings]:
        sys.exit(f"{as_of}: read the live themes {[k for _, k, _ in live]} on the company's own reports first")
    named = [k for _, k, _ in live if k in THEME_SCOPES]
    cloud = [readings[k] for k in named] + ([readings["EV"]] if ev else [])
    assert len(live) == 1 + len(named) + bool(ev), (as_of, "a live theme without wording", live)
    scoped = "OFFSHORE is scoped to IT services" + "".join(f"{', ' if n == 0 else '; '}{k} to {THEME_SCOPES[k]}, and {readings[k]['text']}" for n, k in enumerate(named))
    why = (h["why"] + f"; no disruption theme in the registry is live for a vehicle maker on this date ({scoped}), so the watch list is empty")
    if ev:
        e, val = readings["EV"], "a premium to its own history" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        why = h["why"] + f"; EV is scoped to '{ev}', so it is in scope for a carmaker"
        if not e.get("acknowledged"):
            why += f", but not on the watch list: {e['text']}"
            theme_summary = "EV is live and in scope, but the latest annual report names no loss of demand for combustion-engine vehicles"
        else:
            why += f", and the {e['doc']} puts it on the watch list: {e['text']}. No dated evidence shows that the market prices it for {me}"
            watch = [{"theme": "EV", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: {me}'s own {e['doc']} says that {e.get('risk_lead', 'traffic restrictions in cities')} '{e['risk_quote']}'. The stock trades at {close / eps_now:.1f}x {fy_e_s}, "
                                 f"{val}. Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence shows the market pricing electric-vehicle substitution of "
                                 f"{me}'s combustion-engine profits specifically.")}]
            factors = [(f"Electrified vehicles of its own: {me} sells them as well", 0.2, 0.10), (f"EV shift ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
            sig_name, trigger = f"EV shift: net effect on {me}'s profit", "Demand moves to electric vehicles faster than margins adapt"
            theme_summary = "EV is live and company-acknowledged; no dated evidence ties the multiple to it"
        why += f"; no other disruption theme in the registry is live for a vehicle maker on this date ({scoped})"
    cat3 = f"(3) The {fy_now} outlook in words: '{ga['words']}' ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    cat4 = (f"(4) Group EBIT margin — {latest['ebit_margin']:.2f}% in {latest['quarter']} ({latest['ebit_margin_bp']:+.1f}bp): "
            "where special items and associated companies land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "public by that day's Xetra close" in same_day[-1]["release_time"] or "it counts from the next" in same_day[-1]["release_time"], (
            as_of, same_day[-1]["quarter"], "no evidence of the hour")
        tag = f"(the {same_day[-1]['quarter']} print, released the trading day before)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    groups = [tuple(g) for g in h["groups"]]
    rt_ids = sorted({r["source"] for v in facts["rule_t"].values() for r in v["raw"].values()}, key=lambda s: int(s[2:]))
    ids = (rt_ids + h["history_sources"] + list(h["sources"]) + [x["source"] for x in h["excluded_years"].values()] + [p["source"] for p in prints]
           + [public[i - 1]["source"]] + [g["source"] for g in every])
    ids += [r["source"] for r in cloud] + [i for x in spun for i in x["sources"] + spun_notes.get(x["name"], {"sources": []})["sources"]]
    ids += [x["source"] for x in names]
    # a source's present address (hosted_at) stays in the fact sheet: its host can carry a name of a later day
    sources = [dict(id=i, **{k: v for k, v in facts["sources"][i].items() if k != "hosted_at"}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, MBG.DE (Xetra, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/MBG.DE/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "revenue_b", "revenue_pct", "lc_pct", "cars_pct", "trucks_pct", "cars_ros", "cars_ros_bp",
                   "ebit_margin", "ebit_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    # what the release gives before the 20-F: no balance sheet line, so the line leaves the text
    cash_text = f"{h['fcf_label']} year-end cash and cash equivalents €{h['cash_b']:.2f}B, " if h["cash_b"] is not None else ""
    fcf_text = f"{h['fcf_label']} industrial free cash flow {money_eur(h['fcf_b'])}, " if h["fcf_b"] is not None else ""
    growth_text = f"{h['fy_label']} revenue {h['prev_fy_revenue_growth']:+.1f}%, " if h["prev_fy_revenue_growth"] is not None else ""
    volumes = latest["divisions_note"]
    lead_name, lead_v = groups[0][0], groups[0][1]
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    cash_return = h["cash_return_text"]
    paid = f"dividend €{dividend:.2f} a year" if dividend else ""        # a year without a dividend: the text of the vintage says so
    paid_text = f"{paid}, {cash_return}" if paid else cash_return
    paid_line = f"{paid}; {cash_return}" if paid else cash_return
    R = repr
    business = spun[-1]["business_line"] if spun else h["business_line"]
    cars_name = latest.get("ros_name", "Cars")                          # the division whose return on sales the reports print
    engine = engine.replace("Cars return on sales", f"{cars_name} return on sales")
    if names:
        engine = engine.replace("with Daimler's own signals", "with the company's own signals")
    if not trucks:                                                      # wording only: the signal keeps its place and scores BASE
        for old, new in (('("Daimler Trucks unit sales", ', '("Truck unit sales (left the Group)", '), ('"Freight falls and fleets stop ordering"', '"No longer reported by the Group"'),
                         ("f\"Trucks {_now(L['trucks_pct'], '%')}; ", 'f"'), ("unit sales: Cars {_now(L['cars_pct'], '%')}, \"", "unit sales: Cars {_now(L['cars_pct'], '%')}; \""),
                         ("the bear case needs truck unit sales ({_now(L['trucks_pct'], '%')} now) and the other divisions to fall\n  with it.",
                          "the bear case needs vans and financial services to fall\n  with it."),
                         ("A maker of cars and trucks with", "A maker of cars and vans with")):
            assert engine.count(old) == 1, old
            engine = engine.replace(old, new)
    truck_text = f" and Trucks {h['prev_fy_trucks_pct']:+.1f}%" if h["prev_fy_trucks_pct"] is not None else ""
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {business}
Generated by retro/build_mbg.py from retro/facts/MBG.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "MBG"
LISTED_SYMBOL = {R(listed)}          # {exchange}
YAHOO_SYMBOL = "MBG.DE"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); vehicle-maker signals")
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average number outstanding (basic), millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_ebit_margin"]}   # Group EBIT margin, {h["prev_fy_ebit_margin_note"]}
CHECK_EBIT_MARGIN = {h["prev_fy_ebit_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {h["dividend_note"]}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_CARS       = {R(prev)}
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
SHARE_GAIN_TEXT = {R(f"Franchise: {growth_text}unit sales Mercedes-Benz Cars {h['prev_fy_cars_pct']:+.1f}%{truck_text} in {h['fy_label']}, {lead_name} {lead:.0f}% of {h['groups_basis'].split()[0]} revenue; {q2} {cars_name} return on sales {latest['cars_ros']:.2f}% ({latest['cars_ros_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{cash_text}{fcf_text}{paid_text}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(paid_line)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MBG)")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: the refused dates")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    if a.gate_md:
        write_gate_md(facts, sorted(raw), os.path.abspath(a.out))
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        if a.weekly and refused(d, facts):
            print(f"{d}  refused: {refused(d, facts)}")
            continue
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
