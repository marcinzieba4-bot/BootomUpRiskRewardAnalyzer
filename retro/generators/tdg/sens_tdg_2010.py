#!/usr/bin/env python3
"""How far each TDG 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    for i in 1 2 3 4; do python3 retro/generators/tdg/sens_tdg_2010.py SCRATCH/$i $i/4 & done; wait      # four parallel parts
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
new = lambda x: x["published"] >= "2010-01-01"


def each_year(fn):
    """fn(year, eps, vintage or None) -> eps for every year of every vintage and Q4 print."""
    f = copy.deepcopy(facts0)
    for v in vs(f):
        v["eps_normalized"] = {y: fn(int(y), e) for y, e in v["eps_normalized"].items()}
    for p in f["prints"]:
        if p.get("fy_actual") and p["fy_actual"]["eps_normalized"] is not None:
            p["fy_actual"]["eps_normalized"] = fn(p["fy"], p["fy_actual"]["eps_normalized"])
    return f


def keep_2013(f, eps):
    for v in vs(f):
        if "2013" in v["eps_excluded"]:
            v["eps_excluded"], v["eps_normalized"] = {}, {**v["eps_normalized"], "2013": eps}
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY13":
            p["fy_actual"]["eps_normalized"] = eps
    return f


# the FY2013 guide of August 2013: as published, or the range of May 2013 standing
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("eps_void"):
        g["eps_guide"] = g.pop("eps_as_published")
        g.pop("eps_void")
V["the Q3 FY13 release's $2.28-2.40 used as published"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for i, g in enumerate(f["guides"]):
    if g.get("eps_void"):
        g["eps_guide"] = f["guides"][i - 1]["eps_guide"]
        g.pop("eps_void"), g.pop("eps_as_published")
V["the range of May 2013 ($5.29-5.51) standing instead"] = (f, engine0, B)
V["FY2013 kept at GAAP $2.39"] = (keep_2013(copy.deepcopy(facts0), 2.39), engine0, B)
V["FY2013 kept at $5.87, without the dividend equivalents and refinancing costs (derived)"] = (keep_2013(copy.deepcopy(facts0), 5.87), engine0, B)
V["FY2011 at $3.17, discontinued operations in"] = (each_year(lambda y, e: 3.17 if y == 2011 else e), engine0, B)
V["FY2010 at $3.09 and FY2011 at $3.75, without the listed one-offs (derived)"] = (each_year(lambda y, e: {2010: 3.09, 2011: 3.75}.get(y, e)), engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] in ("Q2 FY11 release", "Q3 FY11 release"):
        x = 0.36 if g["doc"].startswith("Q2") else 0.31
        g["eps_guide"] = [round(e - x, 2) for e in g["eps_guide"]]
V["the FY2011 guides of May and August 2011 less the discontinued operations booked to date"] = (f, engine0, B)
# the restatement of February 2010 unused: FY2007-FY2009 at the figures first reported
f = copy.deepcopy(facts0)
OLD = {"2007": (1.83, 48.542), "2008": (2.65, 50.202), "2009": (3.23, 50.459)}
for v in vs(f):
    if new(v):
        for y, (e, s_) in OLD.items():
            if y in v["eps_normalized"]:
                v["eps_normalized"][y], v["diluted_shares_m"][y] = e, s_
V["the two-class restatement of February 2010 unused"] = (f, engine0, B)
# the company's adjusted EPS (two-class) for every year and guide
ADJ = {2007: 2.10, 2008: 2.79, 2009: 3.29, 2010: 3.35, 2011: 4.48, 2012: 6.67}
f = keep_2013(each_year(lambda y, e: ADJ[y]), 6.90)
for g in f["guides"]:
    g["eps_guide"] = g["adj_eps_guide"]
    g.pop("eps_void", None), g.pop("eps_as_published", None)
V["the company's adjusted EPS throughout, FY2013 in"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = None
    g.pop("eps_void", None), g.pop("eps_as_published", None)
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["rev_guide_usd_b"] = None
V["BASE on the latest quarter's net sales growth, not the fiscal-year guide"] = (f, engine0, B)
V["BASE on the latest quarter's organic growth"] = (f, engine0, variant_module('fwd = [latest["sales_pct"]] * 2', 'fwd = [latest["organic_pct"] or 0] * 2'))
MG = {g["published"]: round(sum(float(x) for x in g["display"].split("EBITDA As Defined $")[1].split("M")[0].split("-")) / sum(g["rev_guide_usd_b"]) / 10, 3) for g in facts0["guides"]}
src = open(B.__file__, encoding="utf-8").read()
src = src.replace('fy_margin_base = h["prev_fy_op_margin"]', f'fy_margin_base = {MG!r}[gr["published"]] if gr else h["prev_fy_op_margin"]').replace("MARGIN_GUIDED   = False", "MARGIN_GUIDED   = True")
m1 = types.ModuleType("build_tdg_margin"); m1.__file__ = B.__file__
exec(compile(src, B.__file__, "exec"), m1.__dict__)
V["a margin step derived from the two dollar guides"] = (facts0, engine0, m1)
BB = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert BB in engine0
V["no net share change in BASE"] = (facts0, engine0.replace(BB, "BUYBACK           = 0.0"), B)
V["the three special dividends added back to closes from their ex-dates"] = (facts0, engine0, variant_module(
    "    px = raw  ", '    px = {d: tuple(v + 7.65 * (d >= "2009-10-14") + 12.85 * (d >= "2012-10-23") + 22.0 * (d >= "2013-07-11") for v in x) for d, x in raw.items()}  '))
f = copy.deepcopy(facts0)
for v in vs(f):
    v["pe_window_start"] = "2009-10-01"
V["a P/E window from FY2010 (October 2009) only"] = (f, engine0, B)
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
