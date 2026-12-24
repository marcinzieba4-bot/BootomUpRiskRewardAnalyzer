#!/usr/bin/env python3
"""How far each SU 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=k/n python3 retro/generators/su/sens_su_2022.py <scratch-out>       # every nth variant; the parts can run side by side
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_su as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SU.PA"), load_series("^GSPC")
chart = T.chart("SU.PA")
T.chart = lambda *a, **k: chart                    # read once: no variant changes a price
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]


def variant_module(*pairs):
    """A copy of build_su with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_su_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
            buf.seek(0), buf.truncate(0)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def diff(a, b):
    mv = {}
    ch = [d for d in dates if a[d][0] != b[d][0]]
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else ""


V = {}
F0 = lambda: copy.deepcopy(facts0)


def add(name, facts=None, engine=None, mod=B):
    V[name] = (facts or facts0, engine or engine0, mod)


def eng(old, new):
    assert engine0.count(old) == 1, old
    return engine0.replace(old, new)


def years(fn):
    """change every vintage's and every results print's EPS history with fn(year, value, published)"""
    f = F0()
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: fn(y, x, v["published"]) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = fn(str(p["fy_actual"]["fy"]), p["fy_actual"]["eps_normalized"], p["published"])
    return f


def strip(*keys, years_=None):
    f = F0()
    for g in f["guides"]:
        if years_ is None or g["fy"] in years_:
            for k in keys:
                g.pop(k, None)
    return f


REP = {"2014": 3.37, "2015": 2.46, "2016": 3.09, "2017": 3.81, "2018": 4.16, "2019": 4.33, "2020": 3.81, "2021": 5.67, "2022": 6.15, "2023": 7.07, "2024": 7.53, "2025": 7.33}
add("2014 to 2025 as reported (diluted)", years(lambda y, x, p: REP.get(y, x)))
f = F0()
HALF = {"H1 2021": [2.80, 1.40], "H1 2022": [2.73, 2.80], "H1 2023": [3.61, 2.73], "H1 2024": [3.36, 3.61], "H1 2025": [3.41, 3.36], "H1 2026": [4.42, 3.41]}
for p in f["prints"]:
    if p["period"] in HALF:
        e = HALF[p["period"]]
        p["raw"]["results"]["eps"] = e
        p.update(eps=e[0], eps_prior=e[1], eps_pct=round((e[0] / e[1] - 1) * 100, 1))
add("half-year EPS as reported", f)
add("BEAR from the worst year other than 2020", None, eng('min([0.0] + EPS_YOY)', 'min([0.0] + [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM and y != 2020])'))
add("the 2020-2022 rebound left out of XBULL", None, eng("for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and y - 2 != 2020]"))
for n in (3, 5):
    add(f"a {n}-year P/E window", None, None, variant_module("d > minus_years(as_of, 10)", f"d > minus_years(as_of, {n})"))
add("no guided margin step in BASE (the signal keeps it)", None, eng("MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0", "MARGIN_CONTRIB    = 0.0"))
add("the margin objectives as words", strip("margin_pct"))
add("the sales objectives ignored (latest quarter's organic growth)", strip("org_pct"))
f = F0()
IMPL = {"2022-02-17": [17.6, 17.9], "2022-04-27": [17.6, 17.9], "2022-07-28": [17.7, 18.0], "2022-10-27": [17.7, 18.0], "2023-02-16": [17.4, 17.7], "2023-04-27": [17.6, 17.9], "2023-07-27": [17.7, 18.0],
        "2023-10-26": [17.7, 18.0], "2024-02-15": [18.0, 18.2], "2024-04-25": [18.0, 18.2], "2024-07-31": [18.1, 18.3], "2024-10-30": [18.1, 18.3], "2025-02-20": [19.2, 19.5], "2025-04-28": [18.7, 19.0],
        "2025-07-31": [18.7, 19.0], "2025-10-30": [18.7, 19.0], "2026-02-26": [19.1, 19.4], "2026-04-30": [19.1, 19.4], "2026-07-30": [19.4, 19.7], "2026-10-16": [19.7, 19.9]}
for g in f["guides"]:
    if g["published"] in IMPL:
        g["margin_pct"] = IMPL[g["published"]]
add("margins after scope and currency, as the company implies them", f)
f = F0()
for d0, d1 in (("2026-04-30", "2026-05-04"), ("2026-10-16", "2026-10-19")):
    for x in f["prints"] + f["guides"]:
        if x["published"] == d0:
            x["published"] = d1
add("the releases of 30 April and 16 October 2026 from the next trading day", f)
add("the standing EPS spread over the 25 million shares of October 2026", None, None, variant_module(
    "    eps_now = eps_hist[last_fy]                    #", "    eps_now = eps_hist[last_fy] / (1 + 25 / 562.186 if as_of > '2026-10-20' else 1)      #"))
add("no net share change in BASE", None, eng("FWD_MID + MARGIN_CONTRIB + BUYBACK,", "FWD_MID + MARGIN_CONTRIB,"))
i0, i1 = engine0.index('    ("EPS growth (basic)"'), engine0.index('    ("Operating cash flow growth"')
add("EPS growth unscored (BASE)", None, engine0[:i0] + engine0[i0:i1].replace('float(LATEST["eps_pct"])', "None") + engine0[i1:])
for lab, vals in (("BEAR", ("-25.0", "-480.0", "-18.0", "-112.0", "-17.0")), ("XBULL", ("18.0", "140.0", "11.0", "32.0", "34.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = engine0[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebita_margin_bp"])',
                         '_f(LATEST["org_pct"])', 'float(LATEST["eps_pct"])', 'float(LATEST["cf_pct"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    add(f"every data signal at its {lab} value", None, engine0[:i0] + blk + engine0[i1:])
base = classify_all(facts0, engine0, f"main{PART[0]}")
if not PART[0]:
    cnt, tiers = {}, {}
    for d in dates:
        cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
        tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
    print("main:", cnt, tiers)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    c, t, mv, span = diff(base, classify_all(f, e, f"v{PART[0]}", m))
    print(f"{name}: {c} classes, {t} tiers {mv} {span}", flush=True)
