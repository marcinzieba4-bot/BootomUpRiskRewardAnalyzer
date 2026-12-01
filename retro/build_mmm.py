#!/usr/bin/env python3
"""
Build MMM retrospective models from the dated fact sheet (retro/facts/MMM.json).

3M Company, NYSE: MMM (CIK 66740). The CAT and OKE sibling for a diversified industrial: the same frozen rules (retro method r2),
the same weekly dates and the same market statistics, with 3M's own signals and rule-T thresholds (retro/templates/
mmm_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's split-adjusted series times its
     factors after AS_OF (the 1196:1000 factor of 2024-04-01, the Solventum distribution, which Yahoo records as a split and which
     follows every built date); the two-for-one split of 2003-09-30 lies inside the P/E window, so the per-share facts published
     before it are halved through the fact sheet's 'splits' (on_basis of build_unp.py) and Yahoo's prices before it are already on
     the post-split basis,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

3M's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "MMM"; decided before any MMM model was
built or scored):
  - EPS: diluted EPS before the extraordinary item and the cumulative effects, each year from the latest filing that reports it, at
    the company's figure excluding special (non-recurring) items where a filing on the same basis prints it (the ACN rule), as
    reported otherwise; no year is excluded (none meets the AAPL FY2002 test or its mirror);
  - current-FY EPS: the midpoint of the latest EPS range for the year, the company's figure excluding special items where a release
    gives both (the ACN rule for a guide with and without an announced item), the reported range where it gives only that; a
    one-sided bound ('a minimum 10 percent increase', 'greater than 10 percent') gives no field (the UNH and V rule); with no range,
    the last full year's EPS stands (the rollover rule);
  - forward revenue growth: no next-quarter guide, so the fiscal-year local-currency sales growth range (method r2's fallback; 2007
    only, adjusted for the pharmaceuticals divestiture as the releases state it); with none, the latest quarter's local-currency
    sales growth as the release states it (the LLY rule: growth ex currency as each release states it); the organic volume and
    currency guides of 2009 are components of sales (the XOM production and MSFT segment rules): display only;
  - guided margin step: the fiscal-year operating margin range (2008, excluding special items), stepped from the last full year's
    operating margin excluding special items; margins 'consistent with 2008 levels' are words (no step);
  - dividend: the quarterly rate each 10-K states as raised in February, else the last.
A 10-K updated by an 8-K (the recasts of 2007-05-25, 2008-05-19 and 2009-05-13) is a history vintage of its own (the MSFT recast
rule). From 2010 (retro/README.md, "MMM 2010-2013"): the recasts of 2010-05-17, 2011-05-26 and 2013-05-16 too; a
fiscal-year sales range in dollars is read as growth on the last full year's net sales (the latest guide stating a total in numbers wins
over an earlier local-currency or dollar range); a margin point ('approximately') is a guided step, a one-sided margin bound no step; EPS
words keep the last range; a dividend declared in its own 8-K after the vintage sets the rate (the OKE rule); from CLOUD's live date the
'why' quotes every live theme's scope. From 2014 (retro/README.md, "MMM 2014-2017"): the recasts of 2014-05-15, 2016-05-17 and
2017-05-04 are vintages too; an EPS point ('approximately $7.55') is a guide at that figure; from ECOMMERCE's 2015-01-01 the 'why'
adds the vintage's reading of the 10-Ks' words for the later themes (no e-commerce or streaming words; climate change only as a
disaster affecting operations). From 2018 (retro/README.md, "MMM 2018-2021"): the recast
of 2018-05-08 is a vintage too; a withdrawn outlook ('withdrawn', the Q1 2020 release) voids every earlier field for its year, so the
last full year's EPS stands and BASE takes the latest quarter's local-currency sales; a next-quarter local-currency sales range
('q_rev_guide_lc', the Q3 2019 release) is method r2's first BASE input until that quarter's print; a Q4 release's restatement of
the year before ('prior_eps') holds from its date; from EV's 2020-01-01 and CRYPTO's 2020-10-21 the 'why' adds the vintage's reading.
From 2022 (retro/README.md, "MMM 2022-2026"): the company's adjusted figures also remove the recurring net costs for
significant litigation (and from 2023 the manufactured PFAS products' results), so EPS from FY2022 is GAAP (from continuing operations
once a filing restates it), each print is as reported ('basis') through mmm2_engine.py.tmpl (the wording copy; the price contribution
is n/r from the Q1 2022 print), EPS growth on a year-ago loss is measured on its absolute value (the CAT rule), a loss year is excluded
('eps_excluded': the latest year, then a gap; its own days leave the P/E window), an adjusted-only EPS guide gives no field ('adj_note':
the last GAAP range stands, the UNH 2016 reading), and the Solventum spin-off is the 'distributions' record (Yahoo's 1196:1000 factor of
2024-04-01 undone for the days before it, prices as traded); from GENAI's 2022-11-30 and GLP1's 2023-08-08 the 'why' adds the vintage's
reading.
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule). The kind is DURABLE:
no 3M 10-K of FY2006-FY2008 calls its business cyclical (the MU and CAT rule). No disruption theme in taxonomy_eras.json is live for
a diversified industrial in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, and any other live theme,
until an encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open; the Q1 2009 release came on a Friday
(2009-04-24), so that week is dated its release day.

Output goes to staging/retrospective/MMM until the series is added to the archive (--out archive/retrospective/MMM).

Usage
  python3 retro/build_mmm.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_mmm.py 2008-01-30
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MMM/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "MMM.json")
ENGINE = os.path.join(HERE, "templates", "mmm_engine.py.tmpl")
ENGINE2 = os.path.join(HERE, "templates", "mmm2_engine.py.tmpl")   # (MMM 2022-2026) the wording copy for prints as reported
OUT = os.path.join(ROOT, "staging", "retrospective", "MMM")
SYMBOL = "MMM"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"lc": (-7, -1, 6, 11), "eps": (-24, -7, 10, 24), "sales": (-14, -4, 6, 12), "op_margin": (-300, -110, 80, 260),
                     "price": (-3, -1, 0, 1)}
RULE_T_KEYS = {"lc": (1, False), "eps": (1, False), "sales": (1, False), "op_margin": (10, False), "price": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "lc_pct",
              "price_pct", "op_margin", "op_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "rows", "next_print",
              "note", "fy_actual", "basis"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "eps_guide", "eps_guide_note", "eps_bound", "rev_guide_lc", "rev_note",
              "op_margin_guide", "volume_guide", "fx_guide", "margin_words",
              # (MMM 2010-2013) a fiscal-year sales range in dollars, EPS words, a one-sided margin bound, a margin point's words, the
              # acquisitions' contribution, a quarter's sales in dollars and sales growth in words: text only but the first two
              "rev_guide_usd_b", "eps_words", "op_margin_bound", "op_margin_note", "acq_guide", "q_sales_note", "rev_words",
              # (MMM 2018-2021) a withdrawn outlook, the next quarter's local-currency sales range (method r2's first BASE input) and a
              # quarter's EPS range (text only)
              "withdrawn", "q_rev_guide_lc", "q_eps_note",
              # (MMM 2022-2026) an EPS guide on the company's adjusted basis only (text only: the last GAAP range stands)
              "adj_note", "rev_bound"}
FY_ACTUAL_PRIOR_KEYS = {"fy", "eps", "was", "note"}   # (MMM 2018-2021) the year before, as a Q4 release restates it
LATER_FACTORS = {"2024-04-01": 1.196}      # Yahoo's factors after 2003: the Solventum distribution (as a split)
# (MMM 2022-2026) the 2024-04-01 factor is the 'distributions' record; a later factor in Yahoo's series fails the check below until
# it is encoded


def fiscal_year_end(n):
    """3M's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "lc":
        return round(r["total_pct"] - r["translation_pct"] + 0.0, 2)
    if k == "price":
        return r["price_pct"]
    if k == "eps":
        e0, e1 = r["eps"]
        return round((e1 / e0 - 1) * 100 + 0.0, 2)
    if k == "sales":
        a0, a1 = r["net_sales_m"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    m0, m1 = r["margin_pct"]                        # operating income, percent of sales (the company's figures where printed)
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


def eps_growth(e, e0):
    """EPS growth on the year-ago quarter; (MMM 2022-2026) a year-ago loss measures it on its absolute value (the CAT rule, as 3M's
    releases state it); a year-ago $0.00 has none (n/m)."""
    if e0 > 0:
        return round((e / e0 - 1) * 100 + 0.0, 1)
    return None if e0 == 0 else round((e - e0) / abs(e0) * 100 + 0.0, 1)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    m, m0 = round(r["oi_m"] / r["rev_m"] * 100, 2), round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1),
            "lc_pct": r["lc_pct"], "price_pct": r["price_pct"], "op_margin": m, "op_margin_bp": round((m - m0) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
            "eps_pct": eps_growth(r["eps_q"], r["eps_q_prior"]), "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or (p[k] is not None and v is not None and abs(p[k] - v) < 1e-9), (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out, engine2=None):
    if engine2 is None:                               # (MMM 2022-2026) the wording copy for prints as reported
        with open(ENGINE2, encoding="utf-8") as fh:
            engine2 = fh.read()
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    later = {d: round(f, 4) for d, f in yahoo.items() if d > as_of}
    assert later == {d: f for d, f in LATER_FACTORS.items() if d > as_of}, (as_of, "Yahoo's factors after AS_OF differ from the "
                                                                                    "encoded ones", later)
    assert {d: round(f, 4) for d, f in yahoo.items() if d > "2003-12-31"} == LATER_FACTORS, (as_of, "a Yahoo factor with no encoding")
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    dists = [x for x in facts.get("distributions", []) if x["effective"] <= as_of]
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"] + dists}, \
        (as_of, "an unencoded split")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factor: the price as traded
    # (MMM 2022-2026) a distribution (the Solventum spin-off, one Solventum share for every four 3M shares) is not a split: Yahoo books it
    # as a 1196:1000 split on 2024-04-01, so from that date its factor is undone for the days before it and every price stays as traded
    # (the SO, CMCSA, SPGI, OKE and HON 'distributions' rule; the drop stays in the series); per-share facts are not restated
    for x in dists:
        assert x["published"] <= as_of and round(yahoo.get(x["effective"], 0), 4) == x["yahoo_factor"], (x["effective"], "the factor")
        assert yahoo[x["effective"]] == x["yahoo_ratio"][0] / x["yahoo_ratio"][1], (x["effective"], "Yahoo's distribution ratio")
        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:   # (MMM 2010-2013) the OKE encoding: a rate from its 8-K
        assert set(d) == {"published", "source", "quarterly", "quote", "note"}, (d["source"], "a dividend field with no encoding yet")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    window_splits = [s for s in facts["splits"] if s["effective"] > minus_years(as_of, 10) and s["effective"] <= as_of]
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the MMM builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if a["eps_normalized"] > 0:
                h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]})
            else:                                     # (MMM 2022-2026) a loss year enters as an excluded year (the NEM encoding)
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["eps_excluded"]})
            h.update(fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT and NEE encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"],
                     prev_fy_op_margin_note=a.get("op_margin_note",
                                                  f'FY{y[2:]} operating income excluding special items on net sales ({p["source"]})'),
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_lc_growth=a["lc_growth"],
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
            if "prior_eps" in a:     # (MMM 2018-2021) the year before, as the Q4 release restates it (from the release's date; UPS)
                b = a["prior_eps"]
                assert set(b) == FY_ACTUAL_PRIOR_KEYS and b["fy"] == a["fy"] - 1, (p["quarter"], "prior_eps")
                assert h["eps_normalized"][str(b["fy"])] == b["was"], (as_of, p["quarter"], "prior_eps")
                h.update(eps_normalized={**h["eps_normalized"], str(b["fy"]): b["eps"]},
                         normalization=f'{h["normalization"]}; FY{b["fy"] % 100:02d} ${b["eps"]:.2f} from {p["source"]} '
                                       f'({p["published"]}): {b["note"]}')
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_lc = (public[i - 1]["lc_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}     # (MMM 2022-2026) a loss year: out of the history
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it (the WMT rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = [g for g in guides if "withdrawn" in g]     # (MMM 2018-2021) a withdrawn outlook voids every earlier field for its year
    live_g = [g for g in guides if not wd or g["published"] > wd[-1]["published"]]
    stated = lambda k: next((g for g in reversed(live_g) if k in g), None)
    ge, gb, gr, gm = stated("eps_guide"), stated("eps_bound"), stated("rev_guide_lc"), stated("op_margin_guide")
    gv, gw = stated("volume_guide"), stated("margin_words")
    ga, gr2 = stated("adj_note"), stated("rev_bound")             # (MMM 2022-2026) adjusted-basis EPS and sales bounds: text only
    if gr2 and gr and gr["published"] > gr2["published"]:
        gr2 = None
    # (MMM 2010-2013) a fiscal-year sales range in dollars, read as growth on the last full year's net sales (the UNH, LLY and HON
    # rule); where a year has both kinds, the latest guide that states either (in 2012 the local-currency range comes later)
    gd = stated("rev_guide_usd_b")
    if gd and gr and gr["published"] >= gd["published"]:
        gd = None
    if gd:
        gr = None
    gmb, gew = stated("op_margin_bound"), stated("eps_words")
    if gmb and gm and gm["published"] >= gmb["published"]:
        gmb = None
    if gew and ge and ge["published"] > gew["published"]:
        gew = None
    gq = next((g for g in reversed(guides) if "q_sales_note" in g), None)
    if gq and gq["published"] <= latest["published"]:
        gq = None                                      # a quarter's sales update, shown until that quarter's print
    if gb and ge and gb["published"] < ge["published"]:
        gb = None                                      # a later range replaces an earlier bound
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_fig = f"${money(lo)}" if lo == hi else f"${money(lo)}-{money(hi)}"   # (MMM 2014-2017) a point: 'approximately'

        eps_label = f"{fy_e}: the {ge['doc']}'s {eps_fig} a diluted share ({ge['eps_guide_note']}), midpoint = ${money(eps_now)}"
    else:
        eps_now = eps_hist[last_fy]
        eps_fig = None
        eps_label = (f"{fy_e}: the {gb['doc']} guides '{gb['eps_bound']}', a one-sided bound (no field), so FY{last_fy % 100:02d}'s "
                     f"${money(eps_now)} stands" if gb else
                     f"{fy_e}: the {wd[0]['doc']} withdrew the year's outlook ('{wd[0]['quote']}')" +
                     (f"; the {wd[-1]['doc']}: '{wd[-1]['quote']}'" if len(wd) > 1 else "") +
                     f"; FY{last_fy % 100:02d}'s ${money(eps_now)} stands (the rollover rule)" if wd else
                     f"{fy_e}: no EPS range for the year yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands" +
                     ("".join(f" (FY{y % 100:02d} excluded: a loss)" for y in range(last_fy + 1, cur_fy)) +
                      (" (GAAP; the year's EPS guides are on the company's adjusted basis only: no field)" if any("adj_note" in g for g in
                                                                                                                 live_g) else "")
                      if cur_fy >= 2023 else ""))
    nq = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (1 if latest['q'] == 4 else 0)}"
    gnq = next((g for g in reversed(live_g) if g.get("q_rev_guide_lc", {}).get("quarter") == nq), None)
    if gnq:                                            # (MMM 2018-2021) the next quarter's local-currency sales range: method r2's
        fwd = list(gnq["q_rev_guide_lc"]["pct"])       # first BASE input, ahead of the fiscal-year range
        fwd_kind = f"{nq} local-currency sales growth guide {pct_range(*fwd)} ({gnq['doc']}; organic, the next quarter)"
        fwd_label, fwd_short, fwd_period = f"{nq} local-currency sales guide", f"{nq[:2]} LC guide", nq
        fy_rev_label = f"{nq} local-currency sales guide midpoint, applied to {h['fy_label']} net sales (no currency guide)"
    elif gd:                                           # (MMM 2010-2013) the fiscal-year sales range in dollars, as growth
        d_lo, d_hi = gd["rev_guide_usd_b"]
        fwd = [round((d_lo / last_rev - 1) * 100, 2), round((d_hi / last_rev - 1) * 100, 2)]
        fwd_kind = (f"{fy_now} sales guide ${d_lo:g}-{d_hi:g}B ({gd['doc']}), read as growth on {h['fy_label']} net sales of "
                    f"${last_rev:.3f}B (no next-quarter or local-currency guide)")
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide in dollars", f"{fy_now} sales guide", fy_now
        fy_rev_label = f"{fy_now} sales guide midpoint, in dollars"
    elif gr:                                           # the fiscal-year local-currency sales growth range (no next-quarter guide)
        fwd = list(gr["rev_guide_lc"])
        fwd_kind = f"{fy_now} local-currency sales growth guide {pct_range(*fwd)} ({gr['rev_note']}; no next-quarter guide)"
        fwd_label, fwd_short, fwd_period = f"{fy_now} local-currency sales guide", f"{fy_now} LC guide", fy_now
        fy_rev_label = f"{fy_now} local-currency sales guide midpoint, applied to {h['fy_label']} net sales (no currency guide)"
    else:                                              # none: the latest quarter's local-currency sales growth as stated (LLY)
        fwd = [latest["lc_pct"]] * 2
        fwd_kind = f"no {fy_now} sales guide in numbers: {latest['quarter']} local-currency sales growth as the release states it"
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} local-currency sales"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} LC sales", latest["quarter"]
        fy_rev_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} local-currency growth, applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    if gm:
        m_lo, m_hi = gm["op_margin_guide"]
        margin_guided, fy_margin_base = True, round((m_lo + m_hi) / 2, 3)
        m_fig = f"'{gm['op_margin_note']}'" if m_lo == m_hi else f"{m_lo:g}-{m_hi:g}%"     # (MMM 2010-2013) a point in words
        m_txt = f"operating margin {m_fig} ({gm['doc']}), a step from {h['fy_label']}'s {h['prev_fy_op_margin']:.2f}%"
    else:
        margin_guided, fy_margin_base, m_txt = False, h["prev_fy_op_margin"], None
    if guides:
        bits = ([f"EPS {eps_fig} ({ge['eps_guide_note']})"] if ge else []) + \
               ([f"EPS '{gb['eps_bound']}' (a one-sided bound: no field)"] if gb else []) + \
               ([f"local-currency sales {pct_range(*gr['rev_guide_lc'])} ({gr['rev_note']})"] if gr else
                [f"sales ${gd['rev_guide_usd_b'][0]:g}-{gd['rev_guide_usd_b'][1]:g}B ({gd['doc']}), {pct_range(*fwd)} on "
                 f"{h['fy_label']}'s ${last_rev:.3f}B"] if gd else ["no sales guide in numbers"]) + \
               ([m_txt] if m_txt else []) + \
               ([f"operating margin '{gmb['op_margin_bound']}' ({gmb['doc']}; a one-sided bound: no step)"] if gmb else []) + \
               ([f"EPS words ({gew['doc']}): {gew['eps_words']}"] if gew else []) + \
               ([gq["q_sales_note"] + f" ({gq['doc']})"] if gq else []) + \
               ([f"next-quarter local-currency sales {pct_range(*gnq['q_rev_guide_lc']['pct'])} ({gnq['doc']}; method r2's "
                 "next-quarter input, used for BASE)"] if gnq else []) + \
               ([f"{gnq['q_eps_note']}"] if gnq and "q_eps_note" in gnq else []) + \
               ([f"outlook withdrawn ({wd[-1]['doc']}: {wd[-1]['withdrawn']})"] if wd and not ge else []) + \
               ([f"organic volume {pct_range(*gv['volume_guide'])} ({gv['doc']}; a component of sales: display only)"] if gv else []) + \
               ([f"'{gw['margin_words']}' (words: no step)"] if gw and not gm else []) + \
               ([f"adjusted basis ({ga['doc']}): {ga['adj_note']}"] if ga else []) + \
               ([f"{gr2['rev_bound']} ({gr2['doc']})"] if gr2 else [])
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    guide_ids = [g["source"] for g in guides]

    # ── dividend: the quarterly rate the latest 10-K states as raised in February ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of and d["published"] > h["published"]]
    if divs:                                           # (MMM 2010-2013) a rate declared after the vintage, from its own 8-K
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
    gone = sorted({fy(d) for d in window} & set(excluded))       # (MMM 2022-2026) an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a diversified industrial on these
    # dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                        "GLP1"]), \
        (as_of, "a live theme needs its scope reading for MMM first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a diversified industrial"
    theme_summary = "no theme in the registry is live for a diversified industrial on this date; none has dated evidence"
    n_bus = {6: "Six", 5: "Five", 4: "Four", 3: "Three"}[len(h["groups"])]   # (MMM 2022-2026) three after the Solventum spin-off   # (MMM 2018-2021) four from the 2019 realignment   # (MMM 2010-2013) five business segments from the 2013 realignment
    key_tail = (f"{n_bus} businesses, more than {'half' if h['published'] >= '2024-02-07' else '60%'} of sales outside the United States and price\n"
                "  increases against raw materials; the bear needs volume to fall across most of them.")
    why = h["why"]
    if len(live) > 1:   # (MMM 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the UNH, CB and OKE wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a diversified industrial on this date (of the live themes, "
                f"{scopes}: none names a diversified industrial), so the watch list is empty; {h['cloud_note']}")
        theme_summary = "no theme in the registry is live for a diversified industrial on this date (CLOUD and OFFSHORE are scoped to IT)"
    if len(live) > 2:   # (MMM 2014-2017) from ECOMMERCE's 2015-01-01: the vintage's reading of the 10-Ks' words for the later themes
        why += f"; {h['theme_note']}"
        theme_summary = ("no theme in the registry is live for a diversified industrial on this date (" +
                         ", ".join(k for _, k, _ in live) + " are scoped to other industries)")
    keys = [k for _, k, _ in live]
    if "EV" in keys:    # (MMM 2018-2021) EV's ICE powertrains, auto parts and fuel retail, CRYPTO's payments and banks: the vintage's words
        why += f"; EV is read as out of scope: {h['ev_note']} (text only)"
    if "CRYPTO" in keys:
        why += f"; CRYPTO is out of scope: {h['crypto_note']} (text only)"
    if "GENAI" in keys:  # (MMM 2022-2026) GENAI's software, services and content, GLP1's snacks, beverages and devices: the vintage's words
        why += f"; GENAI is out of scope: {h['ai_note'] if 'ai_note' in h else 'no reading in this vintage'} (text only)"
    if "GLP1" in keys:
        why += f"; GLP1 is out of scope: {h['glp1_note'] if 'glp1_note' in h else 'no reading in this vintage'} (text only)"
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS {eps_fig} ({ge['doc']}, {ge['eps_guide_note']})" if ge else
            f"(3) The {fy_now} outlook — EPS '{gb['eps_bound']}' ({gb['doc']}): a bound, no range yet" if gb else
            f"(3) The {fy_now} outlook — withdrawn ({wd[0]['doc']}), FY{last_fy % 100:02d}'s ${money(eps_now)} stands" if wd else
            f"(3) The {fy_now} outlook — EPS on the company's adjusted basis only ({ga['doc']}): no GAAP range" if ga else
            f"(3) The {fy_now} outlook — none yet")
    cat4 = (f"(4) {nq} local-currency sales guide {pct_range(*gnq['q_rev_guide_lc']['pct'])} ({gnq['doc']}), the next quarter"
            if gnq else
            f"(4) {fy_now} local-currency sales guide {pct_range(*gr['rev_guide_lc'])} ({gr['doc']})" if gr else
            f"(4) {fy_now} sales guide ${gd['rev_guide_usd_b'][0]:g}-{gd['rev_guide_usd_b'][1]:g}B ({gd['doc']})" if gd else
            f"(4) {fy_now} organic volume guide {pct_range(*gv['volume_guide'])} ({gv['doc']}): volume, not sales" if gv else
            f"(4) A {fy_now} sales guide in numbers — withdrawn ({wd[0]['doc']})" if wd else
            f"(4) A {fy_now} sales guide in numbers — none yet")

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
           + [listing[-1]["source"]])
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}" +
                                "".join(f"; days before {x['effective']} x{x['yahoo_factor']:g} (Yahoo's factor for the {x['kind']} of "
                                        f"{x['effective']} undone: the price as traded)" for x in dists)})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "lc_pct", "price_pct", "op_margin", "op_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    split_txt = (f"; per-share figures published before the {window_splits[0]['ratio']}-for-1 split effective "
                 f"{window_splits[0]['effective']} halved ({window_splits[0]['source']})") if window_splits else ""
    price_txt = "n/r" if latest["price_pct"] is None else f"{latest['price_pct']:+.1f}%"   # (MMM 2022-2026) not printed from Q1 2022
    activity = (f"Activity: {latest['quarter']} local-currency sales {latest['lc_pct']:+.1f}%, selling prices {price_txt}, "
                f"net sales {latest['sales_pct']:+.1f}%; {latest['note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} local currency {latest['lc_pct']:+.1f}%, operating margin {latest['op_margin']:.2f}% "
                   f"({latest['op_margin_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_mmm.py from retro/facts/MMM.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); diversified industrial signals "
               "with 3M's rule-T thresholds")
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
EPS_FIRST_EXCLUDED = {R("; ".join(t for y, t in sorted(excluded.items())))}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions{" (after the split)" if window_splits else ""}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R(("Op. margin chg (as reported)" if latest.get("basis") == "as reported" else "Op. margin chg (ex special)")
                         if not margin_guided else "Guided op. margin step")}
KIND_TEXT     = {R("A diversified industrial")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_LC         = {R(prev_lc)}   # the previous print's local-currency sales growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # {"True: a guided operating margin, stepped from the last full year's" if margin_guided else "False: no operating margin guide in numbers, so no guided step; the signal uses the latest quarter's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, local currency {h['prev_fy_lc_growth']:+.1f}%; {franchise_q}")}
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
        fh.write(head + (engine2 if latest.get("basis") == "as reported" else engine))
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/MMM)")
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
