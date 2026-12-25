#!/usr/bin/env python3
"""TJX controls, 2008-2009 or the range given (retro/README.md, "TJX"): alter one value of each fact published in the range and check that no
model dated before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/tjx/controls_tjx.py                              # facts of 2007-2009
    python3 retro/generators/tjx/controls_tjx.py 2010-01-04 2013-12-31        # the range 2010-2013
    python3 retro/generators/tjx/controls_tjx.py 2014-01-06 2017-12-31        # the range 2014-2017
    python3 retro/generators/tjx/controls_tjx.py 2018-01-01 2021-12-31        # the range 2018-2021

A print's control alters its comparable store sales and its quarter EPS (build_tjx.py's check_print re-derives every rate from the raw
figures), a Q4 print's also its full-year revenue and its restated prior year; a vintage's its last year's EPS; a guide's its figure, its words and its next-quarter range; a dividend's its rate; a split's its ratio
(it acts from the split's first trading day, not from its announcement); a theme event's its words (from the theme's live date).
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tjx as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2007-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TJX"), load_series("^GSPC")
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


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print, its comparable store sales and EPS", p["published"],
                  lambda f, i=i: f["prints"][i].update(comps_pct=(f["prints"][i]["comps_pct"] or 0) + 0.1, eps_q=f["prints"][i]["eps_q"] + 0.01)))
        if p.get("fy_actual"):
            if p.get("restates"):
                C.append((f"{p['quarter']} restatement of the year before", p["published"],
                          lambda f, i=i: [x.update(eps_normalized=x["eps_normalized"] + 0.01) for x in f["prints"][i]["restates"].values()]))
            C.append((f"{p['quarter']} full-year revenue", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        for k in [k for k in ("eps_guide", "fy_words") if k in g]:
            C.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']}, {k})", g["published"],
                  lambda f, i=i, k=k: f["guides"][i].update({k: f["guides"][i][k] + " CTRL" if isinstance(f["guides"][i][k], str) else [x + 0.1 for x in f["guides"][i][k]]})))
        if "rev_words" in g:
            C.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']}, rev_words)", g["published"], lambda f, i=i: f["guides"][i].update(rev_words=f["guides"][i]["rev_words"] + " CTRL")))
        if "withdrawn" in g:
            C.append((f"FY{g['fy']} guide of {g['published']}, its withdrawal", g["published"], lambda f, i=i: f["guides"][i].pop("withdrawn")))
        if "q_eps_guide" in g:
            C.append((f"{g['q_eps_guide']['quarter']} EPS range of {g['published']}", g["published"], lambda f, i=i: f["guides"][i]["q_eps_guide"].update(range=[0.01, 0.02])))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend record of {d['published']} (${d['quarterly']} a quarter)", d["published"],
                  lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.01)))
for i, x in enumerate(facts0.get("splits", [])):
    if inside(x):
        C.append((f"split effective {x['effective']}, its ratio", x["published"], lambda f, i=i: f["splits"][i].update(ratio=3)))
for i, e in enumerate(facts0["events"]):
    if inside(e):                                  # it acts from the theme's live date, not before (retro/taxonomy_eras.json)
        C.append((f"{e['theme']} event of the {e['doc']}", e["published"], lambda f, i=i: f["events"][i].update(risk_short=f["events"][i]["risk_short"] + " CTRL")))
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
