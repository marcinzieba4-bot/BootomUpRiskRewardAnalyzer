#!/usr/bin/env python3
"""
Build BAX retrospective models from the dated fact sheet (retro/facts/BAX.json).

Baxter International Inc., NYSE: BAX (CIK 10456). The MDT sibling for a maker of plasma proteins, hospital products and dialysis supplies:
the same frozen rules (retro method r2), weekly dates and market statistics, with Baxter's own signals and rule-T thresholds
(retro/templates/bax_engine.py.tmpl). For each as-of date the builder
  1. selects only the history vintage, prints, guides and dividends whose 'published' date is <= AS_OF,
  2. computes every market statistic from daily prices truncated at AS_OF, as traded: Yahoo's series is divided by every factor after a day, and
     the factor after AS_OF is undone (retro/generators/bax/price_check.py proves the closes against prices printed in the annual reports),
  3. writes <OUT>/<AS_OF>/model.py = those facts + the frozen engine, which derives every scenario input by rule.

The fiscal year is the calendar year. The method r2 inputs map as follows (retro/README.md, "BAX"; decided before any BAX model was built or
scored):
  - EPS: diluted EPS from continuing operations at the company's figure without the one-off items each filing lists (the ACN rule, the SYK, BSX
    and MDT reading of purchased in-process research and development), each year from the latest filing that prints it on that basis; no year
    is excluded;
  - current-FY EPS: the midpoint of the year's EPS range in the latest release (every release gives one, on the basis of the history);
  - forward revenue growth: the next quarter's sales growth range excluding currency, which every release gives (method r2 as written);
  - no margin guide, so no guided step: the margin signal is the latest quarter's gross margin change;
  - segment bridge: the year's sales growth range excluding currency on the last full year's net sales;
  - signals: sales growth at constant rates, growth of EPS without special items, sales growth, the gross margin change and BioScience sales
    growth at constant rates, thresholds by rule T over fiscal 1997-2006 (check_print and rule_t re-derive every value);
  - a Q4 release's full-year actuals extend the history until the 10-K;
  - a quarter its own 10-Q reports differently from the release takes the 10-Q's figures from that filing's date (Q1 and Q3 of 2010);
  - dividend: the latest quarterly rate a filing states as declared, times four.

Added for 2014-2017 (facts by retro/generators/bax/gen_bax_2014.py; no earlier model changes):
  - from fiscal 2014 EPS is diluted EPS from continuing operations as reported, in the history and in the quarter's signal, because the company's
    figure also leaves out the amortization of intangible assets (the SYK 2014 and MDT 2015 rule); the current year takes the GAAP range where a
    release prints one that is usable (eps_guide), else the last full year's EPS stands (eps_unused says why);
  - the distribution of the biopharmaceuticals business (one Baxalta share for each share, 2015-07-01) is a 'distributions' record: Yahoo's
    1841:1000 is undone for the days before it, so every price is the price as traded (the SO, HON, ABT, COP, HPQ and EBAY rule); the history keeps
    the business until a filing gives a year without it: the 8-K of 2015-10-27 (fiscal 2014), the Q4 FY15 release and the FY2015 10-K (fiscal 2011 on);
  - fiscal 2013 (once restated) and fiscal 2016 are out of the history and the P/E window by the one-off test and its mirror ('eps_excluded');
  - BioScience growth is n/r once the business is a discontinued operation, and scores BASE (the OKE, WMB and COP rule);
  - a release after the close counts from the next trading day.

Added for 2018-2021 (facts by retro/generators/bax/gen_bax_2018.py; no earlier model changes):
  - a release that gives no sales range excluding currency for the next quarter in numbers (q_unused): the year's range in the same release, else
    the latest quarter's own growth at constant rates (the r2 fallback and the LOW 2020 rule; words are not figures);
  - the latest numeric EPS range for the year stands until a filing replaces it or says that no guidance is given (eps_unused);
  - the preliminary results of October 2019 are a print without EPS: that signal is n/r and scores BASE; its year-ago figures come from the release of
    that quarter;
  - the restated fiscal 2015 to 2018 enter with the FY2019 10-K (2020-03-17), the only filing that gives their EPS; two 8-Ks that recast a fiscal year are
    vintages of their own day (2018-08-24, 2021-04-29);
  - 'notices' are company statements that change no field, quoted in the guide line: until the next vintage, or for a deal in its latest stage.

Added for 2022-2026 (facts by retro/generators/bax/gen_bax_2022.py; no earlier model changes):
  - a GAAP EPS range that a later release of the year replaces by a guided loss, or by a range without special items and amortization only, no longer
    stands: the last full year in the history does (the LLY 2008 and CRM rule for a guided loss, the PFE 2016 rule for GAAP guidance that ends);
  - fiscal 2022 to 2025 are losses as reported and out of the history and the P/E window; fiscal 2023, restated to $0.36 a share without the kidney
    business, fails the one-off test and stays out;
  - businesses sold for cash ('sold') are no distribution and no Yahoo factor; the EPS label says so while the year that stands still holds one (not in 'anchor_without');
  - from the Q1 FY25 release growth excluding currency is the company's operational, from fiscal 2026 its organic figure ('basis_note'), the only ones
    it prints; from the Q4 FY25 release no quarter is guided, so BASE takes the year's range (the r2 fallback);
  - GENAI (live 2022-11-30) is scoped to other industries; GLP1 (2023-08-08) is in scope and on the watch list only while the latest 10-K names drugs
    that cut demand through weight loss (the PEP GLP1 rule; text only).

OFFSHORE and, from 2012-10-30, CLOUD, the live themes, are scoped to IT; ECOMMERCE, STREAMING and ENERGY_TRANSITION, live in 2015, EV and CRYPTO, live in 2020, to other industries. Kind DURABLE, risk 2: no Baxter 10-K read calls the business cyclical
(the MU, CAT and SYK rule). The builder refuses events, a change of name and any other live theme until an encoding is decided.

Weekly dates (--weekly START END): one per ISO week, the week's last trading day, except in a week with an earnings release, where it is
the first trading day after it. Output goes to staging/retrospective/BAX.

Usage
  python3 retro/build_bax.py --weekly 2008-01-01 2009-12-31      # then 2010-01-04 2013-12-31, 2014-01-06 2017-12-31, 2018-01-01 2021-12-31, 2022-01-03 2026-12-18
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/BAX/20*/ --no-index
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

FACTS = os.path.join(HERE, "facts", "BAX.json")
ENGINE = os.path.join(HERE, "templates", "bax_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "BAX")
SYMBOL = "BAX"
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"cc": (-8, 2, 11, 16), "eps": (-30, -8, 13, 20), "sales": (-2, 4, 9, 13), "gross_margin": (-680, -320, 40, 410),
                     "bio_cc": (-14, -1, 11, 22)}
RULE_T_KEYS = {"cc": (1, False), "eps": (1, False), "sales": (1, False), "gross_margin": (10, False), "bio_cc": (1, False)}
PRINT_KEYS = {"quarter", "fy", "q", "source", "published", "release_time", "release", "raw", "sales_b", "sales_pct", "cc_pct", "bio_pct",
              "bio_cc_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "diluted_shares_m", "rows", "next_print",
              "note", "fy_actual", "restated"}
GUIDE_KEYS = {"fy", "published", "source", "doc", "eps_guide", "eps_guide_note", "eps_quote", "rev_guide_cc", "rev_quote", "q_guide_cc", "q_period",
              "q_quote", "q_side_quote", "rev_side_quote", "eps_unused", "eps_guide_amort", "eps_amort_quote", "q_unused", "basis_note"}
NOTICE_KEYS = {"published", "source", "topic", "text", "quote"}
DIVIDEND_KEYS = {"published", "source", "quarterly", "quote", "note"}
LATER_FACTORS = lambda as_of: int(as_of < "2015-07-01")   # the number of factors in Yahoo's series after AS_OF, each undone below (asserted on every date)
# (BAX 2014-2017) the engine's words where a fact of the date changes them; the template itself, which every earlier model carries, is unchanged
ENGINE_GAAP = [    # the quarter's EPS as reported: the company's own figure also leaves out amortization
    ("growth of EPS without special items, sales growth,", "growth of EPS as reported, sales growth,"),
    ("# company's diluted EPS without the special items it lists, the gross margin as reported.", "# diluted EPS as reported (the thresholds: without special items), the gross margin as reported."),
    ('("EPS growth (ex special items)",', '("EPS growth, as reported",')]
ENGINE_GAP = [     # a year out of the history
    ("Baxter's history holds ten years with no year excluded\n# (retro/README.md, \"BAX\"), so every rule is measured; each line is r2's.",
     "Baxter's history has a year or two excluded\n# (retro/README.md, \"BAX\"), and every rule is still measured; each line is r2's.")]
ENGINE_GAPS = [(ENGINE_GAP[0][0], ENGINE_GAP[0][1].replace("a year or two excluded", "several years excluded"))]      # (BAX 2022-2026)
ENGINE_AFTER = [   # the biopharmaceuticals business distributed
    ('"Plasma demand and hospital volumes slow"', '"Dialysis demand and hospital volumes slow"'),
    ('"Plasma pricing and product charges"', '"Product pricing and product charges"'),
    ('"Plasma protein supply outruns demand"', '"The business distributed on 2015-07-01"')]
ENGINE_NR = [      # ... and a discontinued operation in the latest print
    ('     "The business distributed on 2015-07-01"', '     "Not reported since the business was distributed"'),
    (" and BioScience ({_now(L['bio_cc_pct'], '%')} now)", "")]

ENGINE_SOLD = [('"Dialysis demand and hospital volumes slow"', '"Hospital volumes and equipment orders slow"')]      # (BAX 2022-2026) a 10-K without the kidney business
ENGINE_NOEPS = [("EPS {_usd(L['eps_q'])} vs {_usd(L['eps_q_prior'])} \"", "EPS \"")]      # (BAX 2018-2021) preliminary results without an EPS


KIDNEY_LINE = "Dialysis"                    # (BAX 2022-2026) the business line of a 10-K that still holds the kidney business


fiscal_year = lambda day: int(day[:4])      # the fiscal year is the calendar year


def rule_t_value(k, r):
    """One annual rule-T value from its raw figures."""
    if k == "eps":
        e0, e1 = r["eps"]
        return round((e1 / e0 - 1) * 100 + 0.0, 2)
    if "stated_pct" in r:                              # growth excluding currency stated whole by the filing
        return float(r["stated_pct"])
    a0, a1 = r["net_sales_m"]
    if k == "gross_margin":
        m = [round((n - c) / n * 100, 2) for n, c in zip(r["net_sales_m"], r["cost_m"])]
        assert m == r["margin_pct"], (r, "a gross margin differs from its raw figures")
        return round((m[1] - m[0]) * 100 + 0.0, 1)
    if "intl_cc_pct" in r:                             # stated for international sales only; United States sales carry no currency effect
        return round(((r["intl_prior_m"] * (1 + r["intl_cc_pct"] / 100) + r["us_m"]) / a0 - 1) * 100, 2)
    return round(round((a1 / a0 - 1) * 100 + 0.0, 2) - r.get("fx_points", 0), 2)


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


def as_restated(p, as_of):
    """A print with the figures its own 10-Q reports differently from the release, once that 10-Q is public (the GOOG and JPM encoding)."""
    for x in [x for x in p.get("restated", []) if x["published"] <= as_of]:
        p = {**p, **{k: v for k, v in x.items() if k not in ("published", "source", "rows")}, "restated_by": p.get("restated_by", []) + [x["source"]]}
    return {k: v for k, v in p.items() if k != "restated"}


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS | {"restated_by"}, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    gm = lambda c, n: round((n - c) / n * 100, 2)
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    m, m0 = gm(r["cost_m"], r["rev_m"]), gm(r["cost_prior_m"], r["rev_prior_m"])
    # no growth rate against a year-ago $0.00 (the F rule): n/r, BASE; against a year-ago loss, over the loss's absolute value (the CAT rule)
    growth = lambda a, b: None if a is None or b is None else pct(a, b) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1) if a < 0 else None
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "cc_pct": r["cc_pct"],
            "bio_pct": pct(r["bio_prior_m"], r["bio_m"]) if r["bio_m"] is not None else None, "bio_cc_pct": r["bio_cc_pct"], "gross_margin": m, "gross_margin_bp": round((m - m0) * 100, 1),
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
    assert sum(d > as_of for d in yahoo) == LATER_FACTORS(as_of), (as_of, "Yahoo's factors after AS_OF differ from the encoded number")
    # a split record must sit on a split date of the price data (its ratio checked once effective; on_basis applies it from then),
    # and every split of the price data inside the window needs one (the NEE encoding)
    assert all(s["effective"] in yahoo for s in facts["splits"]), "a split's effective date must match the price data"
    assert all(yahoo[s["effective"]] == s["ratio"] for s in facts["splits"] if s["effective"] <= as_of), "a split's ratio must match"
    dists = [x for x in facts.get("distributions", []) if x["published"] <= as_of and x["effective"] <= as_of]
    assert {d for d in yahoo if minus_years(as_of, 10) < d <= as_of} <= {s["effective"] for s in facts["splits"]} | {x["effective"] for x in dists}, \
        (as_of, "an unencoded split or distribution")
    assert len(dists) <= 1, (as_of, "a second distribution: decide the encoding first")
    fx = retro_tool.split_factor(chart, as_of)
    px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}   # the price as traded on each day, on the AS_OF share basis
    dist = dists[-1] if dists else None
    if dist:    # a distribution is not a split: the days before it keep the price as traded, with what was distributed
        assert yahoo[dist["effective"]] == dist["yahoo_factor"], (dist["effective"], "Yahoo's distribution factor")
        px = {d: (tuple(v * dist["yahoo_factor"] for v in hlc) if d < dist["effective"] else hlc) for d, hlc in px.items()}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for g in [g for g in facts["guides"] if g["published"] <= as_of]:
        assert set(g) <= GUIDE_KEYS, (g["doc"], "a guide field with no encoding yet; decide one first", set(g) - GUIDE_KEYS)
    assert not [n for n in facts["company_names"] if n["published"] <= as_of], (as_of, "a change of name needs an encoding first")
    for d in [d for d in facts["dividends"] if d["published"] <= as_of]:
        assert set(d) <= DIVIDEND_KEYS, (d["source"], "a dividend field with no encoding yet; decide one first")
    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures
        check_print(p)
        check_print(as_restated(p, as_of))
    facts = {**facts, "prints": [as_restated(p, as_of) for p in facts["prints"]]}
    noeps = {p["quarter"] for p in facts["prints"] if p["eps_q"] is None}      # (BAX 2018-2021) the shared split step divides every EPS: 0 stands in for it
    facts = {**facts, "prints": [{**p, "eps_q": 0.0, "eps_q_prior": 0.0} if p["quarter"] in noeps else p for p in facts["prints"]]}
    facts, split_ids = on_basis(facts, as_of)
    facts = {**facts, "prints": [{**p, "eps_q": None, "eps_q_prior": None} if p["quarter"] in noeps else p for p in facts["prints"]]}
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vintages:
        sys.exit(f"{as_of}: no history vintage in the fact sheet is public yet")
    window_splits = [s for s in facts["splits"] if s["effective"] > minus_years(as_of, 10) and s["effective"] <= as_of]
    h = vintages[-1]                                   # latest annual history public on AS_OF
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h.get("eps_excluded", {})}      # a year left out was reported too
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in facts["prints"] if p["published"] <= as_of and guide_fy(p) >= first_fy]
    events = [e for e in facts["events"] if e["published"] <= as_of]
    if events:
        sys.exit(f"{as_of}: the BAX builder has no encoding for event kinds {sorted({e['kind'] for e in events})}; decide one first")
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after FY{first_fy - 1} is public yet")
    # a Q4 print's full-year actuals extend the annual history from its release until the next 10-K vintage
    h = {**h, "extended": ""}
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] > max(reported(h)):          # the 10-K vintage, once out, wins; a year before the vintage's ten stays out
            y = str(a["fy"])
            if "excluded" in a:                       # (BAX 2014-2017) the year fails the one-off test or its mirror (the SYK and ABT encoding)
                h.update(eps_excluded={**h.get("eps_excluded", {}), y: a["excluded"]})
            else:
                h.update(eps_normalized={**h["eps_normalized"], y: a["eps_normalized"]})
            h.update({k: a[k] for k in ("groups", "groups_basis", "without") if k in a})
            h.update(fy_label=a["fy_label"],                # added to the vintage's years (the ACN, CAT and NEE encoding)
                     revenue_usd_b={**h["revenue_usd_b"], y: a["revenue_usd_b"]},
                     diluted_shares_m={**h["diluted_shares_m"], y: a["diluted_shares_m"]},
                     normalization=f'{h["normalization"]}; {a["normalization_note"]}',
                     prev_fy_gross_margin=a["gross_margin"],
                     prev_fy_gross_margin_note=f'FY{y[2:]} net sales less cost of goods sold, on net sales, as reported ({p["source"]})',
                     prev_fy_pretax_margin=a["pretax_margin"], prev_fy_pretax_margin_note=a["pretax_margin_note"],
                     prev_fy_sales_growth=a["sales_growth"], prev_fy_cc_growth=a["cc_growth"],
                     prev_fy_cc_note=f'FY{y[2:]} net sales growth at constant rates, as the release prints it ({p["source"]})',
                     tax_rate=a["tax_rate"], tax_note=f'{a["tax_note"]} ({p["source"]})',
                     extended=f', FY{y[2:]} from {p["source"]} ({p["published"]})')
            for ry, rv in a.get("restates", {}).items():       # the year before on the release's new basis (the ABT, FISV and CB encoding)
                h.update(revenue_usd_b={**h["revenue_usd_b"], ry: rv["revenue_usd_b"]}, normalization=f'{h["normalization"]}; {rv["note"]}')
                if "eps_normalized" in rv:
                    h.update(eps_normalized={**h["eps_normalized"], ry: rv["eps_normalized"]})
    # the ten fiscal years to the latest one, a Q4 release's included
    first_kept = max(reported(h)) - 10
    h.update({k: {y: x for y, x in h[k].items() if int(y) > first_kept} for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m")})
    gone = sorted(int(y) for y in h.get("eps_excluded", {}) if int(y) > first_kept)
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
    held = dist if dist and not h.get("without") else None     # the distributed business still in the history, no longer in the price
    if held:                                                   # the bridge shows the business that stayed, on its own sales (display only)
        h.update(groups=[g for g in h["groups"] if g[0] == held["stays"]], groups_basis=f"{h['groups_basis']}, {held['name']} left out")
        last_rev = h["groups"][0][1]

    # ── guides for the current fiscal year, each field from the latest guide that states it (the WMT rule) ──
    guides = [g for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    stated = lambda k: next((g for g in reversed(guides) if k in g), None)
    ge, gr = stated("eps_guide"), stated("rev_guide_cc")
    gq = next((g for g in reversed(guides) if g.get("q_period", "")[3:] == fy_now and g["source"] == latest["source"]), None)
    gl = next((g for g in reversed(guides) if g["source"] == latest["source"]), None)      # what the latest release guides
    unused = next((g for g in reversed(guides) if "eps_unused" in g), None)
    if ge and unused and unused["published"] > ge["published"]:      # (BAX 2022-2026) a guided loss, or no GAAP range any more: the earlier range no longer stands
        ge = None
    unused = unused["eps_unused"] if unused and not ge else None
    assert gl and (gq or gl.get("q_unused")) and (ge or unused), \
        (as_of, "every release gives the next quarter's sales range or the reason for none, and an EPS range or the reason for none: a date without them needs an encoding")
    if ge:
        lo, hi = ge["eps_guide"]
        eps_now = round((lo + hi) / 2, 3)
        eps_fig = f"${money(lo)}-{money(hi)}"
        eps_label = f"{fy_e}: the {ge['doc']}'s {eps_fig} ({ge['eps_guide_note']}), midpoint = ${money(eps_now)}"
    else:                                              # no usable range for the year: the last full year's EPS stands (method r2, the rollover rule)
        eps_now = eps_hist[last_fy]
        kept = f"FY{last_fy % 100:02d}'s ${money(eps_now)}"
        eps_label = f"{fy_e}: {kept} stands, because {unused} ({guides[-1]['doc']})"
        for x in [x for x in facts.get("sold", []) if x["published"] <= as_of and x["name"] not in h.get("anchor_without", [])]:      # (BAX 2022-2026) sold for cash since that year
            eps_label += f"; that EPS still holds {x['name']}, sold for cash on {x['effective']}"
    if held:
        when = f"distributed on {held['effective']}" if held["completed"] <= as_of else f"whose distribution was set for {held['effective']}"
        eps_label += f"; that EPS still holds {held['name']}, {when}, which the price no longer does"
    if gq:                                             # method r2 as written: the next quarter's sales growth range excluding currency
        fwd = list(gq["q_guide_cc"])
        fwd_kind = f"{gq['q_period']} sales growth {pct_range(*fwd)} excluding currency ({gq['doc']}: '{gq['q_quote'].rstrip('.')}')"
        fwd_label, fwd_short, fwd_period = f"{gq['q_period']} sales guide excluding currency", f"{gq['q_period'][:2]} sales guide", gq["q_period"]
        fwd_words = f"{pct_range(*fwd)} for {gq['q_period']}"
    elif "rev_guide_cc" in gl:                         # (BAX 2018-2021) r2's fallback: the year's range in the same release
        fwd = list(gl["rev_guide_cc"])
        fwd_kind = f"{fy_now} sales growth {pct_range(*fwd)} excluding currency, because {gl['q_unused']} ({gl['doc']}: '{gl['q_quote'].rstrip('.')}')"
        fwd_label, fwd_short, fwd_period = f"{fy_now} sales guide excluding currency", f"{fy_now} sales guide", fy_now
        fwd_words = f"no number for the next quarter ('{gl['q_quote'].rstrip('.')}'), so the year's range is carried forward"
    else:                                              # no range in numbers at all: the latest quarter's own growth (the LOW 2020 rule)
        fwd = [latest["cc_pct"]] * 2
        fwd_kind = f"{latest['quarter']} sales growth {pct_range(*fwd)} at constant rates, because {gl['q_unused']} ({gl['doc']}: '{gl['q_quote'].rstrip('.')}')"
        fwd_label, fwd_short, fwd_period = f"{latest['quarter']} sales growth at constant rates (no guide in numbers)", f"{latest['quarter'][:2]} sales growth, no guide,", latest["quarter"]
        fwd_words = f"none for the next quarter in numbers, so {latest['quarter']}'s own {pct_range(*fwd)} is carried forward ('{gl['q_quote'].rstrip('.')}')"
    if gr and not held:
        fy_rev_label = f"midpoint of the year's guide excluding currency ({gr['doc']}), applied to {h['fy_label']} net sales"
        fy_rev_b = last_rev * (1 + sum(gr["rev_guide_cc"]) / 2 / 100)
    else:                                              # no guide for the year: the next quarter's growth stands in (display only)
        fy_rev_label = ((f"no sales guide for the year, so the {fwd_period} guide excluding currency ({gq['doc']})" if gq else
                         f"no sales guide in numbers for the year, so {fwd_period}'s growth at constant rates ({gl['doc']})") + f", applied to {h['fy_label']} net sales" +
                        (f" without {held['name']}" if held else ""))
        fy_rev_b = last_rev * (1 + sum(fwd) / 2 / 100)
    margin_guided, fy_margin_base = False, h["prev_fy_gross_margin"]       # no margin guide in numbers: no step
    year_words = f"sales growth {pct_range(*gr['rev_guide_cc'])} excluding currency for the year" if gr else "no sales range for the year"
    eps_words = f"EPS {eps_fig} ({ge['eps_guide_note']})" if ge else f"EPS: {unused}"
    amort = (ge or guides[-1]).get("eps_guide_amort")
    if amort:
        eps_words += f", the company's adjusted ${money(amort[0])}-{money(amort[1])} not used because it leaves out amortization too"
    guide_text = (f"{fy_now} guide ({', '.join(dict.fromkeys(g['doc'] for g in (ge or guides[-1], gr) if g))}): {eps_words}; {year_words} "
                  f"and {fwd_words}; no margin guide")
    basis = next((g["basis_note"] for g in (gq, gr) if g and g["source"] == gl["source"] and "basis_note" in g), None)
    if basis:                                          # (BAX 2022-2026)
        guide_text += f". The growth ranges are {basis}"
    side = [g[k].rstrip(".") for g, k in ((gr, "rev_side_quote"), (gq, "q_side_quote")) if g and k in g]
    if side:                                           # the same guide without the divested or acquired business: words only (the ACN rule)
        guide_text += f". The release adds: '{'. '.join(side)}'"
    guide_ids = [g["source"] for g in guides]
    notices = [n for n in facts.get("notices", []) if n["published"] <= as_of]      # (BAX 2018-2021) statements that change no field
    assert all(set(n) <= NOTICE_KEYS for n in notices), (as_of, "a notice field with no encoding yet; decide one first")
    for n in [n for n in notices if n["topic"] != "deal" and n["published"] > h["published"]] + [n for n in notices if n["topic"] == "deal"][-1:]:
        guide_text += f". {n['text']} ({n['source']}): '{n['quote'].rstrip('.')}'"
        guide_ids.append(n["source"])
    sep = [x for x in facts.get("separation", []) if x["published"] <= as_of]      # the separation, by its latest stage, until a 10-K restates the years
    if sep and max(rev) < 2015:
        guide_text += f". The separation ({sep[-1]['stage']}, {sep[-1]['source']}): '{sep[-1]['quote'].rstrip('.')}'"
        guide_ids.append(sep[-1]["source"])

    # ── dividend: the latest quarterly rate a filing states as declared, times four (a 10-K, or a later 10-Q or release) ──
    dividend, dividend_note = h["dividend_annual"], h["dividend_note"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    newer = bool(divs) and divs[-1]["published"] >= h["published"]
    if newer:
        dividend = round(divs[-1]["quarterly"] * 4, 4)
        dividend_note = f"${divs[-1]['quarterly']:.4f} a quarter ({divs[-1]['source']}): '{divs[-1]['quote']}'"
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
    fy = lambda d: min(fiscal_year(d), cur_fy)         # a day past the last guided year keeps that year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"]) and fy(d) not in gone]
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

    # ── era-dependent text, from facts only: OFFSHORE and, from 2012-10-30, CLOUD are scoped to IT ──
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    read = ["OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"]          # by the day each goes live
    assert [k for _, k, _ in live] == read[:len(live)], (as_of, "a live theme needs its scope reading for BAX first", live)
    stage, watch, factors, why = "none", [], [], h["why"]
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers healthcare products"
    theme_summary = "no theme in the registry is live for a healthcare products company on this date; none has dated evidence"
    if len(live) > 1 and live[-1][1] != "GLP1":        # (BAX 2010-2013) every live theme with its registered scope (the SYK, MMM and MDT wording)
        scopes = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{sc}'" for i, (_, k, sc) in enumerate(live))
        why = why.rstrip(".") + (f"; no disruption theme in the registry is live for a healthcare products company on this date (of the live themes, {scopes}: "
                                 f"none names healthcare products), so the watch list is empty; "
                                 f"{h['cloud_note'] if 'cloud_note' in h else '; '.join(h['theme_notes'][k] for _, k, _ in live[1:])}.")
        theme_summary = "no theme in the registry is live for a healthcare products company on this date (CLOUD and OFFSHORE are scoped to IT" + (
            f", {' and '.join(', '.join(k for _, k, _ in live[2:]).rsplit(', ', 1))} to other industries)" if len(live) > 2 else ")")
    if live[-1][1] == "GLP1":                          # (BAX 2022-2026) in scope for a maker of cardiology, respiratory and dialysis devices; on the watch list only while a 10-K names such drugs
        lf, _, sc = live[-1]
        rest = ", ".join(f"{k} {'is scoped to' if i == 0 else 'to'} '{x}'" for i, (_, k, x) in enumerate(live[:-1]))
        why = (h["why"].rstrip(".") + f"; of the live themes, {rest}: none names healthcare products; " + "; ".join(h["theme_notes"][k] for _, k, _ in live[1:-1]) +
               f"; GLP1 (live from {lf}) is scoped to '{sc}': read as in scope, as Baxter sells cardiology and respiratory devices{' and dialysis products' if KIDNEY_LINE in h['business_line'] else ''}; ")
        ack = h.get("glp1_acknowledged")
        if ack:
            word = "a premium to" if pe_now_pctl >= 70 else "a discount to" if pe_now_pctl <= 30 else "near the middle of"
            stage = "glp1"
            watch = [{"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                      "reason": f"The {ack['doc']}: '{ack['quote']}'. The stock trades at {close / eps_now:.1f}x {fy_e_s}, {word} its own history. Re-file as DISRUPTION_EXPOSED (GLP1) only "
                                "if dated evidence shows the market pricing fewer dialysis patients because of these drugs."}]
            why += (f"the {ack['doc']} names drugs that slow kidney disease, 'including through weight loss', as a risk to demand, without a figure, so GLP1 is on the watch list, "
                    "company-acknowledged with no market read (the PEP GLP1 rule; text only).")
            sig_name, trigger = "GLP-1: dialysis risk in the 10-K", "Weight-loss drugs cut the number of dialysis patients"
            theme_summary = "GLP1 is on the watch list (the 10-K names drugs that cut kidney disease through weight loss as a risk, without a figure); every other live theme is scoped to another industry"
        else:
            why += f"{h['glp1_note']}, so GLP1 stays off the watch list, which is empty (the PEP GLP1 rule)."
            sig_name, trigger = "GLP-1: in scope, off the list", "A company filing names lower demand because of weight-loss drugs"
            theme_summary = "GLP1 is in scope, but the 10-K names no such drug, so the watch list is empty; every other live theme is scoped to another industry"
    key_tail = ("BioScience is the largest business;\n"
                "  the bear needs its plasma and recombinant proteins and the hospital and dialysis lines to slow at once.")
    if dist:                                           # (BAX 2014-2017) the business that stayed
        key_tail = ("The bear needs its dialysis products and\n"
                    "  its hospital products (intravenous solutions, infusion pumps, nutrition, anesthetics) to slow at once.")
        if "anchor_without" in h and KIDNEY_LINE not in h["business_line"]:      # (BAX 2022-2026) the 10-K after the sale of the kidney business
            key_tail = ("The bear needs its hospital products (intravenous solutions,\n"
                        "  infusion pumps, nutrition, drugs) and its beds and monitors to slow at once.")
        elif "anchor_without" in h:
            key_tail = ("The bear needs its dialysis products, its hospital products\n"
                        "  (intravenous solutions, infusion pumps, nutrition, drugs) and its beds and monitors to slow at once.")
        assert latest["bio_cc_pct"] is not None or h.get("without"), (as_of, "BioScience n/r before the history leaves the business out")
    for a, c, on in [(a, c, on) for rules, on in ((ENGINE_GAAP, "adj_eps" in latest["raw"]), (ENGINE_GAP, 0 < len(gone) < 3), (ENGINE_GAPS, len(gone) > 2), (ENGINE_AFTER, dist),
                                                  (ENGINE_NR, dist and latest["bio_cc_pct"] is None), (ENGINE_NOEPS, latest["eps_q"] is None),
                                                  (ENGINE_SOLD, "anchor_without" in h and KIDNEY_LINE not in h["business_line"])) for a, c in rules]:
        if on:
            assert engine.count(a) == 1, (as_of, "an engine line to reword is gone", a)
            engine = engine.replace(a, c)
    kind, pit_risk = "DURABLE", 2
    cat3 = (f"(3) The {fy_now} outlook — EPS {eps_fig} ({ge['doc']}, {ge['eps_guide_note']})" if ge else
            f"(3) The {fy_now} outlook — no usable EPS range for the year; {kept} stands ({guides[-1]['doc']})")
    cat4 = (f"(4) {gq['q_period']} sales growth of {pct_range(*fwd)} excluding currency ({gq['doc']})" if gq else
            f"(4) {fy_now} sales growth of {pct_range(*fwd)} excluding currency ({gl['doc']})" if "rev_guide_cc" in gl else
            f"(4) A sales guide in numbers: the {gl['doc']} gives none excluding currency")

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
    listing = [x for x in facts["listings"] if x["published"] <= as_of and x.get("effective", x["published"]) <= as_of]
    assert listing, (as_of, "no listing in scope")
    exchange, listed = listing[-1]["exchange"], listing[-1]["symbol"]
    groups = [tuple(g) for g in h["groups"]]
    business_line, groups_basis = h["business_line"], h["groups_basis"]
    if dist and max(rev) < 2015:                       # until a 10-K describes the business that stayed
        business_line = dist["business_line"]
    ids = (list(h["sources"]) + [p["source"] for p in prints] + [public[i - 1]["source"]] + [x for p in prints for x in p.get("restated_by", [])] + guide_ids + split_ids
           + [listing[-1]["source"]] + div_ids + ([dist["source"], dist["business_source"]] if dist else []))
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} {shares_word} ({exchange}: {listed}) and S&P 500, truncated at AS_OF",
                    "url": f"https://finance.yahoo.com/quote/{SYMBOL}/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, "
                                f"beta, the {window_label} P/E distribution from {window[0]}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "cc_pct", "bio_pct", "bio_cc_pct", "gross_margin", "gross_margin_bp", "eps_q",
                   "eps_q_prior", "eps_pct")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    split_txt = f"; {h['split_note']}" if h.get("split_note") else ""
    bio_txt = (f"BioScience {latest['bio_cc_pct']:+.0f}% ({latest['bio_pct']:+.1f}% as reported)" if latest["bio_cc_pct"] is not None else
               "BioScience not reported since it was distributed")
    activity = f"Activity: {latest['quarter']} net sales {latest['cc_pct']:+.0f}% at constant rates, {bio_txt}, net sales {latest['sales_pct']:+.1f}% as reported"
    cc_txt = f"excluding currency {h['prev_fy_cc_growth']:+.1f}%" if h["prev_fy_cc_growth"] is not None else h["prev_fy_cc_note"]
    franchise_q = (f"{latest['quarter']} constant rates {latest['cc_pct']:+.0f}%, gross margin {latest['gross_margin']:.2f}% "
                   f"({latest['gross_margin_bp']:+.0f}bp)")
    LATEST = {k: latest.get(k) for k in latest_keys}
    R = repr
    head = f'''#!/usr/bin/env python3
"""
{listed} Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: {listed})  ·  {business_line}
Generated by retro/build_bax.py from retro/facts/BAX.json: the constants below are the facts public on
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
               "derived from dated facts by frozen rules (retro/README.md); healthcare product signals "
               "with Baxter's rule-T thresholds")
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
KIND_TEXT     = {R("A healthcare products company")}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_CC         = {R(prev_cc)}   # the previous print's net sales growth at constant rates
EPS_BASIS_TEXT  = {R(latest["note"])}
EPS_BASIS_SHORT = {R("without special items" if latest["note"].startswith("adjusted") else "as reported")}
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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%, {cc_txt}; {franchise_q}")}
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
    ap.add_argument("--out", default=OUT, help="output folder (default staging/retrospective/BAX)")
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
