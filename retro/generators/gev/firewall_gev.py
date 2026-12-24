#!/usr/bin/env python3
"""The firewall of the GEV gate (retro/README.md, "GEV"). retro/tools/firewall.py plants facts in a ticker's models, and reads model fields
that a sheet with no built date does not have before it reaches the ticker's own block, so the gate's test is here.

For each cutoff, in memory: a later 10-K with a usable year, a later Q4 release with one, a later interim of every year a refusal could name, a
later listing fact, every later real fact removed (the sheet as it stood), and every GEV close from the cutoff on times 10. Every weekly date
before the cutoff must keep its exact refusal both ways and name no planted fact, and the planted 10-K must change the refusal of every weekly
date after it until the next real vintage. Nothing on disk changes.

    python3 retro/generators/gev/firewall_gev.py [CUTOFF ...]      # default: the cutoffs of the README
"""
import copy
import datetime as dt
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_gev  # noqa: E402

with open(build_gev.FACTS, encoding="utf-8") as fh:
    F0 = json.load(fh)
PX, SPX = build_gev.trading_days("GEV"), build_gev.trading_days("^GSPC")
OTHER = ["2008-02-01", "2014-01-01", "2020-01-01", "2024-03-27", "2024-04-02", "2026-12-19"]
CUTOFFS = sys.argv[1:] or sorted(set(OTHER) | {s["published"] for s in F0["sources"].values()})
YEAR = {"issuer": "PLANTED", "start": "2099-01-01", "end": "2099-12-31", "months": 12, "revenue_m": 0.01, "net_income_m": 99.0,
        "net_income_basis": "PLANTED", "eps_diluted": 99.99, "diluted_shares_m": 1.0,
        "one_off_test": {"net_income_m": 99.0, "listed_benefits": {}, "listed_charges": {}, "benefits_m": 0, "charges_m": 0,
                         "distorted": False, "kept": True}}
gate = lambda d, f, px: build_gev.gate(d, f, {k: c for k, c in px.items() if k <= d})
bad = 0
for cutoff in CUTOFFS:
    later = (dt.date.fromisoformat(cutoff) + dt.timedelta(days=10)).isoformat()
    f1 = copy.deepcopy(F0)
    f1["history_vintages"].append({"published": later, "source": "PLANTED", "kind": "10-K", "fy_label": "FY99", "periods": {"2099": YEAR}})
    pr = lambda fy, q: {"published": later, "source": "PLANTED", "quarter": f"Q{q} {fy}", "fy": fy, "q": q, "months": 3 * q, "eps_q": 99.99,
                        "eps_q_prior": -99.99, "ytd_eps_diluted": 99.99, "prior_ytd_eps_diluted": -99.99}
    f1["prints"] += [pr(y, 3) for y in range(2024, 2028)] + [{**pr(2098, 4), "fy_actual": {"fy": 2098, "period": YEAR}}]
    f1["listings"].append({"published": later, "source": "PLANTED", "kind": "PLANTED", "issuer": "PLANTED", "quote": "PLANTED"})
    f2 = copy.deepcopy(F0)                                  # the sheet as it stood: no fact from the cutoff on
    for k in ("history_vintages", "prints", "listings", "company_names"):
        f2[k] = [x for x in f2[k] if x["published"] < cutoff]
    px = {k: c * (10 if k >= cutoff else 1) for k, c in PX.items()}
    before = build_gev.weekly_dates("2008-01-01", (dt.date.fromisoformat(cutoff) - dt.timedelta(days=1)).isoformat(), SPX)
    nxt = min([v["published"] for v in F0["history_vintages"] if v["published"] > later] + ["9999-12-31"])
    after = [d for d in build_gev.weekly_dates(later, (dt.date.fromisoformat(later) + dt.timedelta(days=60)).isoformat(), SPX) if d < nxt]
    real = {d: gate(d, F0, PX) for d in before + after}
    planted = {d: gate(d, f1, px) for d in before + after}
    changed = [d for d in before if planted[d] != real[d] or gate(d, f2, px) != real[d]]
    names = [d for d in before if "PLANTED" in " ".join(planted[d])]
    moved = [d for d in after if planted[d] != real[d]]
    models = [m for m in glob.glob(os.path.join(build_gev.OUT, "20*"))]
    ok = not changed and not names and len(moved) == len(after) and not models
    bad += not ok
    print(f"{'ok ' if ok else 'BAD'} {cutoff}: {len(before)} weekly dates before it, {len(changed)} refusals changed, {len(names)} name a planted "
          f"fact; control: {len(moved)} of {len(after)} dates after {later} changed; {len(models)} models")
print(f"{len(CUTOFFS) - bad} of {len(CUTOFFS)} cutoffs pass")
sys.exit(1 if bad else 0)
