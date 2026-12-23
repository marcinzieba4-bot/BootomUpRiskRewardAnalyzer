#!/usr/bin/env python3
"""
Build VLO retrospective models from the dated fact sheet (retro/facts/VLO.json).

The VLO sibling of build_vlo.py: the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, with a refiner's signals (retro/templates/vlo_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, interim updates, company matters and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, on the AS_OF share basis: Yahoo's series is scaled back by the
     factors it books after AS_OF (the UNP and LMT rule), so a close is the price as traded; the generator proves it against the
     10-Ks' price tables. The two-for-one splits of 2004-10-08 and 2005-12-16 restate the per-share facts published before them, each
     once,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Valero's fiscal year is the calendar year. No filing of 2007-2009 guides a year's earnings, revenue or margin in numbers, so the
no-guide rules of method r2 apply on every date (retro/README.md, "VLO"):
  - current-FY EPS: the last full year's EPS stands (the rollover rule),
  - forward revenue growth: the latest quarter's revenue growth, as reported,
  - guided margin step: none; the margin signal uses the latest quarter's change in pre-tax margin.
Twice the company gave an EPS figure for a quarter before its release ('interim_updates': Q1 2008 and Q2 2009). A quarter's EPS guide
feeds no input (the UNP 2008 rule): its words are shown until the quarter's release is out. 'company_matters' (refineries sold, shut or
under review, ethanol, a share issue) are text only, the latest statement of each, until the next 10-K.
EPS is diluted EPS from continuing operations, each year from the latest filing that reports it; the company's own figure without its
special items replaces it where a filing publishes one for the whole year (the ACN rule: 1998 and 2003-2008), from that filing's date.
A Q4 release may restate an earlier year that way ('restates': 2006 in the Q4 2007 release). A quarter whose 10-Q changes the release's
figures takes the 10-Q's from the 10-Q's date ('restated', the GOOG Q3 2008 encoding: Q3 2009).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release,
where it is the first trading day after it. Every Valero release of the range came out on a Tuesday, so its week is dated the Wednesday.

The builder refuses, until an encoding is decided: a guide, an event, a change of name, an excluded latest year, any live theme but
OFFSHORE, and a date after 2009-12-31 (the fact sheet's range).

Output goes to staging/retrospective/VLO until the series is added to the archive (--out archive/retrospective/VLO).

Usage
  python3 retro/build_vlo.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/VLO/20*/ --no-index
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
from build_unp import money, on_basis  # noqa: E402

FACTS = os.path.join(HERE, "facts", "VLO.json")
ENGINE = os.path.join(HERE, "templates", "vlo_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "VLO")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"throughput": (11, 15, 19, 59), "tmargin": (-89, -34, 21, 75), "revenue": (-51, -4, 44, 94),
                     "opex": (31, 19, 8, -10), "pretax_margin": (-1300, -550, 210, 330)}
LAST_DATE = "2009-12-31"                               # the range the fact sheet covers
RULE_T_KEYS = {"throughput": (1, False), "tmargin": (1, False), "revenue": (1, False), "opex": (1, True),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year_end(n):
    """Valero's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t(rt):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, (unit, lower) in RULE_T_KEYS.items():
        for y, r in rt[k]["raw"].items():              # each annual change re-derived from its raw figures
            x = (round((r[3] / r[1] - r[2] / r[0]) * 10000, 1) if k == "pretax_margin" else round((r[1] / r[0] - 1) * 100, 2))
            assert x == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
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


def check_print(p):
    """Re-derive a print's growth rates and margin from its raw published figures (they must match the fact sheet)."""
    r = p["raw"]
    pct = lambda a, b: (b / a - 1) * 100
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": r["rev_m"] / 1000, "sales_pct": round(pct(r["rev_prior_m"], r["rev_m"]), 1),
            "pretax_margin": round(m + 0.0, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
            "throughput_pct": round(pct(r["thr_prior_kbd"], r["thr_kbd"]), 1),
            "tmargin_pct": round(pct(r["tm_prior"], r["tm"]), 1), "opex_pct": round(pct(r["opex_prior"], r["opex"]), 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def as_restated(p, as_of):
    """The print, with the figures its 10-Q changed once that 10-Q is public (the GOOG Q3 2008 encoding)."""
    rs = p.get("restated")
    if not rs or rs["published"] > as_of:
        return p
    new = {k: v for k, v in rs.items() if k not in ("published", "source", "raw", "eps_note")}
    return {**p, **new, "raw": {**p["raw"], **rs["raw"]}, "restated_source": rs["source"],
            "eps_note": "; ".join(x for x in (p["eps_note"], rs["eps_note"]) if x)}


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    if as_of > LAST_DATE:
        sys.exit(f"{as_of}: the fact sheet covers dates to {LAST_DATE}; extend it first")
    chart = retro_tool.chart("VLO")
    # every price as traded: Yahoo's series times the factors it books after AS_OF
    fx = retro_tool.split_factor(chart, as_of)
    off = chart["meta"]["gmtoffset"]
    yahoo_splits = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
                    for v in chart.get("events", {}).get("splits", {}).values()}
    assert {s["effective"] for s in facts["splits"] if s["effective"] <= as_of} == {d for d in yahoo_splits if d <= as_of}, "every split up to AS_OF must be in the fact sheet, on the price data's date"
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    # no filing guides a year's earnings, revenue or margin in numbers
    if [g for g in facts["guides"] if g["published"] <= as_of]:
        sys.exit(f"{as_of}: the VLO builder has no encoding for a guide; decide one first")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
        check_print(as_restated(p, as_of))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:
            sys.exit(f"{as_of}: {p['quarter']} leaves its year without an EPS; the VLO builder has no encoding for an excluded latest year yet")
    facts, split_ids = on_basis(facts, as_of)      # the 2004 and 2005 splits: per-share facts and share counts published before each
    facts["prints"] = [as_restated(p, as_of) for p in facts["prints"]]      # every print, and what its 10-Q changed, follows both splits
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it
    # stays in scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no disruption theme in taxonomy_eras.json is live for a refiner on these dates: OFFSHORE, the one live theme, is scoped to IT services;
    # the 10-K's greenhouse-gas wording stays in the durability 'why' (the PEP obesity rule)
    live = sorted(k for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    if set(live) - {"OFFSHORE"}:
        sys.exit(f"{as_of}: live themes {live} need their reading for Valero decided first")
    if [e for e in facts["events"] if e["published"] <= as_of] or [n for n in facts["company_names"] if n["published"] <= as_of]:
        sys.exit(f"{as_of}: the VLO builder has no encoding for an event or a change of company name; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        # the 10-K vintage, once out, wins; a year older than its ten stays out
        if a and a["fy"] > max(reported(h)):
            y = str(a["fy"])
            eps_n = {**h["eps_normalized"], y: a["eps_normalized"]}
            for yy, e in a.get("restates", {}).items():   # an earlier year's company figure, republished in this release
                assert yy in eps_n, (p["quarter"], yy, "restates a year outside the history")
                eps_n[yy] = e
            eps_n = dict(sorted(eps_n.items(), key=lambda kv: int(kv[0])))
            h.update(fy_label=a["fy_label"],
                     eps_normalized=eps_n,
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_throughput_pct=a["throughput_pct"],
                     prev_fy_throughput_note=a["throughput_note"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the quarter before the first print in scope")
    prev = (public[i - 1]["tmargin_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── no guide in numbers: the last full year's EPS stands, and BASE takes the latest quarter's revenue growth ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    # the company's EPS figure for the quarter not yet released: a quarter's guide feeds no input (the UNP 2008 rule)
    iu = next((u for u in reversed(facts["interim_updates"]) if latest["published"] < u["published"] <= as_of), None)
    words = f"; for {iu['quarter']}, before its release: '{iu['quote']}' (a quarter's EPS, no input)" if iu else ""
    guide_text = (f"{fy_now}: no guide of the year's earnings, revenue or margin in numbers in any filing yet (BASE takes {latest['quarter']} revenue growth)" + words)
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: the latest declared rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h.get("dividend_published", h["published"]), h["dividend_annual"], h["dividend_note"], None))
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
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Refining margins drive earnings, by the company's own account; the bear needs product\n"
                "  prices to lag crude oil, not only lower volumes.")
    theme_summary = "no disruption theme has dated evidence"
    why = h["why"]
    # company matters public since the vintage (the r2 scope of events), the latest statement of each, text only
    matters = {}
    for m in [m for m in facts["company_matters"] if h["published"] <= m["published"] <= as_of]:
        matters.pop(m["key"], None)
        matters[m["key"]] = m
    if matters:
        why += "; shown only, no field: " + "; ".join(f"{k}: '{m['quote']}' ({m['doc']})" for k, m in matters.items())
    kind, pit_risk = "CYCLICAL", 2
    cat3 = f"(3) A {fy_now} guide — none in numbers yet: no filing guides the year's earnings or revenue"
    cat4 = f"(4) Capital spending — {latest['capex_note']} ({latest['quarter']} release): the projects against the cash"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before the open (the week's last trading day)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1].get("release_time", ""), (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + ([dividend_src] if dividend_src else [])
           + [p["restated_source"] for p in prints if p.get("restated_source")] + ([iu["source"]] if iu else [])
           + [m["source"] for m in matters.values()] + split_ids)
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "C0", "published": as_of, "title": "Yahoo Finance daily prices, VLO and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/VLO/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "pretax_margin", "pretax_margin_bp", "throughput_pct",
                   "tmargin_pct", "opex_pct", "eps_q", "eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    volumes = (f"Refining: throughput {latest['throughput_pct']:+.1f}% ({latest['throughput_note']}); throughput margin per barrel "
               f"{latest['tmargin_pct']:+.1f}% ({latest['tmargin_note']}); operating expense per barrel {latest['opex_pct']:+.1f}% ({latest['opex_note']}); "
               f"by region, thousand barrels a day and margin per barrel: {latest['region_note']}; {latest['sales_note']}"
               + (f"; {latest['eps_note']}" if latest["eps_note"] else ""))
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
VLO Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: VLO)  ·  {h["business_line"]}
Generated by retro/build_vlo.py from retro/facts/VLO.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "VLO"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); refining signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
    "risk": {pit_risk},
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{"; " + h["split_note"] if h.get("split_note") else ""}
REVENUE_HIST  = {R(rev)}   # operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # diluted, millions, on the AS_OF share basis
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_TMARGIN    = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, throughput volumes {h['prev_fy_throughput_pct']:+.1f}% ({h['prev_fy_throughput_note']}); {latest['quarter'].split()[0]} pre-tax margin {latest['pretax_margin']:.2f}% ({latest['pretax_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"Cash ${latest['cash_b']:.2f}B, total debt ${latest['debt_b']:.2f}B, {h['fcf_label']} free cash flow {'-' if h['fcf_b'] < 0 else ''}${abs(h['fcf_b']):.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/VLO)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("VLO"), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
