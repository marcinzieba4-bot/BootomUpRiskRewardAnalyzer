#!/usr/bin/env python3
"""How far each MNST 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mnst/sens_mnst_1417.py <scratch-out>

The FY2008 variant (the 2008-2009 batch's call, carried into the 2014-2017 histories) uses the same derived $1.86 on each vintage's
basis; no filing publishes it. The variants on the 2015-2016 identified items change the raw figures in memory and re-derive the print.
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mnst as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MNST"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_mnst with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mnst_variant")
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
json.dump(base, open(os.path.join(OUT, "main_mnst_1417.json"), "w"), indent=0)
V = {}
EXCL = ("op_income_excl_k", "op_income_prior_excl_k", "opex_excl_k", "opex_prior_excl_k")
# 1. the identified items left in every quarter (GAAP operating income and expenses throughout)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2014-01-01":
        for k in EXCL:
            p["raw"].pop(k, None)
        p.update(B.derived(p))
V["the identified items left in (GAAP operating income and expenses in every 2014-2017 quarter)"] = (f, engine0, B)
# 2. the accelerated deferred revenue out of net sales, gross sales and gross profit too (the adjusted statements' reading; the items
#    tables' figures: Q1 2015 $39,761K, Q2 2016 $4,963K, and each as the year-ago quarter of Q1 2016 and Q2 2017)
f = copy.deepcopy(facts0)
ACC = {("Q1 2015", ""): 39761, ("Q1 2016", "_prior"): 39761, ("Q2 2016", ""): 4963, ("Q2 2017", "_prior"): 4963}
for p in f["prints"]:
    for (qq, sfx), amt in ACC.items():
        if p["quarter"] == qq:
            r = p["raw"]
            k = "sales_k" if not sfx else "sales_prior_k"
            r[k] -= amt
            r["gross_sales" + sfx + "_k"] -= amt
            r["gross_profit" + sfx + "_k"] -= amt
            r["op_income" + sfx + "_k"] -= amt
            if not sfx:
                nxt = f["prints"][f["prints"].index(p) + 1] if f["prints"].index(p) + 1 < len(f["prints"]) else None
                if nxt:
                    nxt["raw"]["sales_prev_q_k"] = r["sales_k"]
                    nxt.update(B.derived(nxt))
    if p["published"] >= "2014-01-01":
        p.update(B.derived(p))
V["the accelerated deferred revenue out of net sales and gross profit too (Q1 2015, Q2 2016 and their year-ago uses)"] = (f, engine0, B)
# 3. Q2 and Q3 2017 gross sales from the release's rounded $1.04 billion instead of the same-day 10-Q
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q2 2017", "Q3 2017"):
        p["raw"]["gross_sales_k"] = 1040000.0
        p["raw"]["gross_sales_prior_k"] = {"Q2 2017": 945800.0, "Q3 2017": 913300.0}[p["quarter"]]
        p.update(B.derived(p))
V["Q2 and Q3 2017 gross sales at the release's $1.04 billion (not the 10-Q)"] = (f, engine0, B)
# 4. FY2008 at a derived $1.86 without the termination obligations (the 2008-2009 call)
f = copy.deepcopy(facts0)
x = round((173477 + 118134) * (1 - 0.377) / 97530, 2)
for v in f["history_vintages"]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = x / (2 if v["published"] >= "2012-02-16" else 1)
V[f"FY2008 at a derived ${x:.2f} without the termination obligations"] = (f, engine0, B)
# 5. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "window = [d for d in days if d > minus_years(as_of, 10) and", "window = [d for d in days if d > minus_years(as_of, 5) and"))
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-6.0", "430.0", "-1080.0", "51.0", "-780.0")), ("XBULL", ("93.0", "-350.0", "780.0", "-34.0", "1090.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["promo_bp"])', 'float(LATEST["gross_margin_bp"])',
                         'float(LATEST["opex_gap_pp"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'),
                        vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
