#!/usr/bin/env python3
"""VST model controls (retro/README.md, "VST 2020-2023"): alter one value of each dated fact a model reads and check that no model dated
before its publication changes, and say whether the first weekly date on or after it does. In memory and a temporary folder; nothing in the
repository changes. (The gate's own controls, 2008-2019, are controls_vst.py.)

    python3 retro/generators/vst/controls_vst_models.py [START END]     # default 2020-01-01 2023-12-31
    python3 retro/generators/vst/controls_vst_models.py 2023-11-01 2026-12-11   # the 2024-2026 range (retro/README.md, "VST 2024-2026")

build_vst.py's check_print re-derives every rate from a print's raw figures, so a print's control raises its Retail Adjusted EBITDA by
$10 million and re-derives the Retail growth; a vintage's control raises its last year's revenue and its last kept year's EPS, and alters
its mines sentence; an earnings guide's control raises its net income range by $10 million (re-deriving its loss flag); guide words, an
event and a company name alter their text; a dividend sets its rate to 0.99. Only the facts published from START to END are controlled.
From 2024 a print's 10-Q or 10-K comes after its release, so a second control on such a print raises its 10-Q EPS (or, for a Q4, its
diluted shares) and is dated by that filing, not the release ("VST 2024-2026").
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
import build_vst as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2020-01-01", "2023-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("VST"), load_series("^GSPC")
vst = B.trading_days("VST")
dates = [d for d in weekly_dates(max(START, B.MODEL_FROM), END, sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in vst.items() if k <= d})]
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


def retail(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["retail_m"] += 10.0
    a, b = r["retail_prior_m"], r["retail_m"]
    p["retail_pct"] = round(round((b - a) / abs(a) * 100, 2), 1) if a else None
    a, b = r["ongoing_prior_m"] - r["retail_prior_m"], r["ongoing_m"] - r["retail_m"]
    p["gen_pct"] = round(round((b - a) / abs(a) * 100, 2), 1) if a else None


def guide(f, i):
    g = f["ni_guides"][i]
    g["ni_m"] = [x + 10.0 for x in g["ni_m"]]
    g["loss"] = sum(g["ni_m"]) / 2 - 4 * g["pref_q_m"] <= 0


C = []
inrange = lambda pub: START <= pub <= END
for i, p in enumerate(facts0["prints"]):
    if inrange(p["published"]):
        C.append((f"{p['quarter']} print, its Retail Adjusted EBITDA", p["published"], lambda f, i=i: retail(f, i)))
for i, p in enumerate(facts0["prints"]):
    fpub = facts0["sources"][p["filing_source"]]["published"]
    if inrange(fpub) and fpub > p["published"]:
        k = "eps_q" if p["q"] != 4 else "dil_sh_m"
        C.append((f"{p['quarter']} print, its {'10-Q EPS' if k == 'eps_q' else '10-K diluted shares'} (the filing of {fpub})", fpub,
                  lambda f, i=i, k=k: f["prints"][i]["raw"].update({k: f["prints"][i]["raw"][k] + 1.0})))
for i, v in enumerate(facts0["history_vintages"]):
    if "eps_normalized" not in v or not inrange(v["published"]):
        continue
    y, k = max(v["revenue_usd_b"]), max(v["eps_normalized"])
    C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
              lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.05})))
    C.append((f"{v['fy_label']} vintage, its {k} EPS", v["published"],
              lambda f, i=i, k=k: f["history_vintages"][i]["eps_normalized"].update({k: f["history_vintages"][i]["eps_normalized"][k] + 0.01})))
    C.append((f"{v['fy_label']} vintage, its mines sentence", v["published"],
              lambda f, i=i: f["history_vintages"][i].update(mines_quote=f["history_vintages"][i]["mines_quote"] + " CTRL")))
for i, g in enumerate(facts0["ni_guides"]):
    if inrange(g["published"]):
        C.append((f"earnings guide of {g['published']} ({g['source']}, FY{g['fy']})", g["published"], lambda f, i=i: guide(f, i)))
for i, w in enumerate(facts0["guide_words"]):
    if inrange(w["published"]):
        C.append((f"guide words of {w['published']} ({w['source']})", w["published"],
                  lambda f, i=i: f["guide_words"][i].update(quote=f["guide_words"][i]["quote"] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inrange(d["published"]):
        C.append((f"dividend of {d['published']} ({d['source']})", d["published"], lambda f, i=i: f["dividends"][i].update(per_share_q=0.99)))
for i, e in enumerate(facts0["events"]):
    if inrange(e["published"]):
        C.append((f"{e['kind']} event of {e['published']} ({e['source']})", e["published"],
                  lambda f, i=i: f["events"][i].update(quote=f["events"][i]["quote"] + " CTRL")))
for i, n in enumerate(facts0["company_names"]):
    if inrange(n["published"]):
        C.append((f"company name of {n['published']} ({n['source']})", n["published"],
                  lambda f, i=i: f["company_names"][i].update(company=f["company_names"][i]["company"] + " CTRL")))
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
