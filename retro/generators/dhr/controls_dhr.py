#!/usr/bin/env python3
"""Controls for the DHR series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/dhr/controls_dhr.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The TMO controls' design (build_dhr.py's check that every print matches its raw figures refuses a bare eps_q change): each print's
sales are raised 10% with every derived field re-derived, a Q4 print's full-year revenue and EPS are raised, each vintage's last-year
EPS and revenue are raised. DHR has no guide or dividend fact in 2008-2009; from 2012 each fiscal-year EPS range is raised $0.10
(DHR 2010-2013: --from 2009-12-19 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31); from 2014 each core revenue growth range
is raised 5 points (DHR 2014-2017: --from 2013-12-20 --to 2017-12-31 --start 2014-01-01 --end 2017-12-31); from 2018 each quarter's
core growth guide is raised 5 points and the 2020 withdrawal removed (DHR 2018-2021: --from 2017-12-20 --to 2021-12-31 --start
2018-01-01 --end 2021-12-31); from 2025 each adjusted-only EPS range (shown only) is raised $0.10 (DHR 2022-2026: --from 2021-12-20
--to 2026-12-18 --start 2022-01-01 --end 2026-12-18).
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
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_dhr as B  # noqa: E402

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
    r = p["raw"]
    r["rev_k"] = round(r["rev_k"] * 1.1)
    m, m0 = round(r["oi_k"] / r["rev_k"] * 100, 2), round(r["oi_prior_k"] / r["rev_prior_k"] * 100, 2)
    t, t0 = round(r["ni_k"] / r["rev_k"] * 100, 2), round(r["ni_prior_k"] / r["rev_prior_k"] * 100, 2)
    p.update(sales_b=round(r["rev_k"] / 1e6, 4), sales_pct=round((r["rev_k"] / r["rev_prior_k"] - 1) * 100 + 0.0, 1), opm=m,
             opm_bp=round((m - m0) * 100, 1), nm=t, nm_bp=round((t - t0) * 100, 1))


def bump_fy(a):
    a["revenue_usd_b"] += 0.5
    a["eps_normalized"] += 0.01


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} full-year actuals, EPS +0.01 and revenue +0.5", p["published"],
                       lambda f, i=i: bump_fy(f["prints"][i]["fy_actual"])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    for fld, step in (("rev_growth", 5), ("eps_adj", 0.10), ("rev_guide_usd_b", 0.5), ("core_organic", 5),   # (2022-2026) core
                      ("eps_guide", 0.10)):                                                                     # (DHR 2010-2013)
        if fld in g and (fld != "rev_guide_usd_b" or "rev_growth" not in g):   # (TMO 2014-2017) a dollar range with no stated growth
            cs.append((f"FY{g['fy']} {fld} of {g['published']} ({g['doc']}), +{step:g}", g["published"],
                       lambda f, i=i, fld=fld, step=step: f["guides"][i].update({fld: [x + step for x in f["guides"][i][fld]]})))
    for j, qg in enumerate(g.get("q_rev_guide", [])):   # (TMO 2018-2021) each next-quarter organic growth range, +5 points
        cs.append((f"{qg['quarter']} q_rev_guide of {g['published']} ({g['doc']}), +5", g["published"],
                   lambda f, i=i, j=j: f["guides"][i]["q_rev_guide"][j].update(pct=[x + 5 for x in f["guides"][i]["q_rev_guide"][j]["pct"]])))
for i, g in enumerate(facts0.get("rev_guides", [])):   # (DHR 2014-2017) each fiscal-year core revenue growth range, +5 points
    if inside(g):
        cs.append((f"FY{g['fy']} core_range of {g['published']} ({g['doc']}), +5", g["published"],
                   lambda f, i=i: f["rev_guides"][i].update(core_range=[x + 5 for x in f["rev_guides"][i]["core_range"]])))
for i, g in enumerate(facts0.get("q_rev_guides", [])):   # (DHR 2018-2021) each quarter's core growth guide, +5 points
    if inside(g):
        cs.append((f"{g['quarter']} q_rev_guide of {g['published']} ({g['doc']}), +5", g["published"],
                   lambda f, i=i: f["q_rev_guides"][i].update(core_range=[x + 5 for x in f["q_rev_guides"][i]["core_range"]])))
for i, w in enumerate(facts0.get("withdrawals", [])):   # (DHR 2018-2021) a withdrawal removed: the year's earlier guides stand again
    if inside(w):
        cs.append((f"FY{w['fy']} withdrawal of {w['published']} removed", w["published"],
                   lambda f, i=i: f["withdrawals"].pop(i)))
for i, g in enumerate(facts0.get("adj_only_guides", [])):   # (DHR 2022-2026) each adjusted-only EPS range (shown only), +$0.10
    if inside(g):
        cs.append((f"FY{g['fy']} adj_range of {g['published']} ({g['doc']}), +0.10", g["published"],
                   lambda f, i=i: f["adj_only_guides"][i].update(adj_range=[round(x + 0.10, 2) for x in f["adj_only_guides"][i]["adj_range"]])))
for i, d in enumerate(facts0["dividends"]):      # (TMO 2010-2013) each dividend rate, +$0.05 a quarter
    if inside(d):
        cs.append((f"dividend of {d['published']}, +$0.05 a quarter", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=round(f["dividends"][i]["quarterly"] + 0.05, 2),
                                                           annual=round(f["dividends"][i]["annual"] + 0.20, 2))))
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
print(f"DHR {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
