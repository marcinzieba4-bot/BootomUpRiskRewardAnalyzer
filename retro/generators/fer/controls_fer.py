#!/usr/bin/env python3
"""Controls and alternative readings for the FER gate (retro/README.md, "FER"). In memory; nothing on disk changes.

    python3 retro/generators/fer/controls_fer.py

1. No Cintra close is read: with every FER.MC close before 2009-12-07 multiplied by 1000, or removed, market() and every verdict are the same;
   a close from before the listing handed to the gate raises.
2. Each reported full year is dated: made ordinary (no one-off items, positive EPS), it opens exactly the weekly dates from its publication on.
3. A year published after a date never moves that date's reason.
4. How many weekly dates other readings of the rules would let through (disclosed, not used).
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import build_fer as B  # noqa: E402

with open(B.FACTS, encoding="utf-8") as fh:
    F = json.load(fh)
F["prints"] = F["prints"][:4]          # the full years of this gate-only range: 2009 to 2012 (controls_fer_2014.py tests the later facts)
DAYS, PX = B.market()
WEEKS = B.weekly_dates(*B.GATE_RANGES[0], DAYS)


def verdicts(facts, px=PX):
    return {d: B.gate(d, facts, {k: c for k, c in px.items() if k <= d}) for d in WEEKS}


BASE = verdicts(F)
ok = n = 0


def check(name, good):
    global ok, n
    n += 1
    ok += bool(good)
    print(("ok    " if good else "FAIL  ") + name)


real = B.retro_tool.chart
for name, f in (("times 1000", lambda c: c and c * 1000), ("removed", lambda c: None)):
    def poisoned(symbol, f=f):
        d = copy.deepcopy(real(symbol))
        q = d["indicators"]["quote"][0]["close"]
        off, hit = d["meta"]["gmtoffset"], 0
        for i, t in enumerate(d["timestamp"]):
            if B.dt.datetime.fromtimestamp(t + off, B.dt.timezone.utc).date().isoformat() < B.LISTING:
                q[i], hit = f(q[i]), hit + 1
        assert hit > 2000
        return d
    B.retro_tool.chart = poisoned
    try:
        days, px = B.market()
    finally:
        B.retro_tool.chart = real
    check(f"closes before {B.LISTING} {name}: same calendar, same closes read, same verdicts", days == DAYS and px == PX and verdicts(F, px) == BASE)
try:
    B.gate("2009-12-11", F, {**PX, "2009-12-04": 7.55})
    check("a Cintra close handed to the gate raises", False)
except AssertionError:
    check("a Cintra close handed to the gate raises", True)

for i, p in enumerate(F["prints"]):
    g = copy.deepcopy(F)
    a = g["prints"][i]["fy_actual"]
    clean = dict(benefits_m=0, charges_m=0, income_without_benefits_m=a["net_income_m"], kept=True)
    a.update(eps=abs(a["eps"]), one_off_test=clean, release_test=clean)
    v = verdicts(g)
    want = [d for d in WEEKS if d >= p["published"]]
    check(f"FY{p['fy']} made ordinary opens the {len(want)} weekly dates from {p['published']}, none before", [d for d in WEEKS if not v[d]] == want)
    check(f"FY{p['fy']} changed: every earlier reason unchanged", all(v[d] == BASE[d] for d in WEEKS if d < p["published"]))
g = copy.deepcopy(F)
g["prints"] = g["prints"][:-1]
v = verdicts(g)
check("FY2012 removed: reasons before its publication unchanged", all(v[d] == BASE[d] for d in WEEKS if d < F["prints"][-1]["published"]))
every = [d for d in PX if d <= B.GATE_RANGES[0][1]]
daily = {d: B.gate(d, F, {k: c for k, c in PX.items() if k <= d}) for d in every}
check(f"every trading day from the listing, not only the weekly dates, has a verdict from public documents ({len(every)} days, none passes)", all(daily.values()))
check("no date passes", not [d for d in WEEKS if not BASE[d]])
print(f"{ok}/{n} controls\n\nOther readings, weekly dates of 2008-2013 that would pass:")


def reading(name, keep):
    k = [d for d in WEEKS if d >= B.LISTING and any(p["published"] <= d and p["fy_actual"]["eps"] > 0 and keep(p["fy_actual"]) for p in F["prints"])]
    print(f"  {name}: {len(k)}" + (f" ({k[0]} .. {k[-1]})" if k else ""))


def net_of(a, skip=()):
    b, c = sum(x for k, x in a["benefits_m"].items() if k not in skip), sum(a["charges_m"].values())
    return b, c, a["net_income_m"]


DERIV = "HAH's derivatives at fair value"
assert DERIV in F["prints"][-1]["fy_actual"]["benefits_m"]
reading("as built (benefits alone, every listed item)", lambda a: a["one_off_test"]["kept"])
reading("charges netted first, every listed item", lambda a: a["one_off_test"]["kept_if_netted"])
reading("benefits alone, the derivatives not counted as a one-off", lambda a: (lambda b, c, x: b <= x - b)(*net_of(a, (DERIV,))))
reading("charges netted first and the derivatives not counted", lambda a: (lambda b, c, x: b + c <= x - b - c)(*net_of(a, (DERIV,))))
reading("no one-off test at all", lambda a: True)
sys.exit(0 if ok == n else 1)
