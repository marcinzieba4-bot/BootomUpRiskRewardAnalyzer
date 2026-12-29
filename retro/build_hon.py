#!/usr/bin/env python3
"""
Build HON retrospective models from the dated fact sheet (retro/facts/HON.json).

Honeywell International Inc., NYSE: HON (CIK 773840). The OKE builder with UNH's guides (a fiscal-year EPS range and a fiscal-year sales
guide in dollars) and a Q4 print that extends the history until its 10-K: the same frozen rules (retro method r2), the same weekly dates
and the same market statistics, with Honeywell's own signals and rule-T thresholds (retro/templates/hon_engine.py.tmpl). For each as-of
date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's HON series times its factors after AS_OF, which gives
     the close as traded; the only factor inside the P/E window's reach is none: its 2:1 split of 1997-09-16 precedes it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Honeywell's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "HON"; decided before any HON model
was built or scored):
  - EPS: diluted EPS from continuing operations, each year from the latest filing that reports it, GAAP (no year from 2003 has listed
    one-off items near its income, and Honeywell publishes no annual EPS excluding them). FY2001 and FY2002 are losses with no figure
    excluding only one-offs, and a loss that is not the latest year takes the years before it (the MU and NEM rule), so the history and
    the P/E window start with FY2003 ('pe_window_start' 2003-01-01);
  - current-FY EPS: the midpoint of the latest fiscal-year EPS range (a point where one is stated), from the releases; a guide in words
    gives no field, and with none the last full year's EPS stands (the rollover rule);
  - forward revenue growth: Honeywell guides no next-quarter sales, so method r2's fallback takes the fiscal-year sales guide, in dollars,
    read as growth on the last full year's net sales (the UNH and LLY dollar-level rule); with none, the latest quarter's sales growth
    (the UNP rule);
  - guided margin step: none (no margin guide in any filing); the margin signal uses the latest quarter's pre-tax margin change;
  - dividend: the latest quarterly rate from the first filing that states it in numbers (the Q1 10-Qs), else the vintage's.
The kind is CYCLICAL: each 10-K's risk factors say the Aerospace segment's results are 'directly tied to cyclical industry and economic
conditions' (the class label only). No disruption theme in taxonomy_eras.json is live for a diversified industrial in 2008-2009 (OFFSHORE
is scoped to IT services), so the builder refuses events, a change of name, a split, a distribution and any other live theme until an
encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open; the Friday releases (all but Q2 2009's
Monday) leave no later trading day in their week, so the week's date is the release day, public before the open (the NEE and SCHW
Friday rule). A Q4 print's twelve months extend the history from its release until the 10-K (the UNH and CB builders).

(HON 2014-2017) The same rules carry on: the company's EPS excluding the pension MTM adjustment (FY2016's also excluding the debt
refinancing charge), the fiscal-year guides' midpoints (two 8-Ks' EPS ranges among them), the sales guides in dollars and the segment
margin ranges as the guided step. From the Q3 2016 release Automation and Control Solutions is reported as the two segments it was
realigned into, Home and Building Technologies and Safety and Productivity Solutions, so its signal is their sum (gen_hon_1417.py). The
AdvanSix spin-off (one AdvanSix share for every 25, effective 2016-10-01; Yahoo's 10000:9947 factor of 2016-10-03) is the
'distributions' record: prices stay as traded, the factor undone for the days before it, and the builder refuses dates from Yahoo's
next factor (2018-10-01). ECOMMERCE, STREAMING and ENERGY_TRANSITION go live in 2015 and are read as out of scope, the vintage's
climate-change sentence quoted (and, in the FY2015 and FY2016 10-Ks, its one use of the word cloud), text only.

(HON 2018-2021) The same rules carry on (gen_hon_1821.py): the company's EPS excluding the MTM adjustment and the one-offs each Q4
release lists (the Tax Act charge and its adjustments, the spin-off separation costs, the Garrett-related charges), the fiscal-year
guides' midpoints, the sales guides in dollars and the segment margin ranges. The Garrett Motion and Resideo spin-offs (Yahoo's
1011:1000 of 2018-10-01 and 1032:1000 of 2018-10-29) are 'distributions' records like AdvanSix, so the builder now refuses dates from
Yahoo's next factor (2025-10-30). The Q1 2020 release suspends the FY2020 guidance ('withdrawn'): no earlier field for the year stands
after it. From the FY2019 10-K the history holds the ten fiscal years to the latest one, and a Q4 print's year that would make it
eleven drops the first. The listing moves to Nasdaq on 2021-05-11. EV and CRYPTO go live in 2020 and are read as out of scope on the
10-Ks' own words (text only); from the FY2019 10-K no risk factor calls a business cyclical, so the kind is DURABLE (label only).

(HON 2022-2026) The same rules carry on (gen_hon_2226.py) to FY2023; from FY2024 EPS is GAAP (from continuing operations where
reported), as the company's adjusted EPS also excludes the recurring amortization of acquired intangibles from the second quarter of
2024, and from the Q2 2024 release the guides are the GAAP ranges and the guided margin step is each table's own stated expansion
('seg_margin_step_bp'). From Q1 2024 the Automation and Control signal reads Building Automation plus Industrial Automation, and from Q3
2026 Aerospace is discontinued (n/r). The Solstice Advanced Materials spin-off (Yahoo's 1061:1000 of 2025-10-30) is a 'distributions'
record; the Honeywell Aerospace spin-off and the 1-for-2 reverse split of 2026-06-29, which Yahoo books as one 1907:2000 factor, are a
'distributions' record with its 'split_ratio' (only the distribution's x1.907 is undone) and a 'splits' record (every per-share fact
published before it doubled, every share count halved: on_basis). GENAI and GLP1 go live and are read as out of scope on the 10-Ks' own
words (text only).

Output goes to staging/retrospective/HON until the series is added to the archive (--out archive/retrospective/HON).

Usage
  python3 retro/build_hon.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_hon.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_hon.py 2008-01-25
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/HON/<AS_OF>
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
from build_unp import money, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "HON.json")
ENGINE = os.path.join(HERE, "templates", "hon_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "HON")
SYMBOL = "HON"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"aero": (-17, -8, 1, 18), "acs": (-13, -3, 7, 21), "revenue": (-16, -6, 5, 13),
                     "seg_margin": (-650, -290, 70, 150), "pretax_margin": (-2280, -1140, 10, 1130)}
RULE_T_KEYS = {"aero": (1, False), "acs": (1, False), "revenue": (1, False), "seg_margin": (10, False), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "aero_pct",
              "acs_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note", "seg_note",
              "margin_note", "eps_note", "cash_note", "next_print", "source_title", "fy_actual", "fy_actual_gaap_eps"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_guide_note", "rev_guide_usd_b", "note"}
GUIDE_OPTIONAL = {"seg_margin_guide", "withdrawn",        # (HON 2010-2013) the segment margin range; (HON 2018-2021) a suspension
                  "seg_margin_step_bp"}                     # (HON 2022-2026) the table's own stated expansion: the guided step
YAHOO_FACTORS = {"2016-10-03": 1.0053, "2018-10-01": 1.011, "2018-10-29": 1.032, "2025-10-30": 1.061, "2026-06-29": 0.9535}
STOP = "2026-12-25"     # (HON 2022-2026) every factor of Yahoo's series is encoded (the Solstice and Honeywell Aerospace spin-offs, the
                        # reverse split); YAHOO_FACTORS refuses any new one. No date after 2026-12-24 is built (moved
                        # from 2026-11-28 by "HON 2026 (gap fill)", no new factor)
ENGINE2 = os.path.join(HERE, "templates", "hon2_engine.py.tmpl")   # (HON 2010-2013) bounds_engine(ENGINE): one revenue year
_GROWTH_OLD = '''    (f"Growth vs own history: {FWD_GUIDE_LABEL} {_pct_range(*FWD_GUIDE)} "
     f"vs a {REV_MEDIAN_GROWTH*100:.1f}% {len(REV_YOY)}-yr median", GROWTH_SCORE, 0.20),'''
_GROWTH_NEW = '''    ((f"Growth vs own history: {FWD_GUIDE_LABEL} {_pct_range(*FWD_GUIDE)} "
      f"vs a {REV_MEDIAN_GROWTH*100:.1f}% {len(REV_YOY)}-yr median") if REV_MEDIAN_GROWTH is not None else
     (f"Growth vs own history: {FWD_GUIDE_LABEL} {_pct_range(*FWD_GUIDE)}; no revenue change in the history "
      f"(FY{_RY[0] % 100:02d} only) to compare it with"), GROWTH_SCORE, 0.20),'''


def bounds_engine(engine):
    """(HON 2010-2013) The engine with method r2's bounds rule for a history of one revenue year (the CHTR and AVGO wording): no revenue
    change to take a median of, so the growth factor is neutral. Used only where the history holds one year (from the 8-K of
    2010-11-16 until the Q4 2010 print adds FY2010); every other line is the engine's."""
    edits = [
        ("REV_MEDIAN_GROWTH = _median(REV_YOY)                                                # median revenue growth over the history",
         "REV_MEDIAN_GROWTH = _median(REV_YOY) if REV_YOY else None                          # median revenue growth over the history"),
        ("GROWTH_SCORE    = round(max(-0.5, min(0.5, (FWD_MID - REV_MEDIAN_GROWTH) * 10)), 2)   # 0.1 per pp vs own history",
         "GROWTH_SCORE    = (round(max(-0.5, min(0.5, (FWD_MID - REV_MEDIAN_GROWTH) * 10)), 2)   # 0.1 per pp vs own history\n"
         "                   if REV_MEDIAN_GROWTH is not None else 0.0)                  # no revenue change in the history yet: neutral"),
        (_GROWTH_OLD, _GROWTH_NEW),
        ("# BASE floor, XBULL's BULL floor, no net buyback from one share count. Honeywell's history starts with FY2003 (FY2001 and FY2002\n"
         "# are losses, retro/README.md, \"HON\"), four to six years long, enough to measure every rule; each line is r2's.",
         "# BASE floor, XBULL's BULL floor, no net buyback from one share count, a neutral growth factor from one revenue year\n"
         "# (retro/README.md, \"HON 2010-2013\": from the 8-K of 2010-11-16 FY2008 is distorted and takes the years before it, so the\n"
         "# history is FY2009 alone until the Q4 2010 print). With enough years each line is r2's."),
    ]
    for old, new in edits:
        assert engine.count(old) == 1, old[:60]
        engine = engine.replace(old, new)
    return engine


def fiscal_year(day):
    """Honeywell's fiscal year is the calendar year."""
    return int(day[:4])


def eps_rng(lo, hi):
    """an EPS range: '3.70-3.80'; a point: '2.85'"""
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def usd_rng(lo, hi):
    b = lambda v: f"{v:.1f}"
    return f"about ${b(lo)}B" if lo == hi else f"${b(lo)}-{b(hi)}B"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars)."""
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
    if k in ("aero", "acs"):
        return pct(*r[f"{k}_m"])
    if k == "revenue":
        return pct(*r["sales_m"])
    (x0, x1), (s0, s1) = (r["seg_profit_m"] if k == "seg_margin" else r["pti_m"]), r["sales_m"]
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


def on_basis(facts, as_of):
    """(HON 2022-2026) The fact sheet with every per-share fact on the AS_OF share basis (the shared rule of build_unp.py, with HON's
    fields): a split effective on or before AS_OF divides per-share values published before its effective date by its ratio (the 1-for-2
    reverse split's 0.5: doubled) and multiplies share counts by it. Prints are checked against their raw figures first."""
    f = copy.deepcopy(facts)
    splits = [s for s in f.get("splits", []) if s["effective"] <= as_of]
    if not splits:
        return f
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    note = "; ".join(f"per share x{1 / s['ratio']:g} and share counts x{s['ratio']:g} for the reverse split effective {s['effective']} "
                     f"({s['source']}), on every figure published before it" for s in splits)
    for v in f["history_vintages"]:
        r = k(v["published"])
        v["eps_normalized"] = {y: e / r for y, e in v["eps_normalized"].items()}
        v["diluted_shares_m"] = {y: n * r for y, n in v["diluted_shares_m"].items()}
        v["dividend_annual"] /= r
        if r != 1:
            v["normalization"] = f"{v['normalization']}; {note}"
    for p in f["prints"]:
        r = k(p["published"])
        p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = p["eps_q"] / r, p["eps_q_prior"] / r, p["diluted_shares_m"] * r
        a = p.get("fy_actual")
        if a and r != 1:
            a["eps_normalized"] /= r
            a["diluted_shares_m"] *= r
            a["normalization_note"] = f"{a['normalization_note']} ({note})"
            for x in a.get("restates", {}).values():
                x["eps"] /= r
    for g in f["guides"]:
        r = k(g["published"])
        if r != 1 and g.get("eps_guide"):
            g["eps_guide_note"] = f"{g['eps_guide_note']}; ${eps_rng(*g['eps_guide'])} before the reverse split"
            g["eps_guide"] = [e / r for e in g["eps_guide"]]
    for d in f["dividends"]:
        d["quarterly"] /= k(d["published"])
    return f


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "aero_pct": g(r["aero_prior_m"], r["aero_m"]) if r["aero_m"] is not None else None,   # (HON 2022-2026) discontinued: n/r
            "acs_pct": g(r["acs_prior_m"], r["acs_m"]),
            "segm": mg(r["sp_m"], r["rev_m"]), "segm_bp": round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of >= STOP:
        sys.exit(f"{as_of}: after the last date the build allows ({STOP}); a later date needs Yahoo's factors checked first")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(f, 4) for d, f in yahoo.items() if d > "1998-01-01"} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the "
                                                                                            "encoded ones")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    # (HON 2014-2017) a distribution (the AdvanSix spin-off, one AdvanSix share for every 25 Honeywell shares) is not a split: Yahoo books
    # it as a 10000:9947 split on 2016-10-03, so from that date its factor is undone for the days before it and every price stays as
    # traded (the SO, CMCSA, SPGI and OKE 'distributions' rule; the drop stays in the series); per-share facts are not restated
    dists = [x for x in facts.get("distributions", []) if x["effective"] <= as_of]
    for x in dists:
        assert x["published"] <= as_of and round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "the factor")
        assert yahoo[x["effective"]] == x["yahoo_ratio"][0] / x["yahoo_ratio"][1], (x["effective"], "Yahoo's distribution ratio")
        # (HON 2022-2026) a factor that books a split with the distribution (the 1-for-2 reverse split of 2026-06-29): only the
        # distribution's part is undone, so the earlier days stay on the split-adjusted basis of the per-share facts (on_basis)
        sr = x.get("split_ratio", 1)
        assert sr == 1 or [s["ratio"] for s in facts.get("splits", []) if s["effective"] == x["effective"]] == [sr], (x["effective"], "split")
        px = {d: (tuple(v * yahoo[x["effective"]] / sr for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    for s in [s for s in facts.get("splits", []) if s["effective"] <= as_of]:   # (HON 2022-2026) a split rides on a distribution's factor
        assert any(x["effective"] == s["effective"] and x.get("split_ratio") == s["ratio"] for x in facts["distributions"]), s
    for kind in ("events", "company_names"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the HON builder has no encoding for {kind}; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert f"{y}-12-31" == end, (y, end)
        assert not {d for d in yahoo if v["pe_window_start"] <= d <= as_of} - {x["effective"] for x in dists}, \
            (as_of, "an unencoded split inside the P/E window")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_OPTIONAL, (g["doc"], "a guide field with no encoding yet; decide one first",
                                                                    set(g) ^ GUIDE_KEYS)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts = on_basis(facts, as_of)                     # (HON 2022-2026) the reverse split: per-share facts on the AS_OF basis
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is in the fact sheet for this date")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] > 0, (p["quarter"], "an excluded year needs an encoding first")
            restated = {k: r["eps"] for k, r in a.get("restates", {}).items()}   # (HON 2010-2013) a year the release republishes
            assert set(restated) <= set(h["eps_normalized"]), (p["quarter"], "a restated year outside the history")
            rev_restated = {k: r["revenue_usd_b"] for k, r in a.get("restates", {}).items() if "revenue_usd_b" in r}  # (HON 2022-2026)
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], **restated, y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], **rev_restated, y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}'
                                   + "".join(f'; {r["note"]}, restating it until the 10-K' for r in a.get("restates", {}).values()),
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    ys = sorted(int(k) for k in h["eps_normalized"])
    if len(ys) > 10:   # (HON 2018-2021) the ten fiscal years to the latest one: a Q4 print's year that would make eleven drops the first
        keep = {str(y) for y in ys[-10:]}
        cut = lambda d: {k: v for k, v in d.items() if k in keep}
        h.update(eps_normalized=cut(h["eps_normalized"]), revenue_usd_b=cut(h["revenue_usd_b"]), diluted_shares_m=cut(h["diluted_shares_m"]),
                 eps_first_excluded={}, extended=f'{h["extended"]}; FY{ys[0] % 100:02d} leaves (the ten fiscal years to the latest one)')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev_s = f"FY{max(rev) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = [g for g in guides if g.get("withdrawn")]     # (HON 2018-2021) a suspended guide: no earlier field for the year stands
    live_g = guides[guides.index(wd[-1]) + 1:] if wd else guides
    stated = lambda k: next((g for g in reversed(live_g) if g.get(k) is not None), None)
    ge, gr = stated("eps_guide"), stated("rev_guide_usd_b")
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 4)
        eps_label = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']})"
    elif wd:   # (HON 2018-2021) the year's guide suspended: the last full year's EPS stands
        eps_now = eps_hist[last_fy]
        eps_label = eps_label_short = (f"{fy_e}: the guide suspended ({wd[-1]['doc']}), FY{last_fy % 100:02d}'s ${money(eps_now)} "
                                       "stands")
    else:      # no numeric EPS guide yet: the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        eps_label = eps_label_short = f"{fy_e}: no numeric EPS guide yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if gr:                     # fiscal-year sales guide in dollars, read as growth on the last full year
        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide", f"{fy_now} guide", fy_now
        fwd_kind = (f"fiscal-year sales guide {usd_rng(*gr['rev_guide_usd_b'])} ({gr['doc']}) on {fy_prev_s}'s ${last_rev:.3f}B "
                    "(no next-quarter sales guide)")
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} sales guide midpoint ({gr['doc']})"
    else:                      # no sales guide in numbers: the latest quarter's sales growth stands in (the UNP rule)
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} sales growth (no {fy_now} guide)", f"{latest['quarter'][:2]} sales YoY", latest["quarter"]
        fwd_kind = f"no sales guide in numbers: {latest['quarter']} net sales growth"
        fy_rev_b, fy_rev_label = last_rev * (1 + latest["sales_pct"] / 100), f"the {fwd_label}, applied to the year"
    gm = stated("seg_margin_guide")   # (HON 2010-2013) from Q2 2012 a fiscal-year segment margin range: method r2's guided step
    margin_guided = gm is not None
    gstep = gm.get("seg_margin_step_bp") if gm else None   # (HON 2022-2026) the table's own stated expansion
    fy_margin_base = (round(h["prev_fy_op_margin"] + sum(gstep) / 2 / 100, 3) if gstep else
                      round(sum(gm["seg_margin_guide"]) / 2, 3) if gm else h["prev_fy_op_margin"])
    if guides:
        bits = ([f"EPS ${eps_rng(*ge['eps_guide'])} ({ge['doc']}: {ge['eps_guide_note']})"] if ge else ["no EPS range in numbers"]) + \
               ([f"net sales {usd_rng(*gr['rev_guide_usd_b'])} ({pct_range(*fwd)} on {fy_prev_s}'s ${last_rev:.2f}B; {gr['doc']})"]
                if gr else ["no sales guide in numbers"]) + \
               ([f"segment margin {gm['seg_margin_guide'][0]:.1f}-{gm['seg_margin_guide'][1]:.1f}% ({gm['doc']}), a step of "
                 f"{(fy_margin_base - h['prev_fy_op_margin']) * 100:+.0f}bp on {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%"
                 + (f" (the table's stated expansion, {gstep[0]:+d} to {gstep[1]:+d}bp)" if gstep else "")]
                if gm else ["no margin guide in numbers"]) + \
               [f"{g['doc']}: '{g['quote']}' ({g['note']})" for g in guides[-1:] if g.get("note")]
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet; the latest quarter's sales growth stands in (the UNP rule)"
    margin_comment = (f"True: the {fy_now} segment margin guide ({gm['doc']}), its stated expansion of {gstep[0]:+d} to {gstep[1]:+d}bp on "
                      f"{h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%: method r2's guided step" if gstep else
                      f"True: the {fy_now} segment margin guide ({gm['doc']}), midpoint {fy_margin_base:.2f}% against {h['fy_label']}'s "
                      f"{h['prev_fy_op_margin']:.2f}%: method r2's guided step" if margin_guided else
                      "False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change")
    cat3 = (f"(3) The {fy_now} EPS guide — ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" if ge
            else f"(3) A numeric {fy_now} EPS guide — none yet")

    # ── dividend: the latest declared quarterly rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── listing (display): NYSE: HON ──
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
    # the window: up to ten years, from the day after the FY2002 loss that took the years before it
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a diversified industrial on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                        "GLP1"]), \
        (as_of, "a live theme needs its scope reading for HON first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a diversified industrial"
    theme_summary = "no theme in the registry is live for a diversified industrial on this date; none has dated evidence"
    spun = {x.get("name", "AdvanSix") for x in dists}   # (HON 2018-2021) the businesses distributed by AS_OF
    key_tail = ("Aerospace aftermarket, building controls and process automation carry the base;\n"
                "  turbochargers and specialty materials swing with autos and chemicals.") if "Garrett Motion" not in spun else (
               "Aerospace aftermarket, building controls and process automation carry the base;\n"
               "  specialty materials, UOP and warehouse automation swing with chemicals, refining and capex.")
    if "Honeywell Aerospace" in spun:      # (HON 2022-2026) after the Aerospace spin-off: Honeywell Technologies
        key_tail = ("Building, industrial and process automation carry the base;\n"
                    "  process technology (UOP catalysts, LNG and refining projects) swings with energy capex.")
    elif "Solstice Advanced Materials" in spun:   # (HON 2022-2026) after the Solstice spin-off
        key_tail = ("Aerospace aftermarket, building and process automation carry the base;\n"
                    "  UOP, sensing and warehouse automation swing with refining, LNG and capex.")
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a diversified industrial on this date (OFFSHORE is scoped "
           "to IT services), so the watch list is empty")
    if len(live) > 1:   # (HON 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the OKE, UNH and CB wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        cloud = (f"the 10-K's one use of the word cloud is a cybersecurity risk ('{h['cloud_words']}', text only)" if h.get("cloud_words")
                 else "the 10-K does not use the word cloud")
        if h.get("cloud_text"):   # (HON 2018-2021) the 10-K's several uses of the word cloud, each quoted
            cloud = h["cloud_text"]
        keys = {k for _, k, _ in live}
        tail = ""
        tt = h.get("theme_text")               # (HON 2022-2026) the 10-K's own words for each live theme, quoted
        if tt is not None and "ECOMMERCE" in keys:
            tw = h["theme_words"]
            assert tw["e-commerce"] == 0 and tw["online"] == len(tt.get("online", [])), (as_of, "the 10-K's online words")
            tail += ("; ECOMMERCE's 'distribution' is read as the retail and consumer distribution e-commerce displaces, which Honeywell "
                     "does not run (its distribution business, ADI Global Distribution, left with the Resideo spin-off of 2018-10-29), "
                     + ("and the 10-K's uses of the word online are its own staff training and a cybersecurity risk ('"
                        + "' '".join(tt["online"]) + "'), not shopping (text only)" if tt.get("online")
                        else "and the 10-K never uses the words e-commerce or online"))
        elif "ECOMMERCE" in keys and "Resideo" not in spun:   # (HON 2014-2017) consumer retail distribution; no 10-K says e-commerce
            tail += ("; ECOMMERCE's 'distribution' is read as the retail and consumer distribution e-commerce displaces, which Honeywell "
                     "does not run (its distribution business supplies security and fire products to installers), and the 10-K never "
                     "uses the words e-commerce or online")
        elif "ECOMMERCE" in keys:   # (HON 2018-2021) the distribution business left with Resideo; FY2020's one 'online' quoted
            tw = h.get("theme_words", {})
            assert tw.get("e-commerce") == 0 and tw.get("online") == (1 if h.get("online_words") else 0), (as_of, "the 10-K's words")
            tail += ("; ECOMMERCE's 'distribution' is read as the retail and consumer distribution e-commerce displaces, which Honeywell "
                     "does not run (its distribution business, ADI Global Distribution, left with the Resideo spin-off of 2018-10-29), "
                     + (f"and the 10-K's one use of the word online names online shopping as a source of demand for Honeywell's warehouse "
                        f"automation ('{h['online_words']}'): a supplier to e-commerce, not the retail it displaces (text only)"
                        if h.get("online_words") else "and the 10-K never uses the words e-commerce or online"))
        if "ENERGY_TRANSITION" in keys:   # (HON 2014-2017) out of scope: no reserves, no refining; the 10-K's climate words, text only
            assert h.get("climate_words"), (as_of, "ENERGY_TRANSITION's reading quotes the vintage's climate-change sentence")
            tail += ("; Honeywell holds no oil, gas or coal reserves and refines nothing (UOP licenses process technology to refiners), so "
                     f"ENERGY_TRANSITION is read as out of scope, and the 10-K's own climate words agree: '{h['climate_words']}' "
                     "(text only)")
        if "EV" in keys and tt is not None:   # (HON 2022-2026) the 10-K's own electric-vehicle or electrification words, quoted
            tw = h["theme_words"]
            assert "Garrett Motion" in spun and (tw["electric vehicle"] + tw["electrification"] > 0) == bool(tt.get("ev")), (as_of, "EV")
            tail += ("; EV names auto parts suppliers among those displaced, and Honeywell's auto parts business (Transportation Systems, "
                     "turbochargers) left with the Garrett Motion spin-off of 2018-10-01, "
                     + (f"while the 10-K's electric-vehicle words name its own fleet or its sensors for electric vehicles ('{tt['ev']}'): a "
                        "buyer of or supplier to electric vehicles, not the powertrains they displace, so EV is read as out of scope "
                        "(text only)" if tt.get("ev") else
                        "while the 10-K uses neither the words electric vehicle nor electrification, so EV is read as out of scope "
                        "(text only)"))
        elif "EV" in keys:   # (HON 2018-2021) out of scope: the auto parts business left with Garrett; no electric-vehicle words
            tw = h["theme_words"]
            assert "Garrett Motion" in spun and tw["electric vehicle"] == 0 and tw["electrification"] == 0, (as_of, "EV's reading")
            tail += ("; EV names auto parts suppliers among those displaced, and Honeywell's auto parts business (Transportation Systems, "
                     "turbochargers) left with the Garrett Motion spin-off of 2018-10-01, while the 10-K uses neither the words electric "
                     "vehicle nor electrification, so EV is read as out of scope (text only)")
        if "CRYPTO" in keys:   # (HON 2018-2021) out of scope: no payments, banking or exchange business; no crypto words
            tw = h["theme_words"]
            assert tw["crypto"] == 0 and tw["blockchain"] == 0, (as_of, "CRYPTO's reading")
            tail += ("; CRYPTO names payments networks, banks, exchanges and remittance, none of which Honeywell runs, and the 10-K uses "
                     "neither the word crypto nor blockchain, so it is read as out of scope (text only)")
        if "GENAI" in keys:   # (HON 2022-2026) out of scope: no software seats, services hours, information or content sold
            tw = h["theme_words"]
            ai = (tt or {}).get("ai", [])
            assert (tw.get("artificial intelligence", 0) > 0) == bool(ai), (as_of, "GENAI's reading quotes the 10-K's AI words")
            tail += ("; GENAI names software seats, IT services and BPO hours, professional information, search, education content and "
                     "mobility as what generative AI substitutes, and Honeywell sells automation, process technology and (to its "
                     "spin-off) aerospace products with its own software, so GENAI is read as out of scope, "
                     + ("the 10-K's AI words being its own use of AI in its products or a technology to adopt ('" + "' '".join(ai)
                        + "') (text only)" if ai else "the 10-K not using the words artificial intelligence (text only)"))
        if "GLP1" in keys:    # (HON 2022-2026) out of scope: no food, beverage or medical device business; no GLP-1 words
            tw = h["theme_words"]
            assert tw.get("glp-1", 0) == 0 and tw.get("obesity", 0) == 0, (as_of, "GLP1's reading")
            tail += ("; GLP1 names snacks, beverages and sleep-apnea, diabetes and cardio devices, none of which Honeywell makes, and the "
                     "10-K names neither GLP-1 drugs nor obesity, so it is read as out of scope (text only)")
        names = ("aerospace, building and industrial controls, materials or turbochargers" if "Garrett Motion" not in spun else
                 "aerospace, building and industrial controls, materials, or safety and productivity products")
        if h.get("theme_text") is not None:   # (HON 2022-2026) the 2024 segments, then Honeywell Technologies after the spin-offs
            names = ("building, industrial and process automation or process technology" if "Honeywell Aerospace" in spun else
                     "aerospace, building and industrial automation, process technology or materials")
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a diversified industrial on this date (of the live "
               f"themes, {scopes}: none names {names}; {cloud})"
               f"{tail}, so the watch list is empty")
        theme_summary = ("no theme in the registry is live for a diversified industrial on this date (CLOUD and OFFSHORE are scoped "
                         "to IT); none has dated evidence") if len(live) == 2 else (
                         "no theme in the registry is live for a diversified industrial on this date (CLOUD and OFFSHORE are scoped to "
                         "IT" + "".join(f", {k} to {w}" for k, w in (("ECOMMERCE", "retail and distribution"), ("STREAMING", "pay-TV"),
                                        ("ENERGY_TRANSITION", "reserves and refining"), ("EV", "combustion powertrains and auto parts"),
                                        ("CRYPTO", "payments and banking"), ("GENAI", "software, services and content"),
                                        ("GLP1", "food, beverages and devices")) if k in keys) + "); none has dated evidence")
    kind = h["kind"]
    cat4 = (f"(4) Repositioning and other charges — the gap between segment margin {latest['segm']:.2f}% and pre-tax margin "
            f"{latest['ptm']:.2f}% in {latest['quarter']}: where repositioning, environmental and asbestos charges land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                          "released on AS_OF, not before the open")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day after the {same_day[-1]['quarter']} print, released after the close)")

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides] + [public[i - 1]["source"]]
           + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}" + "".join(f" (days before {x['effective']} as traded"
                                                                           + (", doubled for the reverse split" if x.get("split_ratio") else "")
                                                                           + f", with {x.get('name', 'AdvanSix')})"
                                                                           for x in dists if window[0] < x["effective"])})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "aero_pct", "acs_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q",
                   "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items(), reverse=True))
    activity = (f"Activity: {latest['sales_note']}; {latest['seg_note']}; {latest['margin_note']}; {latest['cash_note']}; "
                f"EPS {latest['eps_note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} segment margin {latest['segm']:.2f}% ({latest['segm_bp']:+.0f}bp YoY), "
                   + (f"Aerospace sales {latest['aero_pct']:+.1f}%" if latest["aero_pct"] is not None else
                    "Aerospace not reported (discontinued)"))
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_hon.py from retro/facts/HON.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); diversified industrial "
               "signals with Honeywell's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": 2,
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

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided segment margin step" if margin_guided else h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_SALES      = {R(prev)}   # the previous print's net sales growth
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, segment margin {h['prev_fy_op_margin']:.2f}%; {franchise_q}")}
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
        fh.write(head + (engine if len(rev) > 1 else bounds_engine(engine)))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/HON)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    with open(ENGINE2, encoding="utf-8") as fh:        # the committed bounds-rule copy must be bounds_engine(ENGINE), line for line
        assert fh.read() == bounds_engine(engine), "hon2_engine.py.tmpl must equal bounds_engine(hon_engine.py.tmpl)"
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<40}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
