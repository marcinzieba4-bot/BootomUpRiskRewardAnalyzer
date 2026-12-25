#!/usr/bin/env python3
"""
Build MDT retrospective models from the dated fact sheet (retro/facts/MDT.json).

Medtronic, Inc., NYSE: MDT (CIK 64670), and from 2015-01-27 its successor Medtronic plc (CIK 1613103). The SYK sibling for a medical device company: the same frozen rules (retro method r2), weekly
dates and market statistics, with Medtronic's own signals and rule-T thresholds (retro/templates/mdt_engine.py.tmpl). For each as-of date
the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF. Yahoo's series is split-adjusted and records no factor after
     1999-09-27, so its close is the price as traded on every built date (retro/generators/mdt/price_check.py),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Fiscal year n ends on the last Friday of April of year n (on 30 April to fiscal 2000). The method r2 inputs map as follows (retro/README.md,
"MDT"; decided before any MDT model was built or scored):
  - EPS: diluted EPS at the company's figure without the one-off charges each filing lists (the ACN rule, the SYK and BSX reading of
    purchased in-process research and development), each year from the latest filing that prints it on that basis; no year is excluded.
    From the Q4 FY15 release that figure also leaves out amortization, which recurs, so fiscal 2015 on is EPS as reported (the SYK 2014 rule);
  - current-FY EPS: the midpoint of the year's EPS range where a filing gives one, else the last full year's EPS (the rollover rule); a range
    that also leaves out amortization (eps_guide_amort) is text only;
  - forward revenue growth: the constant-currency outlook where a filing gives one in numbers, else the latest quarter's
    constant-currency growth (the LLY and ABT rule);
  - guided margin step: none (no margin guide), so the margin signal is the latest quarter's gross margin change;
  - dividend: the latest quarterly rate a filing states as declared, times four.
A Q4 print's full-year actuals extend the history from the release until the 10-K. The kind is DURABLE: no Medtronic 10-K read calls the
business cyclical (the MU, CAT and SYK rule). GLP1 is in scope from 2023-08-08 (diabetes and cardiovascular devices) and on
the watch list from the first 10-K that names such drugs as a risk (the PEP GLP1 rule); it and the states of businesses sold, bought or
separated (deals) are words only. The builder refuses events and any live theme without a reading in the vintage until an encoding is decided. A release that recasts the last full year is a history vintage of its own day.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. Output goes to staging/retrospective/MDT.

Usage
  python3 retro/build_mdt.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_mdt.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_mdt.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_mdt.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_mdt.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MDT/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "MDT.json")
ENGINE = os.path.join(HERE, "templates", "mdt_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MDT")
SYMBOL = "MDT"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"cc": (-1, 7, 15, 24), "eps": (2, 9, 16, 23), "sales": (3, 9, 15, 24), "gross_margin": (-150, -80, -20, 110),
                     "crdm": (-8, 2, 12, 23)}
RULE_T_KEYS = {"cc": (1, False), "eps": (1, False), "sales": (1, False), "gross_margin": (10, False), "crdm": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "cc_pct",
              "crdm_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "rows",
              "next_print", "note", "fy_actual", "line"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "eps_guide_note", "eps_quote", "eps_basis_quote", "rev_guide_cc", "rev_quote",
              "rev_period", "eps_guide_amort", "rev_words", "rev_base_b", "rev_base_note", "no_guide", "update_words"}
NAME_KEYS = {"published", "source", "name", "shares", "quote", "note"}
DIVIDEND_KEYS = {"published", "source", "quarterly", "quote", "note", "fy"}
DEAL_KEYS = {"published", "source", "deal", "kind", "quote", "business_line_after", "groups_note"}      # (MDT 2022-2026) words only
DEAL_WORDS = {"agreed": "agreed, not completed", "planned": "planned, not completed", "listed": "a part sold to the public, the rest still in the figures",
              "offered": "offered to shareholders in exchange for their shares, not completed", "completed": "completed; figures for the time before it include the business", "ended": "ended"}
# (MDT 2022-2026) the engine's three words for the cardiac rhythm line, once a print gives it a new name
ENGINE_LINE = [('("Cardiac rhythm sales growth"', '("{} sales growth"'), ('f"cardiac rhythm {_now(', 'f"{} {_now('), ('and cardiac rhythm ({_now(', 'and {} ({_now(')]
LATER_FACTORS = {}                          # Yahoo's MDT series records no factor after 1999-09-27 (asserted on every date)


def fiscal_year_end(n):
    """Fiscal year n ends on the last Friday of April of year n; on 30 April to fiscal 2000."""
    d = dt.date(n, 4, 30)
    return d if n <= 2000 else d - dt.timedelta(days=(d.weekday() - 4) % 7)


def fiscal_year(day):
    d = dt.date.fromisoformat(day)
    return d.year if d <= fiscal_year_end(d.year) else d.year + 1


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "eps":
        e0, e1 = r["eps"]
        return round((e1 / e0 - 1) * 100 + 0.0, 2)
    a0, a1 = r["net_sales_m"]
    if k == "gross_margin":
        m = [round((n - c) / n * 100, 2) for n, c in zip(r["net_sales_m"], r["cost_m"])]
        assert m == r["margin_pct"], (r, "a gross margin differs from its raw figures")
        return round((m[1] - m[0]) * 100 + 0.0, 1)
    return round(((a1 - (r["fx_m"] if k == "cc" else 0)) / a0 - 1) * 100 + 0.0, 2)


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
    gm = lambda c, n: round((n - c) / n * 100, 2)
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    m, m0 = gm(r["cost_m"], r["rev_m"]), gm(r["cost_prior_m"], r["rev_prior_m"])
    # no growth rate against a year-ago $0.00 (the F rule): n/r, BASE; against a year-ago loss, over the loss's absolute value (the CAT rule)
    growth = lambda a, b: pct(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1) if a < 0 else None
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "cc_pct": pct(r.get("comparable_prior_m", r["rev_prior_m"]), r["comparable_m"]),
            "crdm_pct": pct(r["crdm_prior_m"], r["crdm_m"]), "gross_margin": m, "gross_margin_bp": round((m - m0) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "eps_pct": growth(r["eps_q_prior"], r["eps_q"]), "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (None not in (p[k], v) and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    later = {d: round(f, 4) for d, f in yahoo.items() if d > as_of}
    assert later == LATER_FACTORS, (as_of, "Yahoo's factors after AS_OF differ from the encoded ones", later)
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"]}, (as_of, "an unencoded split")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factor: the price as traded
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
    named = [n for n in facts["company_names"] if n["published"] <= as_of]      # a new parent, from the filing that completes the change
    assert all(set(n) <= NAME_KEYS for n in named), "a company name field with no encoding yet; decide one first"
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:
        assert set(d) <= DIVIDEND_KEYS, (d["source"], "a dividend field with no encoding yet; decide one first")
    deals = [d for d in facts.get("deals", []) if d["published"] <= as_of]
    for d in deals:
        assert set(d) <= DEAL_KEYS and d["kind"] in DEAL_WORDS, (d["source"], "a deal field with no encoding yet; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    window_splits = [s for s in facts["splits"] if s["effective"] > minus_years(as_of, 10) and s["effective"] <= as_of]
    h = vintages[-1]                                   # latest annual history public on AS_OF
    tenk = h["fy_label"].replace("FY", "FY20")   # the 10-K the vintage's words come from: a Q4 release moves fy_label on before the year's 10-K is public
    reported = lambda h: {int(k) for k in h["eps_normalized"]}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the MDT builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year before the vintage's ten stays out
            y = str(a["fy"])
            h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]})
            h.update({k: a[k] for k in ("groups", "groups_basis") if k in a})
            h.update(fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT and NEE encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_gross_margin=a["gross_margin"],
                     prev_fy_gross_margin_note=f'FY{y[2:]} net sales less cost of products sold, on net sales, as reported ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_cc_growth=a["cc_growth"],
                     prev_fy_cc_note=f'FY{y[2:]} constant-currency net sales growth from the comparable operations line of the release ({p["source"]})',
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_cc = (public[i - 1]["cc_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it (the WMT rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, gr = stated("eps_guide"), stated("rev_guide_cc")
    gx = None if ge else stated("eps_guide_amort")     # the company's figure without amortization too: words in the texts, never a number used
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_fig = f"${money(lo)}-{money(hi)}"
        eps_label = f"{fy_e}: the {ge['doc']}'s {eps_fig} ({ge['eps_guide_note']}), midpoint = ${money(eps_now)}"
    elif gx:
        eps_now, eps_fig = eps_hist[last_fy], None
        eps_label = (f"{fy_e}: no EPS guide on the basis of the history (the {gx['doc']}'s {gx['eps_guide_amort']} also leaves out amortization), "
                     f"so FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
    else:
        eps_now, eps_fig = eps_hist[last_fy], None
        eps_label = f"{fy_e}: no EPS guide in numbers in the filings read, so FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    if gr:                                             # a constant-currency revenue outlook in numbers
        fwd = list(gr["rev_guide_cc"])
        fwd_kind = f"constant-currency revenue growth {pct_range(*fwd)} for the {gr['rev_period']} ({gr['doc']}; no next-quarter guide)"
        fwd_label, fwd_short, fwd_period = f"{gr['rev_period']} constant-currency outlook", f"{fy_now} cc outlook", fy_now
        fy_rev_label = f"constant-currency outlook midpoint, applied to {h['fy_label']} net sales"
        if "rev_base_b" in gr:                         # the outlook's own base: the last year with the acquired business in every quarter
            fy_rev_label = f"constant-currency outlook midpoint, applied to ${gr['rev_base_b']:.2f}B, {gr['rev_base_note']}"
    else:                                              # none: the latest quarter's constant-currency growth as published
        fwd = [latest["cc_pct"]] * 2
        fwd_kind = f"no {fy_now} sales guide in numbers: {latest['quarter']} constant-currency net sales growth"
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} constant-currency sales"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} cc sales", latest["quarter"]
        fy_rev_label = f"{latest['quarter']} constant-currency growth, applied to the year"
    fy_rev_b = (gr or {}).get("rev_base_b", last_rev) * (1 + sum(fwd) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_gross_margin"]       # no margin guide: no step
    if guides:
        guide_text = (f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " +
                      "; ".join(([f"EPS {eps_fig} ({ge['eps_guide_note']})"] if ge else []) +
                                ([f"EPS {gx['eps_guide_amort']} on a basis that also leaves out amortization (not used)"] if gx else []) +
                                ([f"constant-currency revenue growth {pct_range(*gr['rev_guide_cc'])} for the {gr['rev_period']}"] if gr else []) +
                                ["no margin guide"]))
        none = [g for g in guides if "no_guide" in g]                        # (MDT 2018-2021) the release says that it gives no guidance
        if none and not (ge or gx or gr):
            guide_text = f"{fy_now}: no guide in numbers; the {none[-1]['doc']}: '{none[-1]['no_guide'].rstrip('.')}'"
    else:
        guide_text = f"{fy_now}: no guide in numbers in the filings read (the releases point to webcasts, which are not filed)"
    said = next((g for g in reversed(guides) if "rev_words" in g), None)     # an outlook restated in words leaves the last range in force (the ACN rule)
    if gr and said and said["published"] > gr["published"]:
        guide_text += f"; the {said['doc']} puts the revenue outlook in words, so the last range stands: '{said['rev_words'].rstrip('.')}'"
    if guides and "update_words" in guides[-1]:                              # (MDT 2018-2021) an update that neither repeats nor withdraws the outlook
        guide_text += f"; the {guides[-1]['doc']} neither repeats nor withdraws the outlook, which stands: '{guides[-1]['update_words'].rstrip('.')}'"
    guide_ids = [g["source"] for g in guides]

    # ── dividend: the latest quarterly rate a filing states as declared, times four (a 10-K, or a later 10-Q or release) ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    # a rate declared for a year after the 10-K's own stands past that 10-K (MDT 2018-2021: $0.58 for fiscal 2021, declared before the FY2020 10-K)
    newer = bool(divs) and (divs[-1]["published"] >= h["published"] or divs[-1].get("fy", 0) > int(tenk[2:]))
    if newer:
        dividend = round(divs[-1]["quarterly"] * 4, 4)
        dividend_note = f"${divs[-1]['quarterly']:.3f} a quarter ({divs[-1]['source']}): '{divs[-1]['quote']}'"
    div_ids = [divs[-1]["source"]] if newer else []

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

    # ── era-dependent text, from facts only: OFFSHORE, the one live theme, is scoped to IT services ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    notes = h.get("theme_notes", {})                   # (MDT 2014-2017) the 10-K's reading for each theme that went live after CLOUD
    assert [k for _, k, _ in live[:2]] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"]), (as_of, "a live theme needs its scope reading for MDT first", live)
    assert all(k in notes for _, k, _ in live[2:] if k != "GLP1"), (as_of, "a live theme needs its scope reading for MDT first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers medical devices"
    theme_summary = "no theme in the registry is live for a medical device company on this date; none has dated evidence"
    key_tail = h.get("key_tail") or ("Cardiac rhythm devices are the largest business;\n"
                                     "  the bear needs them and the spinal, cardiovascular and neurological lines to slow at once.")
    why = h["why"]
    if len(live) > 1 and live[-1][1] != "GLP1":    # (MDT 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the SYK and MMM wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = why.rstrip(".") + (f"; no disruption theme in the registry is live for a medical device company on this date (of the live themes, "
                                 f"{scopes}: none names medical devices), so the watch list is empty; "
                                 + ", ".join([h["cloud_note"]] + [notes[k] for _, k, _ in live[2:]]) + ".")
        theme_summary = "no theme in the registry is live for a medical device company on this date (CLOUD and OFFSHORE are scoped to IT)"
        if len(live) > 2:
            theme_summary = "no theme in the registry is live for a medical device company on this date (each live one is scoped to another industry)"
    if live[-1][1] == "GLP1":   # (MDT 2022-2026) from 2023-08-08: in scope for a maker of diabetes and cardiovascular devices, on the watch list once a 10-K names it
        assert [k for _, k, _ in live].index("GLP1") == len(live) - 1
        lf, _, sc = live[-1]
        apart = any((d["deal"], d["kind"]) == ("diabetes business", "completed") for d in deals)
        sells = "cardiovascular (and before October 2026 diabetes)" if apart else "diabetes and cardiovascular"
        rest = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{x}'" for i, (_, k, x) in enumerate(live[:-1]))
        why = (h["why"].rstrip(".") + f"; of the live themes, {rest}: none names medical devices; " + ", ".join([h["cloud_note"]] + [notes[k] for _, k, _ in live[2:-1]])
               + f"; GLP1 (live from {lf}) is scoped to '{sc}': read as in scope, as Medtronic sells {sells} devices; ")
        ack = h.get("glp1_acknowledged")
        if ack:
            word = "a premium to" if pe_now_pctl >= 70 else "a discount to" if pe_now_pctl <= 30 else "near the middle of"
            watch = [{"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                      "reason": f"The {ack['doc']}: '{ack['quote']}' The stock trades at {close / eps_now:.1f}x {fy_e_s}, {word} its own history. Re-file as DISRUPTION_EXPOSED (GLP1) only "
                                "if dated evidence shows the market pricing fewer Medtronic devices because of these drugs."}]
            stage = "glp1"
            why += (f"the {ack['doc']} names the makers of these drugs as competitors ('{ack['quote'].rstrip('.')}'), so GLP1 is on the watch list, company-acknowledged with no market read "
                    "(the PEP GLP1 rule; text only).")
            sig_name, trigger = "GLP-1: rivals named in the 10-K", f"Weight-loss drugs cut demand for {'' if apart else 'diabetes, '}cardiovascular or surgical devices"
            theme_summary = "GLP1 is on the watch list (the 10-K names makers of GLP-1 drugs as competitors, without a figure); every other live theme is scoped to another industry"
        else:
            assert "glp1_note" in h, (as_of, "GLP1 needs the vintage's reading")
            why += f"{h['glp1_note']}, so GLP1 stays off the watch list, which is empty (the PEP GLP1 rule)."
            sig_name, trigger = "GLP-1: in scope, off the list", "A company filing names lower demand or competition from weight-loss drugs"
            theme_summary = "GLP1 is in scope, but the 10-K names no such drug, so the watch list is empty; every other live theme is scoped to another industry"
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS {eps_fig} ({ge['doc']}, {ge['eps_guide_note']})" if ge else
            f"(3) A {fy_now} EPS guide with amortization in — none yet" if gx else
            f"(3) A {fy_now} EPS guide in a filing — none yet")
    cat4 = (f"(4) Constant-currency revenue outlook {pct_range(*gr['rev_guide_cc'])}, {gr['rev_period']} ({gr['doc']})" if gr else
            f"(4) A {fy_now} sales guide in numbers — none yet")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print']})"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        # an 8-K accepted after the previous trading day's close is dated AS_OF and public before its open (the SCHW 2014-2017 rule)
        assert "before the open" in rt or "(after the close), so dated the next trading day" in rt, \
            (as_of, same_day[-1]["quarter"], "not public before AS_OF's open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company, shares_word = h["company"], "common stock"
    if named:
        company, shares_word = named[-1]["name"], named[-1]["shares"]
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x.get("effective", x["published"]) <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    groups = [tuple(g) for g in h["groups"]]
    # (MDT 2022-2026) businesses sold, bought or separated: the latest state of each since the vintage, in words only (an older state is the 10-K's to tell)
    states = {d["deal"]: d for d in deals if d["published"] >= h["published"]}
    deal_text = "".join(f"; {k}: '{d['quote']}' ({d['source']}, {d['published']}; {DEAL_WORDS[d['kind']]})" for k, d in states.items())
    done = next((d for d in states.values() if "business_line_after" in d), {})
    business_line = done.get("business_line_after", h["business_line"])
    groups_basis = h["groups_basis"] + (f" ({done['groups_note']})" if done else "")
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + split_ids
           + [listing[-1]["source"]] + [n["source"] for n in named[-1:]] + div_ids + [d["source"] for d in states.values()])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} {shares_word} ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "cc_pct", "crdm_pct", "gross_margin", "gross_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    split_txt = ("; every figure was published after the two-for-one split effective " +
                 ", ".join(f"{s['effective']} ({s['source']})" for s in window_splits)) if window_splits else ""
    line = latest.get("line", "cardiac rhythm")
    for old, new in ENGINE_LINE if "line" in latest else []:
        assert engine.count(old) == 1, old
        engine = engine.replace(old, new.replace("{}", line.capitalize() if old[1] == '"' else line, 1))
    activity = (f"Activity: {latest['quarter']} constant-currency net sales {latest['cc_pct']:+.1f}%, {line} {latest['crdm_pct']:+.1f}%, "
                f"net sales {latest['sales_pct']:+.1f}% as reported")
    franchise_q = (f"{latest['quarter']} constant currency {latest['cc_pct']:+.1f}%, gross margin {latest['gross_margin']:.2f}% "
                   f"({latest['gross_margin_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {business_line}
Generated by retro/build_mdt.py from retro/facts/MDT.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); medical device signals "
               "with Medtronic's rule-T thresholds")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's adjusted close x{fx:g})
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
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}{split_txt}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_gross_margin"]}   # {h["prev_fy_gross_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Gross margin chg")}
KIND_TEXT     = {R("A medical device company")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_CC         = {R(prev_cc)}   # the previous print's constant-currency net sales growth
EPS_BASIS_TEXT  = {R(latest["note"])}
EPS_BASIS_SHORT = {R("without charges" if latest["note"].startswith("non-GAAP") else "as reported")}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's gross margin change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(groups_basis)}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, constant currency {h['prev_fy_cc_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B (operating cash flow ${h['ocf_b']:.3f}B less capital spending ${h['capex_b']:.3f}B), dividend ${dividend:.2f} a year, {h['cash_return_text']}{deal_text}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MDT)")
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
