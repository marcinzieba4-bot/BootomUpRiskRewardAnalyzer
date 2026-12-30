#!/usr/bin/env python3
"""
KHC (The Kraft Heinz Company) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_khc.py --weekly 2008-01-01 2017-12-31      # 522 dates: 476 refused (2008-01-04 .. 2017-02-10), 46 built
    python3 retro/build_khc.py --weekly 2018-01-01 2021-12-31      # 209 dates, all built
    python3 retro/build_khc.py --weekly 2022-01-01 2026-12-18      # 259 dates, all built
    python3 retro/build_khc.py --gate-md                           # rewrite staging/retrospective/KHC/GATE.md
    python3 retro/build_khc.py --check START END --json            # the dates that pass the gate as JSON
    python3 retro/build_khc.py 2017-02-17                          # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/KHC/<AS_OF> --no-index

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule; another
listing's history is never substituted):
  (1) price: the stock began trading on Nasdaq on 2015-07-06, the first trading day after H.J. Heinz Holding and Kraft Foods Group merged
      (2015-07-02). Kraft Foods Inc., Kraft Foods Group (KRFT) and the old H. J. Heinz Company (HNZ) are other listings;
  (2) anchor: the filings from the merger prospectus to the FY2015 10-K print a loss per share for 2014 and for 2015. Their positive figures
      are pro forma (unused: the ABBV, DOW, CTVA and PYPL rule) or the predecessor's, on H. J. Heinz Company's own shares. The Q4 2016
      release (8-K accepted 2017-02-15 16:12 ET, public 2017-02-16) prints the first full year of positive EPS, so the first weekly date
      that passes is 2017-02-17.

The model (method r2; retro/README.md, "KHC"). For each date that passes the gate:
  1. the latest vintage public on AS_OF, extended by the Q4 release's year until the 10-K; the prints that guide a year after it;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, from the listing (no split or distribution of shares); the P/E
     window starts after the loss year 2015, whose days have no P/E;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/khc_engine.py.tmpl).
A year that fails the one-off test with no company figure that removes only one-offs leaves the EPS history and its days the window (2017,
2018, 2021, 2024 and 2025), and keeps its net sales and share count; 2020 stands at the company's figure (README, "KHC 2018-2021").
EPS is GAAP diluted EPS: the company's Adjusted EPS also removes recurring items (restructuring each year, unrealized commodity hedge gains
and losses: the PEP core rule), and is shown only. No filing guides GAAP EPS or a GAAP margin, so current-FY EPS is the last full year's and
there is no margin step. BASE is the year's organic net sales range where the latest release gives one in numbers (from the Q4 2022 release;
the MMM, SYK and PG organic rule), else the latest quarter's stated net sales growth less the stated currency effect (the PEP and NKE rule),
plus the net buyback (none from one share count).
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading day
after its 'published' date. A release after the close is dated the next trading day, one before the open its own day;
a release dated a Friday has no trading day after it in its week and is met by that Friday's close (the AVGO, CRM and PYPL rule).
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

FACTS = os.path.join(HERE, "facts", "KHC.json")
ENGINE = os.path.join(HERE, "templates", "khc_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "KHC")
SYMBOL = "KHC"
GATE_RANGES = [("2008-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-12-24")]
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (KHC 2026, gap fill): later dates need their filings checked first
PRE_PRINT_END = "2017-02-12"   # the last Sunday before the first usable release's week: until then the gate's own weekly dates
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"volume": (-4, -3, -1, 0), "price": (0, 0, 1, 1), "organic": (-3, -2, -1, 0), "gross_margin": (-30, 140, 310, 480),
                     "op_margin": (-430, 0, 440, 880)}
RULE_T_KEYS = {"volume": (1, False), "price": (1, False), "organic": (1, False), "gross_margin": (10, False), "op_margin": (10, False)}
DERIVED = ("sales_b", "sales_pct", "exfx_pct", "organic_pct", "price_pct", "volume_pct", "gross_margin", "gross_margin_bp", "op_margin",
           "op_margin_bp")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "eps_adjusted", "eps_adjusted_prior",
              "shares_note", "next_print", "guide", "prior_quarter", "fy_actual", "weeks_note", *DERIVED}
GUIDE_KEYS = {"fy", "eps", "none_given", "words", "organic", "organic_quote", "eps_adjusted", "eps_adjusted_quote"}
# the live themes (OFFSHORE names IT services; the others read on the filings' words, ECOMMERCE from the FY2016 10-K and GLP1 from the FY2024
# 10-K on the watch list)
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}
WINDOW_GAPS = {2015, 2017, 2018, 2021, 2024, 2025}   # the years out of the EPS history, whose days leave the P/E window
NOTE_KINDS = {"proposal", "cash_flow", "sale", "investigation", "late_filing", "restatement", "business_update",
              "chief_executive", "strategic_review", "separation", "resale", "listing"}   # text only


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
        why.append(f"no KHC close: the stock began trading on Nasdaq on {lst}, after H.J. Heinz Holding and Kraft Foods Group merged; the prices "
                   "of Kraft Foods Inc., Kraft Foods Group and H. J. Heinz Company are other listings and are never substituted")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why + ["no filing of the merged company or of H.J. Heinz Holding in the fact sheet is public (the merger prospectus is of 2015-06-02)"]
    v = vs[-1]
    whole = {k: p["eps_diluted"] for k, p in v["periods"].items() if p["months"] == 12 and not p.get("predecessor")}
    late = {str(p["fy_actual"]["fy"]): p["fy_actual"]["eps_gaap"] for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")}
    if not [e for e in {**whole, **late}.values() if e is not None and e > 0]:
        years = " and ".join(f"$({-e:.2f}) for {y}" for y, e in sorted(whole.items()))
        why.append(f"no full year of positive EPS on the company's shares: the {v['kind']} ({v['source']}, {v['published']}) prints {years}; its "
                   "positive figures are pro forma or the predecessor's on its own shares (unused)")
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# KHC: the buildability gate\n\nGenerated by `retro/build_khc.py --gate-md` (retro/README.md, \"KHC\"). Each weekly date and "
                 "the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). Before the "
                 "Q4 2016 release's week the dates are each ISO week's last trading day; from it the builder's (in an earnings week, "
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
    m = lambda a, b: a / b * 100
    return {"sales_b": round(r["ns_m"] / 1000, 4), "sales_pct": round((r["ns_m"] / r["ns_prior_m"] - 1) * 100, 1),
            "exfx_pct": round(r["stated_pct"] - r["fx_pp"], 1), "organic_pct": r["organic"], "price_pct": r["price"], "volume_pct": r["volume"],
            "gross_margin": round(m(r["gp_m"], r["ns_m"]), 2),
            "gross_margin_bp": round((m(r["gp_m"], r["ns_m"]) - m(r["gp_prior_m"], r["ns_prior_m"])) * 100, 1),
            "op_margin": round(m(r["oi_m"], r["ns_m"]), 2),
            "op_margin_bp": round((m(r["oi_m"], r["ns_m"]) - m(r["oi_prior_m"], r["ns_prior_m"])) * 100, 1)}


def check_print(p):
    """Re-derive a print's signal values from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["guide"]) <= GUIDE_KEYS, (p["quarter"], sorted(set(p["guide"]) - GUIDE_KEYS), "a guide field with no encoding yet")
    assert p["guide"]["eps"] is None and p["guide"]["none_given"], (p["quarter"], "a GAAP EPS guide in numbers needs its encoding first")
    org = p["guide"].get("organic")
    assert org is None or (org[0] <= org[1] and p["guide"]["organic_quote"] and p["guide"]["eps_adjusted"]), (p["quarter"], "a guide's range")
    d = derived(p["raw"])
    for k in DERIVED:
        assert abs(p[k] - d[k]) < 1e-9, (p["quarter"], k, p[k], d[k])


def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new)


def history(as_of, facts):
    """The latest vintage public on AS_OF, extended by a Q4 release's year until the next 10-K."""
    h = json.loads(json.dumps([v for v in facts["history_vintages"] if v["published"] <= as_of][-1]))
    assert all(t["kept"] for y, t in h["one_off_tests"].items() if y in h["eps_normalized"]), (h["source"], "a kept year fails the one-off test")
    public = [p for p in facts["prints"] if p["published"] <= as_of]
    for p in public:
        check_print(p)
    h["extended"] = ""
    reported = lambda: {int(y) for y in set(h["eps_normalized"]) | set(h["eps_excluded"])}
    for p in public:
        a = p.get("fy_actual")
        if not a or a["fy"] <= max(reported()):   # only a year after the latest one: an older year that left the window stays out
            continue
        assert a["one_off_test"]["kept"] != a["excluded"] and (a["eps"] is None) == a["excluded"], p["quarter"]
        y = str(a["fy"])
        if a["excluded"]:       # out of the EPS history as the latest year (method r2); its net sales and share count stay
            h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
        else:
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps"]}
        h["eps_gaap"] = {**h["eps_gaap"], y: a["eps_gaap"]}
        h["revenue_usd_b"] = {**h["revenue_usd_b"], y: round(a["revenue_m"] / 1000, 4)}
        h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
        h.update({k: a[k] for k in ("revenue_note", "shares_note", "normalization", "groups", "groups_basis")})
        h.update(prev_fy_sales_growth=a["sales_growth"], fy_label=f"FY{a['fy'] % 100:02d}")
        if not a["excluded"]:   # the display-only EPS check runs on the last year in the EPS history
            h.update(prev_fy_pretax_margin=a["pretax_margin"], check_year=a["fy"], tax_rate=a["tax_rate"])
        h["extended"] += f"; from the {p['quarter']} release ({p['source']}, {p['published']}): {a['note']}"
    last = max(reported())
    for k in ("eps_normalized", "eps_gaap", "eps_excluded", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest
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
    px = {d: c for d, c in raw.items() if d >= listing}   # the close as traded, from the listing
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
    prev = public[i - 1] if i > 0 else latest["prior_quarter"]   # before the first print, the release of the quarter before it
    prev_seg = (prev["volume_pct"], prev["quarter"])
    g = latest["guide"]
    assert g["fy"] == cur_fy, (as_of, latest["quarter"], "the latest print must be of the current year, or the Q4 print before it")
    last_fy = max(eps_hist)       # the last full year in the history: the year before the current one unless that year is excluded
    assert all(y in excluded for y in range(last_fy + 1, cur_fy)), (as_of, "a year missing from the history")
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    src_doc = f"{latest['quarter']} release"

    # ── current-FY EPS: no guide in numbers, so the last full year's EPS stands (the rollover rule) ──
    eps_now, eps_gaap = eps_hist[last_fy], h["eps_gaap"][str(last_fy)]
    company_eps = eps_now != eps_gaap      # a distorted year at the company's figure, which removes only one-offs in that year
    if company_eps:
        t = next(p["fy_actual"]["one_off_test"] for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual", {}).get("fy") == last_fy)
        assert t["distorted"] and t["company_figure_only_one_offs"] and t["eps_company"] == eps_now, (as_of, "an EPS other than GAAP needs its encoding first")
    basis = f"${money(eps_now)} without one-offs (the company's figure; GAAP ${money(eps_gaap)})" if company_eps else f"GAAP ${money(eps_now)}"
    adj_only = f"no GAAP EPS guide ({src_doc}: Adjusted EPS only)" if g.get("eps_adjusted") else f"no EPS guide in a filing ({src_doc})"
    eps_label = f"{fy_e}: {adj_only}, so FY{last_fy % 100:02d}'s {basis} stands (the rollover rule)"
    eps_label += "".join(f"; FY{y % 100:02d} is excluded: {excluded[y]}" for y in range(last_fy + 1, cur_fy))
    per = latest["quarter"]
    gr = latest["exfx_pct"]
    fwd = [gr, gr]
    fwd_label, fwd_short, fwd_period = (f"{per} net sales growth less the stated currency effect", f"{per[:2]} net sales growth ex-currency",
                                        latest["next_print"].split(" results")[0])
    fwd_comment = (f"no net sales guide in numbers: the latest quarter's stated growth ({latest['raw']['stated_pct']:+.1f}%) less its stated currency "
                   f"effect ({latest['raw']['fx_pp']:+.1f} points)" + (f"; the release: '{latest['weeks_note']}', left in" if latest.get("weeks_note") else ""))
    guide_text = f"{fy_now} outlook ({src_doc}): no net sales, EPS or margin guide in numbers" + (
        f"; in words: '{g['words']}'" if g.get("words") else "")
    fy_rev_label = f"no {fy_now} net sales guide in numbers: the {per} growth ex-currency ({gr:+.1f}%) on FY{{:02d}} (display)"
    cat3 = f"(3) The {fy_now} outlook — no net sales, EPS or margin guide in numbers in a filing"
    if g.get("organic"):      # the year's organic net sales range (the MMM, SYK and PG organic rule); the Adjusted EPS range is shown only
        fwd, gr = [float(x) for x in g["organic"]], sum(g["organic"]) / 2
        rng_txt = f"{fwd[0]:+g}%" if fwd[0] == fwd[1] else " to ".join("flat" if x == 0 else f"{x:+g}%" for x in fwd)
        fwd_label, fwd_short, fwd_period = f"{fy_now} organic net sales guide", f"{fy_now} organic net sales guide", fy_now
        fwd_comment = f"the {src_doc}: '{g['organic_quote']}' (without currency, acquisitions, divestitures and a 53rd week)"
        adj_rng = f"Adjusted EPS ${g['eps_adjusted'][0]:.2f} to ${g['eps_adjusted'][1]:.2f}"
        guide_text = f"{fy_now} outlook ({src_doc}): organic net sales {rng_txt}; {adj_rng} (shown only); no GAAP EPS or margin guide"
        fy_rev_label = f"the midpoint of the {fy_now} organic guide ({gr:+g}%) on FY{{:02d}} (display)"
        cat3 = f"(3) The {fy_now} outlook — organic net sales {rng_txt}, {adj_rng}; no GAAP EPS guide"
        engine = replace_once(engine, "; no guide to read it against", "; the guide is the year's organic growth, in (3)")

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
    win_note = "" if not gone else "; the days of the loss year 2015 have no P/E" if gone == [2015] else (
        f"; the days of {' and '.join([', '.join(str(y) for y in gone[:-1]), str(gone[-1])] if len(gone) > 3 else [str(y) for y in gone])}, out of the EPS history, have no P/E")
    assert set(gone) <= WINDOW_GAPS, (as_of, gone, "an excluded year inside the window needs its wording first")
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
    why = f"{h['words_from']}: " + " ".join(f"'{q}'" for q in h["why_quotes"])
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the KHC filings were not read for", live_k)
    reads = {}
    for r in facts["theme_reads"]:                        # each theme's latest reading public on AS_OF
        if r["published"] <= as_of and r["theme"] in live_k:
            reads[r["theme"]] = r
    assert all(k == "OFFSHORE" or k in reads for k in live_k), (as_of, "a live theme with no reading")
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += f"; of the live disruption themes, {scopes}"
    for k, r in sorted(reads.items()):
        why += f"; {k} read on the filings ({r['source']}, {r['published']}): {r['reading']}"
    ec = reads["ECOMMERCE"]
    if ec.get("risk_quote"):
        # ECOMMERCE goes on the watch list once a 10-K's own words name it as a risk to the company (the PEP and NKE rule): text and labels
        # only, no factor pair, the theme slot stays at 2/4
        val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
        stage = "ecommerce"
        watch = [{"theme": "ECOMMERCE", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the {ec['doc']} says '{ec['risk_quote']}' and '{ec['effect_quote']}' The stock trades at {close / eps_now:.1f}x "
                             f"{fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (ECOMMERCE) only if dated evidence shows the market pricing "
                             "the shift away from physical grocery into Kraft Heinz specifically.")}]
        sig_name, trigger = "E-commerce: grocery shifts online", "Online grocery weakens shelf space and brands"
        theme_summary = "e-commerce is live and company-acknowledged; no dated evidence ties the multiple to it"
        gl = reads.get("GLP1", {})
        if gl.get("risk_quote"):      # GLP1 joins the watch list once a 10-K names weight-loss drugs (the PEP rule): text and labels only
            watch.append({"theme": "GLP1", "status": "live, company-acknowledged; no market read",
                          "reason": (f"Live: the {gl['doc']} names '{gl['risk_quote']}' and says '{gl['effect_quote']}'. Re-file as DISRUPTION_EXPOSED (GLP1) "
                                     "only if dated evidence shows the market pricing lower food volumes into Kraft Heinz specifically.")})
            theme_summary = "e-commerce and weight-loss drugs are live and company-acknowledged; no dated evidence ties the multiple to them"
    else:
        stage, watch = "none", []
        sig_name, trigger = "Disruption theme: none in scope", "No live theme is named in the filings"
        theme_summary = "no live theme is named in the filings; none has dated evidence"
        why += ", so the watch list is empty"
    key_tail = ("Integration savings carry the margin; one quarter's\n"
                "  integration costs and calendar shifts do not decide it.")
    if h["published"] >= "2018-01-01":
        key_tail = ("Impairment losses, integration costs and calendar\n"
                    "  shifts move the GAAP margin; one quarter does not decide it.")
        engine = replace_once(engine, "after the last loss per share", "after the losses per share of 2014 and 2015")
    fcf = f"{'-' if h['fcf_b'] < 0 else ''}${abs(h['fcf_b']):.2f}B"
    cat4 = f"(4) Free cash flow — {h['fcf_label']} {fcf}: operating cash flow less capital expenditures"

    pre = latest["next_print"].split(" results")[0]
    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{pre} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    div = [d for d in facts["dividends"] if d["published"] <= as_of][-1]   # the latest declared or approved rate, annualized
    qd = f"{div['quarterly']:.3f}".removesuffix("0")   # $0.60, $0.625
    div_line = (f"CONS_DIVIDEND = {div['annual']:.2f}   # ${qd} a quarter ({div['note']}): '{div['quote']}' ({div['source']}, "
                f"{div['published']})")
    program = [b for b in facts["buyback_programs"] if b["published"] <= as_of][-1:]      # text only: BASE's net share change is the history's
    capital_return = f"a dividend of ${div['annual']:.2f} a year (${qd} a quarter), " + (
        f"{program[0]['text']} ({program[0]['source']}, {program[0]['published']})" if program else "no repurchase program")
    moved = [x for x in facts.get("exchanges", []) if x["published"] <= as_of and x["effective"] <= as_of][-1:]     # the exchange the stock trades on
    exch = moved[0]["short"] if moved else "Nasdaq"
    if moved:
        engine = replace_once(engine, "Nasdaq: KHC, trading from 2015-07-06)", "NYSE: KHC, on Nasdaq from 2015-07-06)")
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    buy_txt = "net share change in BASE" if len(shares) > 1 else "one share count of the combined company: no net buyback in BASE"
    balance_tail = f", dividend ${div['annual']:.2f} a year; {buy_txt}"
    # a note stands until the next 10-K, whose own words replace it, or a later note that replaces it; a preview of a quarter until the next print
    last_10k = max(v["published"] for v in facts["history_vintages"] if v["published"] <= as_of and v["kind"].endswith("10-K"))
    notes = [n for n in facts["notes"] if last_10k <= n["published"] <= as_of]
    done = {n.get("replaces") for n in notes}
    notes = [n for n in notes if n["source"] not in done and as_of < n.get("until", "9999") and not (n["kind"] == "business_update" and latest["published"] > n["published"])]
    for n in notes:
        assert n["kind"] in NOTE_KINDS, (n, "needs its encoding first")
        balance_tail += f"; text only: {n['text']} ({n['source']}, {n['published']})"
    ids = [h["source"]] + h.get("also_sources", []) + [p["source"] for p in prints] + ["KHC2", "KHC5"]   # KHC2 and KHC5: rule T's years
    ids += [prev["source"], facts["listing"]["source"], div["source"]] + [n["source"] for n in notes + program + moved]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, Kraft Heinz common stock ({exch}: KHC) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/KHC/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the {vol_span} range, realized vol, beta, the {window_label} P/E "
                                f"distribution (daily closes from {window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", *DERIVED)}
    LATEST["eps_q"], LATEST["eps_q_prior"] = latest["raw"]["eps_q"], latest["raw"]["eps_q_prior"]
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    r_ = latest["raw"]
    activity = (f"{'The quarter is GAAP' if company_eps else 'GAAP EPS stands'}; the quarter's Adjusted EPS, shown only: ${latest['eps_adjusted']:.2f} against ${latest['eps_adjusted_prior']:.2f}"
                + (f"; the quarter's growth is '{latest['weeks_note']}'" if latest.get("weeks_note") else ""))
    last_rev_y = max(rev)
    fy_rev = rev[last_rev_y] * (1 + gr / 100)
    fy_rev_label = fy_rev_label.format(last_rev_y % 100)
    sh_now = r_["dil_sh_m"]
    franchise_q = f"{per.split()[0]} volume/mix {latest['volume_pct']:+.1f}%, organic {latest['organic_pct']:+.1f}%"
    R = repr
    norm_note = h["normalization"] + h["extended"]
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year excluded"
    head = f'''#!/usr/bin/env python3
"""
KHC Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exch}: KHC)  ·  Condiments and sauces, cheese and dairy, meals, meats, beverages, coffee
Generated by retro/build_khc.py from retro/facts/KHC.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "KHC"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); packaged food signals")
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
LISTING_DATE    = "{listing}"   # first trading day (Nasdaq)
CURRENT_PRICE   = {close:.2f}   # USD, {exch} close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days{win_note})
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
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # income before income taxes on net sales, FY{h["check_year"] % 100:02d}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same
TAX_RATE      = {h["tax_rate"]}   # FY{h["check_year"] % 100:02d}'s provision for income taxes on income before income taxes
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "A packaged food company"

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
SHARES_DIL_B    = {round(sh_now / 1000, 5)!r}   # diluted shares, bn ({per}; {latest["shares_note"]})
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} organic net sales {h['prev_fy_sales_growth']:+.1f}%; {franchise_q}")}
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
    khc, spx = trading_days("KHC"), trading_days("^GSPC")
    assert min(khc) == facts["series_start"], (min(khc), "Yahoo's KHC series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in khc.items() if k <= d})
    # before the first release's week: the gate's own weekly dates (no model can exist there); from it the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, PRE_PRINT_END), spx) if r0 <= PRE_PRINT_END else [])
                         + (earnings_weeks(max(r0, "2017-02-13"), r1, sorted(spx), facts["prints"]) if r1 > PRE_PRINT_END else []))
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
