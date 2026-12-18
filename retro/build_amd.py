#!/usr/bin/env python3
"""
Build AMD retrospective models from the dated fact sheet (retro/facts/AMD.json).

The AMD sibling of build_mu.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics,
with the AVGO, NVDA and MU semiconductor signals and AMD's own rule-T thresholds (retro/templates/amd_engine.py.tmpl). For each
as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's AMD series; no split since 2000-08-22, so every
     price from the P/E window's start is the close as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

AMD's fiscal year ended on the last Sunday in December to FY2006 and ends on the last Saturday in December from FY2007 (FY2006
10-K). The method r2 inputs map as follows (retro/README.md, "AMD"; decided before any AMD model was built or scored):
  - EPS: GAAP diluted EPS (from continuing operations where reported), each year from the latest filing that reports it (AMD
    published no EPS excluding only one-offs for any year: its non-GAAP figures also remove the recurring amortization of acquired
    intangibles). FY2003 is a loss and takes the years before it (the PFE 2003 and MU FY2003 rule), so the history and the P/E window
    start with FY2004 ('pe_window_start'). FY2006, FY2007 and FY2008 are losses: each is excluded as the latest year when it comes and
    stays a gap ('eps_excluded'), its own days leave the P/E window, and FY2005 stays the last full year;
  - current-FY EPS: no filing of the period gives an EPS guide, so the last full year in the history stands (the rollover rule);
  - forward revenue growth: the next quarter's revenue guide where a filing states it in numbers, as a dollar level read against the
    year-ago quarter from its own release (the NVDA level rule: a stated level, or a stated change on a stated quarter's revenue;
    'roughly flat' is 0, the SPGI and MMM rule; an estimate for a quarter just ended, made before its print, is that quarter's guide,
    the TMO rule); otherwise the latest quarter's revenue growth (the UNP rule), with the release's outlook words display only;
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's operating-margin change.
The kind is DURABLE: AMD's 10-Ks call the semiconductor industry cyclical, not AMD's own business (the AVGO and MU reading). No
disruption theme in taxonomy_eras.json is live for a microprocessor and graphics maker in 2008-2009, so the builder refuses events
until a theme encoding is decided. The listing is the NYSE throughout ('listings' empty; display only).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. AMD released after the close, so a print is dated the next trading day; on a Friday that is
the week's last trading day, and the print meets its close (public before the open; the AVGO rule).

Output goes to staging/retrospective/AMD until the series is added to the archive (--out archive/retrospective/AMD).

2014-2017 (retro/README.md, "AMD 2014-2017"): the history holds the ten fiscal years to the latest one, so a Q4 print's year drops the
first year still in it (FY2004 from the Q4 2014 print, FY2005 from Q4 2015, FY2006 from Q4 2016; the 10-K vintages cut alike);
ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, are read on each 10-K's own words ('theme_reading') and are out of scope; the
listing moves to NASDAQ on 2015-01-02 (the 'listings' record from the 8-K of 2014-12-09; display only).

2018-2021 (retro/README.md, "AMD 2018-2021"): FY2017-FY2020 are profits kept at GAAP by the one-off tests, so a Q4 print's year can
carry EPS; the Q4 2018 release republishes FY2017 on ASC 606 as a loss ('fy_actual.restates': from that print to the FY2018 10-K the
restated year replaces the vintage's, a loss leaving the EPS history as a gap); each release guides the next quarter's revenue as a
dollar level plus or minus a stated amount ('level_stated'), and from Q4 2019 the fiscal-year revenue growth guide ('fy_revenue', on
the next-quarter guide of the same release) sets the segment bridge's total only (display: the r2 order puts the next quarter first,
the ADBE rule); EV (2020-01-01) and CRYPTO (2020-10-21) are read on each 10-K's own words and are out of scope.

2022-2026 (retro/README.md, "AMD 2022-2026"): the FY2021-FY2025 10-Ks reserve Item 6, so each vintage holds three statement years and
the earlier years carried (the fact sheet's work; the builder reads the vintage as before); FY2021-FY2025 are profits kept at GAAP by
the one-off tests, FY2025 from continuing operations (ZT Systems' manufacturing business discontinued); the next-quarter revenue guide
is a dollar level in every release (from Q3 2026 plus or minus a stated percent, as a dollar band) and the 8-K of 2022-10-06's
preliminary Q3 2022 revenue an estimate for a quarter just ended (the TMO rule); GENAI (2022-11-30) and GLP1 (2023-08-08) are read on
each 10-K's own words ('theme_reading') and are out of scope.

Usage
  python3 retro/build_amd.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_amd.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_amd.py 2008-04-11
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AMD/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "AMD.json")
ENGINE = os.path.join(HERE, "templates", "amd_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "AMD")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-76, -31, 15, 63), "gross_margin": (-2830, -1240, 350, 1460), "opex_gap": (89, 48, 6, -57),
                     "inventory_gap": (220, 113, 6, -72), "op_margin": (-8630, -4390, -150, 3880)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
# the guide fields this builder has an encoding for (the NVDA level fields: a stated dollar level, or a stated change on a stated
# quarter's revenue, 'seq_pct' on 'base_sales_m'; and an estimate for a quarter just ended, the TMO rule); any other field needs its
# encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "seq_pct", "base_quarter", "base_sales_m",
              "prior_label", "prior_sales_m", "prior_source", "yoy_pct", "quote", "display", "words", "estimate_after_end",
              "fy_revenue"}


def fiscal_year_end(n):
    """AMD's fiscal year n ends on the last Sunday in December to 2006 and on the last Saturday in December from 2007 (the FY2006
    10-K: 'We use a 52- to 53-week fiscal year ending on the last Sunday in December. ... Commencing in 2007, we will use a 52- to
    53-week fiscal year ending on the last Saturday in December.')."""
    d = dt.date(n, 12, 31)
    return d - dt.timedelta((d.weekday() - (6 if n <= 2006 else 5)) % 7)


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


def check_guide(g):
    """A next-quarter revenue guide: a stated dollar level, or a stated change on a stated quarter's revenue read as a dollar level,
    then against the year-ago quarter from its own release (the NVDA level rule); or words, display only."""
    if "words" in g:              # words only: no figure, display only
        assert not set(g) & {"seq_pct", "level_m", "yoy_pct"}, (g["doc"], "a words-only guide carries no number")
        return
    if g.get("level_stated"):
        lv = g["level_m"]
    else:
        lv = [round(g["base_sales_m"] * (1 + x / 100), 2) for x in g["seq_pct"]]
    assert lv == g["level_m"] and lv[0] <= lv[1], (g["doc"], lv)
    assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose share basis predates it and multiplies share counts by it (the NVDA helper; AMD has no split in scope, so this is the
    identity unless a split is added)."""
    f = copy.deepcopy(facts)
    splits = [s for s in f.get("splits", []) if s["effective"] <= as_of]
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    for v in f["history_vintages"]:
        basis = lambda y: v.get("share_basis", {}).get(y, v["published"])
        v["eps_normalized"] = {y: e / k(basis(y)) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: n * k(basis(y)) for y, n in v["diluted_shares_m"].items()}
        notes = []
        for s in splits:
            restated = [y for y in sorted(v["eps_normalized"]) if basis(y) < s["effective"]]
            if restated:
                notes.append(f"per share ÷{s['ratio']:g} for the split effective {s['effective']} ({s['source']}) on "
                             f"FY{restated[0][2:]}-FY{restated[-1][2:]}")
        v["split_note"] = "; ".join(notes)
    for p in f["prints"]:
        r = k(p["published"])
        p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r, p["eps_q_prior"] / r, p["diluted_shares_m"] * r
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is not None:
            p["fy_actual"]["eps_normalized"] /= r
        if p.get("fy_actual"):
            p["fy_actual"]["diluted_shares_m"] *= r
    for d in f.get("dividends", []):
        d["quarterly"] /= k(d["published"])
    for v in f["history_vintages"]:
        if v.get("dividend_annual") is not None:
            v["dividend_annual"] /= k(v["published"])
    return f, [s["source"] for s in splits]


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart("AMD")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    # a guide public on AS_OF may carry only encoded fields (NVDA's level rule and the TMO estimate of a quarter just ended)
    for g in [g for g in facts.get("guides", []) if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    facts, split_ids = on_basis(facts, as_of)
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
    # no disruption theme in taxonomy_eras.json is live for a microprocessor and graphics maker in 2008-2009 (OFFSHORE is scoped to
    # IT services): the
    # builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the AMD builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # a loss year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            for ry, r in sorted((a.get("restates") or {}).items()):   # (AMD 2018-2021) a prior year the Q4 release
                # republishes on a new basis (FY2017 on ASC 606 in the Q4 2018 release): it replaces the vintage's until the next 10-K
                h.update(revenue_usd_b={**h["revenue_usd_b"], ry: r["revenue_usd_b"]},
                         diluted_shares_m={**h["diluted_shares_m"], ry: r["diluted_shares_m"]},
                         normalization=f'{h["normalization"]}; {r["note"]}')
                if r["eps"] < 0:
                    h.update(eps_normalized={k: v for k, v in h["eps_normalized"].items() if k != ry},
                             eps_excluded={**h.get("eps_excluded", {}), ry: r["excluded_note"]})
                else:
                    h.update(eps_normalized={**h["eps_normalized"], ry: r["eps"]},
                             eps_excluded={k: v for k, v in h.get("eps_excluded", {}).items() if k != ry})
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
            old = sorted(k for k in h["revenue_usd_b"] if int(k) <= a["fy"] - 10)
            if old:     # (AMD 2014-2017) the ten fiscal years to the latest one: the Q4 print's year drops the first (the HON,
                        # UPS, WM and TMO rule; no 2008-2013 date holds more than ten)
                for d in ("eps_normalized", "eps_excluded", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
                    h[d] = {k: v for k, v in h.get(d, {}).items() if int(k) > a["fy"] - 10}
                h["eps_first_excluded"] = {k: v for k, v in h.get("eps_first_excluded", {}).items()   # an excluded year's note
                                           if int(k) + 1 > a["fy"] - 10}                           # leaves with the year after it
                h["extended"] += f'; FY{old[-1][2:]} leaves (the ten fiscal years to the latest one)'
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
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing of the period, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = (f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (FY" +
                       ", FY".join(f"{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + " excluded)") if cur_fy > last_fy + 1 else eps_label
    # ── forward revenue growth: the latest numeric guide in a filing for the quarter after the latest print, a dollar level read as
    # growth on the year-ago quarter from its own release (the NVDA level rule); with none in scope, the latest quarter's revenue
    # growth (the UNP rule), the release's outlook words display only ──
    live = [g for g in facts.get("guides", []) if g["published"] <= as_of and g.get("quarter") == next_q]
    qg = [g for g in live if "level_m" in g]
    words = [g for g in live if "words" in g]
    w = words[-1] if words else None
    guide_ids = []
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        lvl = f"${g['level_m'][0]:,.2f}M" if g["level_m"][0] == g["level_m"][1] else f"${g['level_m'][0]:,.2f}M-${g['level_m'][1]:,.2f}M"
        stated = (lvl if g.get("level_stated") else
                  f"{_range(g['seq_pct'])} on {g['base_quarter']} of ${g['base_sales_m']:,.1f}M, i.e. {lvl}")
        later_words = (f"; restated in words in the {w['doc']}: '{w['words']}' (the last numeric range stands, the ACN rule)"
                       if w and w["published"] > g["published"] else "")
        earlier = [x for x in qg[:-1]]
        superseded = (f"; it replaces the {earlier[-1]['doc']}'s figure (${earlier[-1]['level_m'][0]:,.2f}M)" if earlier else "")
        est = f"; {g['estimate_after_end']}" if g.get("estimate_after_end") else ""
        fwd_label = f"{next_q} revenue guide ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} guide YoY", next_q
        guide_text = (f"{next_q} outlook ({g['doc']}): revenue {stated} ('{g['quote']}') against {g['prior_label']}'s "
                      f"${g['prior_sales_m']:,.1f}M: {_range(fwd)} YoY{est}; display only: {g['display']}{superseded}{later_words}; "
                      "no fiscal-year revenue, EPS or margin guide")
        cat3 = f"(3) The {next_q} guide — revenue {stated} ({_range(fwd)} YoY): AMD guides one quarter at a time, mostly in words"
        guide_ids = [g["source"], g["prior_source"]] + ([w["source"]] if later_words else []) + [x["source"] for x in earlier[-1:]]
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide in numbers)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        guide_text = (f"{next_q}: no revenue guide in numbers in any filing"
                      + (f"; in words only ({w['doc']}): '{w['words']}' (display only: words are not figures, the NVDA rule)" if w else "")
                      + "; the latest quarter's revenue growth stands in (the UNP rule); no fiscal-year revenue, EPS or margin guide")
        cat3 = (f"(3) A {next_q} revenue guide — none in numbers" + (f"; the {w['doc']} says '{w['words']}'" if w else ""))
        guide_ids = [w["source"]] if w else []
    # (AMD 2018-2021) the fiscal-year revenue growth guide in force for the current year: the segment bridge's total only (display;
    # the r2 order puts the next quarter first, the ADBE rule); a fiscal year's revenue in words gives no field
    fyg = [g for g in facts.get("guides", []) if g["published"] <= as_of and g.get("fy_revenue", {}).get("fy") == cur_fy]
    fy_rev_guide = fyg[-1] if fyg else None
    fy_rev_num = fy_rev_guide["fy_revenue"]["growth_pct"] if fy_rev_guide else None
    if fy_rev_guide:
        fr = fy_rev_guide["fy_revenue"]
        fy_rev_text = (f"{fy_now} revenue ({fy_rev_guide['doc']}): '{fr['quote']}' ("
                       + (f"{_range(fy_rev_num)}: " if fy_rev_num else "") + f"{fr['reading']})")
        guide_text = guide_text.replace("; no fiscal-year revenue, EPS or margin guide",
                                        f"; {fy_rev_text}; no EPS or operating margin guide")
        guide_ids.append(fy_rev_guide["source"])
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: none since 1996 (each 10-K's Item 5) ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
    if h["dividend_annual"] is not None:
        divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── listing: the NYSE throughout 2008-2009 (display only; 'listings' holds any later move) ──
    listing = [x for x in facts.get("listings", []) if x["published"] <= as_of and x["effective"] <= as_of]
    exchange = listing[-1]["exchange"] if listing else h["exchange"]
    listing_ids = [listing[-1]["source"]] if listing else []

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
    # the window: up to ten years, from the day after the last excluded year that took the years before it (FY2003)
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
    key_tail = ("A microprocessor price war shows up in average selling prices and\n"
                "  gross margin first; the bear needs it in inventories as well.")
    theme_summary = "no disruption theme has dated evidence"
    # the theme clause of the 'why': the 2008-2009 vintages carry it in their own text; from the FY2009 10-K the builder adds it, and
    # from CLOUD's live date (2012-10-30) it names every live theme with its registered scope and the 10-K's own cloud words (AMD
    # 2010-2013: cloud computing is a market AMD's server processors serve, not a substitute for them, the NVDA FY2013 and AVGO
    # FY2012 reading, so CLOUD is out of scope and the watch list stays empty)
    why = h["why"]
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (AMD 2014-2017) ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are read on the vintage's
    # own 10-K words ('theme_reading'): none names AMD's business, so each is out of scope and the watch list stays empty
    later = ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",   # (AMD 2018-2021) EV and CRYPTO read alike
             "GENAI", "GLP1")                                                # (AMD 2022-2026) GENAI and GLP1 read alike
    assert {k for _, k, _ in live} <= {"OFFSHORE", "CLOUD", *later}, (as_of, "a live theme needs its scope reading for AMD first", live)
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        assert h.get("cloud_quote"), (as_of, "CLOUD is live: the vintage needs its cloud reading")
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        readings = "".join(f"; {k}: {h['theme_reading'][k]}" for _, k, _ in live if k in later)
        why += ("; no disruption theme in the registry is live for a microprocessor and graphics maker on this date (of the live "
                f"themes, {scopes}; the {h['cloud_doc']} names cloud computing only as a market AMD's server processors serve: "
                f"'{h['cloud_quote']}', the NVDA FY2013 and AVGO FY2012 reading{readings}), so the watch list is empty")
    elif "no disruption theme" not in why:
        why += ("; no disruption theme in taxonomy_eras.json is live for a microprocessor and graphics maker on this date (OFFSHORE "
                "is scoped to IT services)")
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['inventory_gap_pp']:+.1f}pp): write-downs follow if selling prices fall below cost")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: AMD released after the previous day's close, so a print dated
    # AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + guide_ids + ([dividend_src] if dividend_src else []) + split_ids + listing_ids)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, AMD and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/AMD/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['inventory_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    cash_return = latest["cash_return_text"] or h["cash_return_text"]
    listing_note = f"; {listing[-1]['note']}" if listing else ""
    R = repr
    head = f'''#!/usr/bin/env python3
"""
AMD Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: AMD)  ·  {h["business_line"]}
Generated by retro/build_amd.py from retro/facts/AMD.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "AMD"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); semiconductor signals with "
               "AMD's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only{listing_note}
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{"; " + h["split_note"] if h.get("split_note") else ""}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label_short}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the next-quarter revenue guide as growth on the year-ago quarter (the NVDA level rule)" if qg else "no revenue guide in numbers in any filing: the latest quarter's revenue growth (the UNP rule)"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fy_rev_num or fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fy_now} revenue growth guide ({fy_rev_guide['doc']}), {_range(fy_rev_num)}" if fy_rev_num else f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and marketable securities ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_usd_b(h['fcf_b'])} ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/AMD)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("AMD"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
