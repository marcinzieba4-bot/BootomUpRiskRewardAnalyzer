#!/usr/bin/env python3
"""DTE 2014-2017 controls (retro/README.md, "DTE"): alter one value of each fact published in the range and check that no model dated
before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/dte/controls_dte_1417.py   (the models of 2013-10-04 to 2017-12-29: the last 2013 quarter and the range)

The generic retro/tools/controls.py alters a print's EPS alone, which build_dte.py's check_print refuses (every rate is re-derived
from the raw figures), so a print's control alters the Electric Utility segment's reported earnings and re-derives the rate (the D
encoding); a Q4 print's full-year EPS and revenue, a vintage's last-year EPS and revenue, a guide's lower bound (the EPS midpoint it
feeds), a basis statement's year and a dividend's rate are altered as they stand.
"""
import contextlib, copy, io, json, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dte as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = "2014-01-01", "2017-12-31"          # every fact published in the 2014-2017 range
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("DTE"), load_series("^GSPC")
dates = weekly_dates("2013-10-01", "2017-12-31", sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(facts):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, facts, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def gen(f, i):
    p = f["prints"][i]
    p["raw"]["elec_m"] += 100.0
    p["elec_pct"] = round(round((p["raw"]["elec_m"] / p["raw"]["elec_prior_m"] - 1) * 100, 2), 1)


def gws(f, i):
    p = f["prints"][i]
    p["raw"]["gwh"] += 1000.0
    p["gwh_pct"] = round(round((p["raw"]["gwh"] / p["raw"]["gwh_prior"] - 1) * 100, 2), 1)


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print, its Electric Utility earnings", p["published"], lambda f, i=i: gen(f, i)))
        C.append((f"{p['quarter']} print, its electric sales" + (" (the 10-Q or 10-K)" if p.get("gwh_source") else ""), p["published"],
                  lambda f, i=i: gws(f, i)))
        if p.get("fy_actual"):
            C.append((f"{p['quarter']} full-year EPS", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.1)))
            C.append((f"{p['quarter']} full-year revenue", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])
        C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.1})))
        C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(eps_lo=f["guides"][i]["eps_lo"] - 0.10)))
for i, b in enumerate(facts0["basis_statements"]):
    if inside(b):
        C.append((f"basis statement of {b['published']} (FY{b['fy']})", b["published"], lambda f, i=i: f["basis_statements"][i].update(fy=1990)))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend of {d['published']}", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
base = build_all(facts0)
bad = 0
first_hit = inert = 0
for name, pub, fn in C:
    f = copy.deepcopy(facts0)
    fn(f)
    r = build_all(f)
    changed = [d for d in dates if r[d] != base[d]]
    early = [d for d in changed if d < pub]
    first = min((d for d in dates if d >= pub), default=None)
    bad += bool(early)
    if changed and changed[0] == first:
        first_hit += 1
    elif not changed:
        inert += 1
    print(f"{'FAIL' if early else 'ok  '} {name}: {len(changed)} dates changed"
          + (f", {changed[0]} .. {changed[-1]}" if changed else " (inert)") + (f"; EARLY {early}" if early else "")
          + ("" if not changed or changed[0] == first else f"; first change {changed[0]}, first date on or after {first}"), flush=True)
print(f"{len(C)} controls: {len(C) - bad} change no earlier model; {first_hit} change the first weekly date on or after "
      f"publication, {inert} inert")
shutil.rmtree(tmp)
sys.exit(1 if bad else 0)
