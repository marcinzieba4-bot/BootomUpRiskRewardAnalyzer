#!/usr/bin/env python3
"""Controls for the ELV series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/elv/controls_elv.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

Each print's operating revenue is raised 10% with its operating gain and every derived field re-derived (a Q4 print's full-year operating
revenue +0.5 and EPS +0.01 too); each vintage's last-year operating revenue and EPS are raised; each guide's EPS range is raised $0.05 and,
as a separate control, its operating revenue 1%. (2010-2013) A guide with a one-sided EPS bound or words only has that text altered, and
each dividend rate is raised $0.20. (2014-2017) A change of name and each deal's state are altered too. The controls run in parallel, each in its own scratch folder.
    python3 retro/generators/elv/controls_elv.py --from 2009-10-01 --to 2013-12-31 --start 2010-01-04 --end 2013-12-31
    python3 retro/generators/elv/controls_elv.py --from 2013-10-01 --to 2017-12-31 --start 2014-01-01 --end 2017-12-31
    python3 retro/generators/elv/controls_elv.py --from 2017-10-01 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31
    python3 retro/generators/elv/controls_elv.py --from 2021-10-01 --to 2026-12-18 --start 2022-01-01 --end 2026-12-18
"""
import argparse
import contextlib
import copy
import io
import json
import multiprocessing
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_elv as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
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
    out = tempfile.mkdtemp(dir=tmp)
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    if "fy_actual" in p:
        fa = p["fy_actual"]
        fa["revenue_usd_b"] = round(fa["revenue_usd_b"] + 0.5, 4)
        if fa["eps_normalized"] is not None:
            fa["eps_normalized"] = round(fa["eps_normalized"] + 0.01, 4)
    x = p["raw"]
    x["rev_m"] = round(x["rev_m"] * 1.1, 1)
    x["og_m"] = round(x["rev_m"] - x["ben_m"] - x["sga_m"] - x["drugs_m"], 1)
    p.update({k: v for k, v in B.derived(p["raw"]).items()})


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["revenue_usd_b"])

        def bump_v(f, i=i, y=y):
            v_ = f["history_vintages"][i]
            v_["revenue_usd_b"][y] = v_["revenue_usd_b"][y] + 0.5
            ye = max(v_["eps_normalized"])
            v_["eps_normalized"][ye] = v_["eps_normalized"][ye] + 0.01
        cs.append((f"{v['fy_label']} vintage, its {y} revenue +0.5 and last kept year's EPS +0.01", v["published"], bump_v))
for i, g in enumerate(facts0["guides"]):
    if inside(g):
        if g.get("eps_guide"):
            cs.append((f"FY{g['fy']} guide of the {g['doc']}, EPS +$0.05", g["published"],
                       lambda f, i=i: f["guides"][i].update(eps_guide=[round(e + 0.05, 4) for e in f["guides"][i]["eps_guide"]])))
        else:
            k = "eps_bound" if g.get("eps_bound") else "note"
            cs.append((f"FY{g['fy']} guide of the {g['doc']}, its {k} text altered", g["published"],
                       lambda f, i=i, k=k: f["guides"][i].update({k: "ALTERED"})))
        if g.get("rev_guide_usd_b"):
            cs.append((f"FY{g['fy']} guide of the {g['doc']}, operating revenue +1%", g["published"],
                       lambda f, i=i: f["guides"][i].update(rev_guide_usd_b=[round(e * 1.01, 4) for e in f["guides"][i]["rev_guide_usd_b"]])))
        if g.get("withdrawn"):          # (2018-2021) a withdrawal removed: the range it voids stands again
            cs.append((f"FY{g['fy']} guide of the {g['doc']}, its withdrawal removed", g["published"],
                       lambda f, i=i: [f["guides"][i].pop(k) for k in ("withdrawn", "withdrawn_quote")]))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend rate ${d['annual']:.2f} +$0.20", d["published"], lambda f, i=i: f["dividends"][i].update(annual=f["dividends"][i]["annual"] + 0.2)))

for i, n in enumerate(facts0.get("company_names", [])):     # (2014-2017)
    if inside(n):
        cs.append((f"change of name to {n['name']}, name and symbol altered", n["published"],
                   lambda f, i=i: f["company_names"][i].update(name="ALTERED", symbol="ALT")))
for i, x in enumerate(facts0.get("deals", [])):
    if inside(x):
        cs.append((f"deal {x['deal']}, its state altered", x["published"], lambda f, i=i: f["deals"][i].update(note="ALTERED")))


def run(j):
    f = copy.deepcopy(facts0)
    cs[j][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != base[d]]


try:
    base = build_all(facts0)
    bad = live = 0
    with multiprocessing.get_context("fork").Pool() as pool:
        changes = pool.map(run, range(len(cs)), chunksize=1)
    for (name, pub, fn), ch in zip(cs, changes):
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad += bool(early)
        live += bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
              f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}",
              flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"ELV {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
