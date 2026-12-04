#!/usr/bin/env python3
"""
Build MNST retrospective models from the dated fact sheet (retro/facts/MNST.json).

Hansen Natural Corporation, Nasdaq: HANS (CIK 865752; Monster Beverage Corporation, Nasdaq: MNST, from 2012), the first energy-drink
company in the retrospectives. MNST is the series key (TICKER, the folder, Yahoo's symbol); each model prints the name and symbol the
company's own filings give on its date (LISTED_SYMBOL = "HANS", the BKR encoding). The NFLX sibling (build_nflx.py) with Hansen's own
fields: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with Hansen's own lines as signals
(net sales growth, the promotional and other allowances' share of gross sales, the gross margin, the operating expense gap and the
operating margin) and its own rule-T thresholds (retro/templates/mnst_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage and prints whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis (Yahoo's split-adjusted series
     times the splits after AS_OF: x24 on every 2008-2009 date, so every price is the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "MNST"; decided before any MNST model was built or scored):
  - EPS: GAAP diluted EPS, each year from the latest filing that reports it (no filing publishes a year's EPS excluding one-offs; no
    year meets the one-off test); per-share facts published before the 2005 two-for-one and 2006 four-for-one splits are restated
    (`splits`, the shared on_basis helper);
  - current-FY EPS: no filing guides EPS, so the last full year's EPS stands (the rollover rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's net sales growth (the UNP rule);
  - guided margin step: none (no filing guides a margin); the margin signal uses the latest quarter's operating margin change, at the
    company's figure excluding the identified items where a release states it (the ACN rule);
  - dividend: none ('We have not paid cash dividends to our stockholders since our inception').
The kind is DURABLE: no 10-K of the range calls the business cyclical. No disruption theme in taxonomy_eras.json is live for a beverage
company in 2008-2009 (OFFSHORE is scoped to IT services), and the builder refuses guides, events, a dividend, a change of company name,
a distribution and a live theme other than OFFSHORE until an encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. From Q4 2007 Hansen released after the close (the call at 5:00 p.m. Eastern Time), so a print is
dated the next trading day (on a Friday, the week's last trading day, the print meets its close: public before the open; the AVGO,
CRM and NFLX rule); the Q2 and Q3 2007 releases were filed during the session.

2010-2013 (retro/README.md, "MNST 2010-2013"): the company's name from the 8-K of 2012-01-06 ('company_names', Monster Beverage
Corporation) and its symbol from the effective date that 8-K states ('listings', Nasdaq: MNST from 2012-01-09; the SPGI, NEE and META
encoding); the 2012-02-16 two-for-one split is the third `splits` record, which on_basis now applies to the quarterly prints too (each
print's per-share figures and share counts on the basis of its own release's date); CLOUD (live 2012-10-30) is read on the 10-Ks' own
words (none names cloud computing: out of scope, text only), every live theme's scope quoted from its live date.

2018-2021 (retro/README.md, "MNST 2018-2021"): gross sales on a print's date are the release's own (to $0.1 million, or rounded to
$0.01 billion, or none from Q4 2020: the promotional allowances' signal n/r, through retro/templates/mnst2_engine.py.tmpl, the
None-tolerant copy), replaced from the 10-Q or 10-K's own date by its exact figures (`gross_later` on the print, re-derived here);
FY2020's EPS is the company's figure excluding its listed one-offs (the fact sheet); EV and CRYPTO are read on the 10-Ks' own words
like the other live themes (each vintage's `theme_notes`).

Output goes to staging/retrospective/MNST until the series is added to the archive (--out archive/retrospective/MNST).

Usage
  python3 retro/build_mnst.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MNST/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "MNST.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "mnst_engine.py.tmpl")
ENGINE2 = os.path.join(HERE, "templates", "mnst2_engine.py.tmpl")     # (2018-2021) the None-tolerant copy
ENGINE2_TEXT = None      # read on first use; a sensitivity script may set its own variant
OUT = os.path.join(ROOT, "staging", "retrospective", "MNST")
SYMBOL = "MNST"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-6, 8, 23, 93), "promo": (430, 240, 50, -350), "gross_margin": (-1080, -460, 170, 780),
                     "opex_gap": (51, 26, 2, -34), "op_margin": (-780, -350, 90, 1090)}
RULE_T_KEYS = {"sales": (1, False), "promo": (10, True), "gross_margin": (10, False), "opex_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """Hansen's fiscal year is the calendar year (each 10-K: 'for the years ended December 31')."""
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current))."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    mbp = lambda x0, s0, x1, s1: round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)
    ns = r["net_sales_k"]
    if k == "sales":
        return pct(*ns)
    if k == "promo":
        gs = r["gross_sales_k"]
        return mbp(gs[0] - ns[0], gs[0], gs[1] - ns[1], gs[1])
    if k == "gross_margin":
        return mbp(r["gross_profit_k"][0], ns[0], r["gross_profit_k"][1], ns[1])
    if k == "op_margin":
        return mbp(r["op_income_k"][0], ns[0], r["op_income_k"][1], ns[1])
    gp, oi = r["gross_profit_k"], r["op_income_k"]
    return round(pct(gp[0] - oi[0], gp[1] - oi[1]) - pct(*ns) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent (points) and to 10 bp."""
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
    for k, v in derived(p).items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def derived(p):
    """A print's growth rates, margins and changes, from its raw figures."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    gs, gs0, ns, ns0 = r["gross_sales_k"], r["gross_sales_prior_k"], r["sales_k"], r["sales_prior_k"]
    nr = gs is None      # (2018-2021) a release that states no gross sales: the promotional signal n/r until the 10-Q or 10-K
    oi, oi0 = r.get("op_income_excl_k", r["op_income_k"]), r.get("op_income_prior_excl_k", r["op_income_prior_k"])
    ox, ox0 = r.get("opex_excl_k", r["opex_k"]), r.get("opex_prior_excl_k", r["opex_prior_k"])
    # (2014-2017) the 2015 gain on sale of the non-energy business sits between operating expenses and operating income
    assert r["gross_profit_k"] - r["opex_k"] + r.get("op_gain_k", 0) == r["op_income_k"]
    assert r["gross_profit_prior_k"] - r["opex_prior_k"] + r.get("op_gain_prior_k", 0) == r["op_income_prior_k"]
    want = dict(sales_b=round(ns / 1e6, 4), sales_pct=r1(pct(ns0, ns)), seq_pct=r1(pct(r["sales_prev_q_k"], ns)),
                gross_sales_pct=None if nr else r1(pct(gs0, gs)), promo_share=None if nr else round((gs - ns) / gs * 100 + 0.0, 2),
                promo_bp=None if nr else r1(((gs - ns) / gs - (gs0 - ns0) / gs0) * 10000),
                gross_margin=round(r["gross_profit_k"] / ns * 100 + 0.0, 2),
                gross_margin_bp=r1((r["gross_profit_k"] / ns - r["gross_profit_prior_k"] / ns0) * 10000),
                opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(round(pct(ox0, ox), 2) - round(pct(ns0, ns), 2)),
                op_margin=round(oi / ns * 100 + 0.0, 2), op_margin_bp=r1((oi / ns - oi0 / ns0) * 10000),
                cash_b=round((r["cash_k"] + r["sti_k"]) / 1e6, 4))
    return want


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose share basis predates it and multiplies share counts by it (the NVDA, GOOG, V and NFLX helper). A figure's basis is its filing's
    date (a history year's, the filing it comes from: 'eps_sources', 'shares_sources'). The 2005 and 2006 splits precede every date; the
    FY2001-FY2004 10-Ks' per-share figures are divided by 8, the FY2005 10-K's by 4. A figure whose factor is 1 is left untouched."""
    f = copy.deepcopy(facts)
    splits = [s for s in f.get("splits", []) if s["effective"] <= as_of]
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    pub = lambda v, kind, y: (f["sources"][v[kind][y]]["published"] if y in v.get(kind, {}) else v["published"])
    for x in f["prints"]:      # (2010-2013) a print released before a split: per-share figures divided, share counts multiplied
        r = k(x["published"])
        if r != 1:
            x["eps_q"], x["eps_q_prior"] = x["eps_q"] / r, x["eps_q_prior"] / r
            x["diluted_shares_m"] = x["diluted_shares_m"] * r
            x["eps_note"] += f" (as released; ÷{r:g} for the later split in the figures)"
            x["shares_note"] += f" (as released; ×{r:g} for the later split in the figures)"
            a = x.get("fy_actual")
            if a:
                a["eps_normalized"], a["diluted_shares_m"] = a["eps_normalized"] / r, a["diluted_shares_m"] * r
                a["normalization_note"] += f" (÷{r:g} for the later split)"
                if a.get("restates"):      # (2022-2026) a year the release restates, on the release's own basis
                    a["restates"] = {y: e / r for y, e in a["restates"].items()}
                    a["restates_note"] += f" (÷{r:g} for the later split)"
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
            if ys:
                notes.append(f"per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']} ({s['source']}) on "
                             f"FY{ys[0][2:]}-FY{ys[-1][2:]}, as first published")
        if notes:
            v["normalization"] = v["normalization"] + "; " + "; ".join(notes)
    return f, [s["source"] for s in splits]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    listing = facts["listing"]["first_trading_day"]
    assert min(raw) == listing, ("the price data must start on the first trading day of the fact sheet", min(raw), listing)
    # every price of the window on the AS_OF share basis: Yahoo's split-adjusted series times the splits after AS_OF
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    # a split in the price data on or before AS_OF that the fact sheet does not encode: refuse (the SHW, HON and NFLX rule)
    encoded = {s["effective"] for s in facts.get("splits", [])}
    if any(d <= as_of and d not in encoded for d in yahoo_splits):
        sys.exit(f"{as_of}: the price data has a split on or before AS_OF that the fact sheet does not encode; encode it first")
    for kind in ("events", "distributions", "dividends", "guides"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the MNST builder has no encoding for {kind}; decide one first")
    # (2018-2021) a print's gross sales from the 10-Q or 10-K's own date: its exact figures replace the release's, every field re-derived
    if any(p.get("gross_later") and p["gross_later"]["published"] <= as_of for p in facts["prints"]):
        facts = copy.deepcopy(facts)
        for p in facts["prints"]:
            gl = p.get("gross_later")
            if gl and gl["published"] <= as_of:
                check_print(p)
                p["raw"].update(gross_sales_k=gl["gross_sales_k"], gross_sales_prior_k=gl["gross_sales_prior_k"])
                p.update(derived(p), sales_note=gl["sales_note"], gross_later_applied=True)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends December 31"
    facts, split_ids = on_basis(facts, as_of)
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
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage; the history keeps the
    # ten fiscal years to the latest one (the HON, UPS, WM and TMO rule)
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in {**d}.items() if int(k) > a["fy"] - 10}
            h.update(fy_label=a["fy_label"],
                     eps_normalized=keep({**h["eps_normalized"], y: a["eps_normalized"]}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_gross_sales_growth=a["gross_sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            # (2022-2026) a Q4 release that first prints an earlier year excluding only its listed one-offs restates that year from its
            # date until the next 10-K vintage (the Q4 2024 release's FY2023 $1.56; the UPS, AMD and MMM `prior_eps` reading)
            for ry, re_eps in a.get("restates", {}).items():
                if ry in h["eps_normalized"]:
                    h["eps_normalized"] = {**h["eps_normalized"], ry: re_eps}
                    h["normalization"] = h["normalization"] + "; " + a["restates_note"]
                    h["extended"] = h["extended"] + f", FY{ry[2:]} restated by {p['source']} ({p['published']})"
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── no guide in any filing: the last full year's EPS stands (the rollover rule) and the latest quarter's net sales growth is the
    # forward growth (the UNP rule) ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in any filing, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)"
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} net sales growth (no {next_q} guide in numbers)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} net sales YoY", latest["quarter"]
    ng = [x for x in facts.get("no_guide", []) if x["published"] <= as_of]
    guide_text = (f"{next_q} and {fy_now} outlook: none in numbers (no release or 8-K of the range gives a revenue, EPS or margin outlook); "
                  "the latest quarter's net sales growth stands in (the UNP rule) and the last full year's EPS stands (the rollover rule); "
                  "no margin guide" + "".join(f"; {x['doc']}: '{x['quote']}' ({x['reading']})" for x in ng[-1:]))
    company, exchange, symbol = h["company"], h["exchange"], h["symbol"]
    # (2014-2017) the successor issuer of the 2015 holding company reorganization: the same name, symbol, CIK and share basis (text only)
    succ = [x for x in facts.get("successor_issuers", []) if x["published"] <= as_of]
    issuer_note = (f"{succ[-1]['company']} ({succ[-1]['exchange']}: {succ[-1]['symbol']}) is the successor issuer from {succ[-1]['effective']} "
                   f"('{succ[-1]['quote']}' '{succ[-1]['symbol_quote']}', {succ[-1]['source']}); one new share for each old share, so the "
                   "price series, the per-share history and the filings carry on unchanged") if succ else ""
    # (2010-2013) a name changed since the vintage applies from its publication; a listing from its effective date, once published
    renames = [n for n in facts.get("company_names", []) if h["published"] < n["published"] <= as_of]
    if renames:
        company = renames[-1].get("company") or renames[-1]["name"]
    moved = [x for x in facts.get("listings", []) if x["published"] <= as_of and x["effective"] <= as_of]
    if moved:
        exchange, symbol = moved[-1]["exchange"], moved[-1].get("symbol", symbol)
    cat3 = f"(3) A numeric {fy_now} guide — none: {company.split()[0]} gives no revenue, EPS or margin outlook"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)"
    ng_ids = [x["source"] for x in ng[-1:]]

    # ── dividend: none; the repurchase program (display only) ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    bb = [x for x in facts.get("buyback_programs", []) if x["published"] <= as_of]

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
    assert window[0] >= listing
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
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

    # ── era-dependent text, from facts only: no disruption theme is live for a beverage company on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A sell-in slowdown shows up in the promotional allowances' share of gross sales\n"
                "  and the gross margin first, then in net sales a quarter or two later.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of))
    keys = [k for _, k, _ in live]
    if keys == ["OFFSHORE"]:
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a beverage company on this date (OFFSHORE, the one "
               "theme live, is scoped to IT services), so the watch list is empty and the 10-K's words on competition stay here (the PEP "
               "obesity rule)")
    elif keys == ["OFFSHORE", "CLOUD"]:      # (2010-2013) from CLOUD's live date: every live theme with its registered scope (the CB,
                                              # UNH, CRM and NFLX wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        assert h.get("cloud_note"), (as_of, "the vintage needs its CLOUD reading")
        why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for a beverage company on this date (of the live themes, "
               f"{scopes}: {h['cloud_note']}, and Monster sells beverages, holding no on-premise hardware, storage, database or "
               "data-center business), so the watch list is empty and the 10-K's words on competition stay here (the PEP obesity rule)")
    else:      # (2014-2017) from ECOMMERCE's live date: each live theme read on the vintage 10-K's own words (its `theme_notes`)
        read = {"CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",      # (2018-2021) EV and CRYPTO
                "GENAI", "GLP1"}                                                             # (2022-2026) GENAI and GLP1
        if keys[0] != "OFFSHORE" or not set(keys[1:]) <= read or not h.get("theme_notes"):
            sys.exit(f"{as_of}: a disruption theme with no MNST reading is live ({keys}): decide its reading first")
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        if "GLP1" not in keys:
            why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for a beverage company on this date (of the live "
                   f"themes, {scopes}: " + "; ".join(h["theme_notes"][k] for k in keys[1:]) + "), so the watch list is empty and the "
                   "10-K's words on competition stay here (the PEP obesity rule)")
        else:      # (2022-2026) GLP1 (live 2023-08-08) names beverages in its scope: in scope, off the watch list until a Monster
                   # filing names GLP-1 drugs (the PEP GLP1 rule), and none does (the vintage's `theme_notes`, asserted by the generator)
            why = (h["why"] + f"; of the live themes in taxonomy_eras.json ({scopes}), GLP1 alone names a beverage company's business: "
                   + h["theme_notes"]["GLP1"] + "; the others are scoped to other industries ("
                   + "; ".join(h["theme_notes"][k] for k in keys[1:] if k != "GLP1") + "), so the watch list is empty and the 10-K's "
                   "words on competition stay here (the PEP obesity rule)")
    cat4 = (f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.0f}bp YoY): "
            "what the energy drinks' growth leaves after selling, marketing and distribution")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: from Q4 2007 Hansen released after the previous day's close, so a
    # print dated AS_OF occurs only in a week with no trading day after it
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    ids = (list(h["sources"]) + [facts["listing"]["source"]] + [p["source"] for p in prints]
           + [public[i - 1]["source"]] + ng_ids + split_ids + [x["source"] for x in bb]
           + [n["source"] for n in renames] + [x["source"] for x in moved]
           + [x for p in prints for x in p.get("extra_sources", [])] + [x["source"] for x in succ]
           + [p["gross_later"]["source"] for p in prints if p.get("gross_later_applied")])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": ("Yahoo Finance daily prices, MNST (the HANS history) and S&P 500, truncated at AS_OF"
                                                              if symbol == "HANS" else "Yahoo Finance daily prices, MNST and S&P 500, truncated at AS_OF"),
                    "url": "https://finance.yahoo.com/quote/MNST/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's split-adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gross_sales_pct", "promo_share", "promo_bp", "gross_margin",
                   "gross_margin_bp", "opex_pct", "opex_gap_pp", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Net sales: {latest['sales_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    seg = h["groups"]
    gsg = h["prev_fy_gross_sales_growth"]      # (2014-2017) None once the 10-K no longer prints gross sales
    share_gain = (f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, "
                  + (f"gross sales {gsg:+.1f}%, " if gsg is not None else "gross sales n/r (not in the 10-K, a non-GAAP measure), ") +
                  f"gross margin {h['prev_fy_gross_margin']:.1f}%; {seg[0][0]} {seg[0][1] / sum(g[1] for g in seg) * 100:.0f}% of "
                  f"{h['groups_basis'].split()[0]} net sales; {latest['quarter'].split()[0]} net sales {latest['sales_pct']:+.1f}% YoY")
    cash_return = h["cash_return_text"]
    if bb:
        cash_return = (f"{bb[-1]['note']} ('{bb[-1]['quote']}', {bb[-1]['published']}); no dividend")
    inv = (f" and long-term investments ${latest['investments_b']:.3f}B" if latest["investments_b"] else
           " (no long-term investments line)")
    balance = (f"Cash, cash equivalents and short-term investments ${latest['cash_b']:.3f}B{inv} ({latest['quarter']}, the release's "
               f"balance sheet), {h['fcf_label']} free cash flow "
               f"${h['fcf_b']:.3f}B ({h['fcf_note']}), no dividend")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
MNST Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_mnst.py from retro/facts/MNST.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "MNST"   # series key (Yahoo's symbol for the history)
LISTED_SYMBOL = "{symbol}"   # the listing on AS_OF ({exchange}), as the company's own filings print it
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); beverage signals with "
               "Hansen Natural's rule-T thresholds; no guide in any filing (the rollover and UNP rules)")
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
LISTING_DATE    = "{listing}"   # first day of Yahoo's series ({facts["listing"]["exchange"]}): long before the P/E window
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
EPS_FIRST_EXCLUDED = ""
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}); no guide in any filing ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's net sales growth (the UNP rule)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(share_gain)}
BALANCE_TEXT    = {R(balance)}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
''' + (f"ISSUER_NOTE     = {R(issuer_note)}\n" if issuer_note else "")
    if latest["promo_bp"] is None:      # (2018-2021) the promotional signal n/r: the None-tolerant copy of the engine
        global ENGINE2_TEXT
        if ENGINE2_TEXT is None:
            with open(ENGINE2, encoding="utf-8") as fh:
                ENGINE2_TEXT = fh.read()
        engine = ENGINE2_TEXT
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MNST)")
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
