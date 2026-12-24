#!/usr/bin/env python3
"""
Build KO retrospective models from the dated fact sheet (retro/facts/KO.json).

The KO sibling of build_dvn.py: the same frozen rules (retro method r2), the same weekly dates and the same market statistics, with a
beverage company's signals and Coca-Cola's own rule-T thresholds (retro/templates/ko_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, outlook sentences, deal and dividend records whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's series times its factors after AS_OF (the
     MNST encoding). The 1996 split precedes every price window, and every per-share fact comes from a filing after it; the split of
     2012 is encoded (on_basis, below),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Coca-Cola's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "KO"; decided before any KO model was
built or scored):
  - EPS: from 2002 the company's diluted EPS after considering items impacting comparability, which excludes one-offs only (the ACN and
    PEP core rule), each from the latest Q4 release that reports it; before 2002 GAAP diluted EPS before changes in accounting principles;
  - current-FY EPS: no filing gives an EPS guide, so the last full year in the history stands (the rollover rule): FY06 to the Q4 2007
    print, then FY07, then FY08 from the Q4 2008 print;
  - forward revenue growth: no filing guides revenue in numbers, so the latest quarter's net operating revenue growth excluding currency
    stands in (the NKE and PEP rule); the long-term growth targets carry no number and are display only;
  - guided margin step: none (no margin guide); the margin signal uses the latest quarter's operating margin change;
  - a Q4 release comes about two weeks before its 10-K: its full year ('fy_actual') extends the vintage until the 10-K.
The kind is DURABLE: no 10-K of the range calls the business or its markets cyclical (the MU rule). No disruption theme in
taxonomy_eras.json is live for a beverage company in 2008-2009, so the builder refuses events, a change of name and a live theme other
than OFFSHORE until an encoding is decided.

2010-2013 (retro/README.md, "KO 2010-2013"; decided before any model of the range was built or scored):
  - from the Q4 2010 release the company's items impacting comparability include the mark-to-market of hedges of future transactions, a
    timing item: FY2010 and later EPS, and the margin and EPS of the prints from Q4 2010, are GAAP (the PEP 2008 core rule), marked
    'basis' on the print and 'eps_basis' on the vintage; the company's figure is shown beside them;
  - growth excluding currency is the figure the release itself states ('stated_exfx'), acquired and deconsolidated bottlers as published;
  - the 2-for-1 split effective 2012-08-13 is a `splits` record: on_basis puts each per-share fact on the AS_OF basis by the date of the
    filing it comes from (the NVDA helper); the builder refuses a split in the price data that the sheet does not encode;
  - a completed deal's text leaves with the next history vintage; CLOUD (live 2012-10-30) is read on the 10-Ks' own words.

2014-2017 (retro/README.md, "KO 2014-2017"; decided before any model of the range was built or scored):
  - GAAP EPS and margins stand, as every release's items include economic hedges;
  - numeric outlooks appear for comparable EPS (from 2015-10-21) and organic revenue (from 2016-02-09). Comparable EPS is on the basis the
    core rule sets aside, and organic revenue leaves out acquisitions and divestitures, so both are display only ('off_basis', the PEP rule):
    the last full year's EPS and the latest quarter's growth excluding currency still stand;
  - two segment recasts are vintages of their own ('recast'); a completed deal leaves with the next annual report, not with a recast;
  - ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, are read on each 10-K's own words ('theme_notes'): none is in scope.

2018-2021 (retro/README.md, "KO 2018-2021"; decided before any model of the range was built or scored):
  - FY2017 fails the AAPL FY2002 test on its own Q4 release (the tax law's charge exceeds the year's income) and no published figure leaves out
    one-offs only: the year leaves the EPS history as NKE FY2018 did ('excluded' on the Q4 print, 'eps_excluded' on the vintage). Its days leave the
    P/E window, FY2016's EPS stands until the Q4 2018 release, and its revenues and shares stay;
  - EPS is from continuing operations (the UNP and LOW rule) while the African bottler is a discontinued operation, to the recast of 2019-06-28;
  - the 2019 outlooks guide net revenues excluding currency with acquisitions and divestitures in, the measure of the growth row itself: a full-year
    revenue guide ('revenue_guide', with the guided currency effect 'revenue_fx' in the bridge), which method r2 puts before the latest quarter's growth;
  - a quarter's EPS change from a loss is taken over the loss's absolute value (the AEP rule);
  - EV (live 2020) and CRYPTO (2020-10-21) are read on each 10-K's own words, like the themes of 2015: none is in scope.

2022-2026 (retro/README.md, "KO 2022-2026"; decided before any model of the range was built or scored):
  - GAAP EPS and margins stand, FY2017 stays out, and every numeric outlook is for organic revenue and comparable EPS (display only);
  - GENAI (live 2022-11-30) is read on each 10-K's own words: not in scope;
  - GLP1 (live 2023-08-08) names beverages in its scope. It joins the watch list from the FY2023 10-K, the first filing of the company that names
    weight-loss drugs (the PEP GLP1 rule; event kind glp1_company_acknowledged), with a factor pair that nets to zero and the theme signal at 2/4.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after the date the release counts from (EDGAR's acceptance time; after the close, the next trading day).

Output goes to staging/retrospective/KO until the series is added to the archive (--out archive/retrospective/KO).

Usage
  python3 retro/build_ko.py --weekly 2008-01-01 2009-12-31
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/KO/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "KO.json")
ENGINE = os.path.join(HERE, "templates", "ko_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "KO")
SYMBOL = "KO"
YAHOO_FACTORS = {"1990-05-14": 2.0, "1992-05-12": 2.0, "1996-05-13": 2.0, "2012-08-13": 2.0}   # Yahoo's splits, by effective date
FACTS_BASIS = "1996-05-13"       # every per-share fact comes from a filing after this split; later ones are `splits` records
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"volume": (0, 2, 4, 9), "gross": (-440, -190, 70, 430), "revenue": (-8, -2, 4, 12), "sga_gap": (7, 5, 2, -3),
                     "margin": (-1330, -670, -10, 920)}
RULE_T_KEYS = {"volume": (1, False), "gross": (10, False), "revenue": (1, False), "sga_gap": (1, True), "margin": (10, False)}
GUIDE_KEYS = {"fy", "published", "source", "doc", "display", "unused"}      # display only: no guide field has an encoding
REVENUE_GUIDE = {"revenue_guide", "revenue_fx"}      # (2018-2021) a guide's optional keys: full-year growth excluding currency and the currency effect, percent
OFF_BASIS = "off_basis"          # (2014-2017) a guide's optional key: what its numeric outlook measures, a measure the method does not use


def fiscal_year_end(n):
    """Coca-Cola's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures ((prior, current))."""
    pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0
    if k == "volume":
        return r["stated_pct"]                     # stated by the 10-K in whole percent
    (s0, s1) = r["revenue_m"]
    if k == "revenue":
        return pct(s0, s1)
    if k == "gross":
        (c0, c1) = r["cogs_m"]
        return round((c0 / s0 - c1 / s1) * 10000 + 0.0, 1)
    if k == "sga_gap":
        (g0, g1) = r["sga_m"]
        return round((g1 / g0 - s1 / s0) * 100 + 0.0, 2)
    (p0, p1) = r["operating_income_m"]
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
    gm, gm0 = (1 - r["cogs_m"] / r["rev_m"]) * 100, (1 - r["cogs_prior_m"] / r["rev_prior_m"]) * 100
    m, m0 = r["oi_m"] / r["rev_m"] * 100, r["oi_prior_m"] / r.get("oi_rev_prior_m", r["rev_prior_m"]) * 100
    if p.get("basis") == "GAAP":          # (2010-2013) the PEP 2008 core rule: the quarter as reported
        assert (r["oi_m"], r["oi_prior_m"], p["eps_q"], p["eps_q_prior"]) == (r["oi_gaap_m"], r["oi_gaap_prior_m"], p["eps_q_gaap"], p["eps_q_gaap_prior"])
    e0, e1 = p["eps_q_prior"], p["eps_q"]
    eps_pct = pct(e0, e1) if e0 > 0 else round((e1 - e0) / abs(e0) * 100 + 0.0, 1)      # (2018-2021) over a loss's absolute value (the AEP rule)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "gross_margin": round(gm, 2),
            "gross_margin_prior": round(gm0, 2), "gross_bp": round((gm - gm0) * 100 + 0.0, 1), "sga_pct": pct(r["sga_prior_m"], r["sga_m"]),
            "sga_gap": round((r["sga_m"] / r["sga_prior_m"] - r["rev_m"] / r["rev_prior_m"]) * 100 + 0.0, 1), "op_margin": round(m, 2),
            "op_margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_pct": eps_pct,
            "sales_exfx_pct": r["stated_exfx"] if "stated_exfx" in r else r["stated_growth"] - r["stated_currency"]}
    for k, v in want.items():
        assert p[k] == v, (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")                # a Q4 print ahead of its 10-K: its full year
    if a:
        assert p["q"] == 4 and a["fy"] == p["fy"], (p["quarter"], "full-year actuals belong to a Q4 print")
        assert a["eps"] > 0, (p["quarter"], "a year without positive EPS needs its encoding first")


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis (the NVDA and MNST helper): a split effective on or before AS_OF
    divides per-share values and multiplies share counts that come from a filing published before it (a history year's filing is in
    'eps_sources', 'eps_gaap_sources', 'eps_company_sources' and 'shares_sources'; a dividend's is its 'rate_source'). Without such a
    split the sheet is returned untouched."""
    splits = [s for s in facts.get("splits", []) if s["published"] <= as_of and s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda basis: math.prod(s["ratio"] for s in splits if basis < s["effective"])
    pub = lambda sid: f["sources"][sid]["published"]
    s = splits[-1]
    word = f"for the {s['label']} split effective {s['effective']}"
    out = lambda key: [x for x in f[key] if x["published"] <= as_of]      # only what is public on AS_OF
    for p in out("prints"):
        r = k(p["published"])
        if r != 1:
            for x in ("eps_q", "eps_q_prior", "eps_q_gaap", "eps_q_gaap_prior"):
                p[x] /= r
            p["diluted_shares_m"] *= r
            p["eps_note"] += f" (as released; ÷{r:g} {word} in the figures)"
            a = p.get("fy_actual")
            if a:
                a.update(eps=a["eps"] / r, eps_gaap=a["eps_gaap"] / r, diluted_shares_m=a["diluted_shares_m"] * r, note=a["note"] + f" (÷{r:g} {word})")
                if a.get("eps_company"):
                    a["eps_company"] /= r
    for v in out("history_vintages"):
        for kind, src in (("eps_normalized", "eps_sources"), ("eps_gaap", "eps_gaap_sources"), ("eps_company", "eps_company_sources"),
                          ("diluted_shares_m", "shares_sources")):
            for y in v.get(kind, {}):
                r = k(pub(v.get(src, v["shares_sources"])[y]))
                v[kind][y] = v[kind][y] * r if kind == "diluted_shares_m" else v[kind][y] / r
        ys = [y for y in sorted(v["eps_normalized"]) if k(pub(v["eps_sources"][y])) != 1]
        if ys:
            v["normalization"] += f"; ÷{k(pub(v['eps_sources'][ys[0]])):g} {word} ({s['source']}) on FY{ys[0][2:]}-FY{ys[-1][2:]}"
    for d in out("dividends"):
        r = k(pub(d["rate_source"]))
        if r != 1:
            old, new = f"dividend ${d['quarterly']:.2f} a quarter", f"dividend ${money(d['quarterly'] / r)} a quarter"
            assert old in d["capital"], d["published"]
            d.update(quarterly=d["quarterly"] / r, note=d["note"] + f", ÷{r:g} {word}", capital=d["capital"].replace(old, new))
    return f, [x["source"] for x in splits]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    yahoo = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    assert yahoo == YAHOO_FACTORS, (as_of, "Yahoo's factors differ from the encoded ones", yahoo)
    encoded = {s["effective"]: s["ratio"] for s in facts.get("splits", []) if s["published"] <= as_of}
    for d in [d for d in yahoo if FACTS_BASIS < d <= as_of]:
        if encoded.get(d) != yahoo[d]:
            sys.exit(f"{as_of}: the split of {d} in the price data is not in the fact sheet; encode it first")
    assert minus_years(as_of, 10) > FACTS_BASIS, (as_of, "the price window and the per-share facts must share one basis")
    fx = retro_tool.split_factor(chart, as_of)     # Yahoo's closes carry the later factors: undone, every price is as traded
    assert fx == math.prod(v for d, v in yahoo.items() if d > as_of), as_of
    px = {d: tuple(x * fx for x in v[:3]) for d, v in raw.items()}
    assert not [x for x in facts.get("distributions", []) if x["published"] <= as_of], (as_of, "no distribution encoding")
    for v in facts["history_vintages"]:
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert not [g for g in facts.get("eps_guides", []) if g["published"] <= as_of], "an EPS guide with a field needs its encoding first"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:   # a guide public on AS_OF: display only
        assert set(g) - {OFF_BASIS} - REVENUE_GUIDE == GUIDE_KEYS, (g["doc"], "a guide field the builder has no encoding for", set(g) ^ GUIDE_KEYS)
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:  # a print public on AS_OF must match its raw figures
        check_print(p)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    facts, split_ids = on_basis(copy.deepcopy(facts), as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    # a Q4 print's full-year actuals extend the annual history from its release until the 10-K vintage (the NEE and LYB encoding)
    for p in [p for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")]:
        a = p["fy_actual"]
        if a["fy"] <= max(reported(h)):               # the 10-K vintage, once out, wins; a year older than the history stays out
            continue
        y = str(a["fy"])
        h = copy.deepcopy(h)
        h["eps_gaap"][y] = a["eps_gaap"]
        if a.get("excluded"):                         # (2018-2021) a year the one-off test leaves out: a gap with its reason
            h["eps_excluded"][y] = a["excluded"]
        else:
            h["eps_normalized"][y] = a["eps"]
        h["revenue_usd_b"][y], h["diluted_shares_m"][y] = a["revenue_usd_b"], a["diluted_shares_m"]
        h.update(fy_label=a["fy_label"], prev_fy_margin=a["margin"], prev_fy_margin_note=a["margin_note"], tax_rate=a["tax_rate"],
                 tax_note=a["tax_note"], check_pretax_margin=a["check_pretax_margin"], check_note=a["check_note"],
                 prev_fy_sales_growth=a["sales_growth"], prev_fy_volume=a["volume"], franchise_source=f'{p["quarter"]} release',
                 cash_b=a["cash_b"], fcf_b=a["fcf_b"], fcf_label=a["fy_label"], fcf_note=a["fcf_note"],
                 eps_basis={**h.get("eps_basis", {}), **({y: "GAAP"} if a.get("basis") == "GAAP" and not a.get("excluded") else {})},
                 eps_company={**h.get("eps_company", {}), **({y: a["eps_company"]} if a.get("eps_company") else {})},
                 normalization=f'{h["normalization"]}; FY{y[2:]} from {p["source"]} ({p["published"]}): {a["note"]}',
                 sources=h["sources"] + [p["source"]])
        for d in ("eps_normalized", "eps_gaap", "eps_excluded", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest one
            for k in [k for k in h[d] if int(k) <= a["fy"] - 10]:
                del h[d][k]
    if [n for n in facts.get("company_names", []) if n["published"] <= as_of]:
        sys.exit(f"{as_of}: the KO builder has no encoding for a change of company name; decide one first")
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    for p in prints:                               # a Q4 print in scope came with its 10-K: the vintage reports its year
        assert p["q"] != 4 or p["fy"] in reported(h), (as_of, p["quarter"], "a Q4 print ahead of its 10-K needs full-year actuals")
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if [e for e in events if e["kind"] != "glp1_company_acknowledged"]:      # (2022-2026) the only kind encoded
        sys.exit(f"{as_of}: the KO builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev = (public[i - 1]["volume_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing of the period, so the last full year's EPS stands ──
    eps_now = eps_hist[last_fy]
    assert last_fy == cur_fy - 1 or cur_fy - 1 in excluded, (as_of, "an excluded latest year needs its reason in the label")
    gaap = h["eps_gaap"][str(last_fy)]
    eps_label = (f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s ${money(eps_now)} after items impacting comparability "
                 f"(GAAP ${money(gaap)}) stands")
    if h.get("eps_basis", {}).get(str(last_fy)) == "GAAP":      # (2010-2013) the PEP 2008 core rule
        eps_label = (f"{fy_e}: no EPS guide in numbers, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands (the company's "
                     f"${money(h['eps_company'][str(last_fy)])} after items impacting comparability also leaves out a hedge mark-to-market, a timing item)")
    eps_label += "".join(f" (FY{y % 100:02d} is left out: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    # ── forward revenue growth: no revenue guide in any filing, so the latest quarter's growth excluding currency (the NKE and PEP rule) ──
    fwd = [latest["sales_exfx_pct"]] * 2
    fwd_label = f"{latest['quarter']} net revenue growth excluding currency (no revenue guide)"
    fwd_short, fwd_period = f"{latest['quarter'].split()[0]} net revenue YoY ex currency", latest["quarter"]
    fwd_note = "no revenue guide in any filing public on AS_OF: the latest quarter's growth excluding currency (the NKE and PEP rule)"
    fy_growth, fy_label = sum(fwd) / 2, None       # the bridge's: the same, unless a guide gives a currency effect too
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    guide_ids = []
    if guides:
        g = guides[-1]
        guide_text = (f"{fy_now}: no revenue, EPS or margin guide in numbers; the latest outlook sentence ({g['doc']}, {g['published']}, display "
                      f"only): '{g['display']}' — {g['unused']}; BASE takes {latest['quarter']} net revenue growth excluding currency")
        guide_ids = [g["source"]]
    else:
        guide_text = (f"{fy_now}: no outlook sentence in scope; no filing public on AS_OF guides revenue, EPS or a margin (BASE takes "
                      f"{latest['quarter']} net revenue growth excluding currency)")
    cat3 = f"(3) A numeric {fy_now} guide — none in scope: Coca-Cola gives no revenue, EPS or margin outlook in numbers"
    if guides and guides[-1].get(OFF_BASIS):       # (2014-2017) a numeric outlook, of measures the method does not use
        g = guides[-1]
        guide_text = guide_text.replace("no revenue, EPS or margin guide in numbers; the latest outlook sentence", "no guide on the model's measures; the latest outlook")
        cat3 = f"(3) The {fy_now} outlook ({g['doc']}) — {g[OFF_BASIS]} (display only)"
        eps_label = eps_label.replace("no EPS guide in numbers", "no GAAP EPS guide")
        if "organic" in g[OFF_BASIS]:
            fwd_label = fwd_label.replace("(no revenue guide)", "(the outlook is for organic revenue)")
    if guides and guides[-1].get("revenue_guide"):  # (2018-2021) a full-year guide of the growth row's own measure: method r2's revenue guide
        g = guides[-1]
        fwd = list(g["revenue_guide"])
        fx_mid = sum(g["revenue_fx"]) / 2
        fwd_label, fwd_short, fwd_period = f"{fy_now} net revenue guide excluding currency ({g['doc']})", f"{fy_now} net revenue guide ex currency", fy_now
        fwd_note = "the full-year guide of net revenue growth excluding currency, acquisitions and divestitures in (method r2)"
        fy_growth = sum(fwd) / 2 + fx_mid
        fy_label = f"the {fwd_label}, {sum(fwd) / 2:g}% at the midpoint, with the guided currency effect of {fx_mid:+g}%"
        guide_text = (f"{fy_now}: the revenue guide ({g['doc']}, {g['published']}): '{g['display']}', BASE's growth; no guide of GAAP EPS or of a margin: {g['unused']}")
        cat3 = f"(3) The {fy_now} revenue guide ({g['doc']}) — net revenue growth excluding currency, acquisitions and divestitures in"
    deals = [x for x in facts.get("deals", []) if x["published"] <= as_of]     # pending or lapsed deals: text only
    annual = max(v["published"] for v in vintages if not v.get("recast"))
    if deals and deals[-1]["status"] == "completed" and annual > deals[-1]["published"]:
        deals = []                                 # (2010-2013) closed, and a later annual report is out: no longer news
    if deals:
        guide_text += f"; deals ({deals[-1]['published']}, text only): {deals[-1]['text']}"
        guide_ids.append(deals[-1]["source"])
    margin_guided = False                          # no margin guide: no guided step; the signal uses the latest quarter's change
    fy_margin_base = h["prev_fy_margin"]

    # ── dividend: the latest declared annual rate and the capital-return text, from the latest record public on AS_OF ──
    div = max((d for d in facts["dividends"] if d["published"] <= as_of), key=lambda d: d["published"])
    dividend, dividend_note, dividend_src = div["quarterly"] * 4, div["note"], div["source"]

    # ── listing (display): NYSE: KO ──
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x["effective"] <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    listing_ids = [listing[-1]["source"]]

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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a beverage company on these dates ──
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none live", "No live disruption theme"
    key_tail = ("A beverage company's trouble shows up in unit cases\n"
                "  before earnings; the bear needs consumers to turn away or bottlers to cut.")
    theme_summary = "no disruption theme has dated evidence"
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    why = h["why"]
    if [k for _, k, _ in live] == ["OFFSHORE", "CLOUD"]:      # (2010-2013) from CLOUD's live date (the MNST encoding)
        assert h.get("cloud_note"), (as_of, "the vintage needs its CLOUD reading")
        why += (f"; no live disruption theme covers a beverage company (OFFSHORE is scoped to '{live[0][2]}', CLOUD to '{live[1][2]}'; {h['cloud_note']}), so the "
                "watch list is empty")
    elif len(live) > 2:            # (2014-2017) from ECOMMERCE's live date: each live theme's registered scope with its reading on the vintage 10-K's words
        notes = {"OFFSHORE": "an IT-services theme", "CLOUD": h.get("cloud_note"), **h.get("theme_notes", {})}
        assert {k for _, k, _ in live} <= {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}, (as_of, "a live theme needs its scope reading first", live)
        assert all(notes.get(k) for _, k, _ in live), (as_of, "the vintage needs a reading of each live theme")
        others = "; ".join(f"{k} is scoped to '{sc}': {notes[k]}" for _, k, sc in live if k != "GLP1")
        if "GLP1" not in [k for _, k, _ in live]:
            why += "; no live disruption theme covers a beverage company (" + others + "), so the watch list is empty"
        else:                  # (2022-2026) GLP1 names beverages: on the watch list once a filing of the company names the drugs (the PEP GLP1 rule)
            sc = next(sc for _, k, sc in live if k == "GLP1")
            why += (f"; of the live disruption themes GLP1 alone names beverages (scope: '{sc}'): {notes['GLP1']}, so " +
                    ("it is on the watch list" if events else "it stays off the watch list, which is empty") + "; the others cover other businesses (" + others + ")")
            sig_name, trigger = "Disruption theme: none on the watch list", "A live disruption theme that Coca-Cola's filings name"
    else:
        assert [k for _, k, _ in live] == ["OFFSHORE"], (as_of, "a live theme needs its scope reading for a beverage company first", live)
    if events:                 # (2022-2026) GLP1, company-acknowledged, no market read: the watch list, the pair nets to zero, the theme signal stays at 2/4
        e = events[-1]
        assert "GLP1" in [k for _, k, _ in live], as_of
        val_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        stage = "glp1"
        watch = [{"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: Coca-Cola's own {e['doc']}, under '{e['heading']}', names among the concerns that can reduce demand for its sweetened "
                             f"beverages '{e['risk_quote']}'. The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED "
                             "(GLP1) only if dated evidence shows the market pricing lower demand from weight-loss drugs into Coca-Cola's own multiple.")}]
        factors = [(f"Weight-loss drugs: Coca-Cola's own '{e['offering']}' ({e['doc']})", 0.2, 0.10),
                   (f"Weight-loss drugs ({e['doc']}): {e['risk_short']}", -0.2, 0.10)]
        sig_name = "Weight-loss drugs: net effect on beverage demand"
        trigger = "Users of weight-loss drugs drink fewer sweetened beverages"
        theme_summary = "weight-loss drugs are live and company-acknowledged; no dated evidence ties the multiple to them"
    cat4 = (f"(4) Price, mix, currency and bottlers bought or sold — unit case volume {latest['volume_pct']:+d}% in {latest['quarter']} against net "
            f"revenue {latest['sales_pct']:+.1f}%: " + (f"{latest.get('structural_label', 'structural changes')} {latest['structural_pts']:+d} points" if latest["structural_pts"] is not None else
                                                      "no figure stated for structural changes"))

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        rt = same_day[-1].get("release_time", "")
        assert "before the open" in rt or f"after the close: counts from {as_of}" in rt, (as_of, same_day[-1]["quarter"],
                                                                                         "released on AS_OF, not before the open")
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the open)"

    company = h["company"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + split_ids
           + [dividend_src, div["rate_source"]] + listing_ids + [e["source"] for e in events[-1:]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of, "title": "Yahoo Finance daily prices, KO and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/KO/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "volume_pct", "sales_b", "sales_pct", "sales_exfx_pct", "structural_pts", "gross_margin", "gross_bp", "sga_pct",
                   "sga_gap", "op_margin", "margin_bp", "eps_q", "eps_q_prior", "eps_q_gaap", "eps_q_gaap_prior", "eps_pct")
    L = {k: latest.get(k) for k in latest_keys}
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    rev_text = (f"Revenue: {latest['rev_note']}; {latest['volume_note']}; {latest['margin_note']}; {latest['eps_note']}; diluted shares "
                f"{latest['diluted_shares_m']:,.0f}M")
    R = repr
    if latest.get("basis") == "GAAP":              # the engine's comment on the last signal follows the latest print's basis
        old = "and the operating margin after items impacting comparability\nSIGNALS"
        assert engine.count(old) == 1, "the engine's comment on the operating margin"
        engine = engine.replace(old, "and the operating margin as reported (GAAP)\nSIGNALS")
    head = f'''#!/usr/bin/env python3
"""
KO Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_ko.py from retro/facts/KO.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "KO"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); beverage company "
               "signals with Coca-Cola's rule-T thresholds")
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
EPS_EXCLUDED  = {R({y: t for y, t in sorted(excluded.items())})}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net operating revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_margin"]}   # operating margin, {h["prev_fy_margin_note"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # pre-tax margin for the EPS check (display), {h["check_note"]}
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(h["margin_signal_name"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and the {fy_now} outlook ──
LATEST          = {R(L)}
PREV_SALES      = {R(prev)}   # the previous print's unit case volume growth
EPP_TODAY_EPS   = {round(eps_now, 6)}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_note}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no margin guide, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {rev[max(rev)] * (1 + fy_growth / 100):.4f}
FY_REVENUE_LABEL = {R(fy_label or f"the {fwd_label}, YoY, applied to the year (no {fy_now} revenue guide)")}
SHARES_DIL_B    = {latest["diluted_shares_m"] / 1000:.4f}
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} unit case volume {h['prev_fy_volume']:+d}%, net operating revenues ${rev[max(rev)]:.3f}B ({h['prev_fy_sales_growth']:+.1f}%) ({h['franchise_source']}); {latest['quarter'].split()[0]} unit case volume {latest['volume_pct']:+d}% YoY")}
BALANCE_TEXT    = {R(f"{latest.get('cash_label', 'Cash and marketable securities')} ${latest['cash_b']:.3f}B, {latest['debt_note']} ({latest['quarter']}), {h['fcf_label']} free cash flow ${h['fcf_b']:.3f}B ({h['fcf_note']}), dividend ${dividend:.2f} a year")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/KO)")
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
