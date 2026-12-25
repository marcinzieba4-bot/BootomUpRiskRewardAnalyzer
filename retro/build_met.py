#!/usr/bin/env python3
"""
Build MET retrospective models from the dated fact sheet (retro/facts/MET.json).

MetLife, Inc., NYSE: MET (CIK 1099219), life insurance and employee benefits. The AIG and CB sibling for a life insurer
(retro/README.md, "MET"): the same frozen rules (retro method r2), the same weekly dates and the same market statistics, the CB signal
set with the benefit ratio in the place of the combined ratio and MetLife's own rule-T thresholds (retro/templates/met_engine.py.tmpl).
For each as-of date the builder
  1. selects only the history vintage, prints, guides, dividends and capital notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's MET series), the adjusted series multiplied by the
     factors after AS_OF, so every close is the price as traded (the NOV, AZN, LMT and NFLX rule); a factor in Yahoo's series on or
     before AS_OF is refused until its encoding is decided,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

MetLife's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "MET"; decided before any MET model
was built or scored):
  - a print is the results release, which carries the whole statement of income;
  - revenue: total revenues as the statement adds them, net investment gains and losses in, as reported;
  - EPS: diluted, from continuing operations available to common shareholders, GAAP, each year from the latest filing that reports it;
    the company's 'operating earnings' also leave out net investment gains and losses, which recur: display only, guides on them too;
  - FY2000 (a part-year as a stock company) and FY2001 (distorted) are out, so the history and the P/E window start with FY2002;
  - a guide of net income per share in numbers is the current year's EPS (its midpoint, as published); a guided loss has no P/E and
    drops any earlier range, so the last full year's EPS stands (the rollover rule), as it does with no guide;
  - no filing guides total revenues or a margin: the latest quarter's total revenue growth stands in for the forward rate (the UNP rule);
  - FY2009 (a loss) and FY2012 (distorted by a goodwill impairment) are out of the history, each from its Q4 release ('excluded_note',
    'eps_excluded'): the last usable year's EPS stands, and the year's own days leave the P/E window ("MET 2010-2013");
  - dividend: the latest declared annual amount, from 2013 four times the quarterly one, each from the first filing that states it;
  - the distribution of Brighthouse Financial (2017-08-04, after the close) is a 'distributions' record: Yahoo's 1122:1000 of 2017-08-07 is no
    split, so it is undone for the days before that day and every price stays as traded (the SO, HON, ABT, COP and HPQ rule); the history
    keeps the business until a filing restates a year without it ("MET 2014-2017");
  - a quarter a later filing revises takes that filing's figures from its date ('restated', the BNY and PNC encoding): Q4 2017, for the
    reserve errors; a revised year is a vintage of its own ("MET 2018-2021");
  - the insurance accounting standard of 2023: the supplement of 2023-04-17 restates 2022 and the FY2023 10-K 2021, a vintage each; the fourth
    quarter of 2022 keeps its release, because no filing restates its year-ago quarter ("MET 2022-2026");
  - buybacks, the split-off, the 2008 offering and the 2009 capital statements are text ('capital', the latest public).

The builder refuses events, listings, company names, splits, any other factor of Yahoo's and every live theme without a reading until an encoding is
decided. The weekly date is the last trading day of the week, or in a print's week the first trading day after it; a print dated on a
Friday (filed after Thursday's close) dates its own week and meets that day's close.

Usage
  python3 retro/build_met.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_met.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_met.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_met.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_met.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_met.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MET/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "MET.json")
ENGINE = os.path.join(HERE, "templates", "met_engine.py.tmpl")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
OUT = os.path.join(ROOT, "staging", "retrospective", "MET")
SYMBOL = "MET"         # the series key and Yahoo's symbol
LISTED = "MET"         # NYSE: MET on every date
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"pfo": (-6, 1, 8, 32), "ben": (630, 240, -140, -530), "nii": (-15, -4, 7, 21), "bvps": (-4, 4, 12, 18),
                     "pretax_margin": (-680, -310, 60, 300)}
RULE_T_KEYS = {"pfo": (1, False), "ben": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: MetLife's fiscal year is the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current); $ millions)."""
    pct = lambda a, b: (b / a - 1) * 100
    if k in ("pfo", "nii"):
        return round(pct(*r[f"{k}_m"]) + 0.0, 2)
    if k == "bvps":
        return round(pct(*r["bvps"]) + 0.0, 2)
    if k == "ben":
        (b0, b1), (q0, q1) = r["ben_m"], r["premfee_m"]
        return round((b1 / q1 - b0 / q0) * 10000 + 0.0, 1)
    (p0, p1), (a0, a1) = r["pre_m"], r["rev_m"]
    return round((p1 / a1 - p0 / a0) * 10000 + 0.0, 1)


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


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions). A ratio needs a positive base: a margin
    over negative revenues, a growth rate against a negative or missing figure, has no value (None)."""
    r1 = lambda x: round(x + 0.0, 1)
    g = lambda a, b: r1((b / a - 1) * 100) if a is not None and a > 0 else None
    pm = lambda i, v: i / v * 100 if v > 0 else None
    m, m0 = pm(r["pretax_m"], r["revenue_m"]), pm(r["pretax_prior_m"], r["revenue_prior_m"])
    b, b0 = pm(r["benefits_m"], r["premiums_m"] + r["fees_m"]), pm(r["benefits_prior_m"], r["premiums_prior_m"] + r["fees_prior_m"])
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=g(r["revenue_prior_m"], r["revenue_m"]),
                seq_pct=g(r["revenue_prev_q_m"], r["revenue_m"]),
                pfo_pct=g(r["premiums_prior_m"] + r["fees_prior_m"] + r["other_prior_m"], r["premiums_m"] + r["fees_m"] + r["other_m"]),
                prem_pct=g(r["premiums_prior_m"], r["premiums_m"]), ben=round(b + 0.0, 2), ben_bp=r1((b - b0) * 100),
                nii_pct=g(r["nii_prior_m"], r["nii_m"]), bvps_pct=g(r["bvps_prior"], r["bvps"]),
                pretax_margin=None if m is None else round(m + 0.0, 2), pretax_margin_bp=None if None in (m, m0) else r1((m - m0) * 100))


def check_print(p, as_of="9999"):
    """Re-derive a print's growth rates, ratios and margins (and its restatements', once public) from its raw figures; they must match the
    fact sheet."""
    for x in [p] + [r for r in p.get("restated", []) if r["published"] <= as_of]:
        for k, v in derived(x["raw"]).items():
            assert x[k] == v, (p["quarter"], k, x[k], v)
        assert x["sales_pct"] is not None, (p["quarter"], "total revenue growth has no value: decide its encoding first")


def as_restated(p, as_of):
    """A print with its restatements applied, in order, once each is public (a quarter from the latest filing that reports it)."""
    q = p
    for rs in p.get("restated", []):
        if rs["published"] <= as_of:
            q = {**q, **{k: v for k, v in rs.items() if k not in ("published", "source", "rows")}}
            q["extra_sources"] = list(q.get("extra_sources", [])) + [rs["source"]]
    return q


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    # a factor of Yahoo's on or before AS_OF is a distribution on record, or the date is refused (a later range must encode it first)
    dists = [x for x in facts.get("distributions", []) if x["published"] <= as_of and x["effective"] <= as_of]
    if {d: v for d, v in yahoo.items() if d <= as_of} != {x["effective"]: x["yahoo_factor"][0] / x["yahoo_factor"][1] for x in dists}:
        sys.exit(f"{as_of}: a factor in Yahoo's series ({sorted(yahoo)}) or a distribution is not encoded; encode it first")
    # every price of the window as traded: Yahoo's adjusted series times the factors after AS_OF
    fx = retro_tool.split_factor(chart, as_of)
    # and, after a distribution, times the factor Yahoo books for it on the days before it
    undo = lambda d: math.prod(x["yahoo_factor"][0] / x["yahoo_factor"][1] for x in dists if d < x["effective"])
    px = {d: tuple(v * fx * undo(d) for v in hlc) for d, hlc in raw.items()}
    # no filing states an event of a live theme or a change of company name or listing: the builder refuses any such fact until
    # its encoding is decided
    for kind in ("events", "company_names", "listings", "splits"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the MET builder has no encoding for {kind}; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p, as_of)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    for y, sid in list(h["eps_sources"].items()) + list(h["shares_sources"].items()):
        assert facts["sources"][sid]["published"] <= h["published"], (y, sid, "a vintage fact published after its vintage")
    company, short, exchange, listed = h["company"], "MetLife", h["exchange"], LISTED
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    public = [as_restated(p, as_of) for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year older than its ten years stays out
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # a loss or distorted year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_benefit_ratio=a["benefit_ratio"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_pfo_growth=a["pfo_growth"], book_value_ps=a["book_value_ps"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    # (2018-2021) the year-end book value beside the history is the one a restatement of that year's fourth quarter gives, once public
    for p in public:
        if any(r["published"] <= as_of for r in p.get("restated", [])) and p["q"] == 4 and f"FY{p['fy'] % 100:02d}" == h["fy_label"]:
            h["book_value_ps"] = p["bvps_now"]
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"
    rng = lambda lo, hi: f"{money(lo)}-{money(hi)}"
    pr = lambda lo, hi: f"{lo:+g}% to {hi:+g}%"

    # ── current-year EPS: the latest range of net income per share for the year, its midpoint as published; a guided loss has no P/E and
    # drops any range before it; with no range the last full year's EPS stands (the rollover rule). Every other outlook is text ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert (g["eps_lo"] is None) == (g["eps_hi"] is None) and not (g.get("loss") and g["eps_lo"] is not None), (g["published"], "a guide's fields")
    guide = None
    for g in guides:
        guide = None if g.get("loss") else g if g["eps_lo"] is not None else guide
    stands = f"FY{last_fy % 100:02d}'s ${money(eps_hist[last_fy])} stands"
    gone_y = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    if guide:
        eps_now = (guide["eps_lo"] + guide["eps_hi"]) / 2
        assert eps_now > 0, (guide["published"], "a range whose midpoint is a loss has no P/E")
        eps_label = f"{fy_e}: midpoint of the net income range of ${guide['eps_lo']:.2f} to ${guide['eps_hi']:.2f} per share ({guide['source']}, {guide['published']}), discontinued operations in, as published"
        eps_label_short = f"{fy_e}: midpoint of the ${guide['eps_lo']:.2f}-{guide['eps_hi']:.2f} net income range"
    else:
        eps_now = eps_hist[last_fy]
        why_none = "the guided loss has no P/E" if guides and guides[-1].get("loss") else "no net income or GAAP EPS guide in any filing"
        eps_label = f"{fy_e}: {why_none}; {stands}{gone_y}"
        eps_label_short = f"{fy_e}: {why_none}, {stands}" + "".join(f", FY{y % 100:02d} excluded" for y in range(last_fy + 1, cur_fy))
    # (2014-2017) between a distribution and the first filing that restates a year without the business, the EPS holds what the price does not
    for x in dists:
        if h.get("without") != x["name"]:
            eps_label += f"; that EPS still holds {x['name']}, distributed on {x['distributed']}, which the price no longer does"
            eps_label_short += f" (with {x['name']}, no longer in the price)"
    fwd = [latest["sales_pct"]] * 2
    basis = "revenue growth"
    fwd_label = f"{latest['quarter']} {basis} (no {next_q} guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    outlook = guides[-1]["text"] if guides else f"no {fy_now} outlook in numbers in any filing"
    guide_text = (f"{next_q}: no guide of total revenues or of a margin in any filing; the latest quarter's {basis} stands in (the UNP rule). "
                  f"{fy_now}: {outlook}")
    own = "adjusted" if "the company's adjusted figure" in latest["eps_note"] else "operating"     # its name for them until the end of 2017
    cat3 = (f"(3) The {fy_now} outlook — " + (f"net income of ${guide['eps_lo']:.2f} to ${guide['eps_hi']:.2f} per share guided on {guide['published']}" if guide else
            "a net loss guided" if guides and guides[-1].get("loss") else f"{own} earnings only, where any is given") +
            f": {short} says net investment gains and losses cannot be forecast reliably, and they decide net income")
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: the latest declared annual amount, each from the first filing that states it ──
    divs = [(d["published"], d["annual"], d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── capital: the latest public transaction in the company's capital (text only: no number of it enters a rule) ──
    caps = [c for c in facts.get("capital", []) if c["published"] <= as_of]
    cap_text = f"; {caps[-1]['text']} ({caps[-1]['source']}, {caps[-1]['published']})" if caps else ""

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
    # the window: up to ten years, from the first year in the history (FY2002: the years before it are out)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))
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

    # ── era-dependent text, from facts only: no disruption theme is live for a life insurer on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Investment marks show up in book value before they reach earnings;\n"
                "  lower yields show up in net investment income first.")
    # book value per share has no growth rate where the year-ago figure holds a business distributed since
    bv_yoy = f"{latest['bvps_pct']:+.1f}% YoY" if latest["bvps_pct"] is not None else f"no change on the year before: that figure held {dists[-1]['name']}"
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Book value — ${latest['bvps_now']:.2f} a share at the end of {latest['quarter']} ({bv_yoy}): "
            "investment marks reach capital here first")
    live = sorted((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of)
    cloud = [t for t in live if t[1] == "CLOUD"]
    later = [t for t in live if t[1] not in ("OFFSHORE", "CLOUD")]
    if live[0][1] != "OFFSHORE" or (cloud and not h.get("cloud_note")) or [t for t in later if t[1] not in h.get("theme_notes", {})]:
        # a later range reads each new live theme on the 10-K in force first
        sys.exit(f"{as_of}: the MET builder has no reading of the live theme(s) {[k for _, k, _ in live if k not in h.get('theme_notes', {}) and k != 'OFFSHORE']}; decide one first")
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a life insurance and employee benefits group on this date "
           "(OFFSHORE is scoped to IT services" + "".join(f"; CLOUD, live from {d_}, to '{scope}', and {h['cloud_note']}" for d_, _, scope in cloud)
           + "".join(f"; {k}, live from {d_}, to '{scope}', and {h['theme_notes'][k]}" for d_, k, scope in later)
           + "), so the watch list is empty and these words stay here (the PEP obesity rule)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF occurs only in a week with no trading day after it: filed before that day's open, or after the close of the
    # day before, so it is public before AS_OF's close and dates its own week (the UNP Good Friday rule)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "after the close: the next trading day" in rt, (as_of, same_day[-1]["quarter"], rt)
        tag = (f"(day of the {same_day[-1]['quarter']} print, " + ("its 10-Q or 10-K public before the close)" if "during market hours" in rt else
                                                                         "before the open)" if "before the open" in rt else "public the evening before)"))

    ids = (list(h["sources"]) + sorted(set(h["eps_sources"].values()) | set(h["shares_sources"].values()), key=lambda x: int(x[2:]))
           + [g["source"] for g in guides[-1:]] + ([guide["source"]] if guide else [])
           + [x for p in prints for x in [p["source"]] + p.get("extra_sources", [])]
           + [public[i - 1]["source"]] + [x["source"] for x in dists] + ([dividend_src] if dividend_src else []) + ([caps[-1]["source"]] if caps else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    served = f"{listed} (served under {SYMBOL})" if listed != SYMBOL else listed
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {served} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "pfo_pct", "prem_pct", "ben", "ben_bp", "nii_pct", "bvps_pct",
                   "bvps_now", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "op_eps_q", "op_eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['pfo_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    cash_return = f"dividend {dividend_note}; book value ${latest['bvps_now']:,.2f} a share at the end of {latest['quarter']}{cap_text}"
    if latest["bvps_pct"] is None:                     # the engine's two lines on it print n/r
        for a_, b_ in (("book value per share {L['bvps_pct']:+.1f}%;", "book value per share {_now(L['bvps_pct'], '%')};"),
                       ("book value ({L['bvps_pct']:+.1f}% YoY)", "book value ({_now(L['bvps_pct'], '%')} YoY)")):
            assert engine.count(a_) == 1, a_
            engine = engine.replace(a_, b_)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_met.py from retro/facts/MET.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # series key
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); premiums and fees, benefit ratio, "
               "investment income, book value and pre-tax margin signals with MetLife's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days; from the first year in the history)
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
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # pre-tax margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # no guide of total revenues in any filing: the latest quarter's revenue growth (the UNP rule)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} total revenues {h['prev_fy_sales_growth']:+.1f}%, premiums, fees and other revenues {h['prev_fy_pfo_growth']:+.1f}%, benefits {h['prev_fy_benefit_ratio']:.1f}% of premiums and policy fees; {latest['quarter'].split()[0]} {latest['ben']:.1f}% ({latest['ben_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Book value ${latest['bvps_now']:,.2f} a share ({bv_yoy}) at the end of {latest['quarter']} ({h['fy_label']} ${h['book_value_ps']:,.2f}), dividend ${dividend:.2f} a year")}
REVENUE_TEXT    = {R(rev_text)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MET)")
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
