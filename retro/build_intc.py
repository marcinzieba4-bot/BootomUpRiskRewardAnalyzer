#!/usr/bin/env python3
"""
Build INTC retrospective models from the dated fact sheet (retro/facts/INTC.json).

The INTC sibling of build_mu.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics,
with the AVGO, NVDA and MU semiconductor signals and Intel's own rule-T thresholds (retro/templates/intc_engine.py.tmpl). For each
as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's INTC series: its last split factor is
     2000-07-31, so every close from then on is the close as traded, and the window's earlier days are on the basis of the
     per-share figures the 10-Ks of FY2002 on report),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Intel's fiscal year ends on the last Saturday in December (FY2007: 2007-12-29; FY2008: 2008-12-27). The method r2 inputs map as
follows (retro/README.md, "INTC"; decided before any INTC model was built or scored):
  - EPS: GAAP diluted EPS, each year from the latest filing that reports it (Intel published no EPS excluding one-offs for any year
    of the history, and no year meets the AAPL FY2002 test or its mirror), so the history is ten full years and the window ten years;
    a quarter's EPS is the company's figure excluding only the EC fine where the release prints it (Q2 2009; the ACN rule);
  - current-FY EPS: no filing of the period gives an EPS guide, so the last full year in the history stands (the rollover rule);
  - forward revenue growth: the next quarter's revenue as each release's Business Outlook states it, a dollar range or a figure plus
    or minus a dollar amount, and an 8-K that updates it or gives the quarter's preliminary revenue is a guide of its own (the NVDA
    and MU level rule), read against the year-ago quarter from its own release; the Q4 2008 and Q1 2009 releases give no revenue
    outlook (their internal revenue plans are "not a part of Outlook"), words, display only, so the latest quarter's revenue growth
    stands in (the UNP rule);
  - guided margin step: none (the gross-margin outlooks are not an operating margin: the AAPL gross-margin rule); the margin signal
    uses the latest quarter's operating-margin change;
  - the dividend: the quarterly rate the board approved, from the filing that first states it (each 10-K's declared rate, and the
    8-Ks of 2007-11-15, 2008-03-20 and 2009-11-16).
The kind is DURABLE: no Intel 10-K of FY2006-FY2008 calls its own business cyclical (the MU rule). No disruption theme in
taxonomy_eras.json is live for a microprocessor maker in 2008-2009, so the builder refuses events until a theme encoding is decided.

From 2010 (retro/README.md, "INTC 2010-2013"): FY2008 and FY2009 are the company's figures excluding only their listed one-offs from the
Q4 2009 release (a Q4 print's 'prior_eps' restates the year before from its date, the UPS encoding; the later vintages carry both); a
print its own later filing restates takes the restated figures from that filing's date (the JPM, SCHW and NFLX 'restated' encoding:
Q4 2010, the FY2010 10-K's chipset charge); from CLOUD's live date in taxonomy_eras.json the "why" quotes its scope and the vintage's own
cloud words (out of scope: the cloud is a market Intel's data center products serve, the AVGO FY2012 and NVDA FY2013 reading).

From 2014 (retro/README.md, "INTC 2014-2017"): from the Q4 2016 release Intel guides the fiscal year in its Business Outlook's GAAP
column, so current-FY EPS is the latest GAAP EPS guide's midpoint (the CRM, LLY and HON rule) and the guided operating margin is the
GAAP operating income guide over the year's guided revenue (a point, a range's midpoint, or 'Flat' as 0% on the last full year: the
UNH derived-margin rule), method r2's guided step from the last full year's GAAP operating margin; the non-GAAP columns display only.
From ECOMMERCE's live date the "why" also reads ECOMMERCE, STREAMING and ENERGY_TRANSITION on the vintage's own words (out of scope:
no Intel 10-K names e-commerce or streaming, and its climate words are a regulatory cost of its own manufacturing).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Intel released after the close, so a print is dated the next trading day; on a Friday that is
the week's last trading day, and the print meets its close (public before the open; the AVGO rule).

Output goes to staging/retrospective/INTC until the series is added to the archive (--out archive/retrospective/INTC).

Usage
  python3 retro/build_intc.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_intc.py 2008-01-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/INTC/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "INTC.json")
TAXONOMY = os.path.join(HERE, "taxonomy_eras.json")
NO_THEME = "no theme in taxonomy_eras.json is live for a microprocessor maker (OFFSHORE is scoped to IT services)"
ENGINE = os.path.join(HERE, "templates", "intc_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "INTC")
# Yahoo's INTC split factors (all two-for-one, before every per-share figure the fact sheet reads); any other factor needs its encoding
YAHOO_SPLITS = {"1993-06-07", "1995-06-19", "1997-07-14", "1999-04-12", "2000-07-31"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-55, -21, 12, 20), "gross_margin": (-2790, -1330, 130, 700), "opex_gap": (35, 19, 4, -9),
                     "inventory_gap": (91, 47, 3, -18), "op_margin": (-4610, -2230, 140, 860)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)
# the guide fields this builder has an encoding for (the MU and NVDA level fields: a range as stated, or a figure plus or minus a
# dollar amount, 'level_pm_m'; or words, display only); any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "level_center_m", "level_pm_m", "level_pm_pct",
              "prior_label", "prior_sales_m", "prior_source", "yoy_pct", "quote", "display", "words",
              "level_point"}              # (INTC 2018-2021) 'Approximately' a figure: a point
# (INTC 2014-2017) the fiscal-year guide fields: the GAAP EPS outlook (a figure plus or minus cents or a percent) and the GAAP operating
# income on the year's guided revenue; any other field needs its encoding decided first
FY_GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_center", "eps_pm", "eps_pm_pct", "eps_range", "eps_row", "op_income_m",
                 "op_income_row", "revenue_m", "revenue_row", "revenue_basis", "op_margin", "pending",
                 # (INTC 2018-2021) an 'Approximately' EPS point, the GAAP operating margin as stated, a gross margin instead (display
                 # only, no step), a one-off the guide's own words say it includes, and a release that gives no full-year guidance
                 "eps_point", "op_margin_row", "op_margin_stated", "gross_margin_row", "one_off_in", "withdrawn",
                 "nongaap_why"}             # (INTC 2022-2026) what the guide's non-GAAP columns remove, in the guide's own year
# (INTC 2014-2017) the live themes this builder has a reading for (OFFSHORE scoped to IT services; CLOUD from 2012-10-30; ECOMMERCE,
# STREAMING and ENERGY_TRANSITION from 2015, read on each vintage's own words); any other needs its reading decided first
THEME_READINGS = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",
                  "EV", "CRYPTO",           # (INTC 2018-2021) EV from 2020-01-01, CRYPTO from 2020-10-21
                  "GENAI", "GLP1"}          # (INTC 2022-2026) GENAI from 2022-11-30, GLP1 from 2023-08-08: only on a vintage with its
                                            # 'theme_reading' (every live theme read on its own 10-K's words)


def fiscal_year_end(n):
    """Intel's fiscal year n ends on the last Saturday in December of calendar year n (the FY2007 10-K: 'a 52- or 53-week fiscal
    year that ends on the last Saturday in December')."""
    d = dt.date(n, 12, 31)
    return d - dt.timedelta((d.weekday() - 5) % 7)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to."""
    d = dt.date.fromisoformat(day)
    return d.year if d <= fiscal_year_end(d.year) else d.year + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "revenue":
        return round(pct(*r["revenue_m"]) + 0.0, 2)
    if k == "gross_margin":
        (g0, g1), (a0, a1) = r["gross_margin_m"], r["revenue_m"]
        return round((g1 / a1 - g0 / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_m"], r["revenue_m"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    if k == "opex_gap":
        (d0, d1), (s0, s1), (a0, a1) = r["rd_m"], r["sga_m"], r["revenue_m"]
        return round(pct(d0 + s0, d1 + s1) - pct(a0, a1) + 0.0, 2)
    (i0, i1), (a0, a1) = r["inventory_m"], r["revenue_m"]
    return round(pct(i0, i1) - pct(a0, a1) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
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
    """Re-derive a print's margins, growth and gaps from its raw published figures ($ millions; they must match the fact sheet)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    ox, ox0 = r["rd_m"] + r["sga_m"], r["rd_prior_m"] + r["sga_prior_m"]
    want = dict(sales_pct=r1(pct(r["sales_prior_m"], r["sales_m"])), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_m"], r["sales_m"])),
                inventory_pct=r1(pct(r["inventory_prior_m"], r["inventory_m"])),
                inventory_gap_pp=r1(pct(r["inventory_prior_m"], r["inventory_m"]) - pct(r["sales_prior_m"], r["sales_m"])))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def check_guide(g):
    """A next-quarter revenue guide: a dollar level (a range as stated, or a figure plus or minus a dollar amount or a percent), read
    against the year-ago quarter (the NVDA level rule); or words, display only."""
    if "words" in g:              # words only: no figure, display only
        assert not set(g) & {"level_m", "yoy_pct"}, (g["doc"], "a words-only guide carries no number")
        return
    assert g.get("level_stated"), (g["doc"], "a numeric guide must be a stated dollar level")
    c, pm, pmp = g.get("level_center_m"), g.get("level_pm_m"), g.get("level_pm_pct")
    if g.get("level_point"):      # (INTC 2018-2021) 'Approximately' a figure: a point
        assert pm is None and pmp is None, g["doc"]
        lv = [round(c, 2), round(c, 2)]
    elif c is not None and pm is not None:
        lv = [round(c - pm, 2), round(c + pm, 2)]
    elif c is not None:
        lv = [round(c * (1 - pmp / 100), 2), round(c * (1 + pmp / 100), 2)]
    else:
        lv = g["level_m"]
    assert lv == g["level_m"] and lv[0] <= lv[1], (g["doc"], lv)
    assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")


def check_fy_guide(g):
    """(INTC 2014-2017) a fiscal-year guide: the EPS range re-derived from its center and band, the margin from its figures."""
    assert set(g) <= FY_GUIDE_KEYS, (g["doc"], "a fiscal-year guide field with no encoding yet; decide one first")
    if "withdrawn" in g:          # (INTC 2018-2021) no full-year guidance given: the record carries no figure
        assert set(g) == {"fy", "published", "source", "doc", "withdrawn"}, g["doc"]
        return
    c, pm, pmp = g["eps_center"], g.get("eps_pm"), g.get("eps_pm_pct")
    if g.get("eps_point"):
        assert pm is None and pmp is None, g["doc"]
        lo = hi = c
    else:
        lo, hi = (c - pm, c + pm) if pm is not None else (c * (1 - pmp / 100), c * (1 + pmp / 100))
    assert [round(lo, 4), round(hi, 4)] == g["eps_range"] and lo > 0, (g["doc"], "eps range")
    if g.get("op_margin_stated"):   # (INTC 2018-2021) the GAAP operating margin as stated
        assert g["op_margin_row"] and g["op_margin"] > 0, g["doc"]
    elif g.get("op_margin") is None:  # (INTC 2018-2021) a gross margin guide only: no step
        assert g["gross_margin_row"], g["doc"]
    else:
        assert round(g["op_income_m"] / g["revenue_m"] * 100, 3) == g["op_margin"], (g["doc"], "margin")


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose share basis predates it and multiplies share counts by it (the NVDA helper; every per-share figure INTC reads is on the
    basis after Intel's last split, so this is the identity unless a split is added)."""
    f = copy.deepcopy(facts)
    splits = [s for s in f.get("splits", []) if s["effective"] <= as_of]
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    for v in f["history_vintages"]:
        basis = lambda y: v.get("share_basis", {}).get(y, v["published"])
        v["eps_normalized"] = {y: e / k(basis(y)) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: n * k(basis(y)) for y, n in v["diluted_shares_m"].items()}
        notes = []
        for s in splits:
            restated = [y for y in sorted(v["eps_normalized"]) if basis(y) < s["effective"]]
            if restated:
                notes.append(f"per share ÷{s['ratio']:g} for the split effective {s['effective']} ({s['source']}) on "
                             f"FY{restated[0][2:]}-FY{restated[-1][2:]}")
        v["split_note"] = "; ".join(notes)
    for p in f["prints"]:
        r = k(p["published"])
        p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r, p["eps_q_prior"] / r, p["diluted_shares_m"] * r
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is not None:
            p["fy_actual"]["eps_normalized"] /= r
        if p.get("fy_actual"):
            p["fy_actual"]["diluted_shares_m"] *= r
    for d in f.get("dividends", []):
        d["quarterly"] /= k(d["published"])
    for v in f["history_vintages"]:
        if v.get("dividend_annual") is not None:
            v["dividend_annual"] /= k(v["published"])
    return f, [s["source"] for s in splits]


def as_restated(p, as_of):
    """(INTC 2010-2013) a print its own later filing restates takes the restated figures from that filing's date (the JPM, SCHW and
    NFLX 'restated' encoding): Q4 2010, the FY2010 10-K's chipset charge."""
    r = p.get("restated")
    if not r or r["published"] > as_of:
        return p
    q = {**p, "raw": {**p["raw"], **r["raw"]}, "eps_q": r["eps_q"], "restated_note": r["note"], "restated_sources": r["sources"]}
    for k in ("gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "inventory_b", "inventory_pct", "inventory_gap_pp"):
        if k in r:
            q[k] = r[k]
    if "inventory_m" in r["raw"]:
        q["inventory_note"] = q["inventory_note"].replace(f"inventories ${p['raw']['inventory_m']:,.0f}M", f"inventories ${r['raw']['inventory_m']:,.0f}M")
    check_print(q)
    return q


def _usd_b(x):
    return f"${x:.3f}B" if x >= 0 else f"$({-x:.3f})B"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart("INTC")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    assert yahoo_splits == YAHOO_SPLITS, ("a Yahoo split factor with no encoding yet; decide one first", sorted(yahoo_splits - YAHOO_SPLITS))
    assert fx == 1.0, (as_of, "no split after 2000-07-31 is encoded")
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    # a guide public on AS_OF may carry only encoded fields
    for g in [g for g in facts.get("guides", []) if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first")
        check_guide(g)
    for g in [g for g in facts.get("fy_guides", []) if g["published"] <= as_of]:
        check_fy_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    facts = {**facts, "prints": [as_restated(p, as_of) if p["published"] <= as_of else p for p in facts["prints"]]}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it); a year excluded from the EPS history ('eps_excluded') is still reported
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a microprocessor maker in 2008-2009 (OFFSHORE is scoped to IT services):
    # the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the INTC builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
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
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            if "prior_eps" in a:     # (INTC 2010-2013) the year before, as the Q4 release first prints it (from the release's date)
                b = a["prior_eps"]
                yb = str(b["fy"])
                assert b["fy"] == a["fy"] - 1 and h["eps_normalized"][yb] == b["was"], (as_of, p["quarter"], "prior_eps")
                h.update(eps_normalized={**h["eps_normalized"], yb: b["eps"]},
                         normalization=f'{h["normalization"]}; FY{yb[2:]} ${b["eps"]:.2f} from {p["source"]} ({p["published"]}): {b["note"]}')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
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

    # ── current-FY EPS: the latest fiscal-year GAAP EPS guide's midpoint (INTC 2014-2017: from the Q4 2016 release); with none, the last
    # full year's EPS stands (the rollover rule) ──
    fyg = [g for g in facts.get("fy_guides", []) if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = None
    if fyg and "withdrawn" in fyg[-1]:   # (INTC 2018-2021) the latest release gives no full-year guidance: every earlier guide of the
        wd = fyg[-1]                     # year is void (the PYPL, UPS, SYK and MMM 'withdrawn' encoding)
    fyg = [g for g in fyg if "withdrawn" not in g and not any(w["published"] >= g["published"] for w in fyg if "withdrawn" in w)]
    fg = fyg[-1] if fyg else None
    eps_now = fg["eps_center"] if fg else eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = (f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (FY" +
                       ", FY".join(f"{y % 100:02d}" for y in range(last_fy + 1, cur_fy)) + " excluded)") if cur_fy > last_fy + 1 else eps_label
    if wd:
        eps_label = eps_label_short = (f"{fy_e}: the {wd['doc']} gives no full-year guidance ('{wd['withdrawn']}'), so the earlier guide "
                                       f"is void and FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
    if fg and fg.get("eps_point"):
        eps_label = eps_label_short = f"{fy_e}: GAAP EPS guide approximately ${money(fg['eps_center'])}, a point ({fg['doc']})"
    elif fg:
        band = f"±${fg['eps_pm']:.2f}" if fg.get("eps_pm") is not None else f"±{fg['eps_pm_pct']:g}%"
        eps_label = eps_label_short = (f"{fy_e}: GAAP EPS guide ${money(fg['eps_center'])} {band} "
                                       f"(${money(fg['eps_range'][0])}-${money(fg['eps_range'][1])}), the midpoint ({fg['doc']})")
    # ── forward revenue growth: the latest numeric guide in a filing for the quarter after the latest print, as growth on the year-ago
    # quarter (the NVDA and MU level rule); with none in scope, the latest quarter's revenue growth (the UNP rule) ──
    live = [g for g in facts.get("guides", []) if g["published"] <= as_of and g.get("quarter") == next_q]
    qg = [g for g in live if g.get("level_stated")]
    words = [g for g in live if "words" in g]
    w = words[-1] if words else None
    guide_ids = []
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        lvl = f"${g['level_m'][0]:,.1f}M" if g["level_m"][0] == g["level_m"][1] else f"${g['level_m'][0]:,.1f}M-${g['level_m'][1]:,.1f}M"
        stated = (f"approximately ${g['level_center_m']:,.1f}M, a point" if g.get("level_point") else
                  f"${g['level_center_m']:,.1f}M ±${g['level_pm_m']:,.1f}M, i.e. {lvl}" if g.get("level_pm_m") is not None else
                  f"${g['level_center_m']:,.1f}M ±{g['level_pm_pct']:g}%, i.e. {lvl}" if g.get("level_center_m") is not None else lvl)
        later_words = (f"; restated in words in the {w['doc']}: '{w['words']}' (the last numeric range stands, the ACN rule)"
                       if w and w["published"] > g["published"] else "")
        fwd_label = f"{next_q} revenue guide ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} guide YoY", next_q
        guide_text = (f"{next_q} outlook ({g['doc']}): revenue {stated} ('{g['quote']}') against {g['prior_label']}'s "
                      f"${g['prior_sales_m']:,.1f}M: {_range(fwd)} YoY; display only: {g['display']}{later_words}; "
                      + ("no fiscal-year revenue, EPS or margin guide" if not fg and not wd else "{FYG}"))
        cat3 = f"(3) The {next_q} guide — revenue {stated} ({_range(fwd)} YoY): Intel guides one quarter at a time, in revenue"
        guide_ids = [g["source"], g["prior_source"]] + ([w["source"]] if later_words else [])
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        guide_text = (f"{next_q}: no revenue guide in numbers in any filing"
                      + (f"; the {w['doc']}'s outlook gives none: '{w['words']}' (the plan 'is not a part of Outlook', its own words: "
                         "display only, no field)" if w else "")
                      + "; the latest quarter's revenue growth stands in (the UNP rule); "
                      + ("no fiscal-year revenue, EPS or margin guide" if not fg and not wd else "{FYG}"))
        cat3 = (f"(3) A {next_q} revenue guide — none in any filing" + (f"; the {w['doc']} says '{w['words']}'" if w else ""))
        guide_ids = [w["source"]] if w else []
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter
    fy_margin_base = h["prev_fy_op_margin"]
    if wd and not fg:   # (INTC 2018-2021) the year's guidance not provided
        guide_text = guide_text.replace("{FYG}", f"{fy_now}: the {wd['doc']} gives no full-year guidance ('{wd['withdrawn']}'): the "
                                        "earlier fiscal-year guide is void (no EPS guide, no guided margin step)")
    if fg and fg.get("op_margin_stated"):   # (INTC 2018-2021) the GAAP operating margin as stated, the guided step
        margin_guided, fy_margin_base = True, fg["op_margin"]
        pend = f"; it includes the then pending deal, as published ('{fg['pending']}')" if fg.get("pending") else ""
        guide_text = guide_text.replace("{FYG}", (
            f"{fy_now} outlook ({fg['doc']}), the GAAP column: '{fg['eps_row']}' ("
            + (f"a point, {fy_e}" if fg.get("eps_point") else f"the midpoint ${money(fg['eps_center'])} is {fy_e}") + "); "
            f"'{fg['op_margin_row']}' is a {fg['op_margin']:g}% GAAP operating margin, the guided step from {h['fy_label']}'s "
            f"{h['prev_fy_op_margin']:.2f}%{pend}; the non-GAAP columns display only (they remove the amortization of "
            f"acquisition-related intangibles, which recurs); the fiscal-year revenue outlook ('{fg['revenue_row']}') display only (the "
            "next-quarter guide is BASE)"))
    elif fg and fg.get("op_margin") is None:   # (INTC 2018-2021) a gross margin guide: no step
        one = f"; the guide includes a one-off, as published ('{fg['one_off_in']}')" if fg.get("one_off_in") else ""
        head_ = (f"{fy_now} outlook ({fg['doc']}), the GAAP column: '{fg['eps_row']}' (a point, {fy_e}){one}; '{fg['gross_margin_row']}' is "
                 "a gross margin, not an operating margin: no guided step (the AAPL gross-margin rule); ")
        if fg.get("nongaap_why"):   # (INTC 2022-2026) the guide's own non-GAAP basis, and the revenue outlook's basis
            tail_ = (f"{fg['nongaap_why']}; the fiscal-year revenue outlook ('{fg['revenue_row']}', {fg['revenue_basis']}) display only "
                     "(the next-quarter guide is BASE)")
        else:
            tail_ = ("the non-GAAP columns display only "
                     f"(they exclude the NAND business and remove recurring amortization); the fiscal-year revenue outlook ('{fg['revenue_row']}') "
                     "display only (the next-quarter guide is BASE)")
        guide_text = guide_text.replace("{FYG}", head_ + tail_)
    elif fg:   # (INTC 2014-2017) the fiscal-year outlook: GAAP EPS (above) and the guided operating margin, the GAAP operating income guide
             # over the year's guided revenue (the UNH derived-margin rule), stepped from the last full year's GAAP operating margin
        margin_guided, fy_margin_base = True, fg["op_margin"]
        pend = f"; it includes the then pending deal, as published ('{fg['pending']}')" if fg.get("pending") else ""
        guide_text = guide_text.replace("{FYG}", (
            f"{fy_now} outlook ({fg['doc']}), the GAAP column: '{fg['eps_row']}' (the midpoint ${money(fg['eps_center'])} is {fy_e}); "
            f"'{fg['op_income_row']}' on '{fg['revenue_row']}' ({fg['revenue_basis']}: ${fg['revenue_m']:,.0f}M) is a "
            f"{fg['op_margin']:.2f}% operating margin, the guided step from {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}% (derived, the "
            f"UNH rule){pend}; the non-GAAP columns display only (they remove the amortization of acquisition-related intangibles, which "
            "recurs); the fiscal-year revenue outlook display only (the next-quarter guide is BASE)"))
    assert "{FYG}" not in guide_text

    # ── dividend: the latest quarterly rate the board approved, from the filing that first states it (the 8-Ks), else the vintage's ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
    if h["dividend_annual"] is not None:
        divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── listing: the NASDAQ Global Select Market on every date (no listing change in the fact sheet; display only) ──
    listing = [x for x in facts.get("listings", []) if x["published"] <= as_of and x["effective"] <= as_of]
    exchange = listing[-1]["exchange"] if listing else h["exchange"]
    listing_ids = [listing[-1]["source"]] if listing else []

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
    # the window: up to ten years (no year is excluded, so no start is set)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    # an excluded year's own days leave the window (the r2 rule's "the window starts after it", for a year that is not the first)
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A PC downturn shows up in the next quarter's revenue outlook and in\n"
                "  inventories first; the bear needs it in gross margin as well.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} "
            f"({latest['inventory_gap_pp']:+.1f}pp): factory loading and write-offs follow if orders slow")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # only a print public before the open can meet AS_OF's close: Intel released after the previous day's close, so a print dated
    # AS_OF occurs only in a week with no trading day after it (a Friday)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    why = h["why"]
    cloud = json.load(open(TAXONOMY, encoding="utf-8"))["themes"]["CLOUD"]
    taxo0 = json.load(open(TAXONOMY, encoding="utf-8"))["themes"]
    if h.get("theme_reading"):   # (INTC 2022-2026) every live theme read on the vintage's own 10-K words, each out of scope
        tr = h["theme_reading"]
        live0 = sorted((t["live_from"], k, t["scope"]) for k, t in taxo0.items() if t["live_from"] <= as_of and k != "OFFSHORE")
        assert all(k in tr for _, k, _ in live0), (as_of, "a live theme needs the vintage's reading", live0)
        why = (f"{why}; of the themes in taxonomy_eras.json live on this date, OFFSHORE is scoped to IT services and the others are read "
               f"on the FY20{vintages[-1]['fy_label'][2:]} 10-K's own words, each out of scope, so the watch list is empty: "
               + "; ".join(f"{k} (live from {d}, scoped to '{sc}'): {tr[k]}" for d, k, sc in live0))
    elif as_of >= cloud["live_from"] and h.get("cloud_market"):   # (INTC 2018-2021) the vintage's words on the shift to the cloud
        assert NO_THEME in why, as_of
        why = why.replace(NO_THEME, f"the one theme in taxonomy_eras.json live besides OFFSHORE (scoped to IT services) is CLOUD (live "
                          f"from {cloud['live_from']}, scoped to '{cloud['scope']}'), read as out of scope: the FY20{vintages[-1]['fy_label'][2:]} "
                          f"10-K names the move of workloads to the cloud ('{h['cloud_quote']}') and the cloud service providers among its "
                          f"own data center customers ('{h['cloud_market']}'): a shift between Intel's own customers, not a substitute for "
                          "its products (the AVGO FY2012 and NVDA FY2013 reading)")
    elif as_of >= cloud["live_from"]:   # (INTC 2010-2013) CLOUD is live: its scope and the vintage's own cloud words, out of scope
        assert NO_THEME in why and h.get("cloud_quote"), (as_of, "the vintage needs its cloud words")
        why = why.replace(NO_THEME, f"the one theme in taxonomy_eras.json live besides OFFSHORE (scoped to IT services) is CLOUD (live "
                          f"from {cloud['live_from']}, scoped to '{cloud['scope']}'), read as out of scope: the FY20{vintages[-1]['fy_label'][2:]} 10-K "
                          f"names the cloud as a market Intel's own data center products serve ('{h['cloud_quote']}'), not a substitute "
                          "for them (the AVGO FY2012 and NVDA FY2013 reading)")
    taxo = json.load(open(TAXONOMY, encoding="utf-8"))["themes"]
    live = sorted((t["live_from"], k, t["scope"]) for k, t in taxo.items() if t["live_from"] <= as_of)
    assert {k for _, k, _ in live} <= THEME_READINGS, (as_of, "a live theme needs its reading for Intel first", live)
    more = [(d, k, sc) for d, k, sc in live if k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO")]
    assert h.get("theme_reading") or not {k for _, k, _ in live} & {"GENAI", "GLP1"}, (as_of, "GENAI and GLP1 need a theme_reading")
    if more and not h.get("theme_reading"):   # (INTC 2014-2017) the themes live from 2015, read on the vintage's own words
        tw = h["theme_words"]
        named = [f"{k} (live from {d}, scoped to '{sc}')" for d, k, sc in more]
        named = named[0] if len(named) == 1 else ", ".join(named[:-1]) + " and " + named[-1]
        ks = {k_ for _, k_, _ in more}
        absent = [w for w, k in (("e-commerce", "ECOMMERCE"), ("streaming", "STREAMING")) if k in ks and not tw.get(k)]
        assert set(absent) <= set(tw["absent"]), (as_of, absent)
        new = "STREAMING" in tw      # (INTC 2018-2021) the vintage's own words only
        fyv = f"the FY20{vintages[-1]['fy_label'][2:]} 10-K"
        bits = ([f"no Intel 10-K to this date names {' or '.join(absent)}"] if absent and not new else
                [f"{fyv} does not name {' or '.join(absent)}"] if absent else [])
        if "STREAMING" in ks and tw.get("STREAMING"):   # (INTC 2018-2021) the FY2017 10-K's streaming words
            bits.append(f"the FY20{vintages[-1]['fy_label'][2:]} 10-K's streaming words are a use of the PCs Intel's processors go into "
                        f"('{tw['STREAMING']}'), not a pay-TV business it holds")
        if "ENERGY_TRANSITION" in {k for _, k, _ in more}:
            bits.append(f"the FY20{vintages[-1]['fy_label'][2:]} 10-K's climate words are a regulatory cost of Intel's own manufacturing "
                        f"('{tw['ENERGY_TRANSITION']}'), not reserves or refining it holds (the TRGP and WMB reading)")
        if "EV" in ks:   # (INTC 2018-2021) EV from 2020-01-01, on the vintage's own words
            assert "electric vehicles" in tw["absent"] and tw.get("EV"), as_of
            bits.append(f"{fyv} does not name electric vehicles, and its automotive words are Mobileye's driver assistance and "
                        f"autonomous driving ('{tw['EV']}'), sold to automakers whatever the powertrain, not an ICE powertrain, parts or "
                        "fuel business")
        if "CRYPTO" in ks:   # (INTC 2018-2021) CRYPTO from 2020-10-21
            assert {"cryptocurrency", "blockchain"} <= set(tw["absent"]), as_of
            bits.append(f"{fyv} does not name cryptocurrency or blockchain (Intel's 'cryptography' is a processor feature), and Intel "
                        "is no payments network, bank, exchange or remittance business")
        one = "the one theme in taxonomy_eras.json live besides OFFSHORE (scoped to IT services) is CLOUD"
        assert one in why, as_of
        why = why.replace(one, "of the themes in taxonomy_eras.json live besides OFFSHORE (scoped to IT services), CLOUD")
        why += f"; {named} {'is' if len(more) == 1 else 'are'} read as out of scope too: " + ", and ".join(bits)
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + guide_ids + ([dividend_src] if dividend_src else []) + split_ids + listing_ids
           + (latest.get("restated_sources") or []) + ([fg["source"]] if fg else []) + ([wd["source"]] if wd and not fg else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, INTC and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/INTC/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gross_margin", "gross_margin_bp", "op_margin",
                   "op_margin_bp", "opex_pct", "opex_gap_pp", "inventory_b", "inventory_pct", "inventory_gap_pp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['inventory_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + (f"; {latest['restated_note']}" if latest.get("restated_note") else ""))
    cash_return = latest["cash_return_text"] or h["cash_return_text"]
    listing_note = f"; {listing[-1]['note']}" if listing else ""
    R = repr
    head = f'''#!/usr/bin/env python3
"""
INTC Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Nasdaq: INTC)  ·  {h["business_line"]}
Generated by retro/build_intc.py from retro/facts/INTC.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "INTC"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); semiconductor signals with "
               "Intel's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only{listing_note}
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{"; " + h["split_note"] if h.get("split_note") else ""}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label_short}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the next-quarter revenue guide as growth on the year-ago quarter (the NVDA level rule)" if qg else "no revenue guide in any filing: the latest quarter's revenue growth (the UNP rule)"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: the GAAP operating margin guide as stated, stepped from the last full year's (method r2's guided step)" if margin_guided and fg.get("op_margin_stated") else "True: the GAAP operating income guide over the guided revenue, stepped from the last full year's (the UNH rule)" if margin_guided else "False: no margin guide, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Cash and short-term investments ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {_usd_b(h['fcf_b'])} ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/INTC)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("INTC"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
