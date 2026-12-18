#!/usr/bin/env python3
"""Controls for the MRNA gate (no date is built, so controls.py's model rebuild does not apply; retro/README.md, "MRNA").

For each history vintage (the S-1, the S-1/A No. 1 and No. 2, the 424B4, the FY2018-FY2020 10-Ks) and each Q4 release's year, alter
it in memory so that its latest full year would anchor a P/E (that year's EPS set to $9.99), refuse every weekly date again, and require
that the refusals change on exactly the weekly dates from its publication until a later vintage supersedes it (a Q4 release's year: until
the 10-K that reports the year), and on no date before; the dates that would pass are those with an MRNA close (from 2018-12-07). For each
interim period, alter its year-to-date EPS and require that only the dates whose refusal names it change, none before its publication,
and that each still is refused (an interim is never a year). A last control sets the series start a year earlier in memory and requires
that only the price reason of the dates in that year changes. Nothing on disk changes.

    python3 retro/generators/mrna/controls_mrna.py [START END]      # default 2008-01-01 2021-12-31
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_mrna  # noqa: E402

start, end = (sys.argv[1:3] if len(sys.argv) > 2 else ("2008-01-01", "2021-12-31"))
with open(build_mrna.FACTS, encoding="utf-8") as fh:
    f0 = json.load(fh)
mrna, spx = build_mrna.trading_days("MRNA"), build_mrna.trading_days("^GSPC")
dates = build_mrna.weekly_dates(start, end, spx)
g = lambda d, f, px=mrna: build_mrna.gate(d, f, {k: c for k, c in px.items() if k <= d})
base = {d: g(d, f0) for d in dates}
vint = sorted(f0["history_vintages"], key=lambda v: v["published"])
nxt_v = lambda day: min([v["published"] for v in vint if v["published"] > day] + ["9999-12-31"])

bad = n = 0
for i, v in enumerate(vint):
    f1 = copy.deepcopy(f0)
    vv = sorted(f1["history_vintages"], key=lambda v: v["published"])[i]
    y = max((k for k, p in vv["periods"].items() if p["months"] == 12), key=lambda k: vv["periods"][k]["end"])
    vv["periods"][y]["eps_diluted"] = 9.99
    changed = [d for d in dates if g(d, f1) != base[d]]
    want = [d for d in dates if v["published"] <= d < nxt_v(v["published"])]
    early = [d for d in changed if d < v["published"]]
    passing = [d for d in changed if not g(d, f1)]
    ok = changed == want and not early and passing == [d for d in want if d in mrna]
    bad += not ok
    n += 1
    span = f"{changed[0]}..{changed[-1]}" if changed else "none"
    print(f"{'ok ' if ok else 'BAD'} vintage {v['source']} ({v['fy_label']}, FY{y}) published {v['published']}: {len(changed):>3} dates "
          f"change ({span}), {len(want)} expected, {len(early)} before publication, {len(passing)} would pass the gate")

for i, a in enumerate(f0["q4_actuals"]):
    f1 = copy.deepcopy(f0)
    f1["q4_actuals"][i]["period"]["eps_diluted"] = 9.99
    until = min([v["published"] for v in vint if str(a["fy"]) in v["periods"]] + ["9999-12-31"])
    changed = [d for d in dates if g(d, f1) != base[d]]
    want = [d for d in dates if a["published"] <= d < until]
    passing = [d for d in changed if not g(d, f1)]
    ok = changed == want and passing == [d for d in want if d in mrna]
    bad += not ok
    n += 1
    print(f"{'ok ' if ok else 'BAD'} Q4 {a['fy']} release {a['source']} published {a['published']}: {len(changed)} dates change, "
          f"{len(want)} expected (to the 10-K of {until}), {len(passing)} would pass the gate")

for i, it in enumerate(f0["interims"]):
    f1 = copy.deepcopy(f0)
    f1["interims"][i]["ytd_eps_diluted"] = 99.99
    changed = [d for d in dates if g(d, f1) != base[d]]
    want = [d for d in dates if any(f"({it['source']}, " in w for w in base[d])]
    ok = changed == want and all(d >= it["published"] for d in changed) and all(g(d, f1) for d in changed)
    bad += not ok
    n += 1
    print(f"{'ok ' if ok else 'BAD'} interim {it['source']} ({it['months']} months of {it['fy']}) published {it['published']}: "
          f"{len(changed)} dates change, {len(want)} expected, every one still refused")

# the price reason: an MRNA close a year before the series start removes only that year's price reason (every date stays refused)
px = dict(mrna)
early_days = [d for d in spx if "2017-12-07" <= d < f0["series_start"]]
px.update({d: 1.0 for d in early_days})
f1 = copy.deepcopy(f0)
f1["series_start"] = early_days[0]
has_px = lambda why: any(w.startswith("no MRNA close") for w in why)       # the reason's text names the series start, so compare its presence
changed = [d for d in dates if has_px(g(d, f1, px)) != has_px(base[d]) or [w for w in g(d, f1, px) if not w.startswith("no MRNA close")]
           != [w for w in base[d] if not w.startswith("no MRNA close")]]
want = [d for d in dates if early_days[0] <= d < f0["series_start"]]
ok = changed == want and all(g(d, f1, px) for d in changed)
bad += not ok
n += 1
print(f"{'ok ' if ok else 'BAD'} series start moved to {early_days[0]}: {len(changed)} dates change, {len(want)} expected, "
      "every one still refused (no vintage anchors)")
print(f"{n - bad} of {n} controls behave")
sys.exit(1 if bad else 0)
