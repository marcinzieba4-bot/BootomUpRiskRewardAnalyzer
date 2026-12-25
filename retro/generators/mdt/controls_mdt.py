#!/usr/bin/env python3
"""Controls for the MDT series (in memory; nothing on disk changes): alter one value of each dated fact, rebuild every weekly date, and require
that no model dated before the fact's publication changes; say whether the first weekly date on or after it does ('inert' if none does).

    python3 retro/generators/mdt/controls_mdt.py [START END]     # default 2008-01-01 2009-12-31; 2010-01-04 2013-12-31; 2014-01-06 2017-12-31; 2018-01-01 2021-12-31;
                                                                 # 2022-01-03 2026-12-18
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
import build_mdt as B  # noqa: E402

START, END = sys.argv[1:3] if len(sys.argv) > 2 else ("2008-01-01", "2009-12-31")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates(START, END, sorted(raw), facts0["prints"])


def bump_print(p):
    r = p["raw"]
    r["rev_m"], r["comparable_m"] = r["rev_m"] * 1.1, r["comparable_m"] * 1.1
    gm = lambda c, n: round((n - c) / n * 100, 2)
    pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
    m, m0 = gm(r["cost_m"], r["rev_m"]), gm(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct(r["rev_prior_m"], r["rev_m"]), cc_pct=pct(r.get("comparable_prior_m", r["rev_prior_m"]), r["comparable_m"]),
             gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1))


CS = []
for i, p in enumerate(facts0["prints"]):
    CS.append((f"{p['quarter']} print, net sales +10%", p["published"], ("print", i)))
    if "fy_actual" in p:
        CS.append((f"{p['quarter']} print, full-year EPS +$0.01", p["published"], ("fy", i)))
for i, v in enumerate(facts0["history_vintages"]):
    CS.append((f"{v['fy_label']} vintage, last year's EPS +$0.01", v["published"], ("vint", i)))
    CS.append((f"{v['fy_label']} vintage, last year's net sales +$0.5B", v["published"], ("vrev", i)))
for i, g in enumerate(facts0["guides"]):
    if "eps_guide" in g:
        CS.append((f"FY{g['fy']} EPS range of {g['doc']} +$0.10", g["published"], ("eps", i)))
    if "eps_guide_amort" in g:
        CS.append((f"FY{g['fy']} EPS range without amortization of {g['doc']}, its words", g["published"], ("amort", i)))
    if "rev_guide_cc" in g:
        CS.append((f"FY{g['fy']} revenue outlook of {g['doc']} +5 points", g["published"], ("rev", i)))
for i, d in enumerate(facts0["dividends"]):
    CS.append((f"dividend of {d['published']} at $0.99", d["published"], ("div", i)))
for i, n in enumerate(facts0["company_names"]):
    CS.append((f"company name of {n['published']}", n["published"], ("name", i)))
for i, d in enumerate(facts0.get("deals", [])):
    CS.append((f"{d['deal']} of {d['published']} ({d['kind']}), its words", d["published"], ("deal", i)))
for i, v in enumerate(facts0["history_vintages"]):
    for k in ("glp1_note", "glp1_acknowledged"):
        if k in v:
            CS.append((f"{v['fy_label']} vintage, {k}", v["published"], (k, i)))
for i, p in enumerate(facts0["prints"]):
    if "line" in p:
        CS.append((f"{p['quarter']} print, the line's new name", p["published"], ("line", i)))


# facts of the range, and those of the 220 days before it that are still in force on its first dates
LO = (dt.date.fromisoformat(START) - dt.timedelta(days=220)).isoformat()
CS = [c for c in CS if LO <= c[1] <= END]
B.retro_tool.load_taxonomy = functools.lru_cache(None)(B.retro_tool.load_taxonomy)   # read each file once: the controls change only `facts`
B.retro_tool.chart = functools.lru_cache(None)(B.retro_tool.chart)
B.fiscal_year = functools.lru_cache(None)(B.fiscal_year)


def alter(f, kind, i):
    if kind == "print":
        bump_print(f["prints"][i])
    elif kind == "fy":
        f["prints"][i]["fy_actual"]["eps_normalized"] += 0.01
    elif kind in ("vint", "vrev"):
        d = f["history_vintages"][i]["eps_normalized" if kind == "vint" else "revenue_usd_b"]
        d[max(d)] += 0.01 if kind == "vint" else 0.5
    elif kind == "eps":
        f["guides"][i]["eps_guide"] = [x + 0.10 for x in f["guides"][i]["eps_guide"]]
    elif kind == "rev":
        f["guides"][i]["rev_guide_cc"] = [x + 5 for x in f["guides"][i]["rev_guide_cc"]]
    elif kind == "amort":
        f["guides"][i]["eps_guide_amort"] = "$9.99"
    elif kind == "deal":
        f["deals"][i]["quote"] = "ALTERED"
    elif kind == "glp1_note":
        f["history_vintages"][i][kind] = "ALTERED"
    elif kind == "glp1_acknowledged":
        f["history_vintages"][i][kind]["quote"] = "ALTERED"
    elif kind == "line":
        f["prints"][i]["line"] = "altered"
    elif kind == "name":
        f["company_names"][i]["name"] = "ALTERED"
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
    print(f"MDT {len(dates)} dates, {len(CS)} controls: {live} change dates, {len(CS) - live} inert, {bad} change an earlier date")
    sys.exit(1 if bad else 0)
