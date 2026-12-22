#!/usr/bin/env python3
"""Controls for the SNW series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/snw/controls_snw.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's pre-tax income is raised EUR 100M (its margin re-derived) and its stated U.S. growth lowered 5 points; each Q4 print's
full-year EPS is raised 0.01; each vintage's last-year EPS is raised 0.01; each outlook's quote is replaced (and its net sales guide);
each dividend is set to 9.99; each change of company name and each distribution's note is replaced. PART=k/n runs every nth control
(independent parts); for the later ranges:
    PART=0/4 python3 retro/generators/snw/controls_snw.py --from 2010-01-01 --to 2013-12-31 --start 2009-07-01 --end 2013-12-31
    PART=0/4 python3 retro/generators/snw/controls_snw.py --from 2014-01-01 --to 2017-12-31 --start 2013-07-01 --end 2017-12-31
    PART=0/4 python3 retro/generators/snw/controls_snw.py --from 2018-01-01 --to 2021-12-31 --start 2017-07-01 --end 2021-12-31
    PART=0/4 python3 retro/generators/snw/controls_snw.py --from 2022-01-01 --to 2026-12-18 --start 2021-07-01 --end 2026-12-18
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
import build_snw as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-01-01")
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
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def pretax(p):
    r = p["raw"]
    r["pretax_m"] += 100.0
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    p.update(pretax_margin=round(t, 2), pretax_margin_bp=round((t - t0) * 100, 1))


def us(p):
    p["raw"]["us_stated_pct"] = p["us_pct"] = round(p["us_pct"] - 5, 1)


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, pre-tax income +100", p["published"], lambda f, i=i: pretax(f["prints"][i])))
        cs.append((f"{p['quarter']} print, U.S. growth -5 points", p["published"], lambda f, i=i: us(f["prints"][i])))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), quote replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(adj_quote="CONTROL", doc="CONTROL")))
        if set(g) & {"sales_words", "sales_growth"}:
            cs.append((f"FY{g['fy']} sales guide ({g['doc']}), +25% planted", g["published"],
                       lambda f, i=i: f["guides"][i].update(sales_growth=[25.0, 25.0], sales_quote="CONTROL")))
for i, x in enumerate(facts0["distributions"]):
    if inside(x):
        cs.append((f"distribution of {x['effective']}, note replaced", x["published"], lambda f, i=i: f["distributions"][i].update(note="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, 9.99", d["published"], lambda f, i=i: f["dividends"][i].update(annual=9.99)))
for i, n in enumerate(facts0["company_names"]):
    if inside(n):
        cs.append((f"company name of {n['published']}", n["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]
cs = cs[PART[0]::PART[1]]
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
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}",
              flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"SNW {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
