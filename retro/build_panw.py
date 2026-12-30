#!/usr/bin/env python3
"""
PANW (Palo Alto Networks, Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_panw.py --weekly 2008-01-01 2026-12-18     # every weekly date: refused to 2023-08-18, built from 2023-08-22
    python3 retro/build_panw.py --gate-md                          # rewrite staging/retrospective/PANW/GATE.md
    python3 retro/build_panw.py --check START END --json           # the dates that pass the gate as JSON
    python3 retro/build_panw.py 2023-08-22                         # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/PANW/<AS_OF> --no-index

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS, as the company's filings public on that date publish it (the listing rule):
  (1) price: the stock began trading on the New York Stock Exchange on 2012-07-20 (on Nasdaq from 2021-10-22); no private price stands in;
  (2) anchor: every full year from FY2009 to FY2022 is a loss per share, but for FY2012's $0.00, with no income left for common stockholders.
      The first positive year is FY2023 ($1.28), in the Q4 FY2023 release (8-K accepted 2023-08-18 16:22 ET, a Friday, after the close, public
      2023-08-21), so the first weekly date that passes is 2023-08-22. Positive quarters before it are interim periods, not years.

The model (method r2; retro/README.md, "PANW"). For each date that passes the gate:
  1. the latest vintage public on AS_OF, extended by the Q4 release's year until the 10-K; the prints that guide a year after it;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF, on the AS_OF share basis: the split-adjusted series times the splits
     after AS_OF, so the close is the price as traded; the P/E window starts with the first year in the history (August 2022);
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/panw_engine.py.tmpl).
The fiscal year ends on July 31: a day from August on belongs to the next fiscal year. EPS is GAAP diluted EPS. A year that fails the one-off
test leaves the EPS history and its days the window (FY2024, FY2026), and keeps its revenue and share count. No filing guides GAAP EPS or a
GAAP margin, so current-FY EPS is the last kept year's and there is no margin step. BASE is the release's next-quarter revenue growth range, as
stated, plus the net buyback (none from one share count). The segment bridge's revenue is the midpoint of the fiscal-year guide. A split after
2023 is on on_basis(): per-share figures printed before it are divided by its ratio from its effective date.
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading day
after its 'published' date. A release after the close is dated the next trading day; a release dated a Friday has no trading day after it in
its week and is met by that Friday's close (the AVGO, CRM and PYPL rule).

    --keep-2026     sensitivity only: FY2026 kept at GAAP, on the reading that the convertible notes' fair value changes recur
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

FACTS = os.path.join(HERE, "facts", "PANW.json")
ENGINE = os.path.join(HERE, "templates", "panw_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "PANW")
SYMBOL = "PANW"
GATE_RANGES = [("2008-01-01", "2026-12-24")]
LAST_BUILT = "2026-12-24"   # no filing after 2026-12-18 to this date (PANW 2026, gap fill): later dates need their filings checked first
PRE_PRINT_END = "2023-08-20"   # the last Sunday before the first usable release's week: until then the gate's own weekly dates
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"sub": (23, 28, 34, 69), "deferred": (16, 27, 37, 74), "gross_margin": (-260, -140, -30, 350),
                     "opex_gap": (129, 63, -3, -33), "op_margin": (-6260, -3030, 200, 2200)}
RULE_T_KEYS = {"sub": (1, False), "deferred": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}
DERIVED = ("revenue_b", "revenue_pct", "sub_pct", "deferred_b", "deferred_pct", "gross_margin", "gross_margin_bp", "opex_pct", "opex_gap_pp", "op_margin",
           "op_margin_bp")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "shares_note", "next_print", "guide",
              "prior_quarter", "fy_actual", "rpo_b", "rpo_pct", *DERIVED}
GUIDE_KEYS = {"fy", "eps", "none_given", "period", "revenue_usd_b", "growth", "quote", "year_revenue_usd_b", "year_growth", "year_quote",
              "non_gaap_quote", "non_gaap_excludes"}
# the live themes (OFFSHORE names IT services; the others read on the 10-Ks' words)
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}
WINDOW_GAPS = {2024, 2026}   # the years out of the EPS history after its first one, whose days leave the P/E window
NOTE_KINDS = {"deal"}   # text only


def trading_days(symbol):
    """{date: close as traded}: the gate asks only whether a close exists."""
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
        why.append(f"no PANW close: the stock began trading on the New York Stock Exchange on {lst}, after its initial public offering; no price of the "
                   "private company stands in")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why + ["no filing of Palo Alto Networks in the fact sheet is public (the prospectus of the offering is of 2012-07-20)"]
    v = vs[-1]
    whole = {k: p["eps_diluted"] for k, p in v["periods"].items() if p["months"] == 12}
    late = {str(p["fy_actual"]["fy"]): p["fy_actual"]["eps"] for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")}
    q4 = [x for x in facts["q4_losses"] if v["published"] < x["published"] <= as_of]
    said = lambda y, e: f"$({-e:.2f}) for FY{y}" if e < 0 else f"$0.00 for FY{y} ({facts['fy2012_note']})"
    if not [e for e in {**whole, **{str(x["fy"]): x["eps"] for x in q4}, **late}.values() if e is not None and e > 0]:
        ys = [said(y, e) for y, e in sorted(whole.items())]
        why.append(f"no full year of positive EPS: the {v['kind']} ({v['source']}, {v['published']}) prints {', '.join(ys[:-1])} and {ys[-1]}" + "".join(
            f", and the Q4 FY{x['fy']} release ({x['source']}, {x['published']}) {said(x['fy'], x['eps'])}" for x in q4) + "; quarters are not years")
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# PANW: the buildability gate\n\nGenerated by `retro/build_panw.py --gate-md` (retro/README.md, \"PANW\"). Each weekly date and "
                 "the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). Before the "
                 "Q4 FY2023 release's week the dates are each ISO week's last trading day; from it the builder's (in an earnings week, "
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
    pct = lambda a, b: round((b / a - 1) * 100, 1)
    gm = lambda s: m(r["gross" + s + "_m"], r["rev" + s + "_m"])
    om = lambda s: m(r["oi" + s + "_m"], r["rev" + s + "_m"])
    ox = m(r["opex_m"], r["opex_prior_m"]) - 100
    return {"revenue_b": round(r["rev_m"] / 1000, 4), "revenue_pct": pct(r["rev_prior_m"], r["rev_m"]), "sub_pct": pct(r["sub_prior_m"], r["sub_m"]),
            "deferred_b": round(r["deferred_m"] / 1000, 4), "deferred_pct": pct(r["deferred_prior_m"], r["deferred_m"]),
            "gross_margin": round(gm(""), 2), "gross_margin_bp": round((gm("") - gm("_prior")) * 100, 1),
            "opex_pct": round(ox, 1), "opex_gap_pp": round(ox - (m(r["rev_m"], r["rev_prior_m"]) - 100), 1),
            "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1)}


def check_print(p):
    """Re-derive a print's signal values from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["guide"]) <= GUIDE_KEYS, (p["quarter"], sorted(set(p["guide"]) - GUIDE_KEYS), "a guide field with no encoding yet")
    assert p["guide"]["eps"] is None and p["guide"]["none_given"], (p["quarter"], "a GAAP EPS guide in numbers needs its encoding first")
    g = p["guide"]
    assert len(g["growth"]) == 2 and g["growth"][0] <= g["growth"][1] and g["quote"] and g["year_quote"], (p["quarter"], "a guide's range")
    d = derived(p["raw"])
    for k in DERIVED:
        assert abs(p[k] - d[k]) < 1e-9, (p["quarter"], k, p[k], d[k])


def on_basis(facts, as_of):
    """The fact sheet with every per-share fact on the AS_OF share basis (the NFLX and TSLA helper): a split effective after the first usable
    release and on or before AS_OF divides the per-share values that the filings published before it and multiplies their share counts. A
    figure's basis is its filing's date. Without such a split the sheet is returned as is."""
    first = facts["prints"][0]["published"]
    splits = [s for s in facts["splits"] if first < s["effective"] <= as_of and s["published"] <= as_of]
    if not splits:
        return facts
    f = json.loads(json.dumps(facts))
    k = lambda pub: math.prod(s["ratio"] for s in splits if pub < s["effective"])
    note = lambda pub: "".join(f"; per share \u00f7{s['ratio']} for the {s['label']} split effective {s['effective']} ({s['source']})"
                               for s in splits if pub < s["effective"])
    for v in f["history_vintages"]:
        r = k(v["published"])
        if r != 1 and v["eps_normalized"]:
            for x in ("eps_normalized", "eps_gaap"):
                v[x] = {y: round(e / r, 4) for y, e in v[x].items()}
            v["diluted_shares_m"] = {y: n * r for y, n in v["diluted_shares_m"].items()}
            v["normalization"] += note(v["published"])
    for p in f["prints"]:
        r = k(p["published"])
        if r != 1:
            p["raw"].update({x: round(p["raw"][x] / r, 4) for x in ("eps_q", "eps_q_prior")}, dil_sh_m=p["raw"]["dil_sh_m"] * r)
            p["shares_note"] += f", times {r} for the split"
            a = p.get("fy_actual")
            if a:
                a.update(eps=a["eps"] and round(a["eps"] / r, 4), eps_gaap=round(a["eps_gaap"] / r, 4), diluted_shares_m=a["diluted_shares_m"] * r)
                a["normalization"] += note(p["published"])
    return f


def fiscal_year(day):
    """The fiscal year of a day: the year ends on July 31."""
    return int(day[:4]) + (day[5:7] >= "08")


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
        if a["excluded"]:       # out of the EPS history as the latest year (method r2); its revenue and share count stay
            h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
        else:
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps"]}
        h["eps_gaap"] = {**h["eps_gaap"], y: a["eps_gaap"]}
        h["revenue_usd_b"] = {**h["revenue_usd_b"], y: round(a["revenue_m"] / 1000, 4)}
        h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
        h.update({k: a[k] for k in ("revenue_note", "shares_note", "normalization", "groups", "groups_basis")})
        h.update(prev_fy_revenue_growth=a["revenue_growth"], fy_label=f"FY{a['fy'] % 100:02d}")
        if not a["excluded"]:   # the display-only EPS check runs on the last year in the EPS history
            h.update(prev_fy_pretax_margin=a["pretax_margin"], check_year=a["fy"], tax_rate=a["tax_rate"])
        h["extended"] += f"; from the {p['quarter']} release ({p['source']}, {p['published']}): {a['note']}"
    last = max(reported())
    for k in ("eps_normalized", "eps_gaap", "eps_excluded", "revenue_usd_b", "diluted_shares_m"):   # the ten fiscal years to the latest
        h[k] = {y: x for y, x in h[k].items() if int(y) > last - 10}
    first = min(int(y) for y in h["eps_normalized"])      # the loss years before the history are named in its note, not listed as excluded
    h["eps_excluded"], h["eps_gaap"] = ({y: x for y, x in h[k].items() if int(y) >= first} for k in ("eps_excluded", "eps_gaap"))
    assert h["eps_normalized"], (as_of, "the gate passed with no year in the EPS history")
    return h, public


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day")
    assert as_of <= LAST_BUILT, (as_of, f"the fact sheet was read to {LAST_BUILT}: extend it before building later dates")
    listing = facts["listing"]["first_trading_day"]
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("dividends") and not facts["distributions"], "a dividend or distribution needs its encoding first"
    booked = {dt.datetime.fromtimestamp(v["date"] + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
              for v in chart.get("events", {}).get("splits", {}).values()}
    known = {s["effective"]: float(s["ratio"]) for s in facts["splits"] if s["published"] <= as_of and s["effective"] <= as_of}
    assert {d: x for d, x in booked.items() if d <= as_of} == known, (as_of, "a split on or before AS_OF is not encoded", booked, known)
    facts = on_basis(facts, as_of)
    assert min(raw) == facts["series_start"] == listing
    fx = retro_tool.split_factor(chart, as_of)            # the splits after AS_OF: every price on the AS_OF share basis
    px = {d: tuple(x * fx for x in c) for d, c in raw.items() if listing <= d <= as_of}
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("events", "company_names", "restatements", "guide_words", "guides", "dividends"):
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
    prev_seg = (prev["sub_pct"], prev["quarter"])
    g = latest["guide"]
    assert g["fy"] == cur_fy, (as_of, latest["quarter"], "the latest print must be of the current year, or the Q4 print before it")
    last_fy = max(eps_hist)       # the last full year in the history: the year before the current one unless that year is excluded
    assert all(y in excluded for y in range(last_fy + 1, cur_fy)), (as_of, "a year missing from the history")
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    src_doc = f"{latest['quarter']} release"

    # ── current-FY EPS: no guide in numbers, so the last kept year's EPS stands (the rollover rule) ──
    eps_now = eps_hist[last_fy]
    assert eps_now == h["eps_gaap"][str(last_fy)], (as_of, "an EPS other than GAAP needs its encoding first")
    eps_label = f"{fy_e}: no GAAP EPS guide in a filing ({src_doc}), so FY{last_fy % 100:02d}'s GAAP ${money(eps_now)} stands (the rollover rule)"
    eps_label += "".join(f"; FY{y % 100:02d} is excluded: {excluded[y]}" for y in range(last_fy + 1, cur_fy))
    # ── BASE: the next quarter's revenue growth range, as the release states it ──
    per = latest["quarter"]
    fwd, gr = [float(x) for x in g["growth"]], sum(g["growth"]) / 2
    rng = lambda v: "-".join(f"{x:.{max(len(f'{y:g}'.partition('.')[2]) for y in (*v, 0.11))}f}" for x in v)      # the decimals the release prints
    st = f"{g['growth'][0]}%" if g["growth"][0] == g["growth"][1] else "{}-{}%".format(*g["growth"])
    yst = f"{g['year_growth'][0]}%" if g["year_growth"][0] == g["year_growth"][1] else "{}-{}%".format(*g["year_growth"])
    fwd_label, fwd_short, fwd_period = f"{g['period']} revenue guide", f"{g['period'][:2]} revenue guide", g["period"]
    fwd_comment = f"growth as stated, no currency effect given; the {src_doc}: '{g['quote']}'"
    guide_text = (f"{g['period']} outlook ({src_doc}): revenue ${rng(g['revenue_usd_b'])} billion, {st} growth; FY{cur_fy}: ${rng(g['year_revenue_usd_b'])} billion, {yst}; "
                  "EPS guided only without share-based compensation, so not used")
    fy_rev = sum(g["year_revenue_usd_b"]) / 2
    fy_rev_label = f"the midpoint of the FY{cur_fy} guide, ${rng(g['year_revenue_usd_b'])} billion, {src_doc}"
    cat3 = (f"(3) The FY{cur_fy} outlook — revenue ${rng(g['year_revenue_usd_b'])} billion ({yst}); non-GAAP EPS, shown only: '{g['non_gaap_quote'].rstrip('.')}'")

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
    fy = lambda d: min(fiscal_year(d), cur_fy)          # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10)]
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded and fy(d) >= min(eps_hist)]
    assert window[0] >= listing and all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day") + "".join(
        f" ex-FY{y % 100:02d}" for y in gone)
    win_note = "; the days of the loss years to FY2022 have no P/E" + "".join(f"; nor have those of FY{y}, out of the EPS history" for y in gone)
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
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the PANW filings were not read for", live_k)
    reads = {}
    for r in facts["theme_reads"]:                        # each theme's latest reading public on AS_OF
        if r["published"] <= as_of and r["theme"] in live_k:
            reads[r["theme"]] = r
    assert all(k == "OFFSHORE" or k in reads for k in live_k), (as_of, "a live theme with no reading")
    scopes = ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    why += f"; of the live disruption themes, {scopes}"
    for k, r in sorted(reads.items()):
        why += f"; {k} read on the filings ({r['source']}, {r['published']}): {r['reading']}"
    ai = reads.get("GENAI", {})
    if ai.get("risk_quote"):
        # GENAI goes on the watch list once a 10-K's own words name AI companies as rivals (the PEP, NKE and ADBE rule): text and labels
        # only, no factor pair, the theme slot stays at 2/4
        val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
        stage = "genai"
        watch = [{"theme": "GENAI", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the {ai['doc']} says '{ai['risk_quote']}' and '{ai['effect_quote']}'. The stock trades at "
                             f"{close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (GENAI) only if dated evidence shows the "
                             "market pricing AI companies' own security products into Palo Alto Networks specifically.")}]
        sig_name, trigger = "AI companies selling security", "Customers buy security from AI platforms"
        theme_summary = "AI rivals are company-acknowledged; no dated evidence ties the multiple to them"
    else:
        stage, watch = "none", []
        sig_name, trigger = "Disruption theme: none on watch", "No live theme is read as a substitute"
        theme_summary = "no live theme is on the watch list; none has dated evidence"
        why += ", so the watch list is empty"
    key_tail = ("Large deals close late in a\n"
                "  quarter; one quarter does not decide it.")
    r_ = latest["raw"]
    rpo = f"${latest['rpo_b']:.1f}B {latest['rpo_pct']:+d}%"
    cat4 = f"(4) Remaining performance obligation — {rpo} at the end of {per}: contracted revenue not yet recognized, as the release rounds it"

    pre = latest["next_print"].split(" results")[0]
    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{pre} print)"
    same_day = [p for p in prints if p["published"] == as_of]
    if same_day:
        tag = f"(day of the {same_day[-1]['quarter']} print, public before the close)"

    company = facts["company"]
    nd = [d for d in facts["no_dividend"] if d["published"] <= as_of][-1]   # the latest 10-K's words: no dividend, none planned
    div_line = f"CONS_DIVIDEND = 0.00   # no dividend: '{nd['quote']}' ({nd['source']}, {nd['published']})"
    program = [b for b in facts["buyback_programs"] if b["published"] <= as_of][-1:]      # text only: BASE's net share change is the history's
    capital_return = f"no dividend, {program[0]['text']} ({program[0]['source']}, {program[0]['published']})"
    exch = "Nasdaq"
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    buy_txt = "net share change in BASE" if len(shares) > 1 else "one share count in the history: no net buyback in BASE"
    debt = f"; convertible notes ${r_['notes_m'] / 1000:.2f}B" if r_["notes_m"] else ""
    balance_tail = f"{debt}; no dividend; {buy_txt}"
    # a note stands until the next 10-K, whose own words replace it, or a later note that replaces it
    last_10k = max(v["published"] for v in facts["history_vintages"] if v["published"] <= as_of and v["kind"].endswith("10-K"))
    notes = [n for n in facts["notes"] if last_10k <= n["published"] <= as_of]
    done = {n.get("replaces") for n in notes}
    notes = [n for n in notes if n["source"] not in done]
    for n in notes:
        assert n["kind"] in NOTE_KINDS, (n, "needs its encoding first")
        balance_tail += f"; text only: {n['text']} ({n['source']}, {n['published']})"
    ids = [h["source"]] + h.get("also_sources", []) + [p["source"] for p in prints] + [x.split(" (")[0] for x in facts["rule_t"]["sub"]["source"].split("; ")[0].split(", ")]   # rule T's years
    ids += [prev["source"], facts["listing"]["source"], nd["source"]] + [n["source"] for n in notes + program] + [
        s["source"] for s in facts["splits"] if s["published"] <= as_of and px and minus_years(as_of, 10) < s["effective"] and window[0] < s["effective"] <= as_of]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    split_txt = "".join(f"; prices before {s['effective']} on the {s['label']} split's basis ({s['source']})" for s in facts["splits"]
                        if s["published"] <= as_of and min(yr[0], window[0]) < s["effective"] <= as_of)
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, Palo Alto Networks common stock ({exch}: PANW) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/PANW/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the {vol_span} range, realized vol, beta, the {window_label} P/E "
                                f"distribution (daily closes from {window[0]}){split_txt}"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", *DERIVED)}
    LATEST.update({k: latest["raw"][k] for k in ("eps_q", "eps_q_prior")})
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    activity = "The quarter is GAAP as the release prints it; deferred revenue is current and long-term, at the quarter's end, acquired balances included"
    sh_now = r_["dil_sh_m"]
    franchise_q = f"{per.split()[0]} subscription and support {latest['sub_pct']:+.1f}%, deferred revenue {latest['deferred_pct']:+.1f}%"
    R = repr
    norm_note = h["normalization"] + h["extended"]
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year excluded"
    head = f'''#!/usr/bin/env python3
"""
PANW Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exch}: PANW)  ·  Network, cloud and security operations platforms
Generated by retro/build_panw.py from retro/facts/PANW.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "PANW"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); subscription security signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "DURABLE",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": {R(watch)},
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, on the AS_OF share basis, from the listing) ──
LISTING_DATE    = "{listing}"   # first trading day (New York Stock Exchange)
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
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # income before income taxes on revenue, FY{h["check_year"] % 100:02d}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same
TAX_RATE      = {h["tax_rate"]}   # FY{h["check_year"] % 100:02d}'s provision for income taxes on income before income taxes
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "Operating margin change"
KIND_TEXT     = "A security company"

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
SHARE_GAIN_TEXT = {R(f"Franchise: {h['fy_label']} revenue {h['prev_fy_revenue_growth']:+.1f}%; {franchise_q}")}
BALANCE_TEXT    = {R(f"Cash and short-term investments ${r_['cash_m'] / 1000:.2f}B at the end of {per}" + balance_tail)}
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


def keep_2026(facts):
    """Sensitivity: FY2026 stays in the EPS history at GAAP, as if the convertible notes' fair value changes were a recurring mark."""
    for v in facts["history_vintages"]:
        if v["eps_excluded"].pop("2026", None):
            v["eps_normalized"]["2026"], v["one_off_tests"]["2026"]["kept"] = v["eps_gaap"]["2026"], True
    for p in facts["prints"]:
        if p.get("fy_actual") and p["fy_actual"]["fy"] == 2026:
            p["fy_actual"].update(eps=p["fy_actual"]["eps_gaap"], excluded=False)
            p["fy_actual"]["one_off_test"]["kept"] = True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--check", nargs=2, metavar=("START", "END"), help="report which weekly dates pass the gate")
    ap.add_argument("--json", action="store_true", help="with --check: print the passing dates as a JSON list only")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: the gate's result on every weekly date of each range")
    ap.add_argument("--keep-2026", action="store_true", help="sensitivity only: FY2026 kept at GAAP (never write it into the archive)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    if a.keep_2026 and os.path.abspath(a.out) == OUT:
        sys.exit("--keep-2026 needs --out: a sensitivity never goes into the archive")
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    if a.keep_2026:
        keep_2026(facts)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    panw, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(panw) == facts["series_start"], (min(panw), "Yahoo's PANW series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in panw.items() if k <= d})
    # before the first release's week: the gate's own weekly dates (no model can exist there); from it the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, PRE_PRINT_END), spx) if r0 <= PRE_PRINT_END else [])
                         + (earnings_weeks(max(r0, "2023-08-21"), r1, sorted(spx), facts["prints"]) if r1 > PRE_PRINT_END else []))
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
