#!/usr/bin/env python3
"""How far each MO 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (build_mo.OPT or the facts
in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mo/sens_mo_2022.py <scratch-out> [K/N]        # K/N: every Nth change from the Kth, beside the main case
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
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
F0 = json.load(open(B.FACTS, encoding="utf-8"))
E0 = open(B.ENGINE, encoding="utf-8").read()
RAW, SPX = load_series("MO"), load_series("^GSPC")
DATES = weekly_dates("2022-01-03", "2026-12-18", sorted(RAW), F0["prints"])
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
    """2006-2025 at the adjusted figures the Q4 releases print, with the adjusted guides; FY2016, FY2019 and FY2021 stay in."""
    adjusted_guides(f)
    new = {("with_pmi", "2006"): 4.05, ("with_pmi", "2007"): 4.38, ("altria", "2007"): 1.50, ("altria", "2008"): 1.65, ("altria", "2009"): 1.75,
           ("altria", "2010"): 1.90, ("altria", "2011"): 2.05, ("altria", "2012"): 2.21, ("altria", "2013"): 2.38, ("altria", "2014"): 2.57, ("altria", "2015"): 2.80,
           ("altria", "2016"): 3.03, ("altria", "2017"): 3.39, ("altria", "2018"): 3.99, ("altria", "2019"): 4.22, ("altria", "2020"): 4.36,
           ("altria", "2021"): 4.61, ("altria", "2022"): 4.84, ("altria", "2023"): 4.95, ("altria", "2024"): 5.12, ("altria", "2025"): 5.42}
    keep(2016, 3.03)(f)
    keep(2019, 4.22)(f)
    keep(2021, 4.61)(f)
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


def keep(fy, eps):
    """The year in the history and its days in the P/E window, at the figure given (None: as reported)."""
    def fn(f):
        for t in f["one_off_tests"]:
            if t["fy"] == fy:
                t["distorted"] = False
        for v in f["history_vintages"]:
            if eps and v["basis"] == "altria" and str(fy) in v["eps_normalized"]:
                v["eps_normalized"][str(fy)] = eps
        for p in f["prints"]:
            a = p.get("fy_actual")
            if eps and a:
                if a["fy"] == fy:
                    a["eps_normalized"] = eps
                if str(fy) in a["restates"]:
                    a["restates"][str(fy)]["eps_normalized"] = eps
    return fn


def drop(fy):
    """The year left out as distorted, from its Q4 release."""
    def fn(f):
        for t in f["one_off_tests"]:
            if t["fy"] == fy:
                t["distorted"] = True
    return fn


def both(*fns):
    def fn(f):
        for x in fns:
            x(f)
    return fn


def no_npm(f):
    """Segment and operating income without the NPM adjustment items each release's Schedule 2 lists: (this quarter's, the year-ago quarter's)."""
    for p in f["prints"]:
        a, b_ = {"Q3 2021": (21, 0), "Q4 2021": (0, -4), "Q1 2022": (60, 32), "Q3 2022": (0, 21), "Q4 2022": (3, 0), "Q1 2023": (0, 60), "Q3 2023": (15, 0),
                 "Q4 2023": (14, 3), "Q1 2024": (6, 0), "Q3 2024": (23, 15), "Q4 2024": (0, 14), "Q1 2025": (0, 6), "Q3 2025": (2, 23), "Q4 2025": (22, 0),
                 "Q1 2026": (4, 0), "Q3 2026": (0, 2)}.get(p["quarter"], (0, 0))
        r = p["raw"]
        r["cig_oci_m"], r["oi_m"], r["cig_oci_prior_m"], r["oi_prior_m"] = r["cig_oci_m"] - a, r["oi_m"] - a, r["cig_oci_prior_m"] - b_, r["oi_prior_m"] - b_
        p.update(B.derived(r))


def amortization_in(f):
    """The guides from the Q1 2025 release back on the earlier basis: less the $0.07 a share of FY2024 amortization that recast takes out ($5.12 to $5.19)."""
    for g in f["guides"]:
        if "amortization of intangibles" in g.get("note", ""):
            g["eps_guide"] = [round(x - 0.07, 2) for x in g["eps_guide"]]


def q1_2026(f):
    """The Q1 2026 growth also without the year-ago quarter's -$34M, which the Q1 2025 release takes out and the Q1 2026 release does not."""
    p = next(p for p in f["prints"] if p["quarter"] == "Q1 2026")
    p["raw"]["one_off_prior_m"] = -34.0
    p.update(B.derived(p["raw"]))


def base_on(key):
    def fn(f):          # the growth BASE reads replaced; check_print is bypassed for this change
        for p in f["prints"]:
            p["sales_xc_pct"] = p[key]
    return fn


_bb = [x for x in E0.split("\n") if x.startswith("BUYBACK ")]
assert len(_bb) == 1
V = [("main", {}, F0, E0),
     ("the unadjusted latest-filing history (bases mixed)", {"history": "latest", "growth": "seam"}, F0, E0),
     ("adjusted guides unused (the last GAAP year in the history stands)", {"guide": "adjusted_unused"}, F0, E0),
     ("adjusted EPS for 2006-2025 and every guide", {}, facts(adjusted_all), E0),
     ("FY2021 kept at GAAP $1.34", {}, facts(keep(2021, None)), E0),
     ("FY2021 kept at the company's adjusted $4.61", {}, facts(keep(2021, 4.61)), E0),
     ("FY2019 kept at the company's adjusted $4.22", {}, facts(keep(2019, 4.22)), E0),
     ("FY2016 kept at GAAP $7.28 with the gain", {}, facts(keep(2016, None)), E0),
     ("FY2016 kept at the company's adjusted $3.03", {}, facts(keep(2016, 3.03)), E0),
     ("FY2016, FY2019 and FY2021 at the company's adjusted figures", {}, facts(both(keep(2016, 3.03), keep(2019, 4.22), keep(2021, 4.61))), E0),
     ("FY2017 at the company's adjusted $3.39 (the Tax Reform Act out)", {}, facts(keep(2017, 3.39)), E0),
     ("FY2020 left out as distorted by charges", {}, facts(drop(2020)), E0),
     ("FY2022 at the company's adjusted $4.84", {}, facts(keep(2022, 4.84)), E0),
     ("FY2022 left out as distorted by charges", {}, facts(drop(2022)), E0),
     ("FY2024 at the company's adjusted $5.12 (the IQOS gain and tax items out)", {}, facts(keep(2024, 5.12)), E0),
     ("FY2025 at the company's adjusted $5.42", {}, facts(keep(2025, 5.42)), E0),
     ("amortization back in the guides from the Q1 2025 release", {}, facts(amortization_in), E0),
     ("the two 8-K guides unused", {}, facts(no_8k), E0),
     ("BASE with the acquisition-related items of 2025 in", {}, facts(base_on("sales_pct")), E0),
     ("the Q1 2026 growth without the year-ago item too", {}, facts(q1_2026), E0),
     ("BASE on the cigarette (smokeable) segment's own revenue growth", {}, facts(base_on("cig_pct")), E0),
     ("no NPM adjustment items in the signals", {}, facts(no_npm), E0),
     ("no buyback term", {}, F0, E0.replace(_bb[0], "BUYBACK = 0.0")),
     ("a five-year P/E window", {"window": 5}, F0, E0),
     ("every data signal at its BEAR value", {}, F0, signals_at(0)),
     ("every data signal at its XBULL value", {}, F0, signals_at(1))]


V = [V[0]] + V[1:][K::N]


def run(i):
    name, opt, f, e = V[i]
    B.OPT.update(opt)
    if name.startswith("BASE "):
        B.check_print = lambda p: None
    out = os.path.join(OUT, f"v{K}_{i}")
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
