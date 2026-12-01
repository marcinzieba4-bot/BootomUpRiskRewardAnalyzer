#!/usr/bin/env python3
"""MRNA model controls (retro/README.md, "MRNA 2022-2026"): alter one value of each dated fact a model reads and check that no model dated
before its publication changes, and say whether the first weekly date on or after it does. In memory and a temporary folder; nothing in the
repository changes. (The gate's own controls, 2008-2021, are controls_mrna.py.)

    python3 retro/generators/mrna/controls_mrna_models.py [START END]     # default 2022-01-01 2026-11-27

build_mrna.py's check_print re-derives every rate from a print's raw figures, so a print's control raises its R&D expense by $10 million
and re-derives the R&D growth and the operating expense gap (a Q4 print: also its full-year diluted shares, which enter the history until
the 10-K); a vintage's control raises its last year's revenue and its last kept year's EPS, and alters its no-dividend and AI sentences;
a guide with a field moves its dollar range or growth range by one step; a guide statement with no field alters its quote (it reaches a
model only as the later words in the guide line); an event alters its quote. Only the facts published from START to END are controlled.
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
import build_mrna as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2022-01-01", "2026-11-27")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MRNA"), load_series("^GSPC")
mrna = B.trading_days("MRNA")
dates = [d for d in weekly_dates(max(START, B.MODEL_FROM), END, sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in mrna.items() if k <= d})]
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


def rd(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["rd_m"] += 10.0
    p["rd_pct"] = round(round((r["rd_m"] / r["rd_prior_m"] - 1) * 100, 2), 1)
    p["opex_gap_pp"] = round(round(((r["rd_m"] + r["sga_m"]) / (r["rd_prior_m"] + r["sga_prior_m"]) - 1) * 100
                                   - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1)
    if p.get("fy_actual"):
        p["fy_actual"]["diluted_shares_m"] += 1.0


C = []
inrange = lambda pub: START <= pub <= END
for i, p in enumerate(facts0["prints"]):
    if inrange(p["published"]):
        C.append((f"{p['quarter']} print, its R&D" + (" and full-year diluted shares" if p.get("fy_actual") else ""), p["published"],
                  lambda f, i=i: rd(f, i)))
for i, v in enumerate(facts0["history_vintages"]):
    if "eps_normalized" not in v or not inrange(v["published"]):
        continue
    y, k = max(v["revenue_usd_b"]), max(v["eps_normalized"])
    C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
              lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.05})))
    C.append((f"{v['fy_label']} vintage, its {k} EPS", v["published"],
              lambda f, i=i, k=k: f["history_vintages"][i]["eps_normalized"].update({k: f["history_vintages"][i]["eps_normalized"][k] + 0.01})))
    for q in ("no_dividend_quote", "ai_quote", "season_quote"):
        if v.get(q):
            C.append((f"{v['fy_label']} vintage, its {q}", v["published"],
                      lambda f, i=i, q=q: f["history_vintages"][i].update({q: f["history_vintages"][i][q] + " CTRL"})))
for i, g in enumerate(facts0["guides"]):
    if not inrange(g["published"]):
        continue
    if g["field"] and "usd_b" in g:
        fn = lambda f, i=i: f["guides"][i].update(usd_b=[round(x + 0.1, 3) for x in f["guides"][i]["usd_b"]])
    elif g["field"]:
        fn = lambda f, i=i: f["guides"][i].update(growth_pct=[x + 1.0 for x in f["guides"][i]["growth_pct"]])
    else:
        fn = lambda f, i=i: f["guides"][i].update(quote=f["guides"][i]["quote"] + " CTRL")
    C.append((f"guide of {g['published']} ({g['source']}, FY{g['fy']}{', no field' if not g['field'] else ''})", g["published"], fn))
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
