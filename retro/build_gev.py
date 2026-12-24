#!/usr/bin/env python3
"""
GEV (GE Vernova Inc.) retrospective builder: the buildability gate (retro/README.md, "GEV").

    python3 retro/build_gev.py --weekly 2008-01-01 2026-12-18        # every date refused, with its reason; nothing written
    python3 retro/build_gev.py --gate-md                             # rewrite staging/retrospective/GEV/GATE.md
    python3 retro/build_gev.py --check START END --json              # the dates that pass the gate, as JSON
    python3 retro/build_gev.py --reading keep-2024 --weekly START END    # a sensitivity (READINGS below); never the rule, nothing written

The gate. On each as-of date method r2 needs (1) a regular-way close of the stock and (2) the stock's own P/E: at least one full fiscal year
of positive EPS of GE Vernova's own, published by that date and usable under the one-off tests.
  (1) price: Yahoo's GEV series starts on 2024-03-27 with when-issued trading, which is not read (the CTVA, DOW, CEG and MPC rule); regular-way
      trading began on 2024-04-02. General Electric's price and EPS are another company's.
  (2) anchor: the latest information statement or 10-K public on the date, extended by a Q4 release's year until the 10-K that reports it. A
      year counts if it is twelve months with a positive per-share figure the filing publishes as the company's own EPS, and if it passes the
      AAPL FY2002 test and its mirror. Quarters and year-to-date periods are not years, and pro forma figures are never used.
2021-2023 are losses, on the company's adjusted net income too. FY2024 and FY2025 are positive, but in each the listed one-off benefits are
larger than the income without them (the mirror test), and no filing publishes a full-year figure without only those items. A distorted year
can leave the history only while another usable year stays in it (the NKE FY2018 rule), and none does. So no weekly date to 2026-12-18 passes.

The first year that can anchor a P/E is one not yet reported on 2026-12-18. Then the prints, guides, dividends, signals (rule T) and an engine
have to be transcribed and chosen first: the builder stops at any date that passes the gate.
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

FACTS = os.path.join(HERE, "facts", "GEV.json")
OUT = os.path.join(ROOT, "staging", "retrospective", "GEV")
SYMBOL = "GEV"
RANGE = ("2008-01-01", "2026-12-18")
READINGS = {"keep-2024": "FY2024 counted although it fails the mirror test", "keep-2025": "FY2025 counted although it fails the mirror test",
            "keep-both": "both years counted", "ttm": "a trailing-twelve-month EPS counted as a year, with no one-off test",
            "pro-forma": "the information statements' pro forma EPS counted"}


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive); no print moves a date, as none is built."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def check_test(p):
    """Re-derive a year's one-off test from its listed items; both readings of the mirror test must agree."""
    t = p["one_off_test"]
    n, b, c = p["net_income_m"], sum(t["listed_benefits"].values()), sum(t["listed_charges"].values())
    assert (n, b, c) == (t["net_income_m"], t["benefits_m"], t["charges_m"]), t
    gross, net = b > n - b, (b - c) > n - (b - c)
    assert gross == net == t["distorted"] == (not t["kept"]), t
    return t


def history(as_of, facts):
    """The latest vintage public on AS_OF, its years extended by a Q4 release's year until the 10-K that reports it, and those releases."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None, {}, []
    v = max(vs, key=lambda x: x["published"])
    q4 = [p for p in facts["prints"] if p["published"] <= as_of and "fy_actual" in p and str(p["fy_actual"]["fy"]) not in v["periods"]]
    return v, {**v["periods"], **{str(p["fy_actual"]["fy"]): p["fy_actual"]["period"] for p in q4}}, q4


def _m(x):
    return f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


def _year(y, p):
    """One year as a refusal words it."""
    e = p["eps_diluted"]
    if e is None:
        return (f"{y} a loss, {_m(p['net_income_m'])}, no per-share figure"
                + (f" (adjusted by the company {_m(p['adjusted_net_income_m'])})" if "adjusted_net_income_m" in p else ""))
    if e <= 0:
        return f"{y} a loss, $({-e:.2f})"
    t = check_test(p)
    return (f"{y} ${e:.2f}, distorted: listed one-off benefits {_m(t['benefits_m'])} against {_m(t['income_without_benefits_m'])} of net income "
            f"without them (net of the listed charges {_m(t['benefits_m'] - t['charges_m'])} against {_m(t['income_without_items_m'])})")


def gate(as_of, facts, px, reading=None):
    """The reasons a date cannot be built (empty: it passes). A reason names nothing published after the date. `reading` is a sensitivity."""
    why = []
    if as_of not in px:
        why.append(f"no GEV close on {as_of}")
    elif as_of < facts["listing_date"]:
        why.append(f"a when-issued close only on {as_of}: when-issued days are not read")
    v, periods, q4 = history(as_of, facts)
    if v is None:
        return why + [f"no information statement or 10-K of GE Vernova is public on {as_of}"]
    years = {y: p for y, p in periods.items() if p["months"] == 12}
    keep = {"keep-2024": {"2024"}, "keep-2025": {"2025"}, "keep-both": {"2024", "2025"}}.get(reading, set())
    usable = [y for y, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0
              and (y in keep or check_test(p)["kept"])]
    last = max(years, key=int)
    after = [p for p in facts["prints"] if p["published"] <= as_of and p["fy"] == int(last) + 1]
    interim = max(after, key=lambda p: p["published"]) if after else None
    if reading == "pro-forma":
        usable += [y for y, p in years.items() if (p.get("eps_pro_forma") or 0) > 0]
    if reading == "ttm" and years[last]["eps_diluted"] is not None:
        t = years[last]["eps_diluted"] + (interim["ytd_eps_diluted"] - interim["prior_ytd_eps_diluted"] if interim else 0)
        usable += [f"TTM {t:.2f}"] if interim and t > 0 else []
    if usable:
        return why
    doc = f"the {v['fy_label']} 10-K" if v["kind"] == "10-K" else f"the {v['fy_label']}"
    src = f"{doc} ({v['source']}, {v['published']})" + "".join(f" and the {p['quarter']} release ({p['source']}, {p['published']})" for p in q4)
    pf = [f"{y} $({-p['eps_pro_forma']:.2f})" for y, p in sorted(years.items()) if p.get("eps_pro_forma") is not None]
    return why + ["no usable full year of positive EPS in " + src + ": " + "; ".join(_year(y, p) for y, p in sorted(years.items()))
                  + (f"; pro forma, never used: {', '.join(pf)}" if pf else "")
                  + (f"; latest interim, not a year: {interim['months']} months of {interim['fy']}, {interim['ytd_eps_diluted']:+.2f} "
                     f"({interim['source']}, {interim['published']})" if interim else "")]


def write_gate_md(rows, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# GEV: the buildability gate\n\nGenerated by `retro/build_gev.py --gate-md` (retro/README.md, \"GEV\"). Each ISO week's last trading "
                 "day and the reason method r2 cannot build it. A reason names only filings public on its date.\n\n```\n")
        for d, why in rows:
            fh.write(f"{d}  " + ("not built: " + "; ".join(why) if why else "passes the gate") + "\n")
        fh.write(f"{len(rows)} dates: {sum(1 for _, w in rows if not w)} pass the gate, {sum(1 for _, w in rows if w)} refused\n```\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--reading", choices=sorted(READINGS))
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    px, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(px) == facts["series_start"], (min(px), "Yahoo's GEV series no longer starts where the fact sheet says")
    assert not retro_tool.chart(SYMBOL).get("events", {}).get("splits") and not facts["splits"], "a split needs its encoding first"
    g = lambda d: gate(d, facts, {k: c for k, c in px.items() if k <= d}, a.reading)
    if a.gate_md:
        assert a.reading is None, "GATE.md is the rule's, never a sensitivity's"
        rows = [(d, g(d)) for d in weekly_dates(*RANGE, spx)]
        write_gate_md(rows, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: {len(rows)} dates, {sum(1 for _, w in rows if not w)} pass")
        return
    rng = a.check or a.weekly
    dates = sorted(set(a.dates) | set(weekly_dates(*rng, spx) if rng else []))
    for d in dates:
        if d not in spx:
            sys.exit(f"{d} is not a trading day")
    res = {d: g(d) for d in dates}
    passing = [d for d in dates if not res[d]]
    if a.check:
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    for d in dates:
        print(f"{d}  " + ("not built: " + "; ".join(res[d]) if res[d] else "passes the gate"))
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(dates) - len(passing)} refused; nothing written"
          + (f" (sensitivity: {READINGS[a.reading]})" if a.reading else ""))
    if passing and not a.reading:
        sys.exit(f"{passing[0]} passes the gate: transcribe the prints, guides, dividends and signals, and add an engine, before building it")


if __name__ == "__main__":
    main()
