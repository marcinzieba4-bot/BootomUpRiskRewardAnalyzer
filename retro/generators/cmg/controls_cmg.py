#!/usr/bin/env python3
"""CMG controls (retro/README.md, "CMG"): alter one value of each fact published by END and check that no model dated before its publication
changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/cmg/controls_cmg.py [START END]      # default 2008-01-01 2009-12-31; then 2010-01-04 2013-12-31, 2014-01-06 2017-12-31, 2018-01-01 2021-12-31 and 2022-01-03 2026-12-18
"""
import contextlib, copy, functools, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cmg as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)          # a pure function, cached for speed
START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CMG"), load_series("^GSPC")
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


def revenue(f, i):          # a print's revenue and every rate derived from it (check_print re-derives them)
    p = f["prints"][i]
    u, v = p["raw"]["cur"], p["raw"]["prior"]
    u["rev"] += 5000
    p.update(revenue_m=round(u["rev"] / 1000, 3), revenue_pct=round(B.growth(v["rev"], u["rev"]) + 0.0, 1), rl_margin=round(B.rl_margin(u) + 0.0, 2),
             rl_margin_bp=round((B.rl_margin(u) - B.rl_margin(v)) * 100 + 0.0, 1), op_margin=round(B.op_margin(u) + 0.0, 2),
             op_margin_bp=round((B.op_margin(u) - B.op_margin(v)) * 100 + 0.0, 1))


C = []
for i, p in enumerate(facts0["prints"]):
    C.append((f"{p['quarter']} print, revenue", p["published"], lambda f, i=i: revenue(f, i)))
    C.append((f"{p['quarter']} print, comparable sales", p["published"], lambda f, i=i: f["prints"][i].update(comps_pct=f["prints"][i]["comps_pct"] + 1)))
    C.append((f"{p['quarter']} print, outlook", p["published"], lambda f, i=i: f["prints"][i].update(outlook={y: ["CTRL"] for y in f["prints"][i]["outlook"]})))
    if p.get("fy_actual"):
        C.append((f"{p['quarter']} full-year EPS", p["published"],
                  lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.1)))
for i, v in enumerate(facts0["history_vintages"]):
    y = max(v["eps_normalized"])
    C.append((f"{v['fy_label']} vintage, its {y} EPS", v["published"],
              lambda f, i=i, y=y: f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.1})))
    C.append((f"{v['fy_label']} vintage, its cash", v["published"], lambda f, i=i: f["history_vintages"][i].update(cash_m=1.0)))
for k in ("capital_returns", "share_classes"):
    for i, d in enumerate(facts0[k]):
        C.append((f"{k.replace('_', ' ')} of {d['published']}", d["published"], lambda f, i=i, k=k: f[k][i].update(text="CTRL")))
for i, d in enumerate(facts0.get("quarter_words", [])):
    C.append((f"{d['quarter']} preliminary words", d["published"], lambda f, i=i: f["quarter_words"][i].update(words=["CTRL"])))
    if d.get("outlook_words"):
        C.append((f"{d['quarter']} words on the year", d["published"], lambda f, i=i: f["quarter_words"][i].update(outlook_words=["CTRL"])))
for i, g in enumerate(facts0["guides"]):        # the text from its date; the EPS from the day its year becomes the current one
    C.append((f"FY{g['fy']} EPS target, its words", g["published"], lambda f, i=i: [f["guides"][i].update(quote="CTRL"),
              [p["outlook"].update({y: ["CTRL"] for y in p["outlook"]}) for p in f["prints"] if p["source"] == f["guides"][i]["source"]]]))
    C.append((f"FY{g['fy']} EPS target, its EPS", next(p["published"] for p in facts0["prints"] if p.get("fy_actual", {}).get("fy") == g["fy"] - 1),
              lambda f, i=i: f["guides"][i].update(eps=f["guides"][i]["eps"] + 0.1)))
for i, v in enumerate(facts0["history_vintages"]):
    nxt = facts0["history_vintages"][i + 1]["published"] if i + 1 < len(facts0["history_vintages"]) else "9999"
    for k in v.get("theme_reads", {}):          # read from the later of the vintage's date and the theme's first live date
        live = max(v["published"], B.TAXO["themes"][k]["live_from"])
        if live < nxt:
            C.append((f"{v['fy_label']} vintage, its {k} reading", live, lambda f, i=i, k=k: f["history_vintages"][i]["theme_reads"].update({k: "CTRL"})))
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
        print(f"{pub}  {name:<38} {len(ch):>3} dates, first {ch[0] if ch else '-'}" + (f"  EARLY {early}" if early else "")
              + ("" if first in ch else "  (first date on or after it unchanged)"))
    print(f"{len(C)} controls: {bad} change an earlier date, {hit} change the first weekly date on or after publication")
    shutil.rmtree(tmp)
    sys.exit(1 if bad else 0)
