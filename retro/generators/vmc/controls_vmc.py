#!/usr/bin/env python3
"""Controls for the VMC series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/vmc/controls_vmc.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/vmc/controls_vmc.py --from 2009-12-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31   # VMC 2010-2013
    python3 retro/generators/vmc/controls_vmc.py --from 2013-12-01 --to 2017-12-31 --start 2014-01-01 --end 2017-12-31   # VMC 2014-2017
    python3 retro/generators/vmc/controls_vmc.py --from 2021-12-01 --to 2026-11-27 --start 2022-01-01 --end 2026-11-27   # VMC 2022-2026

The generic retro/tools/controls.py alters a print's eps_q alone, which build_vmc.py's check that every print matches its raw
figures refuses; here each print's net sales are raised 10% with every derived field re-derived (and a Q4 print's full-year EPS
+0.01), each vintage's last-year EPS and revenue are raised, each EPS range raised by $0.10 (its quotation's figures with it), each
withdrawal moved out of the sheet, each set of words with no number removed (VMC 2010-2013), each net earnings guide raised by $10M
(its quotation's figure with it; VMC 2014-2017), and each dividend set to $0.99 a quarter.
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
import build_vmc as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
engine2 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out, engine2)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    if "fy_actual" in p:
        p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] + 0.01, 4)
    r = p["raw"]
    r["ns_m"] = round(r["ns_m"] * 1.1, 6)
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(sales_b=round(r["ns_m"] / 1000, 4), sales_pct=g(r["ns_prior_m"], r["ns_m"]), gm=mg(r["gp_m"], r["ns_m"]),
             gm_bp=round((mg(r["gp_m"], r["ns_m"]) - mg(r["gp_prior_m"], r["ns_prior_m"])) * 100, 1), ptm=mg(r["pti_m"], r["ns_m"]),
             ptm_bp=round((mg(r["pti_m"], r["ns_m"]) - mg(r["pti_prior_m"], r["ns_prior_m"])) * 100, 1))


def bump_guide(g):
    new = [round(x + 0.10, 4) for x in g["eps_guide"]]
    q = g["quote"]
    for x, y in sorted(zip(g["eps_guide"], new), reverse=True):
        q = q.replace(f"${x:.2f}", f"${y:.2f}")
    g["eps_guide"], g["quote"] = new, q


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["eps_guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: bump_guide(f["eps_guides"][i])))
for i, w in enumerate(facts0["withdrawals"]):
    if inside(w):
        cs.append((f"FY{w['fy']} withdrawal of {w['published']} ({w['doc']}) removed", w["published"],
                   lambda f, i=i: f["withdrawals"].pop(i)))
for i, r in enumerate(facts0["restatements"]):
    if inside(r):
        cs.append((f"restatement of {r['published']}, its EPS +0.01", r["published"],
                   lambda f, i=i: f["restatements"][i]["eps"].update({y: e + 0.01 for y, e in f["restatements"][i]["eps"].items()})))
for i, w in enumerate(facts0["guide_words"]):    # (VMC 2010-2013) words with no number, shown in the EPS label and guide line
    if inside(w):
        cs.append((f"FY{w['fy']} words of {w['published']} removed", w["published"], lambda f, i=i: f["guide_words"].pop(i)))
for i, g in enumerate(facts0.get("ni_guides", [])):    # (VMC 2014-2017) net earnings at the Projected EBITDA midpoint
    if inside(g):
        def bump_ni(f, i=i):
            g_ = f["ni_guides"][i]
            new = g_["ni_m"] + 10
            # (VMC 2022-2026) the reconciliations print '845.0' or '1,130' from the Q4 2021 release
            for a_, b_ in ((f"{g_['ni_m']:g}", f"{new:g}"), (f"{g_['ni_m']:.1f}", f"{new:.1f}"), (f"{g_['ni_m']:,.0f}", f"{new:,.0f}")):
                g_["quote"] = g_["quote"].replace(f"| {a_}'", f"| {b_}'")
            g_["ni_m"] = new
        cs.append((f"FY{g['fy']} net earnings guide of {g['published']} ({g['doc']}), +$10M", g["published"], bump_ni))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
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
print(f"VMC {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
