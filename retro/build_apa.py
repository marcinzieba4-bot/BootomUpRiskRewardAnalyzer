#!/usr/bin/env python3
"""
Build APA retrospective models from the dated fact sheet (retro/facts/APA.json).

The APA sibling of build_dvn.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with an
oil and gas producer's signals and Apache's own rule-T thresholds (retro/templates/apa_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, outlooks and dividend records whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's three factors (the 10% and 5% stock
     dividends and the 2-for-1 split of January 2004) precede every built date, and every per-share fact is on the shares after them,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Apache's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "APA"; decided before any APA model was
built or scored):
  - EPS: GAAP diluted EPS before the cumulative effect of accounting changes, each year from the latest filing that reports it so. The
    history and the P/E window start with FY1999: FY1998 is a loss and takes the year before it. FY2008 fails the AAPL FY2002 test (a full
    cost write-down): a gap ('eps_excluded'), its own days leave the P/E window;
  - current-FY EPS: no filing gives an EPS guide, so the last full year in the history stands (the rollover rule): FY06 to the Q4 2007
    print, then FY07 (FY08 excluded);
  - forward revenue growth: no filing guides revenue in numbers, so the latest quarter's revenue growth stands in (the UNP rule); the
    production targets and the 2008 capital budget are display only (the XOM production rule);
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's pre-tax margin change;
  - dividend: the regular quarterly rate from dated records; the special dividend of 2008 is text;
  - themes: none in the registry is live for an oil and gas producer on these dates; the builder refuses a date with another live theme.
2010-2013 (retro/README.md, "APA 2010-2013"; decided before any model of those years was built or scored): FY2009 is a loss, a second gap beside
FY2008, so FY07 stands as current-FY EPS until the Q4 2010 print, then FY10, FY11 and FY12, each kept at GAAP; the outlooks stay display only;
acquisitions, share issues, sales and pending deals are dated records ('deals'), text only, until a print reports them; from CLOUD's live date
(2012-10-30) the 'why' quotes the live themes' registered scopes and what the 10-K says of cloud (the DVN reading): none names a producer.
2014-2017 (retro/README.md, "APA 2014-2017"; decided before any model of those years was built or scored): Argentina, then Australia are discontinued, so
EPS is from continuing operations attributable to common stock; two 8-Ks that recast an annual report are vintages of their own (Argentina; the successful
efforts method). FY2014, FY2015 and FY2016 are losses and FY2013 becomes one on the new method, gaps like the earlier ones; FY2012, restated, keeps its own
filings' verdict. ECOMMERCE (2015-01-01) and STREAMING (2015-08-04) are read as out of scope, ENERGY_TRANSITION (2015-12-12) goes on the watch list.
2018-2021 (retro/README.md, "APA 2018-2021"; decided before any model of those years was built or scored): FY2017 (one-off benefits) and FY2018 (one-off
charges) fail the one-off tests and FY2019 and FY2020 are losses, gaps like the earlier ones, so FY2012 stays the last usable year; the listing is Nasdaq
alone from June 2020; the new parent's name, APA Corporation, applies from its filing (2021-03-02); EV (2020-01-01) and CRYPTO (2020-10-21) are read as
out of scope.
2022-2026 (retro/README.md, "APA 2022-2026"; decided before any model of those years was built or scored): FY2021 to FY2025 all pass the one-off tests at
GAAP (FY2023 by a very narrow margin), so the last full year reported stands as current-FY EPS again; the reports are APA Corporation's own; GENAI
(2022-11-30) and GLP1 (2023-08-08) are read as out of scope on each 10-K's words; the FY2024 10-K came after its release, so that print carries the year.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after the date the release counts from (EDGAR's acceptance time; after the close, the next trading day).

Output goes to staging/retrospective/APA until the series is added to the archive (--out archive/retrospective/APA).

Usage
  python3 retro/build_apa.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/APA/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "APA.json")
ENGINE = os.path.join(HERE, "templates", "apa_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "APA")
SYMBOL = "APA"
YAHOO_FACTORS = {"2001-12-27": 1.1, "2003-03-10": 1.05, "2004-01-15": 2.0}        # two stock dividends and a 2-for-1 split, before every built date
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"boe": (-14, -1, 12, 32), "loe": (35, 25, 15, -11), "revenue": (-70, -22, 25, 98), "eps": (-99, -24, 50, 236),
                     "margin": (-8960, -4340, 280, 5470)}
RULE_T_KEYS = {"boe": (1, False), "loe": (1, True), "revenue": (1, False), "eps": (1, False), "margin": (10, False)}
GUIDE_KEYS = {"fy", "published", "source", "doc", "display", "unused"}      # display only: no guide field has an encoding


def fiscal_year_end(n):
    """Apache's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current))."""
    pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0
    if k == "boe":
        return pct(*r["mmboe"])
    if k == "loe":
        return pct(*r["usd_per_boe"])
    if k == "revenue":
        return pct(*r["revenue_m"])
    if k == "eps":
        return pct(*r["eps"])
    (p0, p1), (s0, s1) = r["pretax_m"], r["revenue_m"]
    return round((p1 / s1 - p0 / s0) * 10000 + 0.0, 1)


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
    r = p["raw"]
    pct = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
    g = lambda a, b: pct(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a year-ago loss's absolute value (CAT)
    assert p["eps_q_prior"] != 0, (p["quarter"], "a year-ago EPS of zero needs its encoding first")
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    u, u0 = r["loe_m"] / r["boe_mm"], r["loe_prior_m"] / r["boe_prior_mm"]
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "boe_pct": pct(r["boe_d_prior"], r["boe_d"]),
            "loe_boe": round(u, 2), "loe_pct": pct(u0, u), "pretax_margin": round(m + 0.0, 2),
            "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_pct": g(p["eps_q_prior"], p["eps_q"])}
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    # the releases print production by the day; the cost per Boe takes the quarter's own days
    assert (r["boe_mm"], r["boe_prior_mm"]) == (round(r["boe_d"] * r["days"] / 1000, 4), round(r["boe_d_prior"] * r["days_prior"] / 1000, 4)), p["quarter"]
    a = p.get("fy_actual")                # a Q4 print ahead of its 10-K: its full year
    if a:
        assert p["q"] == 4 and a["fy"] == p["fy"], (p["quarter"], "full-year actuals belong to a Q4 print")
        assert a["eps"] > 0 or a.get("eps_excluded"), (p["quarter"], "a year without positive EPS is excluded")


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert yahoo == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones", yahoo)
    if as_of < max(yahoo):                         # a date before the split needs its own share basis
        sys.exit(f"{as_of}: a date before the split of {max(yahoo)} needs its encoding first")
    assert retro_tool.split_factor(chart, as_of) == 1, (as_of, "Yahoo's close must be the price as traded")
    px = raw
    assert not [x for k in ("splits", "distributions") for x in facts.get(k, []) if x["published"] <= as_of], (as_of, "no split or distribution encoding")
    for v in facts["history_vintages"]:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert not [g for g in facts.get("eps_guides", []) if g["published"] <= as_of], "an EPS guide with a field needs its encoding first"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:   # a guide public on AS_OF: display only
        assert set(g) == GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) ^ GUIDE_KEYS)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    facts = copy.deepcopy(facts)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # a Q4 print's full-year actuals extend the annual history from its release until the 10-K vintage (the NEE and LYB
    # encoding); a distorted or loss year enters as an excluded year
    for p in [p for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")]:
        a = p["fy_actual"]
        if a["fy"] <= max(reported(h)):               # the 10-K vintage, once out, wins; a year older than the history stays out
            continue
        y = str(a["fy"])
        h = copy.deepcopy(h)
        if a.get("eps_excluded"):                     # a loss, or a year the one-off test excludes
            h["eps_excluded"] = {**h["eps_excluded"], y: a["eps_excluded"]}
        else:
            h["eps_normalized"][y] = a["eps"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h.update(fy_label=a["fy_label"], prev_fy_margin=a["margin"], prev_fy_margin_note=a["margin_note"], tax_rate=a["tax_rate"],
                 tax_note=a["tax_note"], prev_fy_sales_growth=a["sales_growth"], prev_fy_boe=a["boe"], prev_fy_boe_pct=a["boe_pct"],
                 prev_fy_loe=a["loe"], prev_fy_loe_pct=a["loe_pct"], franchise_source=f'{p["quarter"]} release',
                 cash_b=a["cash_b"], fcf_b=a["fcf_b"], fcf_label=a["fy_label"], fcf_note=a["fcf_note"],
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}',
                 sources=h["sources"] + [p["source"]])
        for k in [k for k in h["eps_normalized"] if int(k) <= a["fy"] - 10]:     # the ten fiscal years to the latest one
            del h["eps_normalized"][k]
        for d in ("eps_excluded", "revenue_usd_b", "diluted_shares_m"):
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    renames = [n for n in facts.get("company_names", []) if n["published"] <= as_of and n["effective"] <= as_of]      # the ACN rule: from its filing date
    assert {n["company"] for n in renames} <= {"APA Corporation"}, (as_of, "a change of company name needs its encoding first")
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    for p in prints:                               # a Q4 print in scope came with its 10-K: the vintage reports its year
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the APA builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["boe_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing of the period, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    between = list(range(last_fy + 1, cur_fy))
    reason = {2008: "distorted by its write-down", 2009: "a loss after a write-down", 2013: "a loss on the successful efforts method", 2014: "a loss after write-downs",
              2015: "a loss after write-downs", 2016: "a loss", 2017: "distorted by one-off benefits", 2018: "distorted by one-off charges",
              2019: "a loss after write-downs", 2020: "a loss after write-downs"}
    assert set(between) <= set(excluded) & set(reason), (as_of, "an excluded year needs its reason in the label")
    gap_text = " (" + "; ".join(f"FY{y % 100:02d} excluded: {reason[y]}" for y in between) + ")" if between else ""
    eps_label = f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} (GAAP) stands" + gap_text
    # ── forward revenue growth: no revenue guide in any filing, so the latest quarter's revenue growth (the UNP rule) ──
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} revenue growth (no revenue guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    guide_ids = []
    if guides:
        g = guides[-1]
        guide_text = (f"{fy_now} outlook ({g['doc']}, {g['published']}, display only): '{g['display']}' — {g['unused']}; BASE takes "
                      f"{latest['quarter']} revenue growth")
        guide_ids = [g["source"]]
        cat3 = (f"(3) The {fy_now} outlook — {'capital spending' if 'capital' in g['unused'] else 'production growth'}, not revenue or EPS ({g['doc']}): prices set revenue")
    else:
        guide_text = (f"{fy_now}: no outlook in numbers in scope; no filing public on AS_OF guides revenue, EPS or a margin (BASE takes {latest['quarter']} "
                      "revenue growth)")
        cat3 = f"(3) A {fy_now} outlook — none in numbers in scope yet: prices set revenue"
    deals = [x for x in facts.get("deals", []) if x["published"] <= as_of]     # acquisitions, share issues, sales, pending deals: text only
    if deals:
        guide_text += f"; deals ({deals[-1]['published']}, text only): {deals[-1]['text']}"
        guide_ids.append(deals[-1]["source"])
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_margin"]

    # ── dividend: the latest declared annual rate and the capital-return text, from the latest record public on AS_OF ──
    div = max((d for d in facts["dividends"] if d["published"] <= as_of), key=lambda d: d["published"])
    dividend, dividend_note, dividend_src = div["quarterly"] * 4, div["note"], div["source"]

    # ── listing (display): NYSE: APA ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    listing_ids = [listing[-1]["source"]] + [n["source"] for n in renames[-1:]]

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
    # the window: up to ten years (pe_window_start: the day after an excluded year that took the years before it)
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]
    gone = sorted({fy(d) for d in window} & set(excluded))       # an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for an oil and gas producer on these dates ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("An oil and gas producer's downturn shows up in commodity prices\n"
                "  first; the bear needs prices to stop covering costs, debt and drilling.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert live_k and live_k == ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"][:len(live_k)], \
        (as_of, "a live theme needs its scope reading for an oil and gas producer first", live)
    why = h["why"]
    short = "APA" if renames else "Apache"
    owner = "Apache" if h["company"] == "Apache Corporation" else "APA"      # whose 10-K the vintage is (Apache's own to FY2020)
    if len(live) > 1:                              # from CLOUD's 2012-10-30: every live theme with its registered scope (the DVN reading)
        assert h.get("cloud_words"), (as_of, "CLOUD's reading states what the vintage's 10-K says of cloud")
        out_live = [x for x in live if x[1] != "ENERGY_TRANSITION"]
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(out_live))
        words = ", ".join([h["cloud_words"]] + [h["theme_words"][k] for _, k, _ in out_live[2:]])   # each 10-K read for the themes live on AS_OF
        if "ENERGY_TRANSITION" not in live_k:
            why += ("; no disruption theme in the registry is live for an oil and gas producer on this date (of the live themes, "
                    f"{scopes}: none names an oil and gas producer, and {words}), so the watch list is empty")
        else:
            why += f"; of the live disruption themes, {scopes}: none names an oil and gas producer, and {words}"
    if "ENERGY_TRANSITION" in live_k:
        # live from 2015-12-12 and scoped to oil, gas and coal reserves and refining; Apache's reserves are oil, gas and NGLs, and each 10-K says a
        # change in greenhouse gas rules could hurt its results, so the theme goes on the watch list (the XOM and DVN rule: company-acknowledged,
        # no market read; text and labels only, no factor pair)
        et = retro_tool.load_taxonomy()["themes"]["ENERGY_TRANSITION"]
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "transition"
        watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: {owner}'s own {h['cloud_words'].split()[1]} 10-K says '{h['transition_quote']}' The stock trades at "
                             f"{close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated "
                             f"evidence shows the market pricing decarbonisation of {short}'s oil and gas reserves specifically.")}]
        sig_name = "Energy transition: oil, gas demand"
        trigger = "Climate rules raise costs and cut demand"
        theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
        why += (f"; ENERGY_TRANSITION is live (from {et['live_from']}, scoped to '{et['scope']}'): {short}'s reserves are oil, gas and NGLs and {'its' if not renames or owner == 'APA' else "Apache's"} "
                "10-K says a change in greenhouse gas rules could hurt its results, which puts the theme on the watch list, company-acknowledged, with "
                f"no dated evidence that the market prices it for {short}")
    cat4 = (f"(4) Volumes — production {latest['boe_pct']:+.1f}% in {latest['quarter']} against revenue {latest['sales_pct']:+.1f}%: "
            "the gap is realized oil and gas prices" + (" and the derivative line in revenues" if "deriv_m" in latest["raw"] else "")
            + (" and the gains or losses on divestitures in revenues" if "divest_m" in latest["raw"] else "")
            + (" and sales of purchased oil and gas" if "purch_m" in latest["raw"] else "")
            + ((" and " + latest.get("gom_text", "the loss on previously sold Gulf of Mexico properties")) if "gom_m" in latest["raw"] else ""))

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                         "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = renames[-1]["company"] if renames else h["company"]
    ids = (list(h["sources"]) + h.get("note_sources", []) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids
           + [dividend_src] + listing_ids)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, APA and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/APA/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "boe_pct", "loe_boe", "loe_pct", "pretax_margin", "margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    L = {k: latest.get(k) for k in latest_keys}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    first_excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items())
                           if int(y) > max(reported(h)) - 10)
    rev_text = (f"Revenue: {latest['rev_note']}; {latest['boe_note']}; {latest['loe_note']}; {latest['eps_note']}; {latest['shares_label']} "
                f"{latest['diluted_shares_m']:,.0f}M" + (f"; shown only: {latest['adj_note']}" if latest.get("adj_note") else ""))
    fcf = f"${h['fcf_b']:.3f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.3f})B"
    R = repr
    head = f'''#!/usr/bin/env python3
"""
APA Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_apa.py from retro/facts/APA.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "APA"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); oil and gas producer's "
               "signals with Apache's rule-T thresholds")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": {R(h["kind"])},
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded) ─────────────────────
EXCHANGE        = {R(exchange)}   # display only; {listing[-1]["note"]}
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(first_excl)}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # pre-tax margin, {h["prev_fy_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_margin"]}   # pre-tax margin for the EPS check (display), the same figure
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} outlook ──
LATEST          = {R(L)}
PREV_SALES      = {R(prev)}   # the previous print's production growth
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in any filing public on AS_OF: the latest quarter's revenue growth (the UNP rule)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + sum(fwd) / 2 / 100):.4f}
FY_REVENUE_LABEL = {R(f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} production {h['prev_fy_boe']:,.0f} MMBoe ({h['prev_fy_boe_pct']:+.1f}%), lease operating expense ${h['prev_fy_loe']:.2f} a Boe ({h['prev_fy_loe_pct']:+.1f}%) ({h['franchise_source']}); {latest['quarter'].split()[0]} ${latest['loe_boe']:.2f} ({latest['loe_pct']:+.1f}% YoY)")}
BALANCE_TEXT    = {R(f"Cash and short-term investments ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow {fcf} ({h['fcf_note']}), dividend ${dividend:.2f} a year")}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(div["capital"])}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/APA)")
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
        print(f"{d}  {tag:<45}  latest print {q:<8}  theme evidence: {stage}")


if __name__ == "__main__":
    main()
