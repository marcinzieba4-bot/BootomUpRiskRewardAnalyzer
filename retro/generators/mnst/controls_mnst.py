#!/usr/bin/env python3
"""Controls for the MNST series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/mnst/controls_mnst.py [--from 2007-06-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_mnst.py's check that every print matches its raw
figures refuses; here each print's gross and net sales are raised 10% with every derived field re-derived (build_mnst.derived),
each Q4 print's full-year EPS is raised by $0.10, each vintage's last-year EPS and net sales are raised, and each split's label,
repurchase program and no-guide fact's text are changed (2010-2013: and each company name and listed symbol; 2014-2017: and the
successor issuer's text).

    python3 retro/generators/mnst/controls_mnst.py --from 2009-10-01 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31   # 2010-2013
    python3 retro/generators/mnst/controls_mnst.py --from 2013-10-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31   # 2014-2017
    python3 retro/generators/mnst/controls_mnst.py --from 2017-10-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31   # 2018-2021
                                                     (and each print's later 10-Q or 10-K gross sales, from that filing's date)
    python3 retro/generators/mnst/controls_mnst.py --from 2021-10-01 --to 2026-11-27 --start 2022-01-01 --end 2026-11-27   # 2022-2026
                                                     (and the Q4 2024 release's restated FY2023 EPS)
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
import build_mnst as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-06-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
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


def bump_print(f, i):
    p = f["prints"][i]
    r = p["raw"]
    r["sales_k"] = round(r["sales_k"] * 1.1, 3)
    if r["gross_sales_k"] is not None:      # (2018-2021) a release with no gross sales keeps none
        r["gross_sales_k"] = round(r["gross_sales_k"] * 1.1, 3)
    p.update(B.derived(p))
    if i + 1 < len(f["prints"]):      # the next print's quarter-before sales are this print's
        q = f["prints"][i + 1]
        q["raw"]["sales_prev_q_k"] = r["sales_k"]
        q.update(B.derived(q))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, gross and net sales +10%", p["published"], lambda f, i=i: bump_print(f, i)))
        if p.get("gross_later"):      # (2018-2021) the 10-Q or 10-K's exact gross sales, from its own date
            cs.append((f"{p['quarter']} print, its later gross sales +10%", p["gross_later"]["published"],
                       lambda f, i=i: f["prints"][i]["gross_later"].update(
                           gross_sales_k=round(f["prints"][i]["gross_later"]["gross_sales_k"] * 1.1, 3))))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
            if p["fy_actual"].get("restates"):      # (2022-2026) the earlier year the Q4 release restates
                cs.append((f"{p['quarter']} print, restated earlier-year EPS +$0.10", p["published"],
                           lambda f, i=i: f["prints"][i]["fy_actual"].update(
                               restates={y: round(e + 0.10, 2) for y, e in f["prints"][i]["fy_actual"]["restates"].items()})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and net sales +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for kind, field in (("splits", "label"), ("buyback_programs", "note"), ("no_guide", "quote"),
                    ("company_names", "company"), ("listings", "symbol"),       # (2010-2013) the name and the symbol
                    ("successor_issuers", "quote")):                            # (2014-2017) the successor issuer
    for i, x in enumerate(facts0.get(kind, [])):
        if inside(x):
            cs.append((f"{kind} fact of {x['published']}, {field} changed", x["published"],
                       lambda f, i=i, kind=kind, field=field: f[kind][i].update({field: "CONTROL"})))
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
print(f"MNST {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
