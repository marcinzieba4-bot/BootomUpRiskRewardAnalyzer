#!/usr/bin/env python3
"""How far each AIG 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/aig/sens_aig_2014.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_aig as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AIG"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_aig with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_aig_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        except ZeroDivisionError:            # a floor multiple of 0 (yearly lows under 1x): the engine cannot run
            res[d] = ("NOT BUILDABLE", "NOT BUILDABLE")
            continue
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


src = lambda v: v["sources"][0]


def edit(fn, vint=None):
    """A copy of the fact sheet with fn applied to every vintage from 2013 on (or to those `vint` accepts)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2013-02-22" and (vint is None or vint(v)):
            fn(v)
    return f


def put(y, e):
    def fn(v):
        if y in v["eps_normalized"] or y in v["eps_excluded"]:
            v["eps_excluded"].pop(y, None)
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: e}.items()))
    return fn


def drop(y):
    def fn(v):
        if v["eps_normalized"].pop(y, None) is not None:
            v["eps_excluded"][y] = "excluded for the sensitivity"
    return fn


def seq(*fns):
    return lambda v: [fn(v) for fn in fns]


V = {}
from14 = lambda v: v["published"] >= "2014-01-01"
V["FY2015 excluded as distorted by the reserve charge (FY14's $5.24 stands)"] = (edit(drop("2015")), engine0, B)
V["FY2016 at the company's after-tax operating $0.36"] = (edit(put("2016", 0.36)), engine0, B)
OPS = {"2012": 3.93, "2013": 4.56, "2014": 4.58, "2015": 2.19, "2016": 0.36}
V["FY2012 to FY2016 at the company's after-tax operating figures"] = (edit(seq(*(put(y, e) for y, e in OPS.items())), from14), engine0, B)
V["FY2012 excluded as distorted by the ILFC loss, from the FY2013 10-K"] = (edit(drop("2012"), from14), engine0, B)
V["FY2012 at the FY2012 10-K's $4.44 in every vintage"] = (edit(put("2012", 4.44)), engine0, B)
V["FY2007 excluded as distorted"] = (edit(drop("2007")), engine0, B)
V["FY2010 and FY2011 kept at GAAP"] = (edit(seq(put("2010", 16.02), put("2011", 9.65)), from14), engine0, B)
f = edit(seq(put("2013", 6.13), put("2014", 5.20)), from14)
V["EPS with discontinued operations in"] = (f, engine0, B)
f = copy.deepcopy(facts0)              # the eight weeks between a release and its 10-Q or 10-K: everything from the release's day
for p in f["prints"]:
    if p["published"] >= "2014-01-01" and p["release"] < p["published"]:
        for v in f["history_vintages"]:
            if v["published"] == p["published"]:
                v["published"] = p["release"]
                for key in ("eps_published", "shares_published"):
                    v[key] = {y: min(x, p["release"]) for y, x in v[key].items()}
                for s in v["sources"]:
                    f["sources"][s]["published"] = p["release"]
        for s in p["extra_sources"]:
            f["sources"][s]["published"] = p["release"]
        p["published"], p["release_time"] = p["release"], "after the close: the next trading day"
V["every quarter counted from its release"] = (f, engine0, B)
FWD = '    fwd = [latest["ytd_sales_pct"] if ytd else latest["sales_pct"]] * 2\n'
V["BASE on premium growth"] = (facts0, engine0, variant_module((FWD, '    fwd = [latest["npe_pct"]] * 2\n')))
W = '    window = [d for d in days if d > minus_years(as_of, 10) and'
V["a five-year P/E window"] = (facts0, engine0, variant_module((W, W.replace("10)", "5)"))))


def flat(v):
    v["diluted_shares_m"] = {y: 130.0 for y in v["diluted_shares_m"]}
    v["shares_published"] = {y: v["published"] for y in v["shares_published"]}


V["a flat share history"] = (edit(flat), engine0, B)


def since11(v):          # only the years after the recapitalization of January 2011
    keep = [y for y in v["diluted_shares_m"] if y >= "2011"]
    for key in ("diluted_shares_m", "shares_published", "shares_sources", "shares_rows"):
        v[key] = {y: x for y, x in v[key].items() if y in keep}


V["the share trend measured from 2011 only"] = (edit(since11), engine0, B)
f = copy.deepcopy(facts0)              # Commercial property casualty and Personal Insurance weighted by earned premiums, from the releases
MIX = {"Q4 2014": ((5207, 103.4, 2926, 98.7), (5305, 108.7, 3069, 104.3)), "Q1 2015": ((4931, 97.1, 2799, 103.2), (5052, 98.9, 2959, 103.0)),
       "Q2 2015": ((5102, 98.8, 2806, 99.7), (5269, 96.5, 3026, 98.8)), "Q3 2015": ((5005, 102.7, 2819, 99.6), (5357, 102.1, 3059, 99.4)),
       "Q4 2015": ((4991, 161.5, 2734, 102.7), (5207, 103.4, 2926, 98.7)), "Q1 2016": ((4701, 96.9, 2770, 93.9), (4931, 97.1, 2799, 103.2)),
       "Q2 2016": ((4649, 102.1, 2862, 95.7), (5102, 98.8, 2806, 99.7)), "Q3 2016": ((4495, 105.3, 2915, 96.3), (5040, 102.3, 2819, 99.6))}
for p in f["prints"]:
    if p["quarter"] in MIX:
        a = [round((x[0] * x[1] + x[2] * x[3]) / (x[0] + x[2]), 1) for x in MIX[p["quarter"]]]
        assert MIX[p["quarter"]][0][1] == p["raw"]["cr"] and MIX[p["quarter"]][1][1] == p["raw"]["cr_prior"]
        p["raw"]["cr"], p["raw"]["cr_prior"] = a
        p.update({k: x for k, x in B.derived(p["raw"]).items() if k in ("cr", "cr_bp")})
V["the combined ratio with Personal Insurance in, Q4 2014 to Q3 2016"] = (f, engine0, B)
for lab, vals in (("BEAR", ("-1.0", "1490.0", "-10.0", "3.0", "-1240.0")), ("XBULL", ("24.0", "-1560.0", "24.0", "21.0", "520.0"))):
    e = engine0
    for key, val in zip(("npe_pct", "cr_bp", "nii_pct", "bvps_pct", "pretax_margin_bp"), vals):
        assert e.count(f'_val("{key}")') == 1, key
        e = e.replace(f'_val("{key}")', val)
    V[f"every data signal at its {lab} value"] = (facts0, e, B)


def job(i):
    if i < 0:
        return classify(facts0, engine0, "main")
    f, e, m = list(V.values())[i]
    return classify(f, e, f"v{i}", m)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        base, *rest = pool.map(job, range(-1, len(V)), chunksize=1)
    cnt = lambda k: {s: sum(base[d][k] == s for d in dates) for s in sorted({base[d][k] for d in dates})}
    print("main:", cnt(0), cnt(1))
    for name, res in zip(V, rest):
        ch = [d for d in dates if base[d][0] != res[d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{res[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != res[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
