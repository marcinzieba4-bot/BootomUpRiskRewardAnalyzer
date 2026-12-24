#!/usr/bin/env python3
"""How far each AIR 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/air/sens_air_2014.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_air as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
OUT = os.path.join(sys.argv[1], f"p{PART[0]}")
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AIR.PA"), load_series("^GSPC")
_chart = B.retro_tool.chart(B.SYMBOL)
B.retro_tool.chart = lambda *a, **k: _chart
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_air with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_air_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, mod=B):
    shutil.rmtree(OUT, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, OUT)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(OUT, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


base = classify_all(facts0, engine0)
if PART[0] == 0:
    for d in dates:                                    # the offline classifier must give what the committed run gives
        a = json.load(open(os.path.join(B.OUT, d, "analysis.json"), encoding="utf-8"))
        assert (a["classification"]["price_state"], a["legacy_signal_short"]) == base[d], d
    n = lambda i: {k: sum(v[i] == k for v in base.values()) for k in sorted({v[i] for v in base.values()})}
    print("main:", n(0), n(1), flush=True)
V = {}


def alter(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def year(y, eps):
    """The year's EPS in the history (an excluded year returns to it)"""
    def fn(f):
        for v in f["history_vintages"]:
            if str(y) in v["eps_normalized"] or str(y) in v["eps_excluded"]:
                v["eps_excluded"].pop(str(y), None)
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], str(y): eps}.items()))
        for p in f["prints"]:
            x = p.get("fy_actual")
            if x and x["fy"] == y:
                x["eps_normalized"] = eps
            if p.get("eps_restated", {}).get("fy") == y:
                p.pop("eps_restated")
    return fn


def reported(f):
    """2010 to 2012 as reported: no figure before one-offs in the history, so no seam between 2012 and 2013"""
    for y, e in ((2010, 0.68), (2011, 1.27), (2012, 1.50)):
        year(y, e)(f)


def strip(f):
    for g in f["guides"]:
        g.pop("eps", None)


def derived_shares(f):
    """net income over EPS, as each release prints them"""
    n = {2013: 1465 / 1.85, 2014: 2343 / 2.99, 2015: 2696 / 3.43, 2016: 995 / 1.29}
    for p in f["prints"]:
        x = p.get("fy_actual")
        if x and x["fy"] in n:
            x["shares_m"] = round(n[x["fy"]], 3)


V["2016 kept at its €1.29"] = (alter(year(2016, 1.29)), engine0, B)
V["2010 to 2012 as reported in the history, no seam at 2013"] = (alter(reported), engine0, B)
V["2013 with its €913M of one-offs added back after tax (€2.66, derived)"] = (alter(year(2013, 2.66)), engine0, B)
V["2013 not restated (€1.85 throughout)"] = (alter(lambda f: [p.pop("eps_restated", None) for p in f["prints"] if p.get("eps_restated", {}).get("fy") == 2013]), engine0, B)
V["2006 kept at its €0.12"] = (alter(year(2006, 0.12)), engine0, B)
V["no EPS figure of the 2013 outlook used"] = (alter(strip), engine0, B)
V["average share counts of 2013 to 2016 derived from net income and EPS"] = (alter(derived_shares), engine0, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
now = "    fy_rev_b = last_rev * (1 + g_now / 100)\n"
V["2014's stable revenues read as 0%"] = (facts0, engine0, variant_module(now, "    if cur_fy == 2014:\n        g_now = 0.0\n        fwd = [0.0] * 2\n" + now))
scale = "    eps_guides, rev_guides = [g for g in guides"
V["the 2017 outlook read as 5% on 2015's €3.43 (€3.60)"] = (facts0, engine0, variant_module(scale, "    if cur_fy == 2017:\n        eps_now = 3.60\n" + scale))
V["no worst year from the change of basis (BEAR at the 0% cap)"] = (facts0, engine0.replace('"BEAR":  min([0.0] + EPS_YOY),', '"BEAR":  0.0,'), B)


def signals(vals):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('(THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for k, v in zip(('float(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["ebit_margin_bp"])', 'float(LATEST["book_pct"])',
                     'float(LATEST["deliv_pct"])', 'float(LATEST["fcf_margin_bp"])'), vals):
        assert k in blk, k
        blk = blk.replace(k, v)
    return e[:i0] + blk + e[i1:]


V["every data signal at its BEAR value"] = (facts0, signals(("-12.0", "-1470.0", "-21.0", "-18.0", "-780.0")), B)
V["every data signal at its XBULL value"] = (facts0, signals(("27.0", "260.0", "39.0", "18.0", "520.0")), B)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, m)
    mv = {}
    for d in dates:
        if r[d][0] != base[d][0]:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}", flush=True)
shutil.rmtree(OUT, ignore_errors=True)
