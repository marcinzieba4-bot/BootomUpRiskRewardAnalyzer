#!/usr/bin/env python3
"""How far each BA 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ba/sens_ba_2014.py SCRATCH [1,2,3]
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
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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


CORE = {"Q3 2013 release": [6.5, 6.65]}                   # the core EPS range in each release's guide note
for g_ in facts0["guides"]:
    if g_["published"] >= "2014-01-01" and "eps_guide" in g_:
        CORE[g_["doc"]] = [float(x) for x in re.match(r"core EPS \$([\d.]+)-([\d.]+) beside", g_["note"]).groups()]
CORE_FY = {"2011": 5.26, "2012": 5.88, "2013": 7.07, "2014": 8.60, "2015": 7.72, "2016": 7.24}      # as the releases print them


def core(f, history):
    """The guide on the company's core EPS (pension cost left out), and the years it gives on that basis."""
    for g in f["guides"]:
        if g["doc"] in CORE and "eps_guide" in g and g["fy"] >= 2013:
            g["eps_guide"] = CORE[g["doc"]]
    if history:
        for y, v in CORE_FY.items():
            set_eps(f, y, v)


def cut_guide(f):
    """A charge announced between the releases taken off the guide on the day it is announced (July 2015: $0.77; January 2016: $0.84; July 2016: $2.1B after tax, $3.23 a share in the release that follows)."""
    for doc, last, less in (("8-K of July 17, 2015", "Q1 2015 release", 0.77), ("8-K of January 21, 2016", "Q3 2015 release", 0.84), ("8-K of July 21, 2016", "Q1 2016 release", 3.23)):
        g, x = (next(g for g in f["guides"] if g["doc"] == d) for d in (doc, last))
        g.update({k: x[k] for k in ("rev_guide_usd_b", "eps_guide", "cfo_words", "deliv_words")}, eps_guide=[round(v - less, 2) for v in x["eps_guide"]])


def before_charges(f):
    """2016's guide with the charges added back (derived), from the release that first holds them: $0.24 from Q1, $3.47 from Q2; 2015's with $0.77 from Q2."""
    for g in f["guides"]:
        add = {"Q2 2015 release": 0.77, "Q3 2015 release": 0.77, "Q1 2016 release": 0.24, "Q2 2016 release": 3.47, "Q3 2016 release": 3.47}.get(g["doc"])
        if add:
            g["eps_guide"] = [round(v + add, 2) for v in g["eps_guide"]]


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
    ("the guides on core EPS", facts_with(lambda f: core(f, False)), engine0, [], None),
    ("the guides and 2011-2016 on core EPS", facts_with(lambda f: core(f, True)), engine0, [], None),
    ("2015 and 2016 before the charges the releases name ($9.05 and $11.08, derived)", facts_with(lambda f: [set_eps(f, "2015", 9.05), set_eps(f, "2016", 11.08)]), engine0, [], None),
    ("the 2015 and 2016 guides with the charges added back (derived)", facts_with(before_charges), engine0, [], None),
    ("the three charges taken off the guide on the day they are announced", facts_with(cut_guide), engine0, [], None),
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
