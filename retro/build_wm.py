#!/usr/bin/env python3
"""
Build WM retrospective models from the dated fact sheet (retro/facts/WM.json).

Waste Management, Inc., NYSE: WMI to the Q3 2009 release, then NYSE: WM (CIK 823768). The OKE sibling for a solid waste company:
the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with Waste Management's own signals
and rule-T thresholds (retro/templates/wm_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides, the margin guide and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's WM series has no split or other factor, so its
     close is the close as traded; the builder asserts it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "WM"; decided before any WM model was built or scored):
  - EPS: diluted EPS before accounting changes, each year from the latest filing that reports it, at the company's figure excluding
    only one-offs where a filing on the same basis prints the year ('Net income and Diluted EPS, as adjusted': FY2006 $1.81, FY2007
    $2.07, FY2008 $2.22; the ACN rule), GAAP otherwise (2001-2005). 1997-2000 are losses, so the history and the P/E window start
    with FY2001 ('pe_window_start' 2001-01-01; the MU FY2003 rule);
  - a Q4 print's full year ('fy_actual': the release's annual statements and its adjusted EPS) extends the history from its release
    until the year's 10-K (the ACN rollover rule; NEM's 'fy_actual' encoding): a weekly date falls between each Q4 release and its
    10-K (2008-02-14, 2009-02-13);
  - current-FY EPS: the midpoint of the latest full-year projection of adjusted earnings per diluted share (the releases), else the
    last full year's EPS (the rollover rule: FY2009 has no numeric guide until the Q2 2009 release);
  - forward revenue growth: no filing guides revenue in numbers (the yield and volume outlooks are components of internal revenue
    growth: the MSFT segment rule, no field), so the latest quarter's revenue growth as reported stands in (the UNP rule);
  - guided margin step: the FY2008 outlook's 'approximately 18%' income from operations as a percent of revenue (a level; 'guides'),
    stepped from FY07's operating margin as reported; no other year has a numeric margin guide;
  - dividend: the latest quarterly rate a filing states (the Q4 2007 release's 2008 dividend, else the vintage's).
The kind is DURABLE: no WM 10-K of FY2006-FY2008 calls its business cyclical. No disruption theme in taxonomy_eras.json is live for a
solid waste company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, and any other live theme, until
an encoding is decided. The preliminary results 8-Ks of 2008-07-14 and 2008-10-14 are no print (no statements; the UNH 2012
preliminary 8-K rule).

From 2010 (retro/README.md, "WM 2010-2013"; decided before any 2010-2013 model was built or scored):
  - four more vintages (the FY2009-FY2012 10-Ks), each the ten fiscal years to the latest one (FY2001 and the FY2000 note leave with
    the FY2011 10-K); FY2009-FY2012 at the company's 'as adjusted' figures from each Q4 release ($2.00, $2.09, $2.14, $2.08);
  - the yield signal stays on total company revenues: from the Q4 2009 release the revenue table prints the collection and disposal
    yield only as a percent of its related business, so the print carries the line's amount ('cd_yield_m') and the signal is that
    amount over the year-ago quarter's operating revenues, rounded half up to 0.1 point (the builder re-derives it);
  - the Q3 2010 release's fourth-quarter EPS range is a quarter guide ('quarter_guide_note', text only); the FY2010 range stands;
  - from CLOUD's 2012-10-30 the 'why' quotes every live theme's registered scope (the OKE, UNH, CB and NEE wording): none names solid
    waste, and no WM 10-K of FY2009-FY2012 names cloud computing (the generator asserts it).

From 2014 (retro/README.md, "WM 2014-2017"; decided before any 2014-2017 model was built or scored):
  - four more vintages (the FY2013-FY2016 10-Ks); FY2013-FY2016 at the company's 'Adjusted net income and diluted EPS' from each Q4
    release ($2.15, $2.48, $2.61, $2.91); the business line drops Wheelabrator and Puerto Rico from the FY2014 10-K;
  - in Q1-Q4 2015 the releases' total company column leaves the divested businesses out of its base ('*' for their percentage), so the
    print carries that base ('yield_base_m', the year-ago revenues less 'divested_m') and the yield is derived on it, like the volume;
  - a full-year EPS figure stated alone (the Q3 2014 release's $2.41) is a point guide (lo = hi); guide words and bounds (the Q1 2014,
    Q3 2015 and Q3 2016 releases) are text only ('guide_words_note');
  - from ECOMMERCE's and STREAMING's live dates the 'why' quotes their scopes too; from ENERGY_TRANSITION's 2015-12-12 the theme is on
    the watch list, text only, on each 10-K's words on the interests in oil and gas producing properties and its greenhouse gas risk
    factor (the NEE rule; 'reserves_quote', 'ghg_quote'); no factor pair.

From 2018 (retro/README.md, "WM 2018-2021"; decided before any 2018-2021 model was built or scored):
  - four more vintages (the FY2017-FY2020 10-Ks; the FY2020 10-K's 2018-2020 from its statements); FY2017-FY2020 at the company's
    adjusted figures from each Q4 release ($3.22, $4.20, $4.40, $4.03); the Q4 2020 print's full year is read on 2021-02-19;
  - from the Q2 2018 release the revenue table's total company base is the year-ago revenues less divestitures on every quarter
    ('yield_base_m'); the Q1 2018 release prints the yield only as a percentage of its related business, so the print carries that
    headline and, from the Q1 2018 10-Q's date, the 10-Q's amount on its own base ('yield_later', the PEP and LLY later-figure rule);
  - from the Q2 2020 release the outlooks give total revenue growth for the year in numbers ('guides' with 'rev_growth_guide'): the
    latest range for the current year is BASE's forward revenue growth (method r2's revenue guide); FY2020 and FY2021 have no EPS guide,
    so the last full year's EPS stands; the Q1 2020 suspension and the display-only outlooks are text ('guide_words_note');
  - ENERGY_TRANSITION stays on the watch list on the FY2017 10-K's interests in oil and gas producing properties; from the FY2018 10-K
    (which names only the 2017 sale) it is out of scope, the holder of no reserves (the TRGP and OKE reading), the greenhouse gas risk
    factor quoted; EV (2020-01-01) and CRYPTO (2020-10-21) are out of scope, the 10-Ks' own cloud, e-commerce and electric vehicle words
    quoted ('cloud_words', 'ecommerce_words', 'ev_quote'; text only).

From 2022 (retro/README.md, "WM 2022-2026"; decided before any 2022-2026 model was built or scored):
  - five more vintages (the FY2021-FY2025 10-Ks, each reserving Item 6, so each takes its three statement years and earlier years
    from the latest earlier vintage); FY2021-FY2025 at the company's adjusted figures from each Q4 release ($4.84, $5.59, $6.19,
    $7.23, $7.50); the Q4 2021, Q4 2022, Q4 2024 and Q4 2025 prints' full years extend the history until their 10-Ks;
  - no EPS guide in any filing, so the last full year's adjusted EPS stands on every date (the rollover rule);
  - the revenue guides: growth ranges or a figure stated alone (a point), and from the 2025 outlook dollar ranges read as growth on
    the last full year's operating revenues ('rev_guide_usd_b', 'rev_base_usd_b'; the builder re-derives the growth and checks the
    base against the history public on AS_OF);
  - the releases come after the close from Q1 2023 and count from the next trading day (the AVGO, CRM, SCHW and NEM rule);
  - GENAI (2022-11-30) and GLP1 (2023-08-08) are out of scope for a solid waste company, the 10-Ks' own artificial intelligence words
    quoted ('ai_words', text only); ENERGY_TRANSITION stays out of scope, the FY2021-FY2022 10-Ks' oil and gas customer words quoted
    ('og_customers_quote', text only).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open.

Output goes to staging/retrospective/WM until the series is added to the archive (--out archive/retrospective/WM).

Usage
  python3 retro/build_wm.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_wm.py 2008-02-14
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/WM/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "WM.json")
ENGINE = os.path.join(HERE, "templates", "wm_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "WM")
SYMBOL = "WM"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"yield": (0.2, 0.6, 1.1, 3.6), "volume": (-2.8, -1.6, -0.4, 3.0), "revenue": (-23, -9, 4, 9),
                     "op_margin": (-2710, -1280, 140, 540), "pretax_margin": (-2650, -1260, 130, 440)}
RULE_T_KEYS = {"yield": (0.1, False), "volume": (0.1, False), "revenue": (1, False), "op_margin": (10, False),
               "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "yield_pct", "vol_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note",
              "yield_note", "vol_note", "margin_note", "eps_note", "cash_note", "next_print", "source_title", "fy_actual",
              "quarter_guide_note", "guide_words_note", "yield_later"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "quote"}
GUIDE_KEYS_NOTE = GUIDE_KEYS | {"eps_guide_note"}
MARGIN_GUIDE_KEYS = {"fy", "published", "source", "doc", "op_margin_guide", "quote", "note"}
REV_GUIDE_KEYS = {"fy", "published", "source", "doc", "rev_growth_guide", "quote", "note"}      # (WM 2018-2021)
REV_GUIDE_USD_KEYS = REV_GUIDE_KEYS | {"rev_guide_usd_b", "rev_base_usd_b"}                       # (WM 2022-2026) a dollar range
YIELD_LATER_KEYS = {"published", "source", "cd_yield_m", "yield_base_m", "divested_m", "yield_pct", "rows", "yield_note"}


def _rg_range(rg):
    """A revenue growth guide's words: a range ('+5.8% to +6.2%'), a point (WM 2022-2026: '+10%'), and a dollar range with its base."""
    lo, hi = rg["rev_growth_guide"]
    txt = f"{lo:+g}% to {hi:+g}%" if lo != hi else f"{lo:+g}%"
    if "rev_guide_usd_b" in rg:
        a, b = rg["rev_guide_usd_b"]
        txt += (f" (${a:g}B" + (f"-{b:g}B" if a != b else "") + f" on the last full year's ${rg['rev_base_usd_b']:g}B)")
    return txt


def fiscal_year_end(n):
    """Waste Management's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars; the yield and volume as published)."""
    if k in ("yield", "volume"):
        return r["pct"]
    if k == "revenue":
        a, b = r["revenue_m"]
        return round((b / a - 1) * 100 + 0.0, 2)
    (x0, x1), (s0, s1) = (r["oi_m"] if k == "op_margin" else r["pti_m"]), r["revenue_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp (to 0.1 point for the yield and volume,
    which the company publishes to one decimal)."""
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
        r = lambda x: round(math.floor(round(x / unit, 9) + 0.5) * unit, 6)
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "yield_pct": r["yield_pct"], "vol_pct": r["vol_pct"],
            "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    if r.get("yield_related_only"):  # (WM 2018-2021) a release printing the yield only on its related business (Q1 2018)
        assert "cd_yield_m" not in r and r["yield_pct"] == r["cd_yield_related_pct"] and p.get("yield_later"), p["quarter"]
        y = p["yield_later"]
        assert set(y) == YIELD_LATER_KEYS and y["published"] > p["published"], (p["quarter"], "the later yield's encoding")
        assert y["yield_base_m"] == r["rev_prior_m"] - y["divested_m"], (p["quarter"], "the later yield's base")
        assert y["yield_pct"] == math.floor(round(y["cd_yield_m"] / y["yield_base_m"] * 1000, 9) + 0.5) / 10, p["quarter"]
    elif "cd_yield_m" in r:        # (WM 2010-2013) the collection and disposal yield over the year-ago quarter's total revenues
        # (WM 2014-2017) over the release's own total company base where it leaves the divested businesses out ('yield_base_m')
        base = r.get("yield_base_m", r["rev_prior_m"])
        if "yield_base_m" in r:
            assert base == r["rev_prior_m"] - r["divested_m"], (p["quarter"], "the yield base is the year-ago revenues less divestitures")
        want["yield_pct"] = math.floor(round(r["cd_yield_m"] / base * 1000, 9) + 0.5) / 10
    for k, v in want.items():
        assert p[k] == v or (v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        assert p["q"] == 4 and a["fy"] == p["fy"] and a["eps"] > 0, (p["quarter"], "full-year actuals belong to a Q4 print")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits"), "Yahoo's WM series has a split or factor: encode it first"
    px = raw                                            # no factor: Yahoo's close is the close as traded
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert set(g) in (GUIDE_KEYS, GUIDE_KEYS_NOTE), (g["doc"], "a guide field with no encoding yet; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) in (MARGIN_GUIDE_KEYS, REV_GUIDE_KEYS, REV_GUIDE_USD_KEYS), (g["doc"], "a non-EPS guide field with no encoding yet; "
                                                                                 "decide one first")
        if "rev_guide_usd_b" in g:    # (WM 2022-2026) a dollar range read as growth on the last full year's revenues: re-derived
            assert g["rev_growth_guide"] == [round((x / g["rev_base_usd_b"] - 1) * 100, 2) for x in g["rev_guide_usd_b"]], g["doc"]
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw figures
        check_print(p)
    # (WM 2018-2021) a yield a later filing gives for a print (the Q1 2018 10-Q's amount) replaces the print's headline from its date
    for k, p in enumerate(public):
        y = p.get("yield_later")
        if y and y["published"] <= as_of:
            p = copy.deepcopy(p)
            p["yield_pct"], p["yield_note"] = y["yield_pct"], y["yield_note"]
            p["raw"].update(cd_yield_m=y["cd_yield_m"], yield_base_m=y["yield_base_m"], divested_m=y["divested_m"],
                            yield_pct=y["yield_pct"])
            del p["raw"]["yield_related_only"]
            public[k] = p
    h = vintages[-1]                                   # latest annual history public on AS_OF
    tenk = h["fy_label"].replace("FY", "FY20")   # the 10-K the vintage's words come from: a Q4 release moves fy_label on before the year's 10-K is public
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # a Q4 print's full-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] in reported(h):            # the 10-K vintage, once out, wins
            continue
        if a["fy"] < max(reported(h)):                 # (WM 2018-2021) a year that has left the ten-year history stays out: only a
            continue                                   # Q4 print ahead of the vintage extends it (the Q4 2007 print from the FY2017 10-K)
        y = str(a["fy"])
        h = copy.deepcopy(h)
        h["eps_normalized"][y] = a["eps"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_note"], tax_rate=a["tax_rate"],
                 tax_note=a["tax_note"], prev_fy_sales_growth=a["sales_growth"], fcf_label=a["fy_label"], fcf_b=a["fcf_b"],
                 fcf_note=a["fcf_note"], cash_return_text=a["cash_return_text"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}',
                 sources=h["sources"] + [p["source"]])
        for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):     # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    first_fy = max(reported(h)) + 1
    for g in [g for g in facts["guides"] if g["published"] <= as_of and "rev_guide_usd_b" in g and g["fy"] == first_fy]:
        assert round(h["revenue_usd_b"][str(g["fy"] - 1)], 3) == g["rev_base_usd_b"], (as_of, g["doc"], "the dollar guide's base year")
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the WM builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["yield_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest full-year projection of adjusted EPS (midpoint), else the last full year ──
    egs = [g for g in facts["eps_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = (f"the {eg['doc']}'s ${lo:.2f}-{hi:.2f} a diluted share, as adjusted, midpoint" if lo != hi else
               f"the {eg['doc']}'s ${lo:.2f} a diluted share, as adjusted, a point")    # (WM 2014-2017) a full-year figure stated alone
        eps_label = f"{fy_e}: full-year projection of adjusted EPS, {how} = ${money(eps_now)}"
        guide_ids = [eg["source"]]
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        how = None
        eps_label = f"{fy_e}: no EPS guide in numbers in scope yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        guide_ids = []
    rgs = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and "rev_growth_guide" in g]
    rg = rgs[-1] if rgs else None
    if rg:                     # (WM 2018-2021) a total revenue growth range for the year: method r2's revenue guide
        fwd = list(rg["rev_growth_guide"])
        fwd_label, fwd_short, fwd_period = (f"{fy_now} total revenue growth guide ({rg['doc']})", "revenue guide", fy_now)
    else:
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenues as reported",
                                            f"{latest['quarter'][:2]} revenues", latest["quarter"])
    mgs = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy and "op_margin_guide" in g]
    mg = mgs[-1] if mgs else None
    margin_guided = mg is not None
    fy_margin_base = mg["op_margin_guide"] if mg else h["prev_fy_op_margin"]
    eps_text = (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" + (f" ({eg['eps_guide_note']})" if eg.get("eps_guide_note")
                                                                                 else "")
                if eg else "no EPS guide in numbers for the year yet")
    rev_text = (f"total revenue growth {_rg_range(rg)} guided ({rg['doc']}: '{rg['quote']}'; {rg['note']}); " if rg else
                f"no revenue guide in numbers (BASE takes {latest['quarter']} revenue growth as reported); ")
    guide_text = (f"{fy_now}: " + rev_text
                  + (f"income from operations {mg['op_margin_guide']:.1f}% of revenue guided ({mg['doc']}: '{mg['quote']}'), a step of "
                     f"{(mg['op_margin_guide'] - h['prev_fy_op_margin']) * 100:+.0f}bp on {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%; "
                     if mg else "no margin guide in numbers; ") + eps_text)
    if latest.get("quarter_guide_note"):      # (WM 2010-2013) a quarter guide is text only
        guide_text += f"; {latest['quarter_guide_note']}"
    if latest.get("guide_words_note"):        # (WM 2014-2017) guide words and bounds are text only
        guide_text += f"; {latest['guide_words_note']}"
    if mg:
        guide_ids.append(mg["source"])
    if rg:
        guide_ids.append(rg["source"])

    # ── dividend: the latest quarterly rate a filing states ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── listing (display): NYSE: WMI, then NYSE: WM from the first filing that names it ──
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
    # the window: up to ten years, from the start of FY2001 (1997-2000 are losses)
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a solid waste company on these dates
    # (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    keys = [k for _, k, _ in live]
    assert keys in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"], ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],               # (WM 2018-2021)
                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],     # (WM 2022-2026)
                    ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]), (
        as_of, "a live theme needs its scope reading for WM first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers solid waste"
    theme_summary = "no theme in the registry is live for a solid waste company on this date; none has dated evidence"
    key_tail = ("Landfills and collection routes carry most of the cash at priced-up yields; the bear needs\n"
                "  volumes, recycling commodities and fuel to give way together.")
    why = h["why"]
    if "ENERGY_TRANSITION" in keys and not h.get("reserves_quote"):
        # (WM 2018-2021) from the FY2018 10-K no WM 10-K says it holds oil and gas producing properties (it sold certain of them in 2017),
        # so ENERGY_TRANSITION is out of scope, the holder of no reserves (the TRGP and OKE reading); the greenhouse gas risk factor and the
        # 10-Ks' own words on a live theme's subject are quoted, text only (cloud computing for its ERP system, e-commerce packaging in
        # recycled cardboard demand, heavy-duty electric vehicles against its natural gas fleet); no WM 10-K names crypto
        assert h.get("ghg_quote"), (as_of, "the vintage needs its greenhouse gas words")
        own = {"CLOUD": h.get("cloud_words"), "ECOMMERCE": h.get("ecommerce_words"), "EV": h.get("ev_quote")}
        if "GENAI" in keys:      # (WM 2022-2026) the 10-Ks' own artificial intelligence words, text only
            own["GENAI"] = h.get("ai_words")
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        tk = f"{tenk} 10-K"
        words = "; ".join(f"for {k} the {tk} says '{w}'" for k, w in own.items() if w)
        sold = (f" (the {tk}: '{h['reserves_sold_quote']}')" if h.get("reserves_sold_quote") else "")
        why += (f"; no disruption theme in the registry is live for a solid waste company on this date (of the live themes, {scopes}: "
                "none names solid waste collection or disposal), so the watch list is empty: Waste Management sold certain oil and gas "
                f"producing properties in 2017{sold} and no 10-K from FY2018 says it holds any, so ENERGY_TRANSITION is out of scope, the "
                f"holder of no reserves (the TRGP and OKE reading), its risk factor reading '{h['ghg_quote']}'"
                + (f"; its oil and gas exposure is a customer's: '{h['og_customers_quote']}'" if h.get("og_customers_quote") else "")
                + (f"; {words}, a user's words, not exposure (text only)" if words else "")
                + ("; no WM 10-K names cryptocurrency" if "CRYPTO" in keys else "")
                + ("; no WM 10-K names GLP-1 drugs or obesity" if "GLP1" in keys else ""))
        theme_summary = ("no theme in the registry is live for a solid waste company on this date (none of the live themes' scopes "
                         "names solid waste; the oil and gas interests were sold in 2017)")
    elif "ENERGY_TRANSITION" in keys:
        # (WM 2014-2017) ENERGY_TRANSITION is live from 2015-12-12 and scoped to oil, gas and coal reserves and refining; each FY2014-FY2016
        # 10-K says Waste Management holds interests in oil and gas producing properties, and its greenhouse gas risk factor puts the
        # theme on the watch list (the NEE rule: company-acknowledged, no market read). No factor pair is added, so only text changes
        assert h.get("reserves_quote") and h.get("ghg_quote"), (as_of, "the vintage needs its own 10-K words for the watch list")
        et_from, _, et_scope = next(x for x in live if x[1] == "ENERGY_TRANSITION")
        val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
        stage = "transition"
        watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Waste Management's own {tenk} 10-K names '{h['reserves_quote']}' and its risk factor "
                             f"reads '{h['ghg_quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as "
                             "DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated evidence shows the market pricing decarbonisation of "
                             "Waste Management's oil and gas interests specifically.")}]
        sig_name = "Energy transition: oil and gas producing property interests"
        trigger = "Greenhouse gas limits strand the oil and gas producing property interests and raise landfill and fleet costs"
        theme_summary = ("the energy transition is live and company-acknowledged (the interests in oil and gas producing properties); "
                         "no dated evidence ties the multiple to it")
        others = [x for x in live if x[1] != "ENERGY_TRANSITION"]
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(others))
        why += (f"; ENERGY_TRANSITION is live (from {et_from}, scoped to '{et_scope}'): Waste Management holds interests in oil and gas "
                "producing properties and its greenhouse gas risk factor puts the theme on the watch list, company-acknowledged, with no "
                f"dated evidence that the market prices it for Waste Management (the NEE rule, text only); of the other live themes, "
                f"{scopes}: none names solid waste collection or disposal")
    elif len(live) > 1:   # (WM 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the OKE wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a solid waste company on this date (of the live themes, {scopes}: "
                "none names solid waste collection or disposal), so the watch list is empty")
        theme_summary = ("no theme in the registry is live for a solid waste company on this date (CLOUD and OFFSHORE are scoped to IT)"
                         if len(live) == 2 else "no theme in the registry is live for a solid waste company on this date (none of "
                         "the live themes' scopes names solid waste)")
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — adjusted EPS ${money(eps_now)} ({how})"
            + (f"; income from operations ~{mg['op_margin_guide']:.0f}% of revenue" if mg else "") + "; no revenue guide in numbers"
            if eg else f"(3) The {fy_now} outlook — no EPS range in numbers yet; FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
    if rg:                     # (WM 2018-2021)
        cat3 = cat3.replace("; no revenue guide in numbers", "") + f"; total revenue growth {_rg_range(rg)} ({rg['doc']})"
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                         "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]]] + [public[i - 1]["source"]] + guide_ids
           + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]]
           + [x["yield_later"]["source"] for x in (latest, public[i - 1])                       # (WM 2018-2021) the later yield
              if x.get("yield_later") and x["yield_later"]["published"] <= as_of])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "yield_pct",
                   "vol_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    activity = (f"Activity: {latest['sales_note']}; {latest['yield_note']}; {latest['vol_note']}; {latest['margin_note']}; "
                f"{latest['cash_note']}; EPS {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year" + ("" if rg else f" (no {fy_now} revenue guide)")
    franchise_q = (f"{latest['quarter'].split()[0]} yield {latest['yield_pct']:+.1f}%, volume {latest['vol_pct']:+.1f}%, operating margin "
                   f"{latest['opm']:.2f}% ({latest['opm_bp']:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    margin_comment = ("True: the guided level less the last full year's operating margin is the step; the margin signal shows it"
                      if margin_guided else "False: no margin guide in numbers, so no step; the signal uses the latest quarter's change")
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_wm.py from retro/facts/WM.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); solid waste signals with "
               "Waste Management's rule-T thresholds")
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
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided op. margin step" if margin_guided else h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}   # the previous print's base business yield
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the year's total revenue growth guide" if rg else "no revenue guide in numbers: the latest quarter's revenue growth as reported"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text} (operating cash flow less capital expenditures), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/WM)")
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
