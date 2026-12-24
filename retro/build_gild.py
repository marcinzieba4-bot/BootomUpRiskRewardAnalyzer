#!/usr/bin/env python3
"""
Build GILD retrospective models from the dated fact sheet (retro/facts/GILD.json).

Gilead Sciences, Inc., Nasdaq: GILD (CIK 882095). The GILD sibling of build_mrk.py (itself the ABT, AMGN and LLY builder): the same
frozen rules (retro method r2), the same weekly dates and market statistics, with Gilead's own signals and rule-T thresholds
(retro/templates/gild_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage and prints whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's close times its split factors after
     AS_OF, with every per-share fact on the same basis (the fact sheet's `splits`, build_unp.on_basis: a figure is restated for
     each split effective after its own filing's date); a date on or after a factor with no split record is refused,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Gilead's fiscal year is the calendar year. EPS for 2002-2006 is the company's full-year figure excluding only the year's one-off
items (2003 and 2006 are GAAP losses on purchased in-process research and development); from 2007 its non-GAAP EPS also removes
stock-based compensation, which recurs, so GAAP diluted EPS stands. 2001 is distorted by one-off gains and 1997-2000 are losses, so
the history and the P/E window start with 2002. The method r2 inputs map as follows (retro/README.md, "GILD"):
  - current-FY EPS: no filing before 2020 gives an EPS guide, so the last full year's EPS stands (the rollover rule, the ISRG and TMO reading),
  - forward revenue growth: no filing gives a revenue guide, so the latest quarter's total revenue growth, excluding the currency
    effect on revenues where the release states it (from Q1 2008), else as reported,
  - guided margin step: none; the margin signal takes the latest quarter's pre-tax margin change.
From 2010 (retro/README.md, "GILD 2010-2013"): three releases print a full-year net product sales guide, read as growth on the last
full year's product sales and used while it is the current year's guide; the Q4 2009 release restates FY2008's EPS; the split effective
2013-01-28 is a split record, and a print older than it says that its quoted per-share figures are as printed.
From 2014 (retro/README.md, "GILD 2014-2017"): every release prints such a guide. The two that exclude one product ('excludes' on the guide)
are read on last year's product sales without it. The first dividend enters with the first filing that states its rate ('dividends', the
build_mrk.py encoding: the latest quarterly rate x4, or the vintage's), and a vintage may carry its own closing sentence ('key_tail').
From 2018 (retro/README.md, "GILD 2018-2021"): FY2017 and FY2020 fail the one-off test. Each is excluded as the latest year, its own days
out of the P/E window, and stays a gap after (the NKE FY2018 rule). A GAAP diluted EPS range, in the releases from Q4 2019 on, gives the
current year's EPS at its midpoint, unless the midpoint is a loss or the range fails the one-off test ('distorted'): then the last full
year in the history stands.
From 2022 (retro/README.md, "GILD 2022-2026"): the same encodings. FY2024 fails the one-off test like FY2017 and FY2020, so do the EPS
ranges of April to November 2024, and those of May to October 2026 have a loss at their midpoint.

Output goes to staging/retrospective/GILD until the series is added to the archive (--out archive/retrospective/GILD).

Usage
  python3 retro/build_gild.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/GILD/<AS_OF> --no-index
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "GILD.json")
ENGINE = os.path.join(HERE, "templates", "gild_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "GILD")
SYMBOL = "GILD"
# Yahoo's split factors on GILD, each 2-for-1; the builder refuses a date on or after a factor that has no split record
YAHOO_FACTORS = {"2001-02-22": 2.0, "2002-03-08": 2.0, "2004-09-07": 2.0, "2007-06-25": 2.0, "2013-01-28": 2.0}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us": (-9, 20, 49, 243), "intl": (-31, 7, 46, 71), "sales": (-18, 8, 34, 100),
                     "gross_margin": (-420, -240, -50, 650), "pretax_margin": (-16450, -7840, 770, 6890)}
RULE_T_KEYS = {"us": (1, False), "intl": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Gilead's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["sales_m"], r["pretax_m"]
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
    m, m0 = (r["product_m"] - r["cos_m"]) / r["product_m"] * 100, (r["product_prior_m"] - r["cos_prior_m"]) / r["product_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    g = lambda a, b: round((a / b - 1) * 100, 1)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_m"], r["rev_prior_m"]),
            "us_pct": g(r["us_m"], r["us_prior_m"]), "intl_pct": g(r["intl_m"], r["intl_prior_m"]),
            "lc_pct": g(r["rev_m"] - (r["fx_m"] or 0.0), r["rev_prior_m"]), "lc_stated": r["fx_m"] is not None,
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": r["diluted_shares_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert r["us_m"] + r["intl_m"] < r["product_m"] <= r["rev_m"], (p["quarter"], "antivirals within product sales within revenues")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    encoded = {s["effective"] for s in facts["splits"] if s["effective"] <= as_of}
    assert all(yahoo.get(s["effective"]) == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), (as_of, "a split must match the price data")
    unencoded = sorted(d for d in yahoo if d not in encoded)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its split record first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    facts = copy.deepcopy(facts)
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert set(v["eps_published"]) == set(v["eps_normalized"]) and set(v["shares_published"]) == set(v["diluted_shares_m"])
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert all(s["published"] <= as_of for s in facts["splits"] if s["effective"] <= as_of), (as_of, "a split's source must be public")
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a biopharmaceutical company in 2008-2026 (OFFSHORE is scoped to IT services;
    # CLOUD, from 2012-10-30, ECOMMERCE, STREAMING and ENERGY_TRANSITION, from 2015, EV and CRYPTO, from 2020, GENAI, from 2022-11-30, and
    # GLP1, from 2023-08-08, to other businesses: the fact sheet's theme_readings); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the GILD builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [c for c in facts.get("company_names", []) if c["published"] <= as_of]:
        sys.exit(f"{as_of}: the GILD builder has no encoding for a change of company name; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h["extended"] = ""
    if h.get("split_note"):
        h["normalization"] += "; " + h["split_note"]
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the 10-K vintage, once out, wins
            y = str(a["fy"])
            for ry, rr in a.get("restates", {}).items():               # a year the Q4 release restates, from its date (FY2008)
                assert not [s for s in facts["splits"] if p["published"] < s["effective"] <= as_of], (as_of, "a restated year needs its split basis")
                h["eps_normalized"] = {**h["eps_normalized"], ry: rr["eps"]}
                h["normalization"] += "; " + rr["note"]
            if a.get("excluded"):                      # (2018-2021) a distorted latest year leaves alone with its own days (the NKE FY2018 rule)
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded"]}
            else:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_us_pct=a["us_pct"], prev_fy_intl_pct=a["intl_pct"], geo_basis=a["geo_basis"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["us_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    first_excl = {int(k): v for k, v in h.get("eps_first_excluded", {}).items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}     # (2018-2021) distorted years: gaps in the history and the window
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── no filing gives an EPS or revenue guide (the releases point to the conference call): the last full year's EPS stands (the
    #    rollover rule), and the latest quarter's total revenue growth carries forward, excluding the currency effect where stated ──
    eps_now = eps_hist[last_fy]
    gap_text = "".join(f" (FY{y % 100:02d} is excluded: a distorted year)" for y in range(last_fy + 1, cur_fy))
    eps_label = f"{fy_e}: no EPS guide in any filing, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + gap_text
    q2 = latest["quarter"][:2]
    g_now = latest["lc_pct"]
    basis = "ex-exchange" if latest["lc_stated"] else "as reported"
    fwd = [g_now] * 2
    fwd_label = f"no {fy_now} revenue guide in a filing, {latest['quarter']} revenue growth {basis}"
    fwd_short, fwd_period = f"{q2} revenues" + (" ex-FX" if latest["lc_stated"] else ""), latest["quarter"]
    fwd_kind = f"no revenue guide in any filing: {latest['quarter']} {latest['lc_note']}"
    fy_rev_b = last_rev * (1 + g_now / 100)
    fy_rev_label = f"{latest['quarter']} revenue growth {basis}, applied to the year"
    guide_text = f"{fy_now}: no EPS or revenue guide in any filing (the releases point to the conference call)"
    # ── (2010-2013) a full-year net product sales guide in a filing, the latest one for the current year: growth on the last full year's
    #    product sales, carried to total revenues (it gives no revenue, EPS or currency figure); it wins over the latest quarter ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert {k for k in g if "guide" in k} - {"eps_guide"} == {"product_sales_guide_m"}, (as_of, "a guide field with no encoding yet", sorted(g))
        assert g["prior_fy"] == cur_fy - 1, (as_of, "the guide's base year")
    if guides:
        g = guides[-1]
        lo, hi = g["product_sales_guide_m"]
        p0 = g["prior_product_sales_m"]
        fwd = [round((v / p0 - 1) * 100, 1) for v in (lo, hi)]
        g_now = sum(fwd) / 2
        fwd_label, fwd_short, fwd_period = f"{fy_now} net product sales guide", f"{fy_now} product sales guide", fy_now
        ex = g.get("excludes")                     # (2014) a guide that leaves a product out is read on last year without it: like for like
        if ex:
            fwd_label, fwd_short = f"{fwd_label} excluding {ex['product']}", f"{fwd_short} ex-{ex['product']}"
        fwd_kind = (f"net product sales guide ${lo / 1000:.1f}-{hi / 1000:.1f}B ({g['doc']}: '{g['product_sales_quote']}') on FY{g['prior_fy'] % 100:02d}'s "
                    f"${p0 / 1000:.3f}B ({g['prior_source']})"
                    + (f"; the range is guidance '{ex['quote']}', so its base year leaves out ${ex['prior_m']:,.1f}M of {ex['product']} too" if ex else ""))
        fy_rev_b = last_rev * (1 + g_now / 100)
        fy_rev_label = f"the {fy_now} product sales guide's midpoint growth{' (excluding ' + ex['product'] + ')' if ex else ''}, applied to FY{(cur_fy - 1) % 100:02d} total revenues"
        guide_text = (f"{fy_now} guide ({', '.join(dict.fromkeys(x['doc'] for x in guides))}): net product sales ${lo / 1000:.1f}-{hi / 1000:.1f}B "
                      f"({fwd[0]:+.1f}% to {fwd[1]:+.1f}% on FY{g['prior_fy'] % 100:02d}'s ${p0 / 1000:.2f}B), non-GAAP product gross margin "
                      f"{g['gross_margin_words']}; no EPS or total revenue figure (only the {g['eps_impact']} a share of items its non-GAAP figures leave out)")
        if ex:
            guide_text += f"; guidance '{ex['quote']}', so both the range and FY{g['prior_fy'] % 100:02d}'s base leave that product out"
        if g.get("scope_note"):
            guide_text += f"; updated {g['scope_note']}"
        eps_label = f"{fy_e}: no EPS guide in any filing (product sales only), FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + gap_text
        # ── (2020 on) a GAAP diluted EPS range: its midpoint is the current year's EPS; a loss midpoint has no P/E and a range that fails the
        #    one-off test gives no field, so the last full year in the history stands (the build_mrk.py encoding) ──
        if "eps_guide" in g:
            e_lo, e_hi = g["eps_guide"]
            usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
            rng, mid = f"{usd(e_lo)} to {usd(e_hi)}", round((e_lo + e_hi) / 2, 3)
            if mid > 0 and not g.get("distorted"):
                eps_now = mid
                eps_label = f"{fy_e} GAAP EPS, midpoint of the {g['doc']}'s {rng}"
                fate = "its midpoint is the current year's EPS"
            else:
                bad = "is a loss at its midpoint, which has no P/E" if mid <= 0 else "fails the one-off test"
                eps_label = f"{fy_e}: the GAAP EPS guide ({rng}, {g['doc']}) {bad}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + gap_text
                fate = f"it {bad}" + (f": {g['distorted']}" if mid > 0 else "") + f", so FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
            a_lo, a_hi = g["eps_adj"]
            guide_text = guide_text[:guide_text.index("; no EPS or total revenue figure")] + \
                (f"; GAAP diluted EPS {rng}: {fate}; the non-GAAP range {usd(a_lo)} to {usd(a_hi)} leaves out {g['eps_impact']} a share and is shown only; "
                 "no total revenue figure")
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest quarterly rate, from the first filing that states it (2015 on), else the vintage's (none before) ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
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
    gone = sorted({fy(d) for d in window} & set(excluded))         # an excluded year's own days leave the window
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
    key_tail = ("Its revenues rest on a limited number of HIV products, by the company's own risk\n"
                "  factors; the bear needs a lost place in HIV treatment or lower prices to stop that growth.")
    key_tail = h.get("key_tail", key_tail)
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    readings = facts.get("theme_readings", {})
    assert all(k == "OFFSHORE" or k in readings for _, k, _ in live), (as_of, "a live theme needs its scope reading for Gilead first", live)
    why = h["why"]
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += ("; no disruption theme in the registry is live for a biopharmaceutical company on this date (of the live themes, "
                f"{scopes}: " + "; ".join(f"{k} {readings[k]}" for _, k, _ in live if k in readings) + "), so the watch list is empty")
    cat3 = f"(3) A numeric {fy_now} guide in a filing — none in force" if not guides else \
        f"(3) The {fy_now} net product sales guide — ${lo / 1000:.1f}-{hi / 1000:.1f}B in the {guides[-1]['doc']}" + (f", excluding {guides[-1]['excludes']['product']}" if guides[-1].get("excludes") else "")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where acquired research charges and royalties land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "before the close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public before the open)"

    company, exchange = h["company"], h["exchange"]
    groups = [tuple(g) for g in h["groups"]]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [x for g in guides for x in (g["source"], g["prior_source"])] + ([dividend_src] if dividend_src else []) + [s["source"] for s in facts["splits"] if window[0] < s["effective"] <= as_of]
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, GILD and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/GILD/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "us_pct", "intl_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = (f"Product sales by region: {latest['geo_note']}; {latest['lc_note']}; {latest['eps_note']}"
               + (f"; {latest['note']}" if latest.get("note") else "")
               + "".join(f"; per-share figures quoted from this release are as printed, before the {s['ratio']}-for-1 split effective {s['effective']}"
                         for s in facts["splits"] if latest["published"] < s["effective"] <= as_of))
    excl_text = "".join(f"; FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) + \
        "".join(f"; before the history: FY{y % 100:02d} {t}" for y, t in sorted(first_excl.items()))
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest product
    sw, gw_basis = "revenues", "revenues"
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
GILD Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: GILD)  ·  {h["business_line"]}
Generated by retro/build_gild.py from retro/facts/GILD.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "GILD"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); biopharmaceutical signals")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{excl_text}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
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
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% ({h['geo_basis']}: U.S. {pv(h['prev_fy_us_pct'])}, international {pv(h['prev_fy_intl_pct'])}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} product gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and marketable securities ${h['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/GILD)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("GILD"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
