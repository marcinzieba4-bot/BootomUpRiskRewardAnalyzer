#!/usr/bin/env python3
"""
Build GD retrospective models from the dated fact sheet (retro/facts/GD.json).

The GD sibling of build_ba.py and build_lmt.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with General
Dynamics' own signals (retro/templates/gd_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the share basis of AS_OF (the 2-for-1 splits of 1998 and 2006 come
     before every date built; the fact sheet halves every per-share figure printed before the second),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any GD model was built; retro/README.md, "GD"):
  - EPS: diluted EPS from continuing operations, each year from the latest 10-K public on the date that reports it. A year for which the company
    publishes an EPS without the one-off items it names uses that figure (1999, 2000 and 2001, before favorable tax benefits: the ACN and BA rule),
  - a Q4 release's full-year actuals extend the history until the 10-K, and the history keeps the ten fiscal years to the latest one,
  - current-FY EPS: the midpoint of the latest EPS range (or level) that a release or an 8-K states for the year; without one, the last full year's EPS,
  - forward revenue growth: the company's own figure for the year's revenue where a filing states one (2007 only; a level stated as about is a number:
    the LMT rule), read against the last full year (the PFE rule); otherwise the latest quarter's growth as reported (the UNP and BA rule). The 10-Ks and
    10-Qs give the sales growth expected in each of the four groups and no total: display only, as no total is derived (the PH rule),
  - guided margin step: none (margins are guided by group only); the signal uses the latest quarter's operating margin change.
Signals, with LMT's weights: total backlog at the quarter's end against the year-ago quarter's end, net sales, operating earnings, diluted EPS and the
operating margin, each against the year-ago quarter as the same release prints it.
The kind is CYCLICAL, on the 10-K's own word for defense spending, to the FY2008 10-K; the 10-Ks for FY2009 to FY2012 do not use the word, so DURABLE
from 2010-02-19 (label only). OFFSHORE is scoped to IT services and CLOUD, live from 2012-10-30, to on-premise computing: each vintage in force then has its
reading. The builder refuses a date on which another theme is live, and any event, later split or change of name, until its encoding is decided.

2010-2013 (retro/README.md, "GD 2010-2013"): 2012 is a loss as reported ($(0.94)), and the Q4 2012 release publishes $6.48 without the charges it lists, so
the history and that quarter's EPS, operating earnings and margin use the company's figures ('margin_rev_m': the revenue its margin stands on); net sales
stay as reported. The Q4 2011 release guides no EPS, so 2011's $6.94 stands until the Q1 2012 release.

2014-2017 (retro/README.md, "GD 2014-2017"): the Q4 2013 release compares with that loss quarter, so its year-ago EPS, operating earnings and margin are the
company's figures too, which it prints again ('margin_rev_prior_m', 'op_prior_reported_m', 'eps_prior_reported'). The releases of these years give an EPS
range only in July 2015, 2016 and 2017 (the call gives the first one): until then the last full year's EPS stands. The revenue standard adopted on
2017-01-01 restates the year-ago quarters in the 2017 releases; the history keeps the figures of the FY2016 10-K's statements. ECOMMERCE, STREAMING and
ENERGY_TRANSITION go live and are out of scope: each vintage in force has its reading from the 10-K.

2018-2021 (retro/README.md, "GD 2018-2021"): the Q4 2017 release publishes $9.95 for the year and $2.50 for the quarter without the one-time charge from tax
reform ($9.56 and $2.10 as reported), so the history, that print and the year-ago quarter of Q4 2018 use them. The FY2017 10-K restates 2015 and 2016 on the
revenue standard of 2017. CSRA, bought on 2018-04-03, is in net sales from the Q2 2018 print: the growth rule still takes them as reported. No filing of these
years states an EPS or revenue figure for the year ahead, so the last full year's EPS stands on every date. The four groups become five segments with the
Q2 2018 release and four with the Q4 2020 one. EV and CRYPTO go live and are out of scope.

2022-2026 (retro/README.md, "GD 2022-2026"): the last full year's EPS stands until the Q1 2026 10-Q, the first filing since July 2017 with an EPS range. The
Q3 2026 10-Q states revenue, operating margin and EPS for the year: BASE then takes the revenue range against the last full year (the PFE rule) and method
r2's guided margin step ('op_margin_guide', a margin stated as around is a number: the PH and LMT rules), which the margin signal shows. From FY2021 the 10-Ks
hold three years, not five. GENAI's scope names IT services, one line of the Technologies segment: each vintage in force has its reading from the 10-K, and no
filing speaks of a substitute, so no theme evidence is filed. GLP1 is out of scope.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first
trading day after it. Every release was filed on a Wednesday, before the open or during the session; those of Q4 2016, Q3 2025 and Q3 2026 on
Friday 2017-01-27, 2025-10-24 and 2026-10-30, before the open, so those weeks keep that day.

Usage
  python3 retro/build_gd.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_gd.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_gd.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_gd.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_gd.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_gd.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/GD/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "GD.json")
ENGINE = os.path.join(HERE, "templates", "gd_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "GD")
SYMBOL = "GD"
SPLIT = "2006-03-27"               # the last split before the dates built; the per-share figures printed before it are halved in the fact sheet
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"backlog": (-18, -7, 3, 44), "sales": (5, 11, 17, 28), "op_earnings": (-30, -7, 17, 67), "eps": (-19, -3, 14, 23),
                     "op_margin": (-540, -260, 30, 260)}
RULE_T_UNITS = {"backlog": 1, "sales": 1, "op_earnings": 1, "eps": 1, "op_margin": 10}
RULE_T_RAW = {"backlog": "backlog_m", "sales": "sales_m", "op_earnings": "op_m", "eps": "eps"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "backlog_pct", "op_pct", "op_margin", "op_margin_bp",
              "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "next_print", "cash_return_text", "note", "fy_actual", "eps_reported", "eps_prior_reported"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "rev_guide_usd_b", "rev_words", "eps_guide", "eps_words", "note", "op_margin_guide", "op_margin_words"}
GROUP_KEYS = {"fy", "published", "source", "doc", "words", "quotes"}
OFFSHORE_SCOPE = "offshore delivery taking share in Western consulting, systems integration and outsourcing"
CLOUD_SCOPE = "public cloud displacing on-premise hardware, storage, legacy databases and data-center outsourcing"
LATER_SCOPES = {"ECOMMERCE": "e-commerce displacing physical retail, malls, grocery and distribution", "STREAMING": "streaming displacing linear television and pay-TV bundles",
                "ENERGY_TRANSITION": "decarbonisation stranding oil, gas and coal reserves and refining",
                "EV": "battery-electric vehicles displacing combustion engines, their parts suppliers and fuel retail",
                "CRYPTO": "crypto assets displacing payment networks, banks and exchanges",
                "GENAI": "generative AI substituting software seats, IT services, professional information, search and education content",
                "GLP1": "GLP-1 obesity drugs reducing demand for snacks, beverages and sleep-apnea, diabetes and heart devices"}      # live from 2015 on; the taxonomy's scopes


def eps_rng(lo, hi):
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def usd_rng(lo, hi):
    """a dollar level or range in billions: '$67-68B'"""
    return f"about ${lo:g}B" if lo == hi else f"${lo:g}-{hi:g}B"


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            if k == "op_margin":
                (o0, o1), (s0, s1) = r["op_m"], r["sales_m"]
                v = round((o1 / s1 - o0 / s0) * 1e4, 1)
            else:
                a, b = r[RULE_T_RAW[k]]
                v = round((b / a - 1) * 100, 2)
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round((b / a - 1) * 100, 1)
    m, m0 = r["op_m"] / r.get("margin_rev_m", r["rev_m"]) * 100, r["op_prior_m"] / r.get("margin_rev_prior_m", r["rev_prior_m"]) * 100
    e, e0 = p["eps_q"], p["eps_q_prior"]
    assert e0 > 0 and r["op_prior_m"] > 0, (p["quarter"], "a loss a year earlier needs its encoding first")
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "backlog_pct": pct(r["backlog_prior_m"], r["backlog_m"]),
            "op_pct": pct(r["op_prior_m"], r["op_m"]), "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100, 1),
            "eps_pct": pct(e0, e),
            "diluted_shares_m": r["diluted_shares_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert ("eps_reported" in p) == ("margin_rev_m" in r) == ("op_reported_m" in r) and ("eps_reported" not in p or p.get("note")), \
        (p["quarter"], "a print on the company's figures keeps the reported ones and says so")
    assert ("eps_prior_reported" in p) == ("margin_rev_prior_m" in r) == ("op_prior_reported_m" in r) and ("eps_prior_reported" not in p or p.get("note")), \
        (p["quarter"], "a year-ago quarter on the company's figures keeps the reported ones and says so")
    assert (p["q"] == 4) == ("fy_actual" in p), (p["quarter"], "a Q4 print, and only one, has full-year actuals")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert as_of >= SPLIT and retro_tool.split_factor(chart, as_of) == 1.0 and not [x for x in facts["splits"] if x["published"] <= as_of], \
        "a split needs its encoding first"
    px = raw                                           # Yahoo's series, on the share basis of AS_OF
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    for k in ("events", "company_names"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (k, "needs its encoding first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    for y, d in h["eps_detail"].items():
        assert d["figure"] == h["eps_normalized"][y] == round(d["printed"] / d["divided_by"], 4), (y, "differs from its printed figure")
    for k in ("eps_detail", "shares_detail"):          # the split: every figure printed before it is converted once, every later one not at all
        for y, d in h[k].items():
            p_ = facts["sources"][d["source"]]["published"]
            assert p_ <= h["published"] and d.get("divided_by", d.get("times")) == (2 if p_ < SPLIT else 1), (k, y, "split basis")
    assert all(h["diluted_shares_m"][y] == round(d["printed_m"] * d["times"], 4) for y, d in h["shares_detail"].items())
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    themes = retro_tool.load_taxonomy()["themes"]
    live = sorted(k for k, t in themes.items() if t["live_from"] <= as_of)
    later = [k for k in LATER_SCOPES if k in live]
    if [k for k in live if k not in LATER_SCOPES] not in (["OFFSHORE"], ["CLOUD", "OFFSHORE"]):
        sys.exit(f"{as_of}: themes {live} are live and the GD builder reads OFFSHORE, CLOUD and {', '.join(LATER_SCOPES)} only; decide the others first")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):       # the ten fiscal years to the latest one
                h[k] = {yy: v for yy, v in {**h[k], y: a[k]}.items() if int(yy) > a["fy"] - 10}
            h["eps_detail"] = {**h["eps_detail"], y: {"reported": a["eps_reported"]}}
            h.update(fy_label=a["fy_label"], normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=f'FY{y[2:]} operating margin ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_backlog_pct=a["backlog_pct"], prev_fy_op_growth=a["op_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})', groups=a["groups"], groups_basis=a["groups_basis"],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["backlog_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    last_fy = max(eps_hist)                            # the last full year
    cur_fy = max(reported(h)) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev_s = f"FY{max(rev) % 100:02d}"

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    ggs = [g for g in facts["group_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    assert all(set(g) <= GUIDE_KEYS for g in guides) and all(set(g) <= GROUP_KEYS for g in ggs), "a guide field with no encoding yet"
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, gr = stated("eps_guide"), stated("rev_guide_usd_b")
    if ge:                                             # a dollar range: its midpoint
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_fig = ("about " if ge["eps_guide"][0] == ge["eps_guide"][1] else "") + f"${eps_rng(*ge['eps_guide'])}"
        eps_label = f"{fy_e} EPS, guide midpoint ({ge['doc']})"
    else:                                              # no numeric EPS guide: the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[last_fy]
        eps_fig = None
        eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if gr:                                             # a dollar range, read against the last full year (the PFE rule)
        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        rev_fig = usd_rng(*gr["rev_guide_usd_b"])
        fwd_kind = f"fiscal-year revenue figure {rev_fig} ({gr['doc']}) on {fy_prev_s}'s ${last_rev:.3f}B (no next-quarter guide)"
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} revenue guide" + (" midpoint" if gr["rev_guide_usd_b"][0] != gr["rev_guide_usd_b"][1] else "")
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide", f"{fy_now} guide", fy_now
    else:                                              # no revenue guide in numbers: the latest quarter's growth as reported
        fwd = [latest["sales_pct"]] * 2
        rev_fig = None
        fwd_kind = f"no company-wide revenue guide in numbers: {latest['quarter']} growth as reported"
        fy_rev_b = last_rev * (1 + latest["sales_pct"] / 100)
        fy_rev_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} growth, applied to the year"
        fwd_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} growth"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} net sales", latest["quarter"]
    guide_text = f"{fy_now} EPS guide {eps_fig} ({ge['doc']})" if ge else f"{fy_now}: no EPS guide in numbers yet"
    guide_text += f"; revenues {rev_fig} ({gr['doc']})" if gr else "; no company-wide revenue guide"
    if ge and ge.get("note"):
        guide_text += f"; {ge['note']}"
    if ggs:                                            # display only: the filings give the four groups and no total
        gg = ggs[-1]
        guide_text += f"; sales growth expected by group ({gg['doc']}, {'older than the EPS guide, ' if ge and ge['published'] > gg['published'] else ''}display only): " + ", ".join(f"{k} {v}" for k, v in gg["words"].items())
    gm = stated("op_margin_guide")                 # the company's operating margin for the year in numbers: method r2's guided step (first in 2026)
    margin_guided = gm is not None
    fy_margin_base = round(sum(gm["op_margin_guide"]) / 2, 3) if gm else h["prev_fy_op_margin"]
    margin_comment = (f"True: the {fy_now} operating margin guide, {fy_margin_base:.2f}% against {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%: method r2's guided step, which the signal uses too" if gm else
                      "False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change")
    if gm:
        guide_text += f"; {gm['op_margin_words']} ({gm['doc']}), a step of {(fy_margin_base - h['prev_fy_op_margin']) * 100:+.0f}bp on {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%"

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend, dividend_note, dividend_src = round(d_["quarterly"] * 4, 4), d_["note"], d_["source"]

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
    fy = lambda d: min(int(d[:4]), cur_fy)     # a day past the last guided year keeps that year's EPS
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

    # ── era-dependent text, from facts only: no disruption theme in scope for a defense and business-aviation company ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live theme covers defense or aircraft"
    kind = h.get("kind", "CYCLICAL")
    key_tail = h.get("key_head", "The 10-K calls defense spending\n  cyclical; ") + h["litigation"]
    reading = f"OFFSHORE (live from {themes['OFFSHORE']['live_from']}) is scoped to {OFFSHORE_SCOPE}, not to defense systems, ships or business jets"
    if "CLOUD" in live:
        reading = (f"OFFSHORE (live from {themes['OFFSHORE']['live_from']}) is scoped to {OFFSHORE_SCOPE}, and CLOUD (live from {themes['CLOUD']['live_from']}) to {CLOUD_SCOPE}, "
                   f"neither to defense systems, ships or business jets ({h['theme_reads']['CLOUD']})")
    if later:
        named = [("OFFSHORE", OFFSHORE_SCOPE), ("CLOUD", CLOUD_SCOPE)] + [(k, LATER_SCOPES[k]) for k in later]
        named = [f"{k} (live from {themes[k]['live_from']}) {'is scoped ' if k == 'OFFSHORE' else ''}to {t}" for k, t in named]
        reads = [f"{k}: {h['theme_reads'][k]}" for k in ["CLOUD"] + later]
        reading = f"{', '.join(named[:-1])} and {named[-1]}, none of them to defense systems, ships or business jets ({'; '.join(reads)})"
    theme_summary = reading + ", so no theme in scope has dated evidence"
    why = h["why"] + "; " + reading + ", so no disruption theme in scope is live"
    if "GENAI" in live:                                # its scope names one line the group sells: read, and no filing gives evidence
        sig_name, trigger = "Disruption theme: none with dated evidence", "A filing says that AI replaces the IT services it sells"
        theme_summary = reading + ", so no live theme has dated evidence"
        why = h["why"] + "; " + reading + ", so no disruption theme has dated evidence"
    cat3 = f"(3) {fy_now} EPS guide {eps_fig} ({ge['doc']}): the company's own read of the year" if ge else f"(3) A {fy_now} EPS guide in numbers — none yet"
    cat4 = (f"(4) {fy_now} revenues {rev_fig} ({gr['doc']}): the four groups in one number" if gr else
            f"(4) Gulfstream orders and deliveries — aerospace backlog ${latest['raw']['aero_backlog_m'] / 1000:.1f}B at the end of {latest['quarter']}")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before it: before the open or during the session
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company, exchange = h["company"], h["exchange"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides] + [g["source"] for g in ggs[-1:]] + [dividend_src])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, GD and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/GD/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "backlog_pct", "op_pct", "op_margin", "op_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r = latest["raw"]
    volumes = (f"Total backlog ${r['backlog_m'] / 1000:.1f}B at the quarter's end against ${r['backlog_prior_m'] / 1000:.1f}B a year earlier ({latest['backlog_pct']:+.1f}%), "
               f"aerospace ${r['aero_backlog_m'] / 1000:.1f}B against ${r['aero_backlog_prior_m'] / 1000:.1f}B; {r['deliveries']} {r.get('deliveries_words', 'green aircraft delivered')} against {r['deliveries_prior']}; "
               f"operating earnings ${r['op_m']:,.0f}M against ${r['op_prior_m']:,.0f}M" + (f"; {latest['note']}" if latest.get("note") else ""))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
GD Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: GD)  ·  {h["business_line"]}
Generated by retro/build_gd.py from retro/facts/GD.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "GD"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); defense and business-aviation signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {json.dumps(kind)},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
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
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average diluted, millions, on the share basis after the 2006 split
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "{"Guided operating margin step" if margin_guided else "Operating margin change"}"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_BACKLOG    = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, total backlog {h['prev_fy_backlog_pct']:+.1f}%, operating earnings {h['prev_fy_op_growth']:+.1f}%; {latest['quarter'].split()[0]} operating margin {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['cash_label']} year-end {h['cash_words']} ${h['cash_b']:.3f}B, {h['cash_label']} operating cash flow ${h['ocf_b']:.3f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/GD)")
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
