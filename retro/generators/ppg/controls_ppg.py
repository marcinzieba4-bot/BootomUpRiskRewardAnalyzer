#!/usr/bin/env python3
"""Controls for the PPG series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/ppg/controls_ppg.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]
    python3 retro/generators/ppg/controls_ppg.py --from 2010-01-01 --to 2013-12-31 --start 2009-10-01 --end 2013-12-31 --jobs 4
    python3 retro/generators/ppg/controls_ppg.py --from 2014-01-01 --to 2017-12-31 --start 2013-12-15 --end 2017-12-31 --jobs 4
    python3 retro/generators/ppg/controls_ppg.py --from 2018-01-01 --to 2021-12-31 --start 2017-12-15 --end 2021-12-31 --jobs 4
    python3 retro/generators/ppg/controls_ppg.py --from 2022-01-01 --to 2026-12-18 --start 2021-12-15 --end 2026-12-18 --jobs 4

Each print's net sales are raised by 3% (its growth rates and margins re-derived) and its quarter EPS by $0.01, each Q4 print's
full-year EPS by $0.10, each vintage's last-year EPS and revenue, the recasts of 2006, 2013 and 2015, each currency effect by 3 points, each
quarter EPS range by $0.10, a 10-Q's words on currency ('fx_words') replaced and each dividend rate by $0.01. From 2018 also: each guide's ranges by
one point or $0.10 (its words replaced), a revised print's sales growth by 3 points and a notice's words replaced.
"""
import argparse
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
RETRO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, RETRO)
import build_ppg as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2007-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
ap.add_argument("--jobs", type=int, default=1)
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("PPG"), B.load_series("^GSPC")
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


inside = lambda x: a.frm <= x["published"] <= a.to


def bump(p):
    """A print with net sales 3% higher (the coatings segments take the difference), its derived fields re-derived."""
    r = p["raw"]
    d = round(r["rev_m"] * 0.03)
    r["rev_m"] += d
    r["coat_m"] += d
    m, m0 = (r["rev_m"] - r["cos_m"]) / r["rev_m"] * 100, (r["rev_prior_m"] - r["cos_prior_m"]) / r["rev_prior_m"] * 100
    t, t0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
    p.update(sales_b=round(r["rev_m"] / 1000, 3), sales_pct=round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1),
             coat_pct=round((r["coat_m"] / r["coat_prior_m"] - 1) * 100, 1), gross_margin=round(m, 2),
             gross_margin_bp=round((m - m0) * 100, 1), pretax_margin=round(t, 2), pretax_margin_bp=round((t - t0) * 100, 1),
             eps_q=round(p["eps_q"] + 0.01, 2))


cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, net sales +3% and quarter EPS +$0.01", p["published"], lambda f, i=i: bump(f["prints"][i])))
        if p.get("fy_actual"):
            cs.append((f"{p['quarter']} print, full-year EPS +$0.10", p["published"],
                       lambda f, i=i: f["prints"][i]["fy_actual"].update(
                           eps_normalized=round(f["prints"][i]["fy_actual"]["eps_normalized"] + 0.10, 2))))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_usd_b"].update({y: f["history_vintages"][i]["revenue_usd_b"][y] + 0.5}))))
for i, r in enumerate(facts0["history_restatements"]):
    if inside(r):
        if not r["eps_normalized"]:      # 2014-2017: a year's net sales alone
            cs.append((f"history restatement of {r['published']} ({r['source']}), net sales +0.5", r["published"],
                       lambda f, i=i: f["history_restatements"][i]["revenue_usd_b"].update(
                           {y: round(v + 0.5, 3) for y, v in f["history_restatements"][i]["revenue_usd_b"].items()})))
            continue
        cs.append((f"history restatement of {r['published']} ({r['source']}), EPS +0.01", r["published"],
                   lambda f, i=i: f["history_restatements"][i]["eps_normalized"].update(
                       {y: round(e + 0.01, 2) for y, e in f["history_restatements"][i]["eps_normalized"].items()})))
for i, x in enumerate(facts0["fx_effects"]):
    if inside(x):
        cs.append((f"{x['quarter']} currency effect ({x['source']}), +3 points", x["published"],
                   lambda f, i=i: f["fx_effects"][i].update(fx_pct=f["fx_effects"][i]["fx_pct"] + 3)))
for i, g in enumerate(facts0["quarter_guides"]):
    if inside(g):
        cs.append((f"{g['quarter']} EPS range of {g['published']} ({g['doc']}), +$0.10", g["published"],
                   lambda f, i=i: f["quarter_guides"][i].update(q_eps=[round(x + 0.10, 2) for x in f["quarter_guides"][i]["q_eps"]])))
for i, w in enumerate(facts0.get("fx_words", [])):
    if inside(w):
        cs.append((f"{w['quarter']} currency words ({w['source']})", w["published"], lambda f, i=i: f["fx_words"][i].update(words="CONTROL")))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']} ({d['source']}), +$0.01 a quarter", d["published"],
                   lambda f, i=i: f["dividends"][i].update(quarterly=round(f["dividends"][i]["quarterly"] + 0.01, 3))))


def bump_guide(g):
    for k, step in (("rev_lc", 1.0), ("eps_guide", 0.10), ("eps_exam", 0.10)):
        if k in g:
            g[k] = [round(x + step, 2) for x in g[k]]
    if "q_sales" in g:
        g["q_sales"]["range"] = [x + 1.0 for x in g["q_sales"]["range"]]
    for k in ("rev_words", "eps_words", "withdrawn"):
        if k in g:
            g[k] = "CONTROL"
    if "volume" in g:
        g["volume"]["words"] = "CONTROL"


def bump_revision(r):
    r["raw"]["rev_m"] += 100
    r["raw"]["coat_m"] += 100
    p = {"raw": copy.deepcopy(r["raw"]), "eps_q": r["eps_q"]}
    p["raw"]["rev_m"] = round(p["raw"]["rev_m"] / 1.03)
    p["raw"]["coat_m"] = p["raw"]["rev_m"]
    bump(p)
    r.update(p)


for i, g in enumerate(facts0["guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} guide of {g['published']} ({g['doc']})", g["published"], lambda f, i=i: bump_guide(f["guides"][i])))
for i, r in enumerate(facts0.get("print_revisions", [])):
    if inside(r):
        cs.append((f"{r['quarter']} as revised ({r['source']})", r["published"], lambda f, i=i: bump_revision(f["print_revisions"][i]["fields"])))
for i, n in enumerate(facts0.get("notices", [])):
    if inside(n):
        cs.append((f"notice of {n['published']} ({n['source']})", n["published"], lambda f, i=i: f["notices"][i].update(text="CONTROL")))


def altered(i):
    f = copy.deepcopy(facts0)
    cs[i][2](f)
    r = build_all(f)
    return [d for d in dates if r[d] != base[d]]


try:
    base = build_all(facts0)
    bad = live = 0
    with mp.get_context("fork").Pool(a.jobs) as pool:
        for (name, pub, _), ch in zip(cs, pool.imap(altered, range(len(cs)))):
            early = [d for d in ch if d < pub]
            first = min((d for d in dates if d >= pub), default=None)
            bad += bool(early)
            live += bool(ch)
            print(f"{name} (published {pub}): {len(ch)} dates change, first {ch[0] if ch else '-'}, last {ch[-1] if ch else '-'}; "
                  f"before publication {len(early)}; first weekly date on/after it {first} {'changes' if first in ch else 'unchanged'}",
                  flush=True)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"PPG {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
