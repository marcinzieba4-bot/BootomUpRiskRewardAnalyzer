#!/usr/bin/env python3
"""How far each MNST 2022-2026 judgement call moves the classes: rebuild the 256 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mnst/sens_mnst_2226.py <scratch-out>

Per-share variants are written on each fact's own basis (the builder's split helper divides them). The signal variants apply to both
engines (mnst2, the None-tolerant copy, included).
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
dates = weekly_dates("2022-01-01", "2026-11-27", sorted(raw), facts0["prints"])
assert len(dates) == 256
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
json.dump(base, open(os.path.join(OUT, "main_mnst_2226.json"), "w"), indent=0)
V = {}
V = {}
# 1. FY2023 and FY2024 at GAAP ($1.54, $1.49), not the company's figures excluding only their listed one-offs
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, g in (("2023", 1.54), ("2024", 1.49)):
        if y in v["eps_normalized"] and v["published"] >= "2025-01-01":
            v["eps_normalized"][y] = g
for p in f["prints"]:
    if p["quarter"] == "Q4 2024":
        p["fy_actual"]["eps_normalized"] = 1.49
        p["fy_actual"].pop("restates")
V["FY2023-FY2024 at GAAP ($1.54, $1.49)"] = (f, engine0, B, None)
# 2. the 2025 methodology read as one-offs only: FY2025 at the adjusted $2.06 and FY2024 at $1.66 from the Q4 2025 release
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] == "FY25":
        v["eps_normalized"].update({"2025": 2.06, "2024": 1.66})
for p in f["prints"]:
    if p["quarter"] == "Q4 2025":
        p["fy_actual"]["eps_normalized"] = 2.06
        p["fy_actual"]["restates"] = {"2024": 1.66}
        p["fy_actual"]["restates_note"] = "variant"
V["FY2025 at the adjusted $2.06 (FY2024 $1.66), the 2025 non-GAAP basis"] = (f, engine0, B, None)
# 3. the Q3 and Q4 2024 identified items left in (GAAP operating income and expenses)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q3 2024", "Q4 2024"):
        for k in ("op_income_excl_k", "op_income_prior_excl_k", "opex_excl_k", "opex_prior_excl_k"):
            p["raw"].pop(k)
        p.update(B.derived(p))
V["the Q3 and Q4 2024 identified items left in"] = (f, engine0, B, None)
# 4. gross sales never read from the later 10-Q or 10-K (n/r wherever the filing follows the print)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2022-01-01":
        p.pop("gross_later", None)
V["gross sales n/r until the print (no later 10-Q or 10-K figures)"] = (f, engine0, B, None)
# 5. the 10-Q or 10-K's exact gross sales from the print's own date
f = copy.deepcopy(facts0)
for p in f["prints"]:
    gl = p.pop("gross_later", None) if p["published"] >= "2022-01-01" else None
    if gl:
        p["raw"].update(gross_sales_k=gl["gross_sales_k"], gross_sales_prior_k=gl["gross_sales_prior_k"])
        p.update(B.derived(p))
V["the exact gross sales from the print's own date"] = (f, engine0, B, None)
# 6. FY2020 at GAAP $2.64 (the 2018-2021 call, in the 2022-2025 windows)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = 2.64
for p in f["prints"]:
    if p["quarter"] == "Q4 2020":
        p["fy_actual"]["eps_normalized"] = 2.64
V["FY2020 at GAAP $2.64 (the 2018-2021 call)"] = (f, engine0, B, None)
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
