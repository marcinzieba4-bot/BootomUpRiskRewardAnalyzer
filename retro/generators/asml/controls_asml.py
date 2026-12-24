#!/usr/bin/env python3
"""Controls for the ASML series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/asml/controls_asml.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-01-01] [--to 2009-12-31]

A print's control raises its net sales by a tenth (the rates re-derived, as the builder checks them), its text control changes the sentence on sales;
full-year actuals raise EPS EUR 0.10; each vintage's last-year EPS and sales are raised; an outlook's figures or words, a note's text and a dividend are
changed. For 2010-2013: --start 2010-01-04 --end 2013-12-31 --from 2010-01-01 --to 2013-12-31. Four processes, about a minute; PART=k/n runs every nth control.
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
import build_asml as B  # noqa: E402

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
    r["sales_k"], r["sales_m"] = round(r["sales_k"] * 1.1), round(r["sales_m"] * 1.1, 1)
    pct = lambda x, y: (y / x - 1) * 100
    r1 = lambda x: round(x + 0.0, 1)
    g = pct(r["sales_prior_k"], r["sales_k"])
    gm, om = r.get("gross_margin_ex", r["gross_profit_k"] / r["sales_k"] * 100), r.get("op_margin_ex", r["op_income_k"] / r["sales_k"] * 100)
    ox, inv = pct(r["rd_prior_k"] + r["sga_prior_k"], r["rd_k"] + r["sga_k"]), pct(r["inventory_prior_m"], r["inventory_m"])
    p.update(sales_b=round(r["sales_k"] / 1e6, 6), sales_pct=r1(g), seq_pct=r1(pct(r["sales_prev_q_m"], r["sales_m"])), gross_margin=round(gm, 2), op_margin=round(om, 2),
             gross_margin_bp=r1((gm - r.get("gross_margin_prior_ex", r["gross_profit_prior_k"] / r["sales_prior_k"] * 100)) * 100),
             op_margin_bp=r1((om - r.get("op_margin_prior_ex", r["op_income_prior_k"] / r["sales_prior_k"] * 100)) * 100),
             opex_gap_pp=r1(ox - g), inventory_gap_pp=r1(inv - g))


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
    v["revenue_eur_b"][y] += 0.5


def bump_guide(g):
    g["quote"] = "CTRL"
    if "level_m" in g:
        g["level_m"] = [x + 50 for x in g["level_m"]]
        g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]
    if "fy_level_m" in g:
        g["fy_level_m"] = [x + 200 for x in g["fy_level_m"]]
        g["fy_growth_pct"] = [round((x / g["fy_prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["fy_level_m"]]
    elif "fy_growth_pct" in g:
        g["fy_growth_pct"] = [x + 5 for x in g["fy_growth_pct"]]


def bump_restated(p):
    for x in p["fy_actual"]["restates"].values():
        x["eps"], x["revenue_eur_b"] = round(x["eps"] + 0.1, 2), x["revenue_eur_b"] + 0.5


KINDS = {"print": ("prints", lambda x: f"{x['quarter']} print, revenue +10%", bump_print),
         "text": ("prints", lambda x: f"{x['quarter']} print, sentence on sales", lambda x: x.update(sales_note="CTRL")),
         "vintage": ("history_vintages", lambda x: f"{x['fy_label']} vintage, last year's EPS and revenue up", bump_vintage),
         "guide": ("guides", lambda x: f"guide for {x['quarter']} ({x['doc']})", bump_guide),
         "fy": ("prints", lambda x: f"{x['quarter']} full-year EPS +0.10", bump_fy),
         "restated": ("prints", lambda x: f"{x['quarter']} restated earlier years, EPS and revenue up", bump_restated),
         "note": ("notes", lambda x: f"note of {x['published']} ({x['topic']})", lambda x: x.update(text="CTRL")),
         "dividend": ("dividends", lambda x: f"dividend rate of {x['published']}", lambda x: x.update(annual=round(x["annual"] + 0.1, 2)))}
CS = [(k, i) for k, (key, _, _) in KINDS.items() for i, x in enumerate(facts0.get(key, [])) if a.frm <= x["published"] <= a.to and (k != "fy" or "fy_actual" in x) and (k != "restated" or "restates" in x.get("fy_actual", {}))]


K, N = map(int, os.environ.get("PART", "0/1").split("/"))
CS = CS[K::N]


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
