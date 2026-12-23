#!/usr/bin/env python3
"""Controls for the RHO series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/rho/controls_rho.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's operating profit is raised CHF 100M (its margins re-derived; H1 2008, a stated margin, by one point) and its local-currency growth lowered 5
points; each vintage's last-year EPS is raised 0.01; each outlook's words, each dated note and each theme reading are replaced; each dividend is set to 9.99.
2010-2013: --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31. 2014-2017: --from 2014-01-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31.
2018-2021: --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31. 2022-2026: --from 2022-01-01 --to 2026-12-18 --start 2022-01-03 --end 2026-12-18.
The last part also asserts that every weekly date behind a print that was not reached is refused.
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
import build_rho as B  # noqa: E402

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
    h = p["raw"]["results"]
    if "margin" in h:
        h["margin"] = [h["margin"][0] + 1.0, h["margin"][1]]
        m, m0 = h["margin"]
    else:
        h["op"] = [h["op"][0] + 100.0, h["op"][1]]
        m, m0 = h["op"][0] / h["sales"][0] * 100, h["op"][1] / h["sales"][1] * 100
    p.update(op_margin=round(m, 2), op_margin_bp=round((m - m0) * 100, 1))


def forward(p):
    p["lc_pct"] = round(p["lc_pct"] - 5, 1)


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print of {p['published']}, operating profit +100", p["published"], lambda f, i=i: operating(f["prints"][i])))
        cs.append((f"{p['quarter']} print of {p['published']}, local-currency growth -5 points", p["published"], lambda f, i=i: forward(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
for i, x in enumerate(facts0["notes"]):
    if inside(x):
        cs.append((f"{x['kind']} note of {x['published']}, text replaced", x["published"], lambda f, i=i: f["notes"][i].update(text="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, 9.99", d["published"], lambda f, i=i: f["dividends"][i].update(annual=9.99)))
for i, t in enumerate(facts0.get("theme_reads", [])):
    if inside(t):
        cs.append((f"{t['theme']} reading of {t['published']}, text replaced", t["published"], lambda f, i=i: f["theme_reads"][i].update(text="CONTROL")))
for i, n in enumerate(facts0["company_names"]):
    if inside(n):
        cs.append((f"company name of {n['published']}", n["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))
for i, n in enumerate(facts0.get("nonvoting_names", [])):
    if inside(n):
        cs.append((f"name of the line without votes of {n['published']}", n["published"], lambda f, i=i: f["nonvoting_names"][i].update(text="CONTROL")))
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
print(f"RHO {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
