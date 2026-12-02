#!/usr/bin/env python3
"""Controls for the AMD series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/amd/controls_amd.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q and a guide's eps/revenue fields; AMD's guides are next-quarter dollar
levels and words, so here each print's quarter EPS is raised by $0.01, each Q4 print's full-year revenue by $0.5B, each vintage's
FY2005 EPS by $0.01 and its last year's revenue by $0.5B, each numeric guide's quote and each words guide's words changed; from AMD
2018-2021 also each restated prior year's revenue (+$0.5B) and each numeric fiscal-year revenue guide (+10pp).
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
import build_amd as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("AMD"), B.load_series("^GSPC")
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


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, quarter EPS +$0.01", p["published"],
                   lambda f, i=i: f["prints"][i].update(eps_q=round(f["prints"][i]["eps_q"] + 0.01, 2))))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year revenue +$0.5B", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           revenue_usd_b=round(f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5, 3))))
        for ry in (p.get("fy_actual") or {}).get("restates", {}):        # (AMD 2018-2021) a restated prior year
            cs.append((f"{p['quarter']} print, restated FY{ry} revenue +$0.5B", p["published"],
                       lambda f, i=i, ry=ry: f["prints"][i]["fy_actual"]["restates"][ry].update(
                           revenue_usd_b=round(f["prints"][i]["fy_actual"]["restates"][ry]["revenue_usd_b"] + 0.5, 3))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y, yr = max(v["eps_normalized"]), max(v["revenue_usd_b"])
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and {yr} revenue +0.5", v["published"],
                   lambda f, i=i, y=y, yr=yr: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                               f["history_vintages"][i]["revenue_usd_b"].update({yr: f["history_vintages"][i]["revenue_usd_b"][yr] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if "words" in g:
        cs.append((f"{g['quarter']} words of {g['published']} ({g['doc']}), changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL")))
    else:
        cs.append((f"{g['quarter']} guide of {g['published']} ({g['doc']}), quote changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(quote="CONTROL")))
        if (g.get("fy_revenue") or {}).get("growth_pct"):                  # (AMD 2018-2021) the fiscal-year revenue guide
            cs.append((f"FY{g['fy_revenue']['fy']} revenue guide of {g['published']} ({g['doc']}), +10pp", g["published"],
                       lambda f, i=i: f["guides"][i]["fy_revenue"].update(
                           growth_pct=[x + 10 for x in f["guides"][i]["fy_revenue"]["growth_pct"]])))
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
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"AMD {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
