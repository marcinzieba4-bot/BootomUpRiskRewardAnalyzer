#!/usr/bin/env python3
"""DUK 2022-2026 controls (retro/README.md, "DUK"): alter one value of each fact published in the range and check that no model dated
before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/duk/controls_duk_2226.py

The generic retro/tools/controls.py alters a print's EPS alone, which build_duk.py's check_print refuses (every rate is re-derived from
the raw figures), so a print's control alters its U.S. Franchised Electric and Gas EBIT and re-derives the rate (the D encoding); a Q4
print's full-year revenue, a revision's EPS, a vintage's last-year revenue, a guide's point (the EPS it feeds), a basis statement's
date, a dividend's rate and the listing's exchange are altered as they stand.
"""
import contextlib, copy, io, json, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_duk as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = "2022-01-01", "2026-12-11"          # every fact published in the 2022-2026 range
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = (open(B.ENGINE, encoding="utf-8").read(), open(B.ENGINE2, encoding="utf-8").read())
raw, spx = load_series("DUK"), load_series("^GSPC")
dates = ["2021-12-31"] + weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])   # the last earlier date and the range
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
    p["raw"]["usfeg_m"] += 100.0
    p["usfeg_pct"] = B.growth(p["raw"]["usfeg_prior_m"], p["raw"]["usfeg_m"])      # a negative year-ago EBIT on its absolute value


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print, its USFE&G EBIT", p["published"], lambda f, i=i: gen(f, i)))
        for k, r in enumerate(p.get("revisions", [])):
            C.append((f"{p['quarter']} revision of {r['published']}", r["published"],
                      lambda f, i=i, k=k: f["prints"][i]["revisions"][k].update(eps_q=0.99, fy_eps=9.99)))
        if p.get("fy_actual"):
            C.append((f"{p['quarter']} full-year revenue", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(revenue_usd_b=f["prints"][i]["fy_actual"]["revenue_usd_b"] + 0.5)))
            for y in p["fy_actual"].get("restates", {}).get("eps", {}):      # (DUK 2022-2026) the year a Q4 release restates
                C.append((f"{p['quarter']} restatement of FY{y}", p["published"],
                          lambda f, i=i, y=y: f["prints"][i]["fy_actual"]["restates"]["eps"].update({y: 9.99})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])
        C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v.get("theme_reads"):
        for th in v["theme_reads"]:
            C.append((f"{v['fy_label']} vintage, its {th} reading", v["published"],
                      lambda f, i=i, th=th: f["history_vintages"][i]["theme_reads"].update({th: "CTRL"})))
        C.append((f"{v['fy_label']} vintage, its CLOUD note", v["published"],
                  lambda f, i=i: f["history_vintages"][i].update(theme_note="CTRL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("measure_note"):
        C.append((f"FY{g['fy']} guide of {g['published']}, its measure note", g["published"],
                  lambda f, i=i: f["guides"][i].update(measure_note="CTRL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("words"):
        C.append((f"FY{g['fy']} guide of {g['published']}, its words", g["published"],
                  lambda f, i=i: f["guides"][i].update(words="CTRL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(eps_lo=f["guides"][i]["eps_lo"] - 0.10)))
for i, b in enumerate(facts0["basis_statements"]):
    if inside(b):
        C.append((f"FY{b['fy']} basis statement of {b['published']}", b["published"],
                  lambda f, i=i: f["basis_statements"][i].update(fy=1900)))
for i, x in enumerate(facts0["listings"]):
    C.append((f"listing of {x['published']}", x["published"], lambda f, i=i: f["listings"][i].update(exchange="CTRL")))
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
