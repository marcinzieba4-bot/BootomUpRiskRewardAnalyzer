#!/usr/bin/env python3
"""
Build SRE retrospective models from the dated fact sheet (retro/facts/SRE.json).

Sempra Energy, NYSE: SRE (CIK 1032208): the holding company of San Diego Gas & Electric and Southern California Gas (the Sempra
Utilities, regulated California utilities) and of Sempra Global (commodities, generation, pipelines and storage, LNG), formed by the 1998
combination of Pacific Enterprises and Enova. The PCG sibling for a utility holding company: the same frozen rules (retro method r2), the
same weekly dates and the same market statistics, with Sempra Energy's own signals and rule-T thresholds
(retro/templates/sre_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's SRE series records one factor, the 2023-08-22
     two-for-one split, after every built date: Yahoo's close times the factors after a date is the price as traded; the builder
     refuses a date on or after an unencoded factor),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "SRE"; decided before any SRE model was built or scored):
  - EPS: diluted EPS from continuing operations before extraordinary items and the cumulative effect of accounting changes, GAAP, each
    year from the latest filing that reports it (no filing publishes a full year excluding one-offs, and no year meets the AAPL FY2002
    test or its mirror); the history holds the ten fiscal years to the latest one, from the pooled 1997;
  - the P/E window starts on the stock's first trading day, 1998-06-29 ('pe_window_start'; the listing rule);
  - every Q4 release and its 10-K were public by the first weekly date after the release (the 10-Ks accepted after the close of the
    release day count from the next trading day, that weekly date), so no Q4 print extends a vintage;
  - current-FY EPS: the midpoint of the latest earnings-per-share guidance range for the year ('eps_guides', GAAP, as each release
    states it), else the last full year's; a one-sided bound ('exceed $4 per share') and words keep the last numeric range;
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth as reported stands in (the UNP, OKE, WMB,
    EIX and PCG rule);
  - guided margin step: none (no margin guide); the fourth signal is the pre-tax margin change, the fifth EPS growth;
  - dividend: the latest declared quarterly rate (each release's statement row; the rates the Q4 2006 and Q4 2007 releases state).
The kind is DURABLE: no Sempra Energy 10-K or annual report of FY2006-FY2008 uses the word cyclical. No disruption theme in
taxonomy_eras.json is live for a utility holding company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses
events, a change of name and any other live theme until an encoding is decided. The subsidiaries' own securities are never priced; the
RBS Sempra Commodities joint venture (from 2008-04-01) and EnergySouth (from 2008-10-01) are in the figures as published.

From 2010 (retro/README.md, "SRE 2010-2013"): the company's adjusted EPS where a filing on the vintage's basis prints the year
excluding only its listed one-offs (the ACN rule: 2010 $3.93 and 2011 $4.47 from the Q4 2011 release, 2011 $4.36 and 2012 $4.35 from
the Q4 2012 release), GAAP otherwise; the 8-K of 2012-05-11 recasting the FY2011 10-K for the deferral method of accounting for
investment tax credits is a vintage of its own, GAAP on the new basis; the ranges excluding a listed one-off are the guides (GAAP ranges
in the quotes), and the 2010 range from the Q3 2010 release, stated 'excluding Sempra Commodities', is display only
('basis_statements', the D 2008 encoding); the prints' EPS (and the California utilities' earnings) at the company's adjusted figures
where a release states both quarters'; CLOUD (live 2012-10-30) out of scope, the watch list empty.

From 2014 (retro/README.md, "SRE 2014-2017"): the same EPS rule (2013 $4.18, 2014 $4.71, 2016 $5.05 and 2015 $5.17 at the company's
adjusted EPS), except FY2015 at GAAP $5.37 in the FY2015 vintage, as the Q4 2015 release's adjusted $5.21 also leaves out the LNG
liquefaction development expenses, business development costs that recur (the VMC reading); the 2015 ranges, stated without those
expenses, are display only from the Q4 2014 release ('basis_statements'), so FY14's $4.71 stands for FY2015E; the prints' EPS as reported
where a quarter's adjusted figure leaves them out (the 2015 quarters and Q1 2016); SDG&E's and SoCalGas's adjusted earnings where the
release prints either; ECOMMERCE, STREAMING and ENERGY_TRANSITION (from 2015) read on each vintage 10-K's words, all out of scope.

From 2018 (retro/README.md, "SRE 2018-2021"): the same EPS rule, the company's adjusted EPS in every vintage (2017 $5.42, 2018
$5.57, 2019 $6.78, 2020 $8.03; Sempra Energy's adjusted earnings keep the South American businesses' results until their 2020 sale);
the adjusted ranges are the guides while every excluded item is a listed one-off (the Q2 2019 range's exclusion of a potential wildfire
fund charge read as an assumption); from the Q1 2021 release the adjusted measures also leave out the foreign currency and inflation
effects and the unrealized commodity derivative marks, recurring marks, so the 2021 adjusted ranges are display only ('basis_statements')
and the GAAP ranges the same releases publish are the guides ('basis': 'GAAP'), and the 2021 prints' EPS is as reported; the 2018-2020
prints' EPS at the company's adjusted figures (a quarter whose reconciliation lists no item at its GAAP EPS); EV and CRYPTO read on each
vintage 10-K's words, out of scope. Oncor (from 2018-03-09, equity method), the South American businesses (discontinued from 2019, sold
2020), the 2018 equity and preferred issues, the IEnova exchange offer and the KKR minority sale are in the figures as published.

From 2022 (retro/README.md, "SRE 2022-2026"): GAAP diluted EPS for every year from 2021, as the company's adjusted measure keeps
leaving out the recurring marks; FY2021 is excluded as distorted by the AAPL FY2002 test ('eps_excluded', its days out of the window),
2022-2025 are kept; 2011-2020 keep the company's adjusted EPS (2020 $8.03 from the Q4 2020 release); each year's range is used as
published until that year's first basis statement, then the GAAP ranges ('basis': 'GAAP'); the two-for-one split effective 2023-08-22
(Yahoo's split date) is the 'splits' record of the Q2 2023 release: per-share facts published before it are divided by 2 and share counts
multiplied by 2, each by its own publication date (a vintage year by its source's), prices as traded; the legal name is Sempra from the
8-K of 2023-05-16 ('company_names'); the California utilities' earnings are Table D's 'Sempra California' row from the Q4 2023 release
(SDG&E plus SoCalGas, one segment); GENAI and GLP1 read on each vintage 10-K's words, out of scope.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted during the session; the two released on a Friday
(2008-05-02, 2009-07-31) date their own week and meet that day's close (the SCHW rule).

Output goes to staging/retrospective/SRE until the series is added to the archive (--out archive/retrospective/SRE).

Usage
  python3 retro/build_sre.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_sre.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_sre.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_sre.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_sre.py --weekly 2022-01-03 2026-12-11
  python3 retro/build_sre.py 2008-05-02
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SRE/<AS_OF>
"""
import argparse
import copy
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "SRE.json")
ENGINE = os.path.join(HERE, "templates", "sre_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SRE")
SYMBOL = "SRE"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"util": (-46, -19, 8, 31), "urev": (-58, -25, 9, 28), "revenue": (-57, -22, 14, 30),
                     "pt_margin": (-1060, -570, -80, 850), "eps": (-79, -32, 15, 34)}
RULE_T_KEYS = {"util": (1, False), "urev": (1, False), "revenue": (1, False), "pt_margin": (10, False), "eps": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "util_pct", "urev_pct", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m",
              "shares_note", "sales_note", "util_note", "urev_note", "margin_note", "eps_note", "div_note", "next_print", "source_title"}
RAW_KEYS = {"rev_m", "rev_prior_m", "urev_m", "urev_prior_m", "pti_m", "pti_prior_m", "util_m", "util_prior_m", "sdge_m", "socalgas_m",
            "eps_q", "eps_q_prior", "dil_sh_m", "dividend_q",
            # (SRE 2010-2013) the company's adjusted EPS, and the California utilities' adjusted earnings, where a release states both
            # quarters' figures excluding only listed one-offs (the ACN rule)
            "eps_adj", "eps_adj_prior", "util_adj_m", "util_adj_prior_m"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote"}
GUIDE_OPTIONAL = {"note",           # (SRE 2010-2013) the reading of a range given with an item excluded
                  "basis"}          # (SRE 2018-2021) 'GAAP': a GAAP range, the guide once a basis statement voids the year's adjusted range
# Yahoo's SRE series records one factor, the 2023-08-22 two-for-one split (the price as traded is Yahoo's close times the factors after
# AS_OF); the builder refuses a date on or after any factor that no 'splits' record encodes (SRE 2022-2026: the Q2 2023 release's record)
YAHOO_FACTORS = {"2023-08-22": 2.0}
SPLIT_KEYS = {"published", "effective", "ratio", "source", "quote", "note"}
NAME_KEYS = {"published", "name", "source", "note"}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars; EPS in dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k == "util":
        return pct(*r["utility_ni_m"])
    if k == "urev":
        assert [g + e for g, e in zip(r["gas_m"], r["electric_m"])] == r["utility_revenue_m"], (k, "gas plus electric")
        return pct(*r["utility_revenue_m"])
    if k == "eps":
        return pct(*r["eps"])
    (x0, x1), (s0, s1) = r["pti_m"], r["revenue_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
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
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) <= RAW_KEYS, (p["quarter"], sorted(set(r) - RAW_KEYS), "a raw field with no encoding yet")
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value|
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    assert ("eps_adj" in r) == ("eps_adj_prior" in r) and ("util_adj_m" in r) == ("util_adj_prior_m" in r), (p["quarter"], "both quarters")
    e1, e0 = r.get("eps_adj", r["eps_q"]), r.get("eps_adj_prior", r["eps_q_prior"])
    u1, u0 = r.get("util_adj_m", r["util_m"]), r.get("util_adj_prior_m", r["util_prior_m"])
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "util_pct": g(u0, u1), "urev_pct": g(r["urev_prior_m"], r["urev_m"]),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": e1, "eps_q_prior": e0, "eps_pct": g(e0, e1),
            "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (p[k] is not None and v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"0\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    assert not facts.get("distributions"), (as_of, "a distribution needs its encoding first")
    # (SRE 2022-2026) a split record in force on AS_OF must sit on a split date of the price data with its ratio; a factor of the price
    # data on or before AS_OF that no record encodes stops the build
    splits_in = [x for x in facts.get("splits", []) if x["effective"] <= as_of]
    for x in splits_in:
        assert set(x) == SPLIT_KEYS and x["published"] <= x["effective"] and yahoo.get(x["effective"]) == x["ratio"], \
            (as_of, "a split's fields, effective date and ratio must match the price data")
    unencoded = sorted(d for d in yahoo if d not in {x["effective"] for x in splits_in})
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    assert fx == math.prod(r for d, r in yahoo.items() if d > as_of), (as_of, "the price as traded is Yahoo's close times the later factors")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    facts = copy.deepcopy(facts)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:    # a print must match its raw figures (before any restatement)
        check_print(p)
    ratio = lambda pub: math.prod(x["ratio"] for x in splits_in if pub < x["effective"])
    split_text = "; ".join(f"the {x['ratio']:g}-for-1 split effective {x['effective']} ({x['source']})" for x in splits_in)
    basis_note = (f" (per-share figures in this text as published, before {split_text}; the model's per-share values are restated)")
    if splits_in:          # (SRE 2022-2026) every per-share fact on the AS_OF share basis, each by its own publication date
        pubs = lambda sid: facts["sources"][sid]["published"]
        for v in facts["history_vintages"]:
            v["eps_normalized"] = {y: e / ratio(pubs(v["eps_sources"][y])) for y, e in v["eps_normalized"].items()}
            v["diluted_shares_m"] = {y: n * ratio(pubs(v["shares_sources"][y])) for y, n in v["diluted_shares_m"].items()}
            if any(ratio(pubs(s_)) != 1 for s_ in v["eps_sources"].values()):
                v["normalization"] += "; per share figures published before " + split_text + " divided by its ratio"
        for p in facts["prints"]:
            r_ = ratio(p["published"])
            if r_ != 1:
                p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r_, p["eps_q_prior"] / r_, p["diluted_shares_m"] * r_
                p["eps_note"] += basis_note
        for g in facts["eps_guides"]:
            r_ = ratio(g["published"])
            if r_ != 1:
                g["eps_guide"] = [e / r_ for e in g["eps_guide"]]
                g["quote"] += basis_note
        for d in facts["dividends"]:
            r_ = ratio(d["published"])
            if r_ != 1:
                d["quarterly"] /= r_
                d["note"] += basis_note
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of and d not in {x["effective"] for x in splits_in}], \
            (as_of, "an unencoded split inside the P/E window")
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_OPTIONAL, (g["doc"], "a guide field with no encoding yet; decide one first")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    # (SRE 2022-2026) a name changed since the vintage applies from its publication until a vintage carries it (the D and WEC encoding)
    renames = [n for n in facts["company_names"] if n["published"] <= as_of]
    assert all(set(n) == NAME_KEYS for n in renames), "a company name field with no encoding yet"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # every Q4 release's year is in a 10-K public by the first weekly date after the release, so no Q4 print extends a vintage
    assert not [p for p in public if p.get("fy_actual")], (as_of, "a Q4 print's full-year actuals need their encoding first")
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the SRE builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["util_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest earnings-per-share guidance range for the year (midpoint), else the last full year's; words and
    # one-sided bounds published after it keep the range (shown in the note) ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # (SRE 2010-2013) a filing that states the year's range leaves a business's own results out ('basis_statements': Sempra
    # Commodities in 2010) makes the range display only, and the last full year's EPS stands (the D 2008 encoding)
    stated = [b for b in facts.get("basis_statements", []) if b["published"] <= as_of and b["fy"] == cur_fy]
    unused = egs[-1] if egs and stated else None
    gaap_used = None
    if unused:
        # (SRE 2018-2021) a GAAP range of the year stands once the adjusted range is voided (the PCG 2020, SYK and UNH rule)
        gaap = [g for g in egs if g.get("basis") == "GAAP"]
        egs = gaap
        if gaap:
            unused, gaap_used = None, stated[-1]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s EPS guidance ${money(lo)}-{money(hi)}, midpoint"
        eps_label = f"{fy_e}: EPS guide (GAAP, diluted), {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]] + ([gaap_used["source"]] if gaap_used else [])
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no EPS guide for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        guide_ids = []
        if unused:
            eps_label = (f"{fy_e}: no EPS guide on a usable basis (the {stated[-1]['doc']} states the year's range leaves "
                         f"{stated[-1]['what']} out), FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
            guide_ids = [unused["source"], stated[-1]["source"]]
    words = [w for w in facts["guide_words"] if w["published"] <= as_of and w["fy"] == cur_fy
             and (eg is None or w["published"] > eg["published"])]
    seg_r = [x for x in facts["segment_ranges"] if x["published"] <= as_of and x["fy"] == cur_fy]
    guide_ids += [w["source"] for w in words] + [x["source"] for x in seg_r]
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported); "
                  + (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" + (f" ({eg['note']})" if eg.get("note") else "")
                     if eg else
                     f"EPS guidance ${money(unused['eps_guide'][0])}-{money(unused['eps_guide'][1])} from the {unused['doc']}, display "
                     f"only: '{stated[-1]['quote']}' ({stated[-1]['source']}): {stated[-1]['note']}" if unused else "no EPS guide for the year")
                  + (f"; the year's adjusted range is display only from the {gaap_used['doc']}: '{gaap_used['quote']}' "
                     f"({gaap_used['source']}): {gaap_used['note']}" if gaap_used else "")
                  + "".join(f"; words, no field (the last numeric range stands): '{w['quote']}' ({w['source']})" for w in words)
                  + "".join(f"; a segment component, display only: '{x['quote']}' ({x['source']})" for x in seg_r))
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = h["prev_fy_pt_margin"]

    # ── dividend: the latest declared quarterly rate ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: SRE ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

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
    # the window: up to ten years, from the stock's first trading day (1998-06-29)
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a utility holding company on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (SRE 2014-2017) ECOMMERCE, STREAMING and ENERGY_TRANSITION join from 2015, each read on the vintage 10-K's own words (theme_reads)
    # (SRE 2018-2021) EV (from 2020-01-01) and CRYPTO (from 2020-10-21) likewise
    # (SRE 2022-2026) GENAI (from 2022-11-30) and GLP1 (from 2023-08-08) likewise
    order = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
    assert [k for _, k, _ in live] in [order[:n] for n in range(1, len(order) + 1)], \
        (as_of, "a live theme needs its scope reading for SRE first", live)
    assert len(live) <= 2 or all(k in h.get("theme_reads", {}) for _, k, _ in live if k != "OFFSHORE"), \
        (as_of, "a theme live from 2015 needs the vintage's reading")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for a utility holding company on this date; none has dated evidence"
    key_tail = ("SDG&E's and SoCalGas's rate-regulated earnings carry about half of it;\n"
                "  the bear needs the rate cases and the global businesses to give way.")
    why = h["why"]
    if "theme_reads" in h:   # (SRE 2014-2017) each live theme with its registered scope and the vintage 10-K's own words on it (the PCG wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        reads = "; ".join(f"{k}: {h['theme_reads'][k]}" for _, k, _ in live if k in h["theme_reads"])
        why += (f"; no disruption theme in the registry is live for a utility holding company on this date (of the live themes, {scopes}: "
                f"none names utilities; {reads}), so the watch list is empty")
        theme_summary = ("no theme in the registry is live for a utility holding company on this date (each live theme's scope names other "
                         "businesses, and the 10-K's words give none a reading for Sempra Energy); none has dated evidence")
    elif len(live) > 1:   # (SRE 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the UNH, CB, NEE, EIX and PCG
        # wording); no Sempra Energy 10-K or annual report of FY2009-FY2012 contains the word cloud (the generator asserts it)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a utility holding company on this date (of the live themes, {scopes}: "
                f"none names utilities, and {h['theme_quotes']['CLOUD_absent']}), so the watch list is empty")
        theme_summary = ("no theme in the registry is live for a utility holding company on this date (CLOUD and OFFSHORE are scoped to "
                         "other businesses); none has dated evidence")
    notes = []
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — no EPS guide for the year in scope: Sempra Energy guides EPS, not revenue or a margin")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # a Friday release accepted during the session dates its own week and meets that day's close (the SCHW rule)
        assert "before the open" in rt or ("during the session" in rt and dt.date.fromisoformat(as_of).weekday() == 4
                                           and as_of == max(d for d in days if dt.date.fromisoformat(d).isocalendar()[:2]
                                                            == dt.date.fromisoformat(as_of).isocalendar()[:2])), \
            (as_of, same_day[-1]["quarter"], "released on AS_OF, neither before the open nor on the week's last trading day")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = h["company"]
    if renames and renames[-1]["published"] > h["published"]:
        company = renames[-1]["name"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src, listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct",
                   "util_pct", "urev_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    activity = (f"Activity: {latest['sales_note']}; {latest['util_note']}; {latest['urev_note']}; {latest['margin_note']}; "
                f"{latest['div_note']}; EPS {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    bp_txt = f"{latest['ptm_bp']:+.0f}"
    if re.fullmatch(r"\+(19|20)\d\d", bp_txt) and bp_txt[1:] > as_of[:4]:     # +2095bp would read as a later year
        bp_txt = f"{latest['ptm_bp']:+,.0f}"
    franchise_q = (f"{latest['quarter'].split()[0]} Sempra Utilities earnings {latest['util_pct']:+.1f}%, pre-tax margin "
                   f"{latest['ptm']:.2f}% ({bp_txt}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_sre.py from retro/facts/SRE.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); utility holding company "
               "signals with Sempra Energy's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": {pit_risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
EXCHANGE        = {R(exchange)}   # display only; {listing[-1]["note"]}
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total (operating) revenues, USD bn, each year from the latest five-year summary that reports it
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pt_margin"]}   # {h["check_pretax_note"]} (no margin guide: no guided step)
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's Sempra Utilities net income growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # the latest quarter's weighted average shares ({latest["shares_note"]}), bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text} (consolidated), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SRE)")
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
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
