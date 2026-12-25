#!/usr/bin/env python3
"""Controls for the FDX series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of the range,
and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it changes (a fact
that changes nothing is 'inert').

    python3 retro/generators/fdx/controls_fdx.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's revenue is raised 10% with every derived field re-derived; each Q4 print's full-year EPS, and its restatement of the year before,
$0.01; each vintage's last-year EPS and revenue; each EPS range $0.10; each quarter guide's words; each dividend to $0.99 a quarter. The
controls run in four processes. A range guided as growth is raised two points; an altered EPS of the year it grows from carries into the base.
The defaults are 2008-2009; for 2010-2013: --from 2010-01-01 --to 2013-12-31 --start 2010-01-04 --end 2013-12-31;
for 2014-2017: --from 2014-01-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31;
for 2018-2021: --from 2018-01-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31. From fiscal 2019 a revenue guide is raised two points and its margin one;
a suspended EPS forecast is dropped to words; any other statement gets other words. For 2022-2026: --from 2022-01-01 --to 2026-12-18 --start 2022-01-03 --end 2026-12-18.
A revenue guide without a margin is raised two points; words about revenue get other words; the last fiscal year's months of a calendar recast get another EPS.
"""
import argparse
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_fdx as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--only", help="a regular expression on the controls' names: run a part of them")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])


def build_all(f):
    with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
        return {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}


def bump_print(p):
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] * 1.1, 6)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1), opm=mg(r["oi_m"], r["rev_m"]),
             opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1))


def apply(f, c):
    k, i = c
    x = f[{"print": "prints", "q4": "prints", "prior": "prints", "vintage": "history_vintages", "transition": "history_vintages", "guide": "eps_guides", "quarter": "quarter_guides", "div": "dividends", "other": "guides"}[k]][i]
    if k == "print":
        bump_print(x)
    elif k == "q4":
        x["fy_actual"]["eps"] += 0.01
    elif k == "prior":
        x["fy_actual"]["prior_eps"]["eps"] += 0.01
    elif k == "vintage":
        y = max(x["eps_normalized"])
        # the EPS a growth guide of an earlier release rests on must stay equal to it: the year before is altered instead
        x["eps_normalized"][str(int(y) - 1) if any("eps_growth" in g and g["fy"] == int(y) + 1 for g in f["eps_guides"]) else y] += 0.01
        x["revenue_usd_b"][y] += 0.5
        # a restatement of that year by a later release states the figure it replaces
        for p in f["prints"]:
            b = p.get("fy_actual", {}).get("prior_eps")
            if b and str(b["fy"]) == y and x is [v for v in f["history_vintages"] if v["published"] < p["published"]][-1]:     # (a recast between them replaces it)
                b["was"] = x["eps_normalized"][y]
    elif k == "transition":
        x["transition_eps"]["eps"] += 1.0
    elif k == "guide":
        if "eps_growth" in x:
            x["eps_growth"] = [v + 2 for v in x["eps_growth"]]
        else:
            x["eps_guide"] = [v + 0.10 for v in x["eps_guide"]]
    elif k == "quarter":
        x["quote"] = "ALTERED"
    elif k == "other":
        if "rev_growth" in x:
            x["rev_growth"] = [v + 2 for v in x["rev_growth"]]
            if "op_margin" in x:
                x["op_margin"] += 1
        elif "rev_words" in x:
            x["quote"] = "ALTERED"
        else:
            x.update(quote="ALTERED", eps_status="words")
    else:
        x["quarterly"] = 0.99


def rebase(f):
    """A range guided as growth keeps the altered EPS of the year it grows from (the builder refuses any other base)."""
    for g in f["eps_guides"]:
        if "eps_growth" in g:
            y = str(g["fy"] - 1)
            base = [v["eps_normalized"][y] for v in f["history_vintages"] if y in v["eps_normalized"]] + [p["fy_actual"]["eps"] for p in f["prints"] if p.get("fy_actual", {}).get("fy") == g["fy"] - 1]
            new = next((b for b in base if b != g["eps_growth_base"]), g["eps_growth_base"])
            for v in f["history_vintages"]:
                if y in v["eps_normalized"]:
                    v["eps_normalized"][y] = new
            for p in f["prints"]:
                if p.get("fy_actual", {}).get("fy") == g["fy"] - 1:
                    p["fy_actual"]["eps"] = new
            g["eps_growth_base"], g["eps_guide"] = new, [round(new * (1 + x / 100), 3) for x in g["eps_growth"]]


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], ("print", i)))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, its FY{p['fy'] % 100:02d} EPS +$0.01", p["published"], ("q4", i)))
            if "prior_eps" in p["fy_actual"]:
                cs.append((f"{p['quarter']} print, its restated FY{p['fy'] % 100 - 1:02d} EPS +$0.01", p["published"], ("prior", i)))
for key, name in (("history_vintages", "vintage"), ("eps_guides", "guide"), ("quarter_guides", "quarter"), ("dividends", "div"), ("guides", "other")):
    for i, x in enumerate(facts0[key]):
        if inside(x):
            cs.append((f"{name} {x.get('fy_label', x.get('doc', ''))}".strip(), x["published"], (name, i)))
            if "transition_eps" in x:
                cs.append((f"transition EPS of {x['fy_label']}", x["published"], ("transition", i)))
if a.only:
    cs = [c for c in cs if re.search(a.only, c[0])]


def one(c):
    f = copy.deepcopy(facts0)
    apply(f, c[2])
    rebase(f)
    return build_all(f)


if __name__ == "__main__":
    base = build_all(facts0)
    bad = live = 0
    with mp.Pool(4) as pool:
        for (name, pub, _), r in zip(cs, pool.imap(one, cs)):
            ch = [d for d in dates if r[d] != base[d]]
            early = [d for d in ch if d < pub]
            first = min((d for d in dates if d >= pub), default=None)
            bad += bool(early)
            live += bool(ch)
            print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; before publication {len(early)}; "
                  f"first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}", flush=True)
    print(f"FDX {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, {bad} change an earlier date")
    sys.exit(1 if bad else 0)
