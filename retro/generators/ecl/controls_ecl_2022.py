#!/usr/bin/env python3
"""Controls for the ECL 2022-2026 facts (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/ecl/controls_ecl_2022.py [--from 2022-01-01] [--to 2026-12-18] [--start 2021-07-01] [--end 2026-12-18]

The generic retro/tools/controls.py alters a print's eps_q alone, which build_ecl.py's check that every print matches its raw
figures refuses; here each print's net sales and its quarter EPS are raised 10% with every derived field re-derived, each Q4 print's
full-year EPS, each vintage's last-year EPS and revenue are raised, each guide's EPS range is raised by $0.10, its organic and
reported sales ranges by 5 points and its margin guide by 1 point, its words and quarter range are replaced, each vintage's first segment,
dividend and theme notes are altered. Each control rebuilds the weekly dates from July 2021, in four processes, and one more run
applies every control at once to all 731 dates of 2008-2021, where nothing may change; the price chart is read once and kept in memory.
"""
import argparse
import multiprocessing
import contextlib
import copy
import functools
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_ecl as B  # noqa: E402

B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)     # build() reads it once a date and never changes it

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2022-01-01")
ap.add_argument("--to", default="2026-12-18")
ap.add_argument("--start", default="2021-07-01")
ap.add_argument("--part", default="0/1", help="k/n: every n-th control from the k-th, so parts can run side by side")
ap.add_argument("--end", default="2026-12-18")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
full = raw                                       # the single controls need no price before 2011: fewer days to sort, the same models
raw = {d: v for d, v in full.items() if d >= "2011-01-01"}
dates = B.weekly_dates(a.start, a.end, sorted(raw), facts0["prints"])
early_dates = B.weekly_dates("2008-01-01", "2021-12-31", sorted(full), facts0["prints"])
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
    """Net sales (reported and at fixed rates) and the quarter's EPS +10%, every derived field re-derived as check_print does."""
    r = p["raw"]
    r["rev_m"], r["fc_m"], r["eps_q"] = round(r["rev_m"] * 1.1, 6), round(r["fc_m"] * 1.1, 6), round(r["eps_q"] * 1.1, 6)
    ss, ss0 = r.get("special_sales_m", 0), r.get("special_sales_prior_m", 0)
    n, n0 = r["rev_m"] + ss, r["rev_prior_m"] + ss0
    m = round((r["oi_m"] + ss + r["special_m"] + r["special_cogs_m"]) / n * 100, 2)
    m0 = round((r["oi_prior_m"] + ss0 + r["special_prior_m"] + r["special_cogs_prior_m"]) / n0 * 100, 2)
    g = round((n - r["cogs_m"] + r["special_cogs_m"]) / n * 100, 2)
    g0 = round((n0 - r["cogs_prior_m"] + r["special_cogs_prior_m"]) / n0 * 100, 2)
    pct = lambda a_, b: round((b / a_ - 1) * 100 + 0.0, 1)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct(r.get("rev_comp_m", r["rev_prior_m"]), r["rev_m"]), fc_pct=pct(r["fc_prior_m"], r["fc_m"]),
             op_margin=m, op_margin_bp=round((m - m0) * 100 + 0.0, 1), gross_margin=g, gross_margin_bp=round((g - g0) * 100 + 0.0, 1),
             eps_q=r["eps_q"], eps_pct=pct(r["eps_q_prior"], r["eps_q"]))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales and EPS +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
        if "fy_actual" in p:
            cs.append((f"{p['quarter']} print, full-year EPS +0.01", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
        if "pf_base" in p:
            cs.append((f"{p['quarter']} print, its pro forma base set to $99B", p["published"], lambda f, i=i: f["prints"][i]["pf_base"].update(rev_b=99.0)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, g in enumerate(facts0["guides"]):
    if not inside(g):
        continue
    for fld, step in (("eps_guide", 0.10), ("fy_organic", 5.0), ("fy_reported", 5.0), ("q_organic", 5.0), ("margin_step_bp", 100.0), ("margin_pct", 1.0)):
        if fld in g:
            cs.append((f"FY{g['fy']} {fld} of {g['published']} ({g['doc']}), +{step:g}", g["published"],
                       lambda f, i=i, fld=fld, step=step: f["guides"][i].update({fld: [x + step for x in f["guides"][i][fld]]})))
    if "withdrawn_quote" in g:
        cs.append((f"FY{g['fy']} withdrawal of {g['published']} ({g['doc']}), removed", g["published"], lambda f, i=i: f["guides"][i].pop("withdrawn_quote")))
    for fld in ("rev_words", "q_eps"):
        if fld in g:
            cs.append((f"FY{g['fy']} {fld} of {g['published']} ({g['doc']})", g["published"], lambda f, i=i, fld=fld: f["guides"][i].update({fld: "ALTERED"})))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its first segment +1.0", v["published"],
                   lambda f, i=i: f["history_vintages"][i]["groups"][0].__setitem__(1, f["history_vintages"][i]["groups"][0][1] + 1.0)))
        cs.append((f"{v['fy_label']} vintage of {v['published']}, its dividend set to $9.99", v["published"],
                   lambda f, i=i: f["history_vintages"][i].update(dividend_annual=9.99)))
        for n in [x for x in ("retail_note", "energy_note", "ev_note", "crypto_note", "ai_note", "glp1_note") if x in v]:
            cs.append((f"{v['fy_label']} vintage of {v['published']}, its {n}", v["published"],
                       lambda f, i=i, n=n: f["history_vintages"][i].update({n: "ALTERED"})))


def one(k):
    f = copy.deepcopy(facts0)
    if k >= 0:
        cs[k][2](f)
    return build_all(f)


def check(k):
    r, (name, pub, _) = one(k), cs[k]
    ch = [d for d in dates if r[d] != base[d]]
    early = [d for d in ch if d < pub]
    first = min((d for d in dates if d >= pub), default=None)
    return bool(early), bool(ch), (
        f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
        f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}")


def early(j):
    """One slice of 2008-2021, built from the sheet as it is and with every control applied: the dates that differ."""
    f = copy.deepcopy(facts0)
    for c in cs:
        c[2](f)
    ds, out = early_dates[j::4], [tempfile.mkdtemp(dir=tmp) for _ in range(2)]
    with contextlib.redirect_stdout(io.StringIO()):
        for d in ds:
            B.build(d, facts0, full, spx, engine, out[0])
            B.build(d, f, full, spx, engine, out[1])
    return len(ds), [d for d in ds if open(f"{out[0]}/{d}/model.py").read() != open(f"{out[1]}/{d}/model.py").read()]


bad = live = 0
try:
    base = one(-1)
    with multiprocessing.get_context("fork").Pool(4) as pool:
        es = pool.map(early, range(4), chunksize=1)
        moved = sorted(d for e in es for d in e[1])
        print(f"every control at once on the {sum(e[0] for e in es)} dates of 2008-2021: {len(moved)} change {moved[:3]}", flush=True)
        bad += len(moved)
        k_, n_ = map(int, a.part.split("/"))
        cs_i = range(k_, len(cs), n_)
        for b, l_, line in pool.imap(check, cs_i):
            bad += b
            live += l_
            print(line, flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"ECL {len(dates)} dates, {len(cs_i)} controls: {live} change dates on or after their publication, {len(cs_i) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
