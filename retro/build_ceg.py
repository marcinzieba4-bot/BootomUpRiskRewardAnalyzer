#!/usr/bin/env python3
"""
CEG (Constellation Energy Corporation) retrospective builder: the buildability gate (retro/README.md, "CEG").

    python3 retro/build_ceg.py --weekly 2008-01-01 2023-12-31        # every date refused, with its reason; nothing written but GATE.md
    python3 retro/build_ceg.py --gate-md                             # rewrite staging/retrospective/CEG/GATE.md (every range)
    python3 retro/build_ceg.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's CEG gate test)
    python3 retro/build_ceg.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
    python3 retro/build_ceg.py --pro-forma --weekly START END        # sensitivity only: the information statements' pro forma EPS counted
                                                                     # (neither writes anything; neither is a rule of method r2)
    python3 retro/build_ceg.py 2023-11-10                            # one date

The gate. Method r2 needs, on each as-of date, (1) a regular-way close of the stock as traded, and (2) the stock's own P/E: at least
one full fiscal year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the
listing rule of AVGO, V, KMI, CTVA, LYB, META and DOW; the loss rule of F, MU, CRM, CHTR and MRNA; a predecessor's or former parent's
history is never substituted, and pro forma figures are never used: KMI, CTVA, LYB, TRGP, PYPL, DOW, CHTR, FANG):
  (1) price: Yahoo's CEG series is Constellation Energy Corporation's common stock from 2022-01-19, when-issued trading before the
      2022-02-01 distribution by Exelon Corporation; regular-way trading on the Nasdaq began on 2022-02-02 (the 8-K of that day), and
      when-issued days are not read (the DOW rule). The symbol's earlier issuer, Constellation Energy Group, Inc. (CIK 1004440), is
      another company: no row of its stock is in Yahoo's series, and none is used;
  (2) anchor: the latest information statement or 10-K vintage public on the date, extended by a Q4 release's year from the release
      until the 10-K that reports it (the CHTR q4_actuals encoding); a period counts as a year only if it is twelve months (the CTVA
      2017 rule: the information statements' nine months and the releases' year-to-date periods are not years), and only a positive
      per-share figure the filing publishes as the company's own EPS can anchor a P/E. The information statements' and the FY2021
      10-K's years are Exelon Generation Company, LLC's (net income attributable to its membership interest, no per-share figure);
      their pro forma per-share figures (2020 $1.68, the nine months of 2021 $(1.20)) are never used; the FY2022 10-K's and the Q4
      2022 release's FY2022 is a loss, $(0.49) diluted. So no weekly date of 2008-2023 passes the gate.
No model is built: the builder stops with an error at any date that passes the gate (no print, guide or signal is transcribed, and the
engine template refuses to run with its thresholds unset). Weekly dates: each ISO week's last trading day (the gate's own dates).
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

FACTS = os.path.join(HERE, "facts", "CEG.json")
ENGINE = os.path.join(HERE, "templates", "ceg_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "CEG")
SYMBOL = "CEG"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31"),
               ("2022-01-01", "2023-12-31")]


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def _eps_txt(p):
    if p["eps_diluted"] is not None:
        return f"{p['eps_diluted']:+.2f}"
    return f"no per-share figure (net income {p['net_income_basis']} ${p['net_income_m']:,.0f}M)".replace("$-", "-$")


def latest(as_of, facts):
    """The latest vintage public on AS_OF and its periods, extended by the Q4 releases' years until the 10-K that reports them."""
    vs = [v for v in facts["history_vintages"] if v["published"] <= as_of]
    if not vs:
        return None, {}, []
    v = max(vs, key=lambda v: v["published"])
    q4 = [a for a in facts.get("q4_actuals", []) if a["published"] <= as_of and str(a["fy"]) not in v["periods"]]
    return v, {**v["periods"], **{str(a["fy"]): a["period"] for a in q4}}, q4


def ttm(as_of, facts, years):
    """The sensitivity's trailing-twelve-month EPS: the last full year plus the latest public interim of the next year less its
    year-ago period (per-share figures on different share counts summed: an approximation, never a rule)."""
    last = max(years, key=int)
    e = years[last]["eps_diluted"]
    ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] == int(last) + 1]
    if e is None or not ins:
        return None, None
    i = max(ins, key=lambda i: i["published"])
    if i["prior_ytd_eps_diluted"] is None:
        return None, None
    return round(e + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2), i


def gate(as_of, facts, ceg, reading=None):
    """The reasons a date cannot be built (empty: it passes the gate). reading='ttm' or 'pro_forma' is a sensitivity, never the rule."""
    why = []
    if as_of not in ceg:
        why.append(f"no CEG close on {as_of}: Yahoo's CEG series starts on {facts['series_start']} with Constellation Energy "
                   "Corporation's when-issued trading; the symbol's earlier issuer, Constellation Energy Group, Inc. (CIK 1004440), is "
                   "another company and is not substituted")
    elif as_of < facts["listing_date"]:
        why.append(f"no regular-way close on {as_of}: Constellation Energy Corporation's common stock traded when-issued only until "
                   f"regular-way trading began on {facts['listing_date']} (when-issued days are not read)")
    v, periods, q4 = latest(as_of, facts)
    if v is None:
        # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no information statement or 10-K of Constellation Energy Corporation is public on {as_of}"]
    years = {k: p for k, p in periods.items() if p["months"] == 12}
    kept = {k: p["eps_diluted"] for k, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0}
    if reading == "pro_forma" and not kept:
        kept = {k: p["eps_pro_forma"] for k, p in years.items() if p.get("eps_pro_forma") is not None and p["eps_pro_forma"] > 0}
    if reading == "ttm" and not kept:
        t, i = ttm(as_of, facts, years)
        if t is not None and t > 0:
            kept = {f"TTM to Q{i['q']} {i['fy']}": t}
    if not kept:
        doc = f"{v['fy_label']} 10-K" if v["kind"] == "10-K" else v["fy_label"]
        src = f"the {doc} ({v['source']}, {v['published']})" + "".join(
            f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
        pf = [f"{k} {p['eps_pro_forma']:+.2f}" for k, p in sorted(periods.items()) if p.get("eps_pro_forma") is not None]
        part = ", ".join(f"{k} ({p['months']} months)" for k, p in sorted(periods.items()) if p["months"] != 12)
        last_fy = max(int(k) for k in years)
        ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] > last_fy]
        interim = ""
        if ins:
            i = max(ins, key=lambda i: i["published"])
            interim = (f"; latest interim, not a year: {i['months']} months of {i['fy']} {i['ytd_eps_diluted']:+.2f} diluted "
                       f"({i['source']}, {i['published']})")
        why.append(f"no full year of positive EPS of Constellation Energy Corporation's own shares in {src}: years "
                   + ", ".join(f"{k} {_eps_txt(p)}" for k, p in sorted(years.items()))
                   + (f"; not years: {part}" if part else "") + (f"; pro forma, never used: {', '.join(pf)}" if pf else "") + interim)
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# CEG: the buildability gate\n\nGenerated by `retro/build_ceg.py --gate-md` (retro/README.md, \"CEG\"). Each weekly date "
                 "(each ISO week's last trading day) and the reason method r2 cannot build it, or that it passes the gate.\n\n```\n")
        for sec in secs:
            for d, why in sec:
                fh.write(f"{d}  " + ("passes the gate" if not why else "not built: " + "; ".join(why)) + "\n")
            n_pass = sum(1 for _, w in sec if not w)
            fh.write(f"{len(sec)} dates: {n_pass} pass the gate, {sum(1 for _, w in sec if w)} refused"
                     + ("; nothing written\n" if not n_pass else "\n"))
        fh.write("```\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dates", nargs="*")
    ap.add_argument("--weekly", nargs=2, metavar=("START", "END"))
    ap.add_argument("--gate-md", action="store_true")
    ap.add_argument("--check", nargs=2, metavar=("START", "END"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ttm", action="store_true", help="sensitivity: a trailing-twelve-month EPS anchors (writes nothing)")
    ap.add_argument("--pro-forma", action="store_true", help="sensitivity: the pro forma EPS anchors (writes nothing)")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    reading = "ttm" if a.ttm else "pro_forma" if a.pro_forma else None
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    ceg, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(ceg) == facts["series_start"], (min(ceg), "Yahoo's CEG series no longer starts where the fact sheet says")
    chart = retro_tool.chart(SYMBOL)
    assert not chart.get("events", {}).get("splits") and not facts["splits"], "a split needs its encoding first"
    g = lambda d: gate(d, facts, {k: c for k, c in ceg.items() if k <= d}, reading)
    if a.gate_md:
        assert reading is None, "GATE.md is the rule's, never a sensitivity's"
        secs = [[(d, g(d)) for d in weekly_dates(s, e, spx)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(a.out, "GATE.md"))
        print(f"{os.path.join(a.out, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    rng = a.check or a.weekly
    dates = list(a.dates) + (weekly_dates(rng[0], rng[1], spx) if rng else [])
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
    for d in dates:
        if d in refused:
            print(f"{d}  not built: " + "; ".join(refused[d]))
        elif reading:
            print(f"{d}  passes the gate")
        else:
            sys.exit(f"{d} passes the gate, but no print, guide or signal of CEG is transcribed yet: extend the fact sheet first")
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; 0 built"
          + {None: "", "ttm": " (sensitivity: a trailing-twelve-month EPS counted as a year; nothing written)",
             "pro_forma": " (sensitivity: the pro forma EPS counted; nothing written)"}[reading])


if __name__ == "__main__":
    main()
