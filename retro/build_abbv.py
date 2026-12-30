#!/usr/bin/env python3
"""
ABBV (AbbVie Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_abbv.py --weekly 2008-01-01 2013-12-31      # 271 refused (2008-01-04 .. 2013-03-08), 43 built (2013-03-15 .. 2013-12-31)
    python3 retro/build_abbv.py --weekly 2014-01-01 2017-12-31      # ABBV 2014-2017: every weekly date built
    python3 retro/build_abbv.py --weekly 2018-01-01 2021-12-31      # ABBV 2018-2021: every weekly date built
    python3 retro/build_abbv.py --weekly 2022-01-01 2026-12-18      # ABBV 2022-2026: every weekly date built
    python3 retro/build_abbv.py --gate-md                           # rewrite staging/retrospective/ABBV/GATE.md (every range)
    python3 retro/build_abbv.py --check START END --json            # the dates that pass the gate as JSON (firewall.py's ABBV gate test)
    python3 retro/build_abbv.py 2013-03-15                          # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/ABBV/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB, TRGP, PYPL, PM and DOW; a parent's history is never substituted: CTVA, KMI, PYPL, PM):
  (1) price: AbbVie's common stock began "regular-way" trading on the NYSE on 2013-01-02 (the FY2012 10-K); Yahoo's ABBV series starts
      that day (no when-issued days in it); before it AbbVie was Abbott Laboratories' research-based pharmaceuticals business, and
      Abbott's prices are never substituted;
  (2) anchor: the latest information statement or 10-K vintage public on the date; a period counts as a year only if it is twelve
      months, and only a positive per-share figure the filing publishes as the company's own historical EPS can anchor a P/E. The Form
      10/A No. 6 (2012-11-30) and the final information statement (the 8-K of 2013-01-02) print "N/A" for every historical period's
      earnings per share and pro forma figures beside them (2011 $2.03, nine months of 2012 $2.31: pro forma, unused, the CTVA, CHTR,
      FANG and DOW rule); no earnings release for Q4 2012 was filed; the FY2012 10-K (accepted 2013-03-15 15:05 ET, during the session)
      first prints AbbVie's EPS for 2008-2012 on the 1,577 million shares distributed (the PYPL and PM reading of a company's own
      pre-separation years), so the first weekly date that passes is 2013-03-15.

The model (method r2; retro/README.md, "ABBV"). For each date that passes the gate:
  1. the latest vintage public on AS_OF (the FY2012 10-K), the prints public on AS_OF that guide a year after it (the first is the 10-K's
     FY2012, AbbVie having filed no Q4 2012 release; then the Q1-Q3 2013 releases);
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, from the listing (no split or distribution: the close is the
     price as traded); the P/E window runs from 2013-01-02, up to ten years; under a year after the listing the 52-week statistics are
     those since the listing (the AVGO rule);
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/abbv_engine.py.tmpl).
EPS is GAAP diluted EPS, each year from the latest filing that reports it (the 10-K's 2008-2012 on the shares distributed); every year
passes the one-off tests on the items the filings list. The releases' adjusted EPS excludes intangible asset amortization (and from Q2
2013 acquired IPR&D), which recur, so it is shown only (the AVGO, PFE, V, LLY and AMGN rule). Current-FY EPS is the midpoint of the
latest GAAP EPS guidance range; the 10-K gives none, so FY12's EPS stands until the Q1 2013 release (the rollover rule). No filing guides
revenue or a margin in numbers, so BASE is the latest period's net sales growth excluding exchange ("operational", method r2's
local-currency fallback) plus the net buyback (none: the years to 2012 carry the shares distributed, not a count), and there is no margin
step.
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading
day after its 'published' date (every 2013 release was filed before the open on a Friday, and the 10-K during Friday's session, so each
dates its own week).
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

FACTS = os.path.join(HERE, "facts", "ABBV.json")
ENGINE = os.path.join(HERE, "templates", "abbv_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "ABBV")
SYMBOL = "ABBV"
GATE_RANGES = [("2008-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-12-24")]
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (ABBV 2026, gap fill): later dates need their filings checked first
PRE_LISTING_END = "2012-12-30"   # the last Sunday before the listing week (2012-12-31 .. 2013-01-04)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"us_sales": (7, 7, 8, 11), "intl_sales": (6, 8, 10, 12), "revenue": (-7, 0, 8, 12),
                     "gross_margin": (60, 90, 110, 210), "op_margin": (-1430, -940, -450, 1090)}
RULE_T_KEYS = {"us_sales": (1, False), "intl_sales": (1, False), "revenue": (1, False), "gross_margin": (10, False),
               "op_margin": (10, False)}
DERIVED = ("sales_b", "sales_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp")
STATED = ("us_pct", "intl_pct", "intl_xc_pct", "sales_xc_pct")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "period_note", "raw", "xc_note", "shares_note",
              "next_print", "guide", "eps_adjusted", "eps_adjusted_why", "restated", "guide_words", "fy_actual", *DERIVED, *STATED}
GUIDE_KEYS = {"fy", "eps", "basis", "quotes", "none_given", "eps_adjusted", "adj_quote", "adj_why", "note",
              "rev_quote", "rev_guide_usd_b", "no_field", "one_off_estimate",   # these four from ABBV 2014-2017
              "rev_guide_pct", "rev_superseded",                                  # these two from ABBV 2018-2021
              "adjusted_only"}                                                    # this one from ABBV 2022-2026
# the themes read for ABBV on these dates (every theme live by 2017-12-31; CLOUD, ECOMMERCE, STREAMING and ENERGY_TRANSITION on each
# 10-K's words; OFFSHORE names IT services)
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO",   # EV and CRYPTO from ABBV 2018-2021
             "GENAI", "GLP1"}                                                                      # these two from ABBV 2022-2026
DEAL_KEYS = {"published", "source", "deal", "status", "quote"}


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def gate(as_of, facts, px):
    """The reasons a date cannot be built (empty: it passes the gate)."""
    why = []
    lst = facts["listing"]["first_trading_day"]
    if as_of < lst:
        why.append(f"no ABBV close as traded: AbbVie's common stock began regular-way trading on the NYSE on {lst} (Yahoo's ABBV series "
                   "starts that day); before it AbbVie was Abbott Laboratories' research-based pharmaceuticals business, and Abbott's "
                   "prices are never substituted")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why + ["no AbbVie filing in the fact sheet is public (its Form 10's last amendment is of 2012-11-30, public 2012-12-03)"]
    v = vs[-1]
    kept = {k: p["eps_diluted"] for k, p in v["periods"].items() if p["months"] == 12 and p["eps_diluted"] and p["eps_diluted"] > 0}
    if not kept:
        why.append(f"no full year of AbbVie's own EPS in the {v['fy_label']} ({v['source']}, {v['published']}): it prints 'N/A' for "
                   "every historical period's earnings per share and pro forma figures beside them (unused), and no earnings release "
                   "for Q4 2012 was filed")
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# ABBV: the buildability gate\n\nGenerated by `retro/build_abbv.py --gate-md` (retro/README.md, \"ABBV\"). Each weekly "
                 "date and the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). Before the "
                 "listing week the dates are each ISO week's last trading day; from it the builder's (in an earnings week, the first "
                 "trading day after the release).\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused\n")
        fh.write("```\n")


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst;
    rounded half up to whole percent and to 10 bp."""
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
    gm = lambda n, c: (n - c) / n * 100
    om = lambda o, n: o / n * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "gross_margin": round(gm(r["ns_m"], r["cos_m"]), 2),
            "gross_margin_bp": round((gm(r["ns_m"], r["cos_m"]) - gm(r["ns_prior_m"], r["cos_prior_m"])) * 100, 1),
            "op_margin": round(om(r["oi_m"], r["ns_m"]), 2),
            "op_margin_bp": round((om(r["oi_m"], r["ns_m"]) - om(r["oi_prior_m"], r["ns_prior_m"])) * 100, 1)}


def check_print(p):
    """Re-derive a print's signal values from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["guide"]) <= GUIDE_KEYS, (p["quarter"], sorted(set(p["guide"]) - GUIDE_KEYS), "a guide field with no encoding yet")
    g = p["guide"]
    if g["eps"] is None:
        assert g.get("none_given"), (p["quarter"], "a print with no EPS guide says why")
    else:
        assert g["eps"][0] <= g["eps"][1] and g["basis"] == "diluted", p["quarter"]
    for x in [p] + p.get("restated", []):
        d = derived(x["raw"])
        for k in DERIVED:
            assert abs(x[k] - d[k]) < 1e-9, (p["quarter"], k, x[k], d[k])
    assert p["release_time"] and (p["published"] < "2013-04-01" or "before the open" in p["release_time"]), p["quarter"]


def history(as_of, facts):
    """The latest vintage public on AS_OF (the information statements carry no EPS, so the gate refuses their dates), extended by the
    Q4 releases' years until the next 10-K (ABBV 2014-2017: a Q4 release before the open, its 10-K some weeks later)."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    h = json.loads(json.dumps(vs[-1]))
    for y, t in h["one_off_tests"].items():
        assert t["kept"] == (y not in h["eps_excluded"]), (h["source"], y, t)   # a year fails the one-off tests only where excluded
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    h["extended"] = ""
    last = max(int(y) for y in set(h["eps_normalized"]) | set(h["eps_excluded"]))
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] <= last:
            continue
        y = str(a["fy"])
        assert a["one_off_test"]["kept"] == (not a["excluded"]), (p["quarter"], a["one_off_test"])
        if a["excluded"]:
            h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_why"]}
        else:
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_gaap"]}
        h["revenue_usd_b"] = {**h["revenue_usd_b"], y: round(a["revenue_m"] / 1000, 4)}
        h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
        h.update(prev_fy_op_margin=a["op_margin"], check_pretax_margin=a["pretax_margin"], check_year=a["fy"], tax_rate=a["tax_rate"],
                 prev_fy_sales_growth=a["sales_growth"], fy_label=f"FY{a['fy'] % 100:02d}")
        h["extended"] += (f"; extended by the {p['quarter']} release ({p['source']}, {p['published']}) until its 10-K: FY{a['fy'] % 100:02d} "
                          + (f"GAAP ${a['eps_gaap']:.2f}, excluded" if a["excluded"] else f"GAAP ${a['eps_gaap']:.2f}"))
    # (ABBV 2018-2021) the ten fiscal years to the latest one, a Q4 print's year included (the HON, UPS, WM, TMO and AWK rule; every
    # history before 2019-01-25 holds ten years or fewer, so no earlier model changes)
    last = max(int(y) for y in set(h["eps_normalized"]) | set(h["eps_excluded"]))
    for k in ("eps_normalized", "eps_excluded", "revenue_usd_b", "diluted_shares_m"):
        h[k] = {y: x for y, x in h[k].items() if int(y) > last - 10}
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
    assert min(raw) == facts["series_start"] == listing
    px = raw   # no split or distribution: the close as traded; the series starts with regular-way trading
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("events", "company_names", "restatements", "guide_words"):
        assert not [e for e in facts[k] if e["published"] <= as_of], (k, "needs its encoding first")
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
        prev_seg = (public[i - 1]["us_pct"], public[i - 1]["quarter"])
    else:   # the first print (the 10-K's FY2012): its previous period is the 10-K's 2011 against 2010
        prev_seg = (round(facts["rule_t"]["us_sales"]["values"]["2011"], 1), "FY2011 (10-K)")
    g = latest["guide"]
    assert g["fy"] == cur_fy, (as_of, latest["quarter"], "the latest print must guide the current year")
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    src_doc = "FY2012 10-K" if latest["quarter"] == "FY2012" else f"{latest['quarter']} release"
    # (ABBV 2014-2017) an 8-K's numeric revision of the year's GAAP range after the latest print replaces the print's (Item 7.01)
    g_src = src_doc
    for x in facts["guides"]:
        if latest["published"] < x["published"] <= as_of and x["fy"] == cur_fy:
            assert set(x) <= GUIDE_KEYS | {"published", "source", "kind"}, (x["source"], "a guide field with no encoding yet")
            g, g_src = x, f"8-K of {x['published']}"
    # the year's revenue guide in dollars: the latest numeric one public for the current year (words keep it), read as growth on the
    # last full year (the UNH, LLY and HON rule)
    # (ABBV 2018-2021) or a growth figure ("approaching 8.0 percent on an operational basis"), used as the growth itself; a later print
    # of the year whose guidance 'supersedes previously issued' guidance ends it (the 2020 combined company guidance)
    rg = [p for p in public if p["guide"]["fy"] == cur_fy and (p["guide"].get("rev_guide_usd_b") or p["guide"].get("rev_guide_pct"))]
    sup = [p for p in public if p["guide"]["fy"] == cur_fy and p["guide"].get("rev_superseded")]
    rev_g = rg[-1] if rg and not (sup and sup[-1]["published"] > rg[-1]["published"]) else None
    rev_sup = sup[-1] if sup and rg and sup[-1]["published"] > rg[-1]["published"] else None

    # ── current-FY EPS: the latest GAAP EPS guide's midpoint; none given, the last full year's EPS stands (the rollover rule) ──
    _d = lambda v: f"${v[0]:.2f}" if v[0] == v[1] else f"${v[0]:.2f}-{v[1]:.2f}"
    no_field = g["eps"] is None or bool(g.get("no_field"))
    # (ABBV 2022-2026) a release that guides adjusted EPS only: an earlier print's GAAP range for the same year that no filing withdrew
    # or revised stands (the UNH, MMM and PCG reading); with none, the last full year's GAAP EPS (the rollover rule)
    stand = None
    if g["eps"] is None and g.get("adjusted_only"):
        prior = [p for p in public if p["guide"]["fy"] == cur_fy and p["guide"]["eps"] is not None and not p["guide"].get("no_field")
                 and p["published"] <= latest["published"]]
        stand = prior[-1] if prior else None
    if stand:
        eps_now = round(sum(stand["guide"]["eps"]) / 2, 4)
        no_field = False
        eps_label = (f"{fy_e}: GAAP diluted EPS guide {_d(stand['guide']['eps'])} ({stand['quarter']} release), midpoint "
                     f"${money(eps_now)}, standing: the {src_doc} guides adjusted diluted EPS only")
    elif g["eps"] is None and g.get("adjusted_only"):
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no GAAP diluted EPS guide in a filing ({src_doc}: adjusted diluted EPS only), so FY{last_fy % 100:02d}'s "
                     f"GAAP ${money(eps_now)} stands (the rollover rule)")
    elif g["eps"] is None:
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no GAAP EPS guide in a filing ({src_doc}: no 2013 earnings per share figure), so FY{last_fy % 100:02d}'s "
                     f"GAAP ${money(eps_now)} stands (the rollover rule)")
    elif g.get("no_field"):
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: the GAAP diluted EPS guide {_d(g['eps'])} ({g_src}) gives no field ({g['no_field']}), so "
                     f"FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands (the rollover rule)")
    else:
        eps_now = round(sum(g["eps"]) / 2, 4)
        eps_label = f"{fy_e}: GAAP diluted EPS guide {_d(g['eps'])} ({g_src}), midpoint ${money(eps_now)}"
    xc = latest["sales_xc_pct"]
    fwd = [xc, xc]
    per = latest["quarter"]
    fwd_label, fwd_short, fwd_period = (f"{per} net sales growth excluding exchange (as the {src_doc} states it)",
                                        f"{per[:2] if per != 'FY2012' else 'FY12'} growth (excl. FX)",
                                        latest["next_print"].split(" results")[0])
    fwd_comment = ("no revenue guide in numbers: the latest period's net sales growth excluding exchange (method r2's local-currency "
                   "fallback)")
    if rev_g and rev_g["guide"].get("rev_guide_pct") is not None:
        gr = rev_g["guide"]["rev_guide_pct"]
        fwd = [gr, gr]
        fwd_label = f"the {fy_now} net revenue growth guide, about {gr:.1f}% operational ({rev_g['quarter']} release)"
        fwd_short = f"{fy_now} revenue guide"
        fwd_comment = (f"the {fy_now} revenue growth guide, operational (excluding exchange) as stated, a level ('approaching', the UNH "
                       f"reading), as published: '{rev_g['guide']['rev_quote']}'")
    elif rev_g:
        base_y = cur_fy - 1
        base_b = {int(k): v for k, v in h["revenue_usd_b"].items()}[base_y]
        gr = round((rev_g["guide"]["rev_guide_usd_b"] / base_b - 1) * 100, 2)
        fwd = [gr, gr]
        fwd_label = (f"the {fy_now} net revenue guide of about ${rev_g['guide']['rev_guide_usd_b']:g}B ({rev_g['quarter']} release) on "
                     f"FY{base_y % 100:02d}'s ${base_b:.3f}B")
        fwd_short = f"{fy_now} revenue guide"
        fwd_comment = (f"the {fy_now} revenue guide in dollars, read as growth on FY{base_y % 100:02d} (the UNH, LLY and HON rule), as "
                       f"published: '{rev_g['guide']['rev_quote']}'")
    if g.get("adjusted_only"):   # (ABBV 2022-2026)
        guide_text = (f"{fy_now} outlook ({g_src}): no GAAP diluted EPS range ({g['adjusted_only']})"
                      + (f"; the {stand['quarter']} release's GAAP range {_d(stand['guide']['eps'])} stands ('{stand['guide']['quotes'][0]}')"
                         if stand else "")
                      + f"; adjusted {_d(g['eps_adjusted'])} shown only ('{g['adj_quote']}': {g['adj_why']})"
                      + "; no revenue or margin guide in numbers")
    elif latest["quarter"] == "FY2012" or latest["published"] < "2014-01-01":
        guide_text = (f"{fy_now} outlook ({src_doc}): "
                      + (f"GAAP diluted EPS none in numbers ({g['none_given']})" if no_field else
                         f"GAAP diluted EPS {_d(g['eps'])} ('{g['quotes'][0]}'); adjusted {_d(g['eps_adjusted'])} shown only ('{g['adj_quote']}': "
                         f"{g['adj_why']})")
                      + "; no revenue or margin guide in numbers")
    else:
        guide_text = (f"{fy_now} outlook ({g_src}): GAAP diluted EPS {_d(g['eps'])} ('{g['quotes'][0]}')"
                      + (f", no field ({g['no_field']})" if g.get("no_field") else "")
                      + f"; adjusted {_d(g['eps_adjusted'])} shown only ('{g['adj_quote']}': {g['adj_why']})"
                      + (f" ({g['note']})" if g.get("note") else "")
                      + (f"; revenue growth about {rev_g['guide']['rev_guide_pct']:.1f}% ('{rev_g['guide']['rev_quote']}')"
                         if rev_g and rev_g["guide"].get("rev_guide_pct") is not None else
                         f"; revenue about ${rev_g['guide']['rev_guide_usd_b']:g}B ('{rev_g['guide']['rev_quote']}')" if rev_g else
                         f"; the earlier revenue guide superseded ('{rev_sup['guide']['rev_superseded']}', {rev_sup['quarter']} release)"
                         if rev_sup else
                         f"; revenue: '{g['rev_quote']}' (no figure)" if g.get("rev_quote") else "; no revenue guide in numbers")
                      + "; no margin guide in numbers")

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
    if "why_quotes" in h:   # (ABBV 2014-2017) each 10-K's own business, HUMIRA share and HUMIRA patent sentences and risk headings
        vin = [v for v in facts["history_vintages"] if v["source"] == h["source"]][0]["fy_label"]   # the 10-K's own year
        why = (f"{vin} 10-K ({h['source']}): " + " ".join(f"'{q}'" for q in h["why_quotes"]) + " Risk factors: "
               + " ".join(f"'{q}'" for q in h["risk_quotes"]) + " The kind is DURABLE: no AbbVie filing calls the business cyclical")
    else:
        why = (f"{h['fy_label']} 10-K ({h['source']}): '{h['business_quote']}' '{h['humira_quote']}' '{h['lipid_quote']}' Risk factors: "
               f"'{h['patent_quote']}' '{h['biosimilar_quote']}' The kind is DURABLE: no AbbVie filing calls the business cyclical")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the ABBV filings were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += (f"; of the live disruption themes, {scopes}: none names a pharmaceutical business, and no theme in the registry covers "
            "patent expiries, generic entry or biosimilars, the risks the 10-K names, so the watch list is empty")
    reads = [r for r in facts.get("theme_reads", []) if r["published"] <= as_of and r["theme"] in live_k]
    for k in sorted({r["theme"] for r in reads}):
        r = [x for x in reads if x["theme"] == k][-1]
        why += f"; {k} read on the filings ({r['source']}, {r['published']}): {r['reading']}"
    assert all(k == "OFFSHORE" or any(r["theme"] == k for r in reads) for k in live_k), (as_of, "a live theme with no reading")
    watch, factors, stage = [], [], "none"
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a research-based pharmaceutical company"
    theme_summary = "no theme in the registry is live for a research-based pharmaceutical company on this date; none has dated evidence"
    key_tail = ("Loss of exclusivity and biosimilars are the company's own named risks; the bear needs\n"
                "  HUMIRA's growth to stall while the lipid franchise erodes, not one quarter's currency.")
    if as_of >= "2014-01-01":
        key_tail = ("Loss of exclusivity and biosimilars are the company's own named risks; the bear needs\n"
                    "  a HUMIRA biosimilar to take share, not one quarter's currency.")
    if as_of >= "2023-02-17":   # (ABBV 2022-2026) the FY2022 10-K: U.S. biosimilar competition for Humira beginning in 2023
        key_tail = ("Loss of exclusivity and biosimilars are the company's own named risks; with Humira facing\n"
                    "  U.S. biosimilars from 2023, the bear needs the rest of the portfolio to stall, not one quarter's currency.")
    cat3 = f"(3) The {fy_now} outlook — GAAP diluted EPS " + (f"{_d(stand['guide']['eps'])} ({stand['quarter']} release, standing)" if stand else
                                                             "none in numbers in a filing" if g["eps"] is None else
                                                             f"{_d(g['eps'])}, no field (fails the one-off test)" if no_field else
                                                             _d(g["eps"]))
    cat4 = f"(4) Free cash flow — {h['fcf_label']} ${h['fcf_b']:.2f}B: operating cash flow less capital expenditures"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{fwd_period} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    nd = max((x for x in facts["no_dividend"] if x["published"] <= as_of), key=lambda x: x["published"])
    div = divs[-1] if divs else None
    progs = [x for x in facts.get("buyback_programs", []) if x["published"] <= as_of]
    if div:   # the latest declared quarterly rate, annualized (method r2's dividend rule)
        div_line = (f"CONS_DIVIDEND = {div['annual']:.2f}   # ${div['quarterly']:.2f} a quarter: '{div['quote']}' ({div['source']}, "
                    f"{div['published']}; {div['note']})")
        capital_return = (f"a dividend of ${div['annual']:.2f} a year (${div['quarterly']:.2f} a quarter)"
                          + (f" and {progs[-1]['text']} ({progs[-1]['source']}, {progs[-1]['published']})" if progs else ""))
    else:
        div_line = f"CONS_DIVIDEND = 0.00   # no dividend declared yet: '{nd['quote']}' ({nd['source']}, {nd['published']}; {nd['note']})"
        capital_return = "no dividend declared yet"
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    buy_txt = "net share change in BASE" if len(shares) > 1 else "no AbbVie share count over two years yet: no net buyback"
    balance_tail = (f", dividend ${div['annual']:.2f} a year; {buy_txt}" if div else f", no dividend declared yet; {buy_txt}")
    # (ABBV 2014-2017) a deal is text while pending (its agreement's filing), and in the figures as published from its close
    dl = [x for x in facts.get("deals", []) if x["published"] <= as_of]
    for x in dl:
        assert set(x) <= DEAL_KEYS and x["status"] in ("agreed", "closed", "terminated"), x
    state = {}
    for x in dl:
        state[x["deal"]] = x
    pending = [x for x in state.values() if x["status"] == "agreed"]
    for x in pending:
        balance_tail += f"; pending, text only: the {x['deal']} agreement ({x['source']}, {x['published']}: '{x['quote']}')"
    for x in state.values():
        if x["status"] != "agreed" and minus_years(as_of, 1) < x["published"]:
            balance_tail += (f"; the {x['deal']} transaction {x['status']} ({x['source']}, {x['published']})"
                             + (": in the figures as published from its close" if x["status"] == "closed" else ""))
    ids = [h["source"]] + [p["source"] for p in prints] + ["ABBV1"]   # ABBV1: the Form 10's 2009 statement and sales, rule T's first year
    if i > 0:
        ids += [public[i - 1]["source"]]
    ids += [r["source"] for r in facts.get("theme_reads", []) if r["published"] <= as_of and r["theme"] in live_k][-1:]
    ids += [x["source"] for x in progs][-1:]
    ids += [facts["listing"]["source"], div["source"] if div else nd["source"]]
    if g_src != src_doc:
        ids += [g["source"]]
    if rev_g:
        ids += [rev_g["source"]]
    ids += [x["source"] for x in state.values() if x["status"] == "agreed" or minus_years(as_of, 1) < x["published"]]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, AbbVie Inc. common stock (NYSE: ABBV) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/ABBV/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the {vol_span} range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({listing})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", *DERIVED, *STATED)}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    r_ = latest["raw"]
    activity = (f"Activity: U.S. net sales ${r_['us_m']:,.0f}M, international ${r_['intl_m']:,.0f}M "
                f"({latest['intl_pct']:+.1f}% reported, {latest['intl_xc_pct']:+.1f}% excluding exchange); EPS GAAP, diluted"
                + (f"; adjusted EPS ${latest['eps_adjusted']:.2f} shown only ({latest['eps_adjusted_why']})" if latest.get("eps_adjusted")
                   else f"; {latest['period_note']}"))
    last_rev_y = max(rev)
    fy_rev = rev[last_rev_y] * (1 + xc / 100)
    fy_rev_label = (f"no {fy_now} revenue guide in numbers: the {per} growth excluding exchange ({xc:+.1f}%) on "
                    f"FY{last_rev_y % 100:02d} (display)")
    if rev_g and rev_g["guide"].get("rev_guide_pct") is not None:
        fy_rev = rev[last_rev_y] * (1 + rev_g["guide"]["rev_guide_pct"] / 100)
        fy_rev_label = (f"the {fy_now} revenue growth guide, about {rev_g['guide']['rev_guide_pct']:.1f}% operational ({rev_g['quarter']} "
                        f"release), on FY{last_rev_y % 100:02d}")
    elif rev_g:
        fy_rev = rev_g["guide"]["rev_guide_usd_b"]
        fy_rev_label = f"the {fy_now} net revenue guide, about ${fy_rev:g}B ({rev_g['quarter']} release)"
    sh_now = r_["dil_sh_m"]
    franchise_q = f"{per.split()[0]} U.S. net sales {latest['us_pct']:+.1f}%, net sales {xc:+.1f}% excluding exchange"
    R = repr
    norm_note = h["normalization"] + h["extended"]
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year excluded"
    head = f'''#!/usr/bin/env python3
"""
ABBV Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: ABBV)  ·  Research-based pharmaceuticals (biologics and small molecules; HUMIRA about half of sales)
Generated by retro/build_abbv.py from retro/facts/ABBV.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "ABBV"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); research-based pharmaceuticals signals")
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

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in sorted(eps_hist.items())})}   # {norm_note}
EPS_EXCLUDED  = {R(sorted(excluded))}   # {excl_note}
REVENUE_HIST  = {R({y: v for y, v in sorted(rev.items())})}   # net sales, USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 1) for y, v in sorted(shares.items())})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # GAAP operating margin on net sales, FY{h["check_year"] % 100:02d}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s pre-tax margin (earnings before income tax on net sales)
TAX_RATE      = {h["tax_rate"]}   # FY{h["check_year"] % 100:02d}'s income tax expense on earnings before income tax
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "A research-based pharmaceutical company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest period's change
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(sh_now / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]}; {latest["shares_note"]})
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net sales {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow ${h['fcf_b']:.2f}B" + balance_tail)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital_return)}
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
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    abbv, spx = trading_days("ABBV"), trading_days("^GSPC")
    assert min(abbv) == facts["series_start"], (min(abbv), "Yahoo's ABBV series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in abbv.items() if k <= d})
    # before the listing week: the gate's own weekly dates (no ABBV model can exist there); from it the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, PRE_LISTING_END), spx) if r0 <= PRE_LISTING_END else [])
                         + (earnings_weeks(max(r0, "2012-12-31"), r1, sorted(spx), facts["prints"]) if r1 > PRE_LISTING_END else []))
    if a.gate_md:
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
        elif a.check:
            print(f"{d}  passes the gate")
        else:
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built")


if __name__ == "__main__":
    main()
