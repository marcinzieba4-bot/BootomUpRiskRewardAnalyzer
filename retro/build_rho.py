#!/usr/bin/env python3
"""
Build RHO retrospective models from the dated fact sheet (retro/facts/RHO.json).

Roche Holding Ltd (SIX Swiss Exchange: RO, the bearer share, Swiss francs; Yahoo RO.SW): the OR builder on Zurich trading days (retro method
r2) with a drug and diagnostics company's facts. For each as-of date the builder
  1. selects only the history vintage, prints, outlooks, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "RHO"):
  - EPS is the company's diluted EPS before the one-offs it lists, amortisation kept (Core EPS, which leaves it out, is not used; from the
    accounts of 2010, which print only Core EPS, the amortisation of the company's own table is put back),
  - current-FY EPS: every target is for Core EPS at constant exchange rates, so none gives a field and the last full year's stands,
  - forward revenue growth: outlooks are words, so the latest sales growth in local currencies, for the months of the year so far,
  - a print is a release or report; each carries the latest results on hand at its day, a half or a year,
  - guided margin step: none; the margin signal takes the latest results' operating margin change,
  - a date whose latest published print was not reached is refused (UNREACHED, from the fact sheet's 'unreached_prints'); one with
    an 'until' stays refused until a later document gives the figures,
  - Yahoo's closes before 8 June 2000 are put back to the price as traded (the Givaudan spin-off, a factor Yahoo does not list),
  - Yahoo's rows without volume (exchange holidays) are no trading days.

  python3 retro/build_rho.py --weekly 2008-01-01 2013-12-31 (2014-2017: --weekly 2014-01-06 2017-12-31; 2018-2021: --weekly 2018-01-01 2021-12-31;
  2022-2026: --weekly 2022-01-03 2026-12-18)
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/RHO/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "RHO.json")
ENGINE = os.path.join(HERE, "templates", "rho_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "RHO")
SYMBOL = "RO.SW"                      # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
YAHOO_FACTORS = {"2001-05-04": 100.0}  # the factors Yahoo books on RO.SW: any other needs its encoding first
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-6, 0, 6, 31), "op_margin": (-510, -200, 100, 250), "pharma": (-11, 1, 13, 25), "diag": (0, 4, 8, 12), "eps": (-49, -17, 16, 38)}
RULE_T_KEYS = {"sales": (1, False), "op_margin": (10, False), "pharma": (1, False), "diag": (1, False), "eps": (1, False)}  # (unit, lower is better)
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "span", "sales_b", "sales_pct", "lc_pct", "pharma_pct", "diag_pct", "fwd_note",
              "period", "results_new", "op_margin", "op_margin_bp", "eps", "eps_prior", "eps_pct", "shares_m", "next_print",
              "also"}      # 'also': the other documents that state the print's figures (from 2010)
GUIDE_KEYS = {"fy", "published", "source", "doc", "words"}
NOTE_KEYS = {"kind", "published", "source", "text"}
NOTE_KINDS = ("results", "genentech", "ventana", "tamiflu", "programme", "illumina", "intermune", "foundation", "biosimilars", "ignyta",
              "taxreform", "flatiron", "spark", "covid", "genmark", "novartis",      # "programme" and "illumina" from 2010, the next four from 2014, the last six from 2018
              "telavant", "carmot", "lumiradx", "poseida", "zealand", "usinvest", "certificates", "bio89", "pathai")      # from 2022
THEME_SCOPES = {"CLOUD": "on-premise hardware, storage and databases", "ECOMMERCE": "physical retail and distribution", "STREAMING": "linear television",
                "ENERGY_TRANSITION": "fossil fuel reserves and refining", "EV": "combustion engines, their parts and fuel",
                "CRYPTO": "payment networks, banks and exchanges", "GENAI": "software seats, IT services and professional information",
                "GLP1": "snacks, drinks and devices for conditions tied to obesity"}      # what each live theme displaces: none sells medicines or tests
SOURCE_KEYS = ("published", "filed", "title", "url", "supports")


def load_series(symbol):
    """{date: (high, low, close)}; for RO.SW only the days with volume, and the days before the Givaudan spin-off (8 June 2000) as traded:
    Yahoo's closes before it are 0.97275 of the price and it lists no factor (fact sheet, price_basis)."""
    s = _load_series(symbol)
    if symbol != SYMBOL:
        return s
    with open(FACTS, encoding="utf-8") as fh:
        u = json.load(fh)["price_basis"]["unlisted_factor"]
    c = retro_tool.chart(symbol)
    off, vol = c["meta"]["gmtoffset"], c["indicators"]["quote"][0]["volume"]
    traded = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat() for t, v in zip(c["timestamp"], vol) if v}
    return {d: tuple(x / u["factor"] for x in hlc) if d < u["before"] else hlc for d, hlc in s.items() if d in traded}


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


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions, the year before first), or the growth the company states."""
    if k in ("pharma", "diag"):
        return r["stated"]
    if k == "op_margin":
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
    h = p["raw"]["results"]
    m = h.get("margin") or [h["op"][i] / h["sales"][i] * 100 for i in (0, 1)]
    e = h["eps"]
    want = {"op_margin": round(m[0], 2), "op_margin_bp": round((m[0] - m[1]) * 100, 1), "eps": e and e[0], "eps_prior": e and e[1],
            "eps_pct": e and round((e[0] / e[1] - 1) * 100, 1)}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def check_price_basis(facts, px, as_of):
    """The prices must be as traded: the closing high, low and last price of each year the annual reports print."""
    pb = dict(facts["price_basis"])
    pb["years"] = {**pb["years"], **{y: x for k in facts if k.startswith("price_basis_") for y, x in facts[k]["years"].items()}}
    of = lambda y: sorted(d for d in px if d[:4] == y)
    for y, x in pb["years"].items():
        if facts["sources"][x["source"]]["published"] <= as_of:
            c = [px[d][2] for d in of(y)]
            if x.get("from_opening"):              # from 2013 the company's range counts the opening price, the last close of the year before
                c = [px[of(str(int(y) - 1))[-1]][2]] + c
            have, want = [max(c), min(c), c[-1]], x["high_low_close"]
            tol = [{"2001": 1.01, "2008": 0.51}.get(y, 0.011), 0.011, 0.11 if y == "2008" else 0.011]      # the known differences (fact sheet, price_basis note)
            tol = x.get("tolerance", tol)
            assert all(abs(a - b) < t for a, b, t in zip(have, want, tol)), (y, "the RO.SW prices are not as traded", have, want)
    if facts["sources"][pb["year_end_close"]["source"]]["published"] <= as_of:
        for y, want in pb["year_end_close"]["values"].items():
            assert abs(px[of(y)[-1]][2] - want) < 0.31, (y, "the RO.SW year-end price is not as traded", px[of(y)[-1]][2], want)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Zurich trading day")
    gap = unreached(facts, as_of)
    if gap:
        sys.exit(f"{as_of}: refused, data reachability: the {gap['what']} of {gap['published']} were not reached")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    factors = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
               for v in chart.get("events", {}).get("splits", {}).values()}
    assert factors == YAHOO_FACTORS, (as_of, "the price series' factors differ from the encoded ones", factors)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # the close times the later splits: the price as traded
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for k in ("events", "splits", "distributions", "company_names"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the RHO builder has no encoding for {k} yet; decide one first")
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
    prev = (public[i - 1]["lc_pct"], public[i - 1]["span"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_chf_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlook for the current fiscal year: words, or a Core EPS target at constant exchange rates; it never fills a field ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) == GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet")
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]                    # the last full year's EPS before one-offs stands (the rollover rule)
    eps_label = f"{fy_e}: no EPS target on this basis in francs, FY{last_fy % 100:02d}'s CHF {money(eps_now)} before one-offs stands"
    fwd = [latest["lc_pct"]] * 2
    fwd_label = f"no {fy_now} sales outlook in numbers, sales growth in local currencies in the {latest['span']}"
    fwd_short, fwd_period = f"{latest['span']} in local currencies", latest["span"]
    fwd_kind = f"no sales outlook in numbers: {latest['fwd_note']}"
    fy_rev_label = f"sales growth in local currencies in the {latest['span']}, applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 200)
    guide_text = f"{fy_now} outlook ({ga['doc']}): {ga['words']} (no field filled)" if ga else f"{fy_now}: no outlook yet"
    margin_guided = False                          # no operating margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_op_margin"]
    # the latest dated note of each kind: the results on hand, Genentech, Ventana, the pandemic sales of Tamiflu, restructuring, Illumina
    kinds = {}
    for n in facts["notes"]:
        assert set(n) == NOTE_KEYS and n["kind"] in NOTE_KINDS, (n, "a note with no encoding yet")
        if n["published"] <= as_of:
            kinds[n["kind"]] = n
    notes = [kinds[k] for k in NOTE_KINDS if k in kinds]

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
    key_tail = ("Lost pandemic orders, price cuts and new competitors drive the decline;\n  the bear needs the cancer medicines and new tests to stop covering it.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    # CLOUD (live 2012-10-30) is read on the words of the annual report in force (RHO 2010-2013)
    reads = {t["theme"]: t for t in facts.get("theme_reads", []) if t["published"] <= h["published"]}
    assert all(k == "OFFSHORE" or (k in THEME_SCOPES and k in reads and reads[k]["applies"] is False) for _, k, _ in live), (
        as_of, "read the live themes on the company's own documents first", live)
    scoped = "OFFSHORE is scoped to IT services"
    named = [k for _, k, _ in live if k != "OFFSHORE"]
    for i, k in enumerate(named):
        scoped += f"{' and' if len(named) == 1 else ';'} {k} to {THEME_SCOPES[k]}{';' if len(named) == 1 else ':'} {reads[k]['text']}"
    why = (h["why"] + f"; no disruption theme in the registry is live for a drug and diagnostics company on this date ({scoped}), "
           "so the watch list is empty")
    cat3 = f"(3) The {fy_now} outlook: {ga['words']} ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    cat4 = ((f"(4) EPS before one-offs — CHF {latest['eps']:.2f} in {latest['period']} ({latest['eps_pct']:+.1f}%)" if latest["eps"] else
             f"(4) EPS before one-offs — not given in the {latest['period']} release") + ": what margin, financial income, tax and the minority interests leave")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "public by that day's Zurich close" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} release, public by the close)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"], *p.get("also", [])]] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + [n["source"] for n in notes] + [reads[k]["source"] for k in named])
    sources = [dict(id=i, **{k: facts["sources"][i][k] for k in SOURCE_KEYS}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, RO.SW (SIX Swiss Exchange, Swiss francs) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/RO.SW/history",
                    "supports": f"close CHF {close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "span", "sales_b", "sales_pct", "lc_pct", "pharma_pct", "diag_pct", "period", "op_margin", "op_margin_bp", "eps", "eps_prior", "eps_pct")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    volumes = f"Growth read: {latest['fwd_note']}"
    lead_name, lead_v = max(((n, v) for n, v, _ in groups), key=lambda x: x[1])
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    debt = f"net debt CHF {h['net_debt_b']:.2f}B" if h["net_debt_b"] >= 0 else f"net cash CHF {-h['net_debt_b']:.2f}B"
    nonvoting = ([n["text"] for n in facts.get("nonvoting_names", []) if n["published"] <= as_of] or ["the non-voting equity security trades beside it as ROG"])[-1]
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_rho.py from retro/facts/RHO.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "RHO"
LISTED_SYMBOL = {R(listed)}          # {exchange}, the bearer share; {nonvoting}
YAHOO_SYMBOL = "RO.SW"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); drug and diagnostics signals")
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
CURRENT_PRICE   = {close:.2f}   # CHF, {exchange} close {as_of}, as traded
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, CHF bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # shares and non-voting equity securities, millions: average diluted from 2000, all in issue before
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_REC_MARGIN = {h["prev_fy_rec_margin"]}   # profit of Roche shareholders before one-offs / sales, %, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}   # growth in local currencies in the print before, in the sheet
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no operating margin guide in numbers, so no guided step; the signal uses the latest results' change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}% in francs, operating profit {h['prev_fy_op_growth']:+.1f}%, EPS before one-offs {h['prev_fy_eps_growth']:+.1f}%; {lead_name} {lead:.0f}% of sales; {latest['period']} operating margin {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end {debt}, {h['fcf_label']} cash flow CHF {h['cf_b']:.2f}B, CHF {h['fcf_b']:.2f}B after investment, dividend CHF {dividend:.2f} a year")}
VOLUMES_TEXT    = {R(volumes)}
DATED_NOTES     = {R([n["text"] for n in notes])}
CAPITAL_RETURN  = {R(f"dividend CHF {dividend:.2f} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/RHO)")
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
