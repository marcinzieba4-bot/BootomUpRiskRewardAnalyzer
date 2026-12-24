#!/usr/bin/env python3
"""ORLY controls, 2008-2009 or the range given (retro/README.md, "ORLY"): alter one value of each fact published in the range and check that no
model dated before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/orly/controls_orly.py                              # facts of 2007-2009
    python3 retro/generators/orly/controls_orly.py 2010-01-01 2013-12-31
    python3 retro/generators/orly/controls_orly.py 2014-01-01 2017-12-31        # also each vintage's ECOMMERCE reading, from the later of its date and the theme's
    python3 retro/generators/orly/controls_orly.py 2018-01-01 2021-12-31        # also its EV and CRYPTO readings and its risk factors on a live theme (events)
    python3 retro/generators/orly/controls_orly.py 2022-01-01 2026-12-18        # also its GENAI and GLP1 readings and the stock split (its ratio, from the effective day)

A print's control alters its comparable store sales and its quarter EPS (build_orly.py's check_print re-derives every rate from the raw
figures), a Q4 print's also its full-year revenue; a vintage's its last year's EPS; a guide's its range, or its words, and its
revenue and margin ranges; a step of the CSK Auto purchase and a repurchase authorization their text.
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_orly as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2007-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ORLY"), load_series("^GSPC")
dates = weekly_dates(max(START, "2008-01-01") if START != "2014-01-01" else "2014-01-06", END, sorted(raw), facts0["prints"])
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
                  lambda f, i=i: f["prints"][i].update(comps_pct=f["prints"][i]["comps_pct"] + 0.1, eps_q=f["prints"][i]["eps_q"] + 0.01)))
        if p.get("fy_actual"):
            C.append((f"{p['quarter']} full-year revenue", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01})))
        if "theme_reads" in v and any(d >= max(v["published"], "2015-01-01") for d in dates):
            C.append((f"{v['fy_label']} vintage, its ECOMMERCE reading", max(v["published"], "2015-01-01"),
                      lambda f, i=i: f["history_vintages"][i]["theme_reads"].update(ECOMMERCE=f["history_vintages"][i]["theme_reads"]["ECOMMERCE"] + " CTRL")))
        for k, live in (("EV", "2020-01-01"), ("CRYPTO", "2020-10-21"), ("GENAI", "2022-11-30"), ("GLP1", "2023-08-08")):
            later = next((x["published"] for x in facts0["history_vintages"] if x["published"] > v["published"]), "2099-01-01")
            if k in v.get("theme_reads", {}) and any(max(v["published"], live) <= d < later for d in dates):
                C.append((f"{v['fy_label']} vintage, its {k} reading", max(v["published"], live),
                          lambda f, i=i, k=k: f["history_vintages"][i]["theme_reads"].update({k: f["history_vintages"][i]["theme_reads"][k] + " CTRL"})))
for i, e in enumerate(facts0["events"]):
    if inside(e):
        C.append((f"{e['doc']}, its risk factor on {e['theme']}", e["published"], lambda f, i=i: f["events"][i].update(risk_quote=f["events"][i]["risk_quote"] + " CTRL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        k = next(k for k in ("eps_guide", "fy_words") if k in g)
        C.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']}, {k})", g["published"],
                  lambda f, i=i, k=k: f["guides"][i].update({k: f["guides"][i][k] + " CTRL" if k == "fy_words" else [x + 0.1 for x in f["guides"][i][k]]})))
        for k in ("rev_guide_usd_b", "op_margin_guide_pct"):
            if k in g:
                C.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']}, {k})", g["published"],
                          lambda f, i=i, k=k: f["guides"][i].update({k: [x + 0.1 for x in f["guides"][i][k]]})))
for i, d in enumerate(facts0.get("capital", [])):
    if inside(d):
        C.append((f"repurchase authorization of {d['published']}, its text", d["published"], lambda f, i=i: f["capital"][i].update(text=f["capital"][i]["text"] + " CTRL")))
for i, d in enumerate(facts0["deal"]):
    if inside(d):
        C.append((f"step of {d['published']}, its text", d["published"], lambda f, i=i: f["deal"][i].update(text=f["deal"][i]["text"] + " CTRL")))
for i, d in enumerate(facts0.get("splits", [])):
    if inside(d):
        C.append((f"split effective {d['effective']}, its ratio", d["effective"], lambda f, i=i: f["splits"][i].update(ratio=f["splits"][i]["ratio"] + 1)))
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
