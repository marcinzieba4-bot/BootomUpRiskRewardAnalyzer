#!/usr/bin/env python3
"""Controls for the PSX models (retro/README.md, "PSX"): alter one value of each dated fact, rebuild every built date into a scratch
folder, and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/psx/controls_psx.py [--from 2012-01-01] [--to 2013-12-31] [--part 1/4]
    (2014-2017: --from 2014-01-01 --to 2017-12-31; only the facts published in the range are altered, and only its dates rebuilt;
     2018-2021: --from 2018-01-01 --to 2021-12-31; 2022-2026: --from 2022-01-01 --to 2026-12-18)

One control per fact: each print's refinery production (its growth re-derived), petroleum product sales, sales and pre-tax income, its
adjusted quarter EPS (display) and its no-guide words shown, the Q4 release's full year (its EPS, a restated earlier year), each dividend, each
repurchase program, each deal, each theme reading (from its theme's live date), and each vintage's last EPS and last revenue. A later fact
can stand in front of a changed one (reported as inert). Nothing on disk changes.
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
import build_psx as B  # noqa: E402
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
    ap.add_argument("--from", dest="start", default="2012-01-01")
    ap.add_argument("--to", dest="end", default="2013-12-31")
    ap.add_argument("--part", default="1/1", help="run the k-th of n shares of the controls, so that n processes can share the work")
    a = ap.parse_args()
    part, parts = (int(x) for x in a.part.split("/"))
    with open(B.FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(B.ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("PSX"), load_series("^GSPC")
    psx = B.trading_days("PSX")
    dates = [d for d in B.earnings_weeks(max(a.start, "2012-07-30"), a.end, sorted(spx), facts["prints"])
             if not B.gate(d, facts, {k: c for k, c in psx.items() if k <= d})]
    base = models(facts, dates, raw, spx, engine)
    ctl = []

    def bump(p, key, by):
        p["raw"][key] += by
        p.update(B.derived(p["raw"]))

    for i, p in enumerate(facts["prints"]):
        for name, key, by in (("refinery production", "prod", 50), ("petroleum product sales", "products", 50), ("sales", "ns_m", 500),
                              ("pre-tax income", "pti_m", 100), ("CPChem volumes", "chem", 100)):
            if p["raw"][key] is None:
                continue   # not reported (a fourth quarter's CPChem volumes from 2018)
            src = p.get({"chem": "chem_source", "ns_m": "sales_source", "pti_m": "sales_source"}.get(key))   # a figure from a later filing: its day
            ctl.append((f"{p['quarter']} {name}", facts["sources"][src]["published"] if src else p["published"],
                        lambda f, i=i, k=key, b=by: bump(f["prints"][i], k, b)))
        for k in ("sales_note", "production_note"):
            if p.get(k):
                ctl.append((f"{p['quarter']} {k}", facts["sources"][p["sales_source"]]["published"] if p.get("sales_source") else p["published"],
                            lambda f, i=i, k=k: f["prints"][i].update({k: "CONTROL"})))
        ctl.append((f"{p['quarter']} adjusted EPS (display)", p["published"], lambda f, i=i: f["prints"][i].update(eps_adjusted=9.99)))
        if p["guide"].get("shown_only"):
            ctl.append((f"{p['quarter']} words shown", p["published"], lambda f, i=i: f["prints"][i]["guide"].update(shown_only="CONTROL")))
        if p.get("excise_prior_m"):
            ctl.append((f"{p['quarter']} year-ago excise taxes (text)", p["published"], lambda f, i=i: f["prints"][i].update(excise_prior_m=1.0)))
        if p.get("fy_actual"):
            if p["fy_actual"]["excluded"]:
                ctl.append((f"{p['quarter']} excluded year's note", p["published"],
                            lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
            else:
                ctl.append((f"{p['quarter']} full year's EPS", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(eps=9.0)))
            gone = {str(q["fy"]) for q in facts["prints"] if q.get("fy_actual") and q["fy_actual"]["excluded"]}
            y0 = next(iter(p["fy_actual"]["restates_eps"]), next(str(y) for y in range(p["fy"] - 1, 2000, -1) if str(y) not in gone))
            # the year it restates, else the latest year before it in the history
            ctl.append((f"{p['quarter']} restated {y0}", p["published"],
                        lambda f, i=i, y0=y0: f["prints"][i]["fy_actual"].update(restates_eps={y0: 6.0})))
    for k, dv in enumerate(facts["dividends"]):
        ctl.append((f"dividend of {dv['published']}", dv["published"], lambda f, k=k: f["dividends"][k].update(annual=9.0)))
    for k, b in enumerate(facts["buyback_programs"]):
        ctl.append((f"repurchase program of {b['published']}", b["published"], lambda f, k=k: f["buyback_programs"][k].update(text="CONTROL")))
    for k, d in enumerate(facts["deals"]):
        ctl.append((f"{d['deal'][:28]} {d['status']}", d["published"], lambda f, k=k: f["deals"][k].update(quote="CONTROL")))
    for k, v in enumerate(facts["history_vintages"]):
        if not v["eps_normalized"]:
            continue   # the Form 10: no EPS (its dates are refused by the gate)
        y = max(v["eps_normalized"], key=int)
        ctl.append((f"{v['source']} vintage FY{y} EPS", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["eps_normalized"].update({y: f["history_vintages"][k]["eps_normalized"][y] + 0.10})))
        ctl.append((f"{v['source']} vintage FY{y} revenue", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["revenue_usd_b"].update({y: f["history_vintages"][k]["revenue_usd_b"][y] + 0.5})))
    live = {k: t["live_from"] for k, t in B.retro_tool.load_taxonomy()["themes"].items()}
    for k, r in enumerate(facts["theme_reads"]):
        if r["theme"] == "ENERGY_TRANSITION":   # on the watch list: the model carries the 10-K's words, not the reading
            ctl.append((f"{r['theme']} words of {r['published']}", max(r["published"], live[r["theme"]]),
                        lambda f, k=k: f["theme_reads"][k].update(transition_quote="CONTROL")))
            continue
        if r.get("ev_quote"):
            ctl.append((f"{r['theme']} words of {r['published']}", max(r["published"], live[r["theme"]]),
                        lambda f, k=k: f["theme_reads"][k].update(ev_quote="CONTROL")))
        ctl.append((f"{r['theme']} reading of {r['published']}", max(r["published"], live[r["theme"]]),
                    lambda f, k=k: f["theme_reads"][k].update(reading="CONTROL")))
    ctl = [c for c in ctl if dates[0] <= c[1] <= dates[-1] or a.start <= c[1] <= a.end][part - 1::parts]
    bad = inert = 0
    for name, pub, fn in ctl:
        f = copy.deepcopy(facts)
        fn(f)
        m = models(f, dates, raw, spx, engine)
        changed = [d for d in dates if m[d] != base[d]]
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
