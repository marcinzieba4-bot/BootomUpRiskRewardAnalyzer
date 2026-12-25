#!/usr/bin/env python3
"""
Build EBAY retrospective models from the dated fact sheet (retro/facts/EBAY.json).

eBay Inc., Nasdaq: EBAY (CIK 1065088), listed 1998-09-24: online marketplaces, payments (PayPal) and, to November 2009, communications
(Skype). The INTU sibling (build_intu.py) with a calendar fiscal year and eBay's fields: the same frozen rules (retro method r2), the same
weekly dates and market statistics, and signals with eBay's own rule-T thresholds (retro/templates/ebay_engine.py.tmpl). For each as-of
date the builder
  1. selects only the history vintage, prints, guides and notices whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (Yahoo's series is put back on the AS_OF share basis;
     per-share facts published before a split are divided by it: on_basis),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "EBAY"; decided before any EBAY model was built or scored):
  - EPS: GAAP diluted EPS before the cumulative effect of accounting changes, each year from the latest 10-K that reports it. The company's
    non-GAAP figures also remove stock-based compensation and amortization, which recur, so GAAP stands (the AVGO, PFE and NFLX rule);
  - FY2007 is excluded, distorted by the impairment of Skype's goodwill (the AAPL FY2002 test): from its release only that year and its own
    days leave the EPS history and the P/E window, and its revenue and shares stay (the NKE FY2018 rule);
  - current-FY EPS: the midpoint of the fiscal-year GAAP diluted EPS range in the release's guidance table, as published. The 2009 releases
    give no fiscal-year range, so FY2008's EPS stands (the rollover and BKNG FY2009 rule);
  - forward revenue growth: the next quarter's revenue range, read against the same quarter a year before in the same release (the level rule);
  - guided margin step: the fiscal-year GAAP 'Operating margin' row, compared like with like (the ETN rule): the goodwill impairment is left
    out of whichever side holds it (FY2007's own margin, and the FY2007 guide of October 2007). The 2009 releases have no row, so no step;
  - the fiscal-year revenue range sets the segment bridge's total only (display);
  - dividend: none ('We have never paid cash dividends on our stock ...').
The kind is DURABLE. OFFSHORE, the one theme live to 2012, is scoped to IT services. The builder refuses any other live theme, events, a
dividend and a change of company name until an encoding is decided.
Added for 2010-2013 (facts by retro/generators/ebay/gen_ebay_2010.py; no earlier model changes): CLOUD (live from 2012-10-30) is read on the
vintage 10-K's own words and out of scope (theme_reads); a guide of a later 8-K that updates a release's ranges (updates: the release's
source id) counts from its own date; an open notice ends when a later release overtakes it (notice_ends); the gross margin signal's trigger stops
naming Skype's calls from the release that reports the sale. FY2009 and FY2011 stay in the history: their listed one-off items, charges
less benefits, are under the income without them (the mirror test).
Added for 2014-2017 (facts by retro/generators/ebay/gen_ebay_2014.py; no earlier model changes):
  - the distribution of PayPal (one share for each share, after the close of 2015-07-17) is a 'distributions' record: Yahoo's 2376:1000 of
    2015-07-20 is undone for the days before it, so every price is the price as traded (the SO, HON, ABT, COP and HPQ rule); from it on only
    guides of the company that stayed are used, and the segment bridge shows the segment that stayed;
  - the history keeps PayPal until a 10-K restates it (the fiscal 2015 one, 2016-02-02), which takes FY2011 out (the one-off test on the
    restated basis, the ABT 2012 rule); FY2014 and FY2016 are out from their own Q4 releases (the test, and its mirror);
  - a guide may give growth in words of its own (level_m None: fwd_label, fwd_short, fwd_period, rev_growth_pct) and count from a later day
    than its release (from: the guide of 2015-07-16 for eBay alone counts from the distribution);
  - a reported quarter given again in a later 8-K takes the new figures from that day (print_recasts);
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on the vintage 10-K's own words and out of scope;
  - a release after Thursday's close counts from the Friday and meets that day's close (2017-07-21, the AVGO and HPQ rule).
Added for 2018-2021 (facts by retro/generators/ebay/gen_ebay_2018.py; no earlier model changes):
  - FY2017 is out from its Q4 release (the one-off test: the charge of the Tax Act); FY2018, FY2019 and FY2020 are kept;
  - an 8-K that gives past quarters again without a business that leaves is a vintage of its own day: its years are the sums of its quarters;
  - dividend: the latest declared quarterly rate, four times, from the latest print that states one (dividend_annual), else the vintage;
  - EV and CRYPTO are read on the vintage 10-K's own words and out of scope;
  - the 2021 releases guide one quarter alone, so FY2020's EPS stands (the rule of 2009).
Added for 2022-2026 (facts by retro/generators/ebay/gen_ebay_2022.py; no earlier model changes):
  - FY2021, FY2022 and FY2023 are out from their Q4 releases (the one-off test: the stakes and warrants of the businesses sold, marked to market);
  - a guided loss has no P/E (the LLY 2008, CRM 2012 and CVS 2025 rule): read as no EPS range, so the last year in the history stands;
  - with no EPS range and the last year out, the last year still in the history stands, however old (the FCX 2015-2017 and GE 2022-2024 rule);
  - GENAI and GLP1 are read on the vintage 10-K's own words and out of scope (the BKNG and AMZN reading).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. eBay released on Wednesdays after the close, so a print counts from the Thursday and meets the Friday close.

Output goes to staging/retrospective/EBAY until the series is added to the archive (--out archive/retrospective/EBAY).

Usage
  python3 retro/build_ebay.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_ebay.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_ebay.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_ebay.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_ebay.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/EBAY/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "EBAY.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "ebay_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "EBAY")
SYMBOL = "EBAY"
HISTORY_YEARS = 10
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_m", "prior_label", "prior_sales_m", "yoy_pct", "quote", "quarter_note",
              "eps_q_gaap", "eps_q_non_gaap",                            # the next quarter's EPS ranges (display)
              "rev_guide_m", "rev_quote",                                # the fiscal-year revenue range (the segment bridge)
              "op_margin_guide_pct", "margin_row", "margin_charge_k", "margin_like_pct",      # the fiscal-year GAAP operating margin row
              "eps_guide", "eps_row", "eps_guide_note", "eps_non_gaap",  # the fiscal-year GAAP EPS range
              "updates",                                                 # the source id of the release whose ranges a later 8-K updates
              "from", "fwd_label", "fwd_short", "fwd_period", "rev_growth_pct",  # a guide without a dollar range; the day it counts from
              "basis_note"}                                              # the sheet's own words on the basis of a range and its year-ago quarter
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"rev": (-10, 29, 68, 161), "gmv": (-29, 18, 66, 1257), "gross_margin": (-1450, -690, 60, 410),
                     "opex_gap": (82, 37, -7, -27), "op_margin": (-3420, -1630, 160, 1060)}
RULE_T_KEYS = {"rev": (1, False), "gmv": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}


def fiscal_year(day):
    """eBay's fiscal year is the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current); $ thousands, volume in $ millions)."""
    pct = lambda a, b: (b / a - 1) * 100
    if k == "rev":
        return round(pct(*r["revenue_k"]) + 0.0, 2)
    if k == "gmv":
        return round(pct(*r["gmv_m"]) + 0.0, 2)
    if k == "opex_gap":
        return round(pct(*r["opex_k"]) - pct(*r["revenue_k"]) + 0.0, 2)
    (x0, x1), (a0, a1) = r["gross_profit_k" if k == "gross_margin" else "op_income_k"], r["revenue_k"]
    return round((x1 / a1 - x0 / a0) * 10000 + 0.0, 1)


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
                gmv_b=round(r["gmv_m"] / 1000, 3), gmv_pct=r1(pct(r["gmv_prior_m"], r["gmv_m"])),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2),
                op_margin_bp=r1((om - om0) * 100), opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(r["sales_prior_k"], r["sales_k"])))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def check_guide(g):
    lv = g["level_m"]             # a dollar range for the next quarter, read against the year-ago quarter
    if lv is None:                # growth in the release's own terms: no dollar range to check
        assert g["fwd_label"] and g["fwd_short"] and g["yoy_pct"][0] <= g["yoy_pct"][1], g["doc"]
        return
    assert lv[0] <= lv[1] and [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")
    if g.get("eps_guide") is not None:
        assert g["eps_guide"][0] <= g["eps_guide"][1], g["doc"]
    if g.get("margin_charge_k"):  # the charge the row holds, as a share of the guided revenue, back on
        share = g["margin_charge_k"] / (sum(g["rev_guide_m"]) / 2 * 1000) * 100
        assert g["margin_like_pct"] == round(g["op_margin_guide_pct"] + share, 2), g["doc"]


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides per-share values
    whose filing predates it and multiplies share counts by it (the NVDA, CRM and INTU helper). Each history year carries the date of the
    filing it comes from ('eps_published', 'shares_published'). Also returned: the ids of the filings that record the splits used."""
    f = copy.deepcopy(facts)
    splits = [s for s in f["splits"] if s["effective"] <= as_of]
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    used = []
    for v in f["history_vintages"]:
        if v["published"] > as_of:
            continue
        notes = []
        for s in splits:
            restated = [y for y in sorted(v["eps_normalized"]) if v["eps_published"][y] < s["effective"]]
            if restated:
                notes.append(f"FY{restated[0][2:]}" + (f"-FY{restated[-1][2:]}" if len(restated) > 1 else "") + f" per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']}")
                used.append(s["source"])
        v["eps_normalized"] = {y: e / k(v["eps_published"][y]) for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: n * k(v["shares_published"][y]) for y, n in v["diluted_shares_m"].items()}
        v["split_note"] = "; ".join(notes)
    assert all(k(x["published"]) == 1 for x in f["prints"] + f["guides"] if x["published"] <= as_of), "a split after the first print or guide needs its encoding first"
    return f, used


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
    encoded = [s["effective"] for s in facts["splits"] if s["effective"] <= as_of]
    assert all(d in yahoo_splits for d in encoded), "a split's effective date must match the price data"
    # a factor in the price data after the last split the fact sheet encodes, on or before AS_OF, needs its encoding first
    dists = [x for x in facts.get("distributions", []) if x["published"] <= as_of and x["effective"] <= as_of]
    if [d for d in yahoo_splits if max(encoded) < d <= as_of] != [x["effective"] for x in dists]:
        sys.exit(f"{as_of}: the price data has a split the fact sheet does not encode; encode it first")
    dist = dists[-1] if dists else None
    assert len(dists) <= 1 and (not dist or dist["completed"]["published"] <= as_of), (as_of, "a second distribution, or one not yet reported as completed: decide the encoding first")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    if dist:    # a distribution is not a split: the days before it keep the price as traded, with what was distributed
        k = retro_tool.split_factor(chart, (dt.date.fromisoformat(dist["effective"]) - dt.timedelta(days=1)).isoformat()) / fx
        px = {d: tuple(v * k for v in hlc) if d < dist["effective"] else hlc for d, hlc in px.items()}
    for kind in ("events", "company_names", "dividends"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the EBAY builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in [v for v in facts["history_vintages"] if v["published"] <= as_of]:
        ys = {int(y) for y in v["eps_normalized"]} | {int(y) for y in v.get("eps_excluded", {})}
        assert v["fiscal_year"] == "the calendar year" and ys == set(range(max(ys) - HISTORY_YEARS + 1, max(ys) + 1)), "ten fiscal years, a year left out named"
    facts, split_ids = on_basis(facts, as_of)
    facts["guides"] = [g for g in facts["guides"] if g["published"] > as_of or g.get("from", g["published"]) <= as_of]
    recasts = [r for r in facts.get("print_recasts", []) if r["published"] <= as_of]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["revenue_usd_b"]}      # every full year reported, an excluded one included
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    for r in recasts:           # a reported quarter that a later 8-K gives again: its figures from that day
        i = next(i for i, p in enumerate(facts["prints"]) if p["quarter"] == r["quarter"])
        facts["prints"][i] = {**facts["prints"][i], **r["fields"]}
        check_print(facts["prints"][i])
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": "", "excluded": {int(y) for y in h.get("eps_excluded", {})}}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # a distorted latest year: its revenue and shares stay, its EPS and its days leave
                h["excluded"] = h["excluded"] | {a["fy"]}
            else:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"], revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"], prev_fy_op_margin_like=a["op_margin_like"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # the ten fiscal years to the latest one (a Q4 print's year keeps the history at ten)
    keep = sorted(reported(h))[-HISTORY_YEARS:]
    trim = lambda d: {y: v for y, v in d.items() if int(y) in keep}
    h.update(eps_normalized=trim(h["eps_normalized"]), revenue_usd_b=trim(h["revenue_usd_b"]), diluted_shares_m=trim(h["diluted_shares_m"]),
             excluded=h["excluded"] & set(keep))
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    again = [r for r in recasts if r["quarter"] == latest["quarter"] and "prev_sales_pct" in r]
    if again:                   # the quarter before it, given again by the same 8-K
        prev = (again[-1]["prev_sales_pct"], prev[1])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1                                  # the year after the last full year reported, excluded or not
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    fy_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and (not dist or g.get("from", g["published"]) >= dist["effective"])]
    stated = lambda k: next((g for g in reversed(fy_guides) if g.get(k) is not None), None)
    ge, gr, gm = stated("eps_guide"), stated("rev_guide_m"), stated("op_margin_guide_pct")
    gw = None if gr else stated("rev_growth_pct")            # the year's revenue as growth alone (display)
    gl = ge if ge and sum(ge["eps_guide"]) <= 0 else None    # a guided loss has no P/E: read as no EPS range
    if gl:
        ge = None
    gone = ", ".join(f"FY{y % 100:02d}" for y in range(last_fy + 1, cur_fy))         # the years after the last one in the history, all left out
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 6)
        assert eps_now > 0, (as_of, "no positive GAAP EPS range: decide the encoding first")
        eps_label = f"{fy_e} EPS, guide midpoint (GAAP ${_eps_rng(ge['eps_guide'])}, {ge['doc']})"
        eps_long = eps_label + (f"; {ge['eps_guide_note']}" if ge.get("eps_guide_note") else "")
    elif gl or gone:        # a guided loss, or no range and the last year left out: the last year in the history stands
        assert all(y in h["excluded"] for y in range(last_fy + 1, cur_fy)), (as_of, "a year missing from the history that is not left out by a rule")
        eps_now = eps_hist[last_fy]
        eps_long = eps_label = (f"{fy_e}: " + (f"the {fy_now} EPS range is a loss (GAAP ${_eps_rng(gl['eps_guide'])}, {gl['doc']}) and gives no P/E" if gl else f"no {fy_now} EPS range in a filing to date")
                                + f", so FY{last_fy % 100:02d}'s ${money(eps_now)} stands, the last year in the history" + (f" ({gone} left out)" if gone else ""))
    else:       # no fiscal-year range in a filing: the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        eps_long = eps_label = f"{fy_e}: no {fy_now} EPS range in a filing to date, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    # ── forward revenue growth: the range for the quarter after the latest print, as growth on the same quarter a year before ──
    g = [g for g in facts["guides"] if g["published"] <= as_of][-1]
    assert g["quarter"] == next_q and latest["source"] in (g["source"], g.get("updates")), (as_of, "the latest release has no next-quarter range: decide the encoding first")
    fwd = list(g["yoy_pct"])
    fwd_label, fwd_short, fwd_period = f"{next_q} revenue guide ({g['doc']})", f"{next_q} guide YoY", next_q
    if g["level_m"] is None:
        fwd_label, fwd_short, fwd_period = g["fwd_label"], g["fwd_short"], g.get("fwd_period", next_q)
    q_text = g["quote"] if g["level_m"] is None else (f"{next_q} net revenues ${g['level_m'][0]:,.0f}-{g['level_m'][1]:,.0f}M ('{g['quote']}') against {g['prior_label']}'s "
              f"${g['prior_sales_m']:,.1f}M: {_range(fwd)} YoY; quarter EPS ${_eps_rng(g['eps_q_gaap'])} GAAP, ${_eps_rng(g['eps_q_non_gaap'])} non-GAAP (display only)"
              + (f"; {g['basis_note']}" if g.get("basis_note") else "") + (f"; '{g['quarter_note']}'" if g.get("quarter_note") else ""))
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev = f"FY{max(rev) % 100:02d}"
    groups, groups_basis = h["groups"], h["groups_basis"]
    if dist and h["published"] < dist["effective"]:          # the bridge shows the segment that stayed, on its own last year (display)
        groups, groups_basis = dist["groups"], dist["groups_basis"]
    if gr:      # the fiscal-year revenue range: the segment bridge only (display)
        fy_rev_b = sum(gr["rev_guide_m"]) / 2 / 1000
        fy_rev_label = f"{fy_now} revenue guide (${gr['rev_guide_m'][0]:,.0f}-{gr['rev_guide_m'][1]:,.0f}M, {gr['doc']})"
        ey = ge or gl
        year_text = (f"{fy_now} guide ({ey['doc']}): GAAP diluted EPS ${_eps_rng(ey['eps_guide'])} ({'the row' if ' | ' in ey['eps_row'] else 'the words'} '{ey['eps_row']}'; ${_eps_rng(ey['eps_non_gaap'])} non-GAAP, display only)"
                     + (f"; a loss gives no P/E, so FY{last_fy % 100:02d}'s EPS stands" if gl else "")
                     + (f"; {ey['eps_guide_note']}" if ey.get("eps_guide_note") else "")
                     + f"; net revenues ${gr['rev_guide_m'][0]:,.0f}-{gr['rev_guide_m'][1]:,.0f}M ('{gr['rev_quote']}'; {'' if gr['doc'] == ey['doc'] else gr['doc'] + '; '}the segment bridge only)")
    elif gw:    # after the distribution, before a year's dollar range: growth on the segment that stayed
        base = sum(x[1] for x in groups)
        fy_rev_b = base * (1 + sum(gw["rev_growth_pct"]) / 2 / 100)
        fy_rev_label = f"{fy_now} revenue growth guide ({_range(gw['rev_growth_pct'])} currency-neutral, {gw['doc']}) on the {groups[0][0]} segment's ${base:.3f}B of {fy_prev}"
        year_text = (f"{fy_now} guide ({ge['doc']}): GAAP diluted EPS ${_eps_rng(ge['eps_guide'])} (the row '{ge['eps_row']}'; ${_eps_rng(ge['eps_non_gaap'])} non-GAAP, display only)"
                     + (f"; {ge['eps_guide_note']}" if ge.get("eps_guide_note") else "") + f"; net revenues {_range(gw['rev_growth_pct'])} currency-neutral ('{gw['rev_quote']}'; the segment bridge only)")
    else:
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"the {fwd_label}, applied to the year (no {fy_now} revenue range in a filing)"
        year_text = f"{fy_now}: no range for the year's EPS, revenue or margin in a filing to date, so FY{last_fy % 100:02d}'s EPS stands"
    margin_guided = bool(gm)
    margin_from = h["prev_fy_op_margin_like"] if gm else h["prev_fy_op_margin"]       # like with like: the goodwill impairment out of either side
    fy_margin_base = (gm.get("margin_like_pct") or gm["op_margin_guide_pct"]) if gm else h["prev_fy_op_margin"]
    if gm:
        margin_bit = f"; GAAP operating margin about {gm['op_margin_guide_pct']:g}% (the row '{gm['margin_row']}')"
        if gm.get("margin_charge_k"):
            margin_bit += (f", which holds the ${gm['margin_charge_k'] / 1000:,.1f}M goodwill impairment: {fy_margin_base:.2f}% with that charge added back on the guided revenue, "
                           f"against {h['fy_label']}'s {margin_from:.2f}% (like with like)")
        elif margin_from != h["prev_fy_op_margin"]:
            margin_bit += (f", a step from {h['fy_label']}'s {margin_from:.2f}% before the goodwill impairment (like with like; {h['prev_fy_op_margin']:.2f}% as reported)")
        else:
            margin_bit += f", a step from {h['fy_label']}'s {margin_from:.2f}%"
    else:
        margin_bit = "; no guided margin step"
    # notices: words that set no field (text only), each until the next print, until the notice that overtakes it, or open
    ended = {x["id"] for x in facts.get("notice_ends", []) if x["published"] <= as_of}      # overtaken by a later release
    pub_n = [x for x in facts["notices"] if x["published"] <= as_of]
    if "skype_close" in ended:      # Skype's calls have left the business: the gross margin signal's trigger names payments alone
        assert engine.count("Payments and calls outgrow marketplaces") == 1
        engine = engine.replace("Payments and calls outgrow marketplaces", "Payments outgrow marketplaces")
    if dist:                        # and payments have left too
        for a_, b_ in (("Payments outgrow marketplaces", "Lower-margin platforms outgrow the marketplace"), ("Fees and payment revenue slow together", "Transaction fees and marketing services slow together")):
            assert engine.count(a_) == 1
            engine = engine.replace(a_, b_)
    if h.get("gm_trigger"):         # the marketplace is alone, and its 10-K names what moves its cost of revenue
        assert engine.count("Lower-margin platforms outgrow the marketplace") == 1
        engine = engine.replace("Lower-margin platforms outgrow the marketplace", h["gm_trigger"])
    notices = [x for x in pub_n if x["id"] not in ended and (x["until"] == "end" or (x["until"] == "next print" and latest["published"] <= x["published"])
                                    or (x["until"] not in ("end", "next print") and x["until"] not in {n["id"] for n in pub_n}))]
    guide_text = f"{next_q} outlook: {q_text}; {year_text}{margin_bit}" + "".join(f"; {x['text']}" for x in notices)
    cat3 = (f"(3) The {fy_now} EPS guide — ${_eps_rng(ge['eps_guide'])} GAAP ({ge['doc']})" if ge else
            f"(3) A {fy_now} EPS range above zero — the latest is a loss, ${_eps_rng(gl['eps_guide'])} GAAP ({gl['doc']})" if gl else
            f"(3) A numeric {fy_now} EPS range — none in a filing to date")
    guide_ids = [g["source"]] + [x["source"] for x in (ge or gl, gr, gw, gm) if x] + [x["source"] for x in notices]

    dv = next((p for p in reversed(prints) if p.get("dividend_annual") is not None), h)      # the latest declared rate: the latest print that states one, else the vintage
    dividend, dividend_note = dv["dividend_annual"], dv["dividend_note"]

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
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fy(d) not in h["excluded"]]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in sorted(h["excluded"]))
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

    # ── era-dependent text, from facts only: no disruption theme is live for an online marketplace on AS_OF ──
    live = sorted(k for k, t in TAXO["themes"].items() if t["live_from"] <= as_of)
    more = [k for k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1") if k in live]
    assert live in (["OFFSHORE"], ["CLOUD", "OFFSHORE"], sorted(["CLOUD", "OFFSHORE"] + more)), (as_of, live, "a theme with no encoding is live: decide its encoding first")
    stage = "none"
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A slowdown shows up in the next quarter's revenue guide first, then in\n"
                "  merchandise volume and the operating margin.")
    theme_summary = "no disruption theme has dated evidence"
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for an online marketplace on this date (OFFSHORE, the one theme live, is scoped to "
           "IT services, which eBay does not sell), so the watch list is empty")
    if "CLOUD" in live:     # out of scope, read on the vintage 10-K's own words
        cl = TAXO["themes"]["CLOUD"]
        why = (h["why"] + "; no live disruption theme covers an online marketplace on this date: OFFSHORE is scoped to IT services, which eBay does not sell, and CLOUD "
               f"(live from {cl['live_from']}) to '{cl['scope']}', and {h['theme_reads']['CLOUD']}"
               + "".join(f"; {k} (live from {TAXO['themes'][k]['live_from']}) is scoped to '{TAXO['themes'][k]['scope']}', and {h['theme_reads'][k]}" for k in more)
               + ", so the watch list is empty")
    cat4 = (f"(4) Operating expenses — marketing, product development, G&A and transaction losses {latest['opex_pct']:+.1f}% against revenue "
            f"{latest['sales_pct']:+.1f}% in {latest['quarter']} ({latest['opex_gap_pp']:+.1f}pp)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:                # accepted after the close of the day before, in a week with no later day
        day0 = max(d for d in days if d < as_of)
        assert f"released after the close of {day0}" in same_day[-1]["release"], (as_of, "a print of the as-of date itself: decide the encoding first")
        tag = f"(day after the {same_day[-1]['quarter']} print)"

    company, exchange = h["company"], h["exchange"]
    line = dist["business_line"] if dist and h["published"] < dist["effective"] else h["business_line"]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [r["source"] for r in recasts if r["quarter"] in {p["quarter"] for p in prints}] + [public[i - 1]["source"]] + guide_ids + split_ids + ([dist["source"], dist["completed"]["source"]] if dist else [])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, EBAY and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/EBAY/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "gmv_b", "gmv_pct", "gross_margin",
                   "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['gmv_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
EBAY Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: EBAY)  ·  {line}
Generated by retro/build_ebay.py from retro/facts/EBAY.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "EBAY"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); marketplace signals with "
               "eBay's rule-T thresholds; calendar fiscal years")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the AS_OF share basis) ───────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below{f"; the days before {dist['effective']} are priced as traded, with {dist['name']}" if dist and window[0] < dist['effective'] else ""}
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
PREV_FY_MARGIN = {margin_from}   # operating margin, {h["prev_fy_op_margin_note"]}{f": {h['prev_fy_op_margin']}% as reported; here before the goodwill impairment, as the guide is (like with like)" if margin_from != h["prev_fy_op_margin"] else ""}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided operating margin step" if margin_guided else "Operating margin change")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} and {fy_now} guides ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_long}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the next-quarter revenue range as growth on the same quarter a year before" if g["level_m"] else "no dollar range for the next quarter: see the label"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: the fiscal-year GAAP operating margin row, a guided step from the last full year's margin, like with like; the signal takes the step" if margin_guided else "False: no fiscal-year margin row, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in groups])}
GROUPS_BASIS    = {R(groups_basis)}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net revenues {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} merchandise volume {latest['gmv_pct']:+.1f}% YoY")}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and investments ${latest['cash_b']:.3f}B ({latest['quarter']}), {latest['debt_note']}, {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), " + (f"a dividend of ${dividend:.2f} a year" if dividend else "no dividend"))}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = []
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/EBAY)")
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
