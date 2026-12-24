#!/usr/bin/env python3
"""How far each BA 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ba/sens_ba_2010.py SCRATCH [1,2,3]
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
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


def start(f, y0):
    """The history and the P/E window from y0."""
    for h in f["history_vintages"]:
        h["pe_window_start"] = f"{y0}-01-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_detail"):
            h[k] = {y: v for y, v in h[k].items() if int(y) >= y0}


def keep_2009(f, v):
    """2009 back in the history and the window, at v."""
    for h in f["history_vintages"]:
        if h.pop("eps_excluded", None):
            h["eps_normalized"] = dict(sorted({**h["eps_normalized"], "2009": v}.items()))
            h["eps_detail"] = {**h["eps_detail"], "2009": {"figure": v, "source": "BO31"}}
    a = next(p for p in f["prints"] if p["quarter"] == "Q4 2009")["fy_actual"]
    a.pop("excluded_note")
    a["eps_normalized"] = v


def core(f, history):
    """The 2013 guide on the company's core EPS (pension cost left out), and the two years it gives on that basis."""
    for g in f["guides"]:
        if g["fy"] == 2013 and "eps_guide" in g:
            g["eps_guide"] = {"Q4 2012 release": [6.1, 6.3], "Q1 2013 release": [6.1, 6.3], "Q2 2013 release": [6.2, 6.4], "Q3 2013 release": [6.5, 6.65]}[g["doc"]]
    if history:
        next(p for p in f["prints"] if p["quarter"] == "Q4 2012").update(restates={"2011": {"eps": 5.26, "note": "core"}})
        next(p for p in f["prints"] if p["quarter"] == "Q4 2012")["fy_actual"]["eps_normalized"] = 5.88
        h = f["history_vintages"][-1]
        for y, v in (("2011", 5.26), ("2012", 5.88)):
            h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = v


def march(f):
    """The $0.20 health care charge taken off the 2010 guide on the day it is announced."""
    g = next(g for g in f["guides"] if g["doc"] == "8-K of March 31, 2010")
    g.update({k: next(x for x in f["guides"] if x["doc"] == "Q1 2010 release")[k] for k in ("rev_guide_usd_b", "eps_guide", "cfo_words", "deliv_words")})


ANCHOR = [("        eps_now = round(sum(ge[\"eps_guide\"]) / 2, 3)\n", "        eps_now = eps_hist[last_fy]\n")]
FLAT = [("        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr[\"rev_guide_usd_b\"]]\n", "        fwd = [latest[\"sales_pct\"]] * 2\n")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "deliv_pct", "eps_pct", "op_margin_bp")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
reported = {"2003": 0.85, "2005": 3.19, "2006": 2.84, "2011": 5.33}
V = [
    ("main", facts0, engine0, [], None),
    ("2009 kept as reported ($1.87)", facts_with(lambda f: keep_2009(f, 1.87)), engine0, [], None),
    ("2009 kept before the charges ($5.45, derived)", facts_with(lambda f: keep_2009(f, 5.45)), engine0, [], None),
    ("2011 as reported ($5.33) instead of the company's $4.81", facts_with(lambda f: set_eps(f, "2011", 5.33)), engine0, [], None),
    ("2003, 2005, 2006 and 2011 as reported", facts_with(lambda f: [set_eps(f, y, v) for y, v in reported.items()]), engine0, [], None),
    ("the 2013 guide on core EPS", facts_with(lambda f: core(f, False)), engine0, [], None),
    ("the 2013 guide, 2012 and 2011 on core EPS", facts_with(lambda f: core(f, True)), engine0, [], None),
    ("the 2010 guide less the $0.20 health care charge from 2010-03-31", facts_with(march), engine0, [], None),
    ("the last full year's EPS instead of the guide as current-year EPS", facts0, engine0, ANCHOR, None),
    ("BASE from the latest quarter's revenue growth instead of the guide", facts0, engine0, FLAT, None),
    ("the history and the window from 2004", facts_with(lambda f: start(f, 2004)), engine0, [], None),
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
