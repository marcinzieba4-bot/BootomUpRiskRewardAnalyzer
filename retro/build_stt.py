#!/usr/bin/env python3
"""
Build STT retrospective models from the dated fact sheet (retro/facts/STT.json).

The STT sibling of build_bny.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with a fee
business's signal set and State Street Corporation's own rule-T thresholds (retro/templates/stt_engine.py.tmpl). For each as-of date the
builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's STT series, adjusted for the 2-for-1 split of 2001;
     proved against the prices the annual reports print by the generator),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "STT"; decided before any STT model was built
or scored):
  - revenue: total revenue at GAAP, gains and losses in, as reported; the acquisition of Investors Financial (2007-07-02) in as published;
  - EPS: diluted EPS from continuing operations before extraordinary items, at the company's operating-basis figure where it leaves out
    one-off items alone (the ACN rule), each year from the latest filing that prints one; the 10-Ks of FY2007 and FY2008 print GAAP only,
    so those years keep the release's (or the 8-K's) figure;
  - current-FY EPS: the midpoint of the company's operating EPS goal for the year, a range or a growth range on the base it names (the UPS
    and PG 'eps_growth' rule); "approximately flat" is 0% (the 'flat is 0' rule);
  - forward revenue growth: no filing guides a quarter, so the year's operating revenue growth goal stands in (method r2's fallback);
  - goals restated in words ("the middle of the ranges", "to exceed the high end") and one-sided bounds leave the last numeric range (the ACN
    words rule); the words are in the texts;
  - guided margin step: none; every signal is at GAAP as published, one-off items in;
  - a quarter a later filing prints again takes that filing's figures from its date ('restated', the JPM encoding): Q4 2008 and its full year
    from the 8-K of 2009-02-05, Q3 2009 from its 10-Q of 2009-11-06;
  - dividend: the latest declared quarterly rate, each from the first filing that states it ('dividends');
  - the tier 1 ratio is displayed from the latest filing that prints one ('tier1'); the government's preferred stock, the common stock
    offerings ('capital', the latest public) and charges, plans and deals ('notices', since the latest 10-K) are text.
The kind is DURABLE. No disruption theme in taxonomy_eras.json is live for a custody bank before 2012-10-30: the builder refuses any live
theme it has no reading for, and any event, listing, company name, split or distribution until its encoding is decided.

2010-2013 (decided before any of those models was built; retro/README.md, "STT 2010-2013"):
  - from the Q4 2009 release (2010-01-20) the company's operating basis also leaves out the discount accretion on the former conduits' securities,
    a recurring item, so its figures and goals from FY2010 on are text; FY2009 keeps the $4.11 of its own release, FY2010-FY2012 are GAAP;
  - no other goal is in numbers: the last full year's EPS stands for the current year (the rollover rule) and the latest quarter's revenue growth
    stands in for the forward growth (the UNP rule), except from 2010-07-07 to that quarter's release, when the company's early figure for
    Q2 2010 revenue is the next quarter's guide ('quarter' on the guide);
  - CLOUD, live from 2012-10-30, is read on the 10-K in force ('cloud_note', the USB encoding).

2014-2017 (decided before any of those models was built; retro/README.md, "STT 2014-2017"):
  - every year is GAAP: each Q4 release's operating basis still leaves out the discount accretion. From the Q1 2017 release that basis keeps it in
    ('operating_basis'), but no filing of the range prints a full year on it;
  - the company's range for 2014 revenue growth (3-5%, 2014-01-24) is method r2's full-year guide, with no EPS figure beside it: it is the forward
    growth, and the last full year's EPS stands for the current year (the rollover rule);
  - from 2015 the outlooks give fee revenue and net interest revenue only: components, so text (the USB and JPM rule), and the UNP rule stands in;
  - the Q4 2014 quarter and year are printed again on 2015-02-23 ('restated'); the Q4 2015 release revises 2014 and Q3 2015 before the 10-K does
    ('revised' on its full year, 'restated' on Q3 2015);
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on the 10-K in force ('theme_text', the USB encoding).

2018-2021 (decided before any of those models was built; retro/README.md, "STT 2018-2021"):
  - the operating basis printed for a full year from FY2017 on keeps the accretion in and leaves out one-off items alone, so FY2017 and the later
    years are the company's own figures (from the Q4 2018 release 'excluding notable items'), each from the latest filing that prints one;
  - a change in accounting revises 2014-2018: the Q1 2019 release and the 8-K of 2019-05-02 are vintages of their own days, with the notices of the
    10-K before them ('notices_from');
  - no goal for total revenue or EPS of a current year: components and goals for later years are text, and the two fallbacks stand;
  - EV is read on the 10-K in force ('theme_text'); CRYPTO, live from 2020-10-21, names banks in its scope, and the 10-Ks name distributed ledger
    technology ('crypto_quote'), so it goes on the watch list with no market read (the JPM and USB encoding).

2022-2026 (decided before any of those models was built; retro/README.md, "STT 2022-2026"):
  - FY2021-FY2025 are the company's own EPS excluding notable items, each year's items tested as one-offs on its own Q4 release;
  - from the FY2021 10-K on there are no five-year data: each 10-K gives three years, the older ones keep the latest filing that prints them;
  - a change of presentation moves servicing fees of 2020 and 2021: the slides of 2022-03-09, which print both years again, are a vintage of their
    own day ('notices_from') and restate Q4 2021's servicing fees; no total moves;
  - a dividend named as a plan "subject to approval by the Board" is not yet a rate: the 10-Q that declares it is;
  - no goal for total revenue or EPS of a current year: the two fallbacks stand. GENAI and GLP1 are read on the 10-K in force ('theme_text').

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings print, where it is the
first trading day after it. Every release came before the open: of a Tuesday or a Wednesday, and
of a Friday on 2013-01-18, 2013-04-19 and 2013-07-19 and on seven dates of 2014 and 2015, which meet their own day's close (the ACN Good Friday
rule). A 10-Q or 8-K accepted during a
session is public before that day's close (2009-11-06, a Friday).

Output goes to staging/retrospective/STT until the series is added to the archive (--out overrides).
Usage: python3 retro/build_stt.py --weekly 2008-01-01 2008-12-31
       python3 retro/build_stt.py 2008-01-16 ...
"""
import argparse
import datetime as dt
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "STT.json")
ENGINE = os.path.join(HERE, "templates", "stt_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "STT")
SYMBOL = "STT"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-4, 5, 13, 25), "custody": (-13, -1, 12, 52), "expense_gap": (40, 20, -1, -17), "fee": (-1, 7, 15, 27),
                     "pretax_margin": (-2420, -1190, 50, 1110)}
RULE_T_KEYS = {"revenue": (1, False), "custody": (1, False), "expense_gap": (1, True), "fee": (1, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (prior, current)."""
    pct = lambda a, b: (b / a - 1) * 100
    if k in ("revenue", "custody", "fee"):
        return round(pct(*r[{"revenue": "revenue_m", "custody": "custody_b", "fee": "fees_m"}[k]]) + 0.0, 2)
    if k == "expense_gap":
        return round(pct(*r["expense_m"]) - pct(*r["revenue_m"]) + 0.0, 2)
    (o0, o1), (a0, a1) = r["pretax_m"], r["revenue_m"]
    return round((o1 / a1 - o0 / a0) * 10000 + 0.0, 1)


def _rng(g):
    """A growth range as the texts print it."""
    return f"{g[0]:+g}%" if g[0] == g[1] else f"{g[0]:+g}% to {g[1]:+g}%"


def rule_t(rt):
    """Re-derive every annual value and the thresholds; the fact sheet must agree with both."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        vals = {y: rule_t_value(k, r) for y, r in rt[k]["raw"].items()}
        assert vals == rt[k]["values"], (k, "stored values differ from the raw figures")
        v = sorted(vals.values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(r):
    """A print's growth rates, margins and gaps from its raw published figures. A ratio needs a positive base (the RCL, MS and AIG
    rule): no base of this range is negative, and the builder stops at one until its encoding is decided."""
    assert min(r["revenue_m"], r["revenue_m_prior"], r["revenue_prev_q_m"], r["expense_m_prior"], r["fees_m_prior"]) > 0, r
    r1, r2 = (lambda x: round(x + 0.0, 1)), (lambda x: round(x + 0.0, 2))
    pct = lambda a, b: (b / a - 1) * 100
    g = lambda m: pct(r[f"{m}_prior"], r[m])
    m1, m0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_m_prior"] / r["revenue_m_prior"] * 100
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(g("revenue_m")), seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])),
                custody_pct=r1(g("custody_t")), expense_pct=r1(g("expense_m")), expense_gap_pp=r1(g("expense_m") - g("revenue_m")),
                fee_pct=r1(g("fees_m")), pretax_margin=r2(m1), pretax_margin_bp=r1((m1 - m0) * 100))


def check_print(p, as_of="9999"):
    """Re-derive a print's rates (and its restatement's, once public) from its raw figures; they must match the fact sheet."""
    for x in [p] + [r for r in p.get("restated", []) if r["published"] <= as_of]:
        for k, v in derived(x["raw"]).items():
            assert x[k] == v, (p["quarter"], k, x[k], v)


def as_restated(p, as_of):
    """A print with its restatements applied, in order, once each is public (a quarter from the latest filing that reports it)."""
    q = p
    for rs in p.get("restated", []):
        if rs["published"] <= as_of:
            q = {**q, **{k: v for k, v in rs.items() if k not in ("published", "source", "rows")}}
            q["extra_sources"] = list(q.get("extra_sources", [])) + [rs["source"]]
    return q


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert retro_tool.split_factor(chart, as_of) == 1.0, "a split after AS_OF needs an encoding ('splits')"
    px = raw
    for kind in ("listings", "company_names", "events", "distributions", "splits"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the STT builder has no encoding for {kind}; decide one first")
    guides = [g for g in facts["guides"] if g["published"] <= as_of]
    for g in guides:                                   # a goal's EPS range must follow from the growth range and the base it names
        if "eps_growth" in g:
            assert g["eps"] == [round(g["eps_base"] * (1 + x / 100), 4) for x in g["eps_growth"]], g["source"]
        if "eps" in g:                                 # the midpoint is the input (a control may move it by a cent)
            assert abs(g["eps_mid"] - sum(g["eps"]) / 2) <= 0.011, g["source"]
    for p in facts["prints"]:                          # a print public on AS_OF must match its raw figures
        if p["published"] <= as_of:
            check_print(p, as_of)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    public = [as_restated(p, as_of) for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    adj = lambda p: f' as updated in {p["extra_sources"][-1]}' if p.get("extra_sources") else ""     # a full year the company printed again
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):           # the 10-K vintage, once out, wins
            y = str(a["fy"])
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     eps_company={**h["eps_company"], **({y: a["normalization_note"]} if a["eps_normalized"] != a["eps_gaap"] else {})},
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]}{adj(p)})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]}){adj(p)}')
            for z, w in a.get("revised", {}).items():  # an earlier year the same release revises (Q4 2015: the expenses invoiced to clients)
                assert z in h["eps_normalized"] and int(z) < a["fy"], (as_of, z)
                h["eps_normalized"][z], h["revenue_usd_b"][z] = w["eps_normalized"], w["revenue_usd_b"]
            if a.get("revised"):
                h["normalization"] += f'; {a["revised_note"]}'
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    basis = [b for b in facts.get("operating_basis", []) if b["published"] <= as_of]      # a change in what the company's operating basis leaves out

    # ── the company's goals for the current year: the latest numeric range of each, and the latest words on them ──
    mine = [g for g in guides if g["fy"] == cur_fy]
    # a revenue figure for one quarter (an early figure before its release) is that quarter's guide alone, until the quarter is reported
    quarter_guide = [g for g in mine if g.get("quarter") == next_q and "rev_growth" in g][-1:]
    eg, rg = [g for g in mine if "eps" in g][-1:], [g for g in mine if "rev_growth" in g and "quarter" not in g][-1:]
    assert rg or not eg, (as_of, f"a numeric EPS goal for FY{cur_fy} without a revenue goal: decide its fallback first")
    no_goal = not eg                                   # from 2010: no goal in numbers on a basis that leaves out one-off items alone
    if no_goal:
        words = mine[-1] if mine else None
        eg, rg = None, (rg[0] if rg else None)         # 2014: a revenue goal in numbers without an EPS goal
    if no_goal:
        # ── the fallbacks: the last full year's EPS stands (the rollover rule); the latest quarter's revenue growth stands in (the UNP rule) ──
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no usable EPS goal in numbers, so {h['fy_label']}'s ${eps_now:.2f} stands (the rollover rule)"
        said = f"; {'its outlook' if words.get('components') else 'in words'}: {words['text']}" if words else ""
        if quarter_guide:
            q_ = quarter_guide[0]
            fwd = [float(x) for x in q_["rev_growth"]]
            fwd_label, fwd_short, fwd_period = f"{next_q} revenue expected by the company", f"{next_q} revenue expected", next_q
            guide_text = f"{next_q}: {q_['text']}; no usable goal for {cur_fy} in numbers, so {h['fy_label']}'s EPS stands (the rollover rule)"
            fwd_comment = f"the company's early figure for {next_q}, {q_['published']} (method r2's next-quarter guide)"
            fy_label = f"the revenue growth the company expects for {next_q}, applied to the last year's revenue"
        elif rg:                                       # method r2's full-year fallback for revenue, the rollover rule for EPS
            fwd = [float(x) for x in rg["rev_growth"]]
            fwd_label, fwd_short, fwd_period = f"FY{cur_fy} operating revenue goal (no {next_q} guide)", f"FY{cur_fy} revenue goal", f"FY{cur_fy}"
            guide_text = (f"{next_q}: no revenue, EPS or margin guide for the quarter in any filing; the company's goal for {cur_fy} revenue stands in (method r2's full-year fallback): "
                          f"{words['text']}; {h['fy_label']}'s EPS stands (the rollover rule)")
            fwd_comment = f"the year's operating revenue growth goal of {rg['published']} (no filing guides a quarter; method r2's fallback)"
            fy_label = f"the FY{cur_fy} operating revenue goal of {rg['published']}, applied to the last year's revenue"
        else:
            fwd = [float(latest["sales_pct"])] * 2
            fwd_label, fwd_short, fwd_period = f"{latest['quarter']} revenue growth (no {next_q} guide)", f"{latest['quarter']} revenue growth", f"FY{cur_fy}"
            guide_text = (f"{next_q}: no revenue, EPS or margin guide for the quarter and no usable goal for {cur_fy} in numbers in any filing; {h['fy_label']}'s EPS stands (the rollover rule) "
                          f"and {latest['quarter']}'s revenue growth stands in (the UNP rule){said}")
            fwd_comment = "no revenue goal in numbers in any filing: the latest quarter's revenue growth (the UNP rule)"
            fy_label = f"{latest['quarter']}'s revenue growth, applied to the last year's revenue"
        cat3 = f"(3) A {cur_fy} goal in numbers that keeps the discount accretion in: none is public; {h['fy_label']}'s EPS of ${eps_now:.2f} stands in"
        if rg:
            cat3 = (f"(3) A change in the {cur_fy} revenue goal of {_rng(rg['rev_growth'])}; no EPS goal in numbers is public, so {h['fy_label']}'s EPS of ${eps_now:.2f} stands in")
        elif basis:
            cat3 = f"(3) A {cur_fy} goal in numbers for total revenue or EPS: none is public ({basis[-1]['text']}); {h['fy_label']}'s EPS of ${eps_now:.2f} stands in"
    else:
        eg, rg, words = eg[0], rg[0], mine[-1]
        eps_now = eg["eps_mid"]
        eps_label = (f"{fy_e}: the midpoint of the company's operating EPS goal, ${eg['eps'][0]:.2f}-{eg['eps'][1]:.2f}" if eg["eps"][0] != eg["eps"][1] else
                     f"{fy_e}: the company's operating EPS goal, ${eg['eps'][0]:.2f}") + (
                     f" ({_rng(eg['eps_growth'])} on ${eg['eps_base']:.2f})" if "eps_growth" in eg else "") + f", {eg['published']}"
        fwd = [float(x) for x in rg["rev_growth"]]
        fwd_label, fwd_short, fwd_period = f"FY{cur_fy} operating revenue goal (no {next_q} guide)", f"FY{cur_fy} revenue goal", f"FY{cur_fy}"
        guide_text = (f"{next_q}: no revenue, EPS or margin guide for the quarter in any filing; the company's goals for {cur_fy} stand in (method r2's full-year fallback), "
                      f"on its operating basis: {words['text']}")
        if rg is not words:                                # the numeric ranges the words speak of
            guide_text += f". The ranges: revenue growth {_rng(rg['rev_growth'])} ({rg['published']}), operating EPS ${eg['eps'][0]:.2f}-{eg['eps'][1]:.2f} ({eg['published']})"
            guide_text += "; words leave the last numeric range (the ACN rule)"
        fwd_comment = f"the year's operating revenue growth goal of {rg['published']} (no filing guides a quarter; method r2's fallback)"
        fy_label = f"the FY{cur_fy} operating revenue goal of {rg['published']}, applied to the last year's revenue"
        cat3 = (f"(3) A change in the {cur_fy} goals — revenue {_rng(rg['rev_growth'])} and operating EPS ${eps_now:.2f} at the midpoint; the company guides no quarter")
    margin_guided = False                              # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared quarterly rate, each from the first filing that states it ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    exchange = h["exchange"]
    cap = [c for c in facts.get("capital", []) if c["published"] <= as_of][-1:]     # the latest public capital action, text only
    notices = [x for x in facts.get("notices", []) if h.get("notices_from", h["published"]) <= x["published"] <= as_of]     # charges, plans, deals: since the latest 10-K, text only
    t1 = [x for x in facts["tier1"] if x["published"] <= as_of][-1]                   # the tier 1 ratio of the latest filing that prints one, display only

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
    fy = lambda d: min(fiscal_year(d), cur_fy)         # a day past the last guided year keeps that year's EPS
    # the window: up to ten years, from the first year in the history
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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
    key_tail = ("A market downturn shows up in client assets and asset-based fees first;\n"
                "  the bear needs it in net interest revenue and the securities book as well.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Servicing fees — {latest['fee_pct']:+.1f}% in {latest['quarter']} against revenue {latest['sales_pct']:+.1f}%: "
            "lost clients or repricing would show here first")
    if any(g[0] == "Net interest income" for g in h["groups"]):                    # the line's name since the Q1 2017 release
        key_tail = key_tail.replace("net interest revenue", "net interest income")
    themes = retro_tool.load_taxonomy()["themes"]
    readings = {"OFFSHORE"}                            # OFFSHORE is scoped to IT services
    why = h["why"]
    if "CLOUD" in themes and themes["CLOUD"]["live_from"] <= as_of and h.get("cloud_note"):      # read on the 10-K in force (the USB encoding)
        readings.add("CLOUD")
        old_scope = "(OFFSHORE is scoped to IT services)"
        assert why.count(old_scope) == 1, (as_of, "the vintage's why must name the live themes' scopes once")
        later = ""                                     # the themes live from 2015 on, read on the same 10-K ('theme_text', the USB encoding)
        for k, t in h.get("theme_text", {}).items():
            if themes[k]["live_from"] <= as_of:
                later += f"; {k}, live from {themes[k]['live_from']}, is scoped to '{themes[k]['scope']}': {t}"
                readings.add(k)
        why = why.replace(old_scope, f"(OFFSHORE is scoped to IT services; CLOUD, live from {themes['CLOUD']['live_from']}, is scoped to '{themes['CLOUD']['scope']}', "
                                     f"which names no bank, and {h['cloud_note']}{later})")
        if themes["CRYPTO"]["live_from"] <= as_of and h.get("crypto_quote"):       # its scope names banks: on the watch list, text only (the JPM and USB encoding)
            readings.add("CRYPTO")
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            stage = "crypto"
            watch = [{"theme": "CRYPTO", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: State Street's own {vintages[-1]['fy_label'].replace('FY', 'FY20')} 10-K says '{h['crypto_quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. "
                                 "Re-file as DISRUPTION_EXPOSED (CRYPTO) only if dated evidence shows the market pricing a custodian's disintermediation for State Street specifically.")}]
            sig_name = "Crypto: disintermediation of custody and servicing"
            trigger = "Assets move to distributed ledgers that need no custodian faster than the company adapts its services"
            theme_summary = "crypto is live and company-acknowledged; no dated evidence ties the multiple to it"
            empty, tail = "no theme in taxonomy_eras.json is live for a custody bank and asset manager on these dates (", "), so the watch list is empty and these words stay here (the PEP obesity rule)"
            assert why.count(empty) == 1 and why.count(tail) == 1, (as_of, "the vintage's why must hold the empty-watch-list sentence once")
            why = why.replace(empty, "the themes live on these dates are read on its filings (").replace(
                tail, f"; CRYPTO, live from {themes['CRYPTO']['live_from']}, is scoped to '{themes['CRYPTO']['scope']}', which names banks, so the 10-K's words on distributed ledgers put it on the watch list, "
                      "company-acknowledged, with no dated evidence that the market prices it for State Street)")
    unread = [k for k, t in themes.items() if t["live_from"] <= as_of and k not in readings]
    if unread:
        sys.exit(f"{as_of}: the STT builder has no reading of the live theme(s) {unread} on the company's filings; decide one first")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF occurs only in a week with no trading day after it, and must be public before that day's close: accepted before
    # the open, after the previous day's close, or during the session (the SCHW rule)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1]["release_time"]
        early = "before the open" in rt or "(after the close), so dated the next trading day" in rt
        assert early or "during market hours" in rt, (as_of, same_day[-1]["quarter"], "not public before the close")
        tag = f"(day of the {same_day[-1]['quarter']} print, " + ("public before the open)" if early else "public during the session)")

    company, symbol = h["company"], h["symbol"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"], dividend_src] + [c["source"] for c in cap] + [x["source"] for x in notices]
           + [x["source"] for x in ([eg, rg, words] if not no_goal else quarter_guide + ([rg] if rg else []) + ([words] if words else []))]
           + ([basis[-1]["source"]] if no_goal and not rg and basis else []) + [t1["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {symbol}) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/STT/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "custody_pct", "expense_pct", "expense_gap_pp", "fee_pct",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['custody_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else "")
                + "".join(f"; {x['text']}" for x in notices))
    cash_return = (f"dividend {dividend_note}; tier 1 capital ratio {t1['ratio']:g}% at {t1['as_of']}"
                   + "".join(f"; {c['text']}" for c in cap))
    # display strings of the engine only (no rule, threshold or weight), replaced only where one applies
    swap = {}
    if excluded:
        swap["(no year is excluded), long enough"] = "(" + ", ".join(f"FY{y % 100:02d}" for y in sorted(excluded)) + " is excluded, a gap), long enough"
    if no_goal and str(last_fy) not in h["eps_company"]:                           # the EPS in force is GAAP's
        swap["The margin is GAAP's; the EPS\n# used is on the company's operating basis, so the two differ by the one-off items and the change of year"] = (
            "The margin and\n# the EPS used are both GAAP's, so the two differ by the change of year")
    elif no_goal and last_fy >= 2018:                                              # the company's figure is no longer called its operating basis
        swap["used is on the company's operating basis, so the two differ by the one-off items and the change of year"] = (
            "used is the company's own, excluding notable items, so the two differ by those items and the change of year")
    for a_, b_ in swap.items():
        assert engine.count(a_) == 1, a_
        engine = engine.replace(a_, b_)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
STT Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {symbol})  ·  {h["business_line"]}
Generated by retro/build_stt.py from retro/facts/STT.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "STT"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); revenue, assets under custody, expense, "
               "servicing fee and pre-tax margin signals with the company's own rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded; before 2001-05-31 on the split share) ──
EXCHANGE        = {R(exchange)}   # display only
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions, on the split share
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # pre-tax margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({**{k: latest.get(k) for k in latest_keys}, "custody_t": latest["raw"]["custody_t"]})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 200):.4f}
FY_REVENUE_LABEL = {R(fy_label)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}   # the latest 10-K's components
GROUPS_BASIS    = {R(h["groups_basis"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%; {latest['quarter'].split()[0]} servicing fees {latest['fee_pct']:+.1f}%, assets under management ${latest['raw']['aum_t']:.2f}T")}
BALANCE_TEXT    = {R(f"Tier 1 capital ratio {t1['ratio']:g}% at {t1['as_of']}, dividend ${dividend:.2f} a year")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
NEXT_PRINT      = {R(latest["next_print"])}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/STT)")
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
