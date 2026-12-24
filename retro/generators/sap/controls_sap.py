#!/usr/bin/env python3
"""Controls for the SAP series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/sap/controls_sap.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's operating income and software revenue are raised EUR 100M (growth and margins re-derived) and its constant-currency growth lowered 5 points; each
Q4 print's full-year EPS is raised 0.01; each vintage's last-year EPS is raised 0.01 and its dividend set to 9.99; each outlook's words are replaced, its growth
range raised 5 points and its margin range 1 point; an outlook that ends a range gets the range +90% to +91% instead, and each announced dividend is set to 9.99.
For 2010-2013: --from 2009-10-01 --to 2013-12-31 --start 2009-10-01 --end 2013-12-31 (the last quarter of 2009 shows that nothing moves before a publication).
For 2014-2017: --from 2013-10-01 --to 2017-12-31 --start 2013-10-01 --end 2017-12-31; a change of company name is replaced as well.
For 2018-2021: --from 2017-10-01 --to 2021-12-31 --start 2017-10-01 --end 2021-12-31.
For 2022-2026: --from 2021-10-01 --to 2026-12-31 --start 2021-10-01 --end 2026-12-18 (the recast of April 2023 is a vintage like the others).
PART=k/n runs every nth control (independent parts, so they can run side by side).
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
import build_sap as B  # noqa: E402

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


def op(p):
    r = p["raw"]
    r["op_m"][0] += 100.0
    t, t0 = (r["op_m"][k] / r["sales_m"][k] * 100 for k in (0, 1))
    p.update(op_margin=round(t, 2), op_margin_bp=round((t - t0) * 100, 1))


def software(p):
    x = p["raw"]["software_m"]
    x[0] += 100.0
    p["software_pct"] = round((x[0] / x[1] - 1) * 100 + 0.0, 1)


def up(f, i, k, by):
    f["guides"][i][k] = [x + by for x in f["guides"][i][k]]


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, operating income +100", p["published"], lambda f, i=i: op(f["prints"][i])))
        cs.append((f"{p['quarter']} print, software revenue +100", p["published"], lambda f, i=i: software(f["prints"][i])))
        cs.append((f"{p['quarter']} print, constant-currency growth -5 points", p["published"], lambda f, i=i: f["prints"][i].update(
            ssrs_cc_pct=f["prints"][i]["ssrs_cc_pct"] - 5)))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
        cs.append((f"{v['fy_label']} vintage, dividend 9.99", v["published"], lambda f, i=i: f["history_vintages"][i].update(dividend_annual=9.99)))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"], lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
        if "growth" in g:
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), growth +5 points", g["published"], lambda f, i=i: up(f, i, "growth", 5)))
        if "growth" in g and "margin" in g:
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), margin +1 point", g["published"], lambda f, i=i: up(f, i, "margin", 1)))
        if g.get("growth_ends"):
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), a range instead of its end", g["published"], lambda f, i=i: (f["guides"][i].pop("growth_ends"), f["guides"][i].update(
                growth=[90.0, 91.0], growth_quote="CONTROL"))))
for i, x in enumerate(facts0["dividends"]):
    if inside(x):
        cs.append((f"FY{x['fy']} dividend announced, 9.99", x["published"], lambda f, i=i: f["dividends"][i].update(annual=9.99)))
for i, x in enumerate(facts0["company_names"]):
    if inside(x):
        cs.append((f"company name {x['name']}, replaced", x["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))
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
print(f"SAP {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
