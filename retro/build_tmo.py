#!/usr/bin/env python3
"""
Build TMO retrospective models from the dated fact sheet (retro/facts/TMO.json).

Thermo Fisher Scientific Inc., NYSE: TMO (CIK 97745; Thermo Electron Corporation until the 2006-11-09 merger with Fisher Scientific
International Inc.). The MMM sibling for a life-science instruments, consumables and services company: the same frozen rules (retro
method r2), the same weekly dates and the same market statistics, with Thermo Fisher's own signals and rule-T thresholds
(retro/templates/tmo_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints and guides whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's series records no split after 1996
     (its 1993-1996 three-for-two splits precede every P/E window), and the Kadant and Viasys Healthcare spin-offs of 2001 are booked by
     Yahoo as dividends, not split factors, so its close is the close as traded; the builder asserts that no split factor lies after
     1996 and refuses any date until a new one is encoded,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Fiscal years: the Saturday nearest December 31 through 2002 (FY2000 ended 2000-12-30, FY2001 2001-12-29, FY2002 2002-12-28), the
calendar year from 2003 (the FY2006 10-K). The method r2 inputs map as follows (retro/README.md, "TMO"; decided before any TMO model was
built or scored):
  - EPS: GAAP diluted EPS from continuing operations before the extraordinary item and the cumulative effect, each year from the latest
    filing that reports it (the company's adjusted EPS also removes the recurring amortization of acquisition-related intangible
    assets: the AVGO, PFE and V rule); FY1999 is excluded as distorted (its listed $65.2M restructuring charge against $38.8M of
    income from continuing operations, the AAPL FY2002 test on the OKE FY2001 encoding) and takes the years before it, so the history
    and the P/E window start with FY2000 (2000-01-02);
  - current-FY EPS: every EPS guide is the company's adjusted EPS only ("Thermo Fisher's earnings guidance, however, is only provided
    on an adjusted basis"), so no guide gives a field and the last full year's GAAP EPS stands (the rollover rule; the LLY 2026 and BMY
    FY2024 encoding);
  - forward revenue growth: no next-quarter guide, so the fiscal-year revenue guide, as the growth the release states with it (the AXP
    rev_growth encoding; for 2007 against pro forma 2006, as stated, the PYPL reading of a guide against a pro forma base); with none,
    the latest quarter's organic growth (revenue growth less the currency and acquisition contributions the release states);
  - guided margin step: none (no margin guide in any filing of the range);
  - dividend: none ("The company has never paid cash dividends", each 10-K).
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule). The 8-K of 2009-07-09 updating the
FY2008 10-K for FSP APB No. 14-1 and FSP EITF 03-6-1 is a vintage of its own (the MSFT recast rule). The kind is DURABLE: no Thermo Fisher
10-K of FY2006-FY2008 calls its business cyclical (the MU, CAT and MMM rule). No disruption theme in taxonomy_eras.json is live for a
life-science tools company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, and any other live theme,
until an encoding is decided.

From 2010 (retro/README.md, "TMO 2010-2013"): four more 10-K vintages and the 8-Ks of 2011-07-12 and 2012-08-10 updating the FY2010
and FY2011 10-Ks for discontinued operations (each a vintage of its own, the MSFT recast rule); a print whose release states organic
growth itself (from Q2 2012) uses it as stated (raw organic_stated), and a Q4 release that states no full-year component leaves the
year's organic growth n/r; the dividend (from the FY2011 10-K's first $0.13 a quarter, then the Q4 2012 release's $0.15) is the latest
rate public on AS_OF, annualized; from CLOUD's 2012-10-30 the 'why' quotes every live theme's scope and the vintage's own cloud reading
(no Thermo Fisher 10-K names cloud computing); three segments from the FY2011 10-K (display only).

From 2014 (retro/README.md, "TMO 2014-2017"): four more 10-K vintages; Life Technologies (2014-02-03), Affymetrix, FEI and Patheon in
the figures as published; a fiscal-year revenue guide in dollars that states no growth (FY2015) is read as growth on the last full
year's revenues (rev_growth absent: the UNH, LLY and HON rule); the guides given only on the earnings call (the opening 2015, 2016 and
2017 guides) were never filed, so those weeks take the latest quarter's organic growth; from ECOMMERCE's 2015-01-01 the 'why' adds the
vintage's reading of the 10-K's words for the later themes (theme_note: ECOMMERCE, STREAMING and ENERGY_TRANSITION out of scope, the
MMM wording); four segments from the FY2014 10-K (display only); the dividend stays the Q4 2012 release's $0.15 a quarter.

From 2018 (retro/README.md, "TMO 2018-2021"): four more 10-K vintages (the FY2020 10-K reserves Item 6, so its three years come
from the statement of income); a next-quarter organic revenue growth guide in a filed 8-K (2020: Items 2.02 and 7.01; q_rev_guide) is
method r2's first BASE input until that quarter's print, ahead of the fiscal-year guide (the MMM 2018-2021 encoding), an estimate for a
quarter just ended read as its guide; a withdrawal (withdrawn) voids the year's earlier guides and is quoted (FY2020's was never filed,
so nothing is voided); a fiscal-year organic growth figure with no dollar range is rev_growth alone; the dividend rate from the Q1 10-Q
that first states each ($0.17, $0.19, $0.22, $0.26); from EV's 2020-01-01 and CRYPTO's 2020-10-21 the 'why' adds the vintage's reading
of each (ev_note, crypto_note: out of scope); the kind follows each vintage (CYCLICAL from the FY2019 10-K's new market risk factor,
"Certain of our businesses operate in industries that may experience periodic, cyclical downturns."; label only).

From 2022 (retro/README.md, "TMO 2022-2026"): five more 10-K vintages (each reserves Item 6, so its three years come from the statement
of income); PPD, The Binding Site, CorEvitas, Olink, Solventum's purification and filtration business and Clario in the figures as
published; organic growth as each release states it (its organic growth table from Q1 2022), Core organic growth display only; the
FY2023 and FY2024 guides are dollar revenue figures with no stated total growth (read as growth on the last full year) beside adjusted
EPS only, the FY2023 ones with a Core organic growth figure (core_organic, display only); the 2022, 2025 and 2026 guides were given on
the calls (unused), so the 2022 weeks keep the 8-K of 2021-09-17's FY2022 point and the 2025-2026 weeks take the latest quarter's
organic growth; from GENAI's 2022-11-30 and GLP1's 2023-08-08 the 'why' adds the vintage's reading of each (ai_note, glp1_note: out of
scope); the dividend rate from the Q1 10-Q that first states each ($0.30 to $0.47).

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2007-2009 was accepted before the open (07:32-08:14 ET).

Output goes to staging/retrospective/TMO until the series is added to the archive (--out archive/retrospective/TMO).

Usage
  python3 retro/build_tmo.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_tmo.py 2008-02-07
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/TMO/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "TMO.json")
ENGINE = os.path.join(HERE, "templates", "tmo_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "TMO")
SYMBOL = "TMO"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"organic": (-14, -5, 4, 7), "eps": (-73, -32, 9, 185), "sales": (-22, -6, 10, 44),
                     "op_margin": (-1630, -820, 0, 490), "pretax_margin": (-940, -610, -270, 1040)}
RULE_T_KEYS = {"organic": (1, False), "eps": (1, False), "sales": (1, False), "op_margin": (10, False), "pretax_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "organic_pct",
              "opm", "opm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "rows", "next_print",
              "organic_note", "note", "fy_actual"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "quote", "rev_growth", "rev_guide_usd_b", "rev_basis", "eps_adj", "adj_note",
              "adj_only_quote",
              "q_rev_guide", "withdrawn",     # (TMO 2018-2021) the next quarter's organic growth (2020), a withdrawal
              "core_organic"}                 # (TMO 2022-2026) a Core organic growth figure beside the dollar guide (display only)
LATER_FACTORS = {}       # Yahoo's split factors after 1996: none (the 2001 spin-offs are booked as dividends)


def fiscal_year_end(n):
    """Thermo Electron's fiscal year n ended on the Saturday nearest December 31 through 2002; from 2003 on December 31."""
    if n >= 2003:
        return dt.date(n, 12, 31)
    d = dt.date(n, 12, 31)
    return d + dt.timedelta(days=(5 - d.weekday() + 3) % 7 - 3)


def fiscal_year(day):
    d = dt.date.fromisoformat(day)
    if d <= fiscal_year_end(d.year - 1):          # early January in a year whose predecessor ended after December 31
        return d.year - 1
    return d.year + (1 if d > fiscal_year_end(d.year) else 0)


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "organic":
        return r["organic_pct"]
    if k == "eps":
        e0, e1 = r["eps"]
        return round((e1 / e0 - 1) * 100 + 0.0, 2)
    if k == "sales":
        a0, a1 = r["revenues_m"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    if k == "op_margin":
        (o0, o1), (a0, a1) = r["oi_m"], r["revenues_m"]
        assert r["margin_pct"] == [round(o0 / a0 * 100, 2), round(o1 / a1 * 100, 2)], (k, r)
    else:
        (o0, o1), (a0, a1) = r["pretax_k"], r["revenues_k"]
        assert r["margin_pct"] == [round(o0 / a0 * 100, 2), round(o1 / a1 * 100, 2)], (k, r)
    m0, m1 = r["margin_pct"]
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
    m, m0 = round(r["oi_m"] / r["rev_m"] * 100, 2), round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    t, t0 = round(r["pti_m"] / r["rev_m"] * 100, 2), round(r["pti_prior_m"] / r["rev_prior_m"] * 100, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1),
            "organic_pct": (r["organic_stated"] if "organic_stated" in r else
                            round(r["growth_pct"] - r["fx_pct"] - r["acq_pct"] + 0.0, 1)),
            "opm": m, "opm_bp": round((m - m0) * 100, 1), "ptm": t, "ptm_bp": round((t - t0) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
            "eps_pct": round((r["eps_q"] / r["eps_q_prior"] - 1) * 100 + 0.0, 1), "diluted_shares_m": r["dil_sh_m"]}
    for k, v in want.items():
        assert p[k] == v or abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    later = {d: round(f, 4) for d, f in yahoo.items() if d > as_of}
    assert later == {d: f for d, f in LATER_FACTORS.items() if d > as_of}, (as_of, "Yahoo's factors after AS_OF differ from the "
                                                                                    "encoded ones", later)
    assert {d: round(f, 4) for d, f in yahoo.items() if d > "1996-12-31"} == LATER_FACTORS, (as_of, "a Yahoo factor with no encoding")
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"]}, \
        (as_of, "an unencoded split")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # Yahoo's close times the later factor: the price as traded
    assert not facts.get("distributions"), "a distribution needs its encoding first"
    for v in facts["history_vintages"]:            # the fiscal calendar the filings state must match the rule above
        for y, end in v.get("fiscal_year_ends", {}).items():
            assert fiscal_year_end(int(y)).isoformat() == end, (y, end)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
        assert "eps_guide" not in g, (g["doc"], "an EPS guide on a GAAP basis needs its encoding first")
        assert "eps_adj" in g or not ({"rev_growth", "rev_guide_usd_b"} <= set(g)), (g["doc"], "a release guide without its EPS range")
        for qg in g.get("q_rev_guide", []):        # (TMO 2018-2021) a quarter's organic growth range
            assert set(qg) == {"quarter", "pct", "basis"} and qg["pct"][0] <= qg["pct"][1], (g["doc"], qg)
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:   # (TMO 2010-2013) each rate from the filing that first states it
        assert set(d) == {"published", "source", "quarterly", "annual", "quote"} and d["annual"] == round(d["quarterly"] * 4, 2), d
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the TMO builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            assert a["eps_normalized"] > 0, (as_of, p["quarter"], "a loss year needs its encoding first")
            h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]},
                     fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT, NEE and MMM encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_op_margin=a["op_margin"],
                     prev_fy_op_margin_note=f'FY{y[2:]} operating income on revenues, as reported ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_organic_growth=a["organic_growth"],
                     **({"sales_note": a["sales_note"]} if "sales_note" in a else {}),
                     prev_fy_organic_note=f'the {p["quarter"]} release: {a["organic_note"]}',
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
            old = [k for k in h["eps_normalized"] if int(k) <= a["fy"] - 10]
            if old:     # (TMO 2010-2013) the ten fiscal years to the latest one: the Q4 print's year drops the first (the HON, UPS
                        # and WM rule; no 2008-2009 date holds more than nine)
                for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
                    h[d] = {k: v for k, v in h[d].items() if int(k) > a["fy"] - 10}
                h["eps_first_excluded"] = {k: v for k, v in h.get("eps_first_excluded", {}).items()   # an excluded year's note leaves
                                           if int(k) + 1 == int(min(h["eps_normalized"]))}          # with the first year after it
                h["extended"] += f'; FY{int(old[0]) % 100:02d} leaves (the ten fiscal years to the latest one)'
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_org = (public[i - 1]["organic_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year: the latest guide that states each field (the WMT rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = [g for g in guides if "withdrawn" in g]      # (TMO 2018-2021) a withdrawal voids the year's earlier guides (the MMM rule)
    if wd:
        guides = [g for g in guides if g["published"] >= wd[-1]["published"]]
    gr = next((g for g in reversed(guides) if "rev_growth" in g or "rev_guide_usd_b" in g), None)
    stated = "as the release states it" if gr is None or "rev_growth" in gr else "as growth on the last full year"
    if gr and "rev_growth" not in gr:   # (TMO 2014-2017) a dollar range with no stated growth: growth on the last full year's revenues
        gr = {**gr, "rev_growth": [round((x / last_rev - 1) * 100 + 0.0, 1) for x in gr["rev_guide_usd_b"]],
              "rev_basis": f"{h['fy_label']}'s ${last_rev:.2f}B as reported (no growth stated: the dollar range read as growth on the "
                           f"last full year, the UNH, LLY and HON rule)"}
    ga = next((g for g in reversed(guides) if "eps_adj" in g), None)
    eps_now = eps_hist[last_fy]            # every EPS guide is adjusted only: the last full year's GAAP EPS stands (the rollover rule)
    _rng = lambda v: f"${money(v[0])}" if v[0] == v[1] else f"${money(v[0])}-{money(v[1])}"   # (TMO 2018-2021) a point
    eps_label = (f"{fy_e}: the {ga['doc']} guides adjusted EPS only ({_rng(ga['eps_adj'])}, without "
                 f"the recurring amortization of acquisition-related intangible assets): no field, so FY{last_fy % 100:02d}'s GAAP "
                 f"${money(eps_now)} stands (the rollover rule)" if ga else
                 f"{fy_e}: the {wd[-1]['doc']} withdrew the year's guidance ('{wd[-1]['withdrawn']}'); no EPS guide, "
                 f"FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands (the rollover rule)" if wd else
                 f"{fy_e}: no guide yet, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands")
    _usd = lambda g: ("" if "rev_guide_usd_b" not in g else       # (TMO 2018-2021) a point, or no dollar figure (organic growth only)
                      f"${g['rev_guide_usd_b'][0]:g}B" if g["rev_guide_usd_b"][0] == g["rev_guide_usd_b"][1] else
                      f"${g['rev_guide_usd_b'][0]:g}-{g['rev_guide_usd_b'][1]:g}B")
    nq = f"Q{latest['q'] % 4 + 1} {latest['fy'] + (1 if latest['q'] == 4 else 0)}"
    gnq = next(((g, qg) for g in reversed([g for g in facts["guides"] if g["published"] <= as_of])
                for qg in reversed(g.get("q_rev_guide", [])) if qg["quarter"] == nq), None)
    if gnq:                                            # (TMO 2018-2021) the next quarter's organic growth range in a filed 8-K: method
        g_q, qg = gnq                                  # r2's first BASE input, ahead of the fiscal-year guide (the MMM 2018-2021 rule)
        fwd = list(qg["pct"])
        fwd_kind = f"{nq} organic revenue growth guide {pct_range(*fwd)} ({g_q['doc']}; {qg['basis']}; the next quarter)"
        fwd_label, fwd_short, fwd_period = f"{nq} organic growth guide", f"{nq[:2]} organic guide", nq
        fy_rev_label = f"{nq} organic growth guide midpoint, applied to {h['fy_label']} revenues (no currency guide)"
    elif gr:                                           # the fiscal-year revenue guide, as the growth the release states with it
        fwd = list(gr["rev_growth"])
        fwd_kind = (f"{fy_now} revenue guide {_usd(gr) or 'in growth only'} ({gr['doc']}), {pct_range(*fwd)} {stated} "
                    f"(against {gr['rev_basis']}; no next-quarter guide)")
        fwd_label, fwd_short, fwd_period = f"{fy_now} revenue guide", f"{fy_now} revenue guide", fy_now
        fy_rev_label = f"{fy_now} revenue guide's {'stated' if stated.startswith('as the release') else 'derived'} growth, applied to {h['fy_label']} revenues (no currency guide)"
    else:                                              # none: the latest quarter's organic growth as the release states it
        fwd = [latest["organic_pct"]] * 2
        fwd_kind = f"no {fy_now} revenue guide: {latest['quarter']} organic growth (revenue growth less currency and acquisitions)"
        fwd_label = f"no {fy_now} revenue guide, {latest['quarter']} organic growth"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} organic", latest["quarter"]
        fy_rev_label = f"no {fy_now} revenue guide, {latest['quarter']} organic growth, applied to the year"
    fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_op_margin"]
    gc = next((g for g in reversed(guides) if "core_organic" in g), None)   # (TMO 2022-2026) display only
    if guides:
        bits = ([f"revenues {_usd(gr) or '(no dollar figure)'}, {pct_range(*gr['rev_growth'])} over "
                 f"{gr['rev_basis']}{' (the growth the release states)' if stated.startswith('as the release') else ''}"] if gr else ["no revenue guide in numbers"]) + \
               ([f"Core organic growth {pct_range(*gc['core_organic'])} ({gc['doc']}; it also leaves out COVID-19 testing revenue: "
                 f"display only)"] if gc else []) + \
               ([ga["adj_note"]] if ga else []) + ["no margin guide"] + \
               ([f"the {wd[-1]['doc']}: '{wd[-1]['withdrawn']}'"] if wd else []) + \
               ([f"the next quarter ({nq}): organic growth {pct_range(*gnq[1]['pct'])} ({gnq[0]['doc']})"] if gnq else [])
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    guide_ids = [g["source"] for g in guides]

    # ── dividend: none to the first rate; from it, the latest rate public on AS_OF, annualized (TMO 2010-2013) ──
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    if divs:
        d = divs[-1]
        dividend = d["annual"]
        dividend_note = (f"${d['quarterly']:.2f} a quarter x4, the rate the {facts['sources'][d['source']]['title']} first states "
                         f"('{d['quote']}', {d['source']})")
    else:
        dividend, dividend_note = h["dividend_annual"], h["dividend_note"]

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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a life-science tools company on these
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
        (as_of, "a live theme needs its scope reading for TMO first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers life-science tools"
    theme_summary = "no theme in the registry is live for a life-science tools company on this date; none has dated evidence"
    key_tail = ("Two segments, instruments sold on customers' capital budgets beside\n"
                "  consumables and services; the bear needs both to fall.")
    why = h["why"]
    if len(live) > 1:   # (TMO 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the MMM wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why += (f"; no disruption theme in the registry is live for a life-science tools company on this date (of the live themes, "
                f"{scopes}: none names a life-science tools company), so the watch list is empty; {h['cloud_note']}")
        theme_summary = ("no theme in the registry is live for a life-science tools company on this date (CLOUD and OFFSHORE are "
                         "scoped to IT)")
    if len(live) > 2:   # (TMO 2014-2017) from ECOMMERCE's 2015-01-01: the vintage's reading of the 10-K's words for the later themes
        why += f"; {h['theme_note']}"
        theme_summary = ("no theme in the registry is live for a life-science tools company on this date ("
                         + ", ".join(k for _, k, _ in live) + " are scoped to other industries)")
    if len(live) > 5:   # (TMO 2018-2021) from EV's 2020-01-01 and CRYPTO's 2020-10-21: the vintage's reading of each
        why += f"; {h['ev_note']}"
    if len(live) > 6:
        why += f"; {h['crypto_note']}"
    if len(live) > 7:   # (TMO 2022-2026) from GENAI's 2022-11-30 and GLP1's 2023-08-08: the vintage's reading of each
        why += f"; {h['ai_note']}"
    if len(live) > 8:
        why += f"; {h['glp1_note']}"
    if len(h["groups"]) == 4:   # (TMO 2014-2017) four segments from the FY2014 10-K
        key_tail = ("Four segments, instruments sold on customers' capital budgets beside\n"
                    "  life-science reagents, diagnostics, consumables and services; the bear needs all to fall.")
    if len(h["groups"]) == 3:   # (TMO 2010-2013) three segments from the FY2011 10-K
        key_tail = ("Three segments, instruments sold on customers' capital budgets beside\n"
                    "  diagnostics, consumables and services; the bear needs all to fall.")
    kind, pit_risk = h.get("kind", "DURABLE"), 2   # (TMO 2018-2021) the vintage's own words: CYCLICAL from the FY2019 10-K
    assert kind in ("DURABLE", "CYCLICAL") and (kind == "DURABLE" or h["published"] >= "2020-02-26"), (as_of, kind)
    cat3 = (f"(3) The {fy_now} outlook — revenues {_usd(gr) or 'as growth only'} ({gr['doc']}); EPS "
            "guided on the adjusted basis only" if gr else
            f"(3) The {fy_now} outlook — withdrawn ({wd[-1]['doc']})" if wd else f"(3) The {fy_now} outlook — none yet")
    cat4 = (f"(4) {nq} organic growth guide {pct_range(*gnq[1]['pct'])} ({gnq[0]['doc']}), the next quarter" if gnq else
            f"(4) {fy_now} revenue growth {pct_range(*gr['rev_growth'])} {'as stated' if stated.startswith('as the release') else 'derived'} ({gr['doc']}, against {gr['rev_basis']})" if gr else
            f"(4) A {fy_now} revenue guide in numbers — none yet")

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
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's close x{fx:g}: no split factor after 1996), 52-week "
                                f"range, realized vol, beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "organic_pct", "opm", "opm_bp", "ptm", "ptm_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    excl = "; ".join(f"FY{int(y) % 100:02d} {t}" for y, t in sorted(h.get("eps_first_excluded", {}).items()))
    activity = (f"Activity: {latest['quarter']} revenues {latest['sales_pct']:+.1f}%, organic {latest['organic_pct']:+.1f}% "
                f"({latest['organic_note']}); {latest['note']}")
    franchise_q = (f"{latest['quarter'].split()[0]} organic {latest['organic_pct']:+.1f}%, operating margin {latest['opm']:.2f}% "
                   f"({latest['opm_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    _org = lambda v: "n/r" if v is None else f"{v:+.1f}%"   # a Q4 release that states no full-year component (TMO 2010-2013)
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_tmo.py from retro/facts/TMO.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); life-science tools signals "
               "with Thermo Fisher's rule-T thresholds")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}, as traded (Yahoo's close x{fx:g})
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF (the history starts with FY{min(eps_hist)})
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({", ".join(h["sources"])}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {h["normalization"]}
EPS_FIRST_EXCLUDED = {R(excl)}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # revenues, USD bn
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # {h["prev_fy_op_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Op. margin chg (GAAP)" if not margin_guided else "Guided op. margin step")}
KIND_TEXT     = {R("A life-science tools company")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_ORG        = {R(prev_org)}   # the previous print's organic growth
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: no operating margin guide in numbers, so no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}% as reported ({h.get('sales_note', 'the Fisher merger in')}), organic {_org(h['prev_fy_organic_growth'])} ({h['prev_fy_organic_note']}); {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B (operating cash flow ${h['ocf_b']:.3f}B less capital spending ${h['capex_b']:.3f}B), {f'dividend ${dividend / 4:.2f} a quarter' if dividend else 'no dividend'}, {h['cash_return_text']}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/TMO)")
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
