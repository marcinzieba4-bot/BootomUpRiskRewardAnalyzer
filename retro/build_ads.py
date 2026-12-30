#!/usr/bin/env python3
"""
Build ADS retrospective models from the dated fact sheet (retro/facts/ADS.json).

adidas AG (Xetra: ADS, euros; Yahoo ADS.DE): the RHO builder on Xetra trading days (retro method r2) with a sporting goods company's
facts and NKE's choice of signals. For each as-of date the builder
  1. selects only the history vintage, prints, outlooks, dividends and notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "ADS"):
  - EPS is diluted EPS as published, from continuing operations for 2004 and 2005, per share after the split of June 2006,
  - current-FY EPS: the midpoint of the latest range in euros (Annual Report 2009 on); before, every target was a growth rate or a one-sided bound
    ("at least 15 %"), so none gives a field and the last full year's stands,
    or, from 2014, a net income outlook in euros (or as growth on a base stated in euros) over the latest printed diluted share count,
  - forward revenue growth: the year's outlook where it is in figures (2016 and 2017); otherwise, as outlooks are words, the latest currency-neutral
    sales growth, for the months of the year so far,
  - guided margin step: the operating margin named as a level ("approaching 10.0%") or a range (its midpoint), from the last full year's; a bound gives none ("at least", "up to"),
    and the last figure stands; an outlook for the business without the units to be sold steps from the base the company states for it,
  - an outlook the company says it cannot give (2020) voids the year's earlier fields ('withdrawn'); an outlook in words without Reebok (2021) applies the
    growth so far to the sales base the company states,
  - 2012 enters without its goodwill impairment, the company's own figure; order backlogs have had no figure since the Annual Report 2009: not reported,
  - a distorted year without a published figure (2022: one-off costs above the net income) and a loss (2023) leave the EPS history and their days the P/E window
    ('eps_excluded'); revenue and shares stay, and the last year in the history stands as the current one's EPS; an operating profit outlook in euros (2023 on) is text,
  - from the annual results of 2021 a vintage comes from the results release; the annual report's words count from its file's date ('report_texts', 'theme_reads'),
  - a print is an annual report or a release of the year so far; an annual report is the Q4 print and the vintage at once,
  - a date whose latest published print was not reached is refused (UNREACHED, from the fact sheet's 'unreached_prints'),
  - Yahoo's rows without volume (exchange holidays) are no trading days.

  python3 retro/build_ads.py --weekly 2008-01-01 2009-12-31; python3 retro/build_ads.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_ads.py --weekly 2014-01-06 2017-12-31; python3 retro/build_ads.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_ads.py --weekly 2022-01-03 2026-12-18
  python3 retro/build_ads.py --weekly 2026-12-21 2026-12-27
  python3 retro/build_ads.py --gate-md          # staging/retrospective/ADS/GATE.md
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ADS/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "ADS.json")
ENGINE = os.path.join(HERE, "templates", "ads_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ADS")
SYMBOL = "ADS.DE"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
YAHOO_FACTORS = {"2006-06-06": 4.0}   # the factors Yahoo books on ADS.DE: any other needs its encoding first
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"backlog": (-3, 1, 5, 9), "gross_margin": (-740, -360, 20, 230), "sales_cn": (1, 5, 10, 14), "inventory_gap": (35, 15, -5, -29), "op_margin": (-410, -190, 30, 110)}
RULE_T_KEYS = {"backlog": (1, False), "gross_margin": (10, False), "sales_cn": (1, False), "inventory_gap": (1, True), "op_margin": (10, False)}  # (unit, lower is better)
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "span", "sales_b", "sales_pct", "cn_pct", "backlog_pct", "gross_margin", "gross_margin_bp",
              "op_margin", "op_margin_bp", "inventory_pct", "inventory_gap", "eps", "eps_prior", "eps_pct", "shares_m", "margin_guide", "next_print", "also"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "words"}
GUIDE_FIELDS = {"eps", "op_margin", "sales_cn"}      # numeric fields, each a [low, high] range; one figure named as a level is both
# what stands beside a field: the net income outlook (EUR millions) and the share count behind 'eps', the sales and margin bases of an outlook without the units to be sold
# 'withdrawn': the company says that it can give no outlook for the year, which voids every field given before
GUIDE_EXTRAS = {"ni_m", "ni_shares_m", "sales_base_b", "op_margin_base", "op_margin_base_note", "withdrawn"}
NOTE_KEYS = {"kind", "published", "source", "text"}
NOTE_KINDS = ("prelim", "buyback", "reebok", "next_year", "ashworth", "bond", "shares", "goodwill", "india", "chelsea", "rockport", "golf", "hockey", "perimeter", "deal",
              "tax", "trademark", "supply", "leases", "corona", "loan", "reebok_sale", "yeezy", "russia", "oneoff", "ceo", "tariff")
NOTES_EXPIRE = "2010-01-01"      # from the Annual Report 2009 on, a note lasts until the next annual report, as a 10-K's wording does (method r2)
THEME_SCOPES = {"CLOUD": "on-premise hardware, storage and databases", "ECOMMERCE": "physical retail", "STREAMING": "linear television", "ENERGY_TRANSITION": "oil, gas and coal",
                "EV": "combustion-engine vehicles and their suppliers", "CRYPTO": "payment networks and banks",
                "GENAI": "software seats, IT services, professional information and education content", "GLP1": "snacks, beverages and some medical devices"}      # what each live theme beside OFFSHORE displaces
# the template's wording of 2008-2009 that later reports do not bear out, replaced in the models of the Annual Report 2009 and later vintages
LATER_WORDING = (("North America and Reebok shrink", "Demand weakens in large markets"),)
SOURCE_KEYS = ("published", "filed", "title", "url", "supports")


def load_series(symbol):
    """{date: (high, low, close)}; for ADS.DE only the days with volume (Yahoo repeats the last close on exchange holidays)."""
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


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions, the year before first), or the growth the company states."""
    if k in ("backlog", "sales_cn"):
        return r["stated"]
    if k == "inventory_gap":
        (i0, i1), (a0, a1) = r["inventories_m"], r["sales_m"]
        return round((i1 / i0 - a1 / a0) * 100, 2)
    (a0, a1), (p0, p1) = r["sales_m"], r["profit_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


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
    r = p["raw"]
    m = lambda k, i: r[k][i] / r["sales"][i] * 100
    pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
    want = {"sales_b": r["sales"][0] / 1000, "sales_pct": pct(*r["sales"]), "gross_margin": round(m("gross", 0), 2), "gross_margin_bp": round((m("gross", 0) - m("gross", 1)) * 100, 1),
            "op_margin": round(m("op", 0), 2), "op_margin_bp": round((m("op", 0) - m("op", 1)) * 100, 1), "inventory_pct": pct(*r["inv"]),
            "inventory_gap": round((r["inv"][0] / r["inv"][1] - r["sales"][0] / r["sales"][1]) * 100, 1), "eps": r["eps"][0], "eps_prior": r["eps"][1],
            "eps_pct": pct(*r["eps"]) if r["eps"][1] > 0 else None}      # no rate from a loss a year before
    if "inv_kept_pct" in r:      # a business held for sale is out of the latest inventories only: the stated growth of those kept, against the same sales
        want.update(inventory_pct=r["inv_kept_pct"], inventory_gap=round(r["inv_kept_pct"] - (r["sales"][0] / r["sales"][1] - 1) * 100, 1))
    for k, v in want.items():
        assert p[k] == v or (v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def check_price_basis(facts, px, as_of):
    """The prices must be as traded: the year-end prices the annual reports print (per share after the split of June 2006, as is every
    date of the series)."""
    pb = facts["price_basis"]
    last = {}
    for d in sorted(px):
        last[d[:4]] = px[d][2]
    for src, years in pb["year_end"].items():
        if facts["sources"][src]["published"] <= as_of:
            for y, want in years.items():
                assert abs(last[y] - want) < pb["tolerance"].get(y, 0.011), (y, "the ADS.DE year-end price is not as traded", last[y], want)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Xetra trading day")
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
    for k in ("events", "distributions", "company_names"):
        if [x for x in facts[k] if x["published"] <= as_of]:
            sys.exit(f"{as_of}: the ADS builder has no encoding for {k} yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["revenue_eur_b"]}      # every year reported, also one out of the EPS history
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
    prev = (public[i - 1]["cn_pct"], public[i - 1]["span"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    gone = sorted(int(y) for y in h.get("eps_excluded", {}))      # a distorted year or a loss (method r2): out of the EPS history and the P/E window
    assert reported(h) - set(eps_hist) == set(gone), (as_of, "a year without EPS needs its reason")
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlook for the current fiscal year: words, a one-sided bound or a range for the gross margin (a component): no field ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_FIELDS | GUIDE_EXTRAS, (g["doc"], "a guide field with no encoding yet")
        if "ni_m" in g:
            assert g["eps"] == [round(x / g["ni_shares_m"], 2) for x in g["ni_m"]], (g["doc"], "the EPS differs from the net income outlook over the shares")
    ga = guides[-1] if guides else None
    last_no = max((i for i, g in enumerate(guides) if g.get("withdrawn")), default=-1)
    field = {k: next((g for g in reversed(guides[last_no + 1:]) if k in g), None) for k in GUIDE_FIELDS}      # the last numeric range of each field stands, unless the outlook was withdrawn
    eps_now = eps_hist[last_fy]                    # the last full year's EPS stands (the rollover rule)
    eps_label = f"{fy_e}: no EPS target in euros, FY{last_fy % 100:02d}'s €{money(eps_now)} diluted stands"
    after = [f"FY{y % 100:02d}" for y in gone if y > last_fy]
    if after:
        eps_label += f" ({' and '.join(after)} left out of the EPS history)"
    if field["eps"]:
        lo, hi = field["eps"]["eps"]
        eps_now = round((lo + hi) / 2, 4)
        ge = field["eps"]
        eps_label = f"{fy_e}: midpoint of the €{lo:.2f} to €{hi:.2f} range ({ge['doc']})" if lo != hi else f"{fy_e}: the outlook of around €{lo:.2f} ({ge['doc']})"
        if "ni_m" in ge:
            n0, n1 = ge["ni_m"]
            eps_label = (f"{fy_e}: " + (f"midpoint of €{lo:.2f} to €{hi:.2f}, the net income outlook of €{n0:,.0f}M to €{n1:,.0f}M" if n0 != n1 else f"€{lo:.2f}, the net income outlook of around €{n0:,.0f}M")
                         + f" over {ge['ni_shares_m']:.1f}M diluted shares, the latest count printed ({ge['doc']})")
    fwd = [latest["cn_pct"]] * 2
    fwd_label = f"no {fy_now} sales outlook in numbers, currency-neutral sales growth in the {latest['span']}"
    fwd_short, fwd_period = f"{latest['span']}, currency-neutral", latest["span"]
    fwd_kind = f"no sales outlook in numbers: currency-neutral sales {latest['cn_pct']:+g}% in the {latest['span']}, as stated"
    fy_rev_label = f"currency-neutral sales growth in the {latest['span']}, applied to the year"
    rev_base = last_rev
    if field["sales_cn"]:                          # the year's sales outlook in figures: the forward guide of method r2
        gs = field["sales_cn"]
        fwd = list(gs["sales_cn"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales outlook, currency-neutral ({gs['doc']})", f"{fy_now} sales outlook, currency-neutral", f"{fy_now} outlook"
        fwd_kind = f"the {fy_now} sales outlook, currency-neutral ({gs['doc']})"
        fy_rev_label = f"the {fy_now} sales outlook, currency-neutral"
        if "sales_base_b" in gs:
            rev_base = gs["sales_base_b"]
            fy_rev_label += f", {fwd[0]:g}% to {fwd[1]:g}% on the €{rev_base:.2f}B of {last_fy} without the units being sold"
    elif ga and "sales_base_b" in ga:              # an outlook in words on the business without the units to be sold: the growth applies to its stated base
        rev_base = ga["sales_base_b"]
        fy_rev_label += f", on the €{rev_base:.2f}B of {last_fy} without the units being sold"
    fy_rev_b = rev_base * (1 + sum(fwd) / 200)
    guide_use = f"the {latest['margin_guide']}% operating margin is the guided step, no other field" if latest["margin_guide"] is not None and latest["fy"] == cur_fy else "no field filled"
    margin_guide = latest["margin_guide"] if latest["fy"] == cur_fy else None      # a level named by the latest print for the current year
    if field["op_margin"]:
        margin_guide = round(sum(field["op_margin"]["op_margin"]) / 2, 2)
        guide_use = f"the {margin_guide:g}% operating margin is the guided step" + (", the EPS range's midpoint the current-year EPS" if field["eps"] else "")
    if field["sales_cn"] or (field["eps"] and "ni_m" in field["eps"]):      # say which figure fills which field
        frm = lambda k: "" if field[k] is ga else f" of the {field[k]['doc']}"      # an older figure that still stands names its document
        guide_use = "; ".join(x for x in (
            f"the {margin_guide:g}% operating margin{frm('op_margin')} is the guided step" if field["op_margin"] else "",
            ("the net income outlook over the diluted shares is the current-year EPS" if "ni_m" in field["eps"] else "the EPS range's midpoint is the current-year EPS") if field["eps"] else "",
            f"the sales growth in figures{frm('sales_cn')} is BASE's" if field["sales_cn"] else "") if x)
    guide_text = f"{fy_now} outlook ({ga['doc']}): {ga['words']} ({guide_use})" if ga else f"{fy_now}: no outlook yet"
    margin_guided = margin_guide is not None
    fy_margin_base = margin_guide if margin_guided else h["prev_fy_op_margin"]
    margin_from, margin_from_note = h["prev_fy_op_margin"], h["prev_fy_op_margin_note"]
    if field["op_margin"] and "op_margin_base" in field["op_margin"]:      # the base the company states for the business it keeps (the ACN rule for a restated base)
        margin_from, margin_from_note = field["op_margin"]["op_margin_base"], field["op_margin"]["op_margin_base_note"] + f"; {h['prev_fy_op_margin']}% as reported"
    # the latest dated note of each kind: the share buyback, Reebok, the words for the year after, Ashworth
    kinds = {}
    for n in facts["notes"]:
        assert set(n) == NOTE_KEYS and n["kind"] in NOTE_KINDS, (n, "a note with no encoding yet")
        if n["published"] <= as_of and not (h["published"] >= NOTES_EXPIRE and n["published"] < h["published"]):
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
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"]) and fy(d) not in gone]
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Cancelled orders, discounts to clear stock and a weaker Reebok drive the\n  decline; the bear needs the adidas brand to stop covering them.")
    if h["published"] >= NOTES_EXPIRE:
        key_tail = "Cancelled orders and discounts to clear stock would drive a decline; the\n  bear needs growth in the emerging markets and own shops to stop covering it."
    theme_summary = "no disruption theme has dated evidence"
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    # a theme the company's own risk report names as a risk to its business is on the watch list (the NKE and LOW rule: company-acknowledged, no market read)
    # a theme that goes live inside a later range is read on the words of the annual report in force first
    reads = {t["theme"]: t for t in facts.get("theme_reads", []) if t["published"] <= as_of}
    assert all(k == "OFFSHORE" or (k in THEME_SCOPES and k in reads and reads[k]["applies"] is False) for _, k, _ in live), (
        as_of, "read the live themes on the company's own documents first", live)
    words = [t for t in facts.get("report_texts", []) if t["published"] <= as_of]      # the words of the latest annual report whose file is public (the results came out before it)
    if words:
        h["why"] = words[-1]["why"]
    scoped = "OFFSHORE is scoped to IT services"
    named = [k for _, k, _ in live if k != "OFFSHORE"]
    watched = [reads[k] for k in named if "watch" in reads[k]]
    if watched:
        named.sort(key=lambda k: "watch" in reads[k])      # the theme on the watch list is named last
    for i, k in enumerate(named):
        scoped += f"{' and' if len(named) == 1 else ';'} {k} to {THEME_SCOPES[k]}{';' if len(named) == 1 else ':'} {reads[k]['text']}"
    why = (h["why"] + f"; no disruption theme in the registry is live for a sporting goods company on this date ({scoped}), "
           "so the watch list is empty")
    if watched:
        (t,) = watched
        w = t["watch"]
        assert t["theme"] == "ECOMMERCE", (t["theme"], "no watch-list wording yet")
        why = h["why"] + f"; ECOMMERCE is on the watch list, acknowledged by the company; no other disruption theme in the registry is live for a sporting goods company on this date ({scoped})"
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "ecommerce"
        watch = [{"theme": "ECOMMERCE", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the {w['doc']} says that {w['risk']}, and that failing to adjust to it could cost sales and profit. At the same time {w['offering']}. "
                             f"The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ECOMMERCE) only if dated evidence shows the market pricing "
                             "the shift away from physical retail into adidas's own sales specifically.")}]
        factors = [(f"Digital commerce: {w['offering']}", 0.2, 0.10), (f"Shift to digital commerce ({w['doc']}): {w['risk']}", -0.2, 0.10)]
        sig_name, trigger = "E-commerce: net effect on wholesale and store sales", "Shoppers leave physical retail faster than adidas's own online sales grow"
        theme_summary = "e-commerce is live and company-acknowledged; no dated evidence ties the multiple to it"
    cat3 = f"(3) The {fy_now} outlook: {ga['words']} ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    doc = next((x for x in ("annual report", "half-year report") if latest["release"].endswith(x)), "release")
    cat4 = (f"(4) Inventories — {latest['inventory_pct']:+.1f}% at the end of the {latest['span']}, against sales {latest['sales_pct']:+.1f}% in euros; the {doc} gives no order backlog figure"
            if latest["backlog_pct"] is None else
            f"(4) Order backlogs — the adidas brand {latest['backlog_pct']:+g}% currency-neutral at the end of the {latest['span']}, against inventories "
            f"{latest['inventory_pct']:+.1f}% (sales {latest['sales_pct']:+.1f}% in euros)")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "public by" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(first trading day on the {same_day[-1]['quarter']} print)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [x for p in prints for x in [p["source"], *p.get("also", [])]] + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + [n["source"] for n in notes] + [reads[k]["source"] for k in named] + [t["source"] for t in words[-1:]])
    sources = [dict(id=i, **{k: facts["sources"][i][k] for k in SOURCE_KEYS}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, ADS.DE (Xetra, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/ADS.DE/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "span", "sales_b", "sales_pct", "cn_pct", "backlog_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp",
                   "inventory_pct", "inventory_gap", "eps", "eps_prior", "eps_pct")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    volumes = f"Order backlogs: no figure in the {doc}; inventories {latest['inventory_pct']:+.1f}%" if latest["backlog_pct"] is None else f"Order backlogs: the adidas brand {latest['backlog_pct']:+g}% currency-neutral at the end of the period, as stated; inventories {latest['inventory_pct']:+.1f}%"
    lead_name, lead_v = max(((n, v) for n, v, _ in groups), key=lambda x: x[1])
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    debt = f"{h.get('debt_label', 'net borrowings')} €{h['net_debt_b']:.2f}B" if h["net_debt_b"] >= 0 else f"net cash €{-h['net_debt_b']:.2f}B"
    if h["published"] >= NOTES_EXPIRE:
        for old, new in LATER_WORDING:
            assert engine.count(old) == 1, old
            engine = engine.replace(old, new)
    if latest["eps_pct"] is None:      # a loss a year before: no rate
        old = """({L['eps_pct']:+.1f}%)"""
        assert engine.count(old) == 1, old
        engine = engine.replace(old, "(a loss a year before)")
    by = "brand sales"
    if h.get("group_kind") == "market":      # one brand is left: the bridge splits sales by the markets of the accounts
        by = "sales by market"
        assert engine.count("{'Brand':<24}") == 1
        engine = engine.replace("{'Brand':<24}", "{'Market':<24}")
    eps_growth = h.get("eps_growth_text") or f"diluted EPS {h['prev_fy_eps_growth']:+.1f}%"      # no rate to or from a loss
    div_text = f"dividend €{dividend:.2f} a year" if dividend else "dividend payments suspended"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ads.py from retro/facts/ADS.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "ADS"
LISTED_SYMBOL = {R(listed)}          # {exchange}
YAHOO_SYMBOL = "ADS.DE"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); sporting goods signals")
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
CURRENT_PRICE   = {close:.2f}   # EUR, {exchange} close {as_of}, as traded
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, EUR bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # shares, millions: average diluted from 2002, all in issue before
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {margin_from}   # operating margin, {margin_from_note}
CHECK_NET_MARGIN = {h["prev_fy_net_margin"]}   # net income attributable to shareholders / sales, %, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}   # currency-neutral sales growth in the print before, in the sheet
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {'an operating margin named as a level: the guided step from the last full year' if margin_guided else 'no operating margin guide as a level, so no guided step; the signal uses the change of the period'}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}% in euros, operating profit {h['prev_fy_op_growth']:+.1f}%, {eps_growth}; {lead_name} {lead:.0f}% of {by}; {latest['span']} gross margin {latest['gross_margin']:.1f}% ({latest['gross_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end {debt}, {h['fcf_label']} operating cash flow €{h['cf_b']:.2f}B, €{h['fcf_b']:.2f}B after investment, {div_text}")}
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


def gate_md(facts, raw, start="2008-01-01", end="2026-12-27"):
    """GATE.md: every weekly date and the reason it is refused, or that it is built."""
    every = _weekly_dates(start, end, sorted(raw), facts["prints"] + facts["unreached_prints"])
    rows = [(d, unreached(facts, d)) for d in every]
    no = sum(bool(g) for _, g in rows)
    out = ["# ADS: the buildability gate", "",
           "Generated by `retro/build_ads.py --gate-md` (retro/README.md, \"ADS\"). Each weekly date (Xetra's trading days: the week's last, or in a results week the first after the",
           "report) and the reason it is refused, or that its model is in this folder. Every refusal is data reachability: the latest print or outlook",
           "published by then is in a document that no permitted source holds, and a model would have named an older one as the latest.", "", f"{len(rows)} weekly dates: {len(rows) - no} built, {no} refused.", "",
           "| Print not reached | Released | Counts from | Dates refused |", "|---|---|---|---:|"]
    out += [f"| {u['what']} | {u['released']} | {u['published']} | {sum(g is u for _, g in rows)} |" for u in facts["unreached_prints"]]
    out += ["", "```"] + [f"{d}  " + (f"refused: the {g['what']} of {g['released']} were not reached" if g else "built") for d, g in rows] + ["```", ""]
    with open(os.path.join(OUT, "GATE.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out))
    print(f"GATE.md: {len(rows)} weekly dates, {no} refused")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ADS)")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: every weekly date of 2008-2026, refused or built")
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series(SYMBOL), load_series("^GSPC")
    if a.gate_md:
        gate_md(facts, raw)
        return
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
