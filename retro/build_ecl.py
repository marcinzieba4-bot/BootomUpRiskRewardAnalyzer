#!/usr/bin/env python3
"""
Build ECL retrospective models from the dated fact sheet (retro/facts/ECL.json).

Ecolab Inc., NYSE: ECL (CIK 31462). The MMM sibling for a cleaning and sanitizing company: the same frozen rules (retro method r2),
the same weekly dates and the same market statistics, with Ecolab's own signals and rule-T thresholds (retro/templates/
ecl_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's ECL series carries two splits inside the ten-year
     windows, both two-for-one (1998-01-16 and 2003-06-09), and no factor after them, so its close is the close as traded on every date
     from 2003-06-09. Every per-share fact in the sheet was published after both splits (the FY2006 10-K's eleven-year summary restates
     the earlier years), so price and EPS are on one basis; the 'splits' records still pass through on_basis of build_unp.py, which
     would restate an earlier fact,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Ecolab's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "ECL"; decided before any ECL model was
built or scored):
  - EPS: diluted EPS from continuing operations from the latest 10-K's eleven-year summary, at the company's figure excluding special
    gains and charges and discrete tax items where a filing on the same basis prints it (the ACN rule: 2007 and 2008); no year is
    excluded (none meets the AAPL FY2002 test or its mirror);
  - current-FY EPS: the midpoint of the latest EPS range for the year, on the same basis; with no range, the last full year's EPS
    stands (the rollover rule);
  - forward revenue growth: the releases guide sales in words only, so BASE takes the latest quarter's fixed-currency sales growth
    (the LLY and MMM rule), from the release's segment table;
  - guided margin step: none; the next quarter's gross margin and SG&A ratio ranges are components (text only), so the margin signal
    uses the latest quarter's change;
  - dividend: the quarterly rate the latest 10-K's table shows for the fourth quarter.
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule). The kind is DURABLE: no Ecolab
10-K of FY2006-FY2008 contains the word cyclical (the MU, CAT and MMM rule). No disruption theme in taxonomy_eras.json is live for a
cleaning and sanitizing company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, a change of name, a
declared-dividend record and any other live theme until an encoding is decided. A later range adds its encodings here (the MMM pattern).
From 2010 (retro/README.md, "ECL 2010-2013"): the FY2010-FY2012 10-Ks print the adjusted EPS of every year on the restated basis, so their
vintages take it; in 2012 both sales growth rates are against the releases' pro forma 2011 with Nalco (the 2002 encoding: the company's own
comparable figure where it calls the plain one not meaningful), the margins and EPS as published; a special charge booked in net sales is
left out of the margins; a dividend declared in its own 8-K after the vintage sets the rate (the OKE rule); the 8-K of 2013-04-26 that
regroups the segments is a vintage of its own (the MSFT recast rule); from CLOUD's 2012-10-30 the 'why' quotes every live theme's scope.
From 2014 (retro/README.md, "ECL 2014-2017"): the Q4 2013 release came on a Friday before the open, so its own day is that week's date; the
FY2015 and FY2016 10-Ks print five years of selected data, and each earlier year keeps the latest 10-K that reported it; ECOMMERCE, STREAMING
and ENERGY_TRANSITION are read as out of scope from each 10-K's own words (retail_note, energy_note); a range restated with words on its lower
end keeps its numbers, the words in the guide's note.
From 2018 (retro/README.md, "ECL 2018-2021"): an 8-K that revises or recasts earlier years or the segments is a vintage of its own (2018-04-18,
2020-04-20, 2020-07-24, 2020-09-25; the MSFT and LLY recast rule), years it leaves alone stay as published (a seam); a range the company says it
can no longer support (the 8-K of 2020-03-18) is withdrawn and voids every earlier range of its year (the LOW, UNH and MMM rule), so the last
full year's EPS stands; EV and CRYPTO are read as out of scope from each 10-K's own words (ev_note, crypto_note).
From 2022 (retro/README.md, "ECL 2022-2026"): the 10-Ks print no five-year table (Item 6 is reserved), so each gives its income statement's
three years; an EPS growth range in percent sits on the year before's published EPS (the PG rule); a quarter's EPS range is text only (the
AXP rule); organic sales growth guided in numbers takes over BASE: the next quarter's (or the remaining half-year's) range from the latest
release, else the year's latest (the MMM and PG organic rule); an operating margin guided in numbers sets the guided step; GENAI and GLP1
are read as out of scope from each 10-K's own words (ai_note, glp1_note).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. No earnings 8-K of 2007-2013 or after 2014-02-21 (to 2026) came on a Friday.

Output goes to staging/retrospective/ECL until the series is added to the archive (--out archive/retrospective/ECL).

Usage
  python3 retro/build_ecl.py --weekly 2008-01-01 2026-12-18
  python3 retro/build_ecl.py 2008-02-13
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ECL/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "ECL.json")
ENGINE = os.path.join(HERE, "templates", "ecl_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ECL")
SYMBOL = "ECL"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"fc": (-1, 4, 8, 18), "eps": (-35, -11, 14, 30), "sales": (-1, 4, 9, 15), "op_margin": (-210, -100, 10, 80),
                     "gross_margin": (-190, -100, -10, 120)}
RULE_T_KEYS = {"fc": (1, False), "eps": (1, False), "sales": (1, False), "op_margin": (10, False), "gross_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "fc_pct",
              "op_margin", "op_margin_bp", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m",
              "rows", "next_print", "note", "fy_actual", "basis", "pf_base"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_guide_note", "rev_words", "q_components",
              "withdrawn_quote", "no_guide_quote",
              # (ECL 2022-2026) a range from a growth rate, a quarter's EPS range, organic and reported sales growth and the operating margin in numbers
              "eps_growth_pct", "q_eps", "fy_organic", "fy_organic_quote", "fy_reported", "fy_reported_quote", "q_organic", "q_organic_quote",
              "q_organic_period", "margin_step_bp", "margin_pct", "margin_quote"}
LAST_FACTOR = "2003-06-09"      # Yahoo's last factor for ECL; any later one fails the check below until it is encoded


def fiscal_year_end(n):
    """Ecolab's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "sales" and "published_pct" in r:       # 2002: the company's own change excluding Europe (first consolidated that year)
        return r["published_pct"]
    if k in ("fc", "eps", "sales"):
        a0, a1 = r[{"fc": "sales_fixed", "eps": "eps", "sales": "net_sales_m"}[k]]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    m0, m1 = r["margin_pct"]                        # percent of sales, before the special charges the summary lists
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
    ss, ss0 = r.get("special_sales_m", 0), r.get("special_sales_prior_m", 0)   # (ECL 2010-2013) a special charge booked in net sales
    om = lambda oi, sp, sc, rev: round((oi + sp + sc) / rev * 100, 2)          # before special gains and charges, wherever booked
    gm = lambda cogs, sc, rev: round((rev - cogs + sc) / rev * 100, 2)
    r = {**r, "oi_m": r["oi_m"] + ss, "oi_prior_m": r["oi_prior_m"] + ss0}
    n, n0 = r["rev_m"] + ss, r["rev_prior_m"] + ss0
    m, m0 = (om(r["oi_m"], r["special_m"], r["special_cogs_m"], n),
             om(r["oi_prior_m"], r["special_prior_m"], r["special_cogs_prior_m"], n0))
    g, g0 = gm(r["cogs_m"], r["special_cogs_m"], n), gm(r["cogs_prior_m"], r["special_cogs_prior_m"], n0)
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r.get("rev_comp_m", r["rev_prior_m"]), r["rev_m"]),
            "fc_pct": pct(r["fc_prior_m"], r["fc_m"]), "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
            "gross_margin": g, "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": r["eps_q"],
            "eps_q_prior": r["eps_q_prior"], "eps_pct": pct(r["eps_q_prior"], r["eps_q"]), "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert not [d for d in yahoo if d > LAST_FACTOR], (as_of, "a Yahoo factor with no encoding")
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"]}, \
        (as_of, "an unencoded split")
    px = dict(raw)                                     # no factor follows any built date: Yahoo's close is the price as traded
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:   # (ECL 2010-2013) the OKE encoding: a rate from its 8-K
        assert set(d) == {"published", "source", "quarterly", "quote", "note"}, (d["source"], "a dividend field with no encoding yet")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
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
        sys.exit(f"{as_of}: the ECL builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] > 0, (p["quarter"], "a loss year needs its encoding first")
            h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]})
            h.update(fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT and NEE encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"],
                     prev_fy_op_margin_note=f'FY{y[2:]} operating income before special gains and charges on net sales ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_fc_growth=a["fc_growth"], fc_growth_note=a.get("fc_growth_note", ""),
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_fc = (public[i - 1]["fc_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it (the WMT rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = next((g for g in reversed(guides) if "withdrawn_quote" in g), None)      # (ECL 2018-2021) voids every earlier range of the year
    stated = lambda k: next((g for g in reversed(guides[guides.index(wd) + 1 if wd else 0:]) if k in g), None)
    ge = stated("eps_guide")
    # the year's words on sales and the next quarter's component ranges: text only, from the latest print's own release
    gw = next((g for g in reversed(guides) if g["source"] == latest["source"] and "rev_words" in g), None)
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_fig = f"${money(lo)}-{money(hi)}" if lo != hi else f"${money(lo)}"
        eps_label = f"{fy_e}: the {ge['doc']}'s {eps_fig} a diluted share ({ge['eps_guide_note']}), midpoint = ${money(eps_now)}"
    else:
        eps_now, eps_fig = eps_hist[last_fy], None
        eps_label = f"{fy_e}: no EPS range for the year yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        if wd:
            eps_label = f"{fy_e}: the year's EPS range withdrawn ({wd['doc']}), FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    # no sales guide in numbers in any release: the latest quarter's fixed-currency sales growth (the LLY and MMM rule)
    fwd = [latest["fc_pct"]] * 2
    fwd_kind = f"no {fy_now} sales guide in numbers: {latest['quarter']} fixed-currency sales growth from the release's segment table"
    fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} fixed-currency sales"
    fwd_short, fwd_period = f"{latest['quarter'][:2]} fixed-currency sales", latest["quarter"]
    fy_rev_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} fixed-currency growth, applied to the year"
    if "basis" in latest:                          # (ECL 2010-2013) what the growth is measured against, or leaves out
        fwd_label += f" {latest['basis']}"
        fy_rev_label += f" ({latest['basis']})"
    pf = latest.get("pf_base")
    if pf and pf["fy"] == cur_fy - 1:              # growth against a pro forma year applies to that pro forma year (display only)
        assert facts["sources"][pf["source"]]["published"] <= as_of
        fy_rev_label += f", on {pf['note']} of ${pf['rev_b']:.2f}B ({pf['source']})"
        last_rev = pf["rev_b"]
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    margin_name, margin_note = "Op. margin chg (ex special)", "no operating margin guide in numbers, so no guided step; the signal uses the latest quarter's change"
    # (ECL 2022-2026) sales and margin guided in numbers: method r2's own order, the next quarter's local-currency range, else the year's
    gq = next((g for g in reversed(guides) if g["source"] == latest["source"] and "q_organic" in g), None)
    gy, gr_, gm = stated("fy_organic"), stated("fy_reported"), next((g for g in reversed(guides) if "margin_step_bp" in g or "margin_pct" in g), None)
    sales_bits = []
    if gq or gy:
        g, k, period = (gq, "q_organic", gq["q_organic_period"]) if gq else (gy, "fy_organic", fy_now)
        fwd = list(g[k])
        fwd_kind = f"{period} organic sales growth, the {g['doc']}: '{g[k + '_quote']}'"
        fwd_label, fwd_short, fwd_period = f"{period} organic sales growth guide", f"{period} organic sales guide", period
        fy_rev_label = f"organic sales growth guide for {period}, applied to the year"
        sales_bits.append(f"organic sales growth {pct_range(*fwd)} in {period} ({g['doc']}: '{g[k + '_quote']}')")
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    if gr_:
        rlo, rhi = gr_["fy_reported"]
        fy_rev_b, fy_rev_label = last_rev * (1 + (rlo + rhi) / 2 / 100), f"{fy_now} reported sales guide {pct_range(rlo, rhi)} ({gr_['doc']})"
        sales_bits.append(f"reported sales {pct_range(rlo, rhi)} in {fy_now} ({gr_['doc']})")
    if gm:
        margin_guided = True
        prev_m = h["prev_fy_op_margin"]
        fy_margin_base = round(prev_m + sum(gm["margin_step_bp"]) / 200, 2) if "margin_step_bp" in gm else sum(gm["margin_pct"]) / 2
        margin_name = f"Op. margin step guided {fy_now}"
        margin_note = f"the {gm['doc']}: '{gm['margin_quote']}', on {h['fy_label']}'s {prev_m:.2f}%"
        sales_bits.append(f"operating margin {fy_margin_base:.2f}% ({margin_note})")
    if guides:
        gn = next((g for g in reversed(guides) if g["source"] == latest["source"] and "no_guide_quote" in g), None)
        bits = ([f"EPS {eps_fig} ({ge['eps_guide_note']})"] if ge else []) + \
               ([f"EPS range withdrawn ({wd['doc']}: '{wd['withdrawn_quote']}')"] if wd and not ge else []) + \
               ([f"no EPS range ({gn['doc']}: '{gn['no_guide_quote']}')"] if gn and not ge else []) + (sales_bits or ["no sales guide in numbers"]) + \
               ([f"in words ({gw['doc']}): '{gw['rev_words']}'"] if gw else []) + \
               ([f"{gw['q_components']} (components of the margin: display only)"] if gw and "q_components" in gw else []) + \
               [f"{g['q_eps']} (the quarter's range: display only)" for g in guides if g["source"] == latest["source"] and "q_eps" in g]
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    guide_ids = [g["source"] for g in guides]

    # ── dividend: the quarterly rate the latest 10-K's table shows for the fourth quarter ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    divs = [d for d in facts["dividends"] if h["published"] < d["published"] <= as_of]
    if divs:                                       # (ECL 2010-2013) a rate declared after the vintage, from its own 8-K
        dividend = round(divs[-1]["quarterly"] * 4, 2)
        dividend_note = f"{divs[-1]['note']}: '{divs[-1]['quote']}' ({divs[-1]['source']})"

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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a cleaning and sanitizing company on
    # these dates (OFFSHORE is scoped to IT services) ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    order = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]     # each read for ECL below (retro/README.md, "ECL")
    assert live and [k for _, k, _ in live] == order[:len(live)], (as_of, "a live theme needs its scope reading for ECL first", live)
    trade = h.get("trade", "cleaning and sanitizing")   # (ECL 2010-2013) from the FY2011 10-K, after the Nalco merger
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", f"No live theme covers {trade}"
    theme_summary = f"no theme in the registry is live for a {trade} company on this date; none has dated evidence"
    key_tail = (f"{h.get('key_buyers', 'Restaurants, hotels, hospitals and' + chr(10) + '  food plants')} buy the products every day; the bear needs their activity to fall and raw materials to outrun price.")
    why = h["why"]
    if len(live) > 1:                              # (ECL 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        neither = "neither" if len(live) == 2 else "none"
        why += (f"; no disruption theme in the registry is live for a {trade} company on this date (of the live themes, {scopes}: {neither} "
                f"names one), so the watch list is empty; {h['cloud_note']}")
        for k, note in (("ECOMMERCE", "retail_note"), ("ENERGY_TRANSITION", "energy_note"),      # (ECL 2014-2017) the scopes nearest its
                        ("EV", "ev_note"), ("CRYPTO", "crypto_note"), ("GENAI", "ai_note"), ("GLP1", "glp1_note")):      # customers, from the 10-K's own words;
            if k in [x for _, x, _ in live]:                                                    # (ECL 2018-2021) and the two newest
                why += "; " + h[note]
        theme_summary = f"no theme in the registry is live for a {trade} company on this date (CLOUD and OFFSHORE are scoped to IT)"
        if len(live) > 2:
            theme_summary = (f"no theme in the registry is live for a {trade} company on this date ({', '.join(k for _, k, _ in live)}: none names "
                             "its business)")
    kind, pit_risk = "DURABLE", 2
    nq = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (1 if latest['q'] == 4 else 0)}"
    cat3 = (f"(3) The {fy_now} outlook — EPS {eps_fig} ({ge['doc']}, {ge['eps_guide_note']})" if ge else
            f"(3) The {fy_now} outlook — EPS range withdrawn ({wd['doc']})" if wd else
            f"(3) The {fy_now} outlook — none yet")
    cat4 = f"(4) {nq} sales against the release's words" if gw else f"(4) A {fy_now} sales guide in numbers — none yet"

    if gq or gy:
        cat4 = f"(4) {nq} sales against the {fwd_label} {pct_range(*fwd)}"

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
           + [d["source"] for d in divs[-1:]] + ([pf["source"]] if pf and pf["fy"] == cur_fy - 1 else [])
           + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "fc_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    activity = (f"Activity: {latest['quarter']} fixed-currency sales {latest['fc_pct']:+.1f}%, net sales {latest['sales_pct']:+.1f}%; "
                f"{latest['note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} fixed currency {latest['fc_pct']:+.1f}%, operating margin {latest['op_margin']:.2f}% "
                   f"({latest['op_margin_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ecl.py from retro/facts/ECL.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); cleaning and sanitizing signals "
               "with Ecolab's rule-T thresholds")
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions, after the 1998 and 2003 splits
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
PREV_FC         = {R(prev_fc)}   # the previous print's fixed-currency sales growth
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, fixed currency {h['prev_fy_fc_growth']:+.1f}%{h.get('fc_growth_note', '')}; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B (operating cash flow ${h['ocf_b']:.3f}B less capital spending ${h['capex_b']:.3f}B), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ECL)")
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
