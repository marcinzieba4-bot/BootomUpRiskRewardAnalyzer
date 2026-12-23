#!/usr/bin/env python3
"""Controls for the BAS series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/bas/controls_bas.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/bas/controls_bas.py --from 2009-10-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31      # 2010-2013
    python3 retro/generators/bas/controls_bas.py --from 2013-10-01 --to 2017-12-31 --start 2014-01-01 --end 2017-12-31      # 2014-2017
    python3 retro/generators/bas/controls_bas.py --from 2017-10-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31      # 2018-2021
    python3 retro/generators/bas/controls_bas.py --from 2021-10-01 --to 2026-12-18 --start 2022-01-01 --end 2026-12-18      # 2022-2026

Each print's pre-tax income is raised EUR 100M (its margin re-derived) and its Oil & Gas EBIT raised EUR 100M (its growth re-derived); each Q4
print's full-year EPS is raised 0.01; each vintage's last-year EPS is raised 0.01 and its dividend set to 9.99; each outlook's words are replaced;
a sales figure (2007, 2010, 2015, from 2018 also a range) is raised EUR 5 billion; the withdrawal of an outlook is undone; a reading of a live theme is replaced; the change of name and the split's record are replaced.
From 2022 also: each print's Chemicals EBIT raised EUR 100M, each vintage's electric-vehicle words replaced. PART=k/n runs every nth control.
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
import build_bas as B  # noqa: E402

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
    r["pretax_m"][0] += 100.0
    t, t0 = (r["pretax_m"][k] / r["sales_m"][k] * 100 for k in (0, 1))
    p.update(pretax_margin=round(t, 2), pretax_margin_bp=round((t - t0) * 100, 1))


def oil_gas(p):
    x = p["raw"]["og_ebit_m"]
    x[0] += 100.0
    p["og_pct"] = round((x[0] / x[1] - 1) * 100 + 0.0 if x[1] > 0 else (x[0] - x[1]) / abs(x[1]) * 100, 1)


def chemicals(p):
    x = p["raw"]["ch_ebit_m"]
    x[0] += 100.0
    p["ch_pct"] = round((x[0] / x[1] - 1) * 100 + 0.0 if x[1] > 0 else (x[0] - x[1]) / abs(x[1]) * 100, 1)


def sales_figure(g):
    v = [h for h in facts0["history_vintages"] if h["published"] <= g["published"]][-1]["revenue_eur_b"]
    base = v[max(v)]
    g["sales_b"] += 5.0
    g["sales_growth"] = round((g["sales_b"] / base - 1) * 100, 1)
    if "sales_range_b" in g:
        g["sales_range_b"] = [x + 5.0 for x in g["sales_range_b"]]
        g["sales_range_growth"] = [round((x / base - 1) * 100, 1) for x in g["sales_range_b"]]


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, pre-tax income +100", p["published"], lambda f, i=i: pretax(f["prints"][i])))
        if p["og_pct"] is not None:
            cs.append((f"{p['quarter']} print, Oil & Gas EBIT +100", p["published"], lambda f, i=i: oil_gas(f["prints"][i])))
        if p["published"] >= "2022-01-01" and p["ch_pct"] is not None:
            cs.append((f"{p['quarter']} print ({p['source']}), Chemicals EBIT +100", p["published"], lambda f, i=i: chemicals(f["prints"][i])))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
        cs.append((f"{v['fy_label']} vintage, dividend 9.99", v["published"], lambda f, i=i: f["history_vintages"][i].update(dividend_annual=9.99)))
        if "ev_watch" in v:
            cs.append((f"{v['fy_label']} vintage ({v['sources'][0]}), its electric-vehicle words", v["published"],
                       lambda f, i=i: f["history_vintages"][i]["ev_watch"].update(quote="CONTROL")))
    for k in (v.get("theme_reads") or {}) if inside(v) else ():
        cs.append((f"{v['fy_label']} vintage, its reading of {k}", v["published"], lambda f, i=i, k=k: f["history_vintages"][i]["theme_reads"].update(
            {k: "CONTROL"})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
        if g.get("withdrawn"):
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), withdrawal undone", g["published"], lambda f, i=i: f["guides"][i].pop("withdrawn")))
        if "sales_growth" in g:
            cs.append((f"FY{g['fy']} sales figure ({g['doc']}), +5 billion", g["published"], lambda f, i=i: sales_figure(f["guides"][i])))
for i, n in enumerate(facts0["company_names"]):
    if inside(n):
        cs.append((f"company name of {n['published']}", n["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))
for i, x in enumerate(y for y in facts0["splits"] if a.start <= y["effective"]):      # moved in the record only: the source it cites changes, on its first day and after it
    cs.append((f"split effective {x['effective']}, source replaced", x["effective"], lambda f, i=i: f["splits"][i].update(source="BF1")))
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
print(f"BAS {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
