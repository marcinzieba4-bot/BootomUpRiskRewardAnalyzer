#!/usr/bin/env python3
"""Controls for the PH series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it changes (a
fact that changes nothing is 'inert').

    python3 retro/generators/ph/controls_ph.py [--from 2007-08-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31] [--jobs 4]

Each print's net sales are raised 10% with every derived field re-derived, and its orders note is changed; each Q4 print's full-year EPS is raised
by $0.01; each vintage's last-year EPS and net sales are raised; each guide's EPS range is raised by $0.10 and, apart, a segment range is changed
(text only); a guide's withdrawal is undone; a year restated by a later release and a stated total sales range are raised; each dividend is set to $0.99 a quarter.
"""
import argparse
import contextlib
import functools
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
import build_ph as B  # noqa: E402

B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)      # the same price file for every build of this process

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-08-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--part", default="1/1", help="k/n: every nth control from the kth, to split a run")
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
    p["raw"]["rev_m"] = round(p["raw"]["rev_m"] * 1.1, 3)
    p.update(B.derive(p["raw"]))


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] += 0.01
    v["revenue_usd_b"][y] += 0.5


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, net sales +10%", bump_print),
         "orders": ("prints", lambda x: f"{x['quarter']} print, orders text", lambda x: x.update(seg_note="CTRL")),
         "fy": ("prints", lambda x: f"{x['quarter']} print, full-year EPS +0.01", lambda x: x["fy_actual"].update(eps_normalized=x["fy_actual"]["eps_normalized"] + 0.01)),
         "restated": ("prints", lambda x: f"{x['quarter']} print, the earlier year it restates +0.01",
                      lambda x: x["fy_actual"].update(eps_restated={k: v + 0.01 for k, v in x["fy_actual"]["eps_restated"].items()})),
         "total": ("guides", lambda x: f"FY{x['fy']} total sales range ({x['doc']}), +1 point", lambda x: x.update(total_sales_guide=[v + 1 for v in x["total_sales_guide"]])),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS +0.01 and net sales +$0.5B", bump_vintage),
         "guide": ("guides", lambda x: f"FY{x['fy']} EPS range ({x['doc']}), +$0.10", lambda x: x.update(eps_guide=[e + 0.10 for e in x["eps_guide"]])),
         "withdrawal": ("guides", lambda x: f"FY{x['fy']} guide withdrawn ({x['doc']}), the withdrawal's words changed", lambda x: x.update(quote="CTRL.")),
         "segment": ("guides", lambda x: f"FY{x['fy']} segment sales range ({x['doc']})", lambda x: x["seg_sales_guide"].update(na=[77.0, 78.0])),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}, $0.99 a quarter", lambda x: x.update(quarterly=0.99))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0[key]) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x)
      and (k != "restated" or "eps_restated" in x.get("fy_actual", {})) and (k != "total" or "total_sales_guide" in x)
      and (k != "guide" or "eps_guide" in x) and (k != "segment" or "seg_sales_guide" in x) and (k != "withdrawal" or x.get("withdrawn"))]
_k, _n = map(int, a.part.split("/"))
CS = CS[_k - 1::_n]
BASE = {}


def init():
    BASE.update(build_all(facts0))


def control(c):
    key, name, fn = KINDS[c[0]]
    f = copy.deepcopy(facts0)
    x = f[key][c[1]]
    label, pub = name(x), x["published"]
    fn(x)
    r = build_all(f)
    ch = [d for d in dates if r[d] != BASE[d]]
    first = min((d for d in dates if d >= pub), default=None)
    early = [d for d in ch if d < pub]
    return (f"{label} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; before publication "
            f"{len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}"), bool(ch), bool(early)


if __name__ == "__main__":
    with Pool(a.jobs, initializer=init) as pool:
        res = pool.map(control, CS, chunksize=1)
    for line, _, _ in res:
        print(line)
    live, bad = sum(r[1] for r in res), sum(r[2] for r in res)
    print(f"PH {len(dates)} dates, {len(CS)} controls: {live} change dates on or after their publication, {len(CS) - live} inert, {bad} change an earlier date")
    sys.exit(1 if bad else 0)
