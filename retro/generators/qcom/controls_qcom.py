#!/usr/bin/env python3
"""Controls for the QCOM series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the range,
and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it changes (a fact that
changes nothing is 'inert').

    python3 retro/generators/qcom/controls_qcom.py [--from 2007-07-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's inventories rise by $50M (its raw figure, the derived fields re-derived) and its quarter EPS by $0.01, each Q4 print's full-year EPS
by $0.10, each vintage's last-year EPS and revenue, each next-quarter revenue range by $50M (re-derived), each fiscal-year GAAP EPS range by $0.10,
each suspension of EPS guidance is removed, each fiscal-year revenue range rises by $100M and operating income range by $10M, each words entry
and theme reading is changed and each dividend raised by $0.05. Four processes.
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
from multiprocessing import get_context

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_qcom as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-07-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = sorted(d for d in os.listdir(B.OUT) if a.start <= d <= a.end and d[:2] == "20")      # the weekly dates built, as the ranges chose them
r1 = lambda x: round(x + 0.0, 1)


def build_all(f):
    out = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    r = p["raw"]
    r["inventory_m"] += 50.0
    ig, sg = (r["inventory_m"] / r["inventory_prior_m"] - 1) * 100, (r["sales_m"] / r["sales_prior_m"] - 1) * 100
    p.update(inventory_b=round(r["inventory_m"] / 1000, 4), inventory_pct=r1(ig), inventory_gap_pp=r1(ig - sg), eps_q=round(p["eps_q"] + 0.01, 2))


def bump_range(g):
    g["level_m"] = [x + 50.0 for x in g["level_m"]]
    g["yoy_pct"] = [r1((x / g["prior_sales_m"] - 1) * 100) for x in g["level_m"]]


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] += 0.01
    v["revenue_usd_b"][y] += 0.5


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, inventories +$50M and quarter EPS +$0.01", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:      # QCOM 2018-2021: a year left out has no EPS in the history
            cs.append((f"{p['quarter']} print, full-year revenue +$0.5B", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        cs.append((f"{v['fy_label']} vintage, its last EPS +0.01 and revenue +0.5", v["published"], lambda f, i=i: bump_vintage(f["history_vintages"][i])))
        if v.get("theme_readings"):      # QCOM 2014-2017
            cs.append((f"{v['fy_label']} vintage, its reading of CLOUD", v["published"], lambda f, i=i: f["history_vintages"][i]["theme_readings"].update(CLOUD="CONTROL")))
        for th in ("EV", "CRYPTO", "GENAI", "GLP1"):      # QCOM 2018-2021 and 2022-2026: printed once each theme is live
            if th in v.get("theme_readings", {}):
                cs.append((f"{v['fy_label']} vintage, its reading of {th}", v["published"], lambda f, i=i, th=th: f["history_vintages"][i]["theme_readings"].update({th: "CONTROL"})))
        if v.get("eps_excluded"):
            cs.append((f"{v['published_note']}: the note on the year left out", v["published"],
                       lambda f, i=i: f["history_vintages"][i].update(eps_excluded={y: "CONTROL" for y in f["history_vintages"][i]["eps_excluded"]})))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of ${d['quarterly']:.2f} stated {d['published']}, +$0.05", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.05)))
SHIFT = {"eps_guide": (0.10, "GAAP EPS range, +$0.10"), "rev_guide_m": (100.0, "revenue range, +$100M (display)"), "op_income_guide_m": (10.0, "operating income range, +$10M (display)")}
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if g.get("level_m"):
        cs.append((f"{g['quarter']} revenue range ({g['doc']}), +$50M", g["published"], lambda f, i=i: bump_range(f["guides"][i])))
    for k, (dx, lab) in SHIFT.items():
        if g.get(k):
            cs.append((f"FY{g['fy']} {lab} ({g['doc']})", g["published"],
                       lambda f, i=i, k=k, dx=dx: f["guides"][i].update({k: [round(x + dx, 2) for x in f["guides"][i][k]]})))
    if g.get("eps_suspended"):
        cs.append((f"FY{g['fy']} EPS guidance suspended ({g['doc']}): the words removed", g["published"], lambda f, i=i: f["guides"][i].pop("eps_suspended")))
    if g.get("no_year_guide"):      # QCOM 2014-2017: the statement that ends the yearly ranges
        cs.append((f"the yearly ranges ended ({g['doc']}): the words changed", g["published"], lambda f, i=i: f["guides"][i].update(no_year_guide="CONTROL")))
    if g.get("fy_words"):
        cs.append((f"FY{g['fy']} words ({g['doc']})", g["published"], lambda f, i=i: f["guides"][i].update(fy_words="CONTROL")))
base = build_all(facts0)


def one(k):
    name, pub, fn = cs[k]
    f = copy.deepcopy(facts0)
    fn(f)
    r = build_all(f)
    ch = [d for d in dates if r[d] != base[d]]
    first = min((d for d in dates if d >= pub), default=None)
    return (f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; before publication "
            f"{sum(d < pub for d in ch)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}", any(d < pub for d in ch), bool(ch))


with get_context("fork").Pool(4) as pool:
    R = pool.map(one, range(len(cs)), chunksize=1)
print("\n".join(x[0] for x in R))
bad, live = sum(x[1] for x in R), sum(x[2] for x in R)
print(f"QCOM {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, {bad} change an earlier date")
sys.exit(1 if bad else 0)
