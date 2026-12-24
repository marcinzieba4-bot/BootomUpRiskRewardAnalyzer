#!/usr/bin/env python3
"""How far each AIR 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/air/sens_air_2010.py <scratch-out>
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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


def reported(f):
    """EPS as reported throughout: no figure before one-offs in the history or as this year's EPS; 2002 out as a loss"""
    for v in f["history_vintages"]:
        out = set(v["eps_excluded"]) | {y for y, x in v["eps_reported"].items() if x <= 0}
        v["eps_normalized"] = {y: x for y, x in v["eps_reported"].items() if y not in out}
        if "2002" in out:                              # the builder drops an excluded year's own words with the year
            v["normalization"] += "; FY02 is excluded: a loss as reported"
        v["eps_excluded"] = {y: v["eps_excluded"].get(y, "a loss as reported") for y in sorted(out)}
    for p in f["prints"]:
        p.pop("eps_restated", None)
        a = p.get("fy_actual")
        if a and a["eps_normalized"] and a["fy"] > 2010:
            a["eps_normalized"] = {2011: 1.27, 2012: 1.50}[a["fy"]]
    strip(f)


def strip(f):
    for g in f["guides"]:
        g.pop("eps", None)


def reported_history(f):
    keep = [g.get("eps") for g in f["guides"]]
    reported(f)
    for g, e in zip(f["guides"], keep):
        if e is not None:
            g["eps"] = e


def floors(f):
    for g in f["guides"]:
        if "eps_bound" in g:
            g["eps"] = {"above 2010's €0.68": 0.68, "above €1.65 before one-offs": 1.65, "above €1.85 before one-offs": 1.85}[g["eps_bound"]]


def keep(year, eps):
    def fn(f):
        for v in f["history_vintages"]:
            if year in v["eps_excluded"]:
                v["eps_excluded"].pop(year)
                v["eps_normalized"] = dict(sorted({**v["eps_normalized"], year: eps}.items()))
        for p in f["prints"]:
            a = p.get("fy_actual")
            if a and str(a["fy"]) == year:
                a["eps_normalized"] = eps
    return fn


def no_restated(f):
    for p in f["prints"]:
        p.pop("eps_restated", None)


def early_10(f):
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == 2010:
            a["eps_normalized"] = 0.86
    for v in f["history_vintages"]:
        if "2010" in v["eps_normalized"]:
            v["eps_normalized"]["2010"] = 0.86


def shares_now(f):
    s = {2009: 809.699, 2010: 810.693, 2011: 812.507, 2012: 819.378}
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] in s:
            a["shares_m"] = s[a["fy"]]


now = "    fy_rev_b = last_rev * (1 + g_now / 100)\n"
words = ("    PT = {2010: {'full-year 2009 release': 0.0, 'first-quarter 2010 release': 0.0, 'first-half 2010 release': (44 / last_rev - 1) * 100, 'nine-month 2010 release': (44 / last_rev - 1) * 100},"
         " 2011: {'nine-month 2011 release': 4.0}, 2012: {'full-year 2011 release': 6.0, 'first-quarter 2012 release': 6.0}}\n"
         "    pt = PT.get(cur_fy, {}).get(ga['doc']) if ga else None\n    if pt is not None:\n        g_now = round(pt, 1)\n        fwd = [g_now] * 2\n")
ebit = ("    EB = {'full-year 2009 release': 1.0, 'first-quarter 2010 release': 1.0, 'first-half 2010 release': 1.2, 'nine-month 2010 release': 1.2}\n")
V["the outlooks' revenue floors and 'stable' as points"] = (facts0, engine0, variant_module(now, words + now))
V["the EPS floors as points (0.68, 1.65, 1.85)"] = (alter(floors), engine0, B)
V["no EPS figure of an outlook used: the last year stands"] = (alter(strip), engine0, B)
V["EPS as reported in the history, outlook figures kept"] = (alter(reported_history), engine0, B)
V["EPS as reported throughout, no outlook figure"] = (alter(reported), engine0, B)
V["2006 kept at EPS* €0.25"] = (alter(keep("2006", 0.25)), engine0, B)
V["2010 stays at the reported €0.68 to the FY2011 vintage"] = (alter(no_restated), engine0, B)
V["2010 at €0.86 from its own results day"] = (alter(early_10), engine0, B)
V["average share counts from the results day"] = (alter(shares_now), engine0, B)
V["no revenue outlook field in 2012 (Q growth)"] = (alter(lambda f: [g.pop("rev_growth", None) for g in f["guides"]]), engine0, B)
V["a three-year P/E window"] = (facts0, engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
# 2009 out leaves 2008's €1.95 standing through 2010: scaled with the outlook's EBIT* (€1.0 billion, then €1.2 billion before one-offs) over 2008's €2.83 billion
scale = "    eps_guides, rev_guides = [g for g in guides"
V["2010 at 2008's EPS scaled with the 2010 EBIT* outlook"] = (facts0, engine0, variant_module(scale, ebit + "    if cur_fy == 2010 and ga:\n        eps_now = round(1.95 * EB[ga['doc']] / 2.83, 2)\n" + scale))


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
