#!/usr/bin/env python3
"""
Build NFLX retrospective models from the dated fact sheet (retro/facts/NFLX.json).

Netflix, Inc., NASDAQ: NFLX (CIK 1065280), the first online subscription rental service in the retrospectives. The CRM sibling
(build_crm.py) with a calendar fiscal year and Netflix's own fields: the same frozen rules (retro method r2), the same weekly dates and
the same market statistics, with Netflix's key business metrics as signals (subscribers, churn, subscriber acquisition cost, the
gross margin, as each 10-K names them, and the operating margin) and its own rule-T thresholds (retro/templates/nflx_engine.py.tmpl),
CRM's fiscal-year GAAP EPS guide midpoint and its dollar-level next-quarter revenue guide. For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis (Yahoo's split-adjusted series
     times the splits after AS_OF: x7 for 2015-07-15 and x10 for 2025-11-17, so every 2008-2009 price is the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Netflix listed on 2002-05-23 (Nasdaq: NFLX), inside the ten-year window of every 2008-2009 date (method r2, "A listing inside the
window"); the window starts later still, after FY2005 (below). The method r2 inputs map as follows (retro/README.md, "NFLX"; decided
before any NFLX model was built or scored):
  - EPS: GAAP diluted EPS, each year from the latest filing that reports it: the releases' non-GAAP net income excludes stock-based
    compensation, which recurs (the NKE FY2007 and AVGO rule). 1998-2002 are losses; FY2005 is distorted by a one-off benefit (the
    mirror of the AAPL FY2002 test: its $34,905K of realized deferred tax assets exceed its $7,122K of net income without them) with no
    GAAP figure excluding only it, and it is not the latest year of any vintage, so it takes the years before it (the ACN FY02, PFE 2003
    and CRM FY2004 rule): the history starts with FY2006 and the P/E window on 2006-01-01. FY2003-FY2004 leave with it;
  - current-FY EPS: the midpoint of the fiscal-year GAAP diluted EPS range from the latest guide public on AS_OF that states one (the
    UNH and CRM rule); with no range yet, the last full year's EPS stands (the rollover rule); a guided loss has no P/E;
  - forward revenue growth: the next quarter's revenue guide, a dollar range, read against the year-ago quarter's revenues from that
    quarter's own release (the AAPL, AVGO, NVDA and CRM level rule); with none in scope, the latest quarter's revenue growth;
  - guided margin step: none (no filing guides a margin); the margin signal uses the latest quarter's operating margin change;
  - the fiscal-year revenue guide sets the segment bridge's total only (display);
  - dividend: none ('We have not declared or paid any cash dividends'); the 8-Ks of 2009 that change the debt are balance text only.
The kind is DURABLE: no 10-K of the range calls the business cyclical. No disruption theme in taxonomy_eras.json is live for an online
movie rental service in 2008-2009 (OFFSHORE is scoped to IT services), so the 10-Ks' words on VOD and Internet delivery stay in the
"why" (the PEP obesity rule) and the builder refuses events, a dividend, a change of company name and a distribution until an encoding
is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Netflix released after the close, so a print is dated the next trading day (on a Friday, the
week's last trading day, the print meets its close: public before the open; the AVGO and CRM rule); the Q2 2008 release came before
the open on Friday 2008-07-25 and meets that day's close (release_time 'before the open').

(NFLX 2022-2026) The ten-for-one split effective 2025-11-17 is the third `splits` record (on_basis divides every per-share figure
published before it by 10 from that day); the letters stop reporting paid memberships from Q1 2025, so such a print takes nflx5 (the
subscriber signal n/r at BASE); GENAI and GLP1 are read on each 10-K's own words (text only), as the earlier live themes are.

Output goes to staging/retrospective/NFLX until the series is added to the archive (--out archive/retrospective/NFLX).

Usage
  python3 retro/build_nflx.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/NFLX/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "NFLX.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "nflx_engine.py.tmpl")
# (NFLX 2010-2013) the None-tolerant copy: a print with no published subscriber count, churn or subscriber acquisition cost scores that
# signal at BASE and prints n/r (the BKR, SPGI and SCHW encoding); the original engine for every print that has them all
ENGINE2 = os.path.join(HERE, "templates", "nflx2_engine.py.tmpl")
NR_KEYS = ("subs_pct", "churn_bp", "sac_pct")
# (NFLX 2014-2017) the nflx2 copy whose catalyst text names the global streaming members a print reports (from the Q1 2014 letter)
# while churn and subscriber acquisition cost stay n/r; scoring identical to nflx2
ENGINE3 = os.path.join(HERE, "templates", "nflx3_engine.py.tmpl")
# (NFLX 2018-2021) the nflx3 copy whose catalyst text names the global streaming paid memberships (from the Q4 2018 letter, whose
# summary table states paid memberships only); scoring identical to nflx2
ENGINE4 = os.path.join(HERE, "templates", "nflx4_engine.py.tmpl")
# (NFLX 2022-2026) the nflx4 copy for a print with no membership count (the letters stop reporting paid memberships from Q1 2025):
# the subscriber signal scores BASE and prints n/r (nflx2's scoring); only the second catalyst's words change
ENGINE5 = os.path.join(HERE, "templates", "nflx5_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "NFLX")
SYMBOL = "NFLX"
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "prior_label", "prior_sales_m", "prior_source",
              "prior_row", "yoy_pct", "quote", "rev_guide_usd_b", "rev_quote", "eps_guide", "eps_quote", "eps_guide_note", "note",
              "display",
              # (NFLX 2010-2013) the FY2010 operating margin target (management's commentary, a filed exhibit): method r2's guided step;
              # the letters' next-quarter guides by segment only (no total is stated and none is derived: the MSFT segment rule); a
              # segment's margin target is a component, quoted only
              "op_margin_guide", "op_margin_quote", "segments_only", "segment_lines", "segment_margin_words",
              # (NFLX 2018-2021) a full-year operating margin target stated as a range: the guided step at its midpoint
              "op_margin_range"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"subs": (29, 51, 74, 173), "churn": (20, -10, -40, -150), "gross_margin": (-860, -210, 440, 2030),
                     "sac": (26, 13, 0, -55), "op_margin": (-3310, -340, 2630, 43910)}
RULE_T_KEYS = {"subs": (1, False), "churn": (10, True), "gross_margin": (10, False), "sac": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """Netflix's fiscal year is the calendar year (each 10-K: 'Year ended December 31')."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "subs":
        return round(pct(*r["subs_k"]) + 0.0, 2)
    if k == "sac":
        return round(pct(*r["sac_usd"]) + 0.0, 2)
    if k == "churn":
        c0, c1 = r["churn_q4_pct"]
        return round((c1 - c0) * 100 + 0.0, 1)
    num = r["gross_profit_k"] if k == "gross_margin" else r["op_income_k"]
    (x0, x1), (a0, a1) = num, r["revenue_k"]
    return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)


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
    """Re-derive a print's growth rates, margins and changes from its raw published figures ($ thousands; they must match)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100 if a is not None and b is not None else None
    r1 = lambda x: round(x + 0.0, 1) if x is not None else None
    if "cost_of_revenues_k" in r:          # (Q4 2012 on) no gross profit row: revenues less cost of revenues
        assert (r["gross_profit_k"], r["gross_profit_prior_k"]) == (r["sales_k"] - r["cost_of_revenues_k"],
                                                                    r["sales_prior_k"] - r["cost_of_revenues_prior_k"]), p["quarter"]
    gm, gm0 = r["gross_profit_k"] / r["sales_k"] * 100, r["gross_profit_prior_k"] / r["sales_prior_k"] * 100
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    want = dict(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])),
                subs_m=round(r["subs_k"] / 1000, 3) if r["subs_k"] is not None else None,
                subs_pct=r1(pct(r["subs_prior_k"], r["subs_k"])), churn_pct=r["churn_pct"],
                churn_bp=r1((r["churn_pct"] - r["churn_prior_pct"]) * 100) if r["churn_pct"] is not None else None, sac_usd=r["sac_usd"],
                sac_pct=r1(pct(r["sac_prior_usd"], r["sac_usd"])), gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100),
                op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100),
                cash_b=round((r["cash_k"] + r["sti_k"]) / 1e6, 4))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def as_restated(p, as_of):
    """(NFLX 2010-2013) a print its own later filing restates takes the restated figures from that filing's date (the JPM and SCHW
    'restated' encoding): Q4 2011, the FY2011 10-K's legal settlement."""
    r = p.get("restated")
    if not r or r["published"] > as_of:
        return p
    q = {**p, "raw": {**p["raw"], **r["raw"]}, "op_margin": r["op_margin"], "op_margin_bp": r["op_margin_bp"], "eps_q": r["eps_q"],
         "restated_note": r["note"], "restated_sources": r["sources"]}
    om, om0 = q["raw"]["op_income_k"] / q["raw"]["sales_k"] * 100, q["raw"]["op_income_prior_k"] / q["raw"]["sales_prior_k"] * 100
    assert (round(om + 0.0, 2), round((om - om0) * 100 + 0.0, 1)) == (r["op_margin"], r["op_margin_bp"]), p["quarter"]
    return q


def check_guide(g):
    if g.get("level_stated"):     # a dollar range for the next quarter, read against the year-ago quarter
        lv = g["level_m"]
        assert lv[0] <= lv[1], (g["doc"], lv)
        assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")
    if g.get("eps_guide") is not None:
        assert g["eps_guide"][0] <= g["eps_guide"][1], g["doc"]


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose share basis predates it and multiplies share counts by it (the NVDA, GOOG and V helper). A figure's basis is its filing's date
    (a history year's, the filing it comes from: 'eps_sources', 'shares_sources'). The 2004 split precedes every filing a model reads, so
    it changes nothing (asserted); (NFLX 2014-2017) the seven-for-one split effective 2015-07-15 divides every per-share figure published
    before it by 7 from that day. A figure whose factor is 1 is left untouched (no float conversion), so earlier models are unchanged."""
    f = copy.deepcopy(facts)
    splits = [s for s in f.get("splits", []) if s["effective"] <= as_of]
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    early = [s for s in splits if s["effective"] <= f["history_vintages"][0]["pe_window_start"]]
    for x in f["history_vintages"] + f["prints"] + f["guides"]:      # the 2004 split: no fact predates it
        assert math.prod(s["ratio"] for s in early if x["published"] < s["effective"]) == 1, (x["published"], "predates the 2004 split")
    pub = lambda v, kind, y: (f["sources"][v[kind][y]]["published"] if y in v.get(kind, {}) else v["published"])
    for v in f["history_vintages"]:
        notes = []
        for kind, op in (("eps_normalized", lambda x, r: x / r), ("diluted_shares_m", lambda x, r: x * r)):
            src = "eps_sources" if kind == "eps_normalized" else "shares_sources"
            for y in list(v[kind]):
                r = k(pub(v, src, y))
                if r != 1:
                    v[kind][y] = op(v[kind][y], r)
        for s in splits:
            ys = [y for y in sorted(v["eps_normalized"]) if pub(v, "eps_sources", y) < s["effective"]]
            if ys and s not in early:
                notes.append(f"per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']} ({s['source']}) on "
                             f"FY{ys[0][2:]}-FY{ys[-1][2:]}, as first published")
        if notes:
            v["normalization"] = v["normalization"] + "; " + "; ".join(notes)
    for p in f["prints"]:
        r = k(p["published"])
        if r == 1:
            continue
        p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r, p["eps_q_prior"] / r, p["diluted_shares_m"] * r
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"], a["diluted_shares_m"] = a["eps_normalized"] / r, a["diluted_shares_m"] * r
            a["normalization_note"] += f" (÷{r:g} for the split)"
    for g in f["guides"]:
        r = k(g["published"])
        if r != 1 and g.get("eps_guide") is not None:
            g["eps_guide"] = [x / r for x in g["eps_guide"]]
    return f, [s["source"] for s in splits if s["effective"] > f["history_vintages"][0]["pe_window_start"]]


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _eps_rng(v):
    m = lambda x: f"({money(-x)})" if x < 0 else money(x)
    return m(v[0]) if v[0] == v[1] else f"{m(v[0])}-{m(v[1])}"


def _usd_rng(v):
    b = lambda x: f"{x:.3f}".rstrip("0").rstrip(".") if x < 10 else f"{x:.2f}"
    return f"${b(v[0])}B" if v[0] == v[1] else f"${b(v[0])}-{b(v[1])}B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    listing = facts["listing"]["first_trading_day"]
    assert min(raw) == listing, ("the price data must start on the listing day", min(raw), listing)
    # every price of the window on the AS_OF share basis: Yahoo's split-adjusted series times the splits after AS_OF
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    # a split in the price data on or before AS_OF that the fact sheet does not encode: refuse (the SHW and HON rule)
    encoded = {s["effective"] for s in facts.get("splits", [])}
    if any(d <= as_of and d not in encoded for d in yahoo_splits):
        sys.exit(f"{as_of}: the price data has a split on or before AS_OF that the fact sheet does not encode; encode it first")
    for kind in ("events", "company_names", "distributions", "dividends"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the NFLX builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends December 31"
    facts, split_ids = on_basis(facts, as_of)
    facts["prints"] = [as_restated(p, as_of) for p in facts["prints"]]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"], prev_fy_sub_growth=a["sub_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            if a.get("sub_growth_nr"):      # (NFLX 2022-2026) a Q4 print with no membership count
                h["sub_growth_nr"] = a["sub_growth_nr"]
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    fy_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and not g.get("quarter")]
    stated = lambda k: next((g for g in reversed(fy_guides) if g.get(k) is not None), None)
    ge = stated("eps_guide")
    gr = stated("rev_guide_usd_b")
    gm = stated("op_margin_guide")
    loss_guide = bool(ge) and sum(ge["eps_guide"]) / 2 <= 0
    if ge and not loss_guide:
        eps_now = round(sum(ge["eps_guide"]) / 2, 6)
        eps_label = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
    else:      # no numeric EPS guide yet, or a guided loss (no P/E): the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        why = (f"the EPS guide (${_eps_rng(ge['eps_guide'])}, {ge['doc']}) is not positive, which has no P/E" if loss_guide
               else "no numeric EPS guide yet")
        eps_label = f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    eps_label_short = (f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']})" if ge and not loss_guide
                       else eps_label)
    # ── forward revenue growth: the latest numeric guide for the quarter after the latest print, as growth on the year-ago quarter;
    # with none in scope, the latest quarter's revenue growth (the UNP rule) ──
    qg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("level_stated")]
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        lvl = f"${g['level_m'][0]:,.0f}M" if g["level_m"][0] == g["level_m"][1] else f"${g['level_m'][0]:,.0f}-{g['level_m'][1]:,.0f}M"
        fwd_label = f"{next_q} revenue guide ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} guide YoY", next_q
        q_text = (f"{next_q} revenue {lvl} ('{g['quote']}') against {g['prior_label']}'s ${g['prior_sales_m']:,.1f}M: "
                  f"{_range(fwd)} YoY; display only: {g['display']}" + (f"; {g['note']}" if g.get("note") else ""))
        # (NFLX 2022-2026) the forecast column's per-share figure of a letter published before a split now effective
        q_text += "".join(f"; its EPS as published, before the {s['label']} split effective {s['effective']}"
                          for s in facts.get("splits", []) if g["published"] < s["effective"] <= as_of)
        guide_ids = [g["source"], g["prior_source"]]
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide in numbers)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        q_text = f"{next_q}: no revenue guide in numbers; the latest quarter's revenue growth stands in (the UNP rule)"
        guide_ids = []
        sg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("segments_only")]
        if sg:     # (NFLX 2010-2013) the letters guide the next quarter by segment only: no total is stated and none is derived
            fwd_label = f"{latest['quarter']} revenue growth (the {next_q} guide is by segment only)"
            q_text = (f"{next_q}: " + "; ".join(f"{g['doc']}: {g['quote']}" for g in sg)
                      + f"; display only: {sg[-1]['display']}; {sg[-1]['note']}"
                      + "".join(f"; a segment's margin target, a component (no guided step): '{g['segment_margin_words']}' ({g['doc']})"
                                for g in sg if g.get("segment_margin_words")))
            guide_ids = [g["source"] for g in sg]
    # a later guide for a quarter after next_q (the Q2 releases guide two quarters; the 8-K of 2008-10-06) is display only until
    # that quarter is next
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    if gr:      # the fiscal-year revenue guide sets the segment bridge's total only (display)
        fy_rev_b = sum(gr["rev_guide_usd_b"]) / 2
        fy_rev_label = f"{fy_now} revenue guide midpoint ({_usd_rng(gr['rev_guide_usd_b'])}, {gr['doc']})"
    else:
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)"
    bits = ([f"EPS ${_eps_rng(ge['eps_guide'])} ({ge['doc']}: {ge['eps_guide_note']})"
             + (" (not positive: no P/E, so not used)" if loss_guide else "")] if ge else [f"no {fy_now} EPS range in numbers yet"])
    bits += ([f"revenue {_usd_rng(gr['rev_guide_usd_b'])} ({gr['doc']}; the segment bridge only)"] if gr else
             [f"no {fy_now} revenue range in numbers"])
    bits += [g["display"] for g in fy_guides[-1:] if g.get("display")]
    bits += [g["note"] for g in fy_guides[-1:] if g.get("note")]
    if gm and gm.get("op_margin_range"):      # (NFLX 2018-2021) a target range: the guided step at its midpoint
        lo, hi = gm["op_margin_range"]
        bits += [f"operating margin {lo:g}-{hi:g}%, midpoint {gm['op_margin_guide']:g}% ('{gm['op_margin_quote']}'): a guided step from "
                 f"{h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%"]
    elif gm:
        bits += [f"operating margin approximately {gm['op_margin_guide']:g}% ('{gm['op_margin_quote']}'): a guided step from "
                 f"{h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%"]
    pol = [x for x in facts.get("guidance_policy", []) if x["published"] <= as_of]
    if pol and not fy_guides:
        bits += [f"the letters guide the next quarter only: '{pol[-1]['quote']}' ({pol[-1]['doc']})"]
    guide_text = (f"{next_q} outlook: {q_text}; {fy_now} guide" + (f" ({', '.join(dict.fromkeys(g['doc'] for g in fy_guides))})" if fy_guides else "")
                  + ": " + "; ".join(bits) + ("" if gm else "; no margin guide"))
    cat3 = (f"(3) The {fy_now} EPS guide — ${_eps_rng(ge['eps_guide'])} GAAP ({ge['doc']})" if ge else
            f"(3) A numeric {fy_now} EPS guide — none yet")
    margin_guided = bool(gm)                       # (FY2010) the operating margin target is a guided step; else the latest quarter
    fy_margin_base = gm["op_margin_guide"] if gm else h["prev_fy_op_margin"]
    guide_src = [g["source"] for g in fy_guides] + [x["source"] for x in pol[-1:] if not fy_guides]

    # ── dividend: none ('We have not declared or paid any cash dividends'); the balance text's debt from the latest 8-K that changes it ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    bb = [x for x in facts.get("buyback_programs", []) if x["published"] <= as_of]
    debt = [d for d in facts.get("debt", []) if d["published"] <= as_of]
    debt_text = debt[-1]["note"] if debt else "no notes or bank borrowings"
    debt_ids = (debt[-1].get("sources") or [debt[-1]["source"]]) if debt else []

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
    # the listing rule: the window runs from the first trading day, up to ten years, and not before the day after the excluded first
    # year (FY2005: 2006-01-01, after the listing)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    assert window[0] >= listing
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

    # ── era-dependent text, from facts only: no disruption theme is live for an online movie rental service on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A subscription slowdown shows up in churn and subscriber acquisition cost\n"
                "  first, then in subscriber growth and revenue a quarter or two later.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of))
    if [k for _, k, _ in live] == ["OFFSHORE"]:
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for an online movie rental subscription service on this date "
               "(OFFSHORE, the one theme live, is scoped to IT services), so the watch list is empty and the 10-K's words on new delivery "
               "technologies stay here (the PEP obesity rule)")
    else:      # (NFLX 2010-2013) from CLOUD's live date: every live theme with its registered scope (the CB, UNH and CRM wording)
        keys = [k for _, k, _ in live]
        assert keys[:2] == ["OFFSHORE", "CLOUD"] and set(keys) <= {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",
                                                                   "EV", "CRYPTO", "GENAI", "GLP1"}, \
            (as_of, live, "a theme with no encoding is live: decide its encoding first")
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        reads = [f"{h['cloud_quote']} names cloud computing only as the third-party computing service Netflix runs on, the side that "
                 "displaces on-premise hardware, not a substitute for its own service"]
        # (NFLX 2014-2017) the themes live from 2015, each read on Netflix's own 10-K
        if "ECOMMERCE" in keys and h.get("ecommerce_competitor_quote"):     # (NFLX 2018-2021) the 10-Ks' competitor sentence too
            reads.append(f"{h['ecommerce_quote']} names e-commerce only as a consumer custom abroad, and "
                         f"{h['ecommerce_competitor_quote']} names internet based e-commerce providers only as competitors adding video "
                         "offerings: Netflix sells no physical retail, mall, grocery or distribution business that e-commerce displaces")
        elif "ECOMMERCE" in keys:
            reads.append(f"{h['ecommerce_quote']} names e-commerce only as a consumer custom abroad: Netflix sells no physical retail, "
                         "mall, grocery or distribution business that e-commerce displaces")
        if "STREAMING" in keys and h.get("streaming_reading"):     # (NFLX 2022-2026) the vintage's own competitor sentence
            reads.append(h["streaming_reading"])
        elif "STREAMING" in keys:
            reads.append(f"{h['streaming_quote']} places Netflix's own internet television service beside the MVPDs it competes with: the "
                         "theme's displacing side is Netflix's own market, not a linear TV network or pay-TV bundle it owns (the LLY GLP1 "
                         "reading: the company's own market)")
        if "ENERGY_TRANSITION" in keys:
            reads.append("no 10-K names oil, gas or coal reserves, refining or climate change: Netflix holds none")
        # (NFLX 2018-2021) the themes live from 2020, each read on Netflix's own 10-K (text only)
        if "EV" in keys:
            reads.append("no 10-K names electric vehicles: Netflix makes no ICE powertrain or auto part and sells no fuel")
        if "CRYPTO" in keys:
            reads.append("no 10-K names crypto, bitcoin or blockchain: Netflix is no payments network, bank, exchange or remittance business")
        # (NFLX 2022-2026) the themes live from 2022-2023, each read on Netflix's own 10-K (text only)
        if "GENAI" in keys:
            reads.append(h["ai_reading"])
        if "GLP1" in keys:
            reads.append(h["glp1_reading"])
        why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for an Internet subscription video service on this date (of "
               f"the live themes, {scopes}: " + "; ".join(reads) + "), so the watch list is empty "
               "and the 10-K's words on new delivery technologies stay here (the PEP obesity rule)")
    if latest["sac_usd"] is not None:
        cat4 = (f"(4) Subscriber acquisition cost — ${latest['sac_usd']:.2f} per gross addition in {latest['quarter']} "
                f"({latest['sac_pct']:+.1f}% YoY): what each new subscriber costs in marketing")
    else:      # (2012 on) not reported
        cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.0f}bp YoY): "
                "subscriber acquisition cost and churn are no longer reported, so the margin carries the cost of growth")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: Netflix released after the previous day's close (the Q2 2008
    # release before the open), so a print dated AS_OF occurs only in a week with no trading day after it
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = (list(h["sources"]) + [facts["listing"]["source"]] + [p["source"] for p in prints]
           + [public[i - 1]["source"]] + guide_ids + guide_src + split_ids + debt_ids
           + (latest.get("restated_sources") or []) + [x["source"] for x in bb])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, NFLX and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/NFLX/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's split-adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "subs_m", "subs_pct", "churn_pct", "churn_bp", "sac_usd",
                   "sac_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['subs_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + (f"; {latest['gross_margin_note']}" if latest.get("gross_margin_note") else "")
                + (f"; {latest['restated_note']}" if latest.get("restated_note") else ""))
    fy_sub = (f"{h['prev_fy_sub_growth']:+.1f}%" if h["prev_fy_sub_growth"] is not None else
              h.get("sub_growth_nr") or "n/r (the Q4 release gives no consolidated count)")
    share_gain = (f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%, subscribers {fy_sub}, "
                  f"gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} ")
    share_gain += (f"subscribers {latest['subs_m']:.2f}M {latest['subs_pct']:+.1f}% YoY" if latest["subs_m"] is not None else
                   "paid memberships n/r (not reported from Q1 2025)" if latest.get("subs_nr") else
                   "subscribers n/r (no consolidated count)")
    share_gain += (f", churn {latest['churn_pct']:.1f}%" if latest["churn_pct"] is not None else ", churn n/r")
    cash_return = h["cash_return_text"]
    if bb:      # (NFLX 2018-2021) the 2021 repurchase authorization and the letters' repurchase sentences (display only)
        cash_return = (f"{bb[-1]['note']} ('{bb[-1]['quote']}', {bb[-1]['published']}; the program first stated {bb[0]['published']}); "
                       f"no dividend; before it, {cash_return}")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
NFLX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: NFLX)  ·  {h["business_line"]}
Generated by retro/build_nflx.py from retro/facts/NFLX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "NFLX"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); subscription rental signals with "
               "Netflix's rule-T thresholds; the listing rule (NFLX listed 2002-05-23), the window after FY2005")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the AS_OF share basis) ───────
LISTING_DATE    = "{listing}"   # first trading day ({facts["listing"]["exchange"]}): the P/E window starts no earlier
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's split-adjusted close x{fx:g})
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} outlook and the {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # the next-quarter revenue guide as growth on the year-ago quarter (else the latest quarter's growth)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(share_gain)}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and short-term investments ${latest['cash_b']:.3f}B ({latest['quarter']}), {debt_text}, {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), no dividend")}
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
    if any(latest[k] is None for k in NR_KEYS):
        with open(ENGINE5 if latest.get("subs_nr") else ENGINE4 if latest.get("subs_paid") else
                  ENGINE3 if latest["subs_note"].startswith("global streaming members") else ENGINE2, encoding="utf-8") as fh2:
            engine = fh2.read()
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/NFLX)")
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
