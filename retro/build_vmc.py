#!/usr/bin/env python3
"""
Build VMC retrospective models from the dated fact sheet (retro/facts/VMC.json).

Vulcan Materials Company, NYSE: VMC (CIK 1396009; before 2007-11-16 the registrant now named Legacy Vulcan Corp., CIK 103973, of which
it is the successor issuer under Rule 12g-3). The IBM sibling for a construction aggregates producer: the same frozen rules (retro method
r2), the same weekly dates and the same market statistics, with Vulcan's own signals and rule-T thresholds
(retro/templates/vmc_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, EPS guides, withdrawals and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's VMC series, whose one factor, the 3:1 split of
     1999-03-11 inside the window, is on one basis with every per-share fact, all published after it: the close as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "VMC"; decided before any VMC model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations before cumulative effects, each year from the latest filing that reports it, the
    ten fiscal years to the latest one; FY2008 at the Q4 2008 release's $2.08, the year without only the cement goodwill impairment
    the FY2008 10-K books (the ACN rule; the 10-K's GAAP $(0.02) in the note);
  - a Q4 print's full year ('fy_actual') extends the history from its release until the year's 10-K (the ACN rollover rule);
  - current-FY EPS: the midpoint of the latest numeric EPS range for the year, a filing that withdraws the year's guidance voiding the
    earlier ranges ('withdrawals', the SPGI, UPS and MMM reading), else the last full year's EPS (the rollover rule); words keep the
    last range (the ACN words rule);
  - forward revenue growth: no filing guides revenue (the aggregates shipments and price, EBITDA and segment earnings outlooks are
    components, display only), so the latest quarter's net sales growth as reported stands in; no margin guide, so no guided step;
  - dividend: the latest quarterly rate, from the first filing that states it.
The kind is CYCLICAL on the 10-Ks' own words (label only). OFFSHORE is the only theme live on these dates, scoped to IT services: out
of Vulcan's scope, so the watch list is empty; the builder refuses events, a change of name and any other live theme until an
encoding is decided.
VMC 2010-2013 (retro/README.md, "VMC 2010-2013"): four more vintages (the FY2009-FY2012 10-Ks); FY2010-FY2012 are losses per share
with no figure excluding only one-offs, each excluded as the latest year (its own days leave the P/E window) and then a gap, from its
Q4 print ('fy_actual' with 'excluded') and in its 10-K vintage ('eps_excluded'), so FY09's $0.16 is the last full year from the Q4 2009
print on; no filing of the range guides EPS, revenue or a margin in numbers (shipments, price and EBITDA outlooks are components); CLOUD
(live 2012-10-30, scoped to on-premise IT) is read on each 10-K's own words ('cloud_note': none contains the word) and is out of scope.
VMC 2014-2017 (retro/README.md, "VMC 2014-2017"): four more vintages (the FY2013-FY2016 10-Ks), GAAP every year, all kept; from the
Q3 2014 release the statements print total revenues (net sales plus delivery revenues) and no net sales line, so those prints carry
'rev_label' and run on retro/templates/vmc2_engine.py.tmpl, the same engine naming the line; Q1 2015 and Q1 2017 have no filed release,
so their 10-Qs are the prints (the price as the stated change); the 2017 net earnings in the reconciliation of the Projected EBITDA
midpoint ('ni_guides') is a GAAP earnings guide over the release's diluted shares (the KMI and TRGP rule), a point; ECOMMERCE,
STREAMING and ENERGY_TRANSITION (live from 2015) are read on each 10-K's own words ('theme_notes') and are out of scope.
VMC 2018-2021 (retro/README.md, "VMC 2018-2021"): four more vintages (the FY2017-FY2020 10-Ks; the FY2020 10-K has no selected
financial data, so three statement years and the rest carried), GAAP every year, all kept; the releases guide the year's earnings from
continuing operations per diluted share as a range again ('eps_guides', the 2008-2009 encoding), the Q1 2020 release withdraws the 2020
guidance ('withdrawals') and the Q2 2020 release's words give no number ('guide_words'); a release's net earnings at the Projected EBITDA
midpoint ('ni_guides') is read only where it states no per-share range (the per-share figure where stated, the KMI rule); Q1 2018 has no
filed release, so its 10-Q is the print; EV (live 2020-01-01) and CRYPTO (2020-10-21) are read on each 10-K's own words ('theme_notes')
and are out of scope.
VMC 2022-2026 (retro/README.md, "VMC 2022-2026"): five more vintages (the FY2021-FY2025 10-Ks, Item 6 reserved, so three statement years
each and the rest carried), GAAP every year, all kept; from the Q4 2021 release the statements print millions to one decimal; no release
states a per-share range, and every one reconciles the year's net earnings at the Projected (Adjusted) EBITDA midpoint ('ni_guides', a
Q4 release guiding the next year); GENAI (live 2022-11-30) and GLP1 (2023-08-08) are read on each 10-K's own words ('theme_notes') and
are out of scope. No builder rule changes: the themes join THEMES_READ and the net earnings check reads the new number formats.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it.

Output goes to staging/retrospective/VMC until the series is added to the archive (--out archive/retrospective/VMC).

Usage
  python3 retro/build_vmc.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_vmc.py 2008-02-15
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/VMC/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "VMC.json")
ENGINE = os.path.join(HERE, "templates", "vmc_engine.py.tmpl")
# (VMC 2014-2017) the same engine for a print whose statements report total revenues and no net sales line (from the Q3 2014 release):
# the revenue signal and the report name the line
ENGINE2 = os.path.join(HERE, "templates", "vmc2_engine.py.tmpl")
NI_GUIDE_KEYS = {"fy", "published", "source", "doc", "kind", "ni_m", "shares_m", "shares_note", "quote"}
THEMES_READ = ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION",   # (VMC 2014-2017) each needs the vintage 10-K's reading
               "EV", "CRYPTO",                                 # (VMC 2018-2021) the themes live from 2020
               "GENAI", "GLP1")                                # (VMC 2022-2026) the themes live from 2022-11-30 and 2023-08-08
OUT = os.path.join(ROOT, "staging", "retrospective", "VMC")
SYMBOL = "VMC"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"agg_volume": (-23, -8, 6, 33), "agg_price": (2, 3, 3, 15), "revenue": (-22, -8, 7, 33),
                     "gross_margin": (-1180, -600, -30, 360), "pretax_margin": (-1190, -620, -40, 480)}
RULE_T_KEYS = {"agg_volume": (1, False), "agg_price": (1, False), "revenue": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}
RULE_T_COUNT = {"agg_price": 9}     # 2003's price change is in words only (left out); every other signal has the ten years
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "vol_pct",
              "price_pct", "gm", "gm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "next_print", "sales_note",
              "seg_note", "margin_note", "eps_note", "fy_actual", "components",
              "rev_label"}     # (VMC 2014-2017) the revenue line a print's statements report, where it is not net sales
RAW_KEYS = {"ns_m", "ns_prior_m", "gp_m", "gp_prior_m", "pti_m", "pti_prior_m", "eps_q", "eps_q_prior", "dil_sh_m", "tons_k",
            "tons_prior_k", "price", "price_prior", "price_pct_stated"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "gross_margin", "tax_rate",
                  "tax_note", "sales_growth", "note"}
FY_ACTUAL_EXTRA = {"excluded"}     # (VMC 2010-2013) a Q4 print's full year that is a loss: excluded (the MU, NEM and WMB rule)
GUIDE_KEYS = {"fy", "published", "source", "doc", "kind", "eps_guide", "quote"}
GUIDE_EXTRA = set()
WITHDRAWAL_KEYS = {"fy", "published", "source", "doc", "quote"}
# Yahoo's one factor: the 3:1 split of 1999-03-11 (the 'splits' record)
YAHOO_FACTORS = {"1999-03-11": 3.0}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k == "agg_volume":
        return pct(*r["tons_m"])
    if k == "agg_price":
        return r["stated_pct"]
    if k == "revenue":
        return pct(*r["revenue_m"])
    (x0, x1), (s0, s1) = (r["gp_m"] if k == "gross_margin" else r["pti_m"]), r["revenue_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            if r.get("stated_pct", 0) is None:
                assert y not in rt[k]["values"], (k, y, "a year stated in words has no value")
                continue
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) == RULE_T_COUNT.get(k, 10), (k, "rule T reads the years 1997-2006")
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
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    want = {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": g(r["ns_prior_m"], r["ns_m"]), "vol_pct": g(r["tons_prior_k"], r["tons_k"]),
            "price_pct": r["price_pct_stated"] if r["price"] is None else g(r["price_prior"], r["price"]),
            "gm": mg(r["gp_m"], r["ns_m"]), "gm_bp": round((mg(r["gp_m"], r["ns_m"]) - mg(r["gp_prior_m"], r["ns_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["ns_m"]), "ptm_bp": round((mg(r["pti_m"], r["ns_m"]) - mg(r["pti_prior_m"], r["ns_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": round(r["dil_sh_m"], 3)}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert (r["price"] is None) == (r["price_pct_stated"] is not None), (p["quarter"], "a price from the table or the words, not both")
    a = p.get("fy_actual")
    if a:
        assert FY_ACTUAL_KEYS <= set(a) <= FY_ACTUAL_KEYS | FY_ACTUAL_EXTRA and p["q"] == 4 and a["fy"] == p["fy"], (p["quarter"], "full-year actuals")
        assert (a["eps"] > 0) == ("excluded" not in a), (p["quarter"], "a loss year is excluded, a positive one kept")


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


def dec_lit(x):
    """repr(x), with a digit separator where its decimals end in what reads as a calendar year (1.2012 is written 1.201_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.search(r"\.\d*(19|20)\d\d$", t) else t


def pct_txt(lo, hi):
    return f"{lo:g}%" if lo == hi else f"{lo:g}-{hi:g}%"


def build(as_of, facts, raw, spx, engine, out, engine2=None):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    # a split record is in scope once public (the two records of the 1990s carry no date: they precede every filing the sheet reads)
    splits = {s["effective"]: s for s in facts["splits"] if s.get("published", "") <= as_of}
    encoded = set(splits) | {x["effective"] for x in facts.get("distributions", [])}
    assert not facts.get("distributions"), "a distribution needs its encoding first"
    unencoded = sorted(d for d in yahoo if d not in encoded)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    for d, s in splits.items():
        assert round(yahoo[d], 4) == s["ratio"], (d, "a split's ratio differs from Yahoo's")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded on AS_OF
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
            assert facts["sources"][sid]["published"] <= v["published"], (y, sid, "a vintage fact published after its vintage")
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_EXTRA, (g["doc"], "a guide field with no encoding yet; decide one first")
        assert g["kind"] == "range" and g["eps_guide"][0] <= g["eps_guide"][1], (g["doc"], "a guide kind with no encoding yet")
        assert all(f"${x:.2f}" in g["quote"] for x in g["eps_guide"]), (g["doc"], "the range is the quotation's")
    for g in [g for g in facts.get("ni_guides", []) if g["published"] <= as_of]:
        assert set(g) == NI_GUIDE_KEYS and g["kind"] == "ni_point", (g["doc"], "a net earnings guide with no encoding yet")
        # (VMC 2022-2026) from the Q4 2021 release the reconciliation prints millions as '845.0' or '1,130'
        assert any(f"| {x}'" in g["quote"] for x in (f"{g['ni_m']:g}", f"{g['ni_m']:.1f}", f"{g['ni_m']:,.0f}")), \
            (g["doc"], "the net earnings figure is the quotation's")
        # (VMC 2018-2021) the per-share figure where stated: a filing that states a range for the year gives no net earnings guide
        assert not [e for e in facts["eps_guides"] if e["published"] == g["published"] and e["fy"] == g["fy"]], (g["doc"], "both a range and a net earnings guide")
    for w in [w for w in facts["withdrawals"] if w["published"] <= as_of]:
        assert set(w) == WITHDRAWAL_KEYS, (w["doc"], "a withdrawal with no encoding yet")
    assert not [g for g in facts["guides"] if g["published"] <= as_of], "a revenue or margin guide needs its encoding first"
    assert not [g for g in facts["bound_guides"] if g["published"] <= as_of], "a one-sided bound needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        check_print(p)
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    # a Q4 print's full-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    fy_ids = []
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] in reported(h) or a["fy"] < max(reported(h)):
            continue
        y = str(a["fy"])
        h["eps_normalized"][y] = h["eps_gaap"][y] = a["eps"]
        if "excluded" in a:                            # (VMC 2010-2013) the year is a loss: excluded as the latest year, then a gap
            h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded"]}
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = p["source"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["margin"], check_pretax_note=a["margin_note"], tax_rate=a["tax_rate"], tax_note=a["tax_note"],
                 prev_fy_sales_growth=a["sales_growth"], gross_margin=a["gross_margin"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}')
        fy_ids.append(p["source"])
        for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):     # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    # a filing after the vintage that revises earlier years' EPS and shares, until a 10-K (none in the VMC sheet yet)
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
        h["normalization"] += (f"; " + ", ".join(f"FY{y[2:]} ${e:.2f}" for y, e in sorted(r["eps"].items()))
                               + f" and their diluted shares as the filing of {r['published']} revises them "
                               "(earlier years as published, a seam)")
        rs_ids.append(r["source"])
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the VMC builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["vol_pct"], public[i - 1]["quarter"])
    # a year excluded as distorted or a loss (method r2) leaves the history and its own days the P/E window; none is in the VMC sheet
    # yet (the sensitivity script reads FY2008 at GAAP this way)
    excl = {int(y) for y in h.get("eps_excluded", {})}
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if int(k) not in excl}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest numeric range for the year after its latest withdrawal (midpoint), else the last full year's EPS ──
    wds = [w for w in facts["withdrawals"] if w["published"] <= as_of and w["fy"] == cur_fy]
    void_to = wds[-1]["published"] if wds else ""
    egs = [g for g in facts["eps_guides"] if void_to < g["published"] <= as_of and g["fy"] == cur_fy]
    # (VMC 2014-2017) a net earnings guide (a point) over the release's diluted shares competes with the ranges by date (none overlap)
    egs = sorted(egs + [g for g in facts.get("ni_guides", []) if void_to < g["published"] <= as_of and g["fy"] == cur_fy],
                 key=lambda g: g["published"])
    words = [w for w in facts["guide_words"] if w["published"] <= as_of and w["fy"] == cur_fy and (not egs or w["published"] > egs[-1]["published"])]
    guide_ids = []
    if egs:
        eg = egs[-1]
        if eg["kind"] == "ni_point":                   # (VMC 2014-2017) net earnings at the Projected EBITDA midpoint / diluted shares
            eps_now = round(eg["ni_m"] / eg["shares_m"], 3)
            how = (f"the {eg['doc']}'s projected net earnings of ${eg['ni_m']:,.0f}M at the Projected EBITDA midpoint / "
                   f"{eg['shares_m']:,.3f}M diluted shares (a GAAP earnings guide, the KMI and TRGP rule)")
            eps_label = f"{fy_e}: earnings guide, {how} = ${money(eps_now)}"
        else:
            lo, hi = eg["eps_guide"]
            eps_now = round((lo + hi) / 2, 3)
            how = f"the {eg['doc']}'s ${money(lo)}-{money(hi)}, midpoint"
            eps_label = f"{fy_e}: EPS guide from continuing operations, {how} = ${money(eps_now)}"
        guide_ids.append(eg["source"])
    else:
        eg, how = None, None
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no numeric EPS range for the year in scope"
                     + (f" (the {wds[-1]['doc']} withdrew the year's guidance)" if wds else "")
                     + f", FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)")
        later = sorted(y for y in excl if y > last_fy)
        if later:                                      # (VMC 2010-2013) the years after it are losses, excluded
            eps_label += (f"; {', '.join(f'FY{y % 100:02d}' for y in later)} "
                          + ("is a loss" if len(later) == 1 else "are losses") + ", excluded (no P/E)")
        if wds:
            guide_ids.append(wds[-1]["source"])
    if words:      # words with no number: the last range stands (the ACN words rule)
        eps_label += f"; the {words[-1]['published']} words give no number" + (" (the last range stands)" if eg else "")
        guide_ids.append(words[-1]["source"])
    fwd = [latest["sales_pct"]] * 2
    rl = latest.get("rev_label", "net sales")         # (VMC 2014-2017) total revenues from the Q3 2014 release
    fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide, {latest['quarter']} {rl} growth as reported",
                                        f"{latest['quarter'][:2]} {rl}", latest["quarter"])
    comps = latest.get("components")
    guide_text = (f"{fy_now}: no revenue or margin guide (BASE takes {latest['quarter']} {rl} growth as reported, "
                  f"{latest['sales_pct']:+.1f}%); "
                  + (f"net earnings ${eg['ni_m']:,.0f}M over {eg['shares_m']:,.3f}M diluted shares, ${money(eps_now)}, from the "
                     f"{eg['doc']}: {eg['quote']} ({eg['shares_note']})" if eg and eg["kind"] == "ni_point" else
                     f"EPS from continuing operations ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" if eg else
                     (f"the {wds[-1]['doc']}: '{wds[-1]['quote']}' " if wds else "")
                     + f"no numeric EPS range for the year (FY{last_fy % 100:02d}'s ${money(eps_now)} stands)")
                  + (f"; words: '{words[-1]['quote']}'" if words else "")
                  + (f"; components, display only (the XOM production and MSFT segment rules): " + " ".join(f"'{c}'" for c in comps)
                     if comps else ""))
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest quarterly rate ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: VMC; the successor issuer of 2007-11-16 (text only) ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    succ = [x for x in facts["successor_issuers"] if x["published"] <= as_of]
    assert len(succ) == 1, (as_of, "a successor issuer needs its encoding first")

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
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) not in excl]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
    window_label += "".join(f" ex-FY{y % 100:02d}" for y in sorted(excl) if window[0][:4] <= str(y) <= as_of[:4])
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

    # ── era-dependent text, from facts only: OFFSHORE, scoped to IT services, and from 2012-10-30 CLOUD, scoped to on-premise IT (VMC
    # 2010-2013), each read on the vintage 10-K's own words: neither is Vulcan's business ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    lk = [k for _, k, _ in live]
    assert all(k in ("OFFSHORE", "CLOUD") + THEMES_READ for k in lk), (as_of, "a live theme needs its scope reading for VMC first", live)
    if "CLOUD" in lk:
        assert h.get("cloud_note"), (as_of, "CLOUD is live: the vintage 10-K's cloud words need reading first")
    for k in THEMES_READ:                              # (VMC 2014-2017) each later theme read on the vintage 10-K's own words
        if k in lk:
            assert h.get("theme_notes", {}).get(k), (as_of, f"{k} is live: the vintage 10-K's words need reading first")
    why = (h["why"] + "; " + succ[0]["note"] + "; live themes: "
           + "; ".join(f"{k} (from {lf}), scoped to '{sc}'" for lf, k, sc in live)
           + ": not Vulcan's business (a construction aggregates producer), so the watch list is empty"
           + (f" ({h['cloud_note']})" if "CLOUD" in lk else "")
           + "".join(f"; {k}: {h['theme_notes'][k]}" for k in THEMES_READ if k in lk))
    watch, factors = [], []
    sig_name, trigger = "Disruption: none live in scope", "A registry theme comes to cover construction materials"
    theme_summary = "no disruption theme in the registry is live for a construction aggregates producer on this date"
    stage = "none in scope"
    key_tail = ("Aggregates pricing has held through volume declines before; the bear needs\n"
                "  price, volume and the fixed-cost margin to give way together.")
    kind, pit_risk = h["kind"], 2
    assert kind == "CYCLICAL", (as_of, kind)
    cat3 = (f"(3) The {fy_now} outlook — EPS from continuing operations ${money(eps_now)} ({how}); no revenue or margin guide" if eg else
            f"(3) The {fy_now} outlook — no numeric EPS range in scope: FY{last_fy % 100:02d}'s ${money(eps_now)} stands; "
            "no revenue or margin guide")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        if f"accepted {as_of}" in rt and "during the session" in rt:
            # (VMC 2018-2021) a filing accepted during AS_OF's session, the last trading day of its week (the Q1 2018 10-Q on a Friday):
            # public before that day's close, so it dates its own week (the SCHW and LYB rule)
            tag = f"(day of the {same_day[-1]['quarter']} print, filed during the session)"
        elif f"accepted {as_of}" in rt and "before the open" in rt:
            # (VMC 2022-2026) a release before the open on the last trading day of its week (Q4 2023 on Friday 2024-02-16): public that
            # day, so it dates its own week (the AVGO, NEE and SCHW Friday rule)
            tag = f"(day of the {same_day[-1]['quarter']} release, before the open)"
        else:
            assert f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
            tag = f"(day after the {same_day[-1]['quarter']} release, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [s for s in h["eps_sources"].values() if s not in h["sources"]] + fy_ids + rs_ids
           + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + [dividend_src, listing[-1]["source"], succ[0]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]} (on today's share basis, after the 1999 three-for-one split, as every "
                                "per-share fact is)"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "gm", "gm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior",
                   "vol_pct", "price_pct")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = f"Activity: {latest['sales_note']}; {latest['seg_note']}; {latest['margin_note']}; EPS {latest['eps_note']}"
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    franchise_q = (f"{latest['quarter'].split()[0]} aggregates shipments {latest['vol_pct']:+.1f}%, aggregates price {latest['price_pct']:+.1f}%, "
                   f"gross margin {latest['gm']:.2f}% ({latest['gm_bp']:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_vmc.py from retro/facts/VMC.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); construction aggregates "
               "signals with Vulcan's rule-T thresholds")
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
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {shares_lit(h["tax_rate"])}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {"{" + ", ".join(f"{k!r}: {num_lit(v, as_of)}" for k, v in LATEST.items()) + "}"}
PREV_SEG        = {R(prev_seg)}   # the previous print's aggregates shipments growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's {rl} growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn
GROUPS          = {"[" + ", ".join("(" + ", ".join(R(x) if isinstance(x, str) else dec_lit(x) for x in g) + ")" for g in h["groups"]) + "]"}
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
    if latest.get("rev_label"):                        # (VMC 2014-2017) the vmc2 engine names the revenue line
        head += f"REV_LABEL       = {R(latest['rev_label'])}   # the revenue line the latest print's statements report\n"
        engine = engine2 if engine2 is not None else open(ENGINE2, encoding="utf-8").read()
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/VMC)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE2, encoding="utf-8") as fh:
        engine2 = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out), engine2)
        print(f"{d}  {tag:<46}  latest print {q:<8}  themes: {stage}")


if __name__ == "__main__":
    main()
