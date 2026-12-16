#!/usr/bin/env python3
"""
VST (Vistra Energy Corp.) retrospective builder: the buildability gate (retro/README.md, "VST"). No date of 2008-2019 passes it, so
nothing is built and the only output is GATE.md, the gate's refusal of each date (the CHTR, FANG and MRNA encoding).

    python3 retro/build_vst.py --weekly 2008-01-01 2019-12-31        # every date refused, with its reason; nothing written
    python3 retro/build_vst.py --gate-md                             # rewrite staging/retrospective/VST/GATE.md (every range)
    python3 retro/build_vst.py --check START END --json              # the dates that pass the gate as JSON (firewall.py's VST gate test)
    python3 retro/build_vst.py --ttm --weekly START END              # sensitivity only: a trailing-twelve-month EPS counted as a year
                                                                     # (writes nothing; not a rule of method r2)
    python3 retro/build_vst.py 2019-11-08                            # one date

The gate. Method r2 needs, on each as-of date, (1) a close of the stock as traded, and (2) the stock's own P/E: at least one full fiscal
year of positive EPS of the company whose shares are priced, as its own filings public on that date publish it (the listing rule of
AVGO, V, KMI, CTVA, LYB and META; the loss and gap rules of F, MU, CRM and CHTR; a predecessor's history or a pre-listing price is never
substituted: KMI, CTVA, LYB, TRGP, PYPL, META, MRNA, DOW):
  (1) price: Yahoo's VST series is Vistra Energy's common stock from 2016-10-05, quoted on the OTCQX U.S. market as VSTE to 2017-05-09
      and listed on the NYSE as VST from 2017-05-10; the OTCQX quotation is the stock's own trading as traded (the LYB Pink Sheets and
      CHTR OTC reading), so a date has a close from 2016-10-05 (the filings date the first OTCQX trade October 4, 2016; Yahoo's series
      has no close that day). No share of the issuer traded before, and the Predecessor (TCEH, the Energy Future Holdings debtors that
      emerged on 2016-10-03 as Vistra Energy's subsidiaries) had no common shares;
  (2) anchor: the latest offering document or 10-K vintage public on the date, extended by a Q4 release's year from the release until
      the 10-K that reports it (the CHTR q4_actuals encoding); a period counts as a year only if it is twelve months of Vistra Energy's
      own shares (the CTVA 2017 and CHTR 2009 rule: the Successor's period from 2016-10-03 to 2016-12-31 and the 10-Qs' year-to-date
      periods are not years; the Predecessor's periods are another issuer's, with no per-share figure), and only a positive per-share
      figure the filing publishes as the company's own EPS can anchor a P/E (pro forma figures are never used: the CTVA, CHTR, FANG and
      MRNA rule). Every full year any filing to 2019-12-31 reports is a loss per share: 2017 $(0.59), 2018 $(0.11) (GAAP; Vistra Energy
      publishes no per-share figure excluding one-offs, and the Q4 2018 release's Ongoing Operations net income is a loss too), so no
      weekly date of 2008-2019 passes the gate.
The first weekly date that passes lies after 2019-12-31 and was not determined (the FY2019 filings, from 2020-02-28, were not read).
Weekly dates: the gate's, one per ISO week, the week's last trading day (the CHTR, FANG and MRNA gates).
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

FACTS = os.path.join(HERE, "facts", "VST.json")
ENGINE = os.path.join(HERE, "templates", "vst_engine.py.tmpl")      # the placeholder: refuses to run (no threshold derived)
OUT = os.path.join(ROOT, "staging", "retrospective", "VST")
SYMBOL = "VST"
ISSUER = "Vistra Energy Corp."
GATE_RANGES = [("2008-01-01", "2009-12-31"), ("2010-01-01", "2013-12-31"), ("2014-01-01", "2017-12-31"), ("2018-01-01", "2019-12-31")]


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


def ttm(as_of, facts, own):
    """The sensitivity's trailing-twelve-month EPS (per-share figures on different share counts summed: an approximation, never a
    rule): the last full year plus the latest public interim of the next year less its year-ago period; with no full year, the
    Successor's 2016 period plus a nine-month interim of 2017 (three months and nine: October 2016 to September 2017)."""
    years = {k: p for k, p in own.items() if p["months"] == 12 and p["eps_diluted"] is not None}
    ins = [i for i in facts.get("interims", []) if i["published"] <= as_of]
    if years:
        last = max(years, key=int)
        nxt = [i for i in ins if i["fy"] == int(last) + 1]
        if not nxt:
            return years[last]["eps_diluted"], last, None
        i = max(nxt, key=lambda i: i["published"])
        return round(years[last]["eps_diluted"] + i["ytd_eps_diluted"] - i["prior_ytd_eps_diluted"], 2), last, i
    stub = [p for p in own.values() if p["months"] < 12 and p["eps_diluted"] is not None]
    nxt = [i for i in ins if stub and i["fy"] == int(stub[0]["end"][:4]) + 1 and stub[0]["months"] + i["months"] == 12]
    if stub and nxt:
        i = max(nxt, key=lambda i: i["published"])
        return round(stub[0]["eps_diluted"] + i["ytd_eps_diluted"], 2), None, i
    return None, None, None


def gate(as_of, facts, px, ttm_reading=False):
    """The reasons a date cannot be built (empty: it passes the gate). ttm_reading=True is the sensitivity, never the rule."""
    why = []
    if as_of not in px:
        why.append(f"no VST close on {as_of}: Yahoo's VST series starts on {facts['series_start']}, the first trading day of "
                   "Vistra Energy's common stock (OTCQX U.S.: VSTE); no share of it traded before, and the Predecessor had no common shares")
    v, periods, q4 = latest(as_of, facts)
    if v is None:
        # the reason names no later filing: what a date's refusal says must not depend on facts published after it
        return why + [f"no offering document or 10-K of Vistra Energy is public on {as_of}"]
    own = {k: p for k, p in periods.items() if p["issuer"] == ISSUER}
    years = {k: p for k, p in own.items() if p["months"] == 12}
    kept = {k: p["eps_diluted"] for k, p in years.items() if p["eps_diluted"] is not None and p["eps_diluted"] > 0}
    if ttm_reading and not kept:
        t, last, i = ttm(as_of, facts, own)
        if t is not None and t > 0:
            kept = {f"TTM to Q{i['q']} {i['fy']}" if i else f"TTM {last}": t}
    if not kept:
        doc = f"{v['fy_label']} 10-K" if v["kind"] == "10-K" else v["fy_label"]
        src = f"the {doc} ({v['source']}, {v['published']})" + "".join(
            f" and the Q4 {a['fy']} release ({a['source']}, {a['published']})" for a in q4)
        yrs = ", ".join(f"{k} {_eps_txt(p['eps_diluted'])}" for k, p in sorted(years.items())) or "none"
        part = ", ".join(f"{p.get('label', k)[2:]} ({p['months']} months) {_eps_txt(p['eps_diluted'])}" for k, p in sorted(own.items())
                         if p["months"] != 12)
        pred = sorted(p.get("label", k)[2:] for k, p in periods.items() if p["issuer"] != ISSUER)
        last_fy = max([int(p["end"][:4]) for p in own.values()] or [0])
        ins = [i for i in facts.get("interims", []) if i["published"] <= as_of and i["fy"] > last_fy]
        if ins:
            i = max(ins, key=lambda i: i["published"])
            interim = (f"; latest interim, not a year: {i['months']} months of {i['fy']} {i['ytd_eps_diluted']:+.2f} diluted "
                       f"({i['source']}, {i['published']})")
        else:
            interim = ""
        why.append(f"no full year of positive EPS of Vistra Energy's own shares in {src}: years {yrs}"
                   + (f"; not a year: the Successor's {part}" if part else "")
                   + (f"; the Predecessor's periods ({', '.join(pred)}: TCEH, no common shares) are another issuer's, never substituted"
                      if pred else "") + interim)
    return why


def write_gate_md(secs, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# VST: the buildability gate\n\nGenerated by `retro/build_vst.py --gate-md` (retro/README.md, \"VST\"). Each weekly "
                 "date (each ISO week's last trading day) and the reason method r2 cannot build it.\n\n```\n")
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
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    with open(FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    vst, spx = trading_days(SYMBOL), trading_days("^GSPC")
    assert min(vst) == facts["series_start"], (min(vst), "Yahoo's VST series no longer starts where the fact sheet says")
    ev = retro_tool.chart(SYMBOL).get("events", {})
    assert not ev.get("splits"), "Yahoo's VST series records a split: encode it (the splits rule) before building any date"
    g = lambda d: gate(d, facts, {k: c for k, c in vst.items() if k <= d}, a.ttm)
    if a.gate_md:
        assert not a.ttm, "GATE.md is the rule's, never the sensitivity's"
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
    if passing and not a.ttm:
        sys.exit(f"{len(passing)} dates pass the gate (first {passing[0]}), but no print, guide or signal is in the fact sheet: "
                 "transcribe them (and derive the engine's thresholds) before building")
    for d in dates:
        print(f"{d}  " + ("passes the gate" if d not in refused else "not built: " + "; ".join(refused[d])))
    print(f"{len(dates)} dates: {len(passing)} pass the gate, {len(refused)} refused; 0 built"
          + (" (sensitivity: a trailing-twelve-month EPS counted as a year; nothing written)" if a.ttm else ""))


if __name__ == "__main__":
    main()
