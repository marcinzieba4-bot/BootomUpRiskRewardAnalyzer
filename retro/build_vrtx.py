#!/usr/bin/env python3
"""
VRTX (Vertex Pharmaceuticals Incorporated) retrospective builder: the buildability gate (retro/README.md, "VRTX").

    python3 retro/build_vrtx.py --weekly 2008-01-01 2013-12-31        # 213 refused, 101 built by the owner's exception
    python3 retro/build_vrtx.py --gate-md                             # rewrite staging/retrospective/VRTX/GATE.md (every range)
    python3 retro/build_vrtx.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's VRTX test)
    python3 retro/build_vrtx.py --keep-2011 --weekly START END        # sensitivity only: 2011's GAAP EPS kept on every date
    python3 retro/build_vrtx.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
                                                                      # (both write nothing; neither is the rule)
    python3 retro/build_vrtx.py --rule --weekly START END             # the rule without the owner's exception (writes nothing)
    python3 retro/build_vrtx.py 2012-02-03                            # one date

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS, among the ten to the latest one, that is not distorted by one-offs:
  (1) price: Yahoo's VRTX series is Vertex's Nasdaq common stock from 1991-07-24, so every date of 2008-2013 has a close;
  (2) anchor: the latest 10-K vintage public on the date, extended by a Q4 release's year from the release until the 10-K that reports it
      (the CHTR q4_actuals encoding). A loss has no P/E (the loss rule of F, MU, CRM, CHTR and MRNA); an interim period is not a year (the
      CTVA 2017 rule); a positive year that fails the one-off tests, with no published figure excluding only the one-offs, is excluded (the
      AAPL FY2002 test and its AVGO FY2018 mirror; CHTR FY2017, a first positive year, the V FY2008 rule for a history it leaves empty).
Vertex's years are losses from 1994 to 2010 and in 2012. 2011's GAAP $0.14 is net income of $29.574M, in which the one-off lines the Q4
2011 release lists net to a benefit of $201.330M after tax ($250M and $65M of milestones against a $105.8M impairment, financing costs
and restructuring): without them the year is a loss, so the mirror test is met and 2011 anchors nothing. So by the rule no weekly date of
2008-2013 passes. THE OWNER KEEPS 2011 as the anchor of the dates up to 2013-12-31 (OWNER_KEEPS and OWNER_KEEPS_THROUGH, 2026-12-22, before any
2012-2013 model or outcome; VRTX only), so 2012-02-03 to 2013-12-31 are built, by build_vrtx_2012.py, and every one of those models says so.

2014-2021 (retro/README.md, "VRTX 2014-2021"). The FY2014 10-K recasts 2011 and 2012 as $0.52 and $0.15 on continuing operations; the same
test excludes both, and 2013-2016 are losses, so every date from 2014 to 2018-01-26 is refused
(the exception has not been applied to them). 2017's GAAP $1.04 passes the test, so the first date
that can be built is 2018-02-02, the day after the Q4 2017 release counts. From 2018 the weekly dates are the builder's (in an earnings
week, the first trading day after the release) and each passing date is built: `--weekly 2018-01-01 2021-12-31` writes
staging/retrospective/VRTX/<date>/model.py (the MRNA 2022-2026 code path; VRTX's own signals and rule-T thresholds).

2022-2026 (retro/README.md, "VRTX 2022-2026"): `--weekly 2022-01-01 2026-12-18`, every date passes. FY2024 is a loss, excluded as the latest
year and then a gap; the guide is product revenue to 2024 and total revenue from 2025; R&D includes acquired in-process R&D, one line until the
Q2 2022 release; GENAI and GLP1 are live and the 10-Ks were read for them. A theme that goes live later stops build() until they are read for it.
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
from build_acn import MONTHS, load_series, minus_years, weekly_dates as earnings_weeks  # noqa: E402
from build_unp import money  # noqa: E402
import build_vrtx_2012 as M12  # noqa: E402

FACTS = os.path.join(HERE, "facts", "VRTX.json")
ENGINE = os.path.join(HERE, "templates", "vrtx_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "VRTX")
SYMBOL = "VRTX"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-01", "2026-12-18")]
MODEL_FROM = "2018-01-01"   # from here the weekly dates are the builder's (the earnings-week rule) and a date that passes is built
# The owner's decision of 2026-12-22, made before any 2012-2013 model was built or outcome computed: 2011's GAAP $0.14 anchors although the
# one-off test excludes it. It is an exception for VRTX, not a rule, and it covers the dates up to OWNER_KEEPS_THROUGH only: whether it also
# covers 2014-01-03 to 2018-01-26 is the owner's to say (those dates need their own prints and guides first).
OWNER_KEEPS = (2011,)
OWNER_KEEPS_THROUGH = "2013-12-31"
ENGINE_2012 = os.path.join(HERE, "templates", "vrtx_engine_2012.py.tmpl")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-145, -52, 41, 884), "product": (-118, -42, 34, 105), "rd": (39, 26, 14, -3),
                     "opex_gap": (123, 52, -19, -850), "pretax_margin": (-73980, -36830, 330, 53060)}
RULE_T_KEYS = {"revenue": (1, False), "product": (1, False), "rd": (1, True), "opex_gap": (1, True), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "product_pct",
              "rd_pct", "opex_gap_pp", "pretax_margin", "pretax_margin_bp", "next_print", "fy_actual"}


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def usd(e):
    return f"$({-e:.2f})" if e < 0 else f"${e:.2f}"


def check_test(t):
    """Re-derive a one-off test from its lines: every listed line summed, recurring lines left out. Positive adjustments are charges the
    company adds back, negative ones benefits it removes."""
    one = round(sum(x["adjustment_m"] for x in t["lines"] if not x["recurring"]), 3)
    without = round(t["income_m"] + one, 3)
    distorted = (one > t["income_m"]) if one >= 0 else (-one > without)
    assert (t["one_off_adjustment_m"], t["income_without_m"], t["distorted"]) == (one, without, distorted), (t["fy"], one, without, distorted)
    assert t["income_m"] > 0, (t["fy"], "the test is for a year with income; a loss needs none")


def latest(as_of, facts):
    """The latest vintage public on AS_OF, extended by the Q4 releases' years until the 10-K that reports them; the ten years to the latest."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None, {}, []
    v = max(vs, key=lambda v: v["published"])
    q4 = [a for a in facts["q4_actuals"] if a["published"] <= as_of and str(a["fy"]) not in v["periods"]]
    years = {**v["periods"], **{str(a["fy"]): a["period"] for a in q4}}
    last = max(int(y) for y in years)
    return v, {y: p for y, p in years.items() if int(y) > last - 10}, q4


def ttm(as_of, facts, years):
    """The sensitivity's trailing-twelve-month EPS: the last full year plus the latest public interim of the next year less its year-ago
    period (per-share figures on different share counts summed: an approximation, never a rule)."""
    last = max(years, key=int)
    ins = [i for i in facts["interims"] if i["published"] <= as_of and i["fy"] == int(last) + 1]
    if not ins:
        return years[last]["eps_diluted"]
    i = max(ins, key=lambda i: i["published"])
    return round(years[last]["eps_diluted"] + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2)


def all_weeks(r0, r1, spx, prints):
    """The builder's weekly dates: the earnings-week rule where models are built (2012-01-30 to 2013-12-31 and from 2018), each ISO week's last
    trading day where every date is refused."""
    out = []
    for a, b, built in (("2008-01-01", "2012-01-29", False), (M12.FROM, M12.THROUGH, True), ("2014-01-01", "2017-12-31", False), (MODEL_FROM, "9999-12-31", True)):
        a, b = max(a, r0), min(b, r1)
        if a <= b:
            out += earnings_weeks(a, b, sorted(spx), prints) if built else weekly_dates(a, b, spx)
    return out


def gate(as_of, facts, px, keep=None, ttm_reading=False):
    """The reasons a date cannot be built (empty: it passes the gate). keep=None is the rule with the owner's dated exception, keep=() the rule
    alone; other values of keep, and ttm_reading, are sensitivities."""
    dated = keep is None
    if dated:
        keep = OWNER_KEEPS if as_of <= OWNER_KEEPS_THROUGH else ()
    why = []
    if as_of not in px:
        why.append(f"no {SYMBOL} close on {as_of}")
    v, years, q4 = latest(as_of, facts)
    if v is None:       # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no 10-K of Vertex is in the fact sheet on {as_of}"]
    tests = {}
    for t in sorted((t for t in facts["one_off_tests"] if t["published"] <= as_of), key=lambda t: t["published"]):
        check_test(t)
        tests[str(t["fy"])] = t
    positive = {y for y, p in years.items() if p["eps_diluted"] > 0}
    for y in positive:
        assert y in tests, (as_of, y, "a positive year needs its one-off test first")
    out = {y for y in positive if tests[y]["distorted"] and tests[y]["figure_without_published"] is None and int(y) not in keep}
    if positive - out or (ttm_reading and ttm(as_of, facts, years) > 0):
        return why
    src = f"the {v['fy_label']} 10-K ({v['source']}, {v['published']})" + "".join(
        f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
    txt = "no usable year of EPS in " + src + ": " + ", ".join(
        f"{y} {usd(p['eps_diluted'])}" + (" excluded" if y in out else "") for y, p in sorted(years.items()))
    for y in sorted(out):
        t = tests[y]
        kind = "benefit" if t["one_off_adjustment_m"] < 0 else "charge"
        rest = f"a loss of ${-t['income_without_m']:.1f}M" if t["income_without_m"] < 0 else f"${t['income_without_m']:.1f}M"
        txt += (f"; {y} is distorted: its listed one-offs net to a {kind} of ${abs(t['one_off_adjustment_m']):.1f}M after tax against "
                f"${t['income_m']:.1f}M of {t.get('income_words', 'net income')}, {rest} without them, and no filing publishes a figure excluding only them ({t['source']}, "
                f"{t['published']})")
    last = max(int(y) for y in years)
    ins = [i for i in facts["interims"] if i["published"] <= as_of and i["fy"] > last]
    if ins:
        i = max(ins, key=lambda i: i["published"])
        txt += (f"; latest interim, not a year: {i['months']} months of {i['fy']} {usd(i['ytd_eps_diluted'])} diluted ({i['source']}, "
                f"{i['published']})")
    if dated and as_of > OWNER_KEEPS_THROUGH and out & {str(y) for y in OWNER_KEEPS}:
        txt += (f"; the owner's exception that keeps {', '.join(str(y) for y in OWNER_KEEPS)} has so far been applied to dates up to "
                f"{OWNER_KEEPS_THROUGH} only")
    return why + [txt]


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# VRTX: the buildability gate\n\nGenerated by `retro/build_vrtx.py --gate-md` (retro/README.md, \"VRTX\"). Each weekly date (each ISO "
                 "week's last trading day; in 2012-2013 and from 2018, in an earnings week, the first trading day after the release) and the reason method r2 cannot "
                 "build it, or that it passes the gate (its model is in this folder). The dates of 2012-02-03 to 2013-12-31 pass by the owner's "
                 "exception for 2011.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + (("passes the gate by the owner's exception for 2011 (built)" if d <= OWNER_KEEPS_THROUGH else "passes the gate (built)") if not why else "not built: " + "; ".join(why)) + "\n")
            n = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n} pass the gate, {len(sec) - n} refused" + ("" if n else "; nothing written") + "\n")
        fh.write("```\n")


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    the worst; rounded half up to whole percent (points) and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_rule_t_values(facts):
    """Re-derive rule T's annual changes from the fact sheet's pairs of years (each pair from one filing)."""
    for y, d in facts["rule_t_years"]["pairs"].items():
        a, b = d["prior"], d["year"]
        g = lambda k: (b[k] / a[k] - 1) * 100
        want = {"revenue": g("revenue_m"), "rd": g("rd_m"),
                "opex_gap": ((b["rd_m"] + b["sga_m"]) / (a["rd_m"] + a["sga_m"]) - 1) * 100 - g("revenue_m"),
                "pretax_margin": (b["pretax_m"] / b["revenue_m"] - a["pretax_m"] / a["revenue_m"]) * 1e4}
        if a["product_m"]:
            want["product"] = g("product_m")
        for k, v in want.items():
            assert abs(facts["rule_t"][k]["values"][y] - v) < 0.051, (k, y, v)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m = lambda x, rev: x / rev * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "product_pct": pct(r["ps_prior_m"], r["ps_m"]), "rd_pct": pct(r["rd_prior_m"], r["rd_m"]),
            "opex_gap_pp": round(round(((r["rd_m"] + r["sga_m"]) / (r["rd_prior_m"] + r["sga_prior_m"]) - 1) * 100
                                       - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
            "pretax_margin": round(m(r["pti_m"], r["rev_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1)}
    for k, v in want.items():
        assert (p[k] is None and v is None) or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert r["rev_prior_m"] > 0, (p["quarter"], "growth on a year-ago zero needs its encoding first")


def history(as_of, facts):
    """The latest 10-K vintage with its model fields public on AS_OF, extended by the Q4 releases' years until their 10-K. Before the FY2017
    10-K no vintage has a year to keep: the history is then the Q4 2017 release's year alone."""
    v = max((v for v in facts["history_vintages"] if v["published"] <= as_of), key=lambda v: v["published"])
    h = dict(v)
    if "history_start" not in h:
        h.update(history_start=2017, eps_normalized={}, eps_excluded={}, revenue_usd_b={}, product_usd_b={}, diluted_shares_m={},
                 no_dividend_quote=[x["quote"] for x in facts["no_dividend"] if x["published"] <= as_of][-1], groups=None)
    h["words_from"] = f"{v['fy_label']} 10-K"
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]} | {int(k) for k in v["periods"]}
    public = [p for p in facts["prints"] if M12.THROUGH < p["published"] <= as_of]     # the 2011-2013 prints are build_vrtx_2012.py's
    for p in public:
        check_print(p)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    h["extended"] = ""
    for p in public:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a.get("loss"):                         # a loss has no P/E and needs no one-off test (the loss rule; "VRTX 2022-2026")
                assert a["eps_gaap"] < 0 and a["distorted"], (p["quarter"], "a loss marked on a year with income")
                h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
                t = None
            else:
                t = max((t for t in facts["one_off_tests"] if t["fy"] == a["fy"] and t["published"] <= as_of), key=lambda t: t["published"])
                check_test(t)
                assert t["distorted"] == a["distorted"] and t["eps_diluted"] == a["eps_gaap"], (p["quarter"], "the print and its test disagree")
            if t is None:
                pass
            elif not a["distorted"]:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_gaap"]}
                h["check_year"] = a["fy"]
                h["check_net_margin"] = round(a["net_income_m"] / a["revenue_m"] * 100, 2)
            else:
                h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
            h["revenue_usd_b"] = {**h["revenue_usd_b"], y: a["revenue_usd_b"]}
            h["product_usd_b"] = {**h["product_usd_b"], y: round(a["product_m"] / 1000, 3)}
            h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
            h["prev_fy_pretax_margin"], h["prev_fy_sales_growth"], h["groups"] = a["pretax_margin"], a["sales_growth"], a["groups"]
            h["groups_basis"] = f"FY{a['fy']} revenues (the {p['quarter']} release's {a.get('groups_words', 'product, and collaborative and royalty, revenues')})"
            h["fy_label"] = f"FY{a['fy']}"
            h["extended"] += f", FY{y[2:]} from {p['source']} ({p['published']})"
    assert h["eps_normalized"], (as_of, "the gate passed with no year in the history")
    return h, public, [p for p in public if guide_fy(p) >= first_fy]


def forward(as_of, facts, h, latest, cur_fy):
    """BASE's revenue input: the latest fiscal-year product revenue guide for the current year, read on the last full year's product revenues
    (Vertex guides no quarter), else the latest quarter's revenue growth as reported. Returns (lo, hi, label, short, period, guide line)."""
    gs = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    fg = [g for g in gs if g["field"]]
    fy_now = f"FY{cur_fy % 100:02d}"
    if fg:
        g = fg[-1]
        assert g["kind"] == "fy" and g["basis"] in ("product_sales", "revenue"), (g["source"], "a guide with no encoding yet")
        total = g["basis"] == "revenue"               # total revenue is guided from 2025, read on the last full year's total revenues
        base_b = h["revenue_usd_b" if total else "product_usd_b"][str(cur_fy - 1)]
        lo, hi = (round((x / base_b - 1) * 100, 1) for x in g["usd_b"])
        rng = f"{g['usd_b'][0]:g}" + (f"-{g['usd_b'][1]:g}" if g["usd_b"][1] != g["usd_b"][0] else "")
        label = f"{fy_now} {'total' if total else 'product'} revenue guide ${rng}B vs FY{(cur_fy - 1) % 100:02d}'s ${base_b:.3f}B ({g['source']})"
        return lo, hi, label, f"{fy_now} guide", fy_now, (
            f"{fy_now}: '{g['quote']}' ({g['source']}, {g['published']}); no EPS or margin guide (the combined R&D and SG&A expense and tax rate "
            "outlooks are components, display only)")
    lo = hi = latest["sales_pct"]
    words = "".join(f"; '{g['quote']}' ({g['source']}: {g['why']})" for g in gs[-1:])
    return lo, hi, f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported", f"{latest['quarter'][:2]} revenue", \
        latest["quarter"], (f"{fy_now}: no revenue, EPS or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported)" + words)


def build(as_of, facts, raw, spx, engine, out):
    if as_of <= M12.THROUGH:                            # the owner's exception for 2011: its own history, signals and engine
        assert not gate(as_of, facts, raw), (as_of, "refused by the gate")
        with open(ENGINE_2012, encoding="utf-8") as fh:
            return M12.build(as_of, facts, raw, spx, fh.read(), out, rule_t)
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # Yahoo's one split (2-for-1, 2000-08-24, asserted in main) is before every day a model reads, so the close is the price as traded
    px = raw
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    assert not [d for d in facts["dividends"] if d["published"] <= as_of], "a dividend needs its encoding first"
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} 10-K is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev_p = public[i - 1]                              # the print before it (the sheet's prints start with Q3 2017)
    prev_seg = (prev_p["sales_pct"], prev_p["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing, so the last full year's EPS stands ──
    excluded_tail = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands" + excluded_tail
    lo, hi, fwd_label, fwd_short, fwd_period, guide_text = forward(as_of, facts, h, latest, cur_fy)
    fwd = [lo, hi]

    # ── market statistics, prices truncated at AS_OF, from the history start (the loss rule) ──
    start = f"{h['history_start']}-01-01"
    days = sorted(d for d in px if start <= d <= as_of)
    close = px[as_of][2]
    yr = [d for d in px if minus_years(as_of, 1) < d <= as_of]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = sorted(d for d in yr if d in spx)
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)
    window = [d for d in days if d > minus_years(as_of, 10)]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day") + "".join(
        f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── durability and themes, from the vintage's own words ──
    src = h["words_from"]
    why = (f"{src}: it does not call the business cyclical, so the kind is DURABLE (label only; the rule for a drug maker)")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}, \
        (as_of, "a live theme the VRTX 10-Ks were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += f"; of the live disruption themes, {scopes}: none names a maker of cystic fibrosis medicines"
    # ("VRTX 2022-2026") the 10-Ks name artificial intelligence only as a tool Vertex or its employees use, and never GLP-1 drugs or obesity
    words = h.get("theme_words") or {}
    if "GENAI" in live_k:
        why += ("; the 10-K does not name artificial intelligence" if words["GENAI"] is None else
                f"; the 10-K names artificial intelligence as a tool it uses, not as a rival to its medicines: '{words['GENAI']}'")
    if "GLP1" in live_k:
        assert words["GLP1"] is None, (as_of, "GLP-1 words in the 10-K need their encoding")
        why += "; the 10-K names neither GLP-1 drugs nor obesity"
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a maker of CF medicines"
    theme_summary = "no theme in the registry is live for a cystic fibrosis medicines maker on this date; none has dated evidence"
    key_tail = ("Cystic fibrosis medicines are\n  nearly all of product revenue: one franchise carries the numbers.")
    cat3 = f"(3) The {fy_now} outlook — {fwd_label}"
    cat4 = (f"(4) Spending — R&D {latest['rd_pct']:+.1f}% and R&D plus SG&A against revenue {latest['opex_gap_pp']:+.1f}pp in "
            f"{latest['quarter']}: the cost of the pipeline against the sales that fund it")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(two trading days after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # every VRTX release is after the close, so it counts from the next trading day: public since the evening before
        assert "(after the close)" in same_day[-1]["release_time"] and same_day[-1]["release"] < as_of, (as_of, same_day[-1]["quarter"])
        tag = f"(day after the {same_day[-1]['quarter']} print)"

    company = facts["company"]
    cash = latest
    ended = {q for e in facts["events"] if e["kind"] == "credit_end" and max(e["published"], e["ends_on"]) <= as_of for q in e["ends"]}
    credit = [e for e in facts["events"] if e["kind"] == "credit" and e["published"] <= as_of and e["quote"] not in ended]
    buyb = [e for e in facts["events"] if e["kind"] == "buyback" and e["published"] <= as_of]
    debt_txt = ("; credit: " + "; ".join(f"'{e['quote']}' ({e['source']})" for e in credit)) if credit else ""
    div_line = f"CONS_DIVIDEND = 0.00   # no dividend: '{h['no_dividend_quote']}' ({src})"
    balance_tail = (f", no dividend{debt_txt}; share repurchases" + (" (" + "; ".join(f"'{e['quote']}' ({e['source']})" for e in buyb) + ")"
                                                                        if buyb else "") + " reach BASE through the diluted share count")
    capital_return = ("no dividend; " + (f"{len(buyb)} share repurchase authorization{'s' if len(buyb) > 1 else ''} since the Q4 2017 results")
                      + "; the share count's net change is in BASE")
    ids = [h["source"]] + [p["source"] for p in prints] + [prev_p["source"]] + [cash["source"]] + \
        [g["source"] for g in facts["guides"] if g["published"] <= as_of and g["fy"] >= cur_fy - 1
         and g["published"] >= prev_p["published"]] + \
        [e["source"] for e in credit + buyb] + [e["source"] for y in excluded for e in facts["one_off_tests"] if e["fy"] == y and e["published"] <= as_of]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Vertex Pharmaceuticals Incorporated common stock (Nasdaq: VRTX) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/VRTX/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the history start ({window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "product_pct", "rd_pct", "opex_gap_pp", "pretax_margin", "pretax_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r_ = latest["raw"]
    mm = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"     # a loss in parentheses, as the releases print it
    aip = (f" (acquired in-process R&D {mm(r_['aiprd_m'])} vs {mm(r_['aiprd_prior_m'])} included)" if "aiprd_m" in r_ else "")
    activity = (f"Activity: total revenue {mm(r_['rev_m'])} vs {mm(r_['rev_prior_m'])} (net product revenues {mm(r_['ps_m'])} vs "
                f"{mm(r_['ps_prior_m'])}); R&D {mm(r_['rd_m'])} vs {mm(r_['rd_prior_m'])}{aip}, SG&A {mm(r_['sga_m'])} vs "
                f"{mm(r_['sga_prior_m'])}; income (loss) before income taxes {mm(r_['pti_m'])} vs {mm(r_['pti_prior_m'])}; "
                "EPS GAAP, diluted")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    franchise = (f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%; {latest['quarter'].split()[0]} revenue {latest['sales_pct']:+.1f}%, pre-tax margin {latest['pretax_margin']:.1f}%")
    R = repr
    norm_note = ("GAAP diluted EPS from FY2017, each year from the latest filing that reports it; a year its one-off test calls distorted is "
                 "excluded, as the latest year and then a gap; 2013-2016 are losses, before the history") + (
                     "; FY2024 is a loss, excluded the same way" if excluded.get(2024, "").startswith("a loss") else "") + (
                     f"; extended{h['extended']}" if h["extended"] else "")
    head = f'''#!/usr/bin/env python3
"""
VRTX Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Nasdaq: VRTX)  ·  cystic fibrosis medicines
Generated by retro/build_vrtx.py from retro/facts/VRTX.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "VRTX"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); CF medicines signals")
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
CURRENT_PRICE   = {close:.2f}   # USD, Nasdaq close {as_of}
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

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
REVENUE_HIST  = {R(rev)}   # total revenue, USD bn, from FY2017 (the history start), each year from the latest filing that reports it
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # weighted average diluted shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin of {h["fy_label"]} (income (loss) before income taxes on total revenue)
CHECK_NET_MARGIN = {h["check_net_margin"]}   # FY{h["check_year"] % 100:02d}'s net income attributable to Vertex on total revenue, the last year in the EPS history
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pre-tax margin change"
KIND_TEXT     = "A cystic fibrosis medicines company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (the fiscal-year {"total" if " total revenue guide " in fwd_label else "product"} revenue guide, else the latest quarter)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_pretax_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["raw"]["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(f"Cash, cash equivalents and marketable securities ${cash['raw']['cash_b']:.1f}B ({cash['quarter']} release)" + balance_tail)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital_return)}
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
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--keep-2011", action="store_true", help="sensitivity: 2011's GAAP EPS anchors (writes nothing)")
    ap.add_argument("--rule", action="store_true", help="the rule without the owner's exception for 2011 (writes nothing)")
    ap.add_argument("--ttm", action="store_true", help="sensitivity: a trailing-twelve-month EPS anchors (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    vrtx, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(vrtx) == facts["series_start"], (min(vrtx), "Yahoo's VRTX series no longer starts where the fact sheet says")
    ev = retro_tool.chart(SYMBOL).get("events", {})
    got = sorted(dt.datetime.fromtimestamp(x["date"], dt.timezone.utc).date().isoformat() for x in ev.get("splits", {}).values())
    assert got == [s["effective"] for s in facts["splits"]] and not ev.get("dividends"), "a split or distribution needs its encoding first"
    sens = a.keep_2011 or a.ttm or a.rule
    g = lambda d: gate(d, facts, {d: 1} if d in vrtx else {}, (2011,) if a.keep_2011 else () if sens else None, a.ttm)
    wk = lambda r0, r1: all_weeks(r0, r1, spx, facts["prints"])
    if a.gate_md:
        assert not sens, "GATE.md is the rule's, never a sensitivity's"
        secs = [[(d, g(d)) for d in wk(s, e)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    dates = sorted(set(a.dates + [d for r in (a.check, a.weekly) if r for d in wk(*r)]))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    res = {d: g(d) for d in dates}
    passing = [d for d in dates if not res[d]]
    if a.check:
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    raw, spx3 = (load_series(SYMBOL), load_series("^GSPC")) if passing and not sens else (None, None)
    for d in dates:
        if res[d]:
            print(f"{d}  not built: " + "; ".join(res[d]))
        elif sens:
            print(f"{d}  passes the gate")
        else:
            assert d >= MODEL_FROM or M12.FROM <= d <= M12.THROUGH, (d, "a date with no prints or guides transcribed passed the gate")
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(dates) - len(passing)} refused; {0 if sens else len(passing)} built"
          + (" (sensitivity: nothing written)" if sens else ""))


if __name__ == "__main__":
    main()
