#!/usr/bin/env python3
"""Controls for the BAX series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date, and require
that no model dated before the fact's publication changes; say whether the first weekly date on or after it does ('inert' if none does).

    python3 retro/generators/bax/controls_bax.py [START END]     # default 2008-01-01 2009-12-31; then 2010-01-04 2013-12-31, 2014-01-06 2017-12-31, 2018-01-01 2021-12-31,
                                                                 # 2022-01-03 2026-12-18
    python3 retro/generators/bax/controls_bax.py START END 1/3   # one part of the controls, to keep each run short
"""
import contextlib
import copy
import datetime as dt
import functools
import io
import json
import os
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_bax as B  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(START, END, sorted(raw), facts0["prints"])


def bump_print(p):                 # a print, or the figures its own 10-Q reports in their place
    r = p["raw"]
    r["rev_m"] *= 1.1
    gm = lambda c, n: round((n - c) / n * 100, 2)
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    m, m0 = gm(r["cost_m"], r["rev_m"]), gm(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct(r["rev_prior_m"], r["rev_m"]),
             gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1))


CS = []
for i, p in enumerate(facts0["prints"]):
    CS.append((f"{p['quarter']} print, net sales +10%", p["published"], ("print", i)))
    CS.append((f"{p['quarter']} print, growth at constant rates +3 points", p["published"], ("cc", i)))
    if "fy_actual" in p:
        CS.append((f"{p['quarter']} print, full-year EPS +$0.01", p["published"], ("fy", i)))
        if "excluded" in p["fy_actual"]:                     # a year left out has no EPS in the models: its reason instead
            CS[-1] = (f"{p['quarter']} print, the year kept in the history", p["published"], ("keep", i))
        if "restates" in p["fy_actual"]:
            CS.append((f"{p['quarter']} print, the restated year before, net sales +$0.5B", p["published"], ("prior", i)))
    for j, x in enumerate(p.get("restated", [])):
        CS.append((f"{p['quarter']} as its 10-Q reports it, net sales +10%", x["published"], ("rest", (i, j))))
for i, v in enumerate(facts0["history_vintages"]):
    CS.append((f"{v['fy_label']} vintage, last year's EPS +$0.01", v["published"], ("vint", i)))
    CS.append((f"{v['fy_label']} vintage, last year's net sales +$0.5B", v["published"], ("vrev", i)))
for i, g in enumerate(facts0["guides"]):
    if "eps_guide" in g:
        CS.append((f"FY{g['fy']} EPS range of {g['doc']} +$0.10", g["published"], ("eps", i)))
    if "rev_guide_cc" in g:
        CS.append((f"FY{g['fy']} sales range of {g['doc']} +5 points", g["published"], ("rev", i)))
    if "q_guide_cc" in g:
        CS.append((f"{g['q_period']} sales range of {g['doc']} +5 points", g["published"], ("qrev", i)))
    if "q_unused" in g:
        CS.append((f"reason for no next-quarter sales range of {g['doc']}", g["published"], ("qwords", i)))
    if "eps_unused" in g:
        CS.append((f"FY{g['fy']} reason for no EPS range of {g['doc']}", g["published"], ("words", i)))
for i, x in enumerate(facts0.get("notices", [])):
    CS.append((f"the statement on {x['topic']}", x["published"], ("notice", i)))
for i, x in enumerate(facts0.get("separation", [])):
    CS.append((f"the separation, {x['stage']}", x["published"], ("sep", i)))
for i, x in enumerate(facts0.get("distributions", [])):      # in force from its day, not from its announcement
    CS.append(("the distribution's business line and name", x["effective"], ("dist", i)))
for i, x in enumerate(facts0.get("sold", [])):               # (BAX 2022-2026) a business sold for cash, and what else a vintage or guide says
    CS.append((f"the sale of {x['name']}", x["published"], ("sold", i)))
for i, v in enumerate(facts0["history_vintages"]):
    if "glp1_acknowledged" in v or "glp1_note" in v:
        CS.append((f"{v['fy_label']} vintage, GLP1 reading", v["published"], ("glp1", i)))
for i, g in enumerate(facts0["guides"]):
    if "basis_note" in g:
        CS.append((f"growth basis of {g['doc']}", g["published"], ("basis", i)))
for i, d in enumerate(facts0["dividends"]):
    CS.append((f"dividend of {d['published']} at $0.99", d["published"], ("div", i)))


# facts of the range, and those of the 220 days before it that are still in force on its first dates
LO = (dt.date.fromisoformat(START) - dt.timedelta(days=220)).isoformat()
CS = [c for c in CS if LO <= c[1] <= END]
if len(sys.argv) > 3:
    _i, _n = map(int, sys.argv[3].split("/"))
    CS = CS[_i - 1::_n]
B.retro_tool.load_taxonomy = functools.lru_cache(None)(B.retro_tool.load_taxonomy)   # read each file once: the controls change only `facts`
B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)


def alter(f, kind, i):
    if kind == "print":
        bump_print(f["prints"][i])
    elif kind == "rest":
        bump_print(f["prints"][i[0]]["restated"][i[1]])
    elif kind == "cc":
        for k in ("cc_pct", "bio_cc_pct"):
            if f["prints"][i][k] is not None:                # BioScience is not reported once distributed
                f["prints"][i][k] = f["prints"][i]["raw"][k] = f["prints"][i][k] + 3
    elif kind == "keep":
        del f["prints"][i]["fy_actual"]["excluded"]
    elif kind == "prior":
        for x in f["prints"][i]["fy_actual"]["restates"].values():
            x["revenue_usd_b"] += 0.5
    elif kind == "words":
        f["guides"][i]["eps_unused"] = "ALTERED"
    elif kind == "qwords":
        f["guides"][i]["q_quote"] = "ALTERED"
    elif kind == "notice":
        f["notices"][i]["quote"] = "ALTERED"
    elif kind == "sold":
        f["sold"][i]["effective"] = "ALTERED"
    elif kind == "glp1":
        v = f["history_vintages"][i]
        v.update(glp1_note="ALTERED") if "glp1_note" in v else v["glp1_acknowledged"].update(quote="ALTERED")
    elif kind == "basis":
        f["guides"][i]["basis_note"] = "ALTERED"
    elif kind == "sep":
        f["separation"][i]["quote"] = "ALTERED"
    elif kind == "dist":
        f["distributions"][i].update(business_line="ALTERED", name="ALTERED")
    elif kind == "fy":
        f["prints"][i]["fy_actual"]["eps_normalized"] += 0.01
    elif kind in ("vint", "vrev"):
        d = f["history_vintages"][i]["eps_normalized" if kind == "vint" else "revenue_usd_b"]
        d[max(d)] += 0.01 if kind == "vint" else 0.5
    elif kind == "eps":
        f["guides"][i]["eps_guide"] = [x + 0.10 for x in f["guides"][i]["eps_guide"]]
    elif kind == "rev":
        f["guides"][i]["rev_guide_cc"] = [x + 5 for x in f["guides"][i]["rev_guide_cc"]]
    elif kind == "qrev":
        f["guides"][i]["q_guide_cc"] = [x + 5 for x in f["guides"][i]["q_guide_cc"]]
    else:
        f["dividends"][i]["quarterly"] = 0.99


def models(change):
    f, tmp = copy.deepcopy(facts0), tempfile.mkdtemp()
    if change:
        alter(f, *change)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for d in dates:
                B.build(d, f, raw, spx, engine, tmp)
        return {d: open(os.path.join(tmp, d, "model.py"), encoding="utf-8").read() for d in dates}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(models, [None] + [c[2] for c in CS]))
    base, bad, live = res[0], 0, 0
    for (name, pub, _), r in zip(CS, res[1:]):
        ch = [d for d in dates if r[d] != base[d]]
        early = [d for d in ch if d < pub]
        first = min((d for d in dates if d >= pub), default=None)
        bad, live = bad + bool(early), live + bool(ch)
        print(f"{name} (published {pub}): {len(ch)} dates change{f', {ch[0]} to {ch[-1]}' if ch else ''}; before publication {len(early)}; first weekly date {first} "
              f"{'changes' if first in ch else 'unchanged'}")
    print(f"BAX {len(dates)} dates, {len(CS)} controls: {live} change dates, {len(CS) - live} inert, {bad} change an earlier date")
    sys.exit(1 if bad else 0)
