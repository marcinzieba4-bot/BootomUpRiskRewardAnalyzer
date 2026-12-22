#!/usr/bin/env python3
"""
Build ABT retrospective models from the dated fact sheet (retro/facts/ABT.json).

The ABT sibling of build_amgn.py and build_lly.py: the same frozen rules (retro method r2), the same weekly dates and the same
market statistics, with diversified health care signals (retro/templates/abt_engine.py.tmpl, the LLY engine with Abbott's own
rule-T thresholds and the HON 2010-2013 bounds-rule lines for a short history). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's close times its factors after AS_OF
     (the 2013 AbbVie separation), with the Hospira distribution's factor (2004-05-03) undone for the days before it (the
     'distributions' record, the SO, OKE, HON and WMB rule); the 1998 split precedes every P/E window here,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Abbott's fiscal year is the calendar year. EPS is GAAP diluted EPS from continuing operations: the company's EPS 'excluding
specified items' also removes acquired in-process R&D, cost reduction initiatives and acquisition integration costs, which recur,
so it is shown and never used (the PFE, BMY and LLY rule). 2001 and 2006 fail the one-off test with no figure excluding only
one-offs: a distorted year that is not the latest takes the years before it (the history and the P/E window start after it), a
distorted latest year leaves alone with its own days (the NKE FY2018 rule); so the FY2006 vintage's history is 2002-2005 with 2006
out, and from the Q4 2007 print, once 2007 is in the history, 2006 takes the years before it and the history and the window start
with 2007 (one year, then two: the bounds rule, through the engine's HON lines). The method r2 inputs map as follows
(retro/README.md, "ABT"):
  - current-FY EPS: the fiscal-year GAAP EPS guide midpoint ('projected earnings per share under GAAP'); words keep the last
    range; with no numeric GAAP guide the last full year's EPS stands (the rollover rule),
  - forward revenue growth: no next-quarter guide and every sales guide is words ('mid-teens growth'), so the latest quarter's
    sales growth excluding exchange as the release states it (total growth less the stated impact of exchange; from 2009 the
    stated operational growth; the NKE, MSFT, BMY and LLY rule),
  - guided margin step: none (the gross margin and expense outlooks are words or on the specified-items basis); the margin signal
    takes the latest quarter's pre-tax margin change.

2010-2013 (retro/README.md, "ABT 2010-2013"): four more vintages (the FY2009-FY2012 10-Ks; 2009-2012 pass the one-off test, so
the history runs from 2007), the Q4 2009 to Q3 2013 prints (from Q1 2011 one 'Total Sales' row with the operational growth as stated;
from Q1 2013 both quarters from continuing operations, cost of products sold the line excluding amortization plus the amortization),
the GAAP EPS ranges of every release, CLOUD read as out of scope from its live date, and the AbbVie separation of 2013-01-02 as a
second 'distributions' record (prices as traded, the history keeping AbbVie as each filing publishes it; from that date the business
line is the one the distribution 8-K states for Abbott after it).

2022-2026 (retro/README.md, "ABT 2022-2026"): five more vintages (the FY2021-FY2025 10-Ks, each its statement of earnings' three
years, the earlier years carried); 2024 fails the mirror of the one-off test (the $7.497 billion valuation allowance release), so it is
excluded as the latest year from the Q4 2024 print and, once 2025 is in, takes the years before it (the history and the window start
with 2025, as for 2006, 2012 and 2017); 'at least' GAAP figures are bounds and from the 2025 guidance every EPS guide is adjusted only,
so neither gives a field ('eps_adj_only'); the organic sales growth ranges on the company's definition are BASE, ranges excluding
COVID-19 testing sales and words give none ('rev_text'), and the 2026 comparable ranges (Exact Sciences' prior-year sales in: pro
forma) end the year's organic field ('rev_basis_end'); from Q1 2026 the quarter's growth excluding exchange is the release's 'Total
reported excl. foreign exchange impact'; deals and the Q3 2023 release's GLP-1 words are text; GENAI is read as out of scope and GLP1
as in scope but off the watch list.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where
it is the first trading day after it. Every earnings 8-K of Q3 2007 to Q3 2009 was accepted before the open, so each print's
'published' date is its release day and the week's date the next trading day.

Output goes to staging/retrospective/ABT until the series is added to the archive (--out archive/retrospective/ABT).

Usage
  python3 retro/build_abt.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ABT/<AS_OF>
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "ABT.json")
ENGINE = os.path.join(HERE, "templates", "abt_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ABT")
SYMBOL = "ABT"
# Yahoo's factors on ABT: the 2:1 splits of 1990, 1992 and 1998, the Hospira distribution (10000:9356) and the AbbVie separation
# (10000:4798); the builder refuses a date on or after a factor that is neither a split before every window nor encoded
YAHOO_FACTORS = {"1990-06-01": 2.0, "1992-06-01": 2.0, "1998-06-01": 2.0, "2004-05-03": 1.0688, "2013-01-02": 2.0842}
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us": (-20, -6, 9, 17), "intl": (-6, 2, 10, 21), "sales": (-7, 1, 8, 18),
                     "gross_margin": (-460, -250, -40, 400), "pretax_margin": (-3260, -1620, 20, 920)}
RULE_T_KEYS = {"us": (1, False), "intl": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Abbott's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def eps_rng(lo, hi):
    """an EPS range: '3.12-3.17'; a loss in parentheses"""
    m = lambda v: f"({money(-v)})" if v < 0 else money(v)
    return m(lo) if lo == hi else f"{m(lo)}-{m(hi)}"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["sales_m"][1] / r["sales_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["sales_m"], r["cost_of_sales_m"]
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["sales_m"], r["pretax_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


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
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    r = p["raw"]
    m, m0 = (r["rev_m"] - r["cos_m"]) / r["rev_m"] * 100, (r["rev_prior_m"] - r["cos_prior_m"]) / r["rev_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    if r["lc_stated_pct"] is not None:
        lc = r["lc_stated_pct"]
    elif r["fx_points"] is not None:
        lc = round(r["total_stated_pct"] - r["fx_points"], 1)
    else:   # (ABT 2014-2017) the 2017 releases state reported and comparable operational (pro forma) growth only: reported as stated
        assert "comparable_op_pct" in r, (p["quarter"], "no growth excluding exchange and no comparable figure")
        lc = r["total_stated_pct"]
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1),
            "us_pct": r["us_stated_pct"], "intl_pct": r["intl_stated_pct"], "lc_pct": lc,
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": r["diluted_shares_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "cos_excl_amort_m" in r:   # (ABT 2010-2013) from 2013 the statement splits the amortization out of cost of products sold
        assert abs(r["cos_excl_amort_m"] + r["amort_m"] - r["cos_m"]) < 1e-6 and \
            abs(r["cos_excl_amort_prior_m"] + r["amort_prior_m"] - r["cos_prior_m"]) < 1e-6, (p["quarter"], "cost of products sold")
    # the sales summary adds up (U.S. plus international is total sales, as the statement of earnings prints it)
    assert abs(r["us_m"] + r["intl_m"] - r["rev_m"]) <= 1.5, (p["quarter"], "U.S. + international")
    assert abs(p["sales_pct"] - r["total_stated_pct"]) <= 0.15, (p["quarter"], "stated growth")


def geo(p, as_of):
    """A print's company-wide U.S. and international sales growth (each release's sales summary states both)."""
    return p["us_pct"], p["intl_pct"], p["geo_note"], None


def _src_of_note(facts, h):
    """the sources the history's exclusion notes cite (the Q4 2006 release for 2006, the FY2002 and FY2005 10-Ks for 2001)"""
    out = []
    if "2006" in h.get("eps_excluded", {}) or "2006" in h.get("eps_first_excluded", {}):
        out.append("AB12")
    if "2001" in h.get("eps_first_excluded", {}):
        out += ["AB5", "AB8"]
    if "2012" in h.get("eps_first_excluded", {}) or "2012" in h.get("eps_excluded", {}):   # (ABT 2014-2017) the debt loss
        out.append("AB40")
    if "2016" in h.get("eps_excluded", {}):
        out.append("AB61")
    if "2017" in h.get("eps_excluded", {}) or "2017" in h.get("eps_first_excluded", {}):   # (ABT 2018-2021) the tax reform year
        out.append("AB69")
    if "2024" in h.get("eps_excluded", {}) or "2024" in h.get("eps_first_excluded", {}):   # (ABT 2022-2026) the valuation allowance year
        out.append("AB103")
    return out


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(x, 4) for d, x in yahoo.items()} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones")
    dists = facts.get("distributions", [])
    encoded = {x["effective"] for x in dists} | {s["effective"] for s in facts.get("splits", [])}
    unencoded = sorted(d for d in yahoo if d >= "1999-01-01" and d not in encoded)
    if unencoded and as_of >= unencoded[0]:
        sys.exit(f"{as_of}: Yahoo's factor of {unencoded[0]} needs its encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    # the Hospira spin-off is not a split: Yahoo books it as a 10000:9356 split on 2004-05-03, so its factor is undone for the days
    # before it and every price stays as traded (the SO, OKE, HON and WMB 'distributions' rule; the drop stays in the series)
    for x in [x for x in dists if x["effective"] <= as_of]:
        assert round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "Yahoo's distribution factor")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    facts = copy.deepcopy(facts)
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
        assert not [d for d in yahoo if v["pe_window_start"] <= d <= as_of and d not in encoded], \
            (as_of, "an unencoded split or distribution inside the P/E window")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert not [s for s in facts.get("splits", []) if s["published"] <= as_of], \
        "a split record needs its on_basis reading decided first (none in ABT 2008-2009)"
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a health care company in 2008-2009 (OFFSHORE is scoped to IT services;
    # the others are not live yet); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the ABT builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [c for c in facts.get("company_names", []) if c["published"] <= as_of]:
        sys.exit(f"{as_of}: the ABT builder has no encoding for a change of company name; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                        # the 10-K vintage, once out, wins
            y = str(a["fy"])
            # (ABT 2014-2017) a Q4 release that prints the prior year on a new basis (businesses discontinued) restates it until the
            # next 10-K (the FISV, CB and AMGN 'restates' reading); a restated year that fails the one-off test is excluded
            for ry, rv in a.get("restates", {}).items():
                assert ry in h["revenue_usd_b"], (p["quarter"], ry)
                eps_n = {k: v for k, v in h["eps_normalized"].items() if k != ry}
                if "excluded" in rv:
                    h["eps_excluded"] = {**h.get("eps_excluded", {}), ry: rv["excluded"]}
                else:
                    eps_n[ry] = rv["eps_normalized"]
                h.update(eps_normalized=dict(sorted(eps_n.items())),
                         revenue_usd_b={**h["revenue_usd_b"], ry: rv["revenue_usd_b"]},
                         diluted_shares_m={**h["diluted_shares_m"], ry: rv["diluted_shares_m"]},
                         normalization=f'{h["normalization"]}; {rv["note"]}')
            if "excluded" in a:   # (ABT 2014-2017) the Q4 print's own year fails the one-off test: excluded as the latest year
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded"]}
            h.update(fy_label=a["fy_label"],
                     eps_normalized=({**h["eps_normalized"], y: a["eps_normalized"]} if "excluded" not in a
                                     else h["eps_normalized"]),
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_us_pct=a["us_pct"], prev_fy_intl_pct=a["intl_pct"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # a distorted year excluded as the latest one that is no longer the latest (a Q4 print has added the next year) takes the years
    # before it with it: the history (EPS, revenue, shares) and the P/E window start after it (the ACN FY02 and PFE 2003 rule; the
    # ABT FY2006 vintage from the Q4 2007 print)
    for y in sorted(int(k) for k in h.get("eps_excluded", {})):
        if y < max(reported(h)):
            # (ABT 2018-2021) when every later year is excluded too, starting after it would leave neither, so it leaves only
            # itself (the MU FY2006 reading): 2016 at the Q4 2017 print and in the FY2017 vintage, with 2017 excluded
            if not [k for k in h["eps_normalized"] if int(k) > y]:
                continue
            note = h["eps_excluded"].pop(str(y))
            cut = lambda d: {k: v for k, v in d.items() if int(k) > y}
            h.update(eps_normalized=cut(h["eps_normalized"]), revenue_usd_b=cut(h["revenue_usd_b"]),
                     diluted_shares_m=cut(h["diluted_shares_m"]), pe_window_start=f"{y + 1}-01-01",
                     eps_first_excluded={str(y): note.split("; as the latest year")[0] + "; not the latest year once the Q4 print "
                                                 "adds the next, it takes the years before it, so the history and the P/E window "
                                                 f"start with {y + 1} (the ACN FY02 and PFE 2003 rule)"},
                     normalization=(f'{h["normalization"]}; from the Q4 print that adds FY{(y + 1) % 100:02d}, FY{y % 100:02d} '
                                    f"takes the years before it"))
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    us_now, intl_now, geo_note, geo_src = geo(latest, as_of)
    prev = (geo(public[i - 1], as_of)[0], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    first_excl = {int(k): v for k, v in h.get("eps_first_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # (ABT 2018-2021) a suspended guide voids every earlier field of the year (the SPGI, UNH and MMM 'withdrawn' rule)
    wd = [i for i, g in enumerate(guides) if g.get("withdrawn")]
    void, guides = (guides[:wd[-1] + 1], guides[wd[-1] + 1:]) if wd else ([], guides)
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, ga = stated("eps_guide"), stated("eps_adj")
    loss_guide = bool(ge) and sum(ge["eps_guide"]) / 2 <= 0
    if ge and not loss_guide:
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_label = f"{fy_e} GAAP EPS, guide midpoint"
    else:   # no numeric GAAP EPS guide, or a guided loss (no P/E, the r2 loss rule): the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[last_fy]
        why = (f"the GAAP EPS guide (${eps_rng(*ge['eps_guide'])}, {ge['doc']}) is a loss, which has no P/E" if loss_guide
               else f"the {fy_now} guide was suspended ({void[-1]['doc']}) and no numeric GAAP EPS range follows" if void
               else "the GAAP EPS guide is a one-sided bound ('at least'), no field" if stated("eps_bound")
               # (ABT 2022-2026) from the 2025 guidance every EPS guide is adjusted only: no GAAP figure, no field
               else f"the {fy_now} EPS guide is adjusted only ({stated('eps_adj_only')['doc']}; it also removes recurring amortization), "
                    f"no GAAP figure, no field" if stated("eps_adj_only")
               else "no numeric GAAP EPS guide yet")
        eps_label = (f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" +
                     "".join(f" (FY{y % 100:02d} is excluded: a distorted year)" for y in range(last_fy + 1, cur_fy)))
    # no revenue guide in numbers (every sales outlook is words): the latest quarter's sales growth excluding exchange, as the release
    # states it (the NKE, MSFT, BMY and LLY rule)
    q2 = latest["quarter"][:2]
    g_now = latest["lc_pct"]
    fwd = [g_now] * 2
    fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} sales growth ex-exchange"
    if "comparable_op_pct" in latest["raw"]:   # (ABT 2014-2017) 2017: no growth excluding exchange on the reported basis
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} reported sales growth (no ex-exchange figure on that basis)"
    fwd_short, fwd_period = f"{q2} sales ex-FX", latest["quarter"]
    fwd_kind = f"no sales guide in numbers (the outlook is words): {latest['quarter']} {latest['lc_note']}"
    fy_rev_b = last_rev * (1 + g_now / 100)
    fy_rev_label = f"{latest['quarter']} sales growth ex-exchange, applied to the year"
    # (ABT 2022-2026) a guide on a basis the method does not use (the 2026 comparable ranges with Exact Sciences' prior-year sales, pro
    # forma) ends the year's earlier organic field (the D and SRE basis-statement reading); BASE falls back to the latest quarter
    be = [i for i, g in enumerate(guides) if g.get("rev_basis_end")]
    gr = next((g for g in reversed(guides[be[-1] + 1:] if be else guides) if "rev_guide" in g), None)
    rt = next((g for g in reversed(guides) if "rev_text" in g), None)
    if rt and not gr:   # (ABT 2022-2026) a sales guide in words, excluding COVID-19 testing sales or on the comparable basis: no field
        fwd_label = f"no {fy_now} sales guide usable as a field, {latest['quarter']} sales growth ex-exchange"
        fwd_kind = (f"no sales guide usable as a field ({rt['doc']}: {rt['rev_text']}): {latest['quarter']} {latest['lc_note']}")
    if gr:   # (ABT 2018-2021) a fiscal-year organic sales growth guide in numbers: BASE's input (r2: no next-quarter guide)
        lo, hi = gr["rev_guide"]
        fwd, g_now = [lo, hi], (lo + hi) / 2
        fwd_label = f"{fy_now} organic sales growth guide {lo:.1f}-{hi:.1f}% ({gr['doc']}), the year excluding exchange"
        fwd_short, fwd_period = "FY organic", fy_now
        fwd_kind = f"the fiscal-year organic sales growth guide, no next-quarter guide: '{gr['rev_quote']}' ({gr['doc']})"
        fy_rev_b = last_rev * (1 + g_now / 100)
        fy_rev_label = f"{fy_now} organic sales growth guide midpoint applied to {h['fy_label']} net sales"
    if guides:
        bits = ([f"GAAP EPS ${eps_rng(*ge['eps_guide'])}" + (" (a loss: no P/E, so not used)" if loss_guide else "")]
                if ge else ["no GAAP EPS range in numbers"]) + \
               ([f"the company's EPS excluding specified items ${eps_rng(*ga['eps_adj'])} (shown only: " +
                 ga.get("adj_why", "it also removes acquired in-process R&D, cost reduction and integration costs, which recur")
                 + f", {ga['doc']})"] if ga else []) + \
               [g["note"] for g in guides if g.get("note") and g["published"] >= (ge or guides[0])["published"]][-1:] + \
               ([f"organic sales growth {gr['rev_guide'][0]:.1f}-{gr['rev_guide'][1]:.1f}% ({gr['doc']})"] if gr else []) + \
               [g["eps_bound"] + (f"; {g['eps_adj_bound']}" if g.get("eps_adj_bound") else "") for g in guides[-1:] if g.get("eps_bound")] + \
               ([f"the earlier {fy_now} guide suspended ({void[-1]['doc']})"] if void else []) + \
               [g["eps_adj_only"] for g in guides[-1:] if g.get("eps_adj_only")] + \
               [g["rev_text"] for g in guides[-1:] if g.get("rev_text")] + \
               ([be_g["rev_basis_end"] for be_g in [guides[be[-1]]]] if be else []) + \
               [g["margin_text"] for g in guides if g.get("margin_text")][-1:]
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    elif void:
        guide_text = f"{fy_now} guide suspended ({void[-1]['doc']}: '{void[-1]['withdrawn_quote']}'); no numeric guide since"
    else:
        guide_text = f"{fy_now}: no guide yet"
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest declared quarterly rate, from the latest filing that states one ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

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
    gone = sorted({fy(d) for d in window} & set(excluded))   # an excluded latest year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    after = [x for x in dists if x["effective"] <= as_of and x.get("business_line_after")]
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Generic entry on its drugs (Depakote, Omnicef) and slower U.S. sales drive the decline, by the\n"
                "  company's own account; the bear needs HUMIRA, devices and nutritionals to stop covering them.")
    if after:   # (ABT 2010-2013) HUMIRA and the research-based drugs left with AbbVie on 2013-01-01
        key_tail = ("Generic competition and pricing pressure on its branded generics drive the decline, by its 10-Ks'\n"
                    "  risk factors; with AbbVie gone, the bear needs nutritionals, diagnostics and devices to stop covering them.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # (ABT 2010-2013) CLOUD (live 2012-10-30) is read as out of scope: its registered scope names no health care business, and no
    # Abbott 10-K to the FY2012 one contains the word cloud (gen_abt_1013.py asserts it); from its live date the 'why' quotes every
    # live theme's scope (the AMGN, LLY and NEM wording)
    # (ABT 2014-2017) ECOMMERCE (2015-01-01), STREAMING (2015-08-04) and ENERGY_TRANSITION (2015-12-12) are read on each 10-K's
    # words too (the vintage's 'theme_note', gen_abt_1417.py asserts the words are absent): all out of scope
    # (ABT 2018-2021) EV (2020-01-01) and CRYPTO (2020-10-21) too: no FY2017-FY2020 10-K contains their words (gen_abt_1821.py
    # asserts it) and neither scope names a health care business: out of scope
    # (ABT 2022-2026) GENAI (2022-11-30) is read as out of scope (its scope names no health care business; the FY2025 10-K's one AI
    # sentence is a competitive risk) and GLP1 (2023-08-08) as in scope (diabetes and cardio devices) but off the watch list, as no
    # Abbott 10-K names GLP-1 drugs, obesity or weight loss and the Q3 2023 release names GLP-1 medications only as complementary
    # (each vintage's 'genai_reading' and 'glp1_reading', the fact sheet's 'theme_quotes'; text only)
    known = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
    assert [k for _, k, _ in live] == known[:len(live)] and len(live) <= 9 and \
        (len(live) <= 2 or "theme_note" in h), (as_of, "a live theme needs its scope reading for Abbott first", live)
    why, theme_ids = h["why"], []
    if [k for _, k, _ in live] != ["OFFSHORE"]:
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        reading = h.get("theme_note", "no Abbott 10-K to this date names cloud computing")
        if len(live) <= 7:
            why += ("; no disruption theme in the registry is live for a diversified health care company on this date (of the live "
                    f"themes, {scopes}: none names a health care business, and {reading}), so the watch list is empty")
        else:   # (ABT 2022-2026)
            assert "genai_reading" in h and (len(live) <= 8 or "glp1_reading" in h), (as_of, "a GENAI or GLP1 reading for the vintage")
            quotes = [q for q in facts.get("theme_quotes", []) if q["published"] <= as_of and q["theme"] == "GLP1"]
            theme_ids += [q["source"] for q in quotes[-1:] if len(live) > 8]
            why += (f"; of the live themes, {scopes}: the first seven name no health care business ({reading}); {h['genai_reading']}"
                    + (f"; {h['glp1_reading']}" if len(live) > 8 else "")
                    + "".join(f"; the {q['source']} words '{q['quote']}': {q['reading']}" for q in quotes[-1:] if len(live) > 8)
                    + "; so the watch list is empty")
    cat3 = (f"(3) {fy_now} GAAP EPS guide ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" + (": a loss, no P/E" if loss_guide else "")
            if ge else f"(3) A numeric {fy_now} GAAP EPS guide — none yet")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where in-process R&D, cost reduction and integration charges land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "before the close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public before the open)"

    company, exchange = h["company"], h["exchange"]
    # (ABT 2022-2026) deals: the latest state of each, text only (a pending deal is text; a completed one is in the figures as published)
    deal_text, deal_ids = "", []
    for name in dict.fromkeys(d["deal"] for d in facts.get("deals", [])):
        st_ = [d for d in facts["deals"] if d["deal"] == name and d["published"] <= as_of]
        if st_:
            d = st_[-1]
            deal_ids.append(d["source"])
            deal_text += (f"; {name}: '{d['quote']}' ({d['source']}, {d['published']}; "
                          + {"agreed": "pending: text only", "completed": "completed: in the figures as published from the next print",
                             "intention": "an intention: text only"}[d["kind"]] + ")")
    if after:   # (ABT 2010-2013) after the AbbVie separation the business line the distribution 8-K states for Abbott after it
        h["business_line"] = after[-1]["business_line_after"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + ([geo_src] if geo_src else []) + split_ids
           + [x["source"] for x in dists if x["effective"] <= as_of and window[0] < x["effective"]]
           + list(dict.fromkeys(_src_of_note(facts, h))) + deal_ids + theme_ids)
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, ABT and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/ABT/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "us_pct", "intl_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    latest_view = {**latest, "us_pct": us_now, "intl_pct": intl_now}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = (f"U.S. and international sales: {geo_note}; sales growth ex-exchange {latest['lc_pct']:+.1f}% ({latest['lc_note']})"
               + (f"; {latest['eps_note']}" if latest.get("eps_note") else "")
               + (f"; {latest['note']}" if latest.get("note") else ""))
    excl_text = "".join(f"; FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) + \
                "".join(f"; before the history: {t}" for y, t in sorted(first_excl.items()))
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest segment: Pharmaceutical Products
    sw, gw_basis = "net sales", "net sales"
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    dist_note = "".join(f", the AbbVie factor before {x['effective']}" for x in dists if x["effective"] <= as_of and x.get("business_line_after"))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
ABT Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: ABT)  ·  {h["business_line"]}
Generated by retro/build_abt.py from retro/facts/ABT.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "ABT"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); diversified health care signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's adjusted close x{fx:g}, the Hospira factor undone before 2004-05-03{dist_note})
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{excl_text}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest_view.get(k) for k in latest_keys})}
PREV_US         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no pre-tax margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% (U.S. {pv(h['prev_fy_us_pct'])}, international {pv(h['prev_fy_intl_pct'])}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and short-term investments ${h['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}" + deal_text)}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(latest["cash_return_text"])}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ABT)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("ABT"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
