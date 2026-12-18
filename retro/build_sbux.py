#!/usr/bin/env python3
"""
Build SBUX retrospective models from the dated fact sheet (retro/facts/SBUX.json).

Starbucks Corporation, Nasdaq: SBUX (CIK 829224), a specialty-coffee retailer. The ADBE sibling (build_adbe.py, itself the CRM
builder with a fiscal calendar) with Starbucks' fiscal calendar and fields: the same frozen rules (retro method r2), the same weekly
dates and the same market statistics, and a signal set of its own (retro/templates/sbux_engine.py.tmpl): the four growth rates the
FY2007 10-K's risk factors name (comparable store sales, net revenues, earnings per share, net new store openings) and the operating
margin, with Starbucks' own rule-T thresholds over fiscal 1998-2007. For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's series is adjusted for the 2015 split after every
     date, so every 2008-2009 close is Yahoo's x2, the price as traded; per-share facts published before the 2001 and 2005 splits are
     put on the AS_OF basis: on_basis),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Starbucks' fiscal year ends on the Sunday closest to September 30 (FY2008: October 1, 2007 to September 28, 2008); each fiscal year's
end is in the fact sheet (fiscal_calendar.fy_ends), from the 10-Ks' own words. The method r2 inputs map as follows (retro/README.md,
"SBUX"; decided before any SBUX model was built or scored):
  - EPS: diluted EPS before the cumulative effect of an accounting change, each year from the latest filing that reports it (the
    five-year selected data), on the AS_OF share basis; fiscal 2008 and 2009 at the company's figures excluding restructuring and
    other transformation charges (the ACN rule; $0.71 and $0.80 against GAAP $0.43 and $0.52); no other year is near the AAPL FY2002
    test or its mirror; the history holds the ten fiscal years to the latest one (a Q4 print's year keeps it at ten);
  - current-FY EPS: the midpoint of the fiscal-year EPS range from the latest guide public on AS_OF that states one, after the last
    withdrawal of the field ('withdrawn': the fields a guide voids for its fiscal year); a range stated as growth on a published base
    ('eps_growth' with 'eps_growth_base') converts on it (the UPS rule); words and one-sided bounds give no field; with none, the last
    full year's EPS stands (the rollover rule);
  - forward revenue growth: the next quarter's revenue guide (a growth figure; the preliminary-results 8-K's estimate for the quarter
    just ended is that quarter's guide, the TMO and AMD rule), else the fiscal-year revenue growth guide (method r2's fallback: no
    next-quarter guide), else the latest quarter's revenue growth (the UNP rule);
  - guided margin step: none (no filing of the range guides a consolidated operating margin in numbers: 'expand slightly' is words,
    the 2010 segment targets are components and 'double digits' a bound);
  - dividend: none ('Starbucks has never paid any dividends on its common stock.').
The kind is DURABLE: no 10-K of the range calls the business cyclical. No disruption theme in taxonomy_eras.json is live for a coffee
retailer in 2008-2009 (OFFSHORE, the one theme live, is scoped to IT services), so the builder refuses events until a theme encoding is
decided; it also refuses a dividend, a change of company name and a distribution, none of which occurs.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Starbucks released after the close, so a print is dated the next trading day; the preliminary
results 8-K of 2008-04-24 is no print (the WM and WFC rule) and does not move the weekly date.

From 2010 (retro/README.md, "SBUX 2010-2013"; decided before any 2010-2013 model was built or scored): fiscal 2010, 2011 and 2013 at
the company's figures excluding listed one-offs ($1.28 without restructuring charges, $1.52 without the non-routine gains, $2.26
without the Kraft arbitration charge; the ACN rule, in every vintage that holds the year), fiscal 2012 GAAP; the consolidated operating
margin targets in numbers are method r2's guided step (a level, 'op_margin_guide_pct', for fiscal 2010's non-GAAP range; an improvement
in basis points over the last full year's margin, 'op_margin_step_bp', from fiscal 2011); the dividend from the first filing that states
each rate ('dividends', the TMO encoding; the first, $0.10 a quarter, from the 8-K of 2010-03-24); a later filing's restatement of a
print or a Q4 year is text ('later_notes', 'fy_actual_later': the 8-K of 2013-11-13, the Kraft award, whose figures excluding the charge equal the
release's); CLOUD, live from 2012-10-30, is out of scope, read on the vintage 10-K (no FY2010-FY2013 10-K contains the word cloud).

From 2014 (retro/README.md, "SBUX 2014-2017"; decided before any 2014-2017 model was built or scored): fiscal 2014 at the company's
figure excluding listed one-offs ($2.66 without the Q1 litigation credit and the Q4 transactions; the ACN rule), GAAP from fiscal 2015, as
the releases' non-GAAP measures then also remove the recurring amortization of the Starbucks Japan acquired intangibles (the AVGO, PFE,
V and SYK rule), the fiscal-year EPS guides GAAP likewise; the two-for-one split effective 2015-04-09 (Yahoo's date) is the third
`splits` record: per-share facts published before it (vintage years, prints, Q4 years, guides, dividend rates) are divided by 2 on dates
from it and share counts multiplied by 2, and a guide stated on the split-adjusted basis before the split ('split_basis', the 8-K of
2015-03-19) is multiplied by 2 on the dates before it; a release that points to targets given on its call ('outlook_elsewhere', from the
Q2 FY17 release) gives no field and withdraws nothing (the ADBE reading); ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, are
read on the vintage 10-K's own words ('theme_reads'), all out of scope.

From 2018 (retro/README.md, "SBUX 2018-2021"; decided before any 2018-2021 model was built or scored): GAAP every year still (the
releases' non-GAAP measures remove the recurring amortization of the acquired intangibles), fiscal 2018 at $3.24 with the East China,
Tazo and Taiwan gains (its listed items 44% of the year's EPS without them, under the mirror test's half); a fiscal-year revenue guide in
dollars ('rev_guide_usd_b', fiscal 2021) is read as growth on the last full year's revenue the guide's own release prints
('rev_base_usd_b'; the UNH, LLY and HON rule), the builder deriving the growth range; the fiscal 2020 withdrawal (the 8-K of 2020-04-08)
is the existing 'withdrawn' rule; EV and CRYPTO, live from 2020, and CLOUD (from the FY2018 10-K, whose IT-system words name the cloud)
are read on the vintage 10-K's own words ('theme_reads'), all out of scope.

From 2022 (retro/README.md, "SBUX 2022-2026"; decided before any 2022-2026 model was built or scored): fiscal 2022 GAAP still; from
fiscal 2023, when the East China amortization has ended and every line of the releases' reconciliations is an item the company lists as
non-recurring, the company's non-GAAP figures are its figures excluding listed one-offs, so the ACN rule decided in 2008 applies again
(the history, the prints from Q1 FY23 and the EPS guides; the fiscal 2027 non-GAAP operating margin range is the guided step, a level, as
fiscal 2010's); comparable store sales stated to a tenth from Q2 FY26 (a number, not only a whole percent); GENAI (live 2022-11-30) and
GLP1 (live 2023-08-08) are read on the vintage 10-K's own words ('theme_reads'), and GLP1 joins the watch list, company-acknowledged with
no market read, from the first 10-K whose risk factors name weight-loss drugs ('glp1_acknowledged', the FY2024 10-K; the PEP GLP1 rule:
text only, as the SBUX engine has no theme factor).

Output goes to staging/retrospective/SBUX until the series is added to the archive (--out archive/retrospective/SBUX).

Usage
  python3 retro/build_sbux.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_sbux.py --weekly 2009-01-05 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SBUX/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "SBUX.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "sbux_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SBUX")
SYMBOL = "SBUX"
HISTORY_YEARS = 10
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "note", "display", "display_quote",
              "eps_guide", "eps_quote", "eps_basis", "eps_gaap",              # the fiscal-year EPS range (or a conditional range in numbers)
              "eps_growth", "eps_growth_base",                               # an EPS range stated as growth (converted only on a stated base)
              "eps_words", "eps_words_quote", "eps_bound", "eps_bound_quote",  # words and one-sided bounds: no field
              "rev_guide_pct", "rev_quote", "rev_words", "rev_words_quote",  # the fiscal-year revenue growth guide (words: no field)
              "quarter", "q_rev_growth", "q_rev_quote",                      # a quarter's revenue growth guide (BASE first)
              "margin_words", "margin_words_quote",                          # margin words: no guided step
              "withdrawn", "withdrawn_quote",                                # the fields a guide withdraws for its fiscal year
              # (SBUX 2010-2013) the consolidated operating margin target in numbers, method r2's guided step: a level (the fiscal
              # 2010 non-GAAP range) or an improvement in basis points over the last full year's margin (fiscal 2011 on)
              "op_margin_guide_pct", "op_margin_step_bp", "margin_quote",
              # (SBUX 2014-2017) a range stated on a later split's basis before it is effective; targets given only on the call
              "split_basis", "outlook_elsewhere", "outlook_elsewhere_quote",
              # (SBUX 2018-2021) a fiscal-year revenue guide in dollars, read as growth on the stated last full year's revenue
              "rev_guide_usd_b", "rev_base_usd_b", "rev_base_note", "rev_usd_quote"}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"rev": (17, 20, 24, 34), "comps": (4, 5, 7, 10), "stores": (13, 19, 24, 40), "eps": (-46, -11, 23, 88),
                     "op_margin": (-250, -100, 60, 110)}
RULE_T_KEYS = {"rev": (1, False), "comps": (1, False), "stores": (1, False), "eps": (1, False), "op_margin": (10, False)}


def fiscal_year(day, fy_ends):
    """Starbucks' fiscal year n ends on the Sunday closest to September 30 of calendar year n (fiscal_calendar.fy_ends, each from a
    10-K); a day after the last end in the fact sheet is in the next fiscal year."""
    for y, end in sorted(fy_ends.items()):
        if day <= end:
            return int(y)
    return int(max(fy_ends)) + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "rev":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    if k == "stores":
        return round(pct(*r["stores"]) + 0.0, 2)
    if k == "eps":
        return round(pct(*r["eps"]) + 0.0, 2)
    if k == "comps":
        return r["comps"]
    (o0, o1), (a0, a1) = r["op_k"], r["revenue_k"]
    return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)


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
    """Re-derive a print's growth rates and margins from its raw published figures (they must match)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    want = dict(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), stores=int(r["stores"]),
                stores_pct=r1(pct(r["stores_prior"], r["stores"])), op_margin=round(om + 0.0, 2), op_margin_prior=round(om0 + 0.0, 2),
                op_margin_bp=r1((om - om0) * 100), eps_q=r["eps"], eps_q_prior=r["eps_prior"],
                eps_pct=r1((r["eps"] - r["eps_prior"]) / abs(r["eps_prior"]) * 100))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    # (SBUX 2022-2026) stated to a tenth from Q2 FY26
    assert p["comps_pct"] is None or isinstance(p["comps_pct"], int) or (isinstance(p["comps_pct"], float) and p["published"] >= "2022-01-01"), \
        (p["quarter"], "comps")


def check_guide(g):
    if g.get("eps_guide") is not None:
        assert g["eps_guide"][0] <= g["eps_guide"][1], g["doc"]
        if g.get("eps_growth") is not None:      # a growth range converted on its stated base
            assert g.get("eps_growth_base") is not None, g["doc"]
            assert [round(g["eps_growth_base"] * (1 + x / 100), 4) for x in g["eps_growth"]] == g["eps_guide"], (g["doc"], "eps_growth")
    for k in ("rev_guide_pct", "q_rev_growth", "op_margin_guide_pct", "op_margin_step_bp"):
        if g.get(k) is not None:
            assert g[k][0] <= g[k][1], (g["doc"], k)
    if g.get("q_rev_growth") is not None:
        assert g.get("quarter"), g["doc"]
    if g.get("rev_guide_usd_b") is not None:      # (SBUX 2018-2021) a dollar range on a stated base; the builder derives the growth
        assert g["rev_guide_usd_b"][0] <= g["rev_guide_usd_b"][1] and g["rev_base_usd_b"] > 0 and g.get("rev_usd_quote"), g["doc"]
        assert g.get("rev_guide_pct") is None, (g["doc"], "a dollar guide's growth is derived, not stated")
    for f in g.get("withdrawn", []):
        assert f in ("eps_guide", "rev_guide_pct"), (g["doc"], f)
    assert not ("op_margin_guide_pct" in g and "op_margin_step_bp" in g), (g["doc"], "a level or a step, not both")
    assert ("op_margin_guide_pct" in g or "op_margin_step_bp" in g) == ("margin_quote" in g), g["doc"]


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose share basis predates it and multiplies share counts by it (the NVDA, CRM and ADBE helper). A figure's basis is its filing's
    date: a vintage year's the date of the filing it comes from ('eps_published'; diluted shares from 'shares_sources'). (SBUX 2014-2017)
    The prints, their Q4 years, the guides and the dividend rates published before a split are restated too, and a guide stated on a
    split's basis before that split is effective ('split_basis') is put back on the AS_OF basis (multiplied by the split's ratio)."""
    f = copy.deepcopy(facts)
    allsp = f.get("splits", [])
    splits = [s for s in allsp if s["effective"] <= as_of]
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    ahead = lambda basis: math.prod(s["ratio"] for s in allsp if as_of < s["effective"] <= basis)
    for v in f["history_vintages"]:
        eb = lambda y: v.get("eps_published", {}).get(y, v["published"])
        sb = lambda y: f["sources"][v["shares_sources"][y]]["published"] if y in v.get("shares_sources", {}) else v["published"]
        notes = []
        for s in splits:
            restated = [y for y in sorted(v["eps_normalized"]) if eb(y) < s["effective"]]
            if restated:
                notes.append(f"per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']} on "
                             f"FY{restated[0][2:]}-FY{restated[-1][2:]} (as each year's filing printed it)")
        v["eps_normalized"] = {y: e / k(eb(y)) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: n * k(sb(y)) for y, n in v["diluted_shares_m"].items()}
        v["split_note"] = "; ".join(notes)
    for p in f["prints"]:          # (SBUX 2014-2017) a print released before a split
        r = k(p["published"])
        if r != 1:
            p["eps_q"], p["eps_q_prior"] = p["eps_q"] / r, p["eps_q_prior"] / r
            p["diluted_shares_m"] = p["diluted_shares_m"] * r
            p["eps_note"] += f" (as released; ÷{r:g} for the later split in the figures)"
            p["shares_note"] += f" (as released; ×{r:g} for the later split in the figures)"
            a = p.get("fy_actual")
            if a:
                a["eps_normalized"], a["diluted_shares_m"] = a["eps_normalized"] / r, a["diluted_shares_m"] * r
                a["normalization_note"] += f" (÷{r:g} for the later split)"
    for g in f["guides"]:          # (SBUX 2014-2017) a guide released before a split, or stated on a split's basis before it
        r = k(g.get("split_basis", g["published"])) / ahead(g.get("split_basis", g["published"]))
        if r != 1 and g.get("eps_guide") is not None:
            g["eps_guide"] = [x / r for x in g["eps_guide"]]
            if g.get("eps_growth_base") is not None:
                g["eps_growth_base"] = g["eps_growth_base"] / r
            g["eps_basis"] += (f" (×{1 / r:g} on the share basis before the split)" if r < 1 else f" (÷{r:g} for the later split)")
    for d in f.get("dividends", []):   # (SBUX 2014-2017) a dividend rate declared before a split
        r = k(d["published"])
        if r != 1:
            d["quarterly"], d["annual"] = d["quarterly"] / r, d["annual"] / r
            d["split_note"] = f"÷{r:g} for the later split"
    return f, [s["source"] for s in splits if any(eb < s["effective"] for v in facts["history_vintages"] if v["published"] <= as_of
                                                   for eb in v.get("eps_published", {}).values())]


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _eps_rng(v):
    m = lambda x: f"({money(-x)})" if x < 0 else money(x)
    return m(v[0]) if v[0] == v[1] else f"{m(v[0])}-{m(v[1])}"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # the fiscal year ends public on AS_OF (each dated by its source); a day after the last of them is in the next fiscal year
    fc = facts["fiscal_calendar"]
    fy_ends = {y: e for y, e in fc["fy_ends"].items() if facts["sources"][fc["fy_end_sources"][y]]["published"] <= as_of}
    # Yahoo's series is split-adjusted; its splits after AS_OF (the 2015 split, for 2008-2009) put it on the AS_OF share basis
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    yahoo_splits = sorted(dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                          for v in chart.get("events", {}).get("splits", {}).values())
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    # a split in the price data after the last one the fact sheet encodes, on or before AS_OF, needs its encoding first
    last_enc = max(s["effective"] for s in facts["splits"])
    if any(last_enc < d <= as_of for d in yahoo_splits):
        sys.exit(f"{as_of}: the price data has a split the fact sheet does not encode; encode it first")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    for kind in ("events", "distributions", "company_names"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the SBUX builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:   # (SBUX 2010-2013) each rate from the filing that first states it
        assert set(d) == {"published", "source", "quarterly", "annual", "quote"} and d["annual"] == round(d["quarterly"] * 4, 2), d
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends on the Sunday closest to September 30"
        assert "eps_excluded" not in v and "eps_first_excluded" not in v, "an excluded year needs its encoding first"
    facts, split_ids = on_basis(facts, as_of)
    for g in facts["guides"]:      # (SBUX 2018-2021) a dollar revenue guide as growth on its stated base (on the deep copy on_basis made)
        if g.get("rev_guide_usd_b") is not None:
            g["rev_guide_pct"] = [round((x / g["rev_base_usd_b"] - 1) * 100, 2) for x in g["rev_guide_usd_b"]]
            g["rev_quote"] = g["rev_usd_quote"]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            later = [n for n in p.get("fy_actual_later", []) if n["published"] <= as_of]  # (SBUX 2010-2013) a later restatement's words
            if later:
                a = {**a, "normalization_note": a["normalization_note"] + "; " + "; ".join(f'{n["note"]} ({n["source"]})' for n in later)}
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_comps=a["comps"], prev_fy_stores=a["stores"],
                     prev_fy_stores_growth=a["stores_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # the ten fiscal years to the latest one (a Q4 print's year keeps the history at ten)
    keep = sorted(reported(h))[-HISTORY_YEARS:]
    trim = lambda d: {y: v for y, v in d.items() if int(y) in keep}
    h.update(eps_normalized=trim(h["eps_normalized"]), revenue_usd_b=trim(h["revenue_usd_b"]), diluted_shares_m=trim(h["diluted_shares_m"]))
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    later_q = [n for n in latest.get("later_notes", []) if n["published"] <= as_of]   # (SBUX 2010-2013) a later restatement of the print
    if later_q:
        latest = {**latest, "note": "; ".join([latest["note"]] * bool(latest.get("note")) + [n["note"] for n in later_q])}
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(eps_hist) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it, after the last guide that
    # withdraws that field ──
    fy_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]

    def stated(k):
        wd = [i for i, g in enumerate(fy_guides) if k in g.get("withdrawn", [])]
        live = fy_guides[wd[-1] + 1:] if wd else fy_guides
        g = next((g for g in reversed(live) if g.get(k) is not None), None)
        return g, (fy_guides[wd[-1]] if wd else None)
    ge, ge_wd = stated("eps_guide")
    gr, gr_wd = stated("rev_guide_pct")
    # (SBUX 2010-2013) the operating margin target: the latest guide that states one, as a level or as a step
    gm = next((g for g in reversed(fy_guides) if g.get("op_margin_guide_pct") or g.get("op_margin_step_bp")), None)
    loss_guide = bool(ge) and sum(ge["eps_guide"]) / 2 <= 0
    words = [g for g in fy_guides if (g.get("eps_words") or g.get("eps_bound")) and (not ge or g["published"] >= ge["published"])]
    if ge and not loss_guide:
        eps_now = round(sum(ge["eps_guide"]) / 2, 6)
        eps_label = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']}: {ge['eps_basis']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']})"
    else:      # no fiscal-year EPS figure in numbers: the last full year's EPS stands
        eps_now = eps_hist[last_fy]
        why = (f"the EPS guide (${_eps_rng(ge['eps_guide'])}, {ge['doc']}) is not positive, which has no P/E" if loss_guide
               else f"the {fy_now} EPS guide was withdrawn ('{ge_wd['withdrawn_quote']}', {ge_wd['doc']})" if ge_wd
               else f"no {fy_now} EPS guide in numbers yet")
        eps_label = eps_label_short = f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    # ── forward revenue growth: the next quarter's revenue guide, else the fiscal-year revenue growth guide, else the latest quarter ──
    qg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("q_rev_growth")]
    if qg:
        g = qg[-1]
        fwd = list(g["q_rev_growth"])
        fwd_label = f"{next_q} revenue estimate ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} guide YoY", next_q
        q_text = (f"{next_q} revenue {_range(fwd)} YoY ('{g['q_rev_quote']}', {g['doc']}; "
                  + ("the estimate for a quarter just ended, its guide)" if g["doc"].startswith("the 8-K of") else "the next quarter's guide)"))
        guide_ids = [g["source"]]
    elif gr:
        fwd = list(gr["rev_guide_pct"])
        fwd_label = f"{fy_now} revenue growth guide ({gr['doc']})"
        fwd_short, fwd_period = f"{fy_now} guide YoY", fy_now
        q_text = f"{next_q}: no revenue guide for the quarter; the {fy_now} revenue growth guide stands in (method r2's fallback)"
        guide_ids = [gr["source"]]
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} or {fy_now} revenue guide in numbers)"
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        q_text = f"{next_q}: no revenue guide in numbers for the quarter or the year; the latest quarter's revenue growth stands in (the UNP rule)"
        guide_ids = []
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev = f"FY{max(rev) % 100:02d}"
    pct_rng = lambda v: f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}-{v[1]:g}%"
    if gr:        # the fiscal-year revenue growth guide, read on the last full year's revenue (the segment bridge)
        fy_rev_b = last_rev * (1 + sum(gr["rev_guide_pct"]) / 2 / 100)
        fy_rev_label = f"{fy_now} revenue growth guide ({pct_rng(gr['rev_guide_pct'])} on {fy_prev}'s ${last_rev:.3f}B, {gr['doc']})"
    else:
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide in numbers)"
    bits = ([f"EPS ${_eps_rng(ge['eps_guide'])} ('{ge['eps_quote']}', {ge['doc']}; {ge['eps_basis']})"
             + (" (not positive: no P/E, so not used)" if loss_guide else "")
             + (f"; GAAP, display only: {ge['eps_gaap']}" if ge.get("eps_gaap") else "")] if ge
            else [f"no {fy_now} EPS figure in numbers (withdrawn: '{ge_wd['withdrawn_quote']}', {ge_wd['doc']})"] if ge_wd
            else [f"no {fy_now} EPS guide in numbers yet"])
    bits += [f"EPS words, no field: '{g.get('eps_words') or g.get('eps_bound')}' ({g['doc']})" for g in words]
    bits += ([f"revenue growth {pct_rng(gr['rev_guide_pct'])} ('{gr['rev_quote']}', {gr['doc']}"
              + (f"; ${gr['rev_guide_usd_b'][0]:g}-{gr['rev_guide_usd_b'][1]:g}B read as growth on {gr['rev_base_note']}, the UNH, LLY "
                 "and HON rule" if gr.get("rev_guide_usd_b") else "") + ")"] if gr
             else [f"no {fy_now} revenue figure (withdrawn: '{gr_wd['withdrawn_quote']}', {gr_wd['doc']})"] if gr_wd
             else [f"no {fy_now} revenue guide in numbers"])
    bits += [f"revenue words, no field: '{g['rev_words']}' ({g['doc']})" for g in fy_guides if g.get("rev_words")]
    bits += [f"margin, no guided step: '{g['margin_words']}' ({g['doc']})" for g in fy_guides if g.get("margin_words")
             and not (gm and g["published"] >= gm["published"])]
    if gm:
        mv = gm.get("op_margin_guide_pct") or gm.get("op_margin_step_bp")
        mtxt = (f"{pct_rng(mv)} consolidated operating margin" if gm.get("op_margin_guide_pct") else
                f"+{mv[0]:g} to +{mv[1]:g}bp" if mv[0] != mv[1] else f"+{mv[0]:g}bp")
        bits += [f"operating margin {mtxt} ('{gm['margin_quote']}', {gm['doc']}), a guided step from {h['fy_label']}'s "
                 f"{h['prev_fy_op_margin']:.2f}%"]
        bits += [f"margin words, the step stands: '{g['margin_words']}' ({g['doc']})" for g in fy_guides if g.get("margin_words")
                 and g["published"] >= gm["published"]]
    bits += [f"targets not in the release, no field: {g['outlook_elsewhere']} ('{g['outlook_elsewhere_quote']}', {g['doc']})"
             for g in fy_guides if g.get("outlook_elsewhere")]      # (SBUX 2014-2017) given on the call, which is not a filing
    bits += [g["note"] for g in fy_guides[-1:] if g.get("note")]
    guide_text = (f"{next_q} outlook: {q_text}; {fy_now} guides"
                  + (f" ({', '.join(dict.fromkeys(g['doc'] for g in fy_guides))})" if fy_guides else "") + ": " + "; ".join(bits)
                  + ("" if gm else f"; no {fy_now} consolidated operating margin guide in numbers, so no guided step"))
    cat3 = (f"(3) The {fy_now} EPS guide — ${_eps_rng(ge['eps_guide'])} ({ge['doc']})" if ge else
            f"(3) A numeric {fy_now} EPS guide — none in force")
    margin_guided = bool(gm)
    if gm and gm.get("op_margin_guide_pct"):
        fy_margin_base = round(sum(gm["op_margin_guide_pct"]) / 2, 4)
    elif gm:
        fy_margin_base = round(h["prev_fy_op_margin"] + sum(gm["op_margin_step_bp"]) / 2 / 100, 4)
    else:
        fy_margin_base = h["prev_fy_op_margin"]
    guide_src = [g["source"] for g in fy_guides]

    # ── dividend: none to the first rate (never paid before 2010); from it, the latest rate public on AS_OF, annualized ──
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    if divs:
        d = divs[-1]
        dividend = d["annual"]
        dividend_note = (f"${d['quarterly']:.2f} a quarter x4, the rate the {facts['sources'][d['source']]['title']} first states "
                         f"('{d['quote']}', {d['source']}" + (f"; {d['split_note']}" if d.get("split_note") else "") + ")")
    else:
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
    fy = lambda d: min(fiscal_year(d, fy_ends), cur_fy)    # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10)]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    window_label = "10-yr"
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

    # ── era-dependent text, from facts only: no disruption theme is live for a coffee retailer on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A slowdown shows up in comparable store sales first, then in\n"
                "  the operating margin as fixed store costs deleverage.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of))
    read = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",     # (SBUX 2014-2017) the last three read in 2014-2017
            "EV", "CRYPTO",                                                         # (SBUX 2018-2021) read in 2018-2021
            "GENAI", "GLP1"]                                                        # (SBUX 2022-2026) read in 2022-2026
    if [k for _, k, _ in live] != read[:len(live)]:
        sys.exit(f"{as_of}: {[k for _, k, _ in live]} live: the SBUX builder has an encoding for {read} alone; decide the others first")
    if len(live) == 1:
        why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for a coffee retailer on this date (OFFSHORE, the one theme "
               f"live, is scoped to '{live[0][2]}'; Starbucks sells coffee in its own and licensed stores, not delivery hours), so the watch "
               "list is empty and these words stay here (the PEP obesity rule)")
    elif len(live) == 2:      # (SBUX 2010-2013) CLOUD live from 2012-10-30: out of scope, read on the vintage 10-K's own words
        assert h.get("cloud_absent"), (as_of, "CLOUD is live: the vintage needs its 10-K's cloud reading")
        why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for a coffee retailer on this date (OFFSHORE is scoped to "
               f"'{live[0][2]}'; CLOUD to '{live[1][2]}'; Starbucks sells coffee in its own and licensed stores, and the "
               f"{h['published_note']} does not contain the word cloud), so the watch list is empty and these words stay here (the PEP "
               "obesity rule)")
    else:      # (SBUX 2014-2017) ECOMMERCE, STREAMING and ENERGY_TRANSITION live from 2015: each read on the vintage 10-K's own words
        assert (h.get("cloud_absent") or "CLOUD" in h.get("theme_reads", {})) and all(k in h.get("theme_reads", {}) for _, k, _ in live[2:]), \
            (as_of, "a live theme unread")
        cloud_txt = (f"; Starbucks sells coffee in its own and licensed stores, and the {h['published_note']} does not contain the word cloud; "
                     if h.get("cloud_absent") else      # (SBUX 2018-2021) the 10-K's cloud words, read like the other themes
                     f"; Starbucks sells coffee in its own and licensed stores; CLOUD read on the {h['published_note']}: {h['theme_reads']['CLOUD']}; ")
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a coffee retailer on this date: "
               + "; ".join(f"{k} (from {lf}) is scoped to '{sc}'" for lf, k, sc in live)
               + cloud_txt
               + "; ".join(f"{k} read on the {h['published_note']}: {h['theme_reads'][k]}" for _, k, _ in live[2:])
               + "; so the watch list is empty and these words stay here (the PEP obesity rule)")
    # (SBUX 2022-2026) GLP1 (live from 2023-08-08; GLP-1 obesity drugs reduce demand for snacks and beverages): from the first 10-K whose
    # risk factors name weight-loss drugs, company-acknowledged with no market read (the PEP GLP1 rule), so the watch list; text only
    if "GLP1" in [k for _, k, _ in live] and h.get("glp1_acknowledged"):
        e = h["glp1_acknowledged"]
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        watch = [{"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Starbucks' own {e['doc']} names among the shifts in diet that can reduce demand for its offerings "
                             f"'{e['risk_quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as "
                             "DISRUPTION_EXPOSED (GLP1) only if dated evidence shows the market pricing lower demand from weight-loss drugs "
                             "into Starbucks' own multiple.")}]
        stage = "glp1"
    cat4 = (f"(4) Net new stores — {latest['stores']:,} open, {latest['stores_pct']:+.1f}% YoY in {latest['quarter']} "
            f"(FY{h['fy_label'][2:]}: {h['prev_fy_stores_growth']:+.1f}%)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + guide_ids + guide_src + split_ids + [d["source"] for d in divs[-1:]]
           + [n["source"] for p in prints for n in p.get("later_notes", []) + p.get("fy_actual_later", []) if n["published"] <= as_of])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, SBUX and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/SBUX/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's split-adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "comps_pct", "stores", "stores_pct", "op_margin",
                   "op_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "basis")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['comps_note']}; {latest['stores_note']}; {latest['margin_note']}; "
                f"{latest['eps_note']}; {latest['shares_note']}" + (f"; {latest['note']}" if latest.get("note") else ""))
    cash_text = (f"cash and short-term investments ${latest['cash_b']:.3f}B ({latest['quarter']})" if latest.get("cash_b") is not None
                 else f"no balance sheet in the {latest['quarter']} release")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
SBUX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: SBUX)  ·  {h["business_line"]}
Generated by retro/build_sbux.py from retro/facts/SBUX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "SBUX"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); specialty-coffee retail signals with "
               "Starbucks' rule-T thresholds; fiscal years ending on the Sunday closest to September 30")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{"; " + h["split_note"] if h.get("split_note") else ""}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total net revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} outlook and the {fy_now} guides ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # the next quarter's revenue guide, else the fiscal-year revenue growth guide, else the latest quarter's growth
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: the fiscal-year consolidated operating margin target, a guided step from the last full year's margin; the signal takes the step" if margin_guided else "False: no consolidated operating margin guide in numbers, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, comparable store sales {h['prev_fy_comps']:+.0f}%, stores open {h['prev_fy_stores']:,.0f} ({h['prev_fy_stores_growth']:+.1f}%)")}
BALANCE_TEXT    = {R(f"{cash_text[0].upper() + cash_text[1:]}, {latest['debt_note']}, {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), " + (f"dividend ${dividend / 4:.2f} a quarter" if dividend else "no dividend"))}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    # (SBUX 2014-2017) the releases' verbatim 'Earnings per share now expected ...' matches the anachronism term 'SHARE NOW' (BMW's
    # car-sharing brand, first seen 2019) case-insensitively; only that phrase is whitelisted, and only where every match is it
    hits = [m.start() for m in re.finditer(r"(?<![\w-])share now(?![\w-])", head + engine, re.I)]
    if hits:
        assert all((head + engine)[i - 4:i].lower() == "per " for i in hits), (as_of, "'share now' outside 'per share now'")
        head = head.replace('TICKER      = "SBUX"\n', 'TICKER      = "SBUX"\nLINT_ALLOW  = ["SHARE NOW"]   # the quoted guides\' '
                            '"per share now expected": the releases\' words, not the anachronism term\n', 1)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SBUX)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        # the weekly rule reads the earnings releases only: a preliminary-results 8-K is no print
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
