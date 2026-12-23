#!/usr/bin/env python3
"""Controls for the GEV gate (no date is built, so controls.py's model rebuild does not apply; retro/README.md, "GEV").

In memory, one fact at a time: a usable positive year in each history vintage and each Q4 release, a clean one-off test on each distorted
year, another figure in each interim, and another listing date. Each must change the refusals of exactly the weekly dates that read the
fact, none before its publication. Nothing on disk changes.

    python3 retro/generators/gev/controls_gev.py
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_gev  # noqa: E402

with open(build_gev.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
PX, SPX = build_gev.trading_days("GEV"), build_gev.trading_days("^GSPC")
DATES = build_gev.weekly_dates(*build_gev.RANGE, SPX)
gates = lambda f: {d: build_gev.gate(d, f, {k: c for k, c in PX.items() if k <= d}) for d in DATES}
BASE = gates(F0)
V = [v["published"] for v in F0["history_vintages"]]
until = lambda day: min([v for v in V if v > day] + ["9999-12-31"])
regular = lambda d: d in PX and d >= F0["listing_date"]
results = []


def clean(p):
    """The period with a positive EPS and nothing listed: it passes the one-off test."""
    p["eps_diluted"] = 9.99
    p["net_income_m"] = 999.0
    p["one_off_test"] = {"net_income_m": 999.0, "listed_benefits": {}, "listed_charges": {}, "benefits_m": 0, "charges_m": 0,
                         "income_without_benefits_m": 999.0, "income_without_items_m": 999.0, "distorted": False, "kept": True}


def control(name, change, want, passing=None):
    f = copy.deepcopy(F0)
    change(f)
    now = gates(f)
    changed = [d for d in DATES if now[d] != BASE[d]]
    passes = [d for d in DATES if not now[d]]
    ok = changed == want and passes == ([] if passing is None else passing)
    results.append(ok)
    print(f"{'ok ' if ok else 'BAD'} {name}: {len(changed)} dates change ({changed[0] + ' to ' + changed[-1] if changed else 'none'}), "
          f"{len(want)} expected; {len(passes)} pass")


for i, v in enumerate(F0["history_vintages"]):
    y = max(v["periods"], key=int)
    want = [d for d in DATES if v["published"] <= d < until(v["published"])]
    control(f"{v['source']} {v['fy_label']}, {y} usable", lambda f: clean(f["history_vintages"][i]["periods"][y]), want,
            [d for d in want if regular(d)])
for i, p in enumerate(F0["prints"]):
    if "fy_actual" in p:
        want = [d for d in DATES if p["published"] <= d < until(p["published"])]
        control(f"{p['source']} {p['quarter']} release, the year usable", lambda f: clean(f["prints"][i]["fy_actual"]["period"]), want, want)
    want = [d for d in DATES if any(f"({p['source']}, " in w and "latest interim" in w.split(f"({p['source']}, ")[0][-90:] for w in BASE[d])]
    if p["q"] < 4:
        nxt = min([x["published"] for x in F0["prints"] if x["published"] > p["published"]] + ["9999-12-31"])
        reads = [d for d in DATES if p["published"] <= d < nxt]
        assert want == reads, (p["quarter"], want, reads)
        control(f"{p['source']} {p['quarter']} year to date", lambda f: f["prints"][i].update(ytd_eps_diluted=99.99), want)
when_issued = [d for d in DATES if F0["series_start"] <= d < F0["listing_date"]]
control("the listing date at the series start", lambda f: f.update(listing_date=F0["series_start"]), when_issued)
later = [d for d in DATES if F0["listing_date"] <= d < "2024-07-01"]
control("the listing date three months later", lambda f: f.update(listing_date="2024-07-01"), later)
print(f"{sum(results)} of {len(results)} controls behave")
sys.exit(0 if all(results) else 1)
