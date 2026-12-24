#!/usr/bin/env python3
"""Controls for the AIR series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/air/controls_air.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/air/controls_air.py --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31
    python3 retro/generators/air/controls_air.py --from 2014-01-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31
    python3 retro/generators/air/controls_air.py --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31
    python3 retro/generators/air/controls_air.py --from 2022-01-01 --to 2026-12-18 --start 2022-01-01 --end 2026-12-18

Each print's EBIT* is raised EUR 100M and its revenues EUR 500M (the rates re-derived); each Q4 print's full-year
EPS and each vintage's last-year EPS is raised 0.01; each outlook's words and each dated note are replaced; each dividend is set to 9.99.
PART=k/n runs every nth control (independent parts, so they can run side by side).
"""
import argparse
import contextlib
import copy
import io
import json
import os
import pickle
import shutil
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_air as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
_chart = B.retro_tool.chart(B.SYMBOL)      # read once: nothing here changes a price
B.retro_tool.chart = lambda *a, **k: _chart
B.copy = types.SimpleNamespace(deepcopy=lambda x: pickle.loads(pickle.dumps(x, -1)))      # the same copy, faster (plain JSON data)
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
dates = [d for d in dates if not B.refused(d, facts0)]      # (2022-2026) a refused date has no model
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def ebit(p):
    r = p["raw"]
    r["ebit_m"] += 100.0
    m, m0 = r["ebit_m"] / r["rev_m"] * 100, r["ebit_prior_m"] / r["rev_prior_m"] * 100
    p.update(ebit_margin=round(m, 2), ebit_margin_bp=round((m - m0) * 100, 1))


def revenue(p):
    r = p["raw"]
    r["rev_m"] += 500.0
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1))
    ebit(p)


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, EBIT* +100", p["published"], lambda f, i=i: ebit(f["prints"][i])))
        cs.append((f"{p['quarter']} print, revenues +500", p["published"], lambda f, i=i: revenue(f["prints"][i])))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"]:
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(
                eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i][
            "eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL", translation="CONTROL", doc="CONTROL")))
for i, g in enumerate(facts0["guides"]):                    # (2010-2013) the figures that are fields, and the floors
    for k, d in (("eps", 0.1), ("rev_growth", 1.0)):
        if inside(g) and k in g:
            cs.append((f"FY{g['fy']} outlook ({g['doc']}), {k} +{d}", g["published"], lambda f, i=i, k=k, d=d: f["guides"][i].update({k: f["guides"][i][k] + d})))
    if inside(g) and "eps_bound" in g:
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), floor replaced", g["published"], lambda f, i=i: f["guides"][i].update(eps_bound="CONTROL")))
for i, p in enumerate(facts0["prints"]):
    if inside(p) and p.get("eps_restated"):
        cs.append((f"{p['quarter']} print, first figure for {p['eps_restated']['fy']} +0.01", p["published"], lambda f, i=i: f["prints"][i]["eps_restated"].update(
            eps=f["prints"][i]["eps_restated"]["eps"] + 0.01)))
for i, x in enumerate(facts0["notes"]):
    if inside(x):
        cs.append((f"{x['kind']} note of {x['published']}, text replaced", x["published"], lambda f, i=i: f["notes"][i].update(text="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, 9.99", d["published"], lambda f, i=i: f["dividends"][i].update(annual=9.99)))
for i, t in enumerate(facts0.get("theme_reads", [])):
    if inside(t):
        cs.append((f"{t['theme']} reading of {t['published']}, text replaced", t["published"], lambda f, i=i: f["theme_reads"][i].update(text="CONTROL")))
for i, n in enumerate(facts0["company_names"]):
    if inside(n):
        cs.append((f"company name of {n['published']}", n["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))
for i, p in enumerate(facts0["prints"]):                    # (2014-2017) a year restated with its revenues, words on EPS, the cycle's wording, the business line
    if inside(p) and "revenue_eur_b" in p.get("eps_restated", {}):
        cs.append((f"{p['quarter']} print, restated {p['eps_restated']['fy']} revenues +0.5", p["published"], lambda f, i=i: f["prints"][i]["eps_restated"].update(
            revenue_eur_b=f["prints"][i]["eps_restated"]["revenue_eur_b"] + 0.5)))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and "eps_words" in g:
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words on EPS replaced", g["published"], lambda f, i=i: f["guides"][i].update(eps_words="CONTROL")))
for k, field in (("kind_reads", "why"), ("business_lines", "text")):
    for i, x in enumerate(facts0.get(k, [])):
        if inside(x):
            cs.append((f"{k} of {x['published']}, text replaced", x["published"], lambda f, i=i, k=k, field=field: f[k][i].update({field: "CONTROL"})))
for i, p in enumerate(facts0["prints"]):                    # (2018-2021) the note where a release gives no comparable order book in euros; the withdrawal
    if inside(p) and p.get("book_note"):
        cs.append((f"{p['quarter']} print, order book note replaced", p["published"], lambda f, i=i: f["prints"][i].update(book_note="CONTROL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("withdrawn"):
        cs.append((f"FY{g['fy']} withdrawal ({g['doc']}) removed", g["published"], lambda f, i=i: f["guides"].pop(i)))
for i, p in enumerate(facts0["prints"]):                    # (2022-2026) deliveries of the year in place of the quarter's, the period before
    if inside(p) and p.get("deliv_note"):
        cs.append((f"{p['quarter']} print, deliveries note replaced", p["published"], lambda f, i=i: f["prints"][i].update(deliv_note="CONTROL")))
    if inside(p) and p.get("prev_sales"):
        cs.append((f"{p['quarter']} print, period before replaced", p["published"], lambda f, i=i: f["prints"][i].update(prev_sales=[-1.0, "CONTROL"])))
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
print(f"AIR {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
