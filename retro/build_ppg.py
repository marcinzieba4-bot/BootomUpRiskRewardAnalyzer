#!/usr/bin/env python3
"""
Build PPG retrospective models from the dated fact sheet (retro/facts/PPG.json).

PPG Industries, Inc., NYSE: PPG (CIK 79879). The JNJ builder (retro/build_jnj.py) with SHW's coatings signals: the same frozen rules
(retro method r2), the same weekly dates and the same market statistics (retro/templates/ppg_engine.py.tmpl, the JNJ engine with PPG's
own signals and rule-T thresholds). For each as-of date the builder
  1. selects only the history vintage, prints, currency effects and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's series is adjusted for the two-for-one
     split of 2015-06-15, after every built date, so its prices are multiplied by two (the UNP and SHW rule); the builder refuses a date
     on or after that split until it is encoded,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

PPG's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "PPG"):
  - EPS: diluted, before accounting changes, from continuing operations once a filing reports it so; 1998-2002 at the company's
    figures excluding what it calls non-recurring items (2002's GAAP is a loss after the asbestos settlement charge); GAAP from
    2003, as the releases' adjusted figures also remove the asbestos settlement's change in value, booked in every year from 2002;
  - current-FY EPS: no filing gives a fiscal-year EPS range, so the last full year's EPS stands (the rollover rule); the two quarter
    ranges (8-Ks of 2008-12-22 and 2009-03-13) are shown until their quarter's print;
  - forward revenue growth: no sales guide in numbers, so BASE takes the latest quarter's net sales growth, less the currency effect the
    quarter's 10-Q states, from that 10-Q's date (the NKE, PEP and SHW rule); acquired and divested sales stay in, as published;
  - guided margin step: none; the margin signal takes the latest quarter's pre-tax margin change.
An 8-K recasting a year of the vintage ('history_restatements') replaces that year from its date; a Q4 release's full-year actuals, and
the year before as it prints it, extend the history until the 10-K. No PPG 10-K of FY2006-FY2008 calls its business cyclical, so the
kind is DURABLE (the MU and CAT rule). No disruption theme in the registry is live for a coatings, chemicals and glass maker in 2008-2009
(OFFSHORE is scoped to IT services); the builder refuses events and any later live theme until its reading for PPG is decided (the
vintages' 'theme_reads').

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every release of 2007-2009 came on a Thursday, so its date is the Friday, but for the Q4 2008
release: Friday 2009-01-16, before the open, so that week is dated its release day.

2010-2013 (gen_ppg_2010.py) adds: 'fx_words' (what a 10-Q says of currency without a figure, shown beside the reported growth);
'theme_reads' for CLOUD (live 2012-10-30, out of scope); the commodity chemicals business, split off on 2013-01-28 by an exchange
offer (no distribution, and Yahoo's closes carry no factor for it), out of the prints from the Q1 2013 release ('optical_only': the
chemicals signal is Optical and Specialty Materials alone, and OPTICAL_TEXT puts the engine's wording on it) and out of the history
from the 8-K of 2013-07-29, a vintage of its own ('chem_label').

2014-2017 (gen_ppg_2014.py) adds: the two-for-one split of 2015-06-15 ('splits'): from that day every per-share figure published before it
is halved and every share count doubled, in the numbers (build_unp.on_basis) and in the notes (halve_text), and never on an earlier date;
optical and specialty sales without a figure from the Q1 2014 release ('no_optical': the signal reads n/r and scores BASE, the engine's
rule, and NO_OPTICAL_TEXT puts its wording on it); the Glass segment discontinued from the Q2 2017 release ('no_glass'); full-year net
sales a filing recasts between two vintages (2013 on 2014-04-17, 2015 on 2016-09-16: 'history_restatements' without an EPS); the currency
effect from the release itself where it states one ('doc'); and 'theme_reads' for ECOMMERCE, STREAMING and ENERGY_TRANSITION (out of scope).

2018-2021 (gen_ppg_2018.py) adds: the accounting restatement, each figure from its own day. The FY2017 10-K/A of 2018-06-28 is a vintage of
its own; 'print_revisions' replaces the Q1 2018 release's figures by the 10-Q's from that day; 'notices' shows, until the 10-K/A, the 8-K of
2018-05-10 saying the FY2017 statements should not be relied upon; every earlier date keeps the figures as first published. And the first
fiscal-year guides ('guides', READ_KEYS): net sales growth in constant currencies (method r2's local-currency guide), the next quarter's net
sales growth (method r2's first BASE input), an EPS range on the basis of the history's figures (its midpoint is the current year's EPS),
and, shown only, EPS growth excluding currency (no dollar figure, the PEP rule), EPS ranges that leave out amortization, which recurs, and
sales volumes alone. A withdrawal voids what was given before it for its year. A release after the close counts from the next trading day.

2022-2026 (gen_ppg_2022.py) adds: GAAP EPS from 2021, as the company's adjusted figure leaves out amortization from then on, which recurs; the
fiscal-year EPS ranges of 2023-2026 on that definition (shown only) and organic sales in words ('rev_basis'); the U.S. and Canada
architectural coatings business out of the figures from the Q4 2024 release (2025-01-31), which prints 2022 and 2023 without it, and three
segments from that day; and 'theme_reads' for GENAI and GLP1 (out of scope).

Output goes to staging/retrospective/PPG until the series is added to the archive (--out archive/retrospective/PPG).

Usage
  python3 retro/build_ppg.py --weekly 2008-01-01 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PPG/<AS_OF>
"""
import argparse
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "PPG.json")
ENGINE = os.path.join(HERE, "templates", "ppg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PPG")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"coat": (-19, -5, 8, 17), "gross_margin": (-220, -110, -10, 50), "sales": (-16, -5, 5, 9),
                     "chem": (-18, -7, 3, 18), "pretax_margin": (-1620, -850, -80, 1000)}
RULE_T_KEYS = {"coat": (1, False), "gross_margin": (10, False), "sales": (1, False), "chem": (1, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)
# from the first print without the commodity chemicals business (Q1 2013), the engine's wording on the chemicals signal; no rule changes
OPTICAL_TEXT = [('("Chemicals & optical sales growth", "% YoY"', '("Optical & specialty sales growth", "% YoY"'),
                ('"Caustic soda and chlorine prices fall"', '"Optical lens and silica volumes fall"'),
                ("f\"chemicals and optical {_now(L['chem_pct'], '%')};", "f\"optical and specialty {_now(L['chem_pct'], '%')};"),
                ("demand losses that chemicals and optical sales (", "demand losses that optical and specialty sales ("),
                ("A coatings, chemicals and glass company with", "A coatings, optical materials and glass company with")]
# from the first print without an optical and specialty segment (Q1 2014): the signal has no figure, so it reads n/r and scores BASE
NO_OPTICAL_TEXT = [OPTICAL_TEXT[0], ('"Caustic soda and chlorine prices fall"', '"No segment reports it now: BASE"'),
                   ("f\"chemicals and optical {_now(L['chem_pct'], '%')};", "f\"optical and specialty {_now(L['chem_pct'], '%')} (no such segment);"),
                   ("demand losses that chemicals and optical sales ({_now(L['chem_pct'], '%')} now)\n  and the cost base no longer absorb.",
                    "demand losses that prices\n  and the cost base no longer absorb."),
                   ("A coatings, chemicals and glass company with", "A coatings and glass company with")]
NO_GLASS_TEXT = [("A coatings and glass company with", "A coatings company with")]      # after NO_OPTICAL_TEXT, from the Q2 2017 print
# a fiscal-year guide's fields (2018-2021); any other needs its reading first
GUIDE_KEYS = {"published", "source", "doc", "fy", "rev_lc", "rev_quote", "rev_words", "rev_basis", "q_sales", "eps_guide", "eps_quote", "eps_words", "eps_exam", "volume",
              "withdrawn"}
LATER_SPLITS = {"2015-06-15": 2.0}         # Yahoo's splits after every built date: prices are multiplied back to the AS_OF basis


def halve_text(text, published, splits, as_of):
    """A fact's own words on the AS_OF share basis: every per-share amount ($x.xx; sales are in $M or $B) published before a split effective
    by AS_OF is divided by its ratio, and the note says so. Quotations in cents keep their words."""
    for s in splits:
        if published < s["effective"] <= as_of:
            half = lambda x: f"{float(x) / s['ratio']:.3f}".removesuffix("0")
            text = re.sub(r"\$\((\d+\.\d\d)\)|\$(\d+\.\d\d)(?![\dMB])", lambda m: f"$({half(m[1])})" if m[1] else f"${half(m[2])}", text) + \
                f" [per-share amounts published before the {s['ratio']}-for-1 split effective {s['effective']} ({s['source']}), divided by {s['ratio']}]"
    return text


def fiscal_year(day):
    """PPG's fiscal year n is the calendar year n."""
    return int(day[:4])


def eps_rng(lo, hi):
    """an EPS range: '3.80-3.95'; a loss in parentheses: '(0.79)-(0.74)'"""
    m = lambda v: f"({money(-v)})" if v < 0 else money(v)
    return m(lo) if lo == hi else f"{m(lo)}-{m(hi)}"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    a0, a1 = r["sales_m"]
    if k in ("coat", "chem", "sales"):
        return round((a1 / a0 - 1) * 100, 2)
    if k == "gross_margin":
        c0, c1 = r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    p0, p1 = r["pretax_m"]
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
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1),
            "coat_pct": round((r["coat_m"] / r["coat_prior_m"] - 1) * 100, 1),
            "chem_pct": round((r["chem_m"] / r["chem_prior_m"] - 1) * 100, 1) if "chem_m" in r else None,
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": float(r["diluted_shares_m"])}
    assert ("chem_m" in r) != bool(p.get("no_optical")), (p["quarter"], "a print without an optical segment says so")
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    # the coatings, chemicals and glass segments add to the quarter's net sales, this year and the year before
    for x in ("", "_prior"):
        assert abs(r[f"coat{x}_m"] + r.get(f"chem{x}_m", 0.0) + r[f"glass{x}_m"] - r[f"rev{x}_m"]) < 1.5, (p["quarter"], "segments")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price of the window on the AS_OF share basis: Yahoo's split-adjusted series times its factors after AS_OF
    chart = retro_tool.chart("PPG")
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat():
                    v["numerator"] / v["denominator"] for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: f for d, f in yahoo_splits.items() if d > as_of} == {d: f for d, f in LATER_SPLITS.items() if d > as_of}, \
        (as_of, "Yahoo's splits after AS_OF differ from the encoded ones")
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    last_enc = max(["1994-06-13"] + [s["effective"] for s in facts.get("splits", [])])   # 1994: before the window and every fact
    if any(last_enc < d <= as_of for d in yahoo_splits):
        sys.exit(f"{as_of}: the price data has a split the fact sheet does not encode; encode it first")
    assert not facts.get("distributions"), "a distribution needs the 'distributions' encoding first (the BMY and MAR rule)"
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    # a later filing that reports a print's quarter with other figures (the Q1 2018 10-Q of 2018-06-28) replaces them from its date
    for r in [r for r in facts.get("print_revisions", []) if r["published"] <= as_of]:
        assert not any(r["published"] < sp["effective"] <= as_of for sp in facts.get("splits", [])), (as_of, "a revised print spans a split")
        facts = {**facts, "prints": [{**p, **r["fields"], "revised_by": [r["source"], r["also"]]} if p["quarter"] == r["quarter"] else p for p in facts["prints"]]}
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    # on_basis (the shared split helper) divides every Q4 print's full-year EPS; an excluded year has none, so a NaN stands in for it
    # there and None comes back after (the NKE, XOM and JNJ encoding; no year is excluded in PPG
    # 2008-2009, and no split record exists)
    splits = facts.get("splits", [])
    held = {p["quarter"] for p in facts["prints"] if "fy_actual" in p and p["fy_actual"]["eps_normalized"] is None}
    facts = {**facts, "prints": [{**p, "fy_actual": {**p["fy_actual"], "eps_normalized": math.nan}} if p["quarter"] in held else p
                                 for p in facts["prints"]]}
    facts, split_ids = on_basis(facts, as_of)
    for p in facts["prints"]:
        if p["quarter"] in held:
            p["fy_actual"]["eps_normalized"] = None
            assert not any(p["published"] < sp["effective"] <= as_of for sp in facts.get("splits", [])), \
                (as_of, "a split after an excluded year: decide how its GAAP figure is restated first")
    for x in facts["history_restatements"] + [g for g in facts["quarter_guides"]]:       # neither passes through on_basis: none in use may span a split
        assert not (x.get("eps_normalized") or x.get("q_eps")) or not any(
            x["published"] < sp["effective"] <= as_of and x["published"] > "2015-01-01" for sp in splits), (as_of, x["published"], "a per-share fact spans a split")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # a filing after the vintage that restates a year of it ('history_restatements': the 8-K of 2007-11-02 recasting
    # FY2006 with the automotive glass and fine chemicals businesses discontinued) replaces that year from its date, until a later vintage
    # reports it (each year from the latest filing that reports it; the AMGN 'restates_eps' reading)
    for r in facts.get("history_restatements", []):
        if h["published"] < r["published"] <= as_of:
            h = {**h, **{k: {**h[k], **r[k]} for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m")},
                 "normalization": f'{h["normalization"]}; {r["note"]}'}
            pf = r.get("prev_fy")
            if pf and str(pf["fy"]) == max(h["revenue_usd_b"]):
                h.update({k: v for k, v in pf.items() if k != "fy"})
            h["sources"] = list(h["sources"]) + [r["source"]]
    # a year excluded from the EPS history ('eps_excluded': a loss or a distorted latest year with no published figure excluding only
    # one-offs) is still reported (the NKE FY2018 and XOM FY2020 rule; none in PPG 2008-2009)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a coatings, chemicals and glass maker in 2008-2009 (OFFSHORE is scoped to IT services;
    # the others are not live yet); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the PPG builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [c for c in facts.get("company_names", []) if c["published"] <= as_of]:
        sys.exit(f"{as_of}: the PPG builder has no encoding for a change of company name; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # an excluded year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_coat_pct=a["coat_pct"], prev_fy_chem_pct=a["chem_pct"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})',
                     **({"revenue_label": a["revenue_label"]} if a.get("revenue_label") else {}))
            assert not any(p["published"] < sp["effective"] <= as_of for sp in splits), (as_of, p["quarter"], "a restated year spans a split")
            if a.get("restates_eps"):         # a Q4 release that prints the year before restated (2007 with the automotive
                                              # glass business back in): the history takes it until the 10-K (the LMT, SPGI and CB rule)
                h.update(eps_normalized={**h["eps_normalized"], **a["restates_eps"]},
                         extended=f'{h["extended"]}; {a["restates_eps_note"]}')
            if a.get("restates_revenue"):     # its net sales too (the LLY and JPM encoding)
                h.update(revenue_usd_b={**h["revenue_usd_b"], **a["restates_revenue"]},
                         extended=f'{h["extended"]}; {a["restates_revenue_note"]}')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["coat_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides: no filing before 2019 gives a fiscal-year EPS or sales range; the last full year's EPS stands (the rollover rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) <= GUIDE_KEYS, (g["source"], "a guide field with no encoding", set(g) - GUIDE_KEYS)
    # a withdrawal voids every field given before it for its year; the same filing may give new ones
    wd = [g for g in guides if "withdrawn" in g]
    live = [g for g in guides if not wd or g["published"] >= wd[-1]["published"]]
    stated = lambda k: next((g for g in reversed(live) if k in g), None)
    ge, gr, gw, gx, ga = (stated(k) for k in ("eps_guide", "rev_lc", "rev_words", "eps_words", "eps_exam"))
    gx = None if ge and gx and ge["published"] > gx["published"] else gx           # a later range in dollars answers the growth target
    eps_now = eps_hist[last_fy]
    fy_prev_s = f"FY{last_fy % 100:02d}"
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_label = f"{fy_e} EPS, midpoint of ${eps_rng(*ge['eps_guide'])} ({ge['doc']}; the company's adjusted basis, as {fy_prev_s}'s ${money(eps_hist[last_fy])})"
    else:
        why_not = ("every EPS range for the year leaves out amortization of acquired intangibles, which recurs (shown only)" if ga else
                   "the year's EPS guide is a growth rate excluding currency, no dollar range" if gx else
                   f"the year's guidance withdrawn ({wd[-1]['doc']})" if wd else "no fiscal-year EPS range")
        eps_label = (f"{fy_e}: {why_not}, {fy_prev_s}'s ${money(eps_now)} stands" +
                     "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy)))
    nq = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (1 if latest['q'] == 4 else 0)}"
    # a quarter's EPS range (the 8-Ks of 2008-12-22 and 2009-03-13), shown until that quarter's print; no input of method r2
    qg = [g for g in facts["quarter_guides"] if g["published"] <= as_of and g["quarter"] == nq]
    # no sales guide: the latest quarter's net sales growth, less the currency effect its 10-Q states from that 10-Q's date (the
    # releases give no total currency effect; the NKE, PEP and SHW rule); acquired and divested sales stay in, as published
    q2 = latest["quarter"][:2]
    cur = [x for x in facts["fx_effects"] if x["quarter"] == latest["quarter"] and x["published"] <= as_of]
    words = []
    gq = next((g for g in reversed(live) if g.get("q_sales", {}).get("quarter") == nq), None)     # the next quarter's net sales guide
    gv = next((g for g in reversed(live) if g.get("volume", {}).get("quarter") == nq), None)      # ... or its volumes alone, shown only
    if gq or gr:                                  # a sales guide in numbers: the currency effect of the latest quarter is no input
        cur = []
    elif cur:
        g_now = round(latest["sales_pct"] - cur[-1]["fx_pct"] + 0.0, 1)
        g_kind = "net sales growth less currency"
        fwd_kind = (f"no sales guide in numbers: {latest['quarter']} net sales {latest['sales_pct']:+.1f}% less the currency effect of "
                    f"{cur[-1]['fx_pct']:+g} points {cur[-1].get('doc', 'its 10-Q states')} ({cur[-1]['source']}: {cur[-1]['note']})")
    elif words := [x for x in facts.get("fx_words", []) if x["quarter"] == latest["quarter"] and x["published"] <= as_of]:
        g_now, g_kind = latest["sales_pct"], "net sales growth"
        fwd_kind = (f"no sales guide in numbers: {latest['quarter']} net sales growth as reported ({words[-1].get('doc', 'its 10-Q')} gives no figure for the currency "
                    f"effect: {words[-1]['words']}, {words[-1]['source']})")
    else:
        g_now, g_kind = latest["sales_pct"], "net sales growth"
        fwd_kind = (f"no sales guide in numbers: {latest['quarter']} net sales growth as reported (no filing public on AS_OF states the "
                    "quarter's currency effect)")
    if gq:
        fwd = list(gq["q_sales"]["range"])
        fwd_label, fwd_short, fwd_period = f"{nq} net sales guide", f"{nq[:2]} guide", nq
        fwd_kind = f"next-quarter net sales growth as published: '{gq['q_sales']['quote']}' ({gq['doc']}, {gq['source']})"
        fy_rev_label = f"{nq} net sales guide midpoint, applied to the year"
    elif gr:
        fwd = list(gr["rev_lc"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide, constant currencies", f"{fy_now} guide", fy_now
        fwd_kind = (f"fiscal-year net sales growth in constant currencies: '{gr['rev_quote']}' ({gr['doc']}, {gr['source']}; no next-quarter net sales guide)" +
                    (f"; since then in words, which keep the range: '{gw['rev_words']}' ({gw['doc']})" if gw and gw["published"] > gr["published"] else ""))
        fy_rev_label = f"{fy_now} sales guide midpoint"
    else:
        fwd = [g_now] * 2
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} {g_kind}"
        fwd_short, fwd_period = f"{q2} {'sales ex currency' if cur else 'net sales'}", latest["quarter"]
        fy_rev_label = f"{latest['quarter']} {g_kind}, applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    # what the year's guides say, in the order of the fields; without one, the 2008-2017 wording
    said = ([f"guidance withdrawn on {wd[-1]['published']} ('{wd[-1]['withdrawn']}', {wd[-1]['doc']})"] if wd else []) + \
           ([f"EPS ${eps_rng(*ge['eps_guide'])} ('{ge['eps_quote']}', {ge['doc']})"] if ge else []) + \
           ([f"EPS ${eps_rng(*ga['eps_exam'])} without amortization of acquired intangibles, shown only ('{ga['eps_quote']}', {ga['doc']})"] if ga else []) + \
           ([f"EPS growth excluding currency, shown only ('{gx['eps_words']}', {gx['doc']})"] if gx else []) + \
           ([f"net sales growth of {gr['rev_lc'][0]:g}-{gr['rev_lc'][1]:g}% in constant currencies ({gr['doc']})"] if gr else []) + \
           ([f"{gw.get('rev_basis', 'net sales')} in words ('{gw['rev_words']}', {gw['doc']})"] if gw else []) + \
           ([f"{nq} net sales up {gq['q_sales']['range'][0]:g}-{gq['q_sales']['range'][1]:g}% ({gq['doc']})"] if gq else []) + \
           ([f"{nq} in words or volumes, shown only ('{gv['volume']['words']}', {gv['doc']})"] if gv else [])
    guide_text = (f"{fy_now} guides: " + "; ".join(said) if said else f"{fy_now}: no fiscal-year EPS or sales guide in numbers") + "".join(
        f"; {g['quarter']} EPS ${eps_rng(*g['q_eps'])} ({g['basis']}; {g['doc']}, '{g['quote']}'; a quarter's range, shown only)" for g in qg)
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest declared rate (each from the first filing that states it) ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    div_pub, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    dividend_note = halve_text(dividend_note, div_pub, splits, as_of)
    history_note = halve_text(h["normalization"], h["published"], splits, as_of)
    if h.get("split_note") and h.get("eps_published"):       # a vintage after the split with years last reported before it: name them
        ys = sorted(y for y, d in h["eps_published"].items() if any(d < sp["effective"] <= as_of for sp in splits))
        history_note += f"; divided by the split's ratio here: {', '.join(ys)}, each published before it"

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
    key_tail = ("Lower volumes in automotive, construction and general industrial markets drive the\n"
                "  decline; the bear needs prices, acquisitions and cost cuts to stop covering them.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # 2008-2009: OFFSHORE alone is live, scoped to IT services; every later live theme needs its reading for PPG first, decided on the
    # 10-Ks' own words (the latest vintage's 'theme_reads')
    reads = h.get("theme_reads", {})
    later = [(f, k, sc) for f, k, sc in live if k != "OFFSHORE"]
    missing = [k for _, k, _ in later if k not in reads]
    if missing:
        sys.exit(f"{as_of}: a live theme needs its scope reading for PPG first: {missing}")
    for _, k, _ in later:
        assert not reads[k]["in_scope"] and not reads[k]["acknowledged"], (k, "an in-scope theme needs its watch encoding first")
    why = h["why"]
    if later:
        # from the first live theme after OFFSHORE, the "why" quotes every live theme's scope and its reading (the CB wording)
        why += "; live themes on AS_OF: " + "; ".join(
            f"{k} ('{sc}', live {f}): " + ("out of scope, IT services" if k == "OFFSHORE" else reads[k]["reading"])
            for f, k, sc in live)
    cat3 = (f"(3) {qg[-1]['quarter']} EPS range ${eps_rng(*qg[-1]['q_eps'])} ({qg[-1]['doc']}; {qg[-1]['basis']})" if qg
            else f"(3) The {fy_now} EPS range ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" if ge
            else f"(3) The {fy_now} EPS range ${eps_rng(*ga['eps_exam'])} without amortization ({ga['doc']})" if ga
            else f"(3) The {fy_now} EPS growth target excluding currency ({gx['doc']})" if gx
            else f"(3) The {fy_now} outlook — withdrawn ({wd[-1]['doc']}), no fiscal-year range since" if wd
            else f"(3) A numeric {fy_now} EPS guide — none yet")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where restructuring, acquisition and asbestos charges land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before it: before the open or during the session
    # (the Q4 2008 release: Friday 2009-01-16, accepted before the open)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # (a release after a close counts from the next trading day, so AS_OF's close follows it: Q1 2018, accepted Thursday 2018-04-19 17:09 ET)
        eve = "after the close" in rt and rt.split("accepted ")[-1][:10] < as_of
        assert eve or "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day after the {same_day[-1]['quarter']} release, public after the previous close)" if eve else \
            f"(day after the {same_day[-1]['quarter']} release, public before the open)" if "before the open" in rt else \
            f"(day of the {same_day[-1]['quarter']} release, public during the session)"

    company, exchange = h["company"], h["exchange"]
    groups = [tuple(g) for g in h["groups"]]
    # a notice stands until the vintage that answers it: the FY2017 10-K/A ('amended') and every one after it
    notices = [n for n in facts.get("notices", []) if n["published"] <= as_of
               and not any(v.get(n["until_vintage"]) and v["published"] > n["published"] for v in vintages)]
    history_note += "".join(f"; {n['text']} ({n['source']})" for n in notices)
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + [x["source"] for x in cur + words]
           + [s for p in prints + [public[i - 1]] for s in p.get("revised_by", [])] + [n["source"] for n in notices]
           + [g["source"] for g in (wd[-1] if wd else None, ge, gr, gw, gx, ga, gq, gv) if g] + [g["source"] for g in qg] + ([dividend_src] if dividend_src else []) + split_ids)
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, PPG and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/PPG/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's adjusted close x{fx:g}), 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "coat_pct", "chem_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    eps_note = halve_text(latest["eps_note"], latest["published"], splits, as_of)
    volumes = (f"Segments: {latest['seg_note']}; {eps_note}" + (f"; {latest['note']}" if latest.get("note") else "") +
               "".join(f"; {n['text']}" for n in notices))
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest segment
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    business_line = "coatings and specialty materials" if latest.get("no_glass") and "glass" in h["business_line"] else h["business_line"]
    chem_text = "" if h["prev_fy_chem_pct"] is None else f", {h.get('chem_label', 'chemicals and optical')} {pv(h['prev_fy_chem_pct'])}"
    wording = OPTICAL_TEXT if latest.get("optical_only") else NO_OPTICAL_TEXT + (NO_GLASS_TEXT if latest.get("no_glass") else []) \
        if latest.get("no_optical") else []
    if wording:
        for old, new in wording:
            assert engine.count(old) == 1, old
            engine = engine.replace(old, new)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
PPG Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: PPG)  ·  {business_line}
Generated by retro/build_ppg.py from retro/facts/PPG.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "PPG"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); coatings and chemicals signals")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {history_note}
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
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_COAT       = {R(prev)}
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}% (coatings {pv(h['prev_fy_coat_pct'])}{chem_text}), {lead_name} {lead:.0f}% of sales; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and cash equivalents ${h['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/PPG)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("PPG"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
