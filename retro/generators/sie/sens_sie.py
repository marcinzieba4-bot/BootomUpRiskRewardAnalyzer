#!/usr/bin/env python3
"""How far each SIE 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/sie/sens_sie.py <scratch-out>        (PART=k/n: every nth variant)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sie as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()
_chart = T.chart(B.SYMBOL)      # read once
T.chart = lambda *a, **k: _chart


def variant_module(*pairs):
    """A copy of build_sie with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sie_variant")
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
json.dump(base, open(os.path.join(OUT, "main_sie.json"), "w"), indent=0)
V = {}


def drop(f, years, src="SI1"):
    """The years leave the EPS history and the P/E window, as excluded years."""
    for v in f["history_vintages"]:
        for y in years:
            if y in v["eps_normalized"]:
                del v["eps_normalized"][y]
                v["excluded_years"] = {**v["excluded_years"], y: {"source": src, "note": "variant"}}
    return f


def eps(f, new):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: new.get(y, x) for y, x in v["eps_normalized"].items()}
    return f


def keep08(f, x):
    for v in f["history_vintages"]:
        if v["excluded_years"].pop("2008", None):
            v["eps_normalized"]["2008"] = x
            v["eps_normalized"] = dict(sorted(v["eps_normalized"].items()))
    for p in f["prints"]:
        if p["quarter"] == "Q4 FY08":
            p["fy_actual"].update(excluded=None, eps_normalized=x)
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0 - 1}-10-01"
    return f


C = lambda: copy.deepcopy(facts0)
NET = {"2003": 2.71, "2004": 3.66, "2005": 2.62, "2006": 3.51, "2007": 4.10, "2009": 2.63}      # net income, diluted, as the same 20-Fs print it
V["FY2001 left out with its days (its EPS without special items is 0.10)"] = (drop(C(), ["2001"]), engine0, B)
V["FY2008 kept at the reported 1.90"] = (keep08(C(), 1.90), engine0, B)
V["FY2001 left out and FY2008 kept at 1.90"] = (keep08(drop(C(), ["2001"]), 1.90), engine0, B)
V["FY2000 and FY2001 as reported (9.96, 2.36)"] = (eps(C(), {"2000": 9.96, "2001": 2.36}), engine0, B)
V["FY2000 and FY2001 both left out"] = (drop(C(), ["2000", "2001"]), engine0, B)
V["net income EPS instead of continuing operations"] = (eps(C(), NET), engine0, B)
V["IFRS years only: history and window from FY2005"] = (start_with(C(), 2005), engine0, B)
V["without the German GAAP year FY1998"] = (start_with(C(), 1999), engine0, B)
f = C()
for g_ in f["guides"]:
    g_.pop("income_growth", None)
V["the FY2010 growth of income read as words"] = (f, engine0, B)
f = C()
for g_ in f["guides"]:
    if g_["fy"] == 2008 and "match the levels" in g_["words"]:
        g_.update(income_growth=0.0, income_base_m=3909.0, income_quote="variant")
V["FY2008's 'match the levels achieved in fiscal 2007' as a figure (0%)"] = (f, engine0, B)
V["BASE on reported revenue growth"] = (facts0, engine0, variant_module('    g_now = latest["organic_pct"]\n', '    g_now = latest["sales_pct"]\n'))
CCY = {"Q1 FY08": 13.0, "Q2 FY08": 5.5, "Q3 FY08": 15.5, "Q4 FY08": 11.2, "Q1 FY09": 6.7, "Q2 FY09": 2.8, "Q3 FY09": -6.3}
V["BASE on growth without the currency effect only (acquisitions in)"] = (facts0, engine0, variant_module(
    '    g_now = latest["organic_pct"]\n', f'    g_now = {CCY!r}.get(latest["quarter"], latest["organic_pct"])\n'))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
V["a five-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 5)'))
ch = T.chart(B.SYMBOL)
_off, _q = ch["meta"]["gmtoffset"], ch["indicators"]["quote"][0]["volume"]
import datetime as dt  # noqa: E402
NOVOL = {dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat() for t, v in zip(ch["timestamp"], _q) if not v}
V[f"the price rows without volume left out"] = (facts0, engine0, variant_module(
    "    days = sorted(d for d in px if d <= as_of)\n", f"    days = sorted(d for d in px if d <= as_of and d not in {sorted(NOVOL)!r})\n"))
for lab, vals in (("BEAR", ("-37.0", "-540.0", "-31.0", "-470.0", "-1650.0")), ("XBULL", ("20.0", "310.0", "19.0", "270.0", "480.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["orders_pct"])', 'float(LATEST["op_margin_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
