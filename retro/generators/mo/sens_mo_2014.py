#!/usr/bin/env python3
"""How far each MO 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (build_mo.OPT or the facts
in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mo/sens_mo_2014.py <scratch-out>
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
DATES = weekly_dates("2014-01-06", "2017-12-31", sorted(RAW), F0["prints"])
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


def adjusted_guides(f):
    for g in f["guides"]:
        if "adjusted_guide" in g:
            g.update(eps_guide=g["adjusted_guide"], measure="adjusted")
        r = {"Q1 2009 release": [1.70, 1.75], "Q2 2009 release": [1.72, 1.77], "Q3 2009 release": [1.74, 1.77]}.get(g["doc"])
        if r:
            g.update(eps_guide=r, measure="adjusted")


def adjusted_all(f):
    """2006-2016 at the adjusted figures the releases print (2011 as redefined in December 2011), with the adjusted guides; FY2016 stays in."""
    adjusted_guides(f)
    new = {("with_pmi", "2006"): 4.05, ("with_pmi", "2007"): 4.38, ("altria", "2007"): 1.50, ("altria", "2008"): 1.65, ("altria", "2009"): 1.75,
           ("altria", "2010"): 1.90, ("altria", "2011"): 2.05, ("altria", "2012"): 2.21, ("altria", "2013"): 2.38, ("altria", "2014"): 2.57, ("altria", "2015"): 2.80, ("altria", "2016"): 3.03}
    fy16(3.03)(f)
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


def no_8k(f):
    f["guides"] = [g for g in f["guides"] if not g["doc"].startswith("8-K")]


def fy16(eps):
    """FY2016 stays in the history and its days in the P/E window, at the figure given (None: GAAP $7.28 with the gain)."""
    def fn(f):
        for t in f["one_off_tests"]:
            t["distorted"] = False
        for v in f["history_vintages"]:
            if eps and "2016" in v["eps_normalized"]:
                v["eps_normalized"]["2016"] = eps
        for p in f["prints"]:
            if eps and p.get("fy_actual", {}).get("fy") == 2016:
                p["fy_actual"]["eps_normalized"] = eps
    return fn


def no_npm(f):
    """Segment and operating income without the NPM adjustment items each release's Schedule 2 lists: (this quarter's, the year-ago quarter's)."""
    for p in f["prints"]:
        a, b_ = {"Q1 2014": (0, 483), "Q2 2014": (43, 36), "Q3 2014": (0, 145), "Q2 2015": (0, 43), "Q3 2015": (126, 0), "Q4 2015": (-29, 0),
                 "Q1 2016": (-12, 0), "Q3 2016": (0, 126), "Q4 2016": (0, -29), "Q1 2017": (8, -12), "Q3 2017": (-3, 0)}.get(p["quarter"], (0, 0))
        r = p["raw"]
        r["cig_oci_m"], r["oi_m"], r["cig_oci_prior_m"], r["oi_prior_m"] = r["cig_oci_m"] - a, r["oi_m"] - a, r["cig_oci_prior_m"] - b_, r["oi_prior_m"] - b_
        p.update(B.derived(r))


def base_on(key):
    def fn(f):          # the growth BASE reads replaced; check_print is bypassed for this change
        for p in f["prints"]:
            p["sales_xc_pct"] = p[key]
    return fn


_bb = [x for x in E0.split("\n") if x.startswith("BUYBACK ")]
assert len(_bb) == 1
V = [("main", {}, F0, E0),
     ("each year from the latest filing (bases mixed) in the P/E window", {"history": "latest"}, F0, E0),
     ("the growth rules on bases mixed (a spin-off read as an EPS fall)", {"growth": "seam"}, F0, E0),
     ("both: the unadjusted latest-filing history", {"history": "latest", "growth": "seam"}, F0, E0),
     ("earlier prices less the spun-off value, linked EPS", {"history": "adjusted_price"}, F0, E0),
     ("the P/E window from the last spin-off", {"history": "since_spin"}, F0, E0),
     ("January-March days with no year on their basis left out", {"history": "matched_years"}, F0, E0),
     ("the adjusted guides in 2014 too", {}, facts(adjusted_guides), E0),
     ("adjusted guides unused (the last GAAP year in the history stands)", {"guide": "adjusted_unused"}, F0, E0),
     ("adjusted EPS for 2006-2016 and every guide", {}, facts(adjusted_all), E0),
     ("FY2016 kept at GAAP $7.28 with the gain", {}, facts(fy16(None)), E0),
     ("FY2016 kept at the company's adjusted $3.03", {}, facts(fy16(3.03)), E0),
     ("the 8-K guide of 2016-10-11 unused", {}, facts(no_8k), E0),
     ("BASE on the cigarette (smokeable) segment's own revenue growth", {}, facts(base_on("cig_pct")), E0),
     ("no NPM adjustment items in the signals", {}, facts(no_npm), E0),
     ("no buyback term", {}, F0, E0.replace(_bb[0], "BUYBACK = 0.0")),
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
