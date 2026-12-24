#!/usr/bin/env python3
"""How far each BA 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ba/sens_ba_2022.py SCRATCH [1,2,3]
"""
import contextlib
import copy
import io
import json
import os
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
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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


def keep(f, y, v, src):
    """An excluded year back in the history and the window, at v."""
    for h in f["history_vintages"]:
        if h.get("eps_excluded", {}).pop(y, None):
            h["eps_normalized"] = dict(sorted({**h["eps_normalized"], y: v}.items()))
            h["eps_detail"] = {**h["eps_detail"], y: {"figure": v, "source": src}}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) == y:
            a.pop("excluded_note")
            a["eps_normalized"] = v


CORE_FY = {"2011": 5.26, "2012": 5.88, "2013": 7.07, "2014": 8.60, "2015": 7.72, "2016": 7.24, "2017": 12.04, "2018": 16.01}      # as the releases first print them


def core(f):
    for y, v in CORE_FY.items():
        set_eps(f, y, v)


MEAN = [("        eps_now = eps_hist[last_fy]\n", "        eps_now = round(sum(eps_hist.values()) / len(eps_hist), 3)\n")]
ZERO = [("        fwd = [latest[\"sales_pct\"]] * 2\n", "        fwd = [0.0] * 2\n")]
PRELIM = [("        fwd = [latest[\"sales_pct\"]] * 2\n",                         # the preliminary revenues of October 2024 and January 2025
           "        fwd = [-1.7 if '2024-10-14' <= as_of < '2024-10-23' else -31.0 if '2025-01-24' <= as_of < '2025-01-28' else latest[\"sales_pct\"]] * 2\n")]
DAYS = [("    window = [d for d in window if fy(d) not in excluded]\n", ""),
        ("    eps = {**eps_hist, cur_fy: eps_now} ", "    eps = {**{y: eps_hist[last_fy] for y in excluded}, **eps_hist, cur_fy: eps_now} ")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "deliv_pct", "eps_pct", "op_margin_bp")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, [], None),
    ("2025 kept as reported ($2.48, the gain in it)", facts_with(lambda f: keep(f, "2025", 2.48, "BO144")), engine0, [], None),
    ("2025 kept on core EPS ($1.19, the gain in it)", facts_with(lambda f: keep(f, "2025", 1.19, "BO144")), engine0, [], None),
    ("2019 kept before the $8.74 charge ($7.62, derived)", facts_with(lambda f: keep(f, "2019", 7.62, "BO102")), engine0, [], None),
    ("the mean of the usable years as current-year EPS", facts0, engine0, MEAN, None),
    ("2018 and earlier on core EPS ($16.01 in 2018)", facts_with(core), engine0, [], None),
    ("2017 without the tax law's benefit ($12.11, derived)", facts_with(lambda f: set_eps(f, "2017", 12.11)), engine0, [], None),
    ("the loss years' days kept in the window at 2018's $17.85", facts0, engine0, DAYS, None),
    ("BASE on no revenue growth", facts0, engine0, ZERO, None),
    ("BASE on the preliminary quarters' revenues from their own days", facts0, engine0, PRELIM, None),
    ("a five-year P/E window", facts0, engine0, yrs(5), None),
    ("a three-year P/E window", facts0, engine0, yrs(3), None),
    ("no net buyback or dilution in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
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
