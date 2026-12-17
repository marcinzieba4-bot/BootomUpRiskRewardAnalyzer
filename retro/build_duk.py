#!/usr/bin/env python3
"""
Build DUK retrospective models from the dated fact sheet (retro/facts/DUK.json).

The DUK sibling of build_d.py (the utility holding company builder of the D series, itself the ETR, NEE and SO builder): the same frozen
rules (retro method r2), the same weekly dates and the same market statistics, with Duke's own signals (retro/templates/duk_engine.py.tmpl).
For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's 1-for-3 reverse split of 2012-07-03 follows
     every built date and is undone, and its 10000:5811 factor of 2007-01-03 is the Spectra Energy distribution, undone for the days
     before it (the 'distributions' rule of SO, OKE, HON and WMB: not a split, so the window's earlier days are priced with Spectra),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The company is Duke Energy Corporation, NYSE: DUK, on every date of the range (the registrant, CIK 1326160, formerly Duke Energy Holding
Corp., became the parent at the 2006-04-03 Cinergy merger and is the successor issuer of the old Duke Energy Corporation, one share for
one: the old company's years count as Duke's own, the VMC and MNST reading), a holding company of regulated electric and gas utilities
(U.S. Franchised Electric and Gas), Midwest merchant generation (Commercial Power), Latin American generation (International Energy) and
a real estate joint venture (Crescent). Its 10-K is a combined filing with subsidiary registrants: the parent's consolidated figures and
per-share data are used. Its fiscal year is the calendar year (retro/README.md, "DUK"):
  - EPS is the company's ongoing EPS where every item it excludes is a one-off (2006 and 2007; the ACN rule), and GAAP diluted EPS from
    continuing operations otherwise: 2004-2005, which no filing prints an ongoing figure for on the Spectra-free basis, and 2008, whose
    adjusted figure also removes the mark-to-market of Commercial Power's economic hedges, a recurring mark (the NEE, WMB and AEP 2014
    reading). FY2003 is a loss on the Spectra-free basis and takes the years before it, so the history and the P/E window start with FY2004.
  - Current-FY EPS is the company's employee incentive EPS target for the year (a point) while its basis is usable; from the date a filing
    states that the measure removes the marks ('basis_statements': the Q1 2008 release for 2008, the Q4 2008 release for 2009), no GAAP
    target being published, the last full year's EPS stands (the rollover rule, the D 2008 encoding).
  - No filing guides revenue or a margin in numbers: BASE is the latest quarter's operating revenue growth as reported plus the buyback,
    and the margin signal uses the latest quarter's change in the pre-tax margin.
  - The quarterly EPS signal is the ongoing EPS in 2007 and the reported EPS from continuing operations from 2008.
A Q4 release comes weeks before its 10-K, so a Q4 print carries its year's actuals (fy_actual) until the 10-K, with the earlier year the
release restates ('restates': FY2006's ongoing EPS in the Q4 2007 release); the 8-K of 2008-02-22 revises the Q4 2007 print from its own
date ('revisions'). No disruption theme in taxonomy_eras.json is live for an electric utility in 2008-2009 (OFFSHORE is scoped to IT
services), so the watch list is empty; the builder refuses events, a change of company name, a split or distribution it has no record for
and any live theme beyond OFFSHORE until Duke's reading is decided on its own words.

From 2010 (retro/README.md, "DUK 2010-2013"): GAAP diluted EPS from continuing operations every new year (the adjusted measure still
removes the marks), every adjusted guidance range display only; the 1-for-3 reverse split of 2012-07-03 is a 'splits' record (per-share
facts published before it x3 on dates from it, each by its own date; prices as traded); the Q4 2009 8-K, accepted during the session of
Friday 2010-02-12, dates its own week; a year-ago loss measures EPS growth on its absolute value; from CLOUD's 2012-10-30 every live theme's
scope is quoted with the vintage's own reading ('theme_note').

From 2018 (retro/README.md, "DUK 2018-2021"): the company's measure removes special items only and every special item of 2017-2020 is a
listed one-off, so each year from 2017 is its adjusted EPS (the ACN rule, as 2006-2007) and each print from Q1 2018 carries adjusted EPS
(op_measure 'special items'); every guide is usable, its 'eps_kind' naming basic EPS from 2020; a negative year-ago franchise EBIT
(Q2 2020, the Atlantic Coast Pipeline charges) measures growth on its absolute value; EV and CRYPTO are read on the vintage's own words.

From 2022 (retro/README.md, "DUK 2022-2026"): the same measure and readings; a Q4 print's full year 'restates' the previous year where its
release prints it on a new basis (the Q4 2022 release's FY2021 without the Commercial Renewables business, discontinued operations); a print
filed after the previous session's close and dated a Friday meets that Friday's close; GENAI and GLP1 are read on the vintage's own words.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every release of the range came before the open; the Q1 2008 (2008-05-02) and Q3 2009 (2009-10-30)
releases came on a Friday, so those weeks are dated the release day and the print meets that day's close.

Output goes to staging/retrospective/DUK until the series is added to the archive (--out archive/retrospective/DUK).

Usage
  python3 retro/build_duk.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_duk.py 2008-02-08
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/DUK/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "DUK.json")
ENGINE = os.path.join(HERE, "templates", "duk_engine.py.tmpl")
# (DUK 2014-2017) the wording copy for prints that name the renamed franchise segment ('seg_label'); every number identical
ENGINE2 = os.path.join(HERE, "templates", "duk2_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "DUK")
SYMBOL = "DUK"
# rule T on the recast 8-K's Spectra-free 2004-2006 (the vintage public on 2008-01-04): (BEAR, BASE, BULL, XBULL); re-derived here
ENGINE_THRESHOLDS = {"usfeg": (-8, 2, 12, 21), "gwh": (-6, -3, 0, 3), "revenue": (-14, 9, 32, 55), "eps": (-24, -1, 21, 44),
                     "margin": (-920, -430, 70, 560)}
RULE_T_KEYS = {"usfeg": (1, False), "gwh": (1, False), "revenue": (1, False), "eps": (1, False), "margin": (10, False)}
# Yahoo's factors for DUK: the 1990 and 2001 two-for-one splits precede every fact; the 10000:5811 factor of 2007-01-03 is the Spectra
# Energy distribution (encoded); the 1-for-3 reverse split of 2012-07-03 follows every built date (the price as traded: undone)
YAHOO_FACTORS = {"1990-10-01": 2.0, "2001-01-29": 2.0, "2007-01-03": 1.7209, "2012-07-03": 0.3333}
FIRST_FACT = "2002-01-01"
# (DUK 2010-2013) the 1-for-3 reverse split of 2012-07-03 is the 'splits' record: on a date from it every per-share fact published before
# it is multiplied by 3 and every share count divided by 3, each by its own filing's date (the shared on_basis rule of build_unp.py, here
# for DUK's own fields); before it Yahoo's series is put on the as-traded basis by its factor
SPLIT_KEYS = {"effective", "ratio", "per_share_multiplier", "published", "source", "approved", "approved_source", "note"}
READ_THEMES = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}   # EV and CRYPTO from DUK 2018-2021, GENAI and GLP1 from DUK 2022-2026
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_lo", "eps_hi", "display", "basis"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps_normalized", "eps_basis", "revenue_usd_b", "diluted_shares_m", "normalization_note", "restates",
                  "margin", "margin_note", "sales_growth", "usfeg_pct", "usfeg_m", "gwh_pct", "carried_note", "raw"}
REVISION_KEYS = {"published", "source", "eps_q", "eps_pct", "fy_eps", "pt_m", "margin", "margin_bp", "note"}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, raw):
    if k == "margin":
        (p0, r0), (p1, r1) = raw
        return round((p1 / r1 - p0 / r0) * 10000, 1)
    a, b = raw
    return round((b / a - 1) * 100, 2)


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


def growth(prior, now):
    """(DUK 2018-2021) a growth rate against the year-ago figure; a negative year-ago figure is measured on its absolute value (the CAT
    and SPGI rule, as the EPS growth): the franchise EBIT of Q2 2020, after the Atlantic Coast Pipeline charges."""
    return round(round((now / prior - 1) * 100, 2), 1) if prior > 0 else round(round((now - prior) / abs(prior) * 100, 2), 1)


def eps_growth(prior, now):
    """EPS growth against the year-ago quarter; a year-ago loss is measured on its absolute value (the CAT and SPGI rule)."""
    return round(round((now / prior - 1) * 100, 2), 1) if prior > 0 else round(round((now - prior) / abs(prior) * 100, 2), 1)


def check_print(p):
    """Re-derive a print's growth rates, margins and EPS growth from its raw published figures (they must match the fact sheet), and its
    EPS basis from the company's measure (ongoing in 2007; adjusted, which also removes the marks, from 2008)."""
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m, m0 = r["pt_m"] / r["rev_m"] * 100, r["pt_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "usfeg_pct": growth(r["usfeg_prior_m"], r["usfeg_m"]), "gwh_pct": pct(r["gwh_prior"], r["gwh"]),
            "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
            "eps_pct": eps_growth(p["eps_q_prior"], p["eps_q"])}
    assert p["eps_q_prior"] != 0, (p["quarter"], "a year-ago EPS of zero needs its encoding first")
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    # (DUK 2018-2021) 'special items': from Q1 2018 the company's measure removes special items only, each a listed one-off, so the
    # print carries its adjusted EPS (the 2007 reading of the ongoing figures)
    basis = {"ongoing": "ongoing", "adjusted": "as-reported", "special items": "adjusted"}[p["op_measure"]]
    assert p["eps_basis"] == basis, (p["quarter"], "EPS basis")
    assert (p["eps_q"], p["eps_q_prior"]) == ((p["eps_op"], p["eps_op_prior"]) if basis in ("ongoing", "adjusted") else
                                              (p["eps_gaap"], p["eps_gaap_prior"])), (p["quarter"], "EPS figures")
    if p.get("fy_actual"):
        assert set(p["fy_actual"]) == FY_ACTUAL_KEYS, (p["quarter"], set(p["fy_actual"]) ^ FY_ACTUAL_KEYS)


def apply_later(p, as_of):
    """A print as public on AS_OF: the latest 8-K revision of its figures ('revisions'), each from its own date."""
    revs = [r for r in p.get("revisions", []) if r["published"] <= as_of]
    if not revs:
        return p
    p = copy.deepcopy(p)
    r = revs[-1]
    assert set(r) == REVISION_KEYS, (p["quarter"], "a revision field the builder has no encoding for")
    assert p["eps_basis"] == "ongoing", p["quarter"]
    p["eps_q"], p["eps_pct"], p["margin"], p["margin_bp"] = r["eps_q"], r["eps_pct"], r["margin"], r["margin_bp"]
    p["eps_op"] = r["eps_q"]
    p["eps_note"] = f"{p['eps_note']}; revised by the {r['source']} filing of {r['published']}: {r['note']}"
    a = p.get("fy_actual")
    if a and "fy_eps" in r:
        a["eps_normalized"] = r["fy_eps"]
        a["normalization_note"] = f"{a['normalization_note']}; the {r['source']} filing of {r['published']} revises the year's ongoing EPS to ${r['fy_eps']:.2f}"
    p["revision_source"] = r["source"]
    return p


def on_split_basis(facts, as_of):
    """The fact sheet with every per-share fact on AS_OF's share basis: a split effective on or before AS_OF multiplies per-share values
    published before its effective date by its per-share multiplier and divides share counts by it, each by its own publication date
    (a vintage's years by 'eps_published' and 'shares_published'). A scaled print's text says so."""
    done = [x for x in facts["splits"] if x["effective"] <= as_of]
    if not done:
        return facts
    f = copy.deepcopy(facts)
    k = lambda pub: math.prod(x["per_share_multiplier"] for x in done if pub < x["effective"])
    for v in f["history_vintages"]:
        ke = {y: k(v.get("eps_published", {}).get(y, v["published"])) for y in v["eps_normalized"]}
        ks = {y: k(v.get("shares_published", {}).get(y, v["published"])) for y in v["diluted_shares_m"]}
        v["eps_normalized"] = {y: round(e * ke[y], 4) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: round(n / ks[y], 3) for y, n in v["diluted_shares_m"].items()}
        v["dividend_annual"] = round(v["dividend_annual"] * k(v["published"]), 4)
        restated = sorted(y for y in ke if ke[y] != 1)
        if restated:
            v["normalization"] += "".join(f"; {restated[0]}-{restated[-1]} per share x{x['per_share_multiplier']} for the 1-for-"
                                          f"{x['per_share_multiplier']} reverse split effective {x['effective']} ({x['source']}; published "
                                          "before it)" for x in done)
    for p in f["prints"]:
        r = k(p["published"])
        if r == 1:
            continue
        for key in ("eps_q", "eps_q_prior", "eps_gaap", "eps_gaap_prior", "eps_op", "eps_op_prior"):
            p[key] = round(p[key] * r, 4)
        p["diluted_shares_m"] = round(p["diluted_shares_m"] / r, 3)
        p["eps_note"] += f" (published before the 1-for-3 reverse split: x{r} on this date's basis)"
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] = round(a["eps_normalized"] * r, 4)
            a["diluted_shares_m"] = round(a["diluted_shares_m"] / r, 3)
            a["restates"] = {kk: {y: round(e * r, 4) for y, e in d.items()} for kk, d in a.get("restates", {}).items()}
        for rv in p.get("revisions", []):
            rv["eps_q"] = round(rv["eps_q"] * k(rv["published"]), 4)
            rv["fy_eps"] = round(rv["fy_eps"] * k(rv["published"]), 4)
    for g in f["guides"]:
        r = k(g["published"])
        if r != 1:
            g["basis"] += f" (${g['eps_lo']:.2f}-{g['eps_hi']:.2f} as published, before the reverse split: x{r})"
            g["eps_lo"], g["eps_hi"] = round(g["eps_lo"] * r, 4), round(g["eps_hi"] * r, 4)
    for d in f["dividends"]:
        r = k(d["published"])
        if r != 1:
            d["quarterly"] = round(d["quarterly"] * r, 4)
            d["note"] += f" (before the 1-for-3 reverse split: ${d['quarterly']:.3f} a quarter on this date's basis)"
    return f


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    taxonomy = retro_tool.load_taxonomy()["themes"]
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    ydate = lambda v: dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
    yahoo = {ydate(v): v["numerator"] / v["denominator"] for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    dists = facts["distributions"]
    encoded = {x["effective"] for x in dists} | {x["effective"] for x in facts["splits"]} | {d for d in yahoo if d > as_of}
    assert not [d for d in yahoo if FIRST_FACT <= d <= as_of and d not in encoded], (as_of, "an unencoded split or distribution")
    for x in [x for x in facts["splits"] if x["effective"] <= as_of or x["published"] <= as_of]:
        assert set(x) == SPLIT_KEYS, (x["effective"], "a split field the builder has no encoding for")
        assert x["effective"] in yahoo and round(yahoo[x["effective"]], 4) == round(1 / x["per_share_multiplier"], 4), (x["effective"], "the split factor")
        assert abs(x["ratio"] * x["per_share_multiplier"] - 1) < 1e-9 and x["published"] <= as_of, (as_of, "a split in effect must be public")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    # the Spectra Energy distribution is not a split: Yahoo books it as a 10000:5811 split on 2007-01-03, so its factor is undone for the
    # days before it and every price stays as traded (the SO, OKE, HON and WMB 'distributions' rule); per-share facts are not restated
    spun = [x for x in dists if x["effective"] <= as_of]
    for x in spun:
        assert x["published"] <= as_of and round(yahoo[x["effective"]], 4) == x["yahoo_factor"], (x["effective"], "the distribution factor")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    for v in facts["history_vintages"]:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - {"words", "measure_note", "eps_kind"} == GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) ^ GUIDE_KEYS)
        assert 0 < g["eps_lo"] <= g["eps_hi"], (g["doc"], "a guide must be a positive range or point")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the DUK builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [n for n in facts["company_names"] if n["published"] <= as_of]:
        sys.exit(f"{as_of}: a change of company name needs its encoding first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:      # each print as published must match its raw figures
        check_print(p)
    facts = on_split_basis(facts, as_of)
    split_ids = [x["source"] for x in facts["splits"] if x["effective"] <= as_of]
    facts = {**facts, "prints": [apply_later(p, as_of) for p in facts["prints"]]}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            rs = a.get("restates", {})
            assert set(rs) <= {"eps"} and all(int(k) < a["fy"] for d in rs.values() for k in d), (p["quarter"], rs)
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], **rs.get("eps", {}), y: a["eps_normalized"]}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_margin=a["margin"], prev_fy_margin_note=a["margin_note"],
                     check_pretax_note=f'{h["check_pretax_note"]}; {a["carried_note"]}',
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_usfeg_pct=a["usfeg_pct"], prev_fy_gwh_pct=a["gwh_pct"],
                     prev_fy_usfeg_m=a["usfeg_m"],
                     **({"seg_label": p["seg_label"]} if p.get("seg_label") else {}),
                     sources=h["sources"] + [p.get("revision_source") or p["source"], p["source"]],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, "the previous quarter must be in the fact sheet"
    prev = (public[i - 1]["usfeg_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    assert all(y < min(eps_hist) for y in excluded), "an excluded year inside the history needs its encoding first"
    lead = max(excluded) if excluded else None
    rev = {int(k): v for k, v in h["revenue_usd_b"].items() if lead is None or int(k) > lead}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items() if lead is None or int(k) > lead}
    assert min(rev) == min(shares) == min(eps_hist) and max(rev) == max(shares) == max(eps_hist), (as_of, "history spans differ")
    pe_start = f"{lead + 1}-01-01" if lead else None
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest incentive target on a usable basis, else the last full year's EPS ──
    allg = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    latest_g = allg[-1] if allg else None
    stated = [b for b in facts["basis_statements"] if b["published"] <= as_of and b["fy"] == cur_fy]
    # (DUK 2014-2017) a range the company states on a measure that removes only special items ('measure_note') is usable whatever an
    # earlier basis statement of the year said
    usable = latest_g is not None and "measure_note" in latest_g
    g = latest_g if latest_g is not None and (not stated or usable) else None
    shown = dict(latest_g, unused=stated[0]["note"], unused_source=stated[0]["source"]) if latest_g is not None and stated and not usable else None
    tail = f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth)"
    if g and usable:
        eps_now = round((g["eps_lo"] + g["eps_hi"]) / 2, 2)
        rng = f"${money(g['eps_lo'])}-{money(g['eps_hi'])}"
        ek = g.get("eps_kind", "adjusted diluted EPS")      # (DUK 2018-2021) the guide's own EPS: basic from 2020
        eps_label = f"{fy_e} {ek} guidance range {rng}, midpoint ${money(eps_now)} ({g['doc']}, {g['published']})"
        guide_text = (f"{fy_now}: {ek} guidance range {rng}, midpoint ${money(eps_now)} ({g['doc']}, {g['published']}): "
                      f"{g['display']} — basis: {g['basis']}; {g['measure_note']}" + (f"; {g['words']}" if g.get("words") else "") + tail)
    elif g:
        eps_now = round((g["eps_lo"] + g["eps_hi"]) / 2, 2)
        eps_label = f"{fy_e} employee incentive EPS target ${money(eps_now)}, a point ({g['doc']}, {g['published']})"
        guide_text = (f"{fy_now}: employee incentive EPS target ${money(eps_now)} ({g['doc']}, {g['published']}): {g['display']} — basis: "
                      f"{g['basis']}" + (f"; {g['words']}" if g.get("words") else "") + tail)
    elif shown:
        eps_now = eps_hist[last_fy]
        if shown["fy"] >= 2010:      # (DUK 2010-2013) the company guides an adjusted EPS range
            rng = f"${money(shown['eps_lo'])}-{money(shown['eps_hi'])}"
            eps_label = (f"{fy_e}: no EPS guide on a usable basis ({shown['doc']}'s {rng} range is adjusted EPS, which also removes the "
                         f"mark-to-market of economic hedges), FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
            guide_text = (f"{fy_now}: adjusted diluted EPS guidance range {rng} ({shown['doc']}, {shown['published']}, display only): "
                          f"{shown['display']} — basis: {shown['basis']}; {shown['unused']}" + tail)
        else:
          eps_label = (f"{fy_e}: no EPS target on a usable basis (the {shown['doc']}'s target is on adjusted EPS, which also removes the "
                     f"mark-to-market of economic hedges), FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
          guide_text = (f"{fy_now}: employee incentive EPS target ${money(shown['eps_lo'])} ({shown['doc']}, {shown['published']}, display "
                        f"only): {shown['display']} — basis: {shown['basis']}; {shown['unused']}" + (f"; {shown['words']}" if shown.get("words") else "") + tail)
    else:
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS target in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        guide_text = f"{fy_now}: no EPS, revenue or margin guide in numbers in scope (BASE takes {latest['quarter']} revenue growth)"
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    margin_guided = False
    fy_margin_base = h["prev_fy_margin"]

    # ── dividend: the latest declared rate, from the latest print that states one, else the vintage (method r2's rollover rule) ──
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    if divs:
        dividend, dividend_note, dividend_src = divs[-1]["quarterly"] * 4, divs[-1]["note"], divs[-1]["source"]
    else:
        dividend, dividend_note, dividend_src = h["dividend_annual"], h["dividend_note"], None

    lst = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert lst, (as_of, "no listing in scope")
    exchange, listed = lst[-1]["exchange"], lst[-1]["symbol"]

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
    fy = lambda d: min(fiscal_year(d), cur_fy)
    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]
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

    # ── era text: no disruption theme in the registry is live for an electric utility on these dates ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live for a utility", "No disruption theme is live for an electric utility"
    theme_summary = "no disruption theme is live for an electric utility on this date"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in taxonomy.items() if t["live_from"] <= as_of))
    if [k for _, k, _ in live] == ["OFFSHORE"]:
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (OFFSHORE is scoped to '"
                          + live[0][2] + "'), so the watch list is empty and the 10-K's words on greenhouse gas rules stay here "
                          "(the PEP obesity rule)")
    elif [k for _, k, _ in live] == ["OFFSHORE", "CLOUD"]:
        # (DUK 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope and the vintage's own reading of its 10-K
        # (the D, NEE and ETR 2010-2013 wording)
        assert h.get("theme_note"), (as_of, "the vintage needs its own reading of the CLOUD theme")
        scopes = ", ".join(f"{k} {'is scoped to' if i_ == 0 else 'to'} '{sc}'" for i_, (_, k, sc) in enumerate(live))
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (of the live themes, "
                          f"{scopes}: none names an electric utility, and {h['theme_note']}), so the watch list is empty and the "
                          "10-K's words on greenhouse gas rules stay here (the PEP obesity rule)")
    elif set(k for _, k, _ in live) <= READ_THEMES:
        # (DUK 2014-2017) every live theme with its registered scope and the vintage's own reading of its 10-K (the D and ETR 2014-2017
        # encoding, 'theme_reads')
        reads = h.get("theme_reads", {})
        assert all(k in reads for _, k, _ in live if k != "OFFSHORE"), (as_of, "the vintage needs its own reading of every live theme")
        scopes = ", ".join(f"{k} {'is scoped to' if i_ == 0 else 'to'} '{sc}'" for i_, (_, k, sc) in enumerate(live))
        rd = "; ".join(f"{k}: {reads[k]}" for _, k, _ in live if k != "OFFSHORE")
        why = h["why"] + ("; no disruption theme in the registry is live for an electric utility on this date (of the live themes, "
                          f"{scopes}: none names an electric utility; the vintage's readings: {rd}), so the watch list is empty and the "
                          "10-K's words on greenhouse gas rules stay here (the PEP obesity rule)")
    else:
        sys.exit(f"{as_of}: a theme beyond {sorted(READ_THEMES)} is live ({[k for _, k, _ in live]}); decide its reading on Duke's own words first")
    kind, pit_risk = "DURABLE", 2
    if g and usable:
        cat3 = (f"(3) The {fy_now} adjusted EPS guidance range (${money(g['eps_lo'])}-{money(g['eps_hi'])}, {g['doc']}) — on a measure that "
                f"removes only special items: its midpoint ${money(eps_now)} anchors the multiple")
    elif shown and shown["fy"] >= 2010:
        cat3 = (f"(3) The {fy_now} adjusted EPS guidance range (${money(shown['eps_lo'])}-{money(shown['eps_hi'])}, {shown['doc']}) — display "
                f"only: it removes the mark-to-market of economic hedges, so FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the multiple")
    elif shown:
        cat3 = (f"(3) The {fy_now} employee incentive EPS target (${money(shown['eps_lo'])}, {shown['doc']}) — display only: it is on "
                f"adjusted EPS, which removes the mark-to-market of economic hedges, so FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the multiple")
    elif g:
        cat3 = f"(3) The {fy_now} employee incentive EPS target (${money(eps_now)}, {g['doc']}) — a point; it anchors the multiple"
    else:
        cat3 = f"(3) A {fy_now} EPS target — none in any filing; FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the multiple"
    rw = latest["raw"]
    seg_name = (f"the franchise segment's EBIT ({latest['seg_label']}; U.S. Franchised Electric and Gas on the old definition)"
                if latest.get("seg_label") else "U.S. Franchised Electric and Gas segment EBIT")
    seg_cap = seg_name[0].upper() + seg_name[1:]
    cat4 = (f"(4) {seg_cap} — {latest['usfeg_pct']:+.1f}% in {latest['quarter']} "
            f"(${rw['usfeg_prior_m']:,.0f}M to ${rw['usfeg_m']:,.0f}M): weather, rate cases, the Carolinas and Midwest volumes and O&M")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # (DUK 2022-2026) a print accepted after the previous session's close is dated the next trading day ('published'), so it is
        # public before that day's open: a Friday one (Q3 2022, Q3 2025) dates its own week and meets that day's close (the AVGO, CRM,
        # SCHW and NEM rule)
        prev_evening = rt == "after the close" and same_day[-1]["filed"][:10] < as_of
        assert rt in ("before the open", "during the session") or prev_evening, (as_of, same_day[-1]["quarter"], "released on AS_OF after the close")
        # (DUK 2010-2013) the Q4 2009 8-K was accepted during the session of Friday 2010-02-12: it dates its own week and meets that
        # day's close (the UNP Good Friday, SCHW and LYB rule)
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if rt == "before the open" else
               f"(day of the {same_day[-1]['quarter']} print, filed the previous evening)" if prev_evening else
               f"(day of the {same_day[-1]['quarter']} print, accepted during the session)")

    company = h["company"]
    succ = [x for x in facts["successor_issuers"] if x["published"] <= as_of]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [p["revision_source"] for p in prints if p.get("revision_source")]
           + [public[i - 1]["source"]] + ([dividend_src] if dividend_src else []) + [lst[-1]["source"]] + [x["source"] for x in spun]
           + [x["source"] for x in succ] + ([g["source"]] if g else []) + ([shown["source"], shown["unused_source"]] if shown else [])
           + split_ids)
    sources = [dict(id=x, **{k: v for k, v in facts["sources"][x].items() if k != "accession"}) for x in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": f"Yahoo Finance daily prices, {listed} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"
                                + "".join(f" (days before {x['effective']} as traded, with Spectra Energy)" for x in spun)})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "margin", "margin_bp", "usfeg_pct", "gwh_pct",
                   "eps_q", "eps_q_prior", "eps_pct", "eps_basis")
    volumes = (f"the release's quarterly highlights: {seg_name} {latest['usfeg_pct']:+.1f}% "
               f"(${rw['usfeg_prior_m']:,.0f}M to ${rw['usfeg_m']:,.0f}M), Duke Energy Carolinas GWh sales {latest['gwh_pct']:+.1f}% "
               f"({rw['gwh_prior']:,.0f} to {rw['gwh']:,.0f}); operating revenues {latest['sales_pct']:+.1f}% (${rw['rev_prior_m']:,.0f}M to "
               f"${rw['rev_m']:,.0f}M); pre-tax income from continuing operations ${rw['pt_prior_m']:,.0f}M to ${rw['pt_m']:,.0f}M, net income "
               f"${rw['ni_prior_m']:,.0f}M to ${rw['ni_m']:,.0f}M; EPS: {latest['eps_note']}"
               + (f"; {latest['usfeg_note']}" if latest.get("usfeg_note") else ""))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    dil_note = f"the release's weighted-average diluted shares ({latest['quarter']}; display only)"
    window_note = (f"; FY{lead} excluded (a loss on the Spectra-free basis), so the window starts {pe_start}" if lead else "")
    window_note += "".join(f"; days before {x['effective']} as traded, with Spectra Energy (the 'distributions' rule)" for x in spun)
    window_note += "".join(f"; before {x['effective']} the old Duke Energy Corporation's stock, of which DUK is the successor issuer" for x in succ)
    window_note += "".join(f"; days before {x['effective']} on the post-split basis (Yahoo's split-adjusted close, x{x['per_share_multiplier']} "
                           "the price as traded, like the per-share facts)" for x in facts["splits"] if x["effective"] <= as_of)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_duk.py from retro/facts/DUK.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); utility holding company signals on Duke's own lines")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF{window_note}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{("; " + "; ".join(excluded.values())) if excluded else ""}
REVENUE_HIST  = {R(rev)}   # Duke Energy operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # diluted, millions ({h["shares_note"]})
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # {h["prev_fy_margin_note"]}
CHECK_MARGIN_PCT = {h["check_pretax_margin"]}   # pre-tax margin, for the EPS check: {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_GEN        = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}   # {dil_note}
GROUPS          = {R([tuple(g_) for g_ in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, {h.get('seg_label', 'U.S. Franchised Electric and Gas')} EBIT {h['prev_fy_usfeg_pct']:+.1f}% (${h['prev_fy_usfeg_m']:,.0f}M), Duke Energy Carolinas GWh sales {h['prev_fy_gwh_pct']:+.1f}%; {latest['quarter']} pre-tax margin {latest['margin']:.1f}% ({latest['margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash ${h['cash_b']:.3f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
''' + (f"""SEG_NAME        = {R(seg_name)}
SEG_SHORT       = {R("Franchise segment EBIT")}
""" if latest.get("seg_label") else "")
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + (engine if isinstance(engine, str) else engine[1] if latest.get("seg_label") else engine[0]))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/DUK)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh, open(ENGINE2, encoding="utf-8") as fh2:
        engine = (fh.read(), fh2.read())
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
