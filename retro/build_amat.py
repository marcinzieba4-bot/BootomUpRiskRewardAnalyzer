#!/usr/bin/env python3
"""
Build AMAT retrospective models from the dated fact sheet (retro/facts/AMAT.json).

The AMAT sibling of build_lrcx.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with the
semiconductor signals and Applied's own rule-T thresholds (retro/templates/amat_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (the factor of every split after AS_OF is undone),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any AMAT model was built; retro/README.md, "AMAT"):
  - EPS: diluted, from continuing operations before the effect of an accounting change. Where the company prints a full-year figure that leaves out
    listed one-off items only, that figure (the ACN and HAL rule): its 'ongoing' EPS of FY2002, FY2003 and FY2004 ($0.20, $0.13, $0.85). Its
    non-GAAP figures from FY2006 also leave out stock compensation and amortization, so those years are GAAP (the AVGO rule). FY2003, a loss
    under U.S. GAAP, is therefore a usable year and the history holds the full ten. FY2009 is a loss with its one-off items added back too:
    it leaves only itself, so FY2008's $0.70 stands from the Q4 FY2009 release until FY2010's $0.70, then $1.45 (FY2011). FY2012 and FY2013 are
    distorted by goodwill impairments and restructuring (reported EPS is 16% and 46% of EPS without the listed one-off items, after tax), and the
    company's figures for them also leave out amortization: each leaves only itself, so FY2011's $1.45 stands from November 2012 until the Q4 FY2014
    release (2014-11-14). FY2014 to FY2017 pass the one-off test and are GAAP: $0.90 ($0.87 from the 10-K, which raised the income taxes), $1.12,
    $1.54 and $3.17. FY2018 to FY2021 pass it too: $3.23, $2.86, $3.92 and $6.40. FY2018 is $2.96 from the Q4 FY2019 release (2019-11-15), which
    restates it for a new revenue standard ('restated' on the full-year actuals: a year takes the latest filing that reports it), and FY2017 $3.25
    from the FY2019 10-K. FY2022 to FY2026 pass it as well: $7.44, $8.11, $8.61, $8.66 and $12.62,
  - current-FY EPS: no filing guides a year's EPS, so the last full year's stands (the rollover rule); a guide for one quarter's EPS is display only,
  - forward growth: the next quarter's net sales where a filing gives it in numbers, against the year-ago quarter: the preliminary figure of
    2009-02-02 (the AMD rule for early results) and the change on the quarter before in the call transcript filed on 2009-11-12 (the AMD and MRVL
    rule). From 2010-02-18 every release prints an outlook, a change on the quarter before (from 2016-11-18 a range in dollars, the NVDA level rule);
    "approximately flat" is 0%, "up a couple of percentage points" is 2%, "up slightly" is words (the
    latest quarter's growth then stands in, the UNP rule, as on every other date). "More than 30 percent" for fiscal 2010 is one-sided: words. The
    ranges for fiscal 2012's and 2018's net sales set the segment bridge's year only. A filing may withdraw a quarter's outlook ('withdrawn', the
    LRCX and LOW encoding: the 8-K of 2020-03-23): it voids every earlier one for the quarter, and the latest quarter's growth stands in. A filing
    may revise it in numbers (the press release of 2022-10-12): the later range counts from its date,
  - no margin guide: no guided step. Margins, costs and inventories are as reported: the company prints no margin without its one-off items,
  - each quarter is compared with the year-ago column of its own release; inventories with the year-ago release,
  - dividend: $0.06 a quarter to March 2010, then the latest rate a filing states ('dividends'). New orders, backlog, segments and regions are display only (the LRCX, ASML and TXN rule).
The kind is CYCLICAL on the 10-Ks' own 'it is cyclical'. OFFSHORE is scoped to IT services; a later theme needs its reading on the 10-K then
current ('theme_reads'). Any event, change of name, print revision or split of the price data without a 'splits' record is refused until its
encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a release in a release's week. Every
release came after the close and is dated the next trading day; that of FY2009, accepted on Thursday 2009-11-12, meets Friday's close.

Usage
  python3 retro/build_amat.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_amat.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_amat.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_amat.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_amat.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_amat.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AMAT/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "AMAT.json")
ENGINE = os.path.join(HERE, "templates", "amat_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "AMAT")
SYMBOL = "AMAT"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-65, -31, 3, 88), "gross_margin": (-1250, -650, -40, 1040), "opex_gap": (52, 25, -3, -66),
                     "inventory_gap": (44, 21, -1, -59), "op_margin": (-3210, -1610, 0, 2900)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "seq_stated", "seq_pct", "level_k", "prev_label", "prev_sales_k",
              "prior_label", "prior_sales_k", "prior_source", "yoy_pct", "quote", "display", "words", "withdrawn"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "period_end", "raw", "extra_sources", "sales_b", "sales_pct",
              "seq_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct",
              "inventory_gap_pp", "inventory_note", "eps_q", "eps_q_prior", "eps_note", "margin_note", "sales_note", "diluted_shares_m", "cash_text",
              "debt_note", "activity_note", "next_print", "outlook", "fy_actual"}
NOTE_KEYS = {"published", "source", "topic", "text"}
SPLIT_KEYS = {"published", "source", "effective", "ratio", "label", "quote"}
WINDOW_FROM = "1998-01-01"      # the first day a P/E window of this series can hold


def fiscal_year_end(n):
    """Applied's fiscal year n ends on the last Sunday of October of calendar year n (the FY2007 10-K: 'The Company’s fiscal year ends on the
    last Sunday in October')."""
    d = dt.date(n, 10, 31)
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
    gm, gm0 = r["gross_profit_k"] / r["sales_k"] * 100, r["gross_profit_prior_k"] / r["sales_prior_k"] * 100
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    ox, ox0 = r["rd_k"] + r["sga_k"], r["rd_prior_k"] + r["sga_prior_k"]
    want = dict(sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])), seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100),
                opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])),
                inventory_pct=r1(pct(r["inventory_prior_k"], r["inventory_k"])),
                inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - pct(r["sales_prior_k"], r["sales_k"])))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and a["fy"] == p["fy"] and (a["eps_normalized"] is None) == ("excluded_note" in a), (p["quarter"], "fy_actual")
        assert a["eps_normalized"] is None or a["eps_normalized"] > 0, (p["quarter"], "a loss is excluded, with its reason")


def check_guide(g):
    """A next-quarter guide of net sales as a dollar figure or range (the NVDA level rule), or as a change on the quarter before (the AMD and MRVL
    rule), each read against the year-ago quarter; or words, display only."""
    assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    if "withdrawn" in g:             # a statement that a quarter's outlook is withdrawn carries no number
        assert set(g) == {"fy", "published", "source", "doc", "quarter", "withdrawn"}, g["doc"]
        return
    if "words" in g:
        assert not set(g) & {"level_k", "yoy_pct"}, (g["doc"], "a words-only guide carries no number")
        return
    if g.get("seq_stated"):
        assert g["level_k"] == [round(g["prev_sales_k"] * (1 + x / 100)) for x in g["seq_pct"]], (g["doc"], "the dollars of a change on the quarter before")
    assert (g.get("level_stated") or g.get("seq_stated")) and g["level_k"][0] <= g["level_k"][1], (g["doc"], "a numeric guide must be a stated figure or range")
    assert [round((x / g["prior_sales_k"] - 1) * 100 + 0.0, 1) for x in g["level_k"]] == g["yoy_pct"], (g["doc"], "yoy")


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _m(k):
    """$ thousands in millions: whole ones where the filing prints millions."""
    return f"${k / 1000:,.0f}M" if k % 1000 == 0 else f"${k / 1000:,.1f}M"


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat() for v in chart.get("events", {}).get("splits", {}).values()}
    in_effect = [s for s in facts["splits"] if s["published"] <= as_of]
    assert all(set(s) == SPLIT_KEYS and s["effective"] <= as_of for s in in_effect), (as_of, "an announced split needs its encoding first")
    assert {d for d in booked if WINDOW_FROM < d <= as_of} == {s["effective"] for s in in_effect}, (as_of, "a split of the price data without a 'splits' record")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}      # as traded: the vendor's series times the splits after AS_OF; from a split on, earlier days on the new basis
    for k in ("events", "company_names"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (as_of, k, "needs its encoding first")
    for v in [v for v in facts["history_vintages"] if v["published"] <= as_of]:      # every per-share figure is on the basis after the last split
        used = [v["published"]] + [facts["sources"][x]["published"] for k in ("eps_sources", "shares_sources") for x in v[k].values()]
        assert all(s["effective"] < d for s in in_effect for d in used), (as_of, "a figure published before a split needs its factor (on_basis in build_orly.py)")
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    guides = [g for g in facts["guides"] if g["published"] <= as_of]
    for g in guides:
        check_guide(g)
    public = []
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:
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
    if not prints:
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
            for yy, x in a.get("restated", {}).items():      # an earlier year that the same release restates: the latest filing that reports it
                assert set(x) == {"eps_normalized", "revenue_usd_b", "diluted_shares_m"} and all(yy in h[k] for k in x), (p["quarter"], yy)
                for k in x:
                    h[k] = {**h[k], yy: x[k]}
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
        gap = range(last_fy + 1, cur_fy)
        why_out = "a loss" if all(excluded[y].startswith("a loss") for y in gap) else "distorted by one-off charges"
        assert why_out == "a loss" or all(excluded[y].startswith("distorted by one-off charges") for y in gap), (as_of, "excluded for different reasons")
        eps_label += " (" + ", ".join(f"FY{y % 100:02d}" for y in gap) + f" excluded, {why_out})"
    # ── forward growth: a filing's net sales figure for the quarter after the latest print, as growth on the year-ago quarter; with none in
    # numbers, the latest quarter's growth (the UNP rule) ──
    live_g = [g for g in guides if g["quarter"] == next_q]
    off = max((i for i, g in enumerate(live_g) if "withdrawn" in g), default=None)      # a withdrawal voids every earlier outlook for the quarter
    wd = live_g[off] if off is not None else None
    live_g = live_g[off + 1:] if wd else live_g
    qg = [g for g in live_g if "yoy_pct" in g]
    words = [g for g in live_g if "words" in g]
    w = words[-1] if words else None
    year = next((g for g in reversed(guides) if g["quarter"] == f"FY{cur_fy}"), None)      # a report's words, or its range, on the current fiscal year
    fyg = year if year and "yoy_pct" in year else None      # a range for the year sets the segment bridge's revenue; BASE keeps to the next quarter's guide
    if fyg:
        tail = f"; for fiscal {cur_fy} ({fyg['doc']}): '{fyg['quote']}', {_range(fyg['yoy_pct'])} on {fyg['prior_label']}, and {fyg['display']}; no margin guide"
    else:
        tail = (f"; on fiscal {cur_fy}, display only ({year['doc']}): '{year['words']}'" if year else "") + "; no net sales, EPS or margin guide for the year in numbers"
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        sq = g.get("seq_stated")
        one = g["level_k"][0] == g["level_k"][1]
        lvl = f"${g['level_k'][0] / 1000:,.0f}M" + ("" if one else f"-${g['level_k'][1] / 1000:,.0f}M")
        fwd_label, fwd_short, fwd_period = f"{next_q} net sales guide ({g['doc']})", f"{next_q} guide YoY", next_q
        guide_text = (f"{next_q} outlook ({g['doc']}): '{g['quote']}'" + (f", that is {lvl} on {g['prev_label']}'s {_m(g['prev_sales_k'])}" if sq else "")
                      + f", against {g['prior_label']}'s {_m(g['prior_sales_k'])}: {_range(fwd)} YoY; {g['display']}{tail}")
        cat3 = f"(3) The {next_q} guide — net sales {lvl} ({_range(fwd)} YoY), one quarter only"
        guide_ids = [g["source"], g["prior_source"]]
        fwd_note = "the next quarter's net sales as growth on the year-ago quarter" + (", from the change on the quarter before that the filing states" if sq else ", from the dollar figure the filing states")
    elif wd:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} net sales growth ({next_q} outlook withdrawn)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} net sales YoY", latest["quarter"]
        guide_text = f"{next_q}: Applied '{wd['withdrawn']}' ({wd['doc']}); the latest quarter's net sales growth stands in (the UNP rule)" + tail
        cat3 = f"(3) A {next_q} net sales guide — withdrawn by the {wd['doc']}"
        guide_ids = [wd["source"]]
        fwd_note = "the next quarter's outlook is withdrawn: the latest quarter's growth (the UNP rule)"
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} net sales growth (no {next_q} net sales guide in numbers)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} net sales YoY", latest["quarter"]
        guide_text = (f"{next_q}: no net sales guide in numbers in any filing (an outlook given on a call alone is not a filing)"
                      + (f"; in words, display only ({w['doc']}): '{w['words']}'" if w else "") + "; the latest quarter's net sales growth stands in (the UNP rule)" + tail)
        cat3 = f"(3) A {next_q} net sales guide — none in numbers in any filing" + (f"; the {w['doc']} in words: '{w['words']}'" if w else "")
        guide_ids = [w["source"]] if w else []
        fwd_note = "no net sales guide in numbers in any filing for the next quarter: the latest quarter's growth (the UNP rule)"
    guide_ids += [year["source"]] if year else []
    guide_ids += [fyg["prior_source"]] if fyg else []

    # the dividend: the latest rate a filing states, the 10-K's or a later 8-K's
    divs = [d for d in facts["dividends"] if h["published"] < d["published"] <= as_of]
    dividend, dividend_note, cash_text = h["dividend_annual"], h["dividend_note"], h["cash_return_text"]
    if divs:
        d = divs[-1]
        dividend, dividend_note = round(d["quarterly"] * 4, 4), f"{d['note']} ({d['source']})"
        cash_text = f"a dividend of {d['note']}; on share repurchases: " + cash_text.split("; on share repurchases: ", 1)[1]
    notes = [n for n in facts["notes"] if h["published"] < n["published"] <= as_of]      # a note stands until the next 10-K
    assert all(set(n) <= NOTE_KEYS and n["topic"] in ("buyback", "action") for n in notes), (as_of, "a note with no encoding yet")
    cash_return = cash_text + "".join(f"; {n['text']}" for n in notes if n["topic"] == "buyback")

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
    # the window: up to ten years (pe_window_start, None here, would cut it after an excluded year that takes the years before it)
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

    # ── era-dependent text: no disruption theme in scope for a maker of equipment for chips, displays and solar cells ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Applied's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers equipment to make chips, displays and solar cells on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    key_tail = ("A downturn shows up in new orders and backlog\n"
                "  first, then in net sales; the bear needs it in gross margin as well.")
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against net sales {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['inventory_gap_pp']:+.1f}pp): write-downs follow if orders slow")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # Applied released after the previous day's close, so a print dated AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange, symbol = h["company"], h["exchange"], h["symbol"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p["extra_sources"]] + [public[i - 1]["source"]] + guide_ids
           + [n["source"] for n in notes] + [d["source"] for d in divs[-1:]] + [s["source"] for s in in_effect])
    split_words = ", days before " + " and ".join(s["effective"] for s in in_effect) + f" on the basis after those {in_effect[0]['label']} splits"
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
    rev_text = "; ".join([f"Net sales: {latest['sales_note']}", latest["margin_note"], latest["inventory_note"], latest["eps_note"], latest["activity_note"]]
                         + [f"company action: {n['text']}" for n in notes if n["topic"] == "action"] + [f"the release: '{latest['outlook']}'"])
    R = repr
    fy_rev = sum(fyg["level_k"]) / 2e6 if fyg else rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = (f"the midpoint of the {fy_now} net sales range of {_m(fyg['level_k'][0])}-{_m(fyg['level_k'][1])[1:]} ({fyg['doc']})" if fyg else
                    f"the {fwd_label}, YoY, applied to the year (no {fy_now} net sales guide in numbers)")
    head = f'''#!/usr/bin/env python3
"""
AMAT Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_amat.py from retro/facts/AMAT.json: the constants below are the facts public on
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
               "Applied's rule-T thresholds")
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
EPS_FIRST_EXCLUDED = ""
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average diluted shares, millions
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
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
HISTORY_NOTE    = ""
MARGIN_GUIDED   = False   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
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
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/AMAT)")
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
