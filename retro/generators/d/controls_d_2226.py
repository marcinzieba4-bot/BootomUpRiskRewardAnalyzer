#!/usr/bin/env python3
"""D 2022-2026 controls (retro/README.md, "D 2022-2026"): alter one value of each fact published in the range and check that no model
dated before its publication changes, and whether the first weekly date on or after it does. In memory; nothing on disk changes.

    python3 retro/generators/d/controls_d_2226.py

As controls_d_1821.py (a print's Generation earnings, a Q4 print's full-year EPS, a vintage's last-year revenue, a guide's lower bound, a
basis statement removed, a vintage's reserves quote altered, each vintage's and Q4 print's excluded-year reason altered), plus each
vintage's GENAI reading altered and each pending-deal note altered (no dividend fact: the rate comes from each vintage).

The generic retro/tools/controls.py alters a print's EPS alone, which build_d.py's check_print refuses (every rate is re-derived from
the raw figures), so a print's control alters Dominion Generation's operating earnings and re-derives the rate (the NEE and ETR encoding); a Q4 print's
full-year revenue,
a vintage's last-year revenue, a guide's lower bound (the EPS midpoint it feeds) and a dividend's rate are altered as they stand.
"""
import contextlib, copy, io, json, os, shutil, sys, tempfile
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_d as B  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

START, END = "2022-01-01", "2026-12-16"          # every fact published in the range
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("D"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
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
    p["raw"]["gen_m"] += 100.0
    if "gen_parts" in p["raw"]:
        p["raw"]["gen_parts"][0][1] += 100.0
    p["gen_pct"] = round(round((p["raw"]["gen_m"] / p["raw"]["gen_prior_m"] - 1) * 100, 2), 1)


def revl(f, i):
    r = f["prints"][i]["rev_later"]
    r["rev_m"] += 100.0
    r["sales_pct"] = round(round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1)
    r["sales_b"] = round(r["rev_m"] / 1000, 3)
    m, m0 = f["prints"][i]["raw"]["op_m"] / r["rev_m"] * 100, f["prints"][i]["raw"]["op_prior_m"] / r["rev_prior_m"] * 100
    r["margin"], r["margin_bp"] = round(m, 2), round((m - m0) * 100, 1)


C = []
inside = lambda x: START <= x["published"] <= END   # noqa: E731
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        C.append((f"{p['quarter']} print, its Generation earnings", p["published"], lambda f, i=i: gen(f, i)))
        if p.get("fy_actual"):
            C.append((f"{p['quarter']} full-year EPS", p["published"],
                      lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.5)))
        if p.get("rev_later"):
            C.append((f"{p['quarter']} revenue from a later 10-Q or 10-K", p["rev_later"]["published"], lambda f, i=i: revl(f, i)))
        for j, r in enumerate(p.get("revisions", [])):
            C.append((f"{p['quarter']} revision of {r['published']}", r["published"],
                      lambda f, i=i, j=j: f["prints"][i]["revisions"][j].update(gaap_m=f["prints"][i]["revisions"][j]["gaap_m"] + 77.0)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])
        C.append((f"{v['fy_label']} vintage, its {y} revenue", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5})))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        C.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']})", g["published"],
                  lambda f, i=i: f["guides"][i].update(eps_lo=f["guides"][i]["eps_lo"] - 0.10)))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        C.append((f"dividend of {d['published']}", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
for i, b in enumerate(facts0["basis_statements"]):
    if inside(b):
        C.append((f"FY{b['fy']} basis statement of {b['published']} (removed)", b["published"],
                  lambda f, i=i: f["basis_statements"].pop(i)))
for i, n in enumerate(facts0["company_names"]):
    if inside(n):
        C.append((f"company name of {n['published']}", n["published"], lambda f, i=i: f["company_names"][i].update(name="Altered Name, Inc.")))
for i, v in enumerate(facts0["history_vintages"]):
    for y in (v.get("eps_excluded") or {}) if inside(v) else ():
        C.append((f"{v['fy_label']} vintage, its FY{y} exclusion reason", v["published"],
                  lambda f, i=i, y=y: f["history_vintages"][i]["eps_excluded"].update({y: "ALTERED"})))
for i, p in enumerate(facts0["prints"]):
    if inside(p) and p.get("fy_actual", {}).get("excluded"):
        C.append((f"{p['quarter']} full-year exclusion reason", p["published"],
                  lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded="ALTERED")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v.get("reserves_quote"):
        C.append((f"{v['fy_label']} vintage, its reserves quote", v["published"],
                  lambda f, i=i: f["history_vintages"][i].update(reserves_quote="ALTERED")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and "GENAI" in v.get("theme_reads", {}):
        C.append((f"{v['fy_label']} vintage, its GENAI reading", v["published"],
                  lambda f, i=i: f["history_vintages"][i]["theme_reads"].update(GENAI="ALTERED")))
for i, d in enumerate(facts0.get("pending_deals", [])):
    C.append((f"pending-deal note of {d['published']}", d["published"], lambda f, i=i: f["pending_deals"][i].update(note="ALTERED")))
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
