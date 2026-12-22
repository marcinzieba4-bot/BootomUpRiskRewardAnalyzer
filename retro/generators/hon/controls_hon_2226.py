#!/usr/bin/env python3
"""Controls for the HON series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/hon/controls_hon_2226.py [--from 2022-01-01] [--to 2026-11-27] [--start 2022-01-01] [--end 2026-11-27]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_hon.py's check that every print matches its raw
figures refuses; here each print's net sales are raised 10% with every derived field re-derived, each vintage's last-year EPS and
net sales are raised, each guide's EPS range is raised by $0.10 and its sales guide by $1B (each field alone), each Q4 print's
full-year EPS by $0.01, and each dividend is set to $0.99 a quarter. For 2010-2013 (retro/README.md, "HON 2010-2013") also each
guide's segment margin range (+1 point), the Q4 2010 print's restatement of FY2009 (+$0.10), and each vintage's first excluded year's
reason (planted text: the 8-K of 2010-11-16's FY2008 reading). For 2014-2017 (retro/README.md, "HON 2014-2017") also each vintage's
climate words and, where it has them, cloud words (planted text: the theme readings quote them). For 2018-2021 (retro/README.md,
"HON 2018-2021") also each vintage's cloud text and online words (planted), each new listing's exchange (planted),
and the suspension of 2020 (its 'withdrawn' flag removed). For 2022-2026 (retro/README.md, "HON 2022-2026") also each guide's stated
margin expansion (+50bp), the Q4 2025 print's restatement of FY2024 (EPS and net sales), each vintage's theme words (planted: the AI,
electric-vehicle and online quotations), and each distribution's name (planted text).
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
import build_hon as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2022-01-01")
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
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=g(r["rev_prior_m"], r["rev_m"]), segm=mg(r["sp_m"], r["rev_m"]),
             segm_bp=round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100, 1), ptm=mg(r["pti_m"], r["rev_m"]),
             ptm_bp=round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
        if p.get("fy_actual", {}).get("restates"):
            cs.append((f"{p['quarter']} print, its restatement of an earlier year +0.10", p["published"],
                       lambda f, i=i: [r.update(eps=r["eps"] + 0.10) for r in f["prints"][i]["fy_actual"]["restates"].values()]))
            cs.append((f"{p['quarter']} print, its restatement of an earlier year's net sales +$1B", p["published"],
                       lambda f, i=i: [r.update(revenue_usd_b=r["revenue_usd_b"] + 1.0)
                                       for r in f["prints"][i]["fy_actual"]["restates"].values() if "revenue_usd_b" in r]))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g["eps_guide"]:
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[x + 0.10 for x in f["guides"][i]["eps_guide"]])))
    if inside(g) and g["rev_guide_usd_b"]:
        cs.append((f"FY{g['fy']} sales guide of {g['published']} ({g['doc']}), +$1B", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[x + 1.0 for x in f["guides"][i]["rev_guide_usd_b"]])))
    if inside(g) and g.get("seg_margin_guide"):
        cs.append((f"FY{g['fy']} segment margin guide of {g['published']} ({g['doc']}), +1 point", g["published"],
                   lambda f, i=i: f["guides"][i].update(seg_margin_guide=[x + 1.0 for x in f["guides"][i]["seg_margin_guide"]])))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("seg_margin_step_bp"):
        cs.append((f"FY{g['fy']} stated margin expansion of {g['published']} ({g['doc']}), +50bp", g["published"],
                   lambda f, i=i: f["guides"][i].update(seg_margin_step_bp=[x + 50 for x in f["guides"][i]["seg_margin_step_bp"]])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v.get("theme_text"):
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its theme words (planted text)", v["published"],
                   lambda f, i=i: f["history_vintages"][i]["theme_text"].update(
                       {k: ("PLANTED" if isinstance(x, str) else ["PLANTED"] * len(x)) for k, x in f["history_vintages"][i]["theme_text"].items()})))
for i, x in enumerate(facts0["distributions"]):
    if inside(x):
        cs.append((f"distribution of {x['effective']} ({x['name']}), its name (planted text)", x["effective"],
                   lambda f, i=i: f["distributions"][i].update(name="PLANTED")))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and "2008" in v.get("eps_first_excluded", {}):
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its FY2008 reading (planted text)", v["published"],
                   lambda f, i=i: f["history_vintages"][i]["eps_first_excluded"].update({"2008": "PLANTED"})))
for i, v in enumerate(facts0["history_vintages"]):
    for k in ("climate_words", "cloud_words", "cloud_text", "online_words"):
        if inside(v) and v.get(k):
            cs.append((f"{v['fy_label']} vintage of {v['published']}, its {k} (planted text)", v["published"],
                       lambda f, i=i, k=k: f["history_vintages"][i].update({k: "PLANTED"})))
for i, x in enumerate(facts0["listings"]):
    if inside(x):
        cs.append((f"listing of {x['published']} (effective {x['effective']}), its exchange (planted text)", x["effective"],
                   lambda f, i=i: f["listings"][i].update(exchange="PLANTED")))
for i, g in enumerate(facts0["guides"]):
    if inside(g) and g.get("withdrawn"):
        cs.append((f"FY{g['fy']} suspension of {g['published']} ({g['doc']}), removed", g["published"],
                   lambda f, i=i: f["guides"][i].pop("withdrawn")))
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
print(f"HON {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
