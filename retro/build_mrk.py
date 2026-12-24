#!/usr/bin/env python3
"""
Build MRK retrospective models from the dated fact sheet (retro/facts/MRK.json).

The MRK sibling of build_abt.py (itself the AMGN and LLY builder): the same frozen rules (retro method r2), the same weekly
dates and market statistics, with pharmaceutical signals (retro/templates/mrk_engine.py.tmpl, the ABT engine with Merck's own
rule-T thresholds). For each as-of date the builder
  1. selects only the history vintage, prints, guides, deals and successor records whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's close times its factors after
     AS_OF (the 2021 Organon & Co. spin-off); the 1999 two-for-one split sits inside the early P/E windows on one basis with
     every per-share fact (each published after it), and Yahoo records no factor for the 2003 Medco Health spin-off, so the
     days before it are priced as traded, with Medco Health (the SO Mirant reading),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Merck's fiscal year is the calendar year. EPS is GAAP diluted EPS from continuing operations: the company's EPS excluding
restructuring charges (then 'non-GAAP EPS') also removes the restructuring costs it books every year, so it is shown and never
used (the PFE, BMY, LLY and ABT rule). 2007 fails the one-off test with no figure excluding only one-offs: as the latest year it
leaves alone with its own days (the NKE FY2018 rule); from the Q4 2008 print, once 2008 is in the history, it takes the years
before it and the history and the window start with 2008 (the bounds rule, through the engine's HON lines). The method r2
inputs map as follows (retro/README.md, "MRK"):
  - current-FY EPS: the fiscal-year GAAP EPS guide midpoint ('reported' to the Q3 2007 release, then 'GAAP'); a range that
    fails the one-off test against the non-GAAP range beside it gives no field (the SYK 2015 and LLY 2008 reading); a
    withdrawal voids the year's earlier fields (the Q2 2008 release; the 2009-11-03 merger, which the Q3 2009 release said ends
    the stand-alone guidance); with no field the last full year's EPS stands (the rollover rule),
  - forward revenue growth: no sales guide in numbers (product forecasts and a 2005-2010 compound rate only), so the latest
    quarter's sales growth excluding exchange (exhibit 99.2's total change less the stated exchange points, or the release's
    own figure where it states one),
  - guided margin step: none; the margin signal takes the latest quarter's pre-tax margin change.

Output goes to staging/retrospective/MRK until the series is added to the archive (--out archive/retrospective/MRK).

Usage
  python3 retro/build_mrk.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MRK/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "MRK.json")
ENGINE = os.path.join(HERE, "templates", "mrk_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MRK")
SYMBOL = "MRK"
# Yahoo's factors on MRK: the 3:1 split of 1992, the 2:1 split of 1999-02-17 (inside the early P/E windows, on one basis with
# every per-share fact: BASIS_SPLITS) and the Organon & Co. spin-off (1048:1000, 2021-06-03); the builder refuses a date on or after
# a factor that is neither a basis split nor encoded
YAHOO_FACTORS = {"1992-05-26": 3.0, "1999-02-17": 2.0, "2021-06-03": 1.048}
BASIS_SPLITS = {"1992-05-26", "1999-02-17"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us": (-12, -5, 1, 8), "intl": (-12, -4, 3, 11), "sales": (-14, -4, 5, 16),
                     "gross_margin": (-510, -310, -110, 190), "pretax_margin": (-1000, -600, -190, 760)}
RULE_T_KEYS = {"us": (1, False), "intl": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Merck's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def eps_rng(lo, hi):
    """an EPS range: '3.12-3.17'; a loss in parentheses"""
    m = lambda v: f"({money(-v)})" if v < 0 else money(v)
    return m(lo) if lo == hi else f"{m(lo)}-{m(hi)}"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["sales_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["sales_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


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
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    r = p["raw"]
    m, m0 = (r["rev_m"] - r["cos_m"]) / r["rev_m"] * 100, (r["rev_prior_m"] - r["cos_prior_m"]) / r["rev_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    lc = r["lc_stated_pct"] if r["lc_stated_pct"] is not None else r["total_stated_pct"] - (r["fx_points"] or 0.0)
    if "us_stated_pct" in r:                       # the table's stated change (2008-2009, and from Q1 2011)
        us, intl = r["us_stated_pct"], r["intl_stated_pct"]
    elif "us_prior_m" in r:                        # (MRK 2010-2013) the 2010 quarters against the GAAP year-ago quarter, derived
        us, intl = (round((r["us_m"] / r["us_prior_m"] - 1) * 100, 1), round((r["intl_m"] / r["intl_prior_m"] - 1) * 100, 1))
    else:                                          # (MRK 2010-2013) Q4 2009: no GAAP split in the release (geo_later)
        us = intl = None
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1),
            "us_pct": us, "intl_pct": intl, "lc_pct": lc,
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": r["diluted_shares_m"]}
    for k, v in want.items():
        assert p[k] == v or (v is not None and p[k] is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    # exhibit 99.2's table adds up (U.S. plus foreign is total sales, in whole millions; its change is stated in whole percent)
    if "us_m" in r:
        assert abs(r["us_m"] + r["intl_m"] - r["rev_m"]) <= 1.5, (p["quarter"], "U.S. + foreign")
    gl = p.get("geo_later")
    if gl:      # (MRK 2010-2013) the later geography re-derives from its own figures
        assert gl["us_pct"] == round((gl["us_m"] / gl["us_prior_m"] - 1) * 100, 1)
        assert gl["intl_pct"] == round((gl["intl_m"] / gl["intl_prior_m"] - 1) * 100, 1)
        assert abs(gl["us_m"] + gl["intl_m"] - r["rev_m"]) <= 1.5, (p["quarter"], "later U.S. + international")
    assert abs(p["sales_pct"] - r["total_stated_pct"]) <= 0.55, (p["quarter"], "stated growth")


def geo(p, as_of):
    """A print's company-wide U.S. and international sales growth (each release's sales summary states both; (MRK 2010-2013) the
    Q4 2009 release prints no GAAP split, so n/r until the FY2009 10-K's revenues by area give it: geo_later)."""
    gl = p.get("geo_later")
    if gl and gl["published"] <= as_of:
        return gl["us_pct"], gl["intl_pct"], gl["note"], gl["source"]
    return p["us_pct"], p["intl_pct"], p["geo_note"], None


def _src_of_note(facts, h):
    """the sources the history's notes cite (the Q4 2007 release for 2007's test, the Q4 2008 release for 2008's)"""
    out = []
    if "2007" in h.get("eps_excluded", {}) or "2007" in h.get("eps_first_excluded", {}):
        out.append("MK10")
    if "Full-Year 2008 Non-GAAP EPS" in h["normalization"]:
        out.append("MK15")
    out += h.get("note_sources", [])         # (MRK 2010-2013) the Q4 releases whose reconciliations the excluded years' notes cite
    return out


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    dists = facts.get("distributions", [])
    encoded = {x["effective"] for x in dists} | {s["effective"] for s in facts.get("splits", [])}
    unencoded = sorted(d for d in yahoo if d not in encoded and d not in BASIS_SPLITS)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    # (no distribution record in MRK 2008-2009: Yahoo books no factor for the 2003 Medco Health spin-off, so its days are as traded)
    for x in [x for x in dists if x["effective"] <= as_of]:
        assert round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "Yahoo's distribution factor")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    facts = copy.deepcopy(facts)
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of and d not in encoded | BASIS_SPLITS], \
            (as_of, "an unencoded split or distribution inside the P/E window")
        for y, sid in list(v["eps_sources"].items()) + list(v["shares_sources"].items()):   # one basis with the 1999 split
            assert facts["sources"][sid]["published"] > max(BASIS_SPLITS), (y, sid, "a per-share fact on a pre-split basis")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    restated_ids = []
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:
        # (MRK 2010-2013) a later filing that revises a print (the 8-K of 2013-02-19 for Q4 2012) replaces its figures from its own
        # date (the JPM, SCHW and NFLX `restated` encoding)
        for r in [r for r in p.get("restated", []) if r["published"] <= as_of]:
            assert set(r) <= {"published", "source", "note", "raw", "pretax_margin", "pretax_margin_bp", "eps_q", "fy_actual"}, r
            p["raw"] = {**p["raw"], **r.get("raw", {})}
            p.update({k: v for k, v in r.items() if k in ("pretax_margin", "pretax_margin_bp", "eps_q")})
            if r.get("fy_actual"):
                p["fy_actual"] = {**p["fy_actual"], **r["fy_actual"]}
            p["eps_note"] = f'{p["eps_note"]}; {r["note"]}'
            restated_ids.append(r["source"])
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert not [s for s in facts.get("splits", []) if s["published"] <= as_of], \
        "a split record needs its on_basis reading decided first (none in MRK 2008-2009)"
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    tenk = h["fy_label"].replace("FY", "FY20")   # the 10-K the vintage's words come from: a Q4 release moves fy_label on before the year's 10-K is public
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a health care company in 2008-2009 (OFFSHORE is scoped to IT services;
    # the others are not live yet); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the MRK builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [c for c in facts.get("company_names", []) if c["published"] <= as_of]:
        sys.exit(f"{as_of}: the MRK builder has no encoding for a change of company name; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the 10-K vintage, once out, wins
            y = str(a["fy"])
            for ry, rr in a.get("restates", {}).items():   # (MRK 2010-2013) a year the Q4 release restates, from its date
                if ry in h["eps_normalized"] and rr.get("excluded"):
                    # (MRK 2022-2026) re-tested on its restated basis and distorted (the Q4 2021 release's FY2020 on continuing
                    # operations): it moves to the excluded years, its restated revenue and shares with it
                    h["eps_normalized"] = {k: v for k, v in h["eps_normalized"].items() if k != ry}
                    h["eps_excluded"] = {**h.get("eps_excluded", {}), ry: rr["excluded"]}
                    h["revenue_usd_b"] = {**h["revenue_usd_b"], ry: rr["revenue_usd_b"]}
                    h["diluted_shares_m"] = {**h["diluted_shares_m"], ry: rr["diluted_shares_m"]}
                    h["normalization"] = f'{h["normalization"]}; {rr["note"]}'
                elif ry in h["eps_normalized"]:
                    h["eps_normalized"] = {**h["eps_normalized"], ry: rr["eps"]}
                    h["normalization"] = f'{h["normalization"]}; {rr["note"]}'

            if a.get("excluded"):    # a distorted latest year leaves alone with its own days (the NKE FY2018 rule)
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded"]}
            else:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_us_pct=a["us_pct"], prev_fy_intl_pct=a["intl_pct"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # a distorted year excluded as the latest one that is no longer the latest (a Q4 print has added the next year) takes the years
    # before it with it: the history (EPS, revenue, shares) and the P/E window start after it (the ACN FY02, PFE 2003 and ABT 2006
    # rule; MRK's 2007 from the Q4 2008 print)
    for y in sorted(int(k) for k in h.get("eps_excluded", {})):
        # (MRK 2010-2013) only when a kept year follows it: otherwise starting the history after it would leave no year, so it stays
        # a gap with its own days out of the window (the NKE 'would leave neither' note, the MU encoding; MRK's 2009 while 2010 is
        # itself excluded); a cut drops the excluded years before it too
        if y < max(reported(h)) and [k for k in h["eps_normalized"] if int(k) > y]:
            note = h["eps_excluded"].pop(str(y))
            cut = lambda d: {k: v for k, v in d.items() if int(k) > y}
            earlier = {k: v for k, v in h.get("eps_excluded", {}).items() if int(k) < y}
            for k in earlier:
                h["eps_excluded"].pop(k)
            h.update(eps_normalized=cut(h["eps_normalized"]), revenue_usd_b=cut(h["revenue_usd_b"]),
                     diluted_shares_m=cut(h["diluted_shares_m"]), pe_window_start=f"{y + 1}-01-01",
                     eps_first_excluded={**h.get("eps_first_excluded", {}), **earlier,
                                         str(y): note.split("; as the latest year")[0] + "; not the latest year once the Q4 print "
                                                 "adds the next, it takes the years before it, so the history and the P/E window "
                                                 f"start with {y + 1} (the ACN FY02 and PFE 2003 rule)"},
                     normalization=(f'{h["normalization"]}; from the Q4 print that adds FY{(y + 1) % 100:02d}, FY{y % 100:02d} '
                                    f"takes the years before it"))
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    us_now, intl_now, geo_note, geo_src = geo(latest, as_of)
    prev = (geo(public[i - 1], as_of)[0], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    first_excl = {int(k): v for k, v in h.get("eps_first_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) <= {"fy", "published", "source", "doc", "eps_guide", "eps_quote", "eps_adj", "eps_adj_quote", "distorted",
                          "withdrawn", "extra_sources", "one_off_test", "rev_quote", "rev_guide_usd_b", "rev_growth_lc", "rev_note",
                          "rev_growth_nominal", "rev_fx_points", "rev_words", "rev_basis_note", "rev_growth_stated",
                          "rev_growth_note", "eps_basis_note", "adj_only"}, \
            (g["doc"], "a guide field with no encoding yet")            # (MRK 2014-2017) rev_basis_note; (MRK 2018-2021) the rest
    wd = [g for g in guides if "withdrawn" in g]
    live = [g for g in guides if not wd or g["published"] > wd[-1]["published"]]     # a withdrawal voids the earlier fields
    stated = lambda k: next((g for g in reversed(live) if k in g), None)
    ge, ga = stated("eps_guide"), stated("eps_adj")
    loss_guide = bool(ge) and sum(ge["eps_guide"]) / 2 <= 0
    bad_guide = bool(ge) and bool(ge.get("distorted"))
    if ge and not loss_guide and not bad_guide:
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_label = f"{fy_e} GAAP EPS, guide midpoint"
    else:   # no numeric GAAP EPS guide in force, or one with no usable P/E: the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[last_fy]
        why = (f"the GAAP EPS guide (${eps_rng(*ge['eps_guide'])}, {ge['doc']}) is a loss, which has no P/E" if loss_guide
               else f"the GAAP EPS guide (${eps_rng(*ge['eps_guide'])}, {ge['doc']}) fails the one-off test" if bad_guide
               else f"the {wd[-1]['doc']} ended the guide" if wd
               else f"the outlook gives non-GAAP EPS only ({ga['doc']}), no GAAP range" if ga and ga.get("adj_only")
               else "no numeric GAAP EPS guide yet")
        eps_label = (f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" +
                     "".join(f" (FY{y % 100:02d} is excluded: a distorted year)" for y in range(last_fy + 1, cur_fy)))
    # no revenue guide in numbers (every sales outlook is words): the latest quarter's sales growth excluding exchange, as the release
    # states it (the NKE, MSFT, BMY and LLY rule)
    q2 = latest["quarter"][:2]
    g_now = latest["lc_pct"]
    fwd = [g_now] * 2
    fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} sales growth ex-exchange"
    fwd_short, fwd_period = f"{q2} sales ex-FX", latest["quarter"]
    fwd_kind = f"no sales guide in numbers (the outlook is words): {latest['quarter']} {latest['lc_note']}"
    fy_rev_b = last_rev * (1 + g_now / 100)
    fy_rev_label = f"{latest['quarter']} sales growth ex-exchange, applied to the year"
    # (MRK 2010-2013) the revenue outlook, each from the latest guide that states one: FY2010 in dollars, read as growth on the last
    # full year's sales in the history (the PFE, UNH, LLY and HON rule; Schering-Plough in it as published); FY2012-FY2013 'at or near'
    # the last year's level at constant currency, read as 0% excluding exchange, then the 2013 updates' reported decline converted by
    # their stated exchange points (the V rule); FY2011 in words, no field (the latest quarter stands)
    gr = next((g for g in reversed(live) if "rev_guide_usd_b" in g or "rev_growth_lc" in g or "rev_words" in g), None)
    rev_bit = None
    if gr and "rev_growth_stated" in gr:
        # (MRK 2018-2021) the year's sales growth as the release states it in numbers wins over its dollar range (2021: after the
        # Organon distribution the range is continuing operations while the history's FY2020 sales hold Organon)
        fwd = list(gr["rev_growth_stated"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales growth guide", f"{fy_now} guide", fy_now
        fwd_kind = f"fiscal-year sales growth as stated, {fwd[0]:+.0f}% to {fwd[1]:+.0f}%: {gr['rev_growth_note']} ({gr['doc']})"
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} revenue guide midpoint"
        rev_bit = (f"sales growth {fwd[0]:+.0f}% to {fwd[1]:+.0f}% as stated ({gr['rev_growth_note']}), revenue "
                   f"${gr['rev_guide_usd_b'][0]:.1f}-{gr['rev_guide_usd_b'][1]:.1f}B: '{gr['rev_quote']}'")
    elif gr and "rev_guide_usd_b" in gr:
        assert max(rev) == cur_fy - 1, (as_of, "a dollar revenue guide needs the last full year's sales")
        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide", f"{fy_now} guide", fy_now
        fwd_kind = (f"fiscal-year revenue guide ${gr['rev_guide_usd_b'][0]:.1f}-{gr['rev_guide_usd_b'][1]:.1f}B on FY{(cur_fy - 1) % 100:02d}'s "
                    f"${last_rev:.3f}B, " + gr.get("rev_basis_note", "Schering-Plough in it as published") + f" ({gr['doc']})")
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} revenue guide midpoint"
        rev_bit = (f"revenue ${gr['rev_guide_usd_b'][0]:.1f}-{gr['rev_guide_usd_b'][1]:.1f}B ({fwd[0]:+.1f}% to {fwd[1]:+.1f}% on "
                   f"FY{(cur_fy - 1) % 100:02d}'s ${last_rev:.2f}B): '{gr['rev_quote']}'")
    elif gr and "rev_growth_lc" in gr:
        fwd = list(gr["rev_growth_lc"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide ex-exchange", f"{fy_now} guide", fy_now
        fwd_kind = f"fiscal-year sales outlook: {gr['rev_note']} ({gr['doc']})"
        fy_rev_b, fy_rev_label = last_rev * (1 + sum(fwd) / 200), f"{fy_now} sales outlook ex-exchange, applied to FY{(cur_fy - 1) % 100:02d}"
        rev_bit = f"sales '{gr['rev_quote']}' ({gr['rev_note']})"
    elif gr:
        rev_bit = f"revenue in words only, no field (the latest quarter stands): '{gr['rev_words']}'"
    if guides:
        bits = ([f"GAAP EPS ${eps_rng(*ge['eps_guide'])}" + (" (a loss: no P/E, so not used)" if loss_guide else "")]
                if ge else ["no GAAP EPS range in force"]) + \
               ([f"the company's non-GAAP EPS ${eps_rng(*ga['eps_adj'])} (shown only: it also removes the restructuring costs "
                 f"booked every year, {ga['doc']})"] if ga and cur_fy < 2010 else []) + \
               ([f"the company's non-GAAP EPS ${eps_rng(*ga['eps_adj'])} (shown only: it also removes the recurring amortization of "
                 f"acquired intangibles and the restructuring costs, {ga['doc']})"] if ga and cur_fy >= 2010 else []) + \
               ([f"the GAAP range's one-off test: {ge['one_off_test']}"] if ge and ge.get("one_off_test") else []) + \
               ([f"from the {ga['doc']}: {ga['adj_only']}" + (f"; the {ge['doc']}'s GAAP range stands, as no filing withdraws "
                 "it (the UNH, MMM and PCG reading)" if ge else "")]
                if ga and ga.get("adj_only") else []) + \
               ([f"the GAAP range's basis: {ge['eps_basis_note']}"] if ge and ge.get("eps_basis_note") else []) + \
               ([rev_bit] if rev_bit else []) + \
               ([f"GAAP range not used: {ge['distorted']}"] if bad_guide else []) + \
               ([f"withdrawn by the {wd[-1]['doc']}: {wd[-1]['withdrawn']}"] if wd else [])
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest declared quarterly rate, from the latest filing that states one ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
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
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))   # an excluded latest year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Lost patent protection and generic entry on its major products drive the decline, by the\n"
                "  company's own risk factors; the bear needs newer products and vaccines to stop covering them.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (MRK 2010-2013) CLOUD (live 2012-10-30) is read as out of scope (the fact sheet's theme_readings: its registered scope names no
    # pharmaceutical business, and no Merck 10-K of FY2009-FY2012 contains the word cloud); from its live date the 'why' quotes every
    # live theme's scope (the AMGN, LLY, NEM and ABT wording)
    # (MRK 2014-2017) a vintage that reads the live themes on its own 10-K's words (theme_reads) wins over the sheet's readings
    readings = h.get("theme_reads") or {k: v.replace("{tenk}", tenk) for k, v in facts.get("theme_readings", {}).items()}
    assert all(k == "OFFSHORE" or k in readings for _, k, _ in live), (as_of, "a live theme needs its scope reading for Merck first", live)
    why = h["why"]
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += ("; no disruption theme in the registry is live for a pharmaceutical company on this date (of the live themes, "
                f"{scopes}: " + "; ".join(f"{k} {readings[k]}" for _, k, _ in live if k in readings) + "), so the watch list is empty")
    deal_src = []
    for d in [d for d in facts.get("pending_deals", []) if d["published"] <= as_of]:
        if d.get("closed_by_distribution"):       # (MRK 2018-2021) the Organon spin-off: pending until its distribution's filing
            if not [x for x in dists if x["effective"] <= as_of]:
                why += f"; pending (text only until it closes): '{d['quote']}' ({facts['sources'][d['source']]['title'].split(' (')[0]})"
                deal_src.append(d["source"])
        elif not [x for x in facts.get("successor_issuers", []) if x["published"] <= as_of]:   # pending until its completion is filed
            why += f"; pending (text only until it closes): '{d['quote']}' ({facts['sources'][d['source']]['title'].split(' (')[0]})"
            deal_src.append(d["source"])
    for x in [x for x in facts.get("successor_issuers", []) if x["published"] <= as_of]:
        why += (f"; the listed MRK shares are the successor registrant's from {x['effective']}: '{x['quotes'][0]}' '{x['quotes'][1]}' "
                f"'{x['quotes'][2]}' ({x['reading']})")
        deal_src += x["sources"]
    for x in [x for x in dists if x["effective"] <= as_of]:    # (MRK 2018-2021) the Organon & Co. distribution
        why += f"; {x['note']}; {x['completed_note']}"
        deal_src.append(x["source"])
        for n in [n for n in x.get("later_notes", []) if n["published"] <= as_of]:
            why += f"; {n['note']}"
            deal_src.append(n["source"])
    cat3 = (f"(3) {fy_now} GAAP EPS guide ${eps_rng(*ge['eps_guide'])} ({ge['doc']})"
            + (": a loss, no P/E" if loss_guide else ": fails the one-off test, not used" if bad_guide else "")
            if ge else f"(3) A numeric {fy_now} GAAP EPS guide — none in force")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where restructuring costs and legal charges land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "before the close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public before the open)"

    company, exchange = h["company"], h["exchange"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + ([geo_src] if geo_src else []) + split_ids
           + [x["source"] for x in dists if x["effective"] <= as_of and window[0] < x["effective"]]
           + list(dict.fromkeys(_src_of_note(facts, h))) + deal_src
           + [x for g in guides for x in g.get("extra_sources", [])] + restated_ids)
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, MRK and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/MRK/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "us_pct", "intl_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    latest_view = {**latest, "us_pct": us_now, "intl_pct": intl_now}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = (f"U.S. and international sales: {geo_note}; sales growth ex-exchange {latest['lc_pct']:+.1f}% ({latest['lc_note']})"
               + (f"; {latest['eps_note']}" if latest.get("eps_note") else "")
               + (f"; {latest['note']}" if latest.get("note") else ""))
    excl_text = "".join(f"; FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) + \
                "".join(f"; before the history: {t}" for y, t in sorted(first_excl.items()))
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest segment: the Pharmaceutical segment
    sw, gw_basis = "sales", "sales"
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
MRK Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: MRK)  ·  {h["business_line"]}
Generated by retro/build_mrk.py from retro/facts/MRK.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "MRK"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); pharmaceutical signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's adjusted close x{fx:g})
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{excl_text}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest_view.get(k) for k in latest_keys})}
PREV_US         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no pre-tax margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% (U.S. {pv(h['prev_fy_us_pct'])}, international {pv(h['prev_fy_intl_pct'])}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and short-term investments ${h['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(latest["cash_return_text"])}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MRK)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("MRK"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
