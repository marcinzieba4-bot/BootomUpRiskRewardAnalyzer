#!/usr/bin/env python3
"""How far each MBG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/mbg/sens_mbg_2018.py <scratch-out>          # every nth variant (independent parts)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mbg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("MBG.DE"), load_series("^GSPC")
dates = [d for d in weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"]) if not B.refused(d, facts0)]
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_mbg with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_mbg_variant")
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_mbg_2018.json"), "w"), indent=0)
V = {}


def eps(fn):
    """The fact sheet with fn(vintage) as the EPS history of each vintage."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"] = fn(v)
    return f


def keep(y, x):
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if y in v["excluded_years"]:
            v["excluded_years"].pop(y)
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: x}.items()))
    return f


def drop(f, y):
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            v["eps_normalized"].pop(y)
            v["excluded_years"][y] = {"note": "left out", "source": "MB6"}
    return f


V["2008 kept at its reported EPS from continuing operations (1.71)"] = (keep("2008", 1.71), engine0, B)
V["2019 kept at its reported EPS (2.22)"] = (keep("2019", 2.22), engine0, B)
V["2019 without its listed items before tax (7.80)"] = (keep("2019", 7.80), engine0, B)
V["2019 without its listed items, full tax relief (6.13)"] = (keep("2019", 6.13), engine0, B)
V["2017 without the U.S. tax effect (0.93 less)"] = (eps(lambda v: {y: round(x - 0.93, 2) if y == "2017" else x for y, x in v["eps_normalized"].items()}), engine0, B)
V["2017 as first published (9.84) throughout"] = (eps(lambda v: {y: 9.84 if y == "2017" else x for y, x in v["eps_normalized"].items()}), engine0, B)
V["2013 without its special items before tax (3.69)"] = (eps(lambda v: {y: 3.69 if y == "2013" else x for y, x in v["eps_normalized"].items()}), engine0, B)
V["2020 without its listed items before tax (5.30)"] = (eps(lambda v: {y: 5.30 if y == "2020" else x for y, x in v["eps_normalized"].items()}), engine0, B)
# the truck spin-off: the dates from its first day on another EPS basis, and the Q3 2021 print on the operations that stay
V["EPS a fifth lower from the spin-off's first day (2.74)"] = (facts0, engine0, variant_module('    eps_now = eps_hist[last_fy]\n', '    eps_now = round(eps_hist[last_fy] * (0.809 if spun else 1), 2)\n'))
V["the truck business's value added back to the price from its first day"] = (facts0, engine0, variant_module(
    'next((fx[b] for b in sorted(fx) if d <= b), fx[as_of])', 'max(next((fx[b] for b in sorted(fx) if d <= b), fx[as_of]), 1.202288)'))
V["earlier closes divided by the spin-off's factor from its first day"] = (facts0, engine0, variant_module(
    'next((fx[b] for b in sorted(fx) if d <= b), fx[as_of])', 'fx[as_of]', '    check_price_basis(facts, px, as_of)\n', ''))
f = copy.deepcopy(facts0)
p = f["prints"][-1]
r = p["raw"]
r["revenue_m"], r["ebit_m"] = [40083.0 - 8436, 40281.0 - 8661], [3579.0 - 680, 3070.0 - 559]          # as the Q3 2021 fact sheet splits them
m, m0 = (e / x * 100 for e, x in zip(r["ebit_m"], r["revenue_m"]))
p.update(revenue_b=round(r["revenue_m"][0] / 1000, 3), revenue_pct=round((r["revenue_m"][0] / r["revenue_m"][1] - 1) * 100, 1), ebit_margin=round(m, 2), ebit_margin_bp=round((m - m0) * 100, 1))
p["lc_pct"] = p["revenue_pct"]
V["the Q3 2021 print on continuing operations only"] = (f, engine0, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
V["BASE on reported revenue growth"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["revenue_pct"]\n'))
V["BASE revenue growth of 0% on every date"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = 0.0\n'))
V["BASE revenue growth 5 points lower"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["lc_pct"] - 5\n'))
V["the EV factor pair left out"] = (facts0, engine0, variant_module('factors = [(f"Electrified vehicles', 'factors = [] and [(f"Electrified vehicles'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if "preliminary" not in g and "notice" not in g]
V["the preliminary quarterly figures and ad hoc releases left out"] = (f, engine0, B)
T0 = B.ENGINE_THRESHOLDS
for lab, i in (("BEAR", 0), ("XBULL", 3)):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, k in (('_f(LATEST["cars_pct"])', "cars"), ('_f(LATEST["trucks_pct"])', "trucks"), ('float(LATEST["revenue_pct"])', "revenue"),
                   ('float(LATEST["cars_ros_bp"])', "cars_ros"),
                   ('round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebit_margin_bp"])', "ebit_margin")):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, f"{float(T0[k][i])}")
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
