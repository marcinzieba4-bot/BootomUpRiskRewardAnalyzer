#!/usr/bin/env python3
"""How far each NOT 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/not/sens_not_2014.py <scratch-out> [k/n]     # k/n: every n-th variant from the k-th (run the shares side by side)
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
K, N = (int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "0/1").split("/"))
OUT = os.path.join(OUT, f"share{K}")
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_not as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series(B.SYMBOL), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_not with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_not_variant")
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
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_not.json"), "w"), indent=0)
V = {}


def with_eps(vals):
    """The facts with some years' EPS replaced in every vintage and Q4 print that reports them: {year: value}."""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: e for y, e in vals.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in vals:
            a["eps_normalized"] = vals[str(a["fy"])]
    return f


SENS = facts0["sensitivity"]
CORE = {"2006": SENS["adjusted_basic_eps_2006"], **SENS["adjusted_basic_eps"], **SENS["core_basic_eps_2010_2013"], **SENS["core_basic_eps_2014_2017"]}
assert sorted(CORE) == [str(y) for y in range(2006, 2017)]
# 1. the company's adjusted, later core, basic EPS from 2006
V["the company's adjusted or core basic EPS for 2006-2016"] = (with_eps(CORE), engine0, B)
# 2. the Group's total EPS in every year, the disposal gains of 2007 and 2015 in
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_statutory"])
V["the Group's total EPS in every year (2007 $5.13 and 2015 $7.29, the disposal gains in)"] = (f, engine0, B)
# 3. the history and the window from 2010, the first year restated without the businesses sold in 2015
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) >= 2010}
    v["pe_window_start"] = "2010-01-01"
V["history and window from 2010, one set of businesses from the FY2014 20-F"] = (f, engine0, B)
# 4. a five-year P/E window
WIN = "    window = [d for d in days if d > minus_years(as_of, 10)"
FIVE = variant_module(WIN, WIN.replace("10)", "5)"))
V["a five-year P/E window"] = (facts0, engine0, FIVE)
# 5. 'broadly in line with' read as words: the latest quarter's growth in constant currencies instead of 0%
GR = 'gr = next((g for g in reversed(guides) if "rev_lc_pct" in g), None)     # the sales guide in numbers'
V["'broadly in line with' read as words, not 0%"] = (facts0, engine0, variant_module(GR, "gr = None"))
# 6. every outlook's words read as figures
WORDS = (("low to mid-single", 3.0), ("low- to mid-single", 3.0), ("mid-single", 5.0), ("in line with", 0.0))
LC = 'fwd = [latest["lc_pct"]] * 2'
V["every outlook's words read as figures"] = (facts0, engine0, variant_module(LC, f'fwd = [next(x for w, x in {WORDS!r} if w in said["words"])] * 2'))
# 7. BASE on the quarter's growth as reported in dollars, where no guide is in numbers
V["BASE on reported growth in dollars"] = (facts0, engine0, variant_module(LC, 'fwd = [latest["sales_pct"]] * 2'))
# 8. the regions of Q2 and Q3 2014 without the discontinuing businesses (the three continuing divisions' rows added)
f = copy.deepcopy(facts0)
CONT = SENS["continuing_operations_sales_by_region_2014_2017"]
for p in f["prints"]:
    if p["quarter"] in CONT:
        p["cont"] = CONT[p["quarter"]]
V["the regions of Q2 and Q3 2014 without the discontinuing businesses"] = (f, engine0, variant_module(
    'return p["us_pct"], p["intl_pct"], p["geo_note"], None', 'c = p.get("cont", p); return c["us_pct"], c["intl_pct"], p["geo_note"], None'))


def signals(eng, vals):
    """Every data signal at a value."""
    i0, i1 = eng.index("SIGNALS = ["), eng.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = eng[i0:i1]
    keys = ('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])')
    for key, val in zip(keys, vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    return eng[:i0] + blk + eng[i1:]


BEAR, XBULL = ("7.0", "7.0", "8.0", "-410.0", "-550.0"), ("19.0", "22.0", "19.0", "140.0", "230.0")
V["every data signal at its BEAR value"] = (facts0, signals(engine0, BEAR), B)
V["every data signal at its XBULL value"] = (facts0, signals(engine0, XBULL), B)
V["a five-year window and every data signal at BEAR together"] = (facts0, signals(engine0, BEAR), FIVE)
V["core EPS and every data signal at XBULL together"] = (with_eps(CORE), signals(engine0, XBULL), B)
for i, (name, (f, e, m)) in enumerate(V.items()):
    if i % N != K:
        continue
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
