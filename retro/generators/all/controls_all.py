#!/usr/bin/env python3
"""Controls for the ALL series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/all/controls_all.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's total revenues are raised 10% with every derived field re-derived (and a Q4 print's full-year revenue +0.5 and EPS +0.01),
each vintage's last-year revenue and EPS are raised, each outlook's range is raised by one point and each dividend is set to $0.99 a quarter; a repurchase, deal or Treasury note gets a word more, and so does the
reading of a theme ('theme_reads', which shows only once the theme is live). The controls run in four processes.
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
import build_all as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
_chart = B.retro_tool.chart(B.SYMBOL)
B.retro_tool.chart = lambda symbol: _chart if symbol == B.SYMBOL else sys.exit(f"unexpected symbol {symbol}")   # read once: the builder only reads it
# the archive's own dates: 2008 and 2009 were built as separate ranges (2008-12-31 is in, 2009-01-02 is not)
dates = sorted(d for r in ((a.start, min(a.end, "2008-12-31")), (max(a.start, "2009-01-05"), min(a.end, "2009-12-31")), (max(a.start, "2010-01-04"), a.end)) if r[0] <= r[1]
               for d in B.weekly_dates(*r, sorted(raw), facts0["prints"]))
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, f"m{os.getpid()}")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    if "fy_actual" in p:
        fa = p["fy_actual"]
        fa["revenue_usd_b"] = round(fa["revenue_usd_b"] + 0.5, 4)
        if fa["eps_normalized"] is not None:
            fa["eps_normalized"] = round(fa["eps_normalized"] + 0.01, 4)
    p["raw"]["revenue_m"] = round(p["raw"]["revenue_m"] * 1.1, 6)
    p.update({k: v for k, v in B.derived(p["raw"]).items()})


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])

        def bump_v(f, i=i, y=y):
            v_ = f["history_vintages"][i]
            v_["revenue_usd_b"][y] = v_["revenue_usd_b"][y] + 0.5
            ye = max(v_["eps_normalized"])
            v_["eps_normalized"][ye] = v_["eps_normalized"][ye] + 0.01
        cs.append((f"{v['fy_label']} vintage, its {y} revenue +0.5 and last kept year's EPS +0.01", v["published"], bump_v))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"guide of the {g['doc']}, +1 point", g["published"], lambda f, i=i: f["guides"][i].update(combined_ratio_guide=[x + 1 for x in f["guides"][i]["combined_ratio_guide"]])))
for i, c in enumerate(facts0.get("capital", [])):
    if inside(c):
        cs.append((f"{c['kind']} note of {c['published']}", c["published"], lambda f, i=i: f["capital"][i].update(text=f["capital"][i]["text"] + " CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v.get("theme_reads"):
        for k in v["theme_reads"]:
            cs.append((f"{v['fy_label']} vintage's {k} reading", v["published"], lambda f, i=i, k=k: f["history_vintages"][i]["theme_reads"].update({k: "CONTROL"})))


def altered(i):
    f = copy.deepcopy(facts0)
    cs[i][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != base[d]]


import multiprocessing  # noqa: E402
try:
    base = build_all(facts0)
    bad = live = 0
    with multiprocessing.get_context("fork").Pool(4) as pool:
        moved = pool.map(altered, range(len(cs)), chunksize=1)
    for (name, pub, fn), ch in zip(cs, moved):
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}",
              flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"ALL {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
