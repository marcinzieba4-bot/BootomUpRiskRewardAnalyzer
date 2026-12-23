#!/usr/bin/env python3
"""
Build HAL retrospective models from the dated fact sheet (retro/facts/HAL.json).

The HAL sibling of build_slb.py: the same frozen rules (retro method r2), the same weekly dates and market statistics, with
Halliburton's own oilfield services signals (retro/templates/hal_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's series is adjusted for the 2-for-1 split of
     2006-07-17, before every date built, so the close is the price as traded and the window is on one share basis (the fact
     sheet halves every per-share figure printed before the split). KBR left through an exchange offer for Halliburton shares
     (April 2007), so no price factor exists and the days before it are priced with that business (the SO Mirant reading),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The method r2 inputs (decided before any HAL model was built; retro/README.md, "HAL"):
  - EPS: GAAP diluted EPS from continuing operations; a year the company published without its one-off items uses that figure (2002,
    a loss at GAAP: the ACN and BKR rule). 1998, a loss with no such figure on its basis, is excluded, and the history and the P/E
    window start with 1999 (the ACN FY02 and BKR 1998 rule),
  - each year from the latest filing public on the date that reports it. A quarterly release that prints an earlier year on a new
    basis ('restates') replaces it from its own date: 2005 and 2006 revenue without KBR (Q3 2007 release), 2006 EPS without KBR
    (Q4 2007), 2007 and 2008 under the accounting standards adopted on 2009-01-01 (Q1 2009). The FY2009 10-K does the same for 2005 and
    2006, and with its figures 1999 leaves the ten years and the window's fixed start no longer binds,
  - current-FY EPS: the last full year's (the rollover rule): no filing guides EPS, revenue or a margin in numbers,
  - forward revenue growth: the latest quarter's total revenue growth, as reported (the UNP, XOM, BKR and SLB rule),
  - guided margin step: none; the margin signal uses the latest quarter's change,
  - the sentence on markets and the 20% growth target for revenue outside North America (a region's, not the company's) are display only.
The margins are the release's own without items, for the quarter and, where the same table prints it, for the year-ago quarter
('seg_prior_adj_m', 'op_prior_adj_m'; from Q3 2010). An item booked in corporate costs moves the operating margin alone ('corp_items_m').
From the Q4 2013 release the company publishes its full-year EPS without items; those years use it ('eps_reported' keeps the reported figure; 2012 is restated by the
same release). A year that is a loss on that figure too (2016) leaves the EPS history ('eps_excluded'; the XOM FY2020 and NKE FY2018 rule): it stays reported, its
own days leave the P/E window, and the last full year in the history stands as current-year EPS. A guide for the next quarter's EPS alone ('quarter_guide', Q1 2014)
and the sheet's 'notes' (the agreed purchase of Baker Hughes and its end, an operational update before the results) are display only: no rule has an input for them.
The kind is CYCLICAL on the 10-K's own words. OFFSHORE is scoped to IT services; a later theme (CLOUD, live from 2012-10-30) needs its
reading on the 10-K then current ('theme_reads'). Any other live theme, any event, guide, change of name or split is refused until its encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, but the trading day after a print in a print's week. The
8-Ks that carry the releases were accepted on a Tuesday, a Wednesday or a Thursday, one or more days after the release itself (one to four by
the calendar), so each is used late, never early.

Usage
  python3 retro/build_hal.py --weekly 2008-01-01 2009-12-31      # 105 dates, 2008-01-04 .. 2009-12-31
  python3 retro/build_hal.py --weekly 2010-01-04 2013-12-31      # 209 dates, 2010-01-08 .. 2013-12-31
  python3 retro/build_hal.py --weekly 2014-01-06 2017-12-31      # 208 dates, 2014-01-10 .. 2017-12-29
  python3 retro/build_hal.py --weekly 2018-01-01 2021-12-31      # 209 dates, 2018-01-05 .. 2021-12-31
  python3 retro/build_hal.py --weekly 2022-01-03 2026-12-18      # 259 dates, 2022-01-07 .. 2026-12-18
  python3 retro/build_hal.py 2008-02-01
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/HAL/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "HAL.json")
ENGINE = os.path.join(HERE, "templates", "hal_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "HAL")
SYMBOL = "HAL"
SPLIT = "2006-07-17"            # Yahoo's last split; the per-share figures printed before it are halved in the fact sheet
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder re-derives them from the fact sheet's raw figures
ENGINE_THRESHOLDS = {"na_rev": (-80, -32, 17, 41), "intl_rev": (-41, -18, 6, 23), "revenue": (-66, -26, 15, 31),
                     "seg_margin": (-1980, -840, 300, 670), "op_margin": (-2030, -860, 300, 670)}
RULE_T_UNITS = {"na_rev": 1, "intl_rev": 1, "revenue": 1, "seg_margin": 10, "op_margin": 10}
RAW_KEYS = {k + s for k in ("rev", "na", "seg", "op", "pt") for s in ("_m", "_prior_m")} | {"seg_adj_m", "op_adj_m"}
RAW_OPTIONAL = {"seg_prior_adj_m", "op_prior_adj_m", "corp_items_m", "corp_items_prior_m"}      # from Q3 2010: the year-ago quarter without items; items in corporate costs
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "na_pct", "intl_pct",
              "seg_margin", "seg_margin_bp", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior", "eps_gaap", "eps_gaap_prior", "items_note",
              "areas_note", "diluted_shares_m", "net_debt_m", "net_debt_date", "capex_note", "outlook", "buyback_quote", "next_print",
              "fy_actual", "target_quote", "restates", "restates_note", "restates_vintage", "quarter_guide"}
FYA_KEYS = {"fy", "fy_label", "eps_normalized", "revenue_usd_b", "diluted_shares_m", "sales_growth", "pretax_margin",
            "pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
FYA_OPTIONAL = {"eps_reported", "excluded_note"}       # from FY2013: the reported EPS beside the company's figure; why a year is excluded
NOTE_KEYS = {"published", "source", "topic", "text", "quote", "quarter", "ends"}
RESTATE_KEYS = ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_reported")
RESTATE_VINTAGE_KEYS = {"prev_fy_sales_growth", "prev_fy_pretax_margin", "prev_fy_pretax_margin_note", "tax_rate", "tax_note", "groups", "groups_basis"}
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"      # a loss per share as the filings print it
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def num_lit(t, as_of):
    """A number's text, with a digit separator where its decimals read as a calendar year after AS_OF's (0.2076: 0.207_6), so that the year
    scan sees no false one."""
    return t[:-1] + "_" + t[-1] if re.fullmatch(r"\d+\.(19|20)\d\d", t) and t[-4:] > as_of[:4] else t


def rule_t(rt):
    """Rule T thresholds from the raw figures: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], k
        for y, r in rt[k]["raw"].items():
            x = r["x"]
            v = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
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
    assert RAW_KEYS <= set(r) <= RAW_KEYS | RAW_OPTIONAL, (p["quarter"], sorted(set(r) ^ RAW_KEYS), "a raw field with no encoding yet")
    m = lambda x, r_: x / r_ * 100
    assert r["seg_adj_m"] - r["seg_m"] + r.get("corp_items_m", 0) == r["op_adj_m"] - r["op_m"], (p["quarter"], "the company's own adjustment")
    ago = {k: r.get(f"{k}_prior_adj_m", r[f"{k}_prior_m"]) for k in ("seg", "op")}
    assert ago["seg"] - r["seg_prior_m"] + r.get("corp_items_prior_m", 0) == ago["op"] - r["op_prior_m"], (p["quarter"], "the company's own adjustment, the year-ago quarter")
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "na_pct": pct(r["na_prior_m"], r["na_m"]),
            "intl_pct": pct(r["rev_prior_m"] - r["na_prior_m"], r["rev_m"] - r["na_m"])}
    for k in ("seg", "op"):
        a, b = m(r[k + "_adj_m"], r["rev_m"]), m(ago[k], r["rev_prior_m"])
        want.update({k + "_margin": round(a, 2), k + "_margin_bp": round((a - b) * 100 + 0.0, 1)})
    for k, v in want.items():
        assert abs(p[k] - v) < 0.051 if k.endswith("_bp") else abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if "fy_actual" in p:
        a = p["fy_actual"]
        assert p["q"] == 4 and FYA_KEYS <= set(a) <= FYA_KEYS | FYA_OPTIONAL and a["fy"] == p["fy"], (p["quarter"], "fy_actual")
        assert (a["eps_normalized"] is None) == ("excluded_note" in a) and (a["eps_normalized"] is None or a["eps_normalized"] > 0), (p["quarter"], "a loss is excluded, with its reason")
    assert ("restates" in p) == ("restates_note" in p) and all(x and set(x) <= set(RESTATE_KEYS) for x in p.get("restates", {}).values()), (p["quarter"], "restates")
    assert set(p.get("restates_vintage", {})) <= RESTATE_VINTAGE_KEYS, (p["quarter"], "restates_vintage")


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
    for k in ("events", "company_names", "guides"):
        assert not [x for x in facts[k] if x["published"] <= as_of], (k, "needs its encoding first")
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]
    for k in ("eps", "shares"):                    # the split: every figure printed before it is converted once, every later one not at all
        for y, d in h[f"{k}_detail"].items():
            f = d["divided_by"] if k == "eps" else d["times"]
            assert f == (2 if facts["sources"][d["source"]]["published"] < SPLIT else 1), (k, y, "split basis")
            v = d["printed"] / f if k == "eps" else d["printed_m"] * f
            assert abs(v - h["eps_normalized" if k == "eps" else "diluted_shares_m"][y]) < 1e-4, (k, y, "differs from its printed figure")
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}       # an excluded year is still reported
    first_fy = max(reported(h)) + 1
    prints = [p for p in public if p["fy"] + (p["q"] == 4) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the history from its release to the next 10-K; the ten fiscal years to the latest one stay
    h = {**h, "extended": ""}
    company = {y: d["gaap"] for y, d in h["eps_detail"].items() if int(y) > 2002 and d["basis"] != "GAAP"}      # the company's figure: the reported one beside it
    # and a release that prints an earlier year on a new basis replaces it until a later 10-K reports the year
    for p in prints:
        a = p.get("fy_actual")
        assert p["q"] != 4 or a, (p["quarter"], "a Q4 print needs its full-year actuals")
        if a and a["fy"] > max(reported(h)):       # never a year older than the vintage's ten
            y = str(a["fy"])
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                d = {**h[k], **({y: a[k]} if a[k] is not None else {})}
                h[k] = {yy: d[yy] for yy in sorted(d, key=int) if int(yy) > a["fy"] - 10}
            if a["eps_normalized"] is None:           # a loss even on the company's figure
                h["eps_excluded"] = {**h.get("eps_excluded", {}), y: a["excluded_note"]}
            elif "eps_reported" in a:
                company[y] = a["eps_reported"]
            h.update(fy_label=a["fy_label"], prev_fy_sales_growth=a["sales_growth"], prev_fy_pretax_margin=a["pretax_margin"],
                     prev_fy_pretax_margin_note=a["pretax_margin_note"], tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     groups=a["groups"], groups_basis=a["groups_basis"],
                     normalization=f'{h["normalization"]}; {y} ' + (f'is excluded: {a["excluded_note"]}' if a["eps_normalized"] is None else f'${money(a["eps_normalized"])}')
                                   + (f' before the items the company lists (reported {usd(a["eps_reported"])})' if a["eps_normalized"] is not None and "eps_reported" in a else ""),
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
        if "restates" in p and p["published"] > h["published"]:
            for yy, x in p["restates"].items():
                assert int(yy) in reported(h), (p["quarter"], yy, "restates a year outside the history")
                if "eps_reported" in x:
                    company[yy] = x["eps_reported"]
                if "eps_normalized" in x and yy in h.get("eps_excluded", {}):      # an excluded year returns once the company's figure for it is no loss (CVX FY2020)
                    assert x["eps_normalized"] > 0, (p["quarter"], yy, "a year returns on a positive figure only")
                    h["eps_excluded"] = {k: v for k, v in h["eps_excluded"].items() if k != yy}
                for k, v in x.items():
                    if k != "eps_reported":
                        h[k] = dict(sorted({**h[k], yy: v}.items(), key=lambda kv: int(kv[0])))
            h.update(p.get("restates_vintage", {}))
            h["normalization"] += f"; {p['restates_note']}"
    latest = prints[-1]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["na_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    last_fy = max(eps_hist)                        # the last full year in the history: cur_fy - 1 unless that year is excluded
    cur_fy = max(reported(h)) + 1
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    next_q = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (latest['q'] == 4)}"

    # ── no guide in numbers: the last full year's EPS stands, and BASE takes the latest quarter's revenue growth ──
    eps_now = eps_hist[last_fy]
    qg = latest.get("quarter_guide")
    full = "full-year " if qg else ""
    eps_label = f"{fy_e}: no {full}EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} from continuing operations stands"
    if str(last_fy) in company:
        eps_label += f", before the items the company lists ({usd(company[str(last_fy)])} reported)"
    eps_label += "".join(f"; FY{y % 100:02d} is excluded: {excluded[y]}" for y in range(last_fy + 1, cur_fy))
    if str(last_fy) in company or cur_fy > last_fy + 1:
        eps_label += f"; the check's margin is FY{(cur_fy - 1) % 100:02d}'s as reported, items included"
    fwd = [latest["sales_pct"]] * 2
    fwd_label, fwd_short = f"no {next_q} revenue guide, {latest['quarter']} revenue as reported", f"{latest['quarter'][:2]} revenue"
    guide_text = (f"{fy_now}: no {full}EPS, revenue or margin guide in numbers (BASE takes {latest['quarter']} revenue growth); the {latest['quarter']} "
                  f"release on its markets, in words, display only: '{latest['outlook'].strip('“”')}'"
                  + (f"; on revenue outside North America, a target for part of the company, display only: '{latest['target_quote'].strip('“”')}'" if "target_quote" in latest else "")
                  + (f"; on the next quarter's EPS alone, display only: '{qg.strip('“”')}'" if qg else ""))
    # the sheet's notes, display only: on a quarter until its release; on the agreed purchase until its end, and on the end until the next 10-K
    notes = [x for x in facts.get("notes", []) if x["published"] <= as_of]
    assert all(set(x) <= NOTE_KEYS and x["topic"] in ("deal", "quarter") for x in notes), "a note with no encoding yet"
    deal = [x for x in notes if x["topic"] == "deal"][-1:]
    shown = [x for x in deal if not x.get("ends") or x["published"] > h["published"]] + [x for x in notes if x["topic"] == "quarter" and x["published"] > latest["published"]]
    guide_text += "".join(f"; {x['text']} ({x['published']}, display only): '{x['quote'].rstrip('.')}'" for x in shown)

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
    fy = lambda d: min(int(d[:4]), cur_fy)         # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))      # an excluded year's own days leave the window
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr"
    window_label += "".join(f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── era-dependent text: no disruption theme in scope for an oilfield services company ──
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    reads = h.get("theme_reads", {})               # a later theme's reading on the 10-K's own words, one per vintage
    assert live[0][1] == "OFFSHORE" and all(k in reads for _, k, _ in live[1:]), (as_of, "a live theme needs its reading of Halliburton's own filings first", live)
    why = (f"{h['why']}. No disruption theme in the registry covers oilfield services on this date (OFFSHORE is scoped to '{live[0][2]}'"
           + "".join(f"; {k}, scoped to '{sc}', {reads[k]}" for _, k, sc in live[1:]) + ")")
    r_ = latest["raw"]
    chg = "" if latest["eps_q"] == latest["eps_gaap"] else f"; EPS as reported {usd(latest['eps_gaap'])}"
    chg += "" if r_["op_adj_m"] == r_["op_m"] else f", operating income as reported {'$(' + format(-r_['op_m'], ',.0f') + 'M)' if r_['op_m'] < 0 else '$' + format(r_['op_m'], ',.0f') + 'M'}"
    seg0, op0 = r_.get("seg_prior_adj_m", r_["seg_prior_m"]), r_.get("op_prior_adj_m", r_["op_prior_m"])
    chg += "" if op0 == r_["op_prior_m"] else f", the year-ago one as reported {'$(' + format(-r_['op_prior_m'], ',.0f') + 'M)' if r_['op_prior_m'] < 0 else '$' + format(r_['op_prior_m'], ',.0f') + 'M'}"
    activity = (f"Activity: outside North America, {latest['areas_note']}; operating income ${r_['op_adj_m']:,.0f}M vs ${op0:,.0f}M, "
                f"of which the two segments ${r_['seg_adj_m']:,.0f}M vs ${seg0:,.0f}M; items: {latest['items_note']}{chg}")
    bought = f"'{latest['buyback_quote'].rstrip('.')}'" if latest["buyback_quote"] else f"the {latest['quarter']} release names no share repurchase"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        assert "before the open" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, exchange = h["company"], h["exchange"]
    ids = list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"], d_["source"]] + [x["source"] for x in shown]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {h['symbol']}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", "sales_b", "sales_pct", "na_pct", "intl_pct", "seg_margin", "seg_margin_bp",
                                     "op_margin", "op_margin_bp", "eps_q", "eps_q_prior")}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
HAL Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {h["symbol"]})  ·  {h["business_line"]}
Generated by retro/build_hal.py from retro/facts/HAL.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "{h["symbol"]}"   # the listing on AS_OF
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); oilfield services signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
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
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF{"".join(f", without the days of {y}" for y in gone)}
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R(eps_hist)}   # {h["normalization"]}
REVENUE_HIST  = {R(rev)}   # revenue, USD bn
SHARES_HIST   = {R(shares)}   # average diluted shares, millions, on the share basis after the 2006 split
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pretax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = PREV_FY_MARGIN
TAX_RATE      = {num_lit(str(h["tax_rate"]), as_of)}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {d_["note"]} ({d_["source"]})
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_NA         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide: the latest quarter's revenue growth, as reported
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(latest["quarter"])}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = PREV_FY_MARGIN
FY_REVENUE_B    = {fy_rev:.2f}
FY_REVENUE_LABEL = {R(f"{fwd_label}, applied to the year")}
SHARES_DIL_B    = {num_lit(f"{latest['diluted_shares_m'] / 1000:.4f}", as_of)}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_sales_growth']:+.1f}%, " + ", ".join(f"{n} {g:+.1f}%" for n, _, g in h["groups"]) + f"; {latest['quarter'].split()[0]} segment operating margin {latest['seg_margin']:.2f}% ({latest['seg_margin_bp']:+.0f}bp)")}
BALANCE_TEXT    = {R(f"Net debt ${latest['net_debt_m'] / 1000:.2f}B at {latest['net_debt_date']} (the debt its release shows less cash and marketable securities), dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a dividend of ${dividend:.2f} a year; {bought}")}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live theme covers oilfield services"
THEME_SUMMARY        = "no disruption theme has dated evidence"
KEY_TRIGGER_TAIL     = "Demand is\\n  'particularly sensitive' to customers' capital spending, by the company's own account."
CATALYST_3      = {R(f"(3) A {fy_now} guide — none in numbers; the {latest['quarter']} release: '{latest['outlook'].strip('“”').rstrip('.')}'")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/HAL)")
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
