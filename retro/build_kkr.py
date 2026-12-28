#!/usr/bin/env python3
"""
KKR (KKR & Co. L.P.) retrospective builder: the buildability gate, then the models of the dates that pass it (retro/README.md, "KKR").

    python3 retro/build_kkr.py --weekly 2008-01-01 2013-12-31        # 2008-01-04 .. 2011-02-18 refused with their reasons, 2011-02-24 .. built
    python3 retro/build_kkr.py --gate-md                             # rewrite staging/retrospective/KKR/GATE.md (every range)
    python3 retro/build_kkr.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's KKR gate test)
    python3 retro/build_kkr.py 2012-06-29                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/KKR/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS in the history its own filings public on that date publish (the listing rule of AVGO, V, KMI, CTVA, LYB, META, MRNA,
PM, DOW and AWK; another issuer's history is never substituted):
  (1) price: Yahoo's KKR series starts on 2010-07-15, the first day the common units of KKR & Co. L.P. traded on the New York Stock
      Exchange. No KKR security traded on a U.S. exchange before; KKR Private Equity Investors (KKR Guernsey, Euronext Amsterdam), KKR
      Financial Holdings (NYSE: KFN) and the private KKR funds are other issuers and are never substituted;
  (2) anchor: the latest history vintage public on the date (the listing prospectus of 2010-07-07, then the FY2010-FY2012 10-Ks),
      extended by a Q4 release's year until the 10-K. The common units date from the Transactions of 2009-10-01: the prospectus prints no
      earnings per common unit for any year ('Historically, KKR's business was conducted through multiple entities for which there was no
      single holding entity'; its pro forma figures are unused), and the 2010 releases and 10-Qs print per-unit figures for the quarter
      from October 1, 2009 and the 2010 quarters only, not a year (the CTVA 2017 rule). The Q4 2010 release (2011-02-23, before the open)
      is the first filing that prints a full year: FY2010 $1.62.
So 2008-01-04 .. 2011-02-18 are refused and the first weekly date that passes is 2011-02-24 (the first trading day after the release).

The model (method r2, the LYB, MRNA, DOW and AWK new-listing code path; retro/README.md, "KKR"). For each date that passes the gate:
  1. the history (above), the prints public on AS_OF that guide a year after it (a Q4 print guides the next year);
  2. every market statistic from Yahoo's daily prices truncated at AS_OF (no split or distribution: the close is the price as traded);
     the P/E window runs from the listing (2010-07-15), up to ten years, and an excluded year's own days leave it;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/kkr_engine.py.tmpl).
EPS is GAAP diluted net income attributable to KKR & Co. L.P. per common unit (the company's economic net income per adjusted unit is
pre-tax of the noncontrolling interests, on all units, and also removes the recurring non-cash equity-based charges and intangible
amortization: unused). No filing guides revenue, EPS or a margin ('we do not intend to provide earnings guidance'), so the last full
year's EPS stands (the rollover rule), BASE is the latest quarter's GAAP fees growth plus the net buyback (common unit issuance reads as
dilution), and there is no guided margin step. The distribution is the latest declared rate (a quarter's, times four).
(2022-2026, KKR's last range; retro/README.md, "KKR 2022-2026"): the 2022-05-31 Reorganization's holding company is a second successor
issuer (text only; the KKR Holdings units reach BASE through the diluted count); from 2022 the history holds the ten fiscal years to the
latest one; FY2022, a GAAP loss, is excluded as the latest year and then stays a gap; from the FY2023 10-K ENERGY_TRANSITION is on the
watch list on KKR's own climate transition words (text only); the repurchase program's increments are text.
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading
day after its 'published' date (a Friday release before the open dates its own Friday).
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

FACTS = os.path.join(HERE, "facts", "KKR.json")
ENGINE = os.path.join(HERE, "templates", "kkr_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "KKR")
SYMBOL = "KKR"
GATE_RANGES = [("2008-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-12-24")]
LAST_BUILT = "2026-12-24"     # the fact sheet holds the filings to 2026-12-28, the last complete week read ("KKR 2026 (gap fill)"): later dates need its extension first
TEN_YEARS_FROM = "2022-01-01"   # (2022-2026) the history holds the ten fiscal years to the latest one ("Adding dates"); earlier dates as built
SUCCESSORS = {"KK77": "2018-07-02", "KK105": "2022-06-01"}   # the 2018 conversion and the 2022 Reorganization (text only)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"fees": (-204, -73, 59, 110), "aum": (-17, -9, -1, 8), "fre": (-107, -58, -10, 39), "fpaum": (-7, -1, 4, 9),
                     "frem": (-3530, -2080, -630, 830)}
RULE_T_KEYS = {"fees": (1, False), "aum": (1, False), "fre": (1, False), "fpaum": (1, False), "frem": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "fees_b", "fees_pct", "aum_b", "aum_pct",
              "fpaum_pct", "fre_pct", "fre_margin", "fre_margin_bp", "eps_basis", "next_print", "fy_actual", "labels", "recast",
              "figures_check", "basis_note"}
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}   # the live themes the 2010-2026 filings were read for
READ_BY_VINTAGE = {"ECOMMERCE", "STREAMING", "ENERGY_TRANSITION"}   # read on each 2013-2016 10-K's own words (`theme_reads`)


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def rule_t(rt, keys=RULE_T_KEYS):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
    the worst; rounded half up to whole percent (points) and to 10 bp."""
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


def check_rule_t_values(facts):
    """Re-derive rule T's annual changes from the first vintage (the listing prospectus) and its segment and AUM inputs."""
    v = facts["history_vintages"][0]
    assert all(facts["rule_t"][k]["source"] == v["source"] for k in RULE_T_KEYS)
    per = {int(y): p for y, p in v["periods"].items()}
    seg = {int(y): p for y, p in facts["rule_t_inputs"]["segment_totals"].items()}
    aum = {int(y): p for y, p in facts["rule_t_inputs"]["aum"].items()}
    for y in range(min(per) + 1, max(per) + 1):
        assert abs(facts["rule_t"]["fees"]["values"][str(y)] - round((per[y]["revenue_k"] / per[y - 1]["revenue_k"] - 1) * 100, 2)) < 1e-9
    for y in (2008, 2009):
        want = {"aum": round((aum[y]["aum_k"] / aum[y - 1]["aum_k"] - 1) * 100, 2),
                "fpaum": round((aum[y]["fpaum_k"] / aum[y - 1]["fpaum_k"] - 1) * 100, 2),
                "fre": round((seg[y]["fre_k"] - seg[y - 1]["fre_k"]) / abs(seg[y - 1]["fre_k"]) * 100, 2),
                "frem": round((seg[y]["fre_k"] / seg[y]["fees_k"] - seg[y - 1]["fre_k"] / seg[y - 1]["fees_k"]) * 1e4, 1)}
        for k, w in want.items():
            assert abs(facts["rule_t"][k]["values"][str(y)] - w) < 1e-9, (k, y)


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    g = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    fm, fm0 = r["fre_k"] / r["sfees_k"] * 100, r["fre_prior_k"] / r["sfees_prior_k"] * 100
    want = {"fees_pct": g(r["fees_prior_k"], r["fees_k"]), "aum_pct": g(r["aum_prior_k"], r["aum_k"]),
            "fpaum_pct": g(r["fpaum_prior_k"], r["fpaum_k"]),
            "fre_pct": round(round((r["fre_k"] - r["fre_prior_k"]) / abs(r["fre_prior_k"]) * 100, 2), 1),
            "fre_margin": round(fm, 2), "fre_margin_bp": round((fm - fm0) * 100, 1),
            "fees_b": round(r["fees_k"] / 1e6, 4), "aum_b": round(r["aum_k"] / 1e6, 4)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)


def compose(as_of, facts):
    """The history on AS_OF: the latest vintage, a Q4 release's year until its 10-K; the years with earnings per common unit form the
    EPS history (loss years excluded, an excluded year that is not the latest taking the years before it). Returns None when no
    vintage is public."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None
    V = vs[-1]
    per = {int(y): dict(p) for y, p in V["periods"].items()}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    extended = ""
    for p in public:
        a = p.get("fy_actual")
        if a and a["fy"] not in per:                      # the 10-K vintage, once out, wins
            per[a["fy"]] = {"revenue_k": a["revenue_k"], "ni_k": a["ni_k"], "eps_gaap": a["eps_gaap"],
                            "diluted_units_m": a["diluted_units_m"]}
            extended += f", FY{a['fy'] % 100:02d} from {p['source']} ({p['published']})"
    if as_of >= TEN_YEARS_FROM:      # (2022-2026) the ten fiscal years to the latest one, a Q4 print's year included
        per = {y: q for y, q in per.items() if y > max(per) - 10}
    status = {}
    for y, q in sorted(per.items()):
        if q["eps_gaap"] is None:
            continue                                      # no earnings per common unit: not a year of the EPS history
        ok = q["eps_gaap"] > 0
        status[y] = (q["eps_gaap"], ok, None if ok else ("a GAAP loss per share of common stock" if y >= 2018 else
                                                          "a GAAP loss per common unit") + (f" (${q['eps_gaap']:.2f})" if y < 2018 else f" ($({-q['eps_gaap']:.2f}))"),
                     f"GAAP ${q['eps_gaap']:.2f}" if q["eps_gaap"] >= 0 else f"GAAP $({-q['eps_gaap']:.2f})")
    last = max(status) if status else None
    # an excluded year that is not the latest takes the years before it only where no kept year precedes it (the history's first
    # years, the MU FY2003 rule); a loss after a kept year was excluded as the latest year and stays a gap (the MU 2010-2013, NEM,
    # INTC and MRNA encoding; (2022-2026) FY2022, the first KKR loss after a kept year)
    cut = max([y for y, s in status.items() if not s[1] and y < last and not any(status[z][1] for z in status if z < y)],
              default=None) if status else None
    years = [y for y in sorted(status) if cut is None or y > cut]
    kept = {y: status[y][0] for y in years if status[y][1]}
    excluded = {y: status[y][2] for y in years if not status[y][1]}
    return {"V": V, "per": per, "status": status, "cut": cut, "years": years, "kept": kept, "excluded": excluded,
            "extended": extended, "public": public}


def gate(as_of, facts, kkr):
    """The reasons a date cannot be built (empty: it passes the gate)."""
    why = []
    if as_of not in kkr:
        why.append(f"no KKR close on {as_of}: Yahoo's KKR series starts on {facts['series_start']}, the first day the common units of "
                   "KKR & Co. L.P. traded on the New York Stock Exchange (no KKR security traded on a U.S. exchange before; KKR Private "
                   "Equity Investors in Amsterdam, KKR Financial Holdings and the KKR funds are other issuers and are not substituted)")
    h = compose(as_of, facts)
    if h is None:
        why.append(f"no history of KKR & Co. L.P.'s own in a filing public on {as_of} (the listing prospectus is dated "
                   f"{facts['history_vintages'][0]['published']})")
    elif not h["kept"]:
        V = h["V"]
        why.append(f"no full year of earnings per common unit in the history public on {as_of} ({V['source']}, the {V['kind']} of "
                   f"{V['published']}): the common units date from the Transactions of 2009-10-01, the years before print none "
                   f"('{facts['pre_transaction_quote']['quote']}'; the prospectus's pro forma figures are unused)"
                   + (", and the per-unit figures the earnings releases public by then print are for quarters, not a year (the CTVA "
                      "2017 rule)" if h["public"] else ""))
    if as_of > LAST_BUILT:
        why.append(f"after {LAST_BUILT}: the fact sheet holds the filings to {LAST_BUILT} (extend it first)")
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# KKR: the buildability gate\n\nGenerated by `retro/build_kkr.py --gate-md` (retro/README.md, \"KKR\"). Each weekly date "
                 "and the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). The dates take "
                 "each ISO week's last trading day, or in a week with an earnings release the first trading day after it.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused"
                     + ("; nothing written\n" if not n_pass else "\n"))
        fh.write("```\n")


def forward(as_of, facts, latest, cur_fy, V=None):
    """BASE's revenue input: no numeric revenue guide in any filing of the range, so the latest quarter's GAAP fees growth.
    Returns (lo, hi, label, short, period, guide line)."""
    assert not [g for g in facts["guides"] if g["published"] <= as_of], (as_of, "a guide needs its encoding first")
    fy_now = f"FY{cur_fy % 100:02d}"
    lo = hi = latest["fees_pct"]
    ng = (V or {}).get("no_guide_words")     # (2022-2026) from the FY2023 10-K the no-guidance sentence is gone: the generator's words
    return lo, hi, f"no {fy_now} revenue guide in numbers, {latest['quarter']} GAAP fees", \
        f"{latest['quarter'][:2]} fees", latest["quarter"], (
            f"{fy_now}: no revenue, EPS or margin guide in numbers (BASE takes {latest['quarter']} GAAP fees growth): "
            + (ng if ng else f"'{(V or {}).get('no_guide_quote', facts['no_guide_note'])}'"))


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not [e for e in chart.get("events", {}).get("splits", {}).values()
                if dt.datetime.utcfromtimestamp(e["date"]).date().isoformat() <= as_of], "a Yahoo split factor needs its encoding first"
    assert not [x for x in facts["splits"] + facts["distributions"] if x["published"] <= as_of], \
        "a split or distribution needs its encoding first"
    # (2018-2021) the company's name from the 8-K of its publication; a later company name or successor needs its encoding first
    renames = [x for x in facts["company_names"] if x["published"] <= as_of]
    assert all(x["company"] == "KKR & Co. Inc." and x["source"] == "KK77" for x in renames), "a company name needs its encoding first"
    succ = [x for x in facts.get("successor_issuers", []) if x["published"] <= as_of]
    assert all(SUCCESSORS.get(x["source"]) == x["published"] and x["symbol"] == SYMBOL and x["company"] == "KKR & Co. Inc."
               for x in succ), "a successor issuer needs its encoding first"
    assert min(raw) == facts["series_start"]
    px = raw                                            # no split or distribution: Yahoo's close is the price as traded
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    h = compose(as_of, facts)
    assert h and h["kept"], (as_of, "the gate passed with no history")
    V, per, public = h["V"], h["per"], h["public"]
    first_fy = max(per) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the FY{max(per)} history is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    prev_p = public[i - 1] if i > 0 else None
    prev_seg = (prev_p["fees_pct"], prev_p["quarter"]) if prev_p else (None, "none")
    eps_hist, excluded = h["kept"], h["excluded"]
    cur_fy = max(per) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing, so the last full year's EPS stands ──
    excluded_tail = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy) if y in excluded)
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s ${money(eps_now)} ({h['status'][last_fy][3]}) stands" + excluded_tail
    lo, hi, fwd_label, fwd_short, fwd_period, guide_text = forward(as_of, facts, latest, cur_fy, V)
    fwd = [lo, hi]

    # ── market statistics, prices truncated at AS_OF, from the listing (the listing rule) ──
    start = facts["listing_date"]
    days = sorted(d for d in px if start <= d <= as_of)
    close = px[as_of][2]
    yr = [d for d in px if minus_years(as_of, 1) < d <= as_of and d >= facts["listing_date"]]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = sorted(d for d in yr if d in spx)
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)
    window = [d for d in days if d > minus_years(as_of, 10)]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert window, (as_of, "an empty P/E window")
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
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
    dq = V["durability_quotes"]
    why = (f"FY{max(per) % 100:02d} history ({V['source']}, the {V['kind']}): {V['no_cyclical']}, so the kind is DURABLE (label "
           f"only; the CHTR and NFLX reading of a 'cyclical' that names the environment): an alternative asset manager whose fees, "
           f"carried interest and principal investments ride the markets: '{dq[0]}' '{dq[1]}'")
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the KKR filings were not read for", live_k)
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    words = "'offshore', 'outsourcing' or 'cloud'" if "CLOUD" in live_k else "'offshore' or 'outsourcing'"
    stage, watch, factors = "none", [], []
    if not set(live_k) & READ_BY_VINTAGE:
        why += (f"; of the live disruption themes, {scopes}: none names an asset manager (the {V['kind']} does not use the words "
                f"{words}, asserted)")
        sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers an alternative asset manager"
        theme_summary = "no theme in the registry is live for an alternative asset manager on this date; none has dated evidence"
    elif "OFFSHORE" in V.get("theme_reads", {}):     # (2018-2021) every live theme read on the vintage's own words
        reads = V["theme_reads"]
        assert set(live_k) <= set(reads), (as_of, V["source"], "a live theme the vintage was not read for")
        why += f"; of the live disruption themes, {scopes}" + "".join(f"; {k}: {reads[k]}" for k in live_k)
        sig_name = "Disruption theme: none on the watch list"
        trigger = ("ENERGY_TRANSITION is in scope through the energy funds' oil and gas properties; no KKR filing names a transition "
                   "that strands them, so no dated evidence")
        theme_summary = ("ENERGY_TRANSITION is in scope through the energy funds' oil and gas properties, with no dated evidence of a "
                         "transition in KKR's filings; no other live theme covers an alternative asset manager")
        if "ENERGY_TRANSITION" in live_k and V.get("et_watch_quote"):
            # (2022-2026) from the FY2023 10-K KKR names climate transition risks to its own investments, which include the energy
            # funds' oil and natural gas properties: on the watch list, company-acknowledged, no market read (the XOM, SO, KMI and LYB
            # rule); no factor pair, so only text changes
            val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else
                        "near its own median")
            stage = "transition"
            watch = [{"theme": "ENERGY_TRANSITION", "status": "live, company-acknowledged; no market read",
                      "reason": (f"Live: KKR's own {V['kind']} says '{V['et_watch_quote']}' Its energy funds and balance sheet hold oil "
                                 f"and natural gas properties. The stock trades at {close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file "
                                 "as DISRUPTION_EXPOSED (ENERGY_TRANSITION) only if dated evidence shows the market pricing "
                                 "decarbonisation of KKR's energy holdings specifically.")}]
            sig_name = "Energy transition: the energy funds' oil and gas properties"
            trigger = ("Climate legislation and the shift to a lower-carbon economy cut the value of the oil and natural gas properties "
                       "KKR's energy funds hold")
            theme_summary = ("the energy transition is live and company-acknowledged (KKR names climate transition risks to its "
                             "investments); no dated evidence ties the multiple to it; no other live theme covers an alternative asset "
                             "manager")
    else:     # ECOMMERCE, STREAMING and ENERGY_TRANSITION are read on the vintage's own words (retro/README.md, "KKR 2014-2017")
        reads = V.get("theme_reads", {})
        assert set(live_k) & READ_BY_VINTAGE <= set(reads), (as_of, V["source"], "a live theme the vintage was not read for")
        why += (f"; of the live disruption themes, {scopes}: OFFSHORE and CLOUD name no asset manager (the {V['kind']} does not use "
                f"the words {words}, asserted)" + "".join(f"; {k}: {reads[k]}" for k in live_k if k in READ_BY_VINTAGE))
        if "ENERGY_TRANSITION" in live_k:
            sig_name = "Disruption theme: none on the watch list"
            trigger = ("ENERGY_TRANSITION is in scope through the energy funds' oil and gas properties; no KKR filing names it, "
                       "so no dated evidence")
            theme_summary = ("ENERGY_TRANSITION is in scope through the energy funds' oil and gas properties, with no dated evidence "
                             "in KKR's filings; no other live theme covers an alternative asset manager")
        else:
            sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers an alternative asset manager"
            theme_summary = "no theme in the registry is live for an alternative asset manager on this date; none has dated evidence"
    key_tail = ("Carried interest and principal investments are marked to\n"
                "  market every quarter, so GAAP earnings swing with the portfolio.")
    cat3 = f"(3) The {fy_now} outlook — {fwd_label}"
    cat4 = (f"(4) Fee-paying capital — FPAUM {latest['fpaum_pct']:+.1f}% and AUM {latest['aum_pct']:+.1f}% in {latest['quarter']}: "
            "fund-raising against realizations")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # a print dated AS_OF: public before that close only if released before the open
        assert "(before the open)" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"])
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    if renames:
        company = renames[-1]["company"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    div = divs[-1]
    dividend = round(div["per_unit_q"] * 4, 2)
    dk = div.get("kind", "distribution")      # (2018-2021) a dividend per share of the corporation from the Q2 2018 release
    pp = f"${div['per_unit_q']:.3f}".rstrip("0") if round(div["per_unit_q"], 2) != div["per_unit_q"] else f"${div['per_unit_q']:.2f}"
    div_line = (f"CONS_DIVIDEND = {dividend:.2f}   # {pp} a quarter, the latest declared {dk}, times four: "
                f"'{div['quote']}' ({div['source']})")
    balance = f"{dk} ${dividend:.2f} a year at the latest declared rate; the earnings and {dk}s vary with realizations"
    if div.get("policy"):     # from the Q3 2015 release: a fixed quarterly amount under the stated policy
        balance = f"{dk} ${dividend:.2f} a year at the latest declared rate; the {dk} policy: '{div['policy']}'"
    capital = (f"a ${dividend:.2f} distribution a year at the latest rate; no unit repurchases; KKR Holdings exchanges and equity "
               "awards add common units, which reach BASE through the diluted count")
    bbs = [b for b in facts.get("buyback_programs", []) if b["published"] <= as_of]
    if bbs and ("increase_m" in bbs[-1] or "auto_increase_m" in bbs[-1]):     # (2026) increments to the program, then an automatic one
        b_ = bbs[-1]
        what = (f"the repurchase program increased by ${b_['increase_m']:,} million" if "increase_m" in b_ else
                f"the repurchase program amended to add ${b_['auto_increase_m']:,} million automatically when $50 million or less remains")
        capital = (f"a ${dividend:.2f} {dk} a year at the latest rate; {what} ('{b_['quote']}', {b_['source']}); repurchases, equity awards "
                   "and stock issues reach BASE through the diluted count")
    elif bbs and "available_m" in bbs[-1]:      # (2018-2021) the program's available amount, raised to $500 million
        capital = (f"a ${dividend:.2f} {dk} a year at the latest rate; the repurchase program's available amount raised to "
                   f"${bbs[-1]['available_m']:,} million ('{bbs[-1]['quote']}', {bbs[-1]['source']}); repurchases, "
                   + ("" if as_of >= SUCCESSORS["KK105"] else "KKR Holdings exchanges, ")
                   + "equity awards and stock issues reach BASE through the diluted count")
    elif bbs:
        capital = (f"a ${dividend:.2f} distribution a year at the latest rate; unit repurchases authorized to ${bbs[-1]['total_m']:,} "
                   f"million ('{bbs[-1]['quote']}', {bbs[-1]['source']}); repurchases, KKR Holdings exchanges and equity awards reach "
                   "BASE through the diluted count")
    carried = sorted({q["carried_from"] for q in V["periods"].values() if q.get("carried_from")})
    ids = [V["source"]] + carried + [p["source"] for p in prints] + ([prev_p["source"]] if prev_p else []) + [div["source"]] + \
        [b["source"] for b in bbs[-1:]]
    ids += [x["source"] for x in renames[-1:]]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} (NYSE: KKR) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/KKR/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "fees_b", "fees_pct", "aum_b", "aum_pct", "fpaum_pct", "fre_pct", "fre_margin", "fre_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {y: round(per[y]["revenue_k"] / 1e6, 4) for y in sorted(per)}
    shares = {y: per[y]["diluted_units_m"] for y in sorted(per) if per[y]["diluted_units_m"] is not None}
    # the EPS check's margin: the last kept year's net income attributable to KKR & Co. L.P. on its fees (after taxes and the
    # noncontrolling interests, so no tax rate is applied)
    chk = round(per[last_fy]["ni_k"] / per[last_fy]["revenue_k"] * 100, 2)
    # (2018-2021) from the FY2018 10-K the history's revenue line is Item 6's total revenues, and the net income the common
    # stockholders' of KKR & Co. Inc.; the earlier models keep their words
    rev_word = "total revenues" if V["revenue_note"].startswith("total revenues") else "fees"
    ni_who = "KKR & Co. Inc. common stockholders" if "KKR & Co. Inc." in V["eps_basis"] else "KKR & Co. L.P."
    r_ = latest["raw"]
    mm = lambda v: f"${v / 1000:,.1f}M" if v >= 0 else f"$({-v / 1000:,.1f})M"     # a loss in parentheses, as the releases print it
    activity = (f"Activity: fees (GAAP) {mm(r_['fees_k'])} vs {mm(r_['fees_prior_k'])}; segment total fees {mm(r_['sfees_k'])} vs "
                f"{mm(r_['sfees_prior_k'])}; fee related earnings {mm(r_['fre_k'])} vs {mm(r_['fre_prior_k'])}; net income attributable to "
                f"KKR & Co. L.P. {mm(r_['ni_k'])} vs {mm(r_['ni_prior_k'])}; AUM ${r_['aum_k'] / 1e6:.1f}B vs ${r_['aum_prior_k'] / 1e6:.1f}B")
    if latest.get("labels"):     # the 2014-2017 releases: each line by the release's own label, the recast year-ago figures named
        lab = latest["labels"]
        activity = (f"Activity: {lab['fees']} (GAAP) {mm(r_['fees_k'])} vs {mm(r_['fees_prior_k'])}; segment {lab['sfees']} "
                    f"{mm(r_['sfees_k'])} vs {mm(r_['sfees_prior_k'])}; fee related earnings {mm(r_['fre_k'])} vs {mm(r_['fre_prior_k'])}; "
                    f"{lab['ni']} {mm(r_['ni_k'])} vs {mm(r_['ni_prior_k'])}; AUM ${r_['aum_k'] / 1e6:.1f}B vs "
                    f"${r_['aum_prior_k'] / 1e6:.1f}B" + (f" (the year-ago {', '.join(latest['recast'])} as this release recasts them)"
                                                          if latest.get("recast") else ""))
    if latest.get("basis_note"):     # (2021) Global Atlantic in the figures as published, the release's own note
        activity += f"; '{latest['basis_note']}' (its Insurance segment's revenues are outside '{latest['labels']['fees']}')"
    if latest.get("figures_check"):
        activity += f"; {latest['figures_check']['note']}"
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    ry = sorted(rev)
    g_ = (rev[ry[-1]] / rev[ry[-2]] - 1) * 100 if len(ry) > 1 and ry[-2] == ry[-1] - 1 else None
    franchise = (f"Franchise: FY{max(per) % 100:02d} fees " + (f"{g_:+.1f}%" if g_ is not None else "(no prior year in the history)")
                 + f"; {latest['quarter'].split()[0]} AUM ${latest['aum_b']:.1f}B ({latest['aum_pct']:+.1f}%), fee related earnings margin "
                 f"{latest['fre_margin']:.1f}% of segment fees")
    q4 = max((p for p in public if p.get("fy_actual")), key=lambda p: p["fy_actual"]["fy"])
    groups = [(n, round(v / 1e6, 4), None) for n, v in q4["fy_actual"]["segment_fees"]]
    groups_basis = f"FY{q4['fy_actual']['fy']} segment total fees ({q4['source']})"
    R = repr
    issuer_note = (f"{succ[-1]['company']} ({succ[-1]['exchange']}: {succ[-1]['symbol']}) is the successor registrant from "
                   f"{succ[-1]['effective']} ('{succ[-1]['quote']}' '{succ[-1]['conversion_quote']}', {succ[-1]['source']}); one share for "
                   "each common unit, so the price series, the per-share history and the filings carry on unchanged") if succ else ""
    if succ and succ[-1]["source"] == "KK105":     # (2022-2026) the Reorganization's holding company, one share for each share
        issuer_note = (f"{succ[-1]['company']} ({succ[-1]['exchange']}: {succ[-1]['symbol']}) is the successor issuer from "
                       f"{succ[-1]['effective']} ('{succ[-1]['quote']}' '{succ[-1]['conversion_quote']}', {succ[-1]['source']}); one share "
                       "for each share, so the price series, the per-share history and the filings carry on unchanged; in the "
                       f"Reorganization '{succ[-1]['holdings_quote']}', so the KKR Holdings units reach BASE through the diluted count")
    norm_note = (V["eps_basis"] + "; " + "; ".join(f"FY{y} {h['status'][y][3]}" for y in h["years"])
                 + (f"; extended{h['extended']}" if h["extended"] else ""))
    if carried:
        norm_note += "; " + ", ".join(f"FY{y} carried from {q['carried_from']}" for y, q in sorted(V["periods"].items())
                                      if q.get("carried_from"))
    for p in public:
        t_ = (p.get("fy_actual") or {}).get("one_off_test")
        if t_ and p["fy_actual"]["fy"] in h["years"]:
            norm_note += f"; FY{p['fy_actual']['fy']} kept ({p['source']}): {t_['why']}"
    head = f'''#!/usr/bin/env python3
"""
KKR Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: KKR)  ·  alternative asset manager
Generated by retro/build_kkr.py from retro/facts/KKR.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "KKR"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); alternative asset manager signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day) ──────────
CURRENT_PRICE   = {close:.2f}   # USD, NYSE close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # 1-yr realized, daily log returns (from the listing while under a year)
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the last 52 weeks, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({V["source"]}, vintage {V["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
REVENUE_HIST  = {R(rev)}   # {rev_word}, USD bn; {V["revenue_note"]}, every year the vintage prints
SHARES_HIST   = {R({y: round(v, 3) for y, v in shares.items()})}   # {V["shares_note"]}, millions
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(f"FY{max(per) % 100:02d}")}
PREV_FY_MARGIN = {chk}   # FY{last_fy % 100:02d} net income attributable to {ni_who} on {rev_word}, % (no margin guide: unused)
CHECK_PRETAX_MARGIN = {chk}   # FY{last_fy % 100:02d}'s net income attributable to {ni_who} on {rev_word}, the last year in the EPS history
TAX_RATE      = 0.0   # the check's margin is after taxes and the noncontrolling interests
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Fee related earnings margin chg"
KIND_TEXT     = "An alternative asset manager"
EPS_Q_BASIS   = {R(latest["eps_basis"])}

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (no revenue guide in numbers: the latest quarter's GAAP fees growth)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {chk}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(r_["dil_units"] / 1e9, 6)!r}   # diluted weighted average {"common units" if "per common unit" in latest["eps_basis"] else "shares"}, bn ({latest["quarter"]})
GROUPS          = {R(groups)}
GROUPS_BASIS    = {R(groups_basis)}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(balance)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital)}
THEME_FACTORS   = {R(factors)}
THEME_SIGNAL_NAME    = {R(sig_name)}
THEME_SIGNAL_TRIGGER = {R(trigger)}
THEME_SUMMARY        = {R(theme_summary)}
KEY_TRIGGER_TAIL     = {R(key_tail)}
CATALYST_3      = {R(cat3)}
CATALYST_4      = {R(cat4)}
''' + (f"ISSUER_NOTE     = {R(issuer_note)}\n" if succ else "")
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, latest["quarter"], stage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    kkr, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(kkr) == facts["series_start"], (min(kkr), "Yahoo's KKR series no longer starts where the fact sheet says")
    g = lambda d: gate(d, facts, {k: c for k, c in kkr.items() if k <= d})
    wk = lambda r0, r1: earnings_weeks(r0, r1, sorted(spx), facts["prints"])
    if a.gate_md:
        secs = [[(d, g(d)) for d in wk(s, e)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    rng = a.check or a.weekly
    dates = list(a.dates) + (wk(*rng) if rng else [])
    dates = sorted(set(dates))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    passing, refused = [], {}
    for d in dates:
        why = g(d)
        (refused.__setitem__(d, why) if why else passing.append(d))
    if a.check:
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    raw, spx3 = (load_series(SYMBOL), load_series("^GSPC")) if passing else (None, None)
    built = 0
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        else:
            tag, q, stage = build(d, facts, raw, spx3, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q:<8}  theme evidence: {stage}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; {built} built")


if __name__ == "__main__":
    main()
