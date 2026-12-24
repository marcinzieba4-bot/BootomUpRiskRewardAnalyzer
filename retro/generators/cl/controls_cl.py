#!/usr/bin/env python3
"""Controls for the CL series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/cl/controls_cl.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31] [--jobs 4]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_cl.py's check that every print matches its raw
figures refuses; here each print's net sales, volume and quarter EPS are raised with every derived field re-derived, each Q4 print's
full-year EPS and restated year, each vintage's last-year EPS and revenue are raised, and each guide's words and dividend are changed.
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
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_cl as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--jobs", type=int, default=4)
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])


def build_all(f):
    tmp = tempfile.mkdtemp()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, f, raw, spx, engine, tmp)
        return {d: open(os.path.join(tmp, d, "model.py"), encoding="utf-8").read() for d in dates}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def bump_print(p):
    """Net sales and the quarter's EPS +10%, volume +1 point, every derived field re-derived as check_print does."""
    r = p["raw"]
    r["rev_m"], r["ex_rev_m"], r["eps_q"] = round(r["rev_m"] * 1.1, 6), round(r["ex_rev_m"] * 1.1, 6), round(r["eps_q"] * 1.1, 6)
    r["volume_pct"], r["organic_stated"] = r["volume_pct"] + 1, None
    mg = lambda a_, b_: round(a_ / b_ * 100, 2)
    m, m0 = mg(r["ex_oi_m"], r["ex_rev_m"]), mg(r["ex_oi_prior_m"], r["ex_rev_prior_m"])
    g, g0 = mg(r["ex_rev_m"] - r["ex_cogs_m"], r["ex_rev_m"]), mg(r["ex_rev_prior_m"] - r["ex_cogs_prior_m"], r["ex_rev_prior_m"])
    pct = lambda a_, b: round((b / a_ - 1) * 100 + 0.0, 1)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct(r["rev_prior_m"], r["rev_m"]), volume_pct=r["volume_pct"],
             organic_pct=round(r["volume_pct"] + r["price_pct"], 1), op_margin=m, op_margin_bp=round((m - m0) * 100 + 0.0, 1), gross_margin=g,
             gross_margin_bp=round((g - g0) * 100 + 0.0, 1), eps_q=r["eps_q"], eps_pct=pct(r["eps_q_prior"], r["eps_q"]))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales and EPS +10%, volume +1 point", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if "fy_actual" in p:
            fa = lambda f, i=i: f["prints"][i]["fy_actual"]
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"], lambda f, fa=fa: fa(f).update(eps_normalized=fa(f)["eps_normalized"] + 0.01)))
            if "prior_eps" in p["fy_actual"]:
                cs.append((f"{p['quarter']} print, the restated year's EPS +0.01", p["published"],
                           lambda f, fa=fa: fa(f)["prior_eps"].update(eps=fa(f)["prior_eps"]["eps"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])

        def bump_vintage(f, i=i, y=y):
            w = f["history_vintages"][i]
            w["eps_normalized"][y] = round(w["eps_normalized"][y] + 0.01, 4)
            w["revenue_usd_b"][y] += 0.5
            for q in f["prints"]:                    # a Q4 print's restatement names the figure it replaces
                pe = q.get("fy_actual", {}).get("prior_eps")
                if pe and str(pe["fy"]) == y:
                    pe["was"] = w["eps_normalized"][y]
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"], bump_vintage))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        k = "eps_words" if "eps_words" in g else "gm_words"
        cs.append((f"FY{g['fy']} words of {g['published']} ({g['doc']})", g["published"], lambda f, i=i, k=k: f["guides"][i].update({k: "ALTERED"})))
for i, d_ in enumerate(facts0["dividends"]):
    if inside(d_):
        cs.append((f"dividend of {d_['published']} +$0.10 a quarter", d_["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.1)))


def one(k):
    """Control k (or the unchanged base for None): the dates whose model differs from the base."""
    f = copy.deepcopy(facts0)
    if k is None:
        return build_all(f)
    cs[k][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != BASE[d]]


def init(b):
    global BASE
    BASE = b


base = one(None)
bad = live = 0
with Pool(a.jobs, initializer=init, initargs=(base,)) as pool:
    for (name, pub, _), ch in zip(cs, pool.imap(one, range(len(cs)))):
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}", flush=True)
print(f"CL {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
