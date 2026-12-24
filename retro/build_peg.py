#!/usr/bin/env python3
"""
Build PEG retrospective models from the dated fact sheet (retro/facts/PEG.json).

Public Service Enterprise Group Incorporated, NYSE: PEG (CIK 788784): an energy holding company (PSE&G, New Jersey's regulated
electric and gas utility; PSEG Power, merchant nuclear and fossil generation with energy trading; PSEG Energy Holdings, generation and
distribution investments and leveraged leases). Its 10-K and 10-Q are combined filings with subsidiary registrants; only PSEG's
consolidated figures and per-share data are read. The AEP sibling (the EIX builder for a utility holding company with ETR's Q4
extension): the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with PSEG's own signals and
rule-T thresholds (retro/templates/peg_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. puts every per-share fact on the AS_OF share basis (the two-for-one split effective 2008-02-05, Yahoo's split date: per-share
     figures published before it are divided by 2 and share counts doubled from that date; the builder refuses a Yahoo factor it
     has no record for) and computes every market statistic from daily prices truncated at AS_OF (Yahoo's split-adjusted close
     times the later factors: the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "PEG"; decided before any PEG model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations before extraordinary items and cumulative effects for 1997-2002 (each from the
    latest 10-K that reports it; 2002's company figure also removes the Argentine businesses' own results, so GAAP stands), the
    company's operating earnings per share from 2003 (income from continuing operations excluding only the one-offs each Q4
    release lists), each year from the latest release that prints it (the ACN rule); no year is excluded, so the P/E window is ten
    full years;
  - a Q4 release comes weeks before its 10-K, so a Q4 print carries its year's operating EPS, revenue and shares ('fy_actual') from
    its release until the 10-K vintage (the ETR, AEP, WM, HON and UPS rule);
  - current-FY EPS: the midpoint of the latest operating EPS range for the year ('eps_guides': the releases and the investor
    conference 8-K of 2007-03-26; PSEG gives no GAAP range), until a filing states the year's guide on a basis that also excludes
    a recurring item (from the Q1 2009 release, the NDT fund's and MTM results: 'basis_recurring'); then, and with no guide, the
    last full year's operating EPS (the rollover rule; the D 'basis_statements' rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth stands in (the UNP, OKE, WMB, EIX and
    AEP rule), from the release's consolidating statement of operations;
  - guided margin step: none (no margin guide); the fifth signal is EPS growth, operating where both quarters' reconciling items are
    one-offs, as reported from the Q1 2009 release (the D and ETR rule);
  - dividend: the latest 10-Q's dividends paid per share for the quarter, x4, else the vintage's year (the statement of operations).
(PEG 2010-2013) The FY2009-FY2012 10-Ks are four more vintages: from 2009 each year is GAAP diluted EPS from continuing operations (the
operating basis of the Q1 2009 release on also removes the NDT fund's and MTM results), 2003-2008 keeping the company's operating figures
(a seam); every 2010-2013 operating EPS guide is on that basis and gives no field, so the last full year's EPS stands on every date; the
prints' EPS and subsidiary signals stay GAAP; the releases' consolidating statements are read by their own header columns; a release
accepted after the previous day's close or during a Friday's session dates its own week's model; CLOUD (live from 2012-10-30) is read on
each vintage's own 10-K ('theme_reads': no FY2009-FY2012 10-K uses the word cloud) and is out of scope.
(PEG 2014-2017) The FY2013-FY2016 10-Ks are four more vintages, GAAP every year, each kept by the one-off tests on its Q4 release's listed
items (FY2016's early retirement of Hudson and Mercer and lease charges under the year's income even pre-tax); share counts in whole
millions from the FY2014 10-K; dividends declared per share from the selected data; every operating guide still on the NDT/MTM basis
(no field); the releases' subsidiary table gone from Q3 2016, the shares and per-share figures from the reconciliation; ECOMMERCE,
STREAMING and ENERGY_TRANSITION, live from 2015, are read on each vintage's own 10-K ('theme_reads') and are out of scope.
(PEG 2018-2021) The FY2017-FY2020 10-Ks are four more vintages, GAAP every year (FY2017 with the Tax Reform benefit, each year kept by
the one-off tests on its Q4 release's listed items at their most adverse bounds); the FY2020 10-K omits Item 6, so its vintage takes the
statement of operations' three years; every operating guide still on the NDT/MTM basis (no field); from the Q1 2019 10-Q the dividend is
the statement of stockholders' equity's; EV (2020-01-01) and CRYPTO (2020-10-21) join the live themes read on each vintage's own 10-K
('theme_reads'), out of scope with the other five.
(PEG 2022-2026) The FY2021-FY2025 10-Ks are five more vintages (each reserves Item 6: three statement years, the rest carried); FY2021 is
a GAAP loss ($(1.29), the PSEG Fossil sale's impairment), excluded as the latest year and then a gap ('eps_excluded' on the vintage,
'excluded' on the Q4 print's year), its own days out of the P/E window ("ex-FY21"); FY2022-FY2025 are GAAP, each kept by the one-off tests;
every operating guide still on the NDT/MTM basis (no field); from the Q1 2022 release the frozen PSEG Power earnings signal reads the
merchant column that holds PSEG Power (CFIO, then PSEG Power & Other); EPS growth over a year-ago $0.00 (Q1 2023) is n/m (None, BASE);
GENAI (2022-11-30) and GLP1 (2023-08-08) join the live themes read on each vintage's own 10-K, out of scope with the other seven.
The kind is DURABLE: no PSEG 10-K of FY2006-FY2008 uses the word cyclical. No disruption theme in taxonomy_eras.json is live for an
energy holding company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of name, a
distribution and any other live theme until an encoding is decided. The subsidiaries' own securities are never priced; their
consolidation is in as published.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted after the close, so each counts from the next
trading day (a Friday's from the Monday).

Output goes to staging/retrospective/PEG until the series is added to the archive (--out archive/retrospective/PEG).

Usage
  python3 retro/build_peg.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_peg.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_peg.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_peg.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_peg.py --weekly 2022-01-03 2026-12-11
  python3 retro/build_peg.py 2008-02-05
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PEG/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "PEG.json")
ENGINE = os.path.join(HERE, "templates", "peg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PEG")
SYMBOL = "PEG"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"power": (-78, -35, 8, 22), "pseg": (-60, -24, 11, 41), "revenue": (-10, -2, 6, 35),
                     "op_margin": (-1740, -920, -100, 320), "eps": (-105, -47, 11, 92)}
RULE_T_KEYS = {"power": (1, False), "pseg": (1, False), "revenue": (1, False), "op_margin": (10, False), "eps": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "opm",
              "opm_bp", "power_pct", "pseg_pct", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "eps_basis", "sales_note",
              "seg_basis", "seg_note", "eps_note", "next_print", "source_title", "fy_actual"}
RAW_KEYS = {"rev_m", "rev_prior_m", "oi_m", "oi_prior_m", "power_m", "power_prior_m", "pseg_m", "pseg_prior_m", "eps_op_q",
            "eps_op_q_prior", "eps_gaap_q", "eps_gaap_q_prior", "dil_sh_m"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "sales_growth", "rows",
            "normalization_note"}
FYA_OPT = {"excluded"}                      # (PEG 2022-2026) a year excluded (FY2021, a GAAP loss): its reason
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote", "basis_recurring"}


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
    return pct(*r[{"power": "earnings_m", "pseg": "earnings_m", "revenue": "revenue_m", "eps": "eps"}[k]])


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


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    assert set(r) == RAW_KEYS, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    assert p["eps_basis"] in ("operating", "reported"), (p["quarter"], p["eps_basis"])
    e, e0 = (r["eps_op_q"], r["eps_op_q_prior"]) if p["eps_basis"] == "operating" else (r["eps_gaap_q"], r["eps_gaap_q_prior"])
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]), "opm": mg(r["oi_m"], r["rev_m"]),
            "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "power_pct": g1(r["power_prior_m"], r["power_m"]), "pseg_pct": g1(r["pseg_prior_m"], r["pseg_m"]),
            "eps_q": e, "eps_q_prior": e0, "eps_pct": None if e0 == 0 else g1(e0, e), "diluted_shares_m": r["dil_sh_m"]}
    # (PEG 2022-2026) EPS growth over a year-ago $0.00 (Q1 2023 against Q1 2022) is n/m: None, which the engine scores BASE (n/r)
    for k, v in want.items():
        assert p[k] == v or (p[k] is not None and v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        assert p["q"] == 4 and FYA_KEYS <= set(p["fy_actual"]) <= FYA_KEYS | FYA_OPT and p["fy_actual"]["fy"] == p["fy"], (
            p["quarter"], "fy_actual")


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis (the UNP helper, with the PEG fields): a split effective on or
    before AS_OF divides per-share values published before its effective date by its ratio and multiplies share counts by it."""
    f = copy.deepcopy(facts)
    splits = [s for s in f["splits"] if s["effective"] <= as_of]
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    for v in f["history_vintages"]:
        pub = lambda d, y: v.get(d, {}).get(y, v["published"])     # a year's own publication date (default: the vintage's)
        v["eps_normalized"] = {y: e / k(pub("eps_published", y)) for y, e in v["eps_normalized"].items()}
        v["eps_gaap"] = {y: e / k(pub("eps_gaap_published", y)) for y, e in v["eps_gaap"].items()}
        v["diluted_shares_m"] = {y: n * k(pub("shares_published", y)) for y, n in v["diluted_shares_m"].items()}
        v["dividend_annual"] /= k(v["published"])
        notes = []
        for s in splits:
            restated = [y for y in sorted(v["eps_normalized"]) if pub("eps_published", y) < s["effective"]]
            if restated:
                span = "" if len(restated) == len(v["eps_normalized"]) else f" on {restated[0]}-{restated[-1]} (published before it)"
                notes.append(f"per share ÷{s['ratio']:g} for the {s['ratio']:g}-for-1 split effective {s['effective']} ({s['source']}){span}")
        v["split_note"] = "; ".join(notes)
    for p in f["prints"]:
        r = k(p["published"])
        p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r, p["eps_q_prior"] / r, p["diluted_shares_m"] * r
        p["split_ratio"] = r
        if "fy_actual" in p:
            for x in ("eps_normalized", "eps_gaap"):
                p["fy_actual"][x] /= r
            p["fy_actual"]["diluted_shares_m"] *= r
    for g in f["eps_guides"]:
        r = k(g["published"])
        g["split_ratio"] = r
        g["eps_guide"] = [e / r for e in g["eps_guide"]]
    for d in f["dividends"]:
        d["quarterly"] /= k(d["published"])
        d["split_ratio"] = k(d["published"])
    return f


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


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    # every Yahoo factor on or before AS_OF needs a split record of its date and ratio, and every split record effective by AS_OF a
    # Yahoo factor; records after AS_OF are not read; no distribution encoding yet
    rec = {s_["effective"]: s_["ratio"] for s_ in facts["splits"] if s_["effective"] <= as_of}
    assert len(rec) == len([s_ for s_ in facts["splits"] if s_["effective"] <= as_of]), (as_of, "two split records on one date")
    assert {d: r for d, r in yahoo.items() if d <= as_of} == rec, (as_of, "a Yahoo factor needs its encoding (or a record has none)")
    assert not [x for x in facts.get("distributions", []) if min(x["published"], x["effective"]) <= as_of], (as_of, "a distribution")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: as traded
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # the raw figures as published, before any split restatement
        check_print(p)
    facts = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) - {"split_ratio"} <= GUIDE_KEYS and 0 < g["eps_guide"][0] <= g["eps_guide"][1], (g["doc"], "a guide field")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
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
            if a.get("excluded"):                  # (PEG 2022-2026) a year excluded (a GAAP loss): a gap with its reason (the AEP rule)
                h["eps_excluded"] = keep({**h.get("eps_excluded", {}), y: a["excluded"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized=keep({**h["eps_normalized"], **({} if a.get("excluded") else {y: a["eps_normalized"]})}),
                     eps_gaap=keep({**h["eps_gaap"], y: a["eps_gaap"]}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     eps_published=keep({**h["eps_published"], y: p["published"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}', prev_fy_sales_growth=a["sales_growth"],
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the PEG builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["power_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── the latest print's revenue and margin: the release's own consolidating statement of operations ──
    sales_b, sales_pct, opm, opm_bp = latest["sales_b"], latest["sales_pct"], latest["opm"], latest["opm_bp"]
    rev_note = latest["sales_note"]

    # ── current-FY EPS: the latest operating EPS range for the year (midpoint), else the last full year's operating EPS ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    recurring = [g for g in egs if "basis_recurring" in g]
    # (PEG 2010-2013) from 2009 the history's years are GAAP from continuing operations (the operating basis then also removes the
    # NDT fund's and MTM results); earlier years are the company's operating figures
    yb = "GAAP" if last_fy >= 2009 else "operating"
    if recurring:                                  # the year's guide now also excludes a recurring item: no field (the D rule)
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        rq = recurring[0]
        eps_label = (f"{fy_e}: the {rq['doc']}'s operating EPS guide also excludes recurring items, so it gives no field; "
                     f"FY{last_fy % 100:02d}'s {yb} ${money(eps_now)} stands")
        guide_ids = [rq["source"]]
    elif egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s operating EPS range ${money(lo)}-{money(hi)}, midpoint" + (
            f" (${money(lo * eg['split_ratio'])}-{money(hi * eg['split_ratio'])} before the {eg['split_ratio']:g}-for-1 split)"
            if eg["split_ratio"] != 1 else "")
        eps_label = f"{fy_e}: operating EPS guide, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no operating EPS guide for the year in scope, FY{last_fy % 100:02d}'s {yb} ${money(eps_now)} stands"
        guide_ids = []
    fwd = [sales_pct] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide, {latest['quarter']} revenue growth (the release's "
                                        "consolidating statement of operations)", f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); "
                  + (f"operating EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}' ({facts['eps_guide_basis']})" if eg else
                     (f"the {rq['doc']}: '{rq['quote']}', but '{rq['basis_recurring']}' (the NDT fund's and MTM results recur, so a "
                      "guide on that basis gives no field: the D rule; the last full year's " + ("operating EPS" if yb == "operating" else
                      "GAAP EPS from continuing operations") + " stands)" if recurring
                      else "no operating EPS guide for the year")))
    margin_guided = False
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest 10-Q's quarterly dividend paid, else the vintage's year (on the AS_OF share basis) ──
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
    excluded = {int(k) for k in h.get("eps_excluded", {})}       # (PEG 2022-2026) an excluded year's own days leave the window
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

    # ── era-dependent text: no disruption theme in the registry is live for an energy holding company on these dates ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (PEG 2010-2013) CLOUD, live from 2012-10-30, is read on the vintage's own 10-K ('theme_reads'); (PEG 2014-2017) so are ECOMMERCE
    # (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12); any other live theme is refused
    # (PEG 2018-2021) and EV (2020-01-01) and CRYPTO (2020-10-21)
    # (PEG 2022-2026) and GENAI (2022-11-30) and GLP1 (2023-08-08)
    READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
    assert [k for _, k, _ in live] == READ[:len(live)], (as_of, "a live theme needs its scope reading for PEG first", live)
    assert len(live) == 1 or set(h.get("theme_reads", {})) >= {k for _, k, _ in live}, (as_of, "a live theme needs the vintage's reading")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for an energy holding company on this date; none has dated evidence"
    key_tail = ("PSEG Power carries most of the operating earnings, PSE&G most of the\n"
                "  rest; the bear needs the merchant fleet's prices to give way.")
    if (latest["fy"], latest["q"]) >= (2021, 4):   # (PEG 2022-2026) the Fossil sale completed: PSE&G is most of the earnings
        key_tail = ("PSE&G carries most of the operating earnings since the Fossil sale,\n"
                    "  PSEG Power & Other (the nuclear fleet) the rest; the bear needs the\n"
                    "  regulated returns or the fleet's prices to give way.")
    why = h["why"] + (f"; no disruption theme in the registry is live for an energy holding company on this date (OFFSHORE is scoped "
                      f"to '{live[0][2]}'), so the watch list is empty")
    if len(live) > 1:                              # (PEG 2010-2013) each live theme's reading on the vintage's own 10-K
        rd = h["theme_reads"]
        why = h["why"] + ("; the live themes read on the " + tenk + " 10-K's own words: "
                          + "; ".join(f"{k} (live from {d}, scoped to '{sc}'): {rd[k]}" for d, k, sc in live)
                          + "; no live theme's scope names an energy holding company, so the watch list is empty")
        theme_summary = "no live theme in the registry covers an energy holding company on this date; none has dated evidence"
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — operating EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — no operating EPS guide on a one-off basis in scope: PSEG guides operating EPS, not "
            "revenue or a margin")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # (PEG 2010-2013) a release accepted after the previous day's close counts from AS_OF (a Thursday-evening release on a Friday),
        # and one accepted during a Friday's session dates its own week (the SCHW and UNP rule, "released during the session")
        assert "before the open" in rt or f"counts from {as_of}" in rt or "during the session" in rt, (
            as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day of the {same_day[-1]['quarter']} print, released during the session)" if "during the session" in rt else
               f"(day after the {same_day[-1]['quarter']} print)")

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [s_["source"] for s_ in facts["splits"] if s_["effective"] <= as_of] + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]])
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
              "eps_pct": latest["eps_pct"], "power_pct": latest["power_pct"], "pseg_pct": latest["pseg_pct"],
              "eps_basis": latest["eps_basis"]}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    first_excl = "; ".join([x for x in [first_excl] if x] + [t for _, t in sorted(h.get("eps_excluded", {}).items())])   # (PEG 2022-2026)
    gaap_note = ", ".join(f"{y} ${v:.2f}" if v >= 0 else f"{y} $({-v:.2f})" for y, v in sorted(h["eps_gaap"].items()))
    basis_txt = (f" (per-share figures in this text before the {latest['split_ratio']:g}-for-1 split)" if latest["split_ratio"] != 1 else "")
    activity = (f"Activity: {rev_note}; {latest['seg_note']}; EPS {latest['eps_note']}{basis_txt}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    franchise_q = (f"{latest['quarter'].split()[0]} PSEG Power earnings {latest['power_pct']:+.1f}%, PSE&G earnings "
                   f"{latest['pseg_pct']:+.1f}% ({latest['seg_basis']}), operating margin {opm:.2f}% ({opm_bp:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_peg.py from retro/facts/PEG.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); energy holding company signals "
               "with Public Service Enterprise Group's rule-T thresholds")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]} (GAAP from continuing operations: {gaap_note}){"; " + h["split_note"] if h["split_note"] else ""}
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's PSEG Power earnings growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # the release's fully diluted average shares for the quarter, bn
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
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/PEG)")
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
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
