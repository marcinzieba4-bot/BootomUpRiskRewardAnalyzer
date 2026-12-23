#!/usr/bin/env python3
"""How far each MO 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (build_mo.OPT or the facts
in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mo/sens_mo.py <scratch-out>
"""
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import runpy
import shutil
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mo as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402

OUT = sys.argv[1]
F0 = json.load(open(B.FACTS, encoding="utf-8"))
E0 = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX = load_series("MO"), load_series("^GSPC")
DATES = weekly_dates("2008-01-01", "2009-12-31", sorted(RAW), F0["prints"])
TAX = T.load_taxonomy()


def signals_at(col):
    e = E0
    for k, v in {"vol_pct": (-15.0, 2.0), "cig_pct": (-27.0, 7.0), "oci_pct": (-111.0, 227.0), "sales_pct": (-20.0, 13.0), "op_margin_bp": (-790.0, 530.0)}.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, repr(v[col]))
    return e


def facts(fn):
    f = copy.deepcopy(F0)
    fn(f)
    return f


def adjusted_2009(f):
    for g in f["guides"]:
        r = {"Q1 2009 release": [1.70, 1.75], "Q2 2009 release": [1.72, 1.77], "Q3 2009 release": [1.74, 1.77]}.get(g["doc"])
        if r:
            g.update(eps_guide=r, measure="adjusted")


def adjusted_all(f):
    """2006-2008 at the adjusted figures the releases print ($4.05, $4.38; $1.50, $1.65), with the adjusted guides."""
    adjusted_2009(f)
    new = {("with_pmi", "2006"): 4.05, ("with_pmi", "2007"): 4.38, ("altria", "2007"): 1.50, ("altria", "2008"): 1.65}
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: new.get((v["basis"], y), e) for y, e in v["eps_normalized"].items()}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] = new[(a["basis"], str(a["fy"]))]
            for y, r in a["restates"].items():
                r["eps_normalized"] = new[(a["basis"], y)]
            if "other_basis" in a:
                a["other_basis"]["eps_normalized"] = {"2007": 1.50}


def both_guides(f):
    g = next(g for g in f["guides"] if g["doc"] == "Q4 2007 release")
    f["guides"].insert(f["guides"].index(g), {**g, "basis": "with_pmi", "eps_guide": [1.63 + 3.11, 1.67 + 3.17]})


def base_on(key):
    def fn(f):          # the print's growth excluding currency replaced; check_print is bypassed for this display-free change
        for p in f["prints"]:
            p["sales_xc_pct"] = p[key]
    return fn


V = [("main", {}, F0, E0),
     ("each year from the latest filing (bases mixed) in the P/E window", {"history": "latest"}, F0, E0),
     ("the growth rules on bases mixed (a spin-off read as an EPS fall)", {"growth": "seam"}, F0, E0),
     ("both: the unadjusted latest-filing history", {"history": "latest", "growth": "seam"}, F0, E0),
     ("earlier prices less the spun-off value, linked EPS", {"history": "adjusted_price"}, F0, E0),
     ("the P/E window from the last spin-off", {"history": "since_spin"}, F0, E0),
     ("January-March days with no year on their basis left out", {"history": "matched_years"}, F0, E0),
     ("both 2008 forecasts added ($4.74-4.84) before the PMI spin-off", {}, facts(both_guides), E0),
     ("adjusted guides unused (the last full year's GAAP EPS stands)", {"guide": "adjusted_unused"}, F0, E0),
     ("the adjusted guides in 2009 too", {}, facts(adjusted_2009), E0),
     ("adjusted EPS for 2006-2008 and every guide", {}, facts(adjusted_all), E0),
     ("Q4 2007 growth without PMI on 2008-04-04 to 2008-04-18", {"q1_print": "without_pmi"}, F0, E0),
     ("the $0.29 dividend only once declared", {"dividend": "declared"}, F0, E0),
     ("BASE on PM USA's own revenue growth (no acquisitions)", {}, facts(base_on("cig_pct")), E0),
     ("BASE on reported growth (currency in)", {}, facts(base_on("sales_pct")), E0),
     ("a five-year P/E window", {"window": 5}, F0, E0),
     ("every data signal at its BEAR value", {}, F0, signals_at(0)),
     ("every data signal at its XBULL value", {}, F0, signals_at(1))]


def run(i):
    name, opt, f, e = V[i]
    B.OPT.update(opt)
    if name.startswith("BASE on"):
        B.check_print = lambda p: None
    out = os.path.join(OUT, f"v{i}")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in DATES:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, f, RAW, SPX, e, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], TAX)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


if __name__ == "__main__":
    with mp.get_context("fork").Pool(4, maxtasksperchild=1) as pool:
        R = pool.map(run, range(len(V)), chunksize=1)
    b = R[0]
    count = lambda r, k: {s: sum(x[k] == s for x in r.values()) for s in sorted({x[k] for x in r.values()})}
    print("main:", count(b, 0), count(b, 1))
    for (name, *_), r in list(zip(V, R))[1:]:
        ch = [d for d in DATES if r[d][0] != b[d][0]]
        mv = {}
        for d in ch:
            k = f"{b[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != b[d][1] for d in DATES)} tiers {mv} {(ch[0], ch[-1]) if ch else ''} -> {count(r, 0)}")
