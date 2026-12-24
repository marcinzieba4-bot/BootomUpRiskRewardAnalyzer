#!/usr/bin/env python3
"""
Build AEP retrospective models from the dated fact sheet (retro/facts/AEP.json).

American Electric Power Company, Inc., NYSE: AEP (CIK 4904): an electric utility holding company (regulated utilities in eleven
states, the AEP System's generation and transmission, MEMCO barges, wholesale generation and marketing). Its 10-K and 10-Q are combined
filings with subsidiary registrants; only the parent's consolidated figures and per-share data are read. The EIX sibling (the WMB
builder for a utility holding company) with ETR's Q4 extension: the same frozen rules (retro method r2), the same weekly dates and
the same market statistics, with AEP's own signals and rule-T thresholds (retro/templates/aep_engine.py.tmpl). For each as-of date
the builder
  1. selects only the history vintage, prints, statements, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's AEP series records no split or distribution
     factor, so its close is the price as traded; the builder refuses a date on or after any factor until it is encoded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "AEP"; decided before any AEP model was built or scored):
  - EPS: the company's ongoing EPS (GAAP earnings excluding the special items each Q4 release lists, every one a one-off) from 2002,
    each year from the latest release that prints it (the ACN rule); 2001 at GAAP basic EPS from continuing operations (no filing
    prints a figure excluding one-offs for it). FY2000 fails the AAPL FY2002 test (the COLI disallowance, the CSW merger costs and two
    write-downs exceed its income), so the history and the P/E window start with FY2001 ('pe_window_start' 2001-01-01).
  - a Q4 release comes weeks before its 10-K, so a Q4 print carries its year's ongoing EPS, revenue (to $0.1 billion) and shares
    ('fy_actual') from its release until the 10-K vintage (the ETR, WM, HON and UPS rule);
  - current-FY EPS: the midpoint of the latest ongoing EPS range for the year ('eps_guides': the releases and the Item 7.01 and 8.01
    8-Ks; AEP gives no GAAP equivalent), else the last full year's ongoing EPS (the rollover rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth stands in (the UNP, OKE, WMB and EIX
    rule). The release prints revenue to $0.1 billion and no statement of income, so the quarter's revenue growth is the release's
    until its statement (the 10-Q, or for a Q4 the 10-K's quarterly data: 'stmt') is public, the statement's from its date; the
    operating margin change is n/r (None, scored at BASE) before it;
  - guided margin step: none (no margin guide); the fifth signal is ongoing EPS growth (the NEE, SO and EIX set);
  - dividend: the latest 10-Q's cash dividends paid per share for the quarter, x4, else the vintage's year (the 10-K's selected data).
From 2010 (retro/README.md, "AEP 2010-2013"): the same measure is named 'operating earnings' from the Q2 2012 release (a guide's
'measure'); a guide given as a single figure (the 2011 releases' "2012 earnings midpoint estimate of $3.25") is a point; the Q1 2012
release withdraws the 2012 guidance ('eps_guide_withdrawals': no guide of the year before the latest withdrawal counts, so the last full
year's ongoing EPS stands), and a release's words on the year with no number are text only ('eps_guide_words'); each vintage holds the
ten fiscal years to the latest one, and the FY2000 note leaves with FY2001; CLOUD (live from 2012-10-30) is read as out of scope (its
scope quoted; no AEP 10-K of FY2009-FY2012 contains the word cloud).
From 2014 (retro/README.md, "AEP 2014-2017"): from the Q1 2014 release the operating measure also removes the mark-to-market impact of
economic hedging activities, a recurring item, so the history is GAAP basic EPS from continuing operations from FY2014 (2013 and earlier
keep the company's figures) and every operating guide from that release is display only ('unused': the latest guide of the year being
unused, no guide of the year counts and the last full year's EPS stands, the rollover rule); AEP's 'estimated earnings per share on a GAAP
basis' from Q3 2016 reflect only the special items recorded to date, so they are shown, never a field ('gaap_quote'); the prints' EPS is
GAAP from Q1 2014 ('eps_basis') and the Utility signal is Vertically Integrated Utilities plus Transmission & Distribution Utilities
(retail KWH their two retail totals), through aep2_engine.py.tmpl (the wording copy, which must equal aep2_engine() of the engine);
FY2016 fails the AAPL FY2002 test ('eps_excluded' on the vintage, 'excluded' on the Q4 print's year): as the latest year and then a
gap, its days out of the P/E window ("ex-FY16"); ECOMMERCE, STREAMING and ENERGY_TRANSITION go live, each vintage carrying its own
reading of every live theme ('theme_reads'), and SWEPCo's lignite mine with the CO2 risk factor puts ENERGY_TRANSITION on the watch list
from its live date (the SO encoding: company-acknowledged, no market read, text only).
From 2018 (retro/README.md, "AEP 2018-2021"): the same readings, with no builder rule changed but one: the theme check also accepts
EV (live 2020-01-01) and CRYPTO (live 2020-10-21), each read on the vintage's own words (out of scope: no AEP 10-K of FY2017-FY2020
names electric vehicles or crypto). Every operating guide is display only, the Q4 2017 release's 2018 range included; FY2017-FY2020 pass
both one-off tests ('one_off_tests', documentation the builder does not read); the FY2020 10-K omits Item 6 and the quarterly data, so
its vintage takes the statements' three years and the Q4 2020 quarter is the year less the Q3 2020 10-Q's nine months (in the fact
sheet); the listing moves to The NASDAQ Stock Market on 2020-10-01 ('listings', which the builder already reads by date).
From 2022 (retro/README.md, "AEP 2022-2026"): the same readings, with two builder rules added: the theme check also accepts GENAI
(live 2022-11-30) and GLP1 (live 2023-08-08), each read on the vintage's own words (out of scope); and ENERGY_TRANSITION goes on the
watch list only while the vintage carries the 10-K's own lignite-mine words ('reserves_quote', FY2021 and FY2022), its reading out of
scope from the FY2023 10-K (the mine sentence gone, the mining operator having "previously sold" its lignite). Every operating guide is
still display only (the mark-to-market line stays in every reconciliation); every Q4 release came the same day as its 10-K, so no Q4
print extends a vintage; the Q4 2023 release came after the close on 2024-02-26, so its week's date, 2024-02-27, holds it from the open.
The kind is DURABLE: no AEP 10-K of FY2006-FY2008 uses the word cyclical. No disruption theme in taxonomy_eras.json is live for an
electric utility in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of name, a split or
distribution and any other live theme until an encoding is decided. The subsidiaries' own securities are never priced; their
consolidation is in as published.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open; the three released on a Friday
(2008-10-31, 2009-04-24, 2009-07-31) date their own week (the ACN Good Friday and AVGO rule).

Output goes to staging/retrospective/AEP until the series is added to the archive (--out archive/retrospective/AEP).

Usage
  python3 retro/build_aep.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_aep.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_aep.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_aep.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_aep.py --weekly 2022-01-03 2026-12-11
  python3 retro/build_aep.py 2008-01-30
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/AEP/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "AEP.json")
ENGINE = os.path.join(HERE, "templates", "aep_engine.py.tmpl")
ENGINE2 = os.path.join(HERE, "templates", "aep2_engine.py.tmpl")   # (AEP 2014-2017) the wording copy for the prints from Q1 2014
OUT = os.path.join(ROOT, "staging", "retrospective", "AEP")
SYMBOL = "AEP"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"utility": (-27, -14, -1, 4), "kwh": (-5, -2, 1, 5), "revenue": (-62, -29, 4, 61),
                     "op_margin": (-1260, -680, -110, 600), "eps": (-19, -12, -4, 17)}
RULE_T_KEYS = {"utility": (1, False), "kwh": (1, False), "revenue": (1, False), "op_margin": (10, False), "eps": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "util_pct", "kwh_pct", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "sales_note", "util_note", "kwh_note",
              "eps_note", "next_print", "source_title", "stmt", "fy_actual",
              "eps_basis"}                  # (AEP 2014-2017) 'GAAP' from Q1 2014
RAW_KEYS = {"rev_b_release", "rev_b_release_prior", "util_m", "util_prior_m", "kwh_m", "kwh_prior_m", "eps_q", "eps_q_prior",
            "eps_gaap_q", "eps_gaap_q_prior", "dil_sh_m"}
STMT_KEYS = {"published", "source", "rev_m", "rev_prior_m", "oi_m", "oi_prior_m", "rows", "sales_pct", "opm", "opm_bp", "note"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "sales_growth", "normalization_note"}
FYA_OPT = {"excluded"}                      # (AEP 2014-2017) a year excluded by the one-off tests: its reason
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote"}
GUIDE_OPT = {"measure",                    # 'operating' from the Q4 2012 release ('ongoing' when absent): the same measure renamed
             "unused", "gaap_quote"}        # (AEP 2014-2017) display only, with its reason; a GAAP figure to date, shown
WITHDRAW_KEYS = {"fy", "published", "source", "doc", "quote"}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars or KWH; EPS in dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k == "op_margin":
        (x0, x1), (s0, s1) = r["oi_m"], r["revenue_m"]
        return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)
    return pct(*r[{"utility": "utility_m", "kwh": "kwh_m", "revenue": "revenue_m", "eps": "eps"}[k]])


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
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


g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value|
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)


def aep2_engine(text):
    """(AEP 2014-2017) The engine's wording for the prints from Q1 2014: the Utility signal is the regulated utilities' operating
    earnings (Vertically Integrated Utilities plus Transmission & Distribution Utilities) and the EPS signal GAAP; every threshold,
    weight and rule is aep_engine.py.tmpl's (aep2_engine.py.tmpl must equal this function of it)."""
    subs = [("# margin change is n/r (None scores BASE).\n",
             "# margin change is n/r (None scores BASE).\n# aep2: the AEP engine for the prints from the Q1 2014 release (retro/README.md, \"AEP 2014-2017\"): the\n"
             "# Utility signal is the regulated utilities' operating earnings (Vertically Integrated Utilities plus Transmission &\n"
             "# Distribution Utilities) and the EPS signal GAAP basic EPS (the operating measure then also removes mark-to-market marks);\n"
             "# only the signal names and the report wording change, every threshold, weight and rule is aep_engine.py.tmpl's.\n"),
            ("release shows it: Utility Operations' ongoing earnings and\n# total domestic retail KWH",
             "release shows it: the regulated utilities' operating earnings and\n# their retail KWH"),
            ("before it), and ongoing EPS growth", "before it), and GAAP EPS growth"),
            ('("Utility ongoing earnings growth"', '("Utility operating earnings growth"'),
            ('"Ongoing earnings per share fall"', '"GAAP earnings per share fall"'),
            ("# Utility Operations' ongoing earnings growth in the text", "# the regulated utilities' operating earnings growth in the text"),
            ('f"Utility Operations ongoing earnings growth went from', 'f"Regulated utilities\' operating earnings growth went from'),
            ("; Utility Operations ongoing earnings {", "; regulated utilities' operating earnings {"),
            ('f"; ongoing EPS {', 'f"; GAAP EPS {'),
            ("the next read on Utility Operations (", "the next read on the regulated utilities ("),
            ('f"Utility Operations ongoing earnings {', 'f"Regulated utilities\' operating earnings {')]
    for a, b in subs:
        assert text.count(a) == 1, a
        text = text.replace(a, b)
    return text


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    s = p["stmt"]
    assert set(s) == STMT_KEYS and s["published"] >= p["published"], (p["quarter"], "the statement's fields and date")
    want = {"sales_b": r["rev_b_release"], "sales_pct": g1(r["rev_b_release_prior"], r["rev_b_release"]),
            "util_pct": g1(r["util_prior_m"], r["util_m"]), "kwh_pct": g1(r["kwh_prior_m"], r["kwh_m"]),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g1(r["eps_q_prior"], r["eps_q"]),
            "diluted_shares_m": r["dil_sh_m"]}
    if p.get("eps_basis") is not None:          # (AEP 2014-2017) the print's EPS is GAAP
        assert p["eps_basis"] == "GAAP", (p["quarter"], "an EPS basis with no encoding yet")
        want.update(eps_q=r["eps_gaap_q"], eps_q_prior=r["eps_gaap_q_prior"], eps_pct=g1(r["eps_gaap_q_prior"], r["eps_gaap_q"]))
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    ws = {"sales_pct": g1(s["rev_prior_m"], s["rev_m"]), "opm": mg(s["oi_m"], s["rev_m"]),
          "opm_bp": round((mg(s["oi_m"], s["rev_m"]) - mg(s["oi_prior_m"], s["rev_prior_m"])) * 100, 1)}
    for k, v in ws.items():
        assert s[k] == v or abs(s[k] - v) < 1e-9, (p["quarter"], "stmt", k, s[k], v)
    if "fy_actual" in p:
        assert p["q"] == 4 and FYA_KEYS <= set(p["fy_actual"]) <= FYA_KEYS | FYA_OPT and p["fy_actual"]["fy"] == p["fy"], (p["quarter"], "fy_actual")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"0\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0)."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def build(as_of, facts, raw, spx, engine, out, engine2=None):
    if engine2 is None:
        engine2 = aep2_engine(engine)
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    if [d for d in yahoo if d <= as_of]:
        sys.exit(f"{as_of}: Yahoo's factor of {min(yahoo)} needs its encoding first")
    assert not [x for x in facts.get("splits", []) + facts.get("distributions", [])
                if min(x.get("published", "9"), x.get("effective", "9")) <= as_of], (as_of, "a split or distribution needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors (none): as traded
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_OPT and 0 < g["eps_guide"][0] <= g["eps_guide"][1], (g["doc"], "a guide field with no encoding yet")
        assert g.get("measure", "ongoing") in ("ongoing", "operating", "GAAP and operating"), (g["doc"], "a guide measure with no encoding yet")
    for w in [w for w in facts.get("eps_guide_withdrawals", []) + facts.get("eps_guide_words", []) if w["published"] <= as_of]:
        assert set(w) == WITHDRAW_KEYS, (w["doc"], "a withdrawal or guide-words field with no encoding yet")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    h = copy.deepcopy(vintages[-1])
    tenk = h["fy_label"].replace("FY", "FY20")   # the 10-K the vintage's words come from: a Q4 release moves fy_label on before the year's 10-K is public
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage, the ten fiscal years to
    # the latest one (the ETR, HON, UPS and WM rule); the vintage's margins, tax rate and cash flow stay the 10-K's
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            if a.get("excluded"):                  # (AEP 2014-2017) the year excluded by the one-off tests: a gap with its reason
                h["eps_excluded"] = keep({**h.get("eps_excluded", {}), y: a["excluded"]})
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], **({} if a.get("excluded") else {y: a["eps_normalized"]})}),
                     eps_gaap=keep({**h["eps_gaap"], y: a["eps_gaap"]}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}', prev_fy_sales_growth=a["sales_growth"],
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            # a first excluded year's note stays only while the history starts right after it (FY2000's leaves with FY2001)
            h["eps_first_excluded"] = {k: v for k, v in h.get("eps_first_excluded", {}).items() if str(int(k) + 1) in h["eps_normalized"]}
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the AEP builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["util_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── the latest print's revenue and margin: the statement once public, the release's rounded revenue before it ──
    st = latest["stmt"]
    st_public = st["published"] <= as_of
    if st_public:
        sales_b, sales_pct, opm, opm_bp = round(st["rev_m"] / 1000, 3), st["sales_pct"], st["opm"], st["opm_bp"]
        rev_note = f"{st['note']}, public {st['published']}"
    else:
        sales_b, sales_pct, opm, opm_bp = latest["sales_b"], latest["sales_pct"], None, None
        rev_note = (f"{latest['sales_note']}; the release prints no statement of income and none for the quarter is public yet, so "
                    "the operating margin is n/r")

    # ── current-FY EPS: the latest ongoing (operating) EPS range or point for the year (midpoint), after the year's last withdrawal;
    # else the last full year's ongoing EPS (the rollover rule) ──
    wds = [w for w in facts.get("eps_guide_withdrawals", []) if w["published"] <= as_of and w["fy"] == cur_fy]
    wd = wds[-1] if wds else None
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy
           and not (wds and g["published"] <= wds[-1]["published"])]
    # (AEP 2014-2017) a display-only guide ('unused') supersedes the year's earlier ones and gives no field itself
    ug = egs[-1] if egs and egs[-1].get("unused") else None
    if ug:
        egs = []
    later = [x["published"] for x in facts["eps_guides"] + facts.get("eps_guide_withdrawals", []) if x["published"] <= as_of and x["fy"] == cur_fy]
    words = [w for w in facts.get("eps_guide_words", []) if w["published"] <= as_of and w["fy"] == cur_fy
             and all(w["published"] > d for d in later)]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        meas = eg.get("measure", "ongoing")
        how = (f"the {eg['doc']}'s {meas} EPS figure ${money(lo)} (a point)" if lo == hi else
               f"the {eg['doc']}'s {meas} EPS range ${money(lo)}-{money(hi)}, midpoint")
        eps_label = f"{fy_e}: {meas} EPS guide, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]] + [w["source"] for w in words]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        meas_h = "GAAP" if last_fy >= 2014 else "operating" if last_fy >= 2012 else "ongoing"
        eps_label = (f"{fy_e}: the {ug['doc']}'s {ug.get('measure', 'ongoing')} EPS range ${money(ug['eps_guide'][0])}-"
                     f"{money(ug['eps_guide'][1])} is display only (it also removes mark-to-market marks; no GAAP forecast of the year), "
                     f"FY{last_fy % 100:02d}'s {meas_h} ${money(eps_now)} stands" if ug else
                     f"{fy_e}: the {wd['doc']} withdraws the year's ongoing EPS guide, FY{last_fy % 100:02d}'s ongoing ${money(eps_now)} "
                     "stands" if wd else
                     f"{fy_e}: no ongoing EPS guide for the year in scope, FY{last_fy % 100:02d}'s ongoing ${money(eps_now)} stands")
        guide_ids = ([ug["source"]] if ug else []) + ([wd["source"]] if wd else []) + [w["source"] for w in words]
    fwd = [sales_pct] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide, {latest['quarter']} revenue growth "
                                        + ("(the statement of income)" if st_public else "(the release, to $0.1 billion)"),
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); "
                  + (f"{eg.get('measure', 'ongoing')} EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}' ("
                     + (facts['eps_guide_basis'] if eg.get('measure', 'ongoing') == 'ongoing' else
                        "operating EPS, the ongoing measure renamed (earnings excluding special items); " + facts['eps_guide_basis'].split('; ', 1)[1])
                     + ")"
                     if eg else
                     (f"{ug.get('measure', 'ongoing')} EPS ${money(ug['eps_guide'][0])}-{money(ug['eps_guide'][1])} from the {ug['doc']}: "
                      f"'{ug['quote']}' ({ug['unused']}" + (f"; '{ug['gaap_quote']}': the special items recorded to date, not a GAAP "
                                                              "forecast of the year" if ug.get("gaap_quote") else "")
                      + f"), so FY{last_fy % 100:02d}'s EPS stands") if ug else
                     f"no ongoing EPS guide for the year: the {wd['doc']}: '{wd['quote']}'" if wd else
                     "no ongoing EPS guide for the year")
                  + "".join(f"; the {w['doc']}, words with no number: '{w['quote']}'" for w in words))
    margin_guided = False
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest 10-Q's quarterly dividend paid, else the vintage's year ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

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
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    excluded = {int(k) for k in h.get("eps_excluded", {})}       # (AEP 2014-2017) an excluded year's own days leave the window
    gone = sorted({fy(d) for d in window} & excluded)
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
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

    # ── era-dependent text: no disruption theme in the registry is live for an electric utility on these dates (OFFSHORE is scoped to IT
    # services; CLOUD, live from 2012-10-30, to on-premise IT, and no AEP 10-K of FY2009-FY2012 contains the word cloud) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    later_live = [k for _, k, _ in live if k not in ("OFFSHORE", "CLOUD")]
    assert [k for _, k, _ in live][:2] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"]), (as_of, live)
    # (AEP 2014-2017) a theme live after CLOUD is read on the vintage's own words ('theme_reads'); the builder refuses one without
    assert not later_live or set(later_live) <= set(h.get("theme_reads", {})) <= {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING",
                                                                                  "ENERGY_TRANSITION",
                                                                                  "EV", "CRYPTO",
                                                                                  "GENAI", "GLP1"}, (as_of, "a live theme needs its reading", live)
    # (AEP 2022-2026) GENAI (2022-11-30) and GLP1 (2023-08-08) are read on each vintage's own words like the others: out of scope
    # (AEP 2018-2021) EV (2020-01-01) and CRYPTO (2020-10-21) are read on each vintage's own words like the others: out of scope
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for an electric utility holding company on this date; none has dated evidence"
    key_tail = ("Utility Operations carries nearly all of the ongoing earnings; off-system\n"
                "  sales and the barges the rest; the bear needs the utilities to give way.")
    why = h["why"] + (f"; no disruption theme in the registry is live for an electric utility on this date (OFFSHORE is scoped to "
                      f"'{live[0][2]}'), so the watch list is empty" if len(live) == 1 else
                      "; no disruption theme in the registry covers an electric utility on this date: "
                      + "; ".join(f"{k} (live from {d}) is scoped to '{sc}'" for d, k, sc in live)
                      + f"; no AEP 10-K of FY2009-{tenk} contains the word cloud or offshore, so the watch list is empty")
    if h.get("theme_reads"):
        # (AEP 2014-2017) each live theme's reading on the vintage's own 10-K; ENERGY_TRANSITION, scoped to oil, gas and coal reserves and
        # refining, is in scope as SWEPCo owns and operates a lignite mine, and the CO2 risk factor is the company's own acknowledgement:
        # on the watch list, no market read, no factor pair, text only (the SO encoding, retro/README.md, "SO 2014-2017")
        rd = h["theme_reads"]
        why = h["why"] + "; the live themes read on the " + tenk + " 10-K's own words: " + "; ".join(
            f"{k} (live from {d}): {rd[k]}" for d, k, _ in live)
        # (AEP 2022-2026) the watch list only while the vintage carries the 10-K's own lignite-mine words (to the FY2022 10-K); from the
        # FY2023 10-K its ENERGY_TRANSITION reading is out of scope, and the watch list is empty
        et_watch = "ENERGY_TRANSITION" in later_live and (h.get("reserves_quote") or not rd["ENERGY_TRANSITION"].startswith("out of scope"))
        if et_watch:
            assert h.get("reserves_quote") and h.get("transition_quote"), (as_of, "the vintage needs its own words for the watch list")
            val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
            stage = "transition"
            watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: American Electric Power's own {tenk} 10-K says '{h['reserves_quote']}' "
                                 f"and, of CO2 regulation, '{h['transition_quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — "
                                 f"{val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated evidence shows the market "
                                 "pricing decarbonisation of AEP's lignite mine and the coal-fired units it serves specifically.")}]
            sig_name = "Energy transition: CO2 rules on coal units and the lignite mine"
            trigger = "CO2 rules retire coal units and strand the mine faster than rates recover them"
            theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
            why += ("; ENERGY_TRANSITION goes on the watch list, company-acknowledged, with no dated evidence that the market prices it for "
                    "American Electric Power")
        elif "ENERGY_TRANSITION" in later_live:        # (AEP 2022-2026) from the FY2023 10-K
            why += ("; ENERGY_TRANSITION leaves the watch list, as the 10-K no longer says SWEPCo owns and operates a lignite mining "
                    "operation; no live theme is in scope, so the watch list is empty")
        else:
            why += "; no live theme's scope names an electric utility, so the watch list is empty"
    if latest.get("eps_basis") == "GAAP":        # (AEP 2014-2017) the segments from Q1 2014
        key_tail = ("The two regulated utility segments and AEP Transmission Holdco carry most\n"
                    "  of the earnings, Generation & Marketing the rest; the bear needs the utilities to give way.")
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — {eg.get('measure', 'ongoing')} EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers"
            if eg else
            f"(3) The {fy_now} outlook — {ug.get('measure', 'ongoing')} EPS ${money(ug['eps_guide'][0])}-{money(ug['eps_guide'][1])} "
            f"({ug['doc']}), display only: it also removes mark-to-market marks, and AEP gives no GAAP forecast of the year" if ug else
            f"(3) The {fy_now} outlook — guidance withdrawn by the {wd['doc']}: AEP guides ongoing EPS, not revenue or a margin" if wd else
            f"(3) The {fy_now} outlook — no ongoing EPS guide for the year in scope: AEP guides ongoing EPS, not revenue or a margin")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                         "released on AS_OF, not before the open")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day after the {same_day[-1]['quarter']} print, released after the previous close)")   # (AEP 2022-2026) Q4 2023

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + ([st["source"]] if st_public else [])
           + guide_ids + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {"quarter": latest["quarter"], "release": latest["release"], "sales_b": sales_b, "sales_pct": sales_pct,
              "opm": opm, "opm_bp": opm_bp, "eps_q": latest["eps_q"], "eps_q_prior": latest["eps_q_prior"],
              "eps_pct": latest["eps_pct"], "util_pct": latest["util_pct"], "kwh_pct": latest["kwh_pct"]}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    first_excl = "; ".join([x for x in [first_excl] if x] + [t for _, t in sorted(h.get("eps_excluded", {}).items())])   # (AEP 2014-2017)
    gaap_note = ", ".join(f"{y} ${v:.2f}" if v >= 0 else f"{y} $({-v:.2f})" for y, v in sorted(h["eps_gaap"].items()))
    rw = latest["raw"]
    activity = (f"Activity: {rev_note}; {latest['util_note']}; {latest['kwh_note']}; EPS {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    franchise_q = (f"{latest['quarter'].split()[0]} Utility Operations ongoing earnings {latest['util_pct']:+.1f}%, retail KWH "
                   f"{latest['kwh_pct']:+.1f}%, operating margin " + (f"{opm:.2f}% ({opm_bp:+.0f}bp)" if opm is not None else "n/r"))
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_aep.py from retro/facts/AEP.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); electric utility signals "
               "with American Electric Power's rule-T thresholds")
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

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]} (GAAP from continuing operations: {gaap_note})
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("EPS growth (GAAP)" if latest.get("eps_basis") == "GAAP" else h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's Utility Operations ongoing earnings growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # the release's EPS share count for the quarter, bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text} (consolidated), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
        fh.write(head + (engine2 if latest.get("eps_basis") == "GAAP" else engine))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/AEP)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE2, encoding="utf-8") as fh:
        engine2 = fh.read()
    assert engine2 == aep2_engine(engine), "aep2_engine.py.tmpl must equal aep2_engine() of aep_engine.py.tmpl"
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out), engine2)
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
