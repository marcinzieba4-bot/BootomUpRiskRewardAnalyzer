#!/usr/bin/env python3
"""How far each SBUX 2022-2026 judgement call moves the classes: rebuild the 256 built dates of 2022-2026 with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sbux/sens_sbux_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sbux as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SBUX"), load_series("^GSPC")
dates = sorted(d for d in os.listdir(B.OUT) if "2022-01-01" <= d <= "2026-12-31")
assert len(dates) == 256
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def variant_module(*pairs):
    """A copy of build_sbux with passages of its source replaced (the module on disk is untouched)."""
    src = SRC
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sbux_variant")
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


def guide_at(f, pub, fy):
    return next(g for g in f["guides"] if g["published"] == pub and g["fy"] == fy)


def gaap_prints(f, quarters):
    for p in f["prints"]:
        if p["quarter"] in quarters:
            r = p["raw"]
            r["op_income_k"], r["op_income_prior_k"], r["eps"], r["eps_prior"] = (r["op_income_gaap_k"], r["op_income_gaap_prior_k"],
                                                                                 r["eps_gaap"], r["eps_gaap_prior"])
            om, om0 = r["op_income_k"] / r["sales_k"] * 100, r["op_income_prior_k"] / r["sales_prior_k"] * 100
            p.update(op_margin=round(om + 0.0, 2), op_margin_prior=round(om0 + 0.0, 2), op_margin_bp=round((om - om0) * 100 + 0.0, 1),
                     eps_q=r["eps"], eps_q_prior=r["eps_prior"],
                     eps_pct=round((r["eps"] - r["eps_prior"]) / abs(r["eps_prior"]) * 100 + 0.0, 1))


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_sbux_2226.json"), "w"), indent=0)
V = {}
GAAP_FY = {"2023": 3.58, "2024": 3.31, "2025": 1.63, "2026": 2.21}
# 1. GAAP throughout (the FY2023-FY2026 history, Q4 years and prints at GAAP; the non-GAAP-only FY2026 ranges give no field; FY2027's
#    GAAP range $3.07-3.17 with no margin level, which is non-GAAP)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, gv in GAAP_FY.items():
        if y in v["eps_normalized"] and v["published"] >= "2022-01-01":
            v["eps_normalized"][y] = gv
for p in f["prints"]:
    if p.get("fy_actual") and str(p["fy_actual"]["fy"]) in GAAP_FY:
        p["fy_actual"]["eps_normalized"] = GAAP_FY[str(p["fy_actual"]["fy"])]
gaap_prints(f, [p["quarter"] for p in f["prints"] if p["published"] >= "2023-01-01"])
for g in f["guides"]:
    if g["fy"] == 2026 and g.get("eps_guide"):
        g.pop("eps_guide")
    if g["fy"] == 2027 and g.get("eps_guide"):
        g["eps_guide"] = [3.07, 3.17]
        g.pop("op_margin_guide_pct"), g.pop("margin_quote")
V["GAAP throughout (FY23-FY26 at GAAP, the FY2026 non-GAAP ranges unused, FY2027 at the GAAP range, no margin level)"] = (f, engine0, B)
# 2. the history only at GAAP (prints and guides as built)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, gv in GAAP_FY.items():
        if y in v["eps_normalized"] and v["published"] >= "2022-01-01":
            v["eps_normalized"][y] = gv
for p in f["prints"]:
    if p.get("fy_actual") and str(p["fy_actual"]["fy"]) in GAAP_FY:
        p["fy_actual"]["eps_normalized"] = GAAP_FY[str(p["fy_actual"]["fy"])]
V["the FY2023-FY2026 history at GAAP only"] = (f, engine0, B)
# 3. the prints at GAAP only (from Q1 FY23)
f = copy.deepcopy(facts0)
gaap_prints(f, [p["quarter"] for p in f["prints"] if p["published"] >= "2023-01-01"])
V["the prints from Q1 FY23 at GAAP"] = (f, engine0, B)
# 4. FY2022 at the company's non-GAAP $2.96 (its amortization read as a one-off)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2022" in v["eps_normalized"]:
        v["eps_normalized"]["2022"] = 2.96
for p in f["prints"]:
    if p.get("fy_actual") and p["fy_actual"]["fy"] == 2022:
        p["fy_actual"]["eps_normalized"] = 2.96
V["FY2022 at the non-GAAP $2.96"] = (f, engine0, B)
# 5. the FY2026 non-GAAP EPS ranges unused (FY25's $2.13 stands)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2026 and g.get("eps_guide"):
        g.pop("eps_guide")
V["the FY2026 non-GAAP EPS ranges unused"] = (f, engine0, B)
# 6. the FY2027 margin level unused
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2027 and g.get("op_margin_guide_pct"):
        g.pop("op_margin_guide_pct"), g.pop("margin_quote")
V["no guided step for FY2027"] = (f, engine0, B)
# 7. 'roughly flat' unread (the latest quarter's revenue growth stands)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2026 and g.get("rev_guide_pct") is not None:
        g.pop("rev_guide_pct"), g.pop("rev_quote")
V["the FY2026 'roughly flat' revenue unread"] = (f, engine0, B)
# 8. the preliminary 8-K of 2024-10-22 unused as a guide (its suspension kept)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["published"] == "2024-10-23" and g["fy"] == 2024:
        for k in ("eps_guide", "eps_quote", "eps_basis", "quarter", "q_rev_growth", "q_rev_quote"):
            g.pop(k)
V["the preliminary 8-K of 2024-10-22 unused as a guide"] = (f, engine0, B)
# 9. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ("    window = [d for d in days if d > minus_years(as_of, 10)]\n",
     "    window = [d for d in days if d > minus_years(as_of, 5)]\n")))
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("17.0", "4.0", "13.0", "-46.0", "-250.0")), ("XBULL", ("34.0", "10.0", "40.0", "88.0", "110.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'None if LATEST["comps_pct"] is None else float(LATEST["comps_pct"])',
                         'float(LATEST["stores_pct"])', 'float(LATEST["eps_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
