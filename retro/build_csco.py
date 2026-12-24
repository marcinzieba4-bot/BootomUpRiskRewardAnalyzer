#!/usr/bin/env python3
"""
Build CSCO retrospective models from the dated fact sheet (retro/facts/CSCO.json).

The CSCO sibling of build_intc.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics,
with the AVGO, NVDA, MU and INTC hardware signals and Cisco's own rule-T thresholds (retro/templates/csco_engine.py.tmpl). For each
as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's CSCO series: its last split factor is
     2000-03-23, before the P/E window starts, so every close the window reads is the close as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Cisco's fiscal year ends on the last Saturday in July (FY2007: 2007-07-28; FY2008: 2008-07-26; FY2009: 2009-07-25; FY2010, 53 weeks:
2010-07-31), and the company's own label is kept. The method r2 inputs map as follows (retro/README.md, "CSCO"; decided before any CSCO model was built or scored):
  - EPS: GAAP diluted EPS before the cumulative effect of an accounting change, each year from the latest filing that reports it (the
    releases' non-GAAP EPS removes share-based compensation and amortization, which recur: the AVGO and PFE rule). FY2001 is a loss
    and takes the years before it (the PFE 2003 and MU FY2003 rule): the history starts with FY2002, the P/E window on 2001-07-29;
  - current-FY EPS: no filing gives an EPS guide, so the last full year in the history stands (the rollover rule);
  - forward revenue growth: no filing guides revenue in numbers (the releases leave the outlook to the conference call, which is not
    filed; three 10-Qs say in words that revenue will decline: display only), so the latest quarter's growth stands in (the UNP rule);
    (2010-2013) the 10-Q of 2011-05-25 expects the next quarter's revenue 'relatively flat compared to the prior year period': 0%, the
    "flat is 0" rule, the one guide with a figure ('yoy_pct'); the other 10-Qs' words stay display only;
  - guided margin step: none; the margin signal uses the latest quarter's operating-margin change;
  - the dividend: none (each 10-K: never paid, no present plans) until the 8-K of 2011-03-18; from then the quarterly rate declared, from
    the filing that first states it ('dividends', or the 10-K vintage), times four (the INTC rule).
The kind is DURABLE: no Cisco 10-K read calls its own business cyclical (the MU rule). No disruption theme in taxonomy_eras.json is
live for a networking equipment maker before CLOUD (2012-10-30), whose scope, on-premise hardware, covers Cisco's enterprise data center
switches and servers: from then it is on the watch list with the vintage's own 10-K words, in scope and not company-acknowledged as a
substitute (the IBM FY2011 reading). From the Q4 FY15 release the releases state the next quarter's revenue growth as a range: that range is
the next-quarter guide and so BASE; the margin and EPS ranges beside it are for one quarter and display only. ECOMMERCE, STREAMING and
ENERGY_TRANSITION are read as out of scope from their live dates, on the vintage's own words. The builder refuses events, and dates on which another theme is live, until a reading is decided;
splits and listings are refused too: no filing of 2008-2026 has one. (2018-2021) FY2018, whose Tax Act charge exceeds its net
income, is excluded as the latest year and then stays a gap (the NKE FY2018 encoding); from the Q4 FY21 release the releases also guide the
fiscal year: the GAAP EPS range's midpoint is the current-FY EPS and the revenue range the segment bridge's year ('fy_guides'); EV and CRYPTO
are read as out of scope like the 2015 themes. (2022-2026) From August 2023 the releases guide revenue in dollars: the range is read on the
year-ago quarter (or fiscal year) as reported ('usd_b', 'year_ago_m'); the FY2025 10-K revises the Q4 FY25 release, so that print takes
the 10-K's figures from its date ('restated', the ADBE FY2014 encoding); GENAI and GLP1 are read as out of scope.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Cisco released after the close on Tuesdays and Wednesdays, so a print is dated the next trading day.

Output goes to staging/retrospective/CSCO until the series is added to the archive (--out archive/retrospective/CSCO).

Usage
  python3 retro/build_csco.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_csco.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_csco.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_csco.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_csco.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_csco.py 2008-02-08
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/CSCO/<AS_OF>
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "CSCO.json")
TAXONOMY = os.path.join(HERE, "taxonomy_eras.json")
ENGINE = os.path.join(HERE, "templates", "csco_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "CSCO")
# Yahoo's CSCO split factors (all before the P/E window and every per-share figure the fact sheet reads); any other needs its encoding
YAHOO_SPLITS = {"1991-03-18", "1992-03-23", "1993-03-22", "1994-03-21", "1996-02-20", "1997-12-17", "1998-09-16", "1999-06-22",
                "2000-03-23"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-48, -15, 17, 55), "gross_margin": (-2840, -1470, -100, 1380), "opex_gap": (37, 19, 2, -9),
                     "inventory_gap": (69, 37, 5, -33), "op_margin": (-5200, -2610, -10, 2440)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
# the guide fields this builder has an encoding for: words, display only, and (2010-2013) words read as growth on the year-ago quarter
# ('yoy_pct', BASE); any other guide needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "words"}
# (2014-2017) a release's own range for the next quarter's revenue growth: its table row, the quarter's margin and EPS ranges (display
# only) and, where the release says so, what the range compares
RANGE_KEYS = {"yoy_pct", "row", "display"}
# (2018-2021) a release's guide for the fiscal year: the GAAP EPS range, its midpoint (the current-FY EPS), and the revenue growth range
FY_GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_range", "eps_center", "eps_quote", "revenue_row", "revenue_yoy_pct", "display"}
# (2022-2026) a revenue range in dollars ($bn) and the reported year-ago figure ($ millions) its growth is computed on
DOLLAR_KEYS = {"usd_b", "year_ago_m"}
FY_DOLLAR_KEYS = {"revenue_usd_b", "year_ago_m"}
# the live themes this builder has a reading for (OFFSHORE, scoped to IT services; CLOUD, in scope: 2010-2013; out of scope on the
# vintage's own words: 2014-2017, EV and CRYPTO 2018-2021, GENAI and GLP1 2022-2026); any other needs its reading decided first
OUT_OF_SCOPE = ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")
THEME_READINGS = {"OFFSHORE", "CLOUD", *OUT_OF_SCOPE}
# the fact sheet's words on themes, replaced from CLOUD's live date (the dates before it name no later one)
NO_THEME = ("no theme in taxonomy_eras.json is live for a networking equipment maker on these dates (OFFSHORE is scoped to IT services), so "
            "the watch list is empty and the slowdown words stay here")
# the engine's comment on the history, for the dates whose ten years no longer start at FY2002
ENGINE_START = ("Cisco's history starts with FY2002,\n# after the FY2001 loss, and is long enough for every line, so each is r2's.")


def fiscal_year_end(n):
    """Cisco's fiscal year n ends on the last Saturday in July of calendar year n (each 10-K's Note 1: 'the 52 or 53 weeks ending on
    the last Saturday in July')."""
    d = dt.date(n, 7, 31)
    return d - dt.timedelta((d.weekday() - 5) % 7)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to."""
    d = dt.date.fromisoformat(day)
    return d.year if d <= fiscal_year_end(d.year) else d.year + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    if k == "gross_margin":
        (g0, g1), (a0, a1) = r["gross_margin_m"], r["revenue_m"]
        return round((g1 / a1 - g0 / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_m"], r["revenue_m"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1), (a0, a1) = r["rd_m"], r["sga_m"], r["revenue_m"]
        return round(pct(d0 + s0, d1 + s1) - pct(a0, a1) + 0.0, 2)
    (i0, i1), (a0, a1) = r["inventory_m"], r["revenue_m"]
    return round(pct(i0, i1) - pct(a0, a1) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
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
    """Re-derive a print's margins, growth and gaps from its raw published figures ($ millions; they must match the fact sheet)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    ox, ox0 = r["rd_m"] + r["sga_m"], r["rd_prior_m"] + r["sga_prior_m"]
    want = dict(sales_pct=r1(pct(r["sales_prior_m"], r["sales_m"])), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_m"], r["sales_m"])),
                inventory_pct=r1(pct(r["inventory_prior_m"], r["inventory_m"])),
                inventory_gap_pp=r1(pct(r["inventory_prior_m"], r["inventory_m"]) - pct(r["sales_prior_m"], r["sales_m"])))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def as_restated(p, as_of):
    """(2022-2026) a print that a later filing revises takes the revised figures from that filing's date (the ADBE FY2014 'restated'
    encoding): Q4 FY25, whose gross margin, operating income, inventories and EPS the FY2025 10-K changes."""
    for r in p.get("restated", []):
        if r["published"] <= as_of:
            p = {**p, "raw": {**p["raw"], **r["raw"]}, "restated_note": r["note"], "restated_sources": r["sources"],
                 "eps_note": f"GAAP diluted EPS ${r['eps_q']:.2f} vs ${p['eps_q_prior']:.2f}",
                 **{k: r[k] for k in ("gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "eps_q", "inventory_b", "inventory_pct",
                                      "inventory_gap_pp", "inventory_note")}}
    return p


def check_dollars(usd_b, base_m, yoy, doc):
    """A dollar range's growth on its reported year-ago figure, to a decimal."""
    assert 0 < usd_b[0] <= usd_b[1] and [round((x * 1000 / base_m - 1) * 100 + 0.0, 1) for x in usd_b] == yoy, (doc, "a dollar range's growth")


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart("CSCO")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert yahoo_splits == YAHOO_SPLITS, ("a Yahoo split factor with no encoding yet; decide one first", sorted(yahoo_splits - YAHOO_SPLITS))
    assert fx == 1.0, (as_of, "no split after 2000-03-23 is encoded")
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for k in ("splits", "listings", "company_names"):   # fact kinds with no encoding here
        for x in facts.get(k, []):
            assert x["published"] > as_of, (as_of, k, "a fact kind with no encoding yet; decide one first")
    for g in [g for g in facts.get("fy_guides", []) if g["published"] <= as_of]:   # (2018-2021) a fiscal-year guide as the release states it
        assert set(g) - FY_DOLLAR_KEYS == FY_GUIDE_KEYS, (g["doc"], "a fiscal-year guide field with no encoding yet; decide one first")
        assert 0 < g["eps_range"][0] <= g["eps_range"][1] and round(sum(g["eps_range"]) / 2, 4) == g["eps_center"], (g["doc"], "eps range")
        assert g["revenue_yoy_pct"][0] <= g["revenue_yoy_pct"][1], g["doc"]
        assert ("billion" in g["revenue_row"]) == ("revenue_usd_b" in g), g["doc"]
        if "revenue_usd_b" in g:                   # (2022-2026) dollars, on the year before as reported
            check_dollars(g["revenue_usd_b"], g["year_ago_m"], g["revenue_yoy_pct"], g["doc"])
    for g in [g for g in facts.get("guides", []) if g["published"] <= as_of]:
        if "row" in g:                             # (2014-2017) a range as the release states it
            assert set(g) - {"basis"} - DOLLAR_KEYS == GUIDE_KEYS | RANGE_KEYS and g["yoy_pct"][0] <= g["yoy_pct"][1], (g["doc"], "a guide field with no encoding yet")
            assert ("billion" in g["row"]) == ("usd_b" in g), g["doc"]
            if "usd_b" in g:                       # (2022-2026) dollars, on the year-ago quarter as its own release reports it
                ago = f"{g['quarter'][:5]}{int(g['quarter'][5:]) - 1:02d}"
                assert [p["raw"]["sales_m"] for p in facts["prints"] if p["quarter"] == ago] == [g["year_ago_m"]], (g["doc"], ago)
                check_dollars(g["usd_b"], g["year_ago_m"], g["yoy_pct"], g["doc"])
            continue
        assert set(g) - {"yoy_pct"} == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    facts = {**facts, "prints": [as_restated(p, as_of) if p["published"] <= as_of else p for p in facts["prints"]]}
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it); a year excluded from the EPS history ('eps_excluded') is still reported
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no theme of the registry has dated evidence for a networking equipment maker (OFFSHORE is scoped to IT services; CLOUD, from
    # 2012-10-30, reads the vintage's own words): the builder refuses events until an encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the CSCO builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; an older year stays out
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # a loss year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── current-FY EPS: no filing gives an EPS guide, so the last full year's EPS stands (the rollover rule) ──
    # (2018-2021) with a fiscal-year guide in force, its GAAP EPS range's midpoint; an excluded latest year leaves the last one before it
    fyg = [g for g in facts.get("fy_guides", []) if g["published"] <= as_of and g["fy"] == cur_fy]
    fg = fyg[-1] if fyg else None
    eps_now = fg["eps_center"] if fg else eps_hist[last_fy]
    left_out = range(last_fy + 1, cur_fy)          # the latest years, if excluded (FY2018)
    assert all(y in excluded for y in left_out), as_of
    ranged = any("row" in g and g["published"] <= as_of for g in facts.get("guides", []))   # (2014-2017) quarter ranges have been given
    eps_label = f"{fy_e}: no {'fiscal-year ' if ranged else ''}EPS guide in any filing, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    eps_label += "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in left_out)
    if fg:
        eps_label = (f"{fy_e}: GAAP EPS guide ${money(fg['eps_range'][0])}-${money(fg['eps_range'][1])}, the midpoint ${money(eps_now)} ({fg['doc']})")
    # ── forward revenue growth: no filing guides revenue in numbers, so the latest quarter's growth stands in (the UNP rule); a 10-Q's
    # words on the quarter after the latest print are display only ──
    words = [g for g in facts.get("guides", []) if g["published"] <= as_of and g["quarter"] == next_q]
    w = words[-1] if words else None
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} net sales growth (no {next_q} guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} net sales YoY", latest["quarter"]
    fwd_note = "no revenue guide in any filing: the latest quarter's net sales growth (the UNP rule)"
    flat = w is not None and "yoy_pct" in w        # (2010-2013) words read as growth on the year-ago quarter: the next-quarter guide
    if flat and "row" in w:                        # (2014-2017) the release's own range for the next quarter's revenue growth
        fwd = list(w["yoy_pct"])
        fwd_label, fwd_period = f"{next_q} revenue guide ({w['doc']})", next_q
        fwd_short = f"{next_q.split()[0]} revenue guide"
        fwd_note = f"the {w['doc']}: '{w['words']}'"
        usd = (f", {fwd[0]:+.1f}% to {fwd[1]:+.1f}% on the year-ago quarter's ${w['year_ago_m']:,.0f}M" if "usd_b" in w else "")   # (2022-2026)
        fwd_note += usd
        guide_text = (f"{next_q}: the {w['doc']} guides '{w['words']}'" + usd + (f" ('{w['basis']}')" if "basis" in w else "")
                      + f"; for the quarter also {w['display']} (display only); no fiscal-year revenue, EPS or margin guide")
    elif flat:
        fwd = list(w["yoy_pct"])
        fwd_label, fwd_period = f"{next_q} revenue guide ({w['doc']})", next_q
        fwd_short = f"{next_q.split()[0]} revenue guide"
        fwd_note = f"the {w['doc']}: '{w['words']}' (the 'flat is 0' rule)"
        guide_text = (f"{next_q}: the {w['doc']} guides revenue in words: '{w['words']}', read as {fwd[0]:+g}% on the year-ago quarter (the "
                      "'flat is 0' rule); no fiscal-year revenue, EPS or margin guide in numbers")
    else:
        guide_text = (f"{next_q}: no revenue guide in numbers in any filing (the {latest['quarter']} release leaves the outlook to the "
                      "conference call, which is not filed)"
                      + (f"; the {w['doc']} speaks in words: '{w['words']}' (display only: no figure)" if w else "")
                      + "; the latest quarter's net sales growth stands in (the UNP rule); no fiscal-year revenue, EPS or margin guide")
    if fg:                                         # (2018-2021) the fiscal year's guide in the same release
        assert guide_text.endswith("no fiscal-year revenue, EPS or margin guide"), as_of
        guide_text = (guide_text[:-len("no fiscal-year revenue, EPS or margin guide")]
                      + f"{fy_now}: '{fg['eps_quote']}', the midpoint ${money(eps_now)} is {fy_e}; '{fg['revenue_row']}'"
                      + (f" ({fg['revenue_yoy_pct'][0]:+.1f}% to {fg['revenue_yoy_pct'][1]:+.1f}% on the year before's ${fg['year_ago_m']:,.0f}M)"
                         if "revenue_usd_b" in fg else "")
                      + f" is the segment bridge's year (the "
                      f"next-quarter guide is BASE); {fg['display']} (display only); no fiscal-year margin guide")
    cat3 = (f"(3) The {next_q} revenue guide — the {w['doc']} says '{w['words']}'" if flat else
            f"(3) A {next_q} revenue guide — none in any filing" + (f"; the {w['doc']} says '{w['words']}'" if w else ""))
    guide_ids = [w["source"]] if w else []
    fy_rev = (sum(fwd) / 2, f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")
    if fg:                                         # (2018-2021) r2's segment bridge: the fiscal year's own revenue guide
        guide_ids.append(fg["source"])
        fy_rev = (sum(fg["revenue_yoy_pct"]) / 2, f"the midpoint of the {fy_now} revenue guide ({fg['doc']})")

    # ── dividend: none to 2011-03-18; from then the quarterly rate declared, from the filing that first states it (the INTC rule), else the
    # vintage's; listing: one exchange on every date ──
    divs = [(d["published"], round(d["quarterly"] * 4, 4), d["note"], d) for d in facts.get("dividends", []) if d["published"] <= as_of]
    if h["dividend_annual"] is not None:
        divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, div_fact = max(divs, key=lambda x: x[0])
    exchange = h["exchange"]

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
    # the window: up to ten years, from the day after the loss year that takes the years before it (pe_window_start)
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
    key_tail = ("A spending slowdown shows up in orders and net sales first; the bear\n"
                "  needs it in gross margin as well.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['inventory_gap_pp']:+.1f}pp): write-downs follow if orders slow")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: Cisco released after the previous day's close, so a print dated
    # AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    why = h["why"]
    taxo = json.load(open(TAXONOMY, encoding="utf-8"))["themes"]
    live = sorted((t["live_from"], k, t["scope"]) for k, t in taxo.items() if t["live_from"] <= as_of)
    assert {k for _, k, _ in live} <= THEME_READINGS, (as_of, "a live theme needs its reading for Cisco first", live)
    if "CLOUD" in {k for _, k, _ in live}:   # (2010-2013) in scope, not company-acknowledged as a substitute (the IBM FY2011 reading)
        cl, cscope, cfrom = h["cloud"], taxo["CLOUD"]["scope"], taxo["CLOUD"]["live_from"]
        assert NO_THEME in why, as_of
        why = why.replace(NO_THEME, f"the one theme in taxonomy_eras.json live besides OFFSHORE (scoped to IT services) is CLOUD (from {cfrom}, "
                          f"scoped to '{cscope}'), on the watch list; the slowdown words stay here")
        more = [(d, k, sc) for d, k, sc in live if k in OUT_OF_SCOPE]
        if more:                         # (2014-2017) the themes live from 2015, read on the vintage's own words
            tw, ks = h["theme_words"], {k for _, k, _ in more}
            named = [f"{k} (from {d}, scoped to '{sc}')" for d, k, sc in more]
            named = named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1]
            absent = [t for t, k in (("e-commerce", "ECOMMERCE"), ("streaming", "STREAMING"), ("climate change", "ENERGY_TRANSITION"),
                                     ("fossil", "ENERGY_TRANSITION"), ("electric vehicle", "EV"), ("crypto", "CRYPTO"),
                                     ("obesity", "GLP1"), ("glp-1", "GLP1")) if k in ks]
            if "cryptocurrenc" in tw["absent"] and "crypto" not in tw["absent"]:   # (2022-2026) a 10-K that writes 'cryptography'
                absent[absent.index("crypto")] = "cryptocurrenc"
            if "vehicle" in tw:          # (2022-2026) a 10-K that names electric vehicles as devices its networks connect
                absent.remove("electric vehicle")
            if "climate" in tw:          # (2018-2021) a 10-K that uses the words, on its own compliance and energy costs
                absent.remove("climate change")
            assert set(absent) <= set(tw["absent"]), as_of
            shown = {"cryptocurrenc": "cryptocurrency", "glp-1": "GLP-1"}
            absent = " or ".join(f"'{shown.get(t, t)}'" for t in absent)
            old = f"the one theme in taxonomy_eras.json live besides OFFSHORE (scoped to IT services) is CLOUD (from {cfrom}, scoped to '{cscope}'), on the watch list"
            assert why.count(old) == 1, as_of
            why = why.replace(old, f"CLOUD (from {cfrom}, scoped to '{cscope}') is on the watch list; OFFSHORE is scoped to IT services; {named} {'is' if len(more) == 1 else 'are'} read as out "
                              f"of scope: the {tw['doc']} does not use {absent}, and Cisco sells networking equipment and services, not goods through "
                              "physical retail" + (f", and owns no television network or bundle"
                                                   + (f" ({tw.get('video_lead', 'its video products go to service providers')}: '{tw['video']}')" if "video" in tw else "")
                                                   if "STREAMING" in ks else "")
                              + (", and no reserves or refining" if "ENERGY_TRANSITION" in ks else "")
                              + (f" (its words on climate change are {tw.get('climate_lead', 'a cost of its own')}: '{tw['climate']}')" if "climate" in tw else "")
                              + (", and makes no vehicles or vehicle parts and sells no fuel" if "EV" in ks else "")
                              + (f" (electric vehicles are devices its networks connect: '{tw['vehicle']}')" if "vehicle" in tw and "EV" in ks else "")
                              + (", and runs no payments network, bank or exchange" if "CRYPTO" in ks else "")
                              + (", and its core product is networking equipment, not software seats, services hours or information" if "GENAI" in ks else "")
                              + (f" (its words on AI: '{tw['ai']}')" if "GENAI" in ks and "ai" in tw else "")
                              + (", and no food, beverages or medical devices" if "GLP1" in ks else ""))
        stage = "in scope"
        watch = [{"theme": "CLOUD", "status": "live, in scope; not company-acknowledged; no market read",
                  "reason": (f"Live from {cfrom} and scoped to '{cscope}', which covers the switches and servers Cisco sells into enterprise data "
                             f"centers. Cisco's {cl['doc']} describes the change ('{cl['change']}') and names the cloud as a market it pursues "
                             f"('{cl['offering']}'), not as a substitute for its products. No dated evidence shows the market pricing cloud "
                             "substitution for Cisco.")}]
        sig_name, trigger = "Cloud: in scope, not acknowledged", "The 10-K names cloud as a substitute"
        theme_summary = ("cloud is live and in scope, but Cisco's 10-K names it only as a market it pursues; no dated evidence ties the "
                         "multiple to it")
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + guide_ids + latest.get("restated_sources", []) + ([div_fact["source"]] if div_fact else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, CSCO and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/CSCO/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    if h["pe_window_start"] and minus_years(as_of, 10) >= h["pe_window_start"]:   # (2010-2013) from August 2011 the ten years start later
        tail = "so the history and the P/E window start with FY2002 (FY2001 ended on July 28, 2001: the window starts 2001-07-29)"
        assert first_excl.endswith(tail), as_of
        first_excl = first_excl[:-len(tail)] + "so the history starts with FY2002; the ten-year P/E window starts later"
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['inventory_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + (f"; {latest['restated_note']}" if latest.get("restated_note") else ""))
    cash_return = latest["cash_return_text"] or h["cash_return_text"]
    if dividend:                                       # (2010-2013) the declared dividend in front of the print's repurchases
        lead = "no dividend; "
        assert latest["cash_return_text"].startswith(lead), latest["quarter"]
        cash_return = (f"dividend ${dividend:.2f} a year, ${dividend / 4:.2f} a quarter ({div_fact['doc'] if div_fact else vintages[-1]['fy_label'].replace('FY', 'FY20') + ' 10-K'}); "
                       + latest["cash_return_text"][len(lead):])
    if min(eps_hist) != 2002:                          # (2010-2013) the engine's comment names the history's first year
        assert engine.count(ENGINE_START) == 1
        engine = engine.replace(ENGINE_START, f"Cisco's history starts with\n# FY{min(eps_hist)}, ten fiscal years"
                                + "".join(f" (FY{y} left out)" for y in sorted(excluded)) + f", and is long enough for every line, so each is r2's.")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
CSCO Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Nasdaq: CSCO)  ·  {h["business_line"]}
Generated by retro/build_csco.py from retro/facts/CSCO.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "CSCO"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); hardware signals with Cisco's "
               "rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no {"fiscal-year " if ranged else ""}margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {rev[max(rev)] * (1 + fy_rev[0] / 100):.4f}
FY_REVENUE_LABEL = {R(fy_rev[1])}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and investments ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_usd_b(h['fcf_b'])} ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/CSCO)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("CSCO"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
