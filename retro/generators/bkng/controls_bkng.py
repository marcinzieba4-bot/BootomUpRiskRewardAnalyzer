#!/usr/bin/env python3
"""Controls for the BKNG series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/bkng/controls_bkng.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
                                                   [--part 1/4]

The generic retro/tools/controls.py alters a print's eps_q alone; here each print's revenues are raised 10% with every derived field
re-derived (build_bkng.py checks each print against its raw figures), each Q4 print's full-year EPS is raised by $0.10, each vintage's
last-year EPS and revenue are raised, each fiscal-year EPS range by $0.10, each next-quarter revenue growth guide by 5 points, and each
guidance-policy and repurchase-authorization sentence's text is changed, and so are (2014-2017) each gross profit guide's text, the company's
name and each vintage's theme readings. For 2010-2013: --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31 (2014-2017 and
2018-2021 alike); for 2018-2021 also the withdrawal of the Q1 2020 guide (removed) and the excluded year's note. For 2022-2026 (--from 2022-01-01 --to 2026-12-18 --start 2022-01-03 --end 2026-12-18) also each dividend (+10%), the ratio of
the 2026 split and each yearly guide column (its text and, where it has one, its figure). --part i/n runs every n-th control, so that parts can run side by side.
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
import build_bkng as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--part", default="1/1")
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
    r["sales_k"] = round(r["sales_k"] * 1.1, 3)
    r1 = lambda x: round(x + 0.0, 1)
    pct = lambda x, y: (y / x - 1) * 100
    new = r["gross_profit_k"] is None        # (from Q1 2018) no gross profit: advertising is set against total revenues
    gm, gm0 = (0, 0) if new else (r["gross_profit_k"] / r["sales_k"] * 100, r["gross_profit_prior_k"] / r["sales_prior_k"] * 100)
    om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
    p.update(sales_b=round(r["sales_k"] / 1e6, 4), sales_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
             seq_pct=r1(pct(r["sales_prev_q_k"], r["sales_k"])), gross_margin=None if new else round(gm + 0.0, 2),
             gross_margin_bp=None if new else r1((gm - gm0) * 100),
             op_margin=round(om + 0.0, 2), op_margin_bp=r1((om - om0) * 100))
    if new:
        p.update(gp_pct=r1(pct(r["sales_prior_k"], r["sales_k"])),
                 adv_gap=r1((r["advertising_k"] / r["advertising_prior_k"] - r["sales_k"] / r["sales_prior_k"]) * 100))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:       # (FY2020) an excluded year: its note
            cs.append((f"{p['quarter']} print, the excluded year's note changed", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
    if inside(g) and g.get("growth_stated"):
        cs.append((f"{g['quarter']} revenue growth guide of {g['published']} ({g['doc']}), +5pp", g["published"],
                   lambda f, i=i: f["guides"][i].update(yoy_pct=[x + 5.0 for x in f["guides"][i]["yoy_pct"]])))
for i, x in enumerate(facts0.get("guidance_policy", [])):
    if inside(x):
        cs.append((f"guidance policy of {x['published']}, text changed", x["published"],
                   lambda f, i=i: f["guidance_policy"][i].update(quote="CONTROL")))
for i, x in enumerate(facts0.get("buyback_programs", [])):
    if inside(x):
        cs.append((f"repurchase authorization of {x['published']}, text changed", x["published"],
                   lambda f, i=i: f["buyback_programs"][i].update(quote="CONTROL")))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("withdrawn"):
        cs.append((f"{g['quarter']} guide's withdrawal of {g['published']}, removed", g["published"],
                   lambda f, i=i: f["guides"].pop(i)))
    elif inside(g) and g.get("quarter") and not g.get("growth_stated"):
        cs.append((f"{g['quarter']} gross profit guide of {g['published']} ({g['doc']}), text changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(display="CONTROL")))
for i, x in enumerate(facts0.get("company_names", [])):
    if inside(x):
        cs.append((f"company name of {x['published']}, changed", x["published"], lambda f, i=i: f["company_names"][i].update(name="CONTROL")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v.get("theme_reads"):
        cs.append((f"{v['fy_label']} vintage, its theme readings changed", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(theme_reads={t: "CONTROL" for t in f["history_vintages"][i]["theme_reads"]})))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and not g.get("quarter") and g.get("eps_guide") is None:
        cs.append((f"FY{g['fy']} guide column of {g['published']} ({g['doc']}), changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(display="CONTROL", **({"fy_growth_stated": 99.0} if "fy_growth_stated" in f["guides"][i] else {}))))
for i, x in enumerate(facts0.get("dividends", [])):
    if inside(x):
        cs.append((f"dividend of {x['published']}, +10%", x["published"], lambda f, i=i: f["dividends"][i].update(quarterly=f["dividends"][i]["quarterly"] * 1.1)))
for i, x in enumerate(facts0["splits"]):
    if inside(x):
        cs.append((f"{x['label']} split effective {x['effective']}, ratio 25 to 20", x["published"], lambda f, i=i: f["splits"][i].update(ratio=20)))
k, n = map(int, a.part.split("/"))
cs = cs[k - 1::n]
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
print(f"BKNG {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
