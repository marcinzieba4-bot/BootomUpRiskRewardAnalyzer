#!/usr/bin/env python3
"""
FER (Ferrovial, Madrid) retrospective builder: the buildability gate, then the models of the dates that pass it.

    python3 retro/build_fer.py --weekly 2008-01-01 2013-12-31      # 314 dates, every one refused
    python3 retro/build_fer.py --weekly 2014-01-01 2017-12-31      # 209 dates: 60 refused (2014-01-03 .. 2015-02-20), 149 built
    python3 retro/build_fer.py --weekly 2018-01-01 2021-12-31      # 209 dates, every one built
    python3 retro/build_fer.py --weekly 2022-01-01 2026-12-18      # 259 dates, every one built
    python3 retro/build_fer.py --gate-md                           # rewrite staging/retrospective/FER/GATE.md
    python3 retro/build_fer.py --check START END --json            # the dates that pass the gate as JSON
    python3 retro/build_fer.py 2015-02-26                          # one date
Then: python3 retro/retro_tool.py --archive staging/retrospective run staging/retrospective/FER/<AS_OF> --no-index

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, of the company whose accounts the series follows, and
(2) the stock's own P/E: at least one full fiscal year of positive EPS on the priced shares that passes the one-off tests, as documents
public on that date report it (the listing rule; another listing's history is never substituted: TMUS, KHC, PSX, CTVA, DOW):
  (1) price: the merged share's first session was 2009-12-07. Yahoo's FER.MC closes of 2004-10-27 to 2009-12-04 are Cintra's, and no close of
      Grupo Ferrovial, S.A. is in the series from 2004-10-27 on. This file reads NO close before the listing: market() and series() drop them
      unread and assert it; the calendar of earlier weeks comes from the trading days' dates alone;
  (2) anchor: each full year reported on the merged share, with the AAPL FY2002 test (listed one-off charges larger than net income) and its
      AVGO FY2018 mirror (listed one-off benefits larger than the income without them) on the after-tax items its own documents list.
      2009 is a loss and 2010 to 2013 fail the mirror; 2014 passes, so the first weekly date that passes is 2015-02-26.

The model (method r2; retro/README.md, "FER 2014-2017"). The history starts with 2014, sales and share counts included, and the P/E window
with 2014's first session. A later year that fails the test leaves the EPS history and its days the window, and keeps its sales and share
count. EPS is IFRS basic EPS (equal to the diluted) as first reported. No report guides group sales, EPS or a margin in numbers, so current-FY
EPS is the last year in the history's and there is no margin step. BASE is the like-for-like sales growth that the latest report states for the
year to date (the SGO and OR rule), or the growth as reported while no document states one, plus the net share change.
Reports are cumulative: a quarter is its period less the one before it, each as its own document prints it (the IBE rule). The Q4 2018 release
restates the year without Services, a discontinued operation, and no document of that day restates the nine months: the year stands for the quarter.
A year's EPS is the group's until a document prints that year's EPS from continuing operations (the UNP and LOW rule).
The parent is Ferrovial, S.A. to 2023-06-15, then Ferrovial SE (one share for one) and from 2026-04-30 Ferrovial N.V.: each model prints the name of
its own date, and the price series goes on.
Weekly dates: the last trading day of each ISO week on Madrid's trading days, except, from the week of the first model on, in a week with
a results release, where it is the first trading day after its 'published' date (the KHC rule). Ferrovial releases after the close, so
'published' is the next trading day; a release dated a Friday is met by that Friday's close.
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

FACTS = os.path.join(HERE, "facts", "FER.json")
OUT = os.path.join(ROOT, "staging", "retrospective", "FER")
SYMBOL = "FER.MC"
LISTING = "2009-12-07"     # the fact sheet's first session of the merged share must agree
GATE_RANGES = [("2008-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"), ("2022-01-01", "2026-12-24")]
LAST_READ = "2026-12-24"   # only repurchase reports after 2026-12-18 (FER 2026, gap fill): later dates need their documents read first
PRE_PRINT_END = "2015-02-22"   # the last Sunday before the first usable release's week: until then the gate's own weekly dates
ENGINE = os.path.join(HERE, "templates", "fer_engine.py.tmpl")
# rule T, the engine's signal thresholds: (BEAR, BASE, BULL, XBULL); the builder checks the fact sheet against them
ENGINE_THRESHOLDS = {"comparable": (-4, -1, 3, 9), "traffic": (-2, 0, 1, 6), "order_book": (-24, -13, -2, 16), "rbe_margin": (-400, -230, -50, 110),
                     "re_margin": (-310, -180, -50, 80)}
RULE_T_UNITS = {"comparable": 1, "traffic": 1, "order_book": 1, "rbe_margin": 10, "re_margin": 10}
RAW_KEYS = {"months", "sales_ytd", "rbe_ytd", "re_ytd", "np_ytd", "order_book", "order_book_prior", "traffic_pct", "comparable_pct", "before", "whole_year"}
PRINT_KEYS = {"quarter", "fy", "q", "published", "source", "release", "release_time", "raw", "next_print", "fy_actual", "accounts_later", "also_sources", "lfl_words"}
LIVE_READ = {"OFFSHORE", "CLOUD", "ECOMMERCE", "STREAMING", "ENERGY_TRANSITION", "EV", "CRYPTO", "GENAI", "GLP1"}   # the live themes (OFFSHORE names IT services)
WINDOW_GAPS = {2015, 2016, 2018, 2019, 2020, 2021, 2024}     # the years out of the EPS history whose days leave the P/E window
DISCONTINUED = ("; from 2017 on without Services, a discontinued operation: a seam, as no report restates the years before")
NOTE_KINDS = {"offer", "charge", "review", "sale", "purchase", "merger", "listing", "award"}         # text only


def market():
    """(trading days, closes): every trading day's DATE, and the closes from LISTING on. No earlier close is read."""
    d = retro_tool.chart(SYMBOL)
    assert not d.get("events", {}).get("splits"), "Yahoo now lists a factor for FER.MC: encode it first"
    off, raw = d["meta"]["gmtoffset"], d["indicators"]["quote"][0]["close"]
    days, closes = [], {}
    for i, t in enumerate(d["timestamp"]):
        day = dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
        days.append(day)
        if day >= LISTING and raw[i] is not None:
            closes[day] = raw[i]
    assert min(closes) == LISTING, (min(closes), "a close from before the merged share's first session, or that session is missing")
    return days, closes


def series():
    """{date: (high, low, close)} of the merged share, from LISTING on: no earlier bar is kept."""
    s = {d: v for d, v in load_series(SYMBOL).items() if d >= LISTING}
    assert min(s) == LISTING
    return s


def weeks(start, end, days, facts):
    """The weekly dates: the gate's own before the first release that a model can read, then the builder's (an earnings week's shift)."""
    return ((weekly_dates(start, min(end, PRE_PRINT_END), days) if start <= PRE_PRINT_END else [])
            + (earnings_weeks(max(start, "2015-02-23"), end, days, [p for p in facts["prints"] if p["published"] > PRE_PRINT_END])
               if end > PRE_PRINT_END else []))


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def money(x):
    return f"-€{-x:.2f}" if x < 0 else f"€{x:.2f}"


def money_m(x):
    return f"-€{-x:,.0f}M" if x < 0 else f"€{x:,.0f}M"


def year_verdict(a, as_of):
    """(usable, why not) for one reported full year, on what was public on AS_OF."""
    e = a["eps"]
    if e <= 0:
        return False, f"FY{a['fy']} is a loss ({money(e)})"
    t = a["one_off_test"]
    if a["accounts_published"] > as_of:                      # the accounts' items are not public yet: the results report's own
        t = a.get("release_test")
        assert t, (as_of, a["fy"], "the year is public and no document public on this date lists its one-off items")
    if t["kept"]:
        return True, ""
    if t["income_without_benefits_m"] < t["benefits_m"]:
        rest = t["income_without_benefits_m"]
        what = f"€{rest:,.0f}M" if rest > 0 else f"a loss of €{-rest:,.0f}M"
        return False, (f"FY{a['fy']} ({money(e)}) fails the one-off test: €{t['benefits_m']:,.0f}M of listed one-off gains after tax in a net "
                       f"result of €{a['net_income_m']:,.0f}M, {what} without them")
    return False, f"FY{a['fy']} ({money(e)}) fails the one-off test on its listed charges"


def gate(as_of, facts, px):
    """The reasons a date cannot be built (empty: it passes the gate)."""
    lst = facts["listing"]
    assert lst["first_trading_day"] == LISTING and not [d for d in px if d < LISTING], "a close from before the merged share"
    if as_of < LISTING:
        return ["data reachability: no close of the company whose accounts the series follows (Grupo Ferrovial, S.A.); Yahoo's FER.MC holds "
                "the share of its listed subsidiary Cintra, never substituted"]
    if as_of not in px:
        return ["no close of the share on this date"]
    years = [p["fy_actual"] for p in facts["prints"] if p["published"] <= as_of and p.get("fy_actual")]
    if not years:
        return ["a close, but no full year of positive EPS reported on the merged share: it has reported no full year yet, and Grupo "
                "Ferrovial's EPS, on its own shares, is never substituted"]
    verdicts = [year_verdict(a, as_of) for a in years]
    if any(ok for ok, _ in verdicts):
        return []
    return ["a close, but no usable full year of positive EPS on the merged share: " + "; ".join(w for _, w in verdicts)]


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# FER: the buildability gate\n\nGenerated by `retro/build_fer.py --gate-md` (retro/README.md, \"FER\"). Each weekly date (the "
                 "last trading day of its ISO week in Madrid; from the week of the first release a model can read, in a release's week the first trading "
                 "day after it) and the reason method r2 cannot build it, or that it passes the gate (its model is in this folder), from "
                 "documents public on that date.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate (built)" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {len(sec) - n_pass} refused\n")
        fh.write("```\n")


def rule_t(rt):
    """Rule T thresholds from the annual values: XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond the worst;
    rounded half up to whole percent and to 10 bp."""
    out = {}
    for k, unit in RULE_T_UNITS.items():
        assert rt[k]["unit"] == unit and not rt[k]["lower_is_better"], (k, "the fact sheet's unit or direction differs")
        v = sorted(rt[k]["values"].values())
        n = len(v)
        assert n >= 2, (k, "rule T needs at least two annual values")
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        rd = lambda x: math.floor(x / unit + 0.5) * unit
        out[k] = (rd(v[0] - (med - v[0])), rd(v[0]), rd(med), rd(v[-1]))
        assert tuple(rt[k]["thresholds"][s] for s in ("BEAR", "BASE", "BULL", "XBULL")) == out[k], (k, "stored thresholds differ")
    return out


def derived(p, as_of):
    """A print's quarter from its cumulative figures, and the figures it states for the year to date, as public on AS_OF."""
    r = p["raw"]
    assert set(p) <= PRINT_KEYS and set(r) <= RAW_KEYS, (p["quarter"], "a field with no encoding yet; decide one first")
    assert r["months"] == 3 * p["q"] and (p["q"] == 1 or r.get("whole_year", False)) == ("before" not in r), p["quarter"]
    qv = lambda f, i: r[f + "_ytd"][i] - (r["before"][f + "_ytd"][i] if "before" in r else 0)
    s, s0 = qv("sales", 0), qv("sales", 1)
    m = lambda f, i: qv(f, i) / (s, s0)[i] * 100
    later = p.get("accounts_later")
    later = later if later and later["published"] <= as_of else {}
    lfl = r["comparable_pct"] if r["comparable_pct"] is not None else later.get("comparable_pct")
    traffic = r["traffic_pct"] if r["traffic_pct"] is not None else later.get("traffic_pct")
    nps = [r["np_ytd"]] + ([r["before"]["np_ytd"]] if "before" in r else [])      # from 2022 on some reports print no net profit
    span = {3: f"Q1 {p['fy']}", 6: f"H1 {p['fy']}", 9: f"9M {p['fy']}", 12: f"FY{p['fy'] % 100:02d}"}[r["months"]]
    ytd = round((r["sales_ytd"][0] / r["sales_ytd"][1] - 1) * 100, 1)
    return {"sales_b": round(s / 1000, 4), "sales_pct": round((s / s0 - 1) * 100, 1), "lfl_pct": lfl if lfl is not None else ytd,
            "lfl_basis": span if lfl is not None else f"{span}, as reported: no like-for-like figure public", "lfl_stated": lfl is not None, "span": span,
            "traffic_pct": traffic, "order_b": round(r["order_book"] / 1000, 4), "order_pct": round((r["order_book"] / r["order_book_prior"] - 1) * 100, 1)
            if r["order_book_prior"] else None,      # no report of the year before in the sheet (2014's quarters)
            "rbe_margin": round(m("rbe", 0), 2), "rbe_bp": round((m("rbe", 0) - m("rbe", 1)) * 100, 1),
            "re_margin": round(m("re", 0), 2), "re_bp": round((m("re", 0) - m("re", 1)) * 100, 1),
            **({"np_m": round(qv("np", 0), 1), "np_prior_m": round(qv("np", 1), 1)} if None not in nps else
               {"np_text": f"net profit {money_m(nps[0][0])} vs {money_m(nps[0][1])} in {span}, as a report before it prints none" if nps[0] else
                f"no net profit in the {span} report"})}


def history(as_of, facts):
    """The latest accounts public on AS_OF, extended by a Q4 release's year until the next accounts."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of and v["eps_normalized"]]
    if not vs:
        sys.exit(f"{as_of}: the year that passes the gate has no accounts public yet")
    h = json.loads(json.dumps(vs[-1]))
    assert all(h["one_off_tests"][y]["kept"] for y in h["eps_normalized"]), (h["source"], "a kept year fails the one-off test")
    h["extended"] = ""
    reported = lambda: {int(y) for y in set(h["eps_normalized"]) | set(h["eps_excluded"])}
    for p in facts["prints"]:
        a = p.get("fy_actual")
        if p["published"] > as_of or not a or a["fy"] <= max(reported()):     # only a year after the latest one
            continue
        y, t, note = str(a["fy"]), a["one_off_test"], a.get("excluded_note")
        if a["accounts_published"] > as_of:            # the list public with the results decides until the accounts are public
            t, note = a["release_test"], a.get("excluded_note_release")
        if t["kept"]:
            h["eps_normalized"][y] = a["eps"]
            h.update(prev_fy_pretax_margin=a["pretax_margin"], check_year=a["fy"], tax_rate=a["tax_rate"])
        else:
            assert note, (p["quarter"], "an excluded year needs its words")
            h["eps_excluded"][y] = note
        h["revenue_b"][y] = round(a["revenue_m"] / 1000, 4)          # the share count comes with the accounts
        if a.get("restates_revenue"):                                # the form restates the year before without the discontinued operation
            h["revenue_b"].update(a["restates_revenue"])
            h["revenue_note"] += DISCONTINUED
            h["discontinued"] = True
            h["prev_fy_pretax_margin"], h["tax_rate"] = a["restates_margin"]
        if a.get("groups"):
            h.update(groups=a["groups"], groups_basis=a["groups_basis"])
        h.update(prev_fy_sales_growth=a["sales_growth"], fy_label=f"FY{a['fy'] % 100:02d}")
        h["extended"] += f"; FY{a['fy'] % 100:02d} from the {p['quarter']} release ({p['source']}, {p['published']})"
    last = max(reported())
    for k in ("eps_normalized", "eps_excluded", "revenue_b", "shares_m"):   # the ten fiscal years to the latest
        h[k] = {y: x for y, x in h[k].items() if int(y) > last - 10}
    return h


def build(as_of, facts, raw, spx, engine, out):
    if as_of not in raw:
        sys.exit(f"{as_of} is not a trading day of the share")
    assert as_of <= LAST_READ, (as_of, f"the documents were read to {LAST_READ}: extend the fact sheet first")
    assert min(raw) == facts["series_start"] == LISTING, "a bar from before the merged share"
    assert rule_t(facts["rule_t"]) == ENGINE_THRESHOLDS, "the engine's thresholds must follow rule T on the fact sheet's values"
    for k in ("events", "restatements", "guides", "splits"):
        assert not [e for e in facts[k] if e["published"] <= as_of], (k, "needs its encoding first")
    px = raw
    h = history(as_of, facts)
    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}
    excluded = {int(k): v for k, v in h["eps_excluded"].items()}
    cur_fy = max(set(eps_hist) | set(excluded)) + 1
    public = [p for p in facts["prints"] if p["published"] <= as_of and "raw" in p]
    prints = [p for p in public if p["fy"] + (1 if p["q"] == 4 else 0) >= cur_fy]
    if not prints:
        sys.exit(f"{as_of}: no print of FY{cur_fy} is in the fact sheet for this date")
    latest = prints[-1]
    prev = public[public.index(latest) - 1]
    D, DP = derived(latest, as_of), derived(prev, as_of)
    last_fy = max(eps_hist)       # the last full year in the history: the year before the current one unless that year is excluded
    assert all(y in excluded for y in range(last_fy + 1, cur_fy)), (as_of, "a year missing from the history")
    fy_e, fy_e_s, fy_h, fy_now = f"FY{cur_fy}E", f"FY{cur_fy % 100:02d}E", f"FY{cur_fy + 2}E", f"FY{cur_fy % 100:02d}"
    per, src_doc = latest["quarter"], f"{latest['quarter']} release"
    per = f"FY{latest['fy']}" if latest["raw"].get("whole_year") else per

    # ── current-FY EPS: no guide in numbers, so the last full year's EPS stands (the rollover rule) ──
    eps_now = eps_hist[last_fy]
    eps_label = f"{fy_e}: no EPS guide in the company's reports ({src_doc}), so FY{last_fy % 100:02d}'s €{eps_now:.2f} stands (the rollover rule)"
    eps_label += "".join(f"; FY{y % 100:02d} is excluded: {excluded[y]}" for y in range(last_fy + 1, cur_fy))
    gr = D["lfl_pct"]
    fwd = (gr, gr)
    kind = "like-for-like sales growth" if D["lfl_stated"] else "sales growth as reported"
    fwd_label = fwd_short = f"{D['span']} {kind}"
    fwd_period = latest["next_print"].split(" results")[0]
    ls = latest["source"] if latest["raw"]["comparable_pct"] is not None else (latest["accounts_later"]["source"] if D["lfl_stated"] else None)
    fwd_comment = (f"no sales guide in numbers: {latest.get('lfl_words', chr(39).join(('the growth ', 'en términos comparables', '')))} that the {D['span']} report states for the period ({ls})" if D["lfl_stated"] else
                   f"no sales guide in numbers, and no document public on this date states {D['span']}'s like-for-like growth: the growth as reported ({latest['source']})")

    # ── market statistics, prices truncated at AS_OF, from the merged share's first session ──
    days = sorted(d for d in px if d <= as_of)
    close = px[as_of][2]
    assert minus_years(as_of, 1) >= LISTING
    yr = [d for d in days if d > minus_years(as_of, 1)]
    low52, high52 = min(px[d][1] for d in yr), max(px[d][0] for d in yr)
    common = [d for d in yr if d in spx]
    ra = [math.log(px[common[k]][2] / px[common[k - 1]][2]) for k in range(1, len(common))]
    rm = [math.log(spx[common[k]][2] / spx[common[k - 1]][2]) for k in range(1, len(common))]
    ma, mm = sum(ra) / len(ra), sum(rm) / len(rm)
    vol = (sum((x - ma) ** 2 for x in ra) / len(ra)) ** 0.5 * 252 ** 0.5
    beta = (sum((x - ma) * (y - mm) for x, y in zip(ra, rm)) / len(ra)) / (sum((y - mm) ** 2 for y in rm) / len(rm))
    eps = {**eps_hist, cur_fy: eps_now}
    fy = lambda d: min(int(d[:4]), cur_fy)          # a day past the last reported year keeps the current year's EPS
    window = [d for d in days if d > minus_years(as_of, 10) and fy(d) >= min(eps_hist)]     # from the first year in the history
    gone = sorted({fy(d) for d in window} & set(excluded))
    window = [d for d in window if fy(d) not in excluded]
    assert all(fy(d) in eps for d in window), (as_of, "P/E window needs EPS for every fiscal year")
    assert set(gone) <= WINDOW_GAPS, (as_of, gone, "an excluded year inside the window needs its wording first")
    years = (dt.date.fromisoformat(as_of) - dt.date.fromisoformat(window[0])).days / 365.25
    window_label = ("10-yr" if years > 9.9 else f"{years:.1f}-yr") + "".join(f" ex-FY{y % 100:02d}" for y in gone)
    win_note = f"; the days of {' and '.join(str(y) for y in gone)}, out of the EPS history, have no P/E" if gone else ""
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

    # ── durability and themes, from the accounts' own words ──
    why = f"{h['words_from']}: " + " ".join(f"'{q}'" for q in h["why_quotes"])
    live = sorted(((t["live_from"], k, t["scope"]) for k, t in retro_tool.load_taxonomy()["themes"].items() if t["live_from"] <= as_of))
    live_k = [k for _, k, _ in live]
    assert set(live_k) <= LIVE_READ, (as_of, "a live theme the Ferrovial accounts were not read for", live_k)
    reads = {}
    for r in facts["theme_reads"]:                        # each theme's latest reading public on AS_OF
        if r["published"] <= as_of and r["theme"] in live_k:
            reads[r["theme"]] = r
    assert all(k == "OFFSHORE" or k in reads for k in live_k), (as_of, "a live theme with no reading")
    why += "; of the live disruption themes, " + ", ".join(f"{k} {'is scoped to' if n == 0 else 'to'} '{sc}'" for n, (_, k, sc) in enumerate(live))
    for k, r in sorted(reads.items()):
        why += f"; {k} read on the {r['doc']} ({r['source']}, {r['published']}): {r['reading']}"
    why += ", so the watch list is empty"

    pre = fwd_period
    after_print = [p for p in prints if p["published"] < as_of and not any(p["published"] < d < as_of for d in days)]
    tag = f"(day after the {after_print[-1]['quarter']} print)" if after_print else f"(pre-{pre} print)"
    if [p for p in prints if p["published"] == as_of]:
        tag = f"(first close after the {latest['quarter']} print)"

    name = ([n for n in facts["company_names"] if n["published"] <= as_of] or [None])[-1]
    company = name["name"] if name else facts["company"]
    div = [d for d in facts["dividends"] if d["published"] <= as_of and d["annual"]][-1]        # the last two guaranteed prices together
    if "parts" in div:                 # from 2022 on: the last two flexible dividends, and a cash dividend declared since the older of them
        two = [next(d for d in facts["dividends"] if d["source"] == x) for x in div["parts"]]
    else:
        two = facts["dividends"][facts["dividends"].index(div) - 1:][:2]
    kinds = {d.get("kind", "right") for d in two}
    div_line = (f"CONS_DIVIDEND = {div['annual']:.4f}   # " + " + ".join(f"€{d['amount']:.4f} ({d['source']}{', cash only' if d['kind'] == 'cash' else ''})" for d in two)
                + ", gross: the cash prices of the last two flexible dividends" + (" and the cash dividend declared since the older of them" if "cash" in kinds else "")
                ) if kinds - {"right"} else (f"CONS_DIVIDEND = {div['annual']:.3f}   # €{two[0]['amount']:.3f} + €{two[1]['amount']:.3f}, the cash prices the company guaranteed for the free allotment "
                f"rights of its last two 'Ferrovial Dividendo Flexible' issues ({two[0]['source']}, {two[1]['source']})")
    program = [b for b in facts["buyback_programs"] if b["published"] <= as_of][-1]       # text only: BASE's net share change is the history's
    capital_return = f"{'dividends' if 'cash' in kinds else 'a flexible dividend'} of €{div['annual']:.3f} a year{', most of it' if 'cash' in kinds else ''} in cash or shares, {program['text']} ({program['source']}, {program['published']})"
    shares = {int(k): v for k, v in h["shares_m"].items()}
    buy_txt = "net share change in BASE" if len(shares) > 1 else "one share count in the history: no net buyback in BASE"
    last_acc = h["published"]                 # a note stands until the next accounts, or a later note that replaces it
    notes = [n for n in facts["notes"] if last_acc <= n["published"] <= as_of]
    done = {n.get("replaces") for n in notes}
    notes = [n for n in notes if n["source"] not in done]
    balance = (f"FY{int(h['kind'][2:6]) % 100:02d} {h['ocf_label']} €{h['ocf_b']:.3f}B, net cash outside them €{h['net_cash_b']:.3f}B at its end, "
               f"dividend €{div['annual']:.3f} a year; {buy_txt}")
    for n in notes:
        assert n["kind"] in NOTE_KINDS, (n, "needs its encoding first")
        balance += f"; text only: {n['text']} ({n['source']}, {n['published']})"
    year_ago = [p for p in public if p["fy"] == latest["fy"] - 1 and p["q"] == latest["q"]]       # its order book is the comparison
    ids = [h["source"]] + h["also_sources"] + [p["source"] for p in prints] + [p["source"] for p in year_ago] + [prev["source"]]
    ids += [latest["raw"]["before"]["source"]] if "before" in latest["raw"] else []
    ids += [ls] if ls else []
    if latest.get("also_sources"):
        ids += latest["also_sources"]
    elif not latest["raw"]["comparable_pct"] and latest["q"] == 4:
        ids += {"FR20": ["FR21"], "FR26": ["FR27"], "FR32": ["FR33"]}[latest["source"]]       # the day's presentation: the order book
    ids += [s for y, s in facts["rule_t"]["comparable"]["sources"].items()] + [facts["listing"]["source"], *(d["source"] for d in two), program["source"]]
    ids += [n["source"] for n in notes]
    stake = ([x for x in facts.get("stakes", []) if x["published"] <= as_of] or [None])[-1]
    ids += ([name["ratio_source"], name["source"]] if name else []) + ([stake["source"]] if stake else [])
    sources = [dict(id=x, **{k: v for k, v in facts["sources"][x].items() if k != "file"}) for x in dict.fromkeys(ids)]
    sources.append({"id": "Y0", "published": as_of,
                    "title": f"Yahoo Finance daily prices, {company} (FER.MC) and S&P 500, truncated at AS_OF",
                    "url": "https://finance.yahoo.com/quote/FER.MC/history",
                    "supports": f"close €{close:.2f} as traded on AS_OF, the 52-week range, realized vol, beta, the {window_label} P/E "
                                f"distribution (daily closes from {window[0]})" + (f"; {name['text']} (ISIN {name['isin']}, {name['ratio_source']}, {name['source']})" if name else "")})
    for s in sources:
        assert s["published"] <= as_of, (as_of, s["id"])

    LATEST = {"quarter": per, "release": latest["release"], **{k: v for k, v in D.items() if k not in ("lfl_stated", "span")}}
    rev = {int(k): v for k, v in h["revenue_b"].items()}
    last_rev_y = max(rev)
    fy_rev = rev[last_rev_y] * (1 + gr / 100)
    franchise = (f"Franchise: {h['fy_label']} sales {h['prev_fy_sales_growth']:+.1f}% as reported; {D['span']} 407 ETR traffic "
                 + (f"{D['traffic_pct']:+.1f}%" if D["traffic_pct"] is not None else "n/r") + f", construction order book {D['order_pct']:+.1f}%")
    sh_y = max(shares)
    activity = stake["text"] if stake else "The 407 ETR (43.23%) and Heathrow (25%) are equity accounted: their profit is in net profit, not in sales or margins"
    if int(h["kind"][2:6]) >= 2022:
        activity += ". Services, sold by the end of 2022, is a discontinued operation: what is left of its result is in net profit too"
    elif h.get("discontinued") or latest["fy"] > 2018:           # from the FY2018 results on
        activity += ". Services is a discontinued operation: its result is in net profit too"
    if latest["fy"] == 2019:
        activity += ". EBITDA is before IFRS 16, as the reports set it against 2018"
    if latest["raw"].get("whole_year"):
        activity += ". The figures above are the year's: no report restates the first nine months without Services"
    R = repr
    excl_note = "; ".join(f"FY{y % 100:02d} excluded: {t}" for y, t in sorted(excluded.items())) or "no year since 2014 is excluded"
    head = f"""#!/usr/bin/env python3
\"\"\"
FER Signal Model  ·  RETROSPECTIVE as of {as_of}  {tag}  (methodology v2, retro method r2)
──────────────────────────────────────────────────────────────────────
{company} (Mercado Continuo: FER)  ·  {h.get("business", "Construction, services, toll roads, airports")}
Generated by retro/build_fer.py from retro/facts/FER.json: the constants below are the facts public on
AS_OF; the engine underneath derives every scenario input from them by frozen rules. Do not edit by hand.

Format: segment bridge → signal dashboard → bear anatomy → updated EPP →
        conservative growth → volatility context → probability → robustness
\"\"\"

# ── RETROSPECTIVE FRAME ───────────────────────────────────────────────────────
TICKER      = "FER"
LISTED_SYMBOL = "FER"
YAHOO_SYMBOL = "{SYMBOL}"
COMPANY     = {R(company)}
AS_OF       = "{as_of}"
PRICE_DATE  = "{as_of}"
METHODOLOGY = ("house v2 (EPP-distance adjustment), 6-section format; retro method r2: scenario inputs "
               "derived from dated facts by frozen rules (retro/README.md); infrastructure signals")
SOURCES = {json.dumps(sources, ensure_ascii=False, indent=4)}

# Durability as judged on AS_OF from the dated facts above.
PIT_PROFILE = {{
    "kind": "CYCLICAL",
    "risk": 2,
    "why": {R(why)},
    "theme_watch": [],
    "evidence": [],
}}

# ── FACTS: market (prices truncated at AS_OF, as traded on each day, from the merged share's first session) ──
LISTING_DATE    = "{LISTING}"   # first session of the merged share
CURRENT_PRICE   = {close:.3f}   # EUR, Mercado Continuo close {as_of}
REQUIRED_RETURN = 0.15
HORIZON_YEARS   = 2
PE_PCTL         = {R(pctl)}   # current-FY P/E over the window below
PE_NOW_PCTL     = {pe_now_pctl}    # share of those daily P/Es at or below the AS_OF one
WINDOW_LABEL    = {R(window_label)}   # P/E window: {window[0]} .. AS_OF ({len(window)} trading days{win_note})
YEARLY_MIN_PE   = {R(yearly)}   # (calendar year, lowest P/E, date)
VOL_ANNUAL_PCT  = {vol:.3f}   # realized 1 yr, daily log returns
VOL_BETA        = {beta:.2f}    # 1-yr beta vs S&P 500, on the days both trade
VOL_52W_LOW     = {low52:.2f}
VOL_52W_HIGH    = {high52:.2f}
REF_LOW         = {px[ref][2]:.2f}   # lowest close of the year, {ref}
REF_LOW_LABEL   = {R(MONTHS[int(ref[5:7]) - 1])}

# ── FACTS: company history ({h["source"]}, vintage {h["published"]}) ──
EPS_NORM      = {R(dict(sorted(eps_hist.items())))}   # {h["normalization"]}{h["extended"]}
EPS_EXCLUDED  = {R(sorted(excluded))}   # {excl_note}
REVENUE_HIST  = {R(dict(sorted(rev.items())))}   # EUR bn; {h["revenue_note"]}
SHARES_HIST   = {R(dict(sorted(shares.items())))}   # {h["shares_note"]}
FY_E, FY_E_S, FY_H, FY_PREV = {R(fy_e)}, {R(fy_e_s)}, {R(fy_h)}, {R(h["fy_label"])}
PREV_FY_MARGIN = {h["prev_fy_pretax_margin"]}   # profit before tax on sales, FY{h["check_year"] % 100:02d}
CHECK_PRETAX_MARGIN = {h["prev_fy_pretax_margin"]}   # the same
TAX_RATE      = {h["tax_rate"]}   # FY{h["check_year"] % 100:02d}'s income tax on profit before tax
{div_line}
VOL_DIVIDEND  = CONS_DIVIDEND
MARGIN_SIGNAL_NAME = "EBIT margin change"
KIND_TEXT     = "An infrastructure group"

# ── FACTS: latest print ({latest["source"]}, published {latest["published"]}) and {fy_now} outlook ──
LATEST          = {R(LATEST)}
PREV_SEG        = {R((DP["lfl_pct"], DP["lfl_basis"]))}
EPP_TODAY_EPS   = {eps_now}   # {eps_label}
EPS_LABEL       = {R(eps_label)}
FWD_GUIDE       = {R(fwd)}   # {fwd_comment}
FWD_GUIDE_LABEL, FWD_PERIOD, FWD_BASIS_SHORT = {R(fwd_label)}, {R(fwd_period)}, {R(fwd_short)}
GUIDE_TEXT      = {R(f"{fy_now} outlook ({src_doc}): no group sales, EPS or margin guide in numbers")}
MARGIN_GUIDED   = False   # no margin guide: no guided step; the signal uses the latest quarter's change
FY_MARGIN_BASE  = {h["prev_fy_pretax_margin"]}
FY_REVENUE_B    = {fy_rev:.4f}
FY_REVENUE_LABEL = {R(f"no {fy_now} sales guide in numbers: {fwd_label} on FY{last_rev_y % 100:02d} (display)")}
SHARES_DIL_B    = {round(shares[sh_y] / 1000, 6)!r}   # average shares, bn (FY{sh_y % 100:02d}; {h["shares_note"]})
GROUPS          = {R([tuple(x) for x in h["groups"]])}
GROUPS_BASIS    = {R(h["groups_basis"])}
NEXT_PRINT      = {R(latest["next_print"])}
SHARE_GAIN_TEXT = {R(franchise)}
BALANCE_TEXT    = {R(balance)}
ACTIVITY_TEXT   = {R(activity)}
CAPITAL_RETURN  = {R(capital_return)}
THEME_FACTORS   = []
THEME_SIGNAL_NAME    = "Disruption theme: none in scope"
THEME_SIGNAL_TRIGGER = "No live theme is in scope"
THEME_SUMMARY        = "no live disruption theme is in scope; none has dated evidence"
KEY_TRIGGER_TAIL     = {R("Net profit also carries asset sales and" + chr(10) + "  derivative marks that sales and margins do not show.")}
CATALYST_3      = {R(f"(3) The {fy_now} outlook — no group sales, EPS or margin guide in numbers")}
CATALYST_4      = {R(f"(4) Cash — net cash outside infrastructure projects, €{h['net_cash_b']:.3f}B at the end of FY{int(h['kind'][2:6]) % 100:02d}, and the projects' dividends")}
"""
    if name:                                  # the engine's own first comment names the company
        assert engine.count("# Ferrovial, S.A. (") == 1
        engine = engine.replace("# Ferrovial, S.A. (", f"# {company} (")
    if "np_text" in D:                        # a report without a net profit
        line = """      + f"; net profit {CUR}{L['np_m']:,.0f}M vs {CUR}{L['np_prior_m']:,.0f}M")"""
        assert engine.count(line) == 1
        engine = engine.replace(line, """      + f"; {L['np_text']}")""")
    os.makedirs(os.path.join(out, as_of), exist_ok=True)
    with open(os.path.join(out, as_of, "model.py"), "w", encoding="utf-8") as fh:
        fh.write(head + engine)
    return tag, per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--check", nargs=2, metavar=("START", "END"), help="report which weekly dates pass the gate")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--gate-md", action="store_true", help="write GATE.md: the gate's result on every weekly date of each range")
    ap.add_argument("--facts", default=FACTS)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(a.facts, encoding="utf-8") as fh:
        facts = json.load(fh)
    days, closes = market()
    memo = {d: i for i, d in enumerate(sorted(closes))}
    order = sorted(closes)
    g = lambda d: gate(d, facts, {k: closes[k] for k in order[:memo[d] + 1]} if d in memo else {k: c for k, c in closes.items() if k <= d})
    if a.gate_md:
        secs = [[(d, g(d)) for d in weeks(s, e, days, facts)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print("; ".join(f"{len(s)} dates, {sum(1 for _, w in s if w)} refused" for s in secs))
        return
    span = a.weekly or a.check
    dates = weeks(*span, days, facts) if span else sorted(a.dates)
    assert dates, "no date given"
    assert max(dates) <= LAST_READ, f"the documents were read to {LAST_READ}: later dates need their facts first"
    res = {d: g(d) for d in dates}
    passing = [d for d in dates if not res[d]]
    if a.json:
        print(json.dumps(passing))
        return
    built = 0
    raw, spx = (series(), load_series("^GSPC")) if passing and not a.check else ({}, {})
    engine = open(ENGINE, encoding="utf-8").read() if passing else ""
    for d in dates:
        if res[d]:
            print(f"{d}  refused: " + "; ".join(res[d]))
        elif a.check:
            print(f"{d}  passes the gate")
        else:
            tag, q = build(d, facts, raw, spx, engine, os.path.abspath(a.out))
            built += 1
            print(f"{d}  {tag:<44}  latest print {q}")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(dates) - len(passing)} refused; {built} built")


if __name__ == "__main__":
    main()
