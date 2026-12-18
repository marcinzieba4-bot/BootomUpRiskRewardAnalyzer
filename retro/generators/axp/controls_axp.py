#!/usr/bin/env python3
"""Controls for the AXP series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/axp/controls_axp.py [--from 2006-10-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

build_axp.py checks that every print matches its raw figures, so each print's revenues are raised 10% with every derived field
re-derived (build_axp.derived); each Q4 print's full-year EPS and the prior year it restates are raised by $0.01; each vintage's
last-year EPS and revenue are raised; each guide's EPS range is raised by $0.10 and each EPS growth range by 1 point (a withdrawal
is altered to an EPS range of $9.00-9.10), each revenue growth range (2018-2021) by 1 point; each dividend is set to $0.99 a quarter.
"""
import argparse
import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_axp as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-10-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    p["raw"]["revenue_m"] = round(p["raw"]["revenue_m"] * 1.1, 6)
    p.update(B.derived(p["raw"]), sales_b=round(p["raw"]["revenue_m"] / 1000, 3))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
            for y in p["fy_actual"].get("restates", {}):
                cs.append((f"{p['quarter']} print, restated FY{y} EPS +0.01", p["published"],
                           lambda f, i=i, y=y: f["prints"][i]["fy_actual"]["restates"][y].update(
                               eps=f["prints"][i]["fy_actual"]["restates"][y]["eps"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if g["kind"] == "eps_range":
        fn = lambda f, i=i: f["guides"][i].update(eps_lo=f["guides"][i]["eps_lo"] + 0.10, eps_hi=f["guides"][i]["eps_hi"] + 0.10)
    elif g["kind"] == "eps_growth":
        fn = lambda f, i=i: f["guides"][i].update(growth_lo=f["guides"][i]["growth_lo"] + 1, growth_hi=f["guides"][i]["growth_hi"] + 1)
    elif g["kind"] in ("rev_growth", "q_rev_growth"):      # (AXP 2018-2021) a revenue growth range +1 point
        fn = lambda f, i=i: f["guides"][i].update(rev_lo=f["guides"][i]["rev_lo"] + 1, rev_hi=f["guides"][i]["rev_hi"] + 1)
    else:
        fn = lambda f, i=i: f["guides"][i].update(kind="eps_range", eps_lo=9.0, eps_hi=9.1)
    cs.append((f"FY{g['fy']} {g['kind']} of {g['published']} ({g['source']})", g["published"], fn))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']} ({d['source']}) set to $0.99", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
try:
    base = build_all(facts0)
    bad = live = 0
    for name, pub, fn in cs:
        f = copy.deepcopy(facts0)
        fn(f)
        r = build_all(f)
        ch = [d for d in dates if r[d] != base[d]]
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}",
              flush=True)
    print(f"{len(cs)} controls: {bad} change a date before publication, {live} change some date, {len(cs) - live} inert")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
sys.exit(1 if bad else 0)
