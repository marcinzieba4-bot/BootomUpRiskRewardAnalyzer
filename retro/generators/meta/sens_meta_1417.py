#!/usr/bin/env python3
"""How far each META judgement call moves the classes in 2014-2017: rebuild the 209 dates (2014-01-03 to 2017-12-29) with one encoding
changed (in memory, into a scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/meta/sens_meta_1417.py <scratch-out>
"""
import contextlib, copy, io, json, math, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_meta as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("META"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-29", sorted(raw), facts0["prints"])
assert len(dates) == 209, len(dates)
tax = T.load_taxonomy()


def variant_module(pairs):
    """A copy of build_meta with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_meta_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def engine_variant(pairs):
    e = engine0
    for old, new in pairs:
        assert e.count(old) == 1, old
        e = e.replace(old, new)
    return e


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
    shutil.rmtree(out, ignore_errors=True)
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
json.dump(base, open(os.path.join(OUT, "main_meta_1417.json"), "w"), indent=0)
V = {}
# 1. FY2012 kept at GAAP $0.01 (not excluded): from the Q4 2012 print the current-FY EPS is FY12's $0.01 and FY2012's days stay in
#    the window
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
for v in f["history_vintages"]:
    if "2012" in v.get("eps_excluded", {}):
        v["eps_excluded"] = {}
        v["eps_normalized"]["2012"] = 0.01
V["FY2012 kept at GAAP $0.01"] = (f, engine0, B)
# 2. FY2012 at the company's non-GAAP $0.53 (it also removes the recurring share-based compensation of the later RSUs)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = 0.53
for v in f["history_vintages"]:
    if "2012" in v.get("eps_excluded", {}):
        v["eps_excluded"] = {}
        v["eps_normalized"]["2012"] = 0.53
V["FY2012 at the non-GAAP $0.53"] = (f, engine0, B)
# 3. the S-1/A's pre-IPO years (FY2009-FY2011) left out of the EPS history: BULL, XBULL and BEAR from FY2013 on only
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] not in ("FY11", "FY12"):
        for y in ("2009", "2010", "2011"):
            v["eps_normalized"].pop(y)
V["pre-IPO years out of the EPS history"] = (f, engine0, B)
# 3b. a five-year P/E window instead of ten (binds only from 2017-05-18, five years after the listing)
V["five-year P/E window"] = (facts0, engine0, variant_module([(
    "window = [d for d in days if d > minus_years(as_of, 10) and d >= h[\"pe_window_start\"]]",
    "window = [d for d in days if d > minus_years(as_of, 5) and d >= h[\"pe_window_start\"]]")]))
# 4. BASE without the net share issuance (the preferred conversion and the RSU settlement read as no dilution)
V["no net issuance in BASE"] = (facts0, engine_variant([(
    "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
    "BUYBACK           = 0.0")]), B)
# 5-6. every signal at its BEAR value, and at its XBULL value (the theme slot stays at BASE)
for name, idx in (("signals at BEAR", 2), ("signals at XBULL", 5)):
    V[name] = (facts0, engine_variant([(
        "WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]",
        "WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]\nSIGNALS = [s[:6] + (s[%d],) + s[7:] for s in SIGNALS[:5]] + SIGNALS[5:]" % idx)]), B)
# 7. rule T without the start-up year (the 2007-2008 change): thresholds from 2009-2011 for the four statement signals
rt = facts0["rule_t"]
new_th = {}
for k in ("revenue", "gross_margin", "opex_gap", "op_margin"):
    unit, lower = B.RULE_T_KEYS[k]
    v = sorted(x for y, x in rt[k]["values"].items() if y != "2008")
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    new_th[k] = (r(worst + (worst - med)), r(worst), r(med), r(best))
f = copy.deepcopy(facts0)
for k, t in new_th.items():
    f["rule_t"][k]["values"].pop("2008")
    f["rule_t"][k]["raw"].pop("2008")
    f["rule_t"][k]["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), t))
old = {k: B.ENGINE_THRESHOLDS[k] for k in new_th}
names = {"revenue": '("Revenue growth", "% YoY", ', "gross_margin": '("Gross margin change", "bp YoY", ',
         "opex_gap": '("Opex growth less revenue", "pp", ', "op_margin": '(MARGIN_SIGNAL_NAME, "bp YoY", '}
pairs = [(names[k] + ", ".join(f"{float(x)}" for x in old[k]), names[k] + ", ".join(f"{float(x)}" for x in new_th[k])) for k in new_th]
mod = variant_module([("ENGINE_THRESHOLDS = {", "ENGINE_THRESHOLDS = {**{" ), (
    '"op_margin": (-4620, -500, 3630, 6080)}\n',
    '"op_margin": (-4620, -500, 3630, 6080)}, **' + repr(new_th) + "}\n")])
V["rule T without the 2007-2008 change"] = (f, engine_variant(pairs), mod)
print("rule T 2009-2011:", new_th, flush=True)
res = {}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v", mod)
    n, nt, mv, span = diff(base, r)
    res[name] = {"classes": n, "tiers": nt, "moves": mv, "span": span}
    print(f"{name}: {n} classes, {nt} tiers, {mv}, {span}", flush=True)
json.dump(res, open(os.path.join(OUT, "sens_meta_1417.json"), "w"), indent=1)
