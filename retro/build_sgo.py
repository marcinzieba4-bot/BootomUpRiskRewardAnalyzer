#!/usr/bin/env python3
"""
Build SGO retrospective models from the dated fact sheet (retro/facts/SGO.json).

Compagnie de Saint-Gobain (Euronext Paris: SGO, euros; Yahoo SGO.PA): the SNW builder on Paris trading days (retro method r2) with a
building-materials company's facts. For each as-of date the builder
  1. selects only the history vintage, prints, objectives, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "SGO"):
  - EPS is the company's recurring EPS, which leaves out only one-off items (disposal results, exceptional write-downs, the glass fines),
    from the ten-year table of the latest document de référence; a results release adds its year until the next document,
  - current-FY EPS: every objective is in words or one-sided, so none gives a field and the last full year's EPS stands,
  - a print is a quarter's sales; the results are half-yearly, so each print carries the latest half published by its day,
  - forward revenue growth: no sales guide, so the latest quarter's like-for-like growth where its document states one, else its
    reported growth,
  - guided margin step: none; the margin signal takes the latest half's operating margin change,
  - prices are as traded and per-share figures as published: the rights issue of February 2009 restates neither,
  - from the 2013 results EPS is recurring net income over the shares in issue at year-end, the basis of the company's own ten-year table
    (last printed in the 2013 document); the count comes from its notice of capital and voting rights,
  - from the 2019 results the cash measure is EBITDA less net financial expense and tax: the company no longer prints its cash flow,
  - an operating margin range for the year (2023 only) is method r2's guided margin step while it is the objective in force; a floor is not.

Output goes to staging/retrospective/SGO until the series is added to the archive (--out archive/retrospective/SGO).

Usage
  python3 retro/build_sgo.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_sgo.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_sgo.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_sgo.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_sgo.py --weekly 2022-01-01 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SGO/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "SGO.json")
ENGINE = os.path.join(HERE, "templates", "sgo_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SGO")
SYMBOL = "SGO.PA"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# the factors Yahoo books on SGO.PA (the 4-for-1 split of June 2002; none for the 2009 rights issue): any other needs its encoding first
YAHOO_FACTORS = {"2002-06-27": 4.0}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-14, -2, 9, 29), "op_margin": (-120, -70, -30, 80), "op": (-19, -5, 8, 30), "rec": (-16, -3, 10, 33),
                     "cf": (-21, -8, 6, 23)}
RULE_T_KEYS = {"sales": (1, False), "op_margin": (10, False), "op": (1, False), "rec": (1, False), "cf": (1, False)}  # (unit, lower is better)
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "released", "release", "release_time", "raw", "sales_b", "sales_pct", "lfl_pct",
              "lfl_quote", "lfl_translation", "fwd_pct", "fwd_note", "half", "results_new", "op_margin", "op_margin_bp", "op_pct", "rec_pct",
              "rec_m", "rec_prior_m", "cf_pct", "shares_m", "next_print", "fy_actual", "shares_source"}      # the last from the Q4 2013 print
GUIDE_OPTIONAL = {"measure", "range_pct",      # a numeric range for a figure the method has no field for (SGO 2014-2017)
                  "margin_pct"}                # an operating margin range for the year: the guided margin (SGO 2022-2026)
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "translation"}
NOTE_KEYS = {"kind", "published", "source", "text"}
SOURCE_KEYS = ("published", "filed", "title", "url", "supports")      # the register's file names carry later deposit dates: never printed
# what a results release's full year replaces in the vintage until the next document de référence
NOTE_KINDS = ("fine", "rights", "shares", "packaging", "basis", "sika", "cyber",      # shares and packaging from 2010, the next three from 2014
              "portfolio", "writedown", "asbestos")      # from 2018
ACTUAL_KEYS = ("prev_fy_op_margin", "prev_fy_op_margin_note", "prev_fy_rec_margin", "prev_fy_sales_growth", "prev_fy_op_growth",
               "prev_fy_rec_growth", "tax_rate", "tax_note", "fcf_label", "cf_b", "fcf_b", "net_debt_b", "groups", "groups_basis")


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions, the year before first)."""
    if k == "op_margin":
        (a0, a1), (p0, p1) = r["sales_m"], r["op_m"]
        return round((p1 / a1 - p0 / a0) * 10000, 1)
    return round((r["m"][1] / r["m"][0] - 1) * 100, 2)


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
    """Re-derive a print's rates from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r, h = p["raw"], p["raw"]["half"]
    m, m0 = h["op"][0] / h["sales"][0] * 100, h["op"][1] / h["sales"][1] * 100
    up = lambda k: round((h[k][0] / h[k][1] - 1) * 100 + 0.0, 1)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100, 1), "op_pct": up("op"),
            "rec_pct": up("rec"), "cf_pct": up("cf"), "rec_m": h["rec"][0], "rec_prior_m": h["rec"][1],
            "fwd_pct": p["sales_pct"] if p["lfl_pct"] is None else p["lfl_pct"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert abs(p["sales_pct"] - (r["rev_m"] / r["rev_prior_m"] - 1) * 100) < 0.0555, (p["quarter"], "reported sales growth")


def check_price_basis(facts, px, as_of):
    """The prices must be as traded: the yearly high, low and last price the document de référence prints."""
    pb = facts["price_basis"]
    if facts["sources"][pb["source"]]["published"] > as_of:
        return
    for y, want in pb["yearly_high_low_close"].items():
        dd = sorted(d for d in px if d[:4] == y)
        have = [max(px[d][0] for d in dd), min(px[d][1] for d in dd), px[dd[-1]][2]]
        assert all(abs(a - b) < 0.011 for a, b in zip(have, want)), (y, "the SGO.PA prices are not as traded", have, want)
    for k in ("price_basis_2010_2013", "price_basis_2014_2017", "price_basis_2018_2021", "price_basis_2022_2026"):      # highs and lows: Yahoo lacks the last session of 2010, 2012 and 2015
        pb = facts[k]
        for y, want in pb["yearly_high_low"].items():
            if facts["sources"][pb["sources"][y]]["published"] <= as_of:
                dd = [d for d in px if d[:4] == y]
                have = [max(px[d][0] for d in dd), min(px[d][1] for d in dd)]
                assert all(abs(a - b) < 0.011 for a, b in zip(have, want)), (y, "the SGO.PA prices are not as traded", have, want)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Paris trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
               for v in chart.get("events", {}).get("splits", {}).values()}
    assert factors == YAHOO_FACTORS, (as_of, "the price series' factors differ from the encoded ones", factors)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # the close times the later splits: the price as traded
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for k in ("events", "splits", "distributions", "company_names"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the SGO builder has no encoding for {k} yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the 10-K vintage, once out, wins
            y = str(a["fy"])
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"], revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     shares_m={**h["shares_m"], y: a["shares_m"]}, normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})', **{k: a[k] for k in ACTUAL_KEYS})
    # the ten fiscal years to the latest one: a results release's year beyond ten drops the earliest (the IBE, HON, UPS, WM and TMO rule)
    while len(h["eps_normalized"]) > 10:
        y0 = min(h["eps_normalized"], key=int)
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            h[k] = {y: v for y, v in h[k].items() if y != y0}
        h["extended"] += f" (FY{y0[2:]} leaves: the ten fiscal years to the latest one)"
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── objectives for the current fiscal year: words or one-sided figures, so none gives a field (the UNP 2016 and UNH rules) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) - GUIDE_OPTIONAL == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet")
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]                    # the last full year's recurring EPS stands (the rollover rule)
    # (SGO 2014-2017) a range for the operating result is not EPS, sales or a margin: it fills no field either
    ranged = f"the objective is a range for {ga['measure']}, not EPS" if ga and ga.get("measure") else ""
    # (SGO 2022-2026) a range for the year's operating margin, while it is the objective in force: its midpoint is the guided margin (the BMW rule)
    margin = ga.get("margin_pct") if ga else None
    if margin:
        ranged = "the objective is an operating margin range, not EPS"
    eps_label = (f"{fy_e}: " + (ranged or "the objectives are words or a floor, no figure" if ga else "no objective for the year yet")
                 + f", FY{last_fy % 100:02d}'s recurring €{money(eps_now)} stands")
    # no sales guide: the latest quarter's like-for-like growth where its document states one, else the reported growth
    q2 = latest["quarter"][:2]
    basis = "reported" if latest["lfl_pct"] is None else "like-for-like"
    g_now = latest["fwd_pct"]
    fwd = [g_now] * 2
    fwd_label = f"no {fy_now} sales guide, {latest['quarter']} {basis} sales growth"
    fwd_short, fwd_period = f"{q2} {basis} sales", latest["quarter"]
    fwd_kind = f"no sales guide: {latest['quarter']} {latest['fwd_note']}"
    fy_rev_b = last_rev * (1 + g_now / 100)
    fy_rev_label = f"{latest['quarter']} {basis} sales growth, applied to the year"
    guide_text = (f"{fy_now} objective ({ga['doc']}): '{ga['words']}' (translation: {ga['translation']}); " + (f"{ranged}, sales or a margin: no field" if ranged else "no figure to use") if ga
                  else f"{fy_now}: no objective yet")
    margin_guided = bool(margin)                   # no operating margin guide in numbers: no guided step
    fy_margin_base = round(sum(margin) / 2, 3) if margin_guided else h["prev_fy_op_margin"]
    if margin_guided:
        guide_text = guide_text.replace(f"{ranged}, sales or a margin: no field", f"its midpoint, {fy_margin_base:.1f}%, against {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}% is the guided margin step")
    # the latest dated note of each kind: the European Commission's glass fines, the 2009 rights issue; from 2010 the shares paid as
    # dividend or cancelled, and the packaging division's listing and sale; from 2014 the basis of EPS, Sika and the cyber-attack
    kinds = {}
    for n in facts["notes"]:
        assert set(n) == NOTE_KEYS and n["kind"] in NOTE_KINDS, (n, "a note with no encoding yet")
        if n["published"] <= as_of:
            kinds[n["kind"]] = n
    notes = [kinds[k] for k in NOTE_KINDS if k in kinds]

    # ── dividend: the latest annual dividend proposed, from the latest document that states one ──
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
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr")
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
    key_tail = ("Construction and industrial markets drive the decline;\n  the bear needs energy savings and renovation demand to stop covering it.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    # (SGO 2010-2013) CLOUD (live 2012-10-30) is read on the words of the document de référence in force: the reading of the vintage's date
    reads = {t["theme"]: t for t in facts["theme_reads"] if t["published"] == h["published"]}
    assert all(k == "OFFSHORE" or (k in reads and (reads[k]["applies"] is False or k == "ECOMMERCE")) for _, k, _ in live), (
        as_of, "read the live themes on the company's own documents first", live)
    scoped = "OFFSHORE is scoped to IT services"
    if any(k == "CLOUD" for _, k, _ in live):
        scoped = (f"of the live themes, OFFSHORE is scoped to IT services and CLOUD to on-premise hardware, storage and databases; {reads['CLOUD']['text']}")
    empty = "so the watch list is empty"
    ec = reads["ECOMMERCE"] if any(k == "ECOMMERCE" for _, k, _ in live) else None
    if ec:                                             # (SGO 2014-2017) live 2015-01-01, STREAMING 2015-08-04, ENERGY_TRANSITION 2015-12-12
        others = [reads[k]["text"] for _, k, _ in live if k in ("STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")]      # the last four live from 2020-01-01, 2020-10-21, 2022-11-30 and 2023-08-08
        scoped = "; ".join(["of the live themes, OFFSHORE is scoped to IT services and CLOUD to on-premise hardware, storage and databases",
                            reads["CLOUD"]["text"], *others, ec["text"]])
    if ec and ec["applies"]:
        # the LOW and ACN CLOUD rule: the company names online trade itself, no dated evidence of a market read: the watch list, a factor
        # pair that nets to zero and the theme signal left at 2/4, so only text changes
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage, empty = "ecommerce", "so ECOMMERCE is on the watch list, for the distribution division"
        watch = [{"theme": "ECOMMERCE", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Saint-Gobain's own {ec['doc']} says that online trade '{ec['quote']}' (translation: {ec['translation']}). At the same "
                             f"time {ec['offering']}. The stock trades at {close / eps_now:.1f}x {fy_e_s}: {val_word}. Re-file as "
                             "DISRUPTION_EXPOSED (ECOMMERCE) only if dated evidence shows the market pricing online substitution of its building "
                             "distribution specifically.")}]
        factors = [(f"Online sales: {ec['offering']}", 0.2, 0.10), (f"Online competition ({ec['doc']}): {ec.get('factor', 'lower barriers to entry')}", -0.2, 0.10)]
        sig_name = "E-commerce: effect on distribution"
        trigger = "Online sellers take building distribution"
        theme_summary = "e-commerce is live and named by the company; no dated evidence ties the multiple to it"
    why = ("glass, building materials and their distribution, sold mostly to construction and renovation; " + h["why"]
           + ("; online trade is the one live theme in the registry that touches the group (" if watch else
              "; no disruption theme in the registry is live for a building-materials company on this date (") + scoped + "), " + empty)
    cat3 = f"(3) The {fy_now} objective: {ga['translation']} ({ga['doc']})" if ga else f"(3) The {fy_now} objective — none given yet"
    cat4 = (f"(4) Recurring net income — €{latest['rec_m']:,.0f}M in {latest['half']} ({latest['rec_pct']:+.1f}%): what is left after "
            "interest and restructuring")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "public by that day's Paris close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public by the close)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [x for p in prints for x in (p["source"], p.get("shares_source")) if x] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + [n["source"] for n in notes])
    sources = [dict(id=i, **{k: facts["sources"][i][k] for k in SOURCE_KEYS}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, SGO.PA (Euronext Paris, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/SGO.PA/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lfl_pct", "half", "op_margin", "op_margin_bp", "op_pct", "rec_pct", "rec_m",
                   "rec_prior_m", "cf_pct")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    volumes = f"Sales in {latest['quarter']}: {latest['fwd_note']}"
    lead_name, lead_v = max(((n, v) for n, v, _ in groups), key=lambda x: x[1])
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_sgo.py from retro/facts/SGO.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "SGO"
LISTED_SYMBOL = {R(listed)}          # {exchange}, the primary listing
YAHOO_SYMBOL = "SGO.PA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); building-materials signals")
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
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # in issue at year-end, millions ({h.get("shares_note", "recurring net income / recurring EPS")})
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_REC_MARGIN = {h["prev_fy_rec_margin"]}   # recurring net income / sales, %, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided year margin step" if margin_guided else h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: an operating margin range for the year, so BASE adds the guided margin step and the signal uses it" if margin_guided else "False: no operating margin guide in numbers, so no guided step; the signal uses the latest half's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}%, operating result {h['prev_fy_op_growth']:+.1f}%, recurring net income {h['prev_fy_rec_growth']:+.1f}%; {lead_name} {lead:.0f}% of sales; {latest['half']} operating margin {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end net debt €{h['net_debt_b']:.2f}B, {h['fcf_label']} cash flow €{h['cf_b']:.2f}B, €{h['fcf_b']:.2f}B after industrial investment, dividend €{dividend:.2f} a year")}
VOLUMES_TEXT    = {R(volumes)}
DATED_NOTES     = {R([n["text"] for n in notes])}
CAPITAL_RETURN  = {R(f"dividend €{dividend:.2f} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SGO)")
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
