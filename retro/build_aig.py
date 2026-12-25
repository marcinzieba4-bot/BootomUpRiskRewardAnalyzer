#!/usr/bin/env python3
"""
Build AIG retrospective models from the dated fact sheet (retro/facts/AIG.json).

American International Group, Inc., NYSE: AIG (CIK 5272), insurance and financial services. The CB and AIG sibling for an insurer
(retro/README.md, "AIG"): the same frozen rules (retro method r2), the same weekly dates and the same market statistics, CB's insurer
signal set with AIG's own rule-T thresholds (retro/templates/aig_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, dividends and capital notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's AIG series), the split-adjusted series multiplied
     by the splits after AS_OF, so every close is the price as traded; per-share facts published before a split effective on or before
     AS_OF are restated for it by the shared on_basis helper of build_unp.py (C's encoding); a split in Yahoo's series on or before
     AS_OF that this builder does not know is refused,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

AIG's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "AIG"; decided before any AIG model was
built or scored):
  - a print is the earnings release with the 10-Q or 10-K accepted the same evening or morning: the release gives the General
    Insurance figures, EPS, shares and book value per share, the 10-Q or 10-K the consolidated statement of income;
  - revenue: total revenues as the statement adds them, realized capital gains and losses and the valuation losses on the credit
    default swap portfolio in, as reported;
  - EPS: diluted EPS before the cumulative effect of accounting changes, GAAP, each year from the latest filing that reports it; the
    company's 'adjusted net income' also removes realized gains and losses and the FAS 133 effect, which recur: display only;
  - a loss year (FY2008) is excluded as the latest year, its days out of the P/E window;
  - no filing guides revenue, EPS or a margin in numbers: the last full year's EPS stands (the rollover rule) and the latest quarter's
    total revenue growth stands in for the forward rate (the UNP rule); no guided margin step;
  - a ratio needs a positive base (the RCL and MS rule): over negative revenues a margin has no value and scores BASE; where revenue
    growth itself has none, BASE takes the same report's year-to-date growth ('ytd_sales_pct');
  - dividend: the latest declared quarterly rate, each from the first filing that states it ('dividends'; 0 once suspended);
  - the government's credit facility, preferred stock and stake, and the May 2008 offerings, are text ('capital', the latest public).
From 2010 (retro/README.md, "AIG 2010-2013"): EPS is the line from continuing operations; recasts of a 10-K by 8-K are vintages of their
own; 2010 and 2011 are excluded as years distorted by one-off benefits; the insurer's property and casualty line takes the name its report
uses ('gi_name'); a growth rate without a value reads "n/r"; the warrants of January 2011 are 'capital' text; CLOUD, live from 2012-10-30,
is read on the 10-K in force ('cloud_note').
From 2014 (retro/README.md, "AIG 2014-2017"): each later theme is read the same way ('theme_notes'); a quarter whose release prints no
consolidated revenues counts from its 10-Q or 10-K; the property and casualty line is the Commercial Insurance segment's from Q4 2014.
From 2018 (retro/README.md, "AIG 2018-2021"): FY2017, FY2018 and FY2020 are excluded as years distorted by one-off charges; the property and
casualty line is General Insurance; a 10-Q or 10-K accepted during market hours is public before that day's close; a history that starts
with 2008's negative revenues has no revenue CAGR, so the segment bridge's bull is flat (display only).
From 2022 (retro/README.md, "AIG 2022-2026"): Corebridge (Life and Retirement) is in discontinued operations from the 8-K that recasts
2023, a vintage of its own; it prints no year before beside it, so that vintage's growth rates read "n/r" ('prev_fy_growth_note'); the kind
is CYCLICAL from the FY2023 10-K on (label only).

The builder refuses guides, events, listings, company names, distributions and every live theme without a reading until an encoding
is decided. The weekly date is the last trading day of the week, or in a print's week the first trading day after it; a print dated on a
Friday (filed after Thursday's close or before Friday's open) dates its own week and meets that day's close.

Usage
  python3 retro/build_aig.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_aig.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_aig.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_aig.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_aig.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_aig.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AIG/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "AIG.json")
ENGINE = os.path.join(HERE, "templates", "aig_engine.py.tmpl")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
OUT = os.path.join(ROOT, "staging", "retrospective", "AIG")
SYMBOL = "AIG"         # the series key and Yahoo's symbol
LISTED = "AIG"         # NYSE: AIG on every date
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"npe": (-1, 5, 11, 24), "cr": (1490, 760, 30, -1560), "nii": (-10, 2, 14, 24), "bvps": (3, 8, 13, 21),
                     "pretax_margin": (-1240, -590, 60, 520)}
# Yahoo's split factors known to this builder; those inside a P/E window that restate a fact are 'splits' records in the fact sheet
# (every other fact read was published after the 1998 and 1999 splits)
YAHOO_FACTORS = {"1990-07-23": 1.25, "1993-07-30": 1.5, "1995-07-31": 1.5, "1997-07-28": 1.5, "1998-08-03": 1.5, "1999-08-02": 1.25,
                 "2000-07-31": 1.5, "2009-07-01": 0.05}
RULE_T_KEYS = {"npe": (1, False), "cr": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: AIG's fiscal year is the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current); $ millions)."""
    pct = lambda a, b: (b / a - 1) * 100
    if k in ("npe", "nii"):
        return round(pct(*r[f"{k}_m"]) + 0.0, 2)
    if k == "bvps":
        return round(pct(*r["bvps"]) + 0.0, 2)
    if k == "cr":
        return round((r["cr"][1] - r["cr"][0]) * 100 + 0.0, 1)
    (p0, p1), (a0, a1) = r["pre_m"], r["rev_m"]
    return round((p1 / a1 - p0 / a0) * 10000 + 0.0, 1)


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


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions; ratios in %). A ratio needs a positive
    base: over negative revenues a margin, and against a negative figure a growth rate, has no value (None)."""
    r1 = lambda x: round(x + 0.0, 1)
    g = lambda a, b: r1((b / a - 1) * 100) if a > 0 else None
    pm = lambda i, v: i / v * 100 if v > 0 else None
    m, m0 = pm(r["pretax_m"], r["revenue_m"]), pm(r["pretax_prior_m"], r["revenue_prior_m"])
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=g(r["revenue_prior_m"], r["revenue_m"]),
                seq_pct=g(r["revenue_prev_q_m"], r["revenue_m"]), npe_pct=g(r["npe_prior_m"], r["npe_m"]), cr=r["cr"],
                cr_bp=r1((r["cr"] - r["cr_prior"]) * 100), nii_pct=g(r["nii_prior_m"], r["nii_m"]), bvps_pct=g(r["bvps_prior"], r["bvps"]),
                pretax_margin=None if m is None else round(m + 0.0, 2),
                pretax_margin_bp=None if None in (m, m0) else r1((m - m0) * 100), npw_pct=g(r["gi_npw_prior_m"], r["gi_npw_m"]),
                gi_npe_pct=g(r["gi_npe_prior_m"], r["gi_npe_m"]))


def check_print(p):
    """Re-derive a print's growth rates, ratios and margins from its raw figures; they must match the fact sheet."""
    r = p["raw"]
    for k, v in derived(r).items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    if "ytd_revenue_m" in r:               # the growth that stands in where the year-ago quarter's revenues were negative
        assert p["sales_pct"] is None and p["ytd_sales_pct"] == round((r["ytd_revenue_m"] / r["ytd_revenue_prior_m"] - 1) * 100 + 0.0, 1), p["quarter"]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    # a factor this builder does not know: refuse every date on or after it (a later range must encode it first)
    new = sorted(d for d, x in yahoo.items() if YAHOO_FACTORS.get(d) != round(x, 4))
    if new and as_of >= new[0]:
        sys.exit(f"{as_of}: Yahoo's split factor of {new[0]} is not encoded; encode it first")
    # a split record restates the facts published before it, from its effective date (never before: until then the price is on the old
    # basis and the record stays out of the model); its source must be public by then
    done = [s_ for s_ in facts["splits"] if s_["effective"] <= as_of]
    for s_ in done:
        assert round(yahoo[s_["effective"]], 4) == round(s_["ratio"], 4), (s_["effective"], "a split's ratio differs from Yahoo's")
        assert facts["sources"][s_["source"]]["published"] <= as_of, (as_of, s_["effective"], "a split without a public source")
    # every price of the window on the AS_OF share basis: Yahoo's split-adjusted series times the splits after AS_OF
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    # no filing states a guide, an event of a live theme, a change of company name or listing, or a distribution: the builder
    # refuses any such fact until its encoding is decided
    for kind in ("guides", "events", "company_names", "listings", "distributions"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the AIG builder has no encoding for {kind}; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    # the shared split helper: per-share facts published before a split effective by AS_OF are restated for it, each vintage's year by
    # its own filing's date ('eps_published', 'shares_published'), prints and dividends by theirs; an excluded year of a Q4 print has
    # no EPS, so a NaN stands in for it there; a print's book values and adjusted EPS (display, and a growth rate no split moves) here
    held = {p["quarter"] for p in facts["prints"] if "fy_actual" in p and p["fy_actual"]["eps_normalized"] is None}
    facts = {**facts, "splits": done, "prints": [{**p, "fy_actual": {**p["fy_actual"], "eps_normalized": math.nan}} if p["quarter"] in held else p
                                                 for p in facts["prints"]]}
    facts, split_ids = on_basis(facts, as_of)
    k_ = lambda pub: math.prod(s_["ratio"] for s_ in done if pub < s_["effective"])
    for p in facts["prints"]:
        if p["quarter"] in held:
            p["fy_actual"]["eps_normalized"] = None
        a = p.get("fy_actual")
        if a and "book_value_ps" in a:
            a["book_value_ps"] /= k_(p["published"])
        for key in ("bvps_now", "op_eps_q", "op_eps_q_prior"):
            if p.get(key) is not None:
                p[key] = p[key] / k_(p["published"])
        for key in ("eps_q", "eps_q_prior", "op_eps_q", "op_eps_q_prior", "bvps_now", "diluted_shares_m"):
            if p.get(key) is not None:
                p[key] = round(p[key], 4)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    for y, sid in h["eps_sources"].items():
        assert facts["sources"][sid]["published"] <= h["published"], (y, sid, "a vintage fact published after its vintage")
    h["book_value_ps"] /= k_(h["published"])
    # the split notes name the ratios as fractions; a reverse split reads as a multiplication
    x20 = [y for y, pb in h["shares_published"].items() if k_(pb) != 1]
    split_note = "; ".join(f"FY{y[2:]} as published {'x' if k_(h['shares_published'][y]) > 1 else '÷'}"
                           f"{k_(h['shares_published'][y]) if k_(h['shares_published'][y]) > 1 else 1 / k_(h['shares_published'][y]):.4g}" for y in sorted(x20))
    eps_split = "; per-share figures published before the one-for-twenty reverse split x20 (" + done[-1]["source"] + ")" if any(
        k_(pb) < 1 for y, pb in h["eps_published"].items()) else ""
    company, short, exchange, listed = h["company"], "AIG", h["exchange"], LISTED
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year older than its ten years stays out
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
                     prev_fy_combined_ratio=a["combined_ratio"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_npe_growth=a["npe_growth"], book_value_ps=a["book_value_ps"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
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
    rng = lambda lo, hi: f"{money(lo)}-{money(hi)}"
    pr = lambda lo, hi: f"{lo:+g}% to {hi:+g}%"

    # ── no guide in any filing: the last full year's EPS stands (the rollover rule), and the latest quarter's revenue growth stands in
    # for the forward rate (the UNP rule); a quarter whose growth has no value takes the same report's year to date (the RCL rule) ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in any filing; FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = f"{fy_e}: no EPS guide in any filing, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f", FY{y % 100:02d} excluded" for y in range(last_fy + 1, cur_fy))
    ytd = latest["sales_pct"] is None
    fwd = [latest["ytd_sales_pct"] if ytd else latest["sales_pct"]] * 2
    basis = "year-to-date revenue growth" if ytd else "revenue growth"
    fwd_label = f"{latest['quarter']} {basis} (no {next_q} guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    guide_text = (f"{next_q}: no revenue, EPS or margin guide in numbers in any filing for {fy_now}; the latest quarter's {basis} stands in "
                  "(the UNP rule)")
    cat3 = (f"(3) The {fy_now} outlook — none in numbers in any filing: {short} gives no company-wide revenue, EPS or margin outlook; the "
            "realized and valuation losses are in each release")
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared quarterly rate, each from the first filing that states it ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── capital: the latest public transaction in the company's capital (text only: no number of it enters a rule) ──
    caps = [c for c in facts.get("capital", []) if c["published"] <= as_of]
    cap_text = f"; {caps[-1]['text']} ({caps[-1]['source']}, {caps[-1]['published']})" if caps else ""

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
    # the window: up to ten years, from the first year in the history (none set for AIG: the ten years stand)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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

    # ── era-dependent text, from facts only: no disruption theme is live for an insurer on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Catastrophes and reserve charges show up in the combined ratio first;\n"
                "  investment marks show up in book value before they reach earnings.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Book value — ${latest['bvps_now']:.2f} a share at the end of {latest['quarter']} ({latest['bvps_pct']:+.1f}% YoY): "
            "investment marks and reserve charges reach capital here first")
    live = sorted((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of)
    cloud = [t for t in live if t[1] == "CLOUD"]
    later = [t for t in live if t[1] not in ("OFFSHORE", "CLOUD")]
    if live[0][1] != "OFFSHORE" or (cloud and not h.get("cloud_note")) or [t for t in later if t[1] not in h.get("theme_notes", {})]:
        # a later range reads each new live theme on the 10-K in force first
        sys.exit(f"{as_of}: the AIG builder has no reading of the live theme(s) {[k for _, k, _ in live if k not in h.get('theme_notes', {}) and k != 'OFFSHORE']}; decide one first")
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for an insurance and financial services group on this date "
           "(OFFSHORE is scoped to IT services" + "".join(f"; CLOUD, live from {d_}, to '{scope}', and {h['cloud_note']}" for d_, _, scope in cloud)
           + "".join(f"; {k}, live from {d_}, to '{scope}', and {h['theme_notes'][k]}" for d_, k, scope in later)
           + "), so the watch list is empty and these words stay here (the PEP obesity rule)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF occurs only in a week with no trading day after it: filed before that day's open, or after the close of the
    # day before, so it is public before AS_OF's close and dates its own week (the UNP Good Friday rule)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "after the close: the next trading day" in rt, (as_of, same_day[-1]["quarter"], rt)
        tag = (f"(day of the {same_day[-1]['quarter']} print, " + ("its 10-Q or 10-K public before the close)" if "during market hours" in rt else
                                                                         "before the open)" if "before the open" in rt else "public the evening before)"))

    ids = (list(h["sources"]) + sorted(set(h["eps_sources"].values()) | set(h["shares_sources"].values()), key=lambda x: int(x[2:]))
           + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + ([dividend_src] if dividend_src else []) + ([caps[-1]["source"]] if caps else [])
           + [s_["source"] for s_ in done if any(pb < s_["effective"] for pb in list(h["shares_published"].values()) + list(h["eps_published"].values()))])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    served = f"{listed} (served under {SYMBOL})" if listed != SYMBOL else listed
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {served} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "npe_pct", "npw_pct", "cr", "cr_bp", "nii_pct", "bvps_pct",
                   "bvps_now", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "op_eps_q", "op_eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['npe_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + ("; per-share figures and shares as published, before the one-for-twenty reverse split" if k_(latest["published"]) < 1 else ""))
    cash_return = f"dividend {dividend_note}; book value ${latest['bvps_now']:,.2f} a share at the end of {latest['quarter']}{cap_text}"
    # the property and casualty line under the name its latest report uses, and "n/r" for a revenue growth without a value: display
    # strings of the engine only (no rule, threshold or weight), replaced only where one applies
    gi, fy_gi = latest.get("gi_name", "General Insurance"), h.get("gi_name", "General Insurance")
    swap = {}
    if gi != "General Insurance":
        swap.update({'("Combined ratio, General Insurance"': f'("Combined ratio, {gi}"', "(General Insurance written ": f"({gi} written ",
                     "the bear case needs the General Insurance combined": f"the bear case needs the {gi} combined",
                     "Underwriting — the General Insurance combined": f"Underwriting — the {gi} combined"})
    if latest["sales_pct"] is None or prev[0] is None:
        swap.update({"{PREV_SALES[0]:+.1f}%": "{_now(PREV_SALES[0], '%')}", "to {L['sales_pct']:+.1f}% YoY": "to {_now(L['sales_pct'], '%')} YoY",
                     "B {L['sales_pct']:+.1f}% YoY": "B {_now(L['sales_pct'], '%')} YoY",
                     'f"revenue {L[\'sales_pct\']:+.1f}% YoY in': 'f"revenue {_now(L[\'sales_pct\'], \'%\')} YoY in'})
    # a history that starts with negative revenues (2008) has no revenue CAGR: the segment bridge's bull is flat (the short-history rule)
    if rev[min(rev)] <= 0:
        cagr = "REV_CAGR_10Y      = _cagr(REVENUE_HIST[_RY[0]], REVENUE_HIST[_RY[-1]], _RY[-1] - _RY[0]) if len(_RY) > 1 else 0.0"
        swap[cagr] = f"REV_CAGR_10Y      = 0.0   # FY{min(rev) % 100:02d}'s revenues are negative: no CAGR to measure, a flat bridge (display only)"
    for old, new_ in swap.items():
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new_)
    fy_growth = f"{h['prev_fy_sales_growth']:+.1f}%" if h["prev_fy_sales_growth"] is not None else h.get("prev_fy_growth_note", "n/r (the year before was negative)")
    npe_growth = f"{h['prev_fy_npe_growth']:+.1f}%" if h["prev_fy_npe_growth"] is not None else "n/r"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_aig.py from retro/facts/AIG.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # series key
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); premiums, combined ratio, "
               "investment income, book value and pre-tax margin signals (the CB set) with AIG's rule-T thresholds")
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
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days; from the first year in the history)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{eps_split}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions, on the AS_OF share basis{" (" + split_note + ")" if split_note else ""}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # pre-tax margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in any filing: the latest quarter's revenue growth (the UNP rule)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} total revenues {fy_growth}, premiums {npe_growth}, {fy_gi} combined ratio {h['prev_fy_combined_ratio']:.1f}%; {latest['quarter'].split()[0]} combined ratio {latest['cr']:.1f}% ({latest['cr_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Book value ${latest['bvps_now']:,.2f} a share ({latest['bvps_pct']:+.1f}% YoY) at the end of {latest['quarter']} ({h['fy_label']} ${h['book_value_ps']:,.2f}), dividend ${dividend:.2f} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/AIG)")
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
