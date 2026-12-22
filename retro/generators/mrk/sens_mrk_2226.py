#!/usr/bin/env python3
"""How far each MRK 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mrk/sens_mrk_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mrk as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MRK"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_mrk with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_mrk_variant")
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
json.dump(base, open(os.path.join(OUT, "main_mrk_2226.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2022-01-01"


def keep_2020(f):
    """2020 on continuing operations ($1.78) kept instead of distorted (the equity securities' gains read as a one-off benefit would
    keep it too)"""
    for p in f["prints"]:
        if p["quarter"] == "Q4 2021":
            p["fy_actual"]["restates"]["2020"].pop("excluded")
    for v in f["history_vintages"]:
        if NEW(v):
            v["eps_normalized"]["2020"] = v["eps_gaap"]["2020"]
            v["eps_excluded"].pop("2020")
    return f


def keep_2023(f):
    """2023 kept at GAAP $0.14 instead of excluded as distorted"""
    for p in f["prints"]:
        if p["quarter"] == "Q4 2023":
            p["fy_actual"].pop("excluded")
    for v in f["history_vintages"]:
        if NEW(v) and "2023" in v["eps_excluded"]:
            v["eps_normalized"]["2023"] = v["eps_gaap"]["2023"]
            v["eps_excluded"].pop("2023")
    return f


V["FY2020 on continuing operations kept (not distorted)"] = (keep_2020(copy.deepcopy(facts0)), engine0, B)
V["FY2023 kept at GAAP $0.14 (not excluded)"] = (keep_2023(copy.deepcopy(facts0)), engine0, B)
V["both kept"] = (keep_2023(keep_2020(copy.deepcopy(facts0))), engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
        g.pop("distorted", None)
V["the non-GAAP guides as current-year EPS (history unchanged)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g) and g["doc"] == "Q2 2023 release":
        g["withdrawn"] = "control: the non-GAAP-only outlook read as ending the FY2023 GAAP range"
V["the Q2 2023 non-GAAP-only outlook read as a withdrawal of the FY2023 GAAP range"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        for k in ("rev_guide_usd_b", "rev_quote", "rev_basis_note", "rev_growth_stated", "rev_growth_note"):
            g.pop(k, None)
V["no revenue guide read (BASE the latest quarter throughout)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g.pop("rev_growth_stated", None)
V["the 2022 dollar ranges instead of the stated growth"] = (f, engine0, B)
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')
V["BASE on reported sales growth"] = (facts0, engine0, mod)
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10)', '    window = [d for d in days if d > minus_years(as_of, 5)')
V["a five-year P/E window"] = (facts0, engine0, mod)
for lab, vals in (("BEAR", ("-12.0", "-12.0", "-14.0", "-510.0", "-1000.0")), ("XBULL", ("8.0", "11.0", "16.0", "190.0", "760.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
