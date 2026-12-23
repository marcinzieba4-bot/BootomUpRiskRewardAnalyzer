#!/usr/bin/env python3
"""
Build FCX retrospective models from the dated fact sheet (retro/facts/FCX.json).

The FCX sibling of build_nem.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics,
with a copper miner's signals and Freeport-McMoRan's own rule-T thresholds (retro/templates/fcx_engine.py.tmpl). For each as-of
date the builder
  1. selects only the history vintage, prints, outlooks and dividend records whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's close times its split factors after
     AS_OF (the 2-for-1 split of 2011-02-02, x2 on every date before it, x1 from it on); a per-share fact published before the
     split is divided by 2 (and a share count doubled) from the split's effective date on ('splits', on_basis below),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Freeport-McMoRan's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "FCX"; decided before any
FCX model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations before the cumulative effect of accounting changes, each year from the latest
    filing that reports it. FY2008 is a loss; the Q4 2008 release's adjusted net income also removes items it lists in both years, so
    no figure excludes only the one-offs: a gap ('eps_excluded'), its own days leave the P/E window;
  - current-FY EPS: no filing gives an EPS guide, so the last full year in the history stands (the rollover rule): FY06 to the Q4
    2007 print, then FY07 (FY08 excluded);
  - forward revenue growth: no filing guides revenue in numbers, so the latest quarter's revenue growth stands in (the UNP rule),
    Phelps Dodge (acquired 2007-03-19) in as published; the outlooks for copper, gold and molybdenum sales are display only (the XOM
    production rule);
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's pre-tax margin change;
  - a Q4 release comes about a month before its 10-K: its full year ('fy_actual') extends the vintage from the print until the 10-K.
The kind is DURABLE until the FY2008 10-K, which says 'The metals markets are cyclical' (the NEM FY2018 rule). No disruption theme in
taxonomy_eras.json is live for a miner in 2008-2013: from CLOUD's live date (2012-10-30) the 'why' quotes the live themes' registered
scopes and what the 10-K says of cloud (the NEM 2010-2013 reading). From ECOMMERCE's (2015-01-01) every live theme is read on the
vintage 10-K's own words ('theme_reads'); ENERGY_TRANSITION (2015-12-12) is on the watch list while the 10-K in force counts oil and gas
reserves, and out of scope from the FY2016 10-K, which says they were sold (the EXC reading; text only). The builder refuses events, any
other live theme, a distribution and an unencoded split until an encoding is decided. The oil and gas acquisitions announced on
2012-12-05 are text only ('deals') until a print reports them; from Q2 2013 they are in the figures as published (the Phelps Dodge rule);
the disposals of 2014-2016 follow the same rule. The change of name of July 2014 ('company_names') applies from its effective date.
FY2014, FY2015 and FY2016 are losses, excluded like FY2008, so FY2013's EPS stands from 2014 to 2017.
From 2018 (FCX 2018-2021): FY2017, FY2018 and FY2020 are kept, FY2019 is a loss and a gap; a filing that revises a print's statements
('corrects': the 8-K/A of 2019-02-07) replaces that print from its own date; a print whose year-ago EPS is $0.00 (Q4 2020) has no EPS
growth (None, n/m, the F rule) and uses fcx0_engine.py.tmpl; EV and CRYPTO are read on each 10-K's own words ('theme_reads').
From 2022 (FCX 2022-2026): FY2021 to FY2025 are kept; the variable dividend enters the rate once a release says it was declared
(2022-01-26); GENAI (from 2022-12-02) and GLP1 (from 2023-08-11) are read on each 10-K's own words like the others; stoppages, export
licences and the operating rights are dated records ('deals'), text only.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after the date the release counts from (EDGAR's acceptance time; after the close, the next trading day).

Output goes to staging/retrospective/FCX until the series is added to the archive (--out archive/retrospective/FCX).

Usage
  python3 retro/build_fcx.py --weekly 2008-01-01 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/FCX/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "FCX.json")
ENGINE = os.path.join(HERE, "templates", "fcx_engine.py.tmpl")
ENGINE0 = os.path.join(HERE, "templates", "fcx0_engine.py.tmpl")      # a print whose year-ago EPS is $0.00 (FCX 2018-2021)
OUT = os.path.join(ROOT, "staging", "retrospective", "FCX")
SYMBOL = "FCX"
YAHOO_FACTORS = {"2011-02-02": 2.0}        # the 2-for-1 split of February 2011
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"cu": (-48, -23, 1, 47), "cost": (106, 53, 0, -33), "revenue": (-30, -12, 6, 76), "eps": (-135, -57, 20, 449),
                     "margin": (-1090, -560, -20, 2450)}
RULE_T_KEYS = {"cu": (1, False), "cost": (1, True), "revenue": (1, False), "eps": (1, False), "margin": (10, False)}
GUIDE_KEYS = {"fy", "published", "source", "doc", "display", "unused"}      # display only: no guide field has an encoding


def fiscal_year_end(n):
    """Freeport-McMoRan's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current))."""
    pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0
    if k == "cu":
        return pct(*r["cu_klb"])
    if k == "cost":                                       # cents a pound, net of by-product credits (a credit is negative): a difference
        return round(r["cents_per_lb"][1] - r["cents_per_lb"][0] + 0.0, 1)
    if k == "revenue":
        return pct(*r["revenue_k"])
    if k == "eps":
        return pct(*r["eps"])
    (p0, p1), (s0, s1) = r["pretax_k"], r["revenue_k"]
    return round((p1 / s1 - p0 / s0) * 10000 + 0.0, 1)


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
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    r = p["raw"]
    pct = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
    g = lambda a, b: pct(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a year-ago loss's absolute value (CAT)
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "cu_pct": pct(r["cu_prior_mlb"], r["cu_mlb"]),
            "cost_chg": round(r["cost_c"] - r["cost_prior_c"] + 0.0, 1), "pretax_margin": round(m + 0.0, 2),
            "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_pct": g(p["eps_q_prior"], p["eps_q"]) if p["eps_q_prior"] != 0 else None}   # $0.00 a year ago: n/m
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")                # a Q4 print ahead of its 10-K: its full year
    if a:
        assert p["q"] == 4 and a["fy"] == p["fy"], (p["quarter"], "full-year actuals belong to a Q4 print")
        assert a["eps"] > 0 or a.get("eps_excluded"), (p["quarter"], "a year without positive EPS is excluded")


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis (the shared split rule of build_unp.py, on FCX's fields): a split
    effective on or before AS_OF divides the per-share values published before its effective date by its ratio and multiplies the share
    counts. A vintage's year counts from the publication of the filing it was taken from ('eps_sources', 'shares_sources')."""
    splits = [s for s in facts["splits"] if s["published"] <= as_of and s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    public = lambda xs: [x for x in xs if x["published"] <= as_of]     # a later fact is never read
    pub = lambda sid: f["sources"][sid]["published"]
    of = "; ".join(f"the {s['ratio']}-for-1 split effective {s['effective']} ({s['source']})" for s in splits)
    for v in public(f["history_vintages"]):
        old = sorted(y for y in v["eps_normalized"] if k(pub(v["eps_sources"][y])) != 1)
        v["eps_normalized"] = {y: e / k(pub(v["eps_sources"][y])) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: n * k(pub(v["shares_sources"][y])) for y, n in v["diluted_shares_m"].items()}
        if old:
            v["normalization"] += f"; {old[0]}{'' if old[0] == old[-1] else '-' + old[-1]} restated here for {of}, which their filings precede"
    for p in public(f["prints"]):
        r = k(p["published"])
        if r != 1:
            p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r, p["eps_q_prior"] / r, p["diluted_shares_m"] * r
            p["eps_note"] += f" as published, before {of}"
            if p.get("fy_actual"):
                a = p["fy_actual"]
                a["eps"], a["diluted_shares_m"] = a["eps"] / r, a["diluted_shares_m"] * r
                a["note"] += f"; as published, divided by {r} for {of}"
    for d in public(f["dividends"]):
        r = k(d["published"])
        if r != 1:
            d["quarterly"] /= r
            d["note"] += f"; as published, divided by {r} for {of}"
            d["capital"] += f" (as published, before {of})"
    return f, [s["source"] for s in splits]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert yahoo == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones", yahoo)
    public_splits = {s["effective"]: float(s["ratio"]) for s in facts["splits"] if s["published"] <= as_of and s["effective"] <= as_of}
    if public_splits != {d: x for d, x in yahoo.items() if d <= as_of}:     # a date on or after a split needs its split record (on_basis)
        sys.exit(f"{as_of}: Yahoo's factors and the split records in effect differ: {public_splits}")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    assert not [x for x in facts.get("distributions", []) if x["published"] <= as_of], (as_of, "no distribution encoding")
    for v in facts["history_vintages"]:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert not [g for g in facts.get("eps_guides", []) if g["published"] <= as_of], "an EPS guide with a field needs its encoding first"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:   # a guide public on AS_OF: display only
        assert set(g) == GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) ^ GUIDE_KEYS)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    facts, split_ids = on_basis(copy.deepcopy(facts), as_of)
    # a filing that revises a print's statements ('corrects', the revised print's source) replaces that print once public
    revised = {p["corrects"] for p in facts["prints"] if p["published"] <= as_of and p.get("corrects")}
    facts["prints"] = [p for p in facts["prints"] if p["source"] not in revised]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # a Q4 print's full-year actuals extend the annual history from its release until the 10-K vintage (the NEE and LYB
    # encoding); a year without positive EPS enters as an excluded year
    for p in [p for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")]:
        a = p["fy_actual"]
        if a["fy"] <= max(reported(h)):               # the 10-K vintage, once out, wins; a year older than its ten stays out (FCX 2018-2021)
            continue
        y = str(a["fy"])
        h = copy.deepcopy(h)
        if a["eps"] > 0:
            h["eps_normalized"][y] = a["eps"]
        else:
            h["eps_excluded"] = {**h["eps_excluded"], y: a["eps_excluded"]}
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h.update(fy_label=a["fy_label"], prev_fy_margin=a["margin"], prev_fy_margin_note=a["margin_note"], tax_rate=a["tax_rate"],
                 tax_note=a["tax_note"], prev_fy_sales_growth=a["sales_growth"], prev_fy_cu_mlb=a["cu_mlb"], prev_fy_cu_pct=a["cu_pct"],
                 prev_fy_cost=a["cost"], prev_fy_cost_chg=a["cost_chg"], franchise_source=f'{p["quarter"]} release; unit cost: {a["cost_basis"]}',
                 cash_b=a["cash_b"], fcf_b=a["fcf_b"], fcf_label=a["fy_label"], fcf_note=a["fcf_note"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}',
                 sources=h["sources"] + [p["source"]])
        for k in [k for k in h["eps_normalized"] if int(k) <= a["fy"] - 10]:     # the ten fiscal years to the latest one
            del h["eps_normalized"][k]
        for d in ("eps_excluded", "revenue_usd_b", "diluted_shares_m"):
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    names = [n for n in facts.get("company_names", []) if n["published"] <= as_of and n["effective"] <= as_of]   # in effect on AS_OF
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    for p in prints:                               # a Q4 print in scope came with its 10-K: the vintage reports its year
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the FCX builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["cu_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing of the period, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    between = list(range(last_fy + 1, cur_fy))
    gap_text = " (" + "; ".join(f"FY{y % 100:02d} excluded: a loss" for y in between) + ")" if between else ""
    assert all(excluded[y].startswith("a loss: ") for y in between), (as_of, "an excluded year needs its reason in the label")
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} (GAAP) stands" + gap_text
    # ── forward revenue growth: no revenue guide in any filing, so the latest quarter's revenue growth (the UNP rule) ──
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} revenue growth (no revenue guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    guide_ids = []
    if guides:
        g = guides[-1]
        guide_text = (f"{fy_now} outlook ({g['doc']}, {g['published']}, display only): '{g['display']}' — {g['unused']}; BASE takes "
                      f"{latest['quarter']} revenue growth")
        guide_ids = [g["source"]]
        cat3 = (f"(3) The {fy_now} outlook — " + ("metal and oil sales volumes, not revenue or EPS (" + g["doc"] + "): metal and oil prices set revenue"
                if "MMBOE" in g["display"] else f"metal sales volumes, not revenue or EPS ({g['doc']}): metal prices set revenue"))
    else:
        guide_text = (f"{fy_now}: no outlook in scope; no filing public on AS_OF guides revenue, EPS or a margin (BASE takes {latest['quarter']} "
                      "revenue growth)")
        cat3 = f"(3) A {fy_now} outlook — none yet: Freeport-McMoRan guides metal sales volumes, not revenue or EPS"
    deals = [x for x in facts.get("deals", []) if x["published"] <= as_of]     # announced or completed acquisitions: text only
    if deals:
        guide_text += f"; {deals[-1].get('label', 'acquisitions')} {deals[-1]['text']}"
        guide_ids.append(deals[-1]["source"])
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_margin"]

    # ── dividend: the latest declared annual rate and the capital-return text, from the latest record public on AS_OF ──
    div = max((d for d in facts["dividends"] if d["published"] <= as_of), key=lambda d: d["published"])
    dividend, dividend_note, dividend_src = div["quarterly"] * 4, div["note"], div["source"]

    # ── listing (display): NYSE: FCX ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    listing_ids = [listing[-1]["source"]]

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
    # the window: up to ten years (pe_window_start: the day after an excluded year that took the years before it; none here)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))       # an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a miner on these dates ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A copper miner's downturn shows up in the metal price first;\n"
                "  the bear needs prices to stop covering costs, debt and capital spending.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"], ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]), \
        (as_of, "a live theme needs its scope reading for a copper miner first", live)
    why = h["why"]
    if len(live) > 2:                              # from ECOMMERCE's 2015-01-01: each live theme read on the vintage 10-K's own words (FCX 2014-2017)
        rd = h["theme_reads"]
        k10 = vintages[-1]["fy_label"].replace("FY", "FY20")       # the 10-K in force (a Q4 print's extension relabels the history)
        why += f"; the live themes, each with its registered scope, read on the {k10} 10-K's own words: " + "; ".join(
            f"{k} ('{sc}'): {rd[k]}" for _, k, sc in live)
        if live[-1][1] == "ENERGY_TRANSITION" and h.get("reserves_quote"):
            # scoped to oil, gas and coal reserves and refining: in scope while the 10-K in force counts oil and gas reserves, with its
            # climate risk factor; company-acknowledged, no market read, no factor pair, the theme signal stays at 2/4 (the EXC encoding)
            assert rd["ENERGY_TRANSITION"].startswith("in scope") and h["transition_quote"], (as_of, "the watch list's own words")
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            stage = "transition"
            watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Freeport-McMoRan's own {k10} 10-K says '{h['reserves_quote']}' and, as a risk factor, '{h['transition_quote']}' "
                                 f"The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if "
                                 "dated evidence shows the market pricing decarbonisation of Freeport-McMoRan's oil and gas reserves specifically.")}]
            sig_name = "Energy transition: oil and gas reserves"
            trigger = "Decarbonisation strands oil and gas reserves"
            theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
            why += ("; ENERGY_TRANSITION goes on the watch list, company-acknowledged, with no dated evidence that the market prices it for "
                    "Freeport-McMoRan")
        else:
            why += "; no live theme is in scope, so the watch list is empty"
    elif len(live) > 1:                              # from CLOUD's 2012-10-30: every live theme with its registered scope (NEE and NEM 2010-2013)
        assert h.get("cloud_words"), (as_of, "CLOUD's reading states what the vintage's 10-K says of cloud")
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += ("; no disruption theme in the registry is live for a copper miner on this date (of the live themes, "
                f"{scopes}: none names a miner, and {h['cloud_words']}), so the watch list is empty")
    cat4 = (f"(4) Volumes — copper sold {latest['cu_pct']:+.1f}% in {latest['quarter']} against revenue {latest['sales_pct']:+.1f}%: "
            + latest.get("gap_text", "the gap is price, gold, molybdenum and the acquired mines"))

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                         "released on AS_OF, not before the open")
        tag = (f"(day the revised {same_day[-1]['quarter']} statements count from)" if same_day[-1].get("corrects") else
               f"(day of the {same_day[-1]['quarter']} print, public before the open)")

    company = names[-1]["company"] if names else h["company"]
    ids = (list(h["sources"]) + h.get("note_sources", []) + [p["source"] for p in prints] + [p["corrects"] for p in prints if p.get("corrects")] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src] + listing_ids + split_ids + ([names[-1]["source"]] if names and h["company"] != company else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, FCX and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/FCX/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's adjusted close x{fx:g}), 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "cu_pct", "cost_chg", "pretax_margin", "margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    L = {k: latest.get(k) for k in latest_keys}
    L["cost"] = latest["raw"]["cost_c"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['rev_note']}; {latest['cu_note']}; {latest['cost_note']}; {latest['eps_note']}; diluted shares "
                f"{latest['diluted_shares_m']:,.0f}M" + (f"; shown only: {latest['adj_note']}" if latest.get("adj_note") else ""))
    fcf_text = f"${h['fcf_b']:.3f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.3f})B"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
FCX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_fcx.py from retro/facts/FCX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "FCX"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); copper-miner signals with "
               "Freeport-McMoRan's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only; {listing[-1]["note"]}
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's adjusted close x{fx:g})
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # pre-tax margin, {h["prev_fy_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_margin"]}   # pre-tax margin for the EPS check (display), the same figure
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} outlook ──
LATEST          = {R(L)}
PREV_SALES      = {R(prev)}   # the previous print's copper sold growth
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in any filing public on AS_OF: the latest quarter's revenue growth (the UNP rule)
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} copper sold {h['prev_fy_cu_mlb']:,.0f}M pounds ({h['prev_fy_cu_pct']:+.1f}%), unit net cash cost {h['prev_fy_cost']:.0f}¢ a pound ({h['prev_fy_cost_chg']:+.0f}¢) ({h['franchise_source']}); {latest['quarter'].split()[0]} {latest['raw']['cost_c']:.0f}¢ ({latest['cost_chg']:+.0f}¢ YoY)")}
BALANCE_TEXT    = {R(f"Cash and cash equivalents ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {fcf_text} ({h['fcf_note']}), dividend ${dividend:.2f} a year")}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(div["capital"])}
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
        if latest["eps_pct"] is None:              # no EPS growth rate over a year-ago $0.00: the None-tolerant copy (the NEM nem3 encoding)
            with open(ENGINE0, encoding="utf-8") as fe:
                fh.write(head + fe.read())
        else:
            fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/FCX)")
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
