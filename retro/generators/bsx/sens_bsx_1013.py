#!/usr/bin/env python3
"""How far each BSX 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bsx/sens_bsx_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bsx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BSX"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_bsx with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_bsx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_bsx_1013.json"), "w"), indent=0)
V = {}
# 1. FY2011 excluded as distorted on its listed charges alone ($833M against $441M of net income; the AAPL FY2002 test read gross)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2011" in v["eps_normalized"]:
        v["eps_normalized"].pop("2011")
        v["eps_excluded"]["2011"] = "distorted (charges alone)"
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2011:
        p["fy_actual"].update(eps_normalized=None, excluded_note="distorted (charges alone)", normalization_note="FY11 excluded.")
V["FY2011 excluded on its charges alone"] = (f, engine0, B)
# 2. the ship-hold 8-Ks (2010-03-15, 2010-04-15) read as a withdrawal of the FY2010 guide: FY05's $1.82 stands from 2010-03-15
mod = variant_module("    loss_guide = bool(ge) and sum(ge[\"eps_guide\"]) / 2 <= 0\n",
                     "    ge = None if (ge and ge[\"source\"] == \"BX36\" and as_of >= \"2010-03-15\") else ge\n"
                     "    loss_guide = bool(ge) and sum(ge[\"eps_guide\"]) / 2 <= 0\n")
V["the 2010 ship-hold words as a withdrawal"] = (facts0, engine0, mod)
# 3. the company's adjusted EPS throughout (amortization read as a one-off): every excluded year at its adjusted figure and the
#    adjusted guides as current-year EPS (2006 $1.12, 2007 $0.77, 2008 $0.81, 2009 $0.78, 2010 $0.69, 2011 $0.67, 2012 $0.66)
f = copy.deepcopy(facts0)
adj = {"2006": 1.12, "2007": 0.77, "2008": 0.81, "2009": 0.78, "2010": 0.69, "2011": 0.67, "2012": 0.66}
for v in f["history_vintages"]:
    for y in list(v["eps_excluded"]) + [k for k in v["eps_normalized"] if k in adj]:
        v["eps_normalized"][y] = adj[y]
    v["eps_excluded"] = {}
for p in f["prints"]:
    a = p.get("fy_actual")
    if a:
        a.update(eps_normalized=adj[str(a["fy"])], eps_basis="adjusted")
for g in f["guides"]:
    g["eps_guide"] = list(g["eps_adj"])
V["adjusted EPS throughout (amortization as a one-off)"] = (f, engine0, B)
# 4. the 10-Q restatements unused (the Q1 2011, Q2 2012 and Q3 2012 prints as released)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["published"] >= "2010-01-01":
        p.pop("restated", None)
V["the 10-Q restatements unused"] = (f, engine0, B)
# 5. a five-year P/E window
mod = variant_module("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")
V["a five-year P/E window"] = (facts0, engine0, mod)
# 6. BASE on the latest quarter's constant-currency growth (no next-quarter guide)
mod = variant_module('    qg = latest["q_guide"]\n', '    qg = {**latest["q_guide"], "lc_range": [latest["lc_pct"]] * 2, "lc_quote": "CONTROL"}\n')
V["BASE on the latest quarter's constant-currency growth"] = (facts0, engine0, mod)
# 7. no net buyback term
e = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))",
                    "BUYBACK           = 0.0")
assert e != engine0
V["no net buyback term"] = (facts0, e, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-29.0", "-17.0", "-31.0", "-1190.0", "-11470.0")), ("XBULL", ("82.0", "37.0", "62.0", "470.0", "3210.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 10. no ten-year cut at the Q4 2012 print (2002 kept to the FY2012 10-K)
mod = variant_module('            if a["fy"] >= 2012 and min(', '            if False and min(')
V["no ten-year cut at a Q4 print"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
