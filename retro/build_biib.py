#!/usr/bin/env python3
"""
Build BIIB retrospective models from the dated fact sheet (retro/facts/BIIB.json).

Biogen Idec Inc., Nasdaq: BIIB (CIK 875045, the former IDEC Pharmaceuticals). The BIIB sibling of build_gild.py: the same frozen rules (retro
method r2), the same weekly dates and market statistics, with Biogen Idec's own signals and rule-T thresholds
(retro/templates/biib_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (Yahoo books no factor after 2001; the fact sheet's
     `splits` and build_unp.on_basis stay in place, and a date on or after a factor with no split record is refused),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. EPS is GAAP diluted: the company's non-GAAP EPS also removes the amortization of acquired intangible
assets and stock option expense, which recur. 2003 is a loss and 2004, 2005 and 2006 fail the one-off test, so the history and the P/E window
start with 2007, and a date before the Q4 2007 print has no year in the history: it is refused. The method r2 inputs map as follows
(retro/README.md, "BIIB"):
  - current-FY EPS: the latest GAAP EPS range's midpoint; a floor ("above $2.80") gives no field, so the last numeric range for the year
    stands, else the last full year's EPS (the rollover rule),
  - forward revenue growth: the latest growth figure for the year; words ("the mid 20% range", "high single digits") give no field, so the last
    figure for the year stands, else the latest quarter's total revenue growth,
  - guided margin step: none (the margin outlooks are on non-GAAP expense lines); the margin signal takes the latest quarter's pre-tax margin change.

From 2010 (retro/README.md, "BIIB 2010-2013"): the same encodings. A company action announced between two 10-Ks ('company_actions': a restructuring,
an agreement, a purchase) is dated text, in scope from its first filing to the next 10-K, and moves no figure; CLOUD, live from 2012-10-30, has its
reading in the fact sheet's `theme_readings`.

From 2014 (retro/README.md, "BIIB 2014-2017"): every guide is a GAAP EPS range; a revenue guide in dollars (from 2016) is read as growth on the last
full year's reported revenues. The change of name (`company_names`) counts from its 8-K; the joint business line takes its new name ('jv_name') from
the first print that uses it; the distribution of Bioverativ is a `distributions` record (Yahoo books no factor, so nothing is undone: prices as
traded, the drop in the series, the history as each filing reports it). ECOMMERCE, STREAMING and ENERGY_TRANSITION have readings.

From 2018 (retro/README.md, "BIIB 2018-2021"): the same encodings. The history is the ten years to each 10-K's year, so 2007 leaves with the FY2017 10-K.
For 2021 the company guides revenues in dollars and non-GAAP EPS only ('eps_nongaap_only', shown): no GAAP range exists, so the last full year's EPS
stands (the rollover rule). From Q4 2020 the releases state total revenue growth at constant currency in percent ('cc_pct'). EV and CRYPTO have readings.

From 2022 (retro/README.md, "BIIB 2022-2026"): the same encodings. Every guide gives a non-GAAP EPS range only, so the last full year's EPS stands in each year.
Revenues are guided in dollars for 2022, then in words (no figure: the latest quarter's growth at constant currency carries forward) but for the
second half of 2025 ('approximately flat' is 0%, then 0-1%). GENAI and GLP1 have readings.

Output goes to staging/retrospective/BIIB until the series is added to the archive (--out archive/retrospective/BIIB).

Usage
  python3 retro/build_biib.py --weekly 2008-01-01 2009-12-31      # 5 refused (2008-01-04 .. 2008-02-01), 100 built (2008-02-07 .. 2009-12-31)
  python3 retro/build_biib.py --weekly 2010-01-04 2013-12-31      # 209 built (2010-01-08 .. 2013-12-31)
  python3 retro/build_biib.py --weekly 2014-01-06 2017-12-31      # 208 built (2014-01-10 .. 2017-12-29)
  python3 retro/build_biib.py --weekly 2018-01-01 2021-12-31      # 209 built (2018-01-05 .. 2021-12-31)
  python3 retro/build_biib.py --weekly 2022-01-03 2026-12-18      # 259 built (2022-01-07 .. 2026-12-18)
  python3 retro/build_biib.py --gate-md                           # rewrite staging/retrospective/BIIB/GATE.md (every range)
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/BIIB/<AS_OF> --no-index
"""
import argparse
import contextlib
import copy
import datetime as dt
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "BIIB.json")
ENGINE = os.path.join(HERE, "templates", "biib_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "BIIB")
SYMBOL = "BIIB"
RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-04", "2013-12-31"), ("2014-01-06", "2017-12-31"),
          ("2018-01-01", "2021-12-31"), ("2022-01-03", "2026-12-18")]         # the ranges built, for --gate-md
# the engine's comment on a short history, and what is true of it once the history holds three years (every rule can then be measured)
SHORT_NOTE = "# (retro/README.md, \"BIIB\": the history starts with FY2007, so most of these bounds are in use)."
LONG_NOTE = "# (retro/README.md, \"BIIB\": the history starts with FY2007 and holds three years or more here, so no bound is in use)."
TEN_NOTE = "# (retro/README.md, \"BIIB\": the history holds the ten years to the latest 10-K here, so no bound is in use)."
# Yahoo's split factors on BIIB; the builder refuses a date on or after a factor that has no split record
YAHOO_FACTORS = {"1999-12-21": 2.0, "2001-01-18": 3.0}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"product": (-371, 9, 388, 1151), "jv": (-14, 14, 42, 481), "sales": (-29, 10, 48, 226),
                     "gross_margin": (-32160, -15530, 1090, 12870), "pretax_margin": (-38160, -18690, 770, 13260)}
RULE_T_KEYS = {"product": (1, False), "jv": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Biogen Idec's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    if k in ("product", "jv", "sales"):
        a, b = r[k + "_m"]
        return round((b / a - 1) * 100, 2)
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
            "product_pct": g(r["product_m"], r["product_prior_m"]), "jv_pct": g(r["jv_m"], r["jv_prior_m"]),
            "lc_pct": r["cc_pct"] if "cc_pct" in r else g(r["rev_m"] - (r["fx_m"] or 0.0), r["rev_prior_m"]), "lc_stated": r["fx_m"] is not None or "cc_pct" in r,
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": r["diluted_shares_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "cc_pct" in r:                              # (2020 on) growth at constant currency in percent, as the release's own reconciliation states it
        assert r["fx_m"] is None and abs(r["cc_pct"] - want["sales_pct"]) < 5, (p["quarter"], "growth at constant currency")
    assert r["product_m"] + r["jv_m"] < r["rev_m"], (p["quarter"], "product and joint business revenues within total revenues")


class Refused(Exception):
    """A date the rules leave without a usable year: no model is written."""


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
    reported = lambda h: {int(k) for part in ("eps_normalized", "eps_excluded", "eps_first_excluded") for k in h.get(part, {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a biotechnology company in 2008-2026 (OFFSHORE is scoped to IT services; CLOUD,
    # ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, CRYPTO, GENAI and GLP1 to other businesses: the fact sheet's theme_readings); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the BIIB builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    renamed = [c for c in facts.get("company_names", []) if c["published"] <= as_of][-1:]      # (2015) the name counts from its own filing
    dists = [x for x in facts.get("distributions", []) if x["published"] <= as_of and x["effective"] <= as_of]
    for x in dists:                                    # (2017) Yahoo books nothing for it: closes are the prices as traded on both sides of the day
        assert not any(min(x["effective"], x["published"]) <= d <= as_of for d in yahoo), (as_of, "a factor near a distribution needs its encoding first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h["extended"] = ""
    if h.get("split_note"):
        h["normalization"] += "; " + h["split_note"]
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):                       # the 10-K vintage, once out, wins; a year older than the vintage stays out
            y = str(a["fy"])
            if a.get("excluded"):                      # a distorted latest year leaves alone with its own days (the NKE FY2018 rule)
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded"]}
            else:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_product_pct=a["product_pct"], prev_fy_jv_pct=a["jv_pct"], groups=a["groups"], groups_basis=a["groups_basis"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    if not eps_hist:                                   # a loss and distorted years only: no year to anchor on (method r2)
        raise Refused(f"{as_of}: no usable year in the history ({', '.join(f'FY{int(y) % 100:02d}' for y in sorted(h['eps_first_excluded']))} are a loss or distorted, no Q4 {max(reported(h)) + 1} print yet)")
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["product_pct"], public[i - 1]["quarter"])
    first_excl = {int(k): v for k, v in h.get("eps_first_excluded", {}).items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}     # distorted years: gaps in the history and the window
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── the guides for the current year, latest first: the last GAAP EPS range (its midpoint) and the last revenue growth figure; a floor or
    #    words give no field, so what stood before them stands: the last figure for the year, else the last full year's EPS (the rollover
    #    rule) and the latest quarter's total revenue growth ──
    KNOWN = {"fy", "published", "source", "doc", "eps_quote", "rev_quote", "nongaap_quote", "eps_guide", "eps_bound", "rev_growth_guide",
             "rev_guide_usd_b", "prior_fy", "prior_revenue_m", "prior_source", "scope_quote", "basis_note", "eps_nongaap_only"}
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    assert all(set(g) <= KNOWN for g in guides), (as_of, "a guide field with no encoding yet")
    eps_g = next((g for g in reversed(guides) if "eps_guide" in g), None)
    rev_g = next((g for g in reversed(guides) if "rev_growth_guide" in g or "rev_guide_usd_b" in g), None)
    now_g = guides[-1] if guides else None
    gap_text = "".join(f" (FY{y % 100:02d} is excluded: a distorted year)" for y in range(last_fy + 1, cur_fy))
    q2 = latest["quarter"][:2]
    if eps_g:
        e_lo, e_hi = eps_g["eps_guide"]
        assert 0 < e_lo <= e_hi, (as_of, "a guided loss needs its encoding first")
        eps_now = round((e_lo + e_hi) / 2, 3)
        eps_label = f"{fy_e} GAAP EPS, midpoint of the {eps_g['doc']}'s ${e_lo:.2f}-{e_hi:.2f}"
        if now_g is not eps_g:
            eps_label += f", the last range; the {now_g['doc']} gives a floor only"
        eps_used = f"the last range, ${e_lo:.2f}-{e_hi:.2f} ({eps_g['doc']}), sets the year's EPS" if now_g is not eps_g else "its midpoint sets the year's EPS"
    else:
        eps_now = eps_hist[last_fy]
        ng_only = bool(now_g) and "eps_nongaap_only" in now_g       # (2021) a guide with no GAAP range: the rollover rule, the non-GAAP range shown only
        assert not ng_only or all("eps_nongaap_only" in g for g in guides), (as_of, "a non-GAAP-only guide beside another kind needs its encoding first")
        eps_label = f"{fy_e}: no GAAP EPS range in any filing (a non-GAAP range only)" + f", FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + gap_text if ng_only else f"{fy_e}: no EPS range in any filing" + (", a floor only" if now_g else "") + f", FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + gap_text
        eps_used = f"{'no GAAP range is published' if ng_only else 'a floor sets no EPS'}, so FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if rev_g:
        dollars = rev_g.get("rev_guide_usd_b")         # (2016 on) a range in dollars: growth on the last full year's reported revenues
        if dollars:
            assert "rev_growth_guide" not in rev_g and rev_g["prior_fy"] == cur_fy - 1 and abs(rev_g["prior_revenue_m"] / 1000 - last_rev) < 1e-4, (as_of, "the guide's base year")
            fwd = [round((x * 1000 / rev_g["prior_revenue_m"] - 1) * 100, 1) for x in dollars]
        else:
            fwd = [float(x) for x in rev_g["rev_growth_guide"]]
        g_now = sum(fwd) / 2
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue growth guide", f"{fy_now} revenue guide", fy_now
        fwd_kind = f"'{rev_g['rev_quote']}' ({rev_g['doc']})" + (f"; the {now_g['doc']} restates it in words, '{now_g['rev_quote']}', so the last figure stands" if now_g is not rev_g else "")
        fy_rev_label = f"the {fy_now} revenue growth guide's midpoint" if fwd[0] != fwd[1] else f"the {fy_now} revenue growth guide"
        if dollars:
            base = f"FY{rev_g['prior_fy'] % 100:02d}'s ${rev_g['prior_revenue_m'] / 1000:.3f}B as reported"
            fwd_label = f"{fy_now} revenue guide on {base}"
            fwd_kind += f"; {fwd[0]:+.1f}% to {fwd[1]:+.1f}% on {base} ({rev_g['prior_source']})" + (f"; {rev_g['basis_note']}" if rev_g.get("basis_note") else "")
            fy_rev_label = f"the {fy_now} revenue guide's midpoint on {base}"
        rev_used = f"the last figure, '{rev_g['rev_quote']}' ({rev_g['doc']}), stands" if now_g is not rev_g else f"read as {fwd[0]:+.1f}% to {fwd[1]:+.1f}% on {base}" if dollars else "the growth used"
    else:
        g_now = latest["lc_pct"]
        basis = "ex-exchange" if latest["lc_stated"] else "as reported"
        fwd = [g_now] * 2
        fwd_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue growth {basis}"
        fwd_short, fwd_period = f"{q2} revenues" + (" ex-FX" if latest["lc_stated"] else ""), latest["quarter"]
        fwd_kind = f"no revenue guide in numbers: {latest['quarter']} {latest['lc_note']}"
        fy_rev_label = f"{latest['quarter']} revenue growth {basis}, applied to the year"
        rev_used = f"words set no figure, so {latest['quarter']} revenue growth carries forward"
    fy_rev_b = last_rev * (1 + g_now / 100)
    ng_text = f"the non-GAAP EPS range, '{now_g['nongaap_quote']}'," if now_g and "eps_nongaap_only" in now_g else f"'{now_g['nongaap_quote']}'" if now_g else ""
    guide_text = (f"{fy_now} guide ({now_g['doc']}): '{now_g['eps_quote']}' ({eps_used}); '{now_g['rev_quote']}' ({rev_used}); {ng_text} is shown only"
                  + (f"; '{now_g['scope_quote']}'" if now_g.get("scope_quote") else "") + (f"; {now_g['basis_note']}" if now_g.get("basis_note") else "")
                  if now_g else f"{fy_now}: no EPS or revenue guide in any filing")
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest quarterly rate, from the first filing that states it, else the vintage's (none paid) ──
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
    key_tail = ("Its revenues depend substantially on two principal products, AVONEX and RITUXAN, by the\n"
                "  company's own risk factors; the bear needs one of them to lose its place in treatment.")
    key_tail = h.get("key_tail", key_tail)
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    readings = facts.get("theme_readings", {})
    assert all(k == "OFFSHORE" or k in readings for _, k, _ in live), (as_of, "a live theme needs its scope reading for Biogen Idec first", live)
    why = h["why"]
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += ("; no disruption theme in the registry is live for a biotechnology company on this date (of the live themes, "
                f"{scopes}: " + "; ".join(f"{k} {readings[k]}" for _, k, _ in live if k in readings) + "), so the watch list is empty")
    cat3 = f"(3) The {fy_now} guide — {now_g['eps_quote'].rstrip('.')} ({now_g['doc']})" if now_g else f"(3) A {fy_now} guide in a filing — none in force"
    if now_g and "eps_nongaap_only" in now_g:
        cat3 = f"(3) The {fy_now} guide — revenues '{now_g['rev_quote']}' and non-GAAP EPS '{now_g['nongaap_quote']}' ({now_g['doc']}); no GAAP EPS range is published"
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where acquired research charges, amortization and the TYSABRI profit share land")

    if h.get("margin_tail"):                          # (2014 on) the vintage's own words
        cat4 = cat4[:cat4.index("where acquired research charges")] + h["margin_tail"]

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "before the close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public before the open)"

    # ── (2010-2013) company actions public since the latest 10-K, the latest filing on each: text only ──
    ACTION_KEYS = {"published", "source", "name", "text", "margin_tail"}
    acts = {}
    for c in facts.get("company_actions", []):
        assert set(c) <= ACTION_KEYS, (as_of, "a company action field with no encoding yet")
        if h["published"] <= c["published"] <= as_of:
            acts[c["name"]] = c
    for c in acts.values():
        if "margin_tail" in c:
            assert cat4.count("where acquired research charges") == 1
            cat4 = cat4[:cat4.index("where acquired research charges")] + c["margin_tail"]
    # ── (2016 on) the joint business line under its new name, from the first print that uses it ──
    jv_name = latest.get("jv_name", "RITUXAN joint business")
    if "jv_name" in latest:
        for old, new in (('("RITUXAN joint business growth"', f'("{jv_name} growth"'), ('f"RITUXAN joint business {', f'f"{jv_name.replace("Anti", "anti")} {{'),
                         ("product losses that the RITUXAN joint business (", f"product losses that the {jv_name.replace('Anti', 'anti')} ("),
                         ("# unconsolidated joint business (the RITUXAN profit share) and", "# anti-CD20 therapeutic programs (the RITUXAN profit share) and")):
            assert engine.count(old) == 1, old
            engine = engine.replace(old, new)
        assert "RITUXAN joint business" not in engine and "Anti" in jv_name
    if len(eps_hist) >= 3:
        assert engine.count(SHORT_NOTE) == 1
        engine = engine.replace(SHORT_NOTE, LONG_NOTE if 2007 in eps_hist else TEN_NOTE)

    company, exchange, name_src = h["company"], h["exchange"], []
    if renamed and h["published"] < renamed[0]["published"]:
        company, name_src = renamed[0]["company"], [renamed[0]["source"]]
    assert not renamed or company == renamed[0]["company"], (as_of, "the vintage's company name")
    groups = [tuple(g) for g in h["groups"]]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides] + [c["source"] for c in acts.values()] + name_src + [x["source"] for x in dists] + ([dividend_src] if dividend_src else []) + [s["source"] for s in facts["splits"] if window[0] < s["effective"] <= as_of]
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, BIIB and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/BIIB/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "product_pct", "jv_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = (f"Revenues by source: {latest['mix_note']}; {latest['lc_note']}; {latest['eps_note']}"
               + (f"; {latest['note']}" if latest.get("note") else "")
               + "".join(f"; {c['text']}" for c in acts.values())
               + "".join(f"; the distribution of {x['name']}: '{x['quote'].rstrip('.')}', so the price is without it from {x['effective']}, while earlier closes and FY{int(x['effective'][2:4]) - 1:02d}'s "
                         "figures hold it" for x in dists)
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
BIIB Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: BIIB)  ·  {h["business_line"]}
Generated by retro/build_biib.py from retro/facts/BIIB.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BIIB"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); biotechnology signals")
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
PREV_PRODUCT    = {R(prev)}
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% (products {pv(h['prev_fy_product_pct'])}, {jv_name if "jv_name" not in latest else "anti-CD20 programs"} {pv(h['prev_fy_jv_pct'])}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} product gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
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


def write_gate_md(facts, raw, spx, engine, path):
    """GATE.md: for every weekly date of each range, that its model is built, or why the rules leave no usable year."""
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# BIIB: the buildability gate\n\nGenerated by `retro/build_biib.py --gate-md` (retro/README.md, \"BIIB\"). Each weekly date (each ISO "
                 "week's last trading day; in an earnings week, the first trading day after the release) and the reason method r2 cannot build it, or that it "
                 "passes the gate (its model is in this folder).\n\n```\n")
        for start, end in RANGES:
            dates, n = weekly_dates(start, end, sorted(raw), facts["prints"]), 0
            for d in dates:
                try:
                    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(None):
                        build(d, facts, raw, spx, engine, tmp)
                    n += 1
                    fh.write(f"{d}  passes the gate (built)\n")
                except Refused:
                    v = [v for v in facts["history_vintages"] if v["published"] <= d][-1]
                    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
                    why = ", ".join(f"{y} {usd(v['eps_gaap'][y])} ({'a loss' if t.startswith('a loss') else 'fails the one-off test'})" for y, t in sorted(v["eps_first_excluded"].items()))
                    fh.write(f"{d}  not built: no usable year of EPS in the {v['fy_label'].replace('FY', 'FY20')} 10-K ({v['sources'][0]}, {v['published']}): {why}; no Q4 2007 print yet\n")
            fh.write(f"{len(dates)} dates: {n} pass the gate, {len(dates) - n} refused\n")
        fh.write("```\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/BIIB)")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: the gate's result on every weekly date of each range")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("BIIB"), load_series("^GSPC")
    if a.gate_md:
        write_gate_md(facts, raw, spx, engine, os.path.join(os.path.abspath(a.out), "GATE.md"))
        return
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        try:
            tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        except Refused as e:
            print(f"REFUSED {e}")
            continue
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
