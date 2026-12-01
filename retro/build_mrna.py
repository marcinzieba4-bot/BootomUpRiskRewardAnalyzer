#!/usr/bin/env python3
"""
MRNA (Moderna, Inc.) retrospective builder: the buildability gate (retro/README.md, "MRNA").

    python3 retro/build_mrna.py --weekly 2008-01-01 2021-12-31        # every date refused, with its reason; nothing written but GATE.md
    python3 retro/build_mrna.py --gate-md                             # rewrite staging/retrospective/MRNA/GATE.md (every range)
    python3 retro/build_mrna.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's MRNA gate test)
    python3 retro/build_mrna.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
                                                                      # (writes nothing; not a rule of method r2)
    python3 retro/build_mrna.py 2021-11-05                            # one date

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB and META; the loss and gap rules of F, MU, CRM and CHTR; a predecessor's history or a pre-IPO price is never
substituted: KMI, CTVA, LYB, TRGP, PYPL, META):
  (1) price: Yahoo's MRNA series is Moderna, Inc.'s common stock from 2018-12-07, its first trading day (Nasdaq Global Select Market:
      MRNA); no share of the issuer or of its predecessors (Moderna LLC; Moderna Therapeutics, Inc.) traded before;
  (2) anchor: the latest offering document or 10-K vintage public on the date, extended by a Q4 release's year from the release until
      the 10-K that reports it (the CHTR q4_actuals encoding); a period counts as a year only if it is twelve months (the CTVA 2017
      rule: the offering documents' nine months and the 10-Qs' and releases' year-to-date periods are not years), and only a positive
      per-share figure the filing publishes as the company's own EPS can anchor a P/E (pro forma figures are never used: the CTVA,
      CHTR and FANG rule). Every full year any filing to 2021-12-31 reports is a loss per share: 2016 $(3.79), 2017 $(4.18), 2018
      $(4.95), 2019 $(1.55), 2020 $(1.96) (after the 1-for-2.18 reverse split of 2018-11-27; the S-1 of 2018-11-09 prints 2016 and 2017
      before it, $(1.74) and $(1.92)), so no weekly date of 2008-2021 passes the gate.
No print, guide, signal or theme event is in the fact sheet, so a date that passed the gate would stop here (SystemExit) rather than be
built from a partial sheet; the engine (retro/templates/mrna_engine.py.tmpl) has every signal threshold unset. Weekly dates: one per ISO
week, its last trading day (the gate's own dates; the CHTR and FANG gates).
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

FACTS = os.path.join(HERE, "facts", "MRNA.json")
ENGINE = os.path.join(HERE, "templates", "mrna_engine.py.tmpl")
OUT = os.path.join(ROOT, "staging", "retrospective", "MRNA")
SYMBOL = "MRNA"
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2021-12-31")]


def trading_days(symbol):
    closes, _ = retro_tool.fetch_prices(symbol, as_traded=True)
    return closes


def weekly_dates(start, end, days):
    """The last trading day of each ISO week from START to END (inclusive): the gate's own weekly dates (no print moves them)."""
    weeks = {}
    for d in sorted(x for x in days if start <= x <= end):
        weeks[dt.date.fromisoformat(d).isocalendar()[:2]] = d
    return sorted(weeks.values())


def _eps_txt(e):
    return "no per-share figure" if e is None else f"{e:+.2f}"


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
    ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] == int(last) + 1]
    e = years[last]["eps_diluted"]
    if e is None:
        return None, last, None
    if not ins:
        return e, last, None
    i = max(ins, key=lambda i: i["published"])
    return round(e + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2), last, i


def gate(as_of, facts, mrna, ttm_reading=False):
    """The reasons a date cannot be built (empty: it passes the gate). ttm_reading=True is the sensitivity, never the rule."""
    why = []
    if as_of not in mrna:
        why.append(f"no MRNA close on {as_of}: Yahoo's MRNA series starts on {facts['series_start']}, the first trading day of "
                   "Moderna's common stock; no share of it or its predecessors traded before")
    v, periods, q4 = latest(as_of, facts)
    if v is None:
        first = min(facts["history_vintages"], key=lambda v: v["published"])
        return why + [f"no offering document or 10-K of Moderna is public on {as_of} (the first, the {first['fy_label']} of "
                      f"{first['published']}; the company's earlier filings are a Form D and confidential drafts, with no "
                      "financial statements on EDGAR)"]
    years = {k: p for k, p in periods.items() if p["months"] == 12}
    kept = {k: p["eps_diluted"] for k, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0}
    if ttm_reading and not kept:
        t, last, i = ttm(as_of, facts, years)
        if t is not None and t > 0:
            kept = {f"TTM to Q{i['q']} {i['fy']}": t}
    if not kept:
        doc = f"{v['fy_label']} 10-K" if v["kind"] == "10-K" else v["fy_label"]
        src = f"the {doc} ({v['source']}, {v['published']})" + "".join(
            f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
        part = ", ".join(f"{k} ({p['months']} months) {_eps_txt(p['eps_diluted'])}" for k, p in sorted(periods.items())
                         if p["months"] != 12)
        last_fy = max(int(k) for k in years)
        ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] > last_fy]
        if ins:
            i = max(ins, key=lambda i: i["published"])
            interim = (f"; latest interim, not a year: {i['months']} months of {i['fy']} {i['ytd_eps_diluted']:+.2f} diluted "
                       f"({i['source']}, {i['published']})")
        else:
            interim = ""
        why.append(f"no full year of positive EPS of Moderna's own shares in {src}: years "
                   + ", ".join(f"{k} {_eps_txt(p['eps_diluted'])}" for k, p in sorted(years.items()))
                   + (f"; not years: {part}" if part else "") + interim)
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# MRNA: the buildability gate\n\nGenerated by `retro/build_mrna.py --gate-md` (retro/README.md, \"MRNA\"). Each weekly date "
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
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    mrna, spx = trading_days(SYMBOL), trading_days("^GSPC")
    g = lambda d: gate(d, facts, {k: c for k, c in mrna.items() if k <= d}, a.ttm)
    if a.gate_md:
        assert not a.ttm, "GATE.md is the rule's, never the sensitivity's"
        secs = [[(d, g(d)) for d in weekly_dates(s, e, spx)] for s, e in GATE_RANGES]
        write_gate_md(secs, os.path.join(OUT, "GATE.md"))
        print(f"{os.path.join(OUT, 'GATE.md')}: " + ", ".join(f"{len(s)} dates ({sum(1 for _, w in s if not w)} pass)" for s in secs))
        return
    if a.check:
        passing = [d for d in weekly_dates(*a.check, spx) if not g(d)]
        print(json.dumps(passing) if a.json else "\n".join(passing))
        return
    dates = weekly_dates(*a.weekly, spx) if a.weekly else a.dates
    passing = []
    for d in dates:
        why = g(d)
        print(f"{d}  " + ("passes the gate" if not why else "not built: " + "; ".join(why)))
        if not why:
            passing.append(d)
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(dates) - len(passing)} refused"
          + (" (sensitivity: a trailing-twelve-month EPS counted as a year; nothing written)" if a.ttm else ""))
    if passing and not a.ttm:
        sys.exit(f"{len(passing)} dates pass the gate, but the fact sheet holds no print, guide or signal and the engine no threshold: "
                 "transcribe them (a new batch) before building; nothing written")


if __name__ == "__main__":
    main()
