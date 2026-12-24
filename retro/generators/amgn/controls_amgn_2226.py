#!/usr/bin/env python3
"""Controls for the AMGN 2022-2026 facts (in memory; nothing on disk changes): alter one value of each dated fact published in
2022-2026 (to 2026-11-27), rebuild every weekly date of 2008-2026, and require that no model dated before the fact's publication changes; report
whether the first weekly date on or after it changes (a fact that changes nothing is 'inert'). The controls_amgn_1821.py of the
2018-2021 batch, with the 2022-2026 facts: a guide's note (the Q4 2021 release's missing guide, the pending Horizon acquisition, the
8-K of 2023-10-06) is changed besides its ranges, and each vintage's theme quotes are changed.

    python3 retro/generators/amgn/controls_amgn_2226.py [--part K --parts N]    # the K-th of N interleaved shares of the controls

The generic retro/tools/controls.py alters a print's eps_q alone; here each print's product sales growth ex-FX (lc_pct, which
the builder's raw-figure check does not derive) is lowered by 3 points and its quarter EPS raised by $0.01, each Q4 print's full-year
EPS is raised by $0.10, each vintage's last-year EPS and revenue are raised, each fiscal-year GAAP EPS guide by $0.10, each dollar
revenue range by $0.5B, and each revenue withdrawal's quote is changed.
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
import build_amgn as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2022-01-01")
ap.add_argument("--to", default="2026-11-27")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2026-11-27")
ap.add_argument("--part", type=int, default=0)
ap.add_argument("--parts", type=int, default=1)
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("AMGN"), B.load_series("^GSPC")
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


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        k = "lc_pct" if p["lc_pct"] is not None else "ps_pct"
        cs.append((f"{p['quarter']} print, {'growth ex-FX' if k == 'lc_pct' else 'reported growth'} -3 points and quarter EPS +$0.01",
                   p["published"],
                   lambda f, i=i, k=k: f["prints"][i].update({k: f["prints"][i][k] - 3,
                                                              "eps_q": round(f["prints"][i]["eps_q"] + 0.01, 2)})))
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is None:
            cs.append((f"{p['quarter']} print, the excluded year's note changed", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(excluded_note="CONTROL")))
        elif p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
        if p.get("fy_actual", {}).get("restates_eps"):
            cs.append((f"{p['quarter']} print, restated prior-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"]["restates_eps"].update(
                           {y: round(v + 0.10, 2) for y, v in f["prints"][i]["fy_actual"]["restates_eps"].items()})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    if g.get("eps_guide") is not None:
        cs.append((f"FY{g['fy']} GAAP EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["guides"][i].update(eps_guide=[round(x + 0.10, 2) for x in f["guides"][i]["eps_guide"]])))
    if g.get("rev_guide_usd_b") is not None:
        cs.append((f"FY{g['fy']} revenue range of {g['published']} ({g['doc']}), +$0.5B", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[round(x + 0.5, 2) for x in f["guides"][i]["rev_guide_usd_b"]])))
    if g.get("note"):
        cs.append((f"FY{g['fy']} guide note of {g['published']} ({g['doc']}), text changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(note="CONTROL")))
    if g.get("rev_withdrawn") is not None:
        cs.append((f"FY{g['fy']} revenue withdrawal of {g['published']} ({g['doc']}), quote changed", g["published"],
                   lambda f, i=i: f["guides"][i].update(rev_withdrawn="CONTROL")))
for i, dv in enumerate(facts0["dividends"]):
    if inside(dv):
        cs.append((f"dividend of {dv['published']}, +$0.05 a quarter", dv["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=round(f["dividends"][i]["quarterly"] + 0.05, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v.get("theme_quotes"):
        cs.append((f"{v['fy_label']} vintage, its theme quotes changed", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(
                       theme_quotes={k: ["CONTROL", r] for k, (_, r) in f["history_vintages"][i]["theme_quotes"].items()})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v) and v["dividend_annual"]:
        cs.append((f"{v['fy_label']} vintage, its dividend +$0.20 a year", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(dividend_annual=round(f["history_vintages"][i]["dividend_annual"] + 0.2, 2))))
cs = cs[a.part::a.parts]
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
print(f"AMGN {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
