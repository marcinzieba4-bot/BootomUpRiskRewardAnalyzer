#!/usr/bin/env python3
"""
Build TDG retrospective models from the dated fact sheet (retro/facts/TDG.json).

TransDigm Group Incorporated, NYSE: TDG (CIK 1260221). The HON builder (fiscal-year EPS ranges, a fiscal-year sales guide in dollars, a Q4
print that extends the history until its 10-K) with the AVGO rules for a listing inside the window and a history too short to measure a rule:
the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with TransDigm's own signals and rule-T
thresholds (retro/templates/tdg_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and capital events whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's TDG series, which starts with the listing of 2006-03-15;
     no split, so its close is the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "TDG"; decided before any TDG model was built or scored):
  - fiscal year: October to September ('FY2008' ends 2008-09-30);
  - EPS: GAAP diluted. The company's 'adjusted' EPS also removes stock-based compensation and acquisition costs, which recur (the AVGO rule).
    FY2006 is distorted by $48.6M of debt refinancing costs, more than its net income, and no figure without them alone is published, so the
    history and the P/E window start with FY2007 ('pe_window_start' 2006-10-01);
  - a rule the short history cannot measure takes its own bound (method r2);
  - current-FY EPS: the midpoint of the latest fiscal-year GAAP EPS range;
  - forward net sales growth: the fiscal-year net sales guide in dollars, as growth on the last full year (no next-quarter guide);
  - guided margin step: none. EBITDA As Defined is guided in dollars, and no margin is derived from two guided figures;
  - dividend: none regular. The special dividend of October 2009 is not a rate; it is text ('capital') from its announcement.
The kind is CYCLICAL: each 10-K says 'Our sales to manufacturers of [large] aircraft are cyclical' (the class label only). No disruption theme
in taxonomy_eras.json is live for an aircraft components maker (OFFSHORE is scoped to IT services; CLOUD, from 2012-10-30, is read as out of
scope on the 10-Ks' words: 'theme_readings', as the later ones are), so the builder refuses events, dividends, splits and any other live theme until an encoding is
decided.

2010-2013 (retro/README.md, "TDG 2010-2013"), each by a rule that existed before:
  - the FY2009 10-K/A of 2010-02-10 (two-class EPS) is a vintage of its own; the capital events keep running from the FY2009 10-K ('capital_from');
  - EPS is from continuing operations where a filing prints that line (the UNP and LOW rule);
  - a year distorted by one-offs as the latest year (FY2013) leaves the EPS history and its own days leave the P/E window (the NKE FY2018 rule);
  - a guide that fails the same test on its own figures ('eps_void', the Q3 FY13 release) gives no EPS, and the last full year stands (the MRK 2007 rule);
  - 'organic_later': a quarter whose release words its organic growth without a figure takes the 10-Q's, from the 10-Q's own date.

2014-2017 (retro/README.md, "TDG 2014-2017"), each by a rule that existed before:
  - FY2014 fails the one-off test as FY2013 did; a year excluded as the latest one stays a gap once later years follow it (the NKE FY2018,
    XOM FY2020 and PFE 2023 rule), and only such a year may be a gap;
  - a Q4 print's year that would make eleven fiscal years drops the first (the HON rule; first met with FY2017);
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION are read as out of scope on the 10-Ks' words.

2018-2021 (retro/README.md, "TDG 2018-2021"), each by a rule that existed before:
  - FY2018 is the company's own figure without the one-time tax benefit (the ACN FY18 and UNP 2017 rule);
  - a guide that is 'withdrawn' (the Q2 FY20 release) voids every earlier field for its year (the LOW and HON 2020 rule): the last full year's
    EPS stands and BASE takes the latest quarter's net sales growth;
  - EV and CRYPTO are read as out of scope on the 10-Ks' words.

2022-2026 (retro/README.md, "TDG 2022-2026"), each by a rule that existed before:
  - from the Q4 FY22 release the company itself prints an EBITDA As Defined margin guide beside the dollar range ('margin_guide'): method r2's
    guided margin step from the last full year's margin, the same measure (the LOW rule for a level, the HON rule for a segment measure);
  - GENAI and GLP1 are read as out of scope on the 10-Ks' words.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. Every earnings 8-K was accepted before the open but Q1 FY08's (Thursday 2008-02-07 after the close, so
dated Friday 2008-02-08, which leaves no later day in its week: public before that day's open).

Usage
  python3 retro/build_tdg.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_tdg.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_tdg.py --weekly 2014-01-01 2017-12-31
  python3 retro/build_tdg.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_tdg.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_tdg.py 2008-05-07
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/TDG/<AS_OF> --no-index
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

FACTS = os.path.join(HERE, "facts", "TDG.json")
ENGINE = os.path.join(HERE, "templates", "tdg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "TDG")
SYMBOL = "TDG"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"organic": (-15, -2, 11, 14), "ebitda": (-720, -240, 240, 380), "sales": (-16, 3, 21, 36),
                     "gm": (-760, -280, 200, 490), "interest": (2240, 1040, -170, -380)}
RULE_T_KEYS = {"organic": (1, False), "ebitda": (10, False), "sales": (1, False), "gm": (10, False), "interest": (10, True)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "rows", "sales_m", "sales_pct", "organic_pct",
              "organic_quote", "ebitda_m", "ebitda_bp", "gm", "gm_bp", "int_share", "int_bp", "eps_q", "eps_q_prior", "diluted_shares_m",
              "sales_note", "margin_note", "cash_note", "eps_note", "outlook_quote", "next_print", "fy_actual", "organic_later"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_guide_note", "rev_guide_usd_b", "display", "adj_eps_guide"}
VOID_KEYS = {"eps_void", "eps_as_published"}     # a guide distorted by one-offs: the reason, and the range as published
WITHDRAWN_KEYS = {"withdrawn"}                   # a guide withdrawn: no earlier field for its year stands
MARGIN_KEYS = {"margin_guide", "margin_quote"}   # the EBITDA As Defined margin guide the release itself prints, in percent
STOP = "2026-12-25"     # the last complete week ends on 2026-12-24 (the 8-K of 2026-12-23 adds no fact: TDG 2026, gap fill): a later date needs its filings first


def fiscal_year(day):
    """TransDigm's fiscal year n runs from October 1 of n-1 to September 30 of n."""
    return int(day[:4]) + (day[5:7] >= "10")


def eps_rng(lo, hi):
    """an EPS range: '3.70-3.80'; a point: '2.85'"""
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def usd_rng(lo, hi):
    return f"${lo * 1000:g}-{hi * 1000:g}M"


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (each pair: the prior year, the year)."""
    if k == "organic":
        return round((r["change_m"] - r["acquired_m"]) / r["prior_m"] * 100 + 0.0, 2)
    s0, s1 = r["sales_k"]
    if k == "sales":
        return round((s1 / s0 - 1) * 100 + 0.0, 2)
    x0, x1 = r["level_k"]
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


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    sh = lambda x, s: round(x / s * 100 + 0.0, 2)
    s, s0 = r["sales_k"], r["sales_prior_k"]
    want = {"sales_m": round(s / 1000, 3), "sales_pct": round((s / s0 - 1) * 100 + 0.0, 1), "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
            "diluted_shares_m": round(r["dil_sh_k"] / 1000, 3)}
    for lv, bp, k in (("ebitda_m", "ebitda_bp", "ebitda"), ("gm", "gm_bp", "gp"), ("int_share", "int_bp", "int")):
        want[lv] = sh(r[f"{k}_k"], s)
        want[bp] = round((sh(r[f"{k}_k"], s) - sh(r[f"{k}_prior_k"], s0)) * 100, 1)
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of >= STOP:
        sys.exit(f"{as_of}: after the last date the build allows ({STOP}); a later date needs its filings in the fact sheet first")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits"), (as_of, "a split in Yahoo's series: encode it first")
    px = raw                                           # no split in Yahoo's series: its close is the price as traded
    for kind in ("events", "splits", "dividends", "company_names"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the TDG builder has no encoding for {kind}; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    for v in vintages:                                 # the fiscal calendar the vintages state must match the rule
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year(end) == int(y) and end.endswith("-09-30"), (y, end)
        # an excluded year is the vintage's latest, or a gap: a year that its own Q4 print, public before the vintage, excluded as the latest one
        gaps = {str(p["fy"]) for p in facts["prints"] if p["published"] <= v["published"] and p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None}
        assert set(v.get("eps_excluded", {})) <= {max(v["fiscal_year_ends"])} | gaps, (v["fy_label"], "an excluded year that was never the latest one needs an encoding first")
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - MARGIN_KEYS in (GUIDE_KEYS, GUIDE_KEYS | VOID_KEYS, GUIDE_KEYS | WITHDRAWN_KEYS), (g["doc"], "a guide field with no encoding yet; decide one first", set(g) ^ GUIDE_KEYS)
        assert ("eps_void" in g) <= (g["eps_guide"] is None), (g["doc"], "a guide set aside gives no EPS")
        assert not g.get("withdrawn") or g["eps_guide"] is g["rev_guide_usd_b"] is None, (g["doc"], "a withdrawal gives no figure")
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
        if a and a["fy"] > max(reported(h)):           # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] is None or a["eps_normalized"] > 0, (p["quarter"], "a loss year needs an encoding first")
            if a["eps_normalized"] is None:            # a year distorted by one-offs: reported, but not in the EPS history
                h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
            else:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"],
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     check_pretax_margin=a["pretax_margin"], check_pretax_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    ys = sorted(reported(h))
    if len(ys) > 10:           # the ten fiscal years to the latest one: a Q4 print's year that would make eleven drops the first
        assert len(ys) == 11 and h["extended"], (as_of, "a vintage holds at most ten fiscal years")
        cut = lambda d: {k: v for k, v in d.items() if int(k) > ys[-1] - 10}
        h.update(eps_normalized=cut(h["eps_normalized"]), eps_excluded=cut(h["eps_excluded"]), revenue_usd_b=cut(h["revenue_usd_b"]),
                 diluted_shares_m=cut(h["diluted_shares_m"]), eps_first_excluded={},
                 normalization=f'{h["normalization"]}; FY{ys[0] % 100:02d} leaves (the ten fiscal years to the latest one)',
                 extended=f'{h["extended"]}; FY{ys[0] % 100:02d} leaves (the ten fiscal years to the latest one)')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    later = latest.get("organic_later")
    if later and later["published"] <= as_of:          # the 10-Q's figure for a growth the release only words
        latest = {**latest, "organic_pct": later["pct"], "sales_note": f"{latest['sales_note']} ({later['pct']:+.1f}% in the 10-Q)"}
    else:
        later = None
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev_s = f"FY{max(rev) % 100:02d}"

    # ── guides for the current fiscal year: each field from the latest guide public on AS_OF that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = [g for g in guides if g.get("withdrawn")]     # a withdrawn guide: no earlier field for the year stands
    live_g = guides[guides.index(wd[-1]) + 1:] if wd else guides
    stated = lambda k: next((g for g in reversed(live_g) if g.get(k) is not None), None)
    ge, gr = stated("eps_guide"), stated("rev_guide_usd_b")
    void = next((g for g in reversed(live_g) if g.get("eps_guide") is not None or g.get("eps_void")), {}).get("eps_void")
    if void:                   # the latest range is distorted by one-offs: it gives no EPS and it replaced the ranges before it
        ge = None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no usable EPS guide ({guides[-1]['doc']}: {void}), FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        eps_label_short = f"{fy_e}: no usable EPS guide ({guides[-1]['doc']}), FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    elif ge:
        eps_now = round(sum(ge["eps_guide"]) / 2, 4)
        eps_label = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']}: {ge['eps_guide_note']})"
        eps_label_short = f"{fy_e} EPS, guide midpoint (${eps_rng(*ge['eps_guide'])}, {ge['doc']})"
    elif wd:                   # the year's guide withdrawn: the last full year's EPS stands
        eps_now = eps_hist[last_fy]
        eps_label = eps_label_short = f"{fy_e}: the guide withdrawn ({wd[-1]['doc']}), FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    else:      # no numeric EPS guide yet: the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        eps_label = eps_label_short = f"{fy_e}: no numeric EPS guide yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if gr:                     # fiscal-year sales guide in dollars, read as growth on the last full year
        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide", f"{fy_now} guide", fy_now
        fwd_kind = (f"fiscal-year sales guide {usd_rng(*gr['rev_guide_usd_b'])} ({gr['doc']}) on {fy_prev_s}'s ${last_rev * 1000:.1f}M "
                    "(no next-quarter sales guide)")
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} sales guide midpoint ({gr['doc']})"
    else:                      # no sales guide in numbers: the latest quarter's sales growth stands in (the UNP rule)
        fwd = [latest["sales_pct"]] * 2
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} sales growth (no {fy_now} guide)", f"{latest['quarter'][:2]} sales YoY", latest["quarter"]
        fwd_kind = f"no sales guide in numbers: {latest['quarter']} net sales growth"
        fy_rev_b, fy_rev_label = last_rev * (1 + latest["sales_pct"] / 100), f"the {fwd_label}, applied to the year"
    gm = stated("margin_guide")                        # a margin the release prints itself; none is derived from the dollar guides
    fy_margin_base = gm["margin_guide"] if gm else h["prev_fy_op_margin"]
    margin_comment = (f"the {fy_now} EBITDA As Defined margin guide ({gm['doc']}: '{gm['margin_quote']}') against {h['fy_label']}'s "
                      f"{h['prev_fy_op_margin']:.2f}%: method r2's guided step" if gm else
                      "no margin guide: EBITDA As Defined is guided in dollars, and no margin is derived from two guided figures")
    if guides:
        bits = ([f"EPS ${eps_rng(*ge['eps_guide'])} ({ge['doc']}: {ge['eps_guide_note']})"] if ge else [void] if void else ["no EPS range in numbers"]) + \
               ([f"net sales {usd_rng(*gr['rev_guide_usd_b'])} ({pct_range(*fwd)} on {fy_prev_s}'s ${last_rev * 1000:.1f}M; {gr['doc']})"]
                if gr else ["no sales guide in numbers"]) + \
               ([f"EBITDA As Defined margin about {fy_margin_base:.1f}% ({gm['doc']}), a step of {(fy_margin_base - h['prev_fy_op_margin']) * 100:+.0f}bp on "
                 f"{h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%"] if gm else ["no margin guide"]) + [g["display"] for g in guides[-1:]]
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet; the latest quarter's sales growth stands in (the UNP rule)"
    cat3 = (f"(3) The {fy_now} EPS guide — ${eps_rng(*ge['eps_guide'])} ({ge['doc']})" if ge
            else f"(3) The {fy_now} EPS range — read as no guide ({guides[-1]['doc']}: after dividend equivalents to option holders)" if void
            else f"(3) A new {fy_now} guide — the last one is withdrawn ({wd[-1]['doc']})" if wd
            else f"(3) A numeric {fy_now} EPS guide — none yet")

    # ── dividend: no regular one ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    # ── capital events since the vintage (text only): purchases, the repurchase program, the special dividend ──
    # (an amended 10-K that restates EPS only does not replace the sentences of the 10-K it amends: 'capital_from')
    capital = [c for c in facts["capital"] if h.get("capital_from", h["published"]) <= c["published"] <= as_of]
    capital_text = h["debt_text"] + ("; since then " + "; ".join(f"{c['text']} ({c['published']})" for c in capital) if capital else "")

    # ── listing (display): NYSE: TDG ──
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
    # the window: up to ten years, from the first day of FY2007 (FY2006, the year of the listing, is distorted)
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]
    excluded = {int(k) for k in h["eps_excluded"]}
    gone = sorted({fy(d) for d in window} & excluded)  # an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for an aircraft components maker on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted((t["live_from"], k) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    live = [k for _, k in live]
    read = {r["theme"] for r in facts.get("theme_readings", []) if r["published"] <= as_of}
    reading = lambda t: [r["why"] for r in facts["theme_readings"] if r["published"] <= as_of and r["theme"] == t][-1]     # the latest 10-K's
    order = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
    assert live and live == order[:len(live)] and set(live[1:]) <= read, (as_of, "a live theme needs its scope reading for TDG first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live theme covers aircraft components"
    theme_summary = "no theme in the registry is live for an aircraft components maker on this date; none has dated evidence"
    key_tail = (f"The aftermarket, about {h.get('aftermarket_pct', 60)}% of net\n  sales, follows flight hours; new aircraft follow OEM build rates.")
    why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for an aircraft components maker on this date (OFFSHORE is "
           "scoped to IT services" + ("; CLOUD to on-premise hardware, storage, databases and data-center outsourcing, and the company's 10-K names no "
                                      "cloud computing" if "CLOUD" in live else "")
           + ("; ECOMMERCE to shops, malls and their distribution, and the 10-K names no e-commerce" if "ECOMMERCE" in live else "")
           + ("; STREAMING to television networks and pay-TV, which the 10-K does not name" if "STREAMING" in live else "")
           + ("; ENERGY_TRANSITION to oil, gas and coal reserves and refining, and the company holds none" if "ENERGY_TRANSITION" in live else "")
           + ("; EV to combustion-engine cars, their parts and fuel retail, and the 10-K names no electric vehicle" if "EV" in live else "")
           + ("; CRYPTO to payments networks, banks and exchanges, and the 10-K names no cryptocurrency" if "CRYPTO" in live else "")
           + (f"; GENAI to software seats, service hours, information, search and education content, and {reading('GENAI')}" if "GENAI" in live else "")
           + ("; GLP1 to snacks, beverages and sleep-apnea, diabetes and cardiac devices, and the 10-K names no weight-loss drug" if "GLP1" in live else "") + "), so the watch list is empty")
    kind = h["kind"]
    cat4 = (f"(4) Debt and purchases — net interest at {latest['int_share']:.2f}% of net sales in {latest['quarter']}; every purchase and "
            "refinancing moves it")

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
           + [c["source"] for c in capital] + ([later["source"]] if later else []) + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    special = [x["month"] for x in facts.get("special_dividends", []) if x["published"] <= as_of]
    special = "" if not special else (f" (cash dividends, the special one of {special[0]} included, are not adjusted for)" if len(special) == 1 else
                                      f" (cash dividends, the special ones of {', '.join(special[:-1])} and {special[-1]} included, are not adjusted for)")
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}" + special})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_m", "sales_pct", "organic_pct", "ebitda_m", "ebitda_bp", "gm", "gm_bp", "int_share",
                   "int_bp", "eps_q", "eps_q_prior")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted({**h.get("eps_first_excluded", {}), **h["eps_excluded"]}.items(), reverse=True))
    activity = (f"Activity: {latest['sales_note']}; {latest['margin_note']}; {latest['cash_note']}; EPS {latest['eps_note']}; "
                f"the release: '{latest['outlook_quote']}'")
    organic = "worded only" if latest["organic_pct"] is None else f"{latest['organic_pct']:+.1f}%"
    franchise_q = (f"{latest['quarter'].split()[0]} EBITDA As Defined margin {latest['ebitda_m']:.2f}% ({latest['ebitda_bp']:+.0f}bp YoY), "
                   f"organic sales {organic}")
    fcf_text = f"${h['fcf_m']:.0f}M"
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_tdg.py from retro/facts/TDG.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); aircraft components "
               "signals with TransDigm's rule-T thresholds")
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
MARGIN_SIGNAL_NAME = {R("Guided EBITDA margin step" if gm else h["margin_signal_name"])}
KIND_TEXT     = {R(h["kind_text"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_SALES      = {R(prev)}   # the previous print's net sales growth
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {gm is not None}   # {margin_comment}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, EBITDA As Defined margin {h['prev_fy_op_margin']:.2f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf_text}, no regular dividend, {capital_text}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital_text)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/TDG)")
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
