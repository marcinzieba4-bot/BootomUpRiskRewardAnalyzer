#!/usr/bin/env python3
"""How far each FDX 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The variants run in four processes.

    python3 retro/generators/fdx/sens_fdx.py <scratch-out>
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
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
GAAP = {"1998": 1.67, "1999": 2.10, "2004": 2.76, "2006": 5.83, "2007": 6.48, "2008": 3.60, "2009": 0.31}


def module(*pairs):
    """A copy of build_fdx with lines of its source replaced (the module on disk is untouched)."""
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
        if a and "prior_eps" in a:
            if str(a["prior_eps"]["fy"]) in years:
                a["prior_eps"]["eps"] = GAAP[str(a["prior_eps"]["fy"])]
            a["prior_eps"]["was"] = next(v for v in facts_of(f) if str(a["prior_eps"]["fy"]) in v)[str(a["prior_eps"]["fy"])]


facts_of = lambda f: [v["eps_normalized"] for v in f["history_vintages"]]


def charges_back(f):
    """The two Q4 prints' operating income with the charges the release lists added back, in both years."""
    for q, cur, pri in (("Q4 FY08", 891, 0), ("Q4 FY09", 1204, 891)):
        p = next(x for x in f["prints"] if x["quarter"] == q)
        r = p["raw"]
        r["oi_m"] += cur
        r["oi_prior_m"] += pri
        mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
        p.update(opm=mg(r["oi_m"], r["rev_m"]), opm_bp=round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1))


def nine_months(f):
    """The third quarter's release: the three reported quarters plus its fourth-quarter range as the year's range (not an r2 rule)."""
    for q, fy, qs, g in (("Q3 FY08", 2008, 1.58 + 1.54 + 1.26, (1.60, 1.80)), ("Q3 FY09", 2009, 1.23 + 1.58 + 0.31, (0.45, 0.70))):
        p = next(x for x in f["prints"] if x["quarter"] == q)
        f["eps_guides"].append({"fy": fy, "published": p["published"], "source": p["source"], "doc": q + " release", "quote": "-", "eps_guide": [round(qs + x, 2) for x in g]})
    f["eps_guides"].sort(key=lambda g: g["published"])


def last_four(f):
    """Fiscal 2010 before its first range: the last four reported quarters' EPS (without the items) instead of fiscal 2009's (not an r2 rule)."""
    for d, v in (("2009-09-17", 0.58 + 0.64 + 0.31 + 1.58),):
        s = next(p for p in f["prints"] if p["published"] == d)
        f["eps_guides"].append({"fy": 2010, "published": d, "source": s["source"], "doc": "last four quarters", "quote": "-", "eps_guide": [round(v, 2)] * 2})
    f["eps_guides"].sort(key=lambda g: g["published"])


def signals_at(col):
    """Every data signal at its own BEAR (col 0) or XBULL (col 3) value."""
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
    ("FY2008 and FY2009 at GAAP ($3.60, $0.31)", lambda f: at_gaap(f, "2008", "2009"), None, ()),
    ("FY2009 at GAAP ($0.31)", lambda f: at_gaap(f, "2009"), None, ()),
    ("FY2008 at GAAP ($3.60)", lambda f: at_gaap(f, "2008"), None, ()),
    ("FY1998-FY2007 at GAAP", lambda f: at_gaap(f, "1998", "1999", "2004", "2006", "2007"), None, ()),
    ("FY2007 at the company's $6.67 from the start", lambda f: (f["history_vintages"][0]["eps_normalized"].update({"2007": 6.67}),
                                                               next(p for p in f["prints"] if p["quarter"] == "Q4 FY08")["fy_actual"]["prior_eps"].update(was=6.67)), None, ()),
    ("a third quarter's release: nine months + its Q4 range as the year (not an r2 rule)", nine_months, None, ()),
    ("no EPS range used: the last full year's EPS", lambda f: f.update(eps_guides=[]), None, ()),
    ("FY2010 before its range on the last four quarters' EPS from 2009-09-17 (not an r2 rule)", last_four, None, ()),
    ("the two Q4 operating margins with the listed charges added back", charges_back, None, ()),
    ("BASE on U.S. domestic package growth instead of revenue growth", None, None, ((FWD, FWD.replace("sales_pct", "dom_pct")),)),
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
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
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
    for y in ("2008", "2009"):
        print(y, dict(collections.Counter(v[0] for d, v in base.items() if d[:4] == y)), dict(collections.Counter(v[1] for d, v in base.items() if d[:4] == y)))
    for (name, *_), r in zip(V[1:], R[1:]):
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = dict(collections.Counter(f"{base[d][0]}->{r[d][0]}" for d in ch))
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
