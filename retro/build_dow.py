#!/usr/bin/env python3
"""
DOW (Dow Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it (retro/README.md, "DOW").

    python3 retro/build_dow.py --weekly 2008-01-01 2021-12-31        # 2008-01-04 .. 2019-07-19 refused with their reasons, 2019-07-26 .. built
    python3 retro/build_dow.py --weekly 2022-01-01 2026-11-27        # DOW 2022-2026: all 256 built
    python3 retro/build_dow.py --gate-md                             # rewrite staging/retrospective/DOW/GATE.md (every range)
    python3 retro/build_dow.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's DOW gate test)
    python3 retro/build_dow.py 2020-03-20                            # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/DOW/<AS_OF>

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB, META and MRNA; a predecessor's history or another issuer's stock is never substituted: KMI, CTVA, LYB, TRGP,
PYPL, META, MRNA):
  (1) price: Yahoo's DOW series is Dow Inc.'s common stock from 2019-03-20 (when-issued trading, not read: the CTVA reading); regular-way
      trading began on 2019-04-02 (the listing). The Dow Chemical Company's stock, which traded as NYSE: DOW until the 2017-08-31 merger
      with DuPont, is a different issuer's (CIK 29915) and Yahoo serves no price of it under DOW; DowDuPont's stock is not Dow Inc.'s either;
  (2) anchor: the latest history vintage public on the date, extended by a Q4 release's year until the 10-K. The Form 10 prints only pro
      forma EPS of the shares to be distributed (not used: the CTVA, CHTR, FANG and PYPL rule) and Historical Dow's per-TDCC-share EPS
      (another issuer's shares), the Q1 2019 10-Q none, and the Q1 2019 release is DowDuPont's Materials Science Division; the first
      full year of Dow Inc.'s own EPS is the 8-K of 2019-07-25 (accepted 17:00 ET, so dated 2019-07-26) recasting the FY2018 10-K: FY2018
      $3.80 diluted from continuing operations.
So 2008-01-04 .. 2019-07-19 are refused and the first weekly date that passes is 2019-07-26 (the week of the Q2 2019 release, before
the open on 2019-07-25: the first trading day after it).

The model (method r2, the LYB and MRNA new-listing code path; retro/README.md, "DOW"). For each date that passes the gate:
  1. the latest history vintage public on AS_OF (the recast 8-K, the FY2019 and FY2020 10-Ks), the prints public on AS_OF that guide a
     year after it, and a Q4 release's year from its release until the 10-K;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF (no split or distribution: the close is the price as traded);
     the P/E window runs from the listing (2019-04-02), up to ten years, and an excluded year's own days leave it;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/dow_engine.py.tmpl).
EPS is GAAP diluted EPS from continuing operations (Dow's Operating EPS also removes restructuring and asset related charges, which recur,
and is published for 2018 and 2019 only pro forma): FY2017 $(1.88) is a loss and takes 2014-2016 with it, so the history starts with
FY2018 $3.80; FY2019 $(2.42) is a loss, excluded as the latest year and then a gap; FY2020 $1.64 is kept. Dow guides no EPS, revenue or
margin in numbers, so the last full year's EPS stands (the rollover rule), BASE is the latest quarter's net sales growth plus the net
buyback, and there is no guided margin step. The dividend is the latest declared rate ($0.70 a quarter).
From 2022 (retro/README.md, "DOW 2022-2026"): the FY2021-FY2025 10-Ks (no Item 6: three statement years each, the rest carried) and
the Q4 releases' years face the AAPL FY2002 test and its mirror on the release's twelve-month significant items, so FY2023 ($0.82,
$1,014M of listed items net after tax against $589M) is excluded as distorted and FY2025 ($(3.70)) as a loss; the one numeric guide
(the 8-K of 2024-09-12: third quarter revenue of approximately $10.6 billion) is BASE against the year-ago quarter until the Q3 2024
print (the NVDA level rule); the dividend is $0.35 a quarter from the Q2 2025 10-Q; the FY2025 10-K's own "cyclical nature" makes the
kind CYCLICAL (label only); GENAI and GLP1 are read on each 10-K's words (text only). Weekly dates: one per ISO week,
the week's last trading day, except in a week with an earnings release, where it is the first trading day after its 'published' date
(2008-01-04 .. 2019-07-19: the gate's ISO-week dates).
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

FACTS = os.path.join(HERE, "facts", "DOW.json")
ENGINE = os.path.join(HERE, "templates", "dow_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "DOW")
SYMBOL = "DOW"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-01", "2026-11-27")]
MODEL_FROM = "2019-07-22"   # from the week of the first print the dates are the builder's (the earnings-week rule)
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sales": (-42, -18, 6, 21), "price": (-20, -8, 4, 9), "volume": (4, 5, 6, 6), "gm": (-50, -30, 0, 30),
                     "ptm": (-3860, -1830, 210, 1340)}
RULE_T_KEYS = {"sales": (1, False), "price": (1, False), "volume": (1, False), "gm": (10, False), "ptm": (10, False)}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "sales_b", "sales_pct", "price_pct",
              "volume_pct", "variance_basis", "variance_note", "gross_margin", "gross_margin_bp", "pretax_margin", "pretax_margin_bp",
              "eps_note", "next_print", "fy_actual", "outlook_words", "outlook_figures"}


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def gate(as_of, facts, dow):
    """The reasons a date cannot be built (empty: it passes the gate)."""
    why = []
    if as_of not in dow:
        why.append(f"no DOW close on {as_of}: Yahoo's DOW series starts on {facts['series_start']} with Dow Inc.'s when-issued "
                   "trading; The Dow Chemical Company's stock (NYSE: DOW to 2017-08-31) is another issuer's and is not substituted")
    elif as_of < facts["listing_date"]:
        why.append(f"no regular-way close on {as_of}: Dow Inc.'s common stock traded when-issued only until regular-way trading began "
                   f"on {facts['listing_date']} (when-issued days are not read)")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        docs = [g for g in facts["gate_documents"] if g["published"] <= as_of]
        # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        why.append("no full year of EPS of Dow Inc.'s own shares in a filing public on " + as_of
                   + ("" if not docs else ": " + "; ".join(f"the {g['kind']} ({g['source']}, {g['published']}): {g['eps']}" for g in docs)))
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# DOW: the buildability gate\n\nGenerated by `retro/build_dow.py --gate-md` (retro/README.md, \"DOW\"). Each weekly date "
                 "and the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). Before 2019-07-22 "
                 "the dates take each ISO week's last trading day; from then they are the builder's (in an earnings week, the first "
                 "trading day after the release).\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused"
                     + ("; nothing written\n" if not n_pass else "\n"))
        fh.write("```\n")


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
    """Re-derive rule T's annual changes from the first vintage's periods (the as-reported Item 6 and statement figures)."""
    v = facts["history_vintages"][0]
    assert v["source"] == facts["rule_t"]["sales"]["source"]
    per = {int(y): p for y, p in v["periods"].items()}
    for y in range(min(per) + 1, max(per) + 1):
        a, b = per[y - 1], per[y]
        assert abs(facts["rule_t"]["sales"]["values"][str(y)] - round((b["net_sales_m"] / a["net_sales_m"] - 1) * 100, 2)) < 1e-9
        assert abs(facts["rule_t"]["ptm"]["values"][str(y)] - round((b["pretax_margin_pct"] - a["pretax_margin_pct"]) * 100, 1)) < 1e-9
        if "cogs_m" in a and "cogs_m" in b:
            g = lambda q: (q["net_sales_m"] - q["cogs_m"]) / q["net_sales_m"] * 100
            assert abs(facts["rule_t"]["gm"]["values"][str(y)] - round((g(b) - g(a)) * 100, 1)) < 1e-9


def check_print(p):
    """Re-derive a print's growth rates and margins from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    r = p["raw"]
    pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
    gm = lambda s, c: (s - c) / s * 100
    want = {"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "gross_margin": round(gm(r["rev_m"], r["cogs_m"]), 2),
            "gross_margin_bp": round((gm(r["rev_m"], r["cogs_m"]) - gm(r["rev_prior_m"], r["cogs_prior_m"])) * 100, 1),
            "pretax_margin": round(r["pti_m"] / r["rev_m"] * 100, 2),
            "pretax_margin_bp": round((r["pti_m"] / r["rev_m"] - r["pti_prior_m"] / r["rev_prior_m"]) * 1e4, 1)}
    for k, v in want.items():
        assert abs(p[k] - v) < 1e-9, (p["quarter"], k, p[k], v)
    assert (p["price_pct"] is None) == (p["volume_pct"] is None) == p["variance_basis"].startswith("compared with pro forma"), p["quarter"]
    a = p.get("fy_actual")
    if a:
        t = a["one_off_test"]
        net, inc = t["net_after_tax_m"], t["income_m"]
        assert abs(t["listed_benefits_after_tax_m"] - t["listed_charges_after_tax_m"] - net) < 0.05, p["quarter"]
        assert t["loss"] == (a["eps_gaap"] <= 0) and t["distorted"] == ((not t["loss"]) and ((-net > inc) if net < 0 else (net > inc - net)))
        assert t["kept"] == (not t["loss"] and not t["distorted"]), p["quarter"]
        assert t["basis"] == "Reported results" or t["loss"], (p["quarter"], "a pro forma table can only describe a loss year")


def history(as_of, facts):
    """The latest history vintage public on AS_OF, extended by the Q4 releases' years until their 10-K."""
    vintages = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    assert vintages, (as_of, "the gate passed with no history vintage")
    h = dict(vintages[-1])
    reported = lambda h: {int(k) for k in h["eps_normalized"]} | {int(k) for k in h["eps_excluded"]}
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    first_fy = max(reported(h)) + 1
    guide_fy = lambda p: p["fy"] + (1 if p["q"] == 4 else 0)
    prints = [p for p in public if guide_fy(p) >= first_fy]
    h["extended"] = ""
    for p in prints:
        a = p.get("fy_actual")
        if a and a["fy"] not in reported(h):          # the 10-K vintage, once out, wins
            y, t = str(a["fy"]), a["one_off_test"]
            if t["kept"]:
                h["eps_normalized"] = {**h["eps_normalized"], y: a["eps_gaap"]}
                h["check_year"] = a["fy"]
                h["check_pretax_margin"] = a["pretax_margin"]
                h["tax_rate"] = round(a["tax_m"] / a["pretax_m"], 4)
            elif p["published"] < "2022-01-01":
                assert t["loss"]
                h["eps_excluded"] = {**h["eps_excluded"], y: (f"a GAAP loss, $({-a['eps_gaap']:.2f}) diluted from continuing "
                                                              f"operations, in the {p['quarter']} release (the 10-K's figures replace "
                                                              "it); the company's figure excluding significant items is published "
                                                              "only pro forma (not used), and the reported EPS is a loss")}
            elif t["loss"]:
                h["eps_excluded"] = {**h["eps_excluded"], y: (f"a GAAP loss, $({-a['eps_gaap']:.2f}) diluted, in the {p['quarter']} "
                                                              "release (the 10-K's figures replace it); the company's Operating EPS "
                                                              "also removes recurring restructuring and asset related charges (not "
                                                              "used), and the reported EPS is a loss")}
            else:
                assert t["distorted"]
                h["eps_excluded"] = {**h["eps_excluded"], y: (f"distorted by the AAPL FY2002 test: the {p['quarter']} release's listed "
                                                              f"significant items net ${-t['net_after_tax_m']:,.0f}M after tax against "
                                                              f"${t['income_m']:,.0f}M of net income available for Dow Inc. common "
                                                              f"stockholders (GAAP ${a['eps_gaap']:.2f}; the 10-K's figures replace "
                                                              "it), and no figure excluding only them on the reported basis "
                                                              "(Operating EPS also removes recurring restructuring charges)")}
            h["revenue_usd_b"] = {**h["revenue_usd_b"], y: a["revenue_usd_b"]}
            h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
            h["prev_fy_pretax_margin"] = a["pretax_margin"]
            h["groups_basis"] = h["groups_basis"] + (f" (the {p['quarter']} release's segment years are pro forma or carry pro forma "
                                                     "comparatives, so the vintage's split stands until the 10-K)"
                                                     if p["published"] < "2022-01-01" else
                                                     f" (the vintage's split stands until the 10-K that follows the {p['quarter']} "
                                                     "release)")
            h["fy_label"] = f"FY{a['fy'] % 100:02d}"
            h["extended"] += f", FY{y[2:]} from {p['source']} ({p['published']})"
    return h, public, prints


def forward(as_of, facts, latest, cur_fy):
    """BASE's revenue input: no numeric revenue guide in any filing of the range, so the latest quarter's net sales growth as reported.
    Returns (lo, hi, label, short, period, guide line)."""
    gs = [g for g in facts["guides"] if g["published"] <= as_of]
    qk = lambda q: (int(q.split()[1]), int(q[1]))
    fy_now = f"FY{cur_fy % 100:02d}"
    for g in [g for g in gs if g["field"]]:
        assert g["kind"] == "q_revenue_level", (as_of, g["source"], "a numeric guide needs its encoding first")
        ya = [p for p in facts["prints"] if p["quarter"] == g["year_ago_quarter"]]
        assert len(ya) == 1 and ya[0]["raw"]["rev_m"] == g["year_ago_m"] and ya[0]["source"] == g["year_ago_source"], g["source"]
    live = [g for g in gs if g["field"] and qk(g["quarter"]) > qk(latest["quarter"])]
    if live:     # a next-quarter revenue level, against the year-ago quarter from its own release (the NVDA level rule)
        g = live[-1]
        lo = hi = round((g["level_b"] * 1000 / g["year_ago_m"] - 1) * 100, 1)
        return lo, hi, (f"{g['quarter']} revenue guide ~${g['level_b']:.1f}B ({g['source']}) vs {g['year_ago_quarter']}'s "
                        f"${g['year_ago_m'] / 1000:.2f}B"), f"{g['quarter'][:2]} revenue guide", g["quarter"], (
            f"{fy_now}: '{g['quote']}' ({g['source']}, {g['published']}): {g['why']}; no fiscal-year revenue, EPS or margin guide "
            f"in numbers; the latest release's outlook is words: '{latest['outlook_words']}...'")
    words = [g for g in gs if g["fy"] == cur_fy and not g["field"]]
    tail = "".join(f"; '{g['quote']}' ({g['source']}: {g['why']})" for g in words)
    lo = hi = latest["sales_pct"]
    return lo, hi, f"no {fy_now} revenue guide in numbers, {latest['quarter']} net sales as reported", \
        f"{latest['quarter'][:2]} net sales", latest["quarter"], (
            f"{fy_now}: no revenue, EPS or margin guide in numbers (BASE takes {latest['quarter']} net sales growth as reported); "
            f"the release's outlook is words: '{latest['outlook_words']}...'" + tail)


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"], "a split or distribution needs its encoding first"
    assert min(raw) == facts["series_start"]
    px = raw                                            # no split or distribution: Yahoo's close is the price as traded
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    check_rule_t_values(facts)
    h, public, prints = history(as_of, facts)
    if not prints:
        sys.exit(f"{as_of}: no quarterly print after the {h['fy_label']} history is in the fact sheet for this date")
    latest = prints[-1]
    i = public.index(latest)
    # the print before it (the Q1 2019 release is DowDuPont's Materials Science Division, with no GAAP statement: n/r on the first dates)
    prev_p = public[i - 1] if i > 0 else None
    prev_seg = (prev_p["sales_pct"], prev_p["quarter"]) if prev_p else (None, "Q1 2019")
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    last_fy = max(eps_hist)
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    nq = latest["q"]
    next_q = f"Q{nq % 4 + 1} {latest['fy'] + (1 if nq == 4 else 0)}"

    # ── current-FY EPS: no EPS guide in any filing, so the last full year's EPS stands ──
    excluded_tail = "".join(f" (FY{y % 100:02d} is excluded: {excluded[y]})" for y in range(last_fy + 1, cur_fy))
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide, FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands" + excluded_tail
    lo, hi, fwd_label, fwd_short, fwd_period, guide_text = forward(as_of, facts, latest, cur_fy)
    fwd = [lo, hi]

    # ── market statistics, prices truncated at AS_OF, from the listing (the listing rule) ──
    start = max(facts["listing_date"], f"{h['history_start']}-01-01")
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
    kind = h.get("durability", "DURABLE")
    if kind == "CYCLICAL":
        why = (f"{h['fy_label']} history ({h['source']}): {h['no_cyclical']}: '{h['cyclical_quote']}', so the kind is CYCLICAL "
               "(label only; the LYB, CB and TMO rule)")
    else:
        why = (f"{h['fy_label']} history ({h['source']}): {h['no_cyclical']}, so the kind is DURABLE (label only; the LLY and AMD rule)"
               + (f"; the FY2020 10-K names the industry's cycle, not the business's: '{h['cycle_quote']}'" if h.get("cycle_quote") else ""))
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}, \
        (as_of, "a live theme the DOW 10-Ks were not read for", live_k)
    assert "theme_quotes" in h or not {"GENAI", "GLP1"} & set(live_k), (as_of, "GENAI and GLP1 are read on the 2022-2026 vintages")
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += (f"; of the live disruption themes, {scopes}: none names a materials science and chemicals producer; Dow holds no "
            f"reserves and no refinery, its feedstocks are bought: '{h['feedstock_quote']}', and its climate words are a "
            f"regulatory and physical risk: '{h['climate_quote']}' (text only)")
    if "ECOMMERCE" in live_k and h.get("ecommerce_quote"):
        why += f"; e-commerce is Dow's own sales channel: '{h['ecommerce_quote']}' (text only)"
    if "theme_quotes" in h:      # the 2022-2026 vintages: each live theme read on the 10-K's own words (text only)
        tq = h["theme_quotes"]
        reading = {"ECOMMERCE": "e-commerce is Dow's own sales channel", "EV": "electric vehicles are an application Dow's "
                   "materials serve, not its own product", "CLOUD": "the cloud appears only as a market for a Dow product",
                   "GENAI": "artificial intelligence appears only as Dow's own information systems and tools or as a source of demand "
                            "for its materials"}
        for k in [k for k in live_k if k in tq]:
            why += f"; {reading[k]}: '{tq[k]}' (text only)"
        gone = [w for w in h["theme_absent"]]
        why += f"; the FY20{h['fy_label'][2:]} 10-K uses none of the words " + ", ".join(f"'{w}'" for w in gone) + " (text only)"
    elif "EV" in live_k or "CRYPTO" in live_k:
        why += "; no 10-K of the range names electric vehicles or cryptocurrency"
    stage, watch, factors = "none", [], []
    sig_name, trigger = "Disruption theme: none in scope", "No live disruption theme covers a materials science and chemicals producer"
    theme_summary = "no theme in the registry is live for a chemicals producer on this date; none has dated evidence"
    key_tail = ("Prices follow oil, feedstock and supply additions, and Dow's\n"
                "  equity affiliates (Sadara, the Kuwait joint ventures) swing with them.")
    cat3 = f"(3) The {fy_now} outlook — {fwd_label}"
    cat4 = (f"(4) Volume and price — volume {('n/r' if latest['volume_pct'] is None else f'{latest['volume_pct']:+.0f}%')} and local "
            f"price {('n/r' if latest['price_pct'] is None else f'{latest['price_pct']:+.0f}%')} in {latest['quarter']}"
            + (" (the release compares with a pro forma year-ago quarter: not used)" if latest["price_pct"] is None else "")
            + ": demand against the price cycle")

    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{next_q} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:   # a print dated AS_OF: public before that close (every DOW release is before the open)
        assert "(before the open)" in same_day[-1]["release_time"], (as_of, same_day[-1]["quarter"])
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    divs = [d for d in facts["dividends"] if d["published"] <= as_of]
    div = divs[-1]
    dividend = round(div["per_share_q"] * 4, 2)
    div_line = (f"CONS_DIVIDEND = {dividend:.2f}   # ${div['per_share_q']:.2f} a quarter, the latest declared rate: '{div['quote']}' "
                f"({div['source']})")
    ids = [h["source"]] + [p["source"] for p in prints] + ([prev_p["source"]] if prev_p else []) + [div["source"]] + \
        [g["source"] for g in facts["guides"] if g["published"] <= as_of and g["fy"] == cur_fy]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": "Yahoo Finance daily prices, Dow Inc. common stock (NYSE: DOW) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/DOW/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution from the listing ({window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    latest_keys = ("quarter", "release", "sales_b", "sales_pct", "price_pct", "volume_pct", "gross_margin", "gross_margin_bp",
                   "pretax_margin", "pretax_margin_bp")
    LATEST = {k: latest[k] for k in latest_keys}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    r_ = latest["raw"]
    mm = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"     # a loss in parentheses, as the releases print it
    activity = (f"Activity: net sales {mm(r_['rev_m'])} vs {mm(r_['rev_prior_m'])}; cost of sales {mm(r_['cogs_m'])} vs "
                f"{mm(r_['cogs_prior_m'])}; R&D and SG&A {mm(r_['rd_m'] + r_['sga_m'])} vs {mm(r_['rd_prior_m'] + r_['sga_prior_m'])}; "
                f"income (loss) before income taxes {mm(r_['pti_m'])} vs {mm(r_['pti_prior_m'])}; EPS GAAP, diluted; "
                f"the release's own words: '{latest['eps_note']}'")
    fy_rev = rev[max(rev)] * (1 + sum(fwd) / 2 / 100)
    fy_rev_label = f"{fwd_label}, applied to the year"
    ry = sorted(rev)
    g_ = (rev[ry[-1]] / rev[ry[-2]] - 1) * 100 if len(ry) > 1 and ry[-2] == ry[-1] - 1 else None
    franchise = (f"Franchise: {h['fy_label']} net sales " + (f"{g_:+.1f}%" if g_ is not None else "(no prior year in the history)")
                 + f"; {latest['quarter'].split()[0]} net sales {latest['sales_pct']:+.1f}%, gross margin {latest['gross_margin']:.1f}%")
    R = repr
    norm_note = h["normalization"] + f"; {h['history_start_note']}" + (f"; extended{h['extended']}" if h["extended"] else "")
    head = f'''#!/usr/bin/env python3
"""
DOW Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (NYSE: DOW)  ·  materials science: plastics, intermediates, coatings
Generated by retro/build_dow.py from retro/facts/DOW.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "DOW"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); materials science signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "{kind}",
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

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}{h["extended"]}) ──
EPS_NORM      = {R({y: round(v, 4) for y, v in eps_hist.items()})}   # {norm_note}
REVENUE_HIST  = {R(rev)}   # net sales, USD bn; {h["revenue_note"]}
SHARES_HIST   = {R({y: round(v, 1) for y, v in shares.items()})}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # pre-tax margin of {h["fy_label"]} (income (loss) from continuing operations before income taxes on net sales)
CHECK_PRETAX_MARGIN = {h["check_pretax_margin"]}   # FY{h["check_year"] % 100:02d}'s pre-tax margin, the last year in the EPS history
TAX_RATE      = {h["tax_rate"]}   # the provision on income before income taxes of the last year in the EPS history
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Pre-tax margin change"
KIND_TEXT     = "A materials science and chemicals producer"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R(prev_seg)}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(tuple(fwd))}   # BASE's revenue input (no revenue guide in numbers: the latest quarter's net sales growth)
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(guide_text)}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_pretax_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(fy_rev_label)}
SHARES_DIL_B    = {round(latest["raw"]["dil_sh_m"] / 1000, 5)!r}   # diluted shares, bn ({latest["quarter"]})
GROUPS          = {R([tuple(g) for g in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(f"Cash and cash equivalents ${r_['cash_m'] / 1000:.1f}B ({latest['quarter']} release), dividend ${dividend:.2f} a year")}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(f"a ${dividend:.2f} dividend a year; share repurchases reach BASE through the diluted share count")}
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
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    dow, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(dow) == facts["series_start"], (min(dow), "Yahoo's DOW series no longer starts where the fact sheet says")
    g = lambda d: gate(d, facts, {k: c for k, c in dow.items() if k <= d})
    # before the week of the first print, the gate's own ISO-week dates; from it, the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, "2019-07-21"), spx) if r0 < MODEL_FROM else [])
                         + (earnings_weeks(max(r0, MODEL_FROM), r1, sorted(spx), facts["prints"]) if r1 >= MODEL_FROM else []))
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
