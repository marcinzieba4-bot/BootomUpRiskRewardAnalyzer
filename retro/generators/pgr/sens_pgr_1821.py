#!/usr/bin/env python3
"""How far each PGR 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pgr/sens_pgr_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_pgr as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PGR"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_pgr with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_pgr_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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
json.dump(base, open(os.path.join(OUT, "main_pgr_1821.json"), "w"), indent=0)
V = {}
# 1. a five-year P/E window
mod = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                      '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod)
# 2. FY2017 without the Tax Act's deferred tax revaluation benefit ($99.5M, the Q4 2017 release; no filing publishes the year without it):
#    $2.72 less $99.5M over 585.7M diluted shares, $2.55, in the Q4 2017 print's year and every vintage that holds 2017
f = copy.deepcopy(facts0)
adj17 = round(2.72 - 99.5 / 585.7, 2)
for p in f["prints"]:
    if p["quarter"] == "Q4 2017":
        p["fy_actual"]["eps_normalized"] = adj17
for v in f["history_vintages"]:
    if v["published"] >= "2018-01-01" and "2017" in v["eps_normalized"]:
        v["eps_normalized"]["2017"] = adj17
V["FY2017 without the Tax Act benefit ($2.55)"] = (f, engine0, B)
# 3. FY2020 without the policyholder credit expense ($1,077.4M pre-tax, a statement line; at the year's 20.47% tax rate, over 587.6M shares;
#    no filing publishes it)
f = copy.deepcopy(facts0)
adj20 = round(9.66 + 1077.4 * (1 - 0.2047) / 587.6, 2)
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        p["fy_actual"]["eps_normalized"] = adj20
for v in f["history_vintages"]:
    if v["published"] >= "2021-01-01" and "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = adj20
V[f"FY2020 without the policyholder credits (${adj20})"] = (f, engine0, B)
# 4. revenue as net premiums earned: the forward rate the quarter's premium growth, the history's revenue the premiums
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["revenue_usd_b"] = dict(v["npe_usd_b"])
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["revenue_usd_b"] = p["fy_actual"]["npe_usd_b"]
mod = variant_module(('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["npe_pct"]] * 2\n'))
V["revenue as net premiums earned (BASE and the history)"] = (f, engine0, mod)
# 5. the dividend: the terminated 2018 annual variable dividend kept in the rate beside the quarterly one from 2019-03-13 ($0.40 + $2.514)
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    if d["published"] == "2019-03-13":
        d["annual"] = round(0.4 + 2.514, 4)
V["the 2018 variable dividend kept in the 2019 rate"] = (f, engine0, B)
# 6. Protective's quarters (Q2 and Q3 2021, against year-ago quarters without it) at Q1 2021's revenue growth (a sensitivity only)
f = copy.deepcopy(facts0)
q1 = next(p for p in f["prints"] if p["quarter"] == "Q1 2021")
for p in f["prints"]:
    if p["quarter"] in ("Q2 2021", "Q3 2021"):
        p["raw"]["revenue_m"] = round(p["raw"]["revenue_prior_m"] * (1 + q1["sales_pct"] / 100), 1)
        p.update(B.derived(p["raw"]))
V["the Protective quarters' revenue growth at Q1 2021's"] = (f, engine0, B)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-10.0", "1500.0", "-6.0", "-11.0", "-1350.0")), ("XBULL", ("31.0", "-920.0", "22.0", "34.0", "740.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["npe_pct"])', 'float(LATEST["cr_bp"])', 'float(LATEST["nii_pct"])', 'float(LATEST["bvps_pct"])',
                         'float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
