#!/usr/bin/env python3
"""How far each VMC 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/vmc/sens_vmc_1013.py <scratch-out>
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
raw, spx = load_series("VMC"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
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


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            mod.build(d, facts, raw, spx, engine, out)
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_vmc_1013.json"), "w"), indent=0)
V = {}
new_v = [v for v in facts0["history_vintages"] if v["published"] >= "2010-01-01"]
# 1. FY2009 excluded by the mirror of the AAPL FY2002 test, reading its gains on sale ($27.1M before tax) as listed one-off benefits
#    against its $18.6M of earnings from continuing operations: excluded as the latest year (from the Q4 2009 print), then a gap, so
#    FY08's $2.08 is the last full year on every date from the Q4 2009 print
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2010-01-01":
        v["eps_excluded"] = {**v["eps_excluded"], "2009": "PLANTED-SENS: the mirror test on the 2009 gains on sale"}
q4 = next(p for p in f["prints"] if p["quarter"] == "Q4 2009")
q4["fy_actual"]["eps"] = -0.0001       # read as excluded from the Q4 2009 print (the builder's loss-year encoding)
q4["fy_actual"]["excluded"] = "SENS"
V["FY2009 excluded (the mirror test on its gains on sale)"] = (f, engine0, B)
# 2. FY2008 at the FY2009 10-K's restated GAAP $0.03 (kept, positive) instead of the release's $2.08 in the 2010-2013 vintages
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2010-01-01" and "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = v["eps_gaap"]["2008"]
V["FY2008 at the restated GAAP $0.03 from the FY2009 10-K"] = (f, engine0, B)
# 3. no EPS guide (the 5 dates of January 2010: FY08's $2.08 instead of the Q2 2009 range's $0.525)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if g["fy"] != 2009]
V["no FY2009 EPS guide (FY08's $2.08 in January 2010)"] = (f, engine0, B)
# 4. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"] and fiscal_year(d) not in excl]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"] and fiscal_year(d) not in excl]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 5./6. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-23.0", "2.0", "-22.0", "-1180.0", "-1190.0")), ("XBULL", ("33.0", "15.0", "33.0", "360.0", "480.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["vol_pct"])', '_f(LATEST["price_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
