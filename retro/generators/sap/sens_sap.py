#!/usr/bin/env python3
"""How far each SAP 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    PART=0/4 python3 retro/generators/sap/sens_sap.py <scratch-out>        (PART=k/n: every nth variant)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sap as B  # noqa: E402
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
    """A copy of build_sap with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_sap_variant")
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
json.dump(base, open(os.path.join(OUT, "main_sap.json"), "w"), indent=0)
V = {}


def eps(f, new):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: new.get(y, x) for y, x in v["eps_normalized"].items()}
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


def without(y):
    """The year leaves the EPS history and its days the P/E window."""
    return variant_module('    eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}\n',
                          f'    eps_hist = {{int(k): v for k, v in h["eps_normalized"].items() if int(k) != {y}}}\n',
                          "and fy(d) >= first_eps", f"and fy(d) >= first_eps and fy(d) != {y}")


C = lambda: copy.deepcopy(facts0)
def guides(fn):
    f = C()
    for g_ in f["guides"]:
        fn(g_)
    return f


V["prices as Yahoo gives them (closes before 2000 a third too high)"] = (C(), engine0, variant_module(
    'v * fx * (fix["factor"] if d < fix["before"] else 1)', "v * fx", "    check_price_basis(facts, px, as_of)\n", ""))
V["FY2002 left out with its days (impairments of EUR 428.8M against net income of EUR 508.6M)"] = (C(), engine0, without(2002))
V["FY2000 and FY2001 at the report's EPS without TopTier and Commerce One (2.02 and 2.53, before the bonus shares)"] = (eps(C(), {"2000": 0.505, "2001": 0.6325}), engine0, B)
f = eps(C(), {"2007": 1.64, "2008": 1.90})
for p_ in f["prints"]:
    if "fy_actual" in p_:
        p_["fy_actual"]["eps_normalized"] = {2007: 1.64, 2008: 1.90}[p_["fy"]]
V["the company's non-GAAP EPS for FY2007 and FY2008 (1.64 and 1.90)"] = (f, engine0, B)
V["a five-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 5)"))
V["a five-year P/E window and history from FY2003"] = (start_with(C(), 2003), engine0, B)
V["a three-year P/E window"] = (C(), engine0, variant_module("if d > minus_years(as_of, 10)", "if d > minus_years(as_of, 3)"))
V["BASE on the quarter's total revenue growth as reported, not the outlook"] = (C(), engine0, variant_module(
    "    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n", '    fwd = [latest["sales_pct"]] * 2\n    fy_rev_b = last_rev * (1 + sum(fwd) / 200)\n'))
V["the ranges that a margin outlook rests on (from 2008-10-28) read as words: the quarter's growth instead"] = (C(), engine0, variant_module(
    'if g.get("growth")), None)', 'if g.get("growth") and as_of < "2008-10-28"), None)'))
V["FY2008 growth without Business Objects (12% to 14%)"] = (guides(lambda g_: g_["fy"] == 2008 and g_.get("growth") == [24.0, 27.0] and g_.update(growth=[12.0, 14.0])), engine0, B)
V["the restructuring charges of 2009 left in the margin outlook"] = (guides(lambda g_: g_.get("margin_item_pp") and g_.update(margin_item_pp=0.0)), engine0, B)
V["the January 2008 preliminary figures and the margin outlooks read as words"] = (guides(lambda g_: (g_.pop("margin", None), g_["source"] == "SA12" and g_.pop("growth"))), engine0, B)
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (C(), e, B)
for lab, vals in (("BEAR", ("-30.0", "-1.0", "-22.0", "-35.0", "-1200.0")), ("XBULL", ("27.0", "44.0", "23.0", "27.0", "510.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["software_pct"])', 'float(LATEST["support_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["services_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (C(), e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
