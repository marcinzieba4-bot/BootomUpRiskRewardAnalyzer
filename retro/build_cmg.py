#!/usr/bin/env python3
"""
Build CMG retrospective models from the dated fact sheet (retro/facts/CMG.json).

Chipotle Mexican Grill, Inc., NYSE: CMG (CIK 1058090), a fast-casual restaurant company. A sibling of build_cost.py and build_sbux.py:
the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with signals and rule-T thresholds of its
own (retro/templates/cmg_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, capital returns and share classes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (any split Yahoo books later is undone, and one
     inside the range is refused unless the fact sheet encodes it),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "CMG"; decided before any CMG model was
built or scored):
  - EPS: diluted, each year from the latest 10-K that reports it; 2005 at the company's own figure without the reversal of its tax
    valuation allowance. 2001 to 2003 were losses, so the history starts with 2004;
  - the P/E window runs from the listing, 2006-01-26 (the AVGO, V and MA listing rule);
  - current-FY EPS: no EPS guide in numbers, so the last full year's EPS stands (the rollover rule);
  - forward revenue growth: no revenue guide in numbers, so the latest quarter's revenue growth (the LOW, WMT and COST rule). The
    outlook for the year (comparable restaurant sales in words, openings, the tax rate) is a component: shown, no field;
  - guided margin step: none; the margin signal takes the latest quarter's operating-margin change;
  - dividend: none.

2010-2013 adds three encodings (decided before any of its dates was built or scored): words on one quarter, published before its print
('quarter_words', the preliminary Q4 2012 results), are shown until that print and give no field (the COST rule); a vintage names its cash
line in its 10-K's terms ('cash_label'); and from CLOUD's 2012-10-30 the 'why' quotes both live themes' scopes and what the vintage 10-K
says of the cloud ('theme_reads', the SBUX and COST rule): CLOUD is scoped to on-premise IT, so the watch list stays empty.

2014-2017 adds four (decided the same way): a fiscal-year EPS guide in numbers ('guides', the 2017 target of the Q3 2016 release, a point) is
the current-FY EPS once its year is the current one, and stands until a filing changes or withdraws it (the ADBE and UNH rule); before that
it is shown, no field. Words on a quarter carry a label and may bring words on a year's outlook ('outlook_words'). From ECOMMERCE's
2015-01-01 the 'why' reads every live theme on the vintage 10-K's own words: all are out of scope. A year older than the ten that a Q4
release pushes out is named in the EPS comment.

2018-2021 adds three (decided the same way): where a release publishes EPS without its one-offs, prints and years carry that figure (the ACN
rule), and a Q4 release that first publishes one for the year before restates that year from its own date ('restates_eps', the ABT and AMGN
reading); a vintage may word its landlord financing itself ('debt_text'); EV (2020-01-01) and CRYPTO (2020-10-21) are read like the
other themes.

2022-2026 adds three (decided the same way): the 50-for-one split effective 2024-06-26 ('splits', the NFLX and ISRG encoding): from that day
every per-share figure published before it is divided by 50 and every share count multiplied by 50, each by its own filing's date
('eps_sources', 'shares_sources'), and prices stay as traded; words on the year's outlook may stand without words on a quarter (the 8-K of
2026-08-05); GENAI (2022-11-30) and GLP1 (2023-08-08) are read like the other themes.

The kind is DURABLE. The builder refuses events, changes of company name and any split in the price data that the fact sheet does not encode.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with a print, where it is the first
trading day after it (the print's own day if it falls on the week's last trading day and was public before the close).

Usage
  python3 retro/build_cmg.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_cmg.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_cmg.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_cmg.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_cmg.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/CMG/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "CMG.json")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
ENGINE = os.path.join(HERE, "templates", "cmg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "CMG")
SYMBOL = "CMG"
HISTORY_YEARS = 10
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"comps": (7, 10, 14, 24), "rl_margin": (-60, 90, 230, 540), "revenue": (11, 31, 52, 94), "restaurants": (13, 19, 26, 35),
                     "op_margin": (20, 260, 500, 1160)}
RULE_T_KEYS = {"comps": 1, "rl_margin": 10, "revenue": 1, "restaurants": 1, "op_margin": 10}       # rounding unit
# the live themes this builder has read for a restaurant company
THEMES_READ = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]
COSTS = ("food", "labor", "occupancy", "other")
growth = lambda a, b: (b / a - 1) * 100
rl_margin = lambda t: (t["rev"] - sum(t[k] for k in COSTS)) / t["rev"] * 100      # revenue less restaurant operating costs, over revenue
op_margin = lambda t: t["op"] / t["rev"] * 100


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    calc = {"comps": lambda r: float(r["comps"]),
            "revenue": lambda r: round(growth(r["prior"]["rev"], r["year"]["rev"]) + 0.0, 2),
            "restaurants": lambda r: round(growth(r["prior"], r["year"]) + 0.0, 2),
            "rl_margin": lambda r: round((rl_margin(r["year"]) - rl_margin(r["prior"])) * 100 + 0.0, 1),
            "op_margin": lambda r: round((op_margin(r["year"]) - op_margin(r["prior"])) * 100 + 0.0, 1)}
    out = {}
    for k, unit in RULE_T_KEYS.items():
        assert rt[k]["unit"] == unit and set(rt[k]["raw"]) == set(rt[k]["values"]), (k, "the fact sheet's unit or years differ")
        for y, r in rt[k]["raw"].items():
            assert calc[k](r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        assert n >= 2, (k, "rule T needs at least two annual values")
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        rnd = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (rnd(v[0] - (med - v[0])), rnd(v[0]), rnd(med), rnd(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match)."""
    r = p["raw"]
    u, v = r["cur"], r["prior"]
    r1, r2 = lambda x: round(x + 0.0, 1), lambda x: round(x + 0.0, 2)
    want = {"revenue_m": round(u["rev"] / 1000, 3), "revenue_pct": r1(growth(v["rev"], u["rev"])), "rl_margin": r2(rl_margin(u)),
            "rl_margin_bp": r1((rl_margin(u) - rl_margin(v)) * 100), "op_margin": r2(op_margin(u)), "op_margin_bp": r1((op_margin(u) - op_margin(v)) * 100),
            "restaurants": r["restaurants"], "restaurants_pct": r1(growth(r["restaurants0"], r["restaurants"]))}
    for k, x in want.items():
        assert p[k] == x, (p["quarter"], k, p[k], x)


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis: a split effective on or before AS_OF divides the per-share figures
    published before it by its ratio and multiplies share counts by it (the NFLX helper). A figure's basis is its own filing's date (a history
    year's: 'eps_sources', 'shares_sources'). A figure already on the basis is left untouched, so dates before a split are unchanged."""
    splits = [s for s in facts["splits"] if s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    pub = lambda v, src, y: f["sources"][v[src][y]]["published"] if y in v.get(src, {}) else v["published"]
    for v in f["history_vintages"]:
        for kind, src, op in (("eps_normalized", "eps_sources", lambda x, r: x / r), ("diluted_shares_m", "shares_sources", lambda x, r: x * r)):
            for y, x in v[kind].items():
                if k(pub(v, src, y)) != 1:
                    v[kind][y] = op(x, k(pub(v, src, y)))
        for s in splits:
            ys = [y for y in sorted(v["eps_normalized"]) if pub(v, "eps_sources", y) < s["effective"]]
            if ys:
                v["normalization"] += (f"; per share ÷{s['ratio']:g} for the {s['label']} split effective {s['effective']} ({s['source']}) on "
                                       f"FY{ys[0][2:]}-FY{ys[-1][2:]}, which are named here as first published")
    for p in f["prints"]:
        r = k(p["published"])
        if r == 1:
            continue
        p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"] = round(p["eps_q"] / r, 4), round(p["eps_q_prior"] / r, 4), round(p["diluted_shares_m"] * r, 3)
        if p["note"]:
            p["note"] += "".join(f" (per-share figures in this note as published, before the {s['label']} split effective {s['effective']})"
                                 for s in splits if p["published"] < s["effective"])
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"], a["diluted_shares_m"] = a["eps_normalized"] / r, a["diluted_shares_m"] * r
            a["normalization_note"] += f" (÷{r:g} for the split)"
            a["restates_eps"] = {y: e / r for y, e in a.get("restates_eps", {}).items()}
    for g in f["guides"]:
        g["eps"] = g["eps"] / k(g["published"]) if k(g["published"]) != 1 else g["eps"]
    return f, [i for s in splits for i in (s["source"], s["approved"]["source"])]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    if {d: x for d, x in yahoo.items() if d <= as_of} != {s["effective"]: s["ratio"] for s in facts["splits"] if s["effective"] <= as_of}:
        sys.exit(f"{as_of}: a split since the listing needs its encoding first (the per-share facts published before it)")
    facts, split_ids = on_basis(facts, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    for kind in ("events", "distributions", "company_names", "dividends"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the CMG builder has no encoding for {kind}; decide one first")
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_first_excluded"]}      # in the history or left out of it (losses)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 release's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year older than the ten stays out
            y = str(a["fy"])
            h.update(fy_label=a["fy_label"], eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     revenue_usd_m={**h["revenue_usd_m"], y: a["revenue_usd_m"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_growth=a["growth"], prev_fy_comps=a["comps"], prev_fy_restaurants=a["restaurants"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            for ry, e in a.get("restates_eps", {}).items():       # a year before it, whose EPS without one-offs this release first publishes
                assert ry in h["eps_normalized"], (p["quarter"], ry)
                h["eps_normalized"] = {**h["eps_normalized"], ry: e}
    keep = sorted(int(y) for y in h["eps_normalized"])[-HISTORY_YEARS:]        # the ten fiscal years to the latest one
    trim = lambda d: {y: v for y, v in d.items() if int(y) in keep}
    gone = [y for y in h["eps_normalized"] if int(y) not in keep]
    if gone:                                 # a Q4 release's year has pushed the oldest one out of the ten
        h["normalization"] += "; " + ", ".join(f"FY{y[2:]}" for y in gone) + " no longer in the ten years"
    h.update(eps_normalized=trim(h["eps_normalized"]), revenue_usd_m=trim(h["revenue_usd_m"]), diluted_shares_m=trim(h["diluted_shares_m"]))
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["comps_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    last_fy = max(eps_hist)
    cur_fy = last_fy + 1
    fy_e, fy_e_s, fy_h, fy_now, fy_last = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}", f"FY{last_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── the current fiscal year: no EPS or revenue guide in numbers, so the last full year's EPS and the latest quarter's growth stand ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, {fy_last}'s ${money(eps_now)} stands"
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] >= cur_fy]
    guided = [g for g in guides if g["fy"] == cur_fy][-1:]                 # the latest guide for the current year, else the rollover rule
    if guided:
        eps_now = guided[0]["eps"]
        eps_label = f"{fy_e}: the company's target, '{guided[0]['quote']}' ({guided[0]['source']}, public {guided[0]['published']})"
    fwd = [latest["revenue_pct"]] * 2
    fwd_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue"
    fwd_short, fwd_period = f"{latest['quarter'][:2]} revenue", latest["quarter"]
    fwd_kind = f"no revenue guide in numbers: {latest['quarter']} growth as reported"
    fy_rev_label = f"{latest['quarter']} revenue growth applied to the year (no {fy_now} revenue guide in numbers)"
    look = latest["outlook"]
    assert str(cur_fy) in look, (as_of, "the latest print gives no outlook for the current fiscal year")
    guide_text = (f"No {fy_now} EPS, revenue or margin guide in numbers. Outlook ({latest['source']}), components, no field: "
                  + "; ".join(f"{y}: " + ", ".join(f"'{w}'" for w in ws) for y, ws in sorted(look.items()) if int(y) >= cur_fy))
    if guided:
        g = guided[0]
        guide_text = guide_text.replace(f"No {fy_now} EPS, revenue or margin guide in numbers.",
                                        f"{fy_now} EPS target in numbers: '{g['quote']}' ({g['source']}, public {g['published']}), changed or withdrawn in no "
                                        f"filing to date, so it stands. No {fy_now} revenue or operating margin guide in numbers.")
        assert g["quote"] in guide_text
    for g in guides:
        if g["fy"] > cur_fy:
            guide_text += f"; '{g['quote']}' is a guide for FY{g['fy'] % 100:02d}, not yet the current year"
    said = [w for w in facts.get("quarter_words", []) if w["published"] <= as_of and w["quarter"] not in {p["quarter"] for p in public}]
    for w in said:                           # words on one quarter stand until its print; a quarter's range is no fiscal-year guide
        if w["words"]:
            guide_text += f"; {w.get('label', 'preliminary')} {w['quarter']} figures, no field: " + ", ".join(f"'{x}'" for x in w["words"]) + f" ({w['source']})"
        if w.get("outlook_words"):
            guide_text += "; on the year, no field: " + ", ".join(f"'{x}'" for x in w["outlook_words"]) + f" ({w['source']})"
    margin_guided = False                    # no margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    # ── no dividend; the latest filing's words on repurchases, and the share class the symbol stands for ──
    dividend = 0.0
    dividend_note = "none paid, 'have not declared or paid any cash dividends'"
    ret = [c for c in facts["capital_returns"] if c["published"] <= as_of][-1]
    share = [c for c in facts["share_classes"] if c["published"] <= as_of][-1]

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
    # the window: up to ten years, from the first day of trading (the listing rule)
    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["listing"]]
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

    # ── era-dependent text, from facts only: no disruption theme is live for a restaurant company on AS_OF ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of)
    if [k for _, k, _ in live] != THEMES_READ[:len(live)]:
        sys.exit(f"{as_of}: {[k for _, k, _ in live]} live: the CMG builder has read {THEMES_READ} alone; decide the others first")
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = f"The release: '{latest['driver']}'"
    theme_summary = "no disruption theme has dated evidence"
    why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for a restaurant company on this date (OFFSHORE, the one theme live, "
           f"is scoped to '{live[0][2]}'), so the watch list is empty")
    if len(live) == 2:                       # CLOUD, live from 2012-10-30: out of scope, read on the vintage 10-K's own words
        assert "CLOUD" in h.get("theme_reads", {}), (as_of, "CLOUD is live: the vintage needs its 10-K's cloud reading")
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a restaurant company on this date ("
               + "; ".join(f"{k} is scoped to '{sc}'" for _, k, sc in live)
               + f"; Chipotle sells meals in its restaurants, not IT, and {h['theme_reads']['CLOUD']}), so the watch list is empty")
    if len(live) > 2:                        # from ECOMMERCE's 2015-01-01: every live theme after OFFSHORE read on the vintage 10-K's own words
        rd = h.get("theme_reads", {})
        assert all(k in rd for _, k, _ in live[1:]), (as_of, "a live theme the vintage has not read")
        why = (h["why"] + "; no disruption theme in taxonomy_eras.json is live for a restaurant company on this date ("
               + "; ".join(f"{k} is scoped to '{sc}'" for _, k, sc in live) + "; Chipotle sells meals in its restaurants; "
               + "; ".join(rd[k] for _, k, _ in live[1:]) + "), so the watch list is empty")
    cat3 = f"(3) {fy_now} EPS against {fy_last}'s ${money(eps_now)} — the company gives no fiscal-year EPS guide in numbers"
    if guided:
        cat3 = f"(3) {fy_now} EPS against the ${money(eps_now)} target — {fy_last} was ${money(eps_hist[last_fy])}"
    cat4 = (f"(4) Food costs — {latest['food_pct']:.1f}% of revenue in {latest['quarter']} against {latest['food_pct_prior']:.1f}% a year before; "
            f"labor {latest['labor_pct']:.1f}% against {latest['labor_pct_prior']:.1f}%")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:                             # AS_OF's close may meet a print of the day only if it was public before the close
        rt_ = same_day[-1]["release_time"]
        late = "after the close), so dated the next trading day" in rt_          # accepted the evening before
        assert late or "before the open" in rt_ or "during market hours" in rt_, (as_of, rt_)
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the {'open' if late else 'close'})"

    company, exchange = h["company"], h["exchange"]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [w["source"] for w in said] + [g["source"] for g in guides] + [public[i - 1]["source"], ret["source"], share["source"]] + split_ids
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "CG0", "published": as_of, "title": "Yahoo Finance daily prices, CMG and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/CMG/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "published", "revenue_m", "revenue_pct", "comps_pct", "rl_margin", "rl_margin_bp", "restaurants", "restaurants_pct",
                   "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_m"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    L = latest
    vol_bits = [f"'{L['driver']}'", f"average restaurant sales ${L['avg_sales_k'] / 1000:.3f}M over twelve months"]
    if L["note"]:
        vol_bits.append(L["note"])
    fy_rev_m = rev[last_fy] * (1 + sum(fwd) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
CMG Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: CMG)  ·  {h["business_line"]}
Generated by retro/build_cmg.py from retro/facts/CMG.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "CMG"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); restaurant signals with "
               "Chipotle's rule-T thresholds; calendar fiscal years; the P/E window runs from the listing")
SHARE_CLASS = {R(share["text"])}   # {share["source"]}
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (listed {h["listing"]})
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days, from the listing)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenue, USD millions
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
DIVIDEND_NOTE = "none paid"
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({L["source"]}, published {L["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: L[k] for k in latest_keys})}
PREV_COMPS      = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_M    = {fy_rev_m:.1f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_M    = {L["diluted_shares_m"]}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(L["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_growth']:+.1f}% on comparable restaurant sales {h['prev_fy_comps']:+g}%, {h['prev_fy_restaurants']} company-operated restaurants at the year's end; {L['quarter'].split()[0]} restaurants {L['restaurants_pct']:+.1f}%")}
BALANCE_TEXT    = {R(f"Balance sheet ({h['published_note']}): {h.get('cash_label', 'cash and securities')} ${h['cash_m']:.1f}M, {h.get('debt_text') or 'deemed landlord financing $%.1fM' % h['debt_m']}, free cash flow ${h['fcf_m']:.1f}M, no dividend")}
VOLUMES_TEXT    = {R("; ".join(vol_bits))}
CAPITAL_RETURN  = {R(ret["text"])}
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
    return tag, L["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/CMG)")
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
        print(f"{d}  {tag:<50}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
