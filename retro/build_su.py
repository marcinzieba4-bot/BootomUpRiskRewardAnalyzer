#!/usr/bin/env python3
"""
Build SU retrospective models from the dated fact sheet (retro/facts/SU.json).

Schneider Electric SA (Euronext Paris: SU, euros; Yahoo SU.PA): the OR builder on Paris trading days (retro method r2) with an
electrical-equipment company's facts. For each as-of date the builder
  1. selects only the history vintage, prints, objectives, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "SU"):
  - EPS is diluted EPS as published, French GAAP to 2003 and IFRS from 2004; 2001 without the write-down of the Legrand shares, the company's
    own figure; the annual results release adds its year until the next document de référence,
  - current-FY EPS: the company gives no EPS objective, so the last full year's stands,
  - forward revenue growth: the year's organic sales objective while a range or a figure stands; a minimum is a one-sided bound and replaces it
    with no field, so the latest quarter's organic growth (reported growth where the document states none) applies,
  - guided margin step: the EBITA margin objective, where it is a figure, against the last full year's margin on the basis the objective names,
  - a print is a quarter's sales, or a results release; each carries the latest results on hand at its day, a half or a year,
  - prices are as traded: Yahoo's later split is undone, and so is the March 2007 rights issue its series holds without listing it.
Added for 2010-2013 (retro/README.md, "SU 2010-2013"): 2009 as the half-year report of July 2010 restates it is a vintage of its own; the
two-for-one split of 2011-09-02 (`splits`; on_basis) puts per-share figures and share counts on each date's basis; 2012 is the company's EPS
without its goodwill write-down; a dated note leaves once two later annual reports are out; CLOUD is read on the annual report in force.
Added for 2014-2017 (retro/README.md, "SU 2014-2017"): a company name counts from the first document read that uses it; a margin objective in
points against the year before, before currency effects, is a step from that year's adjusted margin; new words that contradict a margin range
replace it with no field (`margin_replaced`); 2014 to 2016 are the company's adjusted EPS from the 2015 results on; ECOMMERCE, STREAMING and
ENERGY_TRANSITION are read like CLOUD.
Added for 2018-2021 (retro/README.md, "SU 2018-2021"): a suspension of the year's objectives (`withdrawn`, March 2020) voids every earlier objective
for that year; dated notes for the purchases of these years; EV and CRYPTO are read like CLOUD.
Added for 2022-2026 (retro/README.md, "SU 2022-2026"): dated notes for the exit from Russia, the purchases and the capital increase of these years; GENAI
and GLP1 are read like CLOUD. No new rule.

  python3 retro/build_su.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_su.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_su.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_su.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_su.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SU/20*/ --no-index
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "SU.json")
ENGINE = os.path.join(HERE, "templates", "su_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SU")
SYMBOL = "SU.PA"                      # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
YAHOO_FACTORS = {"2011-09-02": 2.0}   # the factors Yahoo books on SU.PA: any other needs its encoding first
RIGHTS_FACTOR = 1.012041              # the one retro_tool.py adds for Yahoo in March 2007: undone below on the fact sheet's day, so its own day is not used
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-25, -8, 10, 18), "ebita_margin": (-480, -200, 80, 140), "organic": (-18, -5, 7, 11), "eps": (-112, -46, 19, 32), "cf": (-17, -3, 11, 34)}
RULE_T_KEYS = {"sales": (1, False), "ebita_margin": (10, False), "organic": (1, False), "eps": (1, False), "cf": (1, False)}  # (unit, lower is better)
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "also", "release", "release_time", "raw", "sales_b", "sales_pct", "org_pct", "fwd_note", "period", "results_new",
              "ebita_margin", "ebita_margin_bp", "eps", "eps_prior", "eps_pct", "cf_m", "cf_prior_m", "cf_pct", "next_print", "fy_actual"}
GUIDE_OPTIONAL = {"org_pct",          # the year's organic sales objective in numbers: [low, high]
                  "margin_pct", "margin_base", "margin_base_note", "margin_base_source",      # the EBITA margin objective, and the last full year's margin on its basis
                  "org_bound", "margin_bound",      # a stated minimum: a one-sided bound, no field; it takes the place of an earlier range
                  "margin_replaced",  # an objective in words that contradicts the margin range before it: that range no longer stands
                  "withdrawn",        # the year's objectives suspended: no earlier one for that year stands (the LOW, HON and BAS 2020 rule)
                  "english"}          # the company's own English text: its words need no translation
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "translation"}
NOTE_KEYS = {"kind", "published", "source", "text"}
NOTE_KINDS = ("apc", "impairment", "scrip", "areva", "telvent", "invensys", "disposal", "aveva", "asco", "solar", "buyback",
              "ige", "india", "rib", "osisoft", "software", "convertible",      # the purchases and the convertible bonds of 2018-2021
              "russia", "antitrust", "ecoact", "bentley", "planon", "motivair", "starcharge", "leadership", "cognite", "shelly", "ptc")      # 2022-2026
SOURCE_KEYS = ("published", "filed", "title", "url", "supports")      # the register's file names carry later deposit dates: never printed
# what a results release's full year replaces in the vintage until the next document de référence
ACTUAL_KEYS = ("prev_fy_op_margin", "prev_fy_op_margin_note", "profit_name", "prev_fy_net_margin", "prev_fy_sales_growth", "prev_fy_op_growth", "prev_fy_eps_growth", "tax_rate",
               "tax_note", "fcf_label", "cf_b", "fcf_b", "debt_text", "groups", "groups_basis")


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def _span(v):
    return f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}% to {v[1]:g}%"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions, the year before first), or the growth the company states."""
    if k == "organic":
        return r["stated"]
    if k == "ebita_margin":
        (a0, a1), (p0, p1) = r["sales_m"], r["profit_m"]
        return round((p1 / a1 - p0 / a0) * 10000, 1)
    return round((r["m"][1] / r["m"][0] - 1) * 100, 2)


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
    """Re-derive a print's rates from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r, h = p["raw"], p["raw"]["results"]
    m = lambda k, i: h[k][i] / h["sales"][i] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "ebita_margin": round(m("ebita", 0), 2), "ebita_margin_bp": round((m("ebita", 0) - m("ebita", 1)) * 100, 1),
            "eps": h["eps"][0], "eps_prior": h["eps"][1], "eps_pct": round((h["eps"][0] / h["eps"][1] - 1) * 100, 1), "cf_m": h["cf"][0], "cf_prior_m": h["cf"][1],
            "cf_pct": round((h["cf"][0] / h["cf"][1] - 1) * 100, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert abs(p["sales_pct"] - (r["rev_m"] / r["rev_prior_m"] - 1) * 100) < 0.11, (p["quarter"], "reported sales growth as stated, on unrounded figures")


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis (the NVDA, GOOG and NFLX helper): a split effective on or before AS_OF
    divides per-share figures published before it by its ratio and multiplies share counts by it. A figure's basis is the date of the document it
    comes from ('eps_sources' and 'shares_sources' of a vintage, else the vintage's own date). Without such a split nothing changes."""
    splits = [s for s in facts["splits"] if s["effective"] <= as_of]
    if not splits:
        return facts, []
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    pub = lambda v, src, y: facts["sources"][v[src][y]]["published"] if y in v.get(src, {}) else v["published"]
    for v in facts["history_vintages"]:
        notes = []
        for s in splits:
            ys = [y for y in sorted(v["eps_normalized"], key=int) if pub(v, "eps_sources", y) < s["effective"]]
            if ys:
                notes.append(f"per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']} ({s['source']}) on FY{ys[0][2:]}{f"-FY{ys[-1][2:]}" if len(ys) > 1 else ""}, as first published")
        v["eps_normalized"] = {y: x / k(pub(v, "eps_sources", y)) for y, x in v["eps_normalized"].items()}
        v["shares_m"] = {y: x * k(pub(v, "shares_sources", y)) for y, x in v["shares_m"].items()}
        v["normalization"] = "; ".join([v["normalization"], *notes])
        if k(v["published"]) != 1:
            v["dividend_annual"], v["dividend_note"] = v["dividend_annual"] / k(v["published"]), v["dividend_note"] + f", ÷{k(v['published']):g} for the split"
    for p in facts["prints"]:
        r = k(p["published"])
        if r != 1:
            p["eps"], p["eps_prior"] = p["eps"] / r, p["eps_prior"] / r
            a = p.get("fy_actual")
            if a:
                a["eps_normalized"], a["shares_m"] = a["eps_normalized"] / r, a["shares_m"] * r if a["shares_m"] else None
                a["normalization_note"] += f" (÷{r:g} for the split)"
    for d in facts["dividends"]:
        r = k(d["published"])
        if r != 1:
            d["annual"], d["note"] = d["annual"] / r, d["note"] + f", ÷{r:g} for the split"
    return facts, [s["source"] for s in splits]


def check_price_basis(facts, px, as_of):
    """The prices must be as traded: the yearly high, low and last price the document de référence prints."""
    pb = facts["price_basis"]
    for y, x in pb["years"].items():
        if facts["sources"][x["source"]]["published"] <= as_of:
            dd = sorted(d for d in px if d[:4] == y)
            day = facts["sources"][x["source"]]["published"]      # a report printed before a split now effective has the prices of its own day
            k = math.prod(s["ratio"] for s in facts["splits"] if day < s["effective"] <= as_of)
            have = [v * k for v in (max(px[d][0] for d in dd), min(px[d][1] for d in dd), px[dd[-1]][2])]
            # None: a figure the document prints on another basis (the low of January 2007, before the rights issue)
            assert all(b is None or abs(a - b) < 0.0151 for a, b in zip(have, x["high_low_close"])), (y, "the SU.PA prices are not as traded", have, x)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Paris trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
               for v in chart.get("events", {}).get("splits", {}).values()}
    factors = {d: v for d, v in factors.items() if not (d[:7] == "2007-03" and v == RIGHTS_FACTOR)}
    assert factors == YAHOO_FACTORS, (as_of, "the price series' factors differ from the encoded ones", factors)
    fx = retro_tool.split_factor(chart, as_of)
    ri = facts["price_basis"]["rights_issue_2007"]     # held in Yahoo's prices without an entry: undone before its first day, never mentioned in a model
    px = {d: tuple(v * fx * (ri["factor"] if d < ri["first_day_after"] else 1) for v in hlc) for d, hlc in raw.items()}      # the price as traded
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert all(factors.get(s["effective"]) == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split must match the price data"
    unencoded = [d for d in factors if d <= as_of and d not in {s["effective"] for s in facts["splits"]}]
    assert not unencoded, (as_of, "a factor of the price data on or before AS_OF needs its record", unencoded)
    facts, split_ids = on_basis(facts, as_of)
    for k in ("events", "distributions"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the SU builder has no encoding for {k} yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):                        # the document de référence, once out, wins; an older year stays out
            y = str(a["fy"])
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"], revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     shares_m={**h["shares_m"], **({y: a["shares_m"]} if a["shares_m"] else {})}, normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})', **{k: a[k] for k in ACTUAL_KEYS})
    # the ten fiscal years to the latest one: a results release's year beyond ten drops the earliest (the IBE, HON, UPS, WM and TMO rule)
    while len(h["eps_normalized"]) > 10:
        y0 = min(h["eps_normalized"], key=int)
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            h[k] = {y: v for y, v in h[k].items() if y != y0}
        h["extended"] += f" (FY{y0[2:]} leaves: the ten fiscal years to the latest one)"
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    before = [p for p in public[:i] if p["quarter"] != latest["quarter"]][-1]      # a results release repeats its quarter's sales
    prev = (before["sales_pct"], before["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── objectives for the current fiscal year: an organic sales range or figure and an EBITA margin figure fill their fields ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) - GUIDE_OPTIONAL == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet")
    ga = guides[-1] if guides else None

    def standing(field, bound):                        # the last figure stands when a later document adds words only; a minimum replaces it with no field
        for g in reversed(guides):
            if field in g:
                return g
            if g.get("withdrawn"):
                return None
            if bound in g or (field == "margin_pct" and g.get("margin_replaced")):
                return None
        return None

    gs, gm = standing("org_pct", "org_bound"), standing("margin_pct", "margin_bound")
    eps_now = eps_hist[last_fy]                    # no EPS objective: the last full year's EPS stands (the rollover rule)
    eps_label = f"{fy_e}: no EPS objective, FY{last_fy % 100:02d}'s €{money(eps_now)} stands"
    q2 = latest["quarter"][:2]
    if gs:
        fwd = list(gs["org_pct"])
        fwd_label = f"{fy_now} organic sales objective ({gs['doc']})"
        fwd_short, fwd_period = f"{fy_now} organic objective", fy_now
        fwd_kind = f"the company's {fy_now} objective: '{gs['words']}'"
        fy_rev_label = f"midpoint of the {fy_now} organic sales objective"
    else:                                          # no sales objective in numbers: the latest quarter's organic growth, else its reported growth
        basis, g_now = ("organic", latest["org_pct"]) if latest["org_pct"] is not None else ("reported", latest["sales_pct"])
        fwd = [g_now] * 2
        fwd_label = f"no {fy_now} sales objective as a range or figure, {latest['quarter']} {basis} sales growth"
        fwd_short, fwd_period = f"{q2} {basis} sales", latest["quarter"]
        fwd_kind = f"no sales objective as a range or figure: {latest['quarter']} {latest['fwd_note']}"
        fy_rev_label = f"{latest['quarter']} {basis} sales growth, applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 200)
    guide_text = (f"{fy_now} objective ({ga['doc']}): '{ga['words']}'" + ("" if ga.get("english") else f" (translation: {ga['translation']})") if ga else f"{fy_now}: no objective yet")
    if gs and gs is not ga:
        guide_text += f"; the organic sales figure of the {gs['doc']}, {_span(gs['org_pct'])}, stands"
    if ga and ("org_bound" in ga or "margin_bound" in ga):
        what = " and ".join(w for k, w in (("org_bound", "the sales minimum"), ("margin_bound", "the margin minimum")) if k in ga)
        guide_text += f"; {what} {'are one-sided bounds' if ' and ' in what else 'is a one-sided bound'}, no field"
    if ga and ga.get("margin_replaced"):
        guide_text += "; the words on the margin replace the earlier range, no field"
    if ga and ga.get("withdrawn"):
        guide_text += f"; no earlier objective for {fy_now} stands, no field"
    margin_guided = bool(gm)
    prev_margin, prev_margin_note = h["prev_fy_op_margin"], h["prev_fy_op_margin_note"]
    fy_margin_base = prev_margin
    if gm:                                         # the step is taken on the basis the objective names: before restructuring costs for 2009
        fy_margin_base = round(sum(gm["margin_pct"]) / 2, 3)
        prev_margin, prev_margin_note = gm["margin_base"], gm["margin_base_note"]
        guide_text += f"; the EBITA margin of {fy_margin_base:g}% against {prev_margin:.2f}% ({prev_margin_note}) is the guided margin step"
    # the latest dated note of each kind
    kinds = {}
    for n in facts["notes"]:
        assert set(n) == NOTE_KEYS and n["kind"] in NOTE_KINDS, (n, "a note with no encoding yet")
        if n["published"] <= as_of:
            kinds[n["kind"]] = n
    # a note leaves once two later annual reports are out (by fiscal year: the restated 2009 is no report of its own)
    annual = {}
    for v in vintages:
        annual.setdefault(v["fy_label"], v["published"])
    since = sorted(annual.values())[-3] if len(annual) > 2 else ""
    notes = [kinds[k] for k in NOTE_KINDS if k in kinds and kinds[k]["published"] >= since]

    # ── dividend: the latest annual dividend proposed, from the latest document that states one ──
    divs = [(d["published"], d["annual"], d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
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
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr")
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
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Construction, factories and distributors' stocks drive the decline;\n  the bear needs emerging countries and services to stop covering it.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    # CLOUD (live 2012-10-30) is read on the words of the document de référence in force: the reading of the vintage's date
    reads = {t["theme"]: t for t in facts.get("theme_reads", []) if t["published"] == h["published"]}
    assert all(k == "OFFSHORE" or (k in ("CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1") and k in reads and reads[k]["applies"] is False) for _, k, _ in live), (
        as_of, "read the live themes on the company's own documents first", live)
    scoped = "no disruption theme in the registry is live for an electrical-equipment company on this date (OFFSHORE is scoped to IT services)"
    read_ids = []
    if any(k == "CLOUD" for _, k, _ in live):
        scoped = ("no disruption theme live on this date applies to an electrical-equipment company: OFFSHORE is scoped to IT services and CLOUD to on-premise hardware, "
                  f"storage and databases; {reads['CLOUD']['text']}")
        read_ids = [reads["CLOUD"]["source"]]
        scoped += "".join("; " + reads[k]["text"] for _, k, _ in live if k not in ("OFFSHORE", "CLOUD"))      # each text opens with the theme's scope
    why = (h["business_line"] + ", sold worldwide to builders, industry, utilities and data centres; " + h["why"]
           + f"; {scoped}, so the watch list is empty")
    cat3 = f"(3) The {fy_now} objective: {ga['translation']} ({ga['doc']})" if ga else f"(3) The {fy_now} objective — none given yet"
    cat4 = f"(4) EPS — €{latest['eps']:.2f} in {latest['period']} ({latest['eps_pct']:+.1f}%): what margin, interest, tax and new shares leave"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "public by that day's Paris close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public by the close)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    names = [n for n in facts["company_names"] if n["published"] <= as_of]      # a new name counts from the first document that uses it
    company, name_ids = (names[-1]["name"], [names[-1]["source"]]) if names else (company, [])
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [x for p in prints for x in (p["source"], *p["also"])] + [x for g in guides for x in (g["source"], g.get("margin_base_source")) if x]
           + ([dividend_src] if dividend_src else []) + [n["source"] for n in notes] + split_ids + read_ids + name_ids)
    sources = [dict(id=i, **{k: facts["sources"][i][k] for k in SOURCE_KEYS}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, SU.PA (Euronext Paris, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/SU.PA/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "org_pct", "period", "ebita_margin", "ebita_margin_bp", "eps", "eps_prior", "eps_pct",
                   "cf_m", "cf_prior_m", "cf_pct")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    volumes = f"Sales in {latest['quarter']}: {latest['fwd_note']}"
    unprinted = [y for y in eps_hist if y not in shares]
    shares_note = f" (no diluted count printed for {', '.join(map(str, unprinted))} in the documents used)" if unprinted else ""
    lead_name, lead_v = max(((n, v) for n, v, _ in groups), key=lambda x: x[1])
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_su.py from retro/facts/SU.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "SU"
LISTED_SYMBOL = {R(listed)}          # {exchange}, the primary listing
YAHOO_SYMBOL = "SU.PA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); electrical-equipment signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF) ──────────
CURRENT_PRICE   = {close:.2f}   # EUR, {exchange} close {as_of}, as traded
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average diluted shares, millions{shares_note}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # {prev_margin_note}
CHECK_REC_MARGIN = {h["prev_fy_net_margin"]}   # net income (group share) / sales of {h["fy_label"]}, %, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Guided year EBITA margin step" if margin_guided else h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: an EBITA margin figure for the year, so BASE adds the guided margin step and the signal uses it" if margin_guided else "False: no EBITA margin figure for the year, so no guided step; the signal uses the latest results' change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {shares[max(shares)] / 1000:.4f}   # FY{max(shares) % 100:02d}, the latest annual count published
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}%, {h['profit_name']} {h['prev_fy_op_growth']:+.1f}%, EPS {h['prev_fy_eps_growth']:+.1f}%; {lead_name} {lead:.0f}% of sales; {latest['period']} EBITA margin {latest['ebita_margin']:.2f}% ({latest['ebita_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end {h['debt_text']}, {h['fcf_label']} operating cash flow €{h['cf_b']:.2f}B, free cash flow €{h['fcf_b']:.2f}B, dividend €{dividend:.2f} a year")}
VOLUMES_TEXT    = {R(volumes)}
DATED_NOTES     = {R([n["text"] for n in notes])}
CAPITAL_RETURN  = {R(f"dividend €{dividend:.2f} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SU)")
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
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
