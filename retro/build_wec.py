#!/usr/bin/env python3
"""
Build WEC retrospective models from the dated fact sheet (retro/facts/WEC.json).

Wisconsin Energy Corporation, NYSE: WEC (CIK 783325): the holding company of Wisconsin Electric Power Company and Wisconsin Gas LLC
(both doing business as We Energies), Edison Sault Electric and We Power (the Power the Future generating units, leased to Wisconsin
Electric). Its consolidated figures and per-share data are read; the subsidiaries' own securities are never priced. The AEP sibling
(the EIX builder for a utility holding company with ETR's Q4 extension): the same frozen rules (retro method r2), the same weekly dates
and the same market statistics, with WEC's own signals and rule-T thresholds (retro/templates/wec_engine.py.tmpl). For each as-of date
the builder
  1. selects only the history vintage, prints, MWh tables, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's WEC close is adjusted for the 2-for-1 split of
     2011-03-02, so the builder multiplies by the splits after AS_OF: the price as traded; from 2011-03-02 the split is the 'splits'
     record of the 8-K of 2011-01-21 (WEC 2010-2013), build_unp's shared on_basis restating every per-share fact published before it,
     the EPS guides and the GAAP figures shown beside the history too; the builder refuses a date within ten years after any other
     factor until it is encoded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "WEC"; decided before any WEC model was built or scored):
  - EPS: diluted EPS (from continuing operations where the filing reports it), each year from the latest filing that reports it, at
    the company's adjusted EPS from continuing operations for 2004-2006 (excluding the listed one-offs each Q4 release names: the ACN
    rule); no year meets the one-off tests, so the history and the P/E window run the full ten years;
  - a Q4 release comes weeks before its 10-K, so a Q4 print carries its year's EPS, revenue and shares ('fy_actual') from its release
    until the 10-K vintage (the ETR, WM, HON, UPS and AEP rule);
  - current-FY EPS: the midpoint of the latest EPS range for the year ('eps_guides': the 8-Ks and releases), else the last full year's
    EPS (the rollover rule);
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth stands in (the UNP, OKE, WMB, EIX and AEP
    rule), from the release's own income statement;
  - guided margin step: none (no margin guide); the signals are electric MWh sales (the 10-Q's electric utility table, or for a Q4
    the 10-K's year less the nine months, from its own date: n/r before), revenue, the operating and pre-tax margin changes and EPS;
  - dividend: the latest release's dividends per share for the quarter, x4, else the vintage's year (the 10-K's selected data).
The kind is DURABLE: the FY2006-FY2008 10-Ks' one use of 'cyclical' is a risk to real estate investments. No disruption theme in
taxonomy_eras.json is live for a utility in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of
name, a split or distribution and any other live theme until an encoding is decided.
(WEC 2010-2013, retro/README.md "WEC 2010-2013") The FY2009-FY2012 vintages carry each year's own publication date ('eps_published',
'shares_published') for the split; the Item 7.01 investor presentations' consolidated ranges are EPS guides like the releases' and the
text 8-Ks'; a dividend an 8-K declares ('declared') is the rate in force from its date, before the 10-K's year that follows it; CLOUD,
live from 2012-10-30, is read as out of scope (scoped to on-premise IT; the vintage's 10-K contains neither 'cloud' nor 'offshore').
(WEC 2014-2017, retro/README.md "WEC 2014-2017") A Q4 print may restate the year before it ('fy_actual.restates': the Q4 2016 release's
2015 excluding only the acquisition costs); a guide whose stated basis leaves out a business the company owns gives no field from the
filing that makes it so ('guide_basis_ends': the stand-alone FY2015 range from the Integrys close); the name WEC Energy Group, Inc. applies
from its 8-K until a vintage carries it ('company_names', the D and SPGI encoding); the pending Integrys acquisition is text until its
close ('pending_deals', the D encoding); ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, are read on the vintage's own 10-K
('theme_reads', the D, AEP and ETR encoding), all out of scope; a vintage may carry its own key-trigger text ('key_tail').
(WEC 2018-2021, retro/README.md "WEC 2018-2021") EV (2020-01-01) and CRYPTO (2020-10-21) are read on the vintage's own 10-K like the
2015 themes, all out of scope; from the FY2018 10-K the vintage's cloud words are quoted in its CLOUD reading ('cloud_words' counts them).
(WEC 2022-2026, retro/README.md "WEC 2022-2026") The FY2021-FY2025 10-Ks reserve Item 6, so each vintage holds its income statement's three
years and carries the rest ('statement_years', 'carried_from'); a guide may state its own basis ('basis': the adjusted ranges for 2023-2025
beside the GAAP ones, the ACN rule); GENAI (2022-11-30) and GLP1 (2023-08-08) are read on the vintage's own 10-K, and a vintage may read
OFFSHORE on its own words, all out of scope.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open, none on a Friday.

Output goes to staging/retrospective/WEC until the series is added to the archive (--out archive/retrospective/WEC).

Usage
  python3 retro/build_wec.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_wec.py 2008-02-06
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/WEC/<AS_OF>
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "WEC.json")
ENGINE = os.path.join(HERE, "templates", "wec_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "WEC")
SYMBOL = "WEC"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"mwh": (-7, -3, 1, 8), "revenue": (-27, -9, 10, 48), "op_margin": (-1620, -770, 80, 410),
                     "ptm": (-1210, -580, 60, 230), "eps": (-72, -29, 14, 206)}
RULE_T_KEYS = {"mwh": (1, False), "revenue": (1, False), "op_margin": (10, False), "ptm": (10, False), "eps": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "sales_note", "eps_note",
              "next_print", "source_title", "mwh", "fy_actual"}
RAW_KEYS = {"rev_m", "rev_prior_m", "oi_m", "oi_prior_m", "pti_m", "pti_prior_m", "eps_q", "eps_q_prior", "eps_gaap_q",
            "eps_gaap_q_prior", "dil_sh_m", "dps_q"}
MWH_KEYS = {"published", "source", "mwh_k", "mwh_prior_k", "mwh_pct", "note", "rows"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "sales_growth", "normalization_note"}
FYA_OPTIONAL = {"restates"}         # (WEC 2014-2017) the year before, restated by the Q4 release ({year: {eps_normalized, note}})
# (WEC 2014-2017) the live themes a vintage reads on its own 10-K's words ('theme_reads'), all out of scope for WEC on these dates
READ_THEMES = {"CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"}
READ_THEMES |= {"EV", "CRYPTO"}     # (WEC 2018-2021) EV (2020-01-01) and CRYPTO (2020-10-21), read on the vintage's own 10-K too
READ_THEMES |= {"GENAI", "GLP1"}    # (WEC 2022-2026) GENAI (2022-11-30) and GLP1 (2023-08-08), read on the vintage's own 10-K too
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote"}
GUIDE_OPTIONAL = {"basis"}          # (WEC 2022-2026) a range's own basis (the adjusted ranges beside a GAAP one: the ACN rule)


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars or thousands of MWh; EPS in dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k in ("op_margin", "ptm"):
        (x0, x1), (s0, s1) = r["oi_m" if k == "op_margin" else "pti_m"], r["revenue_m"]
        return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)
    return pct(*r[{"mwh": "mwh_k", "revenue": "revenue_m", "eps": "eps"}[k]])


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
    m = p["mwh"]
    assert set(m) == MWH_KEYS and m["published"] >= p["published"], (p["quarter"], "the MWh table's fields and date")
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]), "opm": mg(r["oi_m"], r["rev_m"]),
            "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]),
            "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": g1(r["eps_q_prior"], r["eps_q"]),
            "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert m["mwh_pct"] == g1(m["mwh_prior_k"], m["mwh_k"]), (p["quarter"], "mwh_pct")
    if "fy_actual" in p:
        assert p["q"] == 4 and set(p["fy_actual"]) - FYA_OPTIONAL == FYA_KEYS and p["fy_actual"]["fy"] == p["fy"], (p["quarter"], "fy_actual")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"0\.(19|20)\d\d", t) else t


def dec_lit(x):
    """repr(x), with a digit separator where four decimals would read as a calendar year (4.2043 is written 4.204_3; WEC 2010-2013),
    so the validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"-?\d+\.(19|20)\d\d", t) else t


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
    # (WEC 2010-2013) a split record must sit on a split date of the price data with its ratio, and every factor of the price data inside
    # the P/E window on or before AS_OF needs one (the 1992 3-for-2 precedes every window): the 2-for-1 split of 2011-03-02, the
    # 'splits' record of the 8-K of 2011-01-21 (the ETR and NEE encoding: build_unp's shared on_basis restates the per-share facts
    # published before it); the splits after AS_OF put the window on the AS_OF share basis, the price as traded
    assert all(x["effective"] in yahoo and yahoo[x["effective"]] == x["ratio"] for x in facts.get("splits", []) if x["effective"] <= as_of), \
        (as_of, "a split's effective date and ratio must match the price data")
    unencoded = [d for d in yahoo if minus_years(as_of, 10) < d <= as_of and d not in {x["effective"] for x in facts.get("splits", [])}]
    if unencoded:
        sys.exit(f"{as_of}: Yahoo's factor of {min(unencoded)} needs its encoding first")
    assert not [x for x in facts.get("distributions", []) if min(x.get("published", "9"), x.get("effective", "9")) <= as_of], \
        (as_of, "a distribution needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the splits after AS_OF: as traded
    facts = copy.deepcopy(facts)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:      # a print must match its raw figures (before any restatement)
        check_print(p)
    splits_in = [x for x in facts.get("splits", []) if x["effective"] <= as_of]
    ratio = lambda pub: math.prod(x["ratio"] for x in splits_in if pub < x["effective"])
    split_text = "; ".join(f"the {x['ratio']}-for-1 split effective {x['effective']} ({x['source']})" for x in splits_in)
    basis_note = lambda pub: (f" (per-share figures in this text as published, before {split_text}; the model's per-share values are "
                              "restated)") if ratio(pub) != 1 else ""
    if splits_in:
        facts, _ = on_basis(facts, as_of)              # eps, shares, dividends, prints and fy_actual on the AS_OF share basis
        for v in facts["history_vintages"]:            # the GAAP figures shown beside them, each year by its own publication date
            v["eps_gaap"] = {y: e / ratio(v.get("eps_published", {}).get(y, v["published"])) for y, e in v["eps_gaap"].items()}
        for p in facts["prints"]:
            if "fy_actual" in p:
                p["fy_actual"]["eps_gaap"] /= ratio(p["published"])
        for g in facts["eps_guides"]:                  # the EPS ranges (on_basis knows 'guides' only)
            r_ = ratio(g["published"])
            if r_ != 1:
                g["eps_guide"] = [e / r_ for e in g["eps_guide"]]
                g["quote"] += basis_note(g["published"])
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) - GUIDE_OPTIONAL == GUIDE_KEYS and 0 < g["eps_guide"][0] <= g["eps_guide"][1], (g["doc"], "a guide field with no encoding yet")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    # (WEC 2014-2017) a name changed since the vintage applies from its publication until a vintage carries it (the D and SPGI encoding)
    renames = [n for n in facts["company_names"] if n["published"] <= as_of]
    assert all(set(n) == {"published", "name", "source", "note"} for n in renames), "a company name field with no encoding yet"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    h = copy.deepcopy(vintages[-1])
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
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
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], y: a["eps_normalized"]}),
                     eps_gaap=keep({**h["eps_gaap"], y: a["eps_gaap"]}),
                     revenue_usd_b=keep({**h["revenue_usd_b"], y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}', prev_fy_sales_growth=a["sales_growth"],
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            # (WEC 2014-2017) the year before, restated by the same release (the Q4 2016 release's 2015 excluding only acquisition costs)
            for ry, rr in a.get("restates", {}).items():
                assert ry in h["eps_normalized"] and set(rr) == {"eps_normalized", "note"}, (as_of, p["quarter"], "a restatement")
                h["eps_normalized"] = {**h["eps_normalized"], ry: rr["eps_normalized"]}
                h["normalization"] = f'{h["normalization"]}; {rr["note"]}'
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the WEC builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    pv = public[i - 1]
    assert pv["mwh"]["published"] <= as_of, (as_of, pv["quarter"], "the previous print's MWh table is not public yet")
    prev_seg = (pv["mwh"]["mwh_pct"], pv["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── the latest print: the release's income statement; the quarter's electric MWh from the 10-Q (or 10-K) once public ──
    sales_b, sales_pct, opm, opm_bp, ptm, ptm_bp = (latest[k] for k in ("sales_b", "sales_pct", "opm", "opm_bp", "ptm", "ptm_bp"))
    mw = latest["mwh"]
    mw_public = mw["published"] <= as_of
    mwh_pct = mw["mwh_pct"] if mw_public else None
    mwh_note = (f"{mw['note']}, public {mw['published']}" if mw_public else
                "electric MWh sales n/r: the release gives no total and the quarter's 10-Q (or for a Q4 the 10-K) is not public yet")

    # ── current-FY EPS: the latest EPS range for the year (midpoint), else the last full year's EPS ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # (WEC 2014-2017) a guide whose stated basis leaves out a business the company owns gives no field from the filing that makes it
    # so (the stand-alone FY2015 range from the Integrys close; the D 2008 basis rule); the last full year's EPS stands
    ends = [b for b in facts.get("guide_basis_ends", []) if b["published"] <= as_of and b["fy"] == cur_fy]
    shown = []
    if ends:
        assert all(set(b) == {"fy", "published", "source", "note"} for b in ends), "a guide basis field with no encoding yet"
        shown = [g for g in egs if g["published"] < ends[-1]["published"]]
        egs = [g for g in egs if g["published"] >= ends[-1]["published"]]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = f"the {eg['doc']}'s EPS range ${money(lo)}-{money(hi)}, midpoint"
        eps_label = f"{fy_e}: EPS guide, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no EPS guide for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        guide_ids = []
        if shown:
            eps_label = (f"{fy_e}: the {shown[-1]['doc']}'s range ${money(shown[-1]['eps_guide'][0])}-{money(shown[-1]['eps_guide'][1])} "
                         f"gives no field from {ends[-1]['published']} ({ends[-1]['source']}), FY{last_fy % 100:02d}'s ${money(eps_now)} "
                         "stands")
            guide_ids = [shown[-1]["source"], ends[-1]["source"]]
    fwd = [sales_pct] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide, {latest['quarter']} revenue growth "
                                        + "(the release's income statement)",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); "
                  + (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}' ({eg.get('basis', facts['eps_guide_basis'])})" if eg else
                     f"no EPS range for the year gives a field: the {shown[-1]['doc']}'s '{shown[-1]['quote']}' is display only, as "
                     f"{ends[-1]['note']} ({ends[-1]['source']})" if shown else
                     "no EPS guide for the year in any filing public on this date"))
    margin_guided = False
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest release's quarterly dividend, else the vintage's year ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    # (WEC 2010-2013) an 8-K's declared rate published after the vintage's fiscal year ends is the rate in force, not the vintage's
    # year (the 8-K of 2011-01-21's $0.52 before the FY2010 10-K's $1.60 for 2010)
    if not [d for d in facts["dividends"] if d.get("declared") and f"{max(reported(h))}-12-31" < d["published"] <= as_of]:
        divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    dpub, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    dividend_note += basis_note(dpub)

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

    # ── era-dependent text: no disruption theme in the registry is live for a utility on these dates ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (WEC 2010-2013) CLOUD, live from 2012-10-30, is scoped to on-premise IT: out of scope for an electric and gas utility, and the
    # vintage's 10-K contains neither 'cloud' nor 'offshore' (asserted by the generator: 'cloud_words'); a later theme needs its reading
    # (WEC 2014-2017) ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are read on the vintage's own
    # 10-K ('theme_reads', asserted by the generator: no e-commerce or streaming words, no reserves, mine or refinery of its own)
    later = [k for _, k, _ in live if k not in ("OFFSHORE", "CLOUD")]
    assert [k for _, k, _ in live][:2] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"]) and set(later) <= READ_THEMES, \
        (as_of, "a live theme needs its scope reading for WEC first", live)
    # (WEC 2018-2021) from the FY2018 10-K the vintage's cloud words (an accounting standard's title, the company's own hosted service
    # contracts) are read in its 'theme_reads' instead
    assert len(live) == 1 or h.get("cloud_words") == 0 or "CLOUD" in h.get("theme_reads", {}), \
        (as_of, "CLOUD is live: the vintage's 10-K words must be read first")
    assert not later or set(k for _, k, _ in live if k != "OFFSHORE") <= set(h.get("theme_reads", {})), \
        (as_of, "the vintage needs its own reading of every live theme")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers utilities"
    theme_summary = "no theme in the registry is live for an electric and gas utility holding company on this date; none has dated evidence"
    if len(live) > 1:
        theme_summary = ("no live theme in the registry covers an electric and gas utility holding company on this date; none has dated "
                         "evidence")
    key_tail = h.get("key_tail", "the utility energy segment carries nearly all of the revenues and earnings;\n"
                                 "  We Power's leases the rest; the bear needs the regulated utilities to give way.")
    why = h["why"] + (f"; no disruption theme in the registry is live for a utility on this date (OFFSHORE is scoped to "
                      f"'{live[0][2]}'), so the watch list is empty" if len(live) == 1 else
                      "; no live disruption theme's scope names an electric and gas utility ("
                      + "; ".join(f"{k} (live from {d}) is scoped to '{sc}'" for d, k, sc in live)
                      + f"), and the {h['fy_label']} vintage's 10-K contains neither 'cloud' nor 'offshore', so the watch list is empty")
    if later:          # (WEC 2014-2017) every live theme with its registered scope and the vintage's own reading of its 10-K's words
        reads = h["theme_reads"]
        # (WEC 2022-2026) a vintage may read OFFSHORE on its own 10-K's words too (the FY2022 10-K's one 'offshore' is gas supply pipelines)
        off_text = (f"OFFSHORE (live from {live[0][0]}): {reads['OFFSHORE']}" if "OFFSHORE" in reads else
                    f"OFFSHORE (live from {live[0][0]}) is scoped to '{live[0][2]}', and the {h['fy_label']} vintage's 10-K contains no 'offshore'")
        why = h["why"] + ("; no live disruption theme's scope names an electric and gas utility (" + off_text + "; read on "
                          "that 10-K: " + "; ".join(f"{k} (live from {d}): {reads[k]}" for d, k, _ in live if k != "OFFSHORE")
                          + "), so the watch list is empty")
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — no EPS guide for the year in any filing public on this date: Wisconsin Energy guides EPS, not "
            "revenue or a margin")
    if shown and not eg:     # (WEC 2014-2017) the stand-alone FY2015 range after the Integrys close
        cat3 = (f"(3) The {fy_now} outlook — the {shown[-1]['doc']}'s stand-alone range gives no field once Integrys is the company's; "
                "WEC Energy Group guides EPS, not revenue or a margin")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    name_ids = []
    if renames and renames[-1]["published"] > h["published"]:     # (WEC 2014-2017) the new name before a vintage carries it
        company, name_ids = renames[-1]["name"], [renames[-1]["source"]]
    deal_text, deal_ids = "", []
    # (WEC 2014-2017) the Integrys acquisition: text while pending ('pending_deals'); its close ('deal_closings') until a vintage has it
    for d_ in [d_ for d_ in facts.get("pending_deals", []) if d_["published"] <= as_of]:
        assert set(d_) == {"published", "source", "note"}, "a pending deal field with no encoding yet"
        closes = [c for c in facts.get("deal_closings", []) if c["deal"] == d_["source"] and c["published"] <= as_of]
        assert all(set(c) == {"published", "source", "deal", "note"} for c in closes), "a deal closing field with no encoding yet"
        if not closes:
            deal_text, deal_ids = f"; {d_['note']}", [d_["source"]]
        elif h["published"] < closes[-1]["published"]:
            deal_text, deal_ids = f"; {closes[-1]['note']}", [closes[-1]["source"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [pv["source"], pv["mwh"]["source"]] + ([mw["source"]] if mw_public else [])
           + guide_ids + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]] + name_ids + deal_ids)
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
              "eps_pct": latest["eps_pct"], "ptm": ptm, "ptm_bp": ptm_bp, "mwh_pct": mwh_pct}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    gaap_note = ", ".join(f"{y} ${v:.2f}" if v >= 0 else f"{y} $({-v:.2f})" for y, v in sorted(h["eps_gaap"].items()))
    rw = latest["raw"]
    activity = (f"Activity: {latest['sales_note']}; {mwh_note}; EPS {latest['eps_note']}{basis_note(latest['published'])}{deal_text}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    franchise_q = (f"{latest['quarter'].split()[0]} electric MWh sales " + (f"{mwh_pct:+.1f}%" if mwh_pct is not None else "n/r")
                   + f", operating margin {opm:.2f}% ({opm_bp:+.0f}bp), pre-tax margin {ptm:.2f}% ({ptm_bp:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_wec.py from retro/facts/WEC.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); electric and gas utility signals "
               "with Wisconsin Energy's rule-T thresholds")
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
REVENUE_HIST  = {"{" + ", ".join(f"{y}: {dec_lit(round(v, 6))}" for y, v in rev.items()) + "}"}   # total revenues, USD bn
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
PREV_SEG        = {R(prev_seg)}   # the previous print's electric MWh sales growth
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
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/WEC)")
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
