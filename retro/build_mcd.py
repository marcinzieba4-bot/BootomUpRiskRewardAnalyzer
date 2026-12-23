#!/usr/bin/env python3
"""
Build MCD retrospective models from the dated fact sheet (retro/facts/MCD.json).

The MCD sibling of build_tgt.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with
restaurant signals (retro/templates/mcd_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, outlooks and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's last split, two for one on 1999-03-08, lies inside the
     ten-year window but before every filing a per-share figure comes from, so closes are as traded and nothing is restated,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "MCD"):
  - EPS: diluted, from continuing operations; a year with a company figure without its one-off items uses that figure (1998, 2001, 2002, 2007),
  - current-FY EPS: the last full year's, because the company "does not provide specific guidance on earnings per share",
  - forward revenue growth: the latest quarter's revenue growth excluding currency translation, as the release states it,
  - no margin guide in numbers: no guided step, and the margin signal takes the latest quarter's change,
  - a Q4 release extends the history, and restates the year before, until the next 10-K.
The outlook's parts (openings, overhead, tax, capital spending) and the monthly sales releases are text or left out, never inputs.
The kind is DURABLE. The builder refuses events, and guides in numbers, until their encoding is decided. An outlook sentence on the results as a
whole that gives no figure of its own (July 2012, July and October 2013) is text like the rest of the outlook. So are the targets for 2016 of
2015-11-10 (Systemwide sales and operating income growth), figures that no input of the method takes, the outlook for 2021 in words ("low-to-mid 40%
range") and the comparable-sales updates before three releases of 2020. From 2017 each year takes the company's own EPS without its one-off items.
2022-2026: the 2023 outlook gives the operating margin as a level ("about 45%", from July "adjusted ... about 46%", from October "about 47%"): the guided
margin step of method r2, from the last full year's margin without its items; the other years' margins ("mid-to-high 40% range") stay words. From the first
quarter of 2022 the prints' operating margin takes the releases' own quarterly figure without the listed items. From 2024 the releases round to whole
millions. GLP1 joins the watch list from the first filing that names a weight-loss drug ('theme_events', 2026-02-12); text only, no factor pair.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it.

Output goes to staging/retrospective/MCD until the series is added to the archive (--out archive/retrospective/MCD).

Usage
  python3 retro/build_mcd.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_mcd.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_mcd.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_mcd.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_mcd.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_mcd.py 2008-01-29
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MCD/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "MCD.json")
ENGINE = os.path.join(HERE, "templates", "mcd_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MCD")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"comps": (-7, -2, 3, 7), "restaurant_margin": (-370, -200, -40, 120), "revenue_cc": (1, 4, 8, 12),
                     "systemwide_cc": (-3, 2, 7, 10), "op_margin": (-520, -270, -20, 200)}
RULE_T_KEYS = {"comps": (1, False), "restaurant_margin": (10, False), "revenue_cc": (1, False), "systemwide_cc": (1, False),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
LAST_SPLIT = "1999-03-08"          # Yahoo's date of the last split; every per-share fact comes from a filing after it


def rule_t(rt):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst; rounded
    half up to whole percent and to 10 bp. The two margin changes are first re-derived from the raw figures the fact sheet keeps, each change
    within one filing; the three growth rates are the company's published figures."""
    r1 = lambda x: round(x, 1) + 0.0
    raw = lambda k: rt[k]["raw"].items()
    op = lambda r, i: (r["op_income_m"][i] + r["charges_m"][i]) / r["revenue_m"][i]      # without the charges of 1996, 1998, 2001 and 2002
    want = {"comps": {y: r["comps"] for y, r in raw("comps")},
            "revenue_cc": {y: r["growth"] for y, r in raw("revenue_cc")}, "systemwide_cc": {y: r["growth"] for y, r in raw("systemwide_cc")},
            "restaurant_margin": {y: r1((r["expenses_m"][0] / r["sales_m"][0] - r["expenses_m"][1] / r["sales_m"][1]) * 1e4) for y, r in raw("restaurant_margin")},
            "op_margin": {y: r1((op(r, 1) - op(r, 0)) * 1e4) for y, r in raw("op_margin")}}
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        assert set(want[k]) == set(rt[k]["values"]) and all(abs(v - want[k][y]) < 0.11 for y, v in rt[k]["values"].items()), (k, "values differ from the raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(v[0] - (med - v[0])), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][t] for t in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    r = p["raw"]
    other = r.get("other_m", (0.0, 0.0))             # technology and licensing receipts, a line of total revenues from the first quarter of 2020
    whole = all(float(v).is_integer() for v in (*r["sales_m"], *r["franchised_m"], *r["revenue_m"]))      # whole millions, from the first quarter of 2024: three rounded lines
    for i in (0, 1):
        assert abs(r["sales_m"][i] + r["franchised_m"][i] + other[i] - r["revenue_m"][i]) < (1.6 if whole else 0.15), (p["quarter"], "revenue lines")
    m = [1 - r["expenses_m"][i] / r["sales_m"][i] for i in (0, 1)]
    o = [r["op_income_m"][i] / r["revenue_m"][i] for i in (0, 1)]
    want = {"revenue_b": r["revenue_m"][0] / 1000, "revenue_pct": (r["revenue_m"][0] / r["revenue_m"][1] - 1) * 100, "revenue_cc": r["growth_cc"],
            "restaurant_margin": m[0] * 100, "restaurant_margin_bp": (m[0] - m[1]) * 1e4, "franchised_margin": (1 - r["occupancy_m"][0] / r["franchised_m"][0]) * 100,
            "op_margin": o[0] * 100, "op_margin_bp": (o[0] - o[1]) * 1e4, "diluted_shares_m": r["diluted_shares_m"]}
    tol = {"revenue_b": 1e-4, "restaurant_margin": 0.006, "franchised_margin": 0.006, "op_margin": 0.006}
    for k, v in want.items():
        assert abs(p[k] - v) < tol.get(k, 0.051), (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart("MCD")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
             for v in chart.get("events", {}).get("splits", {}).values()}
    if facts["splits"] or any(LAST_SPLIT < d <= as_of for d in yahoo):
        sys.exit(f"{as_of}: a split after {LAST_SPLIT} needs its encoding first (the per-share facts published before it)")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    for y, s in [*h["eps_sources"].items(), *h["shares_sources"].items()]:
        assert LAST_SPLIT < facts["sources"][s]["published"] <= h["published"], (y, s, "a per-share figure from before the last split, or a later filing")
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it
    # stays in scope after the 10-K that follows it)
    first_fy = max(int(k) for k in h["eps_normalized"]) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json that is live by the end of 2026 is scoped to restaurants (OFFSHORE is scoped to IT services, CLOUD to
    # on-premise computing, ECOMMERCE to physical retail, STREAMING to television, ENERGY_TRANSITION to fossil fuels, EV to vehicles and fuel retail, CRYPTO to
    # payments and banks, GENAI to software, IT services and information). GLP1 is scoped to food demand (snacks, beverages): it joins the watch list, text only,
    # from the first company filing that names a weight-loss drug (the PEP and SBUX rule). Any other event needs its encoding decided first
    glp1 = [e for e in facts.get("theme_events", []) if e["published"] <= as_of]
    assert all(e["kind"] == "glp1_company_acknowledged" for e in glp1), (as_of, "a theme event without an encoding")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the MCD builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(map(int, h["eps_normalized"])):      # the 10-K vintage, once out, wins; a year older than it stays out
            y, re_ = str(a["fy"]), a.get("restates", {})
            merge = lambda k: {**h[k], **{z: v[k] for z, v in re_.items() if z in h[k]}, y: a[k]}
            h.update(fy_label=a["fy_label"], eps_normalized=merge("eps_normalized"), revenue_usd_b=merge("revenue_usd_b"), diluted_shares_m=merge("diluted_shares_m"),
                     normalization="; ".join(x for x in (h["normalization"], a["normalization_note"], a.get("restates_note")) if x),
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_comps=a["comps_pct"], prev_fy_restaurants=a["restaurants"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     net_interest_b=a["net_interest_b"], net_interest_note=f'FY{y[2:]} interest expense ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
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

    # ── the current fiscal year's outlook: no figure for EPS, revenue or a margin, so the last full year's EPS stands (the rollover rule) and BASE
    # takes the latest quarter's revenue growth excluding currency (the NKE, PEP and KO rule). A guide in numbers needs its encoding first
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    if any(k in g for g in guides for k in ("eps_guide", "rev_guide", "op_margin_guide_bp")):
        sys.exit(f"{as_of}: the MCD builder has no encoding for a guide in numbers; decide one first")
    last_fy = f"FY{(cur_fy - 1) % 100:02d}"
    eps_now = eps_hist[cur_fy - 1]
    eps_label = f"{fy_e} EPS, {last_fy}'s figure standing (no numeric guide)"
    fwd = [latest["revenue_cc"]] * 2
    fwd_label, fwd_short, fwd_period = f"no {fy_now} revenue guide, {latest['quarter']} revenue ex-currency", f"{latest['quarter'][:2]} revenue ex-currency", latest["quarter"]
    fwd_kind = f"no revenue guide in numbers: {latest['quarter']} revenue growth excluding currency translation, as the release states it ({latest['revenue_pct']:+.1f}% reported)"
    fy_rev, fy_rev_label = fwd, f"{latest['quarter']} revenue growth excluding currency applied to the year (no {fy_now} revenue guide in numbers)"
    standing = []
    if guides:
        g = guides[-1]
        guide_text = f"{fy_now} outlook ({g['doc']}): " + (f"'{g['no_figure']}'; " if g.get("no_figure") else "") + g["words"]
        standing += [x for x in guides[:-1] if x.get("standing")]       # targets for the year itself in figures no input uses (2016: Systemwide sales, operating income)
        guide_text += "".join(f"; targets of the {x['doc']}, standing: {x['standing']}" for x in standing)
    else:
        guide_text = f"{fy_now}: no outlook yet"
    # words on the current quarter's earnings in a monthly sales release, shown until that quarter is reported
    words = [w for w in facts["quarter_words"] if w["published"] <= as_of and (w["fy"], w["q"]) > (latest["fy"], latest["q"])]
    if words:
        guide_text += "; " + "; ".join(f"{w['quarter']} ({w['doc']}): {w['words']}" for w in words)
    # an operating margin level in numbers (2023) is the guided step, from the last full year's margin without its items; words give no step
    gm = next((g for g in reversed(guides) if "op_margin_guide_pct" in g), None)
    margin_guided = bool(gm)
    fy_margin_base = round(sum(gm["op_margin_guide_pct"]) / 2, 4) if gm else h["prev_fy_op_margin"]
    margin_note = (f"True: the {fy_now} operating margin as a level ('{gm['margin_quote']}', {gm['doc']}; {gm['margin_note']}), a guided step from {last_fy}'s {h['prev_fy_op_margin']}%; the signal takes the step"
                   if gm else "False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change")
    if gm:
        guide_text += f"; the margin level is a guided step from {last_fy}'s {h['prev_fy_op_margin']}%"

    # ── dividend: the latest declared rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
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
    fy = lambda d: min(int(d[:4]), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10)]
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

    # ── era-dependent text, from facts only: which disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = "Fewer guest visits with food and labor costs\n  still rising would do it."
    theme_summary = "no disruption theme has dated evidence"
    why = h["why"]
    if glp1:
        e, val_word = glp1[-1], "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        tail = "and no disruption theme is live for a restaurant company"
        assert why.count(tail) == 1
        why = why.replace(tail, "and the one live theme its filings tie to demand for its food, weight-loss drugs, is on the watch list")
        watch = [{"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                  "reason": f"Live: McDonald's own {e['doc']}, under '{e['heading']}', says '{e['risk_quote']}'. The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. "
                            "Re-file as DISRUPTION_EXPOSED (GLP1) only if dated evidence shows the market pricing lower demand from weight-loss drugs into McDonald's own multiple."}]
        stage, sig_name, trigger = "glp1", "Weight-loss drugs: watch list", "Smaller meals and fewer visits"
        theme_summary = "weight-loss drugs are live and company-acknowledged; no dated evidence ties the multiple to them"
    cat3 = (f"(3) Revenue excluding currency — {latest['revenue_cc']:+.0f}% in {latest['quarter']} against Systemwide sales {latest['systemwide_cc']:+.0f}%: "
            "restaurants sold to franchisees leave revenue and keep paying rent and royalties")
    cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.1f}bp): "
            "where overhead shows first")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]     # only a release made before the open can meet AS_OF's close
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, released before the open)"

    renames = [n for n in facts.get("company_names", []) if h["published"] < n["published"] <= as_of]
    company = renames[-1]["name"] if renames else h["company"]
    exchange = h["exchange"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides[-1:] + standing] + [w["source"] for w in words] + [e["source"] for e in glp1[-1:]]
           + ([dividend_src] if dividend_src else []) + [n["source"] for n in renames] + [public[i - 1]["source"]])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "MC0", "published": as_of, "title": "Yahoo Finance daily prices, MCD and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/MCD/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "revenue_b", "revenue_pct", "revenue_cc", "comps_pct", "systemwide_pct", "systemwide_cc", "restaurant_margin", "restaurant_margin_bp",
                   "franchised_margin", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    eps_note = (f"; operating margin: {latest['op_margin_note']}" if latest.get("op_margin_note") else "") + \
               (f"; EPS: {latest['eps_note']}" if latest.get("eps_note") else "")
    segs = ", ".join(f"{n} ${b:.2f}B {g:+.0f}%" for n, b, g in latest["segments"])
    comps_note = f" ({latest['comps_note']})" if latest.get("comps_note") else ""
    volumes = f"Segments (growth ex-currency): {segs}; comparable sales a year earlier {latest['comps_prior']:+.1f}%{comps_note}{eps_note}"
    # a shareholders' deficit (from the FY2016 10-K) is named as one
    equity = f"${h['equity_b']:.2f}B of equity" if h["equity_b"] >= 0 else f"a shareholders' deficit of ${-h['equity_b']:.2f}B"
    if h.get("groups_reported"):                  # the segments recast by an 8-K that gives revenues but no growth excluding currency
        label = '% ex-currency in {GROUPS_BASIS.split()[0]}"'
        assert engine.count(label) == 1
        engine = engine.replace(label, '% as reported in {GROUPS_BASIS.split()[0]}"')
    R = repr
    head = f'''#!/usr/bin/env python3
"""
MCD Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: MCD)  ·  {h["business_line"]}
Generated by retro/build_mcd.py from retro/facts/MCD.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "MCD"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); restaurant signals")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
NET_INTEREST_B = {h["net_interest_b"]}   # {h["net_interest_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Op margin, guided step" if margin_guided else "Operating margin change")}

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
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fy_rev) / 2 / 100):.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} total revenues {h['prev_fy_sales_growth']:+.1f}% on comparable sales {h['prev_fy_comps']:+.1f}%, {h['prev_fy_restaurants']}; {latest['quarter'].split()[0]} Company-operated margin {latest['restaurant_margin']:.2f}% ({latest['restaurant_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"Total debt ${h['debt_b']:.2f}B against {equity} at the end of {h['fcf_label']}, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MCD)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("MCD"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
