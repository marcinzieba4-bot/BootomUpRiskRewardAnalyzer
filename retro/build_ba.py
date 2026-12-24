#!/usr/bin/env python3
"""
Build BA retrospective models from the dated fact sheet (retro/facts/BA.json).

The BA sibling of build_lmt.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with Boeing's
own signals (retro/templates/ba_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded (Yahoo's last split, 1997-06-09, precedes every
     P/E window and every per-share fact used, so Yahoo's close is the price as traded),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any BA model was built; retro/README.md, "BA"):
  - EPS: diluted EPS from continuing operations, each year from the latest filing public on the date that reports it. A year for which
    the company publishes an EPS before the one-off items it lists uses that figure (2003, 2005, 2006 and 2007: the ACN and TGT rule).
    1997, a loss with no figure without one-offs alone, is excluded, so the history and the P/E window start with 1998 (the ACN FY02 rule).
    2009, whose charges are larger than its EPS, with no figure without them, is excluded as the latest year ('eps_excluded'; the NKE FY2018
    rule): its revenue and shares stay, its own days leave the P/E window and EPS growth is measured only between years in the history,
  - a Q4 release's full-year actuals extend the history until the 10-K, and the history keeps the ten fiscal years to the latest one;
    a release that republishes an earlier year's EPS restates it from its own date ('restates'),
  - current-FY EPS: the midpoint of the EPS guide in the release's outlook table (GAAP, as the table labels it),
  - forward revenue growth: no next-quarter guide, so the fiscal-year revenue guide in dollars, read against the last full year (the PFE,
    CAT and LMT rule); a level stated as about is a number (the LMT rule),
  - guided margin step: none. The tables guide segment margins, not the company's; the signal uses the latest quarter's margin change,
  - a release that says the guide does not reflect a known event and that a new one will come (Q1 2019, the 737 MAX) voids the year's range (the AAPL and LOW
    2020 rule): the last full year's EPS stands and BASE takes the latest quarter's revenue growth, until the company guides again. A guide on a restated
    year (2018, the new revenue standard) is read on the base the company states (the ACN FY19 and LMT 2018 rule),
  - 2019 to 2024 are losses, on the company's core figure too: excluded like 2009, so 2018's EPS stands from 2020 on. 2025's profit is smaller than one gain on a
    sale in it, with no figure without the gain, so it is excluded too (the AVGO FY2018 rule). No release from 2019-04-24 on guides revenue or EPS in numbers,
  - a release without an outlook table that withdraws no figure (Q3 2008, during the machinists' strike), and an announcement that the
    guide will be updated later, are words: the last numeric range stands and the words go in the guide line,
  - operating cash flow and airplane deliveries are guided too: display only, as no rule has an input for them.
Signals: contractual backlog at the quarter's end against the year-ago quarter's end (that quarter's own release: the MSFT and LMT rule),
revenues, commercial airplane deliveries in units, diluted EPS and the operating margin, each against the year-ago quarter in the release.
The kind is CYCLICAL, on the 10-K's own word for its two markets (label only). OFFSHORE, CLOUD from 2012-10-30, ECOMMERCE from 2015-01-01, STREAMING from
2015-08-04, ENERGY_TRANSITION from 2015-12-12, EV from 2020-01-01, CRYPTO from 2020-10-21, GENAI from 2022-11-30 and GLP1 from 2023-08-08 are the themes live to 2026; none is scoped to aircraft or defense. A segment change is a vintage from the release
that gives the last full year on the new lines (Q3 2017, Q1 2023). The builder refuses a date on which another theme is live, and any event, split or change of name, until its encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. Every release was filed on a Wednesday (from 2025 also on a Tuesday), before the open or during the session.

Usage
  python3 retro/build_ba.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_ba.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_ba.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_ba.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_ba.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_ba.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/BA/20*/ --no-index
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
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "BA.json")
ENGINE = os.path.join(HERE, "templates", "ba_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "BA")
SYMBOL = "BA"
LAST_SPLIT = "1997-06-09"          # Yahoo's last split; every per-share fact used and every P/E window comes after it
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"backlog": (-24, -12, 0, 53), "sales": (-27, -11, 4, 29), "deliveries": (-60, -28, 5, 49), "eps": (-78, -33, 12, 117),
                     "op_margin": (-1570, -760, 60, 330)}
RULE_T_UNITS = {"backlog": 1, "sales": 1, "deliveries": 1, "eps": 1, "op_margin": 10}
RULE_T_RAW = {"backlog": "backlog_m", "sales": "sales_m", "deliveries": "units", "eps": "eps"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "period_end", "raw", "backlog_prior_source", "backlog_prior_label",
              "sales_b", "sales_pct", "backlog_pct", "deliv_pct", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior", "eps_basis", "eps_pct",
              "diluted_shares_m", "next_print", "cash_return_text", "note", "fy_actual", "restates"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "rev_guide_usd_b", "eps_guide", "eps_words", "rev_words", "cfo_words", "deliv_words", "note",
              "withdrawn", "rev_base_usd_b", "rev_base_note"}                      # (BA 2018-2021) a guide that no longer stands; the base a guide states
OFFSHORE_SCOPE = "offshore delivery taking share in Western consulting, systems integration and outsourcing"
CLOUD_SCOPE = "public cloud displacing on-premise hardware, storage, legacy databases and data-center outsourcing"
LATER_SCOPES = {"ECOMMERCE": "online retail displacing physical stores, malls and distribution", "STREAMING": "streaming displacing linear television and pay-TV bundles",
                "ENERGY_TRANSITION": "decarbonization stranding oil, gas and coal reserves and refining",
                "EV": "battery-electric vehicles displacing combustion engines, their parts suppliers and fuel retail",
                "CRYPTO": "crypto assets displacing payment networks, banks and exchanges",
                "GENAI": "generative AI substituting software seats, information services, content and office work",
                "GLP1": "GLP-1 obesity drugs reducing demand for snacks, beverages and sleep-apnea, diabetes and heart devices"}      # in the order they go live


def eps_rng(lo, hi):
    return money(lo) if lo == hi else f"{money(lo)}-{money(hi)}"


def usd_rng(lo, hi):
    """a dollar level or range in billions: '$67-68B'"""
    return f"about ${lo:g}B" if lo == hi else f"${lo:g}-{hi:g}B"


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            if k == "op_margin":
                (o0, o1), (s0, s1) = r["op_m"], r["sales_m"]
                v = round((o1 / s1 - o0 / s0) * 1e4, 1)
            else:
                a, b = r[RULE_T_RAW[k]]
                v = round((b / a - 1) * 100, 2)
            assert v == rt[k]["values"][y], (k, y, "a rule-T value differs from its raw figures")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        f = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (f(2 * v[0] - med), f(v[0]), f(med), f(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round((b / a - 1) * 100, 1)
    m, m0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    e, e0 = p["eps_q"], p["eps_q_prior"]
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "backlog_pct": pct(r["backlog_prior_b"], r["backlog_b"]),
            "deliv_pct": pct(r["deliveries_prior"], r["deliveries"]), "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100, 1),
            "eps_pct": pct(e0, e) if e0 > 0 else round((e - e0) / abs(e0) * 100, 1),       # against a loss, over its absolute value (the CAT rule)
            "diluted_shares_m": r["diluted_shares_m"]}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert (p["q"] == 4) == ("fy_actual" in p), (p["quarter"], "a Q4 print, and only one, has full-year actuals")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert minus_years(as_of, 10) > LAST_SPLIT and retro_tool.split_factor(chart, as_of) == 1.0 and not [x for x in facts["splits"] if x["published"] <= as_of], \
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
    h = vintages[-1]                                   # latest annual history public on AS_OF
    for y, d in h["eps_detail"].items():
        assert d["figure"] == h["eps_normalized"][y] and facts["sources"][d["source"]]["published"] <= h["published"], (y, "differs from its printed figure")
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}       # an excluded year is still reported
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    themes = retro_tool.load_taxonomy()["themes"]
    live = sorted(k for k, t in themes.items() if t["live_from"] <= as_of)
    if set(live) - {"OFFSHORE", "CLOUD", *LATER_SCOPES}:
        sys.exit(f"{as_of}: themes {live} are live and the BA builder reads OFFSHORE, CLOUD, {', '.join(LATER_SCOPES)} only; decide the others first")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):       # the ten fiscal years to the latest one
                h[k] = {yy: v for yy, v in {**h[k], y: a[k]}.items() if int(yy) > a["fy"] - 10 and v is not None}
            if a["eps_normalized"] is None:           # a distorted year: reported, but not in the EPS history
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded_note"]}
            else:
                h["eps_detail"] = {**h["eps_detail"], y: {"reported": a["eps_reported"]}}
            h.update(fy_label=a["fy_label"], normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=f'FY{y[2:]} operating margin ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_backlog_pct=a["backlog_pct"], prev_fy_deliv_pct=a["deliv_pct"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})', groups=a["groups"], groups_basis=a["groups_basis"],
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})',
                     **{"check_words": a["check_words"]} if "check_words" in a else {})
    # a release that republishes an earlier year's EPS restates it until a 10-K vintage published after the print carries the year
    for p in prints:
        if p.get("restates") and p["published"] > h["published"]:
            for yy, rr in p["restates"].items():
                assert yy in h["eps_normalized"], (p["quarter"], yy, "restates a year outside the history")
                if "revenue_usd_b" in rr:              # the year's revenue too, where the release restates it
                    h["revenue_usd_b"] = {**h["revenue_usd_b"], yy: rr["revenue_usd_b"]}
                h.update(eps_normalized={**h["eps_normalized"], yy: rr["eps"]}, normalization=f'{h["normalization"]}; {rr["note"]}',
                         extended=f'{h["extended"]}, FY{yy[2:]} EPS restated by {p["source"]} ({p["published"]})')
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["backlog_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    last_fy = max(eps_hist)                            # the last full year in the history: cur_fy - 1 unless that year is excluded
    cur_fy = max(reported(h)) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]
    fy_prev_s = f"FY{max(rev) % 100:02d}"

    # ── guides for the current fiscal year, each field from the latest guide that states it ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    assert all(set(g) <= GUIDE_KEYS for g in guides), "a guide field with no encoding yet"
    wd = next((g for g in reversed(guides) if g.get("withdrawn")), None)       # it voids every earlier guide for its year (the LOW 2020 rule)
    standing = guides[guides.index(wd) + 1:] if wd else guides
    stated = lambda k: next((g for g in reversed(standing) if k in g), None)
    ge, gr = stated("eps_guide"), stated("rev_guide_usd_b")
    if ge:                                             # a dollar range: its midpoint
        eps_now = round(sum(ge["eps_guide"]) / 2, 3)
        eps_fig = f"${eps_rng(*ge['eps_guide'])}"
        eps_label = f"{fy_e} EPS, guide midpoint ({ge['doc']})"
    else:                                              # no numeric EPS guide: the last full year's EPS stands (rollover rule)
        eps_now = eps_hist[last_fy]
        eps_fig = None
        eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if h["eps_detail"].get(str(last_fy), {}).get("reported", eps_hist[last_fy]) != eps_hist[last_fy]:
        eps_label += (f"; the check's margin is FY{last_fy % 100:02d}'s as reported, one-offs included" if last_fy < 2009 else
                      f"; the check's margin and tax rate are FY{last_fy % 100:02d}'s as reported, one-offs included")
    if cur_fy > last_fy + 1:
        eps_label += "".join(f"; FY{y % 100:02d} is excluded from the EPS history" for y in range(last_fy + 1, cur_fy)) + f"; the check's margin and tax rate are FY{(cur_fy - 1) % 100:02d}'s as reported, {h.get('check_words', 'charges included')}"
    if gr:                                             # a dollar range, read against the last full year (the PFE rule)
        base_rev = gr.get("rev_base_usd_b", last_rev)       # a guide on a restated year steps from the base the company states (the ACN FY19 and LMT 2018 rule)
        fwd = [round((v / base_rev - 1) * 100, 1) for v in gr["rev_guide_usd_b"]]
        rev_fig = usd_rng(*gr["rev_guide_usd_b"])
        fwd_kind = f"fiscal-year revenue guide {rev_fig} on {fy_prev_s}'s ${base_rev:.3f}B{', ' + gr['rev_base_note'] if 'rev_base_note' in gr else ''} (no next-quarter guide)"
        fy_rev_b, fy_rev_label = sum(gr["rev_guide_usd_b"]) / 2, f"{fy_now} revenue guide" + (" midpoint" if gr["rev_guide_usd_b"][0] != gr["rev_guide_usd_b"][1] else "")
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide", f"{fy_now} guide", fy_now
    else:                                              # no revenue guide in numbers: the latest quarter's growth as reported
        fwd = [latest["sales_pct"]] * 2
        rev_fig = None
        fwd_kind = f"no revenue guide in numbers: {latest['quarter']} growth as reported"
        fy_rev_b = last_rev * (1 + latest["sales_pct"] / 100)
        fy_rev_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} growth, applied to the year"
        fwd_label = f"no {fy_now} revenue guide in numbers, {latest['quarter']} growth"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} revenues", latest["quarter"]
    if ge and gr:
        assert ge is gr, "one outlook table states both"
        guide_text = (f"{fy_now} guide ({ge['doc']}): revenues {rev_fig}; EPS (GAAP) {eps_fig}; operating cash flow {ge['cfo_words']} and "
                      f"{ge['deliv_words']} commercial deliveries (display only)")
        if "rev_base_usd_b" in gr:
            guide_text += f"; the revenue guide is read on {fy_prev_s}'s ${base_rev:.3f}B, {gr['rev_base_note']}"
    elif wd:
        guide_text = f"{fy_now}: no guide in numbers stands"
        if guides[-1] is not wd:                       # the words since then follow below
            guide_text += f"; {wd['note']}"
    else:
        guide_text = f"{fy_now}: no guide in numbers yet"
    guide_text += "".join(f"; {g['note']}" for g in guides[-1:] if g.get("note"))       # words since the last table
    margin_guided = False                          # no margin guide in numbers for the company: no guided step
    fy_margin_base = h["prev_fy_op_margin"]

    d_ = [d for d in facts["dividends"] if d["published"] <= as_of][-1]
    dividend, dividend_note, dividend_src = round(d_["quarterly"] * 4, 4), d_["note"], d_["source"]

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
    fy = lambda d: min(int(d[:4]), cur_fy)     # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))      # an excluded year's own days leave the window
    window = [d for d in window if fy(d) not in excluded]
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

    # ── era-dependent text, from facts only: no disruption theme in scope for an aircraft and defense maker ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live theme covers aircraft or defense"
    key_tail = h.get("key_tail") or ("The 10-K says airline customers\n"
                                     "  may ask to cancel, modify or reschedule orders, and ties demand to traffic growth.")
    reading = (f"OFFSHORE (live from {themes['OFFSHORE']['live_from']}) is scoped to {OFFSHORE_SCOPE}, not to aircraft or defense systems")
    if "CLOUD" in live:
        assert "CLOUD" in h.get("theme_reads", {}), (as_of, "the vintage needs a reading of CLOUD")
        reading = (f"OFFSHORE (live from {themes['OFFSHORE']['live_from']}) is scoped to {OFFSHORE_SCOPE}, and CLOUD (live from {themes['CLOUD']['live_from']}) to {CLOUD_SCOPE}, "
                   f"neither to aircraft or defense systems ({h['theme_reads']['CLOUD']})")
    later = [k for k in LATER_SCOPES if k in live]
    if later:
        reads = h.get("theme_reads", {})
        assert {"CLOUD", *later} <= set(reads), (as_of, "the vintage needs a reading of", later)
        parts = [f"{k} (live from {themes[k]['live_from']}) to {scope}" for k, scope in {"CLOUD": CLOUD_SCOPE, **LATER_SCOPES}.items() if k in live]
        reading = (f"OFFSHORE (live from {themes['OFFSHORE']['live_from']}) is scoped to {OFFSHORE_SCOPE}, {', '.join(parts[:-1])} and {parts[-1]}, "
                   f"none of them to aircraft or defense systems ({', '.join(reads[k] for k in ['CLOUD'] + later)})")
    theme_summary = reading + ", so no theme in scope has dated evidence"
    why = h["why"] + "; " + reading + ", so no disruption theme in scope is live"
    cat3 = (f"(3) {fy_now} EPS guide {eps_fig} ({ge['doc']}): the company's own read of the year, pension and development expense included"
            if ge else f"(3) A {fy_now} EPS guide in numbers — none yet")
    if wd and not ge:
        cat3 = f"(3) A new {fy_now} EPS guide, which the {wd['doc']} puts off to 'a future date'"
    cat4 = (f"(4) {fy_now} revenue guide {rev_fig} ({gr['doc']}): deliveries and program volume in one number" if gr else
            f"(4) A {fy_now} revenue guide in numbers — none yet")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before it: before the open or during the session
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company, exchange = h["company"], h["exchange"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [latest["backlog_prior_source"]] + [g["source"] for g in guides] + [dividend_src])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, BA and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/BA/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "backlog_pct", "deliv_pct", "op_margin", "op_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct", "eps_basis")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r = latest["raw"]
    op = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f}M)"
    volumes = (f"Contractual backlog ${r['backlog_b']:.1f}B at the quarter's end against ${r['backlog_prior_b']:.1f}B at {latest['backlog_prior_label']} "
               f"({latest['backlog_pct']:+.1f}%); {r['deliveries']} commercial airplanes delivered against {r['deliveries_prior']} a year earlier "
               f"({latest['deliv_pct']:+.1f}%); earnings from operations {op(r['op_m'])} against {op(r['op_prior_m'])}"
               + (f"; {latest['note']}" if latest.get("note") else ""))
    R = repr
    head = f'''#!/usr/bin/env python3
"""
BA Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: BA)  ·  {h["business_line"]}
Generated by retro/build_ba.py from retro/facts/BA.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "BA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); aerospace signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # operating margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_BACKLOG    = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%, contractual backlog {h['prev_fy_backlog_pct']:+.1f}%, commercial deliveries {h['prev_fy_deliv_pct']:+.1f}%; {latest['quarter'].split()[0]} operating margin {latest['op_margin']:.2f}% ({latest['op_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['cash_label']} year-end {h['cash_words']} ${h['cash_b']:.3f}B, {h['cash_label']} operating cash flow {'-' if h['ocf_b'] < 0 else ''}${abs(h['ocf_b']):.3f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/BA)")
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
