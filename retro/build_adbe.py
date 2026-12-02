#!/usr/bin/env python3
"""
Build ADBE retrospective models from the dated fact sheet (retro/facts/ADBE.json).

Adobe Systems Incorporated, Nasdaq: ADBE (CIK 796343), a packaged-software company. The CRM sibling (build_crm.py) with Adobe's fiscal
calendar and fields: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, the CRM signal set
with total revenue growth in the place of subscription and support and Adobe's own rule-T thresholds (retro/templates/adbe_engine.py.tmpl),
the fiscal-year EPS guide midpoint (the UNH and CRM rule), the dollar-level next-quarter revenue guide (the AAPL, AVGO, NVDA and CRM level
rule) and the fiscal-year GAAP operating margin guide as the guided margin step (the ACN rule). For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's series books no split after 2005-05-24, so every
     2008-2009 close is the price as traded; per-share facts published before a split are put on the AS_OF basis: on_basis),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Adobe's fiscal year ends on the Friday closest to November 30 (FY2008: December 1, 2007 to November 28, 2008); each fiscal year's end is
in the fact sheet (fiscal_calendar.fy_ends), from the 10-Ks' own statement headers. The method r2 inputs map as follows (retro/README.md,
"ADBE"; decided before any ADBE model was built or scored):
  - EPS: GAAP diluted EPS, each year from the latest filing that reports it (the five-year selected data), on the AS_OF share basis (the
    two-for-one splits of 2000-10-25 and 2005-05-24 divide the per-share figures published before them); no year of 1997-2009 is near
    the AAPL FY2002 test or its mirror on the items the statements list, and the company's non-GAAP figures also remove stock-based
    compensation and the amortization of purchased intangibles, which recur, so GAAP stands (the CRM, AVGO and PFE rule); the history
    holds the ten fiscal years to the latest one (a Q4 print's year keeps it at ten: the HON, UPS, WM and TMO rule);
  - current-FY EPS: the midpoint of the fiscal-year GAAP EPS target range from the latest guide public on AS_OF that states one; with
    none, the last full year's EPS stands (the rollover rule; Adobe's quarterly EPS targets are display only: the UPS and WM rule);
  - forward revenue growth: the next quarter's revenue target, a dollar range, read against the year-ago quarter's revenue from that
    quarter's own release; with none in scope, the latest quarter's revenue growth (the UNP rule);
  - guided margin step: the fiscal-year GAAP operating margin target (FY2008 'approximately 30 percent', FY2010 24.0%) from the last full
    year's GAAP operating margin (the ACN rule); none for FY2009; a quarter's margin target is display only;
  - the fiscal-year revenue growth target sets the segment bridge's total only (display), else the forward growth applied to the year;
  - dividend: none ('We discontinued our quarterly cash dividend after the payment of the dividend for the first quarter of fiscal 2005.').
The kind is DURABLE: no 10-K of the range calls the business cyclical. No disruption theme in taxonomy_eras.json is live for a software
company in 2008-2009 (OFFSHORE, the one theme live, is scoped to IT services), so the builder refuses events until a theme encoding is
decided; it also refuses a dividend, a change of company name and a distribution, none of which occurs.

From 2010 (retro/README.md, "ADBE 2010-2013"): the same rules on the FY2009-FY2012 10-Ks and the Q1 FY10 to Q4 FY13 releases. A release
that files no target and says the targets were posted on the company's website with the prepared remarks (the Q4 FY12 to Q3 FY13
releases) is a guide with 'outlook_elsewhere' and no field: the next quarter takes the latest quarter's revenue growth and the fiscal year
the last full year's EPS (the V outlook_elsewhere and CRM unfiled-guidance reading). From CLOUD's live date (2012-10-30) two registry
themes are live, neither scoped to Adobe's business (OFFSHORE: IT services; CLOUD: on-premise hardware, storage, legacy databases and
data-center outsourcing); the "why" quotes each scope and the 10-K's own cloud words (Adobe's own SaaS delivery model), and the watch
list stays empty (the CRM reading; text only).

From 2014 (retro/README.md, "ADBE 2014-2017"): the same rules on the FY2013-FY2016 10-Ks and the Q1 FY14 to Q4 FY17 releases. Every
release of the range but one files no target (the targets were posted on the website: 'outlook_elsewhere', no field); the Q4 FY16
release's exhibit 99.2 files the FY2017 GAAP EPS point (~$2.85), the FY2017 revenue (~$6.950 billion, the segment bridge only) and the Q1
FY17 revenue point (~$1.625 billion, BASE against the year-ago quarter). A print its own later filing revises takes the revised figures
from that filing's date (the JPM, SCHW, NFLX and INTC 'restated' encoding): the FY2014 10-K's Q4 FY14 sales and marketing ($19.5 million
lower than the release), operating income and EPS. ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12)
join OFFSHORE and CLOUD as live themes, none scoped to Adobe's business: the "why" quotes each scope and the vintage 10-K's own words on
each (online commerce its customers do, Adobe Primetime's pay-TV and online video tools, its offices' climate exposure), or says which
words the 10-K lacks, and the watch list stays empty (text only).

From 2018 (retro/README.md, "ADBE 2018-2021"): the same rules on the FY2017-FY2020 10-Ks and the Q1 FY18 to Q4 FY21 releases. The Q1-Q3
FY18 releases file no target ('outlook_elsewhere'); from the Q4 FY18 release every release files the next quarter's revenue target (a
point, BASE against the year-ago quarter) and the Q4 releases and the Q1 FY19 and Q1 FY21 updates the fiscal year's GAAP EPS (a point)
and revenue (the segment bridge only). A guide with 'withdrawn' (the Q2 FY20 release's "Adobe is withdrawing the annual fiscal 2020
targets provided in December 2019") voids every earlier field of its fiscal year, so the last full year's EPS stands (the SPGI, UNH and
MMM encoding). 'company_names': Adobe Inc. from the 8-K of 2018-10-09 (counted from 2018-10-10), the name of the date (the META
encoding); the symbol stays ADBE. EV (2020-01-01) and CRYPTO (2020-10-21) join the live themes, out of scope on the vintage 10-K's own
words (none of their words in any 10-K of the range); the ECOMMERCE words are Adobe's own commerce platform from the FY2018 10-K
(Magento, sold to merchants: a supplier to the theme's market), and the STREAMING words name Adobe Primetime only as an offering from the
FY2019 10-K (text only).

From 2022 (retro/README.md, "ADBE 2022-2026"): the same rules on the FY2021-FY2025 10-Ks (each reserving Item 6, so three statement
years per vintage, the rest carried) and the Q1 FY22 to Q3 FY26 releases. From the Q4 FY22 release the targets are ranges: the next
quarter's revenue range is BASE against the year-ago quarter, the fiscal-year GAAP EPS range's midpoint the current-FY EPS, and from the Q4
FY24 release the fiscal year's GAAP operating margin in the filed reconciliation of the non-GAAP operating margin target is the guided
margin step (the ACN rule; 'margin_row'). GENAI (live 2022-11-30, scoped to software seats among other things) joins the watch list from
the first 10-K whose competition risk factor names generative-AI companies among the competitors (the FY2023 10-K, 2024-01-17; an event
with a 'doc'), company-acknowledged with no market read and a factor pair that nets to zero (the MSFT, GOOG and CRM rule; text only);
before it the "why" quotes the 10-K's own AI words (Adobe's own offerings). GLP1 (2023-08-08) names no software business. The STREAMING
words of the FY2022-FY2025 10-Ks are a data source ('streaming web data'), not a video business (text only).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Adobe released after the close, so a print is dated the next trading day.

Output goes to staging/retrospective/ADBE until the series is added to the archive (--out archive/retrospective/ADBE).

Usage
  python3 retro/build_adbe.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_adbe.py --weekly 2009-01-05 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ADBE/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "ADBE.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "adbe_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ADBE")
SYMBOL = "ADBE"
HISTORY_YEARS = 10
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "prior_label", "prior_sales_m", "prior_source",
              "prior_row", "yoy_pct", "quote", "display", "note",
              "rev_guide_pct", "rev_quote",                              # the fiscal-year revenue growth target (the segment bridge)
              "op_margin_guide_pct", "margin_quote", "margin_row",       # the fiscal-year GAAP operating margin target (a guided step)
              "eps_guide", "eps_quote", "eps_guide_note", "eps_non_gaap",  # the fiscal-year GAAP EPS target range
              "eps_row",                                                 # the reconciliation table's row for that range (checked)
              "outlook_elsewhere",                                       # targets posted on the website, not filed: no field
              "withdrawn", "withdrawn_quote"}                            # (2018-2021) the fiscal year's targets withdrawn
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"rev": (-25, -5, 15, 31), "deferred": (-49, -11, 27, 141), "gross_margin": (-1240, -560, 120, 410),
                     "opex_gap": (29, 15, 1, -12), "op_margin": (-3440, -1560, 310, 1160)}
RULE_T_KEYS = {"rev": (1, False), "deferred": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}


def fiscal_year(day, fy_ends):
    """Adobe's fiscal year n ends on the Friday closest to November 30 of calendar year n (fiscal_calendar.fy_ends, each from its own
    10-K); a day after the last end in the fact sheet is in the next fiscal year."""
    for y, end in sorted(fy_ends.items()):
        if day <= end:
            return int(y)
    return int(max(fy_ends)) + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ thousands, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "rev":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    if k == "deferred":
        return round(pct(*r["deferred_k"]) + 0.0, 2)
    if k == "gross_margin":
        (g0, g1), (a0, a1) = r["gross_profit_k"], r["revenue_k"]
        return round((g1 / a1 - g0 / a0) * 10000 + 0.0, 1)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["op_income_k"], r["revenue_k"]
        return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)
    (d0, d1), (m0, m1), (g0, g1), (a0, a1) = r["rd_k"], r["ms_k"], r["ga_k"], r["revenue_k"]
    return round(pct(d0 + m0 + g0, d1 + m1 + g1) - pct(a0, a1) + 0.0, 2)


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
    """Re-derive a print's growth rates, margins and gap from its raw published figures ($ thousands; they must match)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    gm, gm0 = r["gross_profit_k"] / r["sales_k"] * 100, r["gross_profit_prior_k"] / r["sales_prior_k"] * 100
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    ox, ox0 = r["rd_k"] + r["ms_k"] + r["ga_k"], r["rd_prior_k"] + r["ms_prior_k"] + r["ga_prior_k"]
    want = dict(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])),
                deferred_b=round(r["deferred_k"] / 1e6, 4), deferred_pct=r1(pct(r["deferred_prior_k"], r["deferred_k"])),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def check_guide(g):
    if g.get("level_stated"):     # a dollar range for the next quarter, read against the year-ago quarter
        lv = g["level_m"]
        assert lv[0] <= lv[1], (g["doc"], lv)
        assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")
    if g.get("eps_guide") is not None:
        assert g["eps_guide"][0] <= g["eps_guide"][1], g["doc"]


def as_restated(p, as_of):
    """(ADBE 2014-2017) a print its own later filing revises takes the revised figures from that filing's date (the JPM, SCHW, NFLX
    and INTC 'restated' encoding): Q4 FY14, the FY2014 10-K's sales and marketing, operating income and EPS."""
    r = p.get("restated")
    if not r or r["published"] > as_of:
        return p
    q = {**p, "raw": {**p["raw"], **r["raw"]}, "eps_q": r["eps_q"], "restated_note": r["note"], "restated_sources": r["sources"]}
    for k in ("op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp"):
        q[k] = r[k]
    q["eps_note"] = f"GAAP diluted EPS ${r['eps_q']:.2f} vs ${p['eps_q_prior']:.2f}"
    check_print(q)
    return q


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose share basis predates it and multiplies share counts by it (the NVDA and CRM helper). A figure's basis is its filing's date: a
    vintage year's the date of the filing it comes from ('eps_published'; diluted shares from 'shares_published')."""
    f = copy.deepcopy(facts)
    splits = [s for s in f.get("splits", []) if s["effective"] <= as_of]
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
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
    for p in f["prints"]:
        r = k(p["published"])
        p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r, p["eps_q_prior"] / r, p["diluted_shares_m"] * r
        if p.get("fy_actual"):
            p["fy_actual"]["eps_normalized"] /= r
            p["fy_actual"]["diluted_shares_m"] *= r
    for g in f["guides"]:
        if g.get("eps_guide") is not None:
            g["eps_guide"] = [x / k(g["published"]) for x in g["eps_guide"]]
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
    fy_ends = facts["fiscal_calendar"]["fy_ends"]
    # Yahoo's series is split-adjusted; its splits after AS_OF (none after 2005-05-24) put it on the AS_OF share basis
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
    for kind in ("events", "distributions", "dividends"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of
                and not (kind == "events" and x.get("kind") == "genai_company_acknowledged")]:
            sys.exit(f"{as_of}: the ADBE builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    facts = {**facts, "prints": [as_restated(p, as_of) if p["published"] <= as_of else p for p in facts["prints"]]}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends on the Friday closest to November 30"
        assert "eps_excluded" not in v and "eps_first_excluded" not in v, "an excluded year needs its encoding first"
    facts, split_ids = on_basis(facts, as_of)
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
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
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
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(eps_hist) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    fy_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # (ADBE 2018-2021) a withdrawal voids every earlier field of its fiscal year (the SPGI, UNH and MMM encoding)
    wd = [i for i, g in enumerate(fy_guides) if g.get("withdrawn")]
    g_wd = fy_guides[wd[-1]] if wd else None
    if wd:
        fy_guides = fy_guides[wd[-1]:]
    stated = lambda k: next((g for g in reversed(fy_guides) if g.get(k) is not None), None)
    ge = stated("eps_guide")
    gr = stated("rev_guide_pct")
    gm = stated("op_margin_guide_pct")
    loss_guide = bool(ge) and sum(ge["eps_guide"]) / 2 <= 0
    if ge and not loss_guide:
        eps_now = round(sum(ge["eps_guide"]) / 2, 6)
        eps_label = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']})"
    else:      # no fiscal-year EPS target yet (the quarterly targets are display only): the last full year's EPS stands
        eps_now = eps_hist[last_fy]
        ew_fy = next((g for g in reversed(fy_guides) if g.get("outlook_elsewhere")), None)
        why = (f"the EPS target (${_eps_rng(ge['eps_guide'])}, {ge['doc']}) is not positive, which has no P/E" if loss_guide
               else f"the {fy_now} targets were withdrawn ('{g_wd['withdrawn_quote']}', {g_wd['doc']})" if g_wd
               else f"no fiscal-year EPS target in a filing (the {ew_fy['doc']} says the targets were posted on the company's website, "
                    "not filed)" if ew_fy
               else "no fiscal-year EPS target in numbers yet (the quarterly EPS targets are display only)")
        eps_label = eps_label_short = f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    # ── forward revenue growth: the latest numeric target for the quarter after the latest print, as growth on the year-ago quarter;
    # with none in scope, the latest quarter's revenue growth (the UNP rule) ──
    qg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("level_stated")]
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        lvl = f"${g['level_m'][0]:,.0f}M" if g["level_m"][0] == g["level_m"][1] else f"${g['level_m'][0]:,.0f}-{g['level_m'][1]:,.0f}M"
        fwd_label = f"{next_q} revenue target ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} target YoY", next_q
        q_text = (f"{next_q} revenue {lvl} ('{g['quote']}') against {g['prior_label']}'s ${g['prior_sales_m']:,.1f}M: "
                  f"{_range(fwd)} YoY; display only: '{g['display']}'" + (f"; {g['note']}" if g.get("note") and g["fy"] != cur_fy else ""))
        guide_ids = [g["source"], g["prior_source"]]
    else:
        ew = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("outlook_elsewhere")]
        fwd = [latest["sales_pct"]] * 2
        fwd_label = (f"{latest['quarter']} revenue growth (no {next_q} target in a filing)" if ew
                     else f"{latest['quarter']} revenue growth (no {next_q} target in numbers)")
        fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
        q_text = (f"{next_q}: no revenue target in a filing ('{ew[-1]['outlook_elsewhere']}', {ew[-1]['doc']}: the targets are on the "
                  "company's website, not filed, so unused); the latest quarter's revenue growth stands in (the UNP rule)" if ew
                  else f"{next_q}: no revenue target in numbers; the latest quarter's revenue growth stands in (the UNP rule)")
        guide_ids = [ew[-1]["source"]] if ew else []
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev = f"FY{max(rev) % 100:02d}"
    pct_rng = lambda v: f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}-{v[1]:g}%"
    if gr:        # the fiscal-year revenue growth target: read on the last full year's revenue, the segment bridge only (display)
        fy_rev_b = last_rev * (1 + sum(gr["rev_guide_pct"]) / 2 / 100)
        fy_rev_label = f"{fy_now} revenue growth target ({pct_rng(gr['rev_guide_pct'])} on {fy_prev}'s ${last_rev:.3f}B, {gr['doc']})"
    else:
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue target in numbers)"
    bits = ([f"GAAP EPS ${_eps_rng(ge['eps_guide'])} ('{ge['eps_quote']}', {ge['doc']})"
             + (" (not positive: no P/E, so not used)" if loss_guide else "")
             + (f"; non-GAAP, display only: '{ge['eps_non_gaap']}'" if ge.get("eps_non_gaap") else "")] if ge
            else [f"no {fy_now} EPS target in numbers (withdrawn: '{g_wd['withdrawn_quote']}', {g_wd['doc']})"] if g_wd
            else [f"no {fy_now} EPS target in numbers yet"])
    bits += ([f"revenue growth {pct_rng(gr['rev_guide_pct'])} ('{gr['rev_quote']}', {gr['doc']}; the segment bridge only)"] if gr
             else [f"no {fy_now} revenue target in numbers"])
    bits += [g["note"] for g in fy_guides[-1:] if g.get("note")]
    margin_src = (f"'{gm['margin_quote']}'" if gm and gm.get("margin_quote") else f"the reconciliation row '{gm['margin_row']}'" if gm else "")
    margin_bit = (f"; GAAP operating margin {pct_rng(gm['op_margin_guide_pct'])} ({margin_src}, {gm['doc']}), a guided step from "
                  f"{h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%" if gm else f"; no {fy_now} margin target in numbers, so no guided step")
    guide_text = (f"{next_q} outlook: {q_text}; {fy_now} targets" + (f" ({', '.join(dict.fromkeys(g['doc'] for g in fy_guides))})" if fy_guides else "")
                  + ": " + "; ".join(bits) + margin_bit)
    cat3 = (f"(3) The {fy_now} EPS target — ${_eps_rng(ge['eps_guide'])} GAAP ({ge['doc']})" if ge else
            f"(3) A numeric {fy_now} EPS target — none yet (quarterly targets only)")
    margin_guided = bool(gm)
    fy_margin_base = round(sum(gm["op_margin_guide_pct"]) / 2, 4) if gm else h["prev_fy_op_margin"]
    guide_src = [g["source"] for g in fy_guides]

    # ── dividend: none (discontinued after the first quarter of fiscal 2005) ──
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

    # ── era-dependent text, from facts only: no disruption theme is live for a software company on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A slowdown shows up in the next quarter's revenue target first, then in\n"
                "  deferred revenue and the operating margin.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                        "GLP1"]), \
        (as_of, live, "a theme with no encoding is live: decide its encoding first")
    if len(live) == 1:
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a software company on this date (OFFSHORE, the one "
               "theme live, is scoped to IT services; Adobe sells software licenses, not delivery hours), so the watch list is empty and "
               "these words stay here (the PEP obesity rule)")
    else:      # CLOUD live (2012-10-30): out of scope, Adobe's own cloud words quoted (text only)
        assert h.get("cloud_quote"), (as_of, "CLOUD is live: the vintage needs its 10-K's cloud words")
        scopes = "; ".join(f"{k}: '{sc}'" for _, k, sc in live)
        why = (h["why"] + f"; two disruption themes in taxonomy_eras.json are live on this date, neither scoped to Adobe's business ({scopes}): "
               f"Adobe sells creative, document and marketing software, not delivery hours, hardware, storage, databases or data-center "
               f"outsourcing, and the {h['published_note']}'s own cloud words are its own delivery model ('{h['cloud_quote']}' "
               f"'... {h['cloud_trend_quote']}'), so the watch list is empty and these words stay here (the CRM reading)")
    if len(live) > 2:   # (ADBE 2014-2017) ECOMMERCE, STREAMING and ENERGY_TRANSITION: out of scope, the 10-K's own words quoted (text only)
        tw, doc10k = h["theme_words"], h["published_note"]
        scopes = "; ".join(f"{k}: '{sc}'" for _, k, sc in live)
        reads = []
        for _, k, _sc in live[2:]:
            if k == "ECOMMERCE" and tw.get("ECOMMERCE_OWN"):     # (ADBE 2018-2021) Magento: Adobe's own commerce platform
                reads.append(f"ECOMMERCE: Adobe sells software, not goods in stores; the {doc10k}'s commerce words are its own commerce "
                             f"platform, sold to merchants, a supplier to the theme's market ('{tw['ECOMMERCE']}')")
            elif k == "ECOMMERCE":
                reads.append(f"ECOMMERCE: Adobe sells software, not goods in stores; the {doc10k}'s commerce words are its customers' online "
                             f"commerce ('{tw['ECOMMERCE']}')" if tw["ECOMMERCE"] else
                             f"ECOMMERCE: Adobe sells software, not goods in stores, and the {doc10k} has no e-commerce words")
            elif k == "STREAMING" and tw.get("STREAMING_LIST"):     # (ADBE 2018-2021) Primetime named only as an offering
                reads.append(f"STREAMING: Adobe owns no TV network or pay-TV bundle; the {doc10k} names Adobe Primetime, its tools for TV "
                             f"distributors, only as one of its offerings ('{tw['STREAMING']}')")
            elif k == "EV":
                reads.append(f"EV: Adobe makes no vehicles, powertrains or parts and sells no fuel, and the {doc10k} has no electric-vehicle "
                             "or battery words")
            elif k == "CRYPTO":
                reads.append(f"CRYPTO: Adobe runs no payments network, bank, exchange or remittance business, and the {doc10k} has no "
                             "crypto, blockchain or digital-currency words")
            elif k == "STREAMING" and tw.get("STREAMING_DATA"):     # (ADBE 2022-2026) 'streaming web data', a data source
                reads.append(f"STREAMING: Adobe owns no TV network or pay-TV bundle; the {doc10k}'s one streaming word is a data source its "
                             f"analytics read ('{tw['STREAMING']}')")
            elif k == "STREAMING" and not tw["STREAMING"]:          # (ADBE 2022-2026) the FY2021 10-K
                reads.append(f"STREAMING: Adobe owns no TV network or pay-TV bundle, and the {doc10k} has no streaming, pay-TV or "
                             "cord-cutting words")
            elif k == "GLP1":
                reads.append(f"GLP1: Adobe sells no snacks, beverages or medical devices, and the {doc10k} has no GLP-1, obesity or "
                             "weight-loss words")
            elif k == "GENAI":
                continue
            elif k == "STREAMING":
                reads.append(f"STREAMING: Adobe owns no TV network or pay-TV bundle; the {doc10k}'s video words are Adobe Primetime, tools it "
                             f"sells to content programmers and distributors ('{tw['STREAMING']}'"
                             + (f" '{tw['STREAMING_PAYTV']}'" if tw.get("STREAMING_PAYTV") else "") + ")")
            else:
                reads.append(f"ENERGY_TRANSITION: Adobe holds no oil, gas or coal reserves and refines nothing; the {doc10k}'s climate words "
                             f"are its own offices' exposure ('{tw['ENERGY_TRANSITION']}' '{tw['ENERGY_TRANSITION_2']}')"
                             if tw["ENERGY_TRANSITION"] else
                             f"ENERGY_TRANSITION: Adobe holds no oil, gas or coal reserves and refines nothing, and the {doc10k} has no "
                             "climate, greenhouse, oil or gas words")
        why = (h["why"] + f"; {len(live)} disruption themes in taxonomy_eras.json are live on this date, none scoped to Adobe's business "
               f"({scopes}): Adobe sells creative, document and marketing software, not delivery hours, hardware, storage, databases or "
               f"data-center outsourcing, and the {doc10k}'s own cloud words are its own delivery model ('{h['cloud_quote']}' "
               f"'... {h['cloud_trend_quote']}'); " + "; ".join(reads) + "; so the watch list is empty and these words stay here (the CRM "
               "reading, text only)")
    genai = [t for t in live if t[1] == "GENAI"]
    if genai:            # (ADBE 2022-2026) GENAI: scoped to software seats, which Adobe sells; on the watch list only from a 10-K naming it
        events = [e for e in facts.get("events", []) if e["published"] <= as_of and e["theme"] == "GENAI"
                  and h["published"] <= e["published"]]
        if events:       # company-acknowledged, no market read, a factor pair that nets to zero (the MSFT, GOOG and CRM rule)
            e = events[-1]
            why = why.replace("; so the watch list is empty and these words stay here (the CRM reading, text only)",
                              f"; and GENAI, scoped to '{genai[0][2]}', is on the watch list: Adobe sells software seats, and the {e['doc']} "
                              f"names generative-AI companies among its competitors, company-acknowledged with no market read (the MSFT, "
                              "GOOG and CRM rule); the other themes' words stay here (text only)")
            why = why.replace(" none scoped to Adobe's business (", " all but GENAI out of Adobe's scope (")
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            stage = "genai"
            watch = [{"theme": "GENAI", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Adobe's own {e['doc']}, under '{e['heading']}', says '{e['risk_quote']}' and lists among its "
                                 f"competitors '{e['rival_quote']}'. It builds generative AI of its own: '{e['offering']}' The stock trades "
                                 f"at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (GENAI) only if dated "
                                 "evidence shows the market pricing generative-AI substitution of Adobe's software seats specifically.")}]
            factors = [(f"Generative AI: {e['offering_short']}", 0.2, 0.10),
                       (f"AI competition ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
            sig_name = "Generative AI: net effect on subscription seats"
            trigger = "Customers move creative and document work to generative-AI tools faster than Adobe's own models keep it"
            theme_summary = "generative AI is live and company-acknowledged; no dated evidence ties the multiple to it"
        else:            # live, but the 10-K in force names AI only in Adobe's own offerings: not on the watch list (text only)
            why = why.replace("; so the watch list is empty and these words stay here (the CRM reading, text only)",
                              f"; GENAI is scoped to '{genai[0][2]}': the scope names software seats, which Adobe sells, but a theme joins "
                              "the watch list only from a company filing that names it as a competitive risk (the PEP GLP1 rule, as MSFT, "
                              f"GOOG and CRM apply it), and the {h['published_note']} names AI only in Adobe's own offerings and the costs "
                              f"of building it ('{h['ai_words']}'); so the watch list is empty and these words stay here (the CRM reading, "
                              "text only)")
            why = why.replace(" none scoped to Adobe's business (", " none on the watch list (")
        assert "the watch list" in why
    cat4 = (f"(4) Operating expenses — R&D, sales and marketing and G&A {latest['opex_pct']:+.1f}% against revenue "
            f"{latest['sales_pct']:+.1f}% in {latest['quarter']} ({latest['opex_gap_pp']:+.1f}pp)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    names = [x for x in facts.get("company_names", []) if x["published"] <= as_of]
    if names:     # (ADBE 2018-2021) the name of the date (the 8-K of 2018-10-09: Adobe Inc.); the symbol stays ADBE (the META encoding)
        company = names[-1].get("company", company)
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + guide_ids + guide_src + split_ids + (latest.get("restated_sources") or [])
           + [x["source"] for x in names[-1:] if x.get("company")])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, ADBE and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/ADBE/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's split-adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "deferred_b", "deferred_pct", "gross_margin",
                   "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['deferred_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + (f"; {latest['restated_note']}" if latest.get("restated_note") else ""))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
ADBE Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: ADBE)  ·  {h["business_line"]}
Generated by retro/build_adbe.py from retro/facts/ADBE.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "ADBE"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); packaged-software signals with "
               "Adobe's rule-T thresholds; fiscal years ending on the Friday closest to November 30")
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} outlook and the {fy_now} targets ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # the next-quarter revenue target as growth on the year-ago quarter (else the latest quarter's growth)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: the fiscal-year GAAP operating margin target, a guided step from the last full year's margin; the signal takes the step" if margin_guided else "False: no fiscal-year margin target, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} deferred revenue {latest['deferred_pct']:+.1f}% YoY")}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and short-term investments ${latest['cash_b']:.3f}B ({latest['quarter']}), {latest.get('debt_note', 'no debt')}, {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), no dividend")}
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
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ADBE)")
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
