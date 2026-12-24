#!/usr/bin/env python3
"""Controls for the BA series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/ba/controls_ba.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-01-01] [--to 2009-12-31]
    python3 retro/generators/ba/controls_ba.py --start 2010-01-04 --end 2013-12-31 --from 2010-01-01 --to 2013-12-31
    python3 retro/generators/ba/controls_ba.py --start 2014-01-06 --end 2017-12-31 --from 2014-01-01 --to 2017-12-31
    python3 retro/generators/ba/controls_ba.py --start 2018-01-01 --end 2021-12-31 --from 2018-01-01 --to 2021-12-31
    python3 retro/generators/ba/controls_ba.py --start 2022-01-03 --end 2026-12-18 --from 2022-01-01 --to 2026-12-31

A print's control raises revenues by a tenth and contractual backlog by a tenth (the rates re-derived, as the builder checks them), its text control
changes the capital-return sentence; full-year actuals raise EPS $0.10; the restatement raises its year's EPS; each vintage's last-year EPS and revenue
are raised; each guide's ranges or words change; each dividend becomes $9.99. Four processes: a minute or two.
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
import build_ba as B  # noqa: E402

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
    r["rev_m"], r["backlog_b"] = round(r["rev_m"] * 1.1, 1), round(r["backlog_b"] * 1.1, 1)
    pct = lambda a, b: round((b / a - 1) * 100, 1)
    m, m0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=pct(r["rev_prior_m"], r["rev_m"]), backlog_pct=pct(r["backlog_prior_b"], r["backlog_b"]),
             op_margin=round(m, 2), op_margin_bp=round((m - m0) * 100, 1))


def bump_restated(p):
    for r in p["restates"].values():
        r["eps"] = round(r["eps"] + 0.1, 2)


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = v["eps_detail"][y]["figure"] = round(v["eps_normalized"][y] + 0.1, 4)
    v["revenue_usd_b"][y] += 0.5


def bump_guide(x):
    if "eps_guide" in x:
        x["eps_guide"] = [round(v + 0.1, 2) for v in x["eps_guide"]]
        x["rev_guide_usd_b"] = [v + 1 for v in x["rev_guide_usd_b"]]
    else:
        x["note"] = "CTRL"


def bump_actual(p):
    a = p["fy_actual"]
    if a["eps_normalized"] is None:            # an excluded year: its text, and the revenue that stays
        a["normalization_note"], a["revenue_usd_b"] = "CTRL", a["revenue_usd_b"] + 0.5
    else:
        a["eps_normalized"] = round(a["eps_normalized"] + 0.1, 2)


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenues and backlog +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, capital-return sentence", lambda x: x.update(cash_return_text="CTRL")),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "restated": ("prints", lambda x: f"{x['quarter']} print, a restated year's EPS up", bump_restated),
         "guide": ("guides", lambda x: f"FY{x['fy']} guide or words, {x['doc']}", bump_guide),
         "dividend": ("dividends", lambda x: f"dividend of {x['published']}", lambda x: x.update(quarterly=9.99)),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", bump_actual)}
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
