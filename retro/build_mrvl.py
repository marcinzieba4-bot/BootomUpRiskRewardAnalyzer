#!/usr/bin/env python3
"""
Build MRVL retrospective models from the dated fact sheet (retro/facts/MRVL.json).

The MRVL sibling of build_lrcx.py and build_amd.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with the
semiconductor signals and Marvell's own rule-T thresholds (retro/templates/mrvl_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and notes whose 'published' date is <= AS_OF, and puts the figures of a later
     filing ('print_revisions') in place of the release's from that filing's own day (the PPG rule; the 8-K of 2009-06-09 on Q1 FY10),
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (the factor of every split after AS_OF is undone),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any MRVL model was built; retro/README.md, "MRVL"):
  - EPS: GAAP diluted EPS (from continuing operations where a filing reports that line, the LOW and UNP rule: from the Q4 FY17 release), each year
    from the latest 10-K public on the date. The company's non-GAAP figures also leave out stock-based compensation
    and the amortization of acquired intangible assets, so they are not used (the AVGO, PFE and V rule). FY2004, a loss as restated in the FY2007
    10-K, is excluded and takes the years before it, so the history starts with FY2005 and the P/E window on 2004-02-01 (the PFE 2003 and MU FY2003
    rule). FY2007, FY2008 and FY2016, losses, each leave only themselves (the XOM FY2020 rule), and so does FY2017, whose listed one-off charges
    exceed its income (the AAPL FY2002 test; the NKE FY2018 rule for a distorted latest year). FY2005 leaves the ten years with FY2015. FY2019 and
    FY2021 are losses and FY2020 is distorted by one-off benefits (the AVGO FY2018 mirror of that test): each leaves only itself. So do FY2022
    to FY2025, losses, and FY2026, whose gain on a business sold exceeds the rest of its income: from the FY2025 vintage FY2018 stands alone,
    and the bounds rule stands in for what one year cannot measure,
  - current-FY EPS: no filing guides a full year, so the last full year in the history stands,
  - forward revenue growth: the next quarter's revenue where a filing guides it, as a dollar range against the year-ago quarter (the NVDA level rule)
    or as the growth on it that the filing states ('yoy_stated'), or as a change on the latest quarter ('seq_stated', FY2012 10-K: read on that
    quarter's revenue and then against the year-ago quarter, the AMD and MU rule); else the latest quarter's revenue growth (the UNP rule). Words
    are display only, and so are the margin, cost and EPS lines of the outlooks the releases print from February 2013, each for one quarter,
  - guided margin step: none; the margin signals take the latest quarter's change under U.S. GAAP, charges included (the AMD rule),
  - dividend: none until the 8-K of 2012-05-17 states the first rate; then the latest quarterly rate a filing states, annualized (the LRCX rule).
The kind is DURABLE: the 10-Ks call the semiconductor and disk-drive industries cyclical, not the business (the AMD, AVGO and MU reading). OFFSHORE is
scoped to IT services; a later theme needs its reading on the 10-K then current ('theme_reads'; CLOUD from 2012-10-30). A change of name applies from its
filing until a vintage carries it ('company_names', the ACN and AVGO rule). Any event or split of the price data without a 'splits' record is refused until
its encoding is decided. A closed acquisition stays in the reported figures (the AVGO, PEP and XOM rule).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a release in a release's week. A
release after the close is dated the next trading day; on a Friday it meets that day's close. So does the one of Friday 2015-09-11, before the open.

Usage
  python3 retro/build_mrvl.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_mrvl.py --weekly 2010-01-04 2013-12-31      # the 2010-2013 dates
  python3 retro/build_mrvl.py --weekly 2014-01-06 2017-12-31      # the 2014-2017 dates
  python3 retro/build_mrvl.py --weekly 2018-01-01 2021-12-31      # the 2018-2021 dates
  python3 retro/build_mrvl.py --weekly 2022-01-03 2026-12-18      # the 2022-2026 dates
  python3 retro/build_mrvl.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MRVL/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "MRVL.json")
ENGINE = os.path.join(HERE, "templates", "mrvl_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MRVL")
SYMBOL = "MRVL"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-8, 34, 76, 3300), "gross_margin": (-9920, -4990, -60, 600), "opex_gap": (109, 46, -17, -3249),
                     "inventory_gap": (935, 463, -8, -174), "op_margin": (-38560, -18590, 1370, 118210)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_k", "yoy_stated", "prior_label", "prior_sales_k", "prior_source",
              "yoy_pct", "quote", "display", "words", "seq_stated", "seq_pct", "prev_label", "prev_sales_k"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "period_end", "raw", "extra_sources", "sales_b", "sales_pct",
              "seq_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct",
              "inventory_gap_pp", "inventory_note", "eps_q", "eps_q_prior", "eps_note", "margin_note", "sales_note", "diluted_shares_m", "cash_text",
              "debt_note", "activity_note", "next_print", "note", "outlook", "fy_actual"}
NOTE_KEYS = {"published", "source", "topic", "text"}
DIVIDEND_KEYS = {"published", "source", "quarterly", "note"}
SPLIT_KEYS = {"published", "source", "effective", "ratio", "label", "quote"}
WINDOW_FROM = "2004-01-31"      # the last day of FY2004: every split the vendor books after it needs a record


# the engine's words on the history, true while no two-year run can be measured; from the first one (FY2009 to FY2011) the second text stands
HISTORY_COMMENT = """a later loss year is a gap in it, so there is no two-year run to measure and XBULL is
# BULL's rate; every other line is r2's."""
HISTORY_COMMENT_RUN = """a later loss year is a gap in it, and growth is measured only
# between years in it. It is long enough to measure every rule, so each line is r2's."""
# no two consecutive years, or a single one: what else the bounds rule then stands in for (2024 on)
HISTORY_COMMENT_APART = """a loss or distorted year is a gap in it, so there is neither a two-year run nor a
# change between consecutive years to measure: XBULL is BULL's rate and BEAR the 0% cap; every other line is r2's."""
HISTORY_COMMENT_ONE = """a loss or distorted year is a gap in it, and one usable year is left: no EPS change, CAGR
# or two-year run to measure, so BEAR is the 0% cap and BULL and XBULL take BASE's rate; every other line is r2's."""
# once FY2005 has left the ten fiscal years, nothing before the history takes part in it
HISTORY_START = """Marvell's history starts
# with FY2005 (FY2004, a loss, takes the years before it); """
HISTORY_START_TEN = """Marvell's history is the
# ten fiscal years to the latest one; """
# a release without a balance sheet: the engine's own reading of a figure not published (BASE)
INVENTORY_NOW, INVENTORY_NONE = 'float(LATEST["inventory_gap_pp"])', 'LATEST["inventory_gap_pp"]'


STATED_ENDS = {2007: dt.date(2007, 1, 27)}      # as the 10-K dates it, though February 3 was a day closer


def fiscal_year_end(n):
    """Marvell's fiscal year n ends on the Saturday closest to January 31 of calendar year n (each 10-K: 'the 52- or 53-week period ending on the
    Saturday closest to January 31'), except where the company's own 10-K dates it otherwise."""
    if n in STATED_ENDS:
        return STATED_ENDS[n]
    d = dt.date(n, 1, 31)
    return d + dt.timedelta((5 - d.weekday() + 3) % 7 - 3)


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
    g = pct(r["sales_prior_k"], r["sales_k"])
    none = r["inventory_k"] is None           # a release that prints no balance sheet: the four inventory figures stay out
    assert not none or all(p[k] is None for k in ("inventory_b", "inventory_pct", "inventory_gap_pp")), (p["quarter"], "inventories")
    want = dict(sales_pct=r1(g), seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100),
                op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - g),
                **({} if none else dict(inventory_pct=r1(pct(r["inventory_prior_k"], r["inventory_k"])), inventory_gap_pp=r1(pct(r["inventory_prior_k"], r["inventory_k"]) - g))))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and a["fy"] == p["fy"] and (a["eps_normalized"] is None) == ("excluded_note" in a), (p["quarter"], "fy_actual")
        assert a["eps_normalized"] is None or a["eps_normalized"] > 0, (p["quarter"], "a loss is excluded, with its reason")


def check_guide(g):
    """A next-quarter revenue guide as a dollar range, read against the year-ago quarter (the NVDA level rule), or as the growth on that quarter the
    filing states; or words, display only."""
    assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    if "words" in g:
        assert not set(g) & {"level_k", "yoy_pct"}, (g["doc"], "a words-only guide carries no number")
        return
    if g.get("yoy_stated"):
        assert "level_k" not in g and g["yoy_pct"][0] <= g["yoy_pct"][1], (g["doc"], "a stated growth range")
        return
    if g.get("seq_stated"):
        assert g["level_k"] == [round(g["prev_sales_k"] * (1 + x / 100)) for x in g["seq_pct"]], (g["doc"], "the dollars of a change on the quarter before")
    assert (g.get("level_stated") or g.get("seq_stated")) and g["level_k"][0] <= g["level_k"][1], (g["doc"], "a numeric guide must be a stated dollar range")
    assert [round((x / g["prior_sales_k"] - 1) * 100 + 0.0, 1) for x in g["level_k"]] == g["yoy_pct"], (g["doc"], "yoy")


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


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
    assert not [x for x in facts["events"] if x["published"] <= as_of], (as_of, "an event needs its encoding first")
    for v in [v for v in facts["history_vintages"] if v["published"] <= as_of]:      # every per-share figure is on the basis after the last split
        assert all(s["effective"] < v["published"] for s in in_effect), (as_of, "a split after a vintage needs the ORLY and NOW encoding (on_basis)")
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
    out_y = [y for y in range(last_fy + 1, cur_fy) if not excluded[y].startswith("a loss")]
    if out_y:                  # a year distorted by one-off items among the excluded ones
        kind = lambda y: "a loss" if y not in out_y else "distorted by one-off benefits" if excluded[y].startswith("distorted by one-off benefits") else "distorted by one-off charges"
        eps_label += " (" + "; ".join(f"FY{y % 100:02d} excluded, {kind(y)}" for y in range(last_fy + 1, cur_fy)) + ")"
    elif cur_fy > last_fy + 1:
        eps_label += " (" + ", ".join(f"FY{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + (" excluded, a loss)" if cur_fy == last_fy + 2 else " excluded, losses)")
    # ── forward revenue growth: a filed range for the quarter after the latest print, as growth on the year-ago quarter; with none in scope, the
    # latest quarter's revenue growth (the UNP rule) ──
    live_g = [g for g in guides if g["quarter"] == next_q]
    qg = [g for g in live_g if "yoy_pct" in g]
    words = [g for g in live_g if "words" in g]
    w = words[-1] if words else None
    year = next((g for g in reversed(guides) if g["quarter"] == f"FY{cur_fy}"), None)      # a 10-K's words on the current fiscal year
    tail = (f"; on fiscal {cur_fy}, display only ({year['doc']}): '{year['words']}'" if year else "") + "; no fiscal-year revenue, EPS or margin guide in numbers"
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        stated, sq = g.get("yoy_stated"), g.get("seq_stated")
        lvl = "" if stated else f"${g['level_k'][0] / 1000:,.0f}M-${g['level_k'][1] / 1000:,.0f}M "
        fwd_label, fwd_short, fwd_period = f"{next_q} revenue guide ({g['doc']})", f"{next_q} guide YoY", next_q
        guide_text = (f"{next_q} outlook ({g['doc']}): '{g['quote']}'" + (", the growth it states taken as such" if stated else
                         f", that is ${g['level_k'][0] / 1000:,.1f}M to ${g['level_k'][1] / 1000:,.1f}M on {g['prev_label']}'s ${g['prev_sales_k'] / 1000:,.1f}M, against {g['prior_label']}'s ${g['prior_sales_k'] / 1000:,.1f}M" if sq else f" against {g['prior_label']}'s ${g['prior_sales_k'] / 1000:,.1f}M")
                      + f": {_range(fwd)} YoY; {g['display']}{tail}")
        cat3 = f"(3) The {next_q} guide — revenue {(f"{g['seq_pct'][0]:g}% to {g['seq_pct'][1]:g}% {'above' if g['seq_pct'][0] >= 0 else 'against'} {g['prev_label']} ") if sq else lvl}({_range(fwd)} YoY), one quarter only"
        guide_ids = [g["source"], g["prior_source"]]
        fwd_note = "the next-quarter revenue guide as growth on the year-ago quarter" + (", as the filing states it" if stated else ", from the change on the quarter before that the filing states (the AMD and MU rule)" if sq else " (the NVDA level rule)")
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} revenue guide in numbers)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        guide_text = (f"{next_q}: no revenue guide in numbers in any filing (an outlook given on a call alone is not a filing)"
                      + (f"; in words, display only ({w['doc']}): '{w['words']}'" if w else "") + "; the latest quarter's revenue growth stands in (the UNP rule)" + tail)
        cat3 = f"(3) A {next_q} revenue guide — none in numbers in any filing" + (f"; the {w['doc']} in words: '{w['words']}'" if w else "")
        guide_ids = [w["source"]] if w else []
        fwd_note = "no revenue guide in numbers in any filing for the next quarter: the latest quarter's revenue growth (the UNP rule)"
    guide_ids += [year["source"]] if year else []

    # the dividend: the latest rate a filing states, the 10-K's or a later 8-K's
    divs = [d for d in facts["dividends"] if h["published"] < d["published"] <= as_of]
    dividend, dividend_note, cash_text = h["dividend_annual"], h["dividend_note"], h["cash_return_text"]
    if divs:
        d = divs[-1]
        assert set(d) == DIVIDEND_KEYS, (as_of, "a dividend with no encoding yet")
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
    # the window: up to ten years, from the day after the last excluded year that took the years before it (FY2004)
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

    # ── era-dependent text: no disruption theme in scope for a chip designer ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Marvell's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers a designer of integrated circuits on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    key_tail = ("A downturn shows up in customers'\n"
                "  orders first, then in revenue; the bear needs it in gross margin as well.")
    cat4 = (f"(4) Inventories — not in the {latest['quarter']} release, which prints no balance sheet" if latest["inventory_pct"] is None else
            f"(4) Inventories — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['inventory_gap_pp']:+.1f}pp): write-downs follow if orders slow")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # Marvell released after the previous day's close, so a print dated AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange, symbol = h["company"], h["exchange"], h["symbol"]
    renames = [n for n in facts["company_names"] if h["published"] < n["published"] <= as_of]      # the new name, until a vintage carries it
    if renames:
        company = renames[-1]["name"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p["extra_sources"]] + [public[i - 1]["source"]] + guide_ids
           + [n["source"] for n in notes] + [d["source"] for d in divs[-1:]] + [s["source"] for s in in_effect] + [n["source"] for n in renames])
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
                         + ([f"company action: {h['action_text']}"] if h.get("action_text") else [])
                         + [f"company action: {n['text']}" for n in notes if n["topic"] == "action"]
                         + [latest[k] if k == "note" else f"the release: '{latest[k]}'" for k in ("note", "outlook") if latest[k]])
    R = repr
    head = f'''#!/usr/bin/env python3
"""
MRVL Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_mrvl.py from retro/facts/MRVL.json: the constants below are the facts public on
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
               "Marvell's rule-T thresholds")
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
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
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
    if any(y - 2 in eps_hist for y in eps_hist):      # the engine's comment on the history, once a two-year run can be measured
        assert engine.count(HISTORY_COMMENT) == 1, "the engine's comment on the history moved"
        engine = engine.replace(HISTORY_COMMENT, HISTORY_COMMENT_RUN)
    elif not any(y - 1 in eps_hist for y in eps_hist):
        assert engine.count(HISTORY_COMMENT) == 1, "the engine's comment on the history moved"
        engine = engine.replace(HISTORY_COMMENT, HISTORY_COMMENT_ONE if len(eps_hist) == 1 else HISTORY_COMMENT_APART)
    if min(reported(h)) > 2005:
        assert engine.count(HISTORY_START) == 1, "the engine's comment on the history's start moved"
        engine = engine.replace(HISTORY_START, HISTORY_START_TEN)
    if latest["inventory_gap_pp"] is None:
        assert engine.count(INVENTORY_NOW) == 1, "the inventory signal moved"
        engine = engine.replace(INVENTORY_NOW, INVENTORY_NONE)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MRVL)")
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
