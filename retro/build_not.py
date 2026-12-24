#!/usr/bin/env python3
"""
Build NOT retrospective models from the dated fact sheet (retro/facts/NOT.json).

Novartis AG. NOT is its Xetra symbol and only the series key; the line priced here is the New York ADS (NYSE: NVS, dollars, one ADS to
one share), and the models print that symbol. The NOT sibling of build_azn.py: the same frozen rules (retro method r2), the same
weekly dates and the same market statistics, with health care signals (retro/templates/not_engine.py.tmpl, the AZN engine with Novartis's
own rule-T thresholds). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's factors after AS_OF are undone; a factor
     inside the P/E window or on or before AS_OF needs a split record, else the date is refused (2000-05-11, the 2:1 split of the ADSs,
     has one; every per-share fact was published after it, so nothing is restated). The Alcon spin-off is a 'distributions' record: Yahoo books
     it as a split on 2019-04-09, and from that day its factor is undone for the days before it, so every price stays as traded (the SO, HON,
     WMB and COP rule). The Sandoz spin-off (2023-10-04) is one too, but Yahoo lists no factor for it, so there is nothing to undo; the
     record says so ('yahoo_ratio' null) and the builder stops if the price data ever lists one,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. EPS is the diluted IFRS EPS of continuing operations as reported, in dollars, from 1999, the first
year any filing states in dollars. The company's adjusted (from the Q3 2009 release, core) EPS, which also removes recurring amortization,
is shown and never used. The method r2 inputs map as follows (retro/README.md, "NOT"):
  - current-FY EPS: no release or annual report guides it in numbers, so the last full year's EPS stands (the rollover rule),
  - forward revenue growth: where the outlook puts the year's sales in constant currencies 'in line with' the year before (2012, and 2013 to the
    Q1 2013 release) or 'broadly in line with' it (2016 and 2017), it is a figure, 0% (the AZN, RCL and LOW reading), until a later release
    replaces it by words; every other outlook is in words
    ('at a mid-single-digit rate'; words are not figures), so the latest quarter's sales growth in local or constant currencies serves; plus the
    net buyback,
  - guided margin step: none; the margin signal takes the latest quarter's pre-tax margin change.
A Q4 print's full-year actuals extend the history until the 20-F, and it restates the year before where a business was sold ('restates',
the PFE encoding). The P/E window starts with 1999, the first year of the history, until ten years have passed.
Three releases of 2011 print no sales by region: the two geographic signals are then None, score BASE and print "n/r".
From the Q2 2014 release the prints, and from the FY2014 20-F the history from 2010, leave out the businesses sold in 2015. From the Q1 2019
release the prints, and from the FY2019 20-F the history from 2015, leave out Alcon. From the Q3 2023 release the prints, and from the FY2023
20-F the history from 2021, leave out Sandoz. 2021 is excluded from the EPS history ('eps_excluded'): the gain on the Roche shares is larger than
the year's income without it (method r2, "A year distorted by one-off benefits").
OFFSHORE is scoped to IT services; CLOUD (live from 2012-10-30), ECOMMERCE, STREAMING, ENERGY_TRANSITION (2015), EV, CRYPTO (2020), GENAI (2022) and GLP1 (2023) name
no pharmaceutical business; the builder refuses a live theme whose
reading for Novartis is not decided ('theme_reads' in the vintages).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with a results release, where it is
the first trading day after it. Every release of 2007-2026 came out from a Monday to a Thursday, so none meets its own day's close, but one: the
Q4 2024 release (Friday 2025-01-31, public before the open).

Output goes to staging/retrospective/NOT until the series is added to the archive (--out archive/retrospective/NOT).

Usage
  python3 retro/build_not.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_not.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_not.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_not.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_not.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/NOT/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "NOT.json")
ENGINE = os.path.join(HERE, "templates", "not_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "NOT")
SYMBOL = "NVS"                        # Yahoo's symbol (retro_tool reads YAHOO_SYMBOL from each model)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us": (7, 10, 12, 19), "intl": (7, 11, 16, 22), "sales": (8, 11, 14, 19),
                     "gross_margin": (-410, -190, 20, 140), "pretax_margin": (-550, -290, -20, 230)}
RULE_T_KEYS = {"us": (1, False), "intl": (1, False), "sales": (1, False), "gross_margin": (10, False),
               "pretax_margin": (10, False)}           # (rounding unit, lower is better)


def fiscal_year(day):
    """Novartis's fiscal year is the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ($ millions)."""
    if k == "us":
        return round((r["us_m"][1] / r["us_m"][0] - 1) * 100, 2)
    if k == "intl":
        (u0, u1), (t0, t1) = r["us_m"], r["total_m"]
        return round(((t1 - u1) / (t0 - u0) - 1) * 100, 2)
    if k == "sales":
        return round((r["revenues_m"][1] / r["revenues_m"][0] - 1) * 100, 2)
    if k == "gross_margin":
        (a0, a1), (c0, c1) = r["product_sales_m"], r["cost_of_sales_m"]     # the gross margin on sales
        return round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
    (a0, a1), (p0, p1) = r["revenues_m"], r["pretax_m"]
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
    """Re-derive a print's growth and margins from its raw published figures (they must match)."""
    r = p["raw"]
    m, m0 = (r["ps_m"] - r["cos_m"]) / r["ps_m"] * 100, (r["ps_prior_m"] - r["cos_prior_m"]) / r["ps_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1),
            "us_pct": None if r["us_m"] is None else round((r["us_m"] / r["us_prior_m"] - 1) * 100, 1),
            "intl_pct": None if r["intl_m"] is None else round((r["intl_m"] / r["intl_prior_m"] - 1) * 100, 1),
            "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
            "pretax_margin_bp": round((t - t0) * 100, 1), "diluted_shares_m": float(r["diluted_shares_m"])}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    if r["us_m"] is None:                                  # no regional table in the release (Q2 to Q4 2011): all six figures are absent
        assert all(r[k] is None for k in ("us_prior_m", "intl_m", "intl_prior_m", "geo_total_m", "geo_total_prior_m")), p["quarter"]
        return
    # US plus the rest of the world add to the total of the release's own regional table, this year and the year before; that total is the
    # quarter's sales, except in the 2007 releases before the Q4 one, whose table also holds the businesses sold in 2007, and those of Q3 2010
    # to Q1 2011, whose table leaves Alcon, Inc. out; the tables of Q1 to Q3 2014 leave the divested diagnostics unit out of 2013, and those of
    # Q2 and Q3 2014 hold the whole Group with the discontinuing businesses
    assert abs(r["us_m"] + r["intl_m"] - r["geo_total_m"]) < 1.5 and abs(r["us_prior_m"] + r["intl_prior_m"] - r["geo_total_prior_m"]) < 1.5, \
        (p["quarter"], "US + rest of the world")


def geo(p, as_of):
    """A print's US and rest-of-world sales growth (each release's sales by region)."""
    return p["us_pct"], p["intl_pct"], p["geo_note"], None


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    # every price on the AS_OF share basis: Yahoo's series times its factors after AS_OF
    chart = retro_tool.chart(SYMBOL)
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}
    # a split record must sit on a factor of the price data with its ratio, and every factor from the P/E window's first possible day to
    # AS_OF needs one (the NEE and ISRG encoding); per-share facts published before a split are restated by on_basis
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat():
             v["numerator"] / v["denominator"] for v in chart.get("events", {}).get("splits", {}).values()}
    assert all(yahoo.get(s["effective"]) == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split record must match"
    starts = [v["pe_window_start"] for v in facts["history_vintages"] if v["published"] <= as_of and v["pe_window_start"]]
    # a distribution (the Alcon spin-off, one Alcon share for every five) is not a split: from its day Yahoo's factor is undone for the days
    # before it and every price stays as traded (the SO, HON, WMB and COP 'distributions' rule); per-share facts are not restated by it
    dists = [x for x in facts.get("distributions", []) if x["effective"] <= as_of]
    for x in dists:
        if x["yahoo_ratio"] is None:                   # no factor in the price data (Sandoz): the closes are as traded and nothing is undone
            assert x["published"] <= x["effective"] and x["effective"] not in yahoo, (x["effective"], "the price data now lists a factor")
            continue
        assert x["published"] <= x["effective"] and yahoo.get(x["effective"]) == x["yahoo_ratio"][0] / x["yahoo_ratio"][1], (x["effective"], "the factor")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    lost = {d for d in yahoo if max([minus_years(as_of, 10)] + starts) < d <= as_of} - {s["effective"] for s in facts["splits"]} \
        - {x["effective"] for x in dists}
    if lost:
        sys.exit(f"{as_of}: the price data has a factor the fact sheet does not encode ({sorted(lost)}); encode it first")
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    # on_basis restates a dividend under its 'quarterly' key; Novartis pays once a year ('annual')
    facts = {**facts, "dividends": [{**d, "quarterly": d["annual"]} for d in facts["dividends"]]}
    # on_basis (the shared split helper) divides every Q4 print's full-year EPS; an excluded year has none, so a NaN stands in for it (PFE)
    gone_q4 = {p["quarter"] for p in facts["prints"] if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None}
    facts = {**facts, "prints": [{**p, "fy_actual": {**p["fy_actual"], "eps_normalized": math.nan}} if p["quarter"] in gone_q4 else p
                                 for p in facts["prints"]]}
    facts, split_ids = on_basis(facts, as_of)
    for p in facts["prints"]:
        if p["quarter"] in gone_q4:
            p["fy_actual"]["eps_normalized"] = None
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    # a distribution the vintage does not know yet: the business leaves the description at once, the history when a filing restates it (COP)
    for x in [x for x in dists if x["effective"] > h["published"]]:
        h = {**h, "business_line": x["business_line"] + h["business_line"][h["business_line"].index(" (American"):],
             "normalization": f'{h["normalization"]}. {x["eps_note"]}', "groups_basis": f'{h["groups_basis"]}; {x["groups_note"]}'}
    # a year excluded from the EPS history ('eps_excluded': a loss or a distorted latest year with no published figure excluding only
    # one-offs) is still reported (the NKE FY2018, XOM FY2020, BMY 2015 and LLY 2008 rule; in NOT 2021 alone)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 20-F that follows it)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    # no live theme of taxonomy_eras.json has a health care company in its scope to 2026 (OFFSHORE: IT services; the others: the vintages'
    # 'theme_reads'); the builder refuses events until a theme encoding is decided
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the NOT builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if [c for c in facts.get("company_names", []) if c["published"] <= as_of]:
        sys.exit(f"{as_of}: the NOT builder has no encoding for a change of company name; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 20-F vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):                        # the 20-F vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # an excluded year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(fy_label=a["fy_label"],
                     eps_normalized={**h["eps_normalized"], **({y: a["eps_normalized"]} if a["eps_normalized"] is not None else {})},
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_gross_margin=a["gross_margin"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_us_pct=a["us_pct"], prev_fy_intl_pct=a["intl_pct"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})',
                     **({"revenue_label": a["revenue_label"]} if a.get("revenue_label") else {}))
    # a Q4 print may restate the year before it on a new basis ('restates': the Q4 2007 release does so for 2006, without the businesses sold
    # in 2007); each year comes from the latest filing that reports it, so the restated figures replace the year from the print until a 20-F
    # published after it carries the year (the PFE encoding)
    for p in prints:
        if p.get("restates") and p["published"] > h["published"]:
            for yy, r in p["restates"].items():
                assert yy in h["eps_normalized"] and yy in h["revenue_usd_b"], (p["quarter"], yy, "restates a year outside the history")
                h.update(eps_normalized={**h["eps_normalized"], yy: r["eps_normalized"]}, revenue_usd_b={**h["revenue_usd_b"], yy: r["revenue_usd_b"]},
                         normalization=f'{h["normalization"]}; {p["restates_note"]}',
                         extended=f'{h["extended"]}, FY{yy[2:]} restated by {p["source"]} ({p["published"]})')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    us_now, intl_now, geo_note, geo_src = geo(latest, as_of)
    prev = (geo(public[i - 1], as_of)[0], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── the outlook for the current fiscal year, from the latest release that gives one: words, or sales 'in line with' the year before ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    known = {"fy", "published", "source", "doc", "words"}
    assert all(known <= set(g) <= known | {"rev_lc_pct", "rev_quote", "rev_withdrawn"} for g in guides), \
        (as_of, "this kind of guide needs its NOT encoding first")
    said = guides[-1] if guides else None
    # no EPS guide in numbers: the last full year's EPS stands (the rollover rule)
    eps_now = eps_hist[last_fy]
    why = "no EPS guide in numbers"
    eps_label = (f"{fy_e}: {why}, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" +
                 "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy)))
    q2 = latest["quarter"][:2]
    term = latest.get("lc_term", "local currencies")       # the releases' own words: 'constant currencies' from Q1 2010
    gr = next((g for g in reversed(guides) if "rev_lc_pct" in g), None)     # the sales guide in numbers
    gx = next((g for g in reversed(guides) if "rev_withdrawn" in g), None)  # a later release that puts it into words: the number is gone
    if gr and gx and gx["published"] > gr["published"]:
        gr = None
    if gr:
        # the fiscal-year sales guide in constant currencies: method r2's local-currency guide (no next-quarter guide; the AZN encoding)
        fwd = list(gr["rev_lc_pct"])
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales growth in constant currencies, guided", f"{fy_now} guide", fy_now
        fwd_kind = f"fiscal-year sales growth in constant currencies: '{gr['rev_quote']}' ({gr['doc']}), read as 0%; no next-quarter guide"
        assert fwd == [0.0, 0.0] and "in line with" in gr["rev_quote"], (as_of, "another sales guide in numbers needs its reading first")
        fy_rev_b = last_rev * (1 + sum(fwd) / 200)
        fy_rev_label = f"{fy_now} outlook 'in line with' the year before, in constant currencies"
        guide_text = (f"{fy_now} outlook ({said['doc']}): '{said['words']}', read as 0% growth in constant currencies; no EPS figure")
    else:
        # no sales guide in numbers: the latest quarter's sales growth in local currencies, as the release states it (the NKE, MSFT, BMY, LLY,
        # AMGN, JNJ and AZN rule)
        fwd = [latest["lc_pct"]] * 2
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} growth in {term}"
        fwd_short, fwd_period = f"{q2} {term.split()[0]}-currency growth", latest["quarter"]
        fwd_kind = f"no sales guide in numbers: {latest['quarter']} sales growth in {term} ({latest['lc_note']})"
        fy_rev_b = last_rev * (1 + latest["lc_pct"] / 100)
        fy_rev_label = f"{latest['quarter']} growth in {term}, applied to the year"
        guide_text = (f"{fy_now} outlook ({said['doc']}), in words only: '{said['words']}'; no EPS figure and no sales growth in numbers" if said
                      else f"{fy_now}: no outlook yet")
    margin_guided = False                          # no pre-tax margin guide in numbers: no guided step
    fy_margin_base = h["prev_fy_pretax_margin"]

    # ── dividend: one a year, declared in francs, in dollars as the latest document translates it ──
    divs = [(d["published"], d["quarterly"], d["note"], d["source"]) for d in facts["dividends"] if d["published"] <= as_of]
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
    # an excluded year's own days leave the window (the r2 rule's "the window starts after it", for a year that is not the first)
    gone = sorted({fy(d) for d in window} & set(excluded))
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

    # ── era-dependent text, from facts only: no disruption theme has dated evidence on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Generic entry after the patent expiries the annual reports name and price pressure drive the\n"
                "  decline, by the company's own account; the bear needs new products and generics to stop covering them.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    # OFFSHORE is scoped to IT services (not a health care company); every later live theme (CLOUD from 2012-10-30) needs its reading for
    # Novartis first, decided on the annual reports' own words, in the vintage's 'theme_reads'
    reads = h.get("theme_reads", {})
    later = [(f, k, sc) for f, k, sc in live if k != "OFFSHORE"]
    missing = [k for _, k, _ in later if k not in reads]
    if missing:
        sys.exit(f"{as_of}: a live theme needs its scope reading for Novartis first: {missing}")
    for _, k, _ in later:
        assert not reads[k]["acknowledged"] and not reads[k]["in_scope"], (k, "an in-scope theme needs its reading first")
    why = h["why"]
    if later:
        # from the first live theme after OFFSHORE, the "why" quotes every live theme's scope and its reading (the CB wording)
        why += "; live themes on AS_OF: " + "; ".join(
            f"{k} ('{sc}', live {f}): " + ("out of scope, IT services" if k == "OFFSHORE" else reads[k]["reading"])
            for f, k, sc in live)
    cat3 = (f"(3) {fy_now} sales outlook ({said['doc']}), 'in line with' the year before: a later release can move it or put it into words" if gr else
            f"(3) {fy_now} outlook in words ({said['doc']}): the first figure for sales or EPS would replace the latest quarter's growth" if said
            else f"(3) A {fy_now} outlook — none yet")
    cat4 = (f"(4) Pre-tax margin — {latest['pretax_margin']:.2f}% in {latest['quarter']} ({latest['pretax_margin_bp']:+.1f}bp): "
            "where restructuring, amortization and impairment charges land")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{latest['next_print'].split(' print')[0]} print)"
    # a print dated AS_OF meets AS_OF's close only if it was public before it: before the open or during the session
    # (every release of 2007-2026 but Q4 2024's came out from a Monday to a Thursday, so the week's date is the next trading day)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or "during the session" in rt, (as_of, same_day[-1]["quarter"], "released on AS_OF, not before the close")
        tag = f"(day after the {same_day[-1]['quarter']} release, public before the open)"

    company, exchange, listed = h["company"], h["exchange"], h["listed_symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [x for p in prints for x in (p["source"], p.get("restated_source")) if x]
           + [g["source"] for g in guides]
           + ([dividend_src] if dividend_src else []) + ([geo_src] if geo_src else []) + split_ids + [x["source"] for x in dists])
    sources = [dict(id=i, **facts["sources"][i]) for i in dict.fromkeys(ids)]
    sources.append({"id": "W0", "published": as_of, "title": "Yahoo Finance daily prices, NVS (New York) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/NVS/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E distribution"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "us_pct", "intl_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior")
    latest_view = {**latest, "us_pct": us_now, "intl_pct": intl_now}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    pv = lambda v, u="%": "n/r" if v is None else f"{v:+.1f}{u}"
    volumes = (f"US and rest-of-world sales: {geo_note}; {latest['lc_note']}"
               + (f"; {latest['eps_note']}" if latest.get("eps_note") else "") + (f"; {latest['note']}" if latest.get("note") else ""))
    lead_name, lead_v = groups[0][0], groups[0][1]       # the largest division
    sw, gw_basis = "sales", "sales"
    lead = lead_v / sum(v for _, v, _ in groups) * 100
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_not.py from retro/facts/NOT.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "NOT"            # the series key
LISTED_SYMBOL = {R(listed)}          # {exchange}, American Depositary Shares
YAHOO_SYMBOL = {R(SYMBOL)}
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); health care signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's close x{fx:g}: its later factors undone)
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
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # {h["revenue_label"]}, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin, {h["prev_fy_pretax_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R({k: latest_view.get(k) for k in latest_keys})}
PREV_US         = {R(prev)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no pre-tax margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} {sw} {h['prev_fy_sales_growth']:+.1f}% (US sales {pv(h['prev_fy_us_pct'])}, rest of the world {pv(h['prev_fy_intl_pct'])}{h.get('geo_suffix', '')}), {lead_name} {lead:.0f}% of {gw_basis}; {latest['quarter'].split()[0]} gross margin {latest['gross_margin']:.2f}% ({latest['gross_margin_bp']:+.1f}bp)")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} year-end cash and cash equivalents ${h['cash_b']:.2f}B, {h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B, dividend ${dividend:.2f} a year, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/NOT)")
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
