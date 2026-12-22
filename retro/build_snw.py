#!/usr/bin/env python3
"""
Build SNW retrospective models from the dated fact sheet (retro/facts/SNW.json).

sanofi-aventis (Euronext Paris: SAN, euros; the series key SNW is its Xetra symbol; Yahoo SAN.PA): the MRK builder's pharmaceutical
rules (retro method r2) on Paris trading days (the IBE and BMW reading). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "SNW"):
  - EPS is IFRS diluted EPS: the company's 'adjusted' EPS also removes the amortization of the intangibles acquired with Aventis,
    which recurs every year, so it is shown and never used (the PFE, BMY, LLY and MRK rule),
  - current-FY EPS: every guide is a growth rate of that adjusted EPS, so none gives a field and the last full year's IFRS EPS
    stands (the rollover rule),
  - forward revenue growth: no sales guide, so the latest quarter's sales growth excluding exchange rates (the MRK rule),
  - guided margin step: none; the margin signal takes the latest quarter's pre-tax margin change,
  - the history and the P/E window start with 2004, the first IFRS year (the IBE reading).

From 2010 (retro/README.md, "SNW 2010-2013"):
  - the outlooks are growth rates of the company's 'business' EPS (each guide's 'measure'), which also removes recurring amortization,
  - the European line is Western Europe from the Q2 2010 release and the FY2010 20-F ('eu_label'); only the label changes, the
    thresholds stand,
  - Sanofi from the filing of 2011-05-09 that announces the change of name ('company_names'), until a later vintage carries it,
  - from 2012-10-30 each vintage reads the live themes on its own 20-F's words ('theme_reads').

From 2014 (retro/README.md, "SNW 2014-2017"):
  - the history holds the ten fiscal years to the latest one, so a Q4 release's year beyond ten drops the earliest (the IBE rule),
  - Europe again from the Q1 2016 release and the FY2016 20-F (Western and Eastern Europe without Russia, Turkey and neighbours),
  - sales leave out Animal Health from the Q4 2015 release; EPS stays the total attributable to equity holders.

From 2018 (retro/README.md, "SNW 2018-2021"):
  - EPS from FY2017 is the IFRS figure the statements print without the Animal Health line, which then holds only the exchange's gain,
  - Consumer Healthcare is a third segment from the FY2017 20-F, and the releases of 2020 drop the Emerging Markets line.

From 2022 (retro/README.md, "SNW 2022-2026"):
  - the EUROAPI shares distributed on 2022-05-06 are a 'distributions' record, not a split (the MRK Organon rule): closes stay as traded,
  - Opella, held for sale from the Q4 2024 release, leaves sales, margins and free cash flow (the Merial reading) and, from FY2025, EPS too:
    the discontinued line then holds the gain, and the statements print an EPS from continuing operations (the FY2017 rule),
  - net sales are guided from the Q4 2024 release: words are shown and give no field (the UNP 2016 rule); a figure ('sales_growth') gives
    BASE until a release replaces it by words ('sales_withdrawn', the MMM 2020 rule).

Output goes to staging/retrospective/SNW until the series is added to the archive (--out archive/retrospective/SNW).

Usage
  python3 retro/build_snw.py --weekly 2008-01-01 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SNW/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "SNW.json")
ENGINE = os.path.join(HERE, "templates", "snw_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SNW")
SYMBOL = "SAN.PA"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# the one factor on SAN.PA (retro_tool.add_unlisted_factor), encoded by the 'distributions' record of its day (SNW 2022-2026)
YAHOO_FACTORS = {"2022-05-06": 1.005463}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us": (-8, 4, 16, 33), "eu": (-6, 1, 8, 12), "sales": (-4, 4, 12, 87),
                     "gross_margin": (-1520, -720, 80, 490), "pretax_margin": (-1230, -590, 60, 710)}
RULE_T_KEYS = {"us": (1, False), "eu": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "us_pct", "eu_pct",
              "geo_note", "gross_margin", "gross_margin_bp", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "shares_m",
              "lc_pct", "lc_note", "next_print", "prior_source", "fy_actual", "eu_label"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "adj_growth", "adj_quote"}
GUIDE_KEYS_2010 = GUIDE_KEYS | {"measure", "excludes"}      # (SNW 2010-2013) the measure an outlook is a growth rate of
GUIDE_KEYS_2022 = {"sales_words", "sales_growth", "sales_quote", "sales_withdrawn"}      # (SNW 2022-2026) the net sales guide, optional
DIST_KEYS = {"published", "effective", "yahoo_factor", "source", "kind", "note"}
# (SNW 2010-2013) the engine's words for the European line, once the company's own line is Western Europe
EU_WORDS = (('"European sales growth"', '"Western European sales growth"'), ('f"Europe {_now(', 'f"Western Europe {_now('),
            ("that European growth (", "that Western European growth ("))


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions; U.S. and Europe: the comparable-basis growth the 20-F states)."""
    if k in ("us", "eu"):
        return r["stated_pct"]
    if k == "sales":
        return round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["sales_m"], r["gross_profit_m" if k == "gross_margin" else "pretax_m"]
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
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    m, m0 = r["gp_m"] / r["rev_m"] * 100, r["gp_prior_m"] / r["rev_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    rep = round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": rep, "us_pct": r["us_stated_pct"], "eu_pct": r["eu_stated_pct"],
            "lc_pct": round(rep - r["fx_points"], 1) if r["fx_points"] is not None else r["total_stated_pct"],
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "shares_m": r["shares_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert abs(r["us_m"] + r["eu_m"] + r["other_m"] - r["rev_m"]) <= 1.5, (p["quarter"], "regions")


def check_price_basis(facts, px):
    """The prices as traded must give the yearly high and low the 20-F prints for 2007, the year before every AS_OF of this range."""
    want = facts["price_basis"]["yearly_high_low"]["2007"]
    have = [max(v[0] for d, v in px.items() if d[:4] == "2007"), min(v[1] for d, v in px.items() if d[:4] == "2007")]
    assert all(abs(a - b) < 0.011 for a, b in zip(have, want)), ("the SAN.PA prices are not as traded", have, want)


def check_price_basis_2010(facts, px, as_of):
    """(SNW 2010-2013) the same for every full year from 2009 that ended before AS_OF, on the 20-Fs already public."""
    none = {"yearly_high_low": {}, "sources": []}
    pbs = [facts.get(k, none) for k in ("price_basis_2010_2013", "price_basis_2014_2017", "price_basis_2018_2021", "price_basis_2022_2026")]
    for (y, want), sid in [z for pb in pbs for z in zip(pb["yearly_high_low"].items(), pb["sources"])]:
        if facts["sources"][sid]["published"] <= as_of:
            have = [max(v[0] for d, v in px.items() if d[:4] == y), min(v[1] for d, v in px.items() if d[:4] == y)]
            assert all(abs(a - b) < 0.011 for a, b in zip(have, want)), (y, "the SAN.PA prices are not as traded", have, want)


def european(engine, label):
    """The engine's text with the European line's own name (the engine as it is while the company reports Europe)."""
    if label == "Europe":
        return engine
    assert label == "Western Europe", (label, "a European line with no encoding yet")
    for old, new in EU_WORDS:
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new)
    return engine


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Paris trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
               for v in chart.get("events", {}).get("splits", {}).values()}
    assert factors == YAHOO_FACTORS, (as_of, "the price series' factors differ from the encoded ones", factors)
    dists = [x for x in facts["distributions"] if x["effective"] <= as_of]
    for x in dists:
        assert set(x) == DIST_KEYS and x["published"] == x["effective"], (x["effective"], "a distribution with no encoding yet")
        assert round(factors.get(x["effective"], 0), 6) == x["yahoo_factor"], (x["effective"], "the price series' factor of the distribution")
    unencoded = sorted(set(factors) - {x["effective"] for x in dists})
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: the factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # the close times the later factors: the price as traded
    for x in dists:                                # (SNW 2022-2026) not a split: undone for the days before it (the MRK rule)
        px = {d: (tuple(v * factors[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    check_price_basis(facts, px)
    check_price_basis_2010(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for k in ("events", "splits"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the SNW builder has no encoding for {k} yet; decide one first")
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
            h.update(fy_label=a["fy_label"],
                     revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_us_pct=a["us_pct"], prev_fy_eu_pct=a["eu_pct"], eu_label=a.get("eu_label", "Europe"),
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # (SNW 2014-2017) the ten fiscal years to the latest one: a Q4 release's year beyond ten drops the earliest (the IBE, HON, UPS, WM and
    # TMO rule); no date before 2015 holds more than ten years
    while len(h["eps_normalized"]) > 10:
        y0 = min(h["eps_normalized"], key=int)
        for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
            h[k] = {y: v for y, v in h[k].items() if y != y0}
        h["extended"] += f" (FY{y0[2:]} leaves: the ten fiscal years to the latest one)"
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["us_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) - GUIDE_KEYS_2022 in (GUIDE_KEYS, GUIDE_KEYS_2010), (g["doc"], "a guide field with no encoding yet")
    # every guide is a growth rate of the company's adjusted EPS, so none gives a field: the last full year's IFRS EPS stands
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]
    business = bool(ga) and "measure" in ga        # (SNW 2010-2013) business EPS replaces the adjusted EPS excluding selected items
    measure = ga["measure"] if business else "adjusted EPS excluding selected items"
    eps_label = (f"{fy_e}: " + (f"the outlook is a growth rate of the company's {'business' if business else 'adjusted'} EPS only" if ga else "no outlook for the year yet")
                 + f", FY{last_fy % 100:02d}'s IFRS €{money(eps_now)} stands")
    # no revenue guide: the latest quarter's sales growth excluding exchange rates (the NKE, MSFT, BMY, LLY and MRK rule)
    q2 = latest["quarter"][:2]
    g_now = latest["lc_pct"]
    fwd = [g_now] * 2
    fwd_label = f"no {fy_now} sales guide, {latest['quarter']} sales growth ex-exchange"
    fwd_short, fwd_period = f"{q2} sales ex-FX", latest["quarter"]
    fwd_kind = f"no sales guide: {latest['quarter']} {latest['lc_note']}"
    fy_rev_b = last_rev * (1 + g_now / 100)
    fy_rev_label = f"{latest['quarter']} sales growth ex-exchange, applied to the year"
    # (SNW 2022-2026) a net sales guide in numbers for the year gives BASE (method r2) until a later release replaces it by words
    sg = None
    for g in guides:
        sg = g if g.get("sales_growth") else None if g.get("sales_withdrawn") else sg
    if sg:
        fwd = list(sg["sales_growth"])
        g_now = sum(fwd) / 2
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide ex-exchange", f"{fy_now} sales guide", fy_now
        fwd_kind = f"the {sg['doc']}: '{sg['sales_quote']}'"
        fy_rev_b, fy_rev_label = last_rev * (1 + g_now / 100), f"{fy_now} sales guide ex-exchange"
    elif [g for g in guides if g.get("sales_words")]:
        fwd_label = fwd_label.replace("sales guide", "sales guide in figures")
        fwd_kind = fwd_kind.replace("no sales guide", "no sales guide in figures")
    if business:
        guide_text = (f"{fy_now} outlook ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): growth in {measure} "
                      f"{ga['adj_growth']} ({ga['doc']}: '{ga['adj_quote']}'), shown only: that figure excludes {ga['excludes']}, "
                      "and the amortization recurs; no IFRS EPS or sales guide")
        said = [g for g in guides if g.get("sales_words") or g.get("sales_growth")]
        if said:                                   # (SNW 2022-2026) the sales guide in force, a figure or words
            w = said[-1]
            guide_text = guide_text.replace("no IFRS EPS or sales guide", "no IFRS EPS guide; net sales: "
                                            f"'{w.get('sales_quote') or w['sales_words']}' ({w['doc']}), " + ("used for BASE" if sg else "words, no figure"
                                            + (", in place of the earlier figure" if w.get("sales_withdrawn") else "")))
    elif guides:
        guide_text = (f"{fy_now} outlook ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): growth in adjusted EPS excluding selected "
                      f"items {ga['adj_growth']} ({ga['doc']}: '{ga['adj_quote']}'), shown only: that figure also removes the recurring "
                      "amortization of the intangibles acquired with Aventis; no IFRS EPS or sales guide")
    else:
        guide_text = f"{fy_now}: no guide yet"
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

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
    key_tail = ("Lost patent protection and generic entry on its major products drive the decline, by the\n"
                "  company's own risk factors; the bear needs newer products and vaccines to stop covering them.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (SNW 2010-2013) CLOUD (live 2012-10-30) is read on the words of the 20-F in force (the vintage's theme_reads; the MRK wording)
    readings = h.get("theme_reads", {})
    assert all(k == "OFFSHORE" or k in readings for _, k, _ in live), (as_of, "read the live themes on the company's own filings first", live)
    why = (h["why"] + "; no disruption theme in the registry is live for a pharmaceutical company on this date (OFFSHORE is scoped to IT "
           "services), so the watch list is empty")
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = (h["why"] + "; no disruption theme in the registry is live for a pharmaceutical company on this date (of the live themes, "
               f"{scopes}: " + "; ".join(f"{k} {readings[k]}" for _, k, _ in live if k in readings) + "), so the watch list is empty")
    for x in dists:                                # (SNW 2022-2026) the EUROAPI shares
        why += f"; {x['note']}"
    cat3 = (f"(3) The {fy_now} outlook for {measure}: {ga['adj_growth']} ({ga['doc']})" if ga
            else f"(3) The {fy_now} outlook — none given yet")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where impairments and restructuring costs land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "public by that day's Paris close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, no evidence of the hour")
        tag = f"(day of the {same_day[-1]['quarter']} release, public by the close)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    # (SNW 2010-2013) the name from the filing that announces it, until a later vintage carries it (the ACN, SPGI and NEE encoding)
    renames = [x for x in facts["company_names"] if h["published"] < x["published"] <= as_of]
    if renames:
        company = renames[-1]["name"]
    eu_l, eu_h = latest.get("eu_label", "Europe"), h.get("eu_label", "Europe")
    engine = european(engine, eu_l)
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [x for p in prints for x in (p["source"], p["prior_source"])] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + [x["source"] for x in renames[-1:] + dists])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, SAN.PA (Euronext Paris, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/SAN.PA/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "us_pct", "eu_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = f"Net sales by region: {latest['geo_note']}; excluding exchange rates {latest['lc_pct']:+.1f}% ({latest['lc_note']})"
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest segment: the Pharmaceutical segment
    sw, gw_basis = "sales", "sales"
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_snw.py from retro/facts/SNW.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "SNW"            # the series key
LISTED_SYMBOL = {R(listed)}          # {exchange}, the primary listing
YAHOO_SYMBOL = "SAN.PA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); pharmaceutical signals")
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
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions (a Q4 release: average outstanding)
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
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
SHARES_DIL_B    = {latest["shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% (U.S. {pv(h['prev_fy_us_pct'])}, {eu_h} {pv(h['prev_fy_eu_pct'])}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and cash equivalents €{h['cash_b']:.2f}B, {h['fcf_label']} free cash flow €{h['fcf_b']:.2f}B, dividend €{dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(f"dividend €{dividend:.2f} a year; {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SNW)")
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
