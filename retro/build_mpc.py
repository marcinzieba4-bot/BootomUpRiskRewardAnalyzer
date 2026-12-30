#!/usr/bin/env python3
"""
MPC (Marathon Petroleum Corporation) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_mpc.py --weekly 2011-07-01 2013-12-31      # 12 refused (2011-07-01 .. 2011-09-16), 120 built (2011-09-23 .. 2013-12-31)
    python3 retro/build_mpc.py --weekly 2014-01-06 2017-12-31      # 208 built (2014-01-10 .. 2017-12-29)
    python3 retro/build_mpc.py --weekly 2018-01-01 2021-12-31      # 209 built (2018-01-05 .. 2021-12-31)
    python3 retro/build_mpc.py --weekly 2022-01-03 2026-12-18      # the last range (2022-01-07 .. 2026-12-18)
    python3 retro/build_mpc.py --gate-md                           # rewrite staging/retrospective/MPC/GATE.md (every range)
    python3 retro/build_mpc.py --check START END --json            # the dates that pass the gate as JSON
    python3 retro/build_mpc.py 2011-09-23                          # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/MPC/<AS_OF> --no-index

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule; a
parent's history is never substituted):
  (1) price: Marathon Petroleum began regular trading on the NYSE on 2011-07-01, the day after Marathon Oil distributed its shares; Yahoo's
      series holds when-issued days from 2011-06-24, which are not read (the CTVA, PYPL, PM, DOW and PSX rule);
  (2) anchor: the latest vintage public on the date. The Form 10 (No. 5, 2011-05-27) prints no historical earnings per share, only a pro
      forma 2010 figure ($1.51, on Marathon Oil's share count): unused (the CTVA, DOW, ABBV and PSX rule). The Q2 2011 release and 10-Q
      print quarters and half years only. The S-4 (accepted 2011-09-21 after the close, public on 2011-09-22) prints in its selected data the
      diluted EPS of 2006-2010 on the shares distributed (the PYPL, PM, ABBV and PSX reading of a company's own pre-separation years), so
      the first weekly date that passes is 2011-09-23.

The model (method r2; retro/README.md, "MPC"). For each date that passes the gate:
  1. the latest vintage public on AS_OF, extended by the Q4 release's year until the 10-K; the prints that guide a year after it;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, put back to the price as traded (a share split after the built
     range scales Yahoo's whole series: retro_tool.split_factor), from the listing; the P/E window runs from 2011-07-01, up to ten years;
     under a year after the listing the 52-week statistics are those since the listing;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/mpc_engine.py.tmpl).
EPS is the company's adjusted EPS (named special items out) where a filing publishes it for the whole year (2010 and 2011 from the Q4 2011
release, 2012 from the Q4 2012 release), else GAAP diluted EPS (the XOM rule); no year fails the one-off tests. No filing guides a year's
revenue, EPS or margin in numbers, so current-FY EPS is the last full year's, and BASE is the latest quarter's sales growth as reported plus
the net buyback (none until two share counts of the company's own span a year), with no margin step.
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading day
after its 'published' date (every release of 2011-2026 came before the open).

2014-2017 (retro/README.md, "MPC 2014-2017"): from 2014 no release publishes an adjusted EPS, so those years are GAAP; the two-for-one split
effective 2015-06-11 restates every per-share fact published before it (on_share_basis, the UNP rule); a deal's text is pending from its
agreement's filing and closed until the next 10-K; ENERGY_TRANSITION, whose scope names refining, is on the watch list from its live date
(the XOM, LYB and PSX rule); the pipeline segment takes its new name, Midstream, from the first release that uses it.

2018-2021 (retro/README.md, "MPC 2018-2021"): 2017 and, to 2020-01-28, 2018 are GAAP; the Q4 2019 release publishes adjusted figures for 2018 and
2019; 2020 is a loss on the company's own figure too and leaves the EPS history (method r2), so 2019's stands through 2021; from the Q3 2020
release revenues are those of continuing operations, without Speedway; once its sale has closed a release prints no Speedway volumes (n/r,
scored BASE); EV, whose scope names fuel retail, is on the watch list from its live date; a planned separation is text until a sale replaces it.

2022-2026 (retro/README.md, "MPC 2022-2026"): every year from 2021 is the company's adjusted figure (2021's leaves out the gain on Speedway); 2020
stays out; no release prints Speedway volumes (n/r, scored BASE); GENAI and GLP1 are read as out of scope on the 10-Ks.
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
from build_acn import MONTHS, load_series, minus_years, weekly_dates as earnings_weeks  # noqa: E402
from build_unp import money  # noqa: E402

FACTS = os.path.join(HERE, "facts", "MPC.json")
ENGINE = os.path.join(HERE, "templates", "mpc_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MPC")
SYMBOL = "MPC"
GATE_RANGES = [("2008-01-01", "2011-12-31"), ("2012-01-01", "2013-12-31"), ("2014-01-06", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-03", "2026-12-24")]
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (MPC 2026, gap fill): later dates need their filings checked first
PRE_PRINT_END = "2011-07-31"   # the last Sunday before the first release's week: until then the gate's own weekly dates
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"throughput": (-8, 0, 8, 16), "gallons": (0, 1, 1, 2), "revenue": (-68, -30, 8, 37), "pipeline": (-10, -5, 0, 5),
                     "pretax_margin": (-220, -140, -60, 10)}
RULE_T_KEYS = {"throughput": (1, False), "gallons": (1, False), "revenue": (1, False), "pipeline": (1, False), "pretax_margin": (10, False)}
DERIVED = ("sales_b", "sales_pct", "thru_pct", "gallons_pct", "pipe_pct", "pretax_margin", "pretax_margin_bp")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "eps_adjusted", "shares_note", "next_print",
              "guide", "prior_quarter", "fy_actual", "production_note", "items_note", "midstream", *DERIVED}
GUIDE_KEYS = {"fy", "eps", "none_given", "shown_only"}
# the themes live by 2026-12-18 (OFFSHORE names IT services; the others are read on the 10-Ks' words, ENERGY_TRANSITION and EV in scope)
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}
DEAL_KEYS = {"published", "source", "deal", "status", "quote", "replaces"}
SPEEDWAY_SALE = "Speedway sale"   # once closed, the models no longer describe a fuel retailer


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
        wi = facts["listing"]["when_issued_from"]
        why.append(f"no MPC close from regular-way trading, which began on the NYSE on {lst}"
                   + (f" (Yahoo's series holds when-issued days from {wi}, not read)" if as_of >= wi else "")
                   + "; before it Marathon Petroleum was Marathon Oil's refining, marketing and transportation business, and Marathon Oil's "
                     "prices are never substituted")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why + ["no Marathon Petroleum filing in the fact sheet is public (its Form 10's last amendment counts from 2011-05-27)"]
    v = vs[-1]
    kept = {k: p["eps_diluted"] for k, p in v["periods"].items() if p["months"] == 12 and p["eps_diluted"] and p["eps_diluted"] > 0}
    if not kept:
        later = [q for q in facts["prints"] if q["published"] <= as_of]
        why.append(f"no full year of Marathon Petroleum's own EPS in a filing: the {v['kind']} ({v['source']}, {v['published']}) prints no "
                   "historical earnings per share, only a pro forma 2010 figure (unused)"
                   + (f"; the {later[-1]['quarter']} release ({later[-1]['source']}, {later[-1]['published']}) prints quarters and half years only" if later else ""))
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# MPC: the buildability gate\n\nGenerated by `retro/build_mpc.py --gate-md` (retro/README.md, \"MPC\"). Each weekly date and "
                 "the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). Before the first "
                 "earnings release's week the dates are each ISO week's last trading day; from it the builder's (in an earnings week, "
                 "the first trading day after the release).\n\n```\n")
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
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": pct(r["ns_prior_m"], r["ns_m"]),
            "thru_pct": pct(r["thru_prior"], r["thru"]),
            "gallons_pct": pct(r["gallons_prior"], r["gallons"]) if r["gallons"] is not None else None,   # none: the release prints none
            "pipe_pct": pct(r["pipe_prior"], r["pipe"]), "pretax_margin": round(m(r["pti_m"], r["ns_m"]), 2),
            "pretax_margin_bp": round((m(r["pti_m"], r["ns_m"]) - m(r["pti_prior_m"], r["ns_prior_m"])) * 100, 1)}


def check_print(p):
    """Re-derive a print's signal values from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["guide"]) <= GUIDE_KEYS, (p["quarter"], sorted(set(p["guide"]) - GUIDE_KEYS), "a guide field with no encoding yet")
    assert p["guide"]["eps"] is None and p["guide"]["none_given"], (p["quarter"], "an EPS guide in numbers needs its encoding first")
    d = derived(p["raw"])
    for k in DERIVED:
        assert p[k] is d[k] is None or abs(p[k] - d[k]) < 1e-9, (p["quarter"], k, p[k], d[k])
    assert "before the open" in p["release_time"], (p["quarter"], "a release at another hour needs its date rule read first")


def history(as_of, facts):
    """The latest vintage public on AS_OF, extended by a Q4 release's year (and its restated earlier years) until the next 10-K."""
    h = json.loads(json.dumps([v for v in facts["history_vintages"] if v["published"] <= as_of][-1]))
    for y, t in h["one_off_tests"].items():
        assert t["kept"] == (y not in h["eps_excluded"]), (h["source"], y, t)   # a year fails the one-off tests only where excluded
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    h["extended"] = ""
    reported = lambda: {int(y) for y in set(h["eps_normalized"]) | set(h["eps_excluded"])}
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] <= max(reported()):   # only a year after the latest one: an older year that left the window stays out
            continue
        y = str(a["fy"])
        assert a["one_off_test"]["kept"] != a["excluded"] and (a["eps"] is None) == a["excluded"], p["quarter"]
        if a["excluded"]:       # a loss on the company's own figure too: reported, but out of the EPS history (method r2, a distorted latest year)
            h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
        else:
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps"]}
        h["eps_gaap"] = {**h["eps_gaap"], y: a["eps_gaap"]}
        for ry, e in a.get("restates_eps", {}).items():
            assert ry in h["eps_normalized"], (p["quarter"], ry, "a restated year outside the history")
            h["eps_normalized"][ry] = e
        h["revenue_usd_b"] = {**h["revenue_usd_b"], y: round(a["revenue_m"] / 1000, 4)}
        h["revenue_usd_b"].update(a.get("restates_revenue_usd_b", {}))   # a year the release's own table recasts
        h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
        h.update({k: a[k] for k in ("revenue_note", "shares_note") if k in a})
        h.update(prev_fy_pretax_margin=a["pretax_margin"], check_year=a["fy"], tax_rate=a["tax_rate"], prev_fy_sales_growth=a["sales_growth"],
                 fy_label=f"FY{a['fy'] % 100:02d}")
        h["normalization"] = h["normalization"].replace("so GAAP stands", "so GAAP stood until the next Q4 release")
        h["extended"] += f"; extended by the {p['quarter']} release ({p['source']}, {p['published']}): {a['note']}"
    last = max(reported())
    for k in ("eps_normalized", "eps_gaap", "eps_excluded", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest
        h[k] = {y: x for y, x in h[k].items() if int(y) > last - 10}
    assert h["eps_normalized"], (as_of, "the gate passed with no year in the EPS history")
    return h, public


def on_share_basis(facts, as_of):
    """The facts with every per-share figure and share count on the AS_OF share basis (the UNP rule): a split effective on or before AS_OF
    divides the per-share figures published before its effective date by its ratio and multiplies the share counts. A year that a vintage
    carries from an older filing goes by that filing's date (eps_published, gaap_published, shares_published)."""
    splits = [s for s in facts["splits"] if s["effective"] <= as_of]
    if not splits:
        return facts, []
    f = copy.deepcopy(facts)
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    for v in f["history_vintages"]:
        for key, dates, div in (("eps_normalized", "eps_published", True), ("eps_gaap", "gaap_published", True),
                                ("diluted_shares_m", "shares_published", False)):
            pub = lambda y: v.get(dates, {}).get(y, v["published"])
            v[key] = {y: x / k(pub(y)) if div else x * k(pub(y)) for y, x in v[key].items()}
        for s in splits:
            old = [y for y in sorted(v["eps_normalized"]) if v.get("eps_published", {}).get(y, v["published"]) < s["effective"]]
            if old:
                v["normalization"] += (f"; per share \u00f7{s['ratio']} for the {s['ratio']}-for-1 split effective {s['effective']} ({s['source']}) on "
                                       f"{old[0]}{f'-{old[-1]}' if len(old) > 1 else ''} (published before it)")
    for p in f["prints"]:
        r = k(p["published"])
        w = p["raw"]
        w["eps_q"], w["eps_q_prior"], w["dil_sh_m"] = w["eps_q"] / r, w["eps_q_prior"] / r, w["dil_sh_m"] * r
        if p["eps_adjusted"] is not None:
            p["eps_adjusted"] /= r
        if r != 1:
            p["shares_note"] += f", times {r} for the split"
        a = p.get("fy_actual")
        if a:
            a["eps_gaap"], a["diluted_shares_m"] = a["eps_gaap"] / r, a["diluted_shares_m"] * r
            a["eps"] = a["eps"] / r if a["eps"] is not None else None
            a["restates_eps"] = {y: e / r for y, e in a["restates_eps"].items()}
    for d in f["dividends"]:
        r = k(d["published"])
        if r != 1:
            d["quarterly"], d["annual"] = d["quarterly"] / r, d["annual"] / r
            d["note"] += "; the rate quoted is before the 2-for-1 split, halved here"
    return f, [s["source"] for s in splits]


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    assert as_of <= LAST_BUILT, (as_of, f"the fact sheet was read to {LAST_BUILT}: extend it before building later dates")
    listing = facts["listing"]["first_trading_day"]
    chart = retro_tool.chart(SYMBOL)
    off = chart["meta"]["gmtoffset"]
    yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
             for v in chart.get("events", {}).get("splits", {}).values()}
    # a split of the price data on or before AS_OF needs its record, on the same day and at the same ratio
    assert {d: r for d, r in yahoo.items() if d <= as_of} == {s["effective"]: s["ratio"] for s in facts["splits"] if s["effective"] <= as_of}, \
        (as_of, "the split records and the price data differ")
    assert not [d for d in facts["distributions"] if d["published"] <= as_of], "a distribution needs its encoding first"
    facts, split_ids = on_share_basis(facts, as_of)
    fx = retro_tool.split_factor(chart, as_of)   # Yahoo scales its whole series by a later split: back to the price as traded
    assert min(raw) == facts["series_start"] == facts["listing"]["when_issued_from"]
    px = {d: tuple(x * fx for x in c) for d, c in raw.items() if d >= listing}   # the close as traded, from regular-way trading (when-issued days not read)
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("events", "company_names", "restatements", "guide_words", "guides"):
        assert not [e for e in facts[k] if e["published"] <= as_of], (k, "needs its encoding first")
    h, public = history(as_of, facts)
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    prints = [p for p in public if p["fy"] + (1 if p["q"] == 4 else 0) >= cur_fy]
    if not prints:
        sys.exit(f"{as_of}: no print of FY{cur_fy} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev = public[i - 1] if i > 0 else latest["prior_quarter"]   # the first release's previous quarter comes from its own tables
    prev_seg = (prev["thru_pct"], prev["quarter"])
    g = latest["guide"]
    assert g["fy"] == cur_fy, (as_of, latest["quarter"], "the latest print must be of the current year, or the Q4 print before it")
    last_fy = max(eps_hist)       # the last full year in the history: the year before the current one unless that year is excluded
    assert all(y in excluded for y in range(last_fy + 1, cur_fy)), (as_of, "a year missing from the history")
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    src_doc = f"{latest['quarter']} release"

    # ── current-FY EPS: no guide in numbers, so the last full year's EPS stands (the rollover rule) ──
    eps_now, eps_gaap = eps_hist[last_fy], h["eps_gaap"][str(last_fy)]
    basis = f"GAAP ${money(eps_now)}" if eps_now == eps_gaap else f"adjusted ${money(eps_now)} (GAAP ${money(eps_gaap)})"
    eps_label = f"{fy_e}: no EPS guide in a filing ({src_doc}), so FY{last_fy % 100:02d}'s {basis} stands (the rollover rule)"
    eps_label += "".join(f"; FY{y % 100:02d} is excluded: {excluded[y]}" for y in range(last_fy + 1, cur_fy))
    per = latest["quarter"]
    gr = latest["sales_pct"]
    fwd = [gr, gr]
    fwd_label, fwd_short, fwd_period = (f"{per} revenue growth, as reported", f"{per[:2]} revenue growth",
                                        latest["next_print"].split(" results")[0])
    fwd_comment = "no revenue guide in numbers: the latest quarter's revenue growth as reported (no filing states a currency effect)"
    guide_text = (f"{fy_now} outlook ({src_doc}): no revenue, EPS or margin guide in numbers"
                  + (f"; shown only: '{g['shown_only']}'" if g.get("shown_only") else ""))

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
    why = (f"{h['words_from']}: " + " ".join(f"'{q}'" for q in h["why_quotes"]) + f" The kind is CYCLICAL: the company's own word, and "
           f"earnings that follow crude differentials and refining margins. Risk factors also say: '{h['energy_quote']}'")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    et = next((x for x in live if x[1] == "ENERGY_TRANSITION"), None)   # its scope names refining: read apart, below
    live = [x for x in live if x is not et and x[1] != "EV"]   # EV's scope names fuel retail: its reading says why it is on the list
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the MPC filings were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += (f"; of the live disruption themes, {scopes}: none names a refining, fuel retail or pipeline business"
            + (", so the watch list is empty" if not et else ""))
    reads = [r for r in facts["theme_reads"] if r["published"] <= as_of and r["theme"] in live_k]
    for k in sorted({r["theme"] for r in reads} - {"ENERGY_TRANSITION"}):
        r = [x for x in reads if x["theme"] == k][-1]
        why += f"; {k} read on the filings ({r['source']}, {r['published']}): {r['reading']}"
    assert all(k == "OFFSHORE" or any(r["theme"] == k for r in reads) for k in live_k), (as_of, "a live theme with no reading")
    stage, watch = "none", []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a refiner, fuel retailer and pipeline owner"
    seg = "midstream" if any(p.get("midstream") for p in public) else "pipeline"   # the segment's name, as the releases public on AS_OF print it
    theme_summary = "no theme in the registry is live for a refining, fuel retail and pipeline company on this date; none has dated evidence"
    if et:
        # ENERGY_TRANSITION is live from 2015-12-12 and its scope names refining: on the watch list in the latest 10-K's own words, with no
        # market read (the XOM, LYB and PSX rule); text and labels only, no factor pair, the theme slot stays at 2/4
        t = [x for x in reads if x["theme"] == "ENERGY_TRANSITION"][-1]
        val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
        stage = "transition"
        watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the {t['doc']} says of greenhouse gas measures: '{t['transition_quote']}' The stock trades at "
                             f"{close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated "
                             "evidence shows the market pricing decarbonisation of Marathon Petroleum's refining specifically.")}]
        sig_name = "Energy transition: refined product demand"
        trigger = "Greenhouse gas rules raise costs and cut demand for refined products"
        theme_summary = "the energy transition is live and company-acknowledged; no dated evidence ties the multiple to it"
        why += (f"; ENERGY_TRANSITION is live (from {et[0]}, scoped to '{et[2]}'): the company '{t['refining_quote']}' ({t['doc']}, {t['source']}, "
                f"{t['published']}), and its words on greenhouse gas measures, '{t['transition_quote']}', put the theme on the watch list, "
                "company-acknowledged, with no dated evidence that the market prices it for Marathon Petroleum")
        ev = [x for x in reads if x["theme"] == "EV"][-1:]   # live from 2020-01-01, in the latest 10-K's own words (the PSX encoding)
        if ev:
            ev = ev[0]
            watch.append({"theme": "EV", "status": "live, company-acknowledged; no market read",
                          "reason": (f"Live: the {ev['doc']} says '{ev['ev_quote']}' Re-file as DISRUPTION_EXPOSED (EV) only if dated evidence "
                                     "shows the market pricing electric vehicles into Marathon Petroleum's fuel sales specifically.")})
            theme_summary = ("the energy transition and electric vehicles are live and company-acknowledged; no dated evidence ties the multiple "
                             "to either")
    key_tail = ("Refining margins and crude oil differentials set the\n"
                "  cycle; one quarter's special items do not.")
    cat3 = f"(3) The {fy_now} outlook — no revenue, EPS or margin guide in numbers in a filing"
    fcf = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"   # a negative figure in parentheses, as the filings print it
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {fcf}: operating cash flow less additions to property, plant and equipment"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{fwd_period} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    div = [d for d in facts["dividends"] if d["published"] <= as_of][-1]   # the latest declared or approved rate, annualized
    quarterly = f"{div['quarterly']:.2f}" if round(div["quarterly"], 2) == div["quarterly"] else f"{div['quarterly']:g}"
    div_line = (f"CONS_DIVIDEND = {div['annual']:.2f}   # ${quarterly} a quarter ({div['note']}): '{div['quote']}' ({div['source']}, "
                f"{div['published']})")
    progs = [x for x in facts["buyback_programs"] if x["published"] <= as_of]
    capital_return = (f"a dividend of ${div['annual']:.2f} a year (${quarterly} a quarter)"
                      + (f" and {progs[-1]['text']} ({progs[-1]['source']}, {progs[-1]['published']})" if progs else ""))
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    buy_txt = "net share change in BASE" if len(shares) > 1 else "no share counts of its own two years apart yet: no net buyback in BASE"
    balance_tail = f", dividend ${div['annual']:.2f} a year; {buy_txt}"
    state = {}   # a deal is text while pending (its agreement's filing), then, once closed, until the next vintage
    for x in [x for x in facts["deals"] if x["published"] <= as_of]:
        assert set(x) <= DEAL_KEYS and x["status"] in ("planned", "agreed", "closed"), (x, "needs its encoding first")
        state.pop(x.get("replaces"), None)      # a sale agreed in place of a planned separation
        state[x["deal"]] = x
    sold = state.get(SPEEDWAY_SALE, {}).get("status") == "closed"
    state = {k: x for k, x in state.items() if x["status"] != "closed" or x["published"] >= h["published"]}
    for x in state.values():
        if x["status"] == "closed":
            balance_tail += f"; closed, text only: the {x['deal']} ({x['source']}, {x['published']}: '{x['quote']}')"
            continue
        if x["status"] == "planned":
            balance_tail += f"; announced, text only: the {x['deal']} plan ({x['source']}, {x['published']}: '{x['quote']}')"
            continue
        balance_tail += f"; pending, text only: the {x['deal']} agreement ({x['source']}, {x['published']}: '{x['quote']}')"
    ids = [h["source"]] + h.get("also_sources", []) + [p["source"] for p in prints] + facts["rule_t_sources"]   # rule T's years
    if i > 0:
        ids += [public[i - 1]["source"]]
    ids += [r["source"] for r in reads][-1:] + [x["source"] for x in progs][-1:]
    ids += [facts["listing"]["source"], div["source"]] + [x["source"] for x in state.values()] + split_ids
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Marathon Petroleum common stock (NYSE: MPC) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/MPC/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the range {'since the listing' if since else 'of 52 weeks'}, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({listing})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", *DERIVED)}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    r_ = latest["raw"]
    adj_q = latest["eps_adjusted"]
    adj_txt = (latest.get("items_note") or "the release lists no special items, so no adjusted EPS") if adj_q is None else (
               f"the quarter's adjusted EPS {f'${adj_q:.2f}' if adj_q >= 0 else f'$({-adj_q:.2f})'} (special items out)")
    gal_txt = f"{r_['gallons']:,.0f} million gallons" if r_["gallons"] is not None else "not reported"
    activity = (f"Activity: refinery throughputs {r_['thru']:,.0f} thousand barrels a day, Speedway gasoline and distillate sales "
                f"{gal_txt}, pipeline volumes {r_['pipe']:,.0f} thousand barrels a day; {adj_txt}")
    if latest.get("production_note"):   # a growth rate across a purchase
        activity += "; " + latest["production_note"]
    last_rev_y = max(rev)
    fy_rev = rev[last_rev_y] * (1 + gr / 100)
    fy_rev_label = (f"no {fy_now} revenue guide in numbers: the {per} growth as reported ({gr:+.1f}%) on FY{last_rev_y % 100:02d} (display)")
    sh_now = r_["dil_sh_m"]
    franchise_q = f"{latest['quarter'].split()[0]} refinery throughputs {latest['thru_pct']:+.1f}%, revenues {gr:+.1f}%"
    R = repr
    norm_note = h["normalization"] + h["extended"]
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year excluded"
    head = f'''#!/usr/bin/env python3
"""
MPC Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: MPC)  ·  {"Refining and marketing, and midstream" if sold else "Refining and marketing, Speedway convenience stores and " + ("pipeline transportation" if seg == "pipeline" else "midstream")}
Generated by retro/build_mpc.py from retro/facts/MPC.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "MPC"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); refining, fuel retail and pipeline signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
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
REVENUE_HIST  = {R({y: v for y, v in sorted(rev.items())})}   # USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 1) for y, v in sorted(shares.items())})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # income before income taxes on revenues, FY{h["check_year"] % 100:02d}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same
TAX_RATE      = {h["tax_rate"]}   # FY{h["check_year"] % 100:02d}'s provision for income taxes on income before income taxes
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pre-tax margin change"
KIND_TEXT     = "A refining{' and' if sold else ', fuel retail and'} {seg} company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest period's change
FY_MARGIN_BASE  = {h["prev_fy_pretax_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(sh_now / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]}; {latest["shares_note"]})
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"{h['fcf_label']} free cash flow {fcf}" + balance_tail)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital_return)}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
'''
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        # no Speedway volumes in the latest release: the signal's value is None (n/r, scored BASE by the engine's own rule), the rest unchanged
        fh.write(head + (engine if latest["gallons_pct"] is not None else engine.replace('float(LATEST["gallons_pct"])', "None")))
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
    mpc, spx = trading_days("MPC"), trading_days("^GSPC")
    assert min(mpc) == facts["series_start"], (min(mpc), "Yahoo's MPC series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in mpc.items() if k <= d})
    # before the first release's week: the gate's own weekly dates (no model can exist there); from it the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, PRE_PRINT_END), spx) if r0 <= PRE_PRINT_END else [])
                         + (earnings_weeks(max(r0, "2011-08-01"), r1, sorted(spx), facts["prints"]) if r1 > PRE_PRINT_END else []))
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
