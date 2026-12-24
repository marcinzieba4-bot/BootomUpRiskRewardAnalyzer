#!/usr/bin/env python3
"""How far each BA 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ba/sens_ba.py SCRATCH [1,2,3]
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
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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


def reguide(f, doc, fy, lo, hi):
    """The guide of one release, or a figure from the words of an 8-K, set to other EPS bounds."""
    g = next(g for g in f["guides"] if g["doc"] == doc and g["fy"] == fy)
    if "eps_guide" not in g:
        last = [x for x in f["guides"] if x["fy"] == fy and x["published"] < g["published"] and "eps_guide" in x][-1]
        g.update({k: last[k] for k in ("rev_guide_usd_b", "cfo_words", "deliv_words")})
    g["eps_guide"] = [lo, hi]


VOID = [("stated = lambda k: next((g for g in reversed(guides) if k in g), None)",
         "stated = lambda k: None if guides and guides[-1]['doc'] == 'Q3 2008 release' else next((g for g in reversed(guides) if k in g), None)")]
ANCHOR = [("        eps_now = round(sum(ge[\"eps_guide\"]) / 2, 3)\n", "        eps_now = eps_hist[last_fy]\n")]
FLAT = [("        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr[\"rev_guide_usd_b\"]]\n", "        fwd = [latest[\"sales_pct\"]] * 2\n")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "deliv_pct", "eps_pct", "op_margin_bp")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, [], None),
    ("2005 and 2006 as reported ($3.19, $2.84) instead of the company's figures", facts_with(lambda f: [set_eps(f, "2005", 3.19), set_eps(f, "2006", 2.84)]), engine0, [], None),
    ("2003, 2005 and 2006 as reported ($0.85, $3.19, $2.84)", facts_with(lambda f: [set_eps(f, "2003", 0.85), set_eps(f, "2005", 3.19), set_eps(f, "2006", 2.84)]), engine0, [], None),
    ("2006 at $3.62 throughout (the Q4 2006 release's definition)", facts_with(lambda f: set_eps(f, "2006", 3.62)), engine0, [], None),
    ("2008 before the release's estimates of the strike, the 747 charge and two other items ($6.25)", facts_with(lambda f: set_eps(f, "2008", 6.25)), engine0, [], None),
    ("the history and the window from 2004", facts_with(lambda f: start(f, 2004)), engine0, [], None),
    ("the Q3 2008 release read as withdrawing the 2008 guide", facts0, engine0, VOID, None),
    ("the 2009 guide less the $2.21 charge from 2009-08-27", facts_with(lambda f: [reguide(f, "8-K of August 27, 2009", 2009, 2.49, 2.79), reguide(f, "8-K of October 6, 2009", 2009, 2.49, 2.79)]), engine0, [], None),
    ("the 2009 guide before the 787 and 747 charges ($4.70-5.00) kept from 2009-10-21", facts_with(lambda f: reguide(f, "Q3 2009 release", 2009, 4.7, 5.0)), engine0, [], None),
    ("the last full year's EPS instead of the guide as current-year EPS", facts0, engine0, ANCHOR, None),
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
