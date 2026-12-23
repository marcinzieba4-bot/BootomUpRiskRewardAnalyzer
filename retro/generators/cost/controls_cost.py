#!/usr/bin/env python3
"""COST controls (retro/README.md, "COST"): alter one value of each fact published by END and check that no model dated before its publication
changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/cost/controls_cost.py [START END]      # default 2008-01-01 2009-12-31; then 2010-01-04 2013-12-31, 2014-01-06 2017-12-31,
                                                                    # 2018-01-01 2021-12-31, 2022-01-03 2026-12-18
"""
import contextlib, copy, functools, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cost as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

B.fiscal_year = functools.lru_cache(None)(B.fiscal_year)          # pure functions, cached for speed
B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("COST"), load_series("^GSPC")
dates = weekly_dates(START, END, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(facts):
    out = tempfile.mkdtemp(dir=tmp)
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def fees(f, i):          # a print's membership fees and the rate derived from them (check_print re-derives it)
    p = f["prints"][i]
    r = p["raw"]
    r["mf"] += 10000
    p.update(membership_m=round(r["mf"] / 1000, 1),
             membership_pct=round(((r["mf"] + p["adjust"]["mf"]) / (r["mf0"] + p["adjust_prior"]["mf"]) - 1) * 100 + 0.0, 1))


C = []
for i, p in enumerate(facts0["prints"]):
    C.append((f"{p['quarter']} print, membership fees", p["published"], lambda f, i=i: fees(f, i)))
    if p["comps_pct"] is not None:
        C.append((f"{p['quarter']} print, comparable sales", p["published"], lambda f, i=i: f["prints"][i].update(comps_pct=f["prints"][i]["comps_pct"] + 1)))
    if p.get("fy_actual"):
        C.append((f"{p['quarter']} full-year EPS", p["published"],
                  lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.1)))
for i, v in enumerate(facts0["history_vintages"]):
    y = max(v["eps_normalized"])
    C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
              lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.1})))
for i, g in enumerate(facts0["guides"]):
    C.append((f"words of {g['published']}", g["published"], lambda f, i=i: f["guides"][i].update(eps_words="CTRL")))
for i, d in enumerate(facts0["dividends"]):
    C.append((f"dividend of {d['published']}", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=1.0, annual=4.0)))
for i, d in enumerate(facts0.get("special_dividends", [])):
    C.append((f"special dividend of {d['published']}", d["published"], lambda f, i=i: f["special_dividends"][i].update(amount=99.0)))
for i, v in enumerate(facts0["history_vintages"]):
    for k in v.get("theme_reads", {}):          # shown from the theme's live date on
        C.append((f"{v['fy_label']} vintage, its {k.split('_')[0].lower()} reading", max(v["published"], B.TAXO["themes"][k]["live_from"]),
                  lambda f, i=i, k=k: f["history_vintages"][i]["theme_reads"].update({k: "CTRL"})))
for i, e in enumerate(facts0["events"]):
    C.append((f"{e['doc']} {e['theme']} event", max(e["published"], B.TAXO["themes"][e["theme"]]["live_from"]), lambda f, i=i: f["events"][i].update(risk_quote="CTRL")))
for i, p in enumerate(facts0["prints"]):
    if p.get("comps_ca") is not None:
        C.append((f"{p['quarter']} print, Canada comparable sales", p["published"], lambda f, i=i: f["prints"][i].update(comps_ca=99)))
C = [c for c in C if (START if START > "2008-01-01" else "") <= c[1] <= END]       # a later range alters the facts of its own years
base = build_all(facts0)


def changed_dates(k):
    f = copy.deepcopy(facts0)
    C[k][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != base[d]]


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        res = pool.map(changed_dates, range(len(C)))
    bad = hit = 0
    for (name, pub, _), ch in zip(C, res):
        first = next((d for d in dates if d >= pub), None)
        early = [d for d in ch if d < pub]
        bad += bool(early)
        hit += first in ch
        print(f"{pub}  {name:<34} {len(ch):>3} dates, first {ch[0] if ch else '-'}" + (f"  EARLY {early}" if early else "")
              + ("" if first in ch else "  (first date on or after it unchanged)"))
    print(f"{len(C)} controls: {bad} change an earlier date, {hit} change the first weekly date on or after publication")
    shutil.rmtree(tmp)
    sys.exit(1 if bad else 0)
