#!/usr/bin/env python3
"""
Build LRCX retrospective models from the dated fact sheet (retro/facts/LRCX.json).

The LRCX sibling of build_mu.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with the
semiconductor signals and Lam's own rule-T thresholds (retro/templates/lrcx_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and notes whose 'published' date is <= AS_OF, and puts the figures of a later
     10-Q ('print_revisions') in place of its release's from the 10-Q's own day (the PPG rule),
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (the factor of every split after AS_OF is undone),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any LRCX model was built; retro/README.md, "LRCX"):
  - EPS: GAAP diluted EPS, each year from the latest 10-K public on the date. Lam publishes figures without one-off items ('ongoing') for single
    quarters only, never for a full year. FY2003, a loss, is excluded and takes the years before it, so the history starts with FY2004 and the P/E
    window on 2003-06-30 (the PFE 2003 and MU FY2003 rule). FY2009, a loss, leaves only itself (the XOM FY2020 rule). FY2010-FY2026 are GAAP too: each passes the one-off test (FY2013 nearly fails it: 51%),
  - the FY2007 10-K came out nine months late, on 2008-04-01 by the acceptance rule, with FY2003-FY2006 restated for past stock option grants. The
    releases before it give no net income, so no Q4 release extends the history: until that day the FY2006 10-K's figures stand, FY2007 stays the
    current year and FY2006's EPS its EPS (the rollover rule: no EPS exists for the new year). The 8-K that withdraws the FY1997-FY2005
    statements is text (the PPG 2018 rule: it gives no figure, so the figures as filed stand),
  - current-FY EPS: no filing guides a full year, so the last full year in the history stands,
  - forward revenue growth: the next quarter's revenue where a filing guides it as a dollar range (the 8-K of 2008-12-19), against the year-ago
    quarter (the NVDA level rule), and the releases' outlooks from July 2013; a filing may withdraw a quarter's guide ('withdrawn': the 8-K of
    2020-03-17), which voids every earlier one for it (the PYPL, UPS and RCL encoding); else the latest quarter's revenue growth (the UNP rule). A guide of shipments and gross margin is words, display only,
  - guided margin step: none; the margin signals take the latest quarter's change, on the company's 'ongoing' basis where its releases give one,
    for both quarters compared (the ACN and HAL rule). From the June 2012 quarter the company's figures also leave out the amortization of acquired
    intangible assets, so both quarters are under U.S. GAAP ('margin_basis', the AVGO rule on figures without amortization). Research and selling costs and inventories are as reported,
  - dividend: none until the 8-K of 2014-04-29 states the first rate; then the latest rate a filing states, a 10-K's or a later 8-K's (the MU and
    NVDA rule). The first excluded year (FY2003) is named only while the history starts right after it, and FY2009 leaves the excluded years when it is older than the ten,
  - the 10-for-1 split, trading from 2024-10-03 ('splits', on_basis: the ORLY and NOW encoding): from that day every per-share figure published before it
    is divided by 10 and every share count multiplied by 10, a history year by the date of the 10-K it comes from; words keep the basis they were published
    on and say so. From its announcement to that day the split is text,
  - a figure the release leaves out (inventories in the two selected-results releases) is None and scores BASE (the engine's 'n/r').
The kind is CYCLICAL on the 10-Ks' own 'the cyclical nature of our business'. OFFSHORE is scoped to IT services; a later theme needs its reading on
the 10-K then current ('theme_reads'; CLOUD from 2012-10-30, ECOMMERCE, STREAMING and ENERGY_TRANSITION from 2015, EV and CRYPTO from 2020, GENAI from
2022-11-30, GLP1 from 2023-08-08). Any event, change of name or split of the price data without a 'splits' record is refused until its encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a release in a release's week. Every
release but that of 2015-10-21 (before the open) came after the close and is dated the next trading day; on a Friday (2008-01-25) it meets that day's close.

Usage
  python3 retro/build_lrcx.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_lrcx.py --weekly 2010-01-01 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_lrcx.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_lrcx.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_lrcx.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_lrcx.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/LRCX/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "LRCX.json")
ENGINE = os.path.join(HERE, "templates", "lrcx_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "LRCX")
SYMBOL = "LRCX"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-81, -38, 4, 90), "gross_margin": (-3300, -1570, 170, 1200), "opex_gap": (22, 14, 7, -73),
                     "inventory_gap": (95, 44, -7, -66), "op_margin": (-4920, -2500, -80, 3610)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_k", "prior_label", "prior_sales_k", "prior_source",
              "yoy_pct", "quote", "quote_unit", "display", "words", "words_on", "words_short", "withdrawn"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "period_end", "raw", "extra_sources", "sales_b", "sales_pct",
              "seq_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct",
              "inventory_gap_pp", "inventory_note", "eps_q", "eps_gaap", "eps_q_prior", "eps_gaap_prior", "eps_note", "margin_note", "sales_note",
              "diluted_shares_m", "shares_note", "cash_text", "debt_note", "activity_note", "next_print", "cash_return_text", "note", "outlook",
              "selected_only", "fy_actual", "margin_basis", "shipments"}
NOTE_KEYS = {"published", "source", "topic", "text"}
SPLIT_KEYS = {"published", "source", "effective", "ratio", "label", "quote", "in_effect"}      # in_effect: the filing that says so, a dated fact of its own


def fiscal_year_end(n):
    """Lam's fiscal year n ends on the last Sunday of June of calendar year n (the FY2006 10-K: 'its fiscal year ends on the last Sunday of
    June each year')."""
    d = dt.date(n, 6, 30)
    return d - dt.timedelta((d.weekday() - 6) % 7)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to."""
    d = dt.date.fromisoformat(day)
    return d.year if d <= fiscal_year_end(d.year) else d.year + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ thousands, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "revenue":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    if k == "gross_margin":
        (g0, g1), (a0, a1) = r["gross_profit_k"], r["revenue_k"]
        return round((g1 / a1 - g0 / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_k"], r["revenue_k"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1), (a0, a1) = r["rd_k"], r["sga_k"], r["revenue_k"]
        return round(pct(d0 + s0, d1 + s1) - pct(a0, a1) + 0.0, 2)
    (i0, i1), (a0, a1) = r["inventory_k"], r["revenue_k"]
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
    """Re-derive a print's margins, growth and gaps from its raw published figures ($ thousands; they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    want = dict(sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])))
    if not p.get("selected_only"):        # Q4 FY07: revenue alone
        gm, gm0 = r["gross_adj_k"] / r["sales_k"] * 100, r["gross_adj_prior_k"] / r["sales_prior_k"] * 100
        om, om0 = r["op_adj_k"] / r["sales_k"] * 100, r["op_adj_prior_k"] / r["sales_prior_k"] * 100
        ox, ox0 = r["rd_k"] + r["sga_k"], r["rd_prior_k"] + r["sga_prior_k"]
        inv = r["inventory_k"] is not None
        want.update(seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100),
                    op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)),
                    opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])),
                    inventory_pct=r1(pct(r["inventory_prior_k"], r["inventory_k"])) if inv else None,
                    inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - pct(r["sales_prior_k"], r["sales_k"])) if inv else None)
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and a["fy"] == p["fy"] and (a["eps_normalized"] is None) == ("excluded_note" in a), (p["quarter"], "fy_actual")
        assert a["eps_normalized"] is None or a["eps_normalized"] > 0, (p["quarter"], "a loss is excluded, with its reason")


MARGIN_COMMENT = """# margins are the company's own without the items it lists, where the release gives them, against the same for the year-ago quarter
"""
MARGIN_COMMENT_GAAP = """# margins are those under U.S. GAAP, against the same for the year-ago quarter: the company's own leave out amortization that recurs
"""
HISTORY_COMMENT = """Lam's history starts with
# FY2004 (FY2003, a loss, takes the years before it), long enough to measure every rule, so each line is r2's.
"""
HISTORY_COMMENT_TEN = """Lam's history holds
# the ten fiscal years to the latest (FY2009, a loss, is a gap in it), long enough to measure every rule, so each line is r2's.
"""
HISTORY_COMMENT_FIRST = """Lam's history holds
# the ten fiscal years to the latest (the first of them, FY2009, was a loss and has no EPS here), long enough to measure every rule, so each line is r2's.
"""
HISTORY_COMMENT_FULL = """Lam's history holds
# the ten fiscal years to the latest, long enough to measure every rule, so each line is r2's.
"""


def check_guide(g):
    """A next-quarter revenue guide as a dollar range, read against the year-ago quarter (the NVDA level rule); or words, display only."""
    assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    if "withdrawn" in g:           # a statement that a quarter's earlier guide is withdrawn: it carries no number
        assert set(g) == {"fy", "published", "source", "doc", "quarter", "withdrawn"}, g["doc"]
        return
    if "words" in g:
        assert not set(g) & {"level_k", "yoy_pct"}, (g["doc"], "a words-only guide carries no number")
        return
    assert g.get("level_stated") and g["level_k"][0] <= g["level_k"][1], (g["doc"], "a numeric guide must be a stated dollar range")
    assert [round((x / g["prior_sales_k"] - 1) * 100 + 0.0, 1) for x in g["level_k"]] == g["yoy_pct"], (g["doc"], "yoy")


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def on_basis(facts, as_of):
    """The fact sheet on the AS_OF share basis (the on_basis of build_orly.py and build_now.py): a split effective by AS_OF divides each per-share
    figure published before its effective day by its ratio and multiplies the share counts, a history year by the date of the filing it comes from.
    Words keep the basis they were published on and say so. No split in effect: the sheet itself, untouched."""
    splits = [s for s in facts["splits"] if s["published"] <= as_of and s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    words = lambda pub: "".join(f" (before the {s['label']} split effective {s['effective']})" for s in splits if pub < s["effective"])
    date = lambda v, key, y: f["sources"][v[key][y]]["published"]
    of = lambda x, pub: round(x / k(pub), 4)
    for v in [v for v in f["history_vintages"] if v["published"] <= as_of]:
        old = [y for y in v["eps_normalized"] if k(date(v, "eps_sources", y)) != 1]
        v["eps_normalized"] = {y: of(e, date(v, "eps_sources", y)) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: round(x * k(date(v, "shares_sources", y)), 3) for y, x in v["diluted_shares_m"].items()}
        if old:
            how = "; ".join(f"{s['ratio']} for the {s['label']} split effective {s['effective']} ({s['in_effect']['source']}) on FY{old[0][2:]}-FY{old[-1][2:]}" for s in splits)
            v["normalization"] += f"; per share ÷{how}, the figures named before it as published"
            v["shares_note"] = f", ×{how}"
        if k(v["published"]) != 1:
            pay, rest = v["cash_return_text"].split("; on share repurchases: ", 1)
            v.update(dividend_annual=of(v["dividend_annual"], v["published"]), dividend_note=v["dividend_note"] + words(v["published"]),
                     cash_return_text=f"{pay}{words(v['published'])}; on share repurchases: {rest}")
    for p in [p for p in f["prints"] if p["published"] <= as_of and k(p["published"]) != 1]:
        pub = p["published"]
        p.update({x: of(p[x], pub) for x in ("eps_q", "eps_gaap", "eps_q_prior", "eps_gaap_prior") if p.get(x) is not None})
        if p.get("diluted_shares_m") is not None:
            p["diluted_shares_m"] = round(p["diluted_shares_m"] * k(pub), 3)
        if p.get("eps_note"):
            p["eps_note"] += words(pub)
        a = p.get("fy_actual")
        if a:
            a.update(eps_normalized=None if a["eps_normalized"] is None else of(a["eps_normalized"], pub), diluted_shares_m=round(a["diluted_shares_m"] * k(pub), 3),
                     normalization_note=a["normalization_note"] + words(pub))
    for g in [g for g in f["guides"] if g["published"] <= as_of and g.get("display")]:
        g["display"] += words(g["published"])
    for d in [d for d in f["dividends"] if d["published"] <= as_of]:
        d.update(quarterly=of(d["quarterly"], d["published"]), note=d["note"] + words(d["published"]))
    return f, [x for s in splits for x in (s["source"], s["in_effect"]["source"])]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for v in chart.get("events", {}).get("splits", {}).values()}
    in_effect = [s for s in facts["splits"] if s["published"] <= as_of and s["effective"] <= as_of]
    assert {d for d in booked if "2003-06-30" < d <= as_of} == {s["effective"] for s in in_effect}, (as_of, "a split of the price data without a 'splits' record")
    pending = [s for s in facts["splits"] if s["published"] <= as_of < s["effective"]]
    assert all(set(s) == SPLIT_KEYS for s in in_effect + pending), (as_of, "a split field with no encoding yet")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}      # as traded: the vendor's series times the splits after AS_OF; from a split on, earlier days on the new basis
    for k in ("events", "company_names"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (as_of, k, "needs its encoding first")
    facts, split_ids = on_basis(facts, as_of)
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    guides = [g for g in facts["guides"] if g["published"] <= as_of]
    for g in guides:
        check_guide(g)
    public = []
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:
        for x in [x for x in facts["print_revisions"] if x["published"] <= as_of and x["quarter"] == p["quarter"]]:      # a 10-Q's figures, from its own day
            p = {**p, **{k: v for k, v in x.items() if k not in ("published", "source")}, "extra_sources": p["extra_sources"] + [x["source"]]}
        check_print(p)
        public.append(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it); a year excluded from the EPS history ('eps_excluded') is still reported
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints or prints[-1].get("selected_only"):
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K; the ten fiscal years to the latest stay
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                d = {**h[k], **({y: a[k]} if a[k] is not None else {})}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int) if int(yy) > a["fy"] - 10}
            if a["eps_normalized"] is None:           # a loss year: reported, but out of the EPS history
                h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
            h.update(fy_label=a["fy_label"], normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})',
                     eps_excluded={k: t for k, t in h["eps_excluded"].items() if int(k) > a["fy"] - 10})      # an excluded year older than the ten leaves too
    latest = prints[-1]
    i = [p["quarter"] for p in public].index(latest["quarter"])
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (nq == 4)) % 100:02d}"

    # ── current-FY EPS: no full-year EPS guide in any filing, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if cur_fy > last_fy + 1:
        eps_label += " (" + ", ".join(f"FY{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + " excluded, a loss)"
    if any(p.get("selected_only") and p["fy"] == cur_fy for p in public):      # the year is over, its net income in no filing yet
        eps_label += (f"; FY{cur_fy % 100:02d} ended on {fiscal_year_end(cur_fy)}, but no filing gives its net income, "
                      "nor that of a quarter since")
    # ── forward revenue growth: a filed dollar range for the quarter after the latest print, as growth on the year-ago quarter (the NVDA
    # level rule); with none in scope, the latest quarter's revenue growth (the UNP rule) ──
    live_g = [g for g in guides if g["quarter"] == next_q]
    wd = next((g for g in reversed(live_g) if "withdrawn" in g), None)      # it voids every earlier guide for the quarter
    if wd:
        live_g = [g for g in live_g if g["published"] > wd["published"]]
    qg = [g for g in live_g if g.get("level_stated")]
    words = [g for g in live_g if "words" in g]
    w = words[-1] if words else None
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        lvl = f"${g['level_k'][0] / 1000:,.1f}M-${g['level_k'][1] / 1000:,.1f}M"
        fwd_label, fwd_short, fwd_period = f"{next_q} revenue guide ({g['doc']})", f"{next_q} guide YoY", next_q
        guide_text = (f"{next_q} outlook ({g['doc']}): '{g['quote']}'{g.get('quote_unit', ' (in thousands)')} against {g['prior_label']}'s ${g['prior_sales_k'] / 1000:,.1f}M: "
                      f"{_range(fwd)} YoY; display only: {g['display']}; no fiscal-year revenue, EPS or margin guide")
        cat3 = f"(3) The {next_q} guide — revenue {lvl} ({_range(fwd)} YoY), one quarter only"
        guide_ids = [g["source"], g["prior_source"]]
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (" + (f"{next_q} revenue guide withdrawn)" if wd else f"no {next_q} revenue guide)")
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        guide_text = ((f"{next_q}: the {wd['doc']} withdrew the revenue guide ('{wd['withdrawn']}')" if wd else
                       f"{next_q}: no revenue guide in numbers in any filing (an outlook given on a call alone is not a filing)")
                      + (f"; on {w.get('words_on', 'shipments and gross margin')}, display only ({w['doc']}): '{w['words']}'" if w else "")
                      + "; the latest quarter's revenue growth stands in (the UNP rule); no fiscal-year revenue, EPS or margin guide")
        cat3 = f"(3) A {next_q} revenue guide — " + (f"withdrawn by the {wd['doc']}" if wd else "none in any filing") + (f"; the {w['doc']} on {w.get('words_short', 'shipments')}: '{w['words'].split(';')[0]}'" if w else "")
        guide_ids = [w["source"]] if w else [wd["source"]] if wd else []

    # the dividend: the latest rate a filing states, the 10-K's or a later 8-K's
    divs = [d for d in facts["dividends"] if h["published"] < d["published"] <= as_of]
    dividend, dividend_note, cash_text = h["dividend_annual"], h["dividend_note"], h["cash_return_text"]
    if divs:
        d = divs[-1]
        dividend, dividend_note = round(d["quarterly"] * 4, 4), f"{d['note']} ({d['source']})"
        cash_text = f"a dividend of {d['note']}; on share repurchases: " + cash_text.split("; on share repurchases: ", 1)[1]
    notes = [n for n in facts["notes"] if h["published"] < n["published"] <= as_of]      # a note stands until the next 10-K
    assert all(set(n) <= NOTE_KEYS and n["topic"] in ("history", "buyback", "action") for n in notes), (as_of, "a note with no encoding yet")
    history_note = "; ".join(n["text"] for n in notes if n["topic"] == "history")
    history_note = f"On the history: {history_note}" if history_note else ""
    cash_return = (latest["cash_return_text"] or cash_text) + "".join(f"; {n['text']}" for n in notes if n["topic"] == "buyback")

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

    # ── era-dependent text: no disruption theme in scope for a maker of wafer fabrication equipment ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Lam's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers wafer fabrication equipment on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    key_tail = ("A downturn shows up in shipments\n"
                "  first, then in revenue as tools are accepted; the bear needs it in gross margin as well.")
    if latest.get("shipments") is False:           # the releases give no shipments from the September 2018 quarter on
        key_tail = ("A downturn shows up in the quarterly revenue outlook\n"
                    "  first, then in revenue; the bear needs it in gross margin as well.")
    if latest["inventory_pct"] is None:
        cat4 = f"(4) Inventories — not in the {latest['quarter']} release, which has no balance sheet"
    else:
        cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
                f"({latest['inventory_gap_pp']:+.1f}pp): write-downs follow if orders slow")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # Lam released after the previous day's close, so a print dated AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange, symbol = h["company"], h["exchange"], h["symbol"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p["extra_sources"]] + [public[i - 1]["source"]] + guide_ids
           + [n["source"] for n in notes] + [d["source"] for d in divs[-1:]] + split_ids + [s["source"] for s in pending])
    split_words = "".join(f", earlier days ÷{s['ratio']} for the split effective {s['effective']}" for s in in_effect)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {symbol} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF{split_words}, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h["eps_first_excluded"].items()) if int(y) + 1 == min(reported(h)))
    rev_text = "; ".join([f"Revenue: {latest['sales_note']}", latest["margin_note"], latest["inventory_note"], latest["eps_note"], latest["activity_note"]]
                         + [f"company action: {n['text']}" for n in notes if n["topic"] == "action"]
                         + [f"company action: a {s['label']} split is announced: '{s['quote']}'" for s in pending]
                         + [f"company action: a {s['label']} split: '{s['in_effect']['quote']}'" for s in in_effect if h["published"] < s["effective"]]
                         + [latest[k] if k == "note" else f"the release: '{latest[k]}'" for k in ("note", "outlook") if latest[k]])
    R = repr
    head = f'''#!/usr/bin/env python3
"""
LRCX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_lrcx.py from retro/facts/LRCX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); semiconductor signals with "
               "Lam's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded{split_words}) ─────────────────────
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average diluted shares, millions{h.get("shares_note", "")}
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
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the next-quarter revenue guide as growth on the year-ago quarter (the NVDA level rule)" if qg else "the next quarter's revenue guide is withdrawn: the latest quarter's revenue growth (the UNP rule)" if wd else "no revenue guide in any filing for the next quarter: the latest quarter's revenue growth (the UNP rule)"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
HISTORY_NOTE    = {R(history_note)}   # what a later filing says of the figures above, until the next 10-K
MARGIN_GUIDED   = False   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}{"   # " + latest["shares_note"] if latest["shares_note"] else ""}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"{latest['cash_text'][0].upper() + latest['cash_text'][1:]}, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_usd_b(h['fcf_b'])} ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none live"
THEME_SIGNAL_TRIGGER = "No live disruption theme"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    if latest.get("margin_basis") == "gaap":       # the engine's comment on the quarter's margins, on the print's own basis
        assert engine.count(MARGIN_COMMENT) == 1, "the engine's comment on the quarter's margins moved"
        engine = engine.replace(MARGIN_COMMENT, MARGIN_COMMENT_GAAP)
    if min(reported(h)) > 2004:                    # the engine's comment on the history, once FY2004 has left the ten years
        assert engine.count(HISTORY_COMMENT) == 1, "the engine's comment on the history moved"
        engine = engine.replace(HISTORY_COMMENT, HISTORY_COMMENT_TEN if min(eps_hist) < 2009 else HISTORY_COMMENT_FIRST if excluded else HISTORY_COMMENT_FULL)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/LRCX)")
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
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
