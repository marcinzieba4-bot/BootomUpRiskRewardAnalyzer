#!/usr/bin/env python3
"""Controls for the FISV series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/fisv/controls_fisv.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_fisv.py's check that every print matches its raw
figures refuses; here each print's total revenues are raised 10% with every derived field re-derived (and a Q4 print's full-year EPS
+0.01), each vintage's last-year EPS and revenue are raised, each EPS range raised by $0.10 (its quotation's figures with it), each
adjusted EPS range raised by $0.10 (display only), each revenue guide raised by one point (its quotation's figures with it), each
restatement's EPS +0.01, each set of words removed and the dividend set to $0.99 a quarter (which the builder refuses: Fiserv pays
none, so that control is reported as refused, not run).
"""
import argparse
import contextlib
import copy
import io
import json
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_fisv as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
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
    if "fy_actual" in p:
        p["fy_actual"]["eps"] = round(p["fy_actual"]["eps"] + 0.01, 4)
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] * 1.1, 6)
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=g(r["rev_prior_m"], r["rev_m"]), opm=mg(r["oi_m"], r["rev_m"]),
             opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1), ptm=mg(r["pti_m"], r["rev_m"]),
             ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1))


def bump_range(g, key, fmt):
    new = [round(x + 0.10, 4) for x in g[key]]
    q = g["quote"]
    for x, y in sorted(zip(g[key], new), reverse=True):
        q = q.replace(fmt.format(x), fmt.format(y))
    g[key], g["quote"] = new, q


def bump_rev(g):
    new = [x + 1 for x in g["rev_growth"]]
    q = g["quote"]
    up = lambda t: (f"{float(t) + 1:.1f}" if "." in t else str(int(t) + 1))       # (2010-2013) decimals and points too
    q = re.sub(r"(-?\d+(?:\.\d+)?) to (-?\d+(?:\.\d+)?) percent", lambda m: f"{up(m.group(1))} to {up(m.group(2))} percent", q)
    q = re.sub(r"\b(at|approximately|of) (\d+) percent", lambda m: f"{m.group(1)} {up(m.group(2))} percent", q)   # (2014-2017) 'of 5'
    if re.search(r"\((\d+)%\) to (\d+)%", q):                         # (2022-2026) '(1%) to 0%'
        q = re.sub(r"\((\d+)%\) to (\d+)%", lambda m: f"({-int(m.group(1)) + 1}%) to {int(m.group(2)) + 1}%", q)
    elif re.search(r"\d to \d+(?:\.\d+)?%", q):                         # (2022-2026) '3.5 to 4%'
        q = re.sub(r"(\d+(?:\.\d+)?) to (\d+(?:\.\d+)?)%", lambda m: f"{up(m.group(1))} to {up(m.group(2))}%", q, count=1)
    elif re.search(r"approximately \d+%", q):                            # (2022-2026) 'approximately 10%'
        q = re.sub(r"approximately (\d+)%", lambda m: f"approximately {up(m.group(1))}%", q)
    elif re.search(r"growth of \d+% and", q):                            # (2022-2026) a point beside an EPS growth range
        q = re.sub(r"growth of (\d+)% and", lambda m: f"growth of {up(m.group(1))}% and", q, count=1)
    elif re.search(r"\d+% - \d+%", q):                                   # (2022-2026) the 2023 investor conference row '11% - 13%'
        q = re.sub(r"(\d+)% - (\d+)%", lambda m: f"{up(m.group(1))}% - {up(m.group(2))}%", q, count=1)
    elif re.search(r"\d% to -?\d", q):                                   # (2018-2021) '6% to 8%': one substitution per quote
        q = re.sub(r"(-?\d+(?:\.\d+)?)% to (-?\d+(?:\.\d+)?)%", lambda m: f"{up(m.group(1))}% to {up(m.group(2))}%", q)
    else:                                                                 # (2018-2021) a point: 'of 6% for', 'to 11%'
        q = re.sub(r"\b(of|to) (\d+)%", lambda m: f"{m.group(1)} {up(m.group(2))}%", q)
    g["rev_growth"], g["quote"] = new, q


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["eps_guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} EPS range of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: bump_range(f["eps_guides"][i], "eps_guide", "{:.2f}")))
for i, g in enumerate(facts0["adj_eps_guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} adjusted EPS range of {g['published']} ({g['doc']}), +$0.10 (display only)", g["published"],
                   lambda f, i=i: bump_range(f["adj_eps_guides"][i], "eps_adj", "${:.2f}")))
for i, g in enumerate(facts0["rev_guides"]):
    if inside(g):
        cs.append((f"{g['quarter'] or 'FY' + str(g['fy'])} internal growth guide of {g['published']} ({g['doc']}), +1pt", g["published"],
                   lambda f, i=i: bump_rev(f["rev_guides"][i])))
for i, r in enumerate(facts0["restatements"]):
    if inside(r):
        cs.append((f"restatement of {r['published']} ({r['doc']}), its EPS +0.01", r["published"],
                   lambda f, i=i: f["restatements"][i]["eps"].update({y: e + 0.01 for y, e in f["restatements"][i]["eps"].items()})))
for i, w in enumerate(facts0.get("withdrawals", [])):   # (2018-2021) the withdrawal removed
    if inside(w):
        cs.append((f"FY{w['fy']} withdrawal of {w['published']} removed", w["published"], lambda f, i=i: f["withdrawals"].pop(i)))
for i, x in enumerate(facts0["listings"]):        # (2022-2026) a change of listing removed
    if inside(x):
        cs.append((f"{x['exchange']}: {x['symbol']} listing of {x['published']} removed", x["published"], lambda f, i=i: f["listings"].pop(i)))
for i, w in enumerate(facts0["guide_words"]):
    if inside(w):
        cs.append((f"FY{w['fy']} {w['about']} words of {w['published']} removed", w["published"], lambda f, i=i: f["guide_words"].pop(i)))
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
print(f"FISV {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
