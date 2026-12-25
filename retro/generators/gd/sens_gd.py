#!/usr/bin/env python3
"""How far each GD 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/gd/sens_gd.py SCRATCH [1,2,3]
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
import build_gd as B  # noqa: E402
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
        mod = types.ModuleType("build_gd_variant")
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


def set_eps(f, eps):
    for h in f["history_vintages"]:
        for y, v in eps.items():
            if y in h["eps_normalized"]:
                h["eps_detail"][y].update(printed=v, divided_by=1 if y >= "2002" else 2)
                h["eps_normalized"][y] = h["eps_detail"][y]["figure"] = round(v / h["eps_detail"][y]["divided_by"], 4)


def own_release_backlog(f):
    """The year-ago backlog of the 2007 prints from that quarter's own release (options still counted): the LMT rule to the letter."""
    for q, v in (("Q2 2007", 42400.0), ("Q3 2007", 44400.0)):
        p = next(p for p in f["prints"] if p["quarter"] == q)
        p["raw"]["backlog_prior_m"] = v
        p["backlog_pct"] = round((p["raw"]["backlog_m"] / v - 1) * 100, 1)


# the sales growth the 10-Ks and 10-Qs expect by group, read as numbers (a range at its middle, 'approaching' and 'about' at the level, words from the filing before)
G = ["Aerospace", "Combat Systems", "Marine Systems", "Information Systems and Technology"]
SUM = {"Q3 2007 10-Q": (20, 30, 1, 7), "FY2007 10-K": (14, 9.5, 3.5, 5.5), "Q1 2008 10-Q": (14, 9.5, 2.5, 5.5), "Q2 2008 10-Q": (13.5, 9.5, 7.5, 5), "Q3 2008 10-Q": (12.5, 6, 8, 4.5),
       "FY2008 10-K": (22.5, 22.5, 5.5, 8), "Q1 2009 10-Q": (0, 22.5, 5.5, 8), "Q2 2009 10-Q": (-5, 22, 16, 8), "Q3 2009 10-Q": (-4, 21, 15, 8.5)}
SUMMED = [("        fwd = [latest[\"sales_pct\"]] * 2\n",
           "        fwd = [latest[\"sales_pct\"]] * 2\n        if ggs:\n            b_ = {n: v for n, v, _ in h[\"groups\"]}\n"
           "            fwd = [round(sum(b_[n] * g for n, g in zip(" + repr(G) + ", " + repr(SUM) + "[ggs[-1][\"doc\"]])) / sum(b_.values()), 1)] * 2\n")]
ANCHOR = [("        eps_now = round(sum(ge[\"eps_guide\"]) / 2, 3)\n", "        eps_now = eps_hist[last_fy]\n")]
NOCUT = facts_with(lambda f: next(g for g in f["guides"] if g["doc"] == "8-K of March 5, 2009").update(eps_guide=[6.70, 6.75]))
FLAT = [("        fwd = [round((v / last_rev - 1) * 100, 1) for v in gr[\"rev_guide_usd_b\"]]\n", "        fwd = [latest[\"sales_pct\"]] * 2\n")]
sig = lambda v: [(f'float(LATEST["{k}"])', v) for k in ("backlog_pct", "sales_pct", "op_pct", "eps_pct", "op_margin_bp")]
yrs = lambda n: [("d > minus_years(as_of, 10) and", f"d > minus_years(as_of, {n}) and")]
V = [
    ("main", facts0, engine0, [], None),
    ("1999-2001 as reported ($4.36, $4.44, $4.59 before the split) instead of the company's figures", facts_with(lambda f: set_eps(f, {"1999": 4.36, "2000": 4.44, "2001": 4.59})), engine0, [], None),
    ("the last full year's EPS instead of the guide as current-year EPS", facts0, engine0, ANCHOR, None),
    ("the 2009 guide of January ($6.70-6.75) kept through the production cut, to July 2009", NOCUT, engine0, [], None),
    ("the growth expected by group summed for BASE", facts0, engine0, SUMMED, None),
    ("the 2007 revenue level not read as a guide", facts0, engine0, FLAT, None),
    ("the 2007 prints' year-ago backlog from that quarter's own release", facts_with(own_release_backlog), engine0, [], None),
    ("a five-year P/E window", facts0, engine0, yrs(5), None),
    ("a three-year P/E window", facts0, engine0, yrs(3), None),
    ("no net buyback in BASE", facts0, sub(engine0, [("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))", "BUYBACK           = 0.0")]), [], None),
    ("the fourth signal at BEAR from April 2009, as aircraft deliveries fall (deliveries in the place of operating earnings)", facts0, sub(engine0, [('float(LATEST["op_pct"])', 'float(-99 if AS_OF >= "2009-04-30" else LATEST["op_pct"])')]), [], None),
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
