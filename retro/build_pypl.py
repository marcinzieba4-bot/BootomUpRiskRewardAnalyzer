#!/usr/bin/env python3
"""
PYPL (PayPal Holdings, Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_pypl.py --weekly 2008-01-01 2015-12-31        # every date refused, with its reason (retro/README.md, "PYPL")
    python3 retro/build_pypl.py --weekly 2016-01-01 2017-12-31        # 4 refused (2016-01-08 .. 2016-01-22), 101 built (2016-01-29 .. 2017-12-29)
    python3 retro/build_pypl.py --weekly 2018-01-01 2021-12-31        # 209 built (2018-01-05 .. 2021-12-31; retro/README.md, "PYPL 2018-2021")
    python3 retro/build_pypl.py --weekly 2022-01-01 2026-11-27        # 256 built (2022-01-07 .. 2026-11-27; retro/README.md, "PYPL 2022-2026")
    python3 retro/build_pypl.py --gate-md                             # rewrite staging/retrospective/PYPL/GATE.md (every range)
    python3 retro/build_pypl.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's PYPL gate test)
    python3 retro/build_pypl.py --pro-forma --weekly START END        # sensitivity only: the Form 10's pro forma EPS counted (writes nothing)
    python3 retro/build_pypl.py 2016-01-29                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PYPL/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB and TRGP; a predecessor's or parent's history is never substituted: CTVA, KMI):
  (1) price: PayPal Holdings' common stock traded "regular way" on NASDAQ from 2015-07-20 (the FY2015 10-K); Yahoo's PYPL series
      starts on 2015-07-06 with the when-issued days, which are not read (the CTVA rule); before them PayPal was eBay Inc.'s payments
      business, and eBay's prices are never substituted;
  (2) anchor: the latest Form 10 or 10-K vintage public on the date, extended by a Q4 release's full year (and the prior year it
      prints) until the 10-K; a period counts as a year only if it is twelve months, and only a positive per-share figure the filing
      publishes as the company's own EPS can anchor a P/E. The Form 10 prints no historical EPS ("Historical basic and diluted earnings
      per share are not presented"), only a pro forma 2014 figure ($0.31), never used (the CTVA, CHTR and FANG rule); the 10-Qs give
      quarters. The Q4 2015 release (accepted 2016-01-27 16:17 ET, dated 2016-01-28) is the first filing with a full year of PayPal's
      own GAAP EPS: FY2015 $1.00 diluted, so the first weekly date that passes is 2016-01-29.

The model (method r2; retro/README.md, "PYPL"). For each date that passes the gate:
  1. the latest vintage public on AS_OF (the Form 10, the FY2015 and FY2016 10-Ks), the prints public on AS_OF that guide a year after
     it, and the Q4 release's year from its release until the 10-K;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, from the listing (no split or distribution: the close is the
     price as traded); the P/E window runs from 2015-07-20, up to ten years; under a year after the listing the 52-week statistics
     are those since the listing (the AVGO rule);
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/pypl_engine.py.tmpl).
EPS is GAAP diluted EPS, each year from the latest filing that reports it (the years before the separation on the shares distributed on
2015-07-17, as the 10-Ks publish them): PayPal's non-GAAP EPS also removes stock-based compensation and acquired-intangible amortization,
which recur (the AVGO, PFE, V and CTVA rule). FY2014 ($0.34) is distorted (the $646M tax charge on foreign earnings no longer
indefinitely reinvested exceeds its $419M net income, the AAPL FY2002 test) with no figure excluding only it, so it is excluded and the
years before it leave with it (the MU FY2003 and NEM FY2001 rule): the history starts with FY2015. Current-FY EPS is the midpoint of the
latest GAAP EPS range for the current fiscal year; BASE is the latest next-quarter FX-neutral revenue growth range's midpoint (method r2's
local-currency guide, as the release states it) plus the net buyback; the fiscal-year revenue range in dollars sizes the segment bridge;
PayPal guides no GAAP margin (its operating margin guides are non-GAAP, which also remove recurring items), so there is no margin step.
2018-2021 (retro/README.md, "PYPL 2018-2021"): the FY2017-FY2020 10-Ks are four more vintages (each 10-K's five years), every year GAAP and
kept (the one-off test on each Q4 release's listed items; the gains and losses on strategic investments recur); a guide stated as a point
('~$3.20') is a one-value range, a fiscal-year GAAP EPS guide stated as growth converts on the last full year's GAAP EPS ('eps_gaap_growth',
the UPS rule), the Q1 2020 release's withdrawal of the 2020 guidance leaves the year without a guide ('withdrawn': the last full year's
EPS stands until the next fiscal-year guide), a next-quarter guide given only at spot rates (Q3 and Q4 2021) is BASE as stated (no
FX-neutral rate to prefer), and with no fiscal-year revenue range in dollars the segment bridge sizes the year from the guided growth at
spot on the last full year (else the next quarter's). CRYPTO is live from 2020-10-21 and its scope names payments networks and remittance:
from that date the 10-K in force puts it on the watch list on its own words, and from the FY2020 10-K, which names PayPal's own
cryptocurrency service, with a factor pair that nets to zero (the V encoding); EV's scope names no payments business.
2022-2026 (retro/README.md, "PYPL 2022-2026"): the FY2021-FY2025 10-Ks are five more vintages, each reserving Item 6, so three years from
each statement of income and the earlier years carried from the latest earlier vintage that reports each ('carried'), the ten fiscal
years to the latest one (the history is cut to them, which changes no earlier model); every year GAAP and kept (the one-off test on each
Q4 release's listed items; the strategic investment marks recur; the non-GAAP methodology of 2024 includes stock-based compensation but
still removes the recurring amortization of acquired intangibles). A fiscal-year EPS guide in words only ('Mid-single digit decline',
'eps_words') gives no field, so the last full year's EPS stands until a numeric guide (the withdrawal's encoding). A next-quarter
revenue guide in words ('Mid-single-digit', 'rev_words') or none at all ('rev_none', from the Q4 2024 release) gives no BASE input, and
with no fiscal-year revenue guide in numbers either, BASE is the latest quarter's net revenue growth on an FX-neutral basis as the release
states it ('sales_fxn_pct'; method r2's fallback, the NKE and PEP rule) plus the net buyback, and the segment bridge sizes the year at
the latest quarter's reported growth on the last full year (display). The dividend initiated with the Q3 2025 release (2025-10-28,
$0.14 a quarter) is the latest declared rate, annualized ('dividends'). GENAI (live 2022-11-30) and GLP1 (live 2023-08-08) name no
payments business: out of scope, the 10-Ks' AI words quoted ('ai_quote', text only) and GLP-1 absent (asserted). From Q1 2024 the releases
are dated the day they are filed before the open.
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading
day after its 'published' date (to 2023 every release was accepted after the close and is dated the next trading day; from Q1 2024 each
is filed before the open and dated that day, so the weekly date is the next trading day).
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

FACTS = os.path.join(HERE, "facts", "PYPL.json")
ENGINE = os.path.join(HERE, "templates", "pypl_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PYPL")
SYMBOL = "PYPL"
GATE_RANGES = [("2008-01-01", "2015-12-31"), ("2016-01-01", "2017-12-29"), ("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-11-27")]
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"tpv": (22, 24, 25, 26), "accounts": (8, 10, 13, 16), "revenue": (11, 15, 19, 28),
                     "txn_margin": (-230, -190, -150, -30), "op_margin": (-150, -40, 70, 320)}
RULE_T_KEYS = {"tpv": (1, False), "accounts": (1, False), "revenue": (1, False), "txn_margin": (10, False), "op_margin": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "tpv_pct",
              "accounts_pct", "txn_margin", "txn_margin_bp", "op_margin", "op_margin_bp", "next_print", "guide", "fy_actual",
              "figures_source", "sales_fxn_pct"}
GUIDE_KEYS = {"fy", "quotes", "eps_gaap", "fy_rev_fxn", "fy_rev_spot", "fy_rev_usd_b", "q_guide", "basis_quote", "withdrawn",
              "eps_gaap_growth", "eps_gaap_base", "eps_words"}
Q_GUIDE_KEYS = {"quarter", "rev_fxn", "rev_spot", "rev_usd_b", "eps_gaap", "eps_gaap_growth", "eps_gaap_base", "rev_words", "rev_none",
                "eps_words"}
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}   # the themes read for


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
    """The full years the Q4 releases public on AS_OF print (the release's year and the prior year), for years the vintage lacks."""
    out = {}
    have = {k for k, p in v["periods"].items() if p["months"] == 12 and p["eps_diluted"] is not None}
    for p in facts["prints"]:
        a = p.get("fy_actual")
        if a and p["published"] <= as_of and p["published"] > v["published"]:
            for y in (a["prior_year"], a):
                if str(y["fy"]) not in have:
                    out[str(y["fy"])] = (y["eps_gaap"], y["one_off_test"], p["quarter"], p["source"], p["published"])
    return out


def gate(as_of, facts, pypl, pro_forma=False):
    """The reasons a date cannot be built (empty: it passes the gate). pro_forma=True is the sensitivity, never the rule."""
    why = []
    lst = facts["listing"]["first_trading_day"]
    if as_of < lst:
        why.append(f"no PYPL close as traded: PayPal Holdings' common stock began regular-way trading on NASDAQ on {lst}"
                   + ("(Yahoo's when-issued days from 2015-07-06 are not read)" if as_of >= facts["series_start"] else
                      "; before it PayPal was eBay Inc.'s payments business, and eBay's prices are never substituted"))
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why + ["no PayPal Holdings filing in the fact sheet is public: the company was incorporated in January 2015 and filed its "
                      "Form 10 on 2015-02-25 (its final amendment, the first in the sheet, on 2015-06-26)"]
    v = vs[-1]
    years = {k: p for k, p in v["periods"].items() if p["months"] == 12}
    eps = lambda p: p["eps_diluted"] if p["eps_diluted"] is not None else (p["eps_pro_forma"] if pro_forma else None)
    kept = {k: eps(p) for k, p in years.items() if eps(p) is not None and eps(p) > 0}
    kept.update({k: e for k, (e, t, *_) in q4_years(as_of, facts, v).items() if e > 0})
    if not kept:
        doc = v["fy_label"] if v["kind"] != "10-K" else f"{v['fy_label']} 10-K"
        pf = "; ".join(f"{k} pro forma {p['eps_pro_forma']:.2f} not used" for k, p in sorted(years.items()) if p["eps_pro_forma"] is not None)
        why.append(f"no full year of PayPal's own EPS in the {doc} ({v['source']}, {v['published']}): '{v['eps_basis']}' ({pf}); "
                   "the 10-Qs since give quarters only")
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# PYPL: the buildability gate\n\nGenerated by `retro/build_pypl.py --gate-md` (retro/README.md, \"PYPL\"). Each weekly "
                 "date and the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). 2008-2015 take "
                 "each ISO week's last trading day; from 2016 the dates are the builder's (in an earnings week, the first trading day "
                 "after the release).\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused"
                     + ("; nothing written\n" if not n_pass else "\n"))
        fh.write("```\n")


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    the worst; rounded half up to whole percent and to 10 bp."""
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


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["guide"]) <= GUIDE_KEYS, (p["quarter"], sorted(set(p["guide"]) - GUIDE_KEYS), "a guide field with no encoding yet")
    assert set(p["guide"].get("q_guide", {})) <= Q_GUIDE_KEYS, (p["quarter"], "a quarter guide field with no encoding yet")
    g = p["guide"]
    if g.get("eps_gaap_growth"):   # a growth guide must convert on its stated base exactly
        b = g["eps_gaap_base"][1]
        assert g["eps_gaap"] == [round(b * (1 + x / 100), 4) for x in g["eps_gaap_growth"]], p["quarter"]
    assert ("withdrawn" in g or "eps_words" in g) == (g["eps_gaap"] is None), \
        (p["quarter"], "only a withdrawal or a guide in words leaves a print without a fiscal-year EPS guide")
    qg = g.get("q_guide", {"rev_spot": "the Q3 2015 release guides FY2015 only"})
    assert (qg["rev_spot"] is None) == ("rev_words" in qg or "rev_none" in qg), (p["quarter"], "a quarter guide needs numbers, words or none")
    if qg["rev_spot"] is None:
        assert "sales_fxn_pct" in p, (p["quarter"], "no numeric revenue guide: BASE needs the release's FX-neutral growth")
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    tm = lambda rv, t, l: (rv - t - l) / rv * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "tpv_pct": pct(r["tpv_prior_m"], r["tpv_m"]), "accounts_pct": pct(r["accounts_prior_m"], r["accounts_m"]),
            "txn_margin": round(tm(r["rev_m"], r["te_m"], r["tl_m"]), 2),
            "txn_margin_bp": round((tm(r["rev_m"], r["te_m"], r["tl_m"]) - tm(r["rev_prior_m"], r["te_prior_m"], r["tl_prior_m"])) * 100, 1),
            "op_margin": round(r["oi_m"] / r["rev_m"] * 100, 2),
            "op_margin_bp": round((r["oi_m"] / r["rev_m"] - r["oi_prior_m"] / r["rev_prior_m"]) * 10000, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    a = p.get("fy_actual")
    if a:
        for t in (a["one_off_test"], a["prior_year"]["one_off_test"]):
            ch, be, ni = t["listed_charges_m"], t["listed_benefits_m"], t["net_income_m"]
            assert t["loss"] == (t["eps_gaap"] <= 0) and t["distorted"] == ((ch > ni if ch >= be else be > ni - be) and not t["loss"])
            assert t["kept"] == (not t["loss"] and not t["distorted"]), p["quarter"]


def history(as_of, facts):
    """The latest vintage public on AS_OF, extended by the Q4 releases' years until their 10-K."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    h = json.loads(json.dumps(vs[-1]))
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    h["extended"] = ""
    for y, (e, t, q, src, pub) in sorted(q4_years(as_of, facts, vs[-1]).items()):
        a = next(p["fy_actual"] for p in public if p["source"] == src)
        if t["kept"]:
            h["eps_normalized"] = {**h["eps_normalized"], y: e}
        elif t["distorted"]:
            h["eps_excluded"] = {**h["eps_excluded"], y: (
                f"distorted in the {q} release (the 10-K's figures replace it): ${t['listed_charges_m']:,.0f}M of listed one-off "
                f"charges (the 'Other certain significant gains, losses, or charges' of ${t['items_m']['other_significant']:,.0f}M "
                f"among them) against ${t['net_income_m']:,.0f}M of net income (GAAP ${e:.2f} diluted); no figure excludes only the "
                "one-offs (the non-GAAP EPS also removes stock-based compensation and amortization, which recur)")}
        else:
            h["eps_excluded"] = {**h["eps_excluded"], y: f"a GAAP loss, ${e:.2f} diluted, in the {q} release"}
        if int(y) == a["fy"]:
            h["revenue_usd_b"] = {k: v for k, v in {**h["revenue_usd_b"], y: a["revenue_usd_b"]}.items() if int(k) > a["fy"] - 10}
            h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
            h["prev_fy_op_margin"] = a["op_margin"]
            h["check_pretax_margin"], h["check_year"] = a["pretax_margin"], a["fy"]
            h["tax_rate"] = a["tax_rate"]
            h["prev_fy_sales_growth"] = a["sales_growth"]
            h["fcf_b"], h["fcf_label"] = round(a["fcf_m"] / 1000, 3), f"FY{a['fy'] % 100:02d}"
            h["fy_label"] = f"FY{a['fy'] % 100:02d}"
            h["extended"] += f", FY{y[2:]} from {src} ({pub})"
    # the ten fiscal years to the latest one (from 2022 the vintages hold up to eleven while a Q4 release extends them; no earlier
    # model holds more than seven, so none changes)
    top = max(int(k) for k in h["eps_normalized"])
    for key in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        h[key] = {k: v for k, v in h[key].items() if int(k) > top - 10}
    # an excluded year takes the years before it out of the EPS history (the MU FY2003 rule; FY2014 here)
    if h["eps_excluded"]:
        cut = max(int(k) for k in h["eps_excluded"])
        h["eps_normalized"] = {k: v for k, v in h["eps_normalized"].items() if int(k) > cut}
    if h["kind"] != "10-K":   # the Form 10's own model fields stand in where the Q4 release adds none
        h["normalization"] = ("GAAP diluted EPS from the Q4 release (the Form 10 prints none); FY2014 excluded (the $646M tax charge "
                              "exceeds its $419M net income)")
        h["groups_basis"] = h["groups_basis"]
    assert h["eps_normalized"], (as_of, "the gate passed with no year in the EPS history")
    return h, public


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    listing = facts["listing"]["first_trading_day"]
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"] and not facts["distributions"], \
        "a split or distribution needs its encoding first"
    assert min(raw) == facts["series_start"]
    px = {d: v for d, v in raw.items() if d >= listing}   # no split or distribution: the close as traded; when-issued days dropped
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    assert not [e for e in facts["events"] if e["published"] <= as_of], "an event needs its encoding first"
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]   # (PYPL 2022-2026) the latest declared rate, annualized
    h, public = history(as_of, facts)
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    prints = [p for p in public if p["fy"] + (1 if p["q"] == 4 else 0) >= cur_fy]
    if not prints:
        sys.exit(f"{as_of}: no print guiding FY{cur_fy} is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev_seg = (public[i - 1]["tpv_pct"], public[i - 1]["quarter"])
    g = latest["guide"]
    assert g["fy"] == cur_fy and "q_guide" in g, (as_of, latest["quarter"], "the latest print must guide the current year and quarter")
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"

    # ── current-FY EPS: the latest GAAP EPS guide's midpoint (a point is a one-value range; a growth guide converted on its stated
    # base); a withdrawn year has none, so the last full year's EPS stands until the next fiscal-year guide ──
    _r = lambda v: f"{v[0]:g}%" if v[0] == v[1] else f"{v[0]:g}-{v[1]:g}%"
    _d = lambda v, k=2: f"${v[0]:.{k}f}" if v[0] == v[1] else f"${v[0]:.{k}f}-{v[1]:.{k}f}"
    if g["eps_gaap"] is None and "eps_words" in g:   # a guide in words gives no field: the last full year's EPS stands
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: GAAP EPS guided in words only ('{g['eps_words']}', {latest['quarter']} release): no field; "
                     f"FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
    elif g["eps_gaap"] is None:
        eps_now = eps_hist[last_fy]
        eps_label = (f"{fy_e}: no GAAP EPS guide (the {latest['quarter']} release withdraws the {cur_fy} guidance); "
                     f"FY{last_fy % 100:02d}'s ${money(eps_now)} stands")
    elif g.get("eps_gaap_growth"):
        eps_now = round(sum(g["eps_gaap"]) / 2, 4)
        eps_label = (f"{fy_e}: GAAP EPS guide {_r(g['eps_gaap_growth'])} growth on {g['eps_gaap_base'][0]}'s "
                     f"${g['eps_gaap_base'][1]:.2f} ({latest['quarter']} release), ${money(eps_now)}")
    else:
        eps_now = round(sum(g["eps_gaap"]) / 2, 4)
        eps_label = (f"{fy_e}: GAAP EPS guide {_d(g['eps_gaap'])} ({latest['quarter']} release)"
                     + (f", midpoint ${money(eps_now)}" if g["eps_gaap"][0] != g["eps_gaap"][1] else ""))
    qg = g["q_guide"]
    if qg["rev_fxn"] is not None:
        fwd = list(qg["rev_fxn"])
        fwd_label, fwd_short, fwd_period = (f"{qg['quarter']} revenue guide, FX-neutral", f"{qg['quarter'][:2]} guide (FXN)", qg["quarter"])
    elif qg["rev_spot"] is None:   # (PYPL 2022-2026) no numeric revenue guide (words or none) and no fiscal-year one: the latest
        # quarter's net revenue growth, FX-neutral as the release states it (method r2's fallback)
        assert not g.get("fy_rev_fxn"), (as_of, "a fiscal-year revenue guide in numbers comes before the latest quarter")
        fwd = [latest["sales_fxn_pct"]] * 2
        why_q = (f"its {qg['quarter']} revenue guide is in words ('{qg['rev_words']}')" if "rev_words" in qg else
                 f"no {qg['quarter']} revenue guide")
        fwd_label, fwd_short, fwd_period = (f"{latest['quarter']} net revenue growth, FX-neutral as stated ({latest['quarter']} release: "
                                            f"{why_q})", f"{latest['quarter'][:2]} growth (FXN)", qg["quarter"])
    else:   # the release guides the quarter at spot rates only (Q3 and Q4 2021): BASE as stated
        fwd = list(qg["rev_spot"])
        fwd_label, fwd_short, fwd_period = (f"{qg['quarter']} revenue guide, at spot (no FX-neutral rate given)",
                                            f"{qg['quarter'][:2]} guide (spot)", qg["quarter"])
    fwd_comment = ("next-quarter net revenue growth guide, FX-neutral (the release's own rates)" if qg["rev_spot"] is not None else
                   "no numeric revenue guide: the latest quarter's net revenue growth, FX-neutral as the release states it")
    fy_rev_part = ("revenue " + (f"{_d(g['fy_rev_usd_b'], 3)}B (" if g["fy_rev_usd_b"] else "(")
                   + f"{_r(g['fy_rev_spot'])} at spot, {_r(g['fy_rev_fxn'])} FX-neutral), " if g.get("fy_rev_spot") else
                   "no revenue guide, ")
    fy_part = (f"{fy_now} guidance withdrawn ({latest['quarter']} release: '{g['withdrawn']}')" if "withdrawn" in g else
               f"{fy_now} guide ({latest['quarter']} release): {fy_rev_part}GAAP EPS "
               + (f"in words only ('{g['eps_words']}')" if "eps_words" in g else
                  f"{_r(g['eps_gaap_growth'])} growth on {g['eps_gaap_base'][0]}'s ${g['eps_gaap_base'][1]:.2f}" if g.get("eps_gaap_growth")
                  else _d(g["eps_gaap"])))
    q_eps = (f"GAAP EPS {_r(qg['eps_gaap_growth'])} on {qg['eps_gaap_base'][0]}'s ${qg['eps_gaap_base'][1]:.2f}" if qg.get("eps_gaap_growth")
             else f"GAAP EPS in words ('{qg['eps_words']}')" if "eps_words" in qg else f"GAAP EPS {_d(qg['eps_gaap'])}")
    q_rev = ("revenue " + (f"{_d(qg['rev_usd_b'], 3)}B (" if qg["rev_usd_b"] else "(") + f"{_r(qg['rev_spot'])} at spot"
             + (f", {_r(qg['rev_fxn'])} FX-neutral" if qg["rev_fxn"] else "") + ")" if qg["rev_spot"] is not None else
             f"revenue in words ('{qg['rev_words']}')" if "rev_words" in qg else "no revenue guide")
    guide_text = (f"{fy_part}; {qg['quarter']}: {q_rev}, {q_eps}; no GAAP margin guide (non-GAAP EPS and margins display only)")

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
    bq = h["business_quote"]
    why = (f"{h['fy_label']} filing ({h['source']}): PayPal{':' if bq.startswith('Our ') else ''} '{bq}' Risk factor: '{h['competition_quote']}' "
           "The kind is DURABLE: no PayPal filing calls the business cyclical")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the PYPL filings were not read for", live_k)
    out_scope = [(k, sc) for _, k, sc in live if k != "CRYPTO"]
    for k in ("GENAI", "GLP1"):   # (PYPL 2022-2026) read on the vintage's own words before either is listed as out of scope
        if k in live_k:
            assert h.get("ai_quote" if k == "GENAI" else "glp1_absent"), (as_of, k, "the vintage needs its reading")
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (k, sc) in enumerate(out_scope))
    crypto_live = "CRYPTO" in live_k
    why += (f"; of the live disruption themes, {scopes}: none names a digital payments platform (ECOMMERCE's online shift is the "
            "volume PayPal processes, not a substitute for it)" + ("" if crypto_live else ", so the watch list is empty"))
    if "EV" in live_k:
        assert h.get("ev_absent"), (as_of, "the vintage names electric vehicles: read it for EV first")
        why += f"; no PayPal 10-K names electric vehicles ({h['fy_label']} 10-K read; EV text only)"
    if h.get("cloud_quote") and "cloud" in h["cloud_quote"]:
        why += f"; the {h['fy_label']} 10-K names cloud computing only among its own suppliers ('{h['cloud_quote']}'; text only)"
    if "GENAI" in live_k:
        why += (f"; the {h['fy_label']} 10-K's own AI words: '{h['ai_quote']}' (GENAI's scope names no payments business; text only)")
    if "GLP1" in live_k:
        why += f"; no PayPal 10-K names GLP-1 drugs ({h['fy_label']} 10-K read; GLP1 text only)"
    watch, factors, stage = [], [], "none"
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a digital payments platform"
    theme_summary = "no theme in the registry is live for a digital payments platform on this date; none has dated evidence"
    # (PYPL 2018-2021) CRYPTO is live from 2020-10-21 and its scope names payments networks and remittance: from that date the 10-K in
    # force puts it on the watch list on its own words ('crypto_quote': virtual currency providers among PayPal's competitors),
    # company-acknowledged, with no market read; from the FY2020 10-K, which names PayPal's own cryptocurrency service
    # ('crypto_own_quote'), a factor pair is added that nets to zero (the V encoding). The theme signal stays at 2/4: only text changes
    if crypto_live:
        cr = retro_tool.load_taxonomy()["themes"]["CRYPTO"]
        assert h.get("crypto_quote"), (as_of, "CRYPTO is live: the vintage needs its crypto reading")
        pe_pct_word = "a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median"
        own = h.get("crypto_own_quote")
        stage = "crypto"
        watch = [{"theme": "CRYPTO", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: PayPal's own {h['fy_label']} 10-K names among its competitors '{h['crypto_quote']}'"
                             + (f" It names a crypto service of its own: '{own}'" if own else "")
                             + f" The stock trades at {close / eps_now:.1f}x {fy_e_s} — {pe_pct_word}. Re-file as DISRUPTION_EXPOSED "
                             "(CRYPTO) only if dated evidence shows the market pricing crypto disintermediation of PayPal specifically.")}]
        if own:
            factors = [(f"Crypto: PayPal's own buy, hold and sell service ({h['fy_label']} 10-K)", 0.2, 0.10),
                       (f"Crypto competition ({h['fy_label']} 10-K): virtual currencies among PayPal's competitors", -0.2, 0.10)]
        sig_name = "Crypto: disintermediation of digital payments"
        trigger = "Payments move to crypto rails that bypass PayPal faster than PayPal links them to its own"
        theme_summary = "crypto is live and company-acknowledged; no dated evidence ties the multiple to it"
        why += (f"; CRYPTO is live (from {cr['live_from']}) and its scope names payments networks and remittance ('{cr['scope']}'): the "
                "10-K's words put it on the watch list, company-acknowledged, with no dated evidence that the market prices it for PayPal")
    key_tail = ("Competition is the company's own named risk; the bear needs volume and\n"
                "  accounts to slow together, not one quarter's take rate.")
    if "eps_words" in g:
        cat3 = (f"(3) The {fy_now} guide — GAAP EPS in words only ('{g['eps_words']}', {latest['quarter']} release); a numeric guide "
                "resets the anchor")
    elif g["eps_gaap"] is None:
        cat3 = f"(3) The {fy_now} guidance — withdrawn in the {latest['quarter']} release; the next fiscal-year guide resets the anchor"
    elif not g.get("eps_gaap_growth") and g["fy_rev_usd_b"] and g["eps_gaap"][0] != g["eps_gaap"][1]:
        cat3 = (f"(3) The {fy_now} guide — GAAP EPS ${g['eps_gaap'][0]:.2f}-{g['eps_gaap'][1]:.2f}, revenue "
                f"${g['fy_rev_usd_b'][0]:.2f}-{g['fy_rev_usd_b'][1]:.2f}B ({_r(g['fy_rev_fxn'])} FX-neutral)")
    else:
        cat3 = (f"(3) The {fy_now} guide — GAAP EPS "
                + (f"{_r(g['eps_gaap_growth'])} growth on {g['eps_gaap_base'][0]}'s ${g['eps_gaap_base'][1]:.2f}" if g.get("eps_gaap_growth")
                   else _d(g["eps_gaap"]))
                + (", revenue " + (f"{_d(g['fy_rev_usd_b'])}B (" if g["fy_rev_usd_b"] else "(") + f"{_r(g['fy_rev_fxn'])} FX-neutral)"
                   if g.get("fy_rev_fxn") else ", no revenue guide"))
    cat4 = f"(4) Free cash flow — {h['fcf_label']} ${h['fcf_b']:.2f}B: operating cash flow less purchases of property and equipment"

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
    else:
        div_line = f"CONS_DIVIDEND = 0.00   # no dividend: '{nd['quote']}' ({nd['source']}, {nd['published']})"
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    buy_txt = ("net share change in BASE" if len(shares) > 1 else "one share count since the separation: no net buyback yet")
    balance_tail = (f", dividend ${div['annual']:.2f} a year; {buy_txt}" if div else f", no dividend; {buy_txt}")
    capital_return = (f"a dividend of ${div['annual']:.2f} a year (${div['quarterly']:.2f} a quarter, initiated with the Q3 2025 results); "
                      "share repurchases as each release reports them" if div else
                      "no dividend; share repurchases as each release reports them" if as_of >= "2018-02-01" else
                      "no dividend; share repurchases under the $2 billion program announced with the Q4 2015 results"
                      if as_of >= "2016-01-28" else "no dividend")
    vint_src = h["source"]
    ids = [vint_src] + [x for p in prints for x in [p["source"]] + ([p["figures_source"]] if p.get("figures_source") else [])] + [
        public[i - 1]["source"]] + ([public[i - 1]["figures_source"]] if public[i - 1].get("figures_source") else []) + [
        facts["listing"]["source"] if facts["listing"]["published"] <= as_of else vint_src, div["source"] if div else nd["source"]]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, PayPal Holdings, Inc. common stock (NASDAQ: PYPL) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/PYPL/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the {vol_span} range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({listing}; the when-issued days before it not read)"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "tpv_pct", "accounts_pct", "txn_margin", "txn_margin_bp",
                   "op_margin", "op_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    r_ = latest["raw"]
    activity = (f"Activity: TPV ${r_['tpv_m']:,.0f}M vs ${r_['tpv_prior_m']:,.0f}M; active customer accounts {r_['accounts_m']:.0f}M vs "
                f"{r_['accounts_prior_m']:.0f}M; transaction expense ${r_['te_m']:,.0f}M and transaction and loan losses ${r_['tl_m']:,.0f}M "
                f"on net revenues ${r_['rev_m']:,.0f}M; EPS GAAP, diluted")
    last_rev_y = max(rev)
    if g.get("fy_rev_usd_b"):
        fy_rev = sum(g["fy_rev_usd_b"]) / 2
        fy_rev_label = (f"the {fy_now} guide {_d(g['fy_rev_usd_b'], 3)}B" + (", midpoint" if g["fy_rev_usd_b"][0] != g["fy_rev_usd_b"][1] else "")
                        + f" ({latest['quarter']} release)")
    elif g.get("fy_rev_spot"):   # growth only: the guided growth at spot on the last full year
        fy_rev = rev[last_rev_y] * (1 + sum(g["fy_rev_spot"]) / 200)
        fy_rev_label = f"the {fy_now} guide's {_r(g['fy_rev_spot'])} growth at spot on FY{last_rev_y % 100:02d} ({latest['quarter']} release)"
    elif qg["rev_spot"] is None:   # (PYPL 2022-2026) no revenue guide in numbers: the latest quarter's reported growth on the last full
        # year (display only)
        fy_rev = rev[last_rev_y] * (1 + latest["sales_pct"] / 100)
        fy_rev_label = (f"no {fy_now} revenue guide in numbers: the {latest['quarter']} reported growth "
                        f"({latest['sales_pct']:+.1f}%) on FY{last_rev_y % 100:02d}")
    else:   # the year's guidance withdrawn: the next quarter's guided growth at spot, carried over the year (display only)
        fy_rev = rev[last_rev_y] * (1 + sum(qg["rev_spot"]) / 200)
        fy_rev_label = (f"no {fy_now} revenue guide (withdrawn): the {qg['quarter']} guide's {_r(qg['rev_spot'])} at spot on "
                        f"FY{last_rev_y % 100:02d}")
    franchise_q = f"{latest['quarter'].split()[0]} TPV {latest['tpv_pct']:+.1f}%, active accounts {latest['accounts_pct']:+.1f}%"
    R = repr
    norm_note = h["normalization"] + (f"; extended{h['extended']}" if h["extended"] else "")
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items()))
    head = f'''#!/usr/bin/env python3
"""
PYPL Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NASDAQ: PYPL)  ·  Digital payments platform (PayPal, Braintree, Venmo, Xoom)
Generated by retro/build_pypl.py from retro/facts/PYPL.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "PYPL"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); digital payments signals")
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
LISTING_DATE    = "{listing}"   # first regular-way trading day (NASDAQ)
CURRENT_PRICE   = {close:.2f}   # USD, NASDAQ close {as_of}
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

# ── FACTS: company history ({vint_src}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
EPS_EXCLUDED  = {R(sorted(excluded))}   # {excl_note}
REVENUE_HIST  = {R(rev)}   # net revenues, USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_op_margin"]}   # GAAP operating margin of {h["fy_label"]}
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s pre-tax margin (income before income taxes on net revenues)
TAX_RATE      = {h["tax_rate"]}   # FY{h["check_year"] % 100:02d}'s income tax expense on income before income taxes
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "A digital payments platform"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no GAAP margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_op_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["raw"]["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} net revenues {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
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
    ap.add_argument("--pro-forma", action="store_true", help="sensitivity: count the Form 10's pro forma EPS (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    pypl, spx = trading_days("PYPL"), trading_days("^GSPC")
    assert min(pypl) == facts["series_start"], (min(pypl), "Yahoo's PYPL series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in pypl.items() if k <= d}, a.pro_forma)
    # 2008-2015: the gate's own weekly dates (no PYPL model can exist there); from 2016 the builder's earnings-week dates
    wk = lambda r0, r1: (weekly_dates(r0, r1, spx) if r1 < "2016-01-01" else earnings_weeks(r0, r1, sorted(spx), facts["prints"]))
    if a.gate_md:
        assert not a.pro_forma, "GATE.md is the rule's result, never the sensitivity's"
        secs = [[(d, g(d)) for d in wk(r0, r1)] for r0, r1 in GATE_RANGES]
        os.makedirs(a.out, exist_ok=True)
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: {sum(len(x) for x in secs)} dates, {sum(1 for x in secs for _, w in x if w)} refused")
        return
    rng = a.check or a.weekly
    dates = list(a.dates)
    if rng:
        r0, r1 = rng
        dates += (wk(r0, min(r1, "2015-12-31")) if r0 < "2016-01-01" else []) + (wk(max(r0, "2016-01-01"), r1) if r1 >= "2016-01-01" else [])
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
        elif a.check or a.pro_forma:
            print(f"{d}  passes the gate")
        else:
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built"
          + (" (sensitivity: pro forma per-share figures counted as EPS)" if a.pro_forma else ""))


if __name__ == "__main__":
    main()
