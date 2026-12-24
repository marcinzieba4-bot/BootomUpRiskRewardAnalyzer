#!/usr/bin/env python3
"""
Build SAP retrospective models from the dated fact sheet (retro/facts/SAP.json).

SAP AG, from July 2014 SAP SE (Xetra: SAP, euros; Yahoo SAP.DE): retro method r2 with the encodings of the European precedents (Xetra days, 20-F and 6-K dates) and of the
software ones (a full-year revenue range at constant currencies, an operating margin range). For each date the builder
  1. selects only the history vintage, prints and outlooks whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "SAP"):
  - EPS is diluted EPS as published, each year from the latest 20-F public on AS_OF that prints it: U.S. GAAP (from continuing operations where a 20-F prints
    it) until the FY2009 20-F, then IFRS from FY2006 and U.S. GAAP before; years printed before the bonus shares of December 2006 are divided by four,
  - the fiscal year is the calendar year,
  - current-FY EPS: no outlook gives one, so the last full year's stands (the rollover rule),
  - forward revenue growth: the outlook's range for software and software-related service revenue at constant currencies, or the range its margin outlook is
    based on; without either, or once a one-sided bound ("at least 10%") has replaced the range, the latest quarter's growth of the same line at constant
    currencies,
  - guided margin step: the outlook's operating margin range against the margin it names for the year before; charges whose size in margin points the outlook
    states are left out (a guide given with and without an item); an operating profit outlook in euros gives no margin,
  - a release made on a weekly date is used only with evidence that it was out before that day's close,
  - CLOUD, once live, goes on the watch list with the words of the 20-F in force (company-acknowledged, no market read): text only,
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION, once live, are read on the 20-F in force as scoped to businesses SAP does not run: text only,
  - an outlook or a print whose line is no longer software and software-related service revenue names its own ("line": cloud and software revenue, 2015 on),
  - a release that recasts the last full year for a discontinued operation is a history vintage of its own from its day (April 2023, Qualtrics),
  - a change of company name applies from the filing that announces it ("company_names"),
  - prices: the series' closes before 2000-01-03 carry the split of June 2000 twice and not the bonus shares; the fact sheet's factor puts them right.

Output goes to staging/retrospective/SAP until the series is added to the archive (--out archive/retrospective/SAP).

Usage
  python3 retro/build_sap.py --weekly 2008-01-01 2026-12-18      (one range at a time: retro/README.md, "SAP")
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SAP/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "SAP.json")
ENGINE = os.path.join(HERE, "templates", "sap_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SAP")
SYMBOL = "SAP.DE"                     # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"software": (-30, -11, 7, 27), "support": (-1, 6, 13, 44), "sales": (-22, -5, 12, 23), "services": (-35, -14, 7, 27),
                     "op_margin": (-1200, -530, 140, 510)}
RULE_T_KEYS = {"software": 1, "support": 1, "sales": 1, "services": 1, "op_margin": 10}      # rounding unit; higher is better
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "software_pct", "support_pct", "services_pct",
              "ssrs_pct", "op_margin", "op_margin_bp", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "eps_basis", "shares_m", "shares_basis",
              "ssrs_cc_pct", "ssrs_note", "factors_note", "next_print", "fy_actual", "line"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "words", "growth", "growth_quote", "margin", "margin_quote", "margin_base", "margin_base_note", "margin_item_pp",
              "reading", "growth_ends", "hour", "line"}
NAME_KEYS = {"published", "source", "name", "note"}
SHORT_LINE = {"software and software-related service revenue": "software and support", "cloud and software revenue": "cloud and software"}      # as the scenario text names them
PUBLIC = "public by that day's Xetra close"      # the evidence a release needs to meet the close of its own day
DIVIDEND_KEYS = {"published", "source", "fy", "annual", "note"}
# engine comments that name the accounts of the annual report in force: (U.S. GAAP reports, IFRS reports)
ENGINE_ACCOUNTS = [("(U.S. GAAP income before income taxes, so the check runs above EPS by the small minority share)",
                    "(profit before tax, so the check runs above EPS by the small minority share)")]
ENGINE_LINE = 'print(f"  software and software-related service revenue {L'


def fiscal_year(day):
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures (EUR millions: the year before, the year)."""
    if k != "op_margin":
        a, b = r[k + "_m"]
        return round((b / a - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["sales_m"], r["profit_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


def rule_t(rt):
    """Rule T thresholds from the annual values (re-derived from the raw figures): XBULL best, BULL median, BASE worst, BEAR one
    median-to-worst step beyond the worst; rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, unit in RULE_T_KEYS.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, False), (k, "the fact sheet's unit or direction differs")
        for y, r in rt[k]["raw"].items():
            assert rule_t_value(k, r) == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        assert n >= 2, (k, "rule T needs at least two annual values")
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        r = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (r(v[0] + (v[0] - med)), r(v[0]), r(med), r(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda x: round((x[0] / x[1] - 1) * 100 + 0.0, 1)
    want = {"sales_b": round(r["sales_m"][0] / 1000, 3), **{k + "_pct": g(r[k + "_m"]) for k in ("sales", "software", "support", "services", "ssrs")}}
    for k, a in (("op_margin", "op_m"), ("pretax_margin", "pretax_m")):
        x, x0 = (r[a][i] / r["sales_m"][i] * 100 for i in (0, 1))
        want.update({k: round(x, 2), k + "_bp": round((x - x0) * 100, 1)})
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def check_price_basis(facts, px, as_of):
    """The closes must give the yearly high and low close (within the stated tolerance) and the single closes that the reports public on AS_OF print."""
    pb = facts["price_basis"]
    public = lambda x: facts["sources"][x["source"]]["published"] <= as_of
    for y, v in pb["yearly_close_high_low"].items():
        if public(v):
            c = [x[2] for d, x in px.items() if d[:4] == y]
            for a, b in ((max(c), v["high"]), (min(c), v["low"])):
                assert abs(a - b) <= max(0.0061, v["tolerance"] * b), (y, "the SAP.DE prices are not the ordinary share's", a, b)
    for d, v in pb["single_closes"].items():
        assert not public(v) or abs(px[d][2] - v["close"]) < 0.0061, (d, "the SAP.DE close is not the printed one", px[d][2])


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a Xetra trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    splits = [x for x in facts["splits"] if x["effective"] <= as_of]
    for x in splits:
        assert x["published"] <= x["effective"] and yahoo.get(x["effective"]) == (x["ratio"] if x["in_price_series"] else None), (x["effective"], "a split must match the price data")
    assert max(x["effective"] for x in splits) < facts["history_vintages"][0]["published"], "a split after the first annual report needs its encoding first"
    unencoded = sorted(d for d in yahoo if d <= as_of and d not in {x["effective"] for x in splits})
    if unencoded or [x for x in facts["distributions"] if x["effective"] <= as_of]:
        sys.exit(f"{as_of}: a factor of the price series or a distribution needs its encoding first {unencoded}")
    fix = facts["price_series_fix"]                # the early closes' missing factor (retro/README.md, "SAP": prices)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx * (fix["factor"] if d < fix["before"] else 1) for v in hlc) for d, hlc in raw.items()}
    check_price_basis(facts, px, as_of)
    facts = copy.deepcopy(facts)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    if [x for x in facts["events"] if x["published"] <= as_of]:
        sys.exit(f"{as_of}: the SAP builder has no encoding for events yet; decide one first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    assert not h["excluded_years"], "an excluded year needs its encoding first"
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next annual report
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):                        # the annual report's vintage, once out, wins; an older year stays out
            assert not a["excluded"], "an excluded year needs its encoding first"
            y = str(a["fy"])
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_normalized"]}
            h.update(fy_label=a["fy_label"], revenue_eur_b={**h["revenue_eur_b"], y: a["revenue_eur_b"]},
                     shares_m={**h["shares_m"], y: a["shares_m"]}, normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], prev_fy_sales_growth=a["sales_growth"], prev_fy_software_pct=a["software_pct"],
                     prev_fy_support_pct=a["support_pct"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    dividend, dividend_note, dividend_ids = h["dividend_annual"], h["dividend_note"], []
    for x in facts["dividends"]:                       # a dividend announced after the annual report in force, until the next one
        if h["published"] < x["published"] <= as_of:
            assert set(x) == DIVIDEND_KEYS, (x["published"], "a dividend field with no encoding yet")
            dividend, dividend_note, dividend_ids = x["annual"], x["note"], [x["source"]]
    # the ten fiscal years to the latest one: a Q4 release's year beyond ten drops the earliest
    y1 = max(reported(h))
    for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
        h[k] = {y: v for y, v in h[k].items() if int(y) > y1 - 10}
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["software_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_eur_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlooks for the current fiscal year: the latest range of each figure; words alone keep the last one ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    for g in guides:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "an outlook field with no encoding yet")
        assert g["published"] < as_of or g.get("hour", "").startswith(PUBLIC), (as_of, g["doc"], "a release of the day itself: no evidence of its hour")
    ga = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS outlook, FY{last_fy % 100:02d}'s €{money(round(eps_now, 3))} stands"
    q2 = latest["quarter"][:2]
    gg = next((g for g in reversed(guides) if g.get("growth") or g.get("growth_ends")), None)
    gg = gg if gg and gg.get("growth") else None       # a one-sided bound that replaces the range gives none, and the range no longer stands
    line = (gg or latest).get("line", "software and software-related service revenue")      # the line's name in the source of the figure
    if gg:
        fwd = [float(x) for x in gg["growth"]]
        fwd_label = f"{fy_now} {line} outlook at constant currencies"
        fwd_short, fwd_period = f"{fy_now} {SHORT_LINE[line]} outlook", fy_now
        fwd_kind = f"{line} at constant currencies, {gg['doc']}: '{gg['growth_quote']}'"
        fy_rev_label = f"midpoint of the {fy_now} {line} outlook, applied to total revenue"
    else:
        fwd = [latest["ssrs_cc_pct"]] * 2
        fwd_label = f"no {fy_now} revenue figure, {latest['quarter']} {line} growth at constant currencies"
        fwd_short, fwd_period = f"{q2} {SHORT_LINE[line]} growth", latest["quarter"]
        fwd_kind = f"no revenue figure in the outlook: {latest['quarter']} {latest['ssrs_note']}"
        fy_rev_label = f"{latest['quarter']} {line} growth at constant currencies, applied to total revenue"
    fy_rev_b = last_rev * (1 + sum(fwd) / 200)
    if ga:
        guide_text = f"{fy_now} outlook ({ga['doc']}): '{ga['words']}'" + (f" — {ga['reading']}" if ga.get("reading") else "") + "; no figure for EPS"
    else:
        guide_text = f"{fy_now}: no outlook yet"
    gm = next((g for g in reversed(guides) if g.get("margin")), None)
    margin_guided = gm is not None
    if margin_guided:
        mid = sum(gm["margin"]) / 2 + gm["margin_item_pp"]
        fy_margin_base, prev_margin = round(mid, 2), gm["margin_base"]
        lo, hi = gm["margin"]
        prev_margin_note = gm["margin_base_note"]
        margin_text = (f"{fy_now} operating margin outlook " + (f"{lo:g}%" if lo == hi else f"{lo:g}-{hi:g}%") + (f" plus {gm['margin_item_pp']:g} points of stated restructuring charges"
                       if gm["margin_item_pp"] else "") + f" against {prev_margin:g}%, {gm['doc']}")
    else:
        fy_margin_base = prev_margin = h["prev_fy_op_margin"]
        prev_margin_note, margin_text = h["prev_fy_op_margin_note"], "no margin outlook in numbers"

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
    first_eps = min(eps)
    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and fy(d) >= first_eps and (not h["pe_window_start"] or d >= h["pe_window_start"])]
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
    key_tail = "The bear needs customers to stop\n  paying for support as well as for new licences."
    theme_summary = "no disruption theme has dated evidence"
    live = [k for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of]
    reads = h["theme_reads"]                                           # by theme, on the words of the 20-F in force
    if set(live) - {"OFFSHORE"} - set(reads):
        sys.exit(f"{as_of}: read the live themes {live} on SAP's own reports first")
    offshore = (f"OFFSHORE is scoped to IT services: services are {h['services_share']:.0f}% of revenue and the report names no offshore competition for them")
    # themes scoped to a business SAP does not run, on the words of the 20-F in force (text only)
    scoped = "".join(f"; {k} is scoped to {reads[k]['scope']}: {reads[k]['words']}" for k in live if "scope" in reads.get(k, {}))
    why = h["why"] + f"; no disruption theme in the registry is live for a software company on this date ({offshore}), so the watch list is empty"
    evidence = []
    if "CLOUD" in live:
        # CLOUD is live from 2012-10-30 and scoped to on-premise IT; the 20-F's own words put it on the watch list (the ACN and MSFT rule: company-
        # acknowledged, no market read). The factor pair nets to zero and the theme signal stays at 2/4, so only text changes
        c = reads["CLOUD"]
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage, evidence = "cloud", [h["sources"][-1]]
        watch = [{"theme": "CLOUD", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: SAP's own {c['doc']} says '{c['risk']}' and '{c['effect']}'. SAP sells cloud software as well: '{c['offering']}'. The stock trades at "
                             f"{close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (CLOUD) only if dated evidence shows the market pricing cloud "
                             "substitution of SAP's licensed software specifically.")}]
        factors = [(f"Cloud software: {c['offering_short']} — SAP sells it as well", 0.2, 0.10), (f"Cloud competition ({c['doc']}): {c['risk_short']}", -0.2, 0.10)]
        sig_name = "Cloud: net effect on licences and support"
        trigger = "Customers rent rival cloud software"
        theme_summary = "cloud is live and company-acknowledged; no dated evidence ties the multiple to it"
        why = h["why"] + f"; CLOUD is on the watch list, acknowledged in the report's own words; {offshore}{scoped}"
        if "GENAI" in live:
            # GENAI is live from 2022-11-30 and scoped to software seats, which SAP sells. It joins the watch list from the first 20-F that names it as a rival
            # (the MSFT, CRM and NOW rule); the theme signal and the factor pair stay with CLOUD, so only text changes
            a = reads["GENAI"]
            if a["listed"]:
                watch.append({"theme": "GENAI", "status": "live, company-acknowledged; no market read",
                              "reason": (f"Live: SAP's own {a['doc']} warns that customers and partners might not adopt its products because '{a['risk']}'. SAP sells software seats, which "
                                         "the theme is about, and builds AI into them itself. Re-file as DISRUPTION_EXPOSED (GENAI) only if dated evidence shows the market pricing AI "
                                         "substitution of SAP's software specifically.")})
                theme_summary = "cloud and generative AI are live and company-acknowledged; no dated evidence ties the multiple to either"
                why += "; GENAI, scoped to software seats, is on the watch list too, acknowledged in the report's own words"
            else:
                why += f"; GENAI is scoped to software seats, which SAP sells, but the {a['doc']} {a['words']}, so it is live and not on the watch list"
    assert "CLOUD" in live or not scoped
    cat3 = f"(3) The {fy_now} outlook: '{ga['words']}' ({ga['doc']})" if ga else f"(3) The {fy_now} outlook — none given yet"
    cat4 = f"(4) Operating margin — {latest['op_margin']:.2f}% in {latest['quarter']} ({latest['op_margin_bp']:+.1f}bp); {margin_text}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert PUBLIC in same_day[-1]["release_time"], (as_of, "a release of the day itself: no evidence of its hour")
        tag = f"(day of the {same_day[-1]['quarter']} print, {PUBLIC})"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    names = [x for x in facts["company_names"] if h["published"] < x["published"] <= as_of]      # a change of name since the report in force
    for x in names:
        assert set(x) == NAME_KEYS, (x["published"], "a name field with no encoding yet")
        company = x["name"]
    groups = [tuple(g) for g in h["groups"]]
    rt_ids = sorted({r["source"] for v in facts["rule_t"].values() for r in v["raw"].values()}, key=lambda s: int(s[2:]))
    ids = (rt_ids + list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + [g["source"] for g in guides]
           + dividend_ids + [x["source"] for x in names] + [x["source"] for x in splits])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, SAP.DE (Xetra, euros) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/SAP.DE/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "software_pct", "support_pct", "services_pct", "ssrs_pct", "ssrs_cc_pct", "op_margin", "op_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "eps_basis")
    shares = {int(k): v for k, v in h["shares_m"].items()}
    cash_text = f"{h['fcf_label']} year-end cash and cash equivalents €{h['cash_b']:.2f}B, "
    volumes = f"By line: {latest['factors_note']}"
    lead = groups[0][1] / sum(v for _, v, _ in groups) * 100
    cash_return = h["cash_return_text"]
    if h.get("accounts") == "IFRS":                    # the report in force is under IFRS: the engine's comments say so
        for us, ifrs in ENGINE_ACCOUNTS:
            assert engine.count(us) == 1, us
            engine = engine.replace(us, ifrs)
    if "line" in latest:                               # the quarter's line is no longer the one the engine's report names
        assert engine.count(ENGINE_LINE) == 1
        engine = engine.replace(ENGINE_LINE, ENGINE_LINE.replace("software and software-related service revenue", latest["line"]))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_sap.py from retro/facts/SAP.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "SAP"
LISTED_SYMBOL = {R(listed)}          # {exchange}
YAHOO_SYMBOL = "SAP.DE"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); software, support, services and margin signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": {R(evidence)},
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
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # weighted average, diluted{'' if h.get("shares_all_diluted") else ' (a year known from its Q4 release only: basic)'}, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {prev_margin}   # operating margin of the year before: {prev_margin_note}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # for the EPS check: {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SOFTWARE   = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 4)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_text}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["shares_m"] / 1000:.6f}   # {latest["shares_basis"]}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} software revenue {h['prev_fy_software_pct']:+.1f}%, support {h['prev_fy_support_pct']:+.1f}%, total {h['prev_fy_sales_growth']:+.1f}%, operating margin {h['prev_fy_op_margin']:.2f}%; {groups[0][0]} {lead:.0f}% of {h['groups_basis'].split()[0]} revenue; {q2} operating margin {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{cash_text}{h['fcf_label']} free cash flow €{h['fcf_b']:.2f}B, dividend €{dividend:.2f} a year, {cash_return}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(f"dividend €{dividend:.2f} a year; {cash_return}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SAP)")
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
        print(f"{d}  {tag:<34}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
