#!/usr/bin/env python3
"""How far each SNW 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/snw/sens_snw.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_snw as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SAN.PA"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_snw with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_snw_variant")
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
json.dump(base, open(os.path.join(OUT, "main_snw.json"), "w"), indent=0)
V = {}
# the company's adjusted EPS excluding selected items: 2005 and 2006 (Q4 2006 release), 2007 (Q4 2007), 2008 (Q4 2008); 2004 adjusted
# (FY2005 20-F, no figure without selected items); each outlook a point on the last full year ('at least 7%' is a bound: no field)
ADJ = {"2004": 3.88, "2005": 4.61, "2006": 4.88, "2007": 5.17, "2008": 5.49}
RATE = """    m_ = __import__("re").match(r"\\+(\\d+)%", ga["adj_growth"]) if ga else None
    eps_now = round(eps_hist[last_fy] * (1 + int(m_.group(1)) / 100), 3) if m_ else eps_hist[last_fy]
"""
guided = variant_module("    eps_now = eps_hist[last_fy]\n", RATE)


def adjusted(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = {y: ADJ[y] for y in v["eps_normalized"]}
    for p in f["prints"]:
        if "fy_actual" in p:
            p["fy_actual"]["eps_normalized"] = ADJ[str(p["fy_actual"]["fy"])]
    return f


def start_with(f, y0):
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_eur_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = f"{y0}-01-01"
    return f


V["the company's adjusted EPS throughout, its outlooks as points"] = (adjusted(copy.deepcopy(facts0)), engine0, guided)
V["the adjusted outlooks' growth applied to IFRS EPS"] = (facts0, engine0, guided)
V["2004 out (Aventis in it for four months): history and window from 2005"] = (start_with(copy.deepcopy(facts0), 2005), engine0, B)
V["2005 read as distorted: history and window from 2006"] = (start_with(copy.deepcopy(facts0), 2006), engine0, B)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_basic"])
V["basic instead of diluted EPS"] = (f, engine0, B)
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net share change in BASE (the shares issued for Aventis)"] = (facts0, e, B)
V["BASE on reported sales growth"] = (facts0, engine0, variant_module('    g_now = latest["lc_pct"]\n', '    g_now = latest["sales_pct"]\n'))
V["a three-year P/E window"] = (facts0, engine0, variant_module('if d > minus_years(as_of, 10)', 'if d > minus_years(as_of, 3)'))
V["the prices as traded (x1.005463)"] = (facts0, engine0, variant_module(
    "    px = raw\n    basis, traded_x = price_basis(facts, raw)\n",
    "    basis, traded_x = price_basis(facts, raw)\n    px = {d: tuple(v * traded_x for v in hlc) for d, hlc in raw.items()}\n"))
for lab, vals in (("BEAR", ("-8.0", "-6.0", "-4.0", "-1520.0", "-1230.0")), ("XBULL", ("33.0", "12.0", "87.0", "490.0", "710.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["eu_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
