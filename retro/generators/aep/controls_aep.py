#!/usr/bin/env python3
"""Controls for the AEP series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date
of the range, and require that no model dated before the fact's publication changes; report whether the first weekly date on or
after it changes (a fact that changes nothing is 'inert').

    python3 retro/generators/aep/controls_aep.py [--from 2007-01-01] [--to 2009-12-31] [--start 2008-01-01] [--end 2009-12-31]

build_aep.py checks every print against its raw figures, so a print's control raises its retail KWH 10% (the rate re-derived), each
statement's control (dated by its 10-Q or 10-K) raises its revenues 10%, each Q4 print's full-year ongoing EPS is raised $0.01, each
vintage's last-year EPS and revenue are raised, each ongoing EPS guide is raised by $0.10, each dividend is set to $0.99 a quarter and
the listing's exchange is set to CTRL. For 2010-2013 (AEP 2010-2013): --from 2010-01-01 --to 2013-12-31 --start 2010-01-01 --end
2013-12-31; each 2012 guidance withdrawal is also removed and the Q4 2011 release's 2012 words are set to CTRL. For 2014-2017
(AEP 2014-2017): --from 2014-01-01 --to 2017-12-31 --start 2014-01-06 --end 2017-12-31; each vintage's theme readings and watch-list words
are also set to CTRL (the display-only guides are raised like the others: their range is quoted). For 2018-2021 and 2022-2026 (AEP
2022-2026): --from 2022-01-01 --to 2026-12-11 --start 2022-01-03 --end 2026-12-11, with no change to the controls (a vintage's
theme-reading control also plants the watch-list words, so from the FY2023 10-K it puts ENERGY_TRANSITION back on the list).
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
import build_aep as B  # noqa: E402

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
    """The release's retail KWH +10%, its rate re-derived (the release's own figures)."""
    r = p["raw"]
    r["kwh_m"] = round(r["kwh_m"] * 1.1, 3)
    p["kwh_pct"] = B.g1(r["kwh_prior_m"], r["kwh_m"])


def bump_stmt(p):
    """The statement's revenues +10%, its rates re-derived."""
    s = p["stmt"]
    s["rev_m"] = round(s["rev_m"] * 1.1, 6)
    s.update(sales_pct=B.g1(s["rev_prior_m"], s["rev_m"]), opm=B.mg(s["oi_m"], s["rev_m"]),
             opm_bp=round((B.mg(s["oi_m"], s["rev_m"]) - B.mg(s["oi_prior_m"], s["rev_prior_m"])) * 100, 1))


inside = lambda x: a.frm <= x["published"] <= a.to
cs = []
for i, p in enumerate(facts0["prints"]):
    if inside(p):
        cs.append((f"{p['quarter']} print, retail KWH +10%", p["published"], lambda f, i=i: bump_print(f["prints"][i])))
    if a.frm <= p["stmt"]["published"] <= a.to:
        cs.append((f"{p['quarter']} statement, revenues +10%", p["stmt"]["published"], lambda f, i=i: bump_stmt(f["prints"][i])))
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
for i, w in enumerate(facts0.get("eps_guide_withdrawals", [])):     # (AEP 2010-2013) the 2012 guidance withdrawn: dropped
    if inside(w):
        cs.append((f"FY{w['fy']} guide withdrawal of {w['published']} ({w['doc']}), removed", w["published"],
                   lambda f, i=i: f["eps_guide_withdrawals"].pop(i)))
for i, w in enumerate(facts0.get("eps_guide_words", [])):           # (AEP 2010-2013) the Q4 2011 release's 2012 words, text only
    if inside(w):
        cs.append((f"FY{w['fy']} guide words of {w['published']} ({w['doc']}), quote CTRL", w["published"],
                   lambda f, i=i: f["eps_guide_words"][i].update(quote="CTRL")))
for i, v in enumerate(facts0["history_vintages"]):        # (AEP 2014-2017) each vintage's theme readings and watch-list words: CTRL
    if inside(v) and v.get("theme_reads"):
        cs.append((f"{v['fy_label']} vintage, theme readings and watch-list words CTRL", v["published"],
                   lambda f, i=i: (f["history_vintages"][i]["theme_reads"].update({k: "CTRL" for k in f["history_vintages"][i]["theme_reads"]}),
                                   f["history_vintages"][i].update(reserves_quote="CTRL", transition_quote="CTRL"))))
for i, d in enumerate(facts0["dividends"]):
    if inside(d):
        cs.append((f"dividend of {d['published']}, $0.99 a quarter", d["published"], lambda f, i=i: f["dividends"][i].update(quarterly=0.99)))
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
print(f"AEP {len(dates)} dates, {len(cs)} controls: {live} change dates on or after their publication, {len(cs) - live} inert, "
      f"{bad} change an earlier date")
sys.exit(1 if bad else 0)
