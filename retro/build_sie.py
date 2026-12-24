#!/usr/bin/env python3
"""
Build SIE retrospective models from the dated fact sheet (retro/facts/SIE.json).

Siemens (Xetra: SIE, euros; Yahoo SIE.DE): retro method r2 with the encodings of the European precedents (BAS's Xetra days, SNW's 20-F and 6-K
dates, SGO's like-for-like sales growth, IBE's net profit growth point) and of the industrial ones (orders and segment margins). For each date the builder
  1. selects only the history vintage, prints and outlooks whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "SIE"):
  - EPS is diluted EPS from continuing operations, each year from the latest 20-F public on AS_OF that prints it (IFRS from FY2005, U.S. GAAP before,
    German GAAP for FY1998); FY2000 and FY2001 are the company's own figures excluding special items; FY2008 is excluded with its days (one-off test),
  - the fiscal year ends on 30 September and keeps the company's label,
  - current-FY EPS: an outlook for the growth of income from continuing operations in numbers gives it, over the latest print's shares; else the last
    full year's stands (the rollover rule),
  - forward revenue growth: no outlook has a figure, so the latest quarter's growth adjusted for currency and portfolio effects, as the release prints it,
  - guided margin step: none.
2010-2013 (gen_sie_2010.py) adds: an outlook for the income from continuing operations in euros (its midpoint over the latest print's shares; words and one-sided
bounds keep the last figure); the dividend a Q4 release proposes; share buyback announcements as text until the next annual report; the four Sectors of
December 2011 as a vintage of its own day; the OSRAM spin-off as a 'distributions' record (the HON, DHR and SNW rule: earlier days stay as traded);
CLOUD, live from 2012-10-30, read on the annual report in force.
2014 (gen_sie_2014.py) adds the last two releases filed with the SEC, and the gate: from the next release's day on (NO_SOURCE_FROM) no permitted source holds
Siemens' results, so the builder refuses every date and lists it in GATE.md.

Output goes to staging/retrospective/SIE until the series is added to the archive (--out archive/retrospective/SIE).

Usage
  python3 retro/build_sie.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_sie.py --gate-md               # staging/retrospective/SIE/GATE.md: every weekly date, built or refused
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SIE/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "SIE.json")
ENGINE = os.path.join(HERE, "templates", "sie_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SIE")
SYMBOL = "SIE.DE"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"orders": (-37, -13, 11, 20), "op_margin": (-540, -230, 80, 310), "sales": (-31, -12, 8, 19),
                     "gross_margin": (-470, -200, 70, 270), "pretax_margin": (-1650, -750, 150, 480)}
RULE_T_KEYS = {"orders": 1, "op_margin": 10, "sales": 1, "gross_margin": 10, "pretax_margin": 10}      # rounding unit; higher is better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "orders_pct", "op_name", "op_margin",
              "op_margin_bp", "gross_margin", "gross_margin_bp", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "shares_m", "shares_basis",
              "organic_pct", "organic_note", "factors_note", "next_print", "fy_actual"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "income_growth", "income_base_m", "income_quote",
              "income_growth_range", "income_lo_m", "income_hi_m", "reading"}                                # (SIE 2010-2013) the second line
NO_SOURCE_FROM = "2014-07-31"         # the Q3 FY2014 release's day (financial calendar in the interim report filed 2014-05-09); none is filed with the SEC
RANGES = [("2008-01-01", "2009-12-31"), ("2009-12-31", "2013-12-31"), ("2014-01-06", "2017-12-31")]      # as built; each starts after the last built week
GATE_WHY = ("Siemens' results releases from Q3 FY2014 on (due 2014-07-31) are in no source that may be used: its SEC registration ended on 2014-05-16, and the terms of "
            "its own sites reserve their content")
DIST_KEYS = {"published", "effective", "yahoo_factor", "source", "kind", "note"}


def fiscal_year(day):
    """The fiscal year ends on 30 September and is named after the calendar year in which it ends."""
    d = dt.date.fromisoformat(day)
    return d.year + (d.month >= 10)


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions: the year before, the year)."""
    if k in ("orders", "sales"):
        a, b = r[k + "_m"]
        return round((b / a - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["sales_m"], r["profit_m"]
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
    m = lambda a, b: (r[a][0] / r[b][0] * 100, r[a][1] / r[b][1] * 100)
    want = {"sales_b": round(r["sales_m"][0] / 1000, 3), "sales_pct": g(r["sales_m"]), "orders_pct": g(r["orders_m"])}
    for k, a, b in (("op_margin", "op_profit_m", "op_sales_m"), ("gross_margin", "gross_m", "sales_m"), ("pretax_margin", "pretax_m", "sales_m")):
        x, x0 = m(a, b)
        want.update({k: round(x, 2), k + "_bp": round((x - x0) * 100, 1)})
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def check_price_basis(facts, px, as_of):
    """The closes as traded must give the yearly high and low close and the single closes that the reports public on AS_OF print."""
    pb = facts["price_basis"]
    public = lambda x: facts["sources"][x["source"]]["published"] <= as_of
    for y, v in pb["yearly_close_high_low"].items():
        if public(v):
            c = [x[2] for d, x in px.items() if d[:4] == y]
            assert abs(max(c) - v["high"]) < 0.011 and abs(min(c) - v["low"]) < 0.011, (y, "the SIE.DE prices are not the traded ones", max(c), min(c))
    for d, v in pb["single_closes"].items():
        assert not public(v) or abs(px[d][2] - v["close"]) < 0.006, (d, "the SIE.DE close is not the traded one", px[d][2])


def gate(as_of):
    """The reason a date cannot be built (None: it passes the gate)."""
    return GATE_WHY if as_of >= NO_SOURCE_FROM else None


def write_gate_md(days, facts, out):
    dates = [d for a, b in RANGES for d in weekly_dates(a, b, days, facts["prints"])]
    no = sum(1 for d in dates if gate(d))
    with open(os.path.join(out, "GATE.md"), "w", encoding="utf-8") as fh:
        fh.write("# SIE: the buildability gate\n\nGenerated by `retro/build_sie.py --gate-md` (retro/README.md, \"SIE 2014-2017\"). Each weekly date is built (its model is in this "
                 f"folder) or refused.\n\nThe reason is the same for every refusal: {GATE_WHY}. A model on such a date would show the release of 2014-05-07 as the latest one, "
                 "though the market had newer results.\n\n**What would reopen them:** the quarterly results releases from Q3 FY2014 on and the annual reports for FY2014 and later, from a "
                 "source whose robots.txt and terms permit this use.\n\n```\n"
                 + "".join(f"{d}  {'refused: no permitted source' if gate(d) else 'passes the gate (built)'}\n" for d in dates)
                 + f"{len(dates)} dates: {len(dates) - no} pass the gate, {no} refused\n```\n")
    print(f"GATE.md: {len(dates)} weekly dates, {no} refused")


def build(as_of, facts, raw, spx, engine, out):
    if gate(as_of):
        sys.exit(f"{as_of}: {gate(as_of)}")
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Xetra trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    splits = [x for x in facts["splits"] if x["effective"] <= as_of]
    assert all(yahoo.get(x["effective"]) == x["ratio"] and x["published"] <= x["effective"] for x in splits), "a split must match the price data"
    dists = [x for x in facts["distributions"] if x["effective"] <= as_of]      # (SIE 2010-2013) a spin-off is not a split
    for x in dists:
        assert set(x) == DIST_KEYS and x["published"] <= as_of, (as_of, x["effective"], "a distribution with no encoding yet, or not published yet")
        assert round(yahoo.get(x["effective"], 0), 6) == x["yahoo_factor"], (x["effective"], "the price series' factor of the distribution")
    unencoded = sorted(d for d in yahoo if d <= as_of and d not in {x["effective"] for x in splits + dists})
    if unencoded:
        sys.exit(f"{as_of}: the price series' factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the splits after AS_OF: the price as traded
    for x in dists:                                # undone for the days before it: every price stays as traded, the spun-off business included
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    if [x for x in facts["dividends"] if x["published"] <= as_of]:
        sys.exit(f"{as_of}: the SIE builder has no encoding for dividends yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    assert not splits, "a split needs its encoding first"
    events = [x for x in facts["events"] if h["published"] < x["published"] <= as_of]      # since the annual report in force, whose words replace them
    for x in events:
        assert x["kind"] == "share buyback" and set(x) == {"published", "source", "theme", "kind", "text"}, (as_of, "an event with no encoding yet")
    excluded = {int(y) for y in h["excluded_years"]}
    # an excluded year is a reported one: as the latest year it leaves the EPS history, not the calendar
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
            y = str(a["fy"])
            if a["fy"] <= max(reported(h)):                         # a year older than the vintage's ten stays out
                continue
            if a["excluded"]:                                       # a distorted latest year (method r2): only the year itself leaves
                h["excluded_years"] = {**h["excluded_years"], y: a["excluded"]}
                excluded.add(a["fy"])
            else:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"], revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     shares_m={**h["shares_m"], y: a["shares_m"]}, normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_op_margin=a["op_margin"], prev_fy_sales_growth=a["sales_growth"], prev_fy_orders_pct=a["orders_pct"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            if "dividend_annual" in a:                              # (SIE 2010-2013) the dividend the Q4 release proposes
                h.update(dividend_annual=a["dividend_annual"], dividend_note=a["dividend_note"])
    dividend = h["dividend_annual"]
    # the ten fiscal years to the latest one: a Q4 report's year beyond ten drops the earliest (the SNW and IBE rule); an excluded year counts
    y1 = max(reported(h))
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        h[k] = {y: v for y, v in h[k].items() if int(y) > y1 - 10}
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["orders_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlooks for the current fiscal year: words give no field; a growth figure for the income from continuing operations gives EPS ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "an outlook field with no encoding yet")
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS outlook, FY{last_fy % 100:02d}'s €{money(round(eps_now, 3))} stands"
    ig = [g for g in guides if g.get("income_growth") is not None or g.get("income_lo_m") is not None]
    if ig and ig[-1].get("income_lo_m") is not None:                    # (SIE 2010-2013) the income itself: its midpoint
        ig = ig[-1]
        lo, hi = ig["income_lo_m"], ig["income_hi_m"]
        eps_now = (lo + hi) / 2 / latest["shares_m"]
        eps_label = (f"{fy_e} outlook: income from continuing operations " + (f"€{lo / 1000:.1f} billion" if lo == hi else f"€{lo / 1000:.1f}-{hi / 1000:.1f} billion, its midpoint")
                     + f" over {latest['shares_m']:.1f}M shares, €{eps_now:.2f}")
    elif ig:                                                            # the net income rule: over the latest print's shares, minorities not deducted
        ig = ig[-1]
        income = ig["income_base_m"] * (1 + ig["income_growth"] / 100)
        eps_now = income / latest["shares_m"]
        eps_label = (f"{fy_e} outlook: income from continuing operations {ig['income_growth']:+g}% on €{ig['income_base_m']:,.0f}M, over "
                     f"{latest['shares_m']:.1f}M shares, €{eps_now:.2f}")
        if ig.get("income_growth_range"):
            eps_label = eps_label.replace(f"{ig['income_growth']:+g}%", "{:+g}% to {:+g}% (midpoint {:+g}%)".format(*ig["income_growth_range"], ig["income_growth"]))
    q2 = latest["quarter"][:2]
    g_now = latest["organic_pct"]
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue figure, {latest['quarter']} revenue growth adjusted for currency and portfolio effects",
                                        f"{q2} adjusted revenue growth", latest["quarter"])
    fwd_kind = f"no revenue figure in the outlook: {latest['quarter']} {latest['organic_note']}"
    fy_rev_label = f"{latest['quarter']} revenue growth adjusted for currency and portfolio effects, applied to the year"
    fwd = [g_now] * 2
    fy_rev_b = last_rev * (1 + g_now / 100)
    if ga:
        read = ga.get("reading")
        guide_text = f"{fy_now} outlook ({ga['doc']}): '{ga['words']}' — " + (
            (f"{read or 'no figure for revenue'}; " + (f"the {ig['doc']}'s " if ig is not ga else "") + f"'{ig['income_quote']}', used for {fy_e} EPS") if ig
            else read or "no figure for EPS or revenue")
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
    cyc = h["kind"] == "CYCLICAL"
    key_tail = (f"Siemens' own report {h.get('cycle_words', 'ties its markets to the investment cycle')};\n  the bear needs a full backlog to stop covering for it."
                if cyc else "The bear needs the order backlog to stop\n  covering for weaker demand.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    reads = h.get("theme_reads", {})                                # by theme, on the words of the annual report in force
    unread = [k for _, k, _ in live if k != "OFFSHORE" and k not in reads]
    if unread:
        sys.exit(f"{as_of}: read the live themes {unread} on Siemens' own reports first")
    why = (h["why"] + "; no disruption theme in the registry is live for an electrical engineering group on this date (OFFSHORE is scoped to IT services: "
           "Siemens' own IT services business is a small part of revenue and its report names no offshore competition for it), so the watch list is empty")
    if h.get("it_services"):                                        # (SIE 2010-2013) the IT services business has left the continuing operations
        a, b = why.index("Siemens' own IT services business"), why.index("), so the watch list is empty")
        why = why[:a] + h["it_services"] + why[b:]
    if [k for _, k, _ in live] == ["OFFSHORE", "CLOUD"]:            # (SIE 2010-2013) CLOUD, read on the report in force
        why = why.replace("), so the watch list is empty", f"; CLOUD, scoped to '{live[1][2]}', {reads['CLOUD']}), so the watch list is empty")
        assert reads["CLOUD"] in why
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"]), (as_of, "another live theme needs its encoding first")
    cat3 = f"(3) The {fy_now} outlook: '{ga['words']}' ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where restructuring, legal costs and equity stakes land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "no evidence of the hour")
        tag = f"(the {same_day[-1]['quarter']} print, released before the open that day)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    # the name from the day it changed, until a later vintage carries it (the ACN, SPGI and SNW encoding)
    renames = [x for x in facts["company_names"] if h["published"] < x["published"] <= as_of]
    if renames:
        company = renames[-1]["name"]
    groups = [tuple(g) for g in h["groups"]]
    rt_ids = sorted({r["source"] for v in facts["rule_t"].values() for r in v["raw"].values()}, key=lambda s: int(s[2:]))
    ids = (rt_ids + list(h["sources"]) + [x["source"] for x in h["excluded_years"].values()] + [p["source"] for p in prints]
           + [public[i - 1]["source"]] + [g["source"] for g in guides] + [x["source"] for x in renames[-1:] + splits + events + dists])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, SIE.DE (Xetra, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/SIE.DE/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "organic_pct", "orders_pct", "op_name", "op_margin", "op_margin_bp", "gross_margin",
                   "gross_margin_bp", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    cash_text = f"{h['fcf_label']} year-end cash and cash equivalents €{h['cash_b']:.2f}B, " if h["cash_b"] is not None else ""
    volumes = f"Volume: {latest['factors_note']}"
    lead = groups[0][1] / sum(v for _, v, _ in groups) * 100
    cash_return = "; ".join([h["cash_return_text"]] + [x["text"] for x in events])
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_sie.py from retro/facts/SIE.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "SIE"
LISTED_SYMBOL = {R(listed)}          # {exchange}
YAHOO_SYMBOL = "SIE.DE"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); orders, revenue and margin signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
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
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # outstanding on September 30, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {h["dividend_note"]}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_ORDERS     = {R(prev)}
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} new orders {h['prev_fy_orders_pct']:+.1f}%, revenue {h['prev_fy_sales_growth']:+.1f}%, segment profit margin {h['prev_fy_op_margin']:.2f}%; {groups[0][0]} {lead:.0f}% of {h['groups_basis'].split()[0]} revenue; {q2} {latest['op_name']} margin {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.1f}bp)")}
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
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: every weekly date, built or refused")
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SIE)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    if a.gate_md:
        write_gate_md(sorted(raw), facts, os.path.abspath(a.out))
    dates = list(a.dates)
    if a.weekly:
        w = weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
        dates += [d for d in w if not gate(d)]
        if refused := [d for d in w if gate(d)]:
            print(f"{len(refused)} dates refused, {refused[0]} .. {refused[-1]}: {GATE_WHY}")
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
