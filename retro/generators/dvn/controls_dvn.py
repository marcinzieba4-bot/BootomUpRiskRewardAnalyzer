#!/usr/bin/env python3
"""DVN controls, 2008-2009 or the range given (retro/README.md, "DVN"): alter one value of each fact published in the range and check that no
model dated before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/dvn/controls_dvn.py                              # 2008-2009
    python3 retro/generators/dvn/controls_dvn.py 2010-01-01 2013-12-31
    python3 retro/generators/dvn/controls_dvn.py 2014-01-01 2017-12-31
    python3 retro/generators/dvn/controls_dvn.py 2018-01-01 2021-12-31      # or a year at a time, in parallel
    python3 retro/generators/dvn/controls_dvn.py 2022-01-01 2026-12-18

A print's control alters its production and re-derives its rate and the cost per Boe (build_dvn.py's check_print re-derives every rate from the raw
figures; the FCX encoding), a Q4 print's also its full-year revenue; a vintage's last-year revenue, an forecast's quoted text and a
dividend record's rate are altered as they stand.
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dvn as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2007-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DVN"), load_series("^GSPC")
dates = weekly_dates(max(START, "2008-01-01"), END, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(facts):
    out = tempfile.mkdtemp(dir=tmp)
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, facts, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def boe(f, i):
    p = f["prints"][i]
    r = p["raw"]
    if "boe_d" in r:                  # from Q1 2014: the release's daily rate, over the quarter's days
        r["boe_d"] += 100.0
        r["boe_mm"] = round(r["boe_d"] * r["days"] / 1000, 4)
    else:
        r["boe_mm"] += 10.0
    u, u0 = r["loe_m"] / r["boe_mm"], r["loe_prior_m"] / r["boe_prior_mm"]
    p.update(boe_pct=round((r["boe_mm"] / r["boe_prior_mm"] - 1) * 100, 1) + 0.0, loe_boe=round(u, 2), loe_pct=round((u / u0 - 1) * 100, 1) + 0.0)


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print, its production", p["published"], lambda f, i=i: boe(f, i)))
        if p.get("fy_actual"):
            C.append((f"{p['quarter']} full-year revenue", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])
        C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']} forecast of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(display=f["guides"][i]["display"] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend record of {d['published']} (${d['quarterly']} a quarter)", d["published"],
                  lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.01)))
for i, x in enumerate(facts0.get("deals", [])):
    if inside(x):
        C.append((f"deal record of {x['published']} ({x['status']})", x["published"],
                  lambda f, i=i: f["deals"][i].update(text=f["deals"][i]["text"] + " CTRL")))
base = build_all(facts0)


def changed_dates(k):
    f = copy.deepcopy(facts0)
    C[k][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != base[d]]


with multiprocessing.get_context("fork").Pool(4) as pool:
    CHANGED = pool.map(changed_dates, range(len(C)))
bad = 0
first_hit = inert = 0
for (name, pub, fn), changed in zip(C, CHANGED):
    early = [d for d in changed if d < pub]
    first = min((d for d in dates if d >= pub), default=None)
    bad += bool(early)
    if changed and changed[0] == first:
        first_hit += 1
    elif not changed:
        inert += 1
    print(f"{'FAIL' if early else 'ok  '} {name}: {len(changed)} dates changed"
          + (f", {changed[0]} .. {changed[-1]}" if changed else " (inert)") + (f"; EARLY {early}" if early else "")
          + ("" if not changed or changed[0] == first else f"; first change {changed[0]}, first date on or after {first}"))
print(f"{len(C)} controls: {len(C) - bad} change no earlier model; {first_hit} change the first weekly date on or after "
      f"publication, {inert} inert")
shutil.rmtree(tmp)
sys.exit(1 if bad else 0)
