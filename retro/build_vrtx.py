#!/usr/bin/env python3
"""
VRTX (Vertex Pharmaceuticals Incorporated) retrospective builder: the buildability gate (retro/README.md, "VRTX").

    python3 retro/build_vrtx.py --weekly 2008-01-01 2013-12-31        # every date refused, with its reason; nothing written
    python3 retro/build_vrtx.py --gate-md                             # rewrite staging/retrospective/VRTX/GATE.md (every range)
    python3 retro/build_vrtx.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's VRTX test)
    python3 retro/build_vrtx.py --keep-2011 --weekly START END        # sensitivity only: 2011's GAAP $0.14 kept as an anchor
    python3 retro/build_vrtx.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
                                                                      # (both write nothing; neither is the rule)
    python3 retro/build_vrtx.py 2012-02-03                            # one date

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS, among the ten to the latest one, that is not distorted by one-offs:
  (1) price: Yahoo's VRTX series is Vertex's Nasdaq common stock from 1991-07-24, so every date of 2008-2013 has a close;
  (2) anchor: the latest 10-K vintage public on the date, extended by a Q4 release's year from the release until the 10-K that reports it
      (the CHTR q4_actuals encoding). A loss has no P/E (the loss rule of F, MU, CRM, CHTR and MRNA); an interim period is not a year (the
      CTVA 2017 rule); a positive year that fails the one-off tests, with no published figure excluding only the one-offs, is excluded (the
      AAPL FY2002 test and its AVGO FY2018 mirror; CHTR FY2017, a first positive year, the V FY2008 rule for a history it leaves empty).
Vertex's years are losses from 1994 to 2010 and in 2012. 2011's GAAP $0.14 is net income of $29.574M, in which the one-off lines the Q4
2011 release lists net to a benefit of $201.330M after tax ($250M and $65M of milestones against a $105.8M impairment, financing costs
and restructuring): without them the year is a loss, so the mirror test is met and 2011 anchors nothing. So no weekly date of 2008-2013
passes the gate. A date with no usable anchor is refused, never patched with another measure.

To extend (2014 on): append the later vintages, Q4 releases, tests and interims to the sheet (gen_vrtx_1417.py) and add the range to
GATE_RANGES. The first range with a passing date also adds the model (the MRNA 2022-2026 pattern: the short-history code path of
build_mrna.py, VRTX's own signals and rule-T thresholds in retro/templates/vrtx_engine.py.tmpl); until then main() stops at such a date.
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

FACTS = os.path.join(HERE, "facts", "VRTX.json")
ENGINE = os.path.join(HERE, "templates", "vrtx_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "VRTX")
SYMBOL = "VRTX"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31")]


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def usd(e):
    return f"$({-e:.2f})" if e < 0 else f"${e:.2f}"


def check_test(t):
    """Re-derive a one-off test from its lines: every listed line summed, recurring lines left out. Positive adjustments are charges the
    company adds back, negative ones benefits it removes."""
    one = round(sum(x["adjustment_m"] for x in t["lines"] if not x["recurring"]), 3)
    without = round(t["income_m"] + one, 3)
    distorted = (one > t["income_m"]) if one >= 0 else (-one > without)
    assert (t["one_off_adjustment_m"], t["income_without_m"], t["distorted"]) == (one, without, distorted), (t["fy"], one, without, distorted)
    assert t["income_m"] > 0, (t["fy"], "the test is for a year with income; a loss needs none")


def latest(as_of, facts):
    """The latest vintage public on AS_OF, extended by the Q4 releases' years until the 10-K that reports them; the ten years to the latest."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None, {}, []
    v = max(vs, key=lambda v: v["published"])
    q4 = [a for a in facts["q4_actuals"] if a["published"] <= as_of and str(a["fy"]) not in v["periods"]]
    years = {**v["periods"], **{str(a["fy"]): a["period"] for a in q4}}
    last = max(int(y) for y in years)
    return v, {y: p for y, p in years.items() if int(y) > last - 10}, q4


def ttm(as_of, facts, years):
    """The sensitivity's trailing-twelve-month EPS: the last full year plus the latest public interim of the next year less its year-ago
    period (per-share figures on different share counts summed: an approximation, never a rule)."""
    last = max(years, key=int)
    ins = [i for i in facts["interims"] if i["published"] <= as_of and i["fy"] == int(last) + 1]
    if not ins:
        return years[last]["eps_diluted"]
    i = max(ins, key=lambda i: i["published"])
    return round(years[last]["eps_diluted"] + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2)


def gate(as_of, facts, px, keep=(), ttm_reading=False):
    """The reasons a date cannot be built (empty: it passes the gate). keep and ttm_reading are the sensitivities, never the rule."""
    why = []
    if as_of not in px:
        why.append(f"no {SYMBOL} close on {as_of}")
    v, years, q4 = latest(as_of, facts)
    if v is None:       # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no 10-K of Vertex is in the fact sheet on {as_of}"]
    tests = {}
    for t in sorted((t for t in facts["one_off_tests"] if t["published"] <= as_of), key=lambda t: t["published"]):
        check_test(t)
        tests[str(t["fy"])] = t
    positive = {y for y, p in years.items() if p["eps_diluted"] > 0}
    for y in positive:
        assert y in tests, (as_of, y, "a positive year needs its one-off test first")
    out = {y for y in positive if tests[y]["distorted"] and tests[y]["figure_without_published"] is None and int(y) not in keep}
    if positive - out or (ttm_reading and ttm(as_of, facts, years) > 0):
        return why
    src = f"the {v['fy_label']} 10-K ({v['source']}, {v['published']})" + "".join(
        f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
    txt = "no usable year of EPS in " + src + ": " + ", ".join(
        f"{y} {usd(p['eps_diluted'])}" + (" excluded" if y in out else "") for y, p in sorted(years.items()))
    for y in sorted(out):
        t = tests[y]
        kind = "benefit" if t["one_off_adjustment_m"] < 0 else "charge"
        rest = f"a loss of ${-t['income_without_m']:.1f}M" if t["income_without_m"] < 0 else f"${t['income_without_m']:.1f}M"
        txt += (f"; {y} is distorted: its listed one-offs net to a {kind} of ${abs(t['one_off_adjustment_m']):.1f}M after tax against "
                f"${t['income_m']:.1f}M of net income, {rest} without them, and no filing publishes a figure excluding only them ({t['source']}, "
                f"{t['published']})")
    last = max(int(y) for y in years)
    ins = [i for i in facts["interims"] if i["published"] <= as_of and i["fy"] > last]
    if ins:
        i = max(ins, key=lambda i: i["published"])
        txt += (f"; latest interim, not a year: {i['months']} months of {i['fy']} {usd(i['ytd_eps_diluted'])} diluted ({i['source']}, "
                f"{i['published']})")
    return why + [txt]


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# VRTX: the buildability gate\n\nGenerated by `retro/build_vrtx.py --gate-md` (retro/README.md, \"VRTX\"). Each weekly date (each ISO "
                 "week's last trading day) and the reason method r2 cannot build it.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate" if not why else "not built: " + "; ".join(why)) + "\n")
            n = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n} pass the gate, {len(sec) - n} refused; nothing written\n")
        fh.write("```\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--keep-2011", action="store_true", help="sensitivity: 2011's GAAP EPS anchors (writes nothing)")
    ap.add_argument("--ttm", action="store_true", help="sensitivity: a trailing-twelve-month EPS anchors (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    vrtx, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(vrtx) == facts["series_start"], (min(vrtx), "Yahoo's VRTX series no longer starts where the fact sheet says")
    ev = retro_tool.chart(SYMBOL).get("events", {})
    got = sorted(dt.datetime.fromtimestamp(x["date"], dt.timezone.utc).date().isoformat() for x in ev.get("splits", {}).values())
    assert got == [s["effective"] for s in facts["splits"]] and not ev.get("dividends"), "a split or distribution needs its encoding first"
    sens = a.keep_2011 or a.ttm
    g = lambda d: gate(d, facts, {d: 1} if d in vrtx else {}, (2011,) if a.keep_2011 else (), a.ttm)
    if a.gate_md:
        assert not sens, "GATE.md is the rule's, never a sensitivity's"
        secs = [[(d, g(d)) for d in weekly_dates(s, e, spx)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    dates = sorted(set(a.dates + [d for r in (a.check, a.weekly) if r for d in weekly_dates(*r, spx)]))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    res = {d: g(d) for d in dates}
    passing = [d for d in dates if not res[d]]
    if a.check:
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    for d in dates:
        print(f"{d}  " + ("passes the gate" if not res[d] else "not built: " + "; ".join(res[d])))
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(dates) - len(passing)} refused; 0 built"
          + (" (sensitivity: nothing written)" if sens else ""))
    if passing and not sens:
        sys.exit(f"{passing[0]} passes the gate, but no print, guide or signal is in the fact sheet and the engine's thresholds are unset: "
                 "transcribe them first (retro/README.md, \"VRTX\")")


if __name__ == "__main__":
    main()
