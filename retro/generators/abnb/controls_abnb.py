#!/usr/bin/env python3
"""Controls for the ABNB models (retro/README.md, "ABNB"): alter one value of each dated fact, rebuild the built dates into a scratch
folder, and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/abnb/controls_abnb.py [--after 6] [--part 1/4]

One control per fact: each letter's nights, average daily rate, revenue, cost of revenue, operating income, cash and trailing free cash flow,
its next-quarter guide and its words on the year's margin, each Q4 letter's full year, each no-dividend statement, each repurchase program,
each text note, each theme reading (from its theme's live date) and each vintage's words, regions, last EPS, revenue and share count. A
later fact can stand in front of a changed one (reported as inert). Nothing on disk changes. --after N rebuilds every date before the fact
and only the N dates from it on (the test needs no more).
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
import build_abnb as B  # noqa: E402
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
    ap.add_argument("--after", type=int, default=10**6, help="dates rebuilt from the fact's publication on (every date before it always is)")
    ap.add_argument("--part", default="1/1", help="run the k-th of n shares of the controls, so that n processes can share the work")
    a = ap.parse_args()
    part, parts = (int(x) for x in a.part.split("/"))
    with open(B.FACTS, encoding="utf-8") as fh:
        facts = json.load(fh)
    with open(B.ENGINE, encoding="utf-8") as fh:
        engine = fh.read()
    raw, spx = load_series("ABNB"), load_series("^GSPC")
    abnb = B.trading_days("ABNB")
    dates = [d for d in B.earnings_weeks("2023-02-13", B.LAST_BUILT, sorted(spx), facts["prints"])
             if not B.gate(d, facts, {k: c for k, c in abnb.items() if k <= d})]
    base = models(facts, dates, raw, spx, engine)
    ctl = []

    def bump(p, key, by):
        p["raw"][key] = round(p["raw"][key] + by, 2)
        p.update(B.derived(p["raw"]))

    def guide(f, i):
        g = f["prints"][i]["guide"]
        for k in ("growth_stated", "growth_ex_fx", "growth"):
            g[k] = g[k] and [x + 1 for x in g[k]]

    for i, p in enumerate(facts["prints"]):
        for name, key, by in (("nights", "nights_m", 5), ("average daily rate", "adr", 9), ("revenue", "rev_m", 100), ("cost of revenue", "cor_m", 50),
                              ("operating income", "oi_m", 100), ("cash", "cash_m", 500), ("trailing free cash flow", "ttm_fcf_m", 500)):
            ctl.append((f"{p['quarter']} {name}", p["published"], lambda f, i=i, k=key, b=by: bump(f["prints"][i], k, b)))
        ctl.append((f"{p['quarter']} next-quarter guide", p["published"], lambda f, i=i: guide(f, i)))
        ctl.append((f"{p['quarter']} margin words", p["published"], lambda f, i=i: f["prints"][i]["guide"].update(margin_quote="CONTROL")))
        if p.get("fy_actual"):
            if p["fy_actual"]["excluded"]:
                ctl.append((f"{p['quarter']} full year's exclusion", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
            else:
                ctl.append((f"{p['quarter']} full year's EPS", p["published"],
                            lambda f, i=i: f["prints"][i]["fy_actual"].update(eps=9.0, eps_gaap=9.0)))
            ctl.append((f"{p['quarter']} full year's revenue", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_m=30000.0)))
    for k, dv in enumerate(facts["no_dividend"]):
        ctl.append((f"no-dividend words of {dv['published']}", dv["published"], lambda f, k=k: f["no_dividend"][k].update(quote="CONTROL")))
    for k, b in enumerate(facts["buyback_programs"]):
        ctl.append((f"repurchase program of {b['published']}", b["published"], lambda f, k=k: f["buyback_programs"][k].update(text="CONTROL")))
    for k, n in enumerate(facts["notes"]):
        ctl.append((f"note: {n['kind']} of {n['published']}", n["published"], lambda f, k=k: f["notes"][k].update(text="CONTROL")))
    for k, v in enumerate(facts["history_vintages"]):
        if "why_quotes" not in v:
            continue   # the prospectus and the FY2020 10-K: read by the gate only
        ctl.append((f"{v['source']} words", v["published"], lambda f, k=k: f["history_vintages"][k].update(why_quotes=["CONTROL"])))
        ctl.append((f"{v['source']} regions", v["published"], lambda f, k=k: f["history_vintages"][k]["groups"][0].__setitem__(1, 99999.0)))
        ctl.append((f"{v['source']} excluded years", v["published"], lambda f, k=k: f["history_vintages"][k]["eps_excluded"].update({"2021": "CONTROL"})))
        for y in v["eps_normalized"]:
            ctl.append((f"{v['source']} FY{y} EPS", v["published"], lambda f, k=k, y=y: (
                f["history_vintages"][k]["eps_normalized"].update({y: 3.0}), f["history_vintages"][k]["eps_gaap"].update({y: 3.0}))))
        for y in v["revenue_usd_b"]:
            ctl.append((f"{v['source']} FY{y} revenue", v["published"], lambda f, k=k, y=y: f["history_vintages"][k]["revenue_usd_b"].update({y: 30.0})))
            ctl.append((f"{v['source']} FY{y} share count", v["published"], lambda f, k=k, y=y: f["history_vintages"][k]["diluted_shares_m"].update({y: 900.0})))
    live = {k: t["live_from"] for k, t in B.retro_tool.load_taxonomy()["themes"].items()}
    for k, r in enumerate(facts["theme_reads"]):
        ctl.append((f"{r['theme']} reading of {r['published']}", max(r["published"], live[r["theme"]]),
                    lambda f, k=k: f["theme_reads"][k].update(reading="CONTROL")))
        if r.get("risk_quote"):
            ctl.append((f"{r['theme']} words of {r['published']}", r["published"], lambda f, k=k: f["theme_reads"][k].update(risk_quote="CONTROL")))
    ctl = ctl[part - 1::parts]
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
