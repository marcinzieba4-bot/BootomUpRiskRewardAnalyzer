#!/usr/bin/env python3
"""
Build GLW retrospective models from the dated fact sheet (retro/facts/GLW.json).

The GLW sibling of build_txn.py and build_mu.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with the
technology-hardware signals and Corning's own rule-T thresholds (retro/templates/glw_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides, currency effects, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any GLW model was built; retro/README.md, "GLW"):
  - EPS: diluted EPS from continuing operations under U.S. GAAP, each year from the latest 10-K public on the date. The company's figure excluding
    special items also removes the quarterly change in value of the asbestos settlement, which recurs, so it is shown only (the PPG rule). 2005 is
    distorted by one-off charges (the AAPL FY2002 test) and takes the loss years before it (the PFE 2003 rule): the history starts with 2006 and
    the P/E window on 2006-01-01. 2008 is distorted by one-off benefits (the mirror test): from its Q4 release it is reported but out of the EPS
    history, and its own days leave the window (the NKE FY2018 rule). A Q4 release extends the history until the 10-K,
  - current-FY EPS: the company's guides are for EPS before special items, so the last full year in the history stands (the BMY rule),
  - forward growth: the next quarter's sales, a dollar range in the releases to October 2008, against the year-ago quarter (the NVDA level rule); the
    update of November 2007 is a guide of its own. With none in scope, the latest quarter's growth (the UNP rule), less the currency effect its
    10-Q states from that filing's day (the NKE, PEP, SHW and PPG rule),
  - guided margin step: none; quarter margins and EPS are as reported,
  - dividend: the latest quarterly rate a filing states as declared,
  - the 8-K of April 5, 2013, which restates 2010-2012 for a change in pension accounting, is a vintage of its own (the MSFT and DHR recast rule) that
    keeps the notes since the 10-K; preliminary figures of a quarter and outlooks in words are notes, not prints or guides (the UNP and SHW rule),
  - from 2013 the 10-Q's growth of 'core net sales', which leave out the yen's change alone (from 2014 the won's as well), is that quarter's growth less
    currency; for a fourth quarter, which has no 10-Q, the release's, from the release's day ('stated_in'),
  - 2016 is distorted by one-off benefits (the mirror test, the gain on the Dow Corning exchange): from its Q4 release it is out like 2008,
  - 2017 (a loss on the Tax Act's charges, a profit without them) and 2020 (reported EPS under half of that without the listed items) are distorted by
    one-off charges (the AAPL FY2002 test): each is out from its Q4 release,
  - with no next-quarter guide, a full-year guide of the company's sales in numbers is the forward growth (the frozen table's fallback): in 2018, on the
    core basis (constant exchange rates), against core sales of 2017 at the same rates. A next-quarter guide of core sales (2021) is read
    against core sales of the year-ago quarter ('basis').
  - 2023 and 2024 (reported EPS under half of that without the listed items, currency among them) are out from their Q4 releases, so 2022's EPS is the
    anchor until 2025's. From 2022 every release guides the next quarter's core sales; the update of July 2024 is a guide of its own. The 8-Ks of
    April 2025 and April 2026 that recast the segments are vintages of their own days for the segment lines alone.
The kind is DURABLE, the default: no 10-K in the sheet calls the business cyclical. OFFSHORE is scoped to IT services; a later theme needs its
reading on the 10-K then current ('theme_reads'). Any event, change of name, or split inside the window is refused until its encoding is decided.
The exchange is the vintage's, or that of a move of the listing in 'exchanges' from the day it takes effect.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a release in a release's week. Every
release of the sheet came before the open and is dated that day; the week's date is the next trading day.

Usage
  python3 retro/build_glw.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_glw.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_glw.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_glw.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_glw.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_glw.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/GLW/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "GLW.json")
ENGINE = os.path.join(HERE, "templates", "glw_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "GLW")
SYMBOL = "GLW"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-110, -48, 15, 50), "gross_margin": (-2560, -1200, 160, 920), "opex_gap": (43, 22, 0, -19),
                     "inventory_gap": (55, 25, -6, -18), "op_margin": (-22070, -10910, 240, 6480)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "prior_label", "prior_sales_m", "prior_source", "yoy_pct", "quote", "display",
              "basis"}      # basis: the company's own measure the guide is given in (core sales: constant exchange rates), read against the same measure a year before; quarter "FY18": a full-year guide
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "period_end", "raw", "extra_sources", "sales_b", "sales_pct",
              "seq_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct",
              "inventory_gap_pp", "inventory_note", "eps_q", "eps_gaap", "eps_q_prior", "eps_note", "margin_note", "sales_note",
              "diluted_shares_m", "shares_note", "cash_text", "debt_note", "activity_note", "next_print", "cash_return_text", "note", "outlook", "fy_actual"}
FX_KEYS = {"published", "source", "doc", "quarter", "fx_m", "sales_pct_ex_fx", "quote", "stated_in"}      # stated_in: a filing other than the 10-Q (a fourth quarter's release)
NOTE_KEYS = {"published", "source", "topic", "text", "later_that_day"}      # later_that_day: filed after the 10-K of the same day


def fiscal_year_end(n):
    """Corning's fiscal year is the calendar year."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    a0, a1 = r["revenue_m"]
    if k == "revenue":
        return round(pct(a0, a1) + 0.0, 2)
    if k == "gross_margin":
        c0, c1 = r["cost_m"]
        return round((c0 / a0 - c1 / a1) * 10000 + 0.0, 1)
    if k == "op_margin":
        o0, o1 = r["op_income_m"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1) = r["rd_m"], r["sga_m"]
        return round(pct(d0 + s0, d1 + s1) - pct(a0, a1) + 0.0, 2)
    return round(pct(*r["inventory_m"]) - pct(a0, a1) + 0.0, 2)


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
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    ox, ox0 = r["rd_m"] + r["sga_m"], r["rd_prior_m"] + r["sga_prior_m"]
    g, inv = pct(r["sales_prior_m"], r["sales_m"]), pct(r["inventory_prior_m"], r["inventory_m"])
    want = dict(sales_pct=r1(g), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100),
                op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - g),
                inventory_pct=r1(inv), inventory_gap_pp=r1(inv - g))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and a["fy"] == p["fy"] and (a["eps_normalized"] is None) == ("excluded_note" in a), (p["quarter"], "fy_actual")
        assert a["eps_normalized"] is None or a["eps_normalized"] > 0, (p["quarter"], "a loss or a distorted year is excluded, with its reason")


def check_guide(g):
    """A next-quarter or full-year revenue guide as a dollar range, read against the year-ago quarter or year (the NVDA level rule)."""
    assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
    assert g.get("level_stated") and g["level_m"][0] <= g["level_m"][1], (g["doc"], "a numeric guide must be a stated dollar range")
    assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]] == g["yoy_pct"], (g["doc"], "yoy")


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
    assert not {d for d in booked if "2006-01-01" <= d <= as_of}, (as_of, "a split inside the P/E window needs its encoding first")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}      # as traded: the vendor's series times the splits after AS_OF
    for k in ("events", "company_names"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (as_of, k, "needs its encoding first")
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    guides = [g for g in facts["guides"] if g["published"] <= as_of]
    for g in guides:
        check_guide(g)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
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
            if a["eps_normalized"] is None:           # a loss or distorted year: reported, but out of the EPS history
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

    # ── current-FY EPS: no filing guides a full year's reported EPS, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no guide of reported EPS, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if cur_fy > last_fy + 1:
        eps_label += " (" + ", ".join(f"FY{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + " excluded, distorted by one-off items)"
    # ── forward revenue growth: the latest filed dollar range for the quarter after the latest print, as growth on the year-ago quarter (the NVDA
    # level rule); with none in scope, the latest quarter's revenue growth (the UNP rule), less the currency effect its 10-Q states ──
    assert all(set(x) <= FX_KEYS for x in facts["fx_effects"] if x["published"] <= as_of), (as_of, "a currency effect with no encoding yet")
    # with no next-quarter guide, a full-year one (the frozen table's fallback, 2018)
    qg = [g for g in guides if g["quarter"] == next_q]
    yg = [] if qg else [g for g in guides if g["quarter"] == fy_now]
    prior_ = lambda g: f"{g['prior_label']}'s {g['basis'] + ' of ' if g.get('basis') else ''}${g['prior_sales_m'] / 1000:,.3f}B"
    if yg:
        g = yg[-1]
        fwd, fx_ = list(g["yoy_pct"]), []
        lvl = "-".join(f"${x / 1000:,.2f}B" for x in dict.fromkeys(g["level_m"]))
        fwd_label, fwd_short, fwd_period = f"{fy_now} {g.get('basis', 'revenue')} guide ({g['doc']})", f"{fy_now} sales guide YoY", fy_now
        was_ = [x for x in yg if x["level_m"] != g["level_m"]]
        first = f" (the {was_[-1]['doc']} had '{was_[-1]['quote']}')" if was_ else ""
        guide_text = (f"{fy_now} outlook ({g['doc']}): '{g['quote']}'{first} against {prior_(g)}: {_range(fwd)} YoY; display only: {g['display']}; no {next_q} guide of the company's sales")
        cat3 = f"(3) The {fy_now} sales guide — {lvl} ({_range(fwd)} YoY)"
        guide_ids = [x["source"] for x in (was_[-1:] + [g])] + [g["prior_source"]]
    elif qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        lvl = "-".join(f"${x / 1000:,.2f}B" for x in dict.fromkeys(g["level_m"]))      # one figure when a filing gives the quarter's revenue before its release (2018-07-18)
        fwd_label, fwd_short, fwd_period = f"{next_q} {g.get('basis', 'revenue')} guide ({g['doc']})", f"{next_q} guide YoY", next_q
        first = f" (the {qg[0]['doc']} had '{qg[0]['quote']}')" if len(qg) > 1 else ""
        guide_text = (f"{next_q} outlook ({g['doc']}): '{g['quote']}'{first} against {prior_(g)}: "
                      f"{_range(fwd)} YoY; display only: {g['display']}; no fiscal-year guide of reported figures")
        cat3 = f"(3) The {next_q} guide — {g.get('basis', 'revenue')} {lvl} ({_range(fwd)} YoY), one quarter only"
        guide_ids = [x["source"] for x in ([qg[0], g] if len(qg) > 1 else [g])] + [g["prior_source"]]
    else:
        fx_ = [x for x in facts["fx_effects"] if x["quarter"] == latest["quarter"] and x["published"] <= as_of]      # what the quarter's 10-Q states of currency
        fwd = [fx_[-1]["sales_pct_ex_fx"] if fx_ else latest["sales_pct"]] * 2
        less = " less currency" if fx_ else ""
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} revenue growth{less} (no {next_q} revenue guide)", f"{latest['quarter'].split()[0]} revenue YoY{less}", latest["quarter"]
        guide_text = (f"{next_q}: no revenue guide in numbers in the filings; the latest quarter's revenue growth stands in (the UNP rule)"
                      + (f", {latest['sales_pct']:+.1f}% as reported and {fwd[0]:+.1f}% less the currency effect the {fx_[-1].get('stated_in', '10-Q')} states: '{fx_[-1]['quote']}' ({fx_[-1]['doc']})" if fx_ else "") + "; no fiscal-year guide of reported figures")
        cat3 = f"(3) A {next_q} revenue guide — none in numbers so far"
        guide_ids = [x["source"] for x in fx_[-1:]]

    # the dividend: the latest rate a filing states, the 10-K's or a later 8-K's
    since = h.get("notes_since", h["published"])       # a recast 10-K says nothing of what came after the 10-K it recasts: later notes and rates stand
    divs = [d for d in facts["dividends"] if since < d["published"] <= as_of]
    dividend, dividend_note, cash_text = h["dividend_annual"], h["dividend_note"], h["cash_return_text"]
    if divs:
        d = divs[-1]
        dividend, dividend_note = round(d["quarterly"] * 4, 4), f"{d['note']} ({d['source']})"
        cash_text = f"a dividend of {d['note']}; on share repurchases: " + cash_text.split("; on share repurchases: ", 1)[1]
    notes = [n for n in facts["notes"] if (since < n["published"] or since == n["published"] and n.get("later_that_day")) and n["published"] <= as_of
             and not (n["topic"] == "dividend" and any(n["published"] < d["published"] <= as_of for d in facts["dividends"]))]      # a note stands until the next 10-K, a planned dividend until a filing states a rate
    assert all(set(n) <= NOTE_KEYS and n["topic"] in ("history", "buyback", "dividend", "action", "outlook") for n in notes), (as_of, "a note with no encoding yet")
    history_note = "; ".join(n["text"] for n in notes if n["topic"] == "history")
    history_note = f"On the history: {history_note}" if history_note else ""
    cash_return = (latest["cash_return_text"] or cash_text) + "".join(f"; {n['text']}" for n in notes if n["topic"] in ("buyback", "dividend"))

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
    # the window: up to ten years, from the day after the last excluded year that took the years before it (FY2005)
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

    # ── era-dependent text: no disruption theme in scope for a maker of display glass, optical fiber and ceramics ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Corning's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers a maker of LCD glass, optical fiber and ceramic substrates on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    key_tail = ("A downturn shows up in glass\n"
                "  volume first, then in revenue; the bear needs it in gross margin as well, as tanks run below capacity.")
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['inventory_gap_pp']:+.1f}pp): tanks are idled if glass demand slows")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    moved = [x for x in facts.get("exchanges", []) if h["published"] < x["published"] <= as_of and x["effective"] <= as_of][-1:]      # a move of the listing since the vintage
    company, exchange, symbol = h["company"], moved[0]["exchange"] if moved else h["exchange"], h["symbol"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p["extra_sources"]] + [public[i - 1]["source"]] + guide_ids
           + [n["source"] for n in notes] + [d["source"] for d in divs[-1:]] + [x["source"] for x in moved])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {symbol} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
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
                         + [f"outlook update: {n['text']}" for n in notes if n["topic"] == "outlook" and n["published"] > latest["published"]]      # words of the quarter under way, until its release
                         + [latest[k] if k == "note" else f"the release: '{latest[k]}'" for k in ("note", "outlook") if latest[k]])
    R = repr
    head = f'''#!/usr/bin/env python3
"""
GLW Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_glw.py from retro/facts/GLW.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); technology-hardware signals with "
               "Corning's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average diluted shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # margin of pre-tax income with equity earnings, for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {f"the full-year sales guide as growth on {yg[-1]['prior_label']}, both at the company's constant exchange rates (no next-quarter guide)" if yg else "the next-quarter revenue guide as growth on the year-ago quarter (the NVDA level rule)" if qg else "no revenue guide in numbers for the next quarter: the latest quarter's revenue growth (the UNP rule), less currency once its 10-Q states the effect" if not fx_ or 'stated_in' not in fx_[-1] else "no revenue guide in numbers for the next quarter: the latest quarter's revenue growth (the UNP rule), less the currency effect its release states"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
HISTORY_NOTE    = {R(history_note)}   # what a later filing says of the figures above, until the next 10-K
MARGIN_GUIDED   = False   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to {h['fy_label']}'s net sales" if yg else f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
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
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/GLW)")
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
