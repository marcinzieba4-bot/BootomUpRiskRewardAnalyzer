#!/usr/bin/env python3
"""How far each FDX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a scratch folder) and classify
offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/fdx/sens_fdx_2010.py <scratch-out>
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
import types

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_fdx as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = os.path.abspath(sys.argv[1])
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("FDX"), B.load_series("^GSPC")
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
GAAP = {"2004": 2.76, "2006": 5.83, "2007": 6.48, "2008": 3.60, "2009": 0.31, "2011": 4.57, "2012": 6.41, "2013": 4.91}
GAAP_GUIDES = {"FX31": [4.40, 4.95], "FX32": [4.59, 4.95], "FX33": [4.49, 4.66], "FX37": [6.43, 6.68], "FX41": [4.91, 5.31]}     # each release's range with the announced items
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)


def module(*pairs):
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_fdx_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def at_gaap(f, *years):
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: GAAP[y] for y in years if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in years:
            a["eps"] = GAAP[str(a["fy"])]
    for g in f["eps_guides"]:              # a growth guide keeps the company's own base: its dollar range
        if "2013" in years:
            g.pop("eps_growth", None), g.pop("eps_growth_base", None)


def guides_gaap(f):
    for g in f["eps_guides"]:
        g["eps_guide"] = GAAP_GUIDES.get(g["source"], g["eps_guide"])


def set_print(f, q, **kw):
    p = next(x for x in f["prints"] if x["quarter"] == q)
    r = p["raw"]
    r.update(kw)
    p.update(opm=mg(r["oi_m"], r["rev_m"]), opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
             ip_pct=round((r["ip_k"] / r["ip_prior_k"] - 1) * 100 + 0.0, 1))


def ip_alone(f):
    for q, a, b in (("Q1 FY13", 408, 417), ("Q2 FY13", 445, 431), ("Q3 FY13", 420, 413), ("Q4 FY13", 415, 425), ("Q1 FY14", 406, 408), ("Q2 FY14", 421, 445)):
        set_print(f, q, ip_k=a, ip_prior_k=b)


def q4_reported(f):
    set_print(f, "Q4 FY12", oi_m=856)
    set_print(f, "Q4 FY13", oi_m=502, oi_prior_m=856)


def items_back(f):
    """Every listed pre-tax item taken out of operating income, in both quarters of each comparison (the releases print most of these only as items)."""
    for q, a, b in (("Q4 FY10", 18, 1204), ("Q4 FY11", 0, 18), ("Q2 FY11", 86 + 66, 0), ("Q3 FY11", 43, 0), ("Q2 FY12", 0, 86 + 66), ("Q3 FY12", -66, 43), ("Q3 FY13", 47, -66)):
        r = next(x for x in f["prints"] if x["quarter"] == q)["raw"]
        set_print(f, q, oi_m=r["oi_m"] + a, oi_prior_m=r["oi_prior_m"] + b)


def july_2010(f):
    """The $4.60-5.20 that the release of 2010-09-16 calls the previous estimate, counted from the week after the 10-K (no filing read holds or dates it)."""
    g = copy.deepcopy(next(x for x in f["eps_guides"] if x["source"] == "FX30"))
    g.update(published="2010-07-16", eps_guide=[4.60, 5.20])
    f["eps_guides"].append(g)
    f["eps_guides"].sort(key=lambda x: x["published"])


def signals_at(col):
    e = engine0
    for k, t in (('LATEST["dom_pct"]', "dom"), ('LATEST["ip_pct"]', "ip"), ('LATEST["sales_pct"]', "revenue"), ('LATEST["yield_pct"]', "yield"), ('LATEST["opm_bp"]', "op_margin")):
        assert e.count(f"_f({k})") == 1, k
        e = e.replace(f"_f({k})", f"{float(B.ENGINE_THRESHOLDS[t][col])}")
    return e


WIN = "    window = [d for d in days if d > minus_years(as_of, 10)]\n"
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
win = lambda n: ((WIN, WIN.replace(", 10)", f", {n})")),)
V = [
    ("main", None, None, ()),
    ("fiscal 2011-2013 at GAAP ($4.57, $6.41, $4.91)", lambda f: at_gaap(f, "2011", "2012", "2013"), None, ()),
    ("fiscal 2013 at GAAP ($4.91)", lambda f: at_gaap(f, "2013"), None, ()),
    ("fiscal 2008-2009 at GAAP ($3.60, $0.31)", lambda f: at_gaap(f, "2008", "2009"), None, ()),
    ("every year at GAAP", lambda f: at_gaap(f, *GAAP), None, ()),
    ("the ranges with the announced items (GAAP)", guides_gaap, None, ()),
    ("the $4.60-5.20 of July 2010, from 2010-07-16", july_2010, None, ()),
    ("no EPS range: the last full year's EPS", lambda f: f.update(eps_guides=[]), None, ()),
    ("International Priority alone from the Q1 FY13 release", ip_alone, None, ()),
    ("the two Q4 operating margins as reported", q4_reported, None, ()),
    ("every listed item taken out of operating income", items_back, None, ()),
    ("BASE on U.S. domestic packages instead of revenue", None, None, ((FWD, FWD.replace("sales_pct", "dom_pct")),)),
    ("a five-year P/E window", None, None, win(5)),
    ("a three-year P/E window", None, None, win(3)),
    ("every data signal at its BEAR value", None, 0, ()),
    ("every data signal at its XBULL value", None, 3, ()),
]


def one(i):
    name, fn, col, pairs = V[i]
    f = copy.deepcopy(facts0)
    if fn:
        fn(f)
    mod = module(*pairs) if pairs else B
    out, res = os.path.join(OUT, f"v{i}"), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, f, raw, spx, engine0 if col is None else signals_at(col), out)
            buf.truncate(0)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out)
    return res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with mp.Pool(4) as pool:
        R = pool.map(one, range(len(V)), chunksize=1)
    base = R[0]
    print("main:", dict(collections.Counter(x[0] for x in base.values())), dict(collections.Counter(x[1] for x in base.values())))
    for y in ("2010", "2011", "2012", "2013"):
        print(y, dict(collections.Counter(v[0] for d, v in base.items() if d[:4] == y)), dict(collections.Counter(v[1] for d, v in base.items() if d[:4] == y)))
    for (name, *_), r in zip(V[1:], R[1:]):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = dict(collections.Counter(f"{base[d][0]}->{r[d][0]}" for d in ch))
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
