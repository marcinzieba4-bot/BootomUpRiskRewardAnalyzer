#!/usr/bin/env python3
"""Controls for the ADBE series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/adbe/controls_adbe.py [--from 2006-09-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/adbe/controls_adbe.py --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31 --built
      (--built: the weekly dates built in staging/retrospective/ADBE between START and END, as the yearly ranges chose them)

Each print's deferred revenue is raised (its raw figure, the derived fields re-derived) and its quarter EPS raised by $0.01, each
Q4 print's full-year EPS by $0.10, each vintage's last-year EPS and revenue, each next-quarter revenue range by $50M (re-derived),
each fiscal-year GAAP EPS range by $0.10, each fiscal-year operating margin target by 1 point and each revenue growth target by 5; from
2014 each restated print's revised quarter EPS by $0.01 (from the revising filing's date).
    python3 retro/generators/adbe/controls_adbe.py --from 2014-01-01 --to 2017-12-31 --start 2014-01-01 --end 2017-12-31 --built
From 2018 each withdrawal is undone (the guide's 'withdrawn' dropped) and each company name altered:
    python3 retro/generators/adbe/controls_adbe.py --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31 --built
From 2022 each GENAI event's competition wording is altered:
    python3 retro/generators/adbe/controls_adbe.py --from 2022-01-01 --to 2026-11-27 --start 2022-01-01 --end 2026-11-27 --built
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
import build_adbe as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-09-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--built", action="store_true")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("ADBE"), B.load_series("^GSPC")
dates = (sorted(d for d in os.listdir(B.OUT) if a.start <= d <= a.end) if a.built
         else B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"]))
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_deferred(p):
    r = p["raw"]
    r["deferred_k"] += 50000.0
    p["deferred_b"] = round(r["deferred_k"] / 1e6, 4)
    p["deferred_pct"] = round((r["deferred_k"] / r["deferred_prior_k"] - 1) * 100 + 0.0, 1)
    p["eps_q"] = round(p["eps_q"] + 0.01, 2)


def bump_range(g):
    g["level_m"] = [x + 50.0 for x in g["level_m"]]
    g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, deferred revenue +$50M and quarter EPS +$0.01", p["published"],
                   lambda f, i=i: bump_deferred(f["prints"][i])))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
    if p.get("restated") and inside(p["restated"]):     # (ADBE 2014-2017) a print its own later filing revises
        cs.append((f"{p['quarter']} restatement of {p['restated']['published']}, quarter EPS +$0.01", p["restated"]["published"],
                   lambda f, i=i: f["prints"][i]["restated"].update(eps_q=round(f["prints"][i]["restated"]["eps_q"] + 0.01, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if g.get("level_m"):     # a guide with 'outlook_elsewhere' has no range (no field)
        cs.append((f"{g['quarter']} revenue range of {g['published']} ({g['doc']}), +$50M", g["published"],
                   lambda f, i=i: bump_range(f["guides"][i])))
    if g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} GAAP EPS range of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
    if g.get("op_margin_guide_pct") is not None:
        cs.append((f"FY{g['fy']} GAAP operating margin target of {g['published']} ({g['doc']}), +1 point", g["published"],
                   lambda f, i=i: f["guides"][i].update(op_margin_guide_pct=[x + 1 for x in f["guides"][i]["op_margin_guide_pct"]])))
    if g.get("withdrawn"):     # (ADBE 2018-2021) the withdrawal undone
        cs.append((f"FY{g['fy']} withdrawal of {g['published']} ({g['doc']}), undone", g["published"],
                   lambda f, i=i: f["guides"][i].pop("withdrawn")))
    if g.get("rev_guide_pct") is not None:
        cs.append((f"FY{g['fy']} revenue growth target of {g['published']} ({g['doc']}), +5 points", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_pct=[x + 5 for x in f["guides"][i]["rev_guide_pct"]])))
for i, n in enumerate(facts0.get("company_names", [])):     # (ADBE 2018-2021) the name of the date
    if inside(n):
        cs.append((f"company name of {n['published']}, altered", n["published"],
                   lambda f, i=i: f["company_names"][i].update(company="Adobe Control Inc.")))
for i, e in enumerate(facts0.get("events", [])):     # (ADBE 2022-2026) a GENAI reading of a 10-K
    if inside(e):
        cs.append((f"{e['theme']} event of {e['published']} ({e['doc']}), altered", e["published"],
                   lambda f, i=i: f["events"][i].update(risk_short="a control wording")))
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
print(f"ADBE {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
