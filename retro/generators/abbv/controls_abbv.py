#!/usr/bin/env python3
"""Controls for the ABBV models (retro/README.md, "ABBV"): alter one value of each dated fact, rebuild every built date into a scratch
folder, and require that no model dated before the fact's publication changes and that the first weekly date on or after it does.

    python3 retro/generators/abbv/controls_abbv.py [--from 2008-01-01] [--to 2013-12-31] [--facts-after DATE]
    python3 retro/generators/abbv/controls_abbv.py --from 2014-01-01 --to 2017-12-31 --facts-after 2013-12-31 --window 120
                                                    # ABBV 2014-2017: each control on the dates 120 days either side of its fact

(ABBV 2018-2021) also each revenue growth guide (+1 point) and the words that supersede it:
    python3 retro/generators/abbv/controls_abbv.py --from 2018-01-01 --to 2021-12-31 --facts-after 2017-12-31 --window 120

(ABBV 2022-2026) also each adjusted-only guide's reason words and its adjusted range (display):
    python3 retro/generators/abbv/controls_abbv.py --from 2022-01-01 --to 2026-12-18 --facts-after 2021-12-31 --window 120

(ABBV 2014-2017) also: each 8-K guide revision's range (+0.10), each revenue guide in dollars (+1B), each guide's no-field reason, each
Q4 release's full year (its EPS +0.10, or its exclusion reason where excluded) and each deal fact's quote.

One control per fact: each print's U.S. net sales growth (+1 point), international growth excluding exchange (+1 point), net sales (raw,
its derived values re-derived), its fiscal-year GAAP EPS guide (+0.10 on both ends) or, where it gives none, its reason's words, its
adjusted EPS (display), each declared dividend (+$0.10 a year), each no-dividend intention (its quote), each repurchase program's text,
each theme reading (effective from the theme's live date) and each vintage's last EPS (+0.10) and last revenue (+0.5B). Nothing on
disk changes; the fact sheet is altered in memory only.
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
RETRO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, RETRO)
import build_abbv as B  # noqa: E402
from build_acn import load_series  # noqa: E402


def models(facts, dates, raw, spx, engine):
    out = {}
    with tempfile.TemporaryDirectory() as d:
        for x in dates:
            with contextlib.redirect_stdout(io.StringIO()):
                B.build(x, facts, raw, spx, engine, d)
            out[x] = open(os.path.join(d, x, "model.py"), encoding="utf-8").read()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="start", default="2008-01-01")
    ap.add_argument("--to", dest="end", default="2013-12-31")
    ap.add_argument("--facts-after", default="0000-00-00")
    ap.add_argument("--window", type=int, default=0, help="rebuild only the dates this many days either side of each fact (0: all)")
    a = ap.parse_args()
    facts = json.load(open(B.FACTS, encoding="utf-8"))
    engine = open(B.ENGINE, encoding="utf-8").read()
    raw, spx = load_series("ABBV"), load_series("^GSPC")
    days = sorted(spx)
    abbv = B.trading_days("ABBV")
    weekly = B.earnings_weeks(max(a.start, "2012-12-31"), a.end, days, facts["prints"])
    dates = [d for d in weekly if not B.gate(d, facts, {k: c for k, c in abbv.items() if k <= d})]
    base = models(facts, dates, raw, spx, engine)
    ctl = []

    def bump_sales(x):
        x["raw"]["ns_m"] += 500
        x.update(B.derived(x["raw"]))

    for i, p in enumerate(facts["prints"]):
        ctl.append((f"{p['quarter']} U.S. growth", p["published"], lambda f, i=i: f["prints"][i].update(us_pct=f["prints"][i]["us_pct"] + 1)))
        ctl.append((f"{p['quarter']} international growth excl. FX", p["published"],
                    lambda f, i=i: f["prints"][i].update(intl_xc_pct=f["prints"][i]["intl_xc_pct"] + 1)))
        ctl.append((f"{p['quarter']} net sales", p["published"], lambda f, i=i: bump_sales(f["prints"][i])))
        if p["guide"].get("adjusted_only"):   # (ABBV 2022-2026) an adjusted-only guide: its reason's words and its range (display)
            ctl.append((f"{p['quarter']} adjusted-only words", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(adjusted_only="CONTROL")))
            ctl.append((f"{p['quarter']} adjusted EPS guide (display)", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(eps_adjusted=[x + 0.10 for x in f["prints"][i]["guide"]["eps_adjusted"]])))
        elif p["guide"]["eps"] is None:
            ctl.append((f"{p['quarter']} no-guide words", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(none_given="CONTROL")))
        else:
            ctl.append((f"{p['quarter']} EPS guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(eps=[x + 0.10 for x in f["prints"][i]["guide"]["eps"]])))
        if p["guide"].get("rev_guide_usd_b"):
            ctl.append((f"{p['quarter']} revenue guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(rev_guide_usd_b=f["prints"][i]["guide"]["rev_guide_usd_b"] + 1)))
        if p["guide"].get("rev_guide_pct") is not None:   # (ABBV 2018-2021) a revenue growth guide, and its supersession
            ctl.append((f"{p['quarter']} revenue growth guide", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(rev_guide_pct=f["prints"][i]["guide"]["rev_guide_pct"] + 1)))
        if p["guide"].get("rev_superseded"):
            ctl.append((f"{p['quarter']} supersession words", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(rev_superseded="CONTROL")))
        if p["guide"].get("no_field"):
            ctl.append((f"{p['quarter']} no-field reason", p["published"],
                        lambda f, i=i: f["prints"][i]["guide"].update(no_field="CONTROL")))
        if p.get("fy_actual"):
            if p["fy_actual"]["excluded"]:
                ctl.append((f"{p['quarter']} full year's exclusion reason", p["published"],
                            lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_why="CONTROL")))
            else:
                ctl.append((f"{p['quarter']} full year's EPS", p["published"],
                            lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_gaap=f["prints"][i]["fy_actual"]["eps_gaap"] + 0.10)))
        if p.get("eps_adjusted"):
            ctl.append((f"{p['quarter']} adjusted EPS (display)", p["published"],
                        lambda f, i=i: f["prints"][i].update(eps_adjusted=f["prints"][i]["eps_adjusted"] + 0.10)))
    for k, gd in enumerate(facts.get("guides", [])):
        ctl.append((f"8-K guide of {gd['published']}", gd["published"],
                    lambda f, k=k: f["guides"][k].update(eps=[x + 0.10 for x in f["guides"][k]["eps"]])))
    for k, dl in enumerate(facts.get("deals", [])):
        ctl.append((f"{dl['deal']} {dl['status']} {dl['published']}", dl["published"],
                    lambda f, k=k: f["deals"][k].update(quote="CONTROL")))
    for k, dv in enumerate(facts["dividends"]):
        ctl.append((f"dividend of {dv['published']}", dv["published"],
                    lambda f, k=k: f["dividends"][k].update(annual=f["dividends"][k]["annual"] + 0.10)))
    for k, b in enumerate(facts.get("buyback_programs", [])):
        ctl.append((f"repurchase program of {b['published']}", b["published"],
                    lambda f, k=k: f["buyback_programs"][k].update(text="CONTROL")))
    for k, v in enumerate(facts["history_vintages"]):
        if not v["eps_normalized"]:
            continue   # the information statements: no EPS (their dates are refused by the gate)
        y = max(v["eps_normalized"], key=int)
        ctl.append((f"{v['source']} vintage FY{y} EPS", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["eps_normalized"].update({y: f["history_vintages"][k]["eps_normalized"][y] + 0.10})))
        y = max(v["revenue_usd_b"], key=int)
        ctl.append((f"{v['source']} vintage FY{y} revenue", v["published"],
                    lambda f, k=k, y=y: f["history_vintages"][k]["revenue_usd_b"].update({y: f["history_vintages"][k]["revenue_usd_b"][y] + 0.5})))
    live = {k: t["live_from"] for k, t in B.retro_tool.load_taxonomy()["themes"].items()}
    for k, r in enumerate(facts.get("theme_reads", [])):
        ctl.append((f"{r['theme']} reading of {r['published']}", max(r["published"], live[r["theme"]]),
                    lambda f, k=k: f["theme_reads"][k].update(reading="CONTROL")))
    ctl = [c for c in ctl if c[1] > a.facts_after]
    bad = 0
    for name, pub, fn in ctl:
        f = copy.deepcopy(facts)
        fn(f)
        if a.window:
            import datetime as _dt
            p0 = _dt.date.fromisoformat(pub)
            near = [d for d in dates if abs((_dt.date.fromisoformat(d) - p0).days) <= a.window]
        else:
            near = dates
        m = models(f, near, raw, spx, engine)
        changed = [d for d in near if m[d] != base[d]]
        early = [d for d in changed if d < pub]
        first = next((d for d in near if d >= pub), None)
        inert = first is not None and first not in changed
        ok = not early
        bad += not ok
        print(f"{('inert' if inert else 'ok   ') if ok else 'FAIL '}  {name:<44} published {pub}: {len(changed)} dates change "
              f"({changed[0] if changed else '-'} .. {changed[-1] if changed else '-'}), {len(early)} before it")
    print(f"{len(ctl)} controls on {len(dates)} dates; {bad} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
