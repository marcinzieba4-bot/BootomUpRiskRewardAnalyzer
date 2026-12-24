#!/usr/bin/env python3
"""How far each TDG 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    for i in 1 2 3 4; do python3 retro/generators/tdg/sens_tdg_2022.py SCRATCH/$i $i/4 & done; wait      # four parallel parts
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tdg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TDG"), load_series("^GSPC")
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_tdg with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_tdg_variant")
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
K, N = map(int, sys.argv[2].split("/")) if len(sys.argv) > 2 else (1, 1)
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
if K == 1:
    print("main:", cnt, tiers)
V = {}
vs = lambda f: f["history_vintages"]


def with_years(f, eps):
    """FY2013 and FY2014 back in the history at the given EPS, where a vintage or a Q4 print excludes them."""
    for v in vs(f):
        for y, e in eps.items():
            if y in v["eps_excluded"]:
                v["eps_excluded"] = {k: t for k, t in v["eps_excluded"].items() if k != y}
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], y: e}.items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["eps_normalized"] is None and str(a["fy"]) in eps:
            a["eps_normalized"] = eps[str(a["fy"])]
    return f


def each_guide(fn):
    f = copy.deepcopy(facts0)
    for i, g in enumerate(f["guides"]):
        fn(f, i, g)
    return f


def unvoid(g, eps):
    g["eps_guide"] = eps
    g.pop("eps_void", None), g.pop("eps_as_published", None)


late = lambda g: g["published"] >= "2022-01-01"


def set_year(f, y, e):
    """One year's EPS changed wherever a vintage or a Q4 print carries it."""
    for v in vs(f):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
    for p in f["prints"]:
        if p.get("fy_actual") and str(p["fy"]) == y:
            p["fy_actual"]["eps_normalized"] = e
    return f


f = copy.deepcopy(facts0)
for v in vs(f):
    for y in ("2020", "2021"):
        if y in v["eps_normalized"]:
            v["eps_normalized"] = {k: e for k, e in v["eps_normalized"].items() if k != y}
            v["eps_excluded"] = {**v["eps_excluded"], y: "left out in this variant"}
V["the pandemic years FY2020 and FY2021 out of the history and the window (no rule does this)"] = (
    f, engine0, variant_module('assert set(v.get("eps_excluded", {})) <=', 'assert True or set(v.get("eps_excluded", {})) <='))
f = copy.deepcopy(facts0)
for v in vs(f):
    if int(v["fy_label"][2:]) in range(15, 27):
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: e for y, e in v[k].items() if int(y) >= 2015}
        v["eps_excluded"], v["pe_window_start"] = {}, "2014-10-01"
V["FY2013 and FY2014 taking the years before them (history and window from FY2015)"] = (f, engine0, B)
V["FY2013 and FY2014 kept at GAAP, $2.39 and $3.16"] = (with_years(copy.deepcopy(facts0), {"2013": 2.39, "2014": 3.16}), engine0, B)
V["FY2018 at GAAP $16.28, the one-time tax benefit in"] = (set_year(copy.deepcopy(facts0), "2018", 16.28), engine0, B)
ADJ = {"2007": 2.10, "2008": 2.79, "2009": 3.29, "2010": 3.35, "2011": 4.48, "2012": 6.67, "2013": 6.90, "2014": 7.76, "2015": 9.01, "2016": 11.49, "2017": 12.38, "2018": 17.83, "2019": 18.27, "2020": 14.47,
       "2021": 12.13, "2022": 17.14, "2023": 25.84, "2024": 33.99, "2025": 37.33, "2026": 41.35}
f = with_years(copy.deepcopy(facts0), {"2013": 6.90, "2014": 7.76})
for v in vs(f):
    v["eps_normalized"] = {y: ADJ[y] for y in v["eps_normalized"]}
for p in f["prints"]:
    if p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = ADJ[str(p["fy"])]
for g in f["guides"]:
    unvoid(g, g["adj_eps_guide"])
V["the company's adjusted EPS throughout, FY2013 and FY2014 in"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for t in facts0["one_off_tests"]:          # the listed dividend equivalents and refinancing costs added back
    if t["fy"] >= 2022:
        set_year(f, str(t["fy"]), round(t["eps"] + sum(t["items"].values()), 2))
V["FY2022 to FY2026 without the listed items ($14.86, $23.44, $30.40, $35.80, $36.91; derived)"] = (f, engine0, B)
V["no EPS guide used: the last full year's EPS"] = (each_guide(lambda f, i, g: unvoid(g, None) if late(g) else None), engine0, B)
V["BASE on the latest quarter's net sales growth, not the fiscal-year guide"] = (each_guide(lambda f, i, g: g.update(rev_guide_usd_b=None) if late(g) else None), engine0, B)
V["BASE on the latest quarter's organic growth throughout"] = (each_guide(lambda f, i, g: g.update(rev_guide_usd_b=None) if late(g) else None), engine0, variant_module('fwd = [latest["sales_pct"]] * 2', 'fwd = [latest["organic_pct"] or 0] * 2'))
V["the published margin guide not used: no margin step, the signal on the quarter's change"] = (each_guide(lambda f, i, g: (g.pop("margin_guide", None), g.pop("margin_quote", None))), engine0, B)
MCTR = "MARGIN_CONTRIB    = (FY_MARGIN_BASE - PREV_FY_MARGIN) / FY_MARGIN_BASE if MARGIN_GUIDED else 0.0"
assert MCTR in engine0
V["the margin guide in the signal only, no margin step in BASE"] = (facts0, engine0.replace(MCTR, "MARGIN_CONTRIB    = 0.0"), B)
BB = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert BB in engine0
V["no net share change in BASE"] = (facts0, engine0.replace(BB, "BUYBACK           = 0.0"), B)
V["the special dividends added back to closes from their ex-dates"] = (facts0, engine0, variant_module(
    "    px = raw  ", '    px = {d: tuple(v + sum(a for e, a in (("2009-10-14", 7.65), ("2012-10-23", 12.85), ("2013-07-11", 22.0), ("2014-06-12", 25.0), ("2016-10-20", 24.0), '
    '("2017-08-31", 22.0), ("2019-08-15", 30.0), ("2019-12-27", 32.5), ("2022-08-18", 18.5), ("2023-11-17", 35.0), ("2024-10-04", 75.0), ("2025-09-02", 90.0)) if d >= e) for v in x) for d, x in raw.items()}  '))
f = copy.deepcopy(facts0)
for v in vs(f):
    v["pe_window_start"] = "2021-10-01"
V["a P/E window from FY2022 (October 2021) only"] = (f, engine0, B)
for shift in (-0.03, 0.03):
    V[f"BASE growth {shift * 100:+.0f} points"] = (facts0, engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', f'"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK + ({shift}),'), B)
for lab, vals in (("BEAR", ("-15.0", "-720.0", "-16.0", "-760.0", "2240.0")), ("XBULL", ("14.0", "380.0", "36.0", "490.0", "-380.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('(THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["organic_pct"])', '_f(LATEST["ebitda_bp"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])', '_f(LATEST["int_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in list(V.items())[K - 1::N]:
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
