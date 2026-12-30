#!/usr/bin/env python3
"""
Build GE retrospective models from the dated fact sheet (retro/facts/GE.json): General Electric Company, NYSE: GE, CIK 40545.

The frozen rules (retro method r2), the weekly dates and the market statistics are those of every series; the signals are the company's own
(retro/templates/ge_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF: Yahoo's series times every factor it booked after AS_OF, which
     gives the close as traded. The 3-for-1 split of 2000 lies inside the P/E window and before every date, so the whole window is on one
     share basis, and the one share count printed before it is multiplied by it (re-derived here),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any GE model was built or scored; retro/README.md, "GE"):
  - EPS: diluted EPS from continuing operations before accounting changes, as reported, each year from the latest filing that reports it;
    the 8-Ks that restate past years are vintages of their own;
  - current-FY EPS: the midpoint of the latest fiscal-year EPS range; a one-sided bound or words give no figure, and with none for the year
    the last full year's EPS stands;
  - forward revenue growth: no filing guides a year's total revenues in numbers, so the latest quarter's growth stands in;
  - no margin guide in numbers, so no guided step; the margin signal uses the latest quarter's pre-tax margin change;
  - dividend: the latest quarterly rate from the first filing that states it in numbers, else the vintage's.
The kind is DURABLE (the class label only): no 10-K to FY2022 calls the business as it stood on these dates cyclical (from FY2009 the risk factors say so
of the airline industry, a customer). OFFSHORE is scoped to IT services and CLOUD, live from 2012-10-30, to on-premise IT; the builder refuses
events and any other live theme until an encoding is decided, and every date from STOP on until the filings
after it are encoded.
From 2010 (retro/README.md, "GE 2010-2013"): 'segment_recasts' print the last year on new segment lines, 'restates' the year before on a Q4
release's basis, 'fin_name' the financial column's name (GECC from the Q1 2012 release), 'margin_words' a margin figure for part of the
company, 'business_lines' the header after a sale has closed.
From 2014 (retro/README.md, "GE 2014-2017"): 'eps_excluded' and a Q4 release's 'excluded_note' take a distorted year out of the EPS history
and the P/E window (its revenues and shares stay), 'eps_other' shows an EPS range on a basis of its own, and 'theme_words' holds each
report's words behind the reading of the themes that go live from 2015, all out of scope.
From 2018 (retro/README.md, "GE 2018-2021"): four loss or distorted years in a row are excluded and 2016 stands; 'restates' on an excluded year
moves its revenues and shares; a guide marked 'withdrawn' voids the ranges before it; 'detail_source' names the 10-Q that holds a release's
statement of earnings. Yahoo books the transportation spin-off of 2019-02-26 as a split of 104:100: it is undone for the days before (the DIS
and PFE rule), so the drop stays in the series. The 1-for-8 reverse split of 2021-08-02 is a split: from that day every figure printed before
it is converted here (EPS and dividends times 8, shares over 8), and quoted words keep the figures as printed.
From 2022 (retro/README.md, "GE 2022-2026"): GE gives up the column for GE Capital, and the revenues of the run-off insurance business stand for
the financial side ('fin_name' Insurance). The spin-offs of GE HealthCare (2023-01-04) and GE Vernova (2024-04-02) are distributions like the one
of 2019. 'company_names' holds the name GE operates under, 'company_kind' and 'key_tail' the words on what the company is, 'margin_scope' what a
margin figure in words covers. GENAI and GLP1 are read and out of scope. The kind follows each 10-K's own word: CYCLICAL from the FY2023 10-K.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it; GE's releases come before the open on a Friday, and then the release day itself. A Q4 print's twelve months
extend the history from its release until the 10-K; a year that would make eleven drops the first.

Usage
  python3 retro/build_ge.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_ge.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_ge.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_ge.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_ge.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_ge.py 2008-01-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/GE/<AS_OF> --no-index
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
from build_unp import money, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "GE.json")
ENGINE = os.path.join(HERE, "templates", "ge_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "GE")
SYMBOL = "GE"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"industrial": (-16, -4, 8, 17), "financial": (-36, -12, 13, 23), "revenue": (-17, -3, 11, 19),
                     "seg_margin": (-200, -90, 30, 180), "pretax_margin": (-290, -130, 20, 140)}
RULE_T_KEYS = {"industrial": (1, False), "financial": (1, False), "revenue": (1, False), "seg_margin": (10, False), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_b", "sales_pct", "ind_pct",
              "fin_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note", "seg_note",
              "margin_note", "eps_note", "orders_note", "cash_note", "next_print", "source_title", "fy_actual", "fin_name", "detail_source"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "more_quotes", "eps_guide", "eps_guide_note", "eps_bound", "rev_guide_usd_b", "note"}
YAHOO_FACTORS = {"2000-05-08": 3.0, "2019-02-26": 1.04, "2021-08-02": 0.125, "2023-01-04": 1.281, "2024-04-02": 1.253}   # every factor Yahoo books from 1998 on; a new one is refused
STOP = "2026-12-28"     # the Monday after the last week built (no filing after 2026-12-18 to 2026-12-24: GE 2026, gap fill): no date from it on is built
GUIDE_OPTIONAL = {"margin_words", "margin_scope", "eps_other", "withdrawn"}   # a margin figure for the industrial segments alone (GE 2010-2013); an EPS range on a basis of its own (GE 2014-2017)
THEMES = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]      # in the order they go live; each read, none in scope
THEME_SCOPE = {"ECOMMERCE": "physical retail, malls, grocery and distribution", "STREAMING": "linear television networks and pay-TV bundles",
               "ENERGY_TRANSITION": "oil, gas and coal reserves and refining", "EV": "combustion powertrains, auto parts and fuel retail",
               "CRYPTO": "payment networks, banks, exchanges and remittance",
               "GENAI": "software seats, IT services, agencies, education and search that generative AI can replace",
               "GLP1": "snacks, drinks and devices for sleep apnea, diabetes and the heart"}
INSURANCE_WORDS = {"Lending shrinks and asset gains stop": "Premiums and investment income shrink",       # the engine's words on the financial side once it is insurance alone
                   "Industry and finance turn together": "Equipment and services turn together",
                   "Credit losses and lower volume": "Lower volume and higher costs",
                   "Loss provisions, restructuring, interest": "Restructuring, separation costs, interest",
                   "volume, credit losses and restructuring charges": "volume, costs, restructuring and separation charges"}


def fiscal_year(day):
    """The company's fiscal year is the calendar year."""
    return int(day[:4])


def eps_rng(lo, hi):
    """an EPS range: '4.65-4.85'; a point: '4.10'"""
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def usd_rng(lo, hi):
    b = lambda v: f"{v:g}"
    return f"about ${b(lo)}B" if lo == hi else f"${b(lo)}-{b(hi)}B"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current), millions of dollars)."""
    (x0, x1) = r["x"]
    if "s" in r:
        return round((x1 / r["s"][1] - x0 / r["s"][0]) * 10000 + 0.0, 1)
    return round((x1 / x0 - 1) * 100 + 0.0, 2)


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


def check_basis(facts, h, as_of):
    """Every per-share figure and share count of a vintage, re-derived: as printed, over (times) the splits public on AS_OF that took effect
    after its source was published."""
    f = lambda sid: math.prod(s["ratio"] for s in facts["splits"] if facts["sources"][sid]["published"] < s["effective"] <= as_of)
    for y, e in h["eps_normalized"].items():
        d, n = h["eps_detail"][y], h["shares_detail"][y]
        assert d["divided_by"] == f(d["source"]) and abs(d["printed"] / d["divided_by"] - e) < 1e-4, (h["doc"], y, "EPS basis")
        assert n["times"] == f(n["source"]) and abs(n["printed_m"] * n["times"] - h["diluted_shares_m"][y]) < 0.06, (h["doc"], y, "share basis")


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "ind_pct": g(r["ind_prior_m"], r["ind_m"]), "fin_pct": g(r["fin_prior_m"], r["fin_m"]),
            "segm": mg(r["sp_m"], r["rev_m"]),
            "segm_bp": round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100 + 0.0, 1),
            "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def on_basis(facts, as_of):
    """The vintages, prints and dividends public on AS_OF, on its share basis: a split that took effect after a record was published and by AS_OF
    converts its per-share figures and share counts (the records keep them as printed). Returns them and the words for quoted figures."""
    f = lambda day: math.prod(s["ratio"] for s in facts["splits"] if day < s["effective"] <= as_of)
    note = lambda q: "" if q == 1 else " (as printed, on the shares before the 1-for-8 reverse split)"
    vs, ps, ds = [], [], []
    for v in facts["history_vintages"]:
        if v["published"] <= as_of:
            q = f(v["published"])
            if q != 1:
                v = {**v, "eps_normalized": {y: round(e / q, 4) for y, e in v["eps_normalized"].items()}, "diluted_shares_m": {y: round(n * q, 1) for y, n in v["diluted_shares_m"].items()},
                     "eps_detail": {y: {**d, "divided_by": d["divided_by"] * q} for y, d in v["eps_detail"].items()}, "shares_detail": {y: {**d, "times": d["times"] * q} for y, d in v["shares_detail"].items()},
                     "dividend_annual": round(v["dividend_annual"] / q, 4), "dividend_note": v["dividend_note"] + note(q), "eps_excluded": {y: t + note(q) for y, t in v["eps_excluded"].items()},
                     "normalization": v["normalization"] + note(q), "shares_note": v["shares_note"] + "; on the shares after the 1-for-8 reverse split of 2021"}
            vs.append(v)
    for p in facts["prints"]:
        if p["published"] <= as_of:
            q = f(p["published"])
            if q != 1:                                 # (a Q4 print that extends a history across a split has no encoding yet)
                assert not (p.get("fy_actual") and vs[-1]["published"] < p["published"]), (p["quarter"], "full-year actuals across a split")
                p = {**p, "eps_q": round(p["eps_q"] / q, 4) + 0.0, "eps_q_prior": round(p["eps_q_prior"] / q, 4) + 0.0, "diluted_shares_m": p["diluted_shares_m"] * q, "eps_note": p["eps_note"] + note(q)}
            ps.append(p)
    for d in facts["dividends"]:
        if d["published"] <= as_of:
            q = f(d["published"])
            ds.append(d if q == 1 else {**d, "quarterly": round(d["quarterly"] / q, 4), "note": d["note"] + note(q)})
    return vs, ps, ds, lambda day: note(f(day))


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of >= STOP:
        sys.exit(f"{as_of}: a filing of {STOP} is not in the fact sheet; encode the later filings first")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: round(f, 4) for d, f in yahoo.items() if d > "1998-01-01"} == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the "
                                                                                            "encoded ones")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factors: the price as traded
    dist = [x for x in facts["distributions"] if x["published"] <= as_of]
    for x in dist:                                                   # a spin-off Yahoo books as a split: undone for the days before it
        q = x["yahoo_numerator"] / x["yahoo_denominator"]
        assert x["effective"] <= as_of and round(yahoo.pop(x["effective"]), 4) == round(q, 4), (as_of, "the distribution must match the price data")
        px = {d: tuple(v * q for v in hlc) if d < x["effective"] else hlc for d, hlc in px.items()}
    if [x for x in facts.get("events", []) if x["published"] <= as_of]:
        sys.exit(f"{as_of}: the GE builder has no encoding for events; decide one first")
    assert {x["effective"]: x["ratio"] for x in facts["splits"] if x["effective"] <= as_of} == \
        {d: f for d, f in yahoo.items() if "1998-01-01" < d <= as_of}, (as_of, "the split records differ from Yahoo's")
    vintages, public, dividends, printed = on_basis(facts, as_of)
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert f"{y}-12-31" == end, (y, end)
        check_basis(facts, v, as_of)
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - GUIDE_OPTIONAL == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) ^ GUIDE_KEYS)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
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
        if a and a["fy"] > max(reported(h)):           # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert (a["eps_normalized"] is None) == ("excluded_note" in a) and (a["eps_normalized"] is None or a["eps_normalized"] > 0), (p["quarter"], "a year is excluded with its reason")
            if a["eps_normalized"] is None:            # a distorted year stays reported, outside the EPS history
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded_note"]}
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            for yy, r in a.get("restates", {}).items():    # the year before as the same release restates it
                if r["eps_normalized"] is None:            # an excluded year: its revenues, shares and reason
                    assert yy in h["eps_excluded"] and yy not in h["eps_normalized"], (p["quarter"], yy)
                    h["eps_excluded"] = {**h["eps_excluded"], yy: r["excluded_note"]}
                else:
                    assert yy in h["eps_normalized"], (p["quarter"], yy)
                for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                    if r[k] is not None:
                        h[k] = {**h[k], yy: r[k]}
    # a year printed again on new segment lines: they stand for it until a later year's figures replace it (display only)
    cast = [r for r in facts.get("segment_recasts", []) if r["published"] <= as_of and r["fy"] == max(reported(h))]
    if cast:
        h.update(groups=cast[-1]["groups"], groups_basis=cast[-1]["groups_basis"], prev_fy_op_margin=cast[-1]["op_margin"],
                 prev_fy_op_margin_note=cast[-1]["op_margin_note"])
    lines = [x for x in facts.get("business_lines", []) if h["published"] < x["published"] <= as_of]
    if lines:                                          # a sale closed since the vintage changes the header's line of businesses
        h.update({k: lines[-1][k] for k in ("business_line", "company_kind", "kind_text", "key_tail") if k in lines[-1]})
    ys = sorted(reported(h))
    if len(ys) > 10:   # the ten fiscal years to the latest one: a Q4 print's year that would make eleven drops the first
        keep = {str(y) for y in ys[-10:]}
        cut = lambda d: {k: v for k, v in d.items() if k in keep}
        h.update(eps_normalized=cut(h["eps_normalized"]), eps_excluded=cut(h.get("eps_excluded", {})), revenue_usd_b=cut(h["revenue_usd_b"]), diluted_shares_m=cut(h["diluted_shares_m"]),
                 pe_window_start=f"{ys[-10]}-01-01", extended=f'{h["extended"]}; FY{ys[0] % 100:02d} leaves (the ten fiscal years to the latest one)')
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
    wd = max((n for n, g in enumerate(guides) if g.get("withdrawn")), default=None)      # a withdrawal voids every range before it
    stated = lambda k: next((g for g in reversed(guides[(wd or 0):]) if g.get(k) is not None), None)
    ge, gr, bound, other = stated("eps_guide"), stated("rev_guide_usd_b"), stated("eps_bound"), stated("eps_other")
    other = other and {**other, "eps_other": other["eps_other"] + printed(other["published"])}
    none_ = "no range of reported EPS" if other else "no EPS range in numbers"
    ex_cur = [y for y in range(last_fy + 1, cur_fy)]      # the last full year itself is excluded: the one before it stands (method r2, NKE FY2018)
    assert all(y in excluded for y in ex_cur), (as_of, ex_cur)
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 4)
        eps_label = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']})"
    else:      # no range in numbers (a one-sided bound or words): the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        eps_label = eps_label_short = f"{fy_e}: {none_}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(f" (FY{y % 100:02d} is excluded)" for y in ex_cur)
        eps_label += "".join(f"; FY{y % 100:02d}: {excluded[y]}" for y in ex_cur)
    if gr:                     # fiscal-year revenue figure in dollars, read as growth on the last full year
        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide", f"{fy_now} guide", fy_now
        fwd_kind = (f"fiscal-year revenue guide {usd_rng(*gr['rev_guide_usd_b'])} ({gr['doc']}) on {fy_prev_s}'s ${last_rev:.3f}B "
                    "(no filing guides a quarter)")
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} revenue guide midpoint ({gr['doc']})"
    else:                      # no revenue guide in numbers: the latest quarter's revenue growth stands in
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} revenue growth (no {fy_now} guide)", f"{latest['quarter'][:2]} revenues YoY", latest["quarter"]
        fwd_kind = f"no revenue guide in numbers: {latest['quarter']} revenue growth"
        fy_rev_b, fy_rev_label = last_rev * (1 + latest["sales_pct"] / 100), f"the {fwd_label}, applied to the year"
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]     # no filing gives a margin guide in numbers
    mw = stated("margin_words")
    no_margin = f"no margin guide for the whole company ({(mw.get('margin_scope') or 'its industrial segments')}: {mw['margin_words']}, {mw['doc']})" if mw else "no margin guide in numbers"
    if guides:
        bits = ([f"EPS ${eps_rng(*ge['eps_guide'])} ({ge['doc']}: {ge['eps_guide_note']})"] if ge else [none_ + (f" ({other['eps_other']}, {other['doc']})" if other else "") + (f" ('{bound['eps_bound']}', a one-sided bound, {bound['doc']})" if bound else "")]) + \
               ([f"revenue {usd_rng(*gr['rev_guide_usd_b'])} ({pct_range(*fwd)} on {fy_prev_s}'s ${last_rev:.2f}B; {gr['doc']})"]
                if gr else ["no revenue guide in numbers"]) + \
               [no_margin] + \
               [f"{g['doc']}: '{g['quote']}' ({g['note']})" for g in guides[-1:] if g.get("note")]
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet; the latest quarter's revenue growth stands in"
    margin_comment = f"False: {no_margin}, so no guided step; the signal uses the latest quarter's change"
    cat3 = (f"(3) The {fy_now} EPS guide — ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" if ge
            else f"(3) A range of {fy_now} reported EPS — none in the filings to date; {other['eps_other']} ({other['doc']})" if other
            else f"(3) A {fy_now} EPS range in numbers — none stands since the withdrawal ({guides[wd]['doc']})" if wd is not None
            else f"(3) A {fy_now} EPS range in numbers — none in the filings to date")

    # ── dividend: the latest declared quarterly rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in dividends]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── listing (display): name and symbol of the date ──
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
    # the window: ten years to AS_OF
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

    # ── era-dependent text, from facts only: OFFSHORE is scoped to IT services and CLOUD (from 2012-10-30) to on-premise IT ──
    live = sorted((t["live_from"], k) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    live = [k for _, k in live]
    assert live and live == THEMES[:len(live)], (as_of, "a live theme needs its scope reading for this company first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live theme covers this business"
    what = h.get("company_kind", "a diversified industrial and financial company")
    theme_summary = f"no theme in the registry is live for {what} on this date; none has dated evidence"
    key_tail = h.get("key_tail") or ("Long-term service agreements and\n  the equipment backlog carry the industrial base; the financial side swings with credit\n"
                "  losses, asset sales and its access to funding.")
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for " + what + " on this "
           "date (OFFSHORE is scoped to IT services"
           + (f" and CLOUD to on-premise hardware, storage, databases and data-center outsourcing; {h['cloud_words']}" if "CLOUD" in live else "")
           + "".join(f"; {t} to {THEME_SCOPE[t]}: {h['theme_words'][t]}" for t in live[2:])
           + "), so the watch list is empty")
    kind = h["kind"]
    cat4 = f"(4) Orders and backlog, in the {latest['quarter']} release's words — {latest['orders_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                          "released on AS_OF, not before the open")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day after the {same_day[-1]['quarter']} print, released after the close)")

    names = [x for x in facts.get("company_names", []) if x["published"] <= as_of and x["effective"] <= as_of]
    company = names[-1]["name"] if names else h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides] + [public[i - 1]["source"]]
           + [x["source"] for x in cast[-1:] + lines[-1:] + names[-1:]] + [x["detail_source"] for x in (latest,) if "detail_source" in x]
           + [x["source"] for x in dist + facts["splits"] if "2010-01-01" < x["effective"] <= as_of]
           + [p["fy_actual"]["excluded_source"] for p in prints if "excluded_source" in p.get("fy_actual", {}) and p["published"] > h["published"]]
           + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}, on the share basis after the 3-for-1 split of 2000"})
    if dist:
        sources[-1]["supports"] += "; the days before the Wabtec distribution of 2019-02-26 are as traded" + "".join(f", and so are those before the {x['name']} distribution of {x['effective']}" for x in dist[1:])
    if any(x["effective"] == "2021-08-02" <= as_of for x in facts["splits"]):
        sources[-1]["supports"] = sources[-1]["supports"].replace("the 3-for-1 split of 2000", "the 1-for-8 reverse split of 2021")
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "ind_pct", "fin_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q",
                   "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    fin_name = latest.get("fin_name", "GECS")          # the statements' financial column: GECC once GECS was merged into it
    if fin_name != "GECS":
        assert engine.count("GECS") == 5, "the engine's mentions of the financial side changed"
        engine = engine.replace("GECS", fin_name)
    if fin_name == "Insurance":
        for a, b in INSURANCE_WORDS.items():
            assert engine.count(a) == 1, (a, "the engine's words changed")
            engine = engine.replace(a, b)
    activity = (f"Activity: {latest['sales_note']}; {latest['seg_note']}; {latest['margin_note']}; {latest['orders_note']}; {latest['cash_note']}; "
                f"EPS {latest['eps_note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} segment profit on revenues {latest['segm']:.2f}% ({latest['segm_bp']:+.0f}bp YoY), "
                   f"industrial sales {latest['ind_pct']:+.1f}%, {fin_name} revenues {latest['fin_pct']:+.1f}%")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ge.py from retro/facts/GE.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); industrial and "
               "financial services signals with the company's own rule-T thresholds")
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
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
PREV_SALES      = {R(prev)}   # the previous print's revenue growth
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, segment profit on revenues {h['prev_fy_op_margin']:.2f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['cash_label']} cash from GE's operating activities {'$' + format(h['cash_flow_b'], '.1f') + 'B' if h['cash_flow_b'] >= 0 else '$(' + format(-h['cash_flow_b'], '.1f') + ')B'}, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/GE)")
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
        print(f"{d}  {tag:<40}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
