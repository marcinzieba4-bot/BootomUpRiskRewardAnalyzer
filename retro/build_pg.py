#!/usr/bin/env python3
"""
Build PG retrospective models from the dated fact sheet (retro/facts/PG.json).

The Procter & Gamble Company, NYSE: PG (CIK 80424). The IBM sibling for a branded consumer products company with a June fiscal year:
the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with P&G's own signals and rule-T
thresholds (retro/templates/pg_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, restatements, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's PG series, split-adjusted to today's shares; no factor
     after 2004-06-21, so the close is the close as traded on every built date, and the 2004 split inside the window is on one basis with
     every per-share figure, all published after it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "PG"; decided before any PG model was built or scored):
  - the fiscal year ends on June 30: a day from July 1 belongs to the next fiscal year (FY2008 is 2007-07-01 to 2008-06-30);
  - EPS: diluted EPS (from continuing operations once a business is discontinued), each year from the latest filing that reports it, the
    ten fiscal years to the latest one, at the company's core EPS where a filing on the same basis prints it (FY2008 $3.41 from the Q4 FY09
    release and FY2009 $3.67, then $3.47 without the pharmaceuticals business from the 8-K of 2009-09-10: 'restatements'); no year meets
    the AAPL FY2002 test or its mirror;
  - a Q4 print's fiscal year ('fy_actual') extends the history from its release until the year's 10-K (the ACN rollover rule);
  - current-FY EPS: the midpoint of the latest numeric EPS range for the year, the figure excluding announced one-offs where a filing gives
    both (the ACN rule: FY2009 adjusted $3.80-3.87, then core $3.62-3.67; FY2010 core), else the range as published (one-offs in: the GAAP
    FY2009 ranges with the Folgers gain, the INTC, LMT and MMM rule); none for the year: the last full year's EPS (the rollover rule);
  - forward revenue growth: the next quarter's organic sales growth range (local currency, method r2's BASE input), else the fiscal year's
    organic range (the ACN fallback), else the latest quarter's organic growth; words keep the last range (the ACN words rule);
  - the fiscal-year operating margin change in basis points is method r2's guided step ('flat' and 'consistent' are 0), measured from the
    last full year's operating margin; a one-sided bound or words keep the last numeric step;
  - dividend: the latest quarterly rate, from the first filing that states it.
The kind is DURABLE (no 10-K of FY2007-FY2013 calls the business cyclical; label only). OFFSHORE (scoped to IT services) and, from
2012-10-30, CLOUD (on-premise hardware and data centers) are the themes in the registry live on these dates: out of P&G's scope, so the
watch list is empty; the builder refuses events, a change of name and any other live theme until an encoding is decided.
From 2010 (retro/README.md, "PG 2010-2013"): core EPS from each 10-K's three-year table on the vintage's basis (the pharmaceuticals business
out from the 8-K of 2010-01-29, the Snacks business out from the FY2012 10-K), the earlier years carried; the FY2014 core EPS growth
range converted on FY13's $4.05; Q1 FY12's statements from its 10-Q (the release prints none).
From 2014 (retro/README.md, "PG 2014-2017"): the Pet Care, Batteries and Beauty Brands businesses discontinued, each year restated from
the first filing that prints it on the new basis ('restatements', revenue only where no core EPS is printed) and the 8-K of 2015-10-26
recasting the FY2015 10-K a vintage of its own; core EPS and organic sales guided in words for FY2015-FY2016 (display only, no field), so a
numeric diluted (all-in GAAP) EPS growth range is the year's EPS guide as published ('basis' GAAP with 'eps_growth', the 2008 rule: one-offs
and discontinued operations in), converted on the base it names; organic sales words ('fy_org_words') keep BASE on the latest quarter;
ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, read on each vintage's 10-K ('theme_reads', printed only once live).
From 2018 (retro/README.md, "PG 2018-2021"): no new encoding; the 8-K of 2018-10-22 recasting the FY2018 10-K for ASU 2017-07 a vintage of
its own; FY2019 at the company's core EPS ($4.52) beside its GAAP $1.43 (the Shave Care impairment); the FY2021 10-K omits Item 6, so its
vintage takes the statements' three years and carries the rest; every fiscal year's core EPS growth range converted on the base it names;
EV (from 2020-01-01) and CRYPTO (from 2020-10-21) read on each vintage's 10-K like the earlier themes.
From 2022 (retro/README.md, "PG 2022-2026"): the FY2022-FY2026 10-Ks omit Item 6 (three statement years each, the rest carried); FY2022
and FY2023 have no core reconciling items, so core equals diluted EPS; a diluted EPS growth range alone on such a base ('basis' GAAP with
'basis_why', which names the reading in place of the 2014-2017 words); a core range stated in dollars used as stated; GENAI (from 2022-11-30)
and GLP1 (from 2023-08-08) read on each vintage's 10-K like the earlier themes.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the
first trading day after it. Every earnings 8-K of 2008-2009 was accepted before the open, except Q2 FY08's (2008-01-31 19:44 ET, after the
close: it counts from 2008-02-01, a Friday, and meets that Friday's close).

Output goes to staging/retrospective/PG until the series is added to the archive (--out archive/retrospective/PG).

Usage
  python3 retro/build_pg.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_pg.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_pg.py 2008-05-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PG/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "PG.json")
ENGINE = os.path.join(HERE, "templates", "pg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PG")
SYMBOL = "PG"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"org": (3, 5, 8, 8), "vol": (3, 5, 7, 10), "sales": (-10, -2, 6, 20), "gross_margin": (-600, -250, 90, 410),
                     "op_margin": (-760, -340, 90, 420)}
RULE_T_KEYS = {"org": (1, False), "vol": (1, False), "sales": (1, False), "gross_margin": (10, False), "op_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "period", "release_time", "raw", "rows", "sales_b", "sales_pct",
              "org_pct", "vol_pct", "gm", "gm_bp", "opm", "opm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "next_print",
              "sales_note", "org_note", "margin_note", "eps_note", "fy_actual", "figures_source"}
RAW_KEYS = {"sales_m", "sales_prior_m", "gm_m", "gm_prior_m", "oi_m", "oi_prior_m", "eps_q", "eps_q_prior", "dil_sh_m", "org_pct",
            "vol_pct", "sales_pct_stated"}
FY_ACTUAL_KEYS = {"fy", "fy_label", "eps", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "margin", "margin_note", "pretax_margin",
                  "pretax_note", "gross_margin", "tax_rate", "tax_note", "sales_growth", "note"}
FY_ACTUAL_OPT = {"core_rows"}
GUIDE_BASE = {"kind", "fy", "published", "source", "doc", "quote"}
GUIDE_KINDS = {"eps": {"eps_guide", "basis", "note", "gaap_guide", "gaap_quote", "eps_growth", "growth_base", "gaap_growth", "gaap_base",
                       "growth_note", "basis_why"}, "fy_org_words": {"why"},
               "fy_org": {"org_pct"}, "fy_sales": {"sales_pct"}, "margin": {"step_bp", "note"}, "margin_words": {"why"},
               "q_org": {"quarter", "org_pct"}, "q_words": {"quarter", "why"}, "eps_words": {"why", "gaap_words"}}
# the registry themes live by 2026-11-27 and P&G's reading of each (retro/README.md, "PG", "PG 2010-2013", "PG 2014-2017", "PG 2018-2021",
# "PG 2022-2026"): none covers its business
THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
# Yahoo's factors: the 2:1 splits of 1992-06-15, 1997-09-22 and 2004-06-21 (the 'splits' records); any later factor refuses the dates from it
YAHOO_FACTORS = {"1992-06-15": 2.0, "1997-09-22": 2.0, "2004-06-21": 2.0}


def fiscal_year_end(n):
    return dt.date(n, 6, 30)


def fiscal_year(day):
    d = dt.date.fromisoformat(day)
    return d.year + 1 if d.month >= 7 else d.year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars), or the stated organic percent."""
    if k in ("org", "vol"):
        assert f"{r['pct']}%" in r["text"], (k, "the stated figure is not in its sentence or row")
        return float(r["pct"])
    if k == "sales":
        a, b = r["sales_m"]
        return round((b / a - 1) * 100 + 0.0, 2)
    (x0, x1), (s0, s1) = (r["gm_m"] if k == "gross_margin" else r["oi_m"]), r["sales_m"]
    return round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            if y != "rows":
                assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) == (4 if k in ("org", "vol") else 10), (k, "rule T reads FY1998-FY2007 (the organic measures FY2004-FY2007)")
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
    mg = lambda x, s: round(x / s * 100 + 0.0, 2)
    want = {"sales_b": round(r["sales_m"] / 1000, 3), "sales_pct": g(r["sales_prior_m"], r["sales_m"]),
            "org_pct": float(r["org_pct"]), "vol_pct": float(r["vol_pct"]),
            "gm": mg(r["gm_m"], r["sales_m"]), "gm_bp": round((mg(r["gm_m"], r["sales_m"]) - mg(r["gm_prior_m"], r["sales_prior_m"])) * 100, 1),
            "opm": mg(r["oi_m"], r["sales_m"]), "opm_bp": round((mg(r["oi_m"], r["sales_m"]) - mg(r["oi_prior_m"], r["sales_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert round(r["sales_m"] / r["sales_prior_m"] * 100 - 100) == r["sales_pct_stated"], (p["quarter"], "stated growth and the table differ")
    pc = lambda n: {f"{n}%", f"({-n})%" if n < 0 else f"{n}%", "—%" if n == 0 else f"{n}%", "-%" if n == 0 else f"{n}%"}
    assert (any(x in p["rows"]["organic"] for x in pc(r["org_pct"])) or (r["org_pct"] == 0 and "unchanged" in p["rows"]["organic"])) \
        and any(x in p["rows"]["volume"] for x in pc(r["vol_pct"])), (p["quarter"], "organic rows")
    a = p.get("fy_actual")
    if a:
        assert FY_ACTUAL_KEYS <= set(a) <= FY_ACTUAL_KEYS | FY_ACTUAL_OPT and p["q"] == 4 and a["fy"] == p["fy"] and a["eps"] > 0, \
            (p["quarter"], "full-year actuals")


def shares_lit(x):
    """repr(x), with a digit separator where its four decimals would read as a calendar year (0.2092 is written 0.209_2), so the
    validator's year scan sees no false later year; the value is unchanged."""
    t = repr(x)
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d\.(19|20)\d\d", t) else t


def num_lit(x, as_of):
    """repr(x), with a digit separator where a number reads as a calendar year after AS_OF's (2095.0 is written 2_095.0)."""
    t = repr(x)
    m = re.fullmatch(r"()((?:19|20)\d\d)(\.\d+)?", t) if isinstance(x, (int, float)) and not isinstance(x, bool) else None
    return f"{m.group(1)}{m.group(2)[0]}_{m.group(2)[1:]}{m.group(3) or ''}" if m and m.group(2) > as_of[:4] else t


def pct_txt(lo, hi):
    if lo < 0:
        return f"{lo:g}%" if lo == hi else f"{lo:g}% to {hi:g}%"
    return f"{lo:g}%" if lo == hi else f"{lo:g}-{hi:g}%"


def bp_txt(lo, hi):
    if lo == hi == 0:
        return "flat"
    return f"{lo:+g}bp" if lo == hi else f"{lo:+g} to {hi:+g}bp"


def fq_label(fy, q):
    return f"Q{q} FY{fy % 100:02d}"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    splits = {s["effective"]: s for s in facts["splits"] if s.get("published", "") <= as_of}
    encoded = set(splits) | {x["effective"] for x in facts.get("distributions", [])}
    unencoded = sorted(d for d in yahoo if d not in encoded)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    for d, s in splits.items():
        assert round(yahoo[d], 4) == s["ratio"], (d, "a split's ratio differs from Yahoo's")
    assert not [x for x in facts.get("distributions", []) if x["effective"] <= as_of], (as_of, "a distribution needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded on AS_OF
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    last_split = max(d for d in splits if d <= as_of)
    src_pub = lambda x: facts["sources"][x]["published"]
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        # every EPS figure is on the share basis of the last split (each was published after it); share counts published before it are
        # multiplied by it below (the on_basis helper of NVDA, CRM and ADBE)
        for y, sid_ in v["eps_sources"].items():
            assert src_pub(sid_) > last_split, (y, sid_, "a per-share figure on a pre-split basis")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert g.get("kind") in GUIDE_KINDS and GUIDE_BASE <= set(g) <= GUIDE_BASE | GUIDE_KINDS[g["kind"]], \
            (g.get("doc"), "a guide field with no encoding yet; decide one first")
        assert src_pub(g["source"]) <= g["published"], (g["doc"], "a guide before its source")
        if "eps_growth" in g:      # a growth range on the last full year's EPS, converted (the UPS 'eps_growth' rule)
            lo, hi = g["eps_growth"]
            assert g["eps_guide"] == [round(g["growth_base"] * (1 + lo / 100), 4), round(g["growth_base"] * (1 + hi / 100), 4)], g["doc"]
            if "gaap_growth" in g:
                glo, ghi = g["gaap_growth"]
                assert g["gaap_guide"] == [round(g["gaap_base"] * (1 + glo / 100), 4), round(g["gaap_base"] * (1 + ghi / 100), 4)], g["doc"]
            else:              # a diluted (all-in GAAP) growth range alone: the only numeric EPS figure in its filing (PG 2014-2017)
                assert g["basis"] == "GAAP" and "gaap_guide" not in g, g["doc"]
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                                   # a print public on AS_OF must match its raw (as published) figures
        assert src_pub(p["source"]) <= p["published"], (p["quarter"], "a print before its source")
        check_print(p)
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    split_ratio = lambda sid_: math.prod(s["ratio"] for d, s in splits.items() if src_pub(sid_) < d)
    doubled = sorted(y for y, sid_ in h["shares_sources"].items() if split_ratio(sid_) != 1)
    h["diluted_shares_m"] = {y: round(n * split_ratio(h["shares_sources"][y]), 3) for y, n in h["diluted_shares_m"].items()}
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    margins = {int(k): v for k, v in h["op_margins"].items()}
    # a Q4 print's fiscal-year actuals extend the annual history from its release until the year's 10-K (the ACN rollover rule)
    fy_ids = []
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] in reported(h) or a["fy"] < max(reported(h)):
            continue
        y = str(a["fy"])
        h["eps_normalized"][y], h["eps_gaap"][y] = a["eps"], a["eps_gaap"]
        margins[a["fy"]] = a["margin"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h["eps_sources"][y] = h["revenue_sources"][y] = h["shares_sources"][y] = p["source"]
        h["fiscal_year_ends"][y] = f"{y}-06-30"
        h.update(fy_label=a["fy_label"], prev_fy_op_margin=a["margin"], prev_fy_op_margin_note=a["margin_note"],
                 check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_note"], tax_rate=a["tax_rate"], tax_note=a["tax_note"],
                 prev_fy_sales_growth=a["sales_growth"], gross_margin=a["gross_margin"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}')
        fy_ids.append(p["source"])
        for d in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    # a filing after the vintage that first prints a year on a new basis (core EPS; the pharmaceuticals business out), until a 10-K
    rs_ids = []
    for r in [r for r in facts["restatements"] if h["published"] < r["published"] <= as_of]:
        assert set(r) <= {"published", "source", "eps", "revenue_usd_b", "rows", "why", "note"}, (r["published"], "a restatement field")
        for y, e in r["eps"].items():
            if y in h["eps_normalized"]:
                h["eps_normalized"][y] = e
                h["eps_sources"][y] = r["source"]
        for y, b in r.get("revenue_usd_b", {}).items():
            if y in h["revenue_usd_b"]:
                h["revenue_usd_b"][y] = b
                h["revenue_sources"][y] = r["source"]
        h["normalization"] += f"; {r['why']} ({r['source']}, {r['published']})"
        rs_ids.append(r["source"])
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for p in prints:                                   # a Q4 print in scope has its year in the history (its own or the 10-K's)
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the PG builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_seg = (public[i - 1]["org_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = fq_label(latest["fy"] + (1 if nq == 4 else 0), nq % 4 + 1)
    gl = [g for g in facts["guides"] if g["published"] <= as_of]
    guide_ids = []

    # ── current-FY EPS: the latest numeric range for the year (midpoint; the figure without announced one-offs where the filing gives
    # both), else the last full year's EPS ──
    egs = [g for g in gl if g["kind"] == "eps" and g["fy"] == cur_fy]
    if egs:
        eg = egs[-1]
        lo, hi = eg["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        basis = {"GAAP": "diluted EPS", "adjusted": "adjusted EPS", "core": "core EPS", "continuing": "EPS from continuing operations",
                 "ex_gain": "diluted EPS excluding the Snacks gain"}[eg["basis"]]
        how = f"the {eg['doc']}'s {basis} ${money(lo)}-{money(hi)}, midpoint"
        if "eps_growth" in eg and eg["basis"] == "GAAP":
            how = (f"the {eg['doc']}'s all-in {basis} growth of {pct_txt(*eg['eps_growth'])} on {eg['growth_note']} = ${lo:.4f}-{hi:.4f}, "
                   "midpoint (converted, the UPS 'eps_growth' rule; as published, one-offs and discontinued operations in: "
                   + eg.get("basis_why", "the only numeric EPS figure in that filing, its core outlook words") + ")")
        elif "eps_growth" in eg:
            how = (f"the {eg['doc']}'s {basis} growth of {pct_txt(*eg['eps_growth'])} on {eg['growth_note'].split(' and ')[0]}"
                   f" = ${lo:.4f}-{hi:.4f}, midpoint (converted, the UPS 'eps_growth' rule; reported EPS growth "
                   f"{pct_txt(*eg['gaap_growth'])} on ${eg['gaap_base']:.2f})")
        elif "gaap_guide" in eg:
            how += (f" (the figure excluding the announced one-offs, the ACN rule; diluted ${money(eg['gaap_guide'][0])}-"
                    f"{money(eg['gaap_guide'][1])})")
        elif eg["basis"] == "GAAP" and "note" in eg:
            how += " (as published, its stated one-offs in: no figure without them in that filing)"
        eps_label = f"{fy_e}: EPS guide, {how} = ${money(eps_now)}"
        guide_ids.append(eg["source"])
    else:
        eg = None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS range for the year in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)"
    eps_txt = (f"EPS ${money(eps_now)} from the {eg['doc']}: '{eg['quote']}'" + (f" (diluted: '{eg['gaap_quote']}')" if "gaap_quote" in eg else "")
               + (f" ('{eg['note']}')" if "note" in eg else "")) if eg else f"no EPS range for the year (FY{last_fy % 100:02d}'s ${money(eps_now)} stands)"
    ews = [g for g in gl if g["kind"] == "eps_words" and g["fy"] == cur_fy]
    if ews and (not eg or ews[-1]["published"] > eg["published"]):
        eps_txt += (f"; shown only: '{ews[-1]['quote']}'" + (f" and '{ews[-1]['gaap_words']}'" if "gaap_words" in ews[-1] else "")
                    + f" ({ews[-1]['doc']}, {ews[-1]['why']})")
        guide_ids.append(ews[-1]["source"])

    # ── forward revenue growth: the next quarter's organic sales range, else the fiscal year's, else the latest quarter's ──
    qg = [g for g in gl if g["kind"] == "q_org" and g["quarter"] == next_q]
    qw = [g for g in gl if g["kind"] == "q_words" and g["quarter"] == next_q]
    fg = [g for g in gl if g["kind"] == "fy_org" and g["fy"] == cur_fy]
    fw = [g for g in gl if g["kind"] == "fy_org_words" and g["fy"] == cur_fy]
    sg = [g for g in gl if g["kind"] == "fy_sales" and g["fy"] == cur_fy]
    if qg:
        q = qg[-1]
        fwd = list(q["org_pct"])
        fwd_label, fwd_short, fwd_period = f"{next_q} organic sales guide", f"{next_q[:2]} organic guide", next_q
        rev_txt = f"BASE takes the {q['doc']}'s next-quarter organic sales range: '{q['quote']}'"
        guide_ids.append(q["source"])
        if qw and qw[-1]["published"] > q["published"]:
            rev_txt += f"; shown only: '{qw[-1]['quote']}' ({qw[-1]['doc']}, {qw[-1]['why']})"
            guide_ids.append(qw[-1]["source"])
    elif fg:
        q = fg[-1]
        fwd = list(q["org_pct"])
        fwd_label, fwd_short, fwd_period = (f"{fy_now} organic sales guide (no {next_q} guide)", f"{fy_now} organic guide", fy_now)
        rev_txt = f"no {next_q} organic guide, so BASE takes the {q['doc']}'s fiscal-year organic sales range: '{q['quote']}' (the ACN rule)"
        guide_ids.append(q["source"])
    else:
        fwd = [latest["org_pct"]] * 2
        fwd_label, fwd_short, fwd_period = (f"no organic sales guide, {latest['quarter']} organic sales growth", f"{latest['quarter'][:2]} organic",
                                            latest["quarter"])
        rev_txt = f"no organic sales guide (BASE takes {latest['quarter']}'s organic sales growth, {latest['org_pct']:+g}%)"
        if fw:
            rev_txt = (f"no numeric organic sales guide (BASE takes {latest['quarter']}'s organic sales growth, {latest['org_pct']:+g}%); "
                       f"shown only: '{fw[-1]['quote']}' ({fw[-1]['doc']}, {fw[-1]['why']})")
            guide_ids.append(fw[-1]["source"])
    if qg and fg:
        rev_txt += f"; fiscal year: '{fg[-1]['quote']}' ({fg[-1]['doc']})"
        guide_ids.append(fg[-1]["source"])
    rev_now = h["revenue_usd_b"][str(last_fy)] if str(last_fy) in h["revenue_usd_b"] else h["revenue_usd_b"][max(h["revenue_usd_b"])]
    if sg:
        sgr = sg[-1]["sales_pct"]
        fy_rev = rev_now * (1 + sum(sgr) / 2 / 100)
        fy_rev_label = f"the {sg[-1]['doc']}'s {fy_now} net sales growth {pct_txt(*sgr)}"
        guide_ids.append(sg[-1]["source"])
    else:
        fy_rev = rev_now * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} net sales range)"

    # ── margin: the fiscal year's operating margin change (basis points) is the guided step, from the last full year's margin ──
    mgs = [g for g in gl if g["kind"] == "margin" and g["fy"] == cur_fy]
    mws = [g for g in gl if g["kind"] == "margin_words" and g["fy"] == cur_fy]
    prev_margin = margins[last_fy]
    prev_margin_note = h["prev_fy_op_margin_note"]
    if mgs:
        m = mgs[-1]
        step = sum(m["step_bp"]) / 2
        fy_margin_base = round(prev_margin + step / 100, 4)
        margin_guided = True
        margin_comment = (f"True: the {m['doc']}'s fiscal-year operating margin change, {bp_txt(*m['step_bp'])} on FY{last_fy % 100:02d}'s "
                          f"{prev_margin:.2f}% = {fy_margin_base:.2f}%")
        mtxt = f"operating margin: '{m['quote']}' ({bp_txt(*m['step_bp'])}, a guided step to {fy_margin_base:.2f}%)"
        if "note" in m:
            mtxt += f" ('{m['note']}')"
        guide_ids.append(m["source"])
        if mws and mws[-1]["published"] > m["published"]:
            mtxt += f"; shown only: '{mws[-1]['quote']}' ({mws[-1]['doc']}, {mws[-1]['why']})"
            guide_ids.append(mws[-1]["source"])
    else:
        fy_margin_base = prev_margin
        margin_guided = False
        margin_comment = "False: no operating margin guide for the year, so no guided step; the signal uses the latest quarter's change"
        mtxt = "no operating margin guide"
    guide_text = f"{fy_now}: {rev_txt}; {mtxt}; {eps_txt}"

    # ── dividend: the latest quarterly rate ──
    dv = [d for d in facts["dividends"] if d["published"] <= as_of]
    assert dv, (as_of, "no dividend in scope")
    dividend, dividend_note, dividend_src = dv[-1]["quarterly"] * 4, dv[-1]["note"], dv[-1]["source"]

    # ── listing (display): NYSE: PG ──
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

    # ── era-dependent text, from facts only: OFFSHORE is the one theme live on these dates, scoped to IT services ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] == THEMES_READ[:len(live)], (as_of, "a live theme needs its scope reading for PG first", live)
    why = (h["why"] + "; live themes: " + "; ".join(f"{k} (from {lf}), scoped to '{sc}'" for lf, k, sc in live)
           + ": not P&G's business (a consumer products company), so the watch list is empty"
           + (f"; {h['theme_note']}" if "theme_note" in h and len(live) > 1 else "")
           + "".join(f"; {k} read on the vintage's 10-K: {h['theme_reads'][k]}" for _, k, _ in live if k in h.get("theme_reads", {})))
    assert "theme_reads" not in h or all(k in h["theme_reads"] for _, k, _ in live if k != "OFFSHORE"), (as_of, "a live theme unread")
    watch, factors = [], []
    sig_name, trigger = "Disruption: none live in scope", "A registry theme comes to cover consumer products"
    theme_summary = "no disruption theme in the registry is live for a consumer products company on this date"
    stage = "none in scope"
    key_tail = ("Brands, pricing and productivity carry the margin; the bear needs\n"
                "  volume losses that pricing and savings cannot cover.")
    kind, pit_risk = h["kind"], 2
    assert kind == "DURABLE", (as_of, kind)
    cat3 = (f"(3) The {fy_now} outlook — EPS ${money(eps_now)} ({'guided' if eg else 'last full year'}); organic sales {pct_txt(*fwd)} "
            f"({fwd_short}); " + (f"operating margin {bp_txt(*mgs[-1]['step_bp'])}" if margin_guided else "no operating margin guide"))
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {h['fcf_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1]["release_time"]
        assert f"after the close: counts from {as_of}" in rt or "public before that day's open" in rt, \
            (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = (f"(first close after the {same_day[-1]['quarter']} release, accepted after the prior close)" if "after the close" in rt
               else f"(day of the {same_day[-1]['quarter']} release, public before the open)")

    company = h["company"]
    ids = (list(h["sources"]) + fy_ids + rs_ids + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src, listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]} (on today's share basis, after the 2004 two-for-one split, as every "
                                "per-share figure is)"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "org_pct", "vol_pct", "gm", "gm_bp", "opm", "opm_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    shares_note = h["shares_note"] + (f"; FY{doubled[0][2:]}-FY{doubled[-1][2:]} doubled for the 2004 two-for-one split" if doubled else "")
    activity = f"Activity: {latest['sales_note']}; {latest['org_note']}; {latest['margin_note']}; EPS {latest['eps_note']}"
    franchise_q = (f"{latest['quarter'].split()[0]} organic sales {latest['org_pct']:+.0f}%, organic volume {latest['vol_pct']:+.0f}%, "
                   f"gross margin {latest['gm']:.2f}% ({latest['gm_bp']:+.0f}bp)")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_pg.py from retro/facts/PG.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); branded consumer products "
               "signals with P&G's rule-T thresholds; fiscal year ends June 30")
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}; fiscal years end June 30) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = ''
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {"{" + ", ".join(f"{y}: {num_lit(round(v, 3), as_of)}" for y, v in shares.items()) + "}"}   # {shares_note}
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
PREV_SEG        = {R(prev_seg)}   # the previous print's organic sales growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_label}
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/PG)")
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
        print(f"{d}  {tag:<46}  latest print {q:<8}  themes: {stage}")


if __name__ == "__main__":
    main()
