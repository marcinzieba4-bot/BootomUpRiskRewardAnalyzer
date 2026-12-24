#!/usr/bin/env python3
"""Controls for the RTX series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the
range, and require that no model dated before the fact's publication changes; report how many dates on or after it change ('inert': none).

    python3 retro/generators/rtx/controls_rtx.py [--start 2008-01-01] [--end 2009-12-31] [--from 2007-06-01] [--to 2009-12-31]
    python3 retro/generators/rtx/controls_rtx.py --start 2009-11-01 --end 2013-12-31 --from 2010-01-01 --to 2013-12-31     # 2010-2013
    python3 retro/generators/rtx/controls_rtx.py --start 2013-11-01 --end 2017-12-31 --from 2014-01-01 --to 2017-12-31 [--part 0/2]
    python3 retro/generators/rtx/controls_rtx.py --start 2017-11-01 --end 2021-12-31 --from 2018-01-01 --to 2021-12-31 --part 0/4
    python3 retro/generators/rtx/controls_rtx.py --start 2021-11-01 --end 2026-12-18 --from 2022-01-01 --to 2026-12-18 --part 0/4

A print's control raises its revenues by a tenth (the rates re-derived, as the builder checks them), and another replaces its sentence on
orders; full-year actuals and each vintage's last year raise EPS $0.01; each guide's EPS moves $0.10 and its revenue $1B; the dividend
becomes $0.99. A year that a Q4 release restates has its EPS raised $0.01, and the segment that holds Carrier its name changed. Four
processes, one to three minutes; --part k/n runs every nth control. A vintage's words on the themes of 2015 are changed too.
(2018-2021) An excluded year's sales, the new name, the new symbol, the distributions' source and each adjusted-only range are changed too.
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
import build_rtx as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="0/1")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = [d for d in B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"]) if not B.gate(d, facts0)]      # (2018-2021) the refused dates left out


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
    r["rev_m"] = round(r["rev_m"] * 1.1, 6)
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1) if x > 0 else round((y - x) / abs(x) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_prior_m"], r["rev_m"]), ptm=mg(r["pti_m"], r["rev_m"]),
             ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:
            cs.append((f"{p['quarter']} print, the excluded year's sales +$1B", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 1)))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
            if p["fy_actual"].get("restates"):
                cs.append((f"{p['quarter']} print, the restated year's EPS +0.01", p["published"],
                           lambda f, i=i: [x.update(eps=x["eps"] + 0.01) for x in f["prints"][i]["fy_actual"]["restates"].values()]))
        if p.get("carrier_name") not in (None, "Carrier"):
            cs.append((f"{p['quarter']} print, the segment that holds Carrier renamed", p["published"], lambda f, i=i: f["prints"][i].update(carrier_name="CONTROL")))
        cs.append((f"{p['quarter']} print, its sentence on orders", p["published"], lambda f, i=i: f["prints"][i].update(orders_note="CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["eps_detail"][y].update(printed=f["history_vintages"][i]["eps_detail"][y]["printed"] + 0.01),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
        if v.get("theme_readings"):
            cs.append((f"{v['fy_label']} vintage, its words on the themes", v["published"],
                       lambda f, i=i: f["history_vintages"][i].update(theme_readings={k: "CONTROL" for k in f["history_vintages"][i]["theme_readings"]})))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g["eps_guide"]:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[x + 0.10 for x in f["guides"][i]["eps_guide"]])))
    if inside(g) and g["rev_guide_usd_b"]:
        cs.append((f"FY{g['fy']} revenue guide of {g['published']} ({g['doc']}), +$1B", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[x + 1.0 for x in f["guides"][i]["rev_guide_usd_b"]])))
    if inside(g) and g.get("adj_only"):
        cs.append((f"FY{g['fy']} adjusted-only range of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(adj_only=[x + 0.10 for x in f["guides"][i]["adj_only"]])))
for i, x in enumerate(facts0["company_names"]):
    # with the vintages that carry the name, which the builder checks against the record
    cs += [(f"the name from {x['effective']}", x["effective"], lambda f, i=i, c=x["company"]: (f["company_names"][i].update(company="CONTROL"),
                                                                                               [v.update(company="CONTROL") for v in f["history_vintages"] if v["company"] == c]))] if inside(x) else []
for i, x in enumerate(facts0["listings"]):
    cs += [(f"the symbol from {x['effective']}", x["effective"], lambda f, i=i: f["listings"][i].update(symbol="CONTROL"))] if inside(x) else []
if any(inside(x) for x in facts0["distributions"]):
    cs.append(("the distributions of 2020-04-03, another source", "2020-04-03", lambda f: [x.update(source="UT96") for x in f["distributions"]]))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))

print(len(cs), "controls in all, the name's at", [i for i, c in enumerate(cs) if c[0].startswith("the name")], flush=True)
cs = cs[int(a.part.split("/")[0])::int(a.part.split("/")[1])]


def one(k):
    f = copy.deepcopy(facts0)
    if k >= 0:
        cs[k][2](f)
    return build_all(f)


if __name__ == "__main__":
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        base, *res = pool.map(one, range(-1, len(cs)), chunksize=1)
    bad = live = 0
    for (name, pub, _), r in zip(cs, res):
        ch = [d for d in dates if r[d] != base[d]]
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}")
    print(f"RTX {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
          f"{bad} change an earlier date")
    sys.exit(1 if bad else 0)
