#!/usr/bin/env python3
"""Controls for the ISRG series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/isrg/controls_isrg.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_isrg.py's check that every print matches its raw figures
refuses; here each print's revenue is raised 10% with every derived field re-derived, a Q4 print's full-year revenue and EPS are
raised, each vintage's last-year EPS and revenue are raised, each guide's revenue growth (and each next-quarter estimate) is raised by
5 points, each procedure growth estimate by 5 points, each Q4 print's restatement of an earlier year by 0.01, and each repurchase
program's text is replaced (from ISRG 2018-2021 also each withdrawal's text; from ISRG 2022-2026 each cost outlook, deal and GLP1
acknowledgement text).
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
import build_isrg as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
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
    for k in ("rev_m", "ia_m", "sys_m"):
        r[k] = round(r[k] * 1.1, 6)
    mg = lambda x, y: round(x / y * 100, 2)
    gr = lambda x, y: round((x / y - 1) * 100 + 0.0, 1)
    g, g0 = mg(r["gp_m"], r["rev_m"]), mg(r["gp_prior_m"], r["rev_prior_m"])
    m, m0 = mg(r["oi_m"], r["rev_m"]), mg(r["oi_prior_m"], r["rev_prior_m"])
    t, t0 = mg(r["pti_m"], r["rev_m"]), mg(r["pti_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=gr(r["rev_m"], r["rev_prior_m"]), ia_pct=gr(r["ia_m"], r["ia_prior_m"]),
             sys_pct=gr(r["sys_m"], r["sys_prior_m"]), gm=g, gm_bp=round((g - g0) * 100, 1), opm=m, opm_bp=round((m - m0) * 100, 1),
             ptm=t, ptm_bp=round((t - t0) * 100, 1))


def bump_fy(x):
    x["revenue_usd_b"] += 0.5
    x["eps_normalized"] += 0.01


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenue +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} full-year actuals, EPS +0.01 and revenue +0.5", p["published"],
                       lambda f, i=i: bump_fy(f["prints"][i]["fy_actual"])))
            for y0 in p["fy_actual"].get("restates", {}):    # (ISRG 2014-2017) an earlier year the release prints anew
                cs.append((f"{p['quarter']} restatement of FY{y0}, +0.01", p["published"],
                           lambda f, i=i, y0=y0: f["prints"][i]["fy_actual"]["restates"].update(
                               {y0: f["prints"][i]["fy_actual"]["restates"][y0] + 0.01})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if "rev_growth" in g:
        cs.append((f"FY{g['fy']} rev_growth of {g['published']} ({g['doc']}), +5", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_growth=[x + 5 for x in f["guides"][i]["rev_growth"]])))
    if "procedure_growth" in g:                           # (ISRG 2014-2017) display only
        cs.append((f"FY{g['fy']} procedure_growth of {g['published']} ({g['doc']}), +5", g["published"],
                   lambda f, i=i: f["guides"][i].update(procedure_growth=[x + 5 for x in f["guides"][i]["procedure_growth"]])))
    if "cost_outlook" in g:                               # (ISRG 2022-2026) display only
        cs.append((f"FY{g['fy']} cost_outlook of {g['published']} ({g['doc']}), text replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(cost_outlook=["CONTROL"])))
    if "withdrawn" in g:                                  # (ISRG 2018-2021) display only
        cs.append((f"FY{g['fy']} withdrawal of {g['published']} ({g['doc']}), text replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(withdrawn="CONTROL")))
    for j, qg in enumerate(g.get("q_rev_guide", [])):
        cs.append((f"{qg['quarter']} q_rev_guide of {g['published']} ({g['doc']}), +5", g["published"],
                   lambda f, i=i, j=j: f["guides"][i]["q_rev_guide"][j].update(pct=[x + 5 for x in f["guides"][i]["q_rev_guide"][j]["pct"]])))
for i, b in enumerate(facts0.get("buyback_programs", [])):
    if inside(b):
        cs.append((f"repurchase program of {b['published']}, text replaced", b["published"],
                   lambda f, i=i: f["buyback_programs"][i].update(text="CONTROL")))
for i, x in enumerate(facts0.get("deals", [])):           # (ISRG 2022-2026) text only
    if inside(x):
        cs.append((f"{x['status']} deal of {x['published']}, text replaced", x["published"],
                   lambda f, i=i: f["deals"][i].update(text="CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):        # (ISRG 2022-2026) the GLP1 acknowledgement, text only
    if inside(v) and "glp1_acknowledged" in v:
        cs.append((f"{v['fy_label']} vintage's GLP1 acknowledgement, quote replaced", v["published"],
                   lambda f, i=i: f["history_vintages"][i]["glp1_acknowledged"].update(risk_quote="CONTROL")))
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
print(f"ISRG {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
