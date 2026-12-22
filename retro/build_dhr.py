#!/usr/bin/env python3
"""
Build DHR retrospective models from the dated fact sheet (retro/facts/DHR.json).

Danaher Corporation, NYSE: DHR (CIK 313616), a diversified manufacturer that grows by acquisition, reporting Professional
Instrumentation, Medical Technologies, Industrial Technologies and Tools & Components. The TMO sibling (build_tmo.py's 2008-2009
machinery: the same frozen rules of retro method r2, the same weekly dates and market statistics), with Danaher's own signals and rule-T
thresholds (retro/templates/dhr_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage and prints whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis: Yahoo's series is split-adjusted
     to today's shares, so it is multiplied by the factors after AS_OF (the 2010-06-14 two-for-one split and the 2016-07-05 Fortive and
     2023-10-02 Veralto distribution factors, which follow every 2008-2009 date and are undone: the price as traded); the 1998-06-01 and
     2004-05-21 two-for-one splits fall inside the window and are the fact sheet's split records (on_basis halves the per-share facts
     published before each); the builder refuses a date on or after 2010-06-14 until the later factors are encoded,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "DHR"; decided before any DHR model was built or scored):
  - EPS: diluted EPS (from continuing operations once a business is discontinued; 2002 before the accounting change and the tax
    reserve reduction of a previously discontinued operation, the company's own Item 6 line), each year from the latest filing that
    reports it, at the company's adjusted diluted EPS where a filing on the vintage's basis prints the year excluding only the items
    it lists as one-offs (the ACN rule: FY2006 $3.24, then $3.20 from continuing operations; FY2007 $3.83; FY2008 $4.23), GAAP otherwise;
    no year meets the AAPL FY2002 test or its mirror, so the history is the ten fiscal years to the latest one;
  - current-FY EPS: no filing guides EPS, so the last full year's EPS stands (the rollover rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's core revenue growth as the release states it;
  - guided margin step: none (no margin guide in any filing of the range);
  - dividend: the vintage's dividends per share (Item 6; no release states a rate).
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule), and a year the release restates
on the vintage's basis (FY2006's adjusted EPS from continuing operations, the Q4 2007 release) replaces the vintage's figure from then.
The 8-K of 2007-10-31 recasting the FY2006 10-K's statements for the power quality sale is a vintage of its own (the MSFT recast rule).
The kind is CYCLICAL (each 10-K's risk factor 'Cyclical economic conditions have affected and may continue to adversely affect our
financial condition and results of operations.'; label only). No disruption theme in taxonomy_eras.json is live for a diversified
manufacturer in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events and any other live theme until an
encoding is decided.

2010-2013 (retro/README.md, "DHR 2010-2013"): the 2010-06-14 two-for-one split is the third split record (on_basis halves the
per-share facts published before it, prints, Q4 full years and guides included; the builder refuses a date on or after the 2016-07-05
factor until it is encoded); five more vintages (the FY2009-FY2012 10-Ks and the 8-K of 2011-04-21 recasting the FY2010 10-K's Item 8 for
the Pacific Scientific Aerospace business, a vintage of its own); a Q4 print's full year carries its own basis (adjusted or GAAP,
fy_actual.basis) and the label of what it restates (restates_label); from the Q4 2011 release the releases state the fiscal year's EPS
range, so current-FY EPS is the latest range's midpoint (guides: GAAP for FY2012, the company's adjusted range for FY2013, which
excludes only the Apex gain and the retroactive tax items it lists; the ACN rule), else the last full year's EPS; no revenue or margin
guide in any filing, so BASE stays the latest quarter's core growth; from CLOUD's 2012-10-30 the 'why' quotes every live theme's scope
and the vintage's own cloud reading (no Danaher 10-K names cloud computing).

2014-2017 (retro/README.md, "DHR 2014-2017"): the Fortive spin-off (one Fortive share for every two Danaher shares, 2016-07-02) is
the 'distributions' record: Yahoo books it as a 1319:1000 split on 2016-07-05, so from that date its factor is undone for the days before
it and every price stays as traded (the SO, OKE, HON, WMB, IBM and DTE rule); per-share facts are not restated, and the history keeps
Fortive until a filing restates it; the builder refuses a date on or after the 2023-10-02 factor until it is encoded. Five more vintages
(the FY2013-FY2016 10-Ks and the 8-K of 2015-11-24 recasting the FY2014 10-K for the Communications business); from the 2015 guidance
the company's adjusted EPS also removes the amortization of acquisition-related intangible assets, which recurs, so each guide is the
GAAP range of the release's forecast table (adj_range shown only) and the history GAAP from continuing operations from 2015; the Q4 2013
and Q4 2014 releases' fiscal-year core revenue growth ranges are BASE's fiscal-year revenue guide (rev_guides); from ECOMMERCE's
2015-01-01 each vintage's own 10-K words are read for every live theme (theme_reads).

2018-2021 (retro/README.md, "DHR 2018-2021"): four more vintages (the FY2017-FY2020 10-Ks; the FY2020 10-K has no Item 6, so its
statements' three years); Envista (the Dental business) is split off by an exchange offer in 2019 and discontinued from the Q4 2019
release, Cytiva in the figures from 2020-03-31, as published; the 8-K of 2020-04-13 withdraws the 2020 guidance (withdrawals: every
earlier EPS and revenue guide of the year void from that date), and no filing states an EPS range again to 2021-12-31, so the last full
year's EPS stands; a quarter's core growth guide (the next quarter's range, or an estimate for the quarter just ended: the TMO and AMD
rule) is BASE's first input (q_rev_guides); EV (2020-01-01) and CRYPTO (2020-10-21) are read on each vintage's own 10-K like the
other live themes.

2022-2026 (retro/README.md, "DHR 2022-2026"): five more vintages (the FY2021-FY2025 10-Ks, Item 6 reserved, so three statement years
each, the rest carried); the Veralto spin-off (one Veralto share for every three Danaher shares, 2023-09-30) is the second
'distributions' record: Yahoo books it as a 1128:1000 split on 2023-10-02, undone for the days before it (prices as traded); Veralto is
discontinued from the Q4 2023 release; no GAAP EPS range is filed, and from the Q1 2025 release the year's adjusted EPS range (which also
removes amortization) is shown only (adj_only_guides), so the last full year's GAAP EPS stands; GENAI (2022-11-30) and GLP1 (2023-08-08)
are read on each vintage's own 10-K like the other live themes.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it (each release's date is the day it became public before the open: an 8-K accepted after the close
counts from the next trading day).

Output goes to staging/retrospective/DHR until the series is added to the archive (--out archive/retrospective/DHR).

Usage
  python3 retro/build_dhr.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_dhr.py 2008-01-25
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/DHR/<AS_OF>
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "DHR.json")
ENGINE = os.path.join(HERE, "templates", "dhr_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "DHR")
SYMBOL = "DHR"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"organic": (-2, 2, 6, 9), "eps": (-44, -10, 24, 39), "sales": (-16, 0, 16, 30),
                     "op_margin": (-290, -130, 20, 210), "net_margin": (-220, -90, 40, 190)}
RULE_T_KEYS = {"organic": (1, False), "eps": (1, False), "sales": (1, False), "op_margin": (10, False), "net_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "organic_pct",
              "opm", "opm_bp", "nm", "nm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "rows", "next_print",
              "organic_note", "note", "fy_actual"}
LATER_FACTORS = {"2010-06-14": 2.0, "2016-07-05": 1.319, "2023-10-02": 1.128}   # Yahoo's factors after 2009: a split, two distributions
ENCODED_DISTS = {"2016-07-05", "2023-10-02"}    # (DHR 2014-2017) Yahoo factors encoded as distributions: the Fortive spin-off
# (DHR 2022-2026) and the Veralto spin-off
REV_GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "core_range", "note"}   # (DHR 2014-2017) a fiscal-year core growth range
Q_REV_GUIDE_KEYS = {"quarter", "fy", "q", "published", "source", "doc", "quote", "core_range", "note"}   # (DHR 2018-2021) a quarter's
# core growth range: the next quarter's, or an estimate for the quarter just ended (the TMO and AMD rule), read ahead of the fiscal year's
WITHDRAWAL_KEYS = {"fy", "published", "source", "quote", "note"}   # (DHR 2018-2021) a filing that withdraws the year's guidance
ADJ_ONLY_KEYS = {"fy", "published", "source", "doc", "quote", "adj_range", "adj_why"}   # (DHR 2022-2026) an adjusted-only EPS range
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "basis", "gaap_range", "gaap_row", "q_eps_note", "note",
              "adj_range", "adj_row", "adj_why"}   # (DHR 2014-2017) the adjusted range, which also removes amortization, shown only   # (DHR
# 2010-2013) a fiscal-year EPS range, GAAP or the company's adjusted range (one-offs out), with the GAAP range and the quarter's range shown


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "organic":
        return r["organic_pct"]
    if k == "eps":
        e0, e1 = r["eps"]
        return round((e1 / e0 - 1) * 100 + 0.0, 2)
    if k == "sales":
        a0, a1 = r["revenues_k"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    (o0, o1), (a0, a1) = r["num_k"], r["revenues_k"]
    assert r["margin_pct"] == [round(o0 / a0 * 100, 2), round(o1 / a1 * 100, 2)], (k, r)
    m0, m1 = r["margin_pct"]
    return round((m1 - m0) * 100 + 0.0, 1)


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
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    m, m0 = round(r["oi_k"] / r["rev_k"] * 100, 2), round(r["oi_prior_k"] / r["rev_prior_k"] * 100, 2)
    t, t0 = round(r["ni_k"] / r["rev_k"] * 100, 2), round(r["ni_prior_k"] / r["rev_prior_k"] * 100, 2)
    want = {"sales_b": round(r["rev_k"] / 1e6, 4), "sales_pct": round((r["rev_k"] / r["rev_prior_k"] - 1) * 100 + 0.0, 1),
            "organic_pct": r["core_stated"], "opm": m, "opm_bp": round((m - m0) * 100, 1), "nm": t, "nm_bp": round((t - t0) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
            "eps_pct": round((r["eps_q"] / r["eps_q_prior"] - 1) * 100 + 0.0, 1), "diluted_shares_m": round(r["dil_sh_k"] / 1000, 3)}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    # every factor Yahoo records from 1997 to AS_OF is a split record with its ratio (the 1998 and 2004 two-for-one splits); every
    # factor after AS_OF is one of the later factors this builder undoes, and a date on or after one of them is refused
    encoded = {s["effective"]: s["ratio"] for s in facts["splits"] if s["effective"] <= as_of}
    dists = facts.get("distributions", [])
    dist_days = {x["effective"] for x in dists}
    assert dist_days <= ENCODED_DISTS, "a distribution with no encoding"
    assert {d: round(f, 4) for d, f in yahoo.items() if "1996-12-31" < d <= as_of and d not in dist_days} == encoded, \
        (as_of, "a Yahoo factor with no encoding")
    assert {d: round(f, 4) for d, f in yahoo.items() if d > as_of} == {d: f for d, f in LATER_FACTORS.items() if d > as_of}, \
        (as_of, "a later factor needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the AS_OF share basis
    # (DHR 2014-2017) a distribution (the Fortive spin-off, one Fortive share for every two Danaher shares) is not a split: Yahoo books it
    # as a 1319:1000 split on 2016-07-05, so from that date its factor is undone for the days before it and every price stays as traded;
    # per-share facts are not restated, and the history keeps Fortive until a filing restates it
    dist_now = [x for x in dists if x["effective"] <= as_of]
    for x in dist_now:
        assert x["kind"] == "spin-off" and round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "Yahoo's factor")
        assert facts["sources"][x["source"]]["published"] <= x["effective"], (x["effective"], "a distribution before its filing")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    for g in [g for g in facts.get("rev_guides", []) if g["published"] <= as_of]:
        assert set(g) == REV_GUIDE_KEYS and len(g["core_range"]) == 2, (g["doc"], "a revenue guide field with no encoding")
    for g in [g for g in facts.get("q_rev_guides", []) if g["published"] <= as_of]:     # (DHR 2018-2021)
        assert set(g) == Q_REV_GUIDE_KEYS and len(g["core_range"]) == 2, (g["doc"], "a quarter guide field with no encoding")
    wds = [w for w in facts.get("withdrawals", []) if w["published"] <= as_of]          # (DHR 2018-2021)
    for w in wds:
        assert set(w) == WITHDRAWAL_KEYS, (w["source"], "a withdrawal field with no encoding")
    withdrawn = lambda g: any(w["fy"] == g["fy"] and g["published"] <= w["published"] for w in wds)
    ags = [g for g in facts.get("adj_only_guides", []) if g["published"] <= as_of]       # (DHR 2022-2026) shown only
    for g in ags:
        assert set(g) == ADJ_ONLY_KEYS and len(g["adj_range"]) == 2, (g["doc"], "an adjusted-only guide field with no encoding")
    for v in facts["history_vintages"]:            # calendar fiscal years
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert end == f"{y}-12-31", (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # (DHR 2010-2013) the fiscal-year EPS ranges
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        assert g["basis"] in ("GAAP", "adjusted") and len(g["eps_guide"]) == 2, g["doc"]
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert not [d for d in facts["dividends"] if d["published"] <= as_of], "a dividend rate needs its encoding first"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the DHR builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage; a year it restates on
    # the vintage's basis (the company's adjusted EPS from continuing operations) replaces the vintage's figure from its release
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] > 0, (as_of, p["quarter"], "a loss year needs its encoding first")
            eps = {**h["eps_normalized"], y: a["eps_normalized"]}
            rest = []
            for ry, e in a.get("restates", {}).items():
                assert ry in eps, (as_of, ry)
                if eps[ry] != e:
                    rest.append(f"FY{int(ry) % 100:02d} ${money(eps[ry])} restated to ${money(e)} "
                                f"({a.get('restates_label', 'adjusted, continuing')})")
                    eps[ry] = e
            h.update(eps_normalized=eps, fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}' + "".join(f"; {x}" for x in rest),
                     prev_fy_op_margin=a["op_margin"],
                     prev_fy_op_margin_note=f'FY{y[2:]} operating profit on sales, as reported ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=round((a["revenue_usd_b"] / h["revenue_usd_b"][str(a["fy"] - 1)] - 1) * 100, 1)
                     if a["sales_growth"] is None else a["sales_growth"],
                     prev_fy_organic_growth=a["organic_growth"],
                     prev_fy_organic_note=f'the {p["quarter"]} release: {a["organic_note"]}',
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})', ext_basis=a.get("basis", "adjusted"))
            old = [k for k in sorted(h["eps_normalized"]) if int(k) <= a["fy"] - 10]
            if old:     # the ten fiscal years to the latest one: the Q4 print's year drops the first (the HON, UPS, WM and TMO rule)
                for dd in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
                    h[dd] = {k: v for k, v in h[dd].items() if int(k) > a["fy"] - 10}
                h["extended"] += f'; FY{int(old[0]) % 100:02d} leaves (the ten fiscal years to the latest one)'
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_org = (public[i - 1]["organic_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    basis = lambda y: (h["ext_basis"] if h["extended"] and int(y) == last_fy else
                       "adjusted" if str(y) in h.get("eps_adjusted", {}) else "GAAP")

    # ── no guide in any filing of the range: the last full year's EPS stands (the rollover rule) and the latest quarter's core
    # revenue growth is the forward revenue input ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and not withdrawn(g)]
    wd = [w for w in wds if w["fy"] == cur_fy]          # (DHR 2018-2021) the year's guidance withdrawn
    ge = guides[-1] if guides else None                 # (DHR 2010-2013) the latest fiscal-year EPS range public on AS_OF
    _rng = lambda r: f"${money(r[0])}-{money(r[1])}"
    if ge:
        eps_now = round((ge["eps_guide"][0] + ge["eps_guide"][1]) / 2, 4)
        eps_label = (f"{fy_e}: midpoint of the {ge['doc']}'s {ge['basis']} EPS range {_rng(ge['eps_guide'])}"
                     + (f" (GAAP {_rng(ge['gaap_range'])} with the listed one-offs it excludes)" if ge.get("gaap_range") else "")
                     + (f" (the adjusted {_rng(ge['adj_range'])} shown only: {ge['adj_why']})" if ge.get("adj_range") else ""))
    elif wd:
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: the year's guidance withdrawn ({wd[-1]['source']}, {wd[-1]['published']}: '{wd[-1]['quote']}') and no "
                     f"EPS range given since, so FY{last_fy % 100:02d}'s ${money(eps_now)} ({basis(last_fy)}) stands (the rollover rule)")
    elif [g for g in ags if g["fy"] == cur_fy]:          # (DHR 2022-2026) an adjusted-only EPS range, shown only
        eps_now = eps_hist[last_fy]
        ag = [g for g in ags if g["fy"] == cur_fy][-1]
        eps_label = (f"{fy_e}: the {ag['doc']}'s adjusted EPS range {_rng(ag['adj_range'])} shown only ('{ag['quote']}'; {ag['adj_why']}), "
                     f"so FY{last_fy % 100:02d}'s ${money(eps_now)} ({basis(last_fy)}) stands")
    elif [w for w in wds if w["fy"] < cur_fy]:          # (DHR 2018-2021) after a withdrawn year, no EPS range filed again
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no EPS range in any filing since the {wds[-1]['fy']} guidance was withdrawn ({wds[-1]['published']}; the "
                     f"releases give core revenue growth outlooks only), so FY{last_fy % 100:02d}'s ${money(eps_now)} ({basis(last_fy)}) "
                     "stands (the rollover rule)")
    else:
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no EPS guide in any filing (the outlook is given on the calls), so FY{last_fy % 100:02d}'s "
                     f"${money(eps_now)} ({basis(last_fy)}) stands (the rollover rule)")
    fwd = [latest["organic_pct"]] * 2
    fwd_kind = f"no {fy_now} revenue guide: {latest['quarter']} core revenue growth as the release states it"
    fwd_label = f"no {fy_now} revenue guide, {latest['quarter']} core growth"
    fwd_short, fwd_period = f"{latest['quarter'][:2]} core growth", latest["quarter"]
    fy_rev_label = f"no {fy_now} revenue guide, {latest['quarter']} core growth, applied to the year"
    rgs = [g for g in facts.get("rev_guides", []) if g["published"] <= as_of and g["fy"] == cur_fy and not withdrawn(g)]
    rg = rgs[-1] if rgs else None                       # (DHR 2014-2017) the fiscal year's core revenue growth range
    if rg:
        fwd = list(rg["core_range"])
        fwd_kind = f"{fy_now} core revenue growth range, the {rg['doc']}: '{rg['quote']}'"
        fwd_label = f"{fy_now} core revenue guide ({rg['doc']})"
        fwd_short, fwd_period = f"{fy_now} core guide", fy_now
        fy_rev_label = f"{fy_now} core revenue growth guide ({rg['doc']}), applied to the year"
    printed = {p["quarter"] for p in facts["prints"] if p["published"] <= as_of}
    qgs = [g for g in facts.get("q_rev_guides", []) if g["published"] <= as_of and g["quarter"] not in printed]
    qg = qgs[-1] if qgs else None                       # (DHR 2018-2021) a quarter's core growth guide, read first
    if qg:
        fwd = list(qg["core_range"])
        fwd_kind = f"{qg['quarter']} core revenue growth guide, the {qg['doc']}: '{qg['quote']}' ({qg['note']})"
        fwd_label = f"{qg['quarter']} core revenue guide ({qg['doc']})"
        fwd_short, fwd_period = f"{qg['quarter'][:2]} core guide", qg["quarter"]
        fy_rev_label = f"{qg['quarter']} core revenue growth guide ({qg['doc']}), applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    guide_text = (f"{fy_now}: no guide in any filing (no EPS, revenue or margin figure for a period ahead in a release, 10-K or other "
                  f"8-K; the outlook is given on the calls and in the full earnings report on the website, neither filed)")
    if [w for w in wds if w["fy"] < cur_fy] and not ge:      # (DHR 2018-2021)
        guide_text = (f"{fy_now}: no EPS range or margin figure in any filing since the {wds[-1]['fy']} guidance was withdrawn; "
                      + (f"core revenue growth {rg['core_range'][0]:g}% to {rg['core_range'][1]:g}% ({rg['doc']}: '{rg['quote']}')"
                         if rg else "core revenue growth outlooks in words only (no field)"))
    if ge:                                              # (DHR 2010-2013)
        guide_text = (f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): EPS {_rng(ge['eps_guide'])} "
                      f"({ge['basis']}; '{ge['quote']}'; {ge['note']}); the next quarter: '{ge['q_eps_note']}' (display only); "
                      + (f"core revenue growth {rg['core_range'][0]:g}% to {rg['core_range'][1]:g}% ({rg['doc']}; {rg['note']}); no margin "
                         f"guide in numbers" if rg else "no revenue or margin guide in numbers"))

    ag_now = [g for g in ags if g["fy"] == cur_fy]
    if ag_now and not ge:                               # (DHR 2022-2026) the adjusted-only EPS range, display only
        guide_text += (f"; adjusted EPS {_rng(ag_now[-1]['adj_range'])} ({ag_now[-1]['doc']}; shown only: it also removes amortization, "
                       "and no GAAP range is filed)")
    if wd and not ge:                                   # (DHR 2018-2021)
        guide_text = (f"{fy_now}: the guidance withdrawn ({wd[-1]['source']}, {wd[-1]['published']}: '{wd[-1]['quote']}'); no EPS, "
                      "fiscal-year revenue or margin figure given since in any filing")
    if qg:
        guide_text += f"; core revenue growth for {qg['quarter']}: {qg['core_range'][0]:g}% to {qg['core_range'][1]:g}% ({qg['doc']}; {qg['note']})"
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]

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
    fy = lambda d: min(int(d[:4]), cur_fy)          # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a diversified manufacturer on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert h.get("theme_reads") or [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"]), \
        (as_of, "a live theme needs its scope reading for DHR first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a diversified manufacturer"
    theme_summary = ("no theme in the registry is live for a diversified manufacturer on this date (OFFSHORE is scoped to IT "
                     "services); none has dated evidence")
    key_tail = h.get("key_tail", "Four segments, instruments and medical equipment beside industrial\n"
                                 "  products and hand tools; the bear needs all to fall.")
    if h.get("theme_reads"):  # (DHR 2014-2017) every live theme with its registered scope and the vintage's own 10-K reading
        assert [k for _, k, _ in live] in (["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                           ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                           ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                           ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],      # (DHR 2018-2021)
                                           ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                           ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],   # (DHR
                                           ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",    # 2022-
                                            "GLP1"]), (as_of, live)                                                                          # 2026)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        readings = "; ".join(f"{k}: {h['theme_reads'][k]}" for _, k, _ in live if k != "OFFSHORE")
        why = (h["why"] + f"; no disruption theme in the registry is live for a diversified manufacturer on this date (of the live "
               f"themes, {scopes}: none names a maker of instruments, medical, industrial and commercial products), so the watch list is "
               f"empty; each live theme read on the vintage's own 10-K: {readings}")
        theme_summary = (f"no theme in the registry is live for a diversified manufacturer on this date ({', '.join(k for _, k, _ in live)} "
                         "are read as out of scope on the vintage's own 10-K); none has dated evidence")
    elif len(live) == 1:
        why = h["why"] + f"; OFFSHORE, the one live theme, is scoped to '{live[0][2]}', not a manufacturer, so the watch list is empty"
    else:               # (DHR 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the TMO and MMM wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = (h["why"] + f"; no disruption theme in the registry is live for a diversified manufacturer on this date (of the live "
               f"themes, {scopes}: neither names a manufacturer), so the watch list is empty; {h['cloud_note']}")
        theme_summary = ("no theme in the registry is live for a diversified manufacturer on this date (CLOUD and OFFSHORE are scoped "
                         "to IT); none has dated evidence")
    kind, pit_risk = h["kind"], 2
    assert kind == "CYCLICAL", (as_of, kind)
    cat3 = (f"(3) The {fy_now} EPS range — {_rng(ge['eps_guide'])} ({ge['basis']}, the {ge['doc']})" if ge else
            f"(3) The {fy_now} outlook — withdrawn ({wd[-1]['published']}), none given since" if wd else
            f"(3) The {fy_now} outlook — none in any filing (given on the calls)")
    cat4 = ("(4) Acquisitions — Danaher grows by acquisition; the purchase-accounting charges of each deal are among the items "
            "its adjusted EPS removes")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print']})"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "after the close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF during the session")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    listing = [x for x in facts["listings"] if x["published"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + [g["source"] for g in guides] + split_ids
           + [listing[-1]["source"]] + ([rg["source"]] if rg else []) + [x["source"] for x in dist_now]
           + ([qg["source"]] if qg else []) + [w["source"] for w in wd] + [g["source"] for g in ag_now[-1:]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's close x{fx:g}: the factors Yahoo records after "
                                f"AS_OF undone), 52-week range, realized vol, beta, the {window_label} P/E distribution "
                                f"from {window[0]}" + "".join(f"; the {x['kind']} of {x['effective']} undone for the days before it "
                                                             f"(x{x['yahoo_factor']:g}), so those prices are as traded, with the "
                                                             f"distributed business" for x in dist_now)})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "organic_pct", "opm", "opm_bp", "nm", "nm_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    excl = ""
    activity = (f"Activity: {latest['quarter']} sales {latest['sales_pct']:+.1f}%, core {latest['organic_pct']:+.1f}% "
                f"({latest['organic_note']}); {latest['note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} core {latest['organic_pct']:+.1f}%, operating margin {latest['opm']:.2f}% "
                   f"({latest['opm_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    _org = lambda v: "n/r" if v is None else f"{v:+.1f}%"
    split_note = f"; {h['split_note']}" if h.get("split_note") else ""
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_dhr.py from retro/facts/DHR.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); diversified manufacturer signals "
               "with Danaher's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": {pit_risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the AS_OF share basis) ───────
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's close x{fx:g})
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (the history starts with FY{min(eps_hist)})
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{split_note}
EPS_FIRST_EXCLUDED = {R(excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Op. margin chg" if not margin_guided else "Guided op. margin step")}
KIND_TEXT     = {R("A diversified manufacturer")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_ORG        = {R(prev_org)}   # the previous print's core growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no operating margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}% as reported (acquisitions in), core {_org(h['prev_fy_organic_growth'])} ({h['prev_fy_organic_note']}); {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B (operating cash flow ${h['ocf_b']:.3f}B less capital spending ${h['capex_b']:.3f}B), dividends ${dividend:g} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/DHR)")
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
        print(f"{d}  {tag:<38}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
