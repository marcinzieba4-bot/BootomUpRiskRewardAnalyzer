#!/usr/bin/env python3
"""How far each MBG 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/mbg/sens_mbg_2022.py <scratch-out>          # every nth variant (independent parts)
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
dates = [d for d in weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"]) if not B.refused(d, facts0)]
assert len(dates) == 259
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
json.dump(base, open(os.path.join(OUT, "main_mbg_2022.json"), "w"), indent=0)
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


def at(y, x):
    return eps(lambda v: {k: x if k == y else e for k, e in v["eps_normalized"].items()})


V["2021 with the trucks' result and without the gain (12.89)"] = (at("2021", 12.89), engine0, B)
V["2021 without its listed items before tax (11.05)"] = (at("2021", 11.05), engine0, B)
V["2025 without its listed items before tax (7.85)"] = (at("2025", 7.85), engine0, B)
V["2025 without its listed items, full tax relief (7.10)"] = (at("2025", 7.10), engine0, B)
V["2013 without its special items before tax (3.69)"] = (at("2013", 3.69), engine0, B)
V["2020 without its listed items before tax (5.30)"] = (at("2020", 5.30), engine0, B)
V["2019 kept at its reported EPS (2.22)"] = (keep("2019", 2.22), engine0, B)
V["2019 without its listed items before tax (7.80)"] = (keep("2019", 7.80), engine0, B)
# the truck spin-off, like with like: earlier closes divided by the spin-off's factor, and the years to 2018 a fifth lower
LIKE = ('next((fx[b] for b in sorted(fx) if d <= b), fx[as_of])', 'fx[as_of]', '    check_price_basis(facts, px, as_of)\n', '')
V["earlier closes divided by the spin-off's factor"] = (facts0, engine0, variant_module(*LIKE))
V["earlier closes divided and EPS to 2018 a fifth lower"] = (eps(lambda v: {k: round(e * 0.809, 2) if k < "2020" else e for k, e in v["eps_normalized"].items()}), engine0, variant_module(*LIKE))
# the truck signal
W0 = "WEIGHTS = [0.20, 0.20, 0.15, 0.15, 0.15, 0.15]"
assert engine0.count(W0) == 1
V["the truck signal dropped, its weight spread over the others"] = (facts0, engine0.replace(W0, "WEIGHTS = [0.25, 0.0, 0.1875, 0.1875, 0.1875, 0.1875]"), B)
for lab, x in (("BEAR", "-24.0"), ("XBULL", "42.0")):
    V[f"the truck signal at its {lab} value"] = (facts0, engine0.replace('_f(LATEST["trucks_pct"])', x), B)
V["'at the prior-year level' read as 0% revenue growth (2023, 2024, to 2026-07-28)"] = (facts0, engine0, variant_module(
    '        g_now = latest["lc_pct"]\n', '        g_now = 0.0 if cur_fy in (2023, 2024) or (cur_fy == 2026 and as_of < "2026-07-29") else latest["lc_pct"]\n'))
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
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
