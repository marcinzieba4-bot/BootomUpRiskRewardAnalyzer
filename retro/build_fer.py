#!/usr/bin/env python3
"""
FER (Ferrovial, S.A., Madrid) retrospective builder: so far the buildability gate alone, because no weekly date to 2013-12-31 passes it.

    python3 retro/build_fer.py --weekly 2008-01-01 2013-12-31      # every date refused, each with its reason
    python3 retro/build_fer.py --gate-md                           # rewrite staging/retrospective/FER/GATE.md
    python3 retro/build_fer.py --check START END --json            # the dates that pass the gate as JSON

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, of the company whose accounts the series follows, and
(2) the stock's own P/E: at least one full fiscal year of positive EPS on the priced shares that passes the one-off tests, as documents
public on that date report it (the listing rule; another listing's history is never substituted: TMUS, KHC, PSX, CTVA, DOW):
  (1) price: the merged share's first session was 2009-12-07. Yahoo's FER.MC closes of 2004-10-27 to 2009-12-04 are Cintra's, and no close of
      Grupo Ferrovial, S.A. is in the series from 2004-10-27 on. This file reads NO close before the listing: closes() drops them unread and
      asserts it; the calendar of earlier weeks comes from the trading days' dates alone;
  (2) anchor: each full year reported on the merged share, with the AAPL FY2002 test (listed one-off charges larger than net income) and its
      AVGO FY2018 mirror (listed one-off benefits larger than the income without them) on the after-tax items its own documents list.
A date that passes stops the build: the range that finds the first one writes the quarters, signals, thresholds and the engine first.
Weekly dates: the last trading day of each ISO week on Madrid's trading days (no earnings-week shift while no model exists; the KHC rule).
"""
import argparse
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import retro_tool  # noqa: E402

FACTS = os.path.join(HERE, "facts", "FER.json")
OUT = os.path.join(ROOT, "staging", "retrospective", "FER")
SYMBOL = "FER.MC"
LISTING = "2009-12-07"     # the fact sheet's first session of the merged share must agree
GATE_RANGES = [("2008-01-01", "2013-12-31")]
LAST_READ = "2013-12-31"   # the documents were read to this day: later dates need their facts first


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


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def money(x):
    return f"-€{-x:.2f}" if x < 0 else f"€{x:.2f}"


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
                 "last trading day of its ISO week in Madrid) and the reason method r2 cannot build it, from documents public on that date.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {len(sec) - n_pass} refused\n")
        fh.write("```\n")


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
    g = lambda d: gate(d, facts, {k: c for k, c in closes.items() if k <= d})
    if a.gate_md:
        secs = [[(d, g(d)) for d in weekly_dates(s, e, days)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print("; ".join(f"{len(s)} dates, {sum(1 for _, w in s if w)} refused" for s in secs))
        return
    span = a.weekly or a.check
    dates = weekly_dates(*span, days) if span else sorted(a.dates)
    assert dates, "no date given"
    assert max(dates) <= LAST_READ, f"the documents were read to {LAST_READ}: later dates need their facts first"
    res = {d: g(d) for d in dates}
    passing = [d for d in dates if not res[d]]
    if a.json:
        print(json.dumps(passing))
        return
    for d in dates:
        print(f"{d}  " + ("passes the gate" if not res[d] else "refused: " + "; ".join(res[d])))
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(dates) - len(passing)} refused; 0 built")
    if passing and not a.check:
        sys.exit("a date passes the gate, and FER has no engine yet: encode the quarters, signals and thresholds first (retro/README.md, \"FER\")")


if __name__ == "__main__":
    main()
