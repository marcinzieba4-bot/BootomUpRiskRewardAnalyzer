#!/usr/bin/env python3
"""Controls for the TT series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/tt/controls_tt.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-01-01] [--to 2009-12-31]
    python3 retro/generators/tt/controls_tt.py --start 2010-01-01 --end 2013-12-31 --from 2010-01-01 --to 2013-12-31
    python3 retro/generators/tt/controls_tt.py --start 2014-01-01 --end 2017-12-31 --from 2014-01-01 --to 2017-12-31
    python3 retro/generators/tt/controls_tt.py --start 2018-01-01 --end 2021-12-31 --from 2018-01-01 --to 2021-12-31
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
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_tt as B  # noqa: E402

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
    add = round(r["rev_m"] * 0.1, 1)
    k = "clim" if p["clim_pct"] is not None else "ind"      # from the Q4 2009 release on Climate Control is not reported
    r["rev_m"] += add
    p.update({"sales_b": round(r["rev_m"] / 1000, 4), "sales_pct": B.pct(r["rev_prior_m"], r["rev_m"])})
    if p[f"{k}_pct"] is not None:                          # from the Q1 2020 release on Industrial is not reported either
        r[f"{k}_m"] += add
        p[f"{k}_pct"] = B.pct(r[f"{k}_prior_m"], r[f"{k}_m"])


def bump_restated(p):
    p["restates"][max(p["restates"])]["eps_normalized"] += 0.1


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["eps_detail"][y]["printed"] = v["eps_normalized"][y] * v["eps_detail"][y]["divided_by"]
    v["revenue_usd_b"][y] += 0.5


bump_eps = lambda g: g.update(eps_guide=[x + 0.1 for x in g["eps_guide"]])


def bump_growth(g):
    if g["q_guide"]:
        g["q_guide"]["growth"] = [x + 3 for x in g["q_guide"]["growth"]]
    if g["fy_growth"]:
        g["fy_growth"] = [x + 3 for x in g["fy_growth"]]


def bump_margin(g):
    for k in ("op_margin_step_bp", "op_margin_guide"):
        if g[k]:
            g[k] = [x + 1 for x in g[k]]


KINDS = {"print": ("prints", lambda x: True, lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "margin": ("prints", lambda x: True, lambda x: f"{x['quarter']} print, operating margin +1 point", lambda x: x.update(op_margin=x["op_margin"] + 1, op_margin_bp=round(x["op_margin_bp"] + 100, 1))),
         "fy": ("prints", lambda x: "fy_actual" in x, lambda x: f"{x['quarter']} full-year EPS +0.10", lambda x: x["fy_actual"].update(eps_normalized=x["fy_actual"]["eps_normalized"] + 0.1)),
         "restated": ("prints", lambda x: "restates" in x, lambda x: f"{x['quarter']} print, the restated year's EPS +0.10", bump_restated),
         "vintage": ("history_vintages", lambda x: True, lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "eps": ("guides", lambda x: x["eps_guide"], lambda x: f"EPS guide +0.10, {x['doc']}", bump_eps),
         "growth": ("guides", lambda x: x["q_guide"] or x["fy_growth"], lambda x: f"revenue guide +3 points, {x['doc']}", bump_growth),
         "gmargin": ("guides", lambda x: x["op_margin_step_bp"] or x["op_margin_guide"], lambda x: f"margin guide up, {x['doc'][:40]}", bump_margin),
         "withdrawn": ("guides", lambda x: x.get("withdrawn"), lambda x: f"withdrawal taken out, {x['doc']}", lambda x: x.pop("withdrawn")),
         "distribution": ("distributions", lambda x: True, lambda x: f"the note of the distribution of {x['effective']}", lambda x: x.update(source="IR1")),
         "dividend": ("dividends", lambda x: True, lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.99)),
         "excluded": ("history_vintages", lambda x: x.get("eps_excluded"), lambda x: f"{x['fy_label']} vintage, the year left out", lambda x: x.update(eps_excluded={y: "CTRL" for y in ("2004", *x["eps_excluded"])})),
         "groups": ("history_vintages", lambda x: True, lambda x: f"{x['fy_label']} vintage of {x['published']}, a segment's revenue", lambda x: x["groups"][0].__setitem__(1, 9.99)),
         "read": ("history_vintages", lambda x: x.get("theme_reads"), lambda x: f"{x['fy_label']} vintage of {x['published']}, the theme reading", lambda x: x.update(theme_reads={k: "CTRL" for k in x["theme_reads"]})),
         "kind": ("history_vintages", lambda x: x.get("kind"), lambda x: f"{x['fy_label']} vintage of {x['published']}, the kind", lambda x: x.update(kind="CTRL")),
         "name": ("company_names", lambda x: True, lambda x: f"name {x['company']}", lambda x: x.update(company="CTRL"))}
CS = [(k, i) for k, (key, ok, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and ok(x)]


def control(c):
    key, _, name, fn = KINDS[c[0]]
    f = copy.deepcopy(facts0)
    fn(f[key][c[1]])
    return name(facts0[key][c[1]]), facts0[key][c[1]]["published"], build_all(f)


if __name__ == "__main__":
    base = build_all(facts0)
    bad = inert = 0
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        for name, published, res in pool.imap(control, CS):
            ch = [d for d in dates if res[d] != base[d]]
            early = [d for d in ch if d < published]
            bad += bool(early)
            inert += not ch
            print(f"{name:<72} {published}  changed {len(ch):>3}  {ch[0] + ' .. ' + ch[-1] if ch else 'inert'}{'  EARLIER DATES CHANGED: ' + str(early[:3]) if early else ''}")
    print(f"{len(CS)} controls: {bad} change an earlier date, {inert} inert")
    sys.exit(bool(bad))
