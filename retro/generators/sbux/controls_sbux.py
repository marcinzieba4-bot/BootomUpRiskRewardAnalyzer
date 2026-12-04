#!/usr/bin/env python3
"""Controls for the SBUX series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/sbux/controls_sbux.py [--from 2007-04-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/sbux/controls_sbux.py ... --built   (the weekly dates built in staging/retrospective/SBUX)

Each print's total net revenues are raised by $50M (its raw figure, the derived fields re-derived) and its quarter EPS by $0.01, each
Q4 print's full-year EPS by $0.10, each vintage's last-year EPS and revenue, each fiscal-year EPS range by $0.10, each fiscal-year
revenue growth guide and each quarter's revenue guide by 5 points, and each withdrawal is undone; from 2010 each operating margin
target by one point (a level) or 100bp (a step) and each dividend rate by $0.05 a quarter; from 2018 each fiscal-year revenue guide in
dollars by $1 billion.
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
import build_sbux as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-04-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--built", action="store_true")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("SBUX"), B.load_series("^GSPC")
dates = (sorted(d for d in os.listdir(B.OUT) if a.start <= d <= a.end) if a.built
         else B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"]))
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
    r["sales_k"] += 50000.0
    p["sales_b"] = round(r["sales_k"] / 1e6, 4)
    p["sales_pct"] = round((r["sales_k"] / r["sales_prior_k"] - 1) * 100 + 0.0, 1)
    p["seq_pct"] = round((r["sales_k"] / r["sales_prev_q_k"] - 1) * 100 + 0.0, 1)
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    p["op_margin"], p["op_margin_bp"] = round(om + 0.0, 2), round((om - om0) * 100 + 0.0, 1)
    r["eps"] = round(r["eps"] + 0.01, 2)
    p["eps_q"] = r["eps"]
    p["eps_pct"] = round((r["eps"] - r["eps_prior"]) / abs(r["eps_prior"]) * 100 + 0.0, 1)


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenue +$50M and quarter EPS +$0.01", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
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
    if not inside(g):
        continue
    if g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} EPS range of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: (f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]]),
                                   f["guides"][i].pop("eps_growth", None))))
    if g.get("rev_guide_pct") is not None:
        cs.append((f"FY{g['fy']} revenue growth guide of {g['published']} ({g['doc']}), +5 points", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_pct=[x + 5 for x in f["guides"][i]["rev_guide_pct"]])))
    if g.get("rev_guide_usd_b") is not None:                     # (SBUX 2018-2021) a dollar revenue range: +$1 billion
        cs.append((f"FY{g['fy']} revenue guide in dollars of {g['published']} ({g['doc']}), +$1B", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[x + 1.0 for x in f["guides"][i]["rev_guide_usd_b"]])))
    if g.get("q_rev_growth") is not None:
        cs.append((f"{g['quarter']} revenue guide of {g['published']} ({g['doc']}), +5 points", g["published"],
                   lambda f, i=i: f["guides"][i].update(q_rev_growth=[x + 5 for x in f["guides"][i]["q_rev_growth"]])))
    for mk in ("op_margin_guide_pct", "op_margin_step_bp"):       # (SBUX 2010-2013) the guided margin step: +1 point or +100bp
        if g.get(mk) is not None:
            cs.append((f"FY{g['fy']} operating margin guide of {g['published']} ({g['doc']}), +{1 if mk.endswith('pct') else 100}", g["published"],
                       lambda f, i=i, mk=mk: f["guides"][i].update({mk: [x + (1 if mk.endswith("pct") else 100) for x in f["guides"][i][mk]]})))
    if g.get("withdrawn"):
        cs.append((f"FY{g['fy']} withdrawal of {g['published']} ({g['doc']}), undone", g["published"],
                   lambda f, i=i: f["guides"][i].pop("withdrawn")))
for i, dv in enumerate(facts0.get("dividends", [])):              # (SBUX 2010-2013) each dividend rate +$0.05 a quarter
    if inside(dv):
        cs.append((f"dividend of {dv['published']}, +$0.05 a quarter", dv["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=round(f["dividends"][i]["quarterly"] + 0.05, 2),
                                                           annual=round((f["dividends"][i]["quarterly"] + 0.05) * 4, 2))))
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
print(f"SBUX {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
