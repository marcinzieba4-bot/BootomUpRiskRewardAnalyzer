#!/usr/bin/env python3
"""
UBER (Uber Technologies, Inc.) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_uber.py --weekly 2008-01-01 2026-12-18     # 990 dates: 944 refused (2008-01-04 .. 2026-01-30), 46 built
    python3 retro/build_uber.py --gate-md                          # rewrite staging/retrospective/UBER/GATE.md
    python3 retro/build_uber.py --check START END --json           # the dates that pass the gate as JSON
    python3 retro/build_uber.py 2026-02-05                         # one date
    python3 retro/build_uber.py --stock-loss-one-off --check 2026-02-01 2026-12-18     # 2025 on its other reading: 44 of the 46 dates refused
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/UBER/<AS_OF> --no-index

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS that passes the one-off tests, as the company's filings public on that date publish it (the listing rule):
  (1) price: the stock began trading on the New York Stock Exchange on 2019-05-10; no private price stands in;
  (2) anchor: 2014-2017 and 2019-2022 are losses per share and 2018 is $0.00. 2023 ($0.87) and 2024 ($4.56) are positive, but one-off benefits
      are more than the rest of each year's net income (the mirror test of method r2). 2025 ($4.73) passes, narrowly, in the Q4 2025 release
      (2026-02-04, before the open), so the first weekly date that passes is 2026-02-05.

The model (method r2; retro/README.md, "UBER"). For each date that passes the gate:
  1. the latest vintage public on AS_OF, extended by the Q4 release's year until the 10-K; the prints that report or precede the current year;
  2. every market statistic from Yahoo's daily prices truncated at AS_OF (no split); the P/E window starts with the first kept year, 2025;
  3. <OUT>/<AS_OF>/model.py = those facts + the frozen engine (retro/templates/uber_engine.py.tmpl).
EPS is GAAP diluted EPS. No filing guides revenue, a GAAP margin or GAAP EPS, so current-FY EPS is the last kept year's, there is no margin
step, and BASE is the latest quarter's revenue growth in constant currency, as the release states it (the UNP and BKNG rule: the guide is of
gross bookings, not of revenue), plus the net buyback (none from one share count).
Weekly dates: one per ISO week, the week's last trading day, except in a week with an earnings release, where it is the first trading day
after its 'published' date. A release after the close is dated the next trading day, one before the open its own day.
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

FACTS = os.path.join(HERE, "facts", "UBER.json")
ENGINE = os.path.join(HERE, "templates", "uber_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "UBER")
SYMBOL = "UBER"
GATE_RANGES = [("2008-01-01", "2026-12-24")]
LAST_BUILT = "2026-12-24"   # the S-8 of 2026-12-22 adds no fact (UBER 2026, gap fill): later dates need their filings checked first
PRE_PRINT_END = "2026-02-01"   # the last Sunday before the first usable release's week: until then the gate's own weekly dates
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"trips": (-78, -27, 24, 106), "bookings": (-49, -11, 28, 79), "revenue": (-71, -14, 42, 303),
                     "gross_margin": (-1660, -810, 40, 2440), "op_margin": (-9030, -3710, 1620, 6300)}
# the other reading of 2025 (retro/README.md, "UBER"): True counts the tax benefit on a loss on subsidiary stock as a listed one-off from the 10-K
# that first gives its amount, and 2025 then fails the mirror test. The archive is built with False; --stock-loss-one-off sets it for a check
STOCK_LOSS_ONE_OFF = False
RULE_T_KEYS = {"trips": (1, False), "bookings": (1, False), "revenue": (1, False), "gross_margin": (10, False), "op_margin": (10, False)}
DERIVED = ("revenue_b", "revenue_pct", "trips_pct", "bookings_pct", "gross_margin", "gross_margin_bp", "op_margin", "op_margin_bp")
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "shares_note", "next_print", "guide",
              "prior_quarter", "fy_actual", "eps_item", "model_change_quote", "model_change_points", *DERIVED}
GUIDE_KEYS = {"fy", "eps", "none_given", "period", "bookings_usd_b", "bookings_cc", "bookings_quote", "adj_eps", "adj_eps_quote"}
# the live themes (OFFSHORE names IT services; the others read on the 10-Ks' words, GENAI, whose scope names mobility, on the watch list)
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}
NOTE_KINDS = {"acquisition", "offer", "debt"}   # text only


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
        why.append("no UBER close: no share of Uber had traded; no price of the private company stands in")
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return why
    v = vs[-1]
    q4 = [x for x in facts["q4_years"] if v["published"] < x["published"] <= as_of]
    o = v.get("other_reading")
    if STOCK_LOSS_ONE_OFF and o:
        assert o["benefits_m"] > o["income_without_benefits_m"]
        return why + [f"2025 is out on the other reading: ${o['benefits_m']:,.0f}M of listed benefits with the {o['item']}, against ${o['income_without_benefits_m']:,.0f}M without them"]
    if v["eps_normalized"] or any(x["kept"] for x in q4):
        return why
    usd = lambda e: f"$({-e:.2f})" if e < 0 else f"${e:.2f}"
    ys = [f"{usd(p['eps_diluted'])} for {y}" for y, p in sorted(v["periods"].items())]
    outs = {**v["why_out"], **{str(x["fy"]): x["why_out"] for x in q4 if x.get("why_out")}}
    why.append(f"no usable full year of positive EPS: the {v['kind']} ({v['source']}, {v['published']}) prints {', '.join(ys[:-1])} and {ys[-1]}" + "".join(
        f", and the Q4 {x['fy']} release ({x['source']}, {x['published']}) {usd(x['eps'])} for {x['fy']}" for x in q4) + "".join(
        f"; {y} is out: {t}" for y, t in sorted(outs.items())) + "; quarters are not years")
    return why


def write_gate_md(secs, path):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# UBER: the buildability gate\n\nGenerated by `retro/build_uber.py --gate-md` (retro/README.md, \"UBER\"). Each weekly date and "
                 "the reason method r2 cannot build it, or that it passes the gate (its model is in this folder). Before the "
                 "Q4 2025 release's week the dates are each ISO week's last trading day; from it the builder's (in an earnings week, "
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
    gm = lambda s: 100 - m(r["cor" + s + "_m"], r["rev" + s + "_m"])
    om = lambda s: m(r["oi" + s + "_m"], r["rev" + s + "_m"])
    return {"revenue_b": round(r["rev_m"] / 1000, 4), "revenue_pct": pct(r["rev_prior_m"], r["rev_m"]),
            "trips_pct": pct(r["trips_prior_m"], r["trips_m"]), "bookings_pct": pct(r["bookings_prior_m"], r["bookings_m"]),
            "gross_margin": round(gm(""), 2), "gross_margin_bp": round((gm("") - gm("_prior")) * 100, 1),
            "op_margin": round(om(""), 2), "op_margin_bp": round((om("") - om("_prior")) * 100, 1)}


def check_print(p):
    """Re-derive a print's signal values from its raw published figures (they must match the fact sheet)."""
    assert set(p) <= PRINT_KEYS, (p["quarter"], sorted(set(p) - PRINT_KEYS), "a print field with no encoding yet; decide one first")
    assert set(p["guide"]) <= GUIDE_KEYS, (p["quarter"], sorted(set(p["guide"]) - GUIDE_KEYS), "a guide field with no encoding yet")
    assert p["guide"]["eps"] is None and p["guide"]["none_given"], (p["quarter"], "a GAAP EPS guide in numbers needs its encoding first")
    g = p["guide"]
    assert g["bookings_cc"][0] <= g["bookings_cc"][1] and g["bookings_quote"], (p["quarter"], "the outlook's range")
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
        if a["excluded"]:       # out of the EPS history as the latest year (method r2); its revenue and share count stay
            h["eps_excluded"] = {**h["eps_excluded"], y: a["excluded_note"]}
        else:
            h["eps_normalized"] = {**h["eps_normalized"], y: a["eps"]}
        h["eps_gaap"] = {**h["eps_gaap"], y: a["eps_gaap"]}
        h["revenue_usd_b"] = {**h["revenue_usd_b"], y: round(a["revenue_m"] / 1000, 4)}
        h["diluted_shares_m"] = {**h["diluted_shares_m"], y: a["diluted_shares_m"]}
        h.update({k: a[k] for k in ("revenue_note", "shares_note", "normalization", "eps_holds")})
        h.update(prev_fy_revenue_growth=a["revenue_growth"], fy_label=f"FY{a['fy'] % 100:02d}")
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
    prev_seg = (prev["trips_pct"], prev["quarter"])
    g = latest["guide"]
    assert g["fy"] == cur_fy, (as_of, latest["quarter"], "the latest print must be of the current year, or the Q4 print before it")
    last_fy = max(eps_hist)       # the last full year in the history: the year before the current one unless that year is excluded
    assert all(y in excluded for y in range(last_fy + 1, cur_fy)), (as_of, "a year missing from the history")
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    src_doc = f"{latest['quarter']} release"

    # ── current-FY EPS: no guide in numbers, so the last kept year's EPS stands (the rollover rule) ──
    eps_now = eps_hist[last_fy]
    assert eps_now == h["eps_gaap"][str(last_fy)], (as_of, "an EPS other than GAAP needs its encoding first")
    eps_label = f"{fy_e}: no GAAP EPS guide in a filing ({src_doc}), so FY{last_fy % 100:02d}'s GAAP ${money(eps_now)}, {h['eps_holds']}, stands (the rollover rule)"
    assert last_fy == cur_fy - 1, (as_of, "an excluded latest year needs its wording first")
    # ── BASE: no guide of revenue, so the latest quarter's revenue growth in constant currency, as the release states it ──
    per, r_ = latest["quarter"], latest["raw"]
    gr = r_["revenue_cc"]
    fwd = [gr, gr]
    fwd_label, fwd_short, fwd_period = f"{per} revenue growth in constant currency", f"{per[:2]} revenue growth, constant currency", per
    fwd_comment = f"no revenue guide; the {src_doc}: revenue {latest['revenue_pct']:+.1f}%, {gr:+g}% in constant currency"
    if latest["model_change_quote"]:
        fwd_comment += f"; '{latest['model_change_quote']}'"
    gb, gc, ae = g["bookings_usd_b"], g["bookings_cc"], g["adj_eps"]
    guide_text = (f"{g['period']} outlook ({src_doc}), shown only: gross bookings ${gb[0]:g}-{gb[1]:g} billion, {gc[0]}-{gc[1]}% growth in constant currency; "
                  f"non-GAAP EPS ${ae[0]:.2f}-{ae[1]:.2f}; no guide of revenue, a GAAP margin or GAAP EPS")
    fy_rev_label = f"{per}'s constant-currency revenue growth ({gr:+g}%) on FY{{:02d}} (display)"
    cat3 = f"(3) The {g['period']} outlook — gross bookings ${gb[0]:g}-{gb[1]:g} billion, {gc[0]}-{gc[1]}% in constant currency; non-GAAP EPS ${ae[0]:.2f}-{ae[1]:.2f}, shown only"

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
    window = [d for d in window if fy(d) >= min(eps_hist)]      # the years before the first kept year have no usable P/E
    gone = sorted({fy(d) for d in window} & set(excluded))
    assert not gone, (as_of, gone, "an excluded year inside the window needs its wording first")
    assert window[0] >= listing and all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = "10-yr" if years > 9.9 else f"{years:.1f}-yr" if years >= 1 else f"{len(window)}-trading-day"
    win_note = "; the days before 2025 have no usable P/E"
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
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the UBER filings were not read for", live_k)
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
        # GENAI's registered scope names mobility, and the 10-K's own words name driverless fleets as rivals: on the watch list (the PEP and NKE
        # rule), text and labels only, no factor pair, the theme slot stays at 2/4
        val_word = ("a premium" if pe_now_pctl >= 70 else "a discount to its own history" if pe_now_pctl <= 30 else "near its own median")
        stage = "genai"
        watch = [{"theme": "GENAI", "status": "live, company-acknowledged; no market read",
                  "reason": (f"Live: the {ai['doc']} says '{ai['risk_quote']}' and '{ai['effect_quote']}' The stock trades at "
                             f"{close / eps_now:.1f}x {fy_e_s} — {val_word}. Re-file as DISRUPTION_EXPOSED (GENAI) only if dated evidence shows the "
                             "market pricing driverless rivals into Uber specifically.")}]
        sig_name, trigger = "Autonomy: rides without drivers", "Driverless fleets sell rides elsewhere"
        theme_summary = "driverless rivals are live and company-acknowledged; no dated evidence ties the multiple to them"
    else:
        stage, watch = "none", []
        sig_name, trigger = "Disruption theme: none in scope", "No live theme fits a ride platform"
        theme_summary = "no live theme is in scope; none has dated evidence"
        why += ", so the watch list is empty"
    key_tail = ("Reserves, legal costs and model\n"
                "  changes move a quarter; one quarter does not decide it.")
    fcf = f"${r_['ttm_fcf_m'] / 1000:.2f}B"
    cat4 = f"(4) Free cash flow — {fcf} over the four quarters to {per}: operating cash flow less capital expenditures"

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
    exch = "NYSE"
    shares = {int(k): v for k, v in h["diluted_shares_m"].items()}
    buy_txt = "net share change in BASE" if len(shares) > 1 else "one share count in the history: no net buyback in BASE"
    balance_tail = f"; cash and short-term investments ${r_['cash_b']:.1f}B; no dividend; {buy_txt}"
    # a note stands until the next 10-K, whose own words replace it, or a later note that replaces it
    last_10k = max(v["published"] for v in facts["history_vintages"] if v["published"] <= as_of and v["kind"].endswith("10-K"))
    notes = [n for n in facts["notes"] if last_10k <= n["published"] <= as_of]
    done = {n.get("replaces") for n in notes}
    notes = [n for n in notes if n["source"] not in done]
    for n in notes:
        assert n["kind"] in NOTE_KINDS, (n, "needs its encoding first")
        balance_tail += f"; text only: {n['text']} ({n['source']}, {n['published']})"
    ids = [h["source"]] + h.get("also_sources", []) + [p["source"] for p in prints] + ["UB1", "UB4", "UB6", "UB8", "UB10", "UB12", "UB14", "UB17"]   # rule T's years
    ids += [prev["source"], facts["listing"]["source"], nd["source"]] + [n["source"] for n in notes + program]
    sources = [dict(id=x, **facts["sources"][x]) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, Uber common stock ({exch}: UBER) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/UBER/history",
                    "supports": f"close ${close:.2f} as traded on AS_OF, the {vol_span} range, realized vol, beta, the {window_label} P/E "
                                f"distribution (daily closes from {window[0]})"})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {k: latest[k] for k in ("quarter", "release", *DERIVED)}
    LATEST.update({k: latest["raw"][k] for k in ("eps_q", "eps_q_prior", "trips_m", "bookings_m")})
    rev = {int(k): v for k, v in h["revenue_usd_b"].items()}
    activity = (f"The quarter is GAAP as the release prints it; {latest['eps_item']}; monthly active platform consumers {r_['mapc_m']:.0f}M "
                f"({r_['mapc_pct']:+.0f}%)" + (f"; business model changes took {latest['model_change_points']:g} points off revenue growth in constant currency"
                                               if latest["model_change_quote"] else ""))
    last_rev_y = max(rev)
    fy_rev = rev[last_rev_y] * (1 + gr / 100)
    fy_rev_label = fy_rev_label.format(last_rev_y % 100)
    sh_now = r_["dil_sh_m"]
    franchise_q = f"{per.split()[0]} trips {latest['trips_pct']:+.1f}%, gross bookings {latest['bookings_pct']:+.1f}%"
    R = repr
    norm_note = h["normalization"] + h["extended"]
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year excluded"
    head = f'''#!/usr/bin/env python3
"""
UBER Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} ({exch}: UBER)  ·  A platform for rides, deliveries and freight
Generated by retro/build_uber.py from retro/facts/UBER.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
"""

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "{SYMBOL}"
LISTED_SYMBOL = "UBER"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); ride and delivery platform signals")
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
LISTING_DATE    = "{listing}"   # first trading day (NYSE)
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
KIND_TEXT     = "A ride and delivery platform"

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
BALANCE_TEXT    = {R(f"Free cash flow {fcf} over the four quarters to {per}" + balance_tail)}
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
    ap.add_argument("--stock-loss-one-off", action="store_true", help="with --check: 2025 on its other reading (STOCK_LOSS_ONE_OFF)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    if a.stock_loss_one_off:
        global STOCK_LOSS_ONE_OFF
        assert a.check, "the other reading is a check of the gate: nothing is built with it"
        STOCK_LOSS_ONE_OFF = True
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    uber, spx = trading_days("UBER"), trading_days("^GSPC")
    assert min(uber) == facts["series_start"], (min(uber), "Yahoo's UBER series no longer starts where the fact sheet says")
    raw, spx3 = load_series(SYMBOL), load_series("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in uber.items() if k <= d})
    # before the first usable release's week: the gate's own weekly dates (no model can exist there); from it the builder's earnings-week dates
    wk = lambda r0, r1: ((weekly_dates(r0, min(r1, PRE_PRINT_END), spx) if r0 <= PRE_PRINT_END else [])
                         + (earnings_weeks(max(r0, "2026-02-02"), r1, sorted(spx), facts["prints"]) if r1 > PRE_PRINT_END else []))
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
