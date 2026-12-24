#!/usr/bin/env python3
"""
Build INTU retrospective models from the dated fact sheet (retro/facts/INTU.json).

Intuit Inc., Nasdaq: INTU (CIK 896878): QuickBooks, payroll and payments, TurboTax, professional tax software and online banking services.
The ADBE sibling (build_adbe.py) with Intuit's July fiscal year and fields: the same frozen rules (retro method r2), the same weekly dates
and market statistics, the same five measures as signals with Intuit's own rule-T thresholds (retro/templates/intu_engine.py.tmpl). For
each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's series books no split after 2006-07-07, so every
     close to 2026 is the price as traded; per-share facts published before a split are put on the AS_OF basis: on_basis),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year ends on July 31 and carries the year it ends in. The method r2 inputs map as follows (retro/README.md, "INTU"; decided
before any INTU model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (the five-year summaries). 1998 and
    2001 are losses, 1999, 2000 and 2002 distorted by one-off items (the AAPL FY2002 test and its mirror), so the history and the P/E
    window start with FY2003 ('eps_first_excluded', 'pe_window_start' 2002-08-01: the ACN FY02 and JPM rule). The company's non-GAAP
    figures also remove share-based compensation and amortization, which recur, so GAAP stands (the ADBE, CRM and AVGO rule);
  - current-FY EPS: the midpoint of the fiscal-year GAAP diluted EPS range, as published (the FY2008 ranges include the gain on a
    discontinued operation, and no filing prints them without it); every release of the range states one;
  - forward revenue growth: the next quarter's revenue range from the guidance table, read against the same quarter a year before (the
    AAPL, AVGO, NVDA, CRM and ADBE level rule), that quarter from the latest filing that reports it on the date;
  - guided margin step: the fiscal-year GAAP 'Operating margin' row of the guidance table (the ACN and ADBE rule), from the last full
    year's margin; a table without that row states none, and no margin is derived from two guided dollar ranges (the MSFT rule);
  - the fiscal-year revenue range sets the segment bridge's total only (display);
  - dividend: none to August 2011 ('Intuit has never paid any cash dividends on its common stock.'), then the latest declared quarterly rate
    ('dividends', from the release that announces it), annualized: the MSFT and WMT rule.
2010-2013 (decided before any date of the range was built; retro/README.md, "INTU 2010-2013"):
  - each year's EPS stays the latest filing's (the FY2012 and FY2013 10-Ks restate five years without the businesses sold); from the FY2012
    10-K the history holds ten fiscal years;
  - a guide's year-ago quarter leaves out the business its range leaves out: from the 10-Ks' quarterly data, or as the difference of two
    totals one filing prints; where no filing to date gives it, the document's own growth rates ('yoy_stated') until one does
    ('prior_updates'), and without those the latest filing's figure as it stands ('prior_basis' says which);
  - an 8-K between two releases that revises a range is a guide from its own publication; a field it does not state keeps the last one;
  - CLOUD, live from 2012-10-30, is scoped to on-premise hardware, storage, legacy databases and data-center outsourcing: not Intuit's
    business. The "why" says so with the company's own cloud words, and the watch list stays empty (the CRM and ADBE reading).
2014-2017 (decided before any date of the range was built; retro/README.md, "INTU 2014-2017"):
  - the FY2015 10-K restates its five years without Demandforce, QuickBase and Quicken, held for sale; the August 2015 guide leaves them out
    and gives its own growth rates, used until that 10-K prints the year-ago quarter ('yoy_stated', 'prior_updates');
  - a fiscal-year GAAP range stays as published when it holds a goodwill impairment (May 2015), a gain on businesses sold (to August 2014 and
    from May 2016) or a new accounting standard's tax benefit (from November 2016): the guide's 'note' names the item;
  - ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are out of scope: Intuit owns no stores, TV networks or
    reserves. The "why" says so, with the 10-K's own words on the stores that sell its packaged software ('theme_words').
2018-2021 (decided before any date of the range was built; retro/README.md, "INTU 2018-2021"):
  - the new revenue standard (Topic 606): the Q4 FY18 release restates fiscal 2017 and 2018, so both years enter the history on the new basis
    from that release ('restates' on its full-year actuals), and the FY2018 10-K's "As Adjusted" columns repeat them; the fiscal 2019 ranges
    are read against the year-ago quarters it restates ('prior_basis'). No filing gives a year-ago quarter end's deferred revenue on the new
    basis in Q1-Q3 FY19, so that growth is not comparable (deferred_pct None: the signal scores BASE, the MSFT Q1 FY18 rule);
  - the 8-K of 2020-05-07 withdraws the fiscal 2020 guidance ('withdrawn'): every earlier field of the year is void, and the no-guide rules
    apply (the LOW, ADBE and SPGI encoding): the last full year's EPS stands, and without a next-quarter range BASE takes the latest
    quarter's revenue growth. The Q3 and Q4 FY20 releases give no range ('no_outlook'); the Q1 FY21 release gives them again;
  - words about a fiscal-year range ('fy_words', May 2021) leave the last numeric range (the ACN rule);
  - EV (2020-01-01) and CRYPTO (2020-10-21) are out of scope; the "why" says so with the 10-K's own words on payments ('theme_words').
2022-2026 (decided before any date of the range was built; retro/README.md, "INTU 2022-2026"):
  - no 10-K of the range has a five-year summary or quarterly data: each supplies the three years of its statements; earlier years stay as the
    10-Ks before it have them. FY2015's $1.45 leaves the ten years with FY2025;
  - an 8-K that recasts a 10-K's segments (2025-11-20, 2026-11-19) is a vintage of its own day with that 10-K's figures and the new lines
    ('tenk_published' names the 10-K's own day, to which the 10-K's words belong);
  - the ranges to October 2022 hold Mailchimp, their year-ago quarters do not; the ranges with the settlement (May 2022) and the restructuring
    charges (May 2026) in them are used as published ('note');
  - an 8-K that gives a revenue range in sentences and no EPS range (February 2022) leaves the last EPS range; its words about the year's
    guidance are 'fy_words';
  - GENAI (2022-11-30) is scoped to software seats among other things, which Intuit sells. A theme joins the watch list only from a company filing
    that names it as a competitive risk (the MSFT, CRM and ADBE rule): the FY2023 10-K on ('events', genai_company_acknowledged), with no market
    read. Before it the "why" says why it is off the list. GLP1 (2023-08-08) is out of scope.
The kind is DURABLE. OFFSHORE is scoped to IT services. The builder refuses any other live theme and every other event until an encoding is
decided; it also refuses a change of company name and a distribution, none of which occurs.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. Intuit released after the close, so a print is dated the next trading day; a Thursday evening release is
public before the open of the Friday, the week's last trading day, and that Friday is the week's date.

Output goes to staging/retrospective/INTU until the series is added to the archive (--out archive/retrospective/INTU).

Usage
  python3 retro/build_intu.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_intu.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_intu.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_intu.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_intu.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_intu.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/INTU/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "INTU.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "intu_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "INTU")
SYMBOL = "INTU"
HISTORY_YEARS = 10
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "prior_label", "prior_sales_m", "prior_source",
              "prior_row", "prior_note", "prior_basis", "prior_updates", "yoy_stated", "yoy_pct", "quote", "growth_quote", "display", "note",
              "rev_guide_m", "rev_quote",                                # the fiscal-year revenue range (the segment bridge)
              "op_margin_guide_pct", "margin_row",                       # the fiscal-year GAAP operating margin row (a guided step)
              "op_income_guide_m", "op_income_quote",                    # the fiscal-year GAAP operating income range (display)
              "eps_guide", "eps_quote", "eps_guide_note", "eps_non_gaap", "eps_adjustments",   # the fiscal-year GAAP EPS range
              "withdrawn", "withdrawn_quote", "fy_words"}   # (2018-2021) the year's guidance withdrawn; words about a range that stands
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"rev": (-18, -1, 16, 36), "deferred": (-9, 5, 19, 158), "gross_margin": (-840, -380, 70, 300),
                     "opex_gap": (11, 5, -1, -16), "op_margin": (-1540, -740, 60, 1690)}
RULE_T_KEYS = {"rev": (1, False), "deferred": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}


def fiscal_year(day):
    """Intuit's fiscal year n runs from August 1 of calendar year n-1 to July 31 of year n."""
    return int(day[:4]) + (1 if day[5:] >= "08-01" else 0)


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
    ox = [sum(r[x][j] for x in ("cs_k", "ms_k", "rd_k", "ga_k")) for j in (0, 1)]
    return round(pct(*ox) - pct(*r["revenue_k"]) + 0.0, 2)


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
    ox, ox0 = r["opex_k"], r["opex_prior_k"]
    want = dict(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])),
                deferred_b=round(r["deferred_k"] / 1e6, 4), deferred_pct=None if r["deferred_prior_k"] is None else r1(pct(r["deferred_prior_k"], r["deferred_k"])),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    assert (r["deferred_prior_k"] is None) == bool(p.get("deferred_not_comparable")), p["quarter"]


def check_guide(g):
    if g.get("level_stated"):     # a dollar range for the next quarter, read against the year-ago quarter
        lv = g["level_m"]
        assert lv[0] <= lv[1], (g["doc"], lv)
        if g.get("yoy_stated"):   # the document's own growth rates, whole percents in its sentence
            assert [float(x) for x in re.findall(r"growth of (\d+) to (\d+) percent", g["yoy_stated"])[0]] == g["yoy_pct"], (g["doc"], "stated yoy")
        else:
            assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")
    if g.get("eps_guide") is not None:
        assert g["eps_guide"][0] <= g["eps_guide"][1], g["doc"]


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose share basis predates it and multiplies share counts by it (the NVDA, CRM and INTU helper). A figure's basis is its filing's date: a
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
            for x in p["fy_actual"].get("restates", {}).values():
                x["eps_normalized"] /= r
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
    # Yahoo's series is split-adjusted; a split after AS_OF would put it on the AS_OF share basis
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
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of
                and not (kind == "events" and x["theme"] == "GENAI" and x["kind"] == "genai_company_acknowledged")]:
            sys.exit(f"{as_of}: the INTU builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends on July 31" and "eps_excluded" not in v, "an excluded year inside the history needs its encoding first"
        if v["published"] > as_of:      # a vintage not yet public is not looked at
            continue
        first = min(int(y) for y in v["eps_normalized"])      # the year after the excluded ones, or the first of ten full years
        assert first == max(int(y) for y in v["eps_first_excluded"]) + 1 or len(v["eps_normalized"]) == HISTORY_YEARS, "a gap in the history"
        assert len(v["eps_normalized"]) == max(int(y) for y in v["eps_normalized"]) - first + 1, "a gap in the history"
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
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins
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
            for y0, x in a.get("restates", {}).items():      # an earlier year the same release restates (FY2017, the new revenue standard)
                assert y0 in h["eps_normalized"], (p["quarter"], y0, "restates a year outside the history")
                h.update(eps_normalized={**h["eps_normalized"], y0: x["eps_normalized"]}, revenue_usd_b={**h["revenue_usd_b"], y0: x["revenue_usd_b"]},
                         normalization=f'{h["normalization"]}; {a["restates_note"]}')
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
    wd = [k for k, g in enumerate(fy_guides) if g.get("withdrawn")]      # a withdrawal voids every earlier field of its fiscal year
    g_wd = fy_guides[wd[-1]] if wd else None
    if wd:
        fy_guides = fy_guides[wd[-1]:]
    stated = lambda k: next((g for g in reversed(fy_guides) if g.get(k) is not None), None)
    ge = stated("eps_guide")
    gr = stated("rev_guide_m")
    gm = stated("op_margin_guide_pct")
    if ge and sum(ge["eps_guide"]) / 2 <= 0:
        sys.exit(f"{as_of}: no positive FY{cur_fy} GAAP EPS range is public; decide the encoding first")
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 6)
        eps_label = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']})"
    else:       # withdrawn, or none given yet for the new year: the last full year's EPS stands (the rollover rule)
        assert g_wd or latest.get("no_outlook"), (as_of, "no EPS range for the year: decide the encoding first")
        eps_now = eps_hist[last_fy]
        no_eps = (f"the {fy_now} guidance is withdrawn ('{g_wd['withdrawn_quote']}', {g_wd['doc']})" if g_wd else
                  f"no {fy_now} EPS range in a filing yet (the {latest['quarter']} release gives none)")
        eps_label = eps_label_short = f"{fy_e}: {no_eps}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    # ── forward revenue growth: the latest range for the quarter after the latest print, as growth on the same quarter a year before ──
    qg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("level_stated")]
    if qg:
        g = qg[-1]
        for u in [u for u in g.get("prior_updates", []) if u["published"] <= as_of]:      # a later filing public on AS_OF restates the year-ago quarter
            g = {k: v for k, v in g.items() if k not in ("yoy_stated", "growth_quote")}
            g.update({k: u[k] for k in ("prior_sales_m", "prior_row", "prior_basis")}, prior_source=u["source"],
                     yoy_pct=[round((x / u["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]])
        fwd = list(g["yoy_pct"])
        fwd_label = f"{next_q} revenue guide ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} guide YoY", next_q
        q_text = (f"{next_q} revenue ${g['level_m'][0]:,.0f}-{g['level_m'][1]:,.0f}M ('{g['quote']}'), "
                  f"{_range(fwd)} YoY as the document states it ('{g['yoy_stated']}'): {g['prior_basis']}" if g.get("yoy_stated") else
                  f"{next_q} revenue ${g['level_m'][0]:,.0f}-{g['level_m'][1]:,.0f}M ('{g['quote']}') against {g['prior_label']}'s "
                  f"${g['prior_sales_m']:,.1f}M ({g['prior_source']}{'; ' + g['prior_basis'] if g.get('prior_basis') else ''}): {_range(fwd)} YoY"
                  + (f" (the release: '{g['growth_quote']}')" if g.get("growth_quote") else "") + f"; display only: '{g['display']}'")
        guide_ids = [g["source"], g["prior_source"]]
    else:       # no range for the next quarter in a filing: the latest quarter's revenue growth stands in (the UNP rule)
        assert latest.get("no_outlook"), (as_of, "no next-quarter range: decide the encoding first")
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} range in a filing)"
        fwd_short, fwd_period = f"{latest['quarter']} revenue YoY", latest["quarter"]
        q_text = f"{next_q}: no revenue range in a filing (the {latest['quarter']} release gives none); the latest quarter's revenue growth stands in (the UNP rule)"
        guide_ids = []
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev = f"FY{max(rev) % 100:02d}"
    pct_rng = lambda v: f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}-{v[1]:g}%"
    # the fiscal-year revenue range: the segment bridge only (display)
    if gr:
        fy_rev_b = sum(gr["rev_guide_m"]) / 2 / 1000
        fy_rev_label = f"{fy_now} revenue guide (${gr['rev_guide_m'][0]:,.0f}-{gr['rev_guide_m'][1]:,.0f}M, {gr['doc']})"
        go = stated("op_income_guide_m")
        bits = [f"GAAP diluted EPS ${_eps_rng(ge['eps_guide'])} ('{ge['eps_quote']}', {ge['doc']}); {ge['eps_non_gaap']}, display only "
                f"('{ge['eps_adjustments']}')" + (f"; {ge['note']}" if ge.get("note") else ""),
                f"revenue ${gr['rev_guide_m'][0]:,.0f}-{gr['rev_guide_m'][1]:,.0f}M ('{gr['rev_quote']}', {gr['doc']}; the segment bridge only)",
                f"GAAP operating income ${go['op_income_guide_m'][0]:,.0f}-{go['op_income_guide_m'][1]:,.0f}M (dollars, display only, {go['doc']})"]
        fw = next((g for g in reversed(fy_guides) if g.get("fy_words") and g["published"] > ge["published"]), None)
        if fw:      # words about the year's ranges: the last numeric ones stand (the ACN rule)
            bits.append(f"the company '{fw['fy_words']}' ({fw['doc']}): words, so the last numeric ranges stand")
    else:
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"the {fwd_label}, applied to the year (no {fy_now} revenue range in a filing)"
        bits = [no_eps + f", so FY{last_fy % 100:02d}'s EPS stands", f"no {fy_now} revenue or operating income range stands"]
    margin_bit = (f"; GAAP operating margin {pct_rng(gm['op_margin_guide_pct'])} (the row '{gm['margin_row']}', {gm['doc']}, as rounded there), a "
                  f"guided step from {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%" if gm else
                  f"; no {fy_now} operating margin row, so no guided step (none is derived from two dollar ranges)")
    guide_text = (f"{next_q} outlook: {q_text}; {fy_now} guide" + (f" ({', '.join(dict.fromkeys(g['doc'] for g in fy_guides))})" if fy_guides else "") + ": "
                  + "; ".join(bits) + margin_bit)
    cat3 = (f"(3) The {fy_now} EPS guide — ${_eps_rng(ge['eps_guide'])} GAAP ({ge['doc']})" if ge else
            f"(3) A numeric {fy_now} EPS range — none stands in a filing")
    margin_guided = bool(gm)
    fy_margin_base = round(sum(gm["op_margin_guide_pct"]) / 2, 4) if gm else h["prev_fy_op_margin"]
    guide_src = [g["source"] for g in fy_guides]

    # ── dividend: the latest declared quarterly rate public on AS_OF, annualized, from a release or the vintage (none before August 2011) ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, div_src = max(divs, key=lambda x: x[0])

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
    fy = lambda d: min(fiscal_year(d), cur_fy)    # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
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

    # ── era-dependent text, from facts only: no disruption theme is live for a software company on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A slowdown shows up in the next quarter's revenue guide first, then in\n"
                "  deferred revenue and the operating margin.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],
                                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
                                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]), (as_of, live, "a theme with no encoding is live: decide its encoding first")
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a software company on this date (OFFSHORE, the one theme live, is "
           f"scoped to IT services; Intuit sells software and buys such services: '{h['offshore_quote']}'), so the watch list is empty and these "
           "words stay here (the PEP obesity rule)")
    others = ""             # the themes live after CLOUD: out of scope (text only)
    if len(live) > 2:
        assert h.get("theme_words"), (as_of, "ECOMMERCE is live: the vintage needs the 10-K's own words")
        others = (f"; ECOMMERCE covers physical retail, malls, grocery and distribution, while Intuit sells software, its packaged part also through "
                  f"stores ('{h['theme_words']['ECOMMERCE']}', the {h['published_note']})")
        if len(live) > 3:
            others += ("; STREAMING covers linear TV networks and pay-TV bundles" + (" and ENERGY_TRANSITION oil, gas and coal reserves and refining" if len(live) > 4 else "")
                       + f": Intuit owns none, and the {h['published_note']} has no words on them"
                       + (f", except climate change in a list of hazards to its own operations ('{h['theme_words']['ENERGY_TRANSITION']}')"
                          if h["theme_words"].get("ENERGY_TRANSITION") else
                          f", except climate change among the risks to its own operations ('{h['theme_words']['CLIMATE_RISK']}')"
                          if h["theme_words"].get("CLIMATE_RISK") else ""))
        if len(live) > 5:
            others += "; EV covers combustion powertrains, auto parts and fuel retail, which Intuit does not sell"
        if len(live) > 6:
            assert h["theme_words"].get("CRYPTO"), (as_of, "CRYPTO is live: the vintage needs the 10-K's own words")
            others += (f"; CRYPTO covers payments networks, banks, exchanges and remittance bypassed by crypto and DeFi, while Intuit processes small businesses' "
                       f"payments beside its software and names banks and processors as its rivals there ('{h['theme_words']['CRYPTO']}', the {h['published_note']}, "
                       + (f"whose words on such technology are about its own use of it: '{h['theme_words']['CRYPTO_OWN']}')" if h["theme_words"].get("CRYPTO_OWN") else
                          "which has no words on crypto)"))
        if len(live) > 8:       # (2022-2026) GLP1
            others += f"; GLP1 covers food, beverages and medical devices, and the {h['published_note']} has no words on it"
    if len(live) >= 2:      # CLOUD live (2012-10-30): out of scope, the company's own cloud words quoted (text only)
        assert h.get("cloud_quote"), (as_of, "CLOUD is live: the vintage needs the company's own cloud words")
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is scoped to Intuit's business on this date: OFFSHORE covers IT services (Intuit "
               f"sells software and buys such services: '{h['offshore_quote']}'), and CLOUD covers on-premise hardware, storage, legacy databases and "
               f"data-center outsourcing, while the company's own cloud words are about how it delivers and grows ('{h['cloud_quote']}', {h['cloud_doc']})"
               + (f" and about rivals in its markets ('{h['cloud_rival_quote']}', the same 10-K)" if h["cloud_rival_quote"] else "") + others
               + "; so the watch list is empty and these words stay here (the CRM and ADBE reading)")
    genai = next((t for t in live if t[1] == "GENAI"), None)
    if genai:               # (2022-2026) scoped to software seats, which Intuit sells: on the watch list only from a 10-K that names it as a competitive risk
        scope = TAXO["themes"]["GENAI"]["scope"]
        tail = "; so the watch list is empty and these words stay here (the CRM and ADBE reading)"
        lead = "; no disruption theme in taxonomy_eras.json is scoped to Intuit's business on this date: OFFSHORE"
        assert why.count(tail) == 1 and why.count(lead) == 1
        rival = [e for e in facts["events"] if e["theme"] == "GENAI" and e["published"] == h.get("tenk_published", h["published"])]      # a 10-K's words lapse with the next 10-K
        if not rival:       # live, but the 10-K in force names no rival's AI (text only)
            why = why.replace(lead, "; no disruption theme in taxonomy_eras.json is on the watch list on this date: OFFSHORE").replace(
                tail, f"; GENAI is scoped to '{scope}': the scope names software seats, which Intuit sells, but a theme joins the watch list only from a company filing "
                      f"that names it as a competitive risk (the MSFT, CRM and ADBE rule), and the {h['published_note']} speaks of AI only in its industry and in "
                      f"Intuit's own offerings ('{h['ai_words']}'), with no word on generative AI" + tail)
            sig_name, trigger = "Disruption theme: none on the watch list", "No live disruption theme is on the watch list"
            theme_summary = f"no disruption theme is on the watch list (GENAI is live, but the {h['published_note']} names no rival's AI as a risk)"
        else:               # company-acknowledged, no market read, a factor pair that nets to zero (the MSFT, CRM and ADBE rule)
            e, stage = rival[-1], "genai"
            why = why.replace(lead, "; of the disruption themes in taxonomy_eras.json only GENAI is scoped to Intuit's business on this date: OFFSHORE").replace(
                tail, f"; GENAI is scoped to '{scope}': Intuit sells software seats, and the {e['doc']} names rivals' AI as a competitive risk, so GENAI is on the watch "
                      "list, company-acknowledged with no market read (the MSFT, CRM and ADBE rule); the other themes' words stay here (text only)")
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            watch = [{"theme": "GENAI", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Intuit's own {e['doc']}, under '{e['heading']}', says '{e['risk_quote'].rstrip('.')}'. It builds AI of its own: '{e['offering']}' The stock "
                                 f"trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (GENAI) only if dated evidence shows the "
                                 "market pricing AI substitution of Intuit's software seats specifically.")}]
            factors = [("Generative AI: Intuit builds AI into its own platform", 0.2, 0.10), (f"AI competition ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
            sig_name = "Generative AI: net effect on software seats"
            trigger = "Customers move bookkeeping and tax work to general AI tools faster than Intuit's own AI keeps them"
            theme_summary = "generative AI is live and company-acknowledged; no dated evidence ties the multiple to it"
    cat4 = (f"(4) Operating expenses — support, selling and marketing, R&D and G&A {latest['opex_pct']:+.1f}% against revenue "
            f"{latest['sales_pct']:+.1f}% in {latest['quarter']} ({latest['opex_gap_pp']:+.1f}pp)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + guide_ids + guide_src + split_ids + ([div_src] if div_src else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, INTU and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/INTU/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's split-adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "deferred_b", "deferred_pct", "gross_margin",
                   "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['deferred_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
INTU Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: INTU)  ·  {h["business_line"]}
Generated by retro/build_intu.py from retro/facts/INTU.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "INTU"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); packaged-software signals with "
               "Intuit's rule-T thresholds; fiscal years ending on July 31")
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

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} and {fy_now} guides ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # the next-quarter revenue range as growth on the same quarter a year before
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: the fiscal-year GAAP operating margin row, a guided step from the last full year's margin; the signal takes the step" if margin_guided else "False: no fiscal-year margin row, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} deferred revenue " + (f"{latest['deferred_pct']:+.1f}% YoY" if latest['deferred_pct'] is not None else "not comparable with the year before"))}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and investments ${latest['cash_b']:.3f}B ({latest['quarter']}), {latest.get('debt_note', 'no debt')}, {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), " + (f"dividend ${dividend:.2f} a year" if dividend else "no dividend"))}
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
    if min(eps_hist) > 2003:      # ten full years: the engine's comment on the short history no longer describes it
        old = ("Intuit's history starts with\n# FY2003 (the years before it are losses or distorted), long enough to measure every rule.")
        assert engine.count(old) == 1, "the engine's history comment has changed"
        engine = engine.replace(old, "The history here holds\n# the ten fiscal years to the latest one, long enough to measure every rule.")
    if latest["deferred_pct"] is None:      # (Q1-Q3 FY19) deferred revenue growth not comparable: the signal has no value and scores BASE
        for old, new in (
                ('float(LATEST["deferred_pct"]), True,', 'LATEST["deferred_pct"], True,'),
                ('f"BASE floor (vs {s[6]:+.0f} now)"', '"BASE floor" + ("" if s[6] is None else f" (vs {s[6]:+.0f} now)")'),
                ("{L['deferred_pct']:+.1f}%; support + S&M", "(growth not comparable); support + S&M"),
                ("{_now(bv - cv, u):>6}", "{_now(None if cv is None else bv - cv, u):>6}"),
                ("({L['deferred_pct']:+.1f}% YoY now)", "(growth not comparable now)"),
                ("{sval-sig[6]:>+9.1f}", "{'n/r' if sig[6] is None else f'{sval-sig[6]:+.1f}':>9}"),
                ("Deferred revenue — {L['deferred_pct']:+.1f}% YoY in {L['quarter']}:", "Deferred revenue — growth not comparable in {L['quarter']}:")):
            assert engine.count(old) == 1, (old, "the engine's text has changed")
            engine = engine.replace(old, new)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/INTU)")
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
