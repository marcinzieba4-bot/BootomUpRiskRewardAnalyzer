#!/usr/bin/env python3
"""How far each AMD 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amd/sens_amd_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types  # noqa: E401
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amd as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AMD"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_amd with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_amd_variant")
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
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_amd_1417.json"), "w"), indent=0)
V = {}
P = {p["quarter"]: i for i, p in enumerate(facts0["prints"])}
# 1. FY2014 kept at the company's non-GAAP $0.06 (the Q4 2014 release; it also removes $14M of recurring amortization of acquired
#    intangibles, $0.02 a share), from the Q4 2014 print and in every later vintage
f = copy.deepcopy(facts0)
f["prints"][P["Q4 2014"]]["fy_actual"]["eps_normalized"] = 0.06
for v in f["history_vintages"]:
    if v["published"] >= "2015-02-20":
        v["eps_normalized"]["2014"] = 0.06
        v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
        v["eps_excluded"].pop("2014")
V["FY2014 kept at the company's non-GAAP $0.06"] = (f, engine0, B)
# 2. no ten-year cut: FY2004-FY2005 stay in the history (EPS, revenue, shares) after the FY2014 and FY2015 10-Ks and the Q4 prints
f = copy.deepcopy(facts0)
v13 = next(v for v in f["history_vintages"] if v["published"] == "2014-02-19")
for v in f["history_vintages"]:
    if v["published"] > "2014-02-19":
        for d in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[d] = dict(sorted({**{k: x for k, x in v13[d].items() if k in ("2004", "2005")}, **v[d]}.items()))
mod2 = variant_module("            if old:     # (AMD 2014-2017)", "            if False:     # (AMD 2014-2017)")
V["no ten-year cut (FY2004-FY2005 stay in the history)"] = (f, engine0, mod2)
# 3. the literal PFE 2003 reading (the 2010-2013 batch's largest call): the gap years take FY2004-FY2005 with them, so the history
#    is FY2011 alone and the window starts after FY2010 ended (2010-12-26)
mod3 = variant_module(
    '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this',
    '    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}   # reported history only: the rules use this\n'
    '    if 2011 in eps_hist:\n'
    '        eps_hist = {y: v for y, v in eps_hist.items() if y >= 2011}\n'
    '        h["pe_window_start"] = "2010-12-26"')
V["FY2004-FY2005 taken out with the gap years (window from 2010-12-26)"] = (facts0, engine0, mod3)
# 4. no numeric guide (the latest quarter's revenue growth on every date)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2014-01-01"]
V["no numeric guide in 2014-2017"] = (f, engine0, B)
# 5. the 8-K of 2015-07-06 not read as a guide
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] != "2015-07-07"]
V["the 2015-07-06 estimate not a guide"] = (f, engine0, B)
# 6. a five-year P/E window
mod6 = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and',
                      '    window = [d for d in days if d > minus_years(as_of, 5) and')
V["a five-year P/E window"] = (facts0, engine0, mod6)
# 7./8. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-76.0", "-2830.0", "89.0", "220.0", "-8630.0")), ("XBULL", ("63.0", "1460.0", "-57.0", "-72.0", "3880.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    try:
        r = classify_all(f, e, "v", m)
    except (AssertionError, SystemExit) as x:
        print(f"{name}: cannot build ({x})", flush=True)
        continue
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
