#!/usr/bin/env python3
"""Controls for the BSX series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/bsx/controls_bsx_1013.py [--from 2010-01-01] [--to 2013-12-31] [--start 2010-01-01] [--end 2013-12-31]

The 2010-2013 copy of controls_bsx.py (BSX 2010-2013): the same controls on the facts published in the range, plus each Q4 print's
full-year EPS where the year is kept (+$0.01), each 10-Q restatement's EPS (+$0.01, the 'restated' control), the words of the 8-Ks
on the FY2010 guide (a planted sentence) and the share repurchase program's text (a planted sentence).

Each print's quarter EPS (+$0.01) and constant-currency growth (-3 points), its next-quarter net sales guide (+$0.05B, and its stated
constant-currency range +1 point), each Q4 print's full-year net sales (+$0.5B), each later 8-K's update of a print (EPS +$0.01),
each vintage's last-year net sales (+0.5) and FY05 EPS (+0.01), each fiscal-year GAAP EPS guide (+$0.10) and net sales range (+$0.5B).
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
import build_bsx as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2010-01-01")
ap.add_argument("--to", default="2013-12-31")
ap.add_argument("--start", default="2010-01-01")
ap.add_argument("--end", default="2013-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("BSX"), B.load_series("^GSPC")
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
        cs.append((f"{p['quarter']} print, quarter EPS +$0.01 and constant-currency growth -3 points", p["published"],
                   lambda f, i=i: f["prints"][i].update(eps_q=round(f["prints"][i]["eps_q"] + 0.01, 2),
                                                        lc_pct=f["prints"][i]["lc_pct"] - 3)))
        cs.append((f"{p['quarter']} print, next-quarter net sales guide +$0.05B", p["published"],
                   lambda f, i=i: f["prints"][i]["q_guide"].update(
                       rev_usd_b=[round(x + 0.05, 3) for x in f["prints"][i]["q_guide"]["rev_usd_b"]],
                       **({"lc_range": [x + 1 for x in f["prints"][i]["q_guide"]["lc_range"]]}
                          if f["prints"][i]["q_guide"].get("lc_range") else {}))))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year net sales +$0.5B", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           revenue_usd_b=round(f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5, 3))))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is not None:
            cs.append((f"{p['quarter']} print, full-year EPS +$0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01, 2))))
        for j, r in enumerate(p.get("restated", [])):
            cs.append((f"{p['quarter']} print, the {r['source']} update's EPS +$0.01", r["published"],
                       lambda f, i=i, j=j: f["prints"][i]["restated"][j].update(
                           eps_q=round(f["prints"][i]["restated"][j]["eps_q"] + 0.01, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])
        cs.append((f"{v['fy_label']} vintage, its {y} net sales +0.5 and its FY05 EPS +0.01", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}),
                                        f["history_vintages"][i]["eps_normalized"].update({"2005": f["history_vintages"][i]["eps_normalized"]["2005"] + 0.01}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} GAAP EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
    if g.get("rev_guide_usd_b") is not None:
        cs.append((f"FY{g['fy']} net sales range of {g['published']} ({g['doc']}), +$0.5B", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[round(x + 0.5, 2) for x in f["guides"][i]["rev_guide_usd_b"]])))
for k, w in facts0.get("adds_nothing", {}).items():
    if w.get("guide_fy"):
        cs.append((f"the words of {k} ({w['doc']}), planted", w["published"],
                   lambda f, k=k: f["adds_nothing"][k].update(quote="CONTROL WORDS")))
for i, b in enumerate(facts0.get("buyback_programs", [])):
    cs.append((f"the share repurchase program of {b['published']}, planted", b["published"],
               lambda f, i=i: f["buyback_programs"][i].update(text="CONTROL BUYBACK")))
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
print(f"BSX {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
