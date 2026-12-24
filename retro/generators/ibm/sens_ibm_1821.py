#!/usr/bin/env python3
"""How far each IBM 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ibm/sens_ibm_1821.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ibm as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("IBM"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_ibm with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_ibm_variant")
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
json.dump(base, open(os.path.join(OUT, "main_ibm.json"), "w"), indent=0)
V = {}


def set_year(f, y, e):
    """Year y's EPS at e wherever the sheet holds it (every vintage and the Q4 print's full year)."""
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = v["eps_gaap"][y] = e
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"]["eps"] = e


# 1. FY2017 at $11.98, without the U.S. tax reform charge's $5.84 a share (no filing prints that figure; kept at GAAP $6.14)
f = copy.deepcopy(facts0)
set_year(f, "2017", 11.98)
V["FY2017 at $11.98 without the tax reform charge"] = (f, engine0, B)
# 2. FY2020 at $7.97, without the structural actions' $1.84 a share (kept at GAAP $6.13)
f = copy.deepcopy(facts0)
set_year(f, "2020", 7.97)
V["FY2020 at $7.97 without the structural actions"] = (f, engine0, B)
# 3. Global Services not read again from Q1 2019 (n/r, as 2016-2018)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["fy"] >= 2019:
        p["raw"].update(gs_m=None, gs_prior_m=None)
        p["gs_pct"] = None
mod = variant_module('    assert (r["gs_m"] is None) == (2016 <= p["fy"] and (p["fy"], p["q"]) < GS_RETURNS), (p["quarter"], "Global Services n/r 2016-2018")\n',
                     '\n')
V["Global Services n/r from Q1 2019 too"] = (f, engine0, mod)
# 4. BASE on the latest quarter's revenue growth as reported instead of adjusting for currency (and the divested businesses)
mod = variant_module('    fwd = [latest["sales_cc_pct"]] * 2\n', '    fwd = [latest["sales_pct"]] * 2\n')
V["BASE on revenue growth as reported"] = (facts0, engine0, mod)
# 5. the 'at least' bounds read as point guides (withdrawals void them)
f = copy.deepcopy(facts0)
wd = {w["fy"]: w["published"] for w in f["bound_withdrawals"]}
pts = [{"fy": g["fy"], "published": g["published"], "source": g["source"], "doc": g["doc"], "kind": "range",
        "eps_guide": [g["bound"], g["bound"]], "quote": g["quote"]} for g in f["bound_guides"] if g["fy"] >= 2018]
f["eps_guides"] = sorted(f["eps_guides"] + pts, key=lambda g: g["published"])
f["bound_guides"] = [g for g in f["bound_guides"] if g["fy"] < 2018]
mod = variant_module('    if egs:\n        eg = egs[-1]\n',
                     '    egs = [g for g in egs if not (g["fy"] in WD and g["published"] < WD[g["fy"]] <= as_of)]\n    if egs:\n        eg = egs[-1]\n')
mod.WD = wd
V["the bounds read as point guides"] = (f, engine0, mod)
# 6. the Kyndryl factor kept as Yahoo books it (a split: the days before 2021-11-04 scaled down)
mod = variant_module('        px = {d: (tuple(v * yahoo[x["effective"]] for v in hlc) if d < x["effective"] else hlc) for d, hlc in px.items()}\n',
                     '        pass\n')
V["the Kyndryl distribution read as a split"] = (facts0, engine0, mod)
# 7. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 8./9. every data signal at its BEAR or XBULL value (the n/r ones too)
for lab, vals in (("BEAR", ("-3.0", "-9.0", "-13.0", "-260.0", "-950.0")), ("XBULL", ("17.0", "9.0", "10.0", "310.0", "290.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["gs_pct"])', '_f(LATEST["sw_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
