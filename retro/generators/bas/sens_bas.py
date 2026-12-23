#!/usr/bin/env python3
"""How far each BAS 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/snw/sens_bas.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bas as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BAS.DE"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_bas with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_bas_variant")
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
json.dump(base, open(os.path.join(OUT, "main_bas.json"), "w"), indent=0)
V = {}
USGAAP = {"1997": 2.67, "1998": 2.84, "1999": 2.14, "2000": 2.37, "2002": 2.96, "2003": 2.35}      # Financial Reports 2002-2004; 1997 as is


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["excluded_years"] = {y: x for y, x in v["excluded_years"].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


def eps(f, fn):
    for v in f["history_vintages"]:
        v["eps_normalized"] = fn(v)
    return f


f = eps(copy.deepcopy(facts0), lambda v: dict(v["eps_as_reported"]))
for v in f["history_vintages"]:
    v["excluded_years"] = {}
V["2001 kept as reported (its extraordinary income in the EPS)"] = (f, engine0, B)
V["IFRS years only: history and window from 2004"] = (start_with(copy.deepcopy(facts0), 2004), engine0, B)
half = lambda v: 2 if v["fy_label"] == "FY08" else 1
V["U.S. GAAP EPS for the German GAAP years to 2003"] = (eps(copy.deepcopy(facts0), lambda v: {
    y: (USGAAP[y] / half(v) if y in USGAAP else x) for y, x in v["eps_normalized"].items()}), engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"][2]["eps_normalized"]["2008"] = 3.85
V["2008 at the company's adjusted EPS of 3.85 from 2009-03-13 (first printed in the half-year report of 2009)"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g_ in f["guides"]:
    for k in ("sales_b", "sales_growth", "sales_quote"):
        g_.pop(k, None)
V["the 2007 sales figure read as words"] = (f, engine0, B)
V["BASE on reported sales growth"] = (facts0, engine0, variant_module('        g_now = latest["lc_pct"]\n', '        g_now = latest["sales_pct"]\n'))
V["BASE on sales growth without currencies and acquisitions"] = (facts0, engine0, variant_module(
    '        g_now = latest["lc_pct"]\n', '        g_now = latest["lc_pct"] - (latest["raw"]["portfolio_points"] or 0.0)\n'))
V["the Q4 prints less the year's currency points (-3.8, -4.4)"] = (facts0, engine0, variant_module(
    '        g_now = latest["lc_pct"]\n', '        g_now = latest["lc_pct"] + {"Q4 2007": 3.8, "Q4 2008": 4.4}.get(latest["quarter"], 0.0)\n'))
V["Q3 2009: 'at the level of the previous quarter' as a figure (12,798 against 14,306)"] = (facts0, engine0, variant_module(
    '        g_now = latest["lc_pct"]\n', '        g_now = -10.5 if latest["quarter"] == "Q3 2009" else latest["lc_pct"]\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
ch = T.chart("BAS.DE")
_off, _q = ch["meta"]["gmtoffset"], ch["indicators"]["quote"][0]["volume"]
import datetime as dt  # noqa: E402
NOVOL = {dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat() for t, v in zip(ch["timestamp"], _q) if not v}
V[f"the price rows without volume left out"] = (facts0, engine0, variant_module(
    "    days = sorted(d for d in px if d <= as_of)\n", f"    days = sorted(d for d in px if d <= as_of and d not in {sorted(NOVOL)!r})\n"))
for lab, vals in (("BEAR", ("-103.0", "-84.0", "-26.0", "-940.0", "-1100.0")), ("XBULL", ("168.0", "216.0", "23.0", "500.0", "630.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["og_pct"])', '_f(LATEST["ch_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["ebit_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
