#!/usr/bin/env python3
"""
Build QCOM retrospective models from the dated fact sheet (retro/facts/QCOM.json).

QUALCOMM Incorporated, Nasdaq: QCOM (CIK 804328): CDMA chips (QCT), patent licences and royalties (QTL), wireless and internet services (QWI)
and strategic investments (QSI). The INTU sibling (build_intu.py: a GAAP range for the next quarter and the year in each release) with the
semiconductor signals of the MU, NVDA and LRCX series and Qualcomm's own rule-T thresholds (retro/templates/qcom_engine.py.tmpl): the same
frozen rules (retro method r2), weekly dates and market statistics. For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's series books no split after 2004-08-16, so every close
     from then on is the price as traded; the window's earlier days are on the basis of the per-share figures the 10-Ks since then print),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year ends on the last Sunday in September and carries the year it ends in. The method r2 inputs (retro/README.md, "QCOM"; decided
before any QCOM model was built or scored):
  - EPS: GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (the five-year data). FY2001, a loss,
    takes the years before it, so the history and the P/E window start with FY2002 ('eps_first_excluded', 'pe_window_start' 2001-10-01: the
    PFE 2003 and MU FY2003 rule); from the FY2012 10-K the history is the ten fiscal years to the latest one. The FY2011 10-K moves the FLO TV
    business to discontinued operations in FY2007-FY2011, and those years take its figures from its own date. The pro forma figures also leave out share-based compensation, which recurs: display only (the AVGO rule);
  - current-FY EPS: the midpoint of the fiscal-year GAAP diluted EPS range, as published, discontinued operations included where the range
    includes them (the PFE, TDG and ETN rule: the FY2011 ranges from July 2011 and the FY2012 ranges with the spectrum gain). A release that says the company is not providing
    EPS guidance ('eps_suspended', January to July 2009) voids the year's earlier EPS range, and that field only: the last full year's EPS
    stands (the LOW, ADBE and SPGI rule on a withdrawn guide, applied to the one field withdrawn);
  - forward revenue growth: the next quarter's GAAP revenue range against the same quarter a year before (the AAPL, NVDA and ADBE level rule);
    a release without an outlook ('no_outlook', July 2008) leaves the latest quarter's revenue growth (the UNP rule);
  - guided margin step: none. The operating income ranges are dollar levels, display only: no margin is derived from two guided dollar ranges
    (the MSFT rule). The margin signal takes the latest quarter's change;
  - the fiscal-year revenue range sets the segment bridge's total only (display);
  - the release of 2015-11-04 ends the yearly revenue and EPS ranges ('no_year_guide'): from then on the last full year's EPS stands on every date
    and the bridge takes the last full year's revenue at the forward growth rate (the NVDA, INTC and TXN rule, display);
  - a latest year distorted by one-off charges with no published figure without only them ('eps_excluded': FY2018, a loss; FY2025, a tax charge larger than its net income) leaves the EPS history and
    its own days leave the P/E window; its revenue and shares stay, and the last full year before it stands (the NKE FY2018 rule, MU's encoding);
  - dividend: the latest quarterly rate a filing states, annualized (the MSFT rule).
The kind is DURABLE: no 10-K of the range uses the word cyclical (the MU and INTC reading). OFFSHORE, the one theme live, is scoped to IT services.
CLOUD, live from 2012-10-30, is read on each 10-K's
own words ('cloud_quote'; None where the word does not appear) and stays out of scope; from the FY2014 10-K each vintage carries its reading of CLOUD,
ECOMMERCE, STREAMING and ENERGY_TRANSITION ('theme_readings'), and from the FY2019 10-K of EV and CRYPTO, from the FY2022 10-K of GENAI and GLP1, all out of scope. The builder refuses any other live theme, an event, a change of company name, a distribution and a split the fact sheet does not encode.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the
first trading day after it. A release after the close is dated the next trading day; one of those is a Friday (2008-11-07), the week's last
trading day, and meets its own close (public before the open; the AVGO rule). The release of 2009-04-27 came before the open.

Output goes to staging/retrospective/QCOM until the series is added to the archive (--out archive/retrospective/QCOM).

Usage
  python3 retro/build_qcom.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_qcom.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_qcom.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_qcom.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_qcom.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_qcom.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/QCOM/20*/ --no-index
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "QCOM.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "qcom_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "QCOM")
SYMBOL = "QCOM"
HISTORY_YEARS = 10
# the guide fields this builder has an encoding for; any other field needs its encoding decided first
GUIDE_KEYS = {"fy", "published", "source", "doc", "quarter", "level_stated", "level_m", "prior_label", "prior_sales_m", "prior_source", "prior_row",
              "yoy_pct", "quote", "growth_quote", "display", "note",
              "rev_guide_m", "rev_quote",                                # the fiscal-year revenue range (the segment bridge)
              "op_income_guide_m", "op_income_quote",                    # the fiscal-year GAAP operating income range (display)
              "eps_guide", "eps_quote", "eps_guide_note", "eps_non_gaap", "eps_adjustments",   # the fiscal-year GAAP EPS range
              "eps_suspended", "fy_words",      # the release's words that it gives no EPS guidance; words about ranges that stand
              "no_year_guide"}      # (QCOM 2014-2017) the words that end the yearly revenue and EPS ranges for good: in force until a later range for a year
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-55, -19, 18, 60), "gross_margin": (-440, -120, 200, 1600), "opex_gap": (56, 31, 5, -15),
                     "inventory_gap": (136, 70, 4, -51), "op_margin": (-4500, -2120, 270, 2740)}
RULE_T_KEYS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True),
               "op_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Qualcomm's fiscal year n ends on the last Sunday in September of calendar year n (each 10-K)."""
    d = dt.date(n, 9, 30)
    return (d - dt.timedelta((d.weekday() - 6) % 7)).isoformat()


def fiscal_year(day):
    y = int(day[:4])
    return y if day <= fiscal_year_end(y) else y + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions, (prior, current))."""
    pct = lambda a, b: (b / a - 1) * 100
    s0, s1 = r["sales_m"]
    if k == "revenue":
        return round(pct(s0, s1) + 0.0, 2)
    if k in ("gross_margin", "op_margin"):
        a, b = r["gross_profit_m" if k == "gross_margin" else "op_income_m"]
        return round((b / s1 - a / s0) * 10000 + 0.0, 1)
    return round(pct(*r["opex_m" if k == "opex_gap" else "inventory_m"]) - pct(s0, s1) + 0.0, 2)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent or points and to 10 bp."""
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
    """Re-derive a print's growth rates, margins and gaps from its raw published figures ($ millions; they must match)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    sg = pct(r["sales_prior_m"], r["sales_m"])
    gm, gm0 = r["gross_profit_m"] / r["sales_m"] * 100, r["gross_profit_prior_m"] / r["sales_prior_m"] * 100
    om, om0 = r["op_income_m"] / r["sales_m"] * 100, r["op_income_prior_m"] / r["sales_prior_m"] * 100
    ox, ig = pct(r["opex_prior_m"], r["opex_m"]), pct(r["inventory_prior_m"], r["inventory_m"])
    want = dict(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=r1(sg), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])),
                gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100), op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100),
                opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), inventory_b=round(r["inventory_m"] / 1000, 4), inventory_pct=r1(ig), inventory_gap_pp=r1(ig - sg))
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def check_guide(g):
    if g.get("level_stated"):     # a dollar range for the next quarter, read against the year-ago quarter
        lv = g["level_m"]
        assert lv[0] <= lv[1], (g["doc"], lv)
        assert [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in lv] == g["yoy_pct"], (g["doc"], "yoy")
    if g.get("eps_guide") is not None:
        assert g["eps_guide"][0] <= g["eps_guide"][1] and not g.get("eps_suspended"), g["doc"]


def _range(v):
    lo, hi = v
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def _eps_rng(v):
    m = lambda x: f"({money(-x)})" if x < 0 else money(x)
    return m(v[0]) if v[0] == v[1] else f"{m(v[0])}-{m(v[1])}"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # Yahoo's series is split-adjusted; a split after AS_OF would put it on the AS_OF share basis
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    yahoo_splits = sorted(dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                          for v in chart.get("events", {}).get("splits", {}).values())
    assert all(s["effective"] in yahoo_splits for s in facts.get("splits", [])), "a split's effective date must match the price data"
    # a split in the price data after the last one the fact sheet encodes, on or before AS_OF, needs its encoding first
    last_enc = max(s["effective"] for s in facts["splits"] if s["effective"] <= "2008-01-01")      # every per-share fact of the sheet is on the basis after 2004-08-16
    if any(last_enc < d <= as_of for d in yahoo_splits):
        sys.exit(f"{as_of}: the price data has a split the fact sheet does not encode; encode it first")
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    for kind in ("events", "distributions", "company_names"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the QCOM builder has no encoding for {kind}; decide one first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:      # a guide public on AS_OF may carry only encoded fields
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        check_guide(g)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for v in facts["history_vintages"]:
        assert v["fiscal_year"] == "ends on the last Sunday in September"
        if v["published"] > as_of:      # a vintage not yet public is not looked at
            continue
        first = min(int(y) for y in v["eps_normalized"])      # the year after the excluded ones, or the first of ten full years
        if not v["eps_first_excluded"]:      # (QCOM 2010-2013) no excluded year left in the ten: ten full years without a gap
            yrs = {int(y) for y in v["eps_normalized"]} | {int(y) for y in v.get("eps_excluded", {})}      # (QCOM 2018-2021) an excluded year still counts among the ten
            assert len(yrs) == HISTORY_YEARS == max(yrs) - min(yrs) + 1 == len(v["revenue_usd_b"]), "ten full years needed"
            assert not set(v["eps_normalized"]) & set(v.get("eps_excluded", {})), "a year is either in the history or out of it"
            continue
        assert first == max(int(y) for y in v["eps_first_excluded"]) + 1 or len(v["eps_normalized"]) == HISTORY_YEARS, "a gap in the history"
        assert len(v["eps_normalized"]) == max(int(y) for y in v["eps_normalized"]) - first + 1, "a gap in the history"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}      # an excluded year is still reported
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # (QCOM 2018-2021) an excluded year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # the ten fiscal years to the latest one (a Q4 print's year keeps the history at ten)
    keep = sorted(reported(h))[-HISTORY_YEARS:]
    trim = lambda d: {y: v for y, v in d.items() if int(y) in keep}
    h.update(eps_normalized=trim(h["eps_normalized"]), revenue_usd_b=trim(h["revenue_usd_b"]), diluted_shares_m=trim(h["diluted_shares_m"]),
             eps_excluded=trim(h.get("eps_excluded", {})))
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)      # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} FY{(latest['fy'] + (1 if nq == 4 else 0)) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    fy_guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    stated = lambda k: next((g for g in reversed(fy_guides) if g.get(k) is not None), None)
    ge = next((g for g in reversed(fy_guides) if g.get("eps_guide") is not None or g.get("eps_suspended")), None)
    g_sus = ge if ge and ge.get("eps_suspended") else None        # the latest word on EPS is that no EPS guidance is given
    ge = None if g_sus else ge
    sus = (g_sus["eps_suspended"], g_sus["doc"]) if g_sus else None
    if not ge and not sus:      # (QCOM 2014-2017) the yearly ranges ended for good: the statement stands in the years after it too
        g_end = next((g for g in reversed(facts["guides"]) if g["published"] <= as_of and g.get("no_year_guide")), None)
        sus = (g_end["no_year_guide"], g_end["doc"]) if g_end else None
    gr = stated("rev_guide_m")
    if ge and sum(ge["eps_guide"]) / 2 <= 0:
        sys.exit(f"{as_of}: no positive FY{cur_fy} GAAP EPS range is public; decide the encoding first")
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 6)
        eps_label = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${_eps_rng(ge['eps_guide'])}, {ge['doc']})"
    else:       # EPS guidance suspended: the last full year's EPS stands (the rollover rule)
        assert sus, (as_of, "no EPS range for the year: decide the encoding first")
        eps_now = eps_hist[last_fy]
        no_eps = f"the company gives no {fy_now} EPS guidance ('{sus[0]}', {sus[1]})"
        gap = range(last_fy + 1, cur_fy)
        eps_label = f"{fy_e}: {no_eps}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in gap)
        eps_label_short = f"no {fy_now} EPS guidance ({sus[1]}): FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(f" (FY{y % 100:02d} excluded)" for y in gap)
    # ── forward revenue growth: the latest range for the quarter after the latest print, as growth on the same quarter a year before ──
    qg = [g for g in facts["guides"] if g["published"] <= as_of and g.get("quarter") == next_q and g.get("level_stated")]
    if qg:
        g = qg[-1]
        fwd = list(g["yoy_pct"])
        fwd_label = f"{next_q} revenue guide ({g['doc']})"
        fwd_short, fwd_period = f"{next_q} guide YoY", next_q
        q_text = (f"{next_q} revenue ${g['level_m'][0]:,.0f}-{g['level_m'][1]:,.0f}M ('{g['quote']}') against {g['prior_label']}'s ${g['prior_sales_m']:,.0f}M ({g['prior_source']}): "
                  f"{_range(fwd)} YoY" + (f" (the release's own rounding: '{g['growth_quote']}')" if g.get("growth_quote") else "") + f"; display only: '{g['display']}'")
        guide_ids = [g["source"], g["prior_source"]]
    else:       # no range for the next quarter in a filing: the latest quarter's revenue growth stands in (the UNP rule)
        assert latest.get("no_outlook"), (as_of, "no next-quarter range: decide the encoding first")
        fwd = [latest["sales_pct"]] * 2
        fwd_label = f"{latest['quarter']} revenue growth (no {next_q} range in a filing)"
        fwd_short, fwd_period = f"{latest['quarter']} revenue YoY", latest["quarter"]
        q_text = (f"{next_q}: no revenue range in a filing (the {latest['quarter']} release gives no outlook: '{latest['no_outlook_quote']}'), so the latest quarter's revenue growth stands in "
                  "(the UNP rule)")
        guide_ids = []
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev = f"FY{max(rev) % 100:02d}"
    pct_rng = lambda v: f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}-{v[1]:g}%"
    # the fiscal-year revenue range: the segment bridge only (display)
    if gr:
        fy_rev_b = sum(gr["rev_guide_m"]) / 2 / 1000
        fy_rev_label = f"{fy_now} revenue guide (${gr['rev_guide_m'][0]:,.0f}-{gr['rev_guide_m'][1]:,.0f}M, {gr['doc']})"
        rev_bit = f"revenue ${gr['rev_guide_m'][0]:,.0f}-{gr['rev_guide_m'][1]:,.0f}M ('{gr['rev_quote']}', {gr['doc']}; the segment bridge only)"
    else:       # (QCOM 2014-2017) no yearly revenue range either: the last full year's revenue at the forward growth rate (the NVDA, INTC and TXN rule)
        assert sus and qg, (as_of, "no fiscal-year revenue range: decide the encoding first")
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
        fy_rev_label = f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)"
        rev_bit = f"no {fy_now} revenue range either: the segment bridge takes {fy_prev}'s ${last_rev:.3f}B at the {fwd_period} range's midpoint growth"
    bits = [(f"GAAP diluted EPS ${_eps_rng(ge['eps_guide'])} ('{ge['eps_quote']}', {ge['doc']}); {ge['eps_non_gaap']}, display only ('{ge['eps_adjustments']}')" if ge else
             f"{no_eps}, so FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(f" (FY{y % 100:02d} is left out as a year distorted by one-off charges)" for y in gap)),
            rev_bit]
    go = stated("op_income_guide_m")
    if go:
        bits.append(f"GAAP operating income ${go['op_income_guide_m'][0]:,.0f}-{go['op_income_guide_m'][1]:,.0f}M ('{go['op_income_quote']}', {go['doc']}; dollars, display only)")
    noted = gr or qg[-1]       # the note of the release whose ranges are in force
    if noted.get("note"):
        bits.append(noted["note"])
    fw = next((g for g in reversed(fy_guides) if g.get("fy_words") and g["published"] > max(noted["published"], latest["published"])), None)
    if fw:      # words about a quarter against its range: the last numeric ranges stand (the ACN rule)
        bits.append(f"'{fw['fy_words']}' ({fw['doc']}): words, so the last numeric ranges stand")
    guide_text = (f"{next_q} outlook: {q_text}; {fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in fy_guides))}): " + "; ".join(bits)
                  + f"; no {fy_now} operating margin is guided, so no guided step (none is derived from two dollar ranges)")
    cat3 = (f"(3) The {fy_now} EPS guide — ${_eps_rng(ge['eps_guide'])} GAAP ({ge['doc']})" if ge else f"(3) A numeric {fy_now} EPS range — the company gives none ({sus[1]})")
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    guide_src = [g["source"] for g in fy_guides] + ([g_end["source"]] if not ge and not g_sus else [])

    # ── dividend: the latest declared quarterly rate public on AS_OF, annualized, from a release or the vintage ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, div_src = max(divs, key=lambda x: x[0])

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
    fy = lambda d: min(fiscal_year(d), cur_fy)    # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    gone = sorted({fy(d) for d in window} & set(excluded))      # (QCOM 2018-2021) an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme is live for a chip and licensing company on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A slowdown shows up in the next quarter's revenue guide first, then in\n"
                "  the gross margin and inventories.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of))
    names = [k for _, k in live]
    known = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]      # (QCOM 2022-2026) GENAI and GLP1 read alike
    assert names == known[:len(names)], (as_of, live, "a theme with no encoding is live: decide its encoding first")
    if "theme_readings" in h:      # (QCOM 2014-2017) each live theme read on the vintage's own words: all out of scope
        rd, sc = h["theme_readings"], lambda k: f"{k} (live from {TAXO['themes'][k]['live_from']}, scoped to '{TAXO['themes'][k]['scope']}')"
        assert set(names[1:]) <= set(rd), (as_of, "the vintage needs its reading of each live theme")
        why = (h["why"] + "; of the themes in taxonomy_eras.json live on this date, OFFSHORE is scoped to IT services and the others are read as out of scope for a designer and licensor "
               f"of wireless chips on the FY20{vintages[-1]['fy_label'][2:]} 10-K's own words: " + "; ".join(f"{sc(k)}: {rd[k]}" for k in names[1:])
               + "; so the watch list is empty (the MU and INTC reading)")
    elif len(names) > 2:
        sys.exit(f"{as_of}: the vintage has no reading of {names[2:]}; decide it first")
    elif "CLOUD" in names:      # (QCOM 2010-2013) read on the vintage's own words: out of scope
        assert "cloud_quote" in h, (as_of, "the vintage needs its cloud words")
        doc = f"FY20{vintages[-1]['fy_label'][2:]} 10-K"
        said = (f"the {doc}'s one sentence with the word is about Qualcomm's own location products ('{h['cloud_quote']}')" if h["cloud_quote"] else
                f"the word does not appear in the {doc}")
        why = (h["why"] + "; of the themes in taxonomy_eras.json live on this date, OFFSHORE is scoped to IT services and CLOUD (live from "
               f"{TAXO['themes']['CLOUD']['live_from']}, scoped to '{TAXO['themes']['CLOUD']['scope']}') is read as out of scope for a designer and licensor of wireless chips: "
               f"{said}, so the watch list is empty (the MU and INTC reading)")
    else:
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a designer and licensor of wireless chips on this date (OFFSHORE, the one theme live, is "
           "scoped to IT services), so the watch list is empty (the MU and INTC reading)")
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% against revenue {latest['sales_pct']:+.1f}% in {latest['quarter']} ({latest['inventory_gap_pp']:+.1f}pp)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + guide_ids + guide_src + ([div_src] if div_src else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, QCOM and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/QCOM/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's split-adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "inventory_b", "inventory_pct", "inventory_gap_pp", "gross_margin",
                   "gross_margin_bp", "op_margin", "op_margin_bp", "opex_pct", "opex_gap_pp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['inventory_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    if not h["eps_first_excluded"]:      # (QCOM 2010-2013) the engine's comment on the first year of the history, once the history is ten full years
        old = "Qualcomm's history starts with\n# FY2002 (FY2001, a loss, takes the years before it), long enough to measure every rule, so each line is r2's."
        assert engine.count(old) == 1
        engine = engine.replace(old, "Qualcomm's history holds\n# ten " + ("full fiscal years" if not excluded else "fiscal years less " + ", ".join(f"FY{y}" for y in sorted(excluded)) + " (left out)")
                                + ", long enough to measure every rule, so each line is r2's.")
    R = repr
    head = f'''#!/usr/bin/env python3
"""
QCOM Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: QCOM)  ·  {h["business_line"]}
Generated by retro/build_qcom.py from retro/facts/QCOM.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "QCOM"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); semiconductor signals with "
               "Qualcomm's rule-T thresholds; fiscal years ending on the last Sunday in September")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the AS_OF share basis) ───────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's split-adjusted close x{fx:g})
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenue, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}), the {next_q} and {fy_now} guides ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {"the next-quarter revenue range as growth on the same quarter a year before" if qg else "no next-quarter range in a filing: the latest quarter's revenue growth"}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no fiscal-year margin is guided, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, gross margin {h['prev_fy_gross_margin']:.1f}%; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and marketable securities ${latest['cash_b']:.3f}B ({latest['quarter']}), {h['debt_note']}, {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year")}
REVENUE_TEXT    = {R(rev_text)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/QCOM)")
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
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
