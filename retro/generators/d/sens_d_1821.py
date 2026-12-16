#!/usr/bin/env python3
"""How far each D 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/d/sens_d_1821.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
NEW = lambda x: x["published"] >= "2018-01-01"     # noqa: E731
# 1. FY2020 kept at its $1.82 (the FY2020 10-K's own list of the larger charges, $1,339M after tax, read as the test: under its $1,583M)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v) and "2020" in v.get("eps_excluded", {}):
        del v["eps_excluded"]["2020"]
for p in f["prints"]:
    if (p["fy"], p["q"]) == (2020, 4):
        del p["fy_actual"]["excluded"]
V["FY2020 kept at GAAP $1.82 (the 10-K's listed charges as the test)"] = (f, engine0, B)
# 2. FY2019 kept too (GAAP $1.73, $1.62, then $0.75)
f2 = copy.deepcopy(f)
for v in f2["history_vintages"]:
    if NEW(v) and "2019" in v.get("eps_excluded", {}):
        del v["eps_excluded"]["2019"]
    if NEW(v) and v.get("eps_excluded") == {}:
        del v["eps_excluded"]
for p in f2["prints"]:
    if (p["fy"], p["q"]) == (2019, 4):
        del p["fy_actual"]["excluded"]
V["FY2019 and FY2020 kept at GAAP"] = (f2, engine0, B)
# 3. operating EPS throughout 2017-2020 (the trusts' gains and losses and the hedging marks read as one-offs; every guide used)
f = copy.deepcopy(facts0)
OPS = {"2017": 3.60, "2018": 4.05, "2019": 4.24, "2020": 3.54}
for v in f["history_vintages"]:
    if NEW(v):
        for y, e in OPS.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = e
        v.pop("eps_excluded", None)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and NEW(p):
        a["eps_normalized"] = a["raw"]["eps_op"][0]
        a.pop("excluded", None)
        a["restates"] = {}
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2018-01-01"]
V["operating EPS throughout 2017-2020 (the marks read as one-offs, every guide used)"] = (f, engine0, B)
# 4. the operating guides used all year (no basis statement from 2018)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["published"] < "2018-01-01"]
V["the operating guides used all year (no basis statement from 2018)"] = (f, engine0, B)
# 5. no EPS guide at all
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2018-01-01"]
V["no EPS guide (the last full year's EPS on every date)"] = (f, engine0, B)
# 6. 2016 on the FY2020 10-K's continuing figure ($2.93) instead of its operating $3.80 (the seam)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] == "FY20":
        v["eps_normalized"]["2016"] = 2.93
V["2016 at the FY2020 10-K's continuing $2.93"] = (f, engine0, B)
# 7. the successor segments not read (Generation and the delivery and energy line n/r from the Q4 2019 realignment, scored at BASE)
f = copy.deepcopy(facts0)
GB, IB = B.ENGINE_THRESHOLDS["gen"][1], B.ENGINE_THRESHOLDS["infra"][1]
e7 = engine0.replace('float(LATEST["gen_pct"])', f'(float(LATEST["gen_pct"]) if LATEST["quarter"] not in NR_Q else {GB:.1f})', 1)
e7 = e7.replace('float(LATEST["infra_pct"])', f'(float(LATEST["infra_pct"]) if LATEST["quarter"] not in NR_Q else {IB:.1f})', 1)
e7 = e7.replace("SIGNALS = [", 'NR_Q = ("Q4 2019", "Q1 2020", "Q2 2020", "Q3 2020", "Q4 2020", "Q1 2021", "Q2 2021", "Q3 2021")\nSIGNALS = [', 1)
V["the successor segments not read (n/r, BASE, from Q4 2019)"] = (facts0, e7, NR_LOOSE)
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
# 10. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "    window = [d for d in days if d > minus_years(as_of, 10) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]",
    "    window = [d for d in days if d > minus_years(as_of, 5) and (not pe_start or d >= pe_start) and fiscal_year(d) not in gaps]"))
# 11. BASE at 0% on the prints whose revenue growth carries SCANA against a year-ago quarter without it (Q1 to Q4 2019; pro forma figures
#     unused in the main build)
V["BASE at 0% on the SCANA quarters (Q1 to Q4 2019)"] = (facts0, engine0, variant_module(
    '    fwd = [rev_print["sales_pct"]] * 2\n',
    '    fwd = [0.0 if rev_print["quarter"] in ("Q1 2019", "Q2 2019", "Q3 2019", "Q4 2019") else rev_print["sales_pct"]] * 2\n'))
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
