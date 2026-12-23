#!/usr/bin/env python3
"""Controls for the NOT series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/not/controls_not.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone; here each print's growth in local currencies (lc_pct, which the
builder's raw-figure check does not derive) is lowered by 3 points and its quarter EPS raised by $0.01, each Q4 print's full-year EPS and
restated year are raised by $0.10, each vintage's last-year EPS and revenue are raised, each outlook's words are replaced and the proposed
dividend is raised by $0.04.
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
import build_not as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--share", default="0/1", help="k/n: every n-th control from the k-th (run the shares side by side)")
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


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, growth in local currencies -3 points and quarter EPS +$0.01", p["published"],
                   lambda f, i=i: f["prints"][i].update(lc_pct=f["prints"][i]["lc_pct"] - 3,
                                                        eps_q=round(f["prints"][i]["eps_q"] + 0.01, 2))))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:            # (NOT 2022-2026) an excluded year: its reason instead
            cs.append((f"{p['quarter']} print, the excluded year's note replaced", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook of {g['published']} ({g['doc']}), its words replaced", g["published"],
                   lambda f, i=i: f["guides"][i].update(words="CONTROL")))
for i, p in enumerate(facts0["prints"]):
    if inside(p) and p.get("restates"):
        y = next(iter(p["restates"]))
        cs.append((f"{p['quarter']} print, its restated {y} EPS +$0.10", p["published"],
                   lambda f, i=i, y=y: f["prints"][i]["restates"][y].update(eps_normalized=f["prints"][i]["restates"][y]["eps_normalized"] + 0.10)))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividends of {d['published']} ({d['source']}), +$0.04 a year", d["published"],
                   lambda f, i=i: f["dividends"][i].update(annual=round(f["dividends"][i]["annual"] + 0.04, 2))))
for i, d in enumerate(facts0.get("distributions", [])):     # (NOT 2018-2021) its words change models from its first trading day on
    if inside(d):
        cs.append((f"distribution of {d['effective']} ({d['source']}), its words replaced", d["effective"],
                   lambda f, i=i: f["distributions"][i].update(groups_note="CONTROL")))
K, N = (int(x) for x in a.share.split("/"))
cs = cs[K::N]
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
print(f"NOT {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
