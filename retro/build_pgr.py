#!/usr/bin/env python3
"""
Build PGR retrospective models from the dated fact sheet (retro/facts/PGR.json).

The Progressive Corporation, NYSE: PGR (CIK 80661), a personal and commercial auto insurer. The CB sibling for a property and casualty
insurer (retro/README.md, "PGR"): the same frozen rules (retro method r2), the same weekly dates and the same market statistics, CB's
insurer signal set with Progressive's own rule-T thresholds (retro/templates/pgr_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's PGR series; its splits of 2002 and 2006 fall inside
     the P/E window and precede every built date, so the series is on the AS_OF share basis and every close is the close as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Progressive's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "PGR"; decided before any PGR model
was built or scored):
  - a print is the release of a quarter's last month (8-K Item 2.02): its 'Quarter' columns report the quarter (premiums, the combined
    ratio, EPS, shares) and its year-to-date statement less the previous quarter-end release's gives the quarter's total revenues,
    investment income and income before income taxes; the other months' releases report no quarter and are no print;
  - revenue: total revenues as the statement of income adds them (net premiums earned, investment income, net realized gains (losses)
    on securities and service revenues), as reported;
  - EPS: GAAP diluted EPS, each year from the latest filing that reports it (the 10-Ks' Ten Year Summary, after both splits); the
    company publishes no figure excluding one-offs; FY2008, a loss, is excluded as the latest year;
  - current-FY EPS: no guide in any filing ('We also do not provide earnings estimates to the market'), so the last full year's EPS
    stands (the rollover rule);
  - forward revenue growth: no guide, so the latest quarter's revenue growth stands in (the UNP rule); no margin guide, no step;
  - diluted shares: each year from the latest statement of income that reports it, restated for the splits that followed its own
    filing ('shares_published', the shared on_basis rule: every EPS figure, print and dividend in the sheet follows both splits);
  - dividend: the latest declared annual amount (the annual variable dividend from 2007), from the first filing that states it.
The kind is DURABLE to the FY2007 vintage and CYCLICAL from the FY2008 10-K ('Historically, the auto insurance industry has been known
as a cyclical industry'; label only). No disruption theme in taxonomy_eras.json is live for an insurer in 2008-2013 (OFFSHORE is scoped
to IT services, CLOUD to public cloud displacing on-premise IT), so the builder refuses events, guides, name and listing changes and distributions until their encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it; Progressive's releases were filed during the session or before the open, so a Friday print dates
its own week (public before that day's close: the SCHW, LYB and VMC rule).

Output goes to staging/retrospective/PGR until the series is added to the archive (--out archive/retrospective/PGR).

2010-2013 (retro/README.md, "PGR 2010-2013"): the same readings, the FY2009-FY2012 10-K vintages and the Q4 2009 to Q3 2013 prints
(gen_pgr_1013.py); FY2008 stays excluded as a gap once later years are in; the FY2012 10-K revises every year's total revenues (fees and
other revenues), each year from the latest filing that reports it; the special dividends of 2010, 2012 and 2013 are text only; from CLOUD's
live date every live theme's scope is quoted and CLOUD is read on the 10-Ks' own words.

2014-2017 (retro/README.md, "PGR 2014-2017"): the same readings, the FY2013-FY2016 10-K vintages and the Q4 2013 to Q3 2017 prints
(gen_pgr_1417.py); ARX Holding Corp. in the figures as the releases publish them from its 2015-04-01 consolidation (EPS after the
noncontrolling interest); the themes live from 2015 (ECOMMERCE, STREAMING, ENERGY_TRANSITION) are read on each vintage 10-K's own words
('theme_reads', text only), all out of scope.

2018-2021 (retro/README.md, "PGR 2018-2021"): the same readings and code, the FY2017-FY2020 10-K vintages and the Q4 2017 to Q3 2021
prints (gen_pgr_1821.py); EPS per share available to common shareholders from 2018 (the Series B preferred), Protective Insurance in the
figures from its 2021-06-01 close; the dividend rate four times the latest quarterly dividend plus the latest annual dividend under the
policy of 2018-12-07 (each record's 'annual'); EV and CRYPTO read on each vintage 10-K's own words ('theme_reads'), out of scope.

2022-2026 (retro/README.md, "PGR 2022-2026"), PGR's last range: the same readings and code, the FY2021-FY2025 10-K vintages and the Q4
2021 to Q3 2026 prints (gen_pgr_2226.py); the figures in whole millions from 2023 as published; the ARX goodwill impairment (2022) and the
Florida policyholder credits (2025) in the figures as statement lines; the Series B preferred redeemed in February 2024; the dividend rate
as in 2018-2021 (no annual dividend for 2022, first stated in the FY2022 10-K); GENAI and GLP1 read on each vintage 10-K's own words
('theme_reads'), out of scope; three prints on their own Friday (2022-07-15, 2023-10-13, 2024-04-12) and one on the Thursday before Good
Friday (2022-04-14).

Usage
  python3 retro/build_pgr.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_pgr.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_pgr.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_pgr.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_pgr.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_pgr.py --weekly 2022-01-03 2026-12-11
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PGR/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "PGR.json")
ENGINE = os.path.join(HERE, "templates", "pgr_engine.py.tmpl")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
OUT = os.path.join(ROOT, "staging", "retrospective", "PGR")
SYMBOL = "PGR"         # the series key and Yahoo's symbol
LISTED = "PGR"         # NYSE: PGR on every date
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"npe": (-10, 3, 16, 31), "cr": (1500, 670, -160, -920), "nii": (-6, 2, 10, 22), "bvps": (-11, 4, 18, 34),
                     "pretax_margin": (-1350, -630, 100, 740)}
# Yahoo's split factors (the 1992 one precedes every filing the sheet reads; the 2002 and 2006 ones are the 'splits' records)
YAHOO_FACTORS = {"1992-12-09": 3.0, "2002-04-23": 3.0, "2006-05-19": 4.0}
RULE_T_KEYS = {"npe": (1, False), "cr": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: Progressive's fiscal year is the calendar year."""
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
    """A print's growth rates, ratios and margins from its raw published figures ($ millions; ratios in %)."""
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    pm, pm0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(pct(r["revenue_prior_m"], r["revenue_m"])),
                seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])), npe_pct=r1(pct(r["npe_prior_m"], r["npe_m"])), cr=r["cr"],
                cr_bp=r1((r["cr"] - r["cr_prior"]) * 100), nii_pct=r1(pct(r["nii_prior_m"], r["nii_m"])),
                bvps_pct=r1(pct(r["bvps_prior"], r["bvps"])), pretax_margin=round(pm + 0.0, 2), pretax_margin_bp=r1((pm - pm0) * 100),
                npw_pct=r1(pct(r["npw_prior_m"], r["npw_m"])))


def check_print(p):
    """Re-derive a print's growth rates, ratios and margins from its raw figures; they must match the fact sheet."""
    for k, v in derived(p["raw"]).items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    if {d: round(x, 4) for d, x in yahoo.items()} != YAHOO_FACTORS:     # a new factor: refuse every date on or after it
        new = sorted(d for d in yahoo if d not in YAHOO_FACTORS)
        if not new or as_of >= new[0]:
            sys.exit(f"{as_of}: Yahoo's split factors differ from the encoded ones ({new[:1]}); encode the new factor first")
    # a split record is in scope once public (the two encoded records carry no date: they precede every filing the models read); one
    # published by AS_OF but effective after it would need the price-basis encoding first
    splits = {s_["effective"]: s_ for s_ in facts["splits"] if s_.get("published", "") <= as_of}
    for d, s_ in splits.items():
        assert d <= as_of, (as_of, d, "a split effective after AS_OF needs the price-basis encoding first")
        assert round(yahoo[d], 4) == s_["ratio"], (d, "a split's ratio differs from Yahoo's")
    assert all(d in splits or d < "1997-01-01" for d in YAHOO_FACTORS), "every factor inside the window needs a 'splits' record"
    assert retro_tool.split_factor(chart, as_of) == 1.0, "a split after AS_OF needs an encoding ('splits')"
    px = raw
    # no filing states a guide, an event of a live theme, a change of company name or listing, or a distribution: the builder
    # refuses any such fact until its encoding is decided
    for kind in ("guides", "events", "company_names", "listings", "distributions"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the PGR builder has no encoding for {kind}; decide one first")
    last_split = max(splits)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        assert p["published"] > last_split, (p["quarter"], "a print on a pre-split basis")
        check_print(p)
    assert all(d["published"] > last_split for d in facts["dividends"]), "a dividend on a pre-split basis"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    # every EPS figure comes from a 10-K's Ten Year Summary published after both splits (asserted); each year's diluted share count
    # comes from the latest statement of income that reports it, as published, and is restated here for the splits that followed its
    # own filing (the shared on_basis rule: 'shares_published')
    for y, sid in h["eps_sources"].items():
        assert facts["sources"][sid]["published"] > last_split, (y, sid, "an EPS figure on a pre-split basis")
        assert facts["sources"][sid]["published"] <= h["published"], (y, sid, "a vintage fact published after its vintage")
    k_ = lambda pub: math.prod(s_["ratio"] for d, s_ in splits.items() if pub < d)
    restated = {y: k_(pb) for y, pb in h["shares_published"].items()}
    h["diluted_shares_m"] = {y: round(n * restated[y], 3) for y, n in h["diluted_shares_m"].items()}
    split_note = "; ".join(f"FY{y[2:]} x{int(r)}" for y, r in sorted(restated.items()) if r != 1)
    company, short, exchange, listed = h["company"], "Progressive", h["exchange"], LISTED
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
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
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
            if a.get("restates"):                     # (CB 2010-2013) earlier years' EPS the same release republishes on a revised
                                                      # basis, from its date until the next 10-K (the JPM, PFE and LMT field)
                h.update(eps_normalized={**h["eps_normalized"], **a["restates"]},
                         normalization=f'{h["normalization"]}; {a["restates_note"]}')
    # (CB 2022-2026) a print may republish earlier years' EPS on a revised basis (the Q1 2023 supplement's FY2021-FY2022 as adjusted
    # for the long-duration accounting adopted on 2023-01-01); each year comes from the latest filing that reports it, so the figure
    # replaces the year from the print until a 10-K vintage published after the print carries the year (the LMT, PFE and CAT
    # print-level 'restates' encoding, EPS only)
    for p in prints:
        if p.get("restates") and p["published"] > h["published"]:
            for yy, rr in p["restates"].items():
                assert yy in h["eps_normalized"], (p["quarter"], yy, "restates a year outside the history")
                h.update(eps_normalized={**h["eps_normalized"], yy: rr["eps"]}, normalization=f'{h["normalization"]}; {rr["note"]}',
                         extended=f'{h["extended"]}, FY{yy[2:]} restated by {p["source"]} ({p["published"]})')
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

    # ── no guide in any filing ('We also do not provide earnings estimates to the market', each 10-K): the last full year's EPS
    # stands (the rollover rule), and the latest quarter's revenue growth stands in for the forward rate (the UNP rule) ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in any filing; FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = f"{fy_e}: no EPS guide in any filing, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    guide_text = (f"{next_q}: no revenue, EPS or margin guide in any filing for {fy_now} ('We also do not provide earnings estimates to "
                  "the market and do not comment on earnings estimates by analysts.', each 10-K); the latest quarter's revenue growth "
                  "stands in (the UNP rule)")
    cat3 = (f"(3) The {fy_now} outlook — none in any filing: {short} gives no revenue, EPS or margin outlook in numbers; the monthly "
            "releases report each month as it closes")
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared annual amount (the annual variable dividend from 2007), from the first filing that states it ──
    divs = [(d["published"], d["annual"], d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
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
    # the window: up to ten years, from the first year in the history (2003-01-01: the excluded FY2002 and the years before it leave)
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
    if len(live) > 1:     # (PGR 2010-2013) from CLOUD's live date (2012-10-30) every live theme is quoted with its registered scope
                          # (the CB 2014-2017 wording), and CLOUD is read on the vintage 10-K's own words ('cloud_quote', text only)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a property and casualty insurer on this date (of the "
               f"live themes, {scopes}: none names insurance), so the watch list is empty and these words stay here (the PEP obesity "
               "rule)")
        if h.get("cloud_quote"):
            why += (f"; CLOUD read on the company's own words ({h['cloud_doc']}): '{h['cloud_quote']}': Progressive buys such services "
                    "from its vendors, and no insurance product is displaced (text only)")
        # (PGR 2014-2017) the themes live from 2015 (ECOMMERCE, STREAMING, ENERGY_TRANSITION) read on the vintage 10-K's own words
        # ('theme_reads', text only); a theme live on AS_OF with no reading in the vintage is refused until one is decided
        for _, k, _ in live:
            if k in ("OFFSHORE", "CLOUD"):
                continue
            assert k in h.get("theme_reads", {}), (as_of, k, "a live theme with no reading of the vintage 10-K")
            why += f"; {k} read on the company's own words: {h['theme_reads'][k]}"
    else:
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a property and casualty insurer on this date (OFFSHORE "
               "is scoped to IT services), so the watch list is empty and these words stay here (the PEP obesity rule)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF: Progressive filed its releases during the session or before the open, so a print on the last trading day
    # of its week is public before that day's close and dates its own week (the SCHW, LYB and VMC rule)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert f"accepted {as_of}" in rt and ("during the session" in rt or "before the open" in rt), (as_of, same_day[-1]["quarter"], rt)
        tag = (f"(day of the {same_day[-1]['quarter']} print, " + ("before the open)" if "before the open" in rt else "filed during the session)"))

    ids = (list(h["sources"]) + sorted(set(h["eps_sources"].values()) | set(h["shares_sources"].values()), key=lambda x: int(x[2:]))
           + [p["source"] for p in prints] + [latest["bvps_prior_source"]]
           + [public[i - 1]["source"]] + ([dividend_src] if dividend_src else []))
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
                + (f"; {latest['note']}" if latest.get("note") else ""))
    cash_return = f"dividend {dividend_note}; book value ${latest['bvps_now']:.2f} a share at the end of {latest['quarter']}"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_pgr.py from retro/facts/PGR.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); net premiums earned, combined ratio, "
               "investment income, book value and pre-tax margin signals (the CB set) with Progressive's rule-T thresholds")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions, on the post-2006-split basis ({split_note})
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} total revenues {h['prev_fy_sales_growth']:+.1f}%, net premiums earned {h['prev_fy_npe_growth']:+.1f}%, combined ratio {h['prev_fy_combined_ratio']:.1f}%; {latest['quarter'].split()[0]} combined ratio {latest['cr']:.1f}% ({latest['cr_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Book value ${latest['bvps_now']:.2f} a share ({latest['bvps_pct']:+.1f}% YoY) at the end of {latest['quarter']} ({h['fy_label']} ${h['book_value_ps']:.2f}), dividend ${dividend:.2f} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/PGR)")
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
