#!/usr/bin/env python3
"""Controls for the MMM series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/mmm/controls_mmm_2226.py [--from 2022-01-01] [--to 2026-11-27] [--start 2020-01-01] [--end 2026-11-27]

The 2022-2026 controls (retro/README.md, "MMM 2022-2026"): controls_mmm_1821.py's, over the facts published from 2022-01-01 and every
weekly date of 2020-2026 (the firewall covers 2008-2026), plus each new vintage's GENAI and GLP1 readings (`ai_note`, `glp1_note`) and
excluded-year texts planted, each adjusted-basis EPS note and sales bound (`adj_note`, `rev_bound`) planted, each Q4 print's full-year
EPS +$0.10 (a loss year -$0.10) and the Solventum distribution's kind planted (it shows from its effective date).

The generic retro/tools/controls.py alters a print's eps_q alone, which build_mmm.py's check that every print matches its raw
figures refuses; here each print's net sales are raised 10% with every derived field re-derived, each vintage's last-year EPS and
revenue are raised, each guide's EPS range is raised by $0.10 (a bound becomes the range it does not state: none is altered), its
local-currency sales range by 5 points and its operating margin range by 1 point.
"""
import argparse
import contextlib
import copy
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_mmm as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2022-01-01")
ap.add_argument("--to", default="2026-11-27")
ap.add_argument("--start", default="2020-01-01")
ap.add_argument("--end", default="2026-11-27")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
tmp = tempfile.mkdtemp()


def build_all(f):
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    r = p["raw"]
    r["rev_m"] = round(r["rev_m"] * 1.1, 6)
    m, m0 = round(r["oi_m"] / r["rev_m"] * 100, 2), round(r["oi_prior_m"] / r["rev_prior_m"] * 100, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100 + 0.0, 1), op_margin=m,
             op_margin_bp=round((m - m0) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
    if inside(p) and "prior_eps" in p.get("fy_actual", {}):
        cs.append((f"{p['quarter']} print, the restated prior-year EPS +0.10", p["published"],
                   lambda f, i=i: f["prints"][i]["fy_actual"]["prior_eps"].update(eps=f["prints"][i]["fy_actual"]["prior_eps"]["eps"] + 0.1)))
def bump_vintage(f, i, y):
    """The vintage's last-year EPS +0.01 and revenue +0.5; a later Q4 release's restatement of that year ('prior_eps') states what
    it replaces, so its 'was' follows (the builder asserts it)."""
    v = f["history_vintages"][i]
    old = v["eps_normalized"][y]
    v["eps_normalized"][y] = old + 0.01
    v["revenue_usd_b"][y] += 0.5
    for p in f["prints"]:
        b = p.get("fy_actual", {}).get("prior_eps")
        if b and str(b["fy"]) == y and b["was"] == old:
            b["was"] = old + 0.01


for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: bump_vintage(f, i, y)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        for fld in ("theme_note", "cloud_note", "ev_note", "crypto_note", "ai_note", "glp1_note"):
            cs.append((f"{v['fy_label']} vintage of {v['published']}, {fld} planted text", v["published"],
                       lambda f, i=i, fld=fld: f["history_vintages"][i].update({fld: "PLANTED TEXT"})))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    for fld, step in (("eps_guide", 0.10), ("rev_guide_lc", 5), ("op_margin_guide", 1), ("rev_guide_usd_b", 1)):
        if fld in g:
            cs.append((f"FY{g['fy']} {fld} of {g['published']} ({g['doc']}), +{step:g}", g["published"],
                       lambda f, i=i, fld=fld, step=step: f["guides"][i].update({fld: [x + step for x in f["guides"][i][fld]]})))
    if "q_rev_guide_lc" in g:
        cs.append((f"FY{g['fy']} q_rev_guide_lc of {g['published']} ({g['doc']}), +5", g["published"],
                   lambda f, i=i: f["guides"][i]["q_rev_guide_lc"].update(pct=[x + 5 for x in f["guides"][i]["q_rev_guide_lc"]["pct"]])))
    for fld in ("eps_words", "op_margin_bound", "q_sales_note", "withdrawn", "q_eps_note", "adj_note", "rev_bound"):
        if fld in g:
            cs.append((f"FY{g['fy']} {fld} of {g['published']} ({g['doc']}), planted text", g["published"],
                       lambda f, i=i, fld=fld: f["guides"][i].update({fld: "PLANTED TEXT"})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        for y in v.get("eps_excluded", {}):
            cs.append((f"{v['fy_label']} vintage of {v['published']}, the excluded FY{y} text planted", v["published"],
                       lambda f, i=i, y=y: f["history_vintages"][i]["eps_excluded"].update({y: "PLANTED TEXT"})))
for i, p in enumerate(facts0["prints"]):
    if inside(p) and "fy_actual" in p:
        cs.append((f"{p['quarter']} print, its full-year EPS moved $0.10 away from zero", p["published"],
                   lambda f, i=i: f["prints"][i]["fy_actual"].update(
                       eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + (0.1 if f["prints"][i]["fy_actual"]
                                                                                             ["eps_normalized"] > 0 else -0.1), 2),
                       **({"eps_excluded": "PLANTED TEXT"} if "eps_excluded" in f["prints"][i]["fy_actual"] else {}))))
for i, x in enumerate(facts0.get("distributions", [])):
    if inside(x):
        cs.append((f"distribution of {x['effective']} ({x['source']}), kind planted", x["published"],
                   lambda f, i=i: f["distributions"][i].update(kind="PLANTED")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']} ({d['source']}), $0.99 a quarter", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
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
print(f"MMM {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
