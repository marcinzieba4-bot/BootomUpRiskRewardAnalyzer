#!/usr/bin/env python3
"""
Build EMR retrospective models from the dated fact sheet (retro/facts/EMR.json).

The EMR sibling of build_hal.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with Emerson's own
signals (retro/templates/emr_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, recasts, prints, guides, notes and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's series is adjusted for the 2-for-1 split of 2006-12-12,
     before every date built, so the close is the price as traded and the window is on one share basis (the fact sheet halves every
     per-share figure published before the split),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any EMR model was built; retro/README.md, "EMR"):
  - fiscal year n ends on September 30 of calendar year n; days after it keep the last guided year's EPS until the Q4 release (the rollover rule),
  - EPS: diluted EPS from continuing operations; a year the company published without a one-off item uses that figure (the ACN rule: 2001
    without the repositioning charge, 2005 without the tax on repatriated earnings, 2012 to 2014 without the goodwill impairments and 2013's
    tax on repatriated cash, 2015 without the divestiture gains, 2017 without the first-year acquisition accounting charges, 2018 without a
    discrete tax benefit, 2019 to 2021 without restructuring costs and discrete items; the pre-tax margin of those years and quarters is taken
    before the items with a line of their own: raw 'impairment', or raw 'items' for the net of gains, separation and restructuring costs).
    From fiscal 2022 EPS and the pre-tax margins are as reported, from continuing operations (the company's figure also leaves out amortization). The history and the P/E window run the full ten years,
  - each year from the latest filing public on the date that reports it. Between two 10-Ks a filing that prints an earlier year on a new basis
    ('recasts') replaces it from its own date (2007 without the European appliance motor and pump business, May 2008; 2009 without the motors
    businesses, November 2010; 2015's net sales without Network Power and the motors, drives and power generation businesses, November 2016; the
    segments of fiscal 2017 for 2016, December 2016), and a Q4 release's full year extends the history until its 10-K,
  - current-year EPS: the midpoint of the latest EPS range for the year (a growth range is converted on the base it names: the UPS and PG
    rule); a range given only with a gain in it is used as published (the MMM and PFE rule: fiscal 2015 and 2018), but not while a range
    without it is printed (November 2021); a range that also leaves out the amortization of intangibles is not used, the reported one is (the SYK
    2014 and HON 2024 rule: fiscal 2022); a figure for the year just ended,
    published before its results, is a point (the UPS rule: October 2017); no range: the last full year's EPS stands,
  - BASE growth: a next-quarter underlying sales range where the latest release gives one (method r2's first input), else the fiscal-year
    underlying sales range (without currency and deals: the MMM organic local-currency rule), else the latest quarter's underlying growth,
  - margin step: the latest operating margin range for the year against the base the guide itself names or was given on (the ACN FY19 rule);
    for fiscal 2013 the company guides the EBIT margin without the goodwill impairment instead, for fiscal 2021 its adjusted EBIT margin ('margin_name'),
  - each guide field comes from the latest filing that states it (the WMT rule). Reported sales ranges size the segment bridge only,
  - the monthly order 8-Ks are neither prints nor signals (the COST, TGT and WMT rule for monthly releases): the latest one is shown, display only.
The kind is DURABLE: no 10-K read calls the business cyclical (the MMM and CAT rule). OFFSHORE is scoped to IT services. Any other live theme, any
event, change of name or split is refused until its encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a print in a print's week.

Usage
  python3 retro/build_emr.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_emr.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_emr.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_emr.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_emr.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_emr.py 2008-02-06
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/EMR/20*/ --no-index
"""
import argparse
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402
from build_acn import MONTHS, load_series, minus_years, weekly_dates  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "EMR.json")
ENGINE = os.path.join(HERE, "templates", "emr_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "EMR")
SYMBOL = "EMR"
SPLIT = "2006-12-12"            # Yahoo's last split; the per-share figures published before it are halved in the fact sheet
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"underlying": (-29, -11, 7, 12), "eps": (-40, -15, 10, 26), "sales": (-29, -10, 8, 16),
                     "op_margin": (-340, -160, 20, 60), "pt_margin": (-760, -370, 10, 170)}
RULE_T_UNITS = {"underlying": 1, "eps": 1, "sales": 1, "op_margin": 10, "pt_margin": 10}
RAW_KEYS = {k + s for k in ("sales", "cogs", "sga", "pt", "eps") for s in ("", "_prior")} | {"underlying_pct"}
RAW_OPT = {"impairment", "impairment_prior"}      # a goodwill impairment the release's own EPS leaves out: the pre-tax margin is taken before it
RAW_ITEMS = {"items", "items_prior"}              # the same for the net charge of several items with lines of their own (a gain is negative)
COUNT = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "underlying_pct", "underlying_quote",
              "op_margin", "op_margin_bp", "pt_margin", "pt_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "segments_note", "items_note",
              "diluted_shares_m", "net_debt_m", "net_debt_date", "capex_note", "buyback_note", "outlook", "next_print", "fy_actual"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "sales_growth", "op_margin", "pretax_margin",
            "pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
FYA_OPT = {"eps_gaap", "eps_basis"}               # the reported EPS beside the company's own figure, and what that figure leaves out
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_note", "underlying", "reported", "op_margin", "op_margin_base",
              "q_underlying", "margin_words", "margin_name", "eps_words"}
RECAST_KEYS = {"published", "source", "fy", "note", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "vintage"}
RECAST_VINTAGE_KEYS = {"business_line", "prev_fy_sales_growth", "prev_fy_op_margin", "prev_fy_pretax_margin", "prev_fy_pretax_margin_note", "tax_rate", "tax_note",
                       "groups", "groups_basis"}
NOTE_KEYS = {"published", "source", "topic", "text", "quote", "month", "total", "ends"}
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def fiscal_year(day):
    """Fiscal year n runs from October 1 of n - 1 to September 30 of n."""
    return int(day[:4]) + (day[5:7] >= "10")


def num_lit(t, as_of):
    """A number's text, with a digit separator where its decimals read as a calendar year after AS_OF's, so that the year scan sees no false one."""
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d+\.(19|20)\d\d", t) and t[-4:] > as_of[:4] else t


def rng(v, unit="%"):
    """A range in words: '5% to 7%', '-6% to -3%', '6%'."""
    lo, hi = v
    return f"{lo:g}{unit}" if lo == hi else f"{lo:g}{unit} to {hi:g}{unit}"


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            x = r.get("x")
            v = (float(r["pct"]) if "pct" in r else round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r
                 else round((x[1] / x[0] - 1) * 100 + 0.0, 2))
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(r):
    """A print's growth rates and margins from its raw published figures."""
    m = lambda x, s: x / s * 100
    om, om0 = (m(r["sales" + s] - r["cogs" + s] - r["sga" + s], r["sales" + s]) for s in ("", "_prior"))
    pm, pm0 = (m(r["pt" + s] + r.get("impairment" + s, 0) + r.get("items" + s, 0), r["sales" + s]) for s in ("", "_prior"))
    assert r["eps_prior"] > 0, "a year-ago loss needs its encoding first"
    return {"sales_b": round(r["sales"] / 1000, 4), "sales_pct": pct(r["sales_prior"], r["sales"]), "underlying_pct": r["underlying_pct"],
            "op_margin": round(om, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "pt_margin": round(pm, 2), "pt_margin_bp": round((pm - pm0) * 100 + 0.0, 1),
            "eps_q": r["eps"], "eps_q_prior": r["eps_prior"], "eps_pct": pct(r["eps_prior"], r["eps"])}


def check_print(p):
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["raw"]) in (RAW_KEYS, RAW_KEYS | RAW_OPT, RAW_KEYS | RAW_ITEMS), (p["quarter"], sorted(set(p["raw"]) ^ RAW_KEYS), "a raw field with no encoding yet")
    for k, v in derived(p["raw"]).items():
        assert abs(p[k] - v) < (0.051 if k.endswith("_bp") else 1e-9), (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and set(a) in (FYA_KEYS, FYA_KEYS | FYA_OPT) and a["fy"] == p["fy"] and a["eps_normalized"] > 0, (p["quarter"], "fy_actual")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert as_of >= SPLIT and retro_tool.split_factor(chart, as_of) == 1.0 and not [x for x in facts["splits"] if x["published"] <= as_of], \
        "a split needs its encoding first"
    px = raw
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    for k in ("events", "company_names"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (k, "needs its encoding first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]
    for k in ("eps", "shares"):                    # the split: every figure published before it is converted once, every later one not at all
        for y, d in h[f"{k}_detail"].items():
            f = d["divided_by"] if k == "eps" else d["times"]
            assert f == (2 if facts["sources"][d["source"]]["published"] < SPLIT else 1), (k, y, "split basis")
            v = d["printed"] / f if k == "eps" else d["printed_m"] * f
            assert abs(v - h["eps_normalized" if k == "eps" else "diluted_shares_m"][y]) < 1e-3, (k, y, "differs from its printed figure")
    years_in = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(years_in(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # an earlier year on a new basis, from its own date until a later 10-K reports the year
    h = {**h, "extended": ""}
    company = {y: d["gaap"] for y, d in h["eps_detail"].items() if d["basis"] != "GAAP"}      # the company's figure: the reported one beside it
    recast_ids = []
    for x in facts["recasts"]:
        assert set(x) <= RECAST_KEYS and set(x.get("vintage", {})) <= RECAST_VINTAGE_KEYS, (x["source"], "a recast field with no encoding yet")
        if h["published"] < x["published"] <= as_of:
            y = str(x["fy"])
            assert x["fy"] in years_in(h), (x["source"], y, "recasts a year outside the history")
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                if k in x:
                    h[k] = {**h[k], y: x[k]}
            h.update(x.get("vintage", {}))
            h["normalization"] += f"; {x['note']}"
            recast_ids.append(x["source"])
    # a Q4 print's full-year actuals extend the history from its release to the next 10-K; the ten fiscal years to the latest one stay
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "a Q4 print needs its full-year actuals")
        if a and a["fy"] > max(years_in(h)):       # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                h[k] = {yy: v for yy, v in {**h[k], y: a[k]}.items() if int(yy) > a["fy"] - 10}
            h.update(fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], prev_fy_op_margin=a["op_margin"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"], normalization=f'{h["normalization"]}; {y} ${money(a["eps_normalized"])}'
                     + (f', the company\'s own figure {a["eps_basis"]} (${a["eps_gaap"]:.2f} reported)' if "eps_gaap" in a else ""),
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
            if "eps_gaap" in a:
                company[y] = a["eps_gaap"]
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["underlying_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    last_fy = max(eps_hist)
    assert sorted(eps_hist) == sorted(rev) == sorted(shares) == list(range(last_fy - 9, last_fy + 1)), (as_of, "ten consecutive years")
    cur_fy = last_fy + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} FY{(latest['fy'] + (latest['q'] == 4)) % 100:02d}"

    # ── guides for the current fiscal year, each field from the latest filing that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) <= GUIDE_KEYS and ("op_margin" in g) == ("op_margin_base" in g), (g["source"], "a guide field with no encoding yet")
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, gu, gr, gm, gw = (stated(k) for k in ("eps_guide", "underlying", "reported", "op_margin", "margin_words"))
    gx, mname = stated("eps_words"), gm.get("margin_name", "operating margin") if gm else "operating margin"
    gq = next((g for g in reversed(guides) if g.get("q_underlying", {}).get("quarter") == next_q), None)
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 4)
        eps_fig = f"${money(lo)}-{money(hi)}"
        eps_label = f"{fy_e}: the {ge['doc']}'s {eps_fig} ({ge['eps_note']}), midpoint ${money(eps_now)}"
    else:
        eps_now, eps_fig = eps_hist[last_fy], None
        eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} from continuing operations stands"
        if str(last_fy) in company:
            eps_label += f", the company's own figure (${company[str(last_fy)]:.2f} reported)"
    if gq:
        fwd, fwd_period, fwd_short = gq["q_underlying"]["pct"], next_q, f"{next_q[:2]} underlying guide"
        fwd_label, fwd_note = f"{next_q} underlying sales guide", f"the {gq['doc']}'s range for the next quarter, without currency and deals"
    elif gu:
        fwd, fwd_period, fwd_short = gu["underlying"], fy_now, f"{fy_now} underlying guide"
        fwd_label, fwd_note = f"{fy_now} underlying sales guide", f"the {gu['doc']}'s range for the year, without currency and deals (no next-quarter guide)"
    else:
        fwd, fwd_period, fwd_short = [latest["underlying_pct"]] * 2, latest["quarter"], f"{latest['quarter'][:2]} underlying sales"
        fwd_label, fwd_note = f"no {fy_now} sales guide, {latest['quarter']} underlying sales growth", "no guide in numbers: the latest quarter's underlying growth as the release states it"
    if gm:
        margin_base, prev_margin, margin_guided = round(sum(gm["op_margin"]) / 2, 3), gm["op_margin_base"][0], True
        margin_note = f"midpoint of {rng(gm['op_margin'])} ({gm['doc']})"
        prev_note = f"the guide's base: {gm['op_margin_base'][1]}"
    else:
        margin_base = prev_margin = h["prev_fy_op_margin"]
        margin_guided = False
        margin_note = "no margin guide in numbers, so no guided step; the signal uses the latest quarter's change"
        prev_note = f"{h['fy_label']} net sales less cost of sales and SG&A, on net sales"
    bridge = gr["reported"] if gr else gu["underlying"] if gu else fwd
    bridge_label = (f"{fy_now} reported sales guide {rng(bridge)} ({gr['doc']}), midpoint" if gr else f"{fwd_label}, applied to the year")
    bits = ([f"EPS {eps_fig} ({ge['doc']})"] if ge else ["no EPS guide in numbers" + (f" ('{gx['eps_words']}', {gx['doc']}, in words)" if gx else "")]) + \
        ([f"underlying sales {rng(gu['underlying'])} ({gu['doc']})"] if gu else ["no underlying sales guide"]) + \
        ([f"{next_q} underlying sales {rng(gq['q_underlying']['pct'])} ({gq['doc']}), used for BASE"] if gq else []) + \
        ([f"reported sales {rng(gr['reported'])} ({gr['doc']}), the segment bridge only"] if gr else []) + \
        ([f"{mname} {rng(gm['op_margin'])} ({gm['doc']}), against {gm['op_margin_base'][0]:.2f}%"] if gm else []) + \
        ([f"operating margin '{gw['margin_words']}' ({gw['doc']}), in words: no step"] if gw and not gm else [])
    guide_text = f"{fy_now} guide: " + "; ".join(bits)
    # the sheet's notes, display only: the latest monthly orders, and an agreed purchase until its end is public
    notes = [x for x in facts["notes"] if x["published"] <= as_of]
    assert all(set(x) <= NOTE_KEYS and x["topic"] in ("deal", "orders") for x in notes), "a note with no encoding yet"
    orders = [x for x in notes if x["topic"] == "orders"][-1:]
    deal = [x for x in notes if x["topic"] == "deal"][-1:]
    shown = orders + [x for x in deal if not x.get("ends")]
    orders_text = "; ".join(f"{x['text']} ({x['source']}, {x['published']}, display only)" + (f": '{x['quote'].rstrip('.')}'" if "quote" in x else "") for x in shown)

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend = round(d_["quarterly"] * 4, 4)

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
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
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

    # ── era-dependent text: no disruption theme in scope for a diversified industrial ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Emerson's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers a diversified industrial on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    activity = f"Segment sales: {latest['segments_note']}; {latest['items_note']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company_, exchange = h["company"], h["exchange"]
    ids = list(h["sources"]) + recast_ids + [p["source"] for p in prints] + [public[i - 1]["source"]] + [g["source"] for g in guides] + [d_["source"]] + [x["source"] for x in shown]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company_} common stock ({exchange}: {h['symbol']}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "underlying_pct", "op_margin", "op_margin_bp", "pt_margin", "pt_margin_bp",
                                     "eps_q", "eps_q_prior", "eps_pct")}
    fy_rev = rev[last_fy] * (1 + sum(bridge) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
EMR Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company_} ({exchange}: {h["symbol"]})  ·  {h["business_line"]}
Generated by retro/build_emr.py from retro/facts/EMR.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{h["symbol"]}"   # the listing on AS_OF
COMPANY     = {R(company_)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); diversified industrial signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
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
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # net sales, USD bn
SHARES_HIST   = {R(shares)}   # average diluted shares, millions, on the share basis after the 2006 split
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # {mname}, {prev_note}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["fy_label"]} pretax margin, {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(f"{mname.split(' without')[0].replace('operating', 'Operating')}, guided step" if margin_guided else "Operating margin change")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_UND        = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}
FY_MARGIN_BASE  = {margin_base}   # {margin_note}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(bridge_label)}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, " + ", ".join(f"{n} {g:+.1f}%" if g is not None else f"{n} new" for n, _, g in h["groups"]) + f"; {latest['quarter']} underlying sales {latest['underlying_pct']:+g}%")}
BALANCE_TEXT    = {R(f"Net {'debt' if latest['net_debt_m'] >= 0 else 'cash'} ${abs(latest['net_debt_m']) / 1000:.2f}B at {latest['net_debt_date']} ({'borrowings less cash and equivalents' if latest['net_debt_m'] >= 0 else 'cash and equivalents less borrowings'}), dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
ORDERS_TEXT     = {R(orders_text)}
CAPITAL_RETURN  = {R(f"a dividend of ${dividend:.2f} a year; {latest['buyback_note']}")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live theme covers an industrial"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = "{COUNT[len(h["groups"])]} segments sell\\n  to different end markets: the bear needs most of them to fall together."
CATALYST_3      = {R(f"(3) The {fy_now} outlook — " + (f"EPS {eps_fig} ({ge['doc']})" if ge else "no EPS guide in numbers") + f"; the {latest['quarter']} release: '{latest['outlook'].strip('“”').rstrip('.')}'")}
CATALYST_4      = {R(f"(4) Capital expenditures — {latest['capex_note']}")}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], "none"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/EMR)")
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
        print(f"{d}  {tag:<46}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
