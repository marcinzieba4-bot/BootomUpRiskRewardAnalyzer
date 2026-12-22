#!/usr/bin/env python3
"""
Build AZN retrospective models from the dated fact sheet (retro/facts/AZN.json).

The AZN sibling of build_jnj.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with
health care signals (retro/templates/azn_engine.py.tmpl, the JNJ engine with AstraZeneca's own rule-T thresholds). For each as-of date
the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's AZN series is the New York line in
     dollars, and its factors after AS_OF are undone; a factor inside the P/E window or on or before AS_OF needs a split record, else
     the date is refused. Two are encoded: 2015-07-27, two ADSs to one ordinary share (every per-share fact published before it is halved for
     later dates, build_unp.on_basis, and the fact sheet stores later ones per ADS), and 2026-02-02, when the ordinary share itself replaces
     the ADS in New York (every per-ADS fact is doubled for later dates, and later ones are stored per ordinary share),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. EPS is IFRS diluted EPS as reported (one ADS is one ordinary share to 2015-07-26, half of one from
2015-07-27; the ordinary share itself trades from 2026-02-02); UK GAAP before 2003; the
company's figure before exceptional items where it lists any (1999-2002, 2004). Core EPS, which also removes recurring amortization,
is shown and never used. 2019 leaves the history from the FY2019 20-F on (2020-03-04), a distorted year by that report's figures, and 2021 from the Q4 2021 release on (2022-02-10). The method r2 inputs map as follows (retro/README.md, "AZN"):
  - current-FY EPS: every target excludes restructuring costs (2007) or is Core EPS (2008-2012; words only for 2013-2017 and 2020; numbers for 2018, 2019 and 2021; words for 2022-2026), shown only, so the last full year's
    EPS stands (the rollover rule),
  - forward revenue growth: the fiscal-year sales guide at constant exchange rates where it is a number (2007: 7 to 8 percent; 2009: 'in
    line with 2008 levels', read as 0%; none in 2010-2013; 2014 and 2015: 'in line with' the year before, 0%), until a later release replaces it by words; else the latest quarter's sales growth at constant
    exchange rates; plus the net buyback,
  - guided margin step: none; the margin signal takes the latest quarter's pre-tax margin change.
The P/E window starts on 1999-04-06, the merged company's first trading day (the AVGO listing rule), until ten years have passed.
No disruption theme in the registry is live for a health care company in 2008-2009 (OFFSHORE is scoped to IT services); the builder
refuses a later live theme until its reading for AstraZeneca is decided ('theme_reads' in the vintages). Revenue is the income statement's
headline line: sales to Q4 2014, total revenue (product sales and externalisation revenue) from Q1 2015; the gross margin stays on product sales.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with a results release, where it is
the first trading day after it. Every release came out before the New York open, most on a Thursday. Eight came on a Friday (2015-04-24,
2016-04-29, 2018-02-02, 2018-05-18, 2019-04-26, 2020-02-14, 2021-04-30, 2021-11-12), their week's last trading day, so the week's date is
the release day itself; that of 2020-04-29, a Wednesday, dates its week the Thursday. In 2022-2026 four more came on a Friday (2022-04-29,
2022-07-29, 2023-07-28, 2026-10-30) and six from a Monday to a Wednesday, each dating its week the next trading day.

Output goes to staging/retrospective/AZN until the series is added to the archive (--out archive/retrospective/AZN).

Usage
  python3 retro/build_azn.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_azn.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_azn.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_azn.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_azn.py --weekly 2022-01-01 2026-12-18      (the end date given, so that no model is made for an unfinished week)
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AZN/20*/ --no-index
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
from build_unp import money, pct_range  # noqa: E402
from build_unp import on_basis as _on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "AZN.json")
ENGINE = os.path.join(HERE, "templates", "azn_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "AZN")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us": (-23, -6, 10, 16), "intl": (1, 6, 12, 19), "sales": (1, 6, 11, 14),
                     "gross_margin": (-250, -60, 140, 190), "pretax_margin": (-600, -250, 100, 520)}
RULE_T_KEYS = {"us": (1, False), "intl": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def on_basis(facts, as_of):
    """build_unp.on_basis with the missing EPS of a year a Q4 print excludes (None, which it cannot divide) kept missing (FY2021)."""
    none = {i for i, p in enumerate(facts["prints"]) if "fy_actual" in p and p["fy_actual"]["eps_normalized"] is None}
    put = lambda f, v: {**f, "prints": [{**p, "fy_actual": {**p["fy_actual"], "eps_normalized": v}} if i in none else p for i, p in enumerate(f["prints"])]}
    out, ids = _on_basis(put(facts, 0.0), as_of)
    return put(out, None), ids


def fiscal_year(day):
    """AstraZeneca's fiscal year is the calendar year."""
    return int(day[:4])


def eps_rng(lo, hi):
    """an EPS range: '3.80-3.95'; a loss in parentheses: '(2.06)-(1.56)'"""
    m = lambda v: f"({money(-v)})" if v < 0 else money(v)
    return m(lo) if lo == hi else f"{m(lo)}-{m(hi)}"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["revenues_m"][1] / r["revenues_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_sales_m"], r["cost_of_sales_m"]     # the gross margin on sales
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["revenues_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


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
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    r = p["raw"]
    m, m0 = (r["ps_m"] - r["cos_m"]) / r["ps_m"] * 100, (r["ps_prior_m"] - r["cos_prior_m"]) / r["ps_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1),
            "us_pct": round((r["us_m"] / r["us_prior_m"] - 1) * 100, 1),
            "intl_pct": round((r["intl_m"] / r["intl_prior_m"] - 1) * 100, 1),
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": float(r["diluted_shares_m"])}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    # US plus the rest of the world add to the quarter's sales, this year and the year before
    assert abs(r["us_m"] + r["intl_m"] - r["ps_m"]) < 1.5 and abs(r["us_prior_m"] + r["intl_prior_m"] - r["ps_prior_m"]) < 1.5, \
        (p["quarter"], "US + rest of the world")


def geo(p, as_of):
    """A print's US and rest-of-world sales growth (each release's sales by region)."""
    return p["us_pct"], p["intl_pct"], p["geo_note"], None


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price on the AS_OF share basis: Yahoo's series times its factors after AS_OF
    chart = retro_tool.chart("AZN")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    # a split record must sit on a factor of the price data with its ratio, and every factor from the P/E window's first possible day to
    # AS_OF needs one (the NEE and ISRG encoding); per-share facts published before a split are restated by on_basis
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat():
             v["numerator"] / v["denominator"] for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(yahoo.get(s["effective"]) == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split record must match"
    starts = [v["pe_window_start"] for v in facts["history_vintages"] if v["published"] <= as_of and v["pe_window_start"]]
    lost = {d for d in yahoo if max([minus_years(as_of, 10)] + starts) < d <= as_of} - {s["effective"] for s in facts["splits"]}
    if lost:
        sys.exit(f"{as_of}: the price data has a factor the fact sheet does not encode ({sorted(lost)}); encode it first")
    assert not facts.get("distributions"), "a distribution needs its encoding first (the BMY and MAR rule)"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    # on_basis restates a dividend under its 'quarterly' key; AstraZeneca's facts are a full year's two payments ('annual')
    facts = {**facts, "dividends": [{**d, "quarterly": d["annual"]} for d in facts["dividends"]]}
    in_effect = [s for s in facts["splits"] if s["effective"] <= as_of]
    assert all(s["published"] <= as_of for s in in_effect), (as_of, "a split's source must be public")
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # a year excluded from the EPS history ('eps_excluded': a loss or a distorted latest year with no published figure excluding only
    # one-offs) is still reported (the NKE FY2018, XOM FY2020, BMY 2015 and LLY 2008 rule; in AZN 2019, from the FY2019 20-F, and 2021, from the Q4 2021 release)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 20-F that follows it)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is in scope for AstraZeneca in 2008-2026 (OFFSHORE is scoped to IT services, CLOUD, live
    # from 2012-10-30, to on-premise IT; ECOMMERCE, STREAMING and ENERGY_TRANSITION, live in 2015, EV and CRYPTO, live in 2020, GENAI, live 2022-11-30, name no health care business, and GLP1, live 2023-08-08, names devices and foods: each vintage's 'theme_reads'); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the AZN builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [c for c in facts.get("company_names", []) if c["published"] <= as_of]:
        sys.exit(f"{as_of}: the AZN builder has no encoding for a change of company name; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # from the change of the ADS ratio every per-share figure is per ADS; the notes quote the filings' own per-ordinary-share amounts
    per_ads = lambda t: t
    if in_effect:
        assert [s["ratio"] for s in in_effect] in ([2.0], [2.0, 0.5]), "two ratio changes are encoded: to half an ordinary share, and back to one"
    if len(in_effect) == 2:                     # the ordinary share itself trades: the company's own figures, per ordinary share
        sp = in_effect[1]
        ads = "American Depositary Shares, each representing half an ordinary share"
        h = {**h, "business_line": h["business_line"].replace(ads, f"ordinary shares, traded in New York directly from {sp['effective']}"),
             "normalization": f"per ordinary share, the share that trades in New York from {sp['effective']} ({sp['source']}): " + h["normalization"]}
        assert "ordinary shares, traded" in h["business_line"]
    elif in_effect:
        sp = in_effect[0]
        per_ads = lambda t: f"half the amount per ordinary share, two ADSs to one from {sp['effective']}, {sp['source']}: {t}"
        h = {**h, "business_line": h["business_line"].replace("each representing one ordinary share", "each representing half an ordinary share"),
             "normalization": (f"per ADS: every figure is half the company's per ordinary share, as two ADSs represent one from {sp['effective']} ({sp['source']}); "
                               "amounts in this note are per ordinary share: " + h["normalization"].replace(" (one ADS is one ordinary share)", ""))}
        assert "half an ordinary share" in h["business_line"]
    # a Q4 print's full-year actuals extend the annual history from its release until the next 20-F vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the 20-F vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # an excluded year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_us_pct=a["us_pct"], prev_fy_intl_pct=a["intl_pct"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})',
                     **({"revenue_label": a["revenue_label"]} if a.get("revenue_label") else {}))
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    us_now, intl_now, geo_note, geo_src = geo(latest, as_of)
    prev = (geo(public[i - 1], as_of)[0], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, ga, gx = stated("eps_guide"), stated("eps_adj"), stated("rev_withdrawn")
    gr = next((g for g in reversed(guides) if "rev_lc_pct" in g), None)      # the sales guide in numbers, at constant exchange rates
    assert ge is None, (as_of, "a statutory EPS guide needs its AZN reading first")
    # every EPS target excludes restructuring costs or is Core EPS: shown only, so the last full year's EPS stands (the rollover rule)
    eps_now = eps_hist[last_fy]
    why_adj = ("restructuring costs, which the company calls ongoing" if ga and ga["adj_measure"] != "Core EPS" else
               "restructuring costs and the amortization of acquired intangibles, which recur")
    why = (f"every {fy_e_s[:-1]} EPS target excludes {why_adj} (shown only)" if ga else "no numeric EPS guide yet")
    eps_label = (f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" +
                 "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy)))
    fy_prev_s = f"FY{max(rev) % 100:02d}"
    # a sales guide in numbers that a later release replaces by words is gone (the withdrawn-range rule): the words are shown
    withdrawn = bool(gx) and not (gr and gr["published"] > gx["published"])
    if gr and not withdrawn:
        # the fiscal-year sales guide at constant exchange rates: method r2's local-currency guide (no next-quarter guide)
        fwd = list(gr["rev_lc_pct"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide at constant exchange rates", f"{fy_now} guide", fy_now
        fwd_kind = f"fiscal-year sales growth of {pct_range(*fwd)} at constant exchange rates ({gr['doc']}; no next-quarter guide)"
        fy_rev_b = last_rev * (1 + sum(fwd) / 200)
        fy_rev_label = f"{fy_now} growth guide midpoint on {fy_prev_s}'s sales"
    else:
        # no sales guide in numbers: the latest quarter's sales growth at constant exchange rates, as the release states it (the NKE,
        # MSFT, BMY, LLY, AMGN and JNJ rule)
        gr = None
        q2 = latest["quarter"][:2]
        fwd = [latest["lc_pct"]] * 2
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} growth at constant exchange rates"
        fwd_short, fwd_period = f"{q2} CER growth", latest["quarter"]
        fwd_kind = (f"no sales guide in numbers" + (f" (now in words: '{gx['rev_withdrawn']}', {gx['doc']})" if withdrawn else "") +
                    f": {latest['quarter']} sales growth at constant exchange rates ({latest['lc_note']})")
        fy_rev_b = last_rev * (1 + latest["lc_pct"] / 100)
        fy_rev_label = f"{latest['quarter']} growth at constant exchange rates, applied to the year"
    if guides:
        bits = ["no statutory EPS range"] + \
               ([f"EPS ${eps_rng(*ga['eps_adj'])} {'excluding restructuring costs' if ga['adj_measure'] != 'Core EPS' else 'on the Core measure'} "
                 f"('{ga['adj_quote']}'{', per ordinary share' if in_effect else ''}; shown only: it excludes {why_adj})"] if ga else []) + \
               ([f"{gr['rev_label']} {pct_range(*fwd)} ('{gr['rev_quote']}', {gr['doc']})"] if gr else ["no sales guide in numbers"]) + \
               ([f"the sales guide is now in words ('{gx['rev_withdrawn']}', {gx['doc']})"] if withdrawn else []) + \
               list(dict.fromkeys(g["note"] for g in guides if g.get("note")))
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the last full year's two dividends, as the latest document states them (unequal payments; the IBE rule) ──
    divs = [(d["published"], d["quarterly"], d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    dividend_note = per_ads(dividend_note)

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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Generic entry after the patent expiries the annual reports name and price pressure drive the\n"
                "  decline, by the company's own account; the bear needs new products and cost cuts to stop covering them.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # to 2012-10-29 OFFSHORE alone is live, scoped to IT services (not a health care company); every later live theme needs its reading for
    # AstraZeneca first, decided on the annual reports' own words, in the vintage's 'theme_reads'
    reads = h.get("theme_reads", {})
    later = [(f, k, sc) for f, k, sc in live if k != "OFFSHORE"]
    missing = [k for _, k, _ in later if k not in reads]
    if missing:
        sys.exit(f"{as_of}: a live theme needs its scope reading for AstraZeneca first: {missing}")
    for _, k, _ in later:
        assert not reads[k]["acknowledged"] and not reads[k]["in_scope"], (k, "an in-scope theme needs its reading first")
    why = h["why"]
    if later:
        # from the first live theme after OFFSHORE, the "why" quotes every live theme's scope and its reading (the CB wording)
        why += "; live themes on AS_OF: " + "; ".join(
            f"{k} ('{sc}', live {f}): " + ("out of scope, IT services" if k == "OFFSHORE" else reads[k]["reading"])
            for f, k, sc in live)
    cat3 = (f"(3) {fy_now} EPS target {'on the Core measure' if ga['adj_measure'] == 'Core EPS' else 'excluding restructuring costs'} "
            f"${eps_rng(*ga['eps_adj'])} ({ga['doc']}; shown only)" if ga else f"(3) A numeric {fy_now} EPS guide — none yet")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where restructuring, amortization and impairment charges land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before it: before the open or during the session
    # (every release came out before the open; twelve came on a Friday, 2015-04-24 to 2026-10-30, so that day is the week's date)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day after the {same_day[-1]['quarter']} release, public before the open)"

    company, exchange = h["company"], h["exchange"]
    # the listing on AS_OF (display only): Nasdaq from 2020-09-25, the FY2019 20-F's NYSE before it (the PEP and HON 'listings' encoding)
    listing = [x for x in facts.get("listings", []) if x["published"] <= as_of and x["effective"] <= as_of]
    if listing:
        exchange = listing[-1]["exchange"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [x for p in prints for x in (p["source"], p.get("restated_source")) if x]
           + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + ([geo_src] if geo_src else []) + split_ids + [x["source"] for x in listing[-1:]])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, AZN (New York) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/AZN/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "us_pct", "intl_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    latest_view = {**latest, "us_pct": us_now, "intl_pct": intl_now}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    eps_note = latest.get("eps_note")
    if len(in_effect) == 1 and eps_note and "per ordinary share" not in eps_note:           # a print from before the change of ratio
        eps_note += "; amounts per ordinary share, two ADSs"
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = (f"US and rest-of-world sales: {geo_note}; sales growth at constant exchange rates {latest['lc_pct']:+.0f}% ({latest['lc_note']})"
               + (f"; {eps_note}" if eps_note else "") + (f"; {latest['note']}" if latest.get("note") else ""))
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest therapy area
    sw, gw_basis = "sales", "sales"
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
AZN Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: AZN)  ·  {h["business_line"]}
Generated by retro/build_azn.py from retro/facts/AZN.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "AZN"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); health care signals")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded{'' if in_effect else f' (Yahoo{chr(39)}s close x{fx:g}: its later factors undone)'}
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions{' of ADS equivalents, two to an ordinary share' if len(in_effect) == 1 else ''}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest_view.get(k) for k in latest_keys})}
PREV_US         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no pre-tax margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% (US sales {pv(h['prev_fy_us_pct'])}, rest of the world {pv(h['prev_fy_intl_pct'])}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and cash equivalents ${h['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/AZN)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("AZN"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
