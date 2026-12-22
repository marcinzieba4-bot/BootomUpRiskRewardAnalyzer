#!/usr/bin/env python3
"""Controls for the UPS series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/ups/controls_ups_2226.py [--from 2021-12-01] [--to 2026-11-27] [--start 2022-01-01] [--end 2026-11-27]

The 2022-2026 copy of controls_ups_1821.py: each revenue guide in dollars is raised $1 billion, each margin guide
(a point, a range or a derived one) +1 point (+$1 billion of guided operating profit for a derived one), each EPS point +$0.10, and the
withdrawal is dropped (the Q4 2024 guide then stands).

The generic retro/tools/controls.py alters a print's eps_q alone, which build_ups.py's check that every print matches its raw
figures refuses; here each print's revenue is raised 10% with every derived field re-derived, each Q4 print's full-year EPS and each
restatement's EPS are raised $0.01, each vintage's last-year EPS and revenue are raised and each EPS range is raised by $0.10.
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
import build_ups as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2021-12-01")
ap.add_argument("--to", default="2026-11-27")
ap.add_argument("--start", default="2022-01-01")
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
    g = lambda x, y: round((y / x - 1) * 100 + 0.0, 1) if x > 0 else round((y - x) / abs(x) * 100 + 0.0, 1)
    mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_prior_m"], r["rev_m"]), opm=mg(r["oi_m"], r["rev_m"]),
             opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1), ptm=mg(r["pti_m"], r["rev_m"]),
             ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
def bump_vintage(f, i, y):
    """The vintage's last-year EPS +0.01 and revenue +0.5; a later Q4 print's restatement of that year ('prior_eps') states the figure
    it replaces, which follows (build_ups.py checks it)."""
    v = f["history_vintages"][i]
    v["eps_normalized"][y] += 0.01
    v["revenue_usd_b"][y] += 0.5
    for p in f["prints"]:
        b = (p.get("fy_actual") or {}).get("prior_eps")
        if b and str(b["fy"]) == y and p["published"] > v["published"]:
            b["was"] = v["eps_normalized"][y]


for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: bump_vintage(f, i, y)))
for i, p in enumerate(facts0["prints"]):
    if p.get("fy_actual") and inside(p):
        cs.append((f"{p['quarter']} print, its FY{p['fy']} EPS +$0.01", p["published"],
                   lambda f, i=i: f["prints"][i]["fy_actual"].update(eps=f["prints"][i]["fy_actual"]["eps"] + 0.01)))
        if "prior_eps" in p["fy_actual"]:
            cs.append((f"{p['quarter']} print, its FY{p['fy'] - 1} restatement +$0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"]["prior_eps"].update(eps=f["prints"][i]["fy_actual"]["prior_eps"]["eps"] + 0.01)))
    for j, x in enumerate(p.get("restated", [])):
        if a.frm <= x["published"] <= a.to:
            cs.append((f"{p['quarter']} restatement of {x['published']}, its EPS +$0.01", x["published"],
                       lambda f, i=i, j=j: f["prints"][i]["restated"][j].update(eps_q=f["prints"][i]["restated"][j]["eps_q"] + 0.01)))
def bump_growth(g):
    from decimal import ROUND_HALF_UP, Decimal
    c = lambda x: float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    b = g["eps_growth"]
    b["base"] = round(b["base"] + 0.10, 2)
    g["eps_guide"] = [c(b["base"] * (1 + x / 100)) for x in b["pct"]]


for i, g in enumerate(facts0["eps_guides"]):
    if inside(g) and "eps_growth" in g:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), its growth base +$0.10", g["published"],
                   lambda f, i=i: bump_growth(f["eps_guides"][i])))
    elif inside(g) and "point" in g:
        def bump_point(f, i=i):
            g2 = f["eps_guides"][i]
            x = g2["eps_guide"][0]
            g2["eps_guide"] = [round(x + 0.10, 2)] * 2
            g2["quote"] = g2["quote"].replace(f"${x:.2f}", f"${x + 0.10:.2f}")
        cs.append((f"FY{g['fy']} EPS point of {g['published']} ({g['doc']}), +$0.10", g["published"], bump_point))
    elif inside(g) and "eps_guide" in g:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["eps_guides"][i].update(eps_guide=[x + 0.10 for x in f["eps_guides"][i]["eps_guide"]])))
    elif inside(g) and "withdrawn" in g:
        cs.append((f"FY{g['fy']} withdrawal of {g['published']} ({g['doc']}), dropped", g["published"],
                   lambda f, i=i: f["eps_guides"].pop(i)))
for i, g in enumerate(facts0.get("margin_guides", [])):
    if inside(g):
        def bump_margin(f, i=i):
            g2 = f["margin_guides"][i]
            if "op_margin_pct" in g2:
                x = g2["op_margin_pct"]
                g2["op_margin_pct"] = round(x + 1, 1)
                g2["quote"] = g2["quote"].replace(f"{x:.1f}%", f"{x + 1:.1f}%")
            elif "op_margin_range" in g2:
                xs = g2["op_margin_range"]
                g2["op_margin_range"] = [round(x + 1, 1) for x in xs]
                for x in sorted(xs, reverse=True):
                    g2["quote"] = g2["quote"].replace(f"{x:.1f}%", f"{x + 1:.1f}%")
            else:
                g2["op_profit_b"] = round(g2["op_profit_b"] + 1, 2)
        cs.append((f"FY{g['fy']} margin guide of {g['published']} ({g['doc']}), +1 point", g["published"], bump_margin))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and "rev_guide_usd_b" in g:
        def bump_rev(f, i=i):
            g2 = f["guides"][i]
            g2["rev_guide_usd_b"] = [round(x + 1, 1) for x in g2["rev_guide_usd_b"]]
        cs.append((f"FY{g['fy']} revenue guide of {g['published']} ({g['doc']}), +$1B", g["published"], bump_rev))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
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
print(f"UPS {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
