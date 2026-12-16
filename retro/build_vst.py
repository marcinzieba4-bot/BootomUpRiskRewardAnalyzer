#!/usr/bin/env python3
"""
VST (Vistra Energy Corp.; Vistra Corp. from 2020-07-02) retrospective builder: the buildability gate, then the models of the dates that
pass it (retro/README.md, "VST", "VST 2020-2023", "VST 2024-2026").

    python3 retro/build_vst.py --weekly 2008-01-01 2019-12-31        # every date refused, with its reason; nothing written
    python3 retro/build_vst.py --weekly 2020-01-01 2023-12-31        # 8 refused (2020-01-03 .. 2020-02-21), 201 built (2020-02-28 ..)
    python3 retro/build_vst.py --weekly 2024-01-01 2026-12-11        # every date built (retro/README.md, "VST 2024-2026")
    python3 retro/build_vst.py --gate-md                             # rewrite staging/retrospective/VST/GATE.md (every range)
    python3 retro/build_vst.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's VST gate test)
    python3 retro/build_vst.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
                                                                     # (writes nothing; not a rule of method r2)
    python3 retro/build_vst.py 2020-03-06                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/VST/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB and META; the loss and gap rules of F, MU, CRM and CHTR; a predecessor's history or a pre-listing price is never
substituted: KMI, CTVA, LYB, TRGP, PYPL, META, MRNA, DOW):
  (1) price: Yahoo's VST series is Vistra Energy's common stock from 2016-10-05, quoted on the OTCQX U.S. market as VSTE to 2017-05-09
      and listed on the NYSE as VST from 2017-05-10; the OTCQX quotation is the stock's own trading as traded (the LYB Pink Sheets and
      CHTR OTC reading), so a date has a close from 2016-10-05 (the filings date the first OTCQX trade October 4, 2016; Yahoo's series
      has no close that day). No share of the issuer traded before, and the Predecessor (TCEH, the Energy Future Holdings debtors that
      emerged on 2016-10-03 as Vistra Energy's subsidiaries) had no common shares;
  (2) anchor: the latest offering document or 10-K vintage public on the date, extended by a Q4 release's year from the release until
      the 10-K that reports it (the CHTR q4_actuals encoding); a period counts as a year only if it is twelve months of Vistra Energy's
      own shares (the CTVA 2017 and CHTR 2009 rule: the Successor's period from 2016-10-03 to 2016-12-31 and the 10-Qs' year-to-date
      periods are not years; the Predecessor's periods are another issuer's, with no per-share figure), and only a positive per-share
      figure the filing publishes as the company's own EPS can anchor a P/E (pro forma figures are never used: the CTVA, CHTR, FANG and
      MRNA rule). Every full year any filing to 2019-12-31 reports is a loss per share: 2017 $(0.59), 2018 $(0.11) (GAAP; Vistra Energy
      publishes no per-share figure excluding one-offs, and the Q4 2018 release's Ongoing Operations net income is a loss too), so no
      weekly date of 2008-2019 passes the gate.
The FY2019 10-K (accepted 2020-02-28 09:15 ET, before the open, the morning of the Q4 2019 release) is the first filing with a positive
full year (FY2019 $1.86 diluted), so the first weekly date that passes is 2020-02-28 (the Friday of the release: the week's last
trading day, both public before the open); 2020-01-03 .. 2020-02-21 stay refused on the FY2018 10-K.

The model (method r2, the LYB, MRNA and DOW new-listing code path; retro/README.md, "VST 2020-2023"). For each date that passes the gate:
  1. the latest 10-K vintage public on AS_OF (FY2019-FY2022, each filed the morning of its Q4 release; FY2023-FY2025 the evening of
     it, so dated the next trading day), the prints public on AS_OF that guide a year after it (each release with its 10-Q or 10-K,
     which print the EPS and diluted shares the releases do not; Q1 2021 the 10-Q alone, as no earnings release was filed; from 2024
     the 10-Q or 10-K comes after the close, and its figures count from its own date: before it the quarter's EPS is n/r and the
     diluted shares are the latest public ones);
  2. every market statistic from Yahoo's daily prices truncated at AS_OF (no split: the close is the price as traded); the P/E window
     runs from the history start (2019-01-01; the listing is 2016-10-05, and the Successor's 2016 period and the 2017-2018 losses come
     before the history), up to ten years, and an excluded year's own days leave it;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/vst_engine.py.tmpl).
EPS is GAAP diluted EPS (Vistra publishes no per-share figure excluding one-offs; its non-GAAP measures are Adjusted EBITDA, Net Income
from Ongoing Operations, which leaves out the Asset Closure segment's own results, and free cash flow): FY19 $1.86 and FY20 $1.30 are kept
by the one-off tests; FY2021 $(2.69) and FY2022 $(3.26) are losses, each excluded as the latest year and then a gap (the MU, NEM and DOW
loss rule). Current-FY EPS: every guidance release reconciles the year's Ongoing Operations Adjusted EBITDA range to a consolidated net
income range, read as a GAAP earnings guide (the KMI, TRGP, VMC and OKE rule): the midpoint less four times the latest print's quarterly
cumulative preferred dividends (the TRGP 2018-2021 rule), over that print's diluted shares; a guide whose midpoint is a loss gives no P/E,
so the last full year's EPS stands (the LLY 2008 and TRGP rule), as it does where no guide for the year is public. No revenue or margin
guide in numbers, so BASE is the latest quarter's operating revenue growth plus the net buyback and there is no guided margin step. The
dividend is the latest declared quarterly rate. Weekly dates: one per ISO week, the week's last trading day, except in a week with an
earnings release, where it is the first trading day after its 'published' date (2008-2019: the gate's ISO-week dates, unchanged).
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

FACTS = os.path.join(HERE, "facts", "VST.json")
ENGINE = os.path.join(HERE, "templates", "vst_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "VST")
SYMBOL = "VST"
ISSUER = "Vistra Energy Corp."
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2019-12-31"),
               ("2020-01-01", "2023-12-31"), ("2024-01-01", "2026-12-11")]
MODEL_FROM = "2020-01-01"   # from here the weekly dates are the builder's (the earnings-week rule)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"retail": (-11, -4, 2, 8), "generation": (-93, 31, 155, 279), "revenue": (10, 29, 49, 68),
                     "op_margin": (-320, 170, 660, 1150), "pretax_margin": (-1430, -570, 280, 1140)}
RULE_T_KEYS = {"retail": (1, False), "generation": (1, False), "revenue": (1, False), "op_margin": (10, False),
               "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "filing_source", "release", "release_time", "raw", "sales_b", "sales_pct",
              "retail_pct", "gen_pct", "op_margin", "op_margin_bp", "pretax_margin", "pretax_margin_bp", "figures_note", "next_print"}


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


def ttm(as_of, facts, own):
    """The sensitivity's trailing-twelve-month EPS (per-share figures on different share counts summed: an approximation, never a
    rule): the last full year plus the latest public interim of the next year less its year-ago period; with no full year, the
    Successor's 2016 period plus a nine-month interim of 2017 (three months and nine: October 2016 to September 2017)."""
    years = {k: p for k, p in own.items() if p["months"] == 12 and p["eps_diluted"] is not None}
    ins = [i for i in facts.get("interims", []) if i["published"] <= as_of]
    if years:
        last = max(years, key=int)
        nxt = [i for i in ins if i["fy"] == int(last) + 1]
        if not nxt:
            return years[last]["eps_diluted"], last, None
        i = max(nxt, key=lambda i: i["published"])
        return round(years[last]["eps_diluted"] + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2), last, i
    stub = [p for p in own.values() if p["months"] < 12 and p["eps_diluted"] is not None]
    nxt = [i for i in ins if stub and i["fy"] == int(stub[0]["end"][:4]) + 1 and stub[0]["months"] + i["months"] == 12]
    if stub and nxt:
        i = max(nxt, key=lambda i: i["published"])
        return round(stub[0]["eps_diluted"] + i["ytd_eps_diluted"], 2), None, i
    return None, None, None


def gate(as_of, facts, px, ttm_reading=False):
    """The reasons a date cannot be built (empty: it passes the gate). ttm_reading=True is the sensitivity, never the rule."""
    why = []
    if as_of not in px:
        why.append(f"no VST close on {as_of}: Yahoo's VST series starts on {facts['series_start']}, the first trading day of "
                   "Vistra Energy's common stock (OTCQX U.S.: VSTE); no share of it traded before, and the Predecessor had no common shares")
    v, periods, q4 = latest(as_of, facts)
    if v is None:
        # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no offering document or 10-K of Vistra Energy is public on {as_of}"]
    own = {k: p for k, p in periods.items() if p["issuer"] == ISSUER}
    years = {k: p for k, p in own.items() if p["months"] == 12}
    kept = {k: p["eps_diluted"] for k, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0}
    if ttm_reading and not kept:
        t, last, i = ttm(as_of, facts, own)
        if t is not None and t > 0:
            kept = {f"TTM to Q{i['q']} {i['fy']}" if i else f"TTM {last}": t}
    if not kept:
        doc = f"{v['fy_label']} 10-K" if v["kind"] == "10-K" else v["fy_label"]
        src = f"the {doc} ({v['source']}, {v['published']})" + "".join(
            f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
        yrs = ", ".join(f"{k} {_eps_txt(p['eps_diluted'])}" for k, p in sorted(years.items())) or "none"
        part = ", ".join(f"{p.get('label', k)[2:]} ({p['months']} months) {_eps_txt(p['eps_diluted'])}" for k, p in sorted(own.items())
                         if p["months"] != 12)
        pred = sorted(p.get("label", k)[2:] for k, p in periods.items() if p["issuer"] != ISSUER)
        last_fy = max([int(p["end"][:4]) for p in own.values()] or [0])
        ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] > last_fy]
        if ins:
            i = max(ins, key=lambda i: i["published"])
            interim = (f"; latest interim, not a year: {i['months']} months of {i['fy']} {i['ytd_eps_diluted']:+.2f} diluted "
                       f"({i['source']}, {i['published']})")
        else:
            interim = ""
        why.append(f"no full year of positive EPS of Vistra Energy's own shares in {src}: years {yrs}"
                   + (f"; not a year: the Successor's {part}" if part else "")
                   + (f"; the Predecessor's periods ({', '.join(pred)}: TCEH, no common shares) are another issuer's, never substituted"
                      if pred else "") + interim)
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# VST: the buildability gate\n\nGenerated by `retro/build_vst.py --gate-md` (retro/README.md, \"VST\" and \"VST "
                 "2020-2023\"). Each weekly date and the reason method r2 cannot build it, or that it passes the gate (its model is in "
                 "this folder). 2008-2019 take each ISO week's last trading day; from 2020 the dates are the builder's (in an earnings "
                 "week, the first trading day after the release).\n\n```\n")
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
    st, sg = facts["rule_t_years"]["statements"], facts["rule_t_years"]["segments"]
    g = lambda a, b: round((b / a - 1) * 100, 2)
    om = lambda y: st[y]["oi_m"] / st[y]["revenue_m"] * 100
    pm = lambda y: st[y]["pretax_m"] / st[y]["revenue_m"] * 100
    want = {"revenue": {y: g(st[str(int(y) - 1)]["revenue_m"], st[y]["revenue_m"]) for y in ("2018", "2019")},
            "op_margin": {y: round((om(y) - om(str(int(y) - 1))) * 100, 1) for y in ("2018", "2019")},
            "pretax_margin": {y: round((pm(y) - pm(str(int(y) - 1))) * 100, 1) for y in ("2018", "2019")},
            "retail": {"2018": g(sg["2017"]["retail_m"], sg["2018 (FY2018 10-K)"]["retail_m"]),
                       "2019": g(sg["2018 (FY2019 10-K)"]["retail_m"], sg["2019"]["retail_m"])},
            "generation": {"2018": g(sg["2017"]["ongoing_m"] - sg["2017"]["retail_m"],
                                     sg["2018 (FY2018 10-K)"]["ongoing_m"] - sg["2018 (FY2018 10-K)"]["retail_m"]),
                           "2019": g(sg["2018 (FY2019 10-K)"]["ongoing_m"] - sg["2018 (FY2019 10-K)"]["retail_m"],
                                     sg["2019"]["ongoing_m"] - sg["2019"]["retail_m"])}}
    for k, vals in want.items():
        assert facts["rule_t"][k]["values"] == vals, (k, vals)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    gr = lambda a, b: round(round((b - a) / abs(a) * 100, 2), 1) if a else None
    m = lambda x, rev: x / rev * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "retail_pct": gr(r["retail_prior_m"], r["retail_m"]),
            "gen_pct": gr(r["ongoing_prior_m"] - r["retail_prior_m"], r["ongoing_m"] - r["retail_m"]),
            "op_margin": round(m(r["oi_m"], r["rev_m"]), 2),
            "op_margin_bp": round((m(r["oi_m"], r["rev_m"]) - m(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
            "pretax_margin": round(m(r["pti_m"], r["rev_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["rev_m"]) - m(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1)}
    for k, v in want.items():
        assert (p[k] is None and v is None) or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if p["q"] == 4:       # the quarter is the year less the nine months, on both sides
        y, n = r["year_m"], r["nine_m"]
        for k, a, b in (("rev", "rev_m", "rev_prior_m"), ("oi", "oi_m", "oi_prior_m"), ("pti", "pti_m", "pti_prior_m")):
            assert (r[a], r[b]) == (y[k][0] - n[k][0], y[k][1] - n[k][1]), (p["quarter"], k)
        assert r["eps_q"] is None and "figures_note" in p, p["quarter"]


def history(as_of, facts):
    """The latest 10-K vintage with its model fields public on AS_OF (each 10-K was filed the morning of its Q4 release, so no Q4
    print's year extends a vintage)."""
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of and "eps_normalized" in v]
    assert vintages, (as_of, "the gate passed with no 10-K vintage holding the model fields")
    h = dict(vintages[-1])
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
        assert "fy_actual" not in p
    first_fy = max({int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    for y, t in h["one_off_tests"].items():     # each year's one-off test, as the vintage records it
        assert t["kept"] == (y in h["eps_normalized"]) and t["kept"] == (not t["loss"] and not t["distorted"]), (as_of, y)
        assert t["distorted"] == (not t["loss"] and t["listed_charges_m"] > t["pretax_m"]), (as_of, y)
    return h, public, prints


def _m(v):
    """A dollar amount in millions, a loss in parentheses as the releases print it."""
    return f"{v:,.0f}" if v >= 0 else f"({-v:,.0f})"


def eps_guide(as_of, facts, cur_fy):
    """Current-FY EPS from the latest GAAP earnings guide (a guidance reconciliation's consolidated net income range) public on AS_OF:
    the midpoint less four times the latest print's quarterly preferred dividends, over its diluted shares. Returns (eps or None,
    the guide, the later words with no field)."""
    gs = [g for g in facts["ni_guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    words = [w for w in facts.get("guide_words", []) if w["published"] <= as_of and w["fy"] == cur_fy]
    if not gs:
        return None, None, words
    g = gs[-1]
    words = [w for w in words if w["published"] > g["published"]]
    mid = sum(g["ni_m"]) / 2
    common = mid - 4 * g["pref_q_m"]
    assert g["loss"] == (common <= 0), g
    if common <= 0:
        return None, g, words
    return round(common / g["shares_m"], 4), g, words


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"] and not facts["distributions"], \
        "a split or distribution needs its encoding first"
    assert min(raw) == facts["series_start"]
    px = raw                                            # no split or distribution: Yahoo's close is the price as traded
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} 10-K is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev_p = public[i - 1]
    # the 10-Q's or 10-K's figures (EPS, diluted shares) count from that filing's own date (from 2024 it comes after the release)
    filing_day = facts["sources"][latest["filing_source"]]["published"]
    filing_public = filing_day <= as_of
    raw_now = dict(latest["raw"])
    if not filing_public:
        sh_p = [p for p in public if facts["sources"][p["filing_source"]]["published"] <= as_of][-1]
        raw_now.update(eps_q=None, eps_q_prior=None, dil_sh_m=sh_p["raw"]["dil_sh_m"])
        filing_wait = (f"the {'10-K' if latest['q'] == 4 else '10-Q'} that gives EPS and diluted shares is not public on this date, so "
                       f"EPS is n/r here and the diluted shares are the {sh_p['quarter']} {'10-K year' if sh_p['q'] == 4 else '10-Q quarter'}'s")
    elif filing_day > latest["published"]:
        filing_wait = (f"the {'10-K' if latest['q'] == 4 else '10-Q'} that gives EPS and diluted shares came after the release "
                       f"({facts['sources'][latest['filing_source']]['filed']}), so its figures count from {filing_day}")
    else:
        filing_wait = ""
    prev_seg = (prev_p["retail_pct"], prev_p["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest GAAP earnings guide, else the last full year's EPS ──
    excluded_tail = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    ge, g, words = eps_guide(as_of, facts, cur_fy)
    gsrc = facts["sources"]
    words_tail = "".join(f"; later words with no field: '{w['quote']}' ({w['source']}: {w['why']})" for w in words)
    if ge is not None:
        eps_now = ge
        pref = (f" less 4 x the {g['shares_print']} quarter's ${g['pref_q_m']:.0f}M of cumulative preferred dividends"
                if g["pref_q_m"] else "")
        eps_label = (f"{fy_e}: the GAAP earnings guide, consolidated net income ${_m(g['ni_m'][0])} to ${_m(g['ni_m'][1])}M ({g['source']}, "
                     f"{g['published']}): midpoint ${sum(g['ni_m']) / 2:,.1f}M{pref}, over {g['shares_m']:.1f}M diluted shares "
                     f"({g['shares_print']}) = ${eps_now:.2f}")
        guide_line = (f"{fy_now}: the guidance reconciliation's net income, '{g['row']}' (its last two columns, Vistra consolidated; "
                      f"{g['source']}, {g['published']}), read as a GAAP earnings guide (the KMI, TRGP, VMC and OKE rule); the "
                      "Adjusted EBITDA and free cash flow ranges are non-GAAP, display only" + words_tail)
    else:
        eps_now = eps_hist[last_fy]
        if g is not None:
            eps_label = (f"{fy_e}: the GAAP earnings guide is a loss, consolidated net income ${_m(g['ni_m'][0])} to ${_m(g['ni_m'][1])}M "
                         f"({g['source']}, {g['published']}), which gives no P/E, so FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} "
                         "stands (the LLY 2008 and TRGP rule)" + excluded_tail)
            guide_line = (f"{fy_now}: the guidance reconciliation's net income, '{g['row']}' ({g['source']}, {g['published']}): a loss, "
                          "no field; the Adjusted EBITDA and free cash flow ranges are non-GAAP, display only" + words_tail)
        else:
            eps_label = f"{fy_e}: no earnings guide public, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands" + excluded_tail
            guide_line = f"{fy_now}: no GAAP earnings guide public on this date" + words_tail
    # BASE's revenue input: no revenue guide in numbers, so the latest quarter's operating revenue growth
    lo = hi = latest["sales_pct"]
    fwd_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} operating revenues as reported"
    fwd_short, fwd_period = f"{latest['quarter'][:2]} revenue", latest["quarter"]
    guide_text = guide_line + f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} operating revenue growth as reported)"
    fwd = [lo, hi]

    # ── market statistics, prices truncated at AS_OF, from the history start (the listing rule and the loss rule) ──
    start = max(facts["listing_date"], f"{h['history_start']}-01-01")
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
    assert window, (as_of, "an empty P/E window")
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
    kind = "DURABLE"
    why = (f"{h['fy_label']} 10-K ({h['source']}): no 10-K calls the business cyclical, and its one 'countercyclical' is the natural "
           f"hedge between its own wholesale and retail businesses: '{h['countercyclical_quote']}', so the kind is DURABLE (label only; "
           "the LLY, AMD and AXP rule)")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}, \
        (as_of, "a live theme the VST 10-Ks were not read for", live_k)
    assert "ENERGY_TRANSITION" in live_k
    others = [(k, sc) for _, k, sc in live if k != "ENERGY_TRANSITION"]
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (k, sc) in enumerate(others))
    why += (f"; of the other live disruption themes, {scopes}: none names a retail electricity and power generation company; the "
            f"{h['fy_label']} 10-K's emerging technologies are a demand and price risk, not a substitute for its product: "
            f"'{h['ev_quote']}' (EV out of scope, text only)")
    if "CRYPTO" in live_k and h.get("crypto_quote"):
        why += f"; cryptocurrency mining appears only as electricity load: '{h['crypto_quote']}' (CRYPTO out of scope, text only)"
    elif "CRYPTO" in live_k:
        why += f"; the {h['fy_label']} 10-K uses no crypto words (CRYPTO out of scope, text only)"
    if h.get("cloud_quote"):
        why += f"; the cloud appears only in an accounting standard: '{h['cloud_quote']}' (text only)"
    else:
        why += f"; the {h['fy_label']} 10-K does not use the word 'cloud' (CLOUD out of scope, text only)"
    if "ai_quote" in h:
        why += (f"; GENAI is scoped to '{retro_tool.load_taxonomy()['themes']['GENAI']['scope']}': the {h['fy_label']} 10-K's AI words "
                f"are demand for its own output or a technology it adopts, '{h['ai_quote']}', and a risk of change and competition, "
                f"'{h['genai_quote']}' (GENAI out of scope, the CEG reading, text only); it uses none of the words 'GLP-1', 'obesity', "
                "'weight-loss', 'e-commerce', 'streaming' or 'offshore' (text only)")
    elif "GENAI" in live_k or "GLP1" in live_k:
        why += (f"; the {h['fy_label']} 10-K uses none of the words 'artificial intelligence', 'generative', 'GLP-1', 'obesity', "
                "'e-commerce', 'streaming' or 'offshore' (text only)")
    et = retro_tool.load_taxonomy()["themes"]["ENERGY_TRANSITION"]
    val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
    stage = "transition"
    watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
              "reason": (f"Live: Vistra's own {h['fy_label']} 10-K says '{h['mines_quote']}' and, of climate change, '{h['climate_quote']}' "
                         f"The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED "
                         "(ENERGY_TRANSITION) only if dated evidence shows the market pricing decarbonisation of Vistra's lignite "
                         "mines and the coal-fueled units they supply specifically.")}]
    factors = []
    sig_name = "Energy transition: CO2 rules on lignite mines and coal units"
    trigger = "CO2 rules retire coal units and strand their lignite mines faster than markets pay"
    theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
    why += (f"; ENERGY_TRANSITION is live (from {et['live_from']}) and in scope ('{et['scope']}'): Vistra owns and operates lignite "
            "mines for its own coal-fueled plants and its climate risk factor names their emissions, so the theme is on the watch list, "
            "company-acknowledged, with no dated evidence that the market prices it for Vistra (the SO rule)")
    key_tail = ("Hedges set most of a year's margin in advance; weather, ERCOT\n"
                "  scarcity pricing and fuel supply decide the rest.")
    cat3 = (f"(3) The {fy_now} earnings guide — " + (f"${eps_now:.2f} a share from the guidance reconciliation's net income" if ge is not None
            else "none usable (a loss guide or none): the last full year's EPS stands"))
    cat4 = (f"(4) Generation — Adjusted EBITDA {('n/r' if latest['gen_pct'] is None else f'{latest['gen_pct']:+.1f}%')} and the operating "
            f"margin {latest['op_margin_bp']:+.0f}bp in {latest['quarter']}: power prices, fuel and outages against the hedges")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # a print dated AS_OF: public before that close (every VST release came before the open)
        assert "(before the open)" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"])
        # to 2023 its 10-Q or 10-K came the same day, before the open or during the session (the Q3 2022 10-Q at 10:24 ET): public
        # before that close, so the Friday's model holds it (the SCHW, LYB and VMC rule); from 2024 it comes after the close and
        # counts from its own date (the release's figures are in the model, the filing's are not)
        assert ("(after the close)" not in gsrc[same_day[-1]["filing_source"]]["filed"]) or not filing_public, (as_of, same_day[-1]["quarter"])
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    names = [n for n in facts["company_names"] if n["published"] <= as_of and n.get("effective", n["published"]) <= as_of]
    company = names[-1]["company"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    div = divs[-1]
    dividend = round(div["per_share_q"] * 4, 4)
    div_line = (f"CONS_DIVIDEND = {dividend:.3f}   # ${div['per_share_q']:g} a quarter, the latest declared rate: '{div['quote']}' "
                f"({div['source']})")
    evs = [e for e in facts["events"] if e["published"] <= as_of]
    buy = [e for e in evs if e["kind"] in ("buyback", "buyback_preferred")]
    prefs = [e for e in evs if e["kind"] in ("buyback_preferred", "preferred")]
    done = [e for e in evs if e["kind"] == "completed_acquisition"]
    closed = {e["closes"] for e in done}
    pend = [e for e in evs if e["kind"] == "pending_acquisition" and e["source"] not in closed]
    ev_ids = ([buy[-1]["source"]] if buy else []) + [e["source"] for e in prefs] + [e["source"] for e in pend] + [e["source"] for e in done]
    ids = [h["source"]] + [x for p in prints for x in (p["source"], p["filing_source"])] + [prev_p["source"], div["source"]] + \
        ([g["source"]] if g else []) + [w["source"] for w in words] + ev_ids + \
        ([names[-1]["source"]] if len(names) > 1 else [])
    if not filing_public:      # the latest print's 10-Q or 10-K is not public yet: it is not a source of this date's model
        ids = [x for x in ids if x != latest["filing_source"]]
    sources = [dict(id=x, **gsrc[x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock (NYSE: VST) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/VST/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the history start ({window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "retail_pct", "gen_pct", "op_margin", "op_margin_bp", "pretax_margin",
                   "pretax_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = raw_now["eps_q"], raw_now["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r_ = latest["raw"]
    mm = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"     # a loss in parentheses, as the releases print it
    activity = (f"Activity: operating revenues {mm(r_['rev_m'])} vs {mm(r_['rev_prior_m'])}; Ongoing Operations Adjusted EBITDA "
                f"{mm(r_['ongoing_m'])} vs {mm(r_['ongoing_prior_m'])} (Retail {mm(r_['retail_m'])} vs {mm(r_['retail_prior_m'])}); "
                f"operating income {mm(r_['oi_m'])} vs {mm(r_['oi_prior_m'])}; income (loss) before income taxes {mm(r_['pti_m'])} vs "
                f"{mm(r_['pti_prior_m'])}; EPS GAAP, diluted, from the {latest['quarter']} "
                + ("10-K (no quarterly figure published)" if latest["q"] == 4 else "10-Q")
                + (f"; {latest['figures_note']}" if latest.get("figures_note") else "")
                + (f"; {filing_wait}" if filing_wait else ""))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    ry = sorted(rev)
    g_ = (rev[ry[-1]] / rev[ry[-2]] - 1) * 100 if len(ry) > 1 and ry[-2] == ry[-1] - 1 else None
    franchise = (f"Franchise: {h['fy_label']} operating revenues " + (f"{g_:+.1f}%" if g_ is not None else "(no prior year in the history)")
                 + f"; {latest['quarter'].split()[0]} Retail Adjusted EBITDA {('n/r' if latest['retail_pct'] is None else f'{latest['retail_pct']:+.1f}%')}, "
                 f"operating margin {latest['op_margin']:.1f}%")
    pref_txt = ("; preferred stock: " + "; ".join(f"'{e['quote']}' ({e['source']})" for e in prefs)) if prefs else ""
    pend_txt = ("; pending, text only: " + "; ".join(f"'{e['quote']}' ({e['source']})" for e in pend)) if pend else ""
    pend_txt += ("; completed, in the figures as the filings state them from the completion (pro forma unused): "
                 + "; ".join(f"'{e['quote']}' ({e['source']}, {e['published']})" for e in done)) if done else ""
    buy_txt = (f"; the latest repurchase authorization: '{buy[-1]['quote']}' ({buy[-1]['source']})") if buy else ""
    R = repr
    norm_note = h["normalization"] + f"; {h['history_start_note']}"
    head = f'''#!/usr/bin/env python3
"""
VST Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: VST)  ·  integrated retail electricity and power generation
Generated by retro/build_vst.py from retro/facts/VST.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "VST"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); retail electricity and power generation signals")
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
CURRENT_PRICE   = {close:.2f}   # USD, NYSE close {as_of}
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

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
REVENUE_HIST  = {R(rev)}   # operating revenues, USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin of {h["fy_label"]} (income (loss) before income taxes on operating revenues)
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s pre-tax margin, the last year in the EPS history
TAX_RATE      = {h["tax_rate"]}   # the provision on income before income taxes of the last year in the EPS history
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pre-tax margin change"
KIND_TEXT     = "A retail electricity and power generation company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (no revenue guide in numbers: the latest quarter's operating revenue growth)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_pretax_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(raw_now["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"] if filing_public else sh_p["quarter"]})
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(f"Cash and cash equivalents ${r_['cash_m'] / 1000:.2f}B ({latest['quarter']}), dividend ${dividend:.3f} a year" + pref_txt + pend_txt)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a ${dividend:.3f} dividend a year; share repurchases reach BASE through the diluted share count" + buy_txt)}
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
    vst, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(vst) == facts["series_start"], (min(vst), "Yahoo's VST series no longer starts where the fact sheet says")
    ev = retro_tool.chart(SYMBOL).get("events", {})
    assert not ev.get("splits"), "Yahoo's VST series records a split: encode it (the splits rule) before building any date"
    g = lambda d: gate(d, facts, {k: c for k, c in vst.items() if k <= d}, a.ttm)
    # 2008-2019: the gate's own ISO-week dates (unchanged); from 2020 the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, "2019-12-31"), spx) if r0 < MODEL_FROM else [])
                         + (earnings_weeks(max(r0, MODEL_FROM), r1, sorted(spx), facts["prints"]) if r1 >= MODEL_FROM else []))
    if a.gate_md:
        assert not a.ttm, "GATE.md is the rule's, never the sensitivity's"
        secs = [[(d, g(d)) for d in wk(s, e)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    rng = a.check or a.weekly
    dates = sorted(set(list(a.dates) + (wk(*rng) if rng else [])))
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
            assert d >= MODEL_FROM, (d, "a date before 2020 passed the gate")
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built"
          + (" (sensitivity: a trailing-twelve-month EPS counted as a year; nothing written)" if a.ttm else ""))


if __name__ == "__main__":
    main()
