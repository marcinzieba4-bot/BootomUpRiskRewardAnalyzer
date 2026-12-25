#!/usr/bin/env python3
"""
Build ALL retrospective models from the dated fact sheet (retro/facts/ALL.json).

The Allstate Corporation, NYSE: ALL (CIK 899051), a personal property and casualty insurer with a life insurance and annuity business. The
TRV sibling for an insurer (retro/README.md, "ALL"): the same frozen rules (retro method r2), the same weekly dates and the same market
statistics, the insurer signal set with Allstate's own rule-T thresholds (retro/templates/all_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides, dividends and capital notes whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF (Yahoo's ALL series; its one split, 2-for-1 on 1998-07-02, precedes
     every built date, so the close is the price as traded, and the closes before it are on the basis of the restated EPS),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "ALL"; decided before any ALL model was built
or scored):
  - a print is the results release (8-K Item 2.02, exhibit 99), filed after the close and public from the next trading day;
  - revenue: total revenues as the statement of operations adds them, realized capital gains and losses in, as reported;
  - EPS: GAAP diluted EPS before the cumulative effect of a change in accounting principle, each year from the latest filing that reports
    it; the ten fiscal years to the latest one, a Q4 release's year included. FY2008 is a loss and is excluded from its own release on; its
    days leave the P/E window. The 8-K of 2012-05-02 restates 2007 to 2011 (acquisition costs) and the 8-K of 2019-05-16 restates 2014 to
    2018 (pension remeasurement); each is a vintage from its own day;
  - from the Q1 2021 release a print takes continuing operations (the life and annuity businesses are discontinued); no filing to the end of
    2021 recasts a full year, so the annual history stays as reported until the Q4 2021 release and the FY2021 10-K, which give FY2021 and
    then 2019 and 2020 on continuing operations. FY2022 and FY2023 are losses and are out from their own releases on (FY2021's EPS stands
    until the Q4 2024 release); the FY2023 10-K restates 2021 and 2022 for the long-duration insurance guidance;
  - current-FY EPS: no EPS guide in any filing (the outlook is a combined ratio range, text only), so the last full year's EPS stands;
  - forward revenue growth: no guide, so the latest quarter's revenue growth stands in (the UNP rule); no margin guide, no step;
  - diluted shares: each year from the latest filing that reports it (the filings restate the years before the 1998 split);
  - dividend: four times the latest quarterly rate, each from the first filing that states it.
The kind is CYCLICAL where the vintage 10-K calls the property and casualty market cyclical, else DURABLE (label only). OFFSHORE, the only theme live
until 2012-10-29, is scoped to IT services, and every later live theme is read on the 10-K's own words ('theme_reads'); the builder refuses events, name and listing changes, distributions, splits and any live theme
without a reading ('theme_reads') until their encoding is decided. Repurchases, deals, the Treasury program and announced charges ('capital') are text only.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with a results release, where it is the
first trading day after it. Output goes to staging/retrospective/ALL until the series is added to the archive.

Usage
  python3 retro/build_all.py --weekly 2008-01-01 2008-12-31
  python3 retro/build_all.py --weekly 2009-01-05 2009-12-31
  python3 retro/build_all.py --weekly 2010-01-04 2013-12-31
  python3 retro/build_all.py --weekly 2014-01-06 2017-12-31
  python3 retro/build_all.py --weekly 2018-01-01 2021-12-31
  python3 retro/build_all.py --weekly 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ALL/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "ALL.json")
ENGINE = os.path.join(HERE, "templates", "all_engine.py.tmpl")
with open(os.path.join(HERE, "taxonomy_eras.json"), encoding="utf-8") as _fh:
    TAXO = json.load(_fh)
OUT = os.path.join(ROOT, "staging", "retrospective", "ALL")
SYMBOL = "ALL"         # the series key and Yahoo's symbol
LISTED = "ALL"         # NYSE: ALL on every date
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"prem": (-2, 1, 4, 11), "cr": (2000, 940, -120, -1880), "nii": (-3, 1, 5, 13), "bvps": (-15, -2, 11, 21),
                     "pretax_margin": (-1590, -760, 70, 1420)}
# Yahoo's one split factor, before every built date
YAHOO_FACTORS = {"1998-07-02": 2.0}
# a guide's fields; one the builder does not know is refused
GUIDE_KEYS = {"fy", "published", "source", "doc", "quotes", "note", "combined_ratio_guide", "combined_ratio_guide_note"}
RULE_T_KEYS = {"prem": (1, False), "cr": (10, True), "nii": (1, False), "bvps": (1, False), "pretax_margin": (10, False)}


def fiscal_year(day):
    """The fiscal year a calendar day belongs to: Allstate's fiscal year is the calendar year."""
    return int(day[:4])


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current); $ millions)."""
    pct = lambda a, b: (b / a - 1) * 100
    if k in ("prem", "nii"):
        return round(pct(*r[f"{k}_m"]) + 0.0, 2)
    if k == "bvps":
        return round(pct(*r["bvps"]) + 0.0, 2)
    if k == "cr":
        return round((r["cr"][1] - r["cr"][0]) * 100 + 0.0, 1)
    (p0, p1), (a0, a1) = r["pre_m"], r["rev_m"]
    return round((p1 / a1 - p0 / a0) * 10000 + 0.0, 1)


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


def derived(r):
    """A print's growth rates, ratios and margins from its raw published figures ($ millions; ratios in %)."""
    pct = lambda a, b: (b / a - 1) * 100
    r1 = lambda x: round(x, 1) + 0.0         # no negative zero
    pm, pm0 = r["pretax_m"] / r["revenue_m"] * 100, r["pretax_prior_m"] / r["revenue_prior_m"] * 100
    return dict(sales_b=round(r["revenue_m"] / 1000, 3), sales_pct=r1(pct(r["revenue_prior_m"], r["revenue_m"])),
                seq_pct=r1(pct(r["revenue_prev_q_m"], r["revenue_m"])), prem_pct=r1(pct(r["prem_prior_m"], r["prem_m"])), cr=r["cr"],
                cr_bp=r1((r["cr"] - r["cr_prior"]) * 100), nii_pct=r1(pct(r["nii_prior_m"], r["nii_m"])),
                bvps_pct=r1(pct(r["bvps_prior"], r["bvps"])), pretax_margin=round(pm + 0.0, 2), pretax_margin_bp=r1((pm - pm0) * 100),
                pw_pct=r1(pct(r["pw_prior_m"], r["pw_m"])))


def check_print(p):
    """Re-derive a print's growth rates, ratios and margins from its raw figures; they must match the fact sheet."""
    for k, v in derived(p["raw"]).items():
        assert p[k] == v, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    if {d: round(x, 4) for d, x in yahoo.items()} != YAHOO_FACTORS:     # a new factor: refuse every date on or after it
        new = sorted(d for d in yahoo if d not in YAHOO_FACTORS)
        if not new or as_of >= new[0]:
            sys.exit(f"{as_of}: Yahoo's split factors differ from the encoded ones ({new[:1]}); encode the new factor first")
    assert retro_tool.split_factor(chart, as_of) == 1.0, "a split after AS_OF needs an encoding ('splits')"
    px = raw
    # no event of a live theme, change of company name or listing, split or distribution has an encoding: the builder refuses any such
    # fact until one is decided
    for kind in ("events", "company_names", "listings", "splits", "distributions"):
        if [x for x in facts.get(kind, []) if x.get("published", x.get("effective", "")) <= as_of]:
            sys.exit(f"{as_of}: the ALL builder has no encoding for {kind}; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:   # a guide public on AS_OF: only fields with an encoding
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) - GUIDE_KEYS)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = copy.deepcopy(vintages[-1])                    # latest annual history public on AS_OF
    for y, sid in [*h["eps_sources"].items(), *h["revenue_sources"].items(), *h["shares_sources"].items()]:
        assert facts["sources"][sid]["published"] <= h["published"], (y, sid, "a vintage fact published after its vintage")
    company, short, exchange, listed = h["company"], "Allstate", h["exchange"], LISTED
    # prints published by AS_OF that report a fiscal year after the history (a Q4 print reports the year just ended, so it stays in
    # scope after the 10-K that follows it)
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["quarter"].startswith("Q4") else 0)
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage; the ten fiscal years to the
    # latest one stay
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year older than its years stays out
            y = str(a["fy"])
            if a["eps_normalized"] is None:           # a loss year: reported, but out of the EPS history
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded_note"]})
            h.update(eps_excluded={yy: x for yy, x in h.get("eps_excluded", {}).items() if int(yy) >= a["fy"] - 9})   # a year older than the ten leaves too
            keep = lambda k, v: {yy: x for yy, x in {**h[k], **({y: v} if v is not None else {})}.items() if int(yy) > a["fy"] - 10}
            h.update(fy_label=a["fy_label"], eps_normalized=keep("eps_normalized", a["eps_normalized"]),
                     revenue_usd_b=keep("revenue_usd_b", a["revenue_usd_b"]), diluted_shares_m=keep("diluted_shares_m", a["diluted_shares_m"]),
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"], prev_fy_op_margin_note=a["op_margin_note"],
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_combined_ratio=a["combined_ratio"], prev_fy_sales_growth=a["sales_growth"],
                     prev_fy_prem_growth=a["prem_growth"], book_value_ps=a["book_value_ps"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f'{h["extended"]}, FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    # the previous quarter is the print published just before the latest one (in or out of the history's scope)
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["sales_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"
    rng = lambda lo, hi: f"{money(lo)}-{money(hi)}"

    # ── the outlook for the current fiscal year: a combined ratio range without catastrophes and reserve reestimates, no EPS, so it feeds
    # nothing and the last full year's EPS stands (the rollover rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    go = guides[-1] if guides else None
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in any filing; FY{last_fy % 100:02d}'s ${money(eps_now)} stands" + "".join(
        f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_label_short = f"{fy_e}: no EPS guide in any filing, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
    # ── forward revenue growth: no revenue guide in any filing, so the latest quarter's revenue growth stands in (the UNP rule) ──
    fwd = [latest["sales_pct"]] * 2
    fwd_label = f"{latest['quarter']} revenue growth (no {next_q} guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} revenue YoY", latest["quarter"]
    none = f"no revenue, EPS or margin guide in numbers in any filing for {fy_now}; the latest quarter's revenue growth stands in (the UNP rule)"
    guide_text = (f"{fy_now} outlook: Property-Liability combined ratio of {go['combined_ratio_guide'][0]:.1f}-{go['combined_ratio_guide'][1]:.1f}% "
                  f"({go['doc']}; {go['combined_ratio_guide_note']}); {none}") if go else f"{next_q}: {none}"
    cat3 = f"(3) The {fy_now} outlook — " + (go["note"] if go else "none in any filing")
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_op_margin"]

    # ── dividend: four times the latest quarterly rate, each from the first filing that states it ──
    divs = [(d["published"], round(d["quarterly"] * 4, 4), d["note"], d["source"]) for d in facts.get("dividends", []) if d["published"] <= as_of]
    _, dividend, dividend_note, dividend_src = max(divs, key=lambda x: x[0])

    # ── capital: the latest repurchase note, deal, Treasury program note and announced charge public on AS_OF (text only: no number of them enters a rule) ──
    caps = [c for c in facts.get("capital", []) if c["published"] <= as_of]
    assert {c["kind"] for c in caps} <= {"buyback", "deal", "treasury", "charge"}, (as_of, "a capital note of an unknown kind")
    caps = [[c for c in caps if c["kind"] == k][-1] for k in ("buyback", "deal", "treasury", "charge") if any(c["kind"] == k for c in caps)]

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
    window = [d for d in days if d > minus_years(as_of, 10)]            # ten years; an excluded year's own days leave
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

    # ── era-dependent text, from facts only: no disruption theme is live for an insurer on AS_OF ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("Catastrophes and reserve charges show up in the combined ratio first;\n"
                "  investment losses show up in book value and, once realized, in revenues.")
    theme_summary = "no disruption theme has dated evidence"
    cat4 = (f"(4) Book value — ${latest['bvps_now']:.2f} a share at the end of {latest['quarter']} ({latest['bvps_pct']:+.1f}% YoY): "
            "investment marks and reserve charges reach capital here first")
    live = sorted((t["live_from"], k, t["scope"]) for k, t in TAXO["themes"].items() if t["live_from"] <= as_of)
    scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
    why = (h["why"] + f"; no disruption theme in taxonomy_eras.json is live for a {h.get('insurer', 'property and casualty and life insurer')} on this date ({scopes}: "
           f"{'not' if len(live) == 1 else 'none names'} insurance), so the watch list is empty and these words stay here (the PEP obesity rule)")
    for _, k, _ in live:
        if k != "OFFSHORE":     # a theme live on AS_OF is read on the vintage 10-K's own words ('theme_reads'); without a reading: refused
            assert k in h.get("theme_reads", {}), (as_of, k, "a live theme with no reading of the vintage 10-K")
            why += f"; {k} read on the company's own words: {h['theme_reads'][k]}"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    # a print dated AS_OF occurs only in a week with no trading day after it: a release filed after the close of the day before is public
    # before that day's open, so a Friday print dates its own week (the SCHW, LYB, VMC and MET rule)
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "after the close: the next trading day" in rt or "before the open" in rt, (as_of, same_day[-1]["quarter"], rt)
        tag = f"(day of the {same_day[-1]['quarter']} print, released " + ("the evening before)" if "after the close" in rt else "before the open)")

    ids = (list(h["sources"]) + sorted(set(h["eps_sources"].values()) | set(h["revenue_sources"].values()) | set(h["shares_sources"].values()), key=lambda x: int(x[2:]))
           + [p["source"] for p in prints] + [g["source"] for g in guides]
           + [public[i - 1]["source"]] + ([dividend_src] if dividend_src else []) + [c["source"] for c in caps])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    served = f"{listed} (served under {SYMBOL})" if listed != SYMBOL else listed
    sources.append({"id": "Y0", "published": as_of, "title": f"Yahoo Finance daily prices, {served} and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "seq_pct", "prem_pct", "pw_pct", "cr", "cr_bp", "nii_pct", "bvps_pct",
                   "bvps_now", "pretax_margin", "pretax_margin_bp", "eps_q", "eps_q_prior", "op_eps_q", "op_eps_q_prior")
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Revenue: {latest['sales_note']}; {latest['prem_note']}; {latest['eps_note']}; {latest['shares_note']}"
                + (f"; {latest['note']}" if latest.get("note") else ""))
    cash_return = f"dividend {dividend_note}; book value ${latest['bvps_now']:.2f} a share at the end of {latest['quarter']}" + "".join(f"; {c['text']}" for c in caps)
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_all.py from retro/facts/ALL.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); premiums, combined ratio, "
               "investment income, book value and pre-tax margin signals (the insurer set) with Allstate's rule-T thresholds")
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
EXCHANGE        = {R(exchange)}   # display only
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days; the ten years to AS_OF)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # total revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions, as published
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # pre-tax margin, {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["prev_fy_pretax_margin_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {next_q} outlook ──
LATEST          = {R({k: latest.get(k) for k in latest_keys})}
PREV_SALES      = {R(prev)}
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label_short)}
FWD_GUIDE       = {R(tuple(fwd))}   # no revenue guide in any filing: the latest quarter's revenue growth (the UNP rule)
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} total revenues {h['prev_fy_sales_growth']:+.1f}%, premiums and contract charges {h['prev_fy_prem_growth']:+.1f}%, Property-Liability combined ratio {h['prev_fy_combined_ratio']:.1f}%; {latest['quarter'].split()[0]} combined ratio {latest['cr']:.1f}% ({latest['cr_bp']:+.0f}bp YoY)")}
BALANCE_TEXT    = {R(f"Book value ${latest['bvps_now']:.2f} a share ({latest['bvps_pct']:+.1f}% YoY) at the end of {latest['quarter']} ({h['fy_label']} ${h['book_value_ps']:.2f}), dividend ${dividend:.2f} a year")}
REVENUE_TEXT    = {R(rev_text)}
CAPITAL_RETURN  = {R(cash_return)}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/ALL)")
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
