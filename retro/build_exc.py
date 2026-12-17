#!/usr/bin/env python3
"""
Build EXC retrospective models from the dated fact sheet (retro/facts/EXC.json).

Exelon Corporation, NYSE: EXC (CIK 1109357): a utility services holding company (Exelon Generation's nuclear, fossil and hydro fleet with
wholesale marketing and competitive retail sales; ComEd in northern Illinois; PECO in southeastern Pennsylvania), formed by the
2000-10-20 merger of Unicom (ComEd's parent) and PECO Energy, with PECO as the accounting acquirer: Exelon's 10-Ks tabulate PECO's
results as its own before the merger, and Yahoo's EXC series before 2000-10-20 is PECO's stock (one Exelon share per PECO share).
Its 10-K and 10-Q are combined filings with Generation, ComEd and PECO; only Exelon's consolidated figures and per-share data are read.
The AEP sibling for a utility holding company: the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, with Exelon's own signals and rule-T thresholds (retro/templates/exc_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's EXC series: the 2-for-1 split of 2004-05-06 precedes
     every fact a model reads as a per-share level and is encoded as a 'splits' record; the 1402:1000 factor of 2022-02-02 follows every
     built date and is undone, so the close is the price as traded; the builder refuses a date on or after any unencoded factor),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "EXC"; decided before any EXC model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it: the company's adjusted (non-GAAP)
    operating EPS also removes the recurring mark-to-market of economic hedging, the synthetic fuel investments' own earnings and the
    nuclear decommissioning trust funds' unrealized gains and losses (the NEE, AEP and D readings), so it is never used. FY2005 fails
    the AAPL FY2002 test (the impairment of ComEd's goodwill exceeds its income), so the history and the P/E window start with FY2006
    ('pe_window_start' 2006-01-01); FY2006-FY2008 pass both one-off tests;
  - a Q4 release comes about two weeks before its 10-K, so a Q4 print carries its year's GAAP EPS, revenue and shares ('fy_actual')
    from its release until the 10-K vintage (the ETR, AEP, WM, HON and UPS rule);
  - current-FY EPS: the midpoint of the latest GAAP EPS range for the year ('eps_guides' with basis GAAP: the releases and the Item 7.01
    8-Ks), else the last full year's GAAP EPS (the rollover rule); the adjusted (non-GAAP) operating ranges are display only (for 2009
    they are the only ranges any filing gives);
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth stands in (the UNP, OKE, WMB, EIX and AEP
    rule), from the release's own consolidating statements of operations;
  - guided margin step: none (no margin guide); the fifth signal is GAAP EPS growth (the NEE, SO, EIX and AEP set);
  - dividend: the latest declared quarterly rate x4 from the first filing that states it (the 10-Q, 8-K, release or 10-K).
The kind is DURABLE: no Exelon 10-K of FY2006-FY2012 uses the word cyclical. No disruption theme in taxonomy_eras.json is live for a
utility holding company in 2008-2013 (OFFSHORE is scoped to IT services; CLOUD, live from 2012-10-30, to on-premise IT, and no Exelon
10-K of FY2009-FY2012 contains the word cloud), so the builder refuses events, a change of name, a distribution and any other live
theme until an encoding is decided. The subsidiaries' own securities are never priced; their
consolidation is in as published. The pending NRG exchange offer (from 2008-10-19) never closed and is not encoded.

2010-2013 (retro/README.md, "EXC 2010-2013"): four more vintages (the FY2009-FY2012 10-Ks; a year from 2006 that Item 6 no longer prints
is carried from the latest earlier vintage, 'carried_from'), GAAP every year (FY09 $4.09, FY10 $3.87, FY11 $3.75, FY12 $1.42), each kept
by the one-off tests on its Q4 release's listed items, the purchase accounting's amortization of the acquired Constellation commodity
contract intangibles read as recurring (acquired intangibles); no filing of 2010-2013 gives a GAAP EPS range, so the last full year's
GAAP EPS stands on every date (the adjusted ranges display only); Constellation Energy, BGE included, is in the figures from its
2012-03-12 merger as published (a BGE column in the releases' consolidating statements; the deliveries signal stays ComEd and PECO);
the dividend $0.31 a quarter from the Q1 2013 10-Q.

2018-2021 (retro/README.md, "EXC 2018-2021"): four more vintages (the FY2017-FY2020 10-Ks, the ten fiscal years to the latest one; the
FY2020 10-K has no Item 6, so its statement of operations' three years, the rest carried), GAAP every year (FY17 $3.97, FY18 $2.07, FY19
$3.01, FY20 $2.01), each kept by the one-off tests on its Q4 release's listed items (from the Q4 2019 release read from the
reconciliation by business unit), FY2016 still excluded; no filing gives a GAAP EPS range, so the last full year's GAAP EPS stands on
every date (the adjusted ranges display only); ComEd's deliveries are not reported in the Q4 2018 to Q3 2019 releases (revenue only), so
the deliveries signal is n/r there and scores BASE (the engine is None-tolerant); Nasdaq from 2019-09-25 (the 8-K of 2019-09-13); EV and
CRYPTO read on each 10-K's words, out of scope; the planned separation of Generation (the 8-K of 2021-02-24) is text only while pending.

2022-2026 (retro/README.md, "EXC 2022-2026"): the Constellation distribution (one share for every three, 2022-02-01; Yahoo's 1402:1000
factor of 2022-02-02) is a 'distributions' record, prices as traded, the exc2 engine (a wording copy) from it; the FY2021 10-K (no Q4 2021
release) is the FY2021 vintage, with Generation, and the Q4 2021 print (the year less the nine months); the 8-K of 2022-06-30 recasts
2019-2021 without Generation (a vintage of its own); the releases from Q1 2022 print continuing operations, so the nuclear signal is n/r
(the diluted shares from the same day's 10-Q, a Q4's from the 10-K); GAAP EPS from continuing operations while a year's reconciliation
lists the recurring hedge marks (2021-2023), the company's adjusted EPS for 2024-2025 (one-offs only) and the 2024-2026 adjusted ranges
as the guide ('adjusted_oneoff'); a print's EPS is the adjusted figure where both quarters list only one-offs (from Q1 2025); GENAI and
GLP1 read on each 10-K's words, out of scope.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open; the four released on a Friday
(2007-10-26, 2008-10-24, 2009-07-24, 2009-10-23) date their own week (the ACN Good Friday and AVGO rule).

Output goes to staging/retrospective/EXC until the series is added to the archive (--out archive/retrospective/EXC).

Usage
  python3 retro/build_exc.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_exc.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_exc.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_exc.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_exc.py --weekly 2022-01-03 2026-12-11
  python3 retro/build_exc.py 2008-01-24
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/EXC/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "EXC.json")
ENGINE = os.path.join(HERE, "templates", "exc_engine.py.tmpl")
ENGINE2 = os.path.join(HERE, "templates", "exc2_engine.py.tmpl")   # (EXC 2022-2026) the wording copy after the 2022-02-01 distribution
ENCODED_DISTRIBUTIONS = {"2022-02-02"}   # (EXC 2022-2026) Yahoo's 1402:1000 factor: the Constellation distribution
OUT = os.path.join(ROOT, "staging", "retrospective", "EXC")
SYMBOL = "EXC"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"nuclear": (-3, -1, 1, 16), "deliveries": (-5, -2, 2, 5), "revenue": (-15, -7, 2, 9),
                     "op_margin": (-1380, -740, -100, 890), "eps": (-116, -50, 16, 105)}
RULE_T_KEYS = {"nuclear": (1, False), "deliveries": (1, False), "revenue": (1, False), "op_margin": (10, False), "eps": (1, False)}
RULE_T_YEARS = ["2002", "2003", "2004", "2005", "2006"]   # the combined company's full years (from 2001) in the filings of 2008-01-04
FIRST_PER_SHARE = "2004-05-06"     # the 2-for-1 split: every per-share fact a model reads as a level is published on or after it
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "opm",
              "opm_bp", "nuc_pct", "dlv_pct", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "sales_note", "nuc_note",
              "dlv_note", "eps_note", "next_print", "source_title", "fy_actual",
              "shares_note", "shares_later",   # (EXC 2014-2017) a release with no share count (Q1 2016): the 10-Q's from its own date
              "eps_basis"}   # (EXC 2022-2026) 'adjusted': both quarters' adjustments are listed one-offs, so the company's figures
RAW_KEYS = {"rev_m", "rev_prior_m", "oi_m", "oi_prior_m", "nuc_gwh", "nuc_prior_gwh", "comed_gwh", "comed_prior_gwh", "peco_gwh",
            "peco_prior_gwh", "eps_q", "eps_q_prior", "eps_adj_q", "eps_adj_q_prior", "dil_sh_m"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "sales_growth", "normalization_note",
            "rows"}
FYA_OPTIONAL = {"excluded"}   # (EXC 2014-2017) a year excluded as distorted (the AAPL FY2002 test): the latest year, then a gap
GUIDE_KEYS = {"fy", "published", "source", "doc", "basis", "eps_guide", "quote", "adjusted_shown", "adjusted_quote",
              "gaap_quote"}   # (EXC 2022-2026) basis 'adjusted_oneoff': the company's range excluding only one-offs, the field


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars or GWh; EPS in dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k == "op_margin":
        (x0, x1), (s0, s1) = r["oi_m"], r["revenue_m"]
        return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)
    return pct(*r[{"nuclear": "gwh", "deliveries": "gwh", "revenue": "revenue_m", "eps": "eps"}[k]])


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        assert list(rt[k]["values"]) == RULE_T_YEARS, (k, "rule T's years")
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


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value|
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]), "opm": mg(r["oi_m"], r["rev_m"]),
            "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "nuc_pct": (None if r["nuc_gwh"] is None else       # (EXC 2022-2026) Generation distributed: n/r
                        g1(r["nuc_prior_gwh"], r["nuc_gwh"])),
            "dlv_pct": (None if r["comed_gwh"] is None else       # (EXC 2018-2021) ComEd's deliveries not reported: n/r
                        g1(r["comed_prior_gwh"] + r["peco_prior_gwh"], r["comed_gwh"] + r["peco_gwh"])),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g1(r["eps_q_prior"], r["eps_q"]),
            **({"eps_q": r["eps_adj_q"], "eps_q_prior": r["eps_adj_q_prior"], "eps_pct": g1(r["eps_adj_q_prior"], r["eps_adj_q"])}
               if p.get("eps_basis") == "adjusted" else {}),
            "diluted_shares_m": r["dil_sh_m"]}
    assert (r["comed_gwh"] is None) == (r["comed_prior_gwh"] is None), (p["quarter"], "ComEd's deliveries, both quarters or neither")
    assert (r["nuc_gwh"] is None) == (r["nuc_prior_gwh"] is None), (p["quarter"], "nuclear supply, both quarters or neither")
    assert p.get("eps_basis") in (None, "adjusted"), (p["quarter"], "eps_basis")
    for k, v in want.items():
        assert p[k] == v or (v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        assert p["q"] == 4 and FYA_KEYS <= set(p["fy_actual"]) <= FYA_KEYS | FYA_OPTIONAL and p["fy_actual"]["fy"] == p["fy"], \
            (p["quarter"], "fy_actual")
    if "shares_later" in p:
        # (EXC 2022-2026) the same day's 10-Q (accepted during the session) counts from the release's own date
        assert set(p["shares_later"]) == {"published", "source", "dil_sh_m", "note", "row"} and p["shares_later"]["published"] >= \
            p["published"] and "shares_note" in p, (p["quarter"], "shares_later")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"0\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0)."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def basis_2226(facts, as_of):
    """(EXC 2022-2026) the guides' basis in the words public on AS_OF (the latest dated entry); before the FY2021 10-K, the 2008 text."""
    t = [x["text"] for x in facts["eps_guide_basis_2226"] if x["published"] <= as_of]
    return t[-1] if t else facts["eps_guide_basis"]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    # a split record must sit on a split date of the price data with its ratio, and every factor of the price data on or before AS_OF
    # needs one; the factors after AS_OF are undone (the close times them is the price as traded)
    encoded = {x["effective"]: x["ratio"] for x in facts["splits"] if x["published"] <= as_of}
    assert all(yahoo.get(d) == r_ for d, r_ in encoded.items()), "a split record must match the price data's date and ratio"
    dists = [x for x in facts.get("distributions", []) if x["effective"] <= as_of]
    assert {x["effective"] for x in dists} <= ENCODED_DISTRIBUTIONS, (as_of, "a distribution with no encoding")
    if [d for d in yahoo if d <= as_of and d not in encoded and d not in {x["effective"] for x in dists}]:
        sys.exit(f"{as_of}: Yahoo's factor of {min(d for d in yahoo if d <= as_of and d not in encoded)} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: as traded on AS_OF's basis
    # (EXC 2022-2026) a distribution (Constellation, one share for every three Exelon shares) is not a split: Yahoo books it as a 1402:1000
    # split on 2022-02-02, so from that date its factor is undone for the days before it and every price stays as traded (the SO, OKE,
    # HON, WMB, IBM and DTE 'distributions' rule); per-share facts are not restated, and the history keeps Generation until a filing
    # restates it
    for x in dists:
        assert x["kind"] == "spin-off" and round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "Yahoo's factor")
        assert facts["sources"][x["source"]]["published"] <= x["effective"], (x["effective"], "a distribution before its filing")
        assert facts["sources"][x["completed_source"]]["published"] <= x["effective"], (x["effective"], "its completion")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    if dists:
        global _ENGINE2
        if "_ENGINE2" not in globals():
            with open(ENGINE2, encoding="utf-8") as fh:
                _ENGINE2 = fh.read()
        engine = _ENGINE2
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS and g["basis"] in ("GAAP", "adjusted", "adjusted_oneoff") and 0 < g["eps_guide"][0] <= g["eps_guide"][1], \
            (g["doc"], "a guide field with no encoding yet")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    per_share = ([v["published"] for v in vintages] + [p["published"] for p in public]
                 + [g["published"] for g in facts["eps_guides"] if g["published"] <= as_of]
                 + [d["published"] for d in facts["dividends"] if d["published"] <= as_of])
    assert min(per_share) >= FIRST_PER_SHARE, (as_of, "a per-share fact before the 2004 split needs the split applied first")
    h = copy.deepcopy(vintages[-1])
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage, the ten fiscal years to
    # the latest one (the ETR, AEP, HON, UPS and WM rule); the vintage's margins, tax rate and cash flow stay the 10-K's
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            ex = {y: a["excluded"]} if "excluded" in a else {}      # (EXC 2014-2017) a distorted year: in place, then a gap
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], y: a["eps_normalized"]}),
                     eps_excluded=keep({**h.get("eps_excluded", {}), **ex}),
                     eps_gaap=keep({**h["eps_gaap"], y: a["eps_gaap"]}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}', prev_fy_sales_growth=a["sales_growth"],
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the EXC builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["nuc_pct"], public[i - 1]["quarter"])
    # (EXC 2014-2017) a year excluded as distorted stays in place in the reported years (the latest year, then a gap): it leaves the EPS
    # history and its own days leave the P/E window (the NKE FY2018, MU, NEM, D and AEP rule); its revenue and shares stay
    excluded = {int(k): t for k, t in h.get("eps_excluded", {}).items()}
    assert all(str(y) in h["eps_normalized"] for y in excluded), (as_of, "an excluded year stays in place in the reported years")
    gaps = set(excluded)
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if int(k) not in gaps}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"
    sales_b, sales_pct, opm, opm_bp = latest["sales_b"], latest["sales_pct"], latest["opm"], latest["opm_bp"]
    dil_sh, dil_note = latest["diluted_shares_m"], "the release's diluted share count for the quarter, bn"
    if "shares_note" in latest and "shares_later" not in latest:   # (EXC 2022-2026) the Q4 2021 print: the 10-K's year
        dil_note = latest["shares_note"] + ", bn"
    elif "shares_note" in latest:                 # (EXC 2014-2017) the Q1 2016 release prints none: carried, then the 10-Q's
        sl = latest["shares_later"]
        dil_sh, dil_note = ((sl["dil_sh_m"], f"{sl['note']}, from {sl['published']}, bn") if sl["published"] <= as_of else
                            (dil_sh, latest["shares_note"] + ", bn"))

    # ── current-FY EPS: the latest GAAP EPS range for the year (midpoint), else the last full year's GAAP EPS; the adjusted (non-GAAP)
    # operating ranges remove recurring items and are display only ──
    gs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # (EXC 2022-2026) 'adjusted_oneoff': the company's adjusted (non-GAAP) operating range for a year whose measure excludes only listed
    # one-offs (2024-2026, each introduced with 'no adjustments between projected GAAP earnings and' it): the field, the ACN rule
    gaap = [g for g in gs if g["basis"] in ("GAAP", "adjusted_oneoff")]
    adj = [g for g in gs if g["basis"] == "adjusted"]
    shown = ""
    if gaap:
        eg = gaap[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = (f"the {eg['doc']}'s GAAP EPS range ${money(lo)}-{money(hi)}, midpoint" if eg["basis"] == "GAAP" else
               f"the {eg['doc']}'s adjusted (non-GAAP) operating EPS range ${money(lo)}-{money(hi)}, which excludes only listed one-offs, "
               "midpoint")
        eps_label = f"{fy_e}: {'GAAP ' if eg['basis'] == 'GAAP' else ''}EPS guide, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]]
        if "adjusted_shown" in eg:
            shown = (f"; its adjusted (non-GAAP) operating range ${money(eg['adjusted_shown'][0])}-{money(eg['adjusted_shown'][1])} "
                     f"('{eg['adjusted_quote']}') is display only")
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no GAAP EPS guide for the year in scope, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands"
        if last_fy >= 2024:                        # (EXC 2022-2026) a year at the company's adjusted figure (the ACN rule)
            eps_label = eps_label.replace("'s GAAP $", "'s $")
        later_ex = sorted(y for y in gaps if y > last_fy)
        if later_ex:                               # (EXC 2014-2017) the year after the standing one is excluded as distorted
            eps_label += f" ({', '.join(f'FY{y % 100:02d}' for y in later_ex)} excluded as distorted, the AAPL FY2002 test)"
        guide_ids = []
    if not gaap and adj:
        ag = adj[-1]
        shown = (f"; the {ag['doc']}'s adjusted (non-GAAP) operating range ${money(ag['eps_guide'][0])}-{money(ag['eps_guide'][1])}, "
                 f"'{ag['quote']}', is display only: it removes recurring items and no filing gives a GAAP range for the year")
        guide_ids.append(ag["source"])
    fwd = [sales_pct] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide, {latest['quarter']} revenue growth (the release's statements)",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); "
                  + (f"GAAP EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" if eg else "no GAAP EPS guide for the year")
                  + shown + f" ({facts['eps_guide_basis'] if as_of < '2022-01-01' else basis_2226(facts, as_of)})")
    if eg and eg["basis"] == "adjusted_oneoff":    # (EXC 2022-2026)
        guide_text = guide_text.replace(f"GAAP EPS ${money(eps_now)} from", f"EPS ${money(eps_now)} (adjusted, one-offs only) from")
        if eg.get("gaap_quote"):
            guide_text += f"; '{eg['gaap_quote']}'"
    elif eg is None and adj and adj[-1]["basis"] == "adjusted_oneoff":
        raise AssertionError((as_of, "an adjusted_oneoff guide outside the field"))
    margin_guided = False
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared quarterly rate, from the first filing that states it, else the vintage's ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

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
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) not in gaps]
    assert window[0] >= FIRST_PER_SHARE, (as_of, "the window's days are after the 2004 split")
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
    window_label += "".join(f" ex-FY{y % 100:02d}" for y in sorted(gaps) if window[0][:4] <= str(y) <= as_of[:4])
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

    # ── era-dependent text: no disruption theme in the registry is live for a utility holding company on these dates ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (EXC 2010-2013) CLOUD, live from 2012-10-30, is scoped to on-premise IT: read as out of scope, as no Exelon 10-K of FY2009-FY2012
    # contains the word cloud (the vintage's 'theme_note'); any later theme needs its reading first
    later_live = [k for _, k, _ in live if k not in ("OFFSHORE", "CLOUD")]
    assert [k for _, k, _ in live][:2] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"]), (as_of, live)
    assert len(live) == 1 or h.get("theme_note"), (as_of, "the vintage needs its reading of the live themes' words")
    # (EXC 2014-2017) a theme live after CLOUD is read on the vintage's own words ('theme_reads'); the builder refuses one without, and
    # refuses any theme past ENERGY_TRANSITION until its reading is decided
    # (EXC 2018-2021) EV (live 2020-01-01) and CRYPTO (live 2020-10-21) are read the same way, each out of scope on the 10-Ks' words
    # (EXC 2022-2026) GENAI (live 2022-11-30) and GLP1 (live 2023-08-08) are read the same way, each out of scope on the 10-Ks' words
    assert not later_live or (set(later_live) <= set(h.get("theme_reads", {}))
                              and set(later_live) <= {"ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}), \
        (as_of, "a live theme needs its reading", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for a utility holding company on this date; none has dated evidence"
    key_tail = ("Generation's nuclear fleet carries most of the earnings; ComEd\n"
                "  and PECO the rest; the bear needs power prices and the fleet to give way.")
    why = h["why"] + (f"; no disruption theme in the registry is live for a utility holding company on this date (OFFSHORE is scoped to "
                      f"'{live[0][2]}'), so the watch list is empty" if len(live) == 1 else
                      "; no disruption theme in the registry covers a utility holding company on this date: "
                      + "; ".join(f"{k} (live from {d}) is scoped to '{sc}'" for d, k, sc in live)
                      + f"; {h['theme_note']}, so the watch list is empty")
    if h.get("theme_reads"):
        # (EXC 2014-2017) each live theme's reading on the vintage's own 10-K; ENERGY_TRANSITION, scoped to oil, gas and coal reserves and
        # refining, is in scope while the vintage says Generation holds its Upstream natural gas and oil properties (the FY2014 and FY2015
        # 10-Ks), with the 10-K's climate policy words: on the watch list, company-acknowledged, no market read, no factor pair, text only
        # (the SO, NEE, D and AEP encoding); the FY2016 10-K says they were sold, so out of scope
        rd = h["theme_reads"]
        k10 = vintages[-1]["fy_label"].replace("FY", "FY20")    # the 10-K in force (a Q4 print's extension relabels the history)
        why = h["why"] + "; the live themes read on the " + k10 + " 10-K's own words: " + "; ".join(
            f"{k} (live from {d}): {rd[k]}" for d, k, _ in live)
        if "ENERGY_TRANSITION" in later_live and h.get("reserves_quote"):
            assert rd["ENERGY_TRANSITION"].startswith("in scope") and h.get("transition_quote"), (as_of, "the watch list's own words")
            val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
            stage = "transition"
            watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Exelon's own {k10} 10-K says '{h['reserves_quote']}' and, of climate "
                                 f"policy, '{h['transition_quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. "
                                 "Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated evidence shows the market pricing "
                                 "decarbonisation of Generation's Upstream gas and oil reserves specifically.")}]
            sig_name = "Energy transition: Generation's Upstream gas and oil reserves"
            trigger = "Decarbonisation strands the Upstream reserves (a small part of Generation)"
            theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
            why += "; ENERGY_TRANSITION goes on the watch list, company-acknowledged, with no dated evidence that the market prices it for Exelon"
        elif "ENERGY_TRANSITION" in later_live:
            why += "; no live theme is in scope, so the watch list is empty"
        else:
            why += "; no live theme's scope names a utility holding company, so the watch list is empty"
    # (EXC 2018-2021) a separation announced and not completed by AS_OF is text only, in no figure (the pending-deal rule)
    # (EXC 2022-2026) the separation, once distributed, is the distribution record's text (its business and kind replace the vintage's
    # until a vintage published after the distribution)
    pending = [x for x in facts.get("pending_deals", []) if x["published"] <= as_of and not dists]
    assert all(set(x) == {"published", "source", "kind", "note"} and x["kind"] == "separation" for x in pending), (as_of, "pending_deals")
    assert not [x for x in facts.get("pending_deals", []) if x.get("completed", "9") <= as_of], (as_of, "a completed deal needs its encoding")
    for x in pending:
        why += "; " + x["note"]
    for x in dists:
        why += f"; (distribution) {x['note']}; {x['completed_note']}"
        if h["published"] < x["effective"]:
            h["business_line"], h["kind_text"] = x["business_line_after"], x["kind_text_after"]
        key_tail = ("ComEd, PECO, BGE and PHI's rate base carries the earnings since the\n"
                    "  2022-02-01 distribution; the bear needs rate cases and costs to give way.")
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — GAAP EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — no GAAP EPS guide for the year in scope; no revenue or margin guide in numbers")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # (EXC 2022-2026) a filing accepted during the session (the FY2021 10-K on Friday 2022-02-25) is public before that day's close
        # and dates its own week (the SCHW and LYB rule)
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF after the close")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day of the {same_day[-1]['quarter']} print, public during the session)")

    company = h["company"]
    split_ids = [x["source"] for x in facts["splits"] if x["published"] <= as_of]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]] + split_ids + [x["source"] for x in pending]
           + ([latest["shares_later"]["source"]] if latest.get("shares_later", {}).get("published", "9") <= as_of else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {"quarter": latest["quarter"], "release": latest["release"], "sales_b": sales_b, "sales_pct": sales_pct,
              "opm": opm, "opm_bp": opm_bp, "eps_q": latest["eps_q"], "eps_q_prior": latest["eps_q_prior"],
              "eps_pct": latest["eps_pct"], "nuc_pct": latest["nuc_pct"], "dlv_pct": latest["dlv_pct"]}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    activity = (f"Activity: {latest['sales_note']}; {latest['nuc_note']}; {latest['dlv_note']}; EPS {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    dlv_txt = "n/r" if latest["dlv_pct"] is None else f"{latest['dlv_pct']:+.1f}%"   # (EXC 2018-2021) n/r: ComEd's not reported
    nuc_txt = "n/r" if latest["nuc_pct"] is None else f"{latest['nuc_pct']:+.1f}%"   # (EXC 2022-2026) n/r: Generation distributed
    franchise_q = (f"{latest['quarter'].split()[0]} nuclear output {nuc_txt}, retail deliveries {dlv_txt}, "
                   f"operating margin {opm:.2f}% ({opm_bp:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    split_note = "; ".join(f"the {x['ratio']:g}-for-1 split effective {x['effective']} precedes the window (every per-share fact read "
                           "is from a later filing)" for x in facts["splits"] if x["published"] <= as_of)
    R = repr
    # (EXC 2022-2026) the exc2 engine's EPS label for the latest print (GAAP, or the company's adjusted figure where both quarters'
    # adjustments are listed one-offs)
    eps_q_line = ("" if not dists else
                  f"EPS_Q_LABEL   = {R('adjusted (non-GAAP) operating EPS' if latest.get('eps_basis') == 'adjusted' else 'GAAP EPS')}\n")
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_exc.py from retro/facts/EXC.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); utility holding company signals "
               "with Exelon's rule-T thresholds")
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
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF; {split_note}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{("; " + "; ".join(f"FY{y % 100:02d} {t}" for y, t in sorted(excluded.items()))) if excluded else ""}
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}
{eps_q_line}
# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's nuclear output growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(dil_sh / 1000, 4))}   # {dil_note}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/EXC)")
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
