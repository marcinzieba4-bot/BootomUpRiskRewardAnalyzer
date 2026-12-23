#!/usr/bin/env python3
"""Controls for the MDLZ series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/mdlz/controls_mdlz.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/mdlz/controls_mdlz.py --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31     # 2010-2013
    python3 retro/generators/mdlz/controls_mdlz.py --from 2014-01-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31     # 2014-2017
    python3 retro/generators/mdlz/controls_mdlz.py --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31     # 2018-2021
    python3 retro/generators/mdlz/controls_mdlz.py --from 2022-01-01 --to 2026-12-18 --start 2022-01-03 --end 2026-12-18     # 2022-2026

Each print's net revenues are raised 10% with every derived field re-derived (and a Q4 print's fiscal-year EPS +0.01), each vintage's
last-year EPS and net revenues are raised, each restatement's EPS +0.01 and net revenues +0.5, each guide's numbers moved (an EPS figure +$0.10,
an organic range +1 point, a one-sided bound's words), and each dividend set to $0.99 a quarter. A guide that a later one for the same year
replaces before the next weekly date is inert by construction.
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
import build_mdlz as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-02-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--skip", type=int, default=0, help="skip the shard's first N controls (resume a run)")
ap.add_argument("--shard", default="0/1", help="k/n: run every n-th control from the k-th (parallel runs; the summary is per shard)")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = [d for d in B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"]) if not B.gate(d, facts0)]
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
    if "fy_actual" in p:
        p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] + 0.01, 4)
    r = p["raw"]
    r["sales_m"] = round(r["sales_m"] * 1.1, 6)
    r["sales_pct_stated"] = round((r["sales_m"] / r["sales_prior_m"] - 1) * 100, 1)
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1)
    mg = lambda x, s: round(x / s * 100 + 0.0, 2)
    p.update(sales_b=round(r["sales_m"] / 1000, 3), sales_pct=g(r["sales_prior_m"], r["sales_m"]), gm=mg(r["gm_m"], r["sales_m"]),
             gm_bp=round((mg(r["gm_m"], r["sales_m"]) - mg(r["gm_prior_m"], r["sales_prior_m"])) * 100, 1), opm=mg(r["oi_m"], r["sales_m"]),
             opm_bp=round((mg(r["oi_m"], r["sales_m"]) - mg(r["oi_prior_m"], r["sales_prior_m"])) * 100, 1))


def bump_guide(g):
    if g["kind"] == "eps":
        g["eps_guide"] = [round(x + 0.10, 4) for x in g["eps_guide"]]
    elif g["kind"] == "fy_org":
        g["org_pct"] = [x + 1 for x in g["org_pct"]]
    else:                                   # words: their text
        g["quote"] = g["quote"] + " (control)"
        if "why" in g:                      # a withdrawal has its quotation alone
            g["why"] = g["why"] + " (control)"


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and net revenues +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} {g['kind']} guide of {g['published']} ({g['doc']}" + (f", {g['quarter']}" if "quarter" in g else "") + ")",
                   g["published"], lambda f, i=i: bump_guide(f["guides"][i])))
for i, r in enumerate(facts0["restatements"]):
    if inside(r):
        cs.append((f"restatement of {r['published']}, its EPS +0.01 and net revenues +0.5", r["published"],
                   lambda f, i=i: [f["restatements"][i][k].update({y: e + u for y, e in f["restatements"][i][k].items()})
                                   for k, u in (("eps", 0.01), ("revenue_usd_b", 0.5))]))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
for i, d in enumerate(facts0.get("deals", [])):          # MDLZ 2010-2013: announced and closed deals, text only
    if inside(d):
        cs.append((f"{d['topic']} deal text of {d['published']}", d["published"], lambda f, i=i: f["deals"][i].update(text="a control text")))
for i, d in enumerate(facts0["listings"]):
    if inside(d):
        cs.append((f"listing of {d['published']} (effective {d['effective']}), its symbol", d["published"],
                   lambda f, i=i: f["listings"][i].update(symbol="CTRL")))
for i, d in enumerate(facts0["company_names"]):
    if inside(d):
        cs.append((f"company name of {d['published']}", d["published"], lambda f, i=i: f["company_names"][i].update(name="Control, Inc.")))
k_, n_ = map(int, a.shard.split("/"))
cs = cs[k_::n_][a.skip:]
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
print(f"MDLZ {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
