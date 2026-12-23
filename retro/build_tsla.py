#!/usr/bin/env python3
"""
TSLA (Tesla Motors, Inc., from 2017-02-01 Tesla, Inc.) retrospective builder: the buildability gate, then the models of the dates that pass
it (retro/README.md, "TSLA").

    python3 retro/build_tsla.py --weekly 2008-01-01 2021-12-31        # 682 refused (2008-01-04 .. 2021-01-22), 49 built (2021-01-29 ..)
    python3 retro/build_tsla.py --gate-md                             # rewrite staging/retrospective/TSLA/GATE.md (every range)
    python3 retro/build_tsla.py --check START END --json              # the dates that pass the gate as JSON
    python3 retro/build_tsla.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
    python3 retro/build_tsla.py --non-gaap --weekly START END         # sensitivity only: the company's non-GAAP EPS counted as a year's EPS
                                                                      # (both write nothing; neither is a rule of method r2)
    python3 retro/build_tsla.py 2021-11-05                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/TSLA/<AS_OF> --no-index

The gate (the MRNA encoding). Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least
one full fiscal year of positive EPS, as the company's own filings public on that date publish it (the listing rule; the loss and gap
rules of F, MU, CRM, CHTR and MRNA; no pre-listing price stands in):
  (1) price: Yahoo's TSLA series starts on 2010-06-29, the first trading day (Nasdaq Global Select Market: TSLA);
  (2) anchor: the latest offering document or 10-K vintage public on the date, extended by a Q4 release's year from the release until the
      10-K that reports it. Interim periods are not years (the CTVA 2017 rule). Every full year to FY2019 is a GAAP loss per share. The
      company's non-GAAP figures are positive for 2013 ($0.78), 2014 ($0.14) and 2019 ($0.03 after the split), but every one removes
      stock-based compensation, a recurring cost (to 2014 also the lease accounting of the Model S), so it is not a figure without one-offs
      only (the AVGO, PFE, V, NFLX and MRNA rule), and it anchors nothing.
The Q4 2020 update (2021-01-27, after the close, public from 2021-01-28) is the first filing with a positive full year (FY2020 $0.64
diluted), so the first weekly date that passes is 2021-01-29.

The model (method r2, the short-history path). For each date that passes the gate:
  1. the latest 10-K vintage public on AS_OF, extended by the Q4 update's year until the 10-K, and the prints that guide a year after it;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, on the AS_OF share basis: Yahoo's split-adjusted series times
     the splits after AS_OF (retro_tool.split_factor), so the close is the price as traded; a split on or before AS_OF that the fact sheet
     does not encode stops the build (the SHW, HON and NFLX rule). The P/E window runs from the first year with income (2020-01-01);
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/tsla_engine.py.tmpl).
EPS is GAAP diluted EPS. Tesla guides no EPS, revenue or margin in numbers (a multi-year average growth of deliveries, words on the margin,
capital spending), so the last full year's EPS stands and BASE is the latest quarter's revenue growth plus the net buyback (none: one
share count). No dividend. Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings update, where
it is the first trading day after its 'published' date (dates the gate refuses in 2008-2020 are each ISO week's last trading day).

(2022-2026) python3 retro/build_tsla.py --weekly 2022-01-03 2026-12-18    # 259 built, none refused
The three-for-one split effective 2022-08-25 is the second `splits` record: from that day on_basis() puts every per-share fact published before it
on the new basis (the NFLX pattern). A Q4 update's year joins the history until its 10-K. FY2023's tax benefit is tested against net income, where
it is booked (`net_m`). GENAI (from 2022-11-30) is read on the 10-Ks' words: autonomy is Tesla's own product, so it joins EV on the watch list
(label only, no factor); GLP1 (from 2023-08-08) names no maker of vehicles.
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

FACTS = os.path.join(HERE, "facts", "TSLA.json")
ENGINE = os.path.join(HERE, "templates", "tsla_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "TSLA")
SYMBOL = "TSLA"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-03", "2026-12-18")]
MODEL_FROM = "2021-01-01"   # from here the weekly dates are the builder's (the earnings-week rule); no earlier date can pass
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"deliveries": (20, 35, 50, 753), "auto_gm": (-3790, -1860, 60, 1910), "revenue": (-41, 15, 71, 387),
                     "opex_gap": (114, 48, -19, -365), "op_margin": (-2840, -1190, 460, 9240)}
RULE_T_KEYS = {"deliveries": (1, False), "auto_gm": (10, False), "revenue": (1, False), "opex_gap": (1, True), "op_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "deliveries_pct", "auto_gm",
              "auto_gm_bp", "opex_gap_pp", "op_margin", "op_margin_bp", "asp_quote", "revenue_quote", "next_print", "prior_quarter", "fy_actual",
              "asp_text", "non_gaap_text", "cash_label", "quarter_note"}


def trading_days(symbol):
    """{date: close as traded}."""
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


def company_on(as_of, facts):
    names = [n for n in facts["company_names"] if n["published"] <= as_of]
    return names[-1]["name"] if names else "Tesla Motors, Inc."


def latest(as_of, facts):
    """The latest vintage public on AS_OF and its periods, extended by the Q4 releases' years until the 10-K that reports them."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None, {}, []
    v = vs[-1]                       # in publication order (two amendments share a day: the later one)
    q4 = [a for a in facts["q4_actuals"] if a["published"] <= as_of and str(a["fy"]) not in v["periods"]]
    return v, {**v["periods"], **{str(a["fy"]): a["period"] for a in q4}}, q4


def ttm(as_of, facts, years, v):
    """The sensitivity's trailing-twelve-month EPS: the last full year plus the latest public interim of the next year less its
    year-ago period, on the interim's share basis (an approximation, never a rule)."""
    last = max(years, key=int)
    ins = [i for i in facts["interims"] if i["published"] <= as_of and i["fy"] == int(last) + 1]
    e = years[last]["eps_diluted"]
    if not ins or e is None:
        return e, last, None
    i = max(ins, key=lambda i: i["published"])
    k = math.prod(s["ratio"] for s in facts["splits"] if v["published"] < s["effective"] <= i["published"])
    return round(e / k + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2), last, i


def gate(as_of, facts, tsla, reading=None):
    """The reasons a date cannot be built (empty: it passes the gate). reading='ttm' or 'non-gaap' are the sensitivities, never the rule."""
    why = []
    if as_of not in tsla:
        why.append(f"no TSLA close on {as_of}: Yahoo's TSLA series starts on {facts['series_start']}, the first trading day of the common stock"
                   if as_of >= facts["series_start"] else f"no TSLA close on {as_of}: no share of the company traded publicly yet")
    v, periods, q4 = latest(as_of, facts)
    if v is None:
        # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no offering document or 10-K of the company is public on {as_of}"]
    years = {k: p for k, p in periods.items() if p["months"] == 12}
    kept = {k: p["eps_diluted"] for k, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0}
    if reading == "ttm" and not kept:
        t, last, i = ttm(as_of, facts, years, v)
        if t is not None and t > 0:
            kept = {f"TTM to Q{i['q']} {i['fy']}": t}
    if reading == "non-gaap" and not kept:
        kept = {a["fy"]: a["period"]["eps_non_gaap"] for a in facts["q4_actuals"] if a["published"] <= as_of and (a["period"]["eps_non_gaap"] or 0) > 0}
    if not kept:
        doc = f"{v['fy_label']} 10-K" if v["kind"] == "10-K" else v["fy_label"]
        src = f"the {doc} ({v['source']}, {v['published']})" + "".join(
            f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
        part = ", ".join(f"{k} {_eps_txt(p['eps_diluted'])}" for k, p in sorted(periods.items()) if p["months"] != 12)
        last_fy = max(int(k) for k in years)
        ins = [i for i in facts["interims"] if i["published"] <= as_of and i["fy"] > last_fy]
        interim = ""
        if ins:
            i = max(ins, key=lambda i: i["published"])
            interim = (f"; latest interim, not a year: {i['months']} months of {i['fy']} {i['ytd_eps_diluted']:+.2f} diluted "
                       f"({i['source']}, {i['published']})")
        why.append(f"no full year of positive EPS of {company_on(as_of, facts)} in {src}: years "
                   + ", ".join(f"{k} {_eps_txt(p['eps_diluted'])}" for k, p in sorted(years.items()))
                   + (f"; not years: {part}" if part else "") + interim)
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# TSLA: the buildability gate\n\nGenerated by `retro/build_tsla.py --gate-md` (retro/README.md, \"TSLA\"). "
                 "Each weekly date and the reason method r2 cannot build it, or that it passes the gate (its model is in this "
                 "folder). 2008-2020 take each ISO week's last trading day; from 2021 the dates are the builder's (in an earnings week, the "
                 "first trading day after the update's publication date).\n\n```\n")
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
    g = lambda x, z: round((z / x - 1) * 100, 2)
    for y, e in facts["rule_t_years"]["pairs"].items():
        c, p = e["current"], e["prior"]
        gm = lambda r: (r["auto_m"] - r["auto_cost_m"]) / r["auto_m"]
        want = {"revenue": g(p["revenue_m"], c["revenue_m"]), "auto_gm": round((gm(c) - gm(p)) * 1e4, 1),
                "opex_gap": round(g(p["opex_m"], c["opex_m"]) - g(p["revenue_m"], c["revenue_m"]), 2),
                "op_margin": round((c["op_m"] / c["revenue_m"] - p["op_m"] / p["revenue_m"]) * 1e4, 1)}
        for k, v in want.items():
            assert abs(facts["rule_t"][k]["values"][y] - v) < 0.051, (k, y, v)
    u = {int(y): e["units"] for y, e in facts["rule_t_years"]["deliveries"].items()}
    for y in range(min(u) + 1, max(u) + 1):
        assert abs(facts["rule_t"]["deliveries"]["values"][str(y)] - g(u[y - 1], u[y])) < 0.051, y


def derived(r):
    """A print's growth rates and margins from its raw published figures."""
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    gm = lambda k: (r[f"auto{k}_m"] - r[f"auto_cost{k}_m"]) / r[f"auto{k}_m"] * 100
    om = lambda k: r[f"op{k}_m"] / r[f"rev{k}_m"] * 100
    return {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "deliveries_pct": pct(r["deliveries_prior"], r["deliveries"]),
            "auto_gm": round(gm(""), 2), "auto_gm_bp": round((gm("") - gm("_prior")) * 100, 1),
            "opex_gap_pp": round(round((r["opex_m"] / r["opex_prior_m"] - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
            "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1)}


def check_print(p):
    """A print's rates must match its raw figures; a year it adds must have passed the one-off tests of method r2."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    for k, v in derived(p["raw"]).items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        t = a["one_off_test"]
        ch, be, pti = t["listed_charges_m"], t["listed_benefits_m"], t.get("net_m", t["pretax_m"])     # method r2's test is on net income
        assert t["loss"] == (a["eps_gaap"] <= 0) and t["distorted"] == ((ch > pti if ch >= be else be > pti - be) and not t["loss"]), p["quarter"]
        assert t["kept"] and not t["loss"] and not t["distorted"], (p["quarter"], "a loss or distorted latest year needs its encoding (the MRNA pattern)")


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis (the NFLX helper): a split after the five-for-one one, effective on or
    before AS_OF, divides the per-share values the filings published before it and multiplies their share counts. A figure's basis is its filing's
    date; every history year of a vintage is on that 10-K's own basis (the generator checks it). Without such a split the sheet is returned as is."""
    splits = [s for s in facts["splits"] if "2020-08-31" < s["effective"] <= as_of and s["published"] <= as_of]
    if not splits:
        return facts
    f = {**facts, "history_vintages": [dict(v) for v in facts["history_vintages"]],      # what changes below is replaced, never changed in place
         "prints": [{**p, **({"fy_actual": dict(p["fy_actual"])} if p.get("fy_actual") else {})} for p in facts["prints"]]}
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    for v in f["history_vintages"]:
        r = k(v["published"])
        if r != 1 and "words" in v and v["eps_normalized"]:
            v["eps_normalized"] = {y: round(x / r, 4) for y, x in v["eps_normalized"].items()}
            v["diluted_shares_m"] = {y: x * r for y, x in v["diluted_shares_m"].items()}
            v["normalization"] += "".join(f"; per share \u00f7{s['ratio']} for the {s['label']} split effective {s['effective']} ({s['source']})"
                                          for s in splits if v["published"] < s["effective"])
    for p in f["prints"]:
        r = k(p["published"])
        if r != 1:
            p["raw"] = {**p["raw"], **{x: round(p["raw"][x] / r, 4) for x in ("eps_q", "eps_q_prior", "eps_non_gaap")}, "dil_sh_m": p["raw"]["dil_sh_m"] * r}
            if p.get("fy_actual"):
                a = p["fy_actual"]
                a["eps_gaap"], a["diluted_shares_m"] = round(a["eps_gaap"] / r, 4), a["diluted_shares_m"] * r
    return f


def history(as_of, facts):
    """The latest 10-K vintage with its model fields public on AS_OF, extended by a Q4 update's year until its 10-K."""
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of and "words" in v]
    assert vintages, (as_of, "the gate passed with no 10-K vintage that has its model fields")
    h = dict(vintages[-1])
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    reported = max(int(k) for k in h["periods"])
    prints = [p for p in public if p["fy"] + (1 if p["q"] == 4 else 0) > reported]
    h["extended"], h["words_label"], h["words_source"] = "", h["fy_label"], h["source"]
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > reported:                  # the 10-K vintage, once out, wins; a year older than the vintage's stays out
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            h["eps_normalized"] = keep({**h["eps_normalized"], y: a["eps_gaap"]})
            h["revenue_usd_b"] = keep({**h["revenue_usd_b"], y: round(a["revenue_m"] / 1000, 3)})
            h["diluted_shares_m"] = keep({**h["diluted_shares_m"], y: float(a["diluted_shares_m"])})
            h["check_pretax_margin"] = round(a["pretax_m"] / a["revenue_m"] * 100, 2)
            h["tax_rate"] = round(a["tax_m"] / a["pretax_m"], 4)
            h["prev_fy_op_margin"] = round(a["op_m"] / a["revenue_m"] * 100, 2)
            h["prev_fy_sales_growth"] = round(round((a["revenue_m"] / a["revenue_prior_m"] - 1) * 100, 2), 1)
            h["groups"] = [[n, round(v / 1000, 3), round(round((v / v0 - 1) * 100, 2), 1)] for n, v, v0 in a["groups_m"]]
            h["groups_basis"] = f"FY{y} revenues (the {p['quarter']} update's lines)"
            h["fy_label"] = f"FY{y}"
            if len(h["eps_normalized"]) == 1:
                h["normalization"] = f"GAAP diluted EPS of FY{y}, the first year with income; the years before it are losses per share (a loss has no P/E)"
            else:
                h["normalization"] += f"; FY{y} is GAAP too" + (f": {a['normalization_note']}" if a.get("normalization_note") else "")
            h["extended"] += f", FY{y} from {p['source']} ({p['published']})"
    return h, public, prints


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("dividends") and not [d for d in facts["dividends"] if d["published"] <= as_of], "a dividend needs its encoding first"
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
             for v in chart.get("events", {}).get("splits", {}).values()}
    encoded = {s["effective"] for s in facts["splits"] if s["published"] <= as_of}
    if {d for d in yahoo if d <= as_of} - encoded:
        sys.exit(f"{as_of}: a split effective on or before AS_OF is not encoded (prints and history on the AS_OF share basis); encode it first")
    facts = on_basis(facts, as_of)
    first_day = facts["series_start"]
    assert min(raw) == first_day
    fx = retro_tool.split_factor(chart, as_of)          # the splits after AS_OF: every price on the AS_OF share basis
    px = {d: tuple(x * fx for x in v) for d, v in raw.items() if d <= as_of}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} 10-K is in the fact sheet for this date")
    latest_p = prints[-1]
    i = public.index(latest_p)
    if i > 0:
        prev_seg, prev_src = (public[i - 1]["sales_pct"], public[i - 1]["quarter"]), public[i - 1]["source"]
    else:
        pq = latest_p["prior_quarter"]
        prev_seg, prev_src = (pq["sales_pct"], pq["quarter"]), pq["source"]
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(eps_hist) + 1
    last_fy = cur_fy - 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest_p["q"]
    next_q = f"Q{nq % 4 + 1} {latest_p['fy'] + (1 if nq == 4 else 0)}"
    q_ = latest_p["quarter"]

    # ── current-FY EPS: no EPS guide in any filing, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands"
    # ── BASE's revenue input: no revenue guide in numbers (every outlook statement is field: false), so the latest quarter's growth ──
    gs = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    assert not [g for g in gs if g["field"]], "a guide in numbers needs its encoding first (the MRNA forward())"
    fwd = [latest_p["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = f"no {fy_now} revenue guide in numbers, {q_} revenue as reported", f"{q_[:2]} revenue", q_
    last_g = lambda k: ([g for g in gs if g["about"] == k] or [None])[-1]
    g_del, g_mar, g_cap = last_g("deliveries"), last_g("margin"), last_g("capex")
    guide_text = (f"{fy_now}: no revenue, EPS or margin guide in numbers (BASE takes {q_} revenue growth as reported). Outlook: '{g_del['quote']}' "
                  f"({g_del['source']}, {g_del['published']}: {g_del['why']}); '{g_mar['quote']}' ({g_mar['source']}: {g_mar['why']})"
                  + (f"; '{g_cap['quote']}' ({g_cap['source']}: {g_cap['why']})" if g_cap else ""))

    # ── market statistics, prices truncated at AS_OF, from the first year with income (the listing rule and the loss rule) ──
    start = max(first_day, f"{min(eps_hist)}-01-01")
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
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day"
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

    # ── durability and themes, from the latest 10-K's own words ──
    w, wl, ws = h["words"], h["words_label"], h["words_source"]
    why = (f"{wl} 10-K: '{w['business']}' It says '{w['industry']}': the industry's cycle; the 10-K does not call the company's own earnings cyclical, so the "
           "kind is DURABLE (label only)")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    genai, glp1 = "GENAI" in live_k, "GLP1" in live_k
    assert set(live_k) - {"GENAI", "GLP1"} == {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"}, \
        (as_of, "a live theme the Tesla 10-Ks were not read for", live_k)
    why += ("; EV is live and scoped to '" + dict((k, sc) for _, k, sc in live)["EV"] + "': Tesla sells the battery-electric vehicles, so it is on the side that displaces, and EV "
            "stays on the watch list, never the disrupted franchise")
    why += ("; ENERGY_TRANSITION is scoped to reserves and refining, which Tesla does not own (it sells solar and storage)")
    why += (f"; CRYPTO is scoped to payments networks, banks and exchanges: the {wl} 10-K holds {w.get('crypto_what', 'bitcoin')} as a treasury asset ('{w['crypto']}'), which is "
            "not a payments business at risk (text only)" if "crypto" in w else
            f"; CRYPTO is scoped to payments networks, banks and exchanges, and the {wl} 10-K names no digital asset")
    why += "; OFFSHORE, CLOUD, ECOMMERCE" + (", STREAMING and GLP1" if glp1 else " and STREAMING") + " name no maker of vehicles"
    if genai:
        why += (f"; GENAI is scoped to software, services, information and mobility: autonomous driving is Tesla's own development ('{w['ai']}'), so it is on the side that would "
                "displace, and GENAI stays on the watch list")
    val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
    stage = "beneficiary"
    watch = [{"theme": "EV", "status": "live; Tesla on the displacing side",
              "reason": (f"Live: battery-electric vehicles displace combustion powertrains, and they are Tesla's product. The {wl} 10-K names the condition ('{w['ev_demand']}') "
                         f"and the rivals ('{w['ev_rivals']}'). The stock trades at {close / eps_now:.0f}x {fy_e_s}, {val_word} within its own window. "
                         "Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence shows the market pricing rivals' electric vehicles as a substitute for Tesla's.")}]
    if genai:
        watch.append({"theme": "GENAI", "status": "live; Tesla on the displacing side (autonomy)",
                      "reason": (f"Live: autonomous AI could replace driven vehicles in mobility. The {wl} 10-K has it as Tesla's own product line ('{w['ai']}') and says others "
                                 f"have entered or plan to enter the electric vehicle market '{w['ai_rivals']}'. No factor: label only. Re-file as DISRUPTION_EXPOSED (GENAI) only if "
                                 "dated evidence shows the market pricing rivals' autonomy as a substitute for Tesla's vehicles.")})
    factors = [("EV adoption: battery-electric vehicles are Tesla's own product", 0.2, 0.10),
               (f"EV rivals ({wl} 10-K): established and new manufacturers enter the same market", -0.2, 0.10)]
    sig_name, trigger = "EV shift: adoption less new rivals", "Rivals' electric vehicles take the growth"
    theme_summary = "EV is live with Tesla on the displacing side; no dated evidence prices it as a threat to Tesla"
    after = [e for e in facts["deliveries"] if e["published"] <= as_of and (e["fy"], e["q"]) > (latest_p["fy"], latest_p["q"])]
    d_txt = ""
    if after:       # the quarter's early count, before its update: display only, the signals keep the latest update's quarter
        e = after[-1]
        d_txt = (f"; since the update: {e['quarter']} deliveries {e['deliveries']:,}, production {e['production']:,} ({e['source']}, {e['published']}; {e['note']}; "
                 "display only until the update)")
    key_tail = ("Deliveries move with plant ramps\n  and model changeovers: one quarter's count is not a trend.")
    r_ = latest_p["raw"]
    cat3 = f"(3) The {fy_now} outlook — '{g_del['quote']}' ({g_del['source']})"
    cat4 = (f"(4) Regulatory credits — ${r_['credits_m']:,.0f}M of {q_} automotive revenue (${r_['credits_prior_m']:,.0f}M a year earlier), inside the "
            "automotive gross margin as published")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    assert not [p for p in prints if p["published"] == as_of], (as_of, "a print dated AS_OF needs its tag first")

    company = company_on(as_of, facts)
    n_sh = sorted(int(y) for y in h["diluted_shares_m"])
    sh_txt = "one count in the history: no term" if len(n_sh) == 1 else f"their net change over FY{n_sh[0] % 100:02d}-FY{n_sh[-1] % 100:02d}"
    balance = (f"{latest_p.get('cash_label', 'Cash and cash equivalents')} ${r_['cash_m'] / 1000:.1f}B ({q_} update)" + (f"; digital assets ({wl} 10-K): '{w['crypto']}'" if "crypto" in w else "")
               + f", no dividend; share issues and awards reach BASE only through the diluted share count ({sh_txt})")
    div_line = f"CONS_DIVIDEND = 0.00   # no dividend: '{h['no_dividend_quote']}' ({wl} 10-K)"
    ids = [h["source"]] + [p["source"] for p in prints] + [prev_src, ws] + [g["source"] for g in (g_del, g_mar, g_cap) if g] + [e["source"] for e in after[-1:]] + \
        [s["source"] for s in facts["splits"] if s["published"] <= as_of and s["effective"] > window[0]]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    split_txt = "".join(f"; prices before {s['effective']} on the {s['label']} split's basis ({s['source']})" for s in facts["splits"]
                        if s["published"] <= as_of and window[0] < s["effective"] <= as_of)
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Tesla, Inc. common stock (Nasdaq: TSLA) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/TSLA/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the first year with income ({window[0]}){split_txt}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest_p[k] for k in ("quarter", "release", "sales_b", "sales_pct", "deliveries_pct", "auto_gm", "auto_gm_bp", "opex_gap_pp", "op_margin", "op_margin_bp")}
    LATEST["eps_q"], LATEST["eps_q_prior"] = r_["eps_q"], r_["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    asp = latest_p.get("asp_text") or f"the vehicle average selling price '{latest_p['asp_quote']}'"
    activity = (f"Activity: {r_['deliveries']:,} vehicles delivered vs {r_['deliveries_prior']:,}, {r_['production']:,} produced; {asp}; automotive revenue "
                f"${r_['auto_m']:,.0f}M vs ${r_['auto_prior_m']:,.0f}M (regulatory credits ${r_['credits_m']:,.0f}M vs ${r_['credits_prior_m']:,.0f}M), energy "
                f"${r_['energy_m']:,.0f}M vs ${r_['energy_prior_m']:,.0f}M, services and other ${r_['services_m']:,.0f}M vs ${r_['services_prior_m']:,.0f}M; operating income "
                f"${r_['op_m']:,.0f}M vs ${r_['op_prior_m']:,.0f}M; EPS GAAP, diluted (the company's non-GAAP ${r_['eps_non_gaap']:.2f} {latest_p.get('non_gaap_text', 'adds back stock-based compensation')}, "
                f"display only)" + (f"; {latest_p['quarter_note']}" if latest_p.get("quarter_note") else "") + d_txt)
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    franchise = (f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%; {q_.split()[0]} deliveries {latest_p['deliveries_pct']:+.1f}%, automotive gross margin "
                 f"{latest_p['auto_gm']:.1f}%")
    R = repr
    norm_note = h["normalization"] + (f"; extended{h['extended']}" if h["extended"] else "")
    head = f'''#!/usr/bin/env python3
"""
TSLA Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Nasdaq: TSLA)  ·  electric vehicles, energy generation and storage
Generated by retro/build_tsla.py from retro/facts/TSLA.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "TSLA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); electric vehicle signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the AS_OF share basis) ───────
CURRENT_PRICE   = {close:.2f}   # USD, Nasdaq close {as_of}, as traded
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
REVENUE_HIST  = {R(rev)}   # total revenues, USD bn, from the first year with income
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # weighted average diluted shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin of {h["fy_label"]} (income from operations on total revenues)
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # {h["fy_label"]}'s pre-tax margin
TAX_RATE      = {h["tax_rate"]}   # the provision on income before income taxes of {h["fy_label"]}
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "An electric vehicle maker"

# ── FACTS: latest print ({latest_p["source"]}, published {latest_p["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (no revenue guide in numbers: the latest quarter)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(f"{fwd_label}, applied to the year")}
SHARES_DIL_B    = {round(r_["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({q_})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest_p["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(balance)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = "no dividend and no buyback"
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
    return tag, q_, stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ttm", action="store_true", help="sensitivity: a trailing-twelve-month EPS anchors (writes nothing)")
    ap.add_argument("--non-gaap", action="store_true", help="sensitivity: the company's non-GAAP EPS anchors (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    reading = "ttm" if a.ttm else "non-gaap" if a.non_gaap else None
    tsla, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(tsla) == facts["series_start"], (min(tsla), "Yahoo's TSLA series no longer starts where the fact sheet says")
    g = lambda d: gate(d, facts, {k: c for k, c in tsla.items() if k <= d}, reading)
    # 2008-2020: the gate's own ISO-week dates; from 2021 the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, "2020-12-31"), spx) if r0 < MODEL_FROM else [])
                          + (earnings_weeks(max(r0, MODEL_FROM), r1, sorted(spx), facts["prints"]) if r1 >= MODEL_FROM else []))
    if a.gate_md:
        assert not reading, "GATE.md is the rule's, never the sensitivity's"
        secs = [[(d, g(d)) for d in wk(s, e)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    rng = a.check or a.weekly
    dates = list(a.dates)
    if rng:
        r0, r1 = rng
        dates += wk(r0, r1)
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
    raw, spx3 = (load_series(SYMBOL), load_series("^GSPC")) if passing and not reading else (None, None)
    built = 0
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        elif reading:
            print(f"{d}  passes the gate")
        else:
            assert d >= MODEL_FROM, (d, "a date before 2021 passed the gate")
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built"
          + (f" (sensitivity: {reading}; nothing written)" if reading else ""))


if __name__ == "__main__":
    main()
