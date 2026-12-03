#!/usr/bin/env python3
"""DOW model controls (retro/README.md, "DOW"): alter one value of each dated fact a model reads and check that no model dated before its
publication changes, and say whether the first weekly date on or after it does. In memory and a temporary folder; nothing in the
repository changes. (The gate's own test is firewall.py's DOW block.)

    python3 retro/generators/dow/controls_dow.py [START END [MODELS_FROM]]     # default 2019-01-01 2021-12-31, every built date
    python3 retro/generators/dow/controls_dow.py 2022-01-01 2026-11-27 2021-10-01   # the 2022-2026 batch, models from 2021-10-01

build_dow.py's check_print re-derives every rate from a print's raw figures, so a print's control raises its cost of sales by $10 million
and re-derives the gross margin and its change (a Q4 print: also its full-year diluted shares, which enter the history until the 10-K);
a vintage's control raises its last year's net sales and its last kept year's EPS, and alters its climate sentence; a dividend's control
alters its quarterly rate; a guide statement with no field alters its quote, and a guide with a field (the 2024 revenue level) its level. Only the facts published from START to END are controlled.
"""
import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dow as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2019-01-01", "2021-12-31")
MODELS_FROM = sys.argv[3] if len(sys.argv) > 3 else B.MODEL_FROM
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DOW"), load_series("^GSPC")
dow = B.trading_days("DOW")
dates = [d for d in weekly_dates(B.MODEL_FROM, END, sorted(spx), facts0["prints"]) if d >= MODELS_FROM
         if not B.gate(d, facts0, {k: c for k, c in dow.items() if k <= d})]
tmp = tempfile.mkdtemp()


def build_all(facts):
    out = os.path.join(tmp, "m")
    res = {}
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, facts, raw, spx, engine, out)
            res[d] = open(os.path.join(out, d, "model.py"), encoding="utf-8").read()
    shutil.rmtree(out, ignore_errors=True)
    return res


def cogs(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["cogs_m"] += 10.0
    gm = lambda s, c: (s - c) / s * 100
    p["gross_margin"] = round(gm(r["rev_m"], r["cogs_m"]), 2)
    p["gross_margin_bp"] = round((gm(r["rev_m"], r["cogs_m"]) - gm(r["rev_prior_m"], r["cogs_prior_m"])) * 100, 1)
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] += 1.0


C = []
inrange = lambda pub: START <= pub <= END
for i, p in enumerate(facts0["prints"]):
    if inrange(p["published"]):
        C.append((f"{p['quarter']} print, its cost of sales" + (" and full-year diluted shares" if p.get("fy_actual") else ""),
                  p["published"], lambda f, i=i: cogs(f, i)))
for i, v in enumerate(facts0["history_vintages"]):
    if not inrange(v["published"]):
        continue
    y, k = max(v["revenue_usd_b"]), max(v["eps_normalized"])
    C.append((f"{v['fy_label']} vintage, its {y} net sales", v["published"],
              lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.05})))
    C.append((f"{v['fy_label']} vintage, its {k} EPS", v["published"],
              lambda f, i=i, k=k: f["history_vintages"][i]["eps_normalized"].update({k: f["history_vintages"][i]["eps_normalized"][k] + 0.01})))
    C.append((f"{v['fy_label']} vintage, its climate sentence", v["published"],
              lambda f, i=i: f["history_vintages"][i].update(climate_quote=f["history_vintages"][i]["climate_quote"] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inrange(d["published"]):
        C.append((f"dividend of {d['published']} ({d['source']})", d["published"],
                  lambda f, i=i: f["dividends"][i].update(per_share_q=0.99)))
for i, g in enumerate(facts0["guides"]):
    if inrange(g["published"]) and not g["field"]:
        C.append((f"guide of {g['published']} ({g['source']}, FY{g['fy']}, no field)", g["published"],
                  lambda f, i=i: f["guides"][i].update(quote=f["guides"][i]["quote"] + " CTRL")))
    elif inrange(g["published"]):
        C.append((f"guide of {g['published']} ({g['source']}, {g['quarter']} revenue level)", g["published"],
                  lambda f, i=i: f["guides"][i].update(level_b=f["guides"][i]["level_b"] + 0.1)))
base = build_all(facts0)
bad = first_hit = inert = 0
for name, pub, fn in C:
    f = copy.deepcopy(facts0)
    fn(f)
    first = min((d for d in dates if d >= pub), default=None)
    r = build_all(f)
    changed = [d for d in r if r[d] != base[d]]
    early = [d for d in changed if d < pub]
    bad += bool(early)
    if first in changed:
        first_hit += 1
    elif not changed:
        inert += 1
    print(f"{'FAIL' if early else 'ok  '} {name} (published {pub}): {len(changed)} dates change"
          + (f", the first date on or after it, {first}, among them" if first in changed else f"; the first date on or after it ({first}) does not")
          + (f"; EARLY {early}" if early else ""), flush=True)
print(f"{len(C)} controls on {len(dates)} dates: {len(C) - bad} change no earlier model; {first_hit} change the first weekly date on or after "
      f"publication, {inert} change none")
shutil.rmtree(tmp)
sys.exit(1 if bad else 0)
