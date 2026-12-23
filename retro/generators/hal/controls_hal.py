#!/usr/bin/env python3
"""Controls for the HAL series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/hal/controls_hal.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-01-01] [--to 2009-12-31]
    python3 retro/generators/hal/controls_hal.py --start 2010-01-04 --end 2013-12-31 --from 2009-10-01 --to 2013-12-31      # the 2010-2013 range
    python3 retro/generators/hal/controls_hal.py --start 2014-01-06 --end 2017-12-31 --from 2013-10-01 --to 2017-12-31      # the 2014-2017 range
    python3 retro/generators/hal/controls_hal.py --start 2018-01-01 --end 2021-12-31 --from 2017-10-01 --to 2021-12-31      # the 2018-2021 range
    python3 retro/generators/hal/controls_hal.py --start 2022-01-03 --end 2026-12-18 --from 2021-10-01 --to 2026-12-18      # the 2022-2026 range

A print's control raises total and North America revenue by a tenth of the total (the rates re-derived, as the builder checks them), its text control
changes the sentence on markets; full-year actuals raise EPS $0.10; each restatement raises its last year's revenue; each vintage's last-year EPS and
revenue are raised; the dividend becomes $9.99. Four processes, under a minute.
"""
import argparse
import contextlib
import copy
import io
import json
import math
import os
import shutil
import sys
import tempfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_hal as B  # noqa: E402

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
    r["na_m"] += add
    r["rev_m"] += add
    m = lambda x, y: x / y * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=B.pct(r["rev_prior_m"], r["rev_m"]), na_pct=B.pct(r["na_prior_m"], r["na_m"]),
             intl_pct=B.pct(r["rev_prior_m"] - r["na_prior_m"], r["rev_m"] - r["na_m"]))
    for k in ("seg", "op"):
        a_, b_ = m(r[k + "_adj_m"], r["rev_m"]), m(r.get(k + "_prior_adj_m", r[k + "_prior_m"]), r["rev_prior_m"])
        p.update({k + "_margin": round(a_, 2), k + "_margin_bp": round((a_ - b_) * 100 + 0.0, 1)})


def bump_restated(p):
    y = max(p["restates"])
    k = "revenue_usd_b" if "revenue_usd_b" in p["restates"][y] else "eps_normalized"      # the Q4 2013 release restates 2012's EPS alone
    p["restates"][y][k] += 0.5


def bump_fy(p):
    """Full-year EPS up; a year excluded as a loss (2016) comes back at $0.50."""
    a_ = p["fy_actual"]
    if a_["eps_normalized"] is None:
        a_.update(eps_normalized=0.5)
        del a_["excluded_note"]
    else:
        a_["eps_normalized"] += 0.1


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["eps_detail"][y]["printed"] = v["eps_normalized"][y] * v["eps_detail"][y]["divided_by"]
    v["revenue_usd_b"][y] += 0.5


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, sentence on markets", lambda x: x.update(outlook="CTRL")),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "restated": ("prints", lambda x: f"{x['quarter']} print, a restated year's figure up", bump_restated),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.99)),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", bump_fy),
         "note": ("notes", lambda x: f"note of {x['published']} ({x['topic']})", lambda x: x.update(quote="CTRL"))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x) and (k != "restated" or "restates" in x)]


def control(c):
    key, name, fn = KINDS[c[0]]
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
            print(f"{name:<52} {published}  changed {len(ch):>3}  {ch[0] + ' .. ' + ch[-1] if ch else 'inert'}{'  EARLIER DATES CHANGED: ' + str(early[:3]) if early else ''}")
    print(f"{len(CS)} controls: {bad} change an earlier date, {inert} inert")
    sys.exit(bool(bad))
