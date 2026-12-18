#!/usr/bin/env python3
"""
Build DTE retrospective models from the dated fact sheet (retro/facts/DTE.json).

The DTE sibling of build_d.py (the Dominion builder, itself the ETR, NEE and SO builders): the same frozen rules (retro method r2),
the same weekly dates and the same market statistics, with DTE's own signals (retro/templates/dte_engine.py.tmpl). For each as-of
date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (Yahoo's one factor, 1175:1000 on 2021-07-01,
     the DT Midstream spin-off, is the 'distributions' record: before that date it is undone, so the close is the price as traded, and
     from it its factor is undone for the days before it; the builder refuses a date on or after a factor it has not encoded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The company is DTE Energy Company, NYSE: DTE, on every date of the range, the holding company of Detroit Edison (an electric
utility) and MichCon (a gas utility) with non-utility businesses. Its 10-K reports DTE Energy's consolidated figures and per-share
data, which are used. Its fiscal year is the calendar year (retro/README.md, "DTE"):
  - EPS is GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (synthetic fuel in
    continuing operations as each filing reports it: to the FY2006 10-K for every year, and for 1998-2002 in the later vintages; a
    discontinued operation from the Q4 2007 release and the FY2007 10-K), except 2006-2008 at the company's operating EPS on the
    synthetic-fuel-free basis, whose excluded items are all one-offs (the ACN rule). The operating figures of 2006 and before on the
    earlier basis also remove the synthetic fuel oil hedges' marks (timing items that recur) and are unused.
  - Current-FY EPS is the midpoint of the latest operating EPS range for the year while its basis is usable; a dated
    'basis_statements' record (2007: every range excludes synthetic fuel, then in continuing operations) makes the year's ranges
    display only, and the last full year's EPS stands (the rollover rule, the D 2008 reading).
  - No filing guides revenue or a margin in numbers: BASE is the latest quarter's operating revenue growth as reported plus the buyback
    (the UNP, NEE, ETR and D rule), and the margin signal uses the latest quarter's change in the operating margin.
  - The quarterly EPS signal is diluted EPS from continuing operations as reported (the quarterly operating figures normalize the
    effective tax rate across quarters every year, and in 2007 remove synthetic fuel's marks: recurring items).
A Q4 release comes weeks before its 10-K, so a Q4 print carries its year's actuals (fy_actual) until the 10-K, with the earlier year
the release restates ('restates': FY2006's operating EPS without synthetic fuel in the Q4 2007 release, FY2007's revenue in the Q4
2008 release), the history kept at the ten fiscal years to the latest one. No disruption theme in taxonomy_eras.json is live for an
electric and gas utility in 2008-2009 (OFFSHORE is scoped to IT services), so the watch list is empty; the builder refuses events, a
change of company name, a split or distribution it has no record for and any live theme beyond OFFSHORE until DTE's reading is decided
on its own words.

From 2014 (retro/README.md, "DTE 2014-2017"): the company's operating earnings also exclude 'certain mark-to-market adjustments' (a
recurring mark) from the Q4 2013 release, so 2013 on are GAAP diluted EPS and each year's operating range is a field only until that year's
first reconciliation, its Q1 release (a dated 'basis_statements' record with 'what'; the D 2014-2017 computed rule); from the Q3 2015
release the electric sales come from the same-day 10-Q ('gwh_source'); from ECOMMERCE's 2015-01-01 each vintage carries its own 10-K's
reading of every live theme ('theme_reads', the D and ETR encoding), none in scope for DTE, so the watch list stays empty.

From 2018 (retro/README.md, "DTE 2018-2021"): the releases print no consolidated statements, so a print's revenue, operating income and
diluted shares come from the 10-Q accepted the same day ('figures_source'; a Q4 from the same-day 10-K less the Q3 10-Q's nine months);
EV and CRYPTO join the themes each vintage reads on its own 10-K; the DT Midstream spin-off (2021-07-01) is a 'distributions' record,
prices as traded, the history keeping DT Midstream until a filing restates it.

From 2022 (retro/README.md, "DTE 2022-2026"): the 10-Ks print no five-year data, so each vintage takes its statement of operations'
three years and carries the rest (the FY2021 10-K restates 2019-2021 from continuing operations, DT Midstream discontinued, 2018 and before
keeping it, a seam as published); GENAI and GLP1 join the themes each vintage reads on its own 10-K; the pending DTE Vantage sale is text
('pending_deals'), and the vintage's year-end cash is DTE Energy's consolidated cash, cash equivalents and restricted cash ('cash_note').

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every release of the range came after the close (counted from the next trading day; the Q2 2007
release before the open); a release whose next trading day is a Friday dates its week on that day (the AVGO and NEM rule).

Output goes to staging/retrospective/DTE until the series is added to the archive (--out archive/retrospective/DTE).

Usage
  python3 retro/build_dte.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_dte.py 2008-02-22
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/DTE/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "DTE.json")
ENGINE = os.path.join(HERE, "templates", "dte_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "DTE")
SYMBOL = "DTE"                   # the series key and Yahoo's symbol; the listing of each date comes from 'listings'
# rule T, the engine's signal thresholds over 1997-2006 (the FY2006 10-K, the vintage public on 2008-01-04): (BEAR, BASE, BULL, XBULL);
# the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"elec": (-98, -40, 17, 85), "gwh": (-2, -2, -1, 4), "revenue": (-8, 0, 8, 28), "eps": (-72, -37, -2, 76),
                     "margin": (-860, -590, -310, 330)}
RULE_T_KEYS = {"elec": (1, False), "gwh": (1, False), "revenue": (1, False), "eps": (1, False),
               "margin": (10, False)}           # (rounding unit, lower is better)
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_lo", "eps_hi", "display", "basis"}
# (DTE 2014-2017) the live themes a vintage reads on its own 10-K's words ('theme_reads', from the FY2013 vintage)
READ_THEMES = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",   # EV and CRYPTO: DTE 2018-2021
               "GENAI", "GLP1"}                                                                         # GENAI and GLP1: DTE 2022-2026
ENCODED_FACTORS = {"2021-07-01"}    # Yahoo factors encoded as distributions: the DT Midstream spin-off (DTE 2018-2021)


def fiscal_year_end(n):
    """DTE's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, raw):
    if k == "margin":
        (o0, o1), (r0, r1) = raw["oi_m"], raw["revenue_m"]
        return round((o1 / r1 - o0 / r0) * 10000, 1)
    a, b = raw[{"elec": "ni_m", "gwh": "gwh", "revenue": "revenue_m", "eps": "eps"}[k]]
    return round((b / a - 1) * 100, 2)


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
    """Re-derive a print's growth rates, margins and EPS growth from its raw published figures (they must match the fact sheet)."""
    r = p["raw"]
    g = lambda a, b: round(round((b / a - 1) * 100, 2), 1) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)   # CAT rule
    m, m0 = r["oi_m"] / r["rev_m"] * 100, r["oi_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g(r["rev_prior_m"], r["rev_m"]),
            "elec_pct": g(r["elec_prior_m"], r["elec_m"]), "gwh_pct": g(r["gwh_prior"], r["gwh"]),
            "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
            "eps_pct": g(p["eps_q_prior"], p["eps_q"]), "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert p["eps_basis"] == "as reported" and (p["eps_q"], p["eps_q_prior"]) == (r["eps_gaap"], r["eps_gaap_prior"]), \
        (p["quarter"], "the quarterly EPS signal is diluted EPS from continuing operations as reported")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    taxonomy = retro_tool.load_taxonomy()["themes"]
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    ydate = lambda v: dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat()
    yahoo = {ydate(v): v["numerator"] / v["denominator"] for v in chart.get("events", {}).get("splits", {}).values()}
    # no split is encoded: every split record must follow AS_OF (on_basis then restates nothing); a factor of the price data on or before
    # AS_OF must be an encoded distribution (split_factor undoes the later factors, so the close is the price as traded)
    assert not [x for x in facts["splits"] if x["published"] <= as_of or x["effective"] <= as_of], \
        (as_of, "the DTE builder has no split encoding yet")
    dists = facts.get("distributions", [])
    assert {x["effective"] for x in dists if x["effective"] <= as_of} <= ENCODED_FACTORS, (as_of, "a distribution with no encoding")
    assert not [d for d in yahoo if d <= as_of and d not in {x["effective"] for x in dists}], \
        (as_of, "a factor of the price data on or before AS_OF that the DTE builder has not encoded")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    # (DTE 2018-2021) a distribution (the DT Midstream spin-off, one DT Midstream share for every two DTE shares) is not a split: Yahoo books
    # it as a 1175:1000 split on 2021-07-01, so from that date its factor is undone for the days before it and every price stays as traded
    # (the SO, OKE, HON, WMB and IBM 'distributions' rule; the drop stays in the series); per-share facts are not restated, and the history
    # keeps DT Midstream until a filing restates it
    dist_now = [x for x in dists if x["effective"] <= as_of]
    for x in dist_now:
        assert x["kind"] == "spin-off" and round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "Yahoo's factor")
        assert facts["sources"][x["source"]]["published"] <= x["effective"], (x["effective"], "a distribution before its filing")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) - {"words"} == GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) ^ GUIDE_KEYS)
        assert g["eps_lo"] <= g["eps_hi"] and g["eps_lo"] > 0, (g["doc"], "a guide must be a positive range")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the D builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [n for n in facts["company_names"] if n["published"] <= as_of]:
        sys.exit(f"{as_of}: a change of company name needs its encoding first")
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:                               # a print public on AS_OF must match its raw figures
        check_print(p)
    later_splits = [s for s in facts["splits"] if s["effective"] <= as_of]
    basis_note = lambda pub: "".join(f" (per-share figures in this text before the {s['ratio']:g}-for-1 split effective {s['effective']})"
                                     for s in later_splits if pub < s["effective"])
    ratio = lambda pub: math.prod(s["ratio"] for s in later_splits if pub < s["effective"])
    facts, split_ids = on_basis(facts, as_of)
    for g in facts["guides"]:                      # the guides' ranges on the AS_OF share basis (on_basis knows 'eps_guide' only)
        r_ = ratio(g["published"])
        if r_ != 1:
            g["eps_lo"], g["eps_hi"] = g["eps_lo"] / r_, g["eps_hi"] / r_
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage; the history keeps the ten
    # fiscal years to the latest one (the HON, UPS and WM rule)
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):                      # the 10-K vintage, once out, wins
            y = str(a["fy"])
            keep = lambda d: {k: v for k, v in d.items() if int(k) > a["fy"] - 10}
            rs = a.get("restates", {})               # an earlier year the release republishes (its EPS or revenue), until the 10-K
            assert set(rs) <= {"eps", "revenue_usd_b"} and all(int(k) < a["fy"] for d in rs.values() for k in d), (p["quarter"], rs)
            h.update(fy_label=a["fy_label"], eps_normalized=keep({**h["eps_normalized"], **rs.get("eps", {}), y: a["eps_normalized"]}),
                     eps_excluded=keep(h.get("eps_excluded", {})),
                     revenue_usd_b=keep({**h["revenue_usd_b"], **rs.get("revenue_usd_b", {}), y: a["revenue_usd_b"]}),
                     diluted_shares_m=keep({**h["diluted_shares_m"], y: a["diluted_shares_m"]}),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}' + (f'; {a["restates_note"]}' if rs else ""),
                     prev_fy_margin=a["margin"], prev_fy_margin_note=a["margin_note"],
                     check_pretax_note=f'{h["check_pretax_note"]}; {a["carried_note"]}',
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_elec_pct=a["elec_pct"], prev_fy_gwh_pct=a["gwh_pct"],
                     prev_fy_elec_m=a["elec_m"], prev_fy_gwh=a["gwh"],
                     sources=h["sources"] + [p["source"]], extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    for p in prints:                               # (DTE 2014-2017) a Q4 print without its year: the 10-K vintage must already hold it
        assert p["q"] != 4 or p.get("fy_actual") or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print without its year or its 10-K")
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, "the previous quarter must be in the fact sheet"
    prev = (public[i - 1]["elec_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    assert all(y < min(eps_hist) for y in excluded), "an excluded year inside the history needs its encoding first"
    # a leading excluded year: the history (EPS, revenue and shares) and the P/E window start after it
    lead = max(excluded) if excluded else None
    rev = {int(k): v for k, v in h["revenue_usd_b"].items() if lead is None or int(k) > lead}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items() if lead is None or int(k) > lead}
    assert min(rev) == min(shares) == min(eps_hist) and max(rev) == max(shares) == max(eps_hist), (as_of, "history spans differ")
    pe_start = f"{lead + 1}-01-01" if lead else None
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: the latest guidance range's midpoint on a usable basis, else the last full year's EPS ──
    allg = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    # the latest guide for the year decides; it is usable until a filing states that the year's operating measure and guidance leave a
    # business's own results out ('basis_statements': synthetic fuel's results in 2007), then the last full year's EPS stands (the rollover
    # rule; retro/README.md, "DTE")
    latest_g = allg[-1] if allg else None
    stated = [b for b in facts.get("basis_statements", []) if b["published"] <= as_of and b["fy"] == cur_fy]
    guides = [latest_g] if latest_g is not None and not stated else []
    shown = ([dict(latest_g, unused=stated[0]["note"], unused_source=stated[0]["source"],
                   what=stated[0].get("what", "synthetic fuel's own results"))] if latest_g is not None and stated else [])
    if guides:
        g = guides[-1]
        eps_now = round((g["eps_lo"] + g["eps_hi"]) / 2, 2)
        eps_label = (f"{fy_e} guide midpoint ${money(g['eps_lo'])}-{money(g['eps_hi'])} ({g['doc']}, {g['published']}"
                     + (f"; ${money(g['eps_lo'] * ratio(g['published']))}-{money(g['eps_hi'] * ratio(g['published']))} before the split"
                        if ratio(g["published"]) != 1 else "") + ")")
        guide_text = (f"{fy_now}: operating EPS guidance ${money(g['eps_lo'])}-{money(g['eps_hi'])} ({g['doc']}, {g['published']}): "
                      f"{g['display']} — basis: {g['basis']}" + (f"; {g['words']}" if g.get("words") else "") + basis_note(g["published"])
                      + f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth)")
    elif shown:
        g, gs = None, shown[-1]
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no EPS guide on a usable basis (the {gs['doc']}'s operating range leaves {gs['what']} "
                     f"out), FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
        guide_text = (f"{fy_now}: operating EPS guidance ${money(gs['eps_lo'])}-{money(gs['eps_hi'])} ({gs['doc']}, {gs['published']}, "
                      f"display only): {gs['display']} — basis: {gs['basis']}; {gs['unused']}" + (f"; {gs['words']}" if gs.get("words") else "")
                      + basis_note(gs["published"]) + f"; no revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth)")
    else:
        g = None
        eps_now = eps_hist[last_fy]
        eps_label = f"{fy_e}: no EPS guide in scope, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        guide_text = f"{fy_now}: no EPS, revenue or margin guide in numbers in scope (BASE takes {latest['quarter']} revenue growth)"
    # (DTE 2022-2026) a pending deal is text until it closes ('pending_deals': the DTE Vantage sale, agreed 2026-11-01)
    guide_text += "".join(f"; (pending) {d['note']}" for d in facts.get("pending_deals", [])
                          if d["published"] <= as_of and not (d.get("closed") and d["closed"] <= as_of))
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short, fwd_period = (f"no {next_q} revenue guide, {latest['quarter']} revenue as reported",
                                        f"{latest['quarter'][:2]} revenue", latest["quarter"])
    margin_guided = False
    fy_margin_base = h["prev_fy_margin"]

    # ── dividend: the latest declared regular rate ──
    divs = [(d["published"], d["quarterly"] * 4, d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))
    div_pub, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])
    dividend_note += basis_note(div_pub)

    # ── the listing of the date ──
    lst = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert lst, (as_of, "no listing in scope")
    exchange, listed = lst[-1]["exchange"], lst[-1]["symbol"]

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
    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start)]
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

    # ── era text: no disruption theme in the registry is live for an electric and gas utility on these dates ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live for a utility", "No disruption theme is live for an electric and gas utility"
    theme_summary = "no disruption theme is live for an electric and gas utility on this date"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in taxonomy.items() if t["live_from"] <= as_of))
    if [k for _, k, _ in live] == ["OFFSHORE"]:
        why = h["why"] + ("; no disruption theme in the registry is live for an electric and gas utility on this date (OFFSHORE is "
                          "scoped to '" + live[0][2] + "'), so the watch list is empty")
    elif h.get("theme_reads") and set(k for _, k, _ in live) <= READ_THEMES:
        # (DTE 2014-2017) from the FY2013 vintage every live theme with its registered scope and the vintage's own reading of its 10-K's
        # words for each (the D and ETR 2014-2017 wording); none names DTE (no reserves or refinery of its own), so the watch list stays empty
        reads = h["theme_reads"]
        assert all(k in reads for _, k, _ in live if k != "OFFSHORE"), (as_of, "the vintage needs its own reading of every live theme")
        scopes = ", ".join(f"{k} {'is scoped to' if i_ == 0 else 'to'} '{sc}'" for i_, (_, k, sc) in enumerate(live))
        readings = "; ".join(f"{k}: {reads[k]}" for _, k, _ in live if k != "OFFSHORE")
        why = h["why"] + ("; no disruption theme in the registry is live for an electric and gas utility on this date (of the live themes, "
                          f"{scopes}; read on the vintage's own 10-K: {readings}), so the watch list is empty")
    elif [k for _, k, _ in live] == ["OFFSHORE", "CLOUD"]:
        # (DTE 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the D, NEE and ETR 2010-2013 wording), and
        # the vintage's own reading of its 10-K
        assert h.get("theme_note"), (as_of, "the vintage needs its own reading of the CLOUD theme")
        scopes = ", ".join(f"{k} {'is scoped to' if i_ == 0 else 'to'} '{sc}'" for i_, (_, k, sc) in enumerate(live))
        why = h["why"] + ("; no disruption theme in the registry is live for an electric and gas utility on this date (of the live themes, "
                          f"{scopes}: none names an electric or gas utility, and {h['theme_note']}), so the watch list is empty")
    else:
        sys.exit(f"{as_of}: a theme outside {sorted(READ_THEMES)} is live ({[k for _, k, _ in live]}) or the vintage has no reading of it; "
                 "decide its reading on DTE's own words first")
    kind, pit_risk = "DURABLE", 2
    if not g and shown:
        cat3 = (f"(3) The {fy_now} operating EPS guidance (${money(shown[-1]['eps_lo'])}-{money(shown[-1]['eps_hi'])}, {shown[-1]['doc']}) — "
                f"display only: it leaves {shown[-1]['what']} out, so FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the multiple")
    elif g:
        cat3 = (f"(3) The {fy_now} operating EPS guidance (${money(g['eps_lo'])}-{money(g['eps_hi'])}, {g['doc']}) — midpoint "
                f"${money(eps_now)} anchors the multiple")
    else:
        cat3 = f"(3) A {fy_now} EPS guidance range — none in any filing; FY{last_fy % 100:02d}'s ${money(eps_now)} anchors the multiple"
    rw = latest["raw"]
    uname = latest.get("utility_name", "Detroit Edison")     # (DTE 2010-2013) DTE Electric from the Q4 2012 release, as it prints it
    seg = latest.get("segment_label", "Electric Utility (Detroit Edison)")
    cat4 = (f"(4) {uname}'s electric sales — {latest['gwh_pct']:+.1f}% in {latest['quarter']} ({rw['gwh_prior']:,.0f} to "
            f"{rw['gwh']:,.0f} GWh): the Michigan economy and the auto industry, weather and Electric Choice")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert any(w in rt for w in ("before the open", "during the session", "after the close: counts from " + as_of)), \
            (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = (f"(day of the {same_day[-1]['quarter']} print, public before the open)" if "before the open" in rt else
               f"(day of the {same_day[-1]['quarter']} print, released during the session)" if "during the session" in rt else
               f"(first trading day after the {same_day[-1]['quarter']} release, made after the previous close)")

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [p["gwh_source"] for p in prints if p.get("gwh_source")]
           + [public[i - 1]["source"]] + ([dividend_src] if dividend_src else [])
           + [p["figures_source"] for p in prints if p.get("figures_source")]
           + [x[k] for x in dist_now for k in ("source", "completed_source") if x.get(k) and facts["sources"][x[k]]["published"] <= as_of]
           + [lst[-1]["source"]] + split_ids + ([g["source"]] if g else []) + ([shown[-1]["source"], shown[-1]["unused_source"]] if shown else []))
    sources = [dict(id=i, **{k: v for k, v in facts["sources"][i].items() if k != "accession"}) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": f"Yahoo Finance daily prices, {listed} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "margin", "margin_bp", "elec_pct", "gwh_pct",
                   "eps_q", "eps_q_prior", "eps_pct", "eps_basis")
    volumes = (f"the release's segment net income: {seg} {latest['elec_pct']:+.1f}% (${rw['elec_prior_m']:,.0f}M "
               f"to ${rw['elec_m']:,.0f}M reported); {uname}'s total electric sales {latest['gwh_pct']:+.1f}% ({rw['gwh_prior']:,.0f} to "
               f"{rw['gwh']:,.0f} GWh" + ("" if latest.get("gwh_source") else ", the sales analysis") + (f"; {latest['gwh_note']}" if latest.get("gwh_note") else "") + f"); operating revenues {latest['sales_pct']:+.1f}% (${rw['rev_prior_m']:,.0f}M to "
               f"${rw['rev_m']:,.0f}M); operating income ${rw['oi_prior_m']:,.0f}M to ${rw['oi_m']:,.0f}M"
               + (f" ({latest['figures_note']})" if latest.get("figures_note") else "") + f"; EPS: {latest['eps_note']}")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year (no {fy_now} revenue guide)"
    dil_note = f"the release's weighted-average diluted shares ({latest['quarter']}; display only)"
    window_note = (f"; FY{lead} excluded (the AAPL FY2002 test), so the window starts {pe_start}" if lead else "")
    dist_text = "".join(f"; (distribution) {x['note']}" + (f"; {x['completed_note']}" if x.get("completed_note") and
                        facts["sources"][x["completed_source"]]["published"] <= as_of else "") for x in dist_now)
    if dist_now:
        window_note += "; the days before " + ", ".join(x["effective"] for x in dist_now) + " priced as traded, with the distributed business"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_dte.py from retro/facts/DTE.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"   # series key
LISTED_SYMBOL = "{listed}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); utility holding company signals on DTE's own lines")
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
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF, on the AS_OF share basis{window_note}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(dict.fromkeys(h["sources"]))}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{("; " + "; ".join(excluded.values())) if excluded else ""}{("; " + h["split_note"]) if h.get("split_note") else ""}{dist_text}
REVENUE_HIST  = {R(rev)}   # DTE Energy operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # diluted, millions ({h["shares_note"]})
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # {h["prev_fy_margin_note"]}
CHECK_MARGIN_PCT = {h["check_pretax_margin"]}   # pre-tax margin, for the EPS check: {h["check_pretax_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_ELEC       = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}   # {dil_note}
GROUPS          = {R([tuple(g_) for g_ in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, the Electric Utility segment's net income {h['prev_fy_elec_pct']:+.1f}% (${h['prev_fy_elec_m']:,.0f}M), {h.get('utility_name', 'Detroit Edison')}'s electric sales and deliveries {h['prev_fy_gwh_pct']:+.1f}% ({h['prev_fy_gwh']:,.0f} GWh); {latest['quarter']} operating margin {latest['margin']:.1f}% ({latest['margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fy_label']} year-end cash ${h['cash_b']:.3f}B{(' (' + h['cash_note'] + ')') if h.get('cash_note') else ''}, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
VOLUMES_TEXT    = {R(volumes)}
CAPITAL_RETURN  = {R(h["cash_return_text"])}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/DTE)")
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
