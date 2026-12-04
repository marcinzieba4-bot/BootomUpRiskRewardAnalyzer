#!/usr/bin/env python3
"""AWK model controls (retro/README.md, "AWK"): alter one value of each dated fact a model reads and check that no model dated before its
publication changes, and say whether the first weekly date on or after it does. In memory and a temporary folder; nothing in the
repository changes. (The gate's own test is firewall.py's AWK block.)

    python3 retro/generators/awk/controls_awk.py [START END]     # default 2008-01-01 2009-12-31

build_awk.py's check_print re-derives every rate from a print's raw figures, so a print's control raises its operation and maintenance
expense by $1 million and re-derives the O&M gap (a Q4 print: also its full-year diluted shares and its pre-tax income excluding the
charge); a vintage's control raises its last year's operating revenues and alters its durability sentence; a company figure's control
raises its EPS by $0.01; a numeric EPS guide's control moves its range by $0.05 (AWK 2010-2013); a dividend's control alters its quarterly
rate. Only the facts published from START to END are controlled.
"""
import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_awk as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AWK"), load_series("^GSPC")
awk = B.trading_days("AWK")
dates = [d for d in weekly_dates("2008-01-01", min(END, B.LAST_BUILT), sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in awk.items() if k <= d})]
tmp = tempfile.mkdtemp()


def build_all(facts):
    out = os.path.join(tmp, "m")
    res = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, facts, raw, spx, engine, out)
            res[d] = open(os.path.join(out, d, "model.py"), encoding="utf-8").read()
    shutil.rmtree(out, ignore_errors=True)
    return res


def om(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["om_m"] += 1.0
    g = lambda a, b: (b / a - 1) * 100
    p["om_gap_pp"] = round(g(r["om_prior_m"], r["om_m"]) - g(r["rev_prior_m"], r["rev_m"]), 1)
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] += 1.0
        p["fy_actual"]["pretax_x_m"] += 10.0


C = []
inrange = lambda pub: START <= pub <= END
for i, p in enumerate(facts0["prints"]):
    if inrange(p["published"]):
        C.append((f"{p['quarter']} print, its O&M" + (" and full-year diluted shares and pre-tax income" if p.get("fy_actual") else ""),
                  p["published"], lambda f, i=i: om(f, i)))
for i, v in enumerate(facts0["history_vintages"]):
    if not inrange(v["published"]):
        continue
    y = max(v["periods"])
    if i > 0:     # the first vintage's figures are rule T's, frozen and checked by the builder: its durability words only
      C.append((f"{v['fy_label']} vintage, its {y} operating revenues", v["published"],
                lambda f, i=i, y=y: f["history_vintages"][i]["periods"][y].update(revenue_m=f["history_vintages"][i]["periods"][y]["revenue_m"] + 50)))
    C.append((f"{v['fy_label']} vintage, its durability sentence", v["published"],
              lambda f, i=i: f["history_vintages"][i]["durability_quotes"].__setitem__(0, f["history_vintages"][i]["durability_quotes"][0] + " CTRL")))
for i, c in enumerate(facts0["company_eps"]):
    if inrange(c["published"]):
        C.append((f"company figure for FY{c['fy']} ({c['source']})", c["published"],
                  lambda f, i=i: f["company_eps"][i].update(eps=f["company_eps"][i]["eps"] + 0.01)))
for i, g in enumerate(facts0["guides"]):      # (AWK 2010-2013) each numeric EPS guide: its range moved by $0.05
    if inrange(g["published"]) and g.get("field"):
        C.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['source']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(lo=f["guides"][i]["lo"] + 0.05, hi=f["guides"][i]["hi"] + 0.05)))
for i, d in enumerate(facts0["dividends"]):
    if inrange(d["published"]):
        C.append((f"dividend of {d['published']} ({d['source']})", d["published"],
                  lambda f, i=i: f["dividends"][i].update(per_share_q=0.99)))
base = build_all(facts0)
bad = first_hit = inert = 0
for name, pub, fn in C:
    f = copy.deepcopy(facts0)
    fn(f)
    first = min((d for d in dates if d >= pub), default=None)
    r = build_all(f)
    changed = [d for d in r if r[d] != base[d]]
    early = [d for d in changed if d < pub]
    bad += bool(early)
    if first in changed:
        first_hit += 1
    elif not changed:
        inert += 1
    print(f"{'FAIL' if early else 'ok  '} {name} (published {pub}): {len(changed)} dates change"
          + (f", the first date on or after it, {first}, among them" if first in changed else f"; the first date on or after it ({first}) does not")
          + (f"; EARLY {early}" if early else ""), flush=True)
print(f"{len(C)} controls on {len(dates)} dates: {len(C) - bad} change no earlier model; {first_hit} change the first weekly date on or after "
      f"publication, {inert} change none")
shutil.rmtree(tmp)
sys.exit(1 if bad else 0)
