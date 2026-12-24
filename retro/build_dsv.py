#!/usr/bin/env python3
"""
Build DSV retrospective models from the dated fact sheet (retro/facts/DSV.json).

DSV A/S (Copenhagen: DSV, Danish kroner; Yahoo DSV.CO): the common builder (from RHO's) on Copenhagen trading days (retro method r2) with a freight
forwarder's facts. For each as-of date the builder
  1. selects only the history vintage, prints, outlooks and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "DSV"):
  - EPS is diluted EPS as reported, per share of DKK 1; the company's adjusted EPS (which its outlooks use) also removes amortization, which
    recurs, so it fills no field; 2004 is excluded with the years before it, so history and window start with 2005,
  - current-FY EPS: the outlook's reported net profit for the shareholders over the same report's diluted average shares (the KMI and OKE rule), until a
    later report withdraws or replaces it; minority interests stay in where the report does not print their share (the VST rule); else the last full year's stands,
  - forward revenue growth: the budget for the next quarter where DSV publishes one, else the year's revenue outlook, against the year before,
  - guided margin step: only where the outlook in force states the margin before special items,
  - a print is a report; the divisions print the year to date only, so every signal takes the year to date,
  - a date on which the outlook in force was not reached is refused (the fact sheet's 'unreached_prints'),
  - Yahoo's rows without volume are no trading days; a date before the last share change (2007-05-08) is refused.

  python3 retro/build_dsv.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/DSV/20*/ --no-index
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
from build_acn import MONTHS, load_series as _load_series, minus_years, weekly_dates as _weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "DSV.json")
ENGINE = os.path.join(HERE, "templates", "dsv_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "DSV")
SYMBOL = "DSV.CO"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
YAHOO_FACTORS = {"2007-05-08": 2.0}   # the factors Yahoo books on DSV.CO (its closes already carry the whole 10:1 change): any other needs its encoding first
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-39, -8, 24, 90), "op_margin": (-720, -360, 10, 50), "road": (0, 7, 14, 32), "airsea": (12, 25, 37, 41), "gross_margin": (-230, -110, 10, 180)}
RULE_T_KEYS = {"sales": 1, "op_margin": 10, "road": 1, "airsea": 1, "gross_margin": 10}      # the unit each is rounded to; higher is better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "span", "period", "sales_b", "sales_pct", "op_margin", "op_margin_bp", "gross_margin",
              "gross_margin_bp", "road_pct", "airsea_pct", "shares_m", "next_print"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "year_m", "base_m", "year_pct", "quarter", "margin", "words", "margin_words"}
NOTE_KEYS = {"kind", "published", "source", "text"}
NOTE_KINDS = ("specials", "abx", "capital")
SOURCE_KEYS = ("published", "title", "url", "supports")


def load_series(symbol):
    """{date: (high, low, close)}; for DSV.CO only the days with volume."""
    s = _load_series(symbol)
    if symbol != SYMBOL:
        return s
    c = retro_tool.chart(symbol)
    off, vol = c["meta"]["gmtoffset"], c["indicators"]["quote"][0]["volume"]
    traded = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() for t, v in zip(c["timestamp"], vol) if v}
    return {d: hlc for d, hlc in s.items() if d in traded}


def unreached(facts, as_of):
    """The print that makes AS_OF unbuildable: the latest one published by then, if its document was not reached
    (or an earlier one whose figures the year's history needs, until a document gives them)."""
    known = max((p["published"] for p in facts["prints"] if p["published"] <= as_of), default="")
    return next((u for u in facts["unreached_prints"] if known < u["published"] <= as_of or u["published"] <= as_of < u.get("until", "")), None)


def weekly_dates(start, end, trading_days, prints):
    """The common weekly rule, over the prints that were not reached too, less the dates refused for one of them."""
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    return [d for d in _weekly_dates(start, end, trading_days, prints + facts["unreached_prints"]) if not unreached({**facts, "prints": prints}, d)]


def fiscal_year(day):
    """The fiscal year is the calendar year."""
    return dt.date.fromisoformat(day).year


def growth(x):
    return round((x[0] / x[1] - 1) * 100, 1)


def rule_t_value(r):
    """One annual rule-T value from its raw figures (DKK millions, the year before first): a growth rate, or a margin's change in bp."""
    if "m" in r:
        return round((r["m"][1] / r["m"][0] - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["sales_m"], r["part_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, unit in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, False), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        assert len(v) >= 2, (k, "rule T needs at least two annual values")
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(2 * v[0] - med), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's rates from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    g = p["raw"]["group"]
    m = lambda k: [g[k][i] / g["sales"][i] * 100 for i in (0, 1)]
    e, b = m("ebita"), m("gross")
    want = {"sales_b": round(g["sales"][0] / 1000, 3), "sales_pct": growth(g["sales"]), "op_margin": round(e[0], 2), "op_margin_bp": round((e[0] - e[1]) * 100, 1), "gross_margin": round(b[0], 2),
            "gross_margin_bp": round((b[0] - b[1]) * 100, 1), "road_pct": growth(p["raw"]["road"]["ebita"]), "airsea_pct": growth(p["raw"]["airsea"]["ebita"])}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert min(p["raw"][k]["ebita"][1] for k in ("road", "airsea")) > 0, (p["quarter"], "a division's year-ago loss has no growth rate; decide its encoding first")


def check_guide(g):
    assert set(g) == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet")
    assert g["year_pct"] == [growth((v, g["base_m"])) for v in g["year_m"]], (g["doc"], "the year's growth differs from its figures")
    q = g["quarter"]
    assert not q or q["pct"] == growth((q["budget_m"], q["year_ago_m"])), (g["doc"], "the quarter's growth differs from its figures")


def check_price_basis(facts, px, as_of):
    """The prices must be on the share basis of AS_OF: the year-end closes the annual reports print."""
    pb = facts["price_basis"]
    for y, (want, src) in pb["year_end_close"].items():
        if facts["sources"][src]["published"] <= as_of:
            last = max(d for d in px if d[:4] == y)
            assert abs(px[last][2] - want) < pb["tolerance"].get(y, 0.011), (y, "the DSV.CO prices are not as traded", px[last][2], want)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Copenhagen trading day")
    gap = unreached(facts, as_of)
    if gap:
        sys.exit(f"{as_of}: refused, data reachability: the {gap['what']} of {gap['published']} were not reached")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
               for v in chart.get("events", {}).get("splits", {}).values()}
    assert factors == YAHOO_FACTORS, (as_of, "the price series' factors differ from the encoded ones", factors)
    if as_of < max(YAHOO_FACTORS):
        sys.exit(f"{as_of}: before the share change of 2007; its share basis has no encoding")
    px = raw                                       # no later factor: the close is the price as traded
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        check_guide(g)
    for k in ("events", "distributions", "company_names", "dividends"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the DSV builder has no encoding for {k} yet; decide one first")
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
    # the annual report comes out with the year's results, so it is the Q4 print and the vintage at once: nothing extends the history between
    h["extended"] = ""
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["span"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_dkk_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlook for the current fiscal year: the next quarter's budget where one is published, else the year's revenue ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    assert guides, (as_of, "no outlook for the current year; decide an encoding first")
    ga = guides[-1]
    eps_now = eps_hist[last_fy]                    # the last full year's EPS stands (the rollover rule), unless a net profit outlook is in force
    eps_label = f"{fy_e}: no net profit outlook in force, FY{last_fy % 100:02d}'s DKK {money(eps_now)} stands"
    nps = [n for n in facts["np_guides"] if n["published"] <= as_of and n["fy"] == cur_fy]
    np = nps[-1] if nps else None
    if np and not any(e["fy"] == cur_fy and np["published"] < e["published"] <= as_of for e in facts["np_ends"]):
        np_m, np_of = (np["shareholders_m"], "for the shareholders") if np["shareholders_m"] else (np["total_m"], "(minority interests in)")
        assert np["eps"] == round(np_m / np["shares_m"], 3), (np["doc"], "the EPS differs from its figures")
        eps_now = np["eps"]
        eps_label = f"{fy_e}: net profit outlook DKK {np_m:,}M {np_of} / {np['shares_m']:.1f}M diluted shares ({np['doc']})"
    else:
        np = None
    gq = ga["quarter"]
    if gq:
        fwd, fwd_period = [gq["pct"]] * 2, gq["name"]
        fwd_label = fwd_short = f"{gq['name']} budget"
        fwd_kind = f"{gq['name']} revenue budget DKK {gq['budget_m']:,}M against DKK {gq['year_ago_m']:,}M ({ga['doc']})"
    else:
        fwd, fwd_period = ga["year_pct"], fy_now
        fwd_label = fwd_short = f"{fy_now} revenue outlook"
        lo, hi = ga["year_m"]
        fwd_kind = f"{fy_now} revenue outlook DKK {lo:,}" + (f"-{hi:,}" if hi != lo else "") + f"M against DKK {ga['base_m']:,}M ({ga['doc']})"
    fy_rev_label = f"the {fy_now} revenue outlook"
    fy_rev_b = sum(ga["year_m"]) / 2000
    guide_text = f"{fy_now} outlook ({ga['doc']}): {ga['words']}"
    margin_guided = ga["margin"] is not None       # a margin the outlook in force states; never one derived from two guided amounts
    fy_margin_base = ga["margin"] if margin_guided else h["prev_fy_op_margin"]
    if margin_guided:
        guide_text += f"; {ga['margin_words']}"
    kinds = {}                                     # the latest dated note of each kind
    for n in facts["notes"]:
        assert set(n) == NOTE_KEYS and n["kind"] in NOTE_KINDS, (n, "a note with no encoding yet")
        if n["published"] <= as_of:
            kinds[n["kind"]] = n
    notes = [kinds[k] for k in NOTE_KINDS if k in kinds]
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    div_text = f"dividend DKK {dividend:.2f} a year" if dividend else "no dividend"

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
    key_tail = ("Falling volumes and freight rates drive the decline; the bear needs them to\n  outrun the vehicles and capacity DSV can hand back.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    assert [k for _, k, _ in live] == ["OFFSHORE"], (as_of, "read the live themes on the company's own reports first", live)
    why = (h["why"] + "; no disruption theme in the registry is live for a freight forwarder on this date (OFFSHORE is scoped to IT services), "
           "so the watch list is empty")
    cat3 = f"(3) The {fy_now} outlook: {ga['words']} ({ga['doc']})"
    cat4 = (f"(4) The divisions — profit before special items Road {latest['road_pct']:+.1f}%, Air & Sea {latest['airsea_pct']:+.1f}% in {latest['period']}: "
            "Europe's road freight against world trade")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "public by that day's Copenhagen close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public by the close)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [g["source"] for g in guides] + ([np["source"]] if np else []) + ([] if not gq else gq["year_ago_from"]) + [n["source"] for n in notes]
    sources = [dict(id=i, **{k: facts["sources"][i][k] for k in SOURCE_KEYS}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, DSV.CO (Copenhagen, Danish kroner) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/DSV.CO/history",
                    "supports": f"close DKK {close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "span", "period", "sales_b", "sales_pct", "op_margin", "op_margin_bp", "gross_margin", "gross_margin_bp", "road_pct", "airsea_pct")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    volumes = f"Growth read: {fwd_kind}"
    lead_name, lead_v = max(((n, v) for n, v, _ in groups), key=lambda x: x[1])
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    debt = f"net debt DKK {h['net_debt_b']:.2f}B"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_dsv.py from retro/facts/DSV.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "DSV"
LISTED_SYMBOL = {R(listed)}          # {exchange}
YAHOO_SYMBOL = "DSV.CO"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); freight forwarding signals")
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
CURRENT_PRICE   = {close:.2f}   # DKK, {exchange} close {as_of}, as traded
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, DKK bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # average diluted shares, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_REC_MARGIN = {h["prev_fy_net_margin"]}   # profit of the shareholders / revenue, %, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}   # revenue growth in the report before
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: the outlook in force states no margin, so no guided step; the signal uses the latest report's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, profit before special items {h['prev_fy_op_growth']:+.1f}%, EPS {h['prev_fy_eps_growth']:+.1f}%; {lead_name} {lead:.0f}% of revenue; {latest['period']} margin before special items {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fy_label']} year-end {debt}, cash flow from operations DKK {h['cf_b']:.2f}B, invested net DKK {-h['inv_b']:.2f}B, {div_text}")}
VOLUMES_TEXT    = {R(volumes)}
DATED_NOTES     = {R([n["text"] for n in notes])}
CAPITAL_RETURN  = {R(div_text)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/DSV)")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    dates = list(a.dates)
    if a.weekly:
        dates += weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"])
        every = _weekly_dates(a.weekly[0], a.weekly[1], sorted(raw), facts["prints"] + facts["unreached_prints"])
        no = [d for d in every if d not in dates]
        print(f"{len(every)} weekly dates, {len(no)} refused (data reachability): {' '.join(no)}")
    for d in sorted(set(dates)):
        tag, q, stage = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
