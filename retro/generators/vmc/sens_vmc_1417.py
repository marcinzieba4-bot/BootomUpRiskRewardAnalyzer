#!/usr/bin/env python3
"""How far each VMC 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/vmc/sens_vmc_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_vmc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
engine20 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = load_series("VMC"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_vmc with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_vmc_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engines, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engines[0], out, engines[1])
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


E = (engine0, engine20)
base = classify_all(facts0, E, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_vmc_1417.json"), "w"), indent=0)
V = {}
# 1. FY2013 excluded by the mirror of the AAPL FY2002 test, reading its gains on sale (the Wisconsin businesses, $0.10 a share, and
#    reclaimed real estate, $0.04, as the 2014 releases list them) as one-off benefits against $0.02 without them: excluded as the
#    latest year from the Q4 2013 print, then a gap
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2014-01-01":
        v["eps_excluded"] = {**v["eps_excluded"], "2013": "SENS: the mirror test on the 2013 gains on sale"}
q4 = next(p for p in f["prints"] if p["quarter"] == "Q4 2013")
q4["fy_actual"]["eps"] = -0.0001       # read as excluded from the Q4 2013 print (the builder's loss-year encoding)
q4["fy_actual"]["excluded"] = "SENS"
V["FY2013 excluded (the mirror test on its gains on sale)"] = (f, E, B)
# 2. the company's adjusted EPS as the history: FY14 $0.91 and FY15 $2.16 from the Q4 2015 release (2016-02-04), FY16 $2.86 from the
#    Q4 2016 release, in every later vintage (they also remove real estate gains, business development costs and, in 2016, the
#    ASU 2016-09 excess tax benefits, read as recurring)
f = copy.deepcopy(facts0)
q415 = next(p for p in f["prints"] if p["quarter"] == "Q4 2015")
q416 = next(p for p in f["prints"] if p["quarter"] == "Q4 2016")
q415["fy_actual"]["eps"], q416["fy_actual"]["eps"] = 2.16, 2.86
f["restatements"].append({"published": q415["published"], "source": q415["source"], "eps": {"2014": 0.91}, "diluted_shares_m": {}})
for v in f["history_vintages"]:
    if v["published"] >= "2016-01-01":
        for y, e in (("2014", 0.91), ("2015", 2.16), ("2016", 2.86)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
V["the adjusted EPS (FY14 $0.91, FY15 $2.16, FY16 $2.86) as the history"] = (f, E, B)
# 3. no net earnings guide for 2017: FY16's $3.11 stands
f = copy.deepcopy(facts0)
f["ni_guides"] = []
V["no 2017 net earnings guide (FY16's $3.11 stands)"] = (f, E, B)
# 4. the net earnings guide over the year's diluted shares of the release instead of the quarter's (Q4 2016: 135.790M)
f = copy.deepcopy(facts0)
g0 = f["ni_guides"][0]
g0["shares_m"] = 135.79
V["the Q4 2016 net earnings guide over the year's 135.790M shares"] = (f, E, B)
# 5. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) not in excl]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"] and fiscal_year(d) not in excl]\n')
V["a five-year P/E window"] = (facts0, E, mod)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-23.0", "2.0", "-22.0", "-1180.0", "-1190.0")), ("XBULL", ("33.0", "15.0", "33.0", "360.0", "480.0"))):
    es = []
    for e in E:
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip(('_f(LATEST["vol_pct"])', '_f(LATEST["price_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                             '_f(LATEST["ptm_bp"])'), vals):
            assert key in blk
            blk = blk.replace(key, val)
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, tuple(es), B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
