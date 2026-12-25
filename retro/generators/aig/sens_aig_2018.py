#!/usr/bin/env python3
"""How far each AIG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/aig/sens_aig_2018.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def edit(fn, vint=None):
    """A copy of the fact sheet with fn applied to every vintage of 2017 on (the FY2016 10-K is in force to 2018-02-16)."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] >= "2017-01-01" and (vint is None or vint(v)):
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
V["FY2018 kept at GAAP $0.04"] = (edit(put("2018", 0.04)), engine0, B)
V["FY2017 at a derived $0.64 without the Tax Act charge"] = (edit(put("2017", 0.64)), engine0, B)       # (-6,088 + 6,687) / 930.6M shares
V["FY2018 at a derived $0.56 without the listed one-offs"] = (edit(put("2018", 0.56)), engine0, B)      # (36 + 470) / 910.1M shares
V["FY2020 at a derived $1.08 without the losses on businesses sold"] = (edit(put("2020", 1.08)), engine0, B)   # (-5,977 + 6,915) / 869.3M
NEW = {"2017": 2.34, "2018": 1.17, "2019": 4.59, "2020": 2.52}
OPS = {"2012": 3.93, "2013": 4.56, "2014": 4.58, "2015": 2.19, "2016": 0.36}
V["FY2017 to FY2020 at the company's adjusted after-tax figures"] = (edit(seq(*(put(y, e) for y, e in NEW.items()))), engine0, B)
V["FY2012 to FY2020 at the company's adjusted after-tax figures"] = (edit(seq(*(put(y, e) for y, e in {**OPS, **NEW}.items()))), engine0, B)
V["FY2016 at the company's after-tax operating $0.36"] = (edit(put("2016", 0.36)), engine0, B)
V["FY2015 excluded as distorted by the reserve charge"] = (edit(drop("2015")), engine0, B)
V["FY2012 excluded as distorted by the ILFC loss"] = (edit(drop("2012")), engine0, B)
V["FY2010 and FY2011 kept at GAAP"] = (edit(seq(put("2010", 16.02), put("2011", 9.65))), engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in {"2013": 6.13, "2014": 5.20, "2019": 3.74}.items():
        if v["published"] >= "2017-01-01" and y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
V["EPS with discontinued operations in"] = (f, engine0, B)
f = copy.deepcopy(facts0)              # the weeks between a release and its 10-Q or 10-K: everything from the release's day
for p in f["prints"]:
    if p["published"] >= "2018-01-01" and p["release"] < p["published"]:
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
    v["diluted_shares_m"] = {y: 900.0 for y in v["diluted_shares_m"]}
    v["shares_published"] = {y: v["published"] for y in v["shares_published"]}


V["a flat share history"] = (edit(flat), engine0, B)


def since11(v):          # only the years after the recapitalization of January 2011
    for key in ("diluted_shares_m", "shares_published", "shares_sources", "shares_rows"):
        v[key] = {y: x for y, x in v[key].items() if y >= "2011"}


V["the share trend measured from 2011 only"] = (edit(since11), engine0, B)
Y1 = "REV_YOY           = [REVENUE_HIST[y] / REVENUE_HIST[y - 1] - 1 for y in _RY[1:] if y - 1 in REVENUE_HIST]"
assert engine0.count(Y1) == 1
V["no growth rate over 2008's negative revenues"] = (facts0, engine0.replace(Y1, Y1.replace("in REVENUE_HIST]", "in REVENUE_HIST and REVENUE_HIST[y - 1] > 0]")), B)
f = copy.deepcopy(facts0)              # net investment income without the income on the assets held for Fortitude Re (the statements' own line)
NII = {"Q2 2020": (3250, 3745), "Q3 2020": (3342, 3408), "Q4 2020": (3478, 3587), "Q1 2021": (3171, 2508), "Q2 2021": (3168, 3250), "Q3 2021": (3220, 3342)}
for p in f["prints"]:
    if p["quarter"] in NII:
        p["raw"]["nii_m"], p["raw"]["nii_prior_m"] = NII[p["quarter"]]
        p["nii_pct"] = B.derived(p["raw"])["nii_pct"]
V["net investment income without the assets held for Fortitude Re"] = (f, engine0, B)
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
