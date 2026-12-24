#!/usr/bin/env python3
"""
Build CL retrospective models from the dated fact sheet (retro/facts/CL.json).

Colgate-Palmolive Company, NYSE: CL (CIK 21665). The ECL sibling for a consumer products company with a calendar fiscal year: the same
frozen rules (retro method r2), the same weekly dates and the same market statistics, with Colgate's own signals and rule-T thresholds
(retro/templates/cl_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF and put on the AS_OF share basis: Yahoo's series is adjusted to
     today's shares, so it is multiplied by its factors after AS_OF (LATER_SPLITS, the UNP and SHW rule; never named in a model). The
     two-for-one split of 1999-07-01 lies inside the ten-year windows, and every per-share fact was published after it, so price and EPS
     are on one basis; the 'splits' record still passes through on_basis of build_unp.py, which would restate an earlier fact,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs map as follows (retro/README.md, "CL"; decided before any CL model was built or scored):
  - EPS: diluted EPS from the latest 10-K's ten-year summary, at the company's figure excluding the 2004 Restructuring Program and a few
    other listed items where a release prints it (the ACN rule: 2004-2008); no year is excluded (none meets the AAPL FY2002 test or its
    mirror). A Q4 release that prints the year before anew ('prior_eps') replaces that year from its date (the MMM encoding);
  - current-FY EPS: every guide is in words ("double-digit", "mid-teens"), so the last full year's EPS stands (the rollover rule);
  - forward revenue growth: no sales guide in numbers, so BASE takes the latest quarter's organic sales growth (the LLY, MMM and ECL
    rule): the company's figure, which is volume excluding divested businesses plus pricing, and that sum where a release prints no figure;
  - guided margin step: none; the gross margin range of 75 to 125 basis points is a component (text only), so the margin signal uses the
    latest quarter's operating margin change;
  - dividend: the annualized rate from the first filing that states it (each year's first-quarter 10-Q), else the 10-K's fourth quarter.
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule). The kind is DURABLE: no 10-K of
FY2006-FY2008 contains the word cyclical (the MU, CAT and MMM rule). No disruption theme in taxonomy_eras.json is live for a consumer
products company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of name and any other live
theme until an encoding is decided. A later range adds its encodings here.

From 2010 (retro/README.md, "CL 2010-2013"): an acquisition enters the volume, so the organic figure has its own volume column
('organic_volume_pct', from Q3 2011); a growth range for the year's EPS ('eps_growth') is converted on the last full year's EPS (the UPS and
PG rule); an 8-K that recasts the segments is a vintage of its own from its day (the MSFT rule; 'annual_published' keeps its 10-K's date for the
dividends announced since); a dividend counts from the first filing that states it, the 10-K included; a second 'splits' record restates the
per-share facts published before its effective date (on_basis); CLOUD, live from 2012-10-30, is out of scope.

From 2014 (retro/README.md, "CL 2014-2017"): ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, are read on the 10-K in force
('theme_reads', printed only once live) and are out of scope; from Q1 2016 the volume excluding divested businesses also leaves out the
deconsolidation of the Venezuelan operations, as the releases define it; the segments recast on 2016-07-28 are a vintage of their own.

From 2018 (retro/README.md, "CL 2018-2021"): a range for the year's organic sales growth ('organic_guide', from the Q4 2018 release) is BASE's
forward revenue growth while it stands (method r2's yearly local-currency guide, the PG rule), and a range for the year's net sales
('sales_guide') sets the segment bridge only; a release that withdraws the year's guidance ('withdrawn') voids every earlier range for that
year (the LOW, SHW and CAT rule), and the latest quarter's organic growth stands again; EV and CRYPTO, live from 2020, are out of scope.

From 2022 (retro/README.md, "CL 2022-2026"): a growth range below zero prints with its signs; from the Q1 2024 release the sales table is printed
to one decimal and need not sum, so the organic figure is the printed one (within 0.1 point of its parts); a recast vintage may come before any
dividend since its 10-K, whose rate then stands; an organic outlook in words only leaves the last range standing (the frozen rule); GENAI, live
from 2022-11-30, and GLP1, live from 2023-08-08, are out of scope.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. No earnings 8-K of 2007-2013 came on a Friday; eight of 2014-2017 and all thirty-six of 2018-2026 did, each
before the open, so that Friday, the week's last trading day, is the date.

Output goes to staging/retrospective/CL until the series is added to the archive (--out archive/retrospective/CL).

Usage
  python3 retro/build_cl.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_cl.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/CL/<AS_OF>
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
from build_unp import money, on_basis, pct_range  # noqa: E402

FACTS = os.path.join(HERE, "facts", "CL.json")
ENGINE = os.path.join(HERE, "templates", "cl_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "CL")
SYMBOL = "CL"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"organic": (2, 4, 7, 9), "volume": (2, 4, 6, 7), "sales": (-6, -1, 3, 8), "op_margin": (-340, -120, 100, 170),
                     "gross_margin": (-60, 10, 90, 160)}
RULE_T_KEYS = {"organic": (1, False), "volume": (1, False), "sales": (1, False), "op_margin": (10, False), "gross_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "organic_pct", "volume_pct",
              "price_pct", "fx_pct", "op_margin", "op_margin_bp", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct",
              "diluted_shares_m", "rows", "next_print", "note", "fy_actual", "organic_volume_pct"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_words", "gm_words", "eps_growth", "growth_base", "eps_guide", "organic_words", "organic_guide",
              "sales_words", "sales_guide", "withdrawn"}
LATER_SPLITS = {"2013-05-16": 2.0}      # Yahoo's factors after every built date: prices are multiplied back to the AS_OF basis


def fiscal_year_end(n):
    """Colgate's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def growth(a):
    """A growth range as text: '3-5%', and '-8% to -7%' for a decline."""
    return f"{a[0]:g}-{a[1]:g}%" if a[0] >= 0 else f"{a[0]:g}% to {a[1]:g}%"


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "sales":
        a0, a1 = r["net_sales_m"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    if k in ("organic", "volume"):                  # as stated, or the year's volume plus its price percentage
        return round(float(r["stated"] if "stated" in r else r["volume_pct"] + r["price_pct"]), 2)
    m0, m1 = r["margin_pct"]
    return round((m1 - m0) * 100 + 0.0, 1)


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
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    mg = lambda a, b: round(a / b * 100, 2)         # both margins exclude restructuring and the other items the release lists
    m, m0 = mg(r["ex_oi_m"], r["ex_rev_m"]), mg(r["ex_oi_prior_m"], r["ex_rev_prior_m"])
    g, g0 = mg(r["ex_rev_m"] - r["ex_cogs_m"], r["ex_rev_m"]), mg(r["ex_rev_prior_m"] - r["ex_cogs_prior_m"], r["ex_rev_prior_m"])
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    ov = r.get("organic_volume_pct", r["volume_pct"])       # the organic volume, where an acquisition is in the volume growth
    org = round(ov + r["price_pct"], 1)
    if p["fy"] >= 2024 and r["organic_stated"] is not None and abs(r["organic_stated"] - org) < 0.11:       # (CL 2022-2026) the printed figure, where rounding moves the sum
        org = r["organic_stated"]
    assert r["organic_stated"] in (None, org), (p["quarter"], "organic is volume plus pricing")
    assert p.get("organic_volume_pct") == r.get("organic_volume_pct"), p["quarter"]
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "organic_pct": org, "volume_pct": r["volume_pct"], "price_pct": r["price_pct"],
            "fx_pct": r["fx_pct"], "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1), "gross_margin": g,
            "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
            "eps_pct": pct(r["eps_q_prior"], r["eps_q"]), "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert {d: f for d, f in yahoo.items() if d > as_of} == {d: f for d, f in LATER_SPLITS.items() if d > as_of}, \
        (as_of, "the price data's factors after AS_OF differ from the encoded ones")
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"]}, \
        (as_of, "an unencoded split")
    fx = retro_tool.split_factor(chart, as_of)         # every price of the window on the AS_OF share basis: the price as traded on AS_OF
    px = {d: tuple(x * fx for x in v) for d, v in raw.items() if d <= as_of}
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        assert ("eps_growth" in g) == ("eps_guide" in g) == ("growth_base" in g), g["doc"]
        if "eps_growth" in g:
            assert g["eps_guide"] == [round(g["growth_base"] * (1 + x / 100), 4) for x in g["eps_growth"]], (g["doc"], "the converted range differs")
        for k in ("organic", "sales"):             # a range needs its own words, and a withdrawal carries none
            assert (k + "_guide" not in g) or (k + "_words" in g and not g.get("withdrawn")), (g["doc"], k)
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:   # the OKE encoding: a rate from the first filing that states it
        assert set(d) == {"published", "source", "quarterly", "quote", "note"}, (d["source"], "a dividend field with no encoding yet")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    done = [s for s in facts["splits"] if s["effective"] <= as_of]
    crossed = lambda pub: any(pub < s["effective"] for s in done)      # a fact published before a split that is effective on AS_OF
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the CL builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year before the vintage's ten stays out
            y = str(a["fy"])
            assert a["eps_normalized"] > 0, (p["quarter"], "a loss year needs its encoding first")
            pe_ = a.get("prior_eps")                   # the release prints the year before anew: it replaces that year (the MMM encoding)
            if pe_:
                assert h["eps_normalized"][str(pe_["fy"])] == pe_["was"], (p["quarter"], "the restated year differs from the vintage's")
                h.update(eps_normalized={**h["eps_normalized"], str(pe_["fy"]): pe_["eps"]})
                a = {**a, "normalization_note": f'{a["normalization_note"]}; {pe_["note"]}'}
            h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]})
            h.update(fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT and NEE encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"],
                     prev_fy_op_margin_note=f'FY{y[2:]} operating profit excluding those items on net sales ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_organic_growth=a["organic_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_org = (public[i - 1]["organic_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year: words only, from the latest release that speaks of the year (text; no field) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    gw = guides[-1] if guides else None
    ge = gw if gw and "eps_guide" in gw else None
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS range in numbers for the year, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if ge:                                         # a growth range for the year, converted on the last full year's EPS
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 4)
        base = eps_hist[last_fy]
        assert abs(lo / (1 + ge["eps_growth"][0] / 100) - base) < 1e-4, (ge["doc"], "the growth range must sit on the last full year's EPS")
        eps_label = (f"{fy_e}: the {ge['doc']}'s ${lo:.4f}-{hi:.4f} a diluted share (growth of {growth(ge['eps_growth'])} on "
                     f"FY{last_fy % 100:02d}'s ${money(base)}, excluding the listed items), midpoint = ${eps_now:.4f}")
    # no sales guide in numbers in any release: the latest quarter's organic sales growth (the LLY, MMM and ECL rule)
    fwd = [latest["organic_pct"]] * 2
    vol_txt = (f"organic volume {latest['organic_volume_pct']:+.1f}%" if "organic_volume_pct" in latest else
               f"volume excluding divested businesses {latest['volume_pct']:+.1f}%")
    fwd_kind = f"no {fy_now} sales guide in numbers: {latest['quarter']} organic sales growth ({vol_txt}, pricing {latest['price_pct']:+.1f}%)"
    fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} organic sales"
    fwd_short, fwd_period = f"{latest['quarter'][:2]} organic sales", latest["quarter"]
    fy_rev_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} organic growth, applied to the year"
    fy_growth = fwd
    go = gs = None                                 # the year's standing ranges for organic and net sales growth; a withdrawal voids them
    for g in guides:
        if g.get("withdrawn"):
            go = gs = None
        go, gs = (g if "organic_guide" in g else go), (g if "sales_guide" in g else gs)
    if go:                                         # (CL 2018-2021) the yearly organic range, where one stands
        fwd = fy_growth = go["organic_guide"]
        fwd_kind = f"the {go['doc']}'s {fy_now} organic sales growth range: '{go['organic_words']}'"
        if gw is not go and "organic_words" in gw:                                 # (CL 2022-2026) a later release speaks in words only
            fwd_kind += f"; the {gw['doc']} gives no range ('{gw['organic_words']}'), so the last one stands"
        fwd_label, fwd_short, fwd_period = f"{fy_now} organic sales guide", f"{fy_now} organic guide", fy_now
        fy_rev_label = f"the {go['doc']}'s {fy_now} organic sales growth range of {go['organic_guide'][0]:g}-{go['organic_guide'][1]:g}% (no net sales range in numbers)"
    if gs:
        fy_growth = gs["sales_guide"]
        fy_rev_label = f"the {gs['doc']}'s {fy_now} net sales growth range of {gs['sales_guide'][0]:g}-{gs['sales_guide'][1]:g}%"
    fy_rev_b = last_rev * (1 + sum(fy_growth) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    margin_name, margin_note = "Op. margin chg (ex items)", "no operating margin guide in numbers, so no guided step; the signal uses the latest quarter's change"
    if gw and gw.get("withdrawn"):
        guide_text = f"{fy_now} guide: none stands ({gw['doc']}): '{gw['eps_words']}'"
    elif gw:
        bits = ([f"EPS growth of {growth(ge['eps_growth'])}: '{ge['eps_words']}'", *([] if "organic_guide" in gw or "sales_guide" in gw else ["no sales range in numbers"])] if ge else
                ["no EPS range in numbers" if go else "no EPS or sales range in numbers"] + ([f"in words: '{gw['eps_words']}'"] if "eps_words" in gw else [])) + \
               ([f"gross margin (a component: display only): '{gw['gm_words']}'"] if "gm_words" in gw else [])
        if "organic_words" in gw:
            bits.append("organic sales growth" + (f" of {gw['organic_guide'][0]:g}-{gw['organic_guide'][1]:g}%" if "organic_guide" in gw else " in words") +
                        f": '{gw['organic_words']}'")
        if "sales_guide" in gw and gw["sales_words"] != gw.get("organic_words"):
            bits.append(f"net sales growth of {gw['sales_guide'][0]:g}-{gw['sales_guide'][1]:g}% (the segment bridge only): '{gw['sales_words']}'")
        guide_text = f"{fy_now} guide ({gw['doc']}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    guide_ids = ([gw["source"]] if gw else []) + [g["source"] for g in (go, gs) if g]

    # ── dividend: the rate the latest 10-K's table shows for the fourth quarter, or a later filing's annualized rate ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    # (a dividend the 10-K itself announces counts from the 10-K; a recast vintage keeps its 10-K's date)
    divs = [d for d in facts["dividends"] if h.get("annual_published", h["published"]) <= d["published"] <= as_of]
    if divs:
        dividend = round(divs[-1]["quarterly"] * 4, 2)
        dividend_note = f"{divs[-1]['note']}: '{divs[-1]['quote']}' ({divs[-1]['source']})"
        if crossed(divs[-1]["published"]):
            dividend_note += f"; ${money(divs[-1]['quarterly'])} a quarter on the share basis after the split"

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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a consumer products company on these dates
    # (OFFSHORE is scoped to IT services) ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    order = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]     # each read for CL below (retro/README.md, "CL"); a later range adds its readings
    assert live and [k for _, k, _ in live] == order[:len(live)], (as_of, "a live theme needs its scope reading for CL first", live)
    trade = "consumer products"
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", f"No live theme covers {trade}"
    theme_summary = f"no theme in the registry is live for a {trade} company on this date; none has dated evidence"
    key_tail = "Consumers buy toothpaste, soap and\n  pet food every week; the bear needs volumes to fall and material costs to outrun price."
    why = h["why"]
    if len(live) > 1:                              # (CL 2010-2013) from CLOUD's 2012-10-30: both live themes with their registered scopes
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a {trade} company on this date (of the live themes, {scopes}: "
                f"{'neither' if len(live) == 2 else 'none'} names one), so the watch list is empty; {h['cloud_note']}")
    for _, k, _ in live[2:]:                       # (CL 2014-2017, 2018-2021, 2022-2026) each later theme with the reading of the 10-K in force
        why += f"; {k}: {h['theme_reads'][k]}"
    kind, pit_risk = "DURABLE", 2
    nq = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (1 if latest['q'] == 4 else 0)}"
    cat3 = (f"(3) The {fy_now} outlook — withdrawn or not given ({gw['doc']}): '{gw['eps_words']}'" if gw and gw.get("withdrawn") else
            f"(3) The {fy_now} outlook — EPS growth of {growth(ge['eps_growth'])} ({ge['doc']})" if ge else
            f"(3) The {fy_now} outlook — organic sales growth of {go['organic_guide'][0]:g}-{go['organic_guide'][1]:g}% ({go['doc']}); EPS in words: '{gw['eps_words']}'" if go else
            f"(3) The {fy_now} outlook, in words only ({gw['doc']}): '{gw['eps_words']}'" if gw and "eps_words" in gw else
            f"(3) The {fy_now} outlook — none yet")
    cat4 = f"(4) {nq} volume against pricing — {latest['volume_pct']:+.1f}% and {latest['price_pct']:+.1f}% in {latest['quarter']}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print']})"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x.get("effective", x["published"]) <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + split_ids
           + [d["source"] for d in divs[-1:]]
           + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "organic_pct", "volume_pct", "price_pct", "fx_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    share_txt = "after the 1999 split" if len(done) < 2 else "after the 1999 and 2013 splits"
    before = [y for y in sorted(eps_hist) if crossed(h["eps_published"].get(str(y), latest["published"]))]     # a Q4 print's year: its own release
    quoted = "are before it" if len(before) == len(eps_hist) or not before else f"for FY{before[0] % 100:02d} are before it" if len(before) == 1 else \
        f"for FY{before[0] % 100:02d}-FY{before[-1] % 100:02d} are before it"
    norm = h["normalization"] + (f"; {h['split_note']}; the figures quoted here {quoted}" if "split_note" in h else "")
    note = latest["note"] + (" (per share before the two-for-one split)" if crossed(latest["published"]) else "")
    buy = h["cash_return_text"] + (" (a count set before the two-for-one split)" if crossed(h.get("annual_published", h["published"])) else "")
    activity = (f"Activity: {latest['quarter']} volume {latest['volume_pct']:+.1f}% excluding divested businesses, pricing {latest['price_pct']:+.1f}%, "
                f"foreign exchange {latest['fx_pct']:+.1f}%; {note}")
    franchise_q = (f"{latest['quarter'].split()[0]} organic {latest['organic_pct']:+.1f}%, operating margin {latest['op_margin']:.2f}% "
                   f"({latest['op_margin_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_cl.py from retro/facts/CL.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); consumer products signals "
               "with Colgate's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions, {share_txt}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "{margin_name}"
KIND_TEXT     = {R(f"A {trade} company")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_ORG        = {R(prev_org)}   # the previous print's organic sales growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {margin_note}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, organic {h['prev_fy_organic_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B (operating cash flow ${h['ocf_b']:.3f}B less capital spending ${h['capex_b']:.3f}B), dividend ${dividend:.2f} a year, {buy}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(buy)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/CL)")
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
        print(f"{d}  {tag:<38}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
