#!/usr/bin/env python3
"""How far each BA 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ba/sens_ba_2018.py SCRATCH [1,2,3]
"""
import contextlib
import copy
import io
import json
import os
import re
import runpy
import shutil
import sys
import types
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_ba as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def sub(text, pairs):
    for old, new in pairs:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    return text


def run(v):
    name, facts, eng, pairs, prices = v
    out = os.path.join(OUT, "".join(c if c.isalnum() else "_" for c in name)[:60])
    shutil.rmtree(out, ignore_errors=True)
    mod = B
    if pairs:
        mod = types.ModuleType("build_ba_variant")
        mod.__file__ = B.__file__
        exec(compile(sub(open(B.__file__, encoding="utf-8").read(), pairs), B.__file__, "exec"), mod.__dict__)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            mod.build(d, facts, prices or raw, spx, eng, out)
            buf.seek(0), buf.truncate()
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


def facts_with(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def set_eps(f, y, v):
    for h in f["history_vintages"]:
        if y in h["eps_normalized"]:
            h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = v
    for p in f["prints"]:
        if str(p.get("fy_actual", {}).get("fy")) == y:
            p["fy_actual"]["eps_normalized"] = v
        if y in p.get("restates", {}):
            p["restates"][y]["eps"] = v


def keep_2009(f, v):
    """2009 back in the history and the window, at v."""
    for h in f["history_vintages"]:
        if h.pop("eps_excluded", None):
            h["eps_normalized"] = dict(sorted({**h["eps_normalized"], "2009": v}.items()))
            h["eps_detail"] = {**h["eps_detail"], "2009": {"figure": v, "source": "BO31"}}
    a = next(p for p in f["prints"] if p["quarter"] == "Q4 2009")["fy_actual"]
    a.pop("excluded_note")
    a["eps_normalized"] = v


CORE = {"Q3 2017 release": None}                           # the core EPS range in each release's guide note
for g_ in facts0["guides"]:
    if g_["published"] >= "2017-10-01" and "eps_guide" in g_:
        CORE[g_["doc"]] = [float(x) for x in re.match(r"core EPS \$([\d.]+)-([\d.]+) beside", g_["note"]).groups()]
CORE_FY = {"2011": 5.26, "2012": 5.88, "2013": 7.07, "2014": 8.60, "2015": 7.72, "2016": 7.24, "2017": 12.04, "2018": 16.01}      # as the releases first print them


def core(f, history):
    """The guide on the company's core EPS (pension cost left out), and the years it gives on that basis."""
    for g in f["guides"]:
        if CORE.get(g["doc"]) and "eps_guide" in g and g["fy"] >= 2017:
            g["eps_guide"] = CORE[g["doc"]]
    if history:
        for y, v in CORE_FY.items():
            set_eps(f, y, v)


def range_stands(f):
    """The 2019 range not voided by the Q1 2019 release: words only, as in Q3 2008."""
    for g in f["guides"]:
        g.pop("withdrawn", None)


def base_reported(f):
    for g in f["guides"]:
        g.pop("rev_base_usd_b", None), g.pop("rev_base_note", None)


def restated_early(f):
    """2016 and 2017 on the new revenue standard from the Q4 2017 release, which prints both."""
    a = next(p for p in f["prints"] if p["quarter"] == "Q4 2017")
    a["fy_actual"].update(eps_normalized=13.85, eps_reported=13.85, revenue_usd_b=94.005)
    a["restates"] = {"2016": {"eps": 7.83, "revenue_usd_b": 93.496, "note": ""}}
    for h in f["history_vintages"]:
        if h["published"] == "2018-02-12":
            for y, e, r in (("2016", 7.83, 93.496), ("2017", 13.85, 94.005)):
                h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = e
                h["revenue_usd_b"][y] = r


def keep_2019(f, v):
    """2019 in the history and the window at v, derived: the loss of $1.12 before the $8.74 charge."""
    for h in f["history_vintages"]:
        if h.get("eps_excluded", {}).pop("2019", None):
            h["eps_normalized"] = dict(sorted({**h["eps_normalized"], "2019": v}.items()))
            h["eps_detail"] = {**h["eps_detail"], "2019": {"figure": v, "source": "BO102"}}
    a = next(p for p in f["prints"] if p["quarter"] == "Q4 2019")["fy_actual"]
    a.pop("excluded_note")
    a["eps_normalized"] = v


def backlog_restated(f):
    """Q4 2018's contractual backlog against end-2017's on the new standard, which the release shows beside it."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 2018")
    p["raw"]["backlog_prior_b"] = 456.984
    p["backlog_pct"] = round((462.07 / 456.984 - 1) * 100, 1)


def no_tax_benefit(f):
    """2017 without the tax law's $1.74 a share, derived ($11.69; $12.11 on the new revenue standard)."""
    set_eps(f, "2017", 12.11)
    for h in f["history_vintages"]:
        if h["published"] == "2018-02-12":
            h["eps_normalized"]["2017"] = h["eps_detail"]["2017"]["figure"] = 11.69
    next(p for p in f["prints"] if p["quarter"] == "Q4 2017")["fy_actual"]["eps_normalized"] = 11.69


ANCHOR = [("        eps_now = round(sum(ge[\"eps_guide\"]) / 2, 3)\n", "        eps_now = eps_hist[last_fy]\n")]
FLAT = [("        fwd = [round((v / base_rev - 1) * 100, 1) for v in gr[\"rev_guide_usd_b\"]]\n", "        fwd = [latest[\"sales_pct\"]] * 2\n")]
ZERO = [("        fwd = [latest[\"sales_pct\"]] * 2\n", "        fwd = [0.0] * 2\n")]
DAYS = [("    window = [d for d in window if fy(d) not in excluded]\n", "    window = [d for d in window if fy(d) not in excluded or fy(d) >= 2019]\n"),
        ("    eps = {**eps_hist, cur_fy: eps_now} ", "    eps = {**{y: eps_hist[last_fy] for y in excluded if y >= 2019}, **eps_hist, cur_fy: eps_now} ")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "deliv_pct", "eps_pct", "op_margin_bp")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, [], None),
    ("the 2019 range stands after the Q1 2019 release", facts_with(range_stands), engine0, [], None),
    ("the 2018 revenue guide read on 2017 as reported ($93.392B)", facts_with(base_reported), engine0, [], None),
    ("2016 and 2017 on the new revenue standard from 2018-01-31", facts_with(restated_early), engine0, [], None),
    ("2017 without the tax law's benefit ($11.69, then $12.11, derived)", facts_with(no_tax_benefit), engine0, [], None),
    ("2019 kept before the $8.74 charge ($7.62, derived)", facts_with(lambda f: keep_2019(f, 7.62)), engine0, [], None),
    ("the days of 2019 and 2020 kept in the window at 2018's $17.85", facts0, engine0, DAYS, None),
    ("2009 kept as reported ($1.87)", facts_with(lambda f: keep_2009(f, 1.87)), engine0, [], None),
    ("2009 kept before the charges ($5.45, derived)", facts_with(lambda f: keep_2009(f, 5.45)), engine0, [], None),
    ("2011 as reported ($5.33) instead of the company's $4.81", facts_with(lambda f: set_eps(f, "2011", 5.33)), engine0, [], None),
    ("the guides on core EPS", facts_with(lambda f: core(f, False)), engine0, [], None),
    ("the guides and 2011-2018 on core EPS", facts_with(lambda f: core(f, True)), engine0, [], None),
    ("Q4 2018 backlog against end-2017 on the new standard", facts_with(backlog_restated), engine0, [], None),
    ("the last full year's EPS instead of the guide as current-year EPS", facts0, engine0, ANCHOR, None),
    ("BASE on no revenue growth where no guide stands", facts0, engine0, ZERO, None),
    ("BASE from the latest quarter's revenue growth instead of the guide", facts0, engine0, FLAT, None),
    ("a five-year P/E window", facts0, engine0, yrs(5), None),
    ("a three-year P/E window", facts0, engine0, yrs(3), None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("every data signal at BEAR", facts0, sub(engine0, sig("-9999.0")), [], None),
    ("every data signal at XBULL", facts0, sub(engine0, sig("9999.0")), [], None),
]
if __name__ == "__main__":
    pick = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, len(V))      # variants to run, for a run in parts
    V = [V[0]] + [V[i] for i in pick]
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        R = dict(pool.map(run, V, chunksize=1))
    base = R["main"]
    print("main:", dict(Counter(x[0] for x in base.values())), dict(Counter(x[1] for x in base.values())))
    for name, *_ in V[1:]:
        r = R[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        print(f"{name}: {len(ch)} classes {dict(Counter(f'{base[d][0]}->{r[d][0]}' for d in ch))} {ch[0] + '..' + ch[-1] if ch else ''}; "
              f"{sum(r[d][1] != base[d][1] for d in dates)} tiers")
