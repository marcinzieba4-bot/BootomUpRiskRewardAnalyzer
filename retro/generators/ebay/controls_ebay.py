#!/usr/bin/env python3
"""Controls for the EBAY series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it changes (a
fact that changes nothing is 'inert').

    python3 retro/generators/ebay/controls_ebay.py [--from 2007-07-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31] [--part 1/4]
    python3 retro/generators/ebay/controls_ebay.py --from 2010-01-01 --to 2013-12-31 --start 2010-01-04 --end 2013-12-31 --part 1/4
    python3 retro/generators/ebay/controls_ebay.py --from 2014-01-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31 --part 1/4
    python3 retro/generators/ebay/controls_ebay.py --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31 --part 1/4
    python3 retro/generators/ebay/controls_ebay.py --from 2022-01-01 --to 2026-12-31 --start 2022-01-03 --end 2026-12-18 --part 1/4

Each print's merchandise volume is raised by $500M (its raw figure, the derived fields re-derived) and its quarter EPS by $0.01, each Q4 print's
full-year revenue by $0.5B, each vintage's last EPS by $0.01 and its last revenue by $0.5B, each next-quarter revenue range by $50M (re-derived),
each fiscal-year GAAP EPS range by $0.10, each operating margin row by 1 point, each fiscal-year revenue range by $100M; each notice's words change. From 2014: a guide given as growth alone rises by 2 points, a quarter given again changes its volume note and EPS,
and the distribution's words for the business line change (counted from its effective day, before which it is not used). From 2018: each declared dividend rises by $0.04 a year, and
a quarter whose volume alone is given again changes its volume note.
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
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_ebay as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-07-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="1/1", help="run only the controls of part K of N (parts can run side by side)")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("EBAY"), B.load_series("^GSPC")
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
    p["raw"]["gmv_m"] += 500.0
    p["gmv_b"] = round(p["raw"]["gmv_m"] / 1000, 3)
    p["gmv_pct"] = round((p["raw"]["gmv_m"] / p["raw"]["gmv_prior_m"] - 1) * 100 + 0.0, 1)
    p["eps_q"] = round(p["eps_q"] + 0.01, 2)


def bump_range(g):
    g["level_m"] = [x + 50.0 for x in g["level_m"]]
    g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]


def bump_margin(g):
    g["op_margin_guide_pct"] += 1
    if g.get("margin_like_pct"):
        g["margin_like_pct"] = round(g["margin_like_pct"] + 1, 2)


def bump_year(g):
    g["rev_guide_m"] = [x + 100.0 for x in g["rev_guide_m"]]
    if g.get("margin_charge_k"):
        g["margin_like_pct"] = round(g["op_margin_guide_pct"] + g["margin_charge_k"] / (sum(g["rev_guide_m"]) / 2 * 1000) * 100, 2)


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, volume +$500M and quarter EPS +$0.01", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("dividend_annual"):
            cs.append((f"{p['quarter']} print, dividend +$0.04 a year", p["published"], lambda f, i=i: f["prints"][i].update(dividend_annual=round(f["prints"][i]["dividend_annual"] + 0.04, 2))))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year revenue +$0.5B", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        for k, x in (("eps_normalized", 0.01), ("revenue_usd_b", 0.5)):
            y = max(v[k])
            cs.append((f"{v['fy_label']} vintage, its {y} {k} +{x}", v["published"],
                       lambda f, i=i, k=k, y=y, x=x: f["history_vintages"][i][k].update({y: f["history_vintages"][i][k][y] + x})))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if g["level_m"] is None:
        cs.append((f"{g['quarter']} growth ({g['doc']}{', from ' + g['from'] if 'from' in g else ''}), +2 points", g.get("from", g["published"]),
                   lambda f, i=i: f["guides"][i].update(yoy_pct=[x + 2 for x in f["guides"][i]["yoy_pct"]])))
    else:
        cs.append((f"{g['quarter']} revenue range ({g['doc']}), +$50M", g["published"], lambda f, i=i: bump_range(f["guides"][i])))
    if g.get("eps_guide"):
        cs.append((f"FY{g['fy']} GAAP EPS range ({g['doc']}), +$0.10", g.get("from", g["published"]),
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
        if "op_margin_guide_pct" in g:
            cs.append((f"FY{g['fy']} operating margin row ({g['doc']}), +1 point", g["published"], lambda f, i=i: bump_margin(f["guides"][i])))
    if g.get("rev_guide_m"):
        cs.append((f"FY{g['fy']} revenue range ({g['doc']}), +$100M", g["published"], lambda f, i=i: bump_year(f["guides"][i])))
    elif g.get("rev_growth_pct"):
        cs.append((f"FY{g['fy']} revenue growth ({g['doc']}), +2 points", g.get("from", g["published"]),
                   lambda f, i=i: f["guides"][i].update(rev_growth_pct=[x + 2 for x in f["guides"][i]["rev_growth_pct"]])))
for i, n in enumerate(facts0["notices"]):
    if inside(n):
        cs.append((f"notice {n['id']}, its words", n["published"], lambda f, i=i: f["notices"][i].update(text="CONTROL")))
for i, n in enumerate(facts0.get("notice_ends", [])):
    if inside(n):
        cs.append((f"the end of notice {n['id']}, dropped", n["published"], lambda f, i=i: f["notice_ends"].pop(i)))
for i, r in enumerate(facts0.get("print_recasts", [])):
    if inside(r) and "eps_q" not in r["fields"]:
        cs.append((f"{r['quarter']} given again, its volume note", r["published"], lambda f, i=i: f["print_recasts"][i]["fields"].update(gmv_note="CONTROL")))
    elif inside(r):
        cs.append((f"{r['quarter']} given again, quarter EPS +$0.01", r["published"], lambda f, i=i: f["print_recasts"][i]["fields"].update(eps_q=f["print_recasts"][i]["fields"]["eps_q"] + 0.01)))
for i, x in enumerate(facts0["distributions"]):
    if inside(x):
        cs.append((f"the distribution of {x['name']}, its business line", x["effective"], lambda f, i=i: f["distributions"][i].update(business_line="CONTROL")))
k_, n_ = map(int, a.part.split("/"))
cs = cs[k_ - 1::n_]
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
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}", flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"EBAY {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, {bad} change an earlier date")
sys.exit(1 if bad else 0)
