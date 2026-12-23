#!/usr/bin/env python3
"""Controls for the DSV series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/rho/controls_dsv.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each net profit outlook is raised DKK 100M and each of its ends left out. Each print's group profit before special items is raised DKK 100M (its margin re-derived) and its Road profit doubled; each vintage's last-year EPS is
raised 0.01; each outlook's revenue is raised by a tenth (the year's and the quarter's) and its words replaced; each dated note is replaced.
It also asserts that every weekly date behind the outlook that was not reached is refused.
PART=k/n runs every nth control (independent parts, so they can run side by side).
"""
import argparse
import contextlib
import copy
import io
import json
import os
import pickle
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_dsv as B  # noqa: E402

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
B.copy = types.SimpleNamespace(deepcopy=lambda x: pickle.loads(pickle.dumps(x, -1)))      # the same copy, faster (plain JSON data)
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


def operating(p):
    g = p["raw"]["group"]
    g["ebita"] = [g["ebita"][0] + 100, g["ebita"][1]]
    m, m0 = (g["ebita"][x] / g["sales"][x] * 100 for x in (0, 1))
    p.update(op_margin=round(m, 2), op_margin_bp=round((m - m0) * 100, 1))


def road(p):
    e = p["raw"]["road"]["ebita"]
    e[0] *= 2
    p["road_pct"] = B.growth(e)


def outlook(g):
    g["year_m"] = [round(v * 1.1) for v in g["year_m"]]
    g["year_pct"] = [B.growth((v, g["base_m"])) for v in g["year_m"]]
    if g["quarter"]:
        q = g["quarter"]
        q["budget_m"] = round(q["budget_m"] * 1.1)
        q["pct"] = B.growth((q["budget_m"], q["year_ago_m"]))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print of {p['published']}, profit before special items +100", p["published"], lambda f, i=i: operating(f["prints"][i])))
        cs.append((f"{p['quarter']} print of {p['published']}, Road profit doubled", p["published"], lambda f, i=i: road(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), revenue +10%", g["published"], lambda f, i=i: outlook(f["guides"][i])))
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
for i, n in enumerate(facts0["np_guides"]):
    if inside(n):
        cs.append((f"FY{n['fy']} net profit outlook ({n['doc']}), +100", n["published"], lambda f, i=i: f["np_guides"][i].update(
            shareholders_m=f["np_guides"][i]["shareholders_m"] + 100, eps=round((f["np_guides"][i]["shareholders_m"] + 100) / f["np_guides"][i]["shares_m"], 3))))
for i, n in enumerate(facts0["np_ends"]):
    cs.append((f"FY{n['fy']} net profit outlook's end of {n['published']}, left out", n["published"], lambda f, i=i: f["np_ends"].pop(i)))
for i, x in enumerate(facts0["notes"]):
    if inside(x):
        cs.append((f"{x['kind']} note of {x['published']}, text replaced", x["published"], lambda f, i=i: f["notes"][i].update(text="CONTROL")))
every = B._weekly_dates(a.start, a.end, sorted(raw), facts0["prints"] + facts0["unreached_prints"])
for d in [d for d in every if d not in dates]:
    try:
        B.build(d, facts0, raw, spx, engine, os.path.join(tmp, "refused"))
    except SystemExit as e:
        assert "data reachability" in str(e), e
    else:
        sys.exit(f"{d} was built, not refused")
print(f"{len(every) - len(dates)} weekly dates refused by the gate, as they must be")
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
print(f"DSV {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
