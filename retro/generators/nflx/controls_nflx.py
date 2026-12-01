#!/usr/bin/env python3
"""Controls for the NFLX series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/nflx/controls_nflx.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_nflx.py's check that every print matches its raw
figures refuses; here each print's revenues are raised 10% with every derived field re-derived, each Q4 print's full-year EPS is
raised by $0.10, each vintage's last-year EPS and revenue are raised, each fiscal-year EPS guide's range is raised by $0.10, each
next-quarter revenue guide by 5% (its growth re-derived), and each debt note's text is changed; (NFLX 2014-2017) each fiscal year's
words and the 2015 split's label are changed too; (NFLX 2018-2021) each repurchase fact's text.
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
import build_nflx as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()     # (build_nflx.py reads ENGINE2 itself for a print with an n/r signal)
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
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


def bump_print(p):
    r = p["raw"]
    r["sales_k"] = round(r["sales_k"] * 1.1, 3)
    if "cost_of_revenues_k" in r:      # (NFLX 2010-2013) gross profit is revenues less cost of revenues
        r["gross_profit_k"] = r["sales_k"] - r["cost_of_revenues_k"]
    r1 = lambda x: round(x + 0.0, 1)
    pct = lambda x, y: (y / x - 1) * 100
    gm, gm0 = r["gross_profit_k"] / r["sales_k"] * 100, r["gross_profit_prior_k"] / r["sales_prior_k"] * 100
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    p.update(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
             seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), gross_margin=round(gm + 0.0, 2), gross_margin_bp=r1((gm - gm0) * 100),
             op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100))
    if p.get("restated"):        # (NFLX 2010-2013) the restated operating margin on the bumped revenues
        rs = p["restated"]
        om = rs["raw"]["op_income_k"] / r["sales_k"] * 100
        rs.update(op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
    if inside(g) and g.get("level_stated"):
        def bump_q(f, i=i):
            gg = f["guides"][i]
            gg["level_m"] = [round(x * 1.05, 3) for x in gg["level_m"]]
            gg["yoy_pct"] = [round((x / gg["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in gg["level_m"]]
        cs.append((f"{g['quarter']} revenue guide of {g['published']} ({g['doc']}), +5%", g["published"], bump_q))
    if inside(g) and g.get("op_margin_guide") is not None:      # (NFLX 2010-2013) the FY2010 operating margin target
        cs.append((f"FY{g['fy']} margin target of {g['published']} ({g['doc']}), +1pp", g["published"],
                   lambda f, i=i: f["guides"][i].update(op_margin_guide=f["guides"][i]["op_margin_guide"] + 1.0)))
    if inside(g) and g.get("segments_only"):                     # (NFLX 2010-2013) the letters' segment-only quarter guides
        cs.append((f"{g['quarter']} segment guide of {g['published']} ({g['doc']}), text changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(quote="CONTROL")))
    if inside(g) and not g.get("quarter") and g.get("eps_guide") is None and g.get("display"):   # (NFLX 2014-2017) the year's words
        cs.append((f"FY{g['fy']} words of {g['published']} ({g['doc']}), text changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(display="CONTROL")))
for i, x in enumerate(facts0.get("splits", [])):              # (NFLX 2014-2017) the 2015 split: its label (the history's note)
    if inside(x):
        cs.append((f"split effective {x['effective']} (published {x['published']}), label changed", x["published"],
                   lambda f, i=i: f["splits"][i].update(label="CONTROL")))
for i, p in enumerate(facts0["prints"]):                      # (NFLX 2010-2013) a print's restatement by a later filing
    r = p.get("restated")
    if r and a.frm <= r["published"] <= a.to:
        cs.append((f"{p['quarter']} restatement of {r['published']}, EPS +$0.10", r["published"],
                   lambda f, i=i: f["prints"][i]["restated"].update(eps_q=round(f["prints"][i]["restated"]["eps_q"] + 0.10, 2))))
for i, x in enumerate(facts0.get("guidance_policy", [])):
    if inside(x):
        cs.append((f"guidance policy of {x['published']}, text changed", x["published"],
                   lambda f, i=i: f["guidance_policy"][i].update(quote="CONTROL")))
for i, x in enumerate(facts0.get("buyback_programs", [])):     # (NFLX 2018-2021) the repurchase authorization and sentences
    if inside(x):
        cs.append((f"repurchase fact of {x['published']}, text changed", x["published"],
                   lambda f, i=i: f["buyback_programs"][i].update(note="CONTROL")))
for i, d in enumerate(facts0.get("debt", [])):
    if inside(d):
        cs.append((f"debt note of {d['published']}, text changed", d["published"], lambda f, i=i: f["debt"][i].update(note="CONTROL")))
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
print(f"NFLX {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
