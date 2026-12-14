#!/usr/bin/env python3
"""KKR model controls (retro/README.md, "KKR"): alter one value of each dated fact a model reads and check that no model dated before its
publication changes, and say whether the first weekly date on or after it does. In memory and a temporary folder; nothing in the
repository changes. (The gate's own test is firewall.py's KKR block.)

    python3 retro/generators/kkr/controls_kkr.py [START END]     # default 2010-01-01 2013-12-31

build_kkr.py's check_print re-derives every rate from a print's raw figures, so a print's control raises its GAAP fees by $1 million and
re-derives the fees growth (a Q4 print: also its full-year EPS by $0.01 and its full-year diluted units by one million); a vintage's
control raises its last year's fees and alters its durability sentence (the first vintage's figures are rule T's, frozen and checked by
the builder: its durability words only); a distribution's control alters its quarterly rate; a repurchase program's control (2014-2017)
alters its authorized total (2018-2021: its available amount; 2022-2026: its increase); a 2018-2021 vintage's control also alters its CRYPTO
reading and no-guidance sentence, and the successor registrant's its quote; a 2022-2026 vintage's also its GENAI reading and
ENERGY_TRANSITION watch quote. Only the facts published from START to END are controlled.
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
import build_kkr as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2010-01-01", "2013-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("KKR"), load_series("^GSPC")
kkr = B.trading_days("KKR")
dates = [d for d in weekly_dates("2008-01-01", min(END, B.LAST_BUILT), sorted(spx), facts0["prints"])
         if not B.gate(d, facts0, {k: c for k, c in kkr.items() if k <= d})]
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


def fees(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["fees_k"] += 1000.0
    p["fees_pct"] = round(round((r["fees_k"] / r["fees_prior_k"] - 1) * 100, 2), 1)
    p["fees_b"] = round(r["fees_k"] / 1e6, 4)
    if p.get("fy_actual"):
        p["fy_actual"]["eps_gaap"] = round(p["fy_actual"]["eps_gaap"] + 0.01, 2)
        p["fy_actual"]["diluted_units_m"] += 1.0


C = []
inrange = lambda pub: START <= pub <= END
for i, p in enumerate(facts0["prints"]):
    if inrange(p["published"]):
        C.append((f"{p['quarter']} print, its fees" + (" and full-year EPS and diluted units" if p.get("fy_actual") else ""),
                  p["published"], lambda f, i=i: fees(f, i)))
for i, v in enumerate(facts0["history_vintages"]):
    if not inrange(v["published"]):
        continue
    y = max(v["periods"], key=int)
    if i > 0:
        C.append((f"{v['fy_label']} vintage, its {y} fees and EPS", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["periods"][y].update(
                      revenue_k=f["history_vintages"][i]["periods"][y]["revenue_k"] + 50000,
                      eps_gaap=round(f["history_vintages"][i]["periods"][y]["eps_gaap"] + 0.01, 2))))
    C.append((f"{v['fy_label']} vintage, its durability sentence", v["published"],
              lambda f, i=i: f["history_vintages"][i]["durability_quotes"].__setitem__(0, f["history_vintages"][i]["durability_quotes"][0] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inrange(d["published"]):
        C.append((f"distribution or dividend of {d['published']} ({d['source']})", d["published"],
                  lambda f, i=i: f["dividends"][i].update(per_unit_q=0.99)))
for i, b in enumerate(facts0.get("buyback_programs", [])):     # KKR 2014-2017: the unit repurchase authorizations
    if inrange(b["published"]):
        C.append((f"repurchase program of {b['published']} ({b['source']})", b["published"],
                  lambda f, i=i: f["buyback_programs"][i].update(**next({k: 99999} for k in ("available_m", "increase_m", "auto_increase_m",
                                                                                               "total_m") if k in f["buyback_programs"][i]
                                                                       or k == "total_m"))))
for i, v in enumerate(facts0["history_vintages"]):     # KKR 2018-2021: a vintage's theme readings and no-guidance sentence
    if inrange(v["published"]) and "no_guide_quote" in v:
        C.append((f"{v['fy_label']} vintage, its CRYPTO reading and no-guidance sentence", v["published"],
                  lambda f, i=i: f["history_vintages"][i].update(no_guide_quote="CTRL", theme_reads={**f["history_vintages"][i]["theme_reads"],
                                                                                                      "CRYPTO": "CTRL"})))
for i, x in enumerate(facts0.get("successor_issuers", [])):     # KKR 2018-2021: the conversion's successor registrant
    if inrange(x["published"]):
        C.append((f"successor registrant of {x['published']} ({x['source']})", x["published"],
                  lambda f, i=i: f["successor_issuers"][i].update(quote="CTRL")))
for i, v in enumerate(facts0["history_vintages"]):     # KKR 2022-2026: a vintage's GENAI reading and ENERGY_TRANSITION watch quote
    if inrange(v["published"]) and "GENAI" in v.get("theme_reads", {}):
        C.append((f"{v['fy_label']} vintage, its GENAI reading" + (" and ENERGY_TRANSITION watch quote" if "et_watch_quote" in v else ""),
                  v["published"], lambda f, i=i: f["history_vintages"][i].update(
                      theme_reads={**f["history_vintages"][i]["theme_reads"], "GENAI": "CTRL"},
                      **({"et_watch_quote": "CTRL"} if "et_watch_quote" in f["history_vintages"][i] else {}))))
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
