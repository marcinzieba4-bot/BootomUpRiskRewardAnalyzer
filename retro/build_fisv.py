#!/usr/bin/env python3
"""
Build FISV retrospective models from the dated fact sheet (retro/facts/FISV.json).

Fiserv, Inc., Nasdaq: FISV (CIK 798354). The VMC sibling for a financial-institution processor: the same frozen rules (retro method
r2), the same weekly dates and the same market statistics, with Fiserv's own signals and rule-T thresholds
(retro/templates/fisv_engine.py.tmpl, the TMO engine's signal set with processing and services revenues in the organic slot). For each
as-of date the builder
  1. selects only the history vintage, restatements, prints, EPS ranges, revenue guides and words whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF: Yahoo's close times the split factors after AS_OF, the price
     as traded on AS_OF with every earlier day on AS_OF's share basis (the three-for-two split of 2001-09-04 lies inside the ten-year
     P/E window; every EPS figure in the sheet was published after it, and the 1997-1998 share counts are restated by its ratio),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "FISV"; decided before any FISV model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations, each year from the latest filing that reports it, the ten fiscal years to the
    latest one (the company's adjusted EPS from the Q4 2007 release on also removes the recurring amortization of acquisition-related
    intangible assets: the AVGO, PFE, V and TMO rule); no year meets the AAPL FY2002 test or its mirror;
  - a Q4 print's full year ('fy_actual') extends the history from its release until the year's 10-K, and a filing after the vintage
    that republishes an earlier year on a new basis ('restatements': the Q4 releases' year-ago columns, the 8-K of 2009-10-26 recasting
    2008 for Loan Fulfillment Solutions) replaces that year's EPS, revenue and shares until the next 10-K;
  - current-FY EPS: the midpoint of the latest EPS range that excludes only one-offs (FY2007: the Q2 2007 release's $2.74-2.82, which
    excludes only the insurance segment's $0.06 charge; the Q3 2007 'low end' words keep it), else the last full year's GAAP EPS (the
    rollover rule): every 2008-2009 range is the adjusted EPS without the amortization, display only (the SPGI eps_guide_amort, SYK and
    TMO rule);
  - forward revenue growth: the next quarter's adjusted internal revenue growth range ('next_q'), else the fiscal year's ('fy'), as
    stated (the company's organic measure, the MMM and SYK organic rule), words keeping the last range; with none, the latest quarter's
    adjusted internal revenue growth as stated; no margin guide, so no guided step;
  - dividend: none ('We have never paid dividends on our common stock').
The kind is DURABLE (no 10-K calls Fiserv's own business cyclical; label only). OFFSHORE, live from 2004-11-05 and scoped to Western
consulting, systems integration and outsourcing, covers Fiserv's outsourced account processing: in scope and on the watch list, but no
10-K names an offshore competitor, so not acknowledged and no factor (the IBM encoding); the builder refuses events, a change of name
and any other live theme until an encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted after the close (16:16-16:47 ET).

2010-2013 (retro/README.md, "FISV 2010-2013"): the same rules on four more vintages (the FY2009-FY2012 10-Ks, years before each 10-K's
Item 6 carried from the latest earlier vintage), sixteen more prints and their adjusted ranges (display only) and internal growth
guides; the preliminary-results 8-K of 2013-01-14 is no print, its 2012 internal growth 'at 2 percent' a guide for the year just ended
(the TMO and UPS rule); the two-for-one split effective 2013-12-17 ('splits' with 'per_share_restated', on Yahoo's split date: per-share
facts published before it divided by 2 and share counts multiplied by 2, on_basis, the V and MA encoding); CLOUD, live from 2012-10-30,
read as in scope for Fiserv's hosted processing (data-center outsourcing) and not acknowledged (no 10-K contains the word cloud), no
factor (the IBM FY2011 encoding).

2014-2017 (retro/README.md, "FISV 2014-2017"): the same rules on four more vintages (the FY2013-FY2016 10-Ks, whose Item 6 prints
2009 on the 2013 split's basis; years carried from earlier vintages keep their own sources, so on_basis restates those published before
the split, and the basis checks concern only the unmarked splits), sixteen more prints (from 2016 'GAAP earnings per share - diluted',
no discontinued operations) with their adjusted ranges (display only) and internal growth guides (points included); ECOMMERCE,
STREAMING and ENERGY_TRANSITION, live from 2015, are read on each 10-K's own words ('theme_notes') and are out of scope (text only).

2018-2021 (retro/README.md, "FISV 2018-2021"): the same rules on four more vintages (the FY2017-FY2020 10-Ks) and sixteen more prints;
the two-for-one split effective 2018-03-20 is a second 'splits' record marked per_share_restated (on_basis applies both, each figure by
its own date); First Data (from 2019-07-29) in the figures as published; a year-ago EPS of $0.00 (Q2 2020, printed '—') gives no EPS
growth (None, n/m: the F rule; the engine scores it BASE); the preliminary-results 8-K of 2019-01-16's GAAP range for 2018, the year just
ended, is an EPS guide with its own reading ('how'); the Q1 2020 release's withdrawal of the 2020 outlook ('withdrawals', new for FISV)
voids every earlier field for the year; 'at least' revenue words are one-sided bounds, no field; EV (from 2020-01-01) and CRYPTO (from
2020-10-21) are read on each 10-K's words ('theme_notes'); from the FY2017 10-K, which names Infosys Ltd. among the Financial
segment's competitors ('offshore.infosys'), OFFSHORE is company-acknowledged with a factor pair netting to zero (the IBM and ACN
encoding).

2022-2026 (retro/README.md, "FISV 2022-2026"): the same rules on five more vintages (the FY2021-FY2025 10-Ks, Item 6 reserved, so three
statement years each, the earlier years carried) and twenty more prints; the company's organic measure is renamed 'organic revenue
growth' (formerly internal revenue growth), each label naming it so; a range with a negative end is quoted in parentheses ('(1%) to
0%'); Nasdaq: FISV to 2023-06-06, NYSE: FI from 2023-06-07 and Nasdaq: FISV from 2025-11-11 ('listings', each 8-K's Item 3.01); from
the FY2021 10-K, which names no offshore competitor, OFFSHORE is no longer acknowledged; GENAI (from 2022-11-30) is read as in scope and
not acknowledged (the vintage's 'genai' reading, label only) and GLP1 as out of scope; from the FY2025 10-K, which names stablecoins and
cryptocurrencies among the payment options gaining use and Fiserv's own FIUSD stablecoin ('crypto'), CRYPTO is company-acknowledged
with a factor pair netting to zero (the V, MA and PYPL encoding).

Output goes to staging/retrospective/FISV until the series is added to the archive (--out archive/retrospective/FISV).

Usage
  python3 retro/build_fisv.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_fisv.py 2008-02-08
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/FISV/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "FISV.json")
ENGINE = os.path.join(HERE, "templates", "fisv_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "FISV")
SYMBOL = "FISV"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"ps_growth": (-7, 5, 17, 23), "eps_growth": (-38, -7, 24, 51), "revenue": (2, 9, 16, 28),
                     "op_margin": (-390, -200, -10, 130), "pretax_margin": (-940, -450, 40, 300)}
RULE_T_KEYS = {"ps_growth": (1, False), "eps_growth": (1, False), "revenue": (1, False), "op_margin": (10, False),
               "pretax_margin": (10, False)}
RULE_T_COUNT = {"ps_growth": 8}     # no filing reports a processing and services line for 1997 or 1998
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "internal_scope", "sales_b",
              "sales_pct", "ps_pct", "internal_pct", "eps_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior",
              "diluted_shares_m", "next_print", "sales_note", "seg_note", "margin_note", "eps_note", "fy_actual"}
RAW_KEYS = {"ps_m", "ps_prior_m", "rev_m", "rev_prior_m", "oi_m", "oi_prior_m", "pti_m", "pti_prior_m", "eps_q", "eps_q_prior",
            "dil_sh_m", "internal_pct"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "pretax_margin", "tax_rate",
                  "tax_note", "sales_growth", "ps_growth", "note", "prior"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "kind", "eps_guide", "quote", "basis"}
GUIDE_OPT = {"how"}                  # (FISV 2018-2021) the reading of a range that is not the 2007 kind
WITHDRAW_KEYS = {"fy", "published", "source", "doc", "quote"}
ADJ_KEYS = {"fy", "published", "source", "doc", "eps_adj", "quote", "adj_why"}
REV_KEYS = {"fy", "published", "source", "doc", "kind", "quarter", "rev_growth", "quote", "basis"}
WORDS_KEYS = {"fy", "published", "source", "about", "quote"}
RESTATE_KEYS = {"published", "source", "doc", "eps", "revenue_usd_b", "diluted_shares_m", "why", "rows"}
THEMES_READ = ("ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1")   # (FISV 2014-2017, 2018-2021,
# 2022-2026) each needs the vintage 10-K's reading ('theme_notes')
# Yahoo's factors: the three-for-two splits of 1991-1993, 1998, 1999 and 2001 ('splits' records) and the two-for-one splits of
# 2013-12-17 and 2018-03-20 (both 'splits' records marked per_share_restated from the 2010-2013 and 2018-2021 batches; a factor with no
# record is refused on and after its date)
YAHOO_FACTORS = {"1991-07-02": 1.5, "1992-06-01": 1.5, "1993-05-03": 1.5, "1998-06-01": 1.5, "1999-05-03": 1.5, "2001-09-04": 1.5,
                 "2013-12-17": 2.0, "2018-03-20": 2.0}


def fiscal_year_end(n):
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k == "revenue":
        return pct(*r["revenue_k"])
    if k == "ps_growth":
        return pct(*r["ps_k"])
    if k == "eps_growth":
        return pct(*r["eps"])
    (x0, x1), (s0, s1) = (r["oi_k"] if k == "op_margin" else r["pti_k"]), r["revenue_k"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
            assert r["source"], (k, y)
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
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": g(r["rev_prior_m"], r["rev_m"]), "ps_pct": g(r["ps_prior_m"], r["ps_m"]),
            "internal_pct": r["internal_pct"],
            # (FISV 2018-2021) a year-ago EPS of $0.00 gives no growth rate: None (n/m, the F rule)
            "eps_pct": (None if r["eps_q_prior"] == 0 else round((r["eps_q"] - r["eps_q_prior"]) / abs(r["eps_q_prior"]) * 100 + 0.0, 1)),
            "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": round(r["dil_sh_m"], 3)}
    for k, v in want.items():
        assert p[k] == v or (v is not None and p[k] is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        assert set(a) == FY_ACTUAL_KEYS and p["q"] == 4 and a["fy"] == p["fy"], (p["quarter"], "full-year actuals")
        assert a["eps"] > 0, (p["quarter"], "a loss year needs its encoding first")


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
    return f"{lo:g}%" if lo == hi else f"{lo:g} to {hi:g}%" if lo < 0 else f"{lo:g}-{hi:g}%"


def on_basis(facts, as_of):
    """(FISV 2010-2013) The fact sheet with every per-share fact on the AS_OF share basis: a split marked 'per_share_restated' and
    effective on or before AS_OF divides per-share values published before it and multiplies share counts published before it by its
    ratio (the V and MA helper). A history figure's basis is the date of the filing it comes from ('eps_sources', 'shares_sources'); a
    print's, a restatement's and a guide's is its own date. The 2001 split is not marked: every EPS figure was published after it and the
    older share counts are restated in the sheet itself. Before 2013-12-17 this is the identity."""
    splits = [s for s in facts["splits"] if s.get("per_share_restated") and s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    pub = lambda sid: f["sources"][sid]["published"]
    note = "; ".join(f"per share ÷{s['ratio']:g} and share counts ×{s['ratio']:g} for the {s['label']} split effective {s['effective']} "
                     f"({s['source']})" for s in splits)
    for v in f["history_vintages"]:
        for key in ("eps_normalized", "eps_gaap"):
            v[key] = {y: e / k(pub(v["eps_sources"][y])) for y, e in v[key].items()}
        v["diluted_shares_m"] = {y: n * k(pub(v["shares_sources"][y])) for y, n in v["diluted_shares_m"].items()}
        v["normalization"] += f"; {note}, on every year (each published before it)"
    for p in f["prints"]:
        r = k(p["published"])
        if r == 1:
            continue
        for d in (p, p["raw"]):
            d["eps_q"], d["eps_q_prior"] = d["eps_q"] / r, d["eps_q_prior"] / r
        p["raw"]["dil_sh_m"] *= r
        p["diluted_shares_m"] = round(p["diluted_shares_m"] * r, 3)
        p["eps_note"] += f" as published; ${p['eps_q']:.3f} vs ${p['eps_q_prior']:.3f} on the split basis ({note})"
        a = p.get("fy_actual")
        if a:
            a["eps"] /= r
            a["diluted_shares_m"] *= r
            a["prior"]["eps"] /= r
            a["prior"]["diluted_shares_m"] *= r
            a["note"] += f"; {note}"
    for x in f["restatements"]:
        r = k(x["published"])
        x["eps"] = {y: e / r for y, e in x["eps"].items()}
        x["diluted_shares_m"] = {y: n * r for y, n in x["diluted_shares_m"].items()}
    for g in f["eps_guides"]:
        g["eps_guide"] = [e / k(g["published"]) for e in g["eps_guide"]]
    for g in f["adj_eps_guides"]:
        r = k(g["published"])
        g["eps_adj"] = [e / r for e in g["eps_adj"]]
        if r > 1:
            g["doc"] += " (on the split basis)"
    return f, [s["source"] for s in splits]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    # a split record is in scope once public (the records of the 1990s carry no date: they precede every filing the sheet reads)
    splits = {s["effective"]: s for s in facts["splits"] if (s.get("published") or "") <= as_of}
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
    # (FISV 2014-2017) a split marked 'per_share_restated' (2013) is applied by on_basis to each figure by its own date, so the basis
    # checks below concern only the unmarked splits (every EPS figure in the sheet was published after the last of them, 2001)
    plain = {d: s for d, s in splits.items() if not s.get("per_share_restated")}
    for v in vintages:
        last_split = max(d for d in plain if d <= v["published"])    # the last unmarked split before the vintage                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        # every EPS figure is on the share basis of the last split: each was published after it; a share count published before it is
        # restated by the split's ratio (the published count kept in 'shares_published_m')
        for y, sid in v["eps_sources"].items():
            assert last_split < facts["sources"][sid]["published"] <= v["published"], (y, sid, "an EPS figure on a pre-split basis")
        for y, sid in v["shares_sources"].items():
            pub = facts["sources"][sid]["published"]
            assert pub <= v["published"], (y, sid, "a vintage fact published after its vintage")
            later = [s["ratio"] for d, s in plain.items() if pub < d <= v["published"]]
            f_ = math.prod(later) if later else 1.0
            if f_ != 1.0:
                assert abs(v["shares_published_m"][y] * f_ - v["diluted_shares_m"][y]) < 0.002, (y, "a restated share count")
            else:
                assert y not in v.get("shares_published_m", {}), (y, "a share count restated with no split after it")
    for g in [g for g in facts["eps_guides"] if g["published"] <= as_of]:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_OPT, (g["doc"], "a guide field with no encoding yet; decide one first")
        assert g["kind"] == "range" and g["eps_guide"][0] <= g["eps_guide"][1], (g["doc"], "a guide kind with no encoding yet")
        assert all(f"{x:.2f}" in g["quote"] for x in g["eps_guide"]), (g["doc"], "the range is the quotation's")
    for g in [g for g in facts["adj_eps_guides"] if g["published"] <= as_of]:
        assert set(g) == ADJ_KEYS and "amortization" in g["adj_why"], (g["doc"], "an adjusted range without its reason")
        assert all(f"${x:.2f}" in g["quote"] for x in g["eps_adj"]), (g["doc"], "the range is the quotation's")
    for g in [g for g in facts["rev_guides"] if g["published"] <= as_of]:
        assert set(g) == REV_KEYS and g["kind"] in ("fy", "next_q"), (g["doc"], "a revenue guide with no encoding yet")
        assert (g["kind"] == "next_q") == (g["quarter"] is not None), (g["doc"], "a next-quarter guide names its quarter")
        # (FISV 2022-2026) a negative end is quoted in parentheses: '(1%) to 0%'
        assert all(f"{x:g}" in g["quote"] or (x < 0 and f"({-x:g}%)" in g["quote"]) for x in g["rev_growth"]), \
            (g["doc"], "the range is the quotation's")
    for w in [w for w in facts["guide_words"] if w["published"] <= as_of]:
        assert set(w) == WORDS_KEYS and w["about"] in ("eps", "revenue"), (w, "words with no encoding yet")
    for w in [w for w in facts["withdrawals"] if w["published"] <= as_of]:      # (FISV 2018-2021) the Q1 2020 release's withdrawal
        assert set(w) == WITHDRAW_KEYS, (w["doc"], "a withdrawal field with no encoding yet")
    assert not [g for g in facts["bound_guides"] if g["published"] <= as_of], "a one-sided bound needs its encoding first"
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        check_print(p)
    # (FISV 2010-2013) every per-share fact on AS_OF's share basis (the 2013 split), after the checks on the published figures
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    vint_10k = f"FY{int(max(vintages[-1]['eps_normalized']))}"     # the vintage's own 10-K (its theme words)
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    # a Q4 print's full-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    fy_ids = []
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] in reported(h) or a["fy"] < max(reported(h)):
            continue
        y = str(a["fy"])
        h["eps_normalized"][y] = h["eps_gaap"][y] = a["eps"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = p["source"]
        h["fiscal_year_ends"][y] = f"{y}-12-31"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["pretax_margin"],
                 check_pretax_note=f"the {p['quarter']} release's full-year pre-tax income from continuing operations over its total revenues",
                 tax_rate=a["tax_rate"], tax_note=a["tax_note"], prev_fy_sales_growth=a["sales_growth"], prev_fy_ps_growth=a["ps_growth"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}')
        fy_ids.append(p["source"])
        for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):     # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    # a filing after the vintage that republishes earlier years on a new basis replaces them until the next 10-K
    rs_ids = []
    for r in [r for r in facts["restatements"] if h["published"] < r["published"] <= as_of]:
        assert set(r) <= RESTATE_KEYS, (r["doc"], "a restatement field with no encoding yet")
        for d, key in (("eps", "eps_normalized"), ("revenue_usd_b", "revenue_usd_b"), ("diluted_shares_m", "diluted_shares_m")):
            for y, val in r[d].items():
                assert y in h[key], (r["doc"], y, "a restated year outside the history")
                h[key][y] = val
                if d == "eps":
                    h["eps_gaap"][y] = val
        for y in r["eps"]:
            h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = r["source"]
        h["normalization"] += ("; " + ", ".join(f"FY{y[2:]} ${e:.2f}" for y, e in sorted(r["eps"].items()))
                               + f" with its revenue and diluted shares as the {r['doc']} republishes them ({r['why']}; earlier years "
                               "as published, a seam)")
        rs_ids.append(r["source"])
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the FISV builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_ps = (public[i - 1]["ps_pct"], public[i - 1]["quarter"])
    excl = {int(y) for y in h.get("eps_excluded", {})}
    assert not excl, (as_of, "an excluded year needs its encoding first")
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest range for the year that excludes only one-offs (midpoint), else the last full year's GAAP EPS ──
    # (FISV 2018-2021) a withdrawal of the year's outlook voids every earlier field for that year (the SPGI, UNH and MMM encoding)
    wd = [w for w in facts["withdrawals"] if w["published"] <= as_of and w["fy"] == cur_fy]
    cut = wd[-1]["published"] if wd else ""
    egs = [g for g in facts["eps_guides"] if cut < g["published"] <= as_of and g["fy"] == cur_fy]
    adj = [g for g in facts["adj_eps_guides"] if cut < g["published"] <= as_of and g["fy"] == cur_fy]
    words = [w for w in facts["guide_words"] if cut < w["published"] <= as_of and w["fy"] == cur_fy and w["about"] == "eps"
             and (not egs or w["published"] > egs[-1]["published"])]
    guide_ids = [wd[-1]["source"]] if wd else []
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        how = (f"the {eg['doc']}'s ${money(lo)}-{money(hi)}, midpoint, "
               + (eg["how"] if "how" in eg else "a range excluding only a one-off (the ACN rule)"))
        eps_label = f"{fy_e}: EPS guide from continuing operations, {how} = ${money(eps_now)}"
        guide_ids.append(eg["source"])
    else:
        eg, how = None, None
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no EPS range for the year that excludes only one-offs"
                     + (f" (the {adj[-1]['doc']}'s adjusted ${money(adj[-1]['eps_adj'][0])}-{money(adj[-1]['eps_adj'][1])} also removes "
                        "the recurring amortization of acquisition-related intangible assets: display only)" if adj else "")
                     + f", FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands (the rollover rule)")
    if adj:
        guide_ids.append(adj[-1]["source"])
    if words:      # words with no number: the last range stands (the ACN words rule)
        eps_label += (f"; the {words[-1]['published']} words give no number (the last range stands)" if egs else
                      f"; the {words[-1]['published']} words give adjusted EPS growth only, no field")
        guide_ids.append(words[-1]["source"])

    # ── forward revenue growth: the next quarter's internal growth guide, else the fiscal year's, else the latest quarter's ──
    rgs = [g for g in facts["rev_guides"] if g["published"] <= as_of]
    org = "'organic revenue growth'" in latest["internal_scope"]          # (FISV 2022-2026) the measure renamed organic revenue growth
    nqg = [g for g in rgs if g["kind"] == "next_q" and g["quarter"] == next_q]
    fyg = [g for g in rgs if g["kind"] == "fy" and g["fy"] == cur_fy and g["published"] > cut]
    rwords = [w for w in facts["guide_words"] if cut < w["published"] <= as_of and w["fy"] == cur_fy and w["about"] == "revenue"]
    if nqg:
        rg = nqg[-1]
        fwd = list(rg["rev_growth"])
        fwd_label, fwd_short, fwd_period = (f"{next_q} adjusted internal revenue growth guide", f"{next_q} internal growth guide", next_q)
        guide_ids.append(rg["source"])
    elif fyg:
        rg = fyg[-1]
        fwd = list(rg["rev_growth"])
        adj_w = "adjusted " if rg["basis"].startswith("adjusted") else ""    # (2014-2017) the measure's own name from the Q4 2014 outlook
        fwd_label, fwd_short, fwd_period = (f"{fy_now} {adj_w}internal revenue growth guide", f"{fy_now} internal growth guide", fy_now)
        if rg["basis"].startswith("organic"):                                # (2022-2026) renamed organic revenue growth
            fwd_label, fwd_short = f"{fy_now} organic revenue growth guide", f"{fy_now} organic growth guide"
        guide_ids.append(rg["source"])
    else:
        rg = None
        fwd = [latest["internal_pct"]] * 2
        adj_l = "" if "'internal revenue growth'" in latest["internal_scope"] else "adjusted "   # (2018-2021) the measure's own name
        fwd_label, fwd_short, fwd_period = (f"no {fy_now} revenue guide in numbers{' (withdrawn)' if wd else ''}, {latest['quarter']} "
                                            f"{adj_l}internal revenue growth as stated", f"{latest['quarter'][:2]} internal growth",
                                            latest["quarter"])
        if org:                                                              # (2022-2026) renamed organic revenue growth
            fwd_label = fwd_label.replace(f"{adj_l}internal revenue growth", "organic revenue growth")
            fwd_short = f"{latest['quarter'][:2]} organic growth"
    rw_after = [w for w in rwords if not rg or w["published"] > rg["published"]]
    if rw_after:
        guide_ids.append(rw_after[-1]["source"])
    fyg_txt = (f"the {fyg[-1]['doc']}'s {pct_txt(*fyg[-1]['rev_growth'])} for {fy_now}" if fyg else "")
    guide_text = (f"{fy_now}: revenue growth "
                  + (f"{pct_txt(*rg['rev_growth'])} ({rg['basis']}) from the {rg['doc']}: '{rg['quote']}'" if rg else
                     f"{'withdrawn' if wd else 'in words only'}, so BASE takes {latest['quarter']}'s "
                     f"{'organic' if org else adj_l + 'internal'} revenue growth as stated "
                     f"({latest['internal_pct']:+g}%, {latest['internal_scope']})")
                  + (f" (the fiscal year: {fyg_txt})" if nqg and fyg else "")
                  + (f"; revenue words: '{rw_after[-1]['quote']}' (the last range stands)" if rw_after and rg else
                     f"; revenue words: '{rw_after[-1]['quote']}'" if rw_after else "")
                  + (" (a one-sided bound, no field)" if rw_after and "at least" in rw_after[-1]["quote"] else "")
                  + (f"; the {wd[-1]['doc']} withdrew the outlook for the year: '{wd[-1]['quote']}'" if wd else "")
                  + "; " + (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}' ({eg['basis']})" if eg else
                            f"no EPS range that excludes only one-offs (FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands)")
                  + (f"; words: '{words[-1]['quote']}'" if words else "")
                  + (f"; adjusted EPS, display only: '{adj[-1]['quote']}' ('{adj[-1]['adj_why']}')" if adj else "")
                  + "; no margin guide")
    margin_guided = False                          # no margin guide: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: none ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv and dv[-1]["quarterly"] == 0.0, (as_of, "a dividend needs its encoding first")
    dividend, dividend_note, dividend_src = 0.0, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): Nasdaq: FISV ──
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
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) >= min(eps_hist)]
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

    # ── era-dependent text, from facts only: OFFSHORE is the one live theme on these dates; its scope (Western consulting, systems
    # integration and outsourcing) covers Fiserv's outsourced account processing; the vintage 10-K's own words decide whether the
    # company acknowledges it (none names an offshore competitor) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    lk = [k for _, k, _ in live]
    assert all(k in ("OFFSHORE", "CLOUD") + THEMES_READ for k in lk), (as_of, "a live theme needs its scope reading for FISV first", live)
    for k in THEMES_READ:                              # (FISV 2014-2017) each later theme read on the vintage 10-K's own words
        if k in lk:
            assert h.get("theme_notes", {}).get(k), (as_of, f"{k} is live: the vintage 10-K's words need reading first")
    cloud_live = "CLOUD" in lk
    off = h["offshore"]
    why = (h["why"] + "; live themes: " + "; ".join(f"{k} (from {lf}), scoped to '{sc}'" for lf, k, sc in live)
           + "".join(f"; {k}: {h['theme_notes'][k]}" for k in THEMES_READ if k in lk))
    if "infosys" in off:     # (FISV 2018-2021) the 10-K names Infosys Ltd. among its competitors (the IBM and ACN encoding)
        watch = [{"theme": "OFFSHORE", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live from 2004-11-05 and scoped to Western consulting, systems integration and outsourcing, which covers "
                             f"Fiserv's outsourced account and transaction processing for financial institutions. Fiserv's own {vint_10k} "
                             f"10-K names Infosys Ltd., an India-based IT services company, among the vendors it competes with: "
                             f"'{off['infosys']}' Fiserv runs operations in India itself: '{off['own_delivery']}' Re-file as "
                             "DISRUPTION_EXPOSED (OFFSHORE) only if dated evidence shows the market pricing offshore substitution for Fiserv "
                             "specifically.")}]
    else:
        watch = [{"theme": "OFFSHORE", "status": "live, in scope; not company-acknowledged; no market read",
                  "reason": (f"Live from 2004-11-05 and scoped to Western consulting, systems integration and outsourcing, which covers "
                             f"Fiserv's outsourced account and transaction processing for financial institutions; {off['absent']}. No dated "
                             "evidence shows the market pricing offshore substitution for Fiserv.")}]
    if cloud_live:    # (FISV 2010-2013) CLOUD: in scope for Fiserv's hosted processing, not acknowledged (the IBM FY2011 encoding)
        assert "cloud" in h, (as_of, "the vintage in force needs its cloud reading")
        watch.append({"theme": "CLOUD", "status": "live, in scope; not company-acknowledged; no market read",
                      "reason": ("Live from 2012-10-30 and scoped to public cloud displacing on-premise hardware, storage, legacy "
                                 "databases and data-center outsourcing, which covers Fiserv's account and transaction processing hosted "
                                 f"in its own data centers for financial institutions; {h['cloud']['absent']}. No dated evidence shows the "
                                 "market pricing cloud substitution for Fiserv.")})
    # (FISV 2022-2026) GENAI, live from 2022-11-30 and scoped to IT services and BPO hours: in scope for Fiserv's outsourced processing,
    # not acknowledged (the vintage's 'genai' reading: AI as Fiserv's own tool and a pace of change, never a substitute), no factor
    if "GENAI" in lk:
        assert "genai" in h, (as_of, "the vintage in force needs its GENAI reading")
        watch.append({"theme": "GENAI", "status": "live, in scope; not company-acknowledged; no market read",
                      "reason": ("Live from 2022-11-30 and scoped to generative AI substituting software seats, IT services and BPO hours, "
                                 "which covers Fiserv's outsourced account and transaction processing for financial institutions; "
                                 f"{h['genai']['absent']}. No dated evidence shows the market pricing AI substitution for Fiserv.")})
    # (FISV 2022-2026) CRYPTO: from the FY2025 10-K, which names stablecoins and cryptocurrencies among the payment options gaining use
    # and Fiserv's own FIUSD stablecoin, on the watch list, company-acknowledged, with a factor pair that nets to zero (the V, MA and PYPL
    # encoding); before, in scope but off the watch list (the vintage's theme_notes, text only)
    crypto = h.get("crypto") if "CRYPTO" in lk else None
    if crypto:
        watch.append({"theme": "CRYPTO", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live from 2020-10-21 and scoped to crypto disintermediating payments networks and banks, which covers "
                                 f"Fiserv's payments processing and debit networks. Fiserv's own {vint_10k} 10-K says '{crypto['quote']}' "
                                 f"It names a stablecoin offering of its own: '{crypto['own_quote']}' Re-file as DISRUPTION_EXPOSED "
                                 "(CRYPTO) only if dated evidence shows the market pricing crypto disintermediation of Fiserv specifically.")})
    if "infosys" in off:
        factors = [("Own delivery: Fiserv runs operations in India itself (its 10-K's Rupee hedge)", 0.2, 0.1),
                   ("Infosys Ltd. among the vendors of transaction processing to financial institutions it competes with", -0.2, 0.1)]
        sig_name, trigger = ("Offshore: net effect on processing",
                             "India-based vendors take account-processing share faster than Fiserv's own delivery")
        theme_summary = ("offshore competition is live and company-acknowledged (its 10-K names Infosys Ltd. among its competitors); no "
                         "dated evidence ties the multiple to it")
    else:
        factors = []
        sig_name, trigger = "Offshore: in scope, not acknowledged", "The 10-K names offshore competitors and pricing pressure"
        theme_summary = ("offshore delivery is live and in scope for Fiserv's outsourcing, but its 10-K names no offshore competitor; no "
                         "dated evidence")
    if crypto:
        factors += [(f"Crypto: Fiserv's own FIUSD stablecoin ({vint_10k} 10-K)", 0.2, 0.1),
                    (f"Crypto ({vint_10k} 10-K): stablecoins and cryptocurrencies among the payment options gaining use", -0.2, 0.1)]
        if "infosys" not in off:
            sig_name, trigger = ("Crypto: net effect on payments",
                                 "Payments move to stablecoin and crypto rails that bypass Fiserv's networks faster than FIUSD links them")
    if cloud_live:
        theme_summary += ("; public cloud is live and in scope for its hosted processing, but its 10-K "
                          + ("names cloud only as its own offering" if "genai" in h else "does not mention cloud")
                          + "; no dated evidence")
    if "GENAI" in lk:
        theme_summary += "; generative AI is live and in scope for its outsourced processing, but its 10-K names AI only as its own tool and a pace of change; no dated evidence"
    if crypto:
        theme_summary += "; crypto is live and company-acknowledged (its 10-K names stablecoins and its own FIUSD); no dated evidence"
    stage = "company-acknowledged" if "infosys" in off else "in scope"
    key_tail = ("Account processing is contracted for years at a time; the bear needs bank\n"
                "  failures and lending volumes to reach the recurring base as well.")
    kind, pit_risk = h["kind"], 2
    assert kind == "DURABLE", (as_of, kind)
    cat3 = (f"(3) The {fy_now} outlook — EPS from continuing operations ${money(eps_now)} ({how}); revenue growth "
            f"{pct_txt(*fwd)} ({fwd_label})" if eg else
            f"(3) The {fy_now} outlook — no EPS range that excludes only one-offs: FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands; "
            f"revenue growth {pct_txt(*fwd)} ({fwd_label})")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day after the {same_day[-1]['quarter']} release, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [s for s in h["eps_sources"].values() if s not in h["sources"]]
           + [s for s in h["shares_sources"].values() if s not in h["sources"]] + fy_ids + rs_ids
           + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + [dividend_src, listing[-1]["source"]] + split_ids)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]} (on AS_OF's share basis, after the 2001 three-for-two split, as every "
                                "per-share fact is" + (", and after the 2013 two-for-one split, every earlier per-share fact restated to "
                                                       "it" if split_ids else "") + ")"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "ps_pct", "internal_pct", "eps_pct", "opm", "opm_bp", "ptm", "ptm_bp",
                   "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = f"Activity: {latest['sales_note']}; {latest['seg_note']}; {latest['margin_note']}; EPS {latest['eps_note']}"
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year's total revenues"
    franchise_q = (f"{latest['quarter'].split()[0]} processing and services revenues {latest['ps_pct']:+.1f}%, "
                   f"{'organic' if org else 'adjusted internal'} growth "
                   f"{latest['internal_pct']:+g}% as stated, operating margin {latest['opm']:.2f}% ({latest['opm_bp']:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_fisv.py from retro/facts/FISV.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); financial-institution processor "
               "signals with Fiserv's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": {pit_risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on AS_OF's share basis) ─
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_note"]}, USD bn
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
PREV_PS         = {R(prev_ps)}   # the previous print's processing and services revenue growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_label}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares_lit(round(latest["diluted_shares_m"] / 1000, 4))}   # diluted shares, bn
GROUPS          = {"[" + ", ".join("(" + ", ".join(R(x) if isinstance(x, str) or x is None else dec_lit(x) for x in g) + ")" for g in h["groups"]) + "]"}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%, processing and services {h['prev_fy_ps_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text}, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/FISV)")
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
        print(f"{d}  {tag:<46}  latest print {q:<8}  OFFSHORE: {stage}")


if __name__ == "__main__":
    main()
