#!/usr/bin/env python3
"""Controls for the TDG series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/tdg/controls_tdg.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/tdg/controls_tdg.py --from 2010-01-01 --to 2013-12-31 --start 2009-01-01 --end 2013-12-31 --shard 1/4    # .. 4/4
    python3 retro/generators/tdg/controls_tdg.py --from 2014-01-01 --to 2017-12-31 --start 2013-06-01 --end 2017-12-31 --shard 1/4    # .. 4/4
    python3 retro/generators/tdg/controls_tdg.py --from 2018-01-01 --to 2021-12-31 --start 2017-06-01 --end 2021-12-31 --shard 1/4    # .. 4/4
    python3 retro/generators/tdg/controls_tdg.py --from 2022-01-01 --to 2026-12-18 --start 2021-06-01 --end 2026-12-18 --shard 1/4    # .. 4/4

Each print's net sales are raised 10% with every derived field re-derived, each Q4 print's full-year EPS by $0.01, each vintage's last-year EPS
and net sales, each guide's EPS range by $0.10, its net sales guide by $50M and its margin guide by a point (each field alone), and each capital event's text, and a withdrawal's
words, are changed.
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
import build_tdg as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--shard", default="1/1", help="i/n: every nth control, starting with the ith (parallel parts)")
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
    r["sales_k"] = round(r["sales_k"] * 1.1, 3)
    sh = lambda x, s: round(x / s * 100 + 0.0, 2)
    s, s0 = r["sales_k"], r["sales_prior_k"]
    p.update(sales_m=round(s / 1000, 3), sales_pct=round((s / s0 - 1) * 100 + 0.0, 1))
    for lv, bp, k in (("ebitda_m", "ebitda_bp", "ebitda"), ("gm", "gm_bp", "gp"), ("int_share", "int_bp", "int")):
        p.update({lv: sh(r[f"{k}_k"], s), bp: round((sh(r[f"{k}_k"], s) - sh(r[f"{k}_prior_k"], s0)) * 100, 1)})


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("organic_later"):
            cs.append((f"{p['quarter']} organic growth from the 10-Q, +5 points", p["organic_later"]["published"],
                       lambda f, i=i: f["prints"][i]["organic_later"].update(pct=f["prints"][i]["organic_later"]["pct"] + 5)))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:
            cs.append((f"{p['quarter']} print, the reason its year is excluded", p["published"], lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="ALTERED")))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and net sales +$50M", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.05}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g["eps_guide"]:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[x + 0.10 for x in f["guides"][i]["eps_guide"]])))
    if inside(g) and g["rev_guide_usd_b"]:
        cs.append((f"FY{g['fy']} sales guide of {g['published']} ({g['doc']}), +$50M", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[x + 0.05 for x in f["guides"][i]["rev_guide_usd_b"]])))
    if inside(g) and g.get("margin_guide"):
        cs.append((f"FY{g['fy']} margin guide of {g['published']} ({g['doc']}), +1 point", g["published"], lambda f, i=i: f["guides"][i].update(margin_guide=f["guides"][i]["margin_guide"] + 1)))
    if inside(g) and g.get("withdrawn"):
        cs.append((f"FY{g['fy']} guide withdrawn {g['published']} ({g['doc']}), its words", g["published"], lambda f, i=i: f["guides"][i].update(display="ALTERED")))
    if inside(g) and g.get("eps_void"):
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), the reason it is set aside", g["published"], lambda f, i=i: f["guides"][i].update(eps_void="ALTERED")))
for i, c in enumerate(facts0["capital"]):
    if inside(c):
        cs.append((f"capital event: {c['text'][:45]}...", c["published"], lambda f, i=i: f["capital"][i].update(text="ALTERED")))
k, n = map(int, a.shard.split("/"))
cs = cs[k - 1::n]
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
print(f"TDG {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
