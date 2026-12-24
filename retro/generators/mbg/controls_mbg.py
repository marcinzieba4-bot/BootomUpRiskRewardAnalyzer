#!/usr/bin/env python3
"""Controls for the MBG series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date of
the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or after it
does (a fact that changes nothing is 'inert').

    python3 retro/generators/mbg/controls_mbg.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's Group EBIT is raised EUR 100M and its car unit sales by 10,000 (margins and growth re-derived); each vintage's last-year EPS is
raised 0.01 and its dividend set to 9.99; each outlook's words are replaced; the 2007 revenue figure is raised EUR 5 billion.
From 2018 also a spin-off's business line and each theme reading; from 2022 a new company name and a later note on the spin-off.
PART=k/n runs every nth control.
"""
import argparse
import contextlib
import copy
import functools
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_mbg as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = [d for d in B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"]) if not B.refused(d, facts0)]
tmp = tempfile.mkdtemp()
for _f in ("chart", "load_taxonomy"):                                  # the same files on every build: decode them once (no builder changes them)
    setattr(B.retro_tool, _f, functools.lru_cache(maxsize=None)(getattr(B.retro_tool, _f)))


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def ebit(p):
    r = p["raw"]
    r["ebit_m"][0] += 100.0
    e, e0 = (r["ebit_m"][k] / r["revenue_m"][k] * 100 for k in (0, 1))
    p.update(ebit_margin=round(e, 2), ebit_margin_bp=round((e - e0) * 100, 1))


def cars(p):
    x = p["raw"]["cars_units"]
    x[0] += 10000.0
    p["cars_pct"] = round((x[0] / x[1] - 1) * 100 + 0.0, 1)


def revenue_figure(g):
    v = [h for h in facts0["history_vintages"] if h["published"] <= g["published"]][-1]["revenue_eur_b"]
    g["revenue_b"] += 5.0
    g["revenue_growth"] = round((g["revenue_b"] / v[max(v)] - 1) * 100, 1)


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, Group EBIT +100", p["published"], lambda f, i=i: ebit(f["prints"][i])))
        cs.append((f"{p['quarter']} print, car unit sales +10,000", p["published"], lambda f, i=i: cars(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y, n = max(v["eps_normalized"]), f"{v['fy_label']} vintage ({v['sources'][-1]})"
        cs.append((f"{n}, its {y} EPS +0.01", v["published"], lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update(
            {y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
        cs.append((f"{n}, dividend 9.99", v["published"], lambda f, i=i: f["history_vintages"][i].update(dividend_annual=9.99)))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} outlook ({g['doc']}), words replaced", g["published"], lambda f, i=i: f["guides"][i].update(words="CONTROL", doc="CONTROL")))
        if "revenue_growth" in g:
            cs.append((f"FY{g['fy']} revenue figure ({g['doc']}), +5 billion", g["published"], lambda f, i=i: revenue_figure(f["guides"][i])))
for i, x in enumerate(facts0["distributions"]):                        # (MBG 2018-2021) a spin-off shows from its first day, not from its source's
    if inside(x):
        cs.append((f"spin-off ({x['name']}), its business line replaced", x["effective"], lambda f, i=i: f["distributions"][i].update(business_line="CONTROL")))
for i, x in enumerate(facts0["theme_readings"]):
    if inside(x) and x["published"] >= "2018-01-01":
        t = max(x["published"], {"EV": "2020-01-01", "CRYPTO": "2020-10-21", "GENAI": "2022-11-30", "GLP1": "2023-08-08"}.get(x["theme"], ""))
        cs.append((f"{x['theme']} reading ({x['source']}), words replaced", t, lambda f, i=i: f["theme_readings"][i].update(text="CONTROL")))
for i, x in enumerate(facts0["company_names"]):                        # (MBG 2022-2026) the new name, and what a later report says of the spin-off
    if inside(x):
        cs.append((f"new name ({x['source']}), replaced", x["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL", listed_symbol="CONTROL")))
for i, x in enumerate(facts0.get("distribution_notes", [])):
    if inside(x):
        cs.append((f"spin-off note ({x['source']}), replaced", x["published"], lambda f, i=i: f["distribution_notes"][i].update(note="CONTROL")))
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]
cs = cs[PART[0]::PART[1]]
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
print(f"MBG {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
