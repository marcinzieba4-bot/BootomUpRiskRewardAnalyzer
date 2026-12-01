#!/usr/bin/env python3
"""
MRNA (Moderna, Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it (retro/README.md, "MRNA",
"MRNA 2022-2026").

    python3 retro/build_mrna.py --weekly 2008-01-01 2021-12-31        # every date refused, with its reason; nothing written but GATE.md
    python3 retro/build_mrna.py --weekly 2022-01-01 2026-11-27        # 7 refused (2022-01-07 .. 2022-02-18), 249 built (2022-02-25 ..)
    python3 retro/build_mrna.py --gate-md                             # rewrite staging/retrospective/MRNA/GATE.md (every range)
    python3 retro/build_mrna.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's MRNA gate test)
    python3 retro/build_mrna.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
                                                                      # (writes nothing; not a rule of method r2)
    python3 retro/build_mrna.py 2021-11-05                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MRNA/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB and META; the loss and gap rules of F, MU, CRM and CHTR; a predecessor's history or a pre-IPO price is never
substituted: KMI, CTVA, LYB, TRGP, PYPL, META):
  (1) price: Yahoo's MRNA series is Moderna, Inc.'s common stock from 2018-12-07, its first trading day (Nasdaq Global Select Market:
      MRNA); no share of the issuer or of its predecessors (Moderna LLC; Moderna Therapeutics, Inc.) traded before;
  (2) anchor: the latest offering document or 10-K vintage public on the date, extended by a Q4 release's year from the release until
      the 10-K that reports it (the CHTR q4_actuals encoding); a period counts as a year only if it is twelve months (the CTVA 2017
      rule: the offering documents' nine months and the 10-Qs' and releases' year-to-date periods are not years), and only a positive
      per-share figure the filing publishes as the company's own EPS can anchor a P/E (pro forma figures are never used: the CTVA,
      CHTR and FANG rule). Every full year any filing to 2021-12-31 reports is a loss per share: 2016 $(3.79), 2017 $(4.18), 2018
      $(4.95), 2019 $(1.55), 2020 $(1.96) (after the 1-for-2.18 reverse split of 2018-11-27; the S-1 of 2018-11-09 prints 2016 and 2017
      before it, $(1.74) and $(1.92)), so no weekly date of 2008-2021 passes the gate.
The Q4 2021 release (2022-02-24, before the open) is the first filing with a positive full year (FY2021 $28.29 diluted), so the first
weekly date that passes is 2022-02-25 (the earnings-week rule: the first trading day after the release's date; the FY2021 10-K is
public that morning).

The model (method r2, the FANG and LYB new-listing code path; retro/README.md, "MRNA 2022-2026"). For each date that passes the gate:
  1. the latest 10-K vintage public on AS_OF (FY2021-FY2025), the prints public on AS_OF that guide a year after it, and the Q4
     release's year from its release until the 10-K;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF (no split or distribution: the close is the price as traded);
     the P/E window runs from the history start (2021-01-01; the listing is 2018-12-07, and 2018-2020 are losses before the history),
     up to ten years, and an excluded year's own days leave it;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/mrna_engine.py.tmpl).
EPS is GAAP diluted EPS (no filing prints a figure excluding one-offs): FY21 $28.29, FY22 $20.12; FY2023 $(12.33), FY2024 $(9.28) and
FY2025 $(7.26) are losses, each excluded as the latest year and then a gap (the MU and NEM loss rule), so FY22's $20.12 is the last full
year from the Q4 2023 print on. Moderna guides no EPS, so the last full year's EPS stands (the rollover rule). BASE is the next-quarter
revenue guide where the latest print gives one (Q1 2023: second-quarter product sales), else the latest fiscal-year guide in numbers for
the current year (dollar ranges and points on the line each names, product sales or revenue, read as growth on the last full year's
same line; one growth range), else the latest quarter's revenue growth, plus the net buyback; no margin guide (cost of sales and
operating expense outlooks are components), so no guided step. No dividend. Weekly dates: one per ISO week, the week's last trading day,
except in a week with an earnings release, where it is the first trading day after its 'published' date (2008-2021: the gate's ISO-week
dates, unchanged).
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

FACTS = os.path.join(HERE, "facts", "MRNA.json")
ENGINE = os.path.join(HERE, "templates", "mrna_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MRNA")
SYMBOL = "MRNA"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-01", "2026-11-27")]
MODEL_FROM = "2022-01-01"   # from here the weekly dates are the builder's (the earnings-week rule)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revenue": (-201, -56, 90, 2200), "other_revenue": (-143, -56, 32, 905), "rd": (307, 176, 45, 9),
                     "opex_gap": (179, 66, -47, -2136), "pretax_margin": (-122160, -57370, 7410, 76570)}
RULE_T_KEYS = {"revenue": (1, False), "other_revenue": (1, False), "rd": (1, True), "opex_gap": (1, True), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "product_pct",
              "other_pct", "rd_pct", "opex_gap_pp", "pretax_margin", "pretax_margin_bp", "next_print", "fy_actual"}


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def _eps_txt(e):
    return "no per-share figure" if e is None else f"{e:+.2f}"


def latest(as_of, facts):
    """The latest vintage public on AS_OF and its periods, extended by the Q4 releases' years until the 10-K that reports them."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None, {}, []
    v = max(vs, key=lambda v: v["published"])
    q4 = [a for a in facts.get("q4_actuals", []) if a["published"] <= as_of and str(a["fy"]) not in v["periods"]]
    return v, {**v["periods"], **{str(a["fy"]): a["period"] for a in q4}}, q4


def ttm(as_of, facts, years):
    """The sensitivity's trailing-twelve-month EPS: the last full year plus the latest public interim of the next year less its
    year-ago period (per-share figures on different share counts summed: an approximation, never a rule)."""
    last = max(years, key=int)
    ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] == int(last) + 1]
    e = years[last]["eps_diluted"]
    if e is None:
        return None, last, None
    if not ins:
        return e, last, None
    i = max(ins, key=lambda i: i["published"])
    return round(e + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2), last, i


def gate(as_of, facts, mrna, ttm_reading=False):
    """The reasons a date cannot be built (empty: it passes the gate). ttm_reading=True is the sensitivity, never the rule."""
    why = []
    if as_of not in mrna:
        why.append(f"no MRNA close on {as_of}: Yahoo's MRNA series starts on {facts['series_start']}, the first trading day of "
                   "Moderna's common stock; no share of it or its predecessors traded before")
    v, periods, q4 = latest(as_of, facts)
    if v is None:
        # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no offering document or 10-K of Moderna is public on {as_of}"]
    years = {k: p for k, p in periods.items() if p["months"] == 12}
    kept = {k: p["eps_diluted"] for k, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0}
    if ttm_reading and not kept:
        t, last, i = ttm(as_of, facts, years)
        if t is not None and t > 0:
            kept = {f"TTM to Q{i['q']} {i['fy']}": t}
    if not kept:
        doc = f"{v['fy_label']} 10-K" if v["kind"] == "10-K" else v["fy_label"]
        src = f"the {doc} ({v['source']}, {v['published']})" + "".join(
            f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
        part = ", ".join(f"{k} ({p['months']} months) {_eps_txt(p['eps_diluted'])}" for k, p in sorted(periods.items())
                         if p["months"] != 12)
        last_fy = max(int(k) for k in years)
        ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] > last_fy]
        if ins:
            i = max(ins, key=lambda i: i["published"])
            interim = (f"; latest interim, not a year: {i['months']} months of {i['fy']} {i['ytd_eps_diluted']:+.2f} diluted "
                       f"({i['source']}, {i['published']})")
        else:
            interim = ""
        why.append(f"no full year of positive EPS of Moderna's own shares in {src}: years "
                   + ", ".join(f"{k} {_eps_txt(p['eps_diluted'])}" for k, p in sorted(years.items()))
                   + (f"; not years: {part}" if part else "") + interim)
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# MRNA: the buildability gate\n\nGenerated by `retro/build_mrna.py --gate-md` (retro/README.md, \"MRNA\" and \"MRNA "
                 "2022-2026\"). Each weekly date and the reason method r2 cannot build it, or that it passes the gate (its model is in this "
                 "folder). 2008-2021 take each ISO week's last trading day; from 2022 the dates are the builder's (in an earnings week, the "
                 "first trading day after the release).\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + (("passes the gate (built)" if d >= MODEL_FROM else "passes the gate") if not why
                                     else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused"
                     + ("; nothing written\n" if not n_pass else "\n"))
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
    """Re-derive rule T's annual changes from the fact sheet's annual figures (rule_t_years)."""
    yrs = {int(y): v for y, v in facts["rule_t_years"]["years"].items()}
    for y in range(min(yrs) + 1, max(yrs) + 1):
        a, b = yrs[y - 1], yrs[y]
        g = lambda x, z: round((z / x - 1) * 100, 2)
        want = {"revenue": g(a["revenue_m"], b["revenue_m"]),
                "other_revenue": g(a["revenue_m"] - a["product_m"], b["revenue_m"] - b["product_m"]),
                "rd": g(a["rd_m"], b["rd_m"]),
                "opex_gap": round(g(a["rd_m"] + a["sga_m"], b["rd_m"] + b["sga_m"]) - g(a["revenue_m"], b["revenue_m"]), 2),
                "pretax_margin": round((b["pretax_m"] / b["revenue_m"] - a["pretax_m"] / a["revenue_m"]) * 1e4, 1)}
        for k, v in want.items():
            assert abs(facts["rule_t"][k]["values"][str(y)] - v) < 0.051, (k, y, v)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    m = lambda x, rev: x / rev * 100
    o, o0 = r["rev_m"] - r["ps_m"], r["rev_prior_m"] - r["ps_prior_m"]
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "other_pct": pct(o0, o) if o0 else None, "rd_pct": pct(r["rd_prior_m"], r["rd_m"]),
            "opex_gap_pp": round(round(((r["rd_m"] + r["sga_m"]) / (r["rd_prior_m"] + r["sga_prior_m"]) - 1) * 100
                                       - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
            "pretax_margin": round(m(r["pti_m"], r["rev_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1)}
    for k, v in want.items():
        assert (p[k] is None and v is None) or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert r["rev_prior_m"] > 0, (p["quarter"], "growth on a year-ago zero needs its encoding first")
    a = p.get("fy_actual")
    if a:
        t = a["one_off_test"]
        ch, be, pti = t["listed_charges_m"], t["listed_benefits_m"], t["pretax_m"]
        assert t["loss"] == (a["eps_gaap"] <= 0) and t["distorted"] == ((ch > pti if ch >= be else be > pti - be) and not t["loss"]), p["quarter"]
        assert t["kept"] == (not t["loss"] and not t["distorted"]), p["quarter"]


def history(as_of, facts):
    """The latest 10-K vintage with its model fields public on AS_OF, extended by the Q4 releases' years until their 10-K."""
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of and "eps_normalized" in v]
    q4 = [p for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")]
    assert vintages, (as_of, "the gate passed with no 10-K vintage holding a GAAP year")
    h = dict(vintages[-1])
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y, t = str(a["fy"]), a["one_off_test"]
            if t["kept"]:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_gaap"]}
                h["check_year"] = a["fy"]
                h["check_pretax_margin"] = round(a["pretax_m"] / a["revenue_m"] * 100, 2)
                h["tax_rate"] = round(a["tax_m"] / a["pretax_m"], 4)
            else:
                assert t["loss"]
                h["eps_excluded"] = {**h["eps_excluded"], y: (f"a GAAP loss, ${a['eps_gaap']:.2f} diluted".replace("$-", "$(")
                                                              .replace(" diluted", ") diluted" if a["eps_gaap"] < 0 else " diluted")
                                                              + f", in the {p['quarter']} release (the 10-K's figures replace it); no "
                                                              "filing publishes a figure excluding one-offs")}
            assert (a["revenue_usd_b"], a["pretax_margin"]) == (round(a["revenue_m"] / 1000, 4), round(a["pretax_m"] / a["revenue_m"] * 100, 2))
            rv = dict(h["revenue_usd_b"]); rv[y] = a["revenue_usd_b"]
            h["revenue_usd_b"] = {k: v for k, v in rv.items() if int(k) > a["fy"] - 10}
            h["product_usd_b"] = {**h["product_usd_b"], y: round(a["product_m"] / 1000, 3)}
            h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
            h["prev_fy_pretax_margin"] = a["pretax_margin"]
            h["prev_fy_sales_growth"] = a["sales_growth"]
            prev = h["groups"]
            o, o_prev = (a["revenue_m"] - a["product_m"]) / 1000, None
            h["groups"] = [["Net product sales", round(a["product_m"] / 1000, 3),
                            round((a["product_m"] / 1000 / prev[0][1] - 1) * 100, 1) if prev[0][1] else None],
                           [prev[1][0], round(o, 3), round((o / prev[1][1] - 1) * 100, 1) if prev[1][1] else None]]
            h["groups_basis"] = f"FY{a['fy']} revenues (net product sales and other revenue, the {p['quarter']} release's lines)"
            h["fy_label"] = f"FY{a['fy'] % 100:02d}"
            h["extended"] += f", FY{y[2:]} from {p['source']} ({p['published']})"
    return h, public, prints


def forward(as_of, facts, h, latest, prints, cur_fy):
    """BASE's revenue input: the latest print's next-quarter guide, else the latest fiscal-year guide in numbers for the current year,
    else the latest quarter's revenue growth as reported. Returns (lo, hi, label, short, period, guide line)."""
    gs = [g for g in facts["guides"] if g["published"] <= as_of]
    nq = (latest["fy"] + (1 if latest["q"] == 4 else 0), latest["q"] % 4 + 1)
    qg = [g for g in gs if g["field"] and g["kind"] == "q" and (g["fy"], g["q"]) == nq and g["published"] >= latest["published"]]
    words = [g for g in gs if not g["field"] and g["fy"] == cur_fy]
    if qg:
        g = qg[-1]
        ago = next(p for p in facts["prints"] if (p["fy"], p["q"]) == (g["fy"] - 1, g["q"]))
        assert ago["published"] <= as_of and g["basis"] == "product_sales"
        base_m = ago["raw"]["ps_m"]
        lo, hi = (round((x * 1000 / base_m - 1) * 100, 1) for x in g["usd_b"])
        label = (f"{g['quarter']} product sales guide ${g['usd_b'][0]:g}-{g['usd_b'][1]:g}B vs {g['quarter'][:2]} {g['fy'] - 1}'s "
                 f"${base_m:,.0f}M ({g['source']})")
        return lo, hi, label, f"{g['quarter'][:2]} sales guide", g["quarter"], (
            f"{g['quarter']}: '{g['quote']}' ({g['source']}, {g['published']}), read against the same quarter a year earlier; "
            "no fiscal-year revenue guide in numbers")
    fg = [g for g in gs if g["field"] and g["kind"] == "fy" and g["fy"] == cur_fy]
    fy_now = f"FY{cur_fy % 100:02d}"
    tail = (f"; later words with no field: '{words[-1]['quote']}' ({words[-1]['source']}: {words[-1]['why']})"
            if words and (not fg or words[-1]["published"] > fg[-1]["published"]) else "")
    if fg:
        g = fg[-1]
        if "growth_pct" in g:
            lo, hi = g["growth_pct"]
            label = f"{fy_now} revenue growth guide {_pr(lo, hi)} ({g['source']})"
        else:
            line = h["product_usd_b"] if g["basis"] == "product_sales" else h["revenue_usd_b"]
            base_b = line[str(cur_fy - 1)]
            lo, hi = (round((x / base_b - 1) * 100, 1) for x in g["usd_b"])
            what = "product sales" if g["basis"] == "product_sales" else "revenue"
            amt = f"${g['usd_b'][0]:g}B" if g["usd_b"][0] == g["usd_b"][1] else f"${g['usd_b'][0]:g}-{g['usd_b'][1]:g}B"
            label = f"{fy_now} {what} guide {amt} vs FY{(cur_fy - 1) % 100:02d}'s ${base_b:.3f}B ({g['source']})"
        return lo, hi, label, f"{fy_now} guide", fy_now, (
            f"{fy_now}: '{g['quote']}' ({g['source']}, {g['published']})" + (f" ({g['note']})" if g.get("note") else "")
            + "; no EPS or margin guide (cost of sales, operating expense and tax outlooks are components, display only)" + tail)
    lo = hi = latest["sales_pct"]
    return lo, hi, (f"no {fy_now} revenue guide in numbers, {latest['quarter']} revenue as reported"), \
        f"{latest['quarter'][:2]} revenue", latest["quarter"], (
            f"{fy_now}: no revenue, EPS or margin guide in numbers (BASE takes {latest['quarter']} revenue growth as reported)" + tail)


def _pr(lo, hi):
    return f"{lo:+g}%" if lo == hi else f"{lo:+g}% to {hi:+g}%"


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    first_day = facts["series_start"]
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not chart.get("events", {}).get("dividends") and not facts["splits"], \
        "a split or distribution needs its encoding first"
    assert min(raw) == first_day
    px = raw                                            # no split or distribution: Yahoo's close is the price as traded
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    assert not [d for d in facts["dividends"] if d["published"] <= as_of], "a dividend needs its encoding first"
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} 10-K is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    # the print before it (the Q3 2021 release is an interim in the sheet, with no revenue figure: n/r on the first dates)
    prev_p = public[i - 1] if i > 0 else None
    prev_seg = (prev_p["sales_pct"], prev_p["quarter"]) if prev_p else (None, "Q3 2021")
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
    lo, hi, fwd_label, fwd_short, fwd_period, guide_text = forward(as_of, facts, h, latest, prints, cur_fy)
    fwd = [lo, hi]

    # ── market statistics, prices truncated at AS_OF, from the history start (the listing rule and the loss rule) ──
    start = max(first_day, f"{h['history_start']}-01-01")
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
    why = (f"{h['fy_label']} 10-K: no 10-K calls the business cyclical, so the kind is DURABLE (label only; the LLY rule)"
           + (f"; its demand is seasonal, not cyclical: '{h['season_quote']}' (the META reading of a season)" if h.get("season_quote") else ""))
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}, \
        (as_of, "a live theme the MRNA 10-Ks were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += f"; of the live disruption themes, {scopes}: none names a vaccine or mRNA medicines maker"
    if "GENAI" in live_k:   # from 2022-11-30: the 10-Ks name AI only as Moderna's own tool (text only)
        why += f"; the {h['fy_label']} 10-K names AI as Moderna's own tool, not a substitute for its products: '{h['ai_quote']}' (text only)"
    if "GLP1" in live_k:    # from 2023-08-08: the 10-Ks name obesity only as a comorbidity of COVID-19 (text only)
        why += "; GLP1's scope names snacks, beverages and devices, and the 10-Ks name obesity only among COVID-19 comorbidities"
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers an mRNA vaccine and medicines maker"
    theme_summary = "no theme in the registry is live for a vaccine maker on this date; none has dated evidence"
    key_tail = ("Respiratory vaccine demand is seasonal, with greater demand in the fall\n"
                "  and winter: one quarter's sales do not make a year.")
    cat3 = f"(3) The {fy_now} outlook — {fwd_label}"
    cat4 = (f"(4) Spending — R&D {latest['rd_pct']:+.1f}% and R&D plus SG&A against revenue {latest['opex_gap_pp']:+.1f}pp in "
            f"{latest['quarter']}: the cost of the pipeline against the sales that fund it")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # a print dated AS_OF: public before that close (every MRNA release is before the open)
        assert "(before the open)" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"])
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    cash = [p for p in public if p["raw"]["cash_b"] is not None][-1]
    debt = [e for e in facts["events"] if e["kind"] == "debt" and e["published"] <= as_of]
    buyb = [e for e in facts["events"] if e["kind"] == "buyback" and e["published"] <= as_of]
    debt_txt = ("; debt: " + "; ".join(f"'{e['quote']}' ({e['source']})" for e in debt)) if debt else "; no debt"
    div_line = f"CONS_DIVIDEND = 0.00   # no dividend: '{h['no_dividend_quote']}' ({h['fy_label']} 10-K)"
    balance_tail = (f", no dividend{debt_txt}; share repurchases" + (" (" + "; ".join(f"'{e['quote']}' ({e['source']})" for e in buyb) + ")"
                                                                        if buyb else "") + " reach BASE through the diluted share count")
    capital_return = ("no dividend; " + (f"{len(buyb)} share repurchase authorizations since the FY2021 results" if buyb else "no buyback")
                      + "; the share count's net change is in BASE")
    ids = [h["source"]] + [p["source"] for p in prints] + ([prev_p["source"]] if prev_p else []) + [cash["source"]] + \
        [g["source"] for g in facts["guides"] if g["published"] <= as_of and g["fy"] >= cur_fy - 1
         and g["published"] >= (prev_p or latest)["published"]] + \
        [e["source"] for e in debt + buyb]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Moderna, Inc. common stock (Nasdaq: MRNA) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/MRNA/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the history start ({window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "other_pct", "rd_pct", "opex_gap_pp", "pretax_margin", "pretax_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r_ = latest["raw"]
    mm = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"     # a loss in parentheses, as the releases print it
    activity = (f"Activity: total revenue {mm(r_['rev_m'])} vs {mm(r_['rev_prior_m'])} (net product sales {mm(r_['ps_m'])} vs "
                f"{mm(r_['ps_prior_m'])}); R&D {mm(r_['rd_m'])} vs {mm(r_['rd_prior_m'])}, SG&A {mm(r_['sga_m'])} vs "
                f"{mm(r_['sga_prior_m'])}; income (loss) before income taxes {mm(r_['pti_m'])} vs {mm(r_['pti_prior_m'])}; "
                "EPS GAAP, diluted")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    g_ = h["prev_fy_sales_growth"]
    franchise = (f"Franchise: {h['fy_label']} revenue " + (f"{g_:+.1f}%" if g_ is not None else "(no prior year in the history)")
                 + f"; {latest['quarter'].split()[0]} revenue {latest['sales_pct']:+.1f}%, pre-tax margin {latest['pretax_margin']:.1f}%")
    R = repr
    norm_note = h["normalization"] + (f"; extended{h['extended']}" if h["extended"] else "")
    head = f'''#!/usr/bin/env python3
"""
MRNA Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Nasdaq: MRNA)  ·  mRNA vaccines and therapeutics
Generated by retro/build_mrna.py from retro/facts/MRNA.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "MRNA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); mRNA medicines signals")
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
REVENUE_HIST  = {R(rev)}   # total revenue, USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin of {h["fy_label"]} (income (loss) before income taxes on total revenue)
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s pre-tax margin, the last year in the EPS history
TAX_RATE      = {h["tax_rate"]}   # the provision on income before income taxes of the last year in the EPS history
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pre-tax margin change"
KIND_TEXT     = "An mRNA vaccine and therapeutics company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (next-quarter guide, else the fiscal-year guide, else the latest quarter)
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
BALANCE_TEXT    = {R(f"Cash, cash equivalents and investments ${cash['raw']['cash_b']:.1f}B ({cash['quarter']} release)" + balance_tail)}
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
    ap.add_argument("--ttm", action="store_true", help="sensitivity: a trailing-twelve-month EPS anchors (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    mrna, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(mrna) == facts["series_start"], (min(mrna), "Yahoo's MRNA series no longer starts where the fact sheet says")
    g = lambda d: gate(d, facts, {k: c for k, c in mrna.items() if k <= d}, a.ttm)
    # 2008-2021: the gate's own ISO-week dates (unchanged); from 2022 the builder's earnings-week dates
    wk = lambda r0, r1: (weekly_dates(r0, r1, spx) if r1 < MODEL_FROM else earnings_weeks(r0, r1, sorted(spx), facts["prints"]))
    if a.gate_md:
        assert not a.ttm, "GATE.md is the rule's, never the sensitivity's"
        secs = [[(d, g(d)) for d in wk(s, e)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    rng = a.check or a.weekly
    dates = list(a.dates)
    if rng:
        r0, r1 = rng
        dates += (wk(r0, min(r1, "2021-12-31")) if r0 < MODEL_FROM else []) + (wk(max(r0, MODEL_FROM), r1) if r1 >= MODEL_FROM else [])
    dates = sorted(set(dates))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    passing, refused = [], {}
    for d in dates:
        why = g(d)
        (refused.__setitem__(d, why) if why else passing.append(d))
    if a.check:
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    raw, spx3 = (load_series(SYMBOL), load_series("^GSPC")) if passing and not a.ttm else (None, None)
    built = 0
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        elif a.ttm:
            print(f"{d}  passes the gate")
        else:
            assert d >= MODEL_FROM, (d, "a date before 2022 passed the gate")
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built"
          + (" (sensitivity: a trailing-twelve-month EPS counted as a year; nothing written)" if a.ttm else ""))


if __name__ == "__main__":
    main()
