#!/usr/bin/env python3
"""Controls for the NOV series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/nov/controls_nov.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    ... --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31 [--part 0/4]     # 2010-2013, one quarter of the controls per call

A print's control raises its diabetes care and total sales 10% (the rates re-derived, as the builder checks them); full-year actuals raise
EPS DKK 0.10; each vintage's last-year EPS and sales are raised; each outlook's range moves up 5 points; each dividend becomes DKK 9.99;
each buyback, split and listing note becomes CTRL.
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
import build_nov as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="0/1", help="i/n: every n-th control from the i-th, to run n parts at once")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(B.trading_days(B.SYMBOL)), facts0["prints"])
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
    r = p["raw"]
    add = round(r["dc_m"] * 0.1, 1)
    r["dc_m"] += add
    r["sales_m"] += add
    m = lambda k, s: r[f"{k}{s}_m"] / r[f"sales{s}_m"] * 100
    p.update(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=B.pct(r["sales_prior_m"], r["sales_m"]), dc_pct=B.pct(r["dc_prior_m"], r["dc_m"]),
             gross_margin=round(m("gp", ""), 2), op_margin=round(m("opx", ""), 2), gross_margin_bp=round((m("gp", "") - m("gp", "_prior")) * 100 + 0.0, 1),
             op_margin_bp=round((m("opx", "") - m("opx", "_prior")) * 100 + 0.0, 1))


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] += 0.1
    v["revenue_dkk_b"][y] += 0.5


cs = []
add = lambda k, i, name, fn: cs.append((name, facts0[k][i]["published"], lambda f: fn(f[k][i])))
for k, name, fn in (("prints", lambda x: f"{x['quarter']} print, diabetes care sales +10%", bump_print),
                    ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and sales up", bump_vintage),
                    ("guides", lambda x: f"FY{x['fy']} outlook of {x['published']}, +5 points", lambda x: x.update(sales_lc=[v + 5 for v in x["sales_lc"]])),
                    ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(annual=9.99)),
                    ("buybacks", lambda x: f"buyback of {x['published']}", lambda x: x.update(note="CTRL")),
                    ("splits", lambda x: f"split note of {x['published']}", lambda x: x.update(note="CTRL"))):
    for i, x in enumerate(facts0[k]):
        if a.frm <= x["published"] <= a.to:
            add(k, i, name(x), fn)
for i, x in enumerate(facts0["prints"]):
    if a.frm <= x["published"] <= a.to and "fy_actual" in x:
        add("prints", i, f"{x['quarter']} full-year EPS +0.10", lambda p: p["fy_actual"].update(eps_normalized=p["fy_actual"]["eps_normalized"] + 0.1))
_i, _n = map(int, a.part.split("/"))
cs = cs[_i::_n]
base = build_all(facts0)
bad = inert = 0
for name, published, fn in cs:
    f = copy.deepcopy(facts0)
    fn(f)
    res = build_all(f)
    ch = [d for d in dates if res[d] != base[d]]
    early = [d for d in ch if d < published]
    bad += bool(early)
    inert += not ch
    print(f"{name:<58} {published}  changed {len(ch):>3}  {ch[0] + ' .. ' + ch[-1] if ch else 'inert'}{'  EARLIER DATES CHANGED: ' + str(early[:3]) if early else ''}")
shutil.rmtree(tmp)
print(f"{len(cs)} controls: {bad} change an earlier date, {inert} inert")
sys.exit(bool(bad))
