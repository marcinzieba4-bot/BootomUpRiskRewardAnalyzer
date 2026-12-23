#!/usr/bin/env python3
"""Controls for the CVX series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing there is 'inert').

    python3 retro/generators/cvx/controls_cvx.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/cvx/controls_cvx.py --from 2010-01-01 --to 2013-12-31 --start 2009-07-01 --end 2013-12-31
    python3 retro/generators/cvx/controls_cvx.py --from 2014-01-01 --to 2017-12-31 --start 2013-07-01 --end 2017-12-31
    python3 retro/generators/cvx/controls_cvx.py --from 2018-01-01 --to 2021-12-31 --start 2017-07-01 --end 2021-12-31 [--part 1/4]
    python3 retro/generators/cvx/controls_cvx.py --from 2022-01-01 --to 2026-12-18 --start 2021-07-01 --end 2026-12-18 [--part 1/4]

Each print's total revenues are raised by $1,000M (with the figures derived from them) and its production by 10 thousand barrels a
day; each Q4 print's full-year EPS by $0.10; each vintage's latest and earliest EPS by $0.01; each outlook's and interim update's
words and each company matter's are replaced; each dividend is set to $0.99 a quarter. An excluded year's note is replaced (it has no
EPS to raise); an energy-transition event's words are replaced and it is visible from the theme's live date (2014-2017). An earlier year's EPS a
Q4 print restates is raised by $0.10 (2018-2021). --part K/N runs every Nth control only, so that parts can run one after the other."""
import argparse
import contextlib
import copy
import io
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import build_cvx as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="1/1")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("CVX"), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])


def build_all(f):
    out = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def raise_print(p):
    r = p["raw"]
    r["rev_m"] += 1000
    r["oe_kbd"] += 10
    m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    p.update(sales_b=r["rev_m"] / 1000, sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1), pretax_margin=round(m, 2),
             pretax_margin_bp=round((m - m0) * 100, 1), production_pct=round((r["oe_kbd"] / r["oe_prior_kbd"] - 1) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenue +$1,000M and production +10", p["published"], lambda f, i=i: raise_print(f["prints"][i])))
        if p.get("fy_actual"):
            if p["fy_actual"]["eps_normalized"] is None:
                cs.append((f"{p['quarter']} print, excluded year's note replaced", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
                continue
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
            for y in p["fy_actual"].get("restates", {}):
                cs.append((f"{p['quarter']} print, restated {y} EPS +$0.10", p["published"], lambda f, i=i, y=y: f["prints"][i]["fy_actual"]["restates"].update(
                    {y: round(f["prints"][i]["fy_actual"]["restates"][y] + 0.10, 2)})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        for y in (max(v["eps_normalized"]), min(v["eps_normalized"])):
            cs.append((f"{v['fy_label']} vintage, its {y} EPS +$0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update(
                {y: round(f["history_vintages"][i]["eps_normalized"][y] + 0.01, 2)})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} production outlook ({g['doc']}) replaced", g["published"], lambda f, i=i: f["guides"][i].update(production_quote="CONTROL")))
for i, u in enumerate(facts0["interim_updates"]):
    if inside(u):
        cs.append((f"interim update for {u['quarter']} replaced", u["published"], lambda f, i=i: f["interim_updates"][i].update(quote="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']} at $0.99", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
for i, m in enumerate(facts0.get("company_matters", [])):
    if inside(m):
        cs.append((f"company matter {m['key']} ({m['doc']}) replaced", m["published"], lambda f, i=i: f["company_matters"][i].update(quote="CONTROL")))
live = {k: t["live_from"] for k, t in B.retro_tool.load_taxonomy()["themes"].items()}
for i, e in enumerate(facts0["events"]):
    if inside(e):
        cs.append((f"{e['theme']} event ({e['doc']}) replaced", max(e["published"], live[e["theme"]]), lambda f, i=i: f["events"][i].update(
            heading="CONTROL", risk_quote="CONTROL", offering="CONTROL")))
_k, _n = map(int, a.part.split("/"))
cs = cs[_k - 1::_n]
base = build_all(facts0)


def one(i):
    f = copy.deepcopy(facts0)
    cs[i][2](f)
    m = build_all(f)
    return [d for d in dates if m[d] != base[d]]


if __name__ == "__main__":
    bad = inert = 0
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for (name, pub, _), ch in zip(cs, pool.imap(one, range(len(cs)))):
            early = [d for d in ch if d < pub]
            first = next((d for d in dates if d >= pub), None)
            ok = first in ch
            bad += bool(early)
            inert += not ok
            print(f"{'LEAK ' if early else 'ok   ' if ok else 'inert'} {name}: public {pub}, {len(ch)} dates change" + (f" ({ch[0]} to {ch[-1]})" if ch else ""))
    print(f"{len(cs)} controls, {bad} change an earlier date, {len(cs) - inert} change the first weekly date on or after publication, {inert} inert")
    sys.exit(1 if bad else 0)
