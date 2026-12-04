#!/usr/bin/env python3
"""How far each MNST 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mnst/sens_mnst_1821.py <scratch-out>

The FY2008 variant (the 2008-2009 batch's call, carried into the 2018 histories) uses the same derived $1.86 on each vintage's basis; no
filing publishes it. The ASC 606 variant uses each 2018 release's own table of the quarter without the adoption (net sales, gross profit,
operating expenses; gross sales unchanged). The signal variants apply to both engines (mnst2, the None-tolerant copy, included).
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
engine20 = open(B.ENGINE2, encoding="utf-8").read()
raw, spx = load_series("MNST"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_mnst with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_mnst_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B, engine2=None):
    mod.ENGINE2_TEXT = engine2 or engine20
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
json.dump(base, open(os.path.join(OUT, "main_mnst_1821.json"), "w"), indent=0)
V = {}
NEW = lambda p: p["published"] >= "2018-01-01"
# 1. FY2020 at GAAP $2.64 (not the company's $2.37 excluding the Non-Recurring Tax Benefit and the Product Returns)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = 2.64
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        p["fy_actual"]["eps_normalized"] = 2.64
V["FY2020 at GAAP $2.64 (not the company's $2.37)"] = (f, engine0, B, None)
# 2. the 2018 prints at each release's figures without the adoption of ASC 606
f = copy.deepcopy(facts0)
for i, p in enumerate(f["prints"]):
    w = p.get("asc606_without")
    if w:
        r = p["raw"]
        r.update(sales_k=w["sales_k"], gross_profit_k=w["gross_profit_k"], opex_k=w["opex_k"], op_income_k=w["gross_profit_k"] - w["opex_k"])
        p.update(B.derived(p))
        nxt = f["prints"][i + 1]
        nxt["raw"]["sales_prev_q_k"] = w["sales_k"]
        nxt.update(B.derived(nxt))
V["the 2018 prints without the adoption of ASC 606 (the releases' own tables)"] = (f, engine0, B, None)
# 3. gross sales as the release states them throughout (rounded or none; the 10-Q or 10-K's exact figures never read)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    p.pop("gross_later", None)
V["gross sales as each release states them (no later 10-Q or 10-K figures)"] = (f, engine0, B, None)
# 4. the 10-Q or 10-K's exact gross sales from the print's own date
f = copy.deepcopy(facts0)
for p in f["prints"]:
    gl = p.pop("gross_later", None)
    if gl:
        p["raw"].update(gross_sales_k=gl["gross_sales_k"], gross_sales_prior_k=gl["gross_sales_prior_k"])
        p.update(B.derived(p))
V["the exact gross sales from the print's own date"] = (f, engine0, B, None)
# 5. Q4 2020's identified items left in (GAAP operating income)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        for k in ("op_income_excl_k", "op_income_prior_excl_k", "opex_excl_k", "opex_prior_excl_k"):
            p["raw"].pop(k)
        p.update(B.derived(p))
V["Q4 2020's Product Returns left in operating income"] = (f, engine0, B, None)
# 6. FY2008 at a derived $1.86 without the termination obligations (the 2008-2009 call)
f = copy.deepcopy(facts0)
x = round((173477 + 118134) * (1 - 0.377) / 97530, 2)
for v in f["history_vintages"]:
    if "2008" in v["eps_normalized"]:
        v["eps_normalized"]["2008"] = x / (2 if v["published"] >= "2012-02-16" else 1)
V[f"FY2008 at a derived ${x:.2f} without the termination obligations"] = (f, engine0, B, None)
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    "window = [d for d in days if d > minus_years(as_of, 10) and", "window = [d for d in days if d > minus_years(as_of, 5) and"), None)
# 8./9. every data signal at its BEAR or XBULL value (both engines)
for lab, vals in (("BEAR", ("-6.0", "430.0", "-1080.0", "51.0", "-780.0")), ("XBULL", ("93.0", "-350.0", "780.0", "-34.0", "1090.0"))):
    es = []
    for e, promo in ((engine0, 'float(LATEST["promo_bp"])'), (engine20, '_f(LATEST["promo_bp"])')):
        i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
        blk = e[i0:i1]
        for key, val in zip(('float(LATEST["sales_pct"])', promo, 'float(LATEST["gross_margin_bp"])',
                             'float(LATEST["opex_gap_pp"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'),
                            vals):
            assert key in blk, key
            blk = blk.replace(key, val)
        es.append(e[:i0] + blk + e[i1:])
    V[f"every data signal at its {lab} value"] = (facts0, es[0], B, es[1])
for name, (f, e, m, e2) in V.items():
    r = classify_all(f, e, "v", m, e2)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
