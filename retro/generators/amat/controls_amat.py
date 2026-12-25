#!/usr/bin/env python3
"""Controls for the AMAT series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/amat/controls_amat.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-06-01] [--to 2009-12-31]
    python3 retro/generators/amat/controls_amat.py --start 2009-10-01 --end 2013-12-31 --from 2010-01-01 --to 2013-12-31     # 2010-2013
    python3 retro/generators/amat/controls_amat.py --start 2013-10-01 --end 2017-12-31 --from 2014-01-01 --to 2017-12-31     # 2014-2017
    python3 retro/generators/amat/controls_amat.py --start 2017-10-01 --end 2021-12-31 --from 2018-01-01 --to 2021-12-31     # 2018-2021

A print's control raises its revenue by a tenth (the rates re-derived, as the builder checks them), its text control changes the sentence on sales;
full-year actuals raise EPS $0.10 (an excluded year comes back at $0.50), as does a year that a release restates; each vintage's last-year EPS and net sales are raised; a guide's figures or
words, each dividend rate and each note's text are changed. Four processes, under a minute for two years; --part splits a longer range.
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
import build_amat as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="1/1", help="1/3: every third control, for runs in parts")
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
    r["sales_k"] = round(r["sales_k"] * 1.1)
    pct = lambda x, y: (y / x - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    g = pct(r["sales_prior_k"], r["sales_k"])
    p.update(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(g))
    m = lambda x, y: x / y * 100
    gm, om = m(r["gross_profit_k"], r["sales_k"]), m(r["op_income_k"], r["sales_k"])
    ox = pct(r["rd_prior_k"] + r["sga_prior_k"], r["rd_k"] + r["sga_k"])
    p.update(seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), gross_margin=round(gm + 0.0, 2), op_margin=round(om + 0.0, 2), opex_gap_pp=r1(ox - g),
             gross_margin_bp=r1((gm - m(r["gross_profit_prior_k"], r["sales_prior_k"])) * 100), op_margin_bp=r1((om - m(r["op_income_prior_k"], r["sales_prior_k"])) * 100))
    p["inventory_gap_pp"] = r1(pct(r["inventory_prior_k"], r["inventory_k"]) - g)


def bump_fy(p):
    """Full-year EPS up; a year excluded as a loss comes back at $0.50."""
    a_ = p["fy_actual"]
    if a_["eps_normalized"] is None:
        a_.update(eps_normalized=0.5)
        del a_["excluded_note"]
    else:
        a_["eps_normalized"] += 0.1


def bump_vintage(v):
    y = max(v["eps_normalized"])
    v["eps_normalized"][y] = round(v["eps_normalized"][y] + 0.1, 4)
    v["revenue_usd_b"][y] += 0.5


def bump_guide(g):
    if "withdrawn" in g:
        g["withdrawn"] = "CTRL"
    elif "words" in g:
        g["words"] = "CTRL"
    elif g.get("seq_stated"):
        g["seq_pct"] = [x + 5 for x in g["seq_pct"]]
        g["level_k"] = [round(g["prev_sales_k"] * (1 + x / 100)) for x in g["seq_pct"]]
        g["yoy_pct"] = [round((x / g["prior_sales_k"] - 1) * 100 + 0.0, 1) for x in g["level_k"]]
    else:
        g["level_k"] = [x + 50000 for x in g["level_k"]]
        g["yoy_pct"] = [round((x / g["prior_sales_k"] - 1) * 100 + 0.0, 1) for x in g["level_k"]]


def bump_restated(p):
    """The earlier year that a Q4 release restates."""
    for x in p["fy_actual"]["restated"].values():
        x["eps_normalized"] = round(x["eps_normalized"] + 0.1, 4)


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, sentence on sales", lambda x: x.update(sales_note="CTRL")),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "guide": ("guides", lambda x: f"guide for {x['quarter']} ({x['doc']})", bump_guide),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", bump_fy),
         "restated": ("prints", lambda x: f"{x['quarter']} release, the year before restated +0.10", bump_restated),
         "dividend": ("dividends", lambda x: f"dividend rate of {x['published']}", lambda x: x.update(quarterly=x["quarterly"] + 0.5)),
         "note": ("notes", lambda x: f"note of {x['published']} ({x['topic']})", lambda x: x.update(text="CTRL"))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x) and (k != "restated" or "restated" in x.get("fy_actual", {}))]
_i, _n = map(int, a.part.split("/"))
CS = CS[_i - 1::_n]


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
