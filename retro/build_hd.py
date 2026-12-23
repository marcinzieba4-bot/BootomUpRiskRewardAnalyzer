#!/usr/bin/env python3
"""
Build HD retrospective models from the dated fact sheet (retro/facts/HD.json).

The HD sibling of build_low.py and build_tgt.py: the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, with home-improvement-retail signals in the LOW layout (retro/templates/hd_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis (Yahoo's split-adjusted series times
     any split after AS_OF),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Home Depot's fiscal year N ends on the Sunday nearest January 31 of N+1 (fiscal 2007 ended 2008-02-03, 53 weeks). The method r2 inputs map
as follows (retro/README.md, "HD"):
  - current-FY EPS: the fiscal-year guide. The company guides EPS as a percent change; the fact sheet turns it into dollars on the
    prior-year figure it is measured from, and takes the adjusted form once the company gives one,
  - forward revenue growth: the fiscal-year net sales guide in numbers, else the latest quarter's net sales growth as published (without
    the extra week where the release states it),
  - the fiscal-year operating margin guide, in basis points or as a level ("approximately 8 percent"), is the guided step, from the prior
    year's margin on the guide's own basis; words ("flat to slightly up") give no step, and the margin signal then takes the latest quarter's change.
Words and one-sided bounds leave the last figure standing. EPS and margins leave out the charges the company itself sets apart, wherever
it publishes the figure without them. A Q4 print may restate the year before it on a new basis ('restates': continuing operations), until
the next 10-K vintage carries it. An inventory comparison across the sale of a business is not reported (n/r) and scores BASE.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it.

Output goes to staging/retrospective/HD until the series is added to the archive (--out archive/retrospective/HD).

Usage
  python3 retro/build_hd.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_hd.py 2008-02-27
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/HD/<AS_OF>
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
from build_unp import money, on_basis, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "HD.json")
ENGINE = os.path.join(HERE, "templates", "hd_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "HD")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"comps": (-9, -3, 4, 10), "gross_margin": (-180, -70, 30, 120), "revenue": (7, 11, 14, 27),
                     "inventory_gap": (26, 13, 1, -13), "op_margin": (-220, -80, 50, 110)}
RULE_T_KEYS = {"comps": (1, False), "gross_margin": (10, False), "revenue": (1, False), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Home Depot's fiscal year n ends on the Sunday nearest January 31 of n+1."""
    d = dt.date(n + 1, 1, 31)
    return min((d + dt.timedelta(days=k) for k in range(-3, 4)), key=lambda x: x.weekday() != 6)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to."""
    d = dt.date.fromisoformat(day)
    return d.year if d > fiscal_year_end(d.year - 1) else d.year - 1


def eps_rng(lo, hi):
    """an EPS range: '3.13-3.17', or one figure for a point"""
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def pct_level(lo, hi):
    return f"{lo:g}%" if lo == hi else f"{lo:g}-{hi:g}%"


def rate(x):
    """a dividend rate: two decimals, three where the rate has them ($0.945 a year)"""
    return f"{x:.2f}" if round(x, 2) == round(x, 7) else f"{x:.3f}"


def bp_range(lo, hi):
    return f"{lo:+g}bp" if lo == hi else f"{lo:+g} to {hi:+g}bp"


def rule_t(rt):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst; rounded
    half up to whole percent and points and to 10 bp. Every value but comparable store sales (a published figure) is first re-derived from
    the raw figures the fact sheet keeps, each change within one filing."""
    r2 = lambda x: round(x + 1e-12, 2) + 0.0
    g = lambda v: (v[1] / v[0] - 1) * 100
    raw = lambda k: rt[k]["raw"].items()

    def growth(y, r):                              # without fiscal 2001's extra week, on either side of the change
        a, c = r["net_sales_m"]
        x = r.get("extra_week_m", 0)
        return g((a - (x if y == "2002" else 0), c - (x if y == "2001" else 0)))

    bp = lambda r, k: (r[k][1] / r["net_sales_m"][1] - r[k][0] / r["net_sales_m"][0]) * 1e4
    want = {"revenue": {y: r2(growth(y, r)) for y, r in raw("revenue")},
            "gross_margin": {y: r2(bp(r, "gross_profit_m")) for y, r in raw("gross_margin")},
            "inventory_gap": {y: r2(g(r["inventory_m"]) - growth(y, r)) for y, r in raw("inventory_gap")},
            "op_margin": {y: r2(bp(r, "operating_income_m")) for y, r in raw("op_margin")}}
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        assert k == "comps" or all(abs(v - want[k][y]) < 0.011 for y, v in rt[k]["values"].items()), (k, "values differ from the raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][t] for t in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth, margins and inventory growth from its raw published figures (they must match)."""
    r = p["raw"]
    m, m0 = r["gp_m"] / r["margin_rev_m"] * 100, r["gp_prior_m"] / r["margin_rev_prior_m"] * 100
    o, o0 = r["op_m"] / r["margin_rev_m"] * 100, r["op_prior_m"] / r["margin_rev_prior_m"] * 100
    # a release's own growth without the extra week ('company_growth_pct') replaces the reported one, as in rule T
    sp = r.get("company_growth_pct", round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1))
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": sp, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1),
            "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1), "diluted_shares_m": r["diluted_shares_m"]}
    if r["inv_prior_m"] is None:                   # no comparable year-ago inventory: no growth rate
        assert p["inventory_pct"] is None and p["inventory_gap_pp"] is None, p["quarter"]
    else:
        want["inventory_pct"] = round((r["inv_m"] / r["inv_prior_m"] - 1) * 100, 1)
        want["inventory_gap_pp"] = round(want["inventory_pct"] - sp, 1)
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price of the window on the AS_OF share basis: Yahoo's split-adjusted series times the splits after AS_OF
    chart = retro_tool.chart("HD")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it
    # stays in scope after the 10-K that follows it)
    first_fy = max(int(k) for k in h["eps_normalized"]) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a home improvement retailer before 2015 (ECOMMERCE, scoped to physical retail, from
    # 2015-01-01). The one encoding decided (retro/README.md, "HD 2014-2017"; the LOW, WMT and TGT rule): each 10-K's competition risk factor on
    # online retailers (ecommerce_company_acknowledged) puts ECOMMERCE on the watch list from the theme's live date, a 10-K's wording replaced
    # by the next 10-K's. A vintage from a recast 8-K ('events_from') keeps the words of the 10-K it recasts. Any other event kind needs its
    # encoding decided first
    since = h.get("events_from", h["published"])
    events = [e for e in facts["events"] if e["published"] <= as_of and (since <= e["published"] or "doc" not in e)]
    if any(e["kind"] != "ecommerce_company_acknowledged" for e in events):
        sys.exit(f"{as_of}: the HD builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    themes = retro_tool.load_taxonomy()["themes"]
    events = [e for e in events if themes[e["theme"]]["live_from"] <= as_of]      # a theme counts only from its live date
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(map(int, h["eps_normalized"])):      # the 10-K vintage, once out, wins; a year older than it stays out
            y = str(a["fy"])
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_comps=a["comps_pct"], prev_fy_stores=a["stores"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     net_interest_b=a["net_interest_b"], net_interest_note=f'FY{y[2:]} interest, net ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            # a Q4 print may restate the year before it on a new basis ('restates': continuing operations), until the next vintage
            for yy, x in p.get("restates", {}).items():
                assert yy in h["eps_normalized"] and yy in h["revenue_usd_b"], (p["quarter"], yy, "restates a year outside the history")
                h.update(eps_normalized={**h["eps_normalized"], yy: x["eps_normalized"]}, revenue_usd_b={**h["revenue_usd_b"], yy: x["revenue_usd_b"]},
                         normalization=f'{h["normalization"]}; {p["restates_note"]}')
    # the ten fiscal years to the latest one, a Q4 print's year included ("Adding dates", step 4)
    first = max(map(int, h["eps_normalized"])) - 9
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        h[k] = {y: x for y, x in h[k].items() if int(y) >= first}
        assert len(h[k]) == 10, (as_of, k, "needs ten fiscal years")
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["comps_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(eps_hist) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # a guide may withdraw fields of its year ('withdrawn': the Q1 FY20 release, the WMT, LOW and RCL rule): each is void in every earlier
    # guide for that year, and so are earlier words about it, so only a later guide can state it again (first used in HD 2018-2021)
    wd = next((g for g in reversed(guides) if g.get("withdrawn")), None)
    void = {k: wd["published"] for k in wd["withdrawn"] + ["fy_words"]} if wd else {}
    stated = lambda k: next((g for g in reversed(guides) if k in g and g["published"] >= void.get(k, "")), None)
    ge, gr, gw, grw = stated("eps_guide"), stated("rev_guide"), stated("fy_words"), stated("rev_words")
    gmw = stated("margin_words")
    # the operating margin guide in numbers (the LOW rule): one field in either form, a level in percent or a change in basis
    # points; the last figure stands through words, one-sided bounds and a single quarter's figure
    gm = next((g for g in reversed(guides) for k in ("op_margin_guide_pct", "op_margin_guide_bp") if k in g and g["published"] >= void.get(k, "")), None)
    if gw and ge and gw["published"] < ge["published"]:
        gw = None                            # a later figure replaces words about an earlier one
    if grw and gr and grw["published"] < gr["published"]:
        grw = None
    last_fy = f"FY{(cur_fy - 1) % 100:02d}"
    if ge:                                   # a figure stands until a later figure replaces it; later words are shown beside it
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_label = f"{fy_e} EPS, guide {'midpoint' if ge['eps_guide'][0] != ge['eps_guide'][1] else 'figure'}"
    else:                                    # no numeric EPS guide: the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[cur_fy - 1]
        eps_label = f"{fy_e} EPS, {last_fy}'s figure standing (" + (f"the {wd['doc']} withdrew the guide)" if wd else "no numeric guide)")
    if gr:                                   # no next-quarter guide in numbers: the fiscal-year sales growth guide
        fwd, fwd_label, fwd_short, fwd_period = gr["rev_guide"], f"{fy_now} sales growth guide", f"{fy_now} guide", fy_now
        fwd_kind = "fiscal-year sales growth guide (no next-quarter guide in numbers)"
    else:                                    # no guide in numbers: the latest quarter's growth as published (LOW, SHW, WMT)
        fwd = [latest["sales_pct"]] * 2
        weeks = " on equal weeks" if latest.get("growth_note") else ""
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} net sales{weeks}"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} sales", latest["quarter"]
        fwd_kind = f"no sales guide in numbers: {latest['quarter']} net sales growth" + (f" ({latest['growth_note']})" if weeks else " as reported")
    fy_rev = gr["rev_guide"] if gr else fwd
    fy_rev_label = (f"{fy_now} sales growth guide" if gr else f"{latest['quarter']} net sales growth applied to the year (no {fy_now} sales guide in numbers)")
    fy_rev_base, fy_rev_base_label = (gr["rev_guide_base_b"], gr["rev_guide_base_note"]) if gr and "rev_guide_base_b" in gr else (h["revenue_usd_b"][str(cur_fy - 1)], last_fy)
    if guides:
        bits = [f"EPS ${eps_rng(*ge['eps_guide'])} ({ge['eps_guide_note']}; {ge['doc']})" if ge else
                f"no {fy_now} EPS figure: '{wd['withdrawn_quote']}' ({wd['doc']})" if wd else f"no {fy_now} EPS figure"]
        if gr:
            bits.append(f"sales {pct_range(*gr['rev_guide'])} ({gr['rev_guide_note']}; {gr['doc']})")
        if gm:
            bits.append("operating margin " + (pct_level(*gm["op_margin_guide_pct"]) if "op_margin_guide_pct" in gm else bp_range(*gm["op_margin_guide_bp"]))
                        + f" ({gm['margin_note']}; {gm['doc']})")
        if gmw and not gm:
            bits.append(f"operating margin {gmw['margin_words']} ({gmw['doc']}; words, no guided step)")
        if gw:
            bits.append(f"{gw['fy_words']} ({gw['doc']}; words, " + ("the figure stands)" if ge else "no figure)"))
        if grw:
            bits.append(f"sales: {grw['rev_words']} ({grw['doc']}; words, " + ("the range stands)" if gr else "no range)"))
        guide_text = f"{fy_now} guide: " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    margin_guided = bool(gm)                       # no margin guide in numbers: no guided step
    fy_margin_base = prev_margin = h["prev_fy_op_margin"]
    prev_margin_note, margin_note = h["prev_fy_op_margin_note"], "False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change"
    if gm:                                         # the step runs from the base the guide states (the ACN and LOW restated-base rule)
        prev_margin = gm["fy_margin_guide_base"]
        fy_margin_base = round(sum(gm["op_margin_guide_pct"]) / 2 if "op_margin_guide_pct" in gm else prev_margin + sum(gm["op_margin_guide_bp"]) / 200, 3)
        prev_margin_note = gm["fy_margin_guide_note"]
        if prev_margin != h["prev_fy_op_margin"]:
            prev_margin_note += f"; {h['prev_fy_op_margin']} in the history: {h['prev_fy_op_margin_note']}"
        margin_note = f"True: a numeric operating margin guide ({gm['doc']}), so BASE adds the guided step and the signal uses it"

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
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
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

    # ── era-dependent text: no disruption theme is live before ECOMMERCE ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Housing and home improvement spending drive demand, by the\n"
                "  company's own account; the bear needs expenses to deleverage while comparable store sales fall.")
    theme_summary = "no disruption theme has dated evidence"
    why = h["why"]
    if h.get("why_theme_tail"):                    # from the FY2013 vintage the theme clause follows the theme's status on AS_OF
        why += "; no disruption theme is live for it"
    for e in events[-1:]:
        # the latest 10-K's risk factor puts ECOMMERCE on the watch list (company-acknowledged, no market read). The factor pair nets to zero
        # and the theme signal stays at 2/4, so only text changes. The registry's market-pricing event names no home improvement retailer, so it
        # is quoted from its date and re-files nothing (the WMT, LOW, COST and TGT reading)
        mp = [x for x in themes[e["theme"]]["pit_evidence"] if x["date"] <= as_of]
        mp_txt = (f" The theme registry dates the market's pricing of e-commerce to {mp[-1]['date']} ({mp[-1]['event']}), evidence that "
                  "names no home improvement retailer." if mp else "")
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "ecommerce"
        watch = [{"theme": "ECOMMERCE", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Home Depot's own {e['doc']} says '{e['risk_quote']}' At the same time {e['offering']}. "
                             f"The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}.{mp_txt} Re-file as DISRUPTION_EXPOSED "
                             "(ECOMMERCE) only if dated evidence shows the market pricing online substitution of Home Depot's store "
                             "sales specifically.")}]
        factors = [(f"Online channels: {e['offering_short']} — Home Depot sells online itself", 0.2, 0.10),
                   (f"Online competition ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
        sig_name = "E-commerce: net effect on store sales"
        trigger = "Online and multichannel rivals take share faster than Home Depot's own online sales grow"
        theme_summary = "e-commerce competition is live and company-acknowledged; no dated evidence ties the multiple to it"
        assert h.get("why_theme_tail"), "a vintage before FY2013 states that no theme is live"
        why = h["why"] + ("; ECOMMERCE is live (from 2015-01-01) and its risk factor on online retailers puts it on the watch list: "
                          "company-acknowledged, with no dated evidence that the market prices it for Home Depot")
    cat3 = (f"(3) {fy_now} EPS guide ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" + (" and the words since" if gw else "") if ge else
            f"(3) A numeric {fy_now} EPS guide again — the {wd['doc']} withdrew it" if wd else f"(3) A numeric {fy_now} EPS guide — none yet")
    cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.1f}bp): "
            "where expense deleverage shows first")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]     # only a release made before the open can meet AS_OF's close
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, released before the open)"

    renames = [n for n in facts.get("company_names", []) if h["published"] < n["published"] <= as_of]
    company = renames[-1]["name"] if renames else h["company"]
    exchange = h["exchange"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + split_ids + [n["source"] for n in renames] + [public[i - 1]["source"]]
           + [p["inventory_source"] for p in [latest] if p.get("inventory_source")]
           + [i for p in prints for i in p.get("extra_sources", [])]      # a second filing a print's text rests on (HD 2018-2021)
           + [g["base_source"] for g in guides if g.get("base_source")])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "HD0P", "published": as_of, "title": "Yahoo Finance daily prices, HD and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/HD/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "comps_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    eps_note = (f"; {latest['margin_note']}" if latest.get("margin_note") else "") + \
               (f"; EPS {latest['eps_note']}" if latest.get("eps_note") else "")
    wk_txt = f"; growth: {latest['growth_note']}" if latest.get("growth_note") else ""
    inv_txt = f" {latest['inventory_pct']:+.1f}% year on year" if latest["inventory_pct"] is not None else ""
    inv_txt += f" ({latest['inventory_note']})" if latest.get("inventory_note") else ""
    volumes = (f"Volumes: {latest['volumes']}; {latest['comps_note']}; inventory ${latest['raw']['inv_m'] / 1000:.2f}B{inv_txt}{wk_txt}{eps_note}")
    stores_txt, comps_fy = h["prev_fy_stores"], f"comparable store sales {h['prev_fy_comps']:+.1f}%"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
HD Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: HD)  ·  {h["business_line"]}
Generated by retro/build_hd.py from retro/facts/HD.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "HD"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); home-improvement-retail signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's split-adjusted close x{fx:g})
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # operating margin, {prev_margin_note}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
NET_INTEREST_B = {h["net_interest_b"]}   # {h["net_interest_note"]}
CONS_DIVIDEND = {rate(dividend)}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_COMPS      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_note}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_base * (1 + sum(fy_rev) / 2 / 100):.2f}
FY_REVENUE_BASE_B, FY_REVENUE_BASE_LABEL = {fy_rev_base}, {R(fy_rev_base_label)}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}% on {comps_fy}, {stores_txt}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"Cash ${latest['cash_b']:.2f}B at {latest['period_end']}, {h['fcf_label']} free cash flow {'-' if h['fcf_b'] < 0 else ''}${abs(h['fcf_b']):.2f}B, dividend ${rate(dividend)} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/HD)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("HD"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
