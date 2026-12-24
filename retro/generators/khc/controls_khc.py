#!/usr/bin/env python3
"""Controls for the KHC models (retro/README.md, "KHC"): alter one value of each dated fact, rebuild every built date into a scratch
folder, and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/khc/controls_khc.py [--from 2017-01-01] [--to 2017-12-31] [--part 1/4]
    python3 retro/generators/khc/controls_khc.py --facts-from 2018-01-01 --to 2021-12-31 --after 6 --part 1/4     # the 2018-2021 facts
    python3 retro/generators/khc/controls_khc.py --facts-from 2022-01-01 --to 2026-12-18 --after 6 --part 1/4     # the 2022-2026 facts

One control per fact: each print's stated growth, currency effect, organic growth, price, volume/mix, gross profit, operating income and
Adjusted EPS (display), each organic net sales range and Adjusted EPS range (display), each Q4 release's full year, each dividend, the
repurchase program, the move of the listing (from its effective date), each text note, each theme reading (from its theme's live date), and
each vintage's words, free cash flow, last EPS and last net sales. A later fact can stand in front of a changed one (reported as inert).
Nothing on disk changes. --after N rebuilds every date before the fact and only the N dates from it on (the test needs no more).
"""
import argparse
import contextlib
import copy
import io
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import build_khc as B  # noqa: E402
from build_acn import load_series  # noqa: E402


def models(facts, dates, raw, spx, engine):
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for x in dates:
            with contextlib.redirect_stdout(io.StringIO()):
                B.build(x, facts, raw, spx, engine, d)
            with open(os.path.join(d, x, "model.py"), encoding="utf-8") as fh:
                out[x] = fh.read()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", default="2017-01-01")
    ap.add_argument("--to", dest="end", default="2017-12-31")
    ap.add_argument("--facts-from", default="", help="only the facts published from this date on")
    ap.add_argument("--after", type=int, default=10**6, help="dates rebuilt from the fact's publication on (every date before it always is)")
    ap.add_argument("--part", default="1/1", help="run the k-th of n shares of the controls, so that n processes can share the work")
    a = ap.parse_args()
    part, parts = (int(x) for x in a.part.split("/"))
    with open(B.FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(B.ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("KHC"), load_series("^GSPC")
    khc = B.trading_days("KHC")
    dates = [d for d in B.earnings_weeks(max(a.start, "2017-02-13"), a.end, sorted(spx), facts["prints"])
             if not B.gate(d, facts, {k: c for k, c in khc.items() if k <= d})]
    base = models(facts, dates, raw, spx, engine)
    ctl = []

    def bump(p, key, by):
        p["raw"][key] = round(p["raw"][key] + by, 2)
        p.update(B.derived(p["raw"]))

    for i, p in enumerate(facts["prints"]):
        for name, key, by in (("stated growth", "stated_pct", 1), ("currency effect", "fx_pp", 1), ("organic growth", "organic", 1),
                              ("price", "price", 1), ("volume/mix", "volume", 1), ("gross profit", "gp_m", 100), ("operating income", "oi_m", 100)):
            ctl.append((f"{p['quarter']} {name}", p["published"], lambda f, i=i, k=key, b=by: bump(f["prints"][i], k, b)))
        ctl.append((f"{p['quarter']} Adjusted EPS (display)", p["published"], lambda f, i=i: f["prints"][i].update(eps_adjusted=9.99)))
        if p["guide"].get("words"):
            ctl.append((f"{p['quarter']} outlook words", p["published"], lambda f, i=i: f["prints"][i]["guide"].update(words="CONTROL")))
        if p["guide"].get("organic"):
            ctl.append((f"{p['quarter']} organic net sales range", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(organic=[x + 1 for x in f["prints"][i]["guide"]["organic"]])))
            ctl.append((f"{p['quarter']} Adjusted EPS range (display)", p["published"], lambda f, i=i: f["prints"][i]["guide"].update(eps_adjusted=[9.0, 9.99])))
        if p.get("weeks_note"):
            ctl.append((f"{p['quarter']} 53rd-week words", p["published"], lambda f, i=i: f["prints"][i].update(weeks_note="CONTROL")))
        if p.get("fy_actual"):
            if p["fy_actual"]["excluded"]:
                ctl.append((f"{p['quarter']} full year's exclusion", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
            else:
                ctl.append((f"{p['quarter']} full year's EPS", p["published"],
                            lambda f, i=i: f["prints"][i]["fy_actual"].update(eps=9.0, eps_gaap=9.0)))
            ctl.append((f"{p['quarter']} full year's net sales", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_m=30000.0)))
    for k, dv in enumerate(facts["dividends"]):
        ctl.append((f"dividend of {dv['published']}", dv["published"], lambda f, k=k: f["dividends"][k].update(annual=9.0)))
    for k, b in enumerate(facts.get("buyback_programs", [])):
        ctl.append((f"repurchase program of {b['published']}", b["published"], lambda f, k=k: f["buyback_programs"][k].update(text="CONTROL")))
    for k, x in enumerate(facts.get("exchanges", [])):
        ctl.append((f"move of the listing of {x['published']}", x["effective"], lambda f, k=k: f["exchanges"][k].update(short="CONTROL")))
    for k, n in enumerate(facts["notes"]):
        ctl.append((f"note: {n['kind']}", n["published"], lambda f, k=k: f["notes"][k].update(text="CONTROL")))
    for k, v in enumerate(facts["history_vintages"]):
        if "why_quotes" not in v:
            continue   # the merger prospectus: read by the gate only
        ctl.append((f"{v['source']} words", v["published"], lambda f, k=k: f["history_vintages"][k].update(why_quotes=["CONTROL"])))
        ctl.append((f"{v['source']} free cash flow", v["published"], lambda f, k=k: f["history_vintages"][k].update(fcf_b=9.99)))
        if v["published"] >= "2018-01-01":
            ctl.append((f"{v['source']} segments", v["published"], lambda f, k=k: f["history_vintages"][k]["groups"][0].__setitem__(1, 99999.0)))
            ctl.append((f"{v['source']} excluded years", v["published"], lambda f, k=k: f["history_vintages"][k]["eps_excluded"].update({"2017": "CONTROL"})))
            ctl.append((f"{v['source']} share count", v["published"], lambda f, k=k: f["history_vintages"][k]["diluted_shares_m"].update({"2016": 1300.0})))
        for y in v["eps_normalized"]:
            ctl.append((f"{v['source']} FY{y} EPS", v["published"], lambda f, k=k, y=y: (
                f["history_vintages"][k]["eps_normalized"].update({y: 3.0}), f["history_vintages"][k]["eps_gaap"].update({y: 3.0}))))
            ctl.append((f"{v['source']} FY{y} net sales", v["published"], lambda f, k=k, y=y: f["history_vintages"][k]["revenue_usd_b"].update({y: 30.0})))
    live = {k: t["live_from"] for k, t in B.retro_tool.load_taxonomy()["themes"].items()}
    for k, r in enumerate(facts["theme_reads"]):
        ctl.append((f"{r['theme']} reading of {r['published']}", max(r["published"], live[r["theme"]]),
                    lambda f, k=k: f["theme_reads"][k].update(reading="CONTROL")))
        if r.get("risk_quote"):
            ctl.append((f"{r['theme']} words of {r['published']}", r["published"], lambda f, k=k: f["theme_reads"][k].update(risk_quote="CONTROL")))
    ctl = [c for c in ctl if a.facts_from <= c[1] <= a.end][part - 1::parts]
    bad = inert = 0
    for name, pub, fn in ctl:
        f = copy.deepcopy(facts)
        fn(f)
        span = [d for d in dates if d < pub] + [d for d in dates if d >= pub][:a.after]
        m = models(f, span, raw, spx, engine)
        changed = [d for d in span if m[d] != base[d]]
        early = [d for d in changed if d < pub]
        first = next((d for d in dates if d >= pub), None)
        still = first is not None and first not in changed
        bad += bool(early)
        inert += still
        print(f"{'FAIL ' if early else 'inert' if still else 'ok   '}  {name:<40} published {pub}: {len(changed)} dates change "
              f"({changed[0] if changed else '-'} .. {changed[-1] if changed else '-'}), {len(early)} before it")
    print(f"{len(ctl)} controls on {len(dates)} dates; {bad} failed, {inert} inert")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
