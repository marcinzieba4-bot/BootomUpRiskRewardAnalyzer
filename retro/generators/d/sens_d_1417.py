#!/usr/bin/env python3
"""How far each D 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/d/sens_d_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_d as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("D"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_d with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_d_variant")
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


NOCHECK = ("    for p in public:                               # a print public on AS_OF must match its raw figures\n"
           "        check_print(p)\n")
NR_LOOSE = variant_module('        assert engine.count(old) == 1, ("an n/r edit must match the engine once", old)\n', "")
base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main.json"), "w"), indent=0)
by_year = {}
for d in dates:
    by_year.setdefault(d[:4], {}).setdefault(base[d][0], 0)
    by_year[d[:4]][base[d][0]] += 1
print("by year:", by_year, flush=True)
V = {}
PR = {(p["fy"], p["q"]): p for p in facts0["prints"]}
# 1. FY2016 at GAAP ($3.44): the trusts' gains the Q2 and Q3 2016 releases listed for 2016, folded into other items by the Q4 2016 release,
#    read as still inside its operating measure
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2016" in v["eps_normalized"]:
        v["eps_normalized"]["2016"] = 3.44
for p in f["prints"]:
    if (p["fy"], p["q"]) == (2016, 4):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["raw"]["eps_gaap"][0]
V["FY2016 at GAAP (the folded trusts' gains read as recurring)"] = (f, engine0, B)
# 2. FY2012 still excluded in the FY2013-FY2016 vintages (no re-test on the restated continuing figure)
f = copy.deepcopy(facts0)
ex = next(v for v in f["history_vintages"] if v["fy_label"] == "FY12")["eps_excluded"]
for v in f["history_vintages"]:
    if v["published"] >= "2014-01-01" and "2012" in v["eps_normalized"]:
        v["eps_excluded"] = dict(ex)
V["FY2012 still excluded (no re-test)"] = (f, engine0, B)
# 3. the 2016 and 2017 operating guides used all year (no basis statement from 2014 on)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2014-01-01"]
V["the 2016-2017 operating guides used all year (no basis statement)"] = (f, engine0, B)
# 4. GAAP EPS for 2014-2016 (the 10-Ks' and Q4 releases' reported figures, the operating figures unused)
f = copy.deepcopy(facts0)
GAAP = {"2014": 2.24, "2015": 3.20, "2016": 3.44}
for v in f["history_vintages"]:
    for y, e in GAAP.items():
        if y in v["eps_normalized"] and v["published"] >= "2015-01-01":
            v["eps_normalized"][y] = e
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and p["published"] >= "2015-01-01":
        a["eps_normalized"] = a["raw"]["eps_gaap"][0]
V["GAAP EPS for 2014-2016"] = (f, engine0, B)
# 5. 2013 at its operating $3.25 (the trusts' gains read as a one-off), and no 2016-2017 basis statement
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2014-01-01" and "2013" in v["eps_normalized"]:
        v["eps_normalized"]["2013"] = 3.25
for p in f["prints"]:
    if (p["fy"], p["q"]) == (2013, 4):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["raw"]["eps_op"][0]
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2014-01-01"]
V["the trusts' gains read as a one-off (2013 at $3.25, every guide used)"] = (f, engine0, B)
# 7. no EPS guide at all
f = copy.deepcopy(facts0)
f["guides"] = []
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-46.0", "-52.0", "-47.0", "-25.0", "-540.0")), ("XBULL", ("29.0", "19.0", "68.0", "27.0", "340.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["gen_pct"])', 'float(LATEST["infra_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    k = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])'
    assert k in blk
    blk = blk.replace(k, vals[4])
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], NR_LOOSE)
# 10. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]"))
# 11. BASE at 0% on the prints whose revenue growth carries Questar against a year-ago quarter without it (Q4 2016 to Q3 2017; pro forma
#     figures unused in the main build)
V["BASE at 0% on the Questar quarters (Q4 2016 to Q3 2017)"] = (facts0, engine0, variant_module(
    '    fwd = [rev_print["sales_pct"]] * 2\n',
    '    fwd = [0.0 if rev_print["quarter"] in ("Q4 2016", "Q1 2017", "Q2 2017", "Q3 2017") else rev_print["sales_pct"]] * 2\n'))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
