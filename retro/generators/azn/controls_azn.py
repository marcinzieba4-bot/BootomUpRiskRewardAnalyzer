#!/usr/bin/env python3
"""Controls for the AZN series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/azn/controls_azn.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone; here each print's growth at constant exchange rates (lc_pct, which the
builder's raw-figure check does not derive) is lowered by 3 points and its quarter EPS raised by $0.01, each Q4 print's full-year EPS is
raised by $0.10, each vintage's last-year EPS and revenue are raised, each EPS target (shown only) by $0.10, each sales guide in numbers
by a point, each replacement by words removed, and each year's dividends raised by $0.04.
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
import build_azn as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--share", default="0/1", help="k/n: every n-th control from the k-th (run the shares side by side)")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("AZN"), B.load_series("^GSPC")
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
        cs.append((f"{p['quarter']} print, growth at constant exchange rates -3 points and quarter EPS +$0.01", p["published"],
                   lambda f, i=i: f["prints"][i].update(lc_pct=f["prints"][i]["lc_pct"] - 3,
                                                        eps_q=round(f["prints"][i]["eps_q"] + 0.01, 2))))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:      # a year the Q4 print excludes, put back at $0.10
            cs.append((f"{p['quarter']} print, its excluded FY{p['fy']} put back at $0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=0.10)))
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
        if "eps_adj" in g:
            cs.append((f"FY{g['fy']} EPS target of {g['published']} ({g['doc']}), +$0.10", g["published"],
                       lambda f, i=i: f["guides"][i].update(eps_adj=[round(x + 0.10, 2) for x in f["guides"][i]["eps_adj"]])))
        elif "note" in g:                                          # from 2013: no EPS target in numbers, sales in words
            cs.append((f"FY{g['fy']} guide in words of {g['published']} ({g['doc']}), words removed", g["published"],
                       lambda f, i=i: f["guides"][i].pop("note")))
        if "rev_lc_pct" in g:
            cs.append((f"FY{g['fy']} sales guide of {g['published']} ({g['doc']}), +1 point", g["published"],
                       lambda f, i=i: f["guides"][i].update(rev_lc_pct=[x + 1 for x in f["guides"][i]["rev_lc_pct"]])))
        if "rev_withdrawn" in g:
            cs.append((f"FY{g['fy']} sales guide in words of {g['published']} ({g['doc']}), removed", g["published"],
                       lambda f, i=i: f["guides"][i].pop("rev_withdrawn")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividends of {d['published']} ({d['source']}), +$0.04 a year", d["published"],
                   lambda f, i=i: f["dividends"][i].update(annual=round(f["dividends"][i]["annual"] + 0.04, 2))))
for i, sp in enumerate(facts0["splits"]):
    if inside(sp):                                                 # the ratio's own source renamed: only dates on or after it may show it
        cs.append((f"ADS ratio change of {sp['published']}, its source shown under another id", sp["published"],
                   lambda f, i=i: (f["sources"].update(AZ999=f["sources"][f["splits"][i]["source"]]), f["splits"][i].update(source="AZ999"))))
for i, l in enumerate(facts0.get("listings", [])):                 # shown from the first day on the new exchange, after its announcement
    if inside(l):
        cs.append((f"listing on {l['exchange']} announced {l['published']}, renamed", l["effective"],
                   lambda f, i=i: f["listings"][i].update(exchange="CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):                 # an excluded year put back into the vintage's history
    if inside(v) and v.get("eps_excluded"):
        cs.append((f"{v['fy_label']} vintage, its excluded {', '.join(v['eps_excluded'])} put back", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(eps_normalized=dict(f["history_vintages"][i]["eps_statutory"]), eps_excluded={})))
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
print(f"AZN {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
