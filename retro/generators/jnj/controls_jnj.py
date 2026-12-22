#!/usr/bin/env python3
"""Controls for the JNJ series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/jnj/controls_jnj.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone; here each print's worldwide operational growth (lc_pct, which
the builder's raw-figure check does not derive) is lowered by 3 points and its quarter EPS raised by $0.01, each Q4 print's full-year
EPS is raised by $0.10, each vintage's last-year EPS and revenue are raised, each fiscal-year EPS guide excluding special items
(shown only) by $0.10, each sales guide (2016-2017) by $1.0 billion and its stated operational growth by a point, each dividend rate by $0.01, and each fiscal year end in the window moved three days earlier.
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
import build_jnj as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("JNJ"), B.load_series("^GSPC")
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


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, operational growth -3 points and quarter EPS +$0.01", p["published"],
                   lambda f, i=i: f["prints"][i].update(lc_pct=f["prints"][i]["lc_pct"] - 3,
                                                        eps_q=round(f["prints"][i]["eps_q"] + 0.01, 2))))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:   # (2018-2021) an excluded year: its revenue instead
            cs.append((f"{p['quarter']} print, excluded full year's revenue +$0.5 billion", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           revenue_usd_b=round(f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5, 3))))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
    for k, r in enumerate(p.get("restated", [])):       # (2018-2021) a print's later revision: its EPS +$0.01
        if inside(r):
            cs.append((f"{p['quarter']} revision of {r['published']} ({r['source']}), EPS +$0.01", r["published"],
                       lambda f, i=i, k=k: f["prints"][i]["restated"][k].update(eps_q=round(f["prints"][i]["restated"][k]["eps_q"] + 0.01, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, r in enumerate(facts0.get("history_restatements", [])):     # (2022-2026) a later filing's restated year: its EPS +0.01
    if inside(r):
        cs.append((f"history restatement of {r['published']} ({r['source']}), EPS +0.01", r["published"],
                   lambda f, i=i: f["history_restatements"][i]["eps_normalized"].update(
                       {y: round(e + 0.01, 2) for y, e in f["history_restatements"][i]["eps_normalized"].items()})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} EPS guide excluding special items of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_adj=[round(x + 0.10, 2) for x in f["guides"][i]["eps_adj"]])))
        if "rev_guide_usd_b" in g or "rev_lc_pct" in g:     # (2014-2017) the sales guides, with the operational growth where stated
            cs.append((f"FY{g['fy']} sales guide of {g['published']} ({g['doc']}), +$1.0 billion and operational growth +1 point",
                       g["published"],
                       lambda f, i=i: f["guides"][i].update(
                           **({"rev_guide_usd_b": [round(x + 1.0, 1) for x in f["guides"][i]["rev_guide_usd_b"]]}
                              if "rev_guide_usd_b" in f["guides"][i] else {}),
                           **({"rev_lc_pct": [x + 1 for x in f["guides"][i]["rev_lc_pct"]]}
                              if "rev_lc_pct" in f["guides"][i] else {}))))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']} ({d['source']}), +$0.01 a quarter", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=round(f["dividends"][i]["quarterly"] + 0.01, 3))))
cal = facts0["fiscal_calendar"]
for y, e in cal["fy_ends"].items():
    pub = facts0["sources"][cal["fy_end_sources"][y]]["published"]
    if int(y) >= 1997:
        def shift(f, y=y):
            e1 = (B.dt.date.fromisoformat(f["fiscal_calendar"]["fy_ends"][y]) - B.dt.timedelta(days=3)).isoformat()
            f["fiscal_calendar"]["fy_ends"][y] = e1
            for v in f["history_vintages"]:            # the vintages state the same calendar (the builder checks it)
                if y in v.get("fiscal_year_ends", {}):
                    v["fiscal_year_ends"][y] = e1
        cs.append((f"FY{y} year end ({cal['fy_end_sources'][y]}) three days earlier", pub, shift))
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
print(f"JNJ {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
