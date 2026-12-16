#!/usr/bin/env python3
"""CEG model controls (retro/README.md, "CEG 2024-2026"): alter one value of each dated fact a model reads and check that no model dated
before its publication changes, and say whether the first weekly date on or after it does. In memory and a temporary folder; nothing in
the repository changes. (The gate's own controls, 2008-2023, are controls_ceg.py.)

    python3 retro/generators/ceg/controls_ceg_models.py [START END]     # default 2023-11-01 2026-12-11

build_ceg.py's check_print re-derives every rate from a print's raw figures, so a print's control raises its operating and maintenance
expense by $10 million and re-derives the O&M growth (a Q4 print: also its full-year diluted shares, which enter the history until the
10-K); a vintage's control raises its last year's revenue and its last kept year's EPS, and alters its business sentence and its GENAI
reading; a guide (display only) moves its range by one cent; a dividend raises its quarterly rate by a cent; an event alters its quote.
Only the facts published from START to END are controlled.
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
import build_ceg as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2023-11-01", "2026-12-11")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CEG"), load_series("^GSPC")
cegp = B.trading_days("CEG")
dates = [d for d in weekly_dates(B.MODEL_FROM, "2026-12-11", sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in cegp.items() if k <= d})]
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


def om(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["om_m"] += 10.0
    p["om_pct"] = round(round((r["om_m"] / r["om_prior_m"] - 1) * 100, 2), 1)
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] += 1.0


C = []
inrange = lambda pub: START <= pub <= END
for i, p in enumerate(facts0["prints"]):
    if inrange(p["published"]):
        C.append((f"{p['quarter']} print, its O&M" + (" and full-year diluted shares" if p.get("fy_actual") else ""), p["published"],
                  lambda f, i=i: om(f, i)))
for i, v in enumerate(facts0["history_vintages"]):
    if "eps_normalized" not in v or not inrange(v["published"]):
        continue
    y, k = max(v["revenue_usd_b"]), max(v["eps_normalized"])
    C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
              lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.05})))
    C.append((f"{v['fy_label']} vintage, its {k} EPS", v["published"],
              lambda f, i=i, k=k: f["history_vintages"][i]["eps_normalized"].update({k: f["history_vintages"][i]["eps_normalized"][k] + 0.01})))
    C.append((f"{v['fy_label']} vintage, its business sentence", v["published"],
              lambda f, i=i: f["history_vintages"][i].update(why=f["history_vintages"][i]["why"] + " CTRL")))
    C.append((f"{v['fy_label']} vintage, its GENAI reading", v["published"],
              lambda f, i=i: f["history_vintages"][i]["theme_reads"].update(GENAI=f["history_vintages"][i]["theme_reads"]["GENAI"] + " CTRL")))
for i, g in enumerate(facts0["guides"]):
    if inrange(g["published"]):
        C.append((f"guide of {g['published']} ({g['source']}, FY{g['fy']}, display only)", g["published"],
                  lambda f, i=i: f["guides"][i].update(eps_lo=round(f["guides"][i]["eps_lo"] + 0.01, 2))))
for i, d in enumerate(facts0["dividends"]):
    if inrange(d["published"]):
        C.append((f"dividend of {d['published']} ({d['source']})", d["published"],
                  lambda f, i=i: f["dividends"][i].update(quarterly=round(f["dividends"][i]["quarterly"] + 0.01, 4))))
for i, e in enumerate(facts0["events"]):
    if inrange(e["published"]):
        C.append((f"{e['kind']} event of {e['published']} ({e['source']})", e["published"],
                  lambda f, i=i: f["events"][i].update(quote=f["events"][i]["quote"] + " CTRL")))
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
