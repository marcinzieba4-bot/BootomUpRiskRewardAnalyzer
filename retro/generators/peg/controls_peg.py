#!/usr/bin/env python3
"""Controls for the PEG series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/peg/controls_peg.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

build_peg.py checks every print against its raw figures, so a print's control raises its PSE&G earnings 10% and its revenues 10% (the
rates re-derived), each Q4 print's full-year operating EPS is raised $0.01, each vintage's last-year EPS and revenue are raised, each
operating EPS guide is raised by $0.10 (and each guide on a recurring basis loses that basis), each dividend is set to $0.99 a quarter,
the listing's exchange is set to CTRL and the split's ratio is set to 3 (the builder must then refuse the dates from its effective date).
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
import build_peg as B  # noqa: E402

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
    out = os.path.join(tmp, "m")
    with contextlib.redirect_stdout(io.StringIO()):
        for d in dates:
            B.build(d, f, raw, spx, engine, out)
    res = {d: open(os.path.join(out, d, "model.py"), encoding="utf-8").read() for d in dates}
    shutil.rmtree(out)
    return res


def bump_print(p):
    """The release's PSE&G earnings and revenues +10%, the rates re-derived (the release's own figures)."""
    r = p["raw"]
    r["pseg_m"] = round(r["pseg_m"] * 1.1, 3)
    r["rev_m"] = round(r["rev_m"] * 1.1, 3)
    p.update(pseg_pct=B.g1(r["pseg_prior_m"], r["pseg_m"]), sales_b=round(r["rev_m"] / 1000, 3), sales_pct=B.g1(r["rev_prior_m"], r["rev_m"]),
             opm=B.mg(r["oi_m"], r["rev_m"]), opm_bp=round((B.mg(r["oi_m"], r["rev_m"]) - B.mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, PSE&G earnings and revenues +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
    if inside(p) and "fy_actual" in p:
        cs.append((f"{p['quarter']} full-year actuals, EPS +0.01", p["published"],
                   lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])     # (WMB 2010-2013) an excluded latest year leaves the last kept year as the one altered
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["eps_guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["eps_guides"][i].update(eps_guide=[x + 0.10 for x in f["eps_guides"][i]["eps_guide"]])))
        if "basis_recurring" in g:
            cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), its recurring basis dropped", g["published"],
                       lambda f, i=i: f["eps_guides"][i].pop("basis_recurring")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
for i, x in enumerate(facts0["listings"]):
    if inside(x):
        cs.append((f"listing of {x['published']}, exchange CTRL", x["published"], lambda f, i=i: f["listings"][i].update(exchange="CTRL")))
class Refused(Exception):
    pass


def build_or_refuse(f):
    try:
        return build_all(f)
    except (AssertionError, SystemExit) as e:
        raise Refused(str(e))


try:
    base = build_all(facts0)
    # the split's ratio set to 3: the builder must refuse every date from its effective date (and none before)
    for x in facts0["splits"]:
        f = copy.deepcopy(facts0)
        next(s_ for s_ in f["splits"] if s_["effective"] == x["effective"])["ratio"] = 3.0
        pre = [d for d in dates if d < x["effective"]]
        post = [d for d in dates if d >= x["effective"]]
        out = os.path.join(tmp, "s")
        with contextlib.redirect_stdout(io.StringIO()):
            for d in pre:
                B.build(d, f, raw, spx, engine, out)
        same = all(open(os.path.join(out, d, "model.py"), encoding="utf-8").read() == base[d] for d in pre)
        refused = 0
        for d in post:
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    B.build(d, f, raw, spx, engine, out)
            except AssertionError:
                refused += 1
        shutil.rmtree(out, ignore_errors=True)
        print(f"split of {x['effective']}, ratio 3: {len(pre)} earlier dates {'unchanged' if same else 'CHANGED'}, {refused} of {len(post)} "
              "later dates refused", flush=True)
        assert same and refused == len(post)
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
print(f"PEG {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
