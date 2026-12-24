#!/usr/bin/env python3
"""
Build ISRG retrospective models from the dated fact sheet (retro/facts/ISRG.json).

Intuitive Surgical, Inc., Nasdaq: ISRG (CIK 1035267), the maker of the da Vinci Surgical System. The TMO sibling for a surgical
robotics company: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with Intuitive
Surgical's own signals and rule-T thresholds (retro/templates/isrg_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and repurchase programs whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's series records the 1-for-2 reverse split
     of 2003-07-01 (the fact sheet's split record; every per-share figure a model reads was published after it) and three-for-one splits
     on 2017-10-06 and 2021-10-05, which follow every date of 2008-2009 and are undone (Yahoo's close x9); the builder refuses a date on
     or after a factor that has no split record,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "ISRG"; decided before any ISRG model was built or scored):
  - EPS: GAAP diluted EPS, each year from the latest filing that reports it (the releases' non-GAAP measures of 2006 and Q1 2007
    remove stock-based compensation, which recurs: the AVGO, PFE, V and AMGN rule; no filing publishes a year excluding only one-offs);
    FY2003 and every earlier year are losses, and the last loss year takes the years before it (the MU FY2003 rule), so the history and
    the P/E window start with FY2004 (2004-01-01); FY2005 is kept at $2.51 with its one-time deferred tax benefit (the mirror test not
    met);
  - current-FY EPS: no filing gives an EPS guide (the outlook is given on the earnings calls), so the last full year's GAAP EPS stands
    (the rollover rule);
  - forward revenue growth: the next quarter's guide where a filing gives one (the 8-K of 2009-01-07's preliminary Q4 2008 revenue, an
    estimate for the quarter just ended read as its guide: the TMO and AMD rule), else the fiscal-year revenue guide (the same 8-K's
    'approximately 15%' for 2009), else the latest quarter's revenue growth as reported (no currency or organic figure is stated);
  - guided margin step: none (no margin guide in any filing of the range);
  - dividend: none ("We have never declared or paid any cash dividends.", each 10-K).
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule). The kind is DURABLE: no Intuitive
Surgical 10-K of FY2006-FY2008 calls its business cyclical (the MU, CAT and MMM rule). No disruption theme in taxonomy_eras.json is live
for a medical device company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, and any other live theme,
until an encoding is decided.

From 2010 (retro/README.md, "ISRG 2010-2013"): four more vintages (the FY2009-FY2012 10-Ks, Item 6's five years with the years back to
FY2004 carried from the latest earlier vintage, 'carried_from'); GAAP diluted EPS every year (FY09 $5.93 to FY12 $15.98, the 2012
discrete tax benefits under the mirror test); still no EPS or revenue guide for a year in any filing, so the last full year's EPS stands
and BASE is the latest quarter's revenue growth as reported, but for the 8-K of 2013-07-08's preliminary second quarter revenue (an
estimate for the quarter just ended, read as its guide on the date before the Q2 2013 print); the repurchase authorizations of 2010-2013
and the 2013 accelerated repurchase are text; from CLOUD's 2012-10-30 the 'why' quotes every live theme's scope (CLOUD and OFFSHORE are
scoped to IT; no Intuitive Surgical 10-K contains the word 'cloud').

From 2014 (retro/README.md, "ISRG 2014-2017"): four more vintages (the FY2013-FY2016 10-Ks), each the ten fiscal years to the latest
one, and a Q4 print's year drops the first (FY2004 and the FY2003 loss note leave with the Q4 2014 print: the HON, UPS, WM and TMO
rule); FY2012 and FY2013 at the company's figures excluding only the one-time tax benefits (the Q4 2013 release, the first filing that
prints them: the ACN rule; a Q4 print's 'restates' replaces an earlier year from its date), GAAP from FY2014 (the non-GAAP measures from
Q2 2014 also remove share-based compensation and intangible amortization, which recur); the preliminary-results 8-Ks' revenue
estimates for the quarter just ended are that quarter's guide (Q4 2013, Q1 2014, Q4 2014-Q4 2016) and the next year's procedure growth
estimates are display only (a volume component); the three-for-one split effective 2017-10-06 (Yahoo's date) is a split record
(on_basis: per-share facts published before it divided by 3); from ECOMMERCE's 2015-01-01 the 'why' adds the vintage's reading of its
10-K's words for the later themes (ECOMMERCE, STREAMING and ENERGY_TRANSITION: none names a medical device company).

From 2018 (retro/README.md, "ISRG 2018-2021"): four more vintages (the FY2017-FY2020 10-Ks), each year carried from an earlier vintage
keeping its own publication date (eps_published, shares_published), so on_basis restates it for the splits after it; FY2016-FY2017
restated for ASC 606 from the FY2018 10-K (FY2017 from the Q4 2018 release's twelve-month statement, its 'restates'); GAAP every year
(the releases' non-GAAP measures still remove recurring items); a year-ago loss quarter (Q4 2017) measures EPS growth on its absolute
value (the CAT rule); the January preliminary revenue estimates for the quarter just ended stay that quarter's guide, the procedure
growth estimates display only, and the 8-K of 2020-04-08 withdraws the 2020 one ('withdrawn', display only); the three-for-one split
effective 2021-10-05 is the third split record; from EV's 2020-01-01 and CRYPTO's 2020-10-21 the 'why' adds the vintage's reading of
its 10-K's words for them (later_theme_note).

From 2022 (retro/README.md, "ISRG 2022-2026"): five more vintages (the FY2021-FY2025 10-Ks reserve Item 6, so each takes its statement
of income's three years and carries the rest); GAAP every year (FY21 $4.66 to FY25 $7.87, each kept by the one-off tests); still no EPS
or revenue guide for a year, so the last full year's EPS stands; the January preliminary revenue estimates stay the quarter's guide and
the procedure growth estimates display only, and from the Q4 2024 release each release files the year's outlook: the procedure growth
estimate and non-GAAP gross margin and operating expense growth outlooks ('cost_outlook', components: display only, no field); the
acquisition of the da Vinci and Ion distribution businesses is text ('deals': pending from the Q4 2024 release's 8-K, completed from the
8-K of 2026-03-02); from GENAI's 2022-11-30 the 'why' adds the vintage's reading of its 10-K's AI words (genai_note: out of scope), and
from GLP1's 2023-08-08 GLP1 is read as in scope (its scope names diabetes devices; the 10-Ks name bariatric surgery for morbid obesity
and its secondary effects, such as diabetes) and joins the watch list, company-acknowledged with no market read, from the first 10-K
that names weight loss drugs reducing da Vinci bariatric procedures (glp1_acknowledged, the FY2023 10-K; the PEP and SBUX GLP1 rule:
text only).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2013 was accepted after the close except Q1 2009's (06:37 ET).

Output goes to staging/retrospective/ISRG until the series is added to the archive (--out archive/retrospective/ISRG).

Usage
  python3 retro/build_isrg.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_isrg.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_isrg.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_isrg.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_isrg.py --weekly 2022-01-03 2026-12-11
  python3 retro/build_isrg.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ISRG/<AS_OF>
"""
import argparse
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
from build_unp import money, on_basis, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "ISRG.json")
ENGINE = os.path.join(HERE, "templates", "isrg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ISRG")
SYMBOL = "ISRG"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"ia": (43, 65, 86, 102), "systems": (-8, 10, 28, 65), "sales": (-9, 27, 64, 161),
                     "gross_margin": (-760, -100, 550, 2260), "op_margin": (-1800, -140, 1510, 10810)}
RULE_T_KEYS = {"ia": (1, False), "systems": (1, False), "sales": (1, False), "gross_margin": (10, False), "op_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "ia_pct",
              "sys_pct", "gm", "gm_bp", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "rows",
              "next_print", "note", "fy_actual"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "rev_growth", "rev_basis", "q_rev_guide", "call_note", "procedure_growth",
              "revenue_words", "withdrawn",
              "cost_outlook", "procedure_words"}   # (ISRG 2022-2026) display only, beside a procedure growth estimate
LATER_FACTORS = {"2017-10-06": 3.0, "2021-10-05": 3.0}   # Yahoo's split factors after the 2003 reverse split


def fiscal_year(day):
    return int(day[:4])            # the calendar year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k in ("ia", "systems"):
        a0, a1 = r["amount_m"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    if k == "sales":
        a0, a1 = r["revenues_k"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    (o0, o1), (a0, a1) = r["gp_k" if k == "gross_margin" else "oi_k"], r["revenues_k"]
    assert r["margin_pct"] == [round(o0 / a0 * 100, 2), round(o1 / a1 * 100, 2)], (k, r)
    m0, m1 = r["margin_pct"]
    return round((m1 - m0) * 100 + 0.0, 1)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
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
    mg = lambda a, b: round(a / b * 100, 2)
    g, g0 = mg(r["gp_m"], r["rev_m"]), mg(r["gp_prior_m"], r["rev_prior_m"])
    m, m0 = mg(r["oi_m"], r["rev_m"]), mg(r["oi_prior_m"], r["rev_prior_m"])
    t, t0 = mg(r["pti_m"], r["rev_m"]), mg(r["pti_prior_m"], r["rev_prior_m"])
    gr = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": gr(r["rev_m"], r["rev_prior_m"]), "ia_pct": gr(r["ia_m"], r["ia_prior_m"]),
            "sys_pct": gr(r["sys_m"], r["sys_prior_m"]), "gm": g, "gm_bp": round((g - g0) * 100, 1), "opm": m,
            "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1), "eps_q": r["eps_q"],
            "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
            # (ISRG 2018-2021) a year-ago loss quarter: EPS growth on its absolute value (the CAT rule; no earlier print has one)
            "eps_pct": gr(r["eps_q"], r["eps_q_prior"]) if r["eps_q_prior"] > 0 else
            round((r["eps_q"] - r["eps_q_prior"]) / abs(r["eps_q_prior"]) * 100 + 0.0, 1)}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    later = {d: round(f, 4) for d, f in yahoo.items() if d > as_of}
    assert later == {d: f for d, f in LATER_FACTORS.items() if d > as_of}, (as_of, "Yahoo's factors after AS_OF differ from the "
                                                                                    "encoded ones", later)
    assert {d: round(f, 4) for d, f in yahoo.items() if d > "2003-07-01"} == LATER_FACTORS, (as_of, "a Yahoo factor with no encoding")
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"]}, \
        (as_of, "an unencoded split")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factor: the price as traded
    assert not facts.get("distributions"), "a distribution needs its encoding first"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        for qg in g.get("q_rev_guide", []):        # a quarter's revenue growth (an estimate for a quarter just ended: its guide)
            assert set(qg) == {"quarter", "pct", "basis"} and qg["pct"][0] <= qg["pct"][1], (g["doc"], qg)
        assert "procedure_growth" not in g or not ({"rev_growth", "q_rev_guide"} & set(g)), (g["doc"], "display only: a guide of its own")
        assert "withdrawn" not in g or set(g) == {"fy", "published", "source", "doc", "quote", "withdrawn"}, (g["doc"], "a withdrawal alone")
        assert not ({"cost_outlook", "procedure_words"} & set(g)) or "procedure_growth" in g, (g["doc"], "display only, with procedures")
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    assert not [d for d in facts["dividends"] if d["published"] <= as_of], "a dividend needs its encoding first"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the ISRG builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] > 0, (as_of, p["quarter"], "a loss year needs its encoding first")
            h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT, NEE, MMM and TMO encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"],
                     prev_fy_op_margin_note=f'FY{y[2:]} income from operations on revenue, as reported ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_ia_growth=a["ia_growth"], prev_fy_sys_growth=a["sys_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
            for y0, e0 in a.get("restates", {}).items():   # (ISRG 2014-2017) an earlier year the release prints anew, from its date
                assert y0 in h["eps_normalized"], (as_of, p["quarter"], y0)
                h["eps_normalized"] = {**h["eps_normalized"], y0: e0}
            old = [k for k in h["eps_normalized"] if int(k) <= a["fy"] - 10]
            if old:     # (ISRG 2014-2017) the ten fiscal years to the latest one: the Q4 print's year drops the first (the HON, UPS,
                        # WM and TMO rule; no 2008-2013 date holds more than ten)
                for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                    h[d] = {k: v for k, v in h[d].items() if int(k) > a["fy"] - 10}
                h["eps_first_excluded"] = {k: v for k, v in h.get("eps_first_excluded", {}).items()   # an excluded year's note leaves
                                           if int(k) + 1 == int(min(h["eps_normalized"]))}          # with the first year after it
                h["extended"] += f'; FY{int(old[0]) % 100:02d} leaves (the ten fiscal years to the latest one)'
            assert len(h["eps_normalized"]) <= 10, (as_of, "the ten fiscal years to the latest one")
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_ia = (public[i - 1]["ia_pct"], public[i - 1]["quarter"])
    if h.get("split_note"):   # (ISRG 2014-2017) the three-for-one split of 2017-10-06 restates the per-share history (on_basis)
        h["normalization"] += f'; {h["split_note"]}'
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year (the latest that states each field) and the next quarter's ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    gr = next((g for g in reversed(guides) if "rev_growth" in g), None)
    eps_now = eps_hist[last_fy]            # no EPS guide in any filing: the last full year's GAAP EPS stands (the rollover rule)
    eps_label = (f"{fy_e}: no EPS guide in any filing (the outlook is given on the earnings call), so FY{last_fy % 100:02d}'s GAAP "
                 f"${money(eps_now)} stands (the rollover rule)")
    nq = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (1 if latest['q'] == 4 else 0)}"
    gnq = next(((g, qg) for g in reversed([g for g in facts["guides"] if g["published"] <= as_of])
                for qg in reversed(g.get("q_rev_guide", [])) if qg["quarter"] == nq), None)
    if gnq:                                            # the next quarter's revenue growth in a filed 8-K: method r2's first BASE input
        g_q, qg = gnq
        fwd = list(qg["pct"])
        fwd_kind = f"{nq} revenue growth {pct_range(*fwd)} ({g_q['doc']}; {qg['basis']}; the next quarter)"
        fwd_label, fwd_short, fwd_period = f"{nq} revenue estimate", f"{nq[:2]} revenue estimate", nq
        fy_rev_label = f"{nq} revenue growth, applied to {h['fy_label']} revenue (no currency guide)"
    elif gr:                                           # the fiscal-year revenue guide, as the growth the filing states
        fwd = list(gr["rev_growth"])
        fwd_kind = f"{fy_now} revenue guide {pct_range(*fwd)} ({gr['doc']}, against {gr['rev_basis']}; no next-quarter guide)"
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide", f"{fy_now} revenue guide", fy_now
        fy_rev_label = f"{fy_now} revenue guide's stated growth, applied to {h['fy_label']} revenue (no currency guide)"
    else:                                              # none: the latest quarter's revenue growth as reported
        fwd = [latest["sales_pct"]] * 2
        fwd_kind = (f"no {fy_now} revenue guide in any filing: {latest['quarter']} revenue growth as reported (the release states no "
                    f"currency or organic figure)")
        fwd_label = f"no {fy_now} revenue guide, {latest['quarter']} revenue growth"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} revenue growth", latest["quarter"]
        fy_rev_label = f"no {fy_now} revenue guide, {latest['quarter']} revenue growth, applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    gp = next((g for g in reversed(guides) if "procedure_growth" in g), None)   # (ISRG 2014-2017) display only
    gw = next((g for g in reversed(guides) if "withdrawn" in g), None)          # (ISRG 2018-2021) a withdrawal of the year's estimate
    guides = [g for g in guides if "rev_growth" in g]   # (ISRG 2010-2013) a guide for a past quarter of the year is not the year's outlook
    proc_bit = ([f"da Vinci procedures {pct_range(*gp['procedure_growth'])} ({gp['doc']}: '{gp['quote']}'"
                 + (f" '{gp['revenue_words']}'" if gp.get("revenue_words") else "")
                 + (f" '{gp['procedure_words']}'" if gp.get("procedure_words") else "") + "; a volume component, display only: the XOM "
                 "production and NEM ounces rule)"] if gp else [])
    if gp and gp.get("cost_outlook"):   # (ISRG 2022-2026) the release's non-GAAP cost outlooks: components, no field
        proc_bit.append("non-GAAP outlooks " + " ".join(f"'{c}'" for c in gp["cost_outlook"]) + " (a gross margin and an expense "
                        "growth, non-GAAP: components, no operating margin or revenue guide, so no field)")
    if gw and gp and gw["published"] >= gp["published"]:
        proc_bit = [f"the da Vinci procedure growth estimate {pct_range(*gp['procedure_growth'])} ({gp['doc']}) withdrawn ({gw['doc']}: "
                    f"'{gw['quote']}'; {gw['withdrawn']})"]
    if guides or gnq:
        bits = ([f"revenue {pct_range(*gr['rev_growth'])} over {gr['rev_basis']} ('{gr['quote']}')"] if gr else
                ["no revenue guide for the year in numbers"]) + [("no EPS or operating margin guide in any filing" if gp and
                                                                  gp.get("cost_outlook") else "no EPS or margin guide in any filing")] + \
               ([f"the next quarter ({nq}): revenue {pct_range(*gnq[1]['pct'])} ({gnq[0]['doc']}: '{gnq[0]['quote']}')"] if gnq else []) \
               + proc_bit
        docs = list(dict.fromkeys([g["doc"] for g in guides] + ([gnq[0]["doc"]] if gnq else []) + ([gp["doc"]] if gp else [])))
        guide_text = f"{fy_now} guide ({', '.join(docs)}): " + "; ".join(bits)
    elif gp and gp.get("cost_outlook"):   # (ISRG 2022-2026) the release's filed outlook: procedures and non-GAAP cost components
        guide_text = (f"{fy_now} outlook ({gp['doc']}): no revenue, EPS or operating margin guide in any filing; " + "; ".join(proc_bit))
    elif gp:
        guide_text = (f"{fy_now}: no revenue, EPS or margin guide in any filing (the releases give the outlook on the conference call "
                      f"and the website, never filed); " + proc_bit[0])
    else:
        guide_text = (f"{fy_now}: no guide in any filing (the releases give the outlook on the conference call and the website, "
                      f"never filed)")
    guide_ids = ([g["source"] for g in guides] + ([gnq[0]["source"]] if gnq else []) + ([gp["source"]] if gp else [])
                 + ([gw["source"]] if gw and gp and gw["published"] >= gp["published"] else []))

    # ── capital return: no dividend; the repurchase program from the filing that announces it (text only) ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    bps = [b for b in facts.get("buyback_programs", []) if b["published"] <= as_of]
    cash_return = h["cash_return_text"] if not bps else f"the 8-K of {bps[-1]['published']}: '{bps[-1]['text']}'"
    if bps and bps[-1]["source"] in h["sources"]:      # (ISRG 2022-2026) a repurchase authorization stated in the vintage 10-K
        cash_return = f"the {h['fy_label'][:2]}20{h['fy_label'][2:]} 10-K ({bps[-1]['published']}): '{bps[-1]['text']}'"
    deals = [x for x in facts.get("deals", []) if x["published"] <= as_of]   # (ISRG 2022-2026) text only
    assert all(x["status"] in ("pending", "completed") for x in deals)
    deal_text = (f"; {'pending' if deals[-1]['status'] == 'pending' else 'completed, in the figures as published'}: "
                 f"'{deals[-1]['text']}' ({deals[-1]['source']})" if deals else "")
    bp_ids = [b["source"] for b in bps[-1:]]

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
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a medical device company on these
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
        (as_of, "a live theme needs its scope reading for ISRG first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers surgical robotics"
    theme_summary = "no theme in the registry is live for a medical device company on this date; none has dated evidence"
    key_tail = ("Capital sales of systems beside recurring instruments, accessories\n"
                "  and service on the installed base; the bear needs procedures to slow as well.")
    why = h["why"]
    later_live, live = live[7:], live[:7]   # (ISRG 2022-2026) GENAI and GLP1 are read below; the earlier wording keeps the seven
    if len(live) > 1:   # (ISRG 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the TMO and SYK wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a medical device company on this date (of the live themes, "
                f"{scopes}: none names a medical device company), so the watch list is empty; {h['cloud_note']}")
        theme_summary = ("no theme in the registry is live for a medical device company on this date (CLOUD and OFFSHORE are scoped "
                         "to IT)")
    if len(live) > 2:   # (ISRG 2014-2017) from ECOMMERCE's 2015-01-01: the vintage's reading of its 10-K's words for the later themes
        later = [k for _, k, _ in live[2:]]
        why += (f"; {h['theme_note']}: {' and '.join([', '.join(later[:-1]), later[-1]] if len(later) > 1 else later)} {'is' if len(later) == 1 else 'are'} scoped to other industries, none to a "
                f"medical device company")
        theme_summary = ("no theme in the registry is live for a medical device company on this date ("
                         + ", ".join(k for _, k, _ in live) + " are scoped to other industries)")
    if len(live) > 5:   # (ISRG 2018-2021) from EV's 2020-01-01 (and CRYPTO's 2020-10-21): the vintage's reading of its 10-K for them
        why += f"; {h['later_theme_note']}"
    if later_live:      # (ISRG 2022-2026) from GENAI's 2022-11-30: scoped to software and services, out of scope on the 10-K's AI words
        lf, k, sc = later_live[0]
        assert k == "GENAI" and h.get("genai_note"), (as_of, "GENAI needs the vintage's reading")
        why += f"; GENAI (live from {lf}) is scoped to '{sc}', no medical device: out of scope; {h['genai_note']}"
        theme_summary = ("no theme in the registry is live for a medical device company on this date ("
                         + ", ".join(k for _, k, _ in live + later_live[:1]) + " are scoped to other industries)")
    if len(later_live) > 1:   # (ISRG 2022-2026) from GLP1's 2023-08-08: in scope (its scope names diabetes devices; the 10-Ks name
        lf, k, sc = later_live[1]   # bariatric surgery for morbid obesity and diabetes), on the watch list once a 10-K acknowledges it
        assert k == "GLP1" and (h.get("glp1_note") or h.get("glp1_acknowledged")), (as_of, "GLP1 needs the vintage's reading")
        scope_txt = (f"GLP1 (live from {lf}) is scoped to '{sc}': read as in scope, as the da Vinci is used in bariatric surgery, which the "
                     f"10-Ks describe as treating morbid obesity and its secondary effects, such as diabetes")
        if h.get("glp1_acknowledged"):
            e = h["glp1_acknowledged"]
            pe_now = close / eps_now
            val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
            watch = [{"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: Intuitive's own {e['doc']} says '{e['risk_quote']}' The stock trades at {pe_now:.1f}x "
                                 f"{fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (GLP1) only if dated evidence shows the market "
                                 "pricing fewer bariatric procedures into Intuitive's own multiple.")}]
            stage = "glp1"
            why += (f"; {scope_txt} ('{e['scope_quote']}', the {e['doc']}); the {e['doc']} names its effect on Intuitive's own "
                    f"procedures, so GLP1 is on the watch list, company-acknowledged with no market read (the PEP and SBUX GLP1 rule; "
                    f"text only)")
            theme_summary += "; GLP1 is on the watch list, company-acknowledged (weight loss drugs and bariatric procedures), no market read"
        else:
            why += f"; {scope_txt}; {h['glp1_note']}, so GLP1 stays off the watch list (the PEP GLP1 rule)"
            theme_summary += "; GLP1 is in scope but no 10-K yet names weight loss drugs, so the watch list is empty"
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — revenue {pct_range(*gr['rev_growth'])} ({gr['doc']}); no EPS or margin guide filed" if gr else
            f"(3) The {fy_now} outlook — procedures {pct_range(*gp['procedure_growth'])} and non-GAAP cost outlooks ({gp['doc']}); no "
            f"revenue, EPS or operating margin guide filed" if gp and gp.get("cost_outlook") else
            f"(3) The {fy_now} outlook — none filed (given on the conference call)")
    cat4 = (f"(4) {nq} revenue {pct_range(*gnq[1]['pct'])} ({gnq[0]['doc']}), the quarter just ended" if gnq else
            f"(4) {fy_now} revenue growth {pct_range(*gr['rev_growth'])} as stated ({gr['doc']}, against {gr['rev_basis']})" if gr else
            f"(4) A {fy_now} revenue guide in numbers — none filed")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print']})"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x.get("effective", x["published"]) <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + split_ids + bp_ids
           + [listing[-1]["source"]] + [x["source"] for x in deals[-1:]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's close x{fx:g}: the split factors it records after "
                                f"AS_OF undone), 52-week range, realized vol, beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "ia_pct", "sys_pct", "gm", "gm_bp", "opm", "opm_bp", "ptm", "ptm_bp",
                   "eps_q", "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    activity = (f"Activity: {latest['quarter']} revenue {latest['sales_pct']:+.1f}%, instruments and accessories "
                f"{latest['ia_pct']:+.1f}%, systems {latest['sys_pct']:+.1f}%; {latest['note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} instruments and accessories {latest['ia_pct']:+.1f}%, operating margin "
                   f"{latest['opm']:.2f}% ({latest['opm_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_isrg.py from retro/facts/ISRG.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); surgical robotics signals "
               "with Intuitive Surgical's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's close x{fx:g})
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (the history starts with FY{min(eps_hist)})
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Op. margin chg (GAAP)" if not margin_guided else "Guided op. margin step")}
KIND_TEXT     = {R("A surgical robotics company")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_IA         = {R(prev_ia)}   # the previous print's instruments and accessories growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no operating margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}% as reported, instruments and accessories {h['prev_fy_ia_growth']:+.1f}%, systems {h['prev_fy_sys_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B (operating cash flow ${h['ocf_b']:.3f}B less {h.get('capex_label', 'property and equipment').lower().replace('purchase of ', '').replace('purchases of ', '')} ${h['capex_b']:.3f}B), no dividend, {cash_return}{deal_text}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(cash_return)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ISRG)")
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
        print(f"{d}  {tag:<38}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
