#!/usr/bin/env python3
"""How far each PGR 2022-2026 judgement call moves the classes: rebuild the 258 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/pgr/sens_pgr_2226.py <scratch-out>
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
dates = weekly_dates("2022-01-03", "2026-12-11", sorted(raw), facts0["prints"])
assert len(dates) == 258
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
json.dump(base, open(os.path.join(OUT, "main_pgr_2226.json"), "w"), indent=0)
V = {}
# 1. a five-year P/E window
mod = variant_module(('    window = [d for d in days if d > minus_years(as_of, 10) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n',
                      '    window = [d for d in days if d > minus_years(as_of, 5) and (not h["pe_window_start"] or d >= h["pe_window_start"])]\n'))
V["a five-year P/E window"] = (facts0, engine0, mod)


def set_year(f, y, eps, after):
    """Year y's EPS in its Q4 print's full year and every vintage (published from `after`) that holds it."""
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == y:
            p["fy_actual"]["eps_normalized"] = eps
            if eps is None:
                p["fy_actual"]["excluded_note"] = "excluded (sensitivity)"
    for v in f["history_vintages"]:
        if v["published"] >= after and str(y) in v["eps_normalized"]:
            if eps is None:
                del v["eps_normalized"][str(y)]
                v["eps_excluded"] = {**v.get("eps_excluded", {}), str(y): "excluded (sensitivity)"}
            else:
                v["eps_normalized"][str(y)] = eps


# 2. FY2022 without the ARX goodwill impairment ($224.8M, not deductible for income tax purposes, over 587.1M diluted shares; no filing
#    publishes the year without it)
f = copy.deepcopy(facts0)
adj22 = round(1.18 + 224.8 / 587.1, 2)
set_year(f, 2022, adj22, "2023-01-01")
V[f"FY2022 without the goodwill impairment (${adj22})"] = (f, engine0, B)
# 3. FY2022 excluded as distorted (its net realized losses on securities read as one-offs, which the CB rule reads as recurring)
f = copy.deepcopy(facts0)
set_year(f, 2022, None, "2023-01-01")
V["FY2022 excluded (its realized losses as one-offs)"] = (f, engine0, B)
# 4. FY2025 without the Florida policyholder credit expense ($1,224M pre-tax, at the year's 20.49% tax rate, over 588.1M shares)
f = copy.deepcopy(facts0)
adj25 = round(19.23 + 1224 * (1 - 0.2049) / 588.1, 2)
set_year(f, 2025, adj25, "2026-01-01")
V[f"FY2025 without the policyholder credits (${adj25})"] = (f, engine0, B)
# 5. revenue as net premiums earned: the forward rate the quarter's premium growth, the history's revenue the premiums
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["revenue_usd_b"] = dict(v["npe_usd_b"])
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["revenue_usd_b"] = p["fy_actual"]["npe_usd_b"]
mod = variant_module(('    fwd = [latest["sales_pct"]] * 2\n', '    fwd = [latest["npe_pct"]] * 2\n'))
V["revenue as net premiums earned (BASE and the history)"] = (f, engine0, mod)
# 6. the dividend: no annual dividend for 2022 read from the November 2022 results (2022-12-14), which name only the quarterly declaration
f = copy.deepcopy(facts0)
for d in f["dividends"]:
    if d["published"] == "2023-02-27":     # (the source id set to the Q3 2022 print's, as the November 2022 results are no sheet source)
        d["published"] = "2022-12-14"
        d["source"] = next(p["source"] for p in f["prints"] if p["quarter"] == "Q3 2022")
V["no 2022 annual dividend from the November 2022 results"] = (f, engine0, B)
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
