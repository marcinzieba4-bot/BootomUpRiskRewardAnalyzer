#!/usr/bin/env python3
"""
Build SYK retrospective models from the dated fact sheet (retro/facts/SYK.json).

Stryker Corporation, NYSE: SYK (CIK 310764). The MMM sibling for a medical technology company: the same frozen rules (retro method
r2), the same weekly dates and the same market statistics, with Stryker's own signals and rule-T thresholds (retro/templates/
syk_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's series is split-adjusted and records
     no factor after 2004, so its close is the close as traded on every built date; the two-for-one splits of 2000-05-15 and
     2004-05-17 lie inside the P/E window, so the per-share facts published before each are restated through the fact sheet's
     'splits' (on_basis of build_unp.py) and Yahoo's prices before them are already on the post-split basis,
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

Stryker's fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "SYK"; decided before any SYK model
was built or scored):
  - EPS: diluted EPS before the extraordinary item, from continuing operations where the filing reports them, each year from the
    latest filing that reports it, at the company's adjusted figure excluding listed one-offs where a filing on the same basis prints
    it (the ACN rule: the Howmedica acquisition charges of 1998-1999, the purchased in-process R&D charges of 2004-2006, the 2005
    repatriation tax, the 2007 intangible asset impairment, the 2008 restructuring charges), as reported otherwise; no year is
    excluded (none meets the AAPL FY2002 test or its mirror on the company's figures);
  - current-FY EPS: the midpoint of the latest EPS guide for the year (Stryker guides a point, 'will approximate', to 2008, then
    ranges), the adjusted figure where a filing gives both (the ACN rule for a guide with and without an announced item); with none,
    the last full year's EPS stands (the rollover rule);
  - forward revenue growth: no next-quarter guide, so the fiscal-year constant-currency net sales growth range (method r2's fallback;
    the ACN rule); the fiscal-year foreign currency effect it states joins it in the segment bridge's dollar total only;
  - guided margin step: none (Stryker guides no margin), so the margin signal is the latest quarter's gross margin change;
  - dividend: the annual dividend each 10-K states (declared once a year in December), then the declared quarterly rate of the 8-K
    of 2009-12-03 times four.
A Q4 print's full-year actuals extend the history from the release until the 10-K (the rollover rule). The kind is DURABLE: no
Stryker 10-K of FY2006-FY2008 calls its business cyclical (the MU, CAT and MMM rule). No disruption theme in taxonomy_eras.json is live
for a medical technology company in 2008-2009 (OFFSHORE is scoped to IT services), so the builder refuses events, and any other live
theme, until an encoding is decided.

From 2010 (retro/README.md, "SYK 2010-2013"): four more vintages (the FY2009-FY2012 10-Ks; the company's adjusted EPS, as decided in
2008); the guides of the January preliminary-results 8-Ks (2010-2013) and the 8-K of 2010-12-10 count like the releases' (their sales
figures are no print); FY2012's 'double-digit' EPS growth, with its stated minimum, is words and a bound (no field, the last full
year's EPS stands to the Q3 2012 range); the Q3 2013 organic sales range is that year's sales guide (rev_basis, the MMM organic rule);
from Q1 2011 the releases report Reconstructive, MedSurg and Neurotechnology and Spine, so the Orthopaedic Implants signal is None (n/r,
scored at BASE: the engine is None-tolerant); each vintage's dividend is the quarterly rate its 10-K states as declared in the fourth
quarter, times four; from CLOUD's 2012-10-30 the 'why' quotes every live theme's scope (CLOUD and OFFSHORE are scoped to IT).

From 2014 (retro/README.md, "SYK 2014-2017"): the company's adjusted EPS also excludes the amortization of intangible assets from
2014, a cost that recurs, so FY2014 on enter at GAAP (the AVGO, PFE, V, SPGI and HON reading; FY2013 keeps the FY2013 10-K's adjusted
figure, the last on the one-offs basis); FY2014 ($1.34) fails the AAPL FY2002 test and is excluded ('eps_excluded': the latest year,
then a gap; its own days leave the P/E window; the NEM and MMM encoding); every EPS guide on the new adjusted basis gives no field
('eps_guide_amort', guide line only), the GAAP ranges of the expected reconciliation tables (from the Q2 2016 release) are the guides,
and the 8-K of 2015-01-13's reported FY2014 range, distorted by the same test, gives none ('eps_distorted_quote'); ECOMMERCE, STREAMING
and ENERGY_TRANSITION are read on each 10-K's words (none occurs: 'theme_words_absent'), so the watch list stays empty.

From 2018 (retro/README.md, "SYK 2018-2021"): FY2017 ($2.68, the Tax Cuts and Jobs Act charge) fails the AAPL FY2002 test and is
excluded like FY2014 ('ex-FY17'); FY2018-FY2020 are GAAP (FY2018's $9.34 with its tax benefit, which the mirror test does not meet);
from the Q3 2018 release every EPS guide is adjusted only ('eps_guide_amort': no field), so the GAAP ranges of the Q4 2017 to Q2 2018
releases and the K2M 8-K are the last EPS guides and the last full year's GAAP EPS stands from 2019; the 8-K of 2020-03-31 withdraws the
2020 guidance and the 2020 releases give none ('withdrawn': every earlier field of the year void, the MMM and UPS encoding); the 2021
organic sales ranges are stated 'from 2019' and read as growth on 2020 through FY2020's stated organic growth ('rev_stated',
'rev_base_pct'); a year-ago loss measures the quarter's EPS growth on its absolute value (the CAT rule; Q4 2018, Q2 2021); EV and
CRYPTO join the live themes, read on each 10-K's words ('theme_quotes' quotes the words that occur, none in a market sense).

From 2022 (retro/README.md, "SYK 2022-2026"): FY2021-FY2025 are GAAP (no year near the one-off tests); every EPS guide is adjusted
only ('eps_guide_amort': no field), so the last full year's GAAP EPS stands on every date; the fiscal-year organic sales ranges feed
BASE as before, the Inari stub-period sales of the Q4 2024 release a component (text only: 'acq_quote', 'acq_note'); two segments
from the Q4 2021 release (MedSurg and Neurotechnology, Orthopaedics and Spine, then Orthopaedics), so the key-trigger text names them;
GENAI and GLP1 join the live themes, read on each 10-K's words (GLP1: no Stryker 10-K names GLP-1 drugs or obesity, the PEP GLP1
rule), so the watch list stays empty.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it
is the first trading day after it. Every earnings 8-K of 2006-2009 was accepted after the 16:00 close and counts from the next trading
day; three of them (Q1, Q2 and Q3 2008, released on Thursdays) count from a Friday, which is that week's date (the SCHW 2014-2017
and AVGO rule: public before that day's open).

Output goes to staging/retrospective/SYK until the series is added to the archive (--out archive/retrospective/SYK).

Usage
  python3 retro/build_syk.py --weekly 2008-01-01 2009-12-31
  python3 retro/build_syk.py --weekly 2010-01-01 2013-12-31
  python3 retro/build_syk.py 2008-01-25
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/SYK/<AS_OF>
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

FACTS = os.path.join(HERE, "facts", "SYK.json")
ENGINE = os.path.join(HERE, "templates", "syk_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "SYK")
SYMBOL = "SYK"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"cc": (7, 11, 15, 90), "eps": (4, 13, 21, 36), "sales": (1, 8, 14, 91), "gross_margin": (-370, -150, 70, 450),
                     "ortho_cc": (3, 8, 13, 17)}
RULE_T_KEYS = {"cc": (1, False), "eps": (1, False), "sales": (1, False), "gross_margin": (10, False), "ortho_cc": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "cc_pct",
              "ortho_cc_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "rows",
              "next_print", "note", "fy_actual"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "eps_guide_note", "eps_quote", "rev_guide_cc", "rev_quote", "fx_guide",
              "fx_quote", "prelim_quote", "rev_note",
              # (SYK 2010-2013) EPS growth in words with a minimum (a bound: no field) and the organic basis of the Q3 2013 sales range
              "eps_words", "eps_words_note", "bound_quote", "rev_basis",
              # (SYK 2014-2017) an adjusted EPS range that also excludes amortization (no field), a distorted reported range (no
              # field), and a currency effect in words or a bound (no field)
              "eps_guide_amort", "eps_guide_amort_note", "eps_guide_amort_quote", "eps_distorted_quote", "eps_distorted_note",
              "fx_words_quote",
              # (SYK 2018-2021) a withdrawn year's guidance (no field; every earlier field of the year void), and an organic range
              # stated from an earlier base year with the base year's organic growth it is read through
              "withdrawn", "withdrawn_note", "withdrawn_quote", "rev_stated", "rev_base_pct", "rev_base_note",
              # (SYK 2022-2026) an acquisition's sales stated beside the organic range (a component: text only)
              "acq_quote", "acq_note"}
DIVIDEND_KEYS = {"published", "source", "quarterly", "quote", "note"}
LATER_FACTORS = {}                          # Yahoo's SYK series records no factor after 2004-05-17 (asserted on every date)


def fiscal_year_end(n):
    """Stryker's fiscal year n is the calendar year n."""
    return dt.date(n, 12, 31)


def fiscal_year(day):
    return dt.date.fromisoformat(day).year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "cc":
        return round(r["total_pct"] - r["fx_pct"] + 0.0, 2)
    if k == "ortho_cc":
        return float(r["pct"])
    if k == "eps":
        e0, e1 = r["eps"]
        return round((e1 / e0 - 1) * 100 + 0.0, 2)
    if k == "sales":
        a0, a1 = r["net_sales_m"]
        return round((a1 / a0 - 1) * 100 + 0.0, 2)
    m = [round((g + u) / n * 100, 2) for g, u, n in zip(r["gross_profit_m"], r["step_up_m"], r["net_sales_m"])]
    assert m == r["margin_pct"], (r, "a gross margin differs from its raw figures")
    m0, m1 = m                                      # gross profit before the inventory step-up, percent of net sales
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
    m, m0 = round(r["gp_m"] / r["rev_m"] * 100, 2), round(r["gp_prior_m"] / r["rev_prior_m"] * 100, 2)
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1),
            "cc_pct": r["cc_pct"], "ortho_cc_pct": r["ortho_cc_pct"], "gross_margin": m, "gross_margin_bp": round((m - m0) * 100, 1),
            "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"],
            "eps_pct": (round((r["eps_q"] / r["eps_q_prior"] - 1) * 100 + 0.0, 1) if r["eps_q_prior"] > 0 else   # (SYK 2018-2021)
                        round((r["eps_q"] - r["eps_q_prior"]) / abs(r["eps_q_prior"]) * 100 + 0.0, 1)),   # a year-ago loss: the CAT rule
            "diluted_shares_m": r["dil_sh_m"]}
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
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], "a change of company name needs its encoding first"
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:
        assert set(d) <= DIVIDEND_KEYS, (d["source"], "a dividend field with no encoding yet; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
    facts, split_ids = on_basis(facts, as_of)
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    window_splits = [s for s in facts["splits"] if s["effective"] > minus_years(as_of, 10) and s["effective"] <= as_of]
    h = vintages[-1]                                   # latest annual history public on AS_OF
    tenk = h["fy_label"].replace("FY", "FY20")   # the 10-K the vintage's words come from: a Q4 release moves fy_label on before the year's 10-K is public
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the SYK builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y = str(a["fy"])
            if "eps_excluded" in a:                   # (SYK 2014-2017) a distorted year enters as an excluded year (the MMM encoding)
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["eps_excluded"]})
            else:
                h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]})
            h.update(fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT and NEE encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_gross_margin=a["gross_margin"],
                     prev_fy_gross_margin_note=f'FY{y[2:]} gross profit on net sales, as reported ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_cc_growth=a["cc_growth"],
                     prev_fy_cc_note=f'FY{y[2:]} constant-currency net sales growth as the release states it ({p["source"]})',
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
    latest = prints[-1]
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    i = public.index(latest)
    assert i > 0, (as_of, "the fact sheet needs the print before the latest one")
    prev_cc = (public[i - 1]["cc_pct"], public[i - 1]["quarter"])
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}     # (SYK 2014-2017) a distorted year: out of the history
    cur_fy = max(reported(h)) + 1
    last_fy = max(eps_hist)        # the last full year in the history: cur_fy - 1 unless that year is excluded
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    last_rev = rev[max(rev)]

    # ── guides for the current fiscal year, each field from the latest guide that states it (the WMT rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    wd = [g for g in guides if g.get("withdrawn")]     # (SYK 2018-2021) a withdrawal voids every earlier field of the year
    if wd:
        guides = [g for g in guides if g["published"] >= wd[-1]["published"]]
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, gr, gf = stated("eps_guide"), stated("rev_guide_cc"), stated("fx_guide")
    eps_fig_of = lambda g: (f"approximately ${money(g['eps_guide'][0])}" if g["eps_guide"][0] == g["eps_guide"][1] else
                            f"${money(g['eps_guide'][0])}-{money(g['eps_guide'][1])}")
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_fig = eps_fig_of(ge)
        eps_label = (f"{fy_e}: the {ge['doc']}'s {eps_fig} a diluted share ({ge['eps_guide_note']})" +
                     (f", midpoint = ${money(eps_now)}" if lo != hi else ", a point"))
    else:
        eps_now = eps_hist[last_fy]
        eps_fig = None
        eps_label = f"{fy_e}: no EPS guide for the year yet, FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        if any("eps_guide_amort" in g for g in guides) or excluded:   # (SYK 2014-2017)
            gd = next((g for g in reversed(guides) if "eps_distorted_quote" in g), None)
            eps_label = (f"{fy_e}: no EPS guide in a field" +
                         (" (the year's guides are adjusted and also exclude the amortization of intangible assets, which recurs)"
                          if any("eps_guide_amort" in g for g in guides) else "") +
                         (f"; the {gd['doc']}'s '{gd['eps_distorted_quote']}' is {gd['eps_distorted_note']}" if gd else "") +
                         f", so FY{last_fy % 100:02d}'s ${money(eps_now)} stands" +
                         "".join(f" (FY{y % 100:02d} excluded: distorted)" for y in range(last_fy + 1, cur_fy)))
        if wd:                                         # (SYK 2018-2021)
            eps_label = (f"{fy_e}: the year's guidance withdrawn or not given ({wd[-1]['doc']}), so FY{last_fy % 100:02d}'s "
                         f"${money(eps_now)} stands")
    if gr:                                             # the fiscal-year constant-currency net sales growth range (no next-quarter guide)
        fwd = list(gr["rev_guide_cc"])
        basis = "organic" if gr.get("rev_basis") else "constant-currency"   # (SYK 2010-2013) the Q3 2013 range is organic
        fwd_kind = f"{fy_now} {basis} net sales growth guide {pct_range(*fwd)} ({gr['doc']}; no next-quarter guide)"
        if gr.get("rev_stated"):                       # (SYK 2018-2021) a range stated from an earlier base year
            fwd_kind += f"; stated {pct_range(*gr['rev_stated'])} from 2019, read through FY{cur_fy - 1}'s organic {gr['rev_base_pct']:+.1f}%"
        fwd_label, fwd_short = f"{fy_now} {basis} sales guide", f"{fy_now} {'organic' if gr.get('rev_basis') else 'cc'} guide"
        fwd_period = fy_now
        fxg = list(gf["fx_guide"]) if gf and gf["published"] >= gr["published"] else None
        fx_txt = f" + the {fy_now} currency effect {pct_range(*fxg)} ({gf['doc']})" if fxg else " (no currency guide with it)"
        fy_rev_label = f"{fy_now} {basis} sales guide midpoint{fx_txt}, applied to {h['fy_label']} net sales"
        fy_rev_b = last_rev * (1 + (sum(fwd) / 2 + (sum(fxg) / 2 if fxg else 0)) / 100)
    else:                                              # none: the latest quarter's constant-currency growth as stated (LLY)
        fwd = [latest["cc_pct"]] * 2
        fwd_kind = f"no {fy_now} sales guide in numbers: {latest['quarter']} constant-currency net sales growth as the release states it"
        fwd_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} constant-currency sales"
        fwd_short, fwd_period = f"{latest['quarter'][:2]} cc sales", latest["quarter"]
        fy_rev_label = f"no {fy_now} sales guide in numbers, {latest['quarter']} constant-currency growth, applied to the year"
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_gross_margin"]       # no margin guide: no step
    if guides:
        gw = next((g for g in reversed(guides) if "eps_words" in g), None)   # (SYK 2010-2013) words and a bound: no EPS field
        words = ([f"EPS in words, '{gw['eps_words']}' ({gw['doc']}; {gw['eps_words_note']})"]
                 if gw and (not ge or gw["published"] > ge["published"]) else [])
        ga = next((g for g in reversed(guides) if "eps_guide_amort" in g), None)   # (SYK 2014-2017) text only
        gdq = next((g for g in reversed(guides) if "eps_distorted_quote" in g), None)
        words += ([f"adjusted EPS ${money(ga['eps_guide_amort'][0])}-{money(ga['eps_guide_amort'][1])} ({ga['doc']}; {ga['eps_guide_amort_note']})"]
                  if ga else []) + ([f"reported EPS '{gdq['eps_distorted_quote']}' ({gdq['doc']}; no field)"] if gdq else [])
        words += [f"'{g['withdrawn_quote']}' ({g['doc']}; {g['withdrawn_note']})" for g in wd[-1:]]   # (SYK 2018-2021)
        bits = ([f"EPS {eps_fig} ({ge['eps_guide_note']})"] if ge else []) + words + \
               ([f"{'organic' if gr.get('rev_basis') else 'constant-currency'} net sales {pct_range(*gr['rev_guide_cc'])}" +
                 (f" ({gr['rev_basis']})" if gr.get("rev_basis") else "") +
                 (f", stated {pct_range(*gr['rev_stated'])}: {gr['rev_base_note']}" if gr.get("rev_stated") else "")]
                if gr else ["no sales guide in numbers"]) + \
               ([f"currency effect {pct_range(*gf['fx_guide'])} (bridge only)"] if gf else []) + ["no margin guide"]
        guide_text = f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in guides))}): " + "; ".join(bits)
    else:
        guide_text = f"{fy_now}: no guide yet"
    guide_ids = [g["source"] for g in guides]

    # ── dividend: the annual dividend the latest 10-K states, then a declared quarterly rate (its own 8-K) times four ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    if divs and divs[-1]["published"] >= h["published"]:
        dividend = round(divs[-1]["quarterly"] * 4, 4)
        dividend_note = f"${divs[-1]['quarterly']:.2f} a quarter declared ({divs[-1]['source']}): '{divs[-1]['quote']}'"
    div_ids = [divs[-1]["source"]] if divs and divs[-1]["published"] >= h["published"] else []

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
    gone = sorted({fy(d) for d in window} & set(excluded))       # (SYK 2014-2017) an excluded year's own days leave the window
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

    # ── era-dependent text, from facts only: no disruption theme in the registry is live for a medical technology company on
    # these dates (OFFSHORE is scoped to IT services) ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    assert [k for _, k, _ in live] in (["OFFSHORE"], ["OFFSHORE", "CLOUD"], ["OFFSHORE", "CLOUD", "ECOMMERCE"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"],
                                       # (SYK 2018-2021) EV and CRYPTO, read on each 10-K's words
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO"],
                                       # (SYK 2022-2026) GENAI and GLP1, read on each 10-K's words
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI"],
                                       ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI",
                                        "GLP1"]), \
        (as_of, "a live theme needs its scope reading for SYK first", live)
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers medical devices"
    theme_summary = "no theme in the registry is live for a medical technology company on this date; none has dated evidence"
    key_tail = ("Two segments, implants for elective and trauma procedures and equipment\n"
                "  bought from hospital capital budgets; the bear needs both to slow at once.")
    if h["groups"][0][0] in ("Reconstructive", "Orthopaedics"):   # (SYK 2010-2013) three segments from the FY2011 10-K
        key_tail = ("Three segments, implants for elective and trauma procedures, equipment bought\n"
                    "  from hospital capital budgets, and neurotechnology and spine; the bear needs all three to slow.")
    if h["groups"][0][0] == "MedSurg and Neurotechnology":        # (SYK 2022-2026) two segments from the FY2021 10-K
        key_tail = ("Two segments, MedSurg and Neurotechnology (equipment bought from hospital capital\n"
                    "  budgets, neurovascular products) and orthopaedic implants; the bear needs both to slow.")
    why = h["why"]
    if len(live) > 1:   # (SYK 2010-2013) from CLOUD's 2012-10-30: every live theme with its registered scope (the MMM and UNH wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        tw = h.get("theme_words_absent")                # (SYK 2014-2017) each live theme's words, absent from the vintage's 10-K
        note = (f"the {tenk} 10-K names none of the live themes' words (" +
                "; ".join(f"{k}: {', '.join(repr(w) for w in tw[k])}" for _, k, _ in live if k in tw) + f"; {h['theme_note']})"
                if tw else h["cloud_note"])
        tq = {k: h["theme_quotes"][k] for _, k, _ in live if k in h.get("theme_quotes", {})}   # (SYK 2018-2021)
        if tw and tq:
            note = (f"the {tenk} 10-K names none of these live themes' words (" +
                    "; ".join(f"{k}: {', '.join(repr(w) for w in tw[k])}" for _, k, _ in live if tw.get(k)) +
                    f"; {h['theme_note']}), and the others only outside the themes' sense: " +
                    "; ".join(f"{k}: {v}" for k, v in tq.items()))
        none_names = ("none names medical devices" if "GLP1" not in [k for _, k, _ in live] else   # (SYK 2022-2026)
                      "none names Stryker's products; GLP1's devices are sleep-apnea, diabetes and cardio devices, and no Stryker 10-K "
                      "names GLP-1 drugs, obesity or weight loss (the PEP GLP1 rule)")
        why = why.rstrip(".") + (f"; no disruption theme in the registry is live for a medical technology company on this date (of the live themes, "
                f"{scopes}: {none_names}), so the watch list is empty; {note}")
        theme_summary = ("no theme in the registry is live for a medical technology company on this date (CLOUD and OFFSHORE are scoped to IT)"
                         if len(live) == 2 else
                         "no theme in the registry is live for a medical technology company on this date (each live theme is scoped to "
                         "another industry)")
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS {eps_fig} ({ge['doc']}, {ge['eps_guide_note']})" if ge else
            f"(3) The {fy_now} outlook — none yet")
    cat4 = (f"(4) {fy_now} {'organic' if gr.get('rev_basis') else 'constant-currency'} sales guide {pct_range(*gr['rev_guide_cc'])} ({gr['doc']})" if gr else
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

    company = h["company"]
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x.get("effective", x["published"]) <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    groups = [tuple(g) for g in h["groups"]]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + guide_ids + split_ids
           + [listing[-1]["source"]] + div_ids)
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} common stock ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF (Yahoo's adjusted close x{fx:g}), 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "cc_pct", "ortho_cc_pct", "gross_margin", "gross_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    split_txt = ("; per-share figures published before each two-for-one split (" +
                 ", ".join(f"effective {s['effective']}, {s['source']}" for s in window_splits) +
                 ") restated to the AS_OF share basis") if window_splits else ""
    ortho_txt = (f"Orthopaedic Implants {latest['ortho_cc_pct']:+.1f}% constant currency" if latest["ortho_cc_pct"] is not None else
                 "Orthopaedic Implants n/r (three segments from Q1 2011: Reconstructive, MedSurg, Neurotechnology and Spine)" +
                 ("; Reconstructive renamed Orthopaedics in December 2014" if (latest["fy"], latest["q"]) >= (2014, 4) else ""))
    if (latest["fy"], latest["q"]) >= (2021, 4):                  # (SYK 2022-2026) two segments from the Q4 2021 release
        ortho_txt = ("Orthopaedic Implants n/r (two segments from Q4 2021: MedSurg and Neurotechnology, Orthopaedics and Spine" +
                     ("; Orthopaedics from Q4 2024)" if (latest["fy"], latest["q"]) >= (2024, 4) else ")"))
    activity = (f"Activity: {latest['quarter']} constant-currency net sales {latest['cc_pct']:+.1f}%, {ortho_txt}, "
                f"net sales {latest['sales_pct']:+.1f}% as reported")
    franchise_q = (f"{latest['quarter'].split()[0]} constant currency {latest['cc_pct']:+.1f}%, gross margin {latest['gross_margin']:.2f}% "
                   f"({latest['gross_margin_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {h["business_line"]}
Generated by retro/build_syk.py from retro/facts/SYK.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); medical technology signals "
               "with Stryker's rule-T thresholds")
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
EPS_FIRST_EXCLUDED = {R("; ".join(f"FY{y % 100:02d}: {t}" for y, t in sorted(excluded.items())))}
REVENUE_HIST  = {R({y: round(v, 6) for y, v in rev.items()})}   # net sales, USD bn (from continuing operations where the filing reports them)
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # diluted, millions{" (after the split)" if window_splits else ""}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_gross_margin"]}   # {h["prev_fy_gross_margin_note"]}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # {h["prev_fy_pretax_margin_note"]}, for the EPS check
TAX_RATE      = {h["tax_rate"]}   # {h["tax_note"]}
CONS_DIVIDEND = {dividend:.2f}   # {dividend_note}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = {R("Gross margin chg")}
KIND_TEXT     = {R("A medical technology company")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_CC         = {R(prev_cc)}   # the previous print's constant-currency net sales growth
EPS_BASIS_TEXT  = {R(latest["note"])}
EPS_BASIS_SHORT = {R("adjusted" if latest["note"].startswith("adjusted") else "as reported")}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_kind}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = {margin_guided}   # False: Stryker guides no margin, so no guided step; the signal uses the latest quarter's gross margin change
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev_b:.2f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["diluted_shares_m"] / 1000, 4)!r}   # diluted shares, bn
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, constant currency {h['prev_fy_cc_growth']:+.1f}%; {franchise_q}")}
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
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/SYK)")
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
