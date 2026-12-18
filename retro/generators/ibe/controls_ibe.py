#!/usr/bin/env python3
"""Controls for the IBE series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/ibe/controls_ibe.py [--from 2006-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

build_ibe.py checks every print's derived quarter against its year-to-date figures, so a print's control raises its YTD revenue
10% (the quarter and the rates re-derived; a later print that subtracts it keeps its own copy of the earlier figures), each Q4 print's
full-year EPS is raised €0.01, each vintage's last-year EPS and revenue are raised, each EPS guide's growth is raised 5 points (a
bound becomes a point), each dividend is set to €0.99, each multi-year target's quote, each pending deal's and closing's note and the
split's note are changed, and the listing's exchange is set to CTRL. From the 2010-2013 batch: a net profit growth range is moved
up 5 points at both ends, and each capital note and CLOUD reading is changed to CTRL.
From the 2014-2017 batch: a net profit point is raised €100M, a net profit growth point 5 points, and every theme reading (CLOUD,
ECOMMERCE, STREAMING, ENERGY_TRANSITION) is changed to CTRL.
From the 2018-2021 batch: a net profit range in euros is moved up €100M at both ends; the EV and CRYPTO readings are changed to CTRL.
From the 2022-2026 batch: a guide with no field has its reason changed to CTRL; each deal termination's note and the later kind
reading are changed to CTRL; the GENAI and GLP1 readings are changed to CTRL with the others.

    python3 retro/generators/ibe/controls_ibe.py --from 2021-12-31 --to 2026-12-11 --start 2022-01-03 --end 2026-12-11

    python3 retro/generators/ibe/controls_ibe.py --from 2017-12-31 --to 2021-12-31 --start 2018-01-01 --end 2021-12-31

    python3 retro/generators/ibe/controls_ibe.py --from 2013-12-31 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31

    python3 retro/generators/ibe/controls_ibe.py --from 2009-12-31 --to 2013-12-31 --start 2010-01-01 --end 2013-12-31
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
import build_ibe as B  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--from", dest="frm", default="2006-01-01")
ap.add_argument("--to", default="2009-12-31")
ap.add_argument("--start", default="2008-01-01")
ap.add_argument("--end", default="2009-12-31")
a = ap.parse_args()
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(a.start, a.end, sorted(B.trading_days(B.SYMBOL)), facts0["prints"])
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
    """The print's YTD revenue +10%, its derived quarter and rates re-derived."""
    p["ytd"]["rev"][0] = round(p["ytd"]["rev"][0] * 1.1, 6)
    r = p["raw"]
    r["rev_m"] = p["ytd"]["rev"][0] - (p["ytd_prev"]["rev"][0] if "ytd_prev" in p else 0)
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=B.g1(r["rev_prior_m"], r["rev_m"]), opm=round(B.mg(r["ebit_m"], r["rev_m"]), 2),
             opm_bp=round((B.mg(r["ebit_m"], r["rev_m"]) - B.mg(r["ebit_prior_m"], r["rev_prior_m"])) * 100 + 0.0, 1),
             ptm=round(B.mg(r["pbt_m"], r["rev_m"]), 2),
             ptm_bp=round((B.mg(r["pbt_m"], r["rev_m"]) - B.mg(r["pbt_prior_m"], r["rev_prior_m"])) * 100 + 0.0, 1))


def bump_guide(g):
    if g["kind"] == "np_growth_range":   # (IBE 2010-2013) both ends +5 points
        g.update(low_pct=g["low_pct"] + 5.0, high_pct=g["high_pct"] + 5.0)
        return
    if g["kind"] == "np_point":          # (IBE 2014-2017) net profit +€100M
        g["np_m"] += 100.0
        return
    if g["kind"] == "np_growth_point":   # (IBE 2014-2017) +5 points
        g["growth_pct"] += 5.0
        return
    if g["kind"] == "np_range":          # (IBE 2018-2021) both ends +€100M
        g.update(low_m=g["low_m"] + 100.0, high_m=g["high_m"] + 100.0)
        return
    if g["kind"] == "no_field":          # (IBE 2022-2026) its reason changed
        g["note"] = "CTRL"
        return
    g["growth_pct"] = g.get("growth_pct", 25.0) + 5.0
    g["kind"] = "growth_point"


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, YTD revenue +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
    if inside(p) and "fy_actual" in p:
        cs.append((f"{p['quarter']} full-year actuals, EPS +0.01", p["published"],
                   lambda f, i=i: f["prints"][i]["fy_actual"].update(eps_normalized=f["prints"][i]["fy_actual"]["eps_normalized"] + 0.01)))
for i, v in enumerate(facts0["history_vintages"]):
    if inside(v):
        y = max(v["eps_normalized"])
        cs.append((f"{v['fy_label']} vintage, its {y} EPS +0.01 and revenue +0.5", v["published"],
                   lambda f, i=i, y=y: (f["history_vintages"][i]["eps_normalized"].update({y: f["history_vintages"][i]["eps_normalized"][y] + 0.01}),
                                        f["history_vintages"][i]["revenue_eur_b"].update({y: f["history_vintages"][i]["revenue_eur_b"][y] + 0.5}))))
for i, g in enumerate(facts0["eps_guides"]):
    if inside(g):
        cs.append((f"FY{g['fy']} EPS guide of {g['published']} ({g['doc']}), growth +5 points", g["published"],
                   lambda f, i=i: bump_guide(f["eps_guides"][i])))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, €0.99", d["published"], lambda f, i=i: f["dividends"][i].update(annual=0.99)))
for k, fld in (("multi_year_targets", "quote"), ("pending_deals", "note"), ("deal_closings", "note"), ("splits", "note")):
    for i, x in enumerate(facts0[k]):
        if inside(x):
            cs.append((f"{k} of {x['published']}, {fld} CTRL", x["published"], lambda f, i=i, k=k, fld=fld: f[k][i].update({fld: "CTRL"})))
for k, fld in (("capital_notes", "note"), ("theme_reads", "reading"), ("deal_terminations", "note")):   # (IBE 2010-2013; 2022-2026)
    for i, x in enumerate(facts0.get(k, [])):
        if inside(x):
            cs.append((f"{k} of {x['published']}, {fld} CTRL", x["published"], lambda f, i=i, k=k, fld=fld: f[k][i].update({fld: "CTRL"})))
if "kind_reading_later" in facts0 and inside(facts0["kind_reading_later"]):   # (IBE 2022-2026)
    cs.append(("the later kind reading, CTRL", facts0["kind_reading_later"]["published"],
               lambda f: f["kind_reading_later"].update(reading="CTRL")))
for i, x in enumerate(facts0["listings"]):
    if inside(x):
        cs.append((f"listing of {x['published']}, exchange CTRL", x["published"], lambda f, i=i: f["listings"][i].update(exchange="CTRL")))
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
print(f"IBE {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
