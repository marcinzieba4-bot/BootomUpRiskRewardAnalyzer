#!/usr/bin/env python3
"""Controls for the VRTX gate, on the rule without the owner's exception for 2011 (retro/README.md, "VRTX"; the models' controls are
controls_vrtx_models.py). In memory only.

- Each history vintage and each Q4 release's year: its latest year set to $9.99 with a clean one-off test must let through exactly the
  weekly dates from its publication until the next 10-K vintage (a Q4 release's year: until the 10-K that reports it), and no date before.
- The one-off test of 2011: with every listed one-off at zero the year is kept, and exactly the dates from its publication on pass; with the
  milestones at zero the charges alone still distort it (other words, same refusals); with the charges at zero the benefits alone do.
- Each interim: a changed year-to-date EPS changes only the dates whose refusal names it, each still refused.

    python3 retro/generators/vrtx/controls_vrtx.py [START END]      # default 2008-01-01 2013-12-31
"""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_vrtx  # noqa: E402

start, end = (sys.argv[1:3] if len(sys.argv) > 2 else ("2008-01-01", "2013-12-31"))
with open(build_vrtx.FACTS, encoding="utf-8") as fh:
    f0 = json.load(fh)
for k in ("history_vintages", "q4_actuals", "one_off_tests", "interims"):     # the facts of 2014 on: controls_vrtx_1421.py
    f0[k] = [x for x in f0[k] if x["published"] <= "2013-12-31"]
px, spx = build_vrtx.trading_days("VRTX"), build_vrtx.trading_days("^GSPC")
dates = build_vrtx.weekly_dates(start, end, spx)
g = lambda d, f: build_vrtx.gate(d, f, px, keep=())
base = {d: g(d, f0) for d in dates}
assert all(base.values()), "a date passes the unamended rule"
bad = n = 0


def report(name, f1, want, passes):
    """The dates that change must be `want`; they pass the gate if `passes`, else stay refused."""
    global bad, n
    changed = [d for d in dates if g(d, f1) != base[d]]
    ok = changed == want and all((not g(d, f1)) == passes for d in changed)
    bad += not ok
    n += 1
    print(f"{'ok ' if ok else 'BAD'} {name}: {len(changed)} dates change ({changed[0] + '..' + changed[-1] if changed else 'none'}), "
          f"{len(want)} expected, {'passing' if passes else 'still refused'}")


def clean(f1, fy, day):
    f1["one_off_tests"] = [t for t in f1["one_off_tests"] if t["fy"] != fy] + [
        {"published": day, "source": "CONTROL", "fy": fy, "income_m": 9.99, "lines": [], "one_off_adjustment_m": 0, "income_without_m": 9.99,
         "distorted": False, "figure_without_published": None}]


V = f0["history_vintages"]
for i, v in enumerate(V):
    f1, y = copy.deepcopy(f0), max(v["periods"])
    f1["history_vintages"][i]["periods"][y]["eps_diluted"] = 9.99
    clean(f1, int(y), v["published"])
    nxt = min([w["published"] for w in V if w["published"] > v["published"]] + ["9999"])
    want = [d for d in dates if v["published"] <= d < nxt]
    if y == "2011":     # clearing 2011's test from the 10-K's date also clears it in the Q4 2011 release's window and the next vintage
        f1["one_off_tests"][-1]["published"] = v["published"]
        f1["one_off_tests"].insert(0, copy.deepcopy(f0["one_off_tests"][0]))
        want = [d for d in dates if v["published"] <= d]
    report(f"vintage {v['source']} ({v['fy_label']}) published {v['published']}, {y} at $9.99", f1, want, True)
for i, a in enumerate(f0["q4_actuals"]):
    f1 = copy.deepcopy(f0)
    if a["fy"] == 2011:
        continue        # its year is the one-off test's control below
    f1["q4_actuals"][i]["period"]["eps_diluted"] = 9.99
    clean(f1, a["fy"], a["published"])
    until = min(v["published"] for v in V if str(a["fy"]) in v["periods"])
    report(f"Q4 {a['fy']} release {a['source']} published {a['published']}, to the 10-K of {until}", f1,
           [d for d in dates if a["published"] <= d < until], True)
t0 = f0["one_off_tests"][0]
for name, zero, passes in (("every listed one-off at zero", {"september_2009", "mitsubishi", "impairment", "restructuring"}, True),
                           ("the milestone lines at zero", {"september_2009", "mitsubishi"}, False),
                           ("the charges at zero", {"impairment", "restructuring"}, False)):
    f1 = copy.deepcopy(f0)
    t = f1["one_off_tests"][0]
    for x in t["lines"]:
        x["adjustment_m"] = 0 if x["key"] in zero else x["adjustment_m"]
    one = round(sum(x["adjustment_m"] for x in t["lines"] if not x["recurring"]), 3)
    without = round(t["income_m"] + one, 3)
    t.update(one_off_adjustment_m=one, income_without_m=without, distorted=(one > t["income_m"]) if one >= 0 else (-one > without))
    report(f"2011's one-off test published {t0['published']}, {name}", f1, [d for d in dates if d >= t0["published"]], passes)
for i, it in enumerate(f0["interims"]):
    f1 = copy.deepcopy(f0)
    f1["interims"][i]["ytd_eps_diluted"] = 99.99
    want = [d for d in dates if any(f"({it['source']}, " in w for w in base[d])]
    assert all(d >= it["published"] for d in want)
    report(f"interim {it['source']} ({it['months']} months of {it['fy']}) published {it['published']}", f1, want, False)
print(f"{n - bad} of {n} controls behave")
sys.exit(1 if bad else 0)
