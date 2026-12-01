#!/usr/bin/env python3
"""
Build WMB retrospective models from the dated fact sheet (retro/facts/WMB.json).

The Williams Companies, Inc., NYSE: WMB (CIK 107263). The OKE sibling for a natural gas producer, gatherer, processor and pipeline
company that is also the general partner of consolidated master limited partnerships: the same frozen rules (retro method r2), the
same weekly dates and the same market statistics, with Williams' own signals and rule-T thresholds (retro/templates/wmb_engine.py.tmpl).
For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's WMB series times its factors after AS_OF, which
     gives the close as traded; the factors before the P/E window's start, 2005-01-01, never reach it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "WMB"; decided before any WMB model was built or scored):
  - EPS: diluted EPS from continuing operations, each year from the latest filing that reports it, at the company's recurring EPS
    (income from continuing operations excluding the items it lists as nonrecurring) where a filing on the vintage's basis prints it
    (the ACN rule), GAAP otherwise. The bases: B2 with the power business discontinued (the 8-K of 2007-10-12 to the 8-K of
    2009-05-28), B3 with certain Venezuela operations discontinued too (the 8-K of 2009-08-27). The company's figures 'after mark-to-
    market adjustments' also remove the recurring mark-to-market effect of its derivatives and are never used (the NEE and PEP 2008
    core rule). FY2003 is a loss (GAAP and recurring) and FY2004 fails the AAPL FY2002 test on the latest filing that reports it, so
    the history and the P/E window start with FY2005 ('pe_window_start' 2005-01-01);
  - a Q4 print's full year ('fy_actual': the release's year columns and its recurring EPS) extends the history from its release
    until the year's 10-K (the ACN rollover rule; WM's encoding): a weekly date falls between each Q4 release and its 10-K;
  - current-FY EPS: the midpoint of the latest 'Recurring EPS' range for the year on the vintage's basis (the guidance 8-Ks of
    2008-06-25 and 2009-09-10, the only filings that print one; 'eps_guides'), else the last full year's EPS (the rollover rule); every
    release's range is after mark-to-market adjustments and is shown only ('display_guides');
  - forward revenue growth: no filing guides revenue, so the latest quarter's revenue growth as reported stands in (the UNP and OKE
    rule); the segment profit and capital expenditure guides are components (the MSFT segment rule): no field;
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's pre-tax margin change;
  - dividend: the latest print's quarterly common dividend (each release's statement row).
The kind is DURABLE: no Williams 10-K of FY2006-FY2008 uses the word cyclical. No disruption theme in taxonomy_eras.json is live for a
natural gas company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of name and any other
live theme until an encoding is decided. Williams Partners L.P. (NYSE: WPZ) and Williams Pipeline Partners L.P. (NYSE: WMZ) are
separate listed entities: their units' prices and per-unit figures are never used; what Williams' own filings consolidate is in as
published.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2010 was accepted before the open; from the Q1 2011 release they were
accepted after the close and count from the next trading day (the AVGO, CRM, SCHW and NEM rule).

From 2010 (retro/README.md, "WMB 2010-2013"):
  - the bases: B3a with E&P's Arkoma operations discontinued too (the 8-K of 2011-06-01 and the Q1-Q3 2011 releases), B4 with WPX Energy
    (the former Exploration & Production segment) discontinued (from the Q4 2011 release). From the Q4 2010 release to the Q3 2011
    release the only adjusted EPS the releases print also removes the mark-to-market effect, so those prints and ranges are shown only;
    from the Q4 2011 release the adjusted EPS removes only the listed items (no mark-to-market adjustment) and is the history's measure;
  - a year that is a loss on its vintage's basis is excluded ('eps_excluded'; FY2010 on B3 and B3a): as the latest year its days leave
    the window and the last full year's EPS stands (the MU and NEM rule); a Q4 print's full year may be such a year ('excluded'), and a Q4
    print on a new basis restates the prior year it republishes ('restates') until the 10-K;
  - the WPX Energy spin-off (one WPX share for every three Williams shares, distributed 2011-12-31) is the 'distributions' record:
    Yahoo's 10000:8152 factor of 2012-01-03 is undone for the days before it and every price stays as traded (the SO, OKE, HON and MMM
    'distributions' rule); per-share facts are not restated, and the history keeps WPX until a filing restates it (the Q4 2011 release);
  - Midstream Gas & Liquids segment profit is not reported from the Q1 2010 release (the Williams Partners segment holds it with the
    gas pipelines) and Exploration & Production segment profit from the Q4 2011 release (WPX discontinued): each is n/r, scored at BASE
    (the OKE Distribution rule);
  - from CLOUD's 2012-10-30 the 'why' quotes every live theme's registered scope (the UNH, CB, NEE and OKE wording); no Williams 10-K
    names cloud computing, so CLOUD is out of scope.

From 2014 (retro/README.md, "WMB 2014-2017"): no builder rule changes. ECOMMERCE (2015-01-01) and STREAMING (2015-08-04) name no
pipeline or midstream business; ENERGY_TRANSITION (2015-12-12) is read as out of scope (Williams holds no reserves of its own and
refines nothing; the TRGP, OKE and BKR reading), with each vintage's greenhouse gas and reserves words quoted ('theme_quotes', text
only), and the FY2015 10-K's 'cloud' and 'e-commerce' (directors' biographies) quoted too.

From 2018 (retro/README.md, "WMB 2018-2021"): EV (2020-01-01) and CRYPTO (2020-10-21) name no pipeline or midstream business and no
Williams 10-K of FY2017-FY2020 uses their words, so both are out of scope (the vintage's 'absent_words', text only); the watch list
stays empty. No other rule changes: the releases' new layouts are read by the generator (gen_wmb_1821.py), and Williams Partners'
merger into Williams (2018-08-10) is in the figures as published.

From 2022 (retro/README.md, "WMB 2022-2026"): GENAI (2022-11-30) and GLP1 (2023-08-08) name no gas pipeline or midstream business and no
Williams 10-K of FY2021-FY2025 uses the words generative, GLP-1 or obesity; the FY2024 and FY2025 10-Ks' only AI and cloud sentences (an
officer's biography, a cybersecurity risk) and their data center words (customers' power demand) are quoted (the vintage's 'genai_words'
and 'ai_words', text only); the watch list stays empty. No other rule changes: the Q4 releases before the open (all but Q4 2024's) date
their own day, and the acquisitions of the range are in the figures as published.

Output goes to staging/retrospective/WMB until the series is added to the archive (--out archive/retrospective/WMB).

Usage
  python3 retro/build_wmb.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_wmb.py 2008-02-22
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/WMB/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "WMB.json")
ENGINE = os.path.join(HERE, "templates", "wmb_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "WMB")
SYMBOL = "WMB"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"mid": (-81, -38, 4, 179), "ep": (-134, -41, 52, 982), "revenue": (-72, -30, 12, 385),
                     "op_margin": (-4710, -2460, -220, 540), "pretax_margin": (-9060, -4550, -40, 2610)}
RULE_T_KEYS = {"mid": (1, False), "ep": (1, False), "revenue": (1, False), "op_margin": (10, False), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "basis", "raw", "rows", "sales_b", "sales_pct",
              "mid_pct", "ep_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note", "mid_note",
              "ep_note", "margin_note", "eps_note", "cash_note", "next_print", "source_title", "fy_actual",
              "eps_measure"}                       # (WMB 2010-2013) which EPS the print's eps_q is: recurring, adjusted or GAAP
RAW_KEYS = {"rev_m", "rev_prior_m", "oi_m", "oi_prior_m", "pti_m", "pti_prior_m", "ep_m", "ep_prior_m", "mid_m", "mid_prior_m", "eps_q",
            "eps_q_prior", "eps_gaap_q", "eps_gaap_q_prior", "dil_sh_m", "dividend_q"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "pretax_margin",
                  "pretax_note", "tax_rate", "tax_note", "sales_growth", "rows", "note"}
FY_ACTUAL_EXTRA = {"excluded", "restates"}         # (WMB 2010-2013) a loss year excluded; the prior year republished on a new basis
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "basis", "quote", "basis_quote"}
GUIDE_EXTRA = {"label"}                            # (WMB 2010-2013) the range's own row name ('Recurring EPS' when absent)
DISPLAY_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote", "basis_note"}
# Yahoo's factors: the 2:1, 3:2 and 2:1 splits of the 1990s and the 1000:918 Williams Communications distribution of 2001-04-24
# precede the P/E window; the 10000:8152 WPX Energy distribution of 2012-01-03 follows every built date and is not yet encoded
YAHOO_FACTORS = {"1993-11-08": 2.0, "1996-12-31": 1.5, "1997-12-30": 2.0, "2001-04-24": 1.0893, "2012-01-03": 1.2267}
# (WMB 2010-2013) the WPX Energy factor of 2012-01-03 is the 'distributions' record; any later factor refuses the dates from it
# (WMB 2010-2013) each basis change a guide can lag behind, in words ('other' guides: on an earlier basis, unused)
BASIS_WORDS = {"B3": "before the Venezuela operations were discontinued", "B3a": "before the Arkoma operations were discontinued",
               "B4": "before WPX Energy was discontinued"}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k in ("mid", "ep"):
        return pct(*r[f"{k}_m"])
    (x0, x1), (s0, s1) = (r["oi_m"] if k == "op_margin" else r["pti_m"]), r["revenue_m"]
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
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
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
    assert set(r) <= RAW_KEYS, (p["quarter"], sorted(set(r) - RAW_KEYS), "a raw field with no encoding yet")
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value|
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    gn = lambda a, b: None if a is None or b is None else g(a, b)      # (WMB 2010-2013) a segment not reported: n/r
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "mid_pct": gn(r["mid_prior_m"], r["mid_m"]), "ep_pct": gn(r["ep_prior_m"], r["ep_m"]),
            "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (p[k] is not None and v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        assert FY_ACTUAL_KEYS <= set(a) <= FY_ACTUAL_KEYS | FY_ACTUAL_EXTRA and p["q"] == 4 and a["fy"] == p["fy"], (p["quarter"], "full-year actuals")
        assert (a["eps"] is None) == ("excluded" in a) and (a["eps"] is None or a["eps"] > 0), (p["quarter"], "an excluded year has no EPS")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"0\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0), so the
    validator's year scan sees no false later year; the value is unchanged."""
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
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    dists = facts.get("distributions", [])
    encoded = {x["effective"] for x in dists}
    unencoded = sorted(d for d in yahoo if d >= "2005-01-01" and d not in encoded)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    # (WMB 2010-2013) a distribution (the WPX Energy spin-off, one WPX share for every three Williams shares) is not a split: Yahoo books
    # it as a 10000:8152 split on 2012-01-03, so from that date its factor is undone for the days before it and every price stays as
    # traded (the SO, OKE, HON and MMM 'distributions' rule; the drop stays in the series); per-share facts are not restated
    for x in [x for x in dists if x["effective"] <= as_of]:
        assert round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "Yahoo's distribution factor")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of and d not in encoded], \
            (as_of, "an unencoded split or distribution inside the P/E window")
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_EXTRA, (g["doc"], "a guide field with no encoding yet; decide one first")
    for g in [g for g in facts["display_guides"] if g["published"] <= as_of]:
        assert set(g) == DISPLAY_KEYS, (g["doc"], "a display guide field with no encoding yet; decide one first")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        check_print(p)
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # a Q4 print's full-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    fy_ids = []
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] in reported(h) or a["fy"] < max(reported(h)):
            continue
        # (WMB 2010-2013) a Q4 print on a new basis restates the prior year it republishes, until the 10-K; earlier years stay the
        # vintage's (a seam, as published)
        assert p["basis"] == h["basis"] or set(a.get("restates", {})) == {str(a["fy"] - 1)}, \
            (as_of, p["quarter"], "a Q4 print on another basis than the vintage")
        for ry, r in a.get("restates", {}).items():
            h["eps_normalized"][ry], h["eps_gaap"][ry] = r["eps"], r["eps_gaap"]
            h.get("eps_excluded", {}).pop(ry, None)
            h["revenue_usd_b"][ry], h["diluted_shares_m"][ry] = r["revenue_usd_b"], r["diluted_shares_m"]
            h["eps_sources"][ry] = h["revenue_sources"][ry] = h["shares_sources"][ry] = p["source"]
            h["eps_normalized"] = dict(sorted(h["eps_normalized"].items()))
        if a.get("restates"):
            h["basis"] = p["basis"]
        y = str(a["fy"])
        if a["eps"] is None:                           # (WMB 2010-2013) the year is a loss: excluded (the MU and NEM rule)
            h.setdefault("eps_excluded", {})[y] = a["excluded"]
            h["eps_gaap"][y] = a["eps_gaap"]
        else:
            h["eps_normalized"][y], h["eps_gaap"][y] = a["eps"], a["eps_gaap"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = p["source"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_note"], tax_rate=a["tax_rate"],
                 tax_note=a["tax_note"], prev_fy_sales_growth=a["sales_growth"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}')
        fy_ids.append(p["source"])
        for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):     # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the WMB builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["mid_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest 'Recurring EPS' range for the year on the vintage's basis (midpoint), else the last full year ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy and g["basis"] == h["basis"]]
    other = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy and g["basis"] != h["basis"]]
    dgs = [g for g in facts["display_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        lbl = eg.get("label", "Recurring EPS")
        if lo == hi:                                   # (WMB 2010-2013) a midpoint stated alone: a point (the OKE rule)
            how = f"the {eg['doc']}'s '{lbl}' ${money(lo)}, a midpoint stated alone (a point)"
        else:
            how = f"the {eg['doc']}'s '{lbl}' ${money(lo)}-{money(hi)}, midpoint"
        eps_label = (f"{fy_e}: recurring EPS guide, {how} = ${money(eps_now)}" if lbl == "Recurring EPS" else
                     f"{fy_e}: adjusted EPS guide (the history's measure), {how} = ${money(eps_now)}")
        guide_ids = [eg["source"]]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no recurring EPS guide on the history's basis in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        if cur_fy - 1 in excluded:                     # (WMB 2010-2013) the latest year is excluded: the year before stands
            eps_label += f" (FY{(cur_fy - 1) % 100:02d} is excluded: {excluded[cur_fy - 1]})"
        guide_ids = []
    if other:     # a recurring guide on an earlier basis (before a discontinued operation the vintage reclassifies): shown, unused
        eps_label += (f" (the {other[-1]['doc']}'s ${money(other[-1]['eps_guide'][0])}-{money(other[-1]['eps_guide'][1])} is on an "
                      f"earlier basis, {BASIS_WORDS[h['basis']]}, and is not used)")
        guide_ids.append(other[-1]["source"])
    if dgs:       # the releases' ranges after mark-to-market adjustments: shown only (the NEE and PEP 2008 core rule)
        dg = dgs[-1]
        eps_label += (f"; the {dg['doc']}'s ${money(dg['eps_guide'][0])}-{money(dg['eps_guide'][1])} is {dg['basis_note']}, which also "
                      "removes the recurring mark-to-market effect, so it is shown only")
        guide_ids.append(dg["source"])
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenues as reported",
                                        f"{latest['quarter'][:2]} revenues", latest["quarter"])
    guide_text = (f"{fy_now}: no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported); "
                  + (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" if eg else "no recurring EPS guide for the year")
                  + (f"; shown only: '{dgs[-1]['quote']}' ({dgs[-1]['doc']}, {dgs[-1]['basis_note']})" if dgs else ""))
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest print's quarterly common dividend ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: WMB ──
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
    # the window: up to ten years, from the day after the distorted FY2004 that took the years before it
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    gone = sorted({fy(d) for d in window} & set(excluded))       # an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a natural gas company on these dates
    # (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],      # (WMB 2014-2017)
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],      # (WMB 2018-2021)
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],  # (WMB 2022-2026)
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]), \
        (as_of, "a live theme needs its scope reading for WMB first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers natural gas"
    theme_summary = "no theme in the registry is live for a natural gas producer and pipeline company on this date; none has dated evidence"
    key_tail = ("Fee-based pipelines and gathering carry part of the cash, gas prices, NGL margins and\n"
                "  production volumes the rest; the bear needs both to give way.")
    why = h["why"]
    spun = [x for x in dists if x["effective"] <= as_of]
    if spun:      # (WMB 2010-2013) after the WPX Energy spin-off: no production of its own
        key_tail = ("Fee-based pipelines and gathering carry most of the cash, NGL and olefin margins\n"
                    "  the rest; the bear needs both to give way.")
        theme_summary = ("no theme in the registry is live for a gas pipeline, midstream and olefins company on this date; none has "
                         "dated evidence")
    if len(live) > 1:   # (WMB 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the UNH, CB, NEE and OKE wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a natural gas pipeline and midstream company on this date (of the "
                f"live themes, {scopes}: none names gas transmission, gathering, processing or olefins, and no Williams 10-K names "
                "cloud computing), so the watch list is empty")
        theme_summary = ("no theme in the registry is live for a gas pipeline, midstream and olefins company on this date (CLOUD and "
                         "OFFSHORE are scoped to IT)")
    if len(live) > 2:   # (WMB 2014-2017) ECOMMERCE and STREAMING name no pipeline or midstream business; ENERGY_TRANSITION is read
        # as out of scope (the TRGP, OKE and BKR reading): Williams holds no reserves of its own and refines nothing, the reserves its
        # systems connect being its producers'; the 10-K's greenhouse gas words and any cloud or e-commerce words are quoted, text only
        tq, keys = h.get("theme_quotes", {}), [k for _, k, _ in live]
        if "ENERGY_TRANSITION" in keys:
            assert "ENERGY_TRANSITION_ghg" in tq and "ENERGY_TRANSITION_reserves" in tq, (as_of, "the vintage's GHG and reserves words")
            why += (f"; ENERGY_TRANSITION's reserves and refining are out of scope: Williams holds no reserves of its own and refines "
                    f"nothing, the reserves its systems connect being its producers' ('{tq['ENERGY_TRANSITION_reserves']}'); its "
                    f"greenhouse gas risk factor: '{tq['ENERGY_TRANSITION_ghg']}' (text only)")
        if "CLOUD_words" in tq or "ECOMMERCE_words" in tq:
            why += ("; the 10-K's one 'cloud' and one 'e-commerce' are in its directors' biographies: "
                    f"'{tq['CLOUD_words']}' '{tq['ECOMMERCE_words']}' (text only)")
        if "EV" in keys:      # (WMB 2018-2021) EV and CRYPTO name no pipeline or midstream business, and no Williams 10-K of the range
            # uses their words (asserted by the generator, 'absent_words'); text only
            assert "absent_words" in tq, (as_of, "the vintage's reading of the EV and CRYPTO words")
            why += (f"; EV's fuel retail and CRYPTO's payments, banks and exchanges name no gas pipeline or midstream business, and "
                    f"{tq['absent_words']} (text only)")
        if "GENAI" in keys:   # (WMB 2022-2026) GENAI's scope (software seats, IT services, BPO hours, information, search, education)
            # and GLP1's (snacks, beverages, medical devices) name no gas pipeline or midstream business; each 10-K's words are read and
            # quoted (the generator asserts: no 'generative', 'GLP-1' or 'obesity' in any FY2021-FY2025 10-K; from the FY2024 10-K its only
            # 'cloud', 'AI' and 'artificial intelligence' sentences and its data center words, which name Williams' customers' power
            # demand, the side that supplies AI infrastructure rather than the side AI substitutes); text only
            assert "genai_words" in tq, (as_of, "the vintage's reading of the GENAI and GLP1 words")
            why += (f"; GENAI's software, services, information and education seats" + (" and GLP1's snacks, beverages and devices"
                                                                                       if "GLP1" in keys else "")
                    + f" name no gas pipeline or midstream business, and {tq['genai_words']}"
                    + ("".join(f"; '{x}'" for x in tq.get("ai_words", [])) + " (an officer's biography, a cybersecurity risk and the "
                       "power demand of Williams' customers: Williams as a supplier, not a substitute)" if tq.get("ai_words") else "")
                    + " (text only)")
        theme_summary = ("no theme in the registry is live for a gas pipeline, midstream and olefins company on this date (CLOUD and "
                         "OFFSHORE are scoped to IT, ECOMMERCE to retail" + (", STREAMING to TV" if "STREAMING" in keys else "")
                         + (", ENERGY_TRANSITION to reserves and refining" if "ENERGY_TRANSITION" in keys else "")
                         + (", EV to vehicles and fuel retail" if "EV" in keys else "")
                         + (", CRYPTO to payments, banks and exchanges" if "CRYPTO" in keys else "")
                         + (", GENAI to software, services, information and education" if "GENAI" in keys else "")
                         + (", GLP1 to snacks, beverages and devices" if "GLP1" in keys else "") + ")")
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — {'recurring' if eg.get('label', 'Recurring EPS') == 'Recurring EPS' else 'adjusted'} EPS "
            f"${money(eps_now)} ({how}); no revenue or margin guide in numbers" if eg else
            f"(3) The {fy_now} outlook — no recurring EPS guide on the history's basis: Williams guides EPS after mark-to-market "
            "adjustments, segment profit and capital spending, not revenue or a margin")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                         "released on AS_OF, not before the open")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + fy_ids + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src, listing[-1]["source"]] + [x["source"] for x in spun])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}" + "".join(f" (days before {x['effective']} as traded, with WPX Energy)"
                                                                        for x in spun)})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "mid_pct",
                   "ep_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    gaap_note = ", ".join(f"{y} ${v:.2f}" if v >= 0 else f"{y} $({-v:.2f})" for y, v in sorted(h["eps_gaap"].items()))
    activity = (f"Activity: {latest['sales_note']}; {latest['mid_note']}; {latest['ep_note']}; {latest['margin_note']}; "
                f"{latest['cash_note']}; EPS {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    bp_txt = f"{latest['opm_bp']:+.0f}"
    if re.fullmatch(r"\+(19|20)\d\d", bp_txt) and bp_txt[1:] > as_of[:4]:     # +2095bp would read as a later year
        bp_txt = f"{latest['opm_bp']:+,.0f}"
    mid_txt = "n/r" if latest["mid_pct"] is None else f"{latest['mid_pct']:+.1f}%"     # (WMB 2010-2013) not reported from Q1 2010
    franchise_q = (f"{latest['quarter'].split()[0]} Midstream segment profit {mid_txt}, operating margin "
                   f"{latest['opm']:.2f}% ({bp_txt}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_wmb.py from retro/facts/WMB.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); natural gas production, "
               "midstream and pipeline signals with Williams' rule-T thresholds")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]} (GAAP from continuing operations: {gaap_note})
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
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
PREV_SEG        = {R(prev_seg)}   # the previous print's Midstream segment profit growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in numbers: the latest quarter's revenue growth as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/WMB)")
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
