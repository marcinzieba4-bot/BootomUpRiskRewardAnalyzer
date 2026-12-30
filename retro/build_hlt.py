#!/usr/bin/env python3
"""
HLT (Hilton Worldwide Holdings Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_hlt.py --weekly 2013-12-12 2017-12-31      # 11 refused (2013-12-13 .. 2014-02-21), 201 built (2014-02-28 .. 2017-12-29)
    python3 retro/build_hlt.py --weekly 2018-01-01 2021-12-31      # 209 built
    python3 retro/build_hlt.py --weekly 2022-01-03 2026-12-18      # 259 built
    python3 retro/build_hlt.py --gate-md                           # rewrite staging/retrospective/HLT/GATE.md (from 2008-01-04)
    python3 retro/build_hlt.py --check START END --json            # the dates that pass the gate as JSON
    python3 retro/build_hlt.py 2014-02-28                          # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/HLT/<AS_OF> --no-index

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule):
  (1) price: Hilton Worldwide Holdings began trading on the NYSE on 2013-12-12. Hilton Hotels Corporation, listed until 2007, is another
      listing: neither its prices nor its earnings are substituted (the CTVA, KMI, PSX and KHC rule);
  (2) anchor: the latest vintage public on the date. The S-1 and the prospectus print five years of statements without earnings per share,
      only a pro forma 2012 figure ($0.29): unused (the CTVA, DOW, ABBV, PSX and MPC rule). The Q4 2013 release (2014-02-27, before the open)
      and the FY2013 10-K (public on 2014-02-28) print the first full years of EPS, so the first weekly date that passes is 2014-02-28.

The model (method r2; retro/README.md, "HLT"). For each date that passes the gate:
  1. the latest vintage public on AS_OF, extended by the Q4 release's year until the 10-K; the prints that guide a year after it;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, put back to the price as traded, from the listing; the P/E window
     runs from 2013-12-12, up to ten years; under a year after the listing the 52-week statistics are those since the listing;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/hlt_engine.py.tmpl).
EPS is the company's figure adjusted for the special items it names, where a filing publishes it for the whole year (from 2012), else GAAP
(2011). Every release guides the year's adjusted EPS, whose midpoint is current-FY EPS, and the growth of management and franchise fees for
the year and the next quarter: the quarter's is method r2's revenue guide in BASE (the MAR rule). No margin guide, so no margin step.
On 2017-01-04 a 1-for-3 reverse split and the spin-offs of Park Hotels & Resorts and Hilton Grand Vacations meet in one Yahoo factor
(1000:2052). The split restates every per-share fact published before it ('splits', a ratio of 1/3); the spin-offs are a distribution
('distributions'): their part of the factor is undone, so earlier prices are the prices as traded, times three (the HON encoding).
From May 2022 the outlook gives EPS, RevPAR and Adjusted EBITDA but no fee growth: EPS is the guide's midpoint, and BASE the latest quarter's
growth of the management and franchise fee lines, as where no guide is in force. The exchange is the dated listing's (Nasdaq from 2026-11-05).
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading day
after its 'published' date (a release before the open on the week's last trading day meets that day's close).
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

FACTS = os.path.join(HERE, "facts", "HLT.json")
ENGINE = os.path.join(HERE, "templates", "hlt_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "HLT")
SYMBOL = "HLT"
GATE_RANGES = [("2008-01-01", "2013-12-11"), ("2013-12-12", "2017-12-31"), ("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-12-24")]
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (HLT 2026, gap fill): later dates need their filings checked first
PRE_PRINT_END = "2014-02-23"   # the last Sunday before the first release's week: until then the gate's own weekly dates
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"revpar": (5, 5, 6, 6), "fees": (-29, -10, 8, 13), "revenue": (-35, -15, 6, 9), "occupancy": (70, 130, 190, 210),
                     "ebitda_margin": (40, 110, 190, 310)}
RULE_T_KEYS = {"revpar": (1, False), "fees": (1, False), "revenue": (1, False), "occupancy": (10, False), "ebitda_margin": (10, False)}
DERIVED = ("sales_b", "sales_pct", "fees_pct", "revpar_pct", "occupancy", "occupancy_bp", "ebitda_margin", "ebitda_margin_bp")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "shares_note", "shares_source", "next_print",
              "guide", "prior_quarter", "fy_actual", "comparison_note", "no_guide_note", *DERIVED}
GUIDE_KEYS = {"fy", "eps", "revpar", "quarter", "q_eps", "q_revpar"}
GUIDE_FEES = {"fees", "q_fees", "q_fees_quote"}                 # the fee guide: all three, or (from Q1 2022) none
GUIDE_EXTRA = {"eps_basis", "eps_adj", "q_eps_adj", "caveat"}   # from Q4 2017: the EPS basis, the adjusted ranges beside it, a stated exclusion
GUIDE_SHOWN = {"measure", "aebitda", "q_aebitda", "units", "q_revpar_words"}   # from Q1 2022, display only
GUIDE_FIELDS = {"eps", "fees", "revpar", "q_eps", "q_fees", "q_revpar"}
WITHDRAWAL_KEYS = {"published", "source", "doc", "fy", "withdrawn", "withdrawn_quote"}
# the themes live by 2026-12-18 (OFFSHORE names IT services; the others are read on the 10-Ks' words)
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}
DEAL_KEYS = {"published", "source", "deal", "status", "quote"}
LISTING_KEYS = {"published", "effective", "exchange", "source", "quote"}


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
    lst = facts["listing"]["first_trading_day"]
    if as_of < lst:
        return [f"no HLT close: Hilton Worldwide Holdings began trading on the NYSE on {lst}"]
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    why = []
    if as_of not in px:
        why.append("no HLT close on this day")
    v = vs[-1]                                     # the S-1's last amendment is public before the listing
    if not [1 for p in v["periods"].values() if p["months"] == 12 and p["eps_diluted"] and p["eps_diluted"] > 0]:
        pf = next(p["eps_pro_forma"] for p in v["periods"].values() if p["eps_pro_forma"])
        why.append(f"no full year of Hilton's own EPS in a filing: the {v['kind']} ({v['source']}, {v['published']}) prints five years of statements without "
                   f"earnings per share, only a pro forma 2012 figure (${pf:.2f}, unused)")
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# HLT: the buildability gate\n\nGenerated by `retro/build_hlt.py --gate-md` (retro/README.md, \"HLT\"). Each weekly date and "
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
    return {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "fees_pct": pct(r["fees_prior_m"], r["fees_m"]),
            "revpar_pct": r["revpar_pct"], "occupancy": r["occupancy"], "occupancy_bp": round(r["occupancy_pts"] * 100, 1),
            "ebitda_margin": round(m(r["aebitda_m"], r["rev_ex_m"]), 2),
            "ebitda_margin_bp": round((m(r["aebitda_m"], r["rev_ex_m"]) - m(r["aebitda_prior_m"], r["rev_ex_prior_m"])) * 100, 1)}


def check_print(p):
    """Re-derive a print's signal values from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    g = p["guide"]
    if g is None:                # a release without an outlook: the no-guide rules apply (the LOW, RCL and MAR 2020 rule)
        assert "mf_fees_m" in p["raw"], (p["quarter"], "a print without a guide needs its management and franchise fee lines")
    else:
        assert GUIDE_KEYS <= set(g) <= GUIDE_KEYS | GUIDE_FEES | GUIDE_EXTRA | GUIDE_SHOWN, (p["quarter"], sorted(set(g) ^ GUIDE_KEYS), "a guide field with no encoding yet, or a guide left out")
        assert not set(g) & GUIDE_FEES or GUIDE_FEES <= set(g), (p["quarter"], "part of a fee guide")
        assert GUIDE_FEES <= set(g) or "mf_fees_m" in p["raw"], (p["quarter"], "a guide without fees needs the quarter's own fee lines")
        assert (g["q_revpar"] is None) == ("q_revpar_words" in g), (p["quarter"], "a RevPAR guide in words only")
        assert all(len(g[k]) == 2 and g[k][0] <= g[k][1] for k in GUIDE_FIELDS & set(g) if g[k] is not None), p["quarter"]
        assert g["fy"] == p["fy"] + (p["q"] == 4) and g["quarter"] == f"Q{p['q'] % 4 + 1} {g['fy']}", (p["quarter"], "the guide's periods")
    d = derived(p["raw"])
    for k in DERIVED:
        assert abs(p[k] - d[k]) < 1e-9, (p["quarter"], k, p[k], d[k])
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
        h.update(prev_fy_pretax_margin=a["pretax_margin"], check_year=a["fy"], adj_net_margin=a["adj_net_margin"], prev_fy_sales_growth=a["sales_growth"],
                 fy_label=f"FY{a['fy'] % 100:02d}")
        h["extended"] += f"; extended by the {p['quarter']} release ({p['source']}, {p['published']}): {a['note']}"
    last = max(reported())
    for k in ("eps_normalized", "eps_gaap", "eps_excluded", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest
        h[k] = {y: x for y, x in h[k].items() if int(y) > last - 10}
    assert h["eps_normalized"], (as_of, "the gate passed with no year in the EPS history")
    return h, public


def on_share_basis(facts, as_of):
    """The facts with every per-share figure and share count on the AS_OF share basis (the UNP and HON rule): a split effective on or before AS_OF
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
                v["normalization"] += (f"; per share \u00d7{round(1 / s['ratio'])} for the {s['ratio_text']} effective {s['effective']} ({s['source']}) on "
                                       f"FY{old[0][2:]}{f'-FY{old[-1][2:]}' if len(old) > 1 else ''} (published before it)")
    for p in f["prints"]:
        r = k(p["published"])
        if r == 1:
            continue
        w, g = p["raw"], p["guide"]
        w.update({x: w[x] / r for x in ("eps_q", "eps_q_prior", "eps_adj", "eps_adj_prior")}, dil_sh_m=w["dil_sh_m"] * r)
        g.update({x: [e / r for e in g[x]] for x in ("eps", "q_eps")})
        p["shares_note"] += f", divided by {round(1 / r)} for the reverse split"
        a = p.get("fy_actual")
        if a:
            a.update(eps_gaap=a["eps_gaap"] / r, eps=a["eps"] / r, diluted_shares_m=a["diluted_shares_m"] * r,
                     restates_eps={y: e / r for y, e in a["restates_eps"].items()})
    for d in f["dividends"]:
        r = k(d["published"])
        if r != 1:
            d["quarterly"], d["annual"] = d["quarterly"] / r, d["annual"] / r
            d["note"] += "; the rate quoted is before the 1-for-3 reverse split, tripled here"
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
    # a factor of the price data on or before AS_OF needs its records: a split, a distribution, or both on one day (the HON encoding)
    splits = {x["effective"]: x["ratio"] for x in facts["splits"] if x["effective"] <= as_of}
    dists = [x for x in facts["distributions"] if x["effective"] <= as_of]
    booked = dict(splits)
    for x in dists:
        assert x["kind"] == "spin-off" and x["published"] <= x["effective"] and x["split_ratio"] == splits.get(x["effective"], 1), x["name"]
        booked[x["effective"]] = x["yahoo_ratio"][0] / x["yahoo_ratio"][1]
    assert {d: r for d, r in yahoo.items() if d <= as_of} == booked, (as_of, "the split and distribution records and the price data differ")
    facts, split_ids = on_share_basis(facts, as_of)
    fx = retro_tool.split_factor(chart, as_of)   # Yahoo scales its whole series by a later factor: back to the price as traded
    assert min(raw) == facts["series_start"] == listing
    px = {d: tuple(x * fx for x in c) for d, c in raw.items()}
    for x in dists:   # only the distribution's part of the factor is undone: earlier days are the prices as traded, on the split's share basis
        part = booked[x["effective"]] / x["split_ratio"]
        px = {d: (tuple(v * part for v in c) if d < x["effective"] else c) for d, c in px.items()}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("events", "company_names", "restatements", "guide_words"):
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
    prev_seg = (prev["revpar_pct"], prev["quarter"])
    last_fy = max(eps_hist)       # the last full year in the history: the year before the current one unless that year is excluded
    assert all(y in excluded for y in range(last_fy + 1, cur_fy)), (as_of, "a year missing from the history")
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    src_doc = f"{latest['quarter']} release"
    per = latest["quarter"]
    next_q = latest["next_print"].split(" results")[0]
    g, gone_guide = latest["guide"], None
    assert g is None or g["fy"] == cur_fy, (as_of, per, "the latest print must be of the current year, or the Q4 print before it")
    for x in [x for x in facts["guides"] if x["published"] <= as_of]:   # a withdrawal voids every field of its year's earlier guides
        assert set(x) == WITHDRAWAL_KEYS and set(x["withdrawn"]) == GUIDE_FIELDS, (x["source"], "a guide record needs its encoding first")
        if x["fy"] == cur_fy:
            gone_guide = x
            g = None if latest["published"] <= x["published"] else g
    pr = lambda r: "0%" if r[0] == r[1] == 0 else (f"{r[0]:+g}%" if r[0] == r[1] else f"{r[0]:+g}% to {r[1]:+g}%") if r[0] else f"0% to {r[1]:+g}%"
    rw = latest["raw"]
    growth = round(round((rw["mf_fees_m"] / rw["mf_fees_prior_m"] - 1) * 100, 2), 1) if "mf_fees_m" in rw else None
    own_fees = (f"no fee guide in force: the latest quarter's management and franchise fees, ${rw['mf_fees_m']:,.0f}M against ${rw['mf_fees_prior_m']:,.0f}M ({src_doc})"
                if growth is not None else None)
    if g:
        # ── current-FY EPS: the midpoint of the year's guide, from the latest release: adjusted for special items, and GAAP ("before special
        #    items") once the company's adjusted figure leaves out more than one-offs ──
        gaap = g.get("eps_basis") == "GAAP"
        eps_rng = f"${money(g['eps'][0])}-{money(g['eps'][1])}"
        restated = latest["published"] < min([x["effective"] for x in facts["splits"] if x["effective"] <= as_of], default="")
        eps_now = round(sum(g["eps"]) / 2, 4)
        measure = g.get("measure") or ("before special items (GAAP)" if gaap else "adjusted for special items")
        eps_label = f"{fy_e} EPS {measure}, guide midpoint of {eps_rng}" + (", on the reverse split's basis" if restated else "")
        assert g["quarter"] == next_q
        beside = f" (${money(g['eps_adj'][0])}-{money(g['eps_adj'][1])} adjusted for special items)" if gaap else ""
        revpar_guide = pr(g["q_revpar"]) if g["q_revpar"] else f"'{g['q_revpar_words']}'"
        if "q_fees" in g:
            # ── forward growth: the next quarter's guide of management and franchise fee growth, as the release states it (the MAR rule) ──
            fwd = g["q_fees"]
            fwd_label, fwd_short, fwd_period = f"{g['quarter']} fee guide", f"{g['quarter'][:2]} fee guide", g["quarter"]
            fwd_comment = f"next-quarter growth of management and franchise fees: '{g['q_fees_quote']}' ({src_doc})"
            guide_text = (f"{fy_now} guide ({src_doc}): EPS {eps_rng} {measure}{beside}, management and franchise fees {pr(g['fees'])}, system-wide RevPAR {pr(g['revpar'])}; "
                          f"{g['quarter']}: EPS ${money(g['q_eps'][0])}-{money(g['q_eps'][1])}, fees {pr(g['q_fees'])}, RevPAR {revpar_guide}")
            year_fees = g["fees"]
            year_fees_text = f"the {fy_now} guide of management and franchise fees, {pr(g['fees'])}, applied to total revenues (display)"
        else:
            # ── an outlook without fees or revenues: the latest quarter's growth of the fee lines, as where no guide is in force (the MAR 2020 rule) ──
            fwd = [growth, growth]
            fwd_label, fwd_short, fwd_period, fwd_comment = f"{per} fee growth", f"{per[:2]} fee growth", next_q, own_fees
            ebitda = lambda r: f"Adjusted EBITDA ${r[0]:,.0f}-{r[1]:,.0f} million"
            un = g["units"]
            guide_text = (f"{fy_now} guide ({src_doc}): EPS {eps_rng} {measure}{beside}, system-wide RevPAR {pr(g['revpar'])}, {ebitda(g['aebitda'])}, net unit growth "
                          + (f"about {un[0]:g}%" if un[0] == un[1] else f"{un[0]:g}-{un[1]:g}%")
                          + f"; {g['quarter']}: EPS ${money(g['q_eps'][0])}-{money(g['q_eps'][1])}, RevPAR {revpar_guide}, {ebitda(g['q_aebitda'])}; no fee or revenue guide")
            year_fees = fwd
            year_fees_text = f"{fwd_label} {pr(fwd)}, applied to total revenues (no {fy_now} fee guide in force; display)"
        if g.get("caveat"):
            guide_text += f"; '{g['caveat']}'"
        eps_guide_text = f"The {fy_now} EPS guide \u2014 {eps_rng} {measure} ({src_doc})"
    else:
        # ── no guide in numbers: the last full year in the history stands, and the latest quarter's growth of the guided fee lines (the MAR 2020 rule) ──
        eps_now = round(eps_hist[last_fy], 4)
        stands = f"FY{last_fy % 100:02d}'s ${money(eps_now)} stands"
        why_none = f"the outlook withdrawn ({gone_guide['doc']})" if gone_guide else "no guide in numbers"
        eps_label = f"{fy_e}: {why_none}, {stands}" + "".join(f"; FY{y % 100:02d} was a loss" for y in range(last_fy + 1, cur_fy))
        fwd = [growth, growth]
        fwd_label, fwd_short, fwd_period = f"{per} fee growth", f"{per[:2]} fee growth", next_q
        fwd_comment = own_fees
        guide_text = (f"{fy_now}: " + (f"the outlook withdrawn ({gone_guide['source']}, {gone_guide['published']}: '{gone_guide['withdrawn_quote']}')" if gone_guide else "no guide yet")
                      + ("" if latest["guide"] else f"; the {src_doc} gives no outlook")
                      + (f" but unit growth: '{latest['no_guide_note']}'" if latest.get("no_guide_note") else ""))
        revpar_guide, year_fees = "none in force", fwd
        year_fees_text = f"{fwd_label} {pr(fwd)}, applied to total revenues (no {fy_now} fee guide in force; display)"
        eps_guide_text = f"A numeric {fy_now} EPS guide \u2014 " + (f"withdrawn ({gone_guide['doc']})" if gone_guide else "none yet")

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
    why = (f"{h['words_from']}: " + " ".join(f"'{q}'" for q in h["why_quotes"]) + " The kind is CYCLICAL: the company's own word. The same 10-K says of online travel "
           f"sellers: '{h['ota_quote']}'" + (f"; it names '{h['sharing_quote']}' among its competitors" if h.get("sharing_quote") else ""))
    live = sorted((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of)
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the HLT filings were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += f"; of the live disruption themes, {scopes}: none names a hotel company, so the watch list is empty"
    reads = [r for r in facts["theme_reads"] if r["published"] <= as_of and r["theme"] in live_k]
    for k in sorted({r["theme"] for r in reads}):
        r = [x for x in reads if x["theme"] == k][-1]
        why += f"; {k} read on the {r['doc']} ({r['source']}): {r['reading']}"
    assert all(k == "OFFSHORE" or any(r["theme"] == k for r in reads) for k in live_k), (as_of, "a live theme with no reading")
    stage, watch = "none", []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a hotel company"
    theme_summary = "no theme in the registry is live for a hotel company on this date; none has dated evidence"
    key_tail = ("RevPAR sets the cycle; one\n"
                "  quarter's special items do not.")
    cat3 = f"(3) {eps_guide_text}"
    fcf = f"${h['fcf_b']:.2f}B" if h["fcf_b"] >= 0 else f"$({-h['fcf_b']:.2f})B"   # a negative figure in parentheses, as the filings print it
    fcf += f" ({h['fcf_note']})" if h.get("fcf_note") else ""
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {fcf}: operating cash flow less capital expenditures for property and equipment"

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{fwd_period} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    moved = [x for x in facts.get("listings", []) if x["published"] <= as_of and x["effective"] <= as_of]   # display only (the PEP 2017 encoding)
    assert all(set(x) == LISTING_KEYS for x in moved)
    exchange = moved[-1]["exchange"] if moved else "NYSE"
    assert engine.count("NYSE: HLT") == 1
    engine = engine.replace("NYSE: HLT", f"{exchange}: HLT")
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]   # the latest declared rate, annualized; none declared: 0
    if divs:
        div = divs[-1]
        quarterly = f"{div['quarterly']:.2f}"
        div_line = (f"CONS_DIVIDEND = {div['annual']:.2f}   # ${quarterly} a quarter ({div['note']}): '{div['quote']}' ({div['source']}, "
                    f"{div['published']})")
        div_text, div_tail = f"a dividend of ${div['annual']:.2f} a year (${quarterly} a quarter)", f", dividend ${div['annual']:.2f} a year"
        if not div["annual"]:
            div_text, div_tail = f"the dividend {div['note']} ({div['source']}, {div['published']})", f", the dividend {div['note']}"
    else:
        div_line, div_text, div_tail = "CONS_DIVIDEND = 0.00   # no dividend declared in a filing to date", "no dividend declared to date", ", no dividend"
    progs = [x for x in facts["buyback_programs"] if x["published"] <= as_of]
    capital_return = div_text + (f" and {progs[-1]['text']} ({progs[-1]['source']}, {progs[-1]['published']})" if progs else "")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    balance_tail = f"{div_tail}; net share change in BASE"
    state = {}   # a deal is text while pending (its agreement's filing), then, once closed, until the next vintage
    for x in [x for x in facts["deals"] if x["published"] <= as_of]:
        assert set(x) == DEAL_KEYS and x["status"] in ("planned", "agreed", "approved", "closed"), (x, "needs its encoding first")
        state[x["deal"]] = x
    state = {k: x for k, x in state.items() if x["status"] != "closed" or x["published"] >= h["published"]}
    for x in state.values():
        word = {"planned": "announced", "agreed": "agreed", "approved": "approved by the board", "closed": "closed"}[x["status"]]
        balance_tail += f"; {word}, text only: the {x['deal']} ({x['source']}, {x['published']}: '{x['quote']}')"
    ids = [h["source"]] + h.get("also_sources", []) + [p["source"] for p in prints] + facts["rule_t_sources"]   # rule T's years
    if i > 0:
        ids += [public[i - 1]["source"]]
    ids += [gone_guide["source"]] if gone_guide else []
    ids += [r["source"] for r in reads][-1:] + [x["source"] for x in progs][-1:]
    ids += [facts["listing"]["source"]] + [d["source"] for d in divs[-1:]] + [x["source"] for x in state.values()] + split_ids
    ids += [x["source"] for x in moved]
    ids += [latest["shares_source"]] if latest.get("shares_source") else []
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, Hilton Worldwide Holdings common stock ({exchange}: HLT) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/HLT/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the range {'since the listing' if since else 'of 52 weeks'}, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({listing})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", *DERIVED)}
    r_ = latest["raw"]
    LATEST.update({k: round(r_[k], 4) for k in ("eps_q", "eps_q_prior", "eps_adj", "eps_adj_prior")})
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    activity = (f"Activity: fees and other revenues ${r_['fees_m']:,.0f}M against ${r_['fees_prior_m']:,.0f}M, Adjusted EBITDA ${r_['aebitda_m']:,.0f}M against "
                f"${r_['aebitda_prior_m']:,.0f}M, system-wide RevPAR ${r_['revpar']:.2f} at comparable hotels in constant currency")
    if latest.get("comparison_note"):
        activity += "; " + latest["comparison_note"]
    last_rev_y = max(rev)
    fy_rev, fy_rev_label = rev[last_rev_y] * (1 + sum(year_fees) / 200), year_fees_text
    sh_now = r_["dil_sh_m"]
    franchise_q = f"{per.split()[0]} system-wide RevPAR {latest['revpar_pct']:+.1f}%, fees and other {latest['fees_pct']:+.1f}%"
    R = repr
    gaap_year = h.get("eps_basis") == "GAAP"
    if gaap_year:      # the display check's margin is GAAP with the history's EPS (words only: no rule reads them)
        for a, b in (("net income adjusted for special items as a share of its revenues", "GAAP net income as a share of its revenues"), ("% adjusted net margin", "% net margin")):
            assert engine.count(a) == 1, a
            engine = engine.replace(a, b)
    norm_note = h["normalization"] + h["extended"]
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year excluded"
    basis_note = "".join(f"; prices before {x['effective']} are those traded, with {x['name']} in, times {round(1 / x['split_ratio'])} for the reverse split" for x in dists)
    head = f'''#!/usr/bin/env python3
"""
HLT Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exchange}: HLT)  ·  {"Hotel management and franchising, owned and leased hotels" + ("" if dists else ", and timeshare")}
Generated by retro/build_hlt.py from retro/facts/HLT.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "HLT"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); hotel signals")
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
CURRENT_PRICE   = {close:.2f}   # USD, {exchange} close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days){basis_note}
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
CHECK_NET_MARGIN = {h["adj_net_margin"]}   # net income {"attributable to stockholders (GAAP)" if gaap_year else "adjusted for special items"} on revenues, FY{h["check_year"] % 100:02d}, as its Q4 release prints them
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Adjusted EBITDA margin change"
KIND_TEXT     = "A hotel company"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} guide ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
RVP_GUIDE_TEXT  = {R(revpar_guide)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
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
    hlt, spx = trading_days("HLT"), trading_days("^GSPC")
    assert min(hlt) == facts["series_start"], (min(hlt), "Yahoo's HLT series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in hlt.items() if k <= d})
    # before the first release's week: the gate's own weekly dates (no model can exist there); from it the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, PRE_PRINT_END), spx) if r0 <= PRE_PRINT_END else [])
                         + (earnings_weeks(max(r0, "2014-02-24"), r1, sorted(spx), facts["prints"]) if r1 > PRE_PRINT_END else []))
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
