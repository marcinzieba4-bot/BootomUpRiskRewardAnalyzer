#!/usr/bin/env python3
"""
PM (Philip Morris International Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_pm.py --weekly 2008-01-01 2009-12-31        # 13 refused (2008-01-04 .. 2008-03-28), 92 built (2008-04-04 .. 2009-12-31)
    python3 retro/build_pm.py --weekly 2010-01-01 2013-12-31        # 209 built (2010-01-08 .. 2013-12-31), none refused
    python3 retro/build_pm.py --weekly 2014-01-01 2017-12-31        # 2014-2017 (retro/README.md, "PM 2014-2017")
    python3 retro/build_pm.py --weekly 2018-01-01 2021-12-31        # 2018-2021 (retro/README.md, "PM 2018-2021")
    python3 retro/build_pm.py --weekly 2022-01-01 2026-11-27        # 2022-2026 (retro/README.md, "PM 2022-2026")
    python3 retro/build_pm.py --gate-md                             # rewrite staging/retrospective/PM/GATE.md (every range)
    python3 retro/build_pm.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's PM gate test)
    python3 retro/build_pm.py --from-q1 --weekly START END          # sensitivity only: the Form 10's Adjusted Diluted EPS not counted (writes nothing)
    python3 retro/build_pm.py 2008-04-04                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PM/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB, TRGP and PYPL; a parent's history is never substituted: CTVA, KMI, PYPL):
  (1) price: Philip Morris International's common stock traded "regular way" on the NYSE from 2008-03-31 (the Q1 2008 release); Yahoo's
      PM series starts on 2008-03-17 with the when-issued days, which are not read (the CTVA and PYPL rule); before them PMI was a wholly
      owned subsidiary of Altria Group, Inc., and Altria's prices are never substituted;
  (2) anchor: the latest Form 10 or 10-K vintage public on the date, extended by a Q4 release's full year until the 10-K; a period counts
      as a year only if it is twelve months, and only a positive per-share figure the filing publishes as the company's own historical
      EPS can anchor a P/E. The Form 10/A No. 3 (2008-03-05) prints PMI's net earnings per share of the 150 shares Altria held (meaningless
      for the traded shares) and, beside it, its "Adjusted Diluted EPS": the same net earnings over the shares Altria used for its own
      diluted EPS, "to present our historical diluted earnings per share on a basis consistent with our anticipated capital structure
      following the Distribution" (2003-2007, $1.95 to $2.85). That figure is historical (not pro forma: the Form 10 prints its pro forma
      2007 EPS, $2.75, separately, unused), and the 10-Ks restate the same years on the shares actually distributed (the PYPL reading of
      the 10-Ks' pre-separation years), so it counts: the first weekly date that passes is 2008-04-04, the first week of regular-way
      trading (decided here; '--from-q1' is the sensitivity that counts EPS only from the Q1 2008 release's recalculation, 3 dates fewer).

The model (method r2; retro/README.md, "PM"). For each date that passes the gate:
  1. the latest vintage public on AS_OF (the Form 10, the 8-K of 2009-02-09 with the audited 2006-2008 statements, the FY2008 10-K), its
     restatements public on AS_OF (FY2007 recalculated on the distributed shares by the Q1 2008 release), the prints public on AS_OF that
     guide a year after it (the first is the Form 10's FY2007 with the 2008 outlook of the 8-K of 2008-03-11: PMI filed no earnings release
     before its Q1 2008 results), and the Q4 2008 release's year from its release until the next vintage;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, from the listing (no split or distribution: the close is the
     price as traded); the P/E window runs from 2008-03-31, up to ten years; under a year after the listing the 52-week statistics are
     those since the listing (the AVGO rule);
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/pm_engine.py.tmpl).
EPS is GAAP diluted EPS, each year from the latest filing that reports it (before 2008 the Form 10's Adjusted Diluted EPS, then the
filings' figures on the distributed shares); every year passes the one-off tests on the items the filings list; the company's only
figures excluding one-offs are its 2007 "pro-forma adjusted" EPS (pro forma: unused) and its 2008 adjusted EPS, equal to GAAP ($3.32).
Current-FY EPS is the midpoint of the latest fiscal-year EPS guide (a growth guide converted on its stated base: 2008's 12% to 14% on
the 2007 pro forma adjusted $2.78, the TMO stated-growth and UPS conversion rules); words keep the last range. No filing guides revenue
or a margin in numbers (the long-term targets are multi-year averages, display only), so BASE is the latest quarter's net revenue growth
excluding excise taxes and currency (method r2's local-currency fallback, the NKE and PEP rule) plus the net buyback, and there is no
margin step.
From 2010 (retro/README.md, "PM 2010-2013"): each Q4 release's year is extended the same afternoon by the 8-K of audited statements (a
vintage of its own), then the 10-K; EPS is GAAP diluted EPS on the two-class method from 2009 (2008 restated to $3.31); a numeric revision
of the year's range filed by 8-K after the latest print ('guides') replaces the print's range; the repurchase programs are text; CLOUD
(live 2012-10-30) is read on the 10-Ks' words ('theme_reads').
From 2014 (retro/README.md, "PM 2014-2017"): the same encodings; from FY2014 the 10-K carries Item 6 and the statements itself (no exhibit
13); ECOMMERCE, STREAMING and ENERGY_TRANSITION, live from 2015, are read on each 10-K's words like CLOUD ('theme_reads'); a forecast's
net revenue growth stated as a one-sided bound ('in excess of', 'over') is text in the guide line ('revenue_words'), no field; from Q1
2017 the shipment volume table adds heated tobacco units, and the frozen volume signal stays the cigarettes' 'Total PMI' row.
From 2018 (retro/README.md, "PM 2018-2021"): no audited-statements 8-K accompanies the Q4 releases, so each Q4 release's year extends
the vintage until the 10-K (the 2008 encoding), the history cut to the ten fiscal years to the latest one; a forecast stated as a
one-sided bound ('at least $X', 'eps_bound') or withdrawn ('withdrawn', the Q1 2020 release) gives no EPS field, so the last full year's
EPS stands (the rollover rule), and a point ('approximately $X', 'around $X') is a one-value range; the forecast's net revenue growth
assumption, where a range or a point ('rev_growth'), is method r2's BASE input as stated (excluding currency, like-for-like or organic),
replaced by a later 8-K that states one; a bound or words stays text; EV and CRYPTO are read on the 10-Ks' words like the other themes.
From 2022 (retro/README.md, "PM 2022-2026"): the 10-Ks reserve Item 6 (three statement years, the rest carried); the forecast's
adjusted operating income margin change, where a range in basis points ('margin_step_bp', 2022 and 2023), is method r2's guided margin
step on the last full year's GAAP operating margin (the HON and SPGI stated-step rule); from Q2 2023 the statements show net revenues
only, net of excise taxes ('excise_note'), and from Q1 2025 the year-ago quarter's cigarette volume is the year-ago release's own
('vol_note'); GENAI and GLP1 are read on the 10-Ks' words like the other themes.
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading
day after its 'published' date (every release was filed before the open, except Q4 2008's, during the session).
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
from build_acn import MONTHS, load_series, minus_years, weekly_dates as earnings_weeks  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "PM.json")
ENGINE = os.path.join(HERE, "templates", "pm_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PM")
SYMBOL = "PM"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-01", "2026-11-27")]
LAST_BUILT = "2026-11-27"   # the facts were read to the end of 2021: later dates need the next batch's facts first
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"volume": (1, 2, 3, 6), "gross_margin": (-250, -100, 50, 180), "revenue": (-2, 4, 10, 14),
                     "opex_gap": (23, 11, -1, -3), "op_margin": (-410, -200, 10, 180)}
RULE_T_KEYS = {"volume": (1, False), "gross_margin": (10, False), "revenue": (1, False), "opex_gap": (1, True), "op_margin": (10, False)}
DERIVED = ("sales_b", "sales_pct", "sales_xc_pct", "vol_pct", "gross_margin", "gross_margin_bp", "opex_gap_pp", "op_margin", "op_margin_bp")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "figures_source", "release", "release_time", "period_note", "raw", "xc_note",
              "shares_note", "next_print", "guide", "restated", "guide_words", "fy_actual", "vol_note", "excise_note", *DERIVED}
GUIDE_KEYS = {"fy", "eps", "eps_growth", "eps_base", "basis", "quotes", "long_term_quote", "note", "revenue_words",
              "eps_point", "eps_bound", "withdrawn", "rev_growth", "rev_quote",   # these five from PM 2018-2021
              "margin_step_bp", "margin_quote"}   # (PM 2022-2026) the forecast's adjusted operating income margin change
# the themes read for PM on these dates (every theme live by 2026-11-27; all but OFFSHORE on the 10-Ks' words)
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def q4_years(as_of, facts, v):
    """The full years the Q4 releases public on AS_OF print (the release's year), for years the vintage lacks."""
    out = {}
    have = {k for k, p in v["periods"].items() if p["months"] == 12 and p["eps_diluted"] is not None}
    for p in facts["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] <= as_of and p["published"] > v["published"] and str(a["fy"]) not in have:
            out[str(a["fy"])] = (a["eps_gaap"], a["one_off_test"], p["quarter"], p["source"], p["published"])
    return out


def gate(as_of, facts, pm, from_q1=False):
    """The reasons a date cannot be built (empty: it passes the gate). from_q1=True is the sensitivity, never the rule."""
    why = []
    lst = facts["listing"]["first_trading_day"]
    if as_of < lst:
        why.append(f"no PM close as traded: Philip Morris International's common stock began regular-way trading on the NYSE on {lst}"
                   + (" (Yahoo's when-issued days from 2008-03-17 are not read)" if as_of >= facts["series_start"] else
                      "; before it PMI was a wholly owned subsidiary of Altria Group, Inc., and Altria's prices are never substituted"))
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why + ["no Philip Morris International filing in the fact sheet is public (its Form 10's last amendment is of 2008-03-05)"]
    v = vs[-1]
    if from_q1 and v["kind"] == "Form 10" and not [r for r in facts["restatements"] if r["published"] <= as_of]:
        why.append("(sensitivity) the Form 10's Adjusted Diluted EPS not counted: no historical EPS on the distributed shares before the "
                   "Q1 2008 release")
        return why
    kept = {k: p["eps_diluted"] for k, p in v["periods"].items() if p["months"] == 12 and p["eps_diluted"] and p["eps_diluted"] > 0}
    kept.update({k: e for k, (e, *_) in q4_years(as_of, facts, v).items() if e > 0})
    if not kept:
        why.append(f"no full year of PMI's own EPS in the {v['fy_label']} ({v['source']}, {v['published']})")
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# PM: the buildability gate\n\nGenerated by `retro/build_pm.py --gate-md` (retro/README.md, \"PM\"). Each weekly date and "
                 "the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). Before the listing the "
                 "dates are each ISO week's last trading day; from it the builder's (in an earnings week, the first trading day after the "
                 "release).\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused\n")
        fh.write("```\n")


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst;
    rounded half up to whole percent (or point) and to 10 bp."""
    out = {}
    for k, (unit, lower) in keys.items():
        assert (rt[k]["unit"], rt[k]["lower_is_better"]) == (unit, lower), (k, "the fact sheet's unit or direction differs")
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
    """A print's signal values re-derived from its raw published figures."""
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    nx, npr = r["nr_m"] - r["ex_m"], r["nr_prior_m"] - r["ex_prior_m"]
    gm = lambda n, e, c: (n - e - c) / (n - e) * 100
    om = lambda o, n, e: o / (n - e) * 100
    return {"sales_b": round(nx / 1000, 4), "sales_pct": pct(npr, nx), "sales_xc_pct": pct(npr, nx - r["fx_m"]),
            "vol_pct": pct(r["vol_prior_m"], r["vol_m"]),
            "gross_margin": round(gm(r["nr_m"], r["ex_m"], r["cos_m"]), 2),
            "gross_margin_bp": round((gm(r["nr_m"], r["ex_m"], r["cos_m"]) - gm(r["nr_prior_m"], r["ex_prior_m"], r["cos_prior_m"])) * 100, 1),
            "opex_gap_pp": round(round((r["opex_m"] / r["opex_prior_m"] - 1) * 100, 2) - round((nx / npr - 1) * 100, 2), 1),
            "op_margin": round(om(r["oi_m"], r["nr_m"], r["ex_m"]), 2),
            "op_margin_bp": round((om(r["oi_m"], r["nr_m"], r["ex_m"]) - om(r["oi_prior_m"], r["nr_prior_m"], r["ex_prior_m"])) * 100, 1)}


def check_print(p):
    """Re-derive a print's signal values from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["guide"]) <= GUIDE_KEYS, (p["quarter"], sorted(set(p["guide"]) - GUIDE_KEYS), "a guide field with no encoding yet")
    g = p["guide"]
    if g.get("eps_growth"):   # a growth guide must convert on its stated base exactly
        b = g["eps_base"][1]
        assert g["eps"] == [round(b * (1 + x / 100), 4) for x in g["eps_growth"]], p["quarter"]
    if g.get("eps_bound") or g.get("withdrawn"):   # (PM 2018-2021) a one-sided bound or a withdrawal: no EPS field
        assert g["eps"] is None, p["quarter"]
    else:
        assert g["eps"] and g["eps"][0] <= g["eps"][1], (p["quarter"], "every PM guide of 2008-2017 is a numeric range")
    if g.get("rev_growth"):
        assert g["rev_growth"][0] <= g["rev_growth"][1] and not g.get("revenue_words"), p["quarter"]
    for x in [p] + p.get("restated", []):
        d = derived(x["raw"])
        for k in DERIVED:
            assert abs(x[k] - d[k]) < 1e-9, (p["quarter"], k, x[k], d[k])
    a = p.get("fy_actual")
    if a:
        for t in (a["one_off_test"], a["prior_year"]["one_off_test"]):
            ch, be, ni = t["listed_charges_m"], t["listed_benefits_m"], t["net_income_m"]
            assert t["loss"] == (t["eps_gaap"] <= 0) and t["distorted"] == ((ch > ni if ch >= be else be > ni - be) and not t["loss"])
            assert t["kept"] == (not t["loss"] and not t["distorted"]), p["quarter"]


def as_known(p, as_of):
    """The print as known on AS_OF: a revision public by then replaces its figures (the 8-K of 2008-07-31 for Q2 2008)."""
    rs = [r for r in p.get("restated", []) if r["published"] <= as_of]
    if not rs:
        return p
    r = rs[-1]
    q = dict(p, raw=r["raw"], **{k: r[k] for k in DERIVED})
    q["revised"] = r
    return q


def history(as_of, facts):
    """The latest vintage public on AS_OF, with its restatements public by then, extended by the Q4 releases' years until the next
    vintage."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    h = json.loads(json.dumps(vs[-1]))
    for v in facts["history_vintages"]:
        for t in v["one_off_tests"].values():
            assert t["kept"], (v["source"], t)   # every year of 2003-2008 passes the one-off tests
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    public = [as_known(p, as_of) for p in public]
    h["extended"] = ""
    for r in facts["restatements"]:
        if r["published"] <= as_of and r["published"] > h["published"] and str(r["fy"]) in h["eps_normalized"]:
            h["eps_normalized"][str(r["fy"])] = r["eps_diluted"]
            h["extended"] += f"; FY{r['fy'] % 100:02d} ${r['eps_diluted']:.2f} from the {r['source']} release ({r['published']}: {r['why']})"
    for y, (e, t, q, src, pub) in sorted(q4_years(as_of, facts, vs[-1]).items()):
        a = next(p["fy_actual"] for p in public if p["source"] == src)
        assert t["kept"]
        h["eps_normalized"] = {**h["eps_normalized"], y: e}
        if int(y) >= 2017:   # (PM 2018-2021) the ten fiscal years to the latest one: the vintage's oldest year leaves with the Q4 print
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                h[k] = {k_: v_ for k_, v_ in h[k].items() if int(k_) > int(y) - 10}
        h["revenue_usd_b"] = {**h["revenue_usd_b"], y: a["revenue_usd_b"]}
        h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
        py = a["prior_year"]   # the release prints the prior year on the distributed shares (revised for the closing date)
        h["eps_normalized"][str(py["fy"])] = py["eps_gaap"]
        h["revenue_usd_b"][str(py["fy"])] = round(py["revenue_m"] / 1000, 4)
        h.update(prev_fy_op_margin=a["op_margin"], check_pretax_margin=a["pretax_margin"], check_year=a["fy"], tax_rate=a["tax_rate"],
                 prev_fy_sales_growth=a["sales_growth"], fy_label=f"FY{int(y) % 100:02d}")
        h["extended"] += (f"; extended by the {q} release ({src}, {pub}): FY{int(y) % 100:02d} GAAP ${e:.2f}, FY{py['fy'] % 100:02d} "
                          f"${py['eps_gaap']:.2f} as it reprints it")
        if y == "2008":
            h["shares_note"] = ("diluted weighted shares from 2008 (the Q4 2008 release; the years before carry the shares Altria distributed, "
                                "not a count, so no net buyback until a second year)")
    assert h["eps_normalized"], (as_of, "the gate passed with no year in the EPS history")
    return h, public


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    assert as_of <= LAST_BUILT, (as_of, f"the fact sheet was read to {LAST_BUILT}: extend it before building later dates")
    listing = facts["listing"]["first_trading_day"]
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"] and not facts["distributions"], \
        "a split or distribution needs its encoding first"
    assert min(raw) == facts["series_start"]
    px = {d: v for d, v in raw.items() if d >= listing}   # no split or distribution: the close as traded; when-issued days dropped
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    assert not [e for e in facts["events"] if e["published"] <= as_of], "an event needs its encoding first"
    assert not [c for c in facts["company_names"] if c["published"] <= as_of], "a change of name needs its encoding first"
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    h, public = history(as_of, facts)
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    prints = [p for p in public if p["fy"] + (1 if p["q"] == 4 else 0) >= cur_fy]
    if not prints:
        sys.exit(f"{as_of}: no print guiding FY{cur_fy} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    if i > 0:
        prev_seg = (public[i - 1]["vol_pct"], public[i - 1]["quarter"])
    else:   # the first print (the Form 10's FY2007): its previous period is the Form 10's 2006 against 2005
        prev_seg = (facts["rule_t"]["volume"]["values"]["2006"], "FY2006 (Form 10)")
    g = latest["guide"]
    assert g["fy"] == cur_fy, (as_of, latest["quarter"], "the latest print must guide the current year")
    # a numeric revision of the year's range filed by 8-K after the latest print (PM 2010-2013) replaces the print's range
    rev8 = [x for x in facts.get("guides", []) if latest["published"] < x["published"] <= as_of and x["fy"] == cur_fy]
    g_src = rev8[-1] if rev8 else None
    if g_src:
        g = {k: g_src[k] for k in ("fy", "eps", "basis", "quotes", "eps_point", "eps_bound") if k in g_src}
    g_date = g_src["published"] if g_src else latest["published"]
    # (PM 2018-2021) the net revenue assumption: the latest print's, replaced by a later 8-K that states one; a range or a point is
    # method r2's BASE input, a bound or words is text
    rev_doc = (latest["guide"], latest["source"], latest["published"], f"{latest['quarter']} release")
    for x in rev8:
        if x.get("rev_growth") or x.get("revenue_words"):
            rev_doc = (x, x["source"], x["published"], f"8-K of {x['published']}")
    # (PM 2022-2026) the latest print's adjusted operating income margin change, a range in basis points: method r2's guided margin
    # step, its midpoint added to the last full year's GAAP operating margin (the HON and SPGI stated-step rule)
    mg = latest["guide"].get("margin_step_bp")
    fy_margin_base = round(h["prev_fy_op_margin"] + sum(mg) / 2 / 100, 4) if mg else h["prev_fy_op_margin"]
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"

    # ── current-FY EPS: the latest fiscal-year EPS guide's midpoint (a growth guide converted on its stated base); words keep the range ──
    _d = lambda v: f"${v[0]:.2f}" if v[0] == v[1] else f"${v[0]:.2f}-{v[1]:.2f}"
    _pct = lambda v: f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}%-{v[1]:g}%"
    basis = {"growth": "diluted EPS", "diluted": "diluted EPS", "adjusted": "adjusted diluted EPS", "reported": "reported diluted EPS"}[g["basis"]]
    no_field = g["eps"] is None
    if no_field:   # (PM 2018-2021) a one-sided bound or a withdrawal gives no field: the last full year's EPS stands (the rollover rule)
        eps_now = eps_hist[last_fy]
        why_nf = (f"'{g['eps_bound']}' (a one-sided bound: no field)" if g.get("eps_bound") else
                  f"withdrawn: '{latest['guide']['withdrawn']}'")
        eps_label = (f"{fy_e}: no numeric {basis} guide ("
                     + (f"8-K of {g_src['published']}, {g_src['source']}" if g_src else f"{latest['quarter']} release")
                     + f": {why_nf}), so FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands (the rollover rule)")
    else:
        eps_now = round(sum(g["eps"]) / 2, 4)
    if no_field:
        pass
    elif g.get("eps_growth"):
        eps_label = (f"{fy_e}: {basis} guide {g['eps_growth'][0]:g}-{g['eps_growth'][1]:g}% growth on the {g['eps_base'][0]} "
                     f"${g['eps_base'][1]:.2f} ({latest['quarter']} outlook, 8-K of 2008-03-11), ${g['eps'][0]:.2f}-{g['eps'][1]:.2f}, "
                     f"midpoint ${money(eps_now)}")
    else:
        eps_label = (f"{fy_e}: {basis} guide {_d(g['eps'])} ("
                     + (f"8-K of {g_src['published']}, {g_src['source']}" if g_src else f"{latest['quarter']} release")
                     + (f"), a point" if g.get("eps_point") else f"), midpoint ${money(eps_now)}"))
    words = [w for w in latest.get("guide_words", []) + facts["guide_words"]
             if g_date < w["published"] <= as_of and w.get("fy", cur_fy) == cur_fy]
    xc = latest["sales_xc_pct"]
    fwd = [xc, xc]
    per = "FY2007" if latest["quarter"] == "FY2007" else latest["quarter"]
    rg = rev_doc[0]
    if rg.get("rev_growth"):   # (PM 2018-2021) the fiscal-year net revenue growth guide, as stated (excluding currency, like-for-like or organic)
        fwd = list(rg["rev_growth"])
        fwd_label, fwd_short, fwd_period = (f"{fy_now} net revenue growth guide ({rev_doc[3]}, {rev_doc[1]}: '{rg['rev_quote']}')",
                                            "FY guide", fy_now)
        fwd_comment = "the fiscal-year net revenue growth guide as stated (method r2's BASE input)"
    else:
        fwd_label, fwd_short, fwd_period = (f"{per} net revenue growth excluding excise taxes and currency ({latest['xc_note']})",
                                            f"{per[:2] if per != 'FY2007' else 'FY07'} growth (excl. FX)",
                                            latest["next_print"].split(" results")[0])
        fwd_comment = ("no revenue guide in numbers: the latest period's net revenue growth excluding excise taxes and currency (method "
                       "r2's local-currency fallback)")
    guide_text = (f"{fy_now} outlook ({latest['quarter'] if latest['quarter'] != 'FY2007' else 'the 8-K of 2008-03-11'}"
                  + (f"; revised by the 8-K of {g_src['published']} ({g_src['source']}): '{g_src['quotes'][0]}'" if g_src else "")
                  + f"): {basis} "
                  + (f"{g['eps_growth'][0]:g}-{g['eps_growth'][1]:g}% on the {g['eps_base'][0]} ${g['eps_base'][1]:.2f}" if g.get("eps_growth")
                     else f"none in numbers ({why_nf})" if no_field else _d(g["eps"]))
                  + (f" ({g['note']})" if g.get("note") else "")
                  + ("; no revenue or margin guide in numbers (the long-term targets are multi-year averages, display only)"
                     + (f"; '{rg['revenue_words']}' (a one-sided bound: words, no field)" if rg.get("revenue_words") else "")
                     if as_of < "2018-01-01" else
                     (f"; net revenue growth {_pct(rg['rev_growth'])} ({rev_doc[3]}: '{rg['rev_quote']}')" if rg.get("rev_growth") else
                      f"; net revenue: '{rg['revenue_words']}' ({rev_doc[3]}; a one-sided bound or words: no field)" if rg.get("revenue_words")
                      else "; no net revenue guide in numbers")
                     + (f"; adjusted operating income margin change {mg[0]:+g} to {mg[1]:+g} bp ({latest['quarter']} release: "
                        f"'{latest['guide']['margin_quote']}'; the guided step, its midpoint on FY{h['check_year'] % 100:02d}'s GAAP operating "
                        f"margin of {h['prev_fy_op_margin']:.2f}%)" if mg else "; no margin guide in numbers"))
                  + "".join(f"; {w['published']} ({w['source']}): '{w['quote']}' ("
                            + (w["note"] if w.get("note") else "words: the range stands" if not no_field else "words: no field") + ")"
                            for w in words))

    # ── market statistics, prices truncated at AS_OF, from the listing (the listing rule) ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    since = minus_years(as_of, 1) < listing
    yr = [d for d in days if d > minus_years(as_of, 1)]
    vol_span = "since the listing" if since else "52-week"
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)          # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10)]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert window[0] >= listing and all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day") + "".join(
        f" ex-FY{y % 100:02d}" for y in gone)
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

    # ── durability and themes, from the vintage's own words ──
    why = (f"{h['fy_label'] if h['kind'] != 'Form 10' else 'Form 10'} filing ({h['source']}): '{h['business_quote']}' "
           f"'{h['challenge_quote']}' Risk factors: '{h['competition_quote']}' '{h['regulation_quote']}' "
           "The kind is DURABLE: no PMI filing calls the business cyclical")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the PM filings were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += (f"; of the live disruption themes, {scopes}: none names a tobacco business, and no theme in the registry covers smoking "
            "restrictions, excise taxes or the regulation the risk factors name, so the watch list is empty")
    reads = [r for r in facts.get("theme_reads", []) if r["published"] <= as_of and r["theme"] in live_k]
    for k in sorted({r["theme"] for r in reads}):
        r = [x for x in reads if x["theme"] == k][-1]
        why += f"; {k} read on the filings ({r['source']}, {r['published']}): {r['reading']}"
    assert all(k == "OFFSHORE" or any(r["theme"] == k for r in reads) for k in live_k), (as_of, "a live theme with no reading")
    watch, factors, stage = [], [], "none"
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers an international tobacco company"
    theme_summary = "no theme in the registry is live for an international tobacco company on this date; none has dated evidence"
    key_tail = ("Regulation and excise taxes are the company's own named risks; the bear needs\n"
                "  volume and pricing to give way together, not one quarter's currency.")
    cat3 = (f"(3) The {fy_now} outlook — {basis} "
            + (f"{g['eps_growth'][0]:g}-{g['eps_growth'][1]:g}% growth on the {g['eps_base'][0]} ${g['eps_base'][1]:.2f}" if g.get("eps_growth")
               else ("none in numbers" if no_field else _d(g["eps"]))) + " (currency moves it most)")
    cat4 = f"(4) Free cash flow — {h['fcf_label']} ${h['fcf_b']:.2f}B: operating cash flow less capital expenditures"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{fwd_period} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    nd = max((x for x in facts["no_dividend"] if x["published"] <= as_of), key=lambda x: x["published"])
    div = divs[-1] if divs else None
    if div:   # the latest declared quarterly rate, annualized (method r2's dividend rule)
        div_line = (f"CONS_DIVIDEND = {div['annual']:.2f}   # ${div['quarterly']:.2f} a quarter: '{div['quote']}' ({div['source']}, "
                    f"{div['published']}; {div['note']})")
        progs = [x for x in facts.get("buyback_programs", []) if x["published"] <= as_of]
        capital_return = (f"a dividend of ${div['annual']:.2f} a year (${div['quarterly']:.2f} a quarter) and "
                          + (f"{progs[-1]['text']} ({progs[-1]['source']}, {progs[-1]['published']})" if progs else
                             "the $13.0 billion two-year share repurchase program begun in May 2008"))
    else:
        div_line = f"CONS_DIVIDEND = 0.00   # no dividend declared yet: '{nd['quote']}' ({nd['source']}, {nd['published']}; {nd['note']})"
        capital_return = "no dividend declared yet (an initial rate of $0.46 a quarter announced as an intention) and a $13.0 billion two-year share repurchase program to begin in May 2008"
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    buy_txt = ("net share change in BASE" if len(shares) > 1 else
               "one PMI share count (FY2008): no net buyback yet" if shares else "no PMI share count yet: no net buyback")
    balance_tail = (f", dividend ${div['annual']:.2f} a year; {buy_txt}" if div else f", no dividend declared yet; {buy_txt}")
    vint_src = h["source"]
    rest_src = [r["source"] for r in facts["restatements"] if h["published"] < r["published"] <= as_of]
    ids = [vint_src] + rest_src + [x for p in prints for x in [p["source"]] + ([p["figures_source"]] if p.get("figures_source") else [])
                                   + ([p["revised"]["source"]] if p.get("revised") else [])] + [w["source"] for w in words]
    ids += [g_src["source"]] if g_src else []
    ids += [rev_doc[1]]
    ids += [x["source"] for x in facts.get("buyback_programs", []) if x["published"] <= as_of][-1:] if div else []
    ids += [r["source"] for r in facts.get("theme_reads", []) if r["published"] <= as_of and r["theme"] in live_k][-1:]
    if i > 0:
        ids += [public[i - 1]["source"]] + ([public[i - 1]["figures_source"]] if public[i - 1].get("figures_source") else [])
    ids += [facts["listing"]["source"] if facts["listing"]["published"] <= as_of else "PM1", div["source"] if div else nd["source"]]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Philip Morris International Inc. common stock (NYSE: PM) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/PM/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the {vol_span} range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({listing}; the when-issued days before it not read)"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", *DERIVED)
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    r_ = latest["raw"]
    activity = (f"Activity: cigarette shipment volume {r_['vol_m']:,.0f} vs {r_['vol_prior_m']:,.0f} million units"
                + (f" ({latest['vol_note']})" if latest.get("vol_note") else "")
                + (f"; net revenues ${r_['nr_m']:,.0f}M ({latest['excise_note']})" if latest.get("excise_note") else
                   f"; net revenues ${r_['nr_m']:,.0f}M less excise taxes ${r_['ex_m']:,.0f}M")
                + f"; currency {'+' if r_['fx_m'] >= 0 else '-'}${abs(r_['fx_m']):,.0f}M "
                "on net revenues excluding excise taxes; EPS GAAP, diluted"
                + (f"; cigarettes and heated tobacco units together {r_['vol_cig_htu_m']:,.0f} vs {r_['vol_cig_htu_prior_m']:,.0f} million "
                   "units (display: the volume signal is the cigarettes' row)" if r_.get("vol_cig_htu_m") else "")
                + ("; the figures as revised by the 8-K of 2008-07-31 (the RBH settlement charge)" if latest.get("revised") else ""))
    last_rev_y = max(rev)
    if rg.get("rev_growth"):
        _m = sum(rg["rev_growth"]) / 2
        fy_rev = rev[last_rev_y] * (1 + _m / 100)
        fy_rev_label = f"the {fy_now} net revenue growth guide's midpoint ({_m:+.2f}%) on FY{last_rev_y % 100:02d} (display)"
    else:
        fy_rev = rev[last_rev_y] * (1 + xc / 100)
        fy_rev_label = (f"no {fy_now} revenue guide in numbers: the {per} growth excluding currency ({xc:+.1f}%) on "
                        f"FY{last_rev_y % 100:02d} (display)")
    sh_now = r_["dil_sh_m"]
    if sh_now is None:   # the Q1 2009 release prints no share count: the previous print's diluted count, carried (display only)
        sh_now = next(p["raw"]["dil_sh_m"] for p in reversed(public[:i]) if p["raw"]["dil_sh_m"])
    franchise_q = f"{per.split()[0]} cigarette volume {latest['vol_pct']:+.1f}%, revenues {xc:+.1f}% excluding currency"
    R = repr
    norm_note = h["normalization"] + (h["extended"] if h["extended"] else "")
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year excluded"
    head = f'''#!/usr/bin/env python3
"""
PM Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: PM)  ·  International tobacco (cigarettes and other tobacco products outside the United States)
Generated by retro/build_pm.py from retro/facts/PM.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "PM"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); international tobacco signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day, from the listing) ──
LISTING_DATE    = "{listing}"   # first regular-way trading day (NYSE)
CURRENT_PRICE   = {close:.2f}   # USD, NYSE close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days)
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_SPAN_LABEL  = {R(vol_span)}
VOL_RETURNS     = {len(ra)}   # daily returns over that span
VOL_ANNUAL_PCT  = {vol:.3f}   # realized, daily log returns
VOL_BETA        = {beta:.2f}    # beta vs S&P 500 over the same days
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the span, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({vint_src}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in sorted(eps_hist.items())})}   # {norm_note}
EPS_EXCLUDED  = {R(sorted(excluded))}   # {excl_note}
REVENUE_HIST  = {R({y: v for y, v in sorted(rev.items())})}   # net revenues excluding excise taxes, USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 1) for y, v in sorted(shares.items())})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"] if h["kind"] != "Form 10" else "FY07")}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # GAAP operating margin on net revenues excluding excise taxes, FY{h["check_year"] % 100:02d}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s pre-tax margin (earnings before income taxes on net revenues excluding excise taxes)
TAX_RATE      = {h["tax_rate"]}   # FY{h["check_year"] % 100:02d}'s provision for income taxes on earnings before income taxes
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "An international tobacco company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
{"MARGIN_GUIDED   = True    # the forecast's adjusted operating income margin change: method r2's guided step (its midpoint)" if mg else
  "MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest period's change"}
FY_MARGIN_BASE  = {fy_margin_base}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(sh_now / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]}{"; " + latest["shares_note"] if latest.get("shares_note") else ""})
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label'] if h['kind'] != 'Form 10' else 'FY07'} net revenues excl. excise {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B" + balance_tail)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = "{capital_return}"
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
    ap.add_argument("--check", nargs=2, metavar=("START", "END"), help="report which weekly dates pass the gate")
    ap.add_argument("--json", action="store_true", help="with --check: print the passing dates as a JSON list only")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: the gate's result on every weekly date of each range")
    ap.add_argument("--from-q1", action="store_true", help="sensitivity: the Form 10's Adjusted Diluted EPS not counted (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    pm, spx = trading_days("PM"), trading_days("^GSPC")
    assert min(pm) == facts["series_start"], (min(pm), "Yahoo's PM series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in pm.items() if k <= d}, a.from_q1)
    lst = facts["listing"]["first_trading_day"]
    # before the listing: the gate's own weekly dates (no PM model can exist there); from it the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, "2008-03-30"), spx) if r0 < lst else [])
                         + (earnings_weeks(max(r0, "2008-03-31"), r1, sorted(spx), facts["prints"]) if r1 >= lst else []))
    if a.gate_md:
        assert not a.from_q1, "GATE.md is the rule's result, never the sensitivity's"
        secs = [[(d, g(d)) for d in wk(r0, r1)] for r0, r1 in GATE_RANGES]
        os.makedirs(a.out, exist_ok=True)
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: {sum(len(x) for x in secs)} dates, {sum(1 for x in secs for _, w in x if w)} refused")
        return
    rng = a.check or a.weekly
    dates = list(a.dates)
    if rng:
        dates += wk(*rng)
    dates = sorted(set(dates))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    passing, refused = [], {}
    for d in dates:
        why = g(d)
        (refused.__setitem__(d, why) if why else passing.append(d))
    if a.check and a.json:
        print(json.dumps(passing))
        return
    built = 0
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        elif a.check or a.from_q1:
            print(f"{d}  passes the gate")
        else:
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built"
          + (" (sensitivity: the Form 10's Adjusted Diluted EPS not counted)" if a.from_q1 else ""))


if __name__ == "__main__":
    main()
