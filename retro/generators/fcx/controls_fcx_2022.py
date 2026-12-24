#!/usr/bin/env python3
"""FCX 2022-2026 controls (retro/README.md, "FCX"): alter one value of each fact published in the range and check that no
model dated before its publication changes (every weekly date from July 2021), and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/fcx/controls_fcx_2022.py [k/n]       # k/n: only every nth control from the kth

A print's control alters its copper sold and re-derives the rate (build_fcx.py's check_print re-derives every rate from the raw
figures; the NEM encoding), a Q4 print's also its full-year revenue; a vintage's last-year revenue, an outlook's quoted text and a
dividend record's rate are altered as they stand, and so are a deal's text and each vintage's theme readings (EV's, GENAI's
and GLP1's; the last two are live only from 2022-11-30 and 2023-08-08). The controls run in parallel processes.
"""
import contextlib, copy, io, json, multiprocessing, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fcx as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = "2022-01-01", "2026-12-18"
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("FCX"), load_series("^GSPC")
dates = weekly_dates("2021-07-01", END, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def cu(f, i):
    p = f["prints"][i]
    p["raw"]["cu_mlb"] += 100.0
    p["cu_pct"] = round((p["raw"]["cu_mlb"] / p["raw"]["cu_prior_mlb"] - 1) * 100, 1) + 0.0


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print of {p['published']}, its copper sold", p["published"], lambda f, i=i: cu(f, i)))
        if p.get("fy_actual"):
            C.append((f"{p['quarter']} print of {p['published']}, its full-year revenue", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])
        C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']} outlook of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(display=f["guides"][i]["display"] + " CTRL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend record of {d['published']} (${d['quarterly']} a quarter)", d["published"],
                  lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] + 0.01)))
for i, d in enumerate(facts0["deals"]):
    if inside(d):
        C.append((f"{d['status']} {d.get('label', 'acquisitions')} of {d['published']}", d["published"], lambda f, i=i: f["deals"][i].update(text="CTRL")))
for i, v in enumerate(facts0["history_vintages"]):     # the words the live themes are read on
    if inside(v):
        for th in ("EV", "GENAI", "GLP1"):
            C.append((f"{v['fy_label']} vintage of {v['published']}, its {th} reading", v["published"],
                      lambda f, i=i, th=th: f["history_vintages"][i]["theme_reads"].update({th: "CTRL"})))


if len(sys.argv) > 1:
    k_, n_ = map(int, sys.argv[1].split("/"))
    C = C[k_ - 1::n_]


def one(k):
    if k < 0:
        return build_all(facts0)
    f = copy.deepcopy(facts0)
    C[k][2](f)
    return build_all(f)


def build_all(facts):
    out = tempfile.mkdtemp(dir=tmp)
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, facts, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


bad = first_hit = inert = 0
with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
    it = pool.imap(one, range(-1, len(C)))
    base = next(it)
    for (name, pub, fn), r in zip(C, it):
        changed = [d for d in dates if r[d] != base[d]]
        early = [d for d in changed if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        first_hit += bool(changed) and changed[0] == first
        inert += not changed
        print(f"{'FAIL' if early else 'ok  '} {name}: {len(changed)} dates changed"
              + (f", {changed[0]} .. {changed[-1]}" if changed else " (inert)") + (f"; EARLY {early}" if early else "")
              + ("" if not changed or changed[0] == first else f"; first change {changed[0]}, first date on or after {first}"))
print(f"{len(C)} controls: {len(C) - bad} change no earlier model; {first_hit} change the first weekly date on or after "
      f"publication, {inert} inert")
shutil.rmtree(tmp)
sys.exit(1 if bad else 0)
