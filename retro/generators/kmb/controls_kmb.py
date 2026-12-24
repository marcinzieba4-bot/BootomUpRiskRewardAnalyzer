#!/usr/bin/env python3
"""Controls for the KMB series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
changes (a fact that changes nothing is 'inert').

    python3 retro/generators/kmb/controls_kmb.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    (2010-2013: --from 2010-01-01 --to 2013-12-31 --start 2010-01-04 --end 2013-12-31;
     2014-2017: --from 2014-01-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31;
     2018-2021: --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31;
     2022-2026: --from 2022-01-01 --to 2026-12-31 --start 2022-01-03 --end 2026-12-18 --part K/N, N runs side by side)

Each print's net sales are raised 10% with every derived field re-derived (a Q4 print's full-year EPS +$0.01 as well), each vintage's
last-year EPS and net sales are raised, each guide's numbers moved (EPS +$0.10, a sales range +1 point; words and a withdrawal: their text), and each
dividend set to $0.99 a quarter; each statement of the spin-off and of the other deals its text, each listing its note, each theme reading its text. The controls run in four processes (--jobs).
A growth-stated EPS range moves by 2 points; the full-year EPS it is applied to (FY2022's) is left alone and the vintage's first year moves instead.
"""
import argparse
import contextlib
import copy
import functools
import io
import json
import multiprocessing as mp
import os
import pickle
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_kmb as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="1/1", help="K/N: every Nth control from the Kth")
ap.add_argument("--jobs", type=int, default=4)
a = ap.parse_args()
for fn in ("chart", "load_taxonomy"):      # both only read files that no control changes: read them once
    setattr(B.retro_tool, fn, functools.lru_cache(maxsize=None)(getattr(B.retro_tool, fn)))
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
B.copy = types.SimpleNamespace(deepcopy=lambda x: pickle.loads(pickle.dumps(x)))      # the same copy of plain data, faster
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
first_day = B.minus_years(dates[0], 11)      # the ten-year window and more; checked below against the models on disk
raw, spx = ({d: v for d, v in x.items() if d > first_day} for x in (raw, spx))


def build_all(f):
    with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
        return {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}


BASES = {g["fy"] - 1 for g in facts0["guides"] if "eps_growth" in g}      # the years a growth-stated EPS range is applied to


def bump_print(p):
    if "fy_actual" in p and p["fy"] not in BASES:
        p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] + 0.01, 4)
    r = p["raw"]
    r["sales_m"] = round(r["sales_m"] * 1.1, 6)
    mg = lambda x, s: round(x / s * 100 + 0.0, 2)
    sp = round((r["sales_m"] / r["sales_prior_m"] - 1) * 100 + 0.0, 1)
    r["table_total"] = sp
    gm, opm = mg(r["gross_m"], r["sales_m"]), mg(r["op_m"], r["sales_m"])
    p.update(sales_b=round(r["sales_m"] / 1000, 4), sales_pct=sp, org_pct=round(sp - r["currency"] - r.get("acq_exit", 0.0) + 0.0, 1), gm=gm,
             gm_bp=round((gm - mg(r["gross_prior_m"], r["sales_prior_m"])) * 100, 1), opm=opm,
             opm_bp=round((opm - mg(r["op_prior_m"], r["sales_prior_m"])) * 100, 1))


def bump_vintage(v):
    y = max(v["eps_normalized"])
    e = min(v["eps_normalized"]) if int(y) in BASES else y
    v["eps_normalized"][e] = round(v["eps_normalized"][e] + 0.01, 4)
    v["revenue_usd_b"][y] = round(v["revenue_usd_b"][y] + 0.5, 4)


def bump_reads(v):
    """A vintage's readings of the themes live from 2015: text on the dates each is live."""
    for k in v.get("theme_reads", {}):
        v["theme_reads"][k] += " (control)"


def bump_guide(g):
    if "eps_growth" in g:
        g["eps_growth"] = [x + 2 for x in g["eps_growth"]]
        g["eps_guide"] = [round(g["growth_base"] * (1 + x / 100), 4) for x in g["eps_growth"]]
    elif g["kind"] == "fy_margin":
        g["margin_step_bp"] = [x + 50 for x in g["margin_step_bp"]]
    elif g["kind"] == "eps":
        g["eps_guide"] = [round(x + 0.10, 4) for x in g["eps_guide"]]
    elif g["kind"] in ("fy_org", "fy_sales"):
        k = "org_pct" if g["kind"] == "fy_org" else "sales_pct"
        g[k] = [x + 1 for x in g[k]]
    else:
        g["quote"] += " (control)"


LISTS = [("prints", bump_print, lambda x: f"{x['quarter']} print, net sales +10%"),
         ("history_vintages", bump_vintage, lambda x: f"{x['fy_label']} vintage, last year's EPS +0.01 and net sales +0.5"),
         ("guides", bump_guide, lambda x: f"FY{x['fy']} {x['kind']} guide ({x['doc']})"),
         ("dividends", lambda x: x.update(quarterly=0.99), lambda x: "dividend, $0.99 a quarter"),
         ("spin_off_updates", lambda x: x.update(text=x["text"] + " (control)"), lambda x: f"spin-off statement ({x['doc']})"),
         ("deal_updates", lambda x: x.update(text=x["text"] + " (control)"), lambda x: f"{x['deal']} statement ({x['doc']})"),
         ("listings", lambda x: x.update(note=x["note"] + " (control)"), lambda x: f"listing ({x['exchange']}, effective {x['effective']})")]
CS = [(k, i, name(x), x["published"]) for k, _, name in LISTS for i, x in enumerate(facts0.get(k, [])) if a.frm <= x["published"] <= a.to]
BUMP = {k: fn for k, fn, _ in LISTS}
CS += [("reads", i, f"{v['fy_label']} vintage, theme readings", v["published"]) for i, v in enumerate(facts0["history_vintages"])
       if a.frm <= v["published"] <= a.to and "theme_reads" in v]

_k, _n = map(int, a.part.split("/"))
CS = CS[_k - 1::_n]


def one(c):
    f = copy.deepcopy(facts0)
    if c[0] == "reads":
        bump_reads(f["history_vintages"][c[1]])
    else:
        BUMP[c[0]](f[c[0]][c[1]])
    r = build_all(f)
    return [d for d in dates if r[d] != BASE[d]]


BASE = build_all(facts0)
for d in dates:
    with open(os.path.join(B.OUT, d, "model.py"), encoding="utf-8") as fh:
        assert fh.read() == BASE[d], (d, "the unaltered build differs from the model on disk")
with mp.get_context("fork").Pool(a.jobs) as pool:
    res = pool.map(one, CS, chunksize=1)
bad = live = miss = 0
for (k, i, name, pub), ch in zip(CS, res):
    early = [d for d in ch if d < pub]
    first = min((d for d in dates if d >= pub), default=None)
    bad += bool(early)
    live += bool(ch)
    miss += bool(ch) and first not in ch
    print(f"{name} (published {pub}): {len(ch)} dates change, {ch[0] if ch else '-'} to {ch[-1] if ch else '-'}; before publication "
          f"{len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}")
print(f"KMB {len(dates)} dates, {len(CS)} controls: {live} change dates on or after their publication ({miss} of them not from the first "
      f"weekly date), {len(CS) - live} inert, {bad} change an earlier date")
sys.exit(1 if bad else 0)
