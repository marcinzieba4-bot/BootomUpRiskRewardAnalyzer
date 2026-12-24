#!/usr/bin/env python3
"""
Build IBM retrospective models from the dated fact sheet (retro/facts/IBM.json).

International Business Machines Corporation, NYSE: IBM (CIK 51143). The WMB sibling for an IT services, software and systems company:
the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with IBM's own signals and rule-T
thresholds (retro/templates/ibm_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, restatements, prints, EPS guides, bounds and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's IBM series times its factors after AS_OF, which
     gives the close as traded; the 1999-05-27 split inside the window is on one basis with every per-share fact, all published after it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "IBM"; decided before any IBM model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations, each year from the latest filing that reports it, the ten fiscal years to the
    latest one; no year meets the AAPL FY2002 test or its mirror, and no filing publishes a year's EPS excluding only its one-offs;
    the 8-K of 2009-03-20 (Item 7.01) revises FY2007 and FY2008 for FSP EITF 03-6-1 from its date ('restatements', until a 10-K);
  - a Q4 print's full year ('fy_actual') extends the history from its release until the year's 10-K (the ACN rollover rule);
  - current-FY EPS: the midpoint of the latest numeric EPS range for the year, a growth range converted on the last full year's EPS
    (the UPS eps_growth rule), else the last full year's EPS (the rollover rule); IBM's 'at least $X' expectations are one-sided bounds
    (the UNH, AXP, SYK and MMM reading): shown only ('bound_guides'), the last numeric range standing (the ACN words rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth adjusting for currency as the release
    states it (the LLY and MMM rule) stands in; no margin guide, so no guided step;
  - dividend: the latest quarterly rate, from the first filing that states it.
The kind is CYCLICAL on the 10-Ks' own words (label only). OFFSHORE is the only theme live on these dates and IBM's services are in its
scope: it is on the watch list, company-acknowledged from the FY2008 10-K (its Indian competitors named), with a factor pair that nets
to zero (the ACN encoding); the builder refuses events, a change of name and any other live theme until an encoding is decided.
(IBM 2010-2013) The FY2009-FY2012 10-Ks no longer call a business cyclical, so their vintages are DURABLE (label only; the HON and UPS
rule); each names India-based service providers among its services competitors, so OFFSHORE stays company-acknowledged, its factor
wording from the vintage. CLOUD (live from 2012-10-30) is scoped to on-premise hardware, storage, legacy databases and data-center
outsourcing, which covers IBM: it joins the watch list, not acknowledged on the FY2011 10-K (cloud only as IBM's own offering),
company-acknowledged from the FY2012 10-K (its growth risk factor's 'new delivery models may unfavorably impact demand for our other
products or services', Amazon.com among its services competitors); the theme signal and factors stay with OFFSHORE (the ACN encoding).
The 2010 roadmap ($10 to $11 a share, in the releases from 2009) is the only numeric EPS figure for 2010-2013; every later
expectation is 'at least' a figure. A release's currency-adjusted growth stated as 'flat' is 0.
(IBM 2014-2017) The Microelectronics business is a discontinued operation from the Q3 2014 release (before the open, 2014-10-20): EPS
from continuing operations, FY2013 restated to $15.30 from that release's reconciliation and with its revenue and shares from the Q4 2014
release ('restatements' with 'why' and 'revenue_usd_b'), until the FY2014 10-K; the 2014 GAAP growth range (0% to -2% on $15.30) and the
2015 GAAP ranges are numeric guides, every other expectation a bound ('at least', or the CFO's '$12.45+'), and a numeric guide published
after a bound replaces it in the text. BASE is the currency-adjusted growth the release states, adjusting for the divested businesses too
where it states it only so ('cc_basis'). From Q1 2016 the releases report new segments: Global Services and Software are n/r (BASE).
ECOMMERCE, STREAMING and ENERGY_TRANSITION are read as out of scope on each 10-K's own words ('theme_words', text only).
(IBM 2018-2021) The Kyndryl spin-off (one Kyndryl share for every five IBM shares, distributed after the close on 2021-11-03; Yahoo's
1046:1000 factor of 2021-11-04) is the 'distributions' record: from that date the factor is undone for the days before it, prices as
traded, per-share facts not restated (the SO, OKE, HON and WMB rule). From Q1 2019 the releases report Global Technology Services and
Global Business Services again, so Global Services is read on them (Software stays n/r). Revenue growth may be stated to a tenth of a
percent. No filing gives a numeric GAAP EPS figure for 2018-2021: every expectation is a bound, two are withdrawn ('bound_withdrawals':
the 8-K of 2019-08-02 for 2019, the Q1 2020 release for 2020), and 2021's revenue growth is words ('revenue_words', display only). EV
and CRYPTO are read as out of scope on each 10-K's words ('theme_words').
(IBM 2022-2026) Kyndryl is a discontinued operation from the Q4 2021 release: the release's FY2020 from continuing operations is a
'restatements' record until the FY2021 10-K, whose 2019-2021 are from continuing operations (2018 and before keep Kyndryl, a seam).
From Q4 2021 the segments are Software, Consulting, Infrastructure and Financing: the Software signal is read on the Software segment
by its label, Global Services is n/r. FY2022 is distorted by its pension settlement charge (the AAPL FY2002 test): 'eps_excluded'
(a Q4 print's 'excluded_note' from its release), out of the EPS history and its own days out of the P/E window ('ex-FY22'). New
'guides': a fiscal-year revenue growth range at constant currency ('rev_growth', BASE), a next-quarter revenue range in dollars against
the year-ago quarter ('q_rev_level', BASE first), words and bounds ('rev_words', 'rev_bound', shown only), and the full-year GAAP
pre-tax margin change of the earnings presentation's reconciliation ('margin_step': a point or 'Flat', method r2's guided step, measured
from the margin of the year whose EPS stands to the guided level; 'margin_bound': shown only). GENAI (live 2022-11-30) is in scope and
on the watch list, not company-acknowledged (each 10-K names AI only as IBM's own offering); GLP1 is read as out of scope.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted after the close and counts from the next trading day.

Output goes to staging/retrospective/IBM until the series is added to the archive (--out archive/retrospective/IBM).

Usage
  python3 retro/build_ibm.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_ibm.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_ibm.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_ibm.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_ibm.py --weekly 2022-01-01 2026-11-27
  python3 retro/build_ibm.py 2008-04-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/IBM/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "IBM.json")
ENGINE = os.path.join(HERE, "templates", "ibm_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "IBM")
SYMBOL = "IBM"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"gs": (-3, 2, 7, 17), "sw": (-9, -2, 5, 9), "revenue": (-13, -5, 2, 10), "gross_margin": (-260, -130, 0, 310),
                     "pretax_margin": (-950, -450, 40, 290)}
RULE_T_KEYS = {"gs": (1, False), "sw": (1, False), "revenue": (1, False), "gross_margin": (10, False), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "rev_sentence", "sales_b",
              "sales_pct", "sales_cc_pct", "gs_pct", "sw_pct", "gm", "gm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior",
              "diluted_shares_m", "next_print", "sales_note", "seg_note", "margin_note", "eps_note", "fy_actual",
              "cc_basis"}      # (IBM 2014-2017) the basis of the stated growth: currency, or currency and the divested businesses
GS_RETURNS = (2019, 1)    # (IBM 2018-2021) the releases report Global Technology Services and Global Business Services again
GS_ENDS = SW_RETURNS = (2021, 4)   # (IBM 2022-2026) the segments are Software, Consulting, Infrastructure and Financing
GUIDE_KINDS = {"rev_growth": {"rev_growth_pct"}, "rev_words": set(), "rev_bound": set(),
               "q_rev_level": {"quarter", "rev_usd_b", "base_quarter", "base_rev_m", "growth_pct"},
               "margin_step": {"step_bp", "step_how", "note"}, "margin_bound": set()}
RAW_KEYS = {"rev_m", "rev_prior_m", "gs_m", "gs_prior_m", "sw_m", "sw_prior_m", "gp_m", "gp_prior_m", "pti_m", "pti_prior_m", "eps_q",
            "eps_q_prior", "dil_sh_m", "rev_cc_pct", "rev_pct_stated"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "gross_margin", "tax_rate",
                  "tax_note", "sales_growth", "note"}
FY_ACTUAL_OPT = {"excluded_note"}      # (IBM 2022-2026) a distorted year: reported, out of the EPS history
GUIDE_KEYS = {"fy", "published", "source", "doc", "kind", "eps_guide", "quote"}
GUIDE_EXTRA = {"growth_pct", "base_fy", "base_eps"}
BOUND_KEYS = {"fy", "published", "source", "doc", "bound", "quote"}
# Yahoo's factors: the 2:1 splits of 1997-05-28 and 1999-05-27 ('splits' records) and the 1046:1000 factor of 2021-11-04 (the Kyndryl
# distribution, after every built date, not yet encoded: dates from it are refused)
# (IBM 2018-2021) the 2021-11-04 factor is the 'distributions' record (the Kyndryl spin-off); any later factor refuses the dates from it
YAHOO_FACTORS = {"1997-05-28": 2.0, "1999-05-27": 2.0, "2021-11-04": 1.046}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k in ("gs", "sw"):
        return pct(*r[f"{k}_m"])
    (x0, x1), (s0, s1) = (r["gp_m"] if k == "gross_margin" else r["pti_m"]), r["revenue_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) == 10, (k, "rule T reads the ten years 1997-2006")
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
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    g = lambda a, b: None if a is None else round((b / a - 1) * 100 + 0.0, 1)    # (IBM 2014-2017) n/r from Q1 2016
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]), "sales_cc_pct": float(r["rev_cc_pct"]),
            "gs_pct": g(r["gs_prior_m"], r["gs_m"]), "sw_pct": g(r["sw_prior_m"], r["sw_m"]),
            "gm": mg(r["gp_m"], r["rev_m"]), "gm_bp": round((mg(r["gp_m"], r["rev_m"]) - mg(r["gp_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    fq = (p["fy"], p["q"])
    assert (r["sw_m"] is None) == (p["fy"] >= 2016 and fq < SW_RETURNS), (p["quarter"], "Software n/r 2016 to Q3 2021")
    assert (r["gs_m"] is None) == ((2016 <= p["fy"] and fq < GS_RETURNS) or fq >= GS_ENDS), \
        (p["quarter"], "Global Services n/r 2016-2018 and from Q4 2021")
    nd = 0 if float(r["rev_pct_stated"]).is_integer() else 1     # (IBM 2018-2021) stated to a tenth of a percent from Q1 2019
    assert round(r["rev_m"] / r["rev_prior_m"] * 100 - 100, nd) == r["rev_pct_stated"], (p["quarter"], "stated growth and the table differ")
    if "cc_basis" in p:      # (IBM 2014-2017) the figure as the release states it (sentence, table row or attached presentation)
        assert p["cc_basis"] in ("currency", "currency and the divested businesses", "reported"), (p["quarter"], p["cc_basis"])
        ccs = re.escape(f"{abs(r['rev_cc_pct']):g}")     # (IBM 2018-2021) '0.9 percent' as well as '2 percent'
        assert ((r["rev_cc_pct"] == 0 and "flat" in p["rev_sentence"])
                or re.search(rf"(?<![\d.]){ccs}( percent|%|\))", p["rev_sentence"])), (p["quarter"], "cc growth")
        # (IBM 2022-2026, Q2 2026) no total growth at constant currency stated: the reported growth as the release prints it
        assert p["cc_basis"] != "reported" or r["rev_cc_pct"] == r["rev_pct_stated"], (p["quarter"], "reported basis")
    else:
        assert (f"{abs(r['rev_cc_pct'])} percent, adjusting for currency" in p["rev_sentence"]
                or (r["rev_cc_pct"] == 0 and re.search(r"\(flat,? adjusting for currency\)", p["rev_sentence"]))), \
            (p["quarter"], "the currency-adjusted growth")      # (IBM 2010-2013) 'flat' is 0
    a = p.get("fy_actual")
    if a:
        assert FY_ACTUAL_KEYS <= set(a) <= FY_ACTUAL_KEYS | FY_ACTUAL_OPT and p["q"] == 4 and a["fy"] == p["fy"] and a["eps"] > 0, \
            (p["quarter"], "full-year actuals")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d\.(19|20)\d\d", t) else t     # (IBM 2010-2013) 1.2049 too


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def pct_txt(lo, hi):
    if lo < 0:       # (IBM 2014-2017) a range with a negative end: '-2% to 0%'
        return f"{lo:g}%" if lo == hi else f"{lo:g}% to {hi:g}%"
    return f"{lo:g}%" if lo == hi else f"{lo:g}-{hi:g}%"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    # a split record is in scope once public (the two records of the 1990s carry no date: they precede every filing the sheet reads)
    splits = {s["effective"]: s for s in facts["splits"] if s.get("published", "") <= as_of}
    dists = facts.get("distributions", [])
    encoded = set(splits) | {x["effective"] for x in dists}
    unencoded = sorted(d for d in yahoo if d not in encoded)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    for d, s in splits.items():
        assert round(yahoo[d], 4) == s["ratio"], (d, "a split's ratio differs from Yahoo's")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded on AS_OF
    # (IBM 2018-2021) a distribution (the Kyndryl spin-off, one Kyndryl share for every five IBM shares) is not a split: Yahoo books it
    # as a 1046:1000 split on 2021-11-04, so from that date its factor is undone for the days before it and every price stays as traded
    # (the SO, OKE, HON and WMB 'distributions' rule; the drop stays in the series); per-share facts are not restated
    dist_now = [x for x in dists if x["effective"] <= as_of]
    for x in dist_now:
        assert x["kind"] == "spin-off" and round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "Yahoo's factor")
        assert facts["sources"][x["source"]]["published"] <= x["effective"], (x["effective"], "a distribution before its filing")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    last_split = max(d for d in splits if d <= as_of)
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        # every per-share fact is on the share basis of the last split: each was published after it
        for y, sid in list(v["eps_sources"].items()) + list(v["shares_sources"].items()):
            assert facts["sources"][sid]["published"] > last_split, (y, sid, "a per-share fact on a pre-split basis")
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_EXTRA, (g["doc"], "a guide field with no encoding yet; decide one first")
        if g["kind"] == "growth":
            assert g["eps_guide"] == [round(g["base_eps"] * (1 + x / 100), 4) for x in g["growth_pct"]], (g["doc"], "growth conversion")
    for g in [g for g in facts["bound_guides"] if g["published"] <= as_of]:
        assert set(g) == BOUND_KEYS and ("at least" in g["quote"].lower() or f"${g['bound']:.2f}+" in g["quote"]), \
            (g["doc"], "a bound with no encoding yet")       # (IBM 2014-2017) the CFO's '$12.45+' for 2016
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # (IBM 2022-2026) revenue and margin guides
        assert g["kind"] in GUIDE_KINDS and set(g) - {"fy", "published", "source", "doc", "kind", "quote"} <= GUIDE_KINDS[g["kind"]], \
            (g["doc"], "a guide field with no encoding yet; decide one first")
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        check_print(p)
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    tenk = h["fy_label"].replace("FY", "FY20")         # the 10-K the vintage's words come from: a Q4 release moves fy_label on before the year's 10-K is public
    h.setdefault("eps_excluded", {})
    # (IBM 2022-2026) a year excluded from the EPS history (FY2022, distorted) is still reported
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}
    margins = {int(k): v for k, v in h.get("pretax_margins", {}).items()}
    margins.setdefault(max(reported(h)), h["prev_fy_op_margin"])
    # a Q4 print's full-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    fy_ids = []
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] in reported(h) or a["fy"] < max(reported(h)):
            continue
        y = str(a["fy"])
        h["eps_gaap"][y] = a["eps"]
        if "excluded_note" in a:       # (IBM 2022-2026) reported, out of the EPS history
            h["eps_excluded"][y] = a["excluded_note"]
        else:
            h["eps_normalized"][y] = a["eps"]
        margins[a["fy"]] = a["margin"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = p["source"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["margin"], check_pretax_note=a["margin_note"], tax_rate=a["tax_rate"], tax_note=a["tax_note"],
                 prev_fy_sales_growth=a["sales_growth"], gross_margin=a["gross_margin"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}')
        fy_ids.append(p["source"])
        for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "eps_excluded"):   # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    # a filing after the vintage that revises earlier years' EPS and shares (the EITF 03-6-1 8-K of 2009-03-20), until a 10-K
    rs_ids = []
    for r in [r for r in facts["restatements"] if h["published"] < r["published"] <= as_of]:
        for y, e in r["eps"].items():
            if y in h["eps_normalized"]:
                h["eps_normalized"][y] = e
                h["eps_sources"][y] = r["source"]
        for y, n in r["diluted_shares_m"].items():
            if y in h["diluted_shares_m"]:
                h["diluted_shares_m"][y] = n
                h["shares_sources"][y] = r["source"]
        for y, b in r.get("revenue_usd_b", {}).items():        # (IBM 2014-2017) a release's restated year-ago revenue
            if y in h["revenue_usd_b"]:
                h["revenue_usd_b"][y] = b
                h["revenue_sources"][y] = r["source"]
        if "why" in r:     # (IBM 2014-2017) FY2013 from continuing operations, until the FY2014 10-K
            h["normalization"] += f"; {r['why']} ({r['source']}, {r['published']})"
        else:
            h["normalization"] += (f"; " + ", ".join(f"FY{y[2:]} ${e:.2f}" for y, e in sorted(r["eps"].items()))
                                   + f" and their diluted shares as the 8-K of {r['published']} revises them for FSP EITF 03-6-1 "
                                   "(earlier years as published, a seam)")
        rs_ids.append(r["source"])
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the IBM builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["gs_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest numeric range for the year (midpoint; a growth range converted on the last full year), else the
    # last full year's EPS; the 'at least' bounds are shown only ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    bgs = [g for g in facts["bound_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    guide_ids = []
    # (IBM 2018-2021) a filing that withdraws the year's expectation voids every bound for it published before it (text only)
    wds = [w for w in facts.get("bound_withdrawals", []) if w["published"] <= as_of and w["fy"] == cur_fy]
    assert all(set(w) == {"fy", "published", "source", "doc", "quote"} for w in wds), (as_of, "a withdrawal field with no encoding")
    wd = wds[-1] if wds else None
    if wd:
        bgs = [g for g in bgs if g["published"] > wd["published"]]
        guide_ids.append(wd["source"])
    rws = [w for w in facts.get("revenue_words", []) if w["published"] <= as_of and w["fy"] == cur_fy]
    assert all(set(w) == {"fy", "published", "source", "doc", "quote"} for w in rws), (as_of, "a revenue-words field with no encoding")
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        if eg["kind"] == "growth":
            how = (f"the {eg['doc']}'s EPS growth of {pct_txt(*eg['growth_pct'])} on FY{eg['base_fy'] % 100:02d}'s ${money(eg['base_eps'])} "
                   f"(the UPS eps_growth rule), ${lo:.2f}-{hi:.2f}, midpoint")
        else:
            how = f"the {eg['doc']}'s ${money(lo)}-{money(hi)}, midpoint"
        eps_label = f"{fy_e}: GAAP EPS guide, {how} = ${money(eps_now)}"
        guide_ids.append(eg["source"])
    else:
        eg, how = None, None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no numeric EPS range for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)"
    if bgs and eg and eg["published"] > bgs[-1]["published"]:     # (IBM 2014-2017) a numeric guide after the bound replaces it
        bgs = []
    if bgs:       # 'at least $X': a one-sided bound, shown only (the UNH, AXP, SYK and MMM reading)
        bg = bgs[-1]
        eps_label += (f"; the {bg['doc']}'s 'at least ${money(bg['bound'])}' is a one-sided bound, shown only"
                      + (" (the last numeric range stands)" if eg and eg["published"] < bg["published"] else ""))
        guide_ids.append(bg["source"])
    if wd:        # (IBM 2018-2021) the year's expectation withdrawn: no bound shown from before it
        eps_label += f"; the {wd['doc']} withdraws the year's expectation"
    if not eg and last_fy != cur_fy - 1:     # (IBM 2022-2026) the latest reported year is excluded (FY2022)
        eps_label += f" (FY{(cur_fy - 1) % 100:02d} excluded as distorted)"
    fwd = [latest["sales_cc_pct"]] * 2
    basis = latest.get("cc_basis", "currency")     # (IBM 2014-2017) or currency and the divested businesses, as the release states it
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide, {latest['quarter']} revenue growth adjusting for {basis}",
                                        f"{latest['quarter'][:2]} revenue @CC", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide (BASE takes {latest['quarter']} revenue growth adjusting for {basis}, "
                  f"{latest['sales_cc_pct']:+g}%: '{latest['rev_sentence']}'); "
                  + (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" if eg else
                     f"no numeric EPS range for the year (FY{last_fy % 100:02d}'s ${money(eps_now)} stands)")
                  + (f"; shown only: '{bgs[-1]['quote']}' ({bgs[-1]['doc']}, a one-sided bound)" if bgs else "")
                  + (f"; withdrawn: '{wd['quote']}' ({wd['doc']})" if wd else "")                   # (IBM 2018-2021)
                  + (f"; shown only: '{rws[-1]['quote']}' ({rws[-1]['doc']}, words: no number)" if rws else ""))
    guide_ids += [w["source"] for w in rws[-1:]]
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = prev_margin = h["prev_fy_op_margin"]
    prev_margin_note, margin_comment = h["prev_fy_op_margin_note"], "False: no margin guide, so no guided step; the signal uses the latest quarter's change"
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    # (IBM 2022-2026) revenue and margin guides: the next quarter's revenue range in dollars first (against the year-ago quarter),
    # else the fiscal-year revenue growth range at constant currency (a range once given stands through later words and bounds, the
    # ACN words rule), else the latest quarter's growth; the full-year GAAP pre-tax margin change is the guided step, measured from the
    # margin of the year whose EPS stands to the guided level (the latest reported year's margin plus the stated change)
    gl = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    qg = [g for g in facts["guides"] if g["published"] <= as_of and g["kind"] == "q_rev_level" and g["quarter"] == next_q]
    if gl or qg:
        rg = [g for g in gl if g["kind"] == "rev_growth"]
        rwb = [g for g in gl if g["kind"] in ("rev_words", "rev_bound")]
        ms = [g for g in gl if g["kind"] == "margin_step"]
        mb = [g for g in gl if g["kind"] == "margin_bound"]
        cc_txt = f"{latest['sales_cc_pct']:+g}% at constant currency" if basis == "currency" else f"{latest['sales_cc_pct']:+g}% as reported"
        if qg:
            q = qg[-1]
            fwd = list(q["growth_pct"])
            fwd_label = (f"{q['quarter']} revenue guide ${q['rev_usd_b'][0]:.2f}-{q['rev_usd_b'][1]:.2f}B against {q['base_quarter']}'s "
                         f"${q['base_rev_m']:,.0f}M")
            fwd_short, fwd_period = f"{q['quarter'][:2]} revenue guide", q["quarter"]
            rev_txt = f"BASE takes the {q['doc']}'s next-quarter revenue range: '{q['quote']}' ({pct_txt(*fwd)} on {q['base_quarter']})"
            guide_ids.append(q["source"])
        elif rg:
            g = rg[-1]
            fwd = list(g["rev_growth_pct"])
            fwd_label = f"{fy_now} revenue growth guide at constant currency"
            fwd_short, fwd_period = f"{fy_now} revenue guide @CC", fy_now
            rev_txt = f"BASE takes the {g['doc']}'s revenue growth range: '{g['quote']}'"
            guide_ids.append(g["source"])
        else:
            fwd_label = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue growth "
                         + ("at constant currency" if basis == "currency" else "as reported (no constant-currency figure stated)"))
            fwd_short = f"{latest['quarter'][:2]} revenue @CC" if basis == "currency" else f"{latest['quarter'][:2]} revenue"
            rev_txt = f"no revenue guide in numbers (BASE takes {latest['quarter']} revenue growth, {cc_txt}: '{latest['rev_sentence']}')"
        if rwb and not (rg and rg[-1]["published"] >= rwb[-1]["published"]):
            rev_txt += (f"; shown only: '{rwb[-1]['quote']}' ({rwb[-1]['doc']}, "
                        + ("a one-sided bound" if rwb[-1]["kind"] == "rev_bound" else "words: no number") + ")")
            guide_ids.append(rwb[-1]["source"])
        fy_rev_label = f"{fwd_label}, applied to the year" + ("" if rg else f" (no {fy_now} revenue range)")
        if ms:
            m = ms[-1]
            base_y = cur_fy - 1
            fy_margin_base = round(margins[base_y] + m["step_bp"] / 100, 2)
            prev_margin = margins[last_fy]
            margin_guided = True
            prev_margin_note = (f"FY{last_fy % 100:02d} pre-tax margin, the year whose EPS stands" + (
                f" (FY{base_y % 100:02d}, excluded, {margins[base_y]:.2f}%)" if last_fy != base_y else ""))
            step_txt = "flat" if m["step_bp"] == 0 else f"{m['step_bp'] / 100:+g} points"
            margin_comment = (f"True: the {m['doc']}'s full-year GAAP pre-tax margin change, {step_txt} on FY{base_y % 100:02d}'s "
                              f"{margins[base_y]:.2f}% = {fy_margin_base:.2f}%, the guided step from FY{last_fy % 100:02d}'s {prev_margin:.2f}%")
            mtxt = (f"margin: the {m['doc']}'s full-year GAAP pre-tax income margin change, '{m['quote']}' ({step_txt}"
                    + (f"; {m['note']}" if m.get("note") else "") + f"), a guided step to {fy_margin_base:.2f}% from FY{last_fy % 100:02d}'s "
                    f"{prev_margin:.2f}%")
            guide_ids.append(m["source"])
        elif mb:
            mtxt = f"margin: shown only, '{mb[-1]['quote']}' ({mb[-1]['doc']}, the GAAP pre-tax margin change as a one-sided bound: no step)"
            guide_ids.append(mb[-1]["source"])
        else:
            mtxt = "no margin guide"
        guide_text = (f"{fy_now}: {rev_txt}; {mtxt}; "
                      + f"no EPS figure or bound for the year in any filing (FY{last_fy % 100:02d}'s ${money(eps_now)} stands)")

    # ── dividend: the latest quarterly rate ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: IBM ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]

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
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    # (IBM 2022-2026) an excluded year's own days leave the window ('10-yr ex-FY22')
    excl = {int(k) for k in h["eps_excluded"]}
    gone = sorted({fy(d) for d in window} & excl)
    window = [d for d in window if fy(d) not in excl]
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

    # ── era-dependent text, from facts only: OFFSHORE is the one live theme on these dates, and its scope (Western consulting,
    # systems integration and outsourcing) covers IBM's Global Services; the 10-K's own words decide whether the company acknowledges it ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    out_of_scope = [k for _, k, _ in live if k in ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GLP1")]  # (IBM 2014-2017,
    # 2018-2021: EV from 2020-01-01 and CRYPTO from 2020-10-21, each read on the vintage's 10-K)
    assert [k for _, k, _ in live if k not in out_of_scope] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "GENAI"]), \
        (as_of, "a live theme needs its scope reading for IBM first", live)                    # (IBM 2010-2013) CLOUD
    assert all(k in vintages[-1].get("theme_words", {}) for k in out_of_scope), (as_of, "an out-of-scope theme needs its 10-K reading")
    off = h["offshore"]
    why = h["why"]
    if "competitors" in off:     # the FY2008 10-K names Indian service providers among GTS's and GBS's competitors (the ACN encoding)
        watch = [{"theme": "OFFSHORE", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: IBM's own {tenk} 10-K names Indian service providers among its "
                             f"services competitors: '{off['competitors']}' IBM runs its own global delivery ('{off['own_delivery']}'). "
                             "Re-file as DISRUPTION_EXPOSED (OFFSHORE) only if dated evidence shows the market pricing offshore "
                             "substitution for IBM specifically.")}]
        factors = [(off.get("own_factor", "Global Delivery Framework: IBM runs global delivery itself"), 0.2, 0.1),
                   (off.get("rival_factor", "Indian service providers moving to offer managed infrastructure services, targeting GTS's "
                                            "segments"), -0.2, 0.1)]
        sig_name, trigger = "Offshore: net effect on services", "Indian providers take infrastructure share faster than IBM's own delivery"
        theme_summary = "offshore competition is live and company-acknowledged; no dated evidence ties the multiple to it"
        stage = "company-acknowledged"
    else:
        watch = [{"theme": "OFFSHORE", "status": "live, in scope; not company-acknowledged; no market read",
                  "reason": (f"Live from 2004-11-05 and scoped to Western consulting, systems integration and outsourcing, which covers "
                             f"IBM's Global Services; {off['absent']}. No dated evidence shows the market pricing offshore substitution "
                             "for IBM.")}]
        factors = []
        sig_name, trigger = "Offshore: in scope, not acknowledged", "The 10-K names offshore competitors and pricing pressure"
        theme_summary = "offshore delivery is live and in scope for IBM's services, but its 10-K names no offshore competitor; no dated evidence"
        stage = "in scope"
    # (IBM 2010-2013) CLOUD, live from 2012-10-30: its scope (on-premise hardware, storage, legacy databases and data-center
    # outsourcing) covers IBM's Systems and Technology, Software and GTS; the vintage's 10-K decides whether IBM acknowledges it. It
    # joins the watch list; the theme signal and factors stay with OFFSHORE (the ACN encoding)
    if len(live) > 1:
        cl = h["cloud"]
        scope = dict((k, sc) for _, k, sc in live)["CLOUD"]
        if "risk_quote" in cl:
            watch.append({"theme": "CLOUD", "status": "live, company-acknowledged; no market read",
                          "reason": (f"Live from 2012-10-30 and scoped to '{scope}', which covers IBM's servers, storage, software and "
                                     f"outsourcing. IBM's own {cl['doc']} says '{cl['risk_quote']}' and names {cl.get('competitor_name', 'Amazon.com')} among its "
                                     f"{cl.get('competitor_role', 'services competitors')}: '{cl['competitor_quote']}' At the same time it sells cloud itself: "
                                     f"'{cl['offering']}' Re-file as DISRUPTION_EXPOSED (CLOUD) only if dated evidence shows the market "
                                     "pricing cloud substitution for IBM specifically.")})
        else:
            watch.append({"theme": "CLOUD", "status": "live, in scope; not company-acknowledged; no market read",
                          "reason": (f"Live from 2012-10-30 and scoped to '{scope}', which covers IBM's servers, storage, software and "
                                     f"outsourcing; IBM's {cl['doc']} names cloud only as its own offering and growth initiative "
                                     f"('{cl['offering']}'), never as a substitute for its other products. No dated evidence shows the "
                                     "market pricing cloud substitution for IBM.")})
        if "GENAI" in [k for _, k, _ in live]:    # (IBM 2022-2026) GENAI, live from 2022-11-30: in scope (software seats, IT services)
            gn = h["genai"]
            gscope = dict((k, sc) for _, k, sc in live)["GENAI"]
            watch.append({"theme": "GENAI", "status": "live, in scope; not company-acknowledged; no market read",
                          "reason": (f"Live from 2022-11-30 and scoped to '{gscope}', which covers IBM's software and consulting; "
                                     f"{gn['absent']}. No dated evidence shows the market pricing AI substitution for IBM specifically.")})
            theme_summary_genai = "; generative AI is live, in scope and on the watch list, not acknowledged, with no dated evidence"
        else:
            theme_summary_genai = ""
        why = why + "; live themes: " + "; ".join(f"{k} (from {lf}), scoped to '{sc}'" for lf, k, sc in live)
        if out_of_scope:     # (IBM 2014-2017) each read on the vintage's own 10-K: out of scope for IBM (text only)
            why += "; " + "; ".join(f"{k} read as out of scope for IBM: {vintages[-1]['theme_words'][k]}" for k in out_of_scope)
        theme_summary += "; cloud is live and on the watch list, " + (
            "company-acknowledged" if "risk_quote" in cl else "in scope but not acknowledged") + ", with no dated evidence"
        theme_summary += theme_summary_genai
    key_tail = ("Services and software annuities carry most of the profit, hardware and\n"
                "  transactional software the cycle; the bear needs both to give way.")
    kind, pit_risk = h["kind"], 2
    assert kind == "CYCLICAL" or (kind == "DURABLE" and h["published"] >= "2010-02-23"), (as_of, kind)   # (IBM 2010-2013) DURABLE
    # from the FY2009 10-K, which no longer calls a business cyclical (label only; the HON and UPS rule)
    cat3 = (f"(3) The {fy_now} outlook — GAAP EPS ${money(eps_now)} ({how}); no revenue or margin guide" if eg else
            f"(3) The {fy_now} outlook — IBM guides EPS as 'at least' a figure, a one-sided bound: FY{last_fy % 100:02d}'s "
            f"${money(eps_now)} stands; no revenue or margin guide" if bgs or cur_fy < 2018 else
            f"(3) The {fy_now} outlook — " + ("the year's expectation is withdrawn" if wd else "IBM gives no EPS expectation")
            + f": FY{last_fy % 100:02d}'s ${money(eps_now)} stands; no revenue or margin guide in numbers")   # (IBM 2018-2021)
    if gl or qg:      # (IBM 2022-2026) no EPS figure; revenue and margin as guided
        cat3 = (f"(3) The {fy_now} outlook — no EPS figure: FY{last_fy % 100:02d}'s ${money(eps_now)} stands; revenue: "
                + (f"{fwd_label}, {pct_txt(*fwd)}" if (qg or rg) else "no range in numbers")
                + ("; margin: GAAP pre-tax margin to {:.2f}%".format(fy_margin_base) if margin_guided else "; no margin step"))
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day after the {same_day[-1]['quarter']} release, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + fy_ids + rs_ids + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src, listing[-1]["source"]] + [x["source"] for x in dist_now])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]} (on today's share basis, after the 1999 two-for-one split, as every "
                                "per-share fact is)" + "".join(f"; the days before {x['effective']} as traded, with Kyndryl (the "
                                                                 "spin-off is a distribution, not a split)" for x in dist_now)})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "sales_cc_pct", "gm", "gm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior",
                   "gs_pct", "sw_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = f"Activity: {latest['sales_note']}; {latest['seg_note']}; {latest['margin_note']}; EPS {latest['eps_note']}"
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    nr = lambda x: "n/r" if x is None else f"{x:+.1f}%"     # (IBM 2014-2017) not reported from Q1 2016
    franchise_q = (f"{latest['quarter'].split()[0]} Global Services revenue {nr(latest['gs_pct'])}, Software {nr(latest['sw_pct'])}, "
                   f"gross margin {latest['gm']:.2f}% ({latest['gm_bp']:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ibm.py from retro/facts/IBM.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); IT services, software "
               "and systems signals with IBM's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only; {listing[-1]["note"]}
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = ''
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenue, USD bn
SHARES_HIST   = {"{" + ", ".join(f"{y}: {num_lit(round(v, 3), as_of)}" for y, v in shares.items()) + "}"}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # {prev_margin_note}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's Global Services revenue growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"no revenue guide: the latest quarter's revenue growth adjusting for currency, as stated" if not (gl or qg) else fwd_label}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text}, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/IBM)")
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
        print(f"{d}  {tag:<38}  latest print {q:<8}  OFFSHORE: {stage}")


if __name__ == "__main__":
    main()
