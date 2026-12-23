#!/usr/bin/env python3
"""Controls for the LIN series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/lin/controls_lin.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/lin/controls_lin.py --from 2010-01-01 --to 2013-12-31 --start 2010-01-04 --end 2013-12-31
    python3 retro/generators/lin/controls_lin.py --from 2014-01-01 --to 2017-12-31 --start 2014-01-01 --end 2017-12-31
    python3 retro/generators/lin/controls_lin.py --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31
    python3 retro/generators/lin/controls_lin.py --from 2022-01-01 --to 2026-12-18 --start 2022-01-01 --end 2026-12-18

The generic retro/tools/controls.py alters a print's eps_q alone, which build_lin.py's check that every print matches its raw
figures refuses; here each print's net sales are raised 10% with every derived field re-derived, each vintage's last-year EPS and
revenue are raised, each guide's EPS range is raised by $0.10, its
sales growth range by 5 points, its sales range in dollars by $0.5 billion and its next-quarter EPS range (display only) by $0.10,
and each dividend declared in its own filing by $0.10 a quarter; each pending-deal text is replaced. From 2018 also: the
display-only adjusted EPS ranges, the texts of an excluded year and of a completed deal, and the change of name and symbol.
"""
import argparse
import contextlib
import copy
import functools
import io
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_lin as B  # noqa: E402

B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)                    # read once: the builders never change them
B.retro_tool.load_taxonomy = functools.lru_cache(None)(B.retro_tool.load_taxonomy)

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
    out = tempfile.mkdtemp(dir=tmp)
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def one(k):
    """Control k (None: the unchanged facts): the models it gives, or the dates it changes."""
    if k is None:
        return build_all(facts0)
    f = copy.deepcopy(facts0)
    cs[k][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != base[d]]


def bump_print(p):
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] * 1.1, 6)
    m, none = round(r["oi_m"] / r["rev_m"] * 100, 2), r["rev_prior_m"] is None       # no year-ago quarter on the same basis (Q4 2018)
    m0 = None if none else round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=None if none else round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1),
             op_margin=m, lc_pct=B.lc_of(r), op_margin_bp=None if none else round((m - m0) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its dividend +$0.40", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(dividend_annual=f["history_vintages"][i]["dividend_annual"] + 0.4)))
for i, p in enumerate(facts0["prints"]):
    if inside(p) and "fy_actual" in p:
        cs.append((f"{p['quarter']} print, its full-year EPS +0.01", p["published"],
                   lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    for fld, step in (("eps_guide", 0.10), ("rev_guide_pct", 5), ("rev_guide_usd_b", 0.5), ("adj_eps_guide", 0.10)):
        if fld in g:
            cs.append((f"FY{g['fy']} {fld} of {g['published']} ({g['doc']}), +{step:g}", g["published"],
                       lambda f, i=i, fld=fld, step=step: f["guides"][i].update({fld: [x + step for x in f["guides"][i][fld]]})))
    if "q_eps_guide" in g:
        cs.append((f"{g['q_eps_guide']['quarter']} EPS guide of {g['published']} ({g['doc']}), +0.1", g["published"],
                   lambda f, i=i: f["guides"][i]["q_eps_guide"].update(range=[x + 0.1 for x in f["guides"][i]["q_eps_guide"]["range"]])))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend declared {d['published']}, +$0.10 a quarter", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.1)))
for i, d in enumerate(facts0.get("pending_deals", [])):
    if inside(d):
        cs.append((f"pending-deal text of {d['published']}, changed", d["published"],
                   lambda f, i=i: f["pending_deals"][i].update(note="CHANGED")))
for i, d in enumerate(facts0.get("completed_deals", [])):
    if inside(d):
        cs.append((f"completed-deal text of {d['published']}, changed", d["published"],
                   lambda f, i=i: f["completed_deals"][i].update(note="CHANGED")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and "eps_excluded" in v:
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its excluded year's text changed", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(eps_excluded={y: "CHANGED" for y in facts0["history_vintages"][i]["eps_excluded"]})))
for i, x in enumerate(facts0["listings"]):
    if inside(x):
        cs.append((f"listing of {x['published']}, its symbol changed", x["published"], lambda f, i=i: f["listings"][i].update(symbol="CHANGED")))
for i, x in enumerate(facts0["company_names"]):
    if inside(x):
        cs.append((f"company name of {x['published']}, its source changed", x["published"],
                   lambda f, i=i: f["company_names"][i].update(source=f["prints"][0]["source"])))
try:
    base = one(None)
    bad = live = 0
    with multiprocessing.get_context("fork").Pool(min(4, os.cpu_count() or 1)) as pool:      # forked after `base`: the children read it
        changes = pool.map(one, range(len(cs)), chunksize=1)
    for (name, pub, _), ch in zip(cs, changes):
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}",
              flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"LIN {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
