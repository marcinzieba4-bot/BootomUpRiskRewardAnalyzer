#!/usr/bin/env python3
"""Controls for the SIE series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/sie/controls_sie.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's pre-tax income is raised EUR 100M and its new orders EUR 1,000M (margin and growth re-derived); each Q4 print's full-year EPS is raised
0.01; the exclusion of a year is undone; each vintage's last-year EPS is raised 0.01 and its dividend set to 9.99; each outlook's words are replaced
and a growth figure raised 10 points. PART=k/n runs every nth control (independent parts, so they can run side by side).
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
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_sie as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
_chart = B.retro_tool.chart(B.SYMBOL)      # read once: nothing here changes a price
B.retro_tool.chart = lambda *a, **k: _chart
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


def pretax(p):
    r = p["raw"]
    r["pretax_m"][0] += 100.0
    t, t0 = (r["pretax_m"][k] / r["sales_m"][k] * 100 for k in (0, 1))
    p.update(pretax_margin=round(t, 2), pretax_margin_bp=round((t - t0) * 100, 1))


def orders(p):
    x = p["raw"]["orders_m"]
    x[0] += 1000.0
    p["orders_pct"] = round((x[0] / x[1] - 1) * 100 + 0.0, 1)


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, pre-tax income +100", p["published"], lambda f, i=i: pretax(f["prints"][i])))
        cs.append((f"{p['quarter']} print, new orders +1,000", p["published"], lambda f, i=i: orders(f["prints"][i])))
        cs.append((f"{p['quarter']} print, adjusted revenue growth -5 points", p["published"], lambda f, i=i: f["prints"][i].update(
            organic_pct=f["prints"][i]["organic_pct"] - 5)))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
            if p["fy_actual"]["excluded"]:
                cs.append((f"{p['quarter']} print, its year kept in the history", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded=None)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
        cs.append((f"{v['fy_label']} vintage, dividend 9.99", v["published"], lambda f, i=i: f["history_vintages"][i].update(dividend_annual=9.99)))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
        if "income_growth" in g:
            cs.append((f"FY{g['fy']} income growth ({g['doc']}), +10 points", g["published"], lambda f, i=i: f["guides"][i].update(
                income_growth=f["guides"][i]["income_growth"] + 10)))
        if "income_lo_m" in g:                                         # (SIE 2010-2013)
            cs.append((f"FY{g['fy']} income ({g['doc']}), +500", g["published"], lambda f, i=i: f["guides"][i].update(
                income_lo_m=f["guides"][i]["income_lo_m"] + 500, income_hi_m=f["guides"][i]["income_hi_m"] + 500)))
for i, x in enumerate(facts0["events"]):
    if inside(x):
        cs.append((f"event of {x['published']}, text replaced", x["published"], lambda f, i=i: f["events"][i].update(text="CONTROL")))
for i, p in enumerate(facts0["prints"]):
    if inside(p) and "dividend_annual" in p.get("fy_actual", {}):
        cs.append((f"{p['quarter']} print, dividend 9.99", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(dividend_annual=9.99)))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]
cs = cs[PART[0]::PART[1]]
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
print(f"SIE {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
