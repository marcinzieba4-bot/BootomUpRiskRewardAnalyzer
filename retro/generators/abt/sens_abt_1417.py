#!/usr/bin/env python3
"""How far each ABT 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/abt/sens_abt_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_abt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ABT"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_abt with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_abt_variant")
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
json.dump(base, open(os.path.join(OUT, "main_abt_1417.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2014-01-01"
# 1. 2012 kept on the restated basis (not read as distorted): the history from the earliest year each 10-K restates (Item 6's EPS)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        v["eps_normalized"] = {y: e for y, e in v["eps_gaap"].items() if int(y) >= min(int(k) for k in v["eps_gaap"]) and
                               y not in v.get("eps_excluded", {})}
        v["eps_normalized"] = {y: e for y, e in v["eps_normalized"].items() if int(y) >= int(max(v["eps_gaap"])) - 4}
        for y in v["eps_normalized"]:
            v["revenue_usd_b"].setdefault(y, v["revenue_usd_b"][min(v["revenue_usd_b"])])
            v["diluted_shares_m"].setdefault(y, v["diluted_shares_m"][min(v["diluted_shares_m"])])
        v["revenue_usd_b"] = dict(sorted(v["revenue_usd_b"].items())); v["diluted_shares_m"] = dict(sorted(v["diluted_shares_m"].items()))
        v["pe_window_start"] = f"{min(v['eps_normalized'])}-01-01"
        v.pop("eps_first_excluded", None)
for p in f["prints"]:
    for ry, rv in (p.get("fy_actual") or {}).get("restates", {}).items():
        rv.pop("excluded", None)
V["2012 kept on the restated basis (history from each 10-K's first restated year)"] = (f, engine0, B)
# 2. 2016 kept at GAAP $0.71
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if "2016" in v.get("eps_excluded", {}):
        v["eps_normalized"]["2016"] = v["eps_gaap"]["2016"]; v.pop("eps_excluded")
for p in f["prints"]:
    if p.get("fy_actual", {}).get("excluded"):
        p["fy_actual"].pop("excluded")
V["2016 kept at GAAP"] = (f, engine0, B)
# 3. the adjusted basis (the company's EPS excluding specified items, from each Q4 release, and the adjusted ranges)
ADJ13, ADJR = {"2013": 2.01}, {"2013": 1.64, "2014": 1.98, "2015": 2.15, "2016": 2.20}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if NEW(v):
        m = ADJ13 if v["fy_label"] == "FY13" else ADJR
        v["eps_normalized"] = {y: m[y] for y in v["revenue_usd_b"]}
        v.pop("eps_excluded", None)
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and NEW(p):
        a["eps_normalized"] = (ADJ13 if a["fy"] == 2013 else ADJR)[str(a["fy"])]
        a.pop("excluded", None)
        for ry, rv in a.get("restates", {}).items():
            if "excluded" not in rv:
                rv["eps_normalized"] = ADJR[ry]
for g in f["guides"]:
    if NEW(g):
        g["eps_guide"] = list(g["eps_adj"])
V["the adjusted basis (history and guides)"] = (f, engine0, B)
# 4. the adjusted ranges alone as current-year EPS (history GAAP)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if NEW(g):
        g["eps_guide"] = list(g["eps_adj"])
V["adjusted guides as current-year EPS (history GAAP)"] = (f, engine0, B)
# 5. the Q3 2014 total-company range unused (the Q2 2014 range stands)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["doc"] != "Q3 2014 release"]
V["the Q3 2014 total-company range unused"] = (f, engine0, B)
# 6. 2017 BASE on comparable operational growth (pro forma, St. Jude Medical in the year-ago quarter)
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["raw"].get("comparable_op_pct", latest["lc_pct"])\n')
V["2017 BASE on comparable operational growth"] = (facts0, engine0, mod)
# 7. BASE on reported sales growth (exchange in) throughout
mod = variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n')
V["BASE on reported sales growth"] = (facts0, engine0, mod)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10)', '    window = [d for d in days if d > minus_years(as_of, 5)')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-20.0", "-6.0", "-7.0", "-460.0", "-3260.0")), ("XBULL", ("17.0", "21.0", "18.0", "400.0", "920.0"))):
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
