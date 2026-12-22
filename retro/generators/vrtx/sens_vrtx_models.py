#!/usr/bin/env python3
"""How far each VRTX 2012-2013 judgement call moves the classes: rebuild the 101 built dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier, on four processes. No outcome is read.

    python3 retro/generators/vrtx/sens_vrtx_models.py <scratch-out>
"""
import collections
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import runpy
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_vrtx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

F0 = json.load(open(B.FACTS, encoding="utf-8"))
E0 = open(B.ENGINE_2012, encoding="utf-8").read()
RAW, SPX = load_series("VRTX"), load_series("^GSPC")
DATES = weekly_dates(B.M12.FROM, B.M12.THROUGH, sorted(SPX), F0["prints"])
TAX = T.load_taxonomy()
VALS = {"sales_pct": (-91.0, 57.0), "other_pct": (-91.0, 57.0), "rd_pct": (83.0, -4.0), "opex_gap_pp": (83.0, -50.0), "pretax_margin_bp": (-69830.0, 12270.0)}


def signals_at(col, keys=tuple(VALS)):
    e = E0
    for k in keys:
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(VALS[k][col]))
    return e


def facts(fn):
    f = copy.deepcopy(F0)
    fn(f)
    return f


def incivek_as_total(f):       # the 2012 INCIVEK guide as the only revenue counted: read against 2011's total revenue
    for g in f["guides"]:
        if g.get("basis") == "incivek":
            g["basis"] = "revenue"


def incivek_plus_flat(f):      # the 2012 INCIVEK guide plus 2011's royalty and collaborative revenue unchanged
    for g in f["guides"]:
        if g.get("basis") == "incivek":
            g.update(basis="revenue", usd_b=[round(x + 1.4106 - 0.9509, 4) for x in g["usd_b"]])


def no_guides(f):
    for g in f["guides"]:
        g.update(field=False, why="unused in this sensitivity")


def kept_at(eps):              # 2011 at another EPS: the class cannot depend on the level alone, as every P/E scales with it
    def fn(f):
        for v in f["history_vintages"]:
            if v.get("last_reported") and v["eps_normalized"]:
                v["eps_normalized"]["2011"] = eps
        for p in f["prints"]:
            if p["quarter"] == "Q4 2011":
                p["fy_actual"]["eps_gaap"] = eps
    return fn


old = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert E0.count(old) == 1
V = {"main": (F0, E0),
     "every signal at its BEAR value": (F0, signals_at(0)),
     "every signal at its XBULL value": (F0, signals_at(1)),
     "the royalty and collaborative signal at BEAR": (F0, signals_at(0, ("other_pct",))),
     "the 2012 INCIVEK guide read against 2011's total revenue": (facts(incivek_as_total), E0),
     "the 2012 INCIVEK guide plus 2011's other revenue, flat": (facts(incivek_plus_flat), E0),
     "no guide used (BASE the latest quarter's revenue growth)": (facts(no_guides), E0),
     "no net share change in BASE": (F0, E0.replace(old, "BUYBACK = 0.0")),
     "2011 at the company's non-GAAP $0.08": (facts(kept_at(0.08)), E0)}


def one(name):
    f, e = V[name]
    out = os.path.join(sys.argv[1], "s" + str(list(V).index(name)))
    res = {}
    for d in DATES:
        with contextlib.redirect_stdout(io.StringIO()):
            B.M12.build(d, f, RAW, SPX, e, out, B.rule_t)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return name, res


if __name__ == "__main__":
    with mp.Pool(4) as pool:
        R = dict(pool.map(one, V, chunksize=1))
    base = R["main"]
    print("main:", dict(collections.Counter(x[0] for x in base.values())), dict(collections.Counter(x[1] for x in base.values())))
    print("by year:", {y: dict(collections.Counter(x[0] for d, x in base.items() if d.startswith(y))) for y in ("2012", "2013")})
    for name in list(V)[1:]:
        ch = [d for d in DATES if R[name][d][0] != base[d][0]]
        mv = dict(collections.Counter(f"{base[d][0]}->{R[name][d][0]}" for d in ch))
        print(f"{name}: {len(ch)} classes {mv}{f' ({ch[0]} .. {ch[-1]})' if ch else ''}, {sum(R[name][d][1] != base[d][1] for d in DATES)} tiers")
