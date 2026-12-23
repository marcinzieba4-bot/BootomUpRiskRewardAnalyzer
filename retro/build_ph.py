#!/usr/bin/env python3
"""
Build PH retrospective models from the dated fact sheet (retro/facts/PH.json).

Parker-Hannifin Corporation, NYSE: PH (CIK 76334). The HON builder with a fiscal year that ends on June 30 (the MU and NKE rule), a split
before the first date built (the HAL rule) and guides by segment only (the MSFT segment rule): the same frozen rules (retro method r2), the
same weekly dates and the same market statistics, with Parker's own signals and rule-T thresholds (retro/templates/ph_engine.py.tmpl). For
each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's series is adjusted for the 3-for-2 splits of 1997-09-08
     and 2007-10-02, both before every date built, so the close is the price as traded and the window is on one share basis (the fact sheet
     converts every per-share figure printed before the second split),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any PH model was built; retro/README.md, "PH"):
  - EPS: diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it; a year the company published without
    a one-off charge uses that figure (FY2008, $5.61 without the litigation reserve: the ACN rule), and so does an earlier year the company
    first publishes that way in a later Q4 release, from that release (FY2013). No year is a loss or excluded;
  - current-FY EPS: the midpoint of the latest fiscal-year EPS range, from the releases. A Q4 release's guide is the next year's;
  - forward sales growth: while Parker guides sales by segment only and states no total, none is derived (the MSFT segment rule) and BASE takes
    the latest quarter's net sales growth plus the net buyback; the segment ranges are quoted in the guide text. From the Q3 FY13 slides
    (2013-04-25) a total range is stated: its midpoint is the forward growth;
  - guided margin step: none while no total is stated (the margin signal uses the latest quarter's pre-tax margin change); from the same slides
    the total segment margin range's midpoint against the last full year's segment margin (method r2's guided step, the HON rule). A guide
    before restructuring steps from the last year's margin on the company's same basis;
  - from the FY2021 guide (2020-08-06) the company's adjusted figures also leave out the amortization of acquired intangibles, which recurs: the
    reported EPS and margin ranges are used, and the reported year (the SYK 2014 and HON 2024 rule); earlier years keep the company's figures;
  - a guide the company withdraws (FY2020, 2020-04-30) voids every earlier one for its year: the last full year's EPS, the latest quarter's sales
    growth and no margin step stand in (the LOW 2020 rule);
  - a Q4 release's twelve months extend the history from its date until the 10-K, and the first of eleven years leaves (ten fiscal years);
  - from the Q4 FY25 release (2025-08-07) no slides are filed: the releases state the company's totals and no range by segment;
  - dividend: the latest quarterly rate from the first filing that states it in numbers, else the vintage's.
The kind is DURABLE: no 10-K to the date calls the business cyclical (the MU and MMM rule; the class label only). No disruption theme in
taxonomy_eras.json covers a diversified industrial to 2026 (OFFSHORE is scoped to IT services; CLOUD, ECOMMERCE, STREAMING, ENERGY_TRANSITION, EV, CRYPTO, GENAI and GLP1 are
read on the 10-Ks' own words from the day each goes live: THEME_NOTES), so the builder refuses events, a change of name, a later split and any other live theme until an
encoding is decided. From the Q1 FY14 print the two industrial signals carry the names the release gives those lines (the renamed-line rule).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. A release accepted during the session on the week's last trading day meets that day's close.

Output goes to staging/retrospective/PH until the series is added to the archive (--out archive/retrospective/PH).

Usage
  python3 retro/build_ph.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_ph.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_ph.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_ph.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_ph.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_ph.py 2008-01-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PH/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "PH.json")
ENGINE = os.path.join(HERE, "templates", "ph_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PH")
SYMBOL = "PH"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"na": (-21, -5, 11, 18), "intl": (-14, 0, 15, 34), "revenue": (-5, 3, 11, 17),
                     "seg_margin": (-860, -400, 50, 260), "pretax_margin": (-1120, -530, 70, 230)}
RULE_T_KEYS = {"na": 1, "intl": 1, "revenue": 1, "seg_margin": 10, "pretax_margin": 10}      # the rounding unit
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "na_pct", "intl_pct",
              "segm", "segm_bp", "ptm", "ptm_bp", "orders_pct", "eps_q", "eps_q_prior", "diluted_shares_m", "sales_note", "seg_note",
              "margin_note", "eps_note", "cash_note", "next_print", "fy_actual", "seg_names"}
SEG_GUIDE_KEYS = {"seg_sales_guide", "seg_margin_guide", "seg_base_m"}      # together, or none where the release states only totals (from Q4 FY25)
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_guide_note", "seg_guide_doc"}
# optional: the company's own totals (from the Q3 FY13 slides), the range as published beside the one without an item, renamed lines
GUIDE_OPTIONAL = SEG_GUIDE_KEYS | {"total_sales_guide", "total_margin_guide", "eps_guide_published", "seg_names",
                  "total_note", "total_sales_base_b",      # 2014-2017: what the stated totals leave out; the sales base when it is not last year's
                  "eps_guide_company", "total_margin_company", "total_margin_reported"}      # 2018-2021: the ranges on the basis not used (checked, not built on)
WITHDRAWN_KEYS = {"fy", "published", "source", "doc", "quote", "withdrawn"}      # a guide that withdraws the year's guide (the LOW 2020 rule)
# themes that go live after OFFSHORE, in order, and the vintage field that holds each one's reading on Parker's own words
THEME_NOTES = [("CLOUD", "cloud_note"), ("ECOMMERCE", "ecommerce_note"), ("STREAMING", "streaming_note"), ("ENERGY_TRANSITION", "transition_note"),
               ("EV", "ev_note"), ("CRYPTO", "crypto_note"), ("GENAI", "genai_note"), ("GLP1", "glp1_note")]
YAHOO_SPLITS = {"1997-09-08": 1.5, "2007-10-02": 1.5}     # Yahoo's splits since 1997; the builder refuses any other
SEG_NAMES = {"na": "Industrial North America", "intl": "Industrial International", "aero": "Aerospace", "cic": "Climate & Industrial Controls"}
RENAMED = {"na": "Diversified Industrial North America", "intl": "Diversified Industrial International"}
ENGINE_RENAMES = [("Industrial North America", "Diversified Industrial North America", 6), ("Industrial International", "Diversified Industrial International", 5),
                  ("Industrial\n  International ({", "Diversified Industrial\n  International ({", 1),
                  ('"Diversified Industrial North America sales", "%', '"Div. Industrial N. America sales", "%', 1),
                  ('"Diversified Industrial International sales", "%', '"Div. Industrial Int\'l sales", "%', 1),
                  ("Diversified Industrial International segments' net sales", "Diversified Industrial International businesses' net sales", 1),
                  ("the two segments' net sales", "the two businesses' net sales", 1)]


def fiscal_year(day):
    """Parker's fiscal year ends on June 30 and is named after the year it ends in."""
    return int(day[:4]) + (day[5:] > "06-30")


def eps_rng(lo, hi):
    """an EPS range: '3.70-3.80'; a point: '2.85'"""
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def rule_t_value(r):
    """One annual rule-T value from its raw figures (prior, current): a growth rate in percent, or a margin change in basis points."""
    x = r["x"]
    if "s" in r:
        return round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 10000 + 0.0, 1)
    return round((x[1] / x[0] - 1) * 100 + 0.0, 2)


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, unit in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, False), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derive(r):
    """A print's growth rates and margins from its raw published figures."""
    g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    segm, segm0 = mg(r["sp_m"], r.get("seg_rev_m", r["rev_m"])), mg(r["sp_prior_m"], r["rev_prior_m"])
    ptm, ptm0 = mg(r["pti_m"], r["rev_m"]), mg(r["pti_prior_m"], r["rev_prior_m"])
    return {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]), "na_pct": g(r["na_prior_m"], r["na_m"]),
            "intl_pct": g(r["intl_prior_m"], r["intl_m"]), "segm": segm, "segm_bp": round((segm - segm0) * 100, 1), "ptm": ptm,
            "ptm_bp": round((ptm - ptm0) * 100, 1), "eps_q": r.get("eps_company", round(r["eps_printed"] / r["split_factor"], 4)),
            "eps_q_prior": r.get("eps_prior_company", round(r["eps_prior_printed"] / r["split_factor"], 4)),
            "diluted_shares_m": round(r["dil_sh_printed_m"] * r["split_factor"], 3)}


def check_print(p):
    """A print must match its raw published figures (the share count within the printed count's rounding)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    for k, v in derive(p["raw"]).items():
        assert abs(p[k] - v) < (0.0016 if k == "diluted_shares_m" else 1e-9), (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: r for d, r in yahoo.items() if d > "1997-01-01"} == YAHOO_SPLITS, (as_of, "Yahoo's splits differ from the encoded ones")
    px = raw                                           # no split after the first date built: Yahoo's close is the price as traded
    for s in facts.get("splits", []):                  # a split the fact sheet's figures are already converted for precedes every date
        assert s["effective"] > as_of or (s.get("applied_in_generator") and yahoo.get(s["effective"]) == s["ratio"]), (as_of, s)
    if as_of < max(YAHOO_SPLITS):
        sys.exit(f"{as_of}: before the split of 2007-10-02, whose per-share figures the fact sheet has converted; no date before it is built")
    for kind in ("events", "company_names"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the PH builder has no encoding for {kind}; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v["fiscal_year_ends"].items():
            assert fiscal_year(end) == int(y) and fiscal_year(f"{y}-07-01") == int(y) + 1, (y, end)
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        if g.get("withdrawn"):
            assert set(g) == WITHDRAWN_KEYS, (g["doc"], "a withdrawal with other fields needs an encoding first")
            continue
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_OPTIONAL, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) ^ GUIDE_KEYS)
        assert len(SEG_GUIDE_KEYS & set(g)) == 3 or not SEG_GUIDE_KEYS & set(g) and "total_sales_guide" in g, (g["doc"], "segment ranges in part, or neither totals nor segments")
        assert ("total_sales_guide" in g) == ("total_margin_guide" in g), (g["doc"], "one total without the other needs an encoding first")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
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
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] > 0, (p["quarter"], "an excluded year needs an encoding first")
            restated = a.get("eps_restated", {})      # an earlier year the company first publishes without one-offs in this release (the ACN rule)
            assert set(restated) <= set(h["eps_normalized"]), (p["quarter"], "a restated year outside the history")
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], **restated, y: a["eps_normalized"]},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    ys = sorted(int(k) for k in h["eps_normalized"])
    if len(ys) > 10:   # the ten fiscal years to the latest one: a Q4 print's year that would make eleven drops the first
        keep = {str(y) for y in ys[-10:]}
        cut = lambda d: {k: v for k, v in d.items() if k in keep}
        h.update(eps_normalized=cut(h["eps_normalized"]), revenue_usd_b=cut(h["revenue_usd_b"]), diluted_shares_m=cut(h["diluted_shares_m"]),
                 extended=f'{h["extended"]}; FY{ys[0] % 100:02d} leaves (the ten fiscal years to the latest one)')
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
    gone_guide = next((g for g in reversed(guides) if g.get("withdrawn")), None)
    if gone_guide:     # a withdrawal voids every earlier guide for the year: the no-guide rules apply until a later one (the LOW 2020 rule)
        guides = guides[guides.index(gone_guide) + 1:]
    ge = guides[-1] if guides else None
    if ge:
        gone_guide = None
    if ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 4)
        eps_label = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']})"
    else:      # no numeric EPS guide yet: the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        eps_label = eps_label_short = (f"{fy_e}: the guide is withdrawn ({gone_guide['doc']}), FY{last_fy % 100:02d}'s ${money(eps_now)} stands" if gone_guide else
                                       f"{fy_e}: no numeric EPS guide yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
    # no consolidated sales guide (segment ranges only, none summed): the latest quarter's sales growth stands in (the UNP rule)
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = f"{latest['quarter']} sales growth (no total {fy_now} guide)", f"{latest['quarter'][:2]} sales YoY", latest["quarter"]
    fwd_kind = f"no consolidated sales guide (by segment only): {latest['quarter']} net sales growth"
    if gone_guide:
        fwd_kind = f"the {fy_now} guide is withdrawn: {latest['quarter']} net sales growth"
    fy_rev_b, fy_rev_label = last_rev * (1 + latest["sales_pct"] / 100), f"the {fwd_label}, applied to the year"
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    gt = next((g for g in reversed(guides) if "total_sales_guide" in g), None)
    if gt:     # the company states totals: the sales range's midpoint and method r2's guided margin step
        fwd = list(gt["total_sales_guide"])
        fwd_label = fwd_short = f"{fy_now} sales guide"
        fwd_period, fwd_kind = fy_now, f"total sales against {fy_prev_s}, as {gt['seg_guide_doc']} {'state' if 'seg_sales_guide' in gt else 'states'} it"
        fy_rev_b, fy_rev_label = last_rev * (1 + sum(fwd) / 200), f"{fy_now} sales guide midpoint"
        if "total_sales_base_b" in gt:     # growth stated against last year's sales without a business: the dollar base is the stated one
            assert 0.9 < gt["total_sales_base_b"] / last_rev <= 1, (as_of, gt["total_sales_base_b"], last_rev)
            fy_rev_b = gt["total_sales_base_b"] * (1 + sum(fwd) / 200)
            fy_rev_label += f" of {sum(fwd) / 2:+g}% on {fy_prev_s} sales of ${gt['total_sales_base_b']:.2f}B without the joint venture"
        margin_guided, fy_margin_base = True, round(sum(gt["total_margin_guide"]) / 2, 3)
    if ge:
        gname = {**SEG_NAMES, **ge.get("seg_names", {})}
        mrng = lambda v: f"{v[0]:.1f}%" if v[0] == v[1] else f"{v[0]:.1f}-{v[1]:.1f}%"      # one figure (2014) or a range
        total = (f"total sales against {fy_prev_s} {pct_range(*gt['total_sales_guide'])} and total segment margin "
                 f"{mrng(gt['total_margin_guide'])}, a step of {(fy_margin_base - h['prev_fy_op_margin']) * 100:+.0f}bp on {h['fy_label']}'s "
                 f"{h['prev_fy_op_margin']:.2f}%" + (f" ({gt['total_note']})" if gt.get("total_note") else "") if gt else "no consolidated sales or margin guide")
        seg = lambda key: ", ".join(f"{gname[k]} {pct_range(*v) if key == 'seg_sales_guide' else mrng(v)}" for k, v in ge[key].items())
        guide_text = (f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): EPS ${eps_rng(*ge['eps_guide'])} ({ge['doc']}: "
                      f"{ge['eps_guide_note']}); {total}; " + (f"by segment, in {ge['seg_guide_doc']}: sales against "
                      f"{fy_prev_s} {seg('seg_sales_guide')}; operating margins {seg('seg_margin_guide')}" if "seg_sales_guide" in ge else
                      f"no range by segment in {ge['seg_guide_doc']}"))
    elif gone_guide:
        guide_text = (f"{fy_now}: the guide is withdrawn ({gone_guide['doc']}: '{gone_guide['quote'].rstrip('.')}'), so no earlier range stands: "
                      f"FY{last_fy % 100:02d}'s ${money(eps_now)} is the current-year EPS and the latest quarter's sales growth stands in")
    else:
        guide_text = f"{fy_now}: no guide yet; the latest quarter's sales growth stands in (the UNP rule)"
    margin_comment = (f"True: the {fy_now} total segment margin guide, midpoint {fy_margin_base:.2f}% against {h['fy_label']}'s "
                      f"{h['prev_fy_op_margin']:.2f}%: method r2's guided step" if margin_guided else
                      "False: no consolidated margin guide in numbers, so no guided step; the signal uses the latest quarter's change")
    cat3 = (f"(3) The {fy_now} EPS guide — ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" if ge
            else f"(3) A new {fy_now} EPS guide — withdrawn in the {gone_guide['doc']}" if gone_guide
            else f"(3) A numeric {fy_now} EPS guide — none yet")

    # ── dividend: the latest declared quarterly rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── listing (display): NYSE: PH ──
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a diversified industrial on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    order = ["OFFSHORE"] + [k for k, _ in THEME_NOTES]
    assert [k for _, k, _ in live] == order[:len(live)], (as_of, "a live theme needs its scope reading for PH first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a diversified industrial"
    theme_summary = "no theme in the registry is live for a diversified industrial on this date; none has dated evidence"
    key_tail = "The 10-K ties results to\n  economic conditions in its industrial and aerospace markets."
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a diversified industrial on this date (OFFSHORE is scoped "
           "to IT services), so the watch list is empty")
    if len(live) > 1:   # from CLOUD's live date: each live theme with its registered scope, and the current 10-K's words
        fields = [f for _, f in THEME_NOTES][:len(live) - 1]
        assert all(h.get(f) for f in fields), (as_of, "a live theme: the vintage needs its reading of the 10-K", fields)
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json covers a diversified industrial on this date ("
               + "; ".join(f"{k}: {sc}" for _, k, sc in live) + f"), so the watch list is empty; {'; '.join(h[f] for f in fields)}")
    kind = h["kind"]
    cat4 = (f"(4) Corporate, interest and other costs — the gap between segment margin {latest['segm']:.2f}% and pre-tax margin "
            f"{latest['ptm']:.2f}% in {latest['quarter']}")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # a release accepted during the session on the week's last trading day dates its own week (the UNP Good Friday 2014 rule)
        assert "before the open" in rt or "before the close" in rt or f"after the close: counts from {as_of}" in rt, (
            as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day of the {same_day[-1]['quarter']} print, public before the close)" if "before the close" in rt else
               f"(day after the {same_day[-1]['quarter']} print, released after the close)")

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides] + [public[i - 1]["source"]]
           + ([gone_guide["source"]] if gone_guide else []) + ([dividend_src] if dividend_src else []) + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]} (days before 2007-10-02 adjusted for the 3-for-2 split)"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "na_pct", "intl_pct", "segm", "segm_bp", "ptm", "ptm_bp", "orders_pct", "eps_q",
                   "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = (f"Activity: {latest['sales_note']}; {latest['seg_note']}; {latest['margin_note']}; {latest['cash_note']}; "
                f"EPS {latest['eps_note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} segment margin {latest['segm']:.2f}% ({latest['segm_bp']:+.0f}bp YoY), "
                   f"orders {latest['orders_pct']:+.0f}%")
    fcf_text = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ph.py from retro/facts/PH.json: the constants below are the facts public on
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
               "signals with Parker's rule-T thresholds")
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
    names = latest.get("seg_names")
    if names:   # the renamed-line rule: the release's own names for the two industrial lines, short enough for the dashboard's columns
        assert names == RENAMED, (as_of, names, "new line names need an encoding first")
        for a, b, n in ENGINE_RENAMES:
            assert engine.count(a) == n, (engine.count(a), a)
            engine = engine.replace(a, b)
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + (engine))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/PH)")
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
