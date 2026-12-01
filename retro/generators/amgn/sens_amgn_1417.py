#!/usr/bin/env python3
"""How far each AMGN 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/amgn/sens_amgn_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_amgn as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("AMGN"), load_series("^GSPC")
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_amgn with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_amgn_variant")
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
json.dump(base, open(os.path.join(OUT, "main_amgn_1417.json"), "w"), indent=0)
V = {}
new = lambda x: x["published"] >= "2014-01-01"
# 1. the company's adjusted (non-GAAP) EPS guide midpoints as current-year EPS (history unchanged)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g.get("eps_adj") and new(g):
        g["eps_guide"] = list(g["eps_adj"])
V["adjusted EPS guides as current-year EPS"] = (f, engine0, B)
# 2. no dollar revenue range from 2014: BASE on the latest quarter's product sales growth as reported
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if new(g):
        g.pop("rev_guide_usd_b", None)
V["no dollar revenue range from 2014 (BASE on the quarter's growth)"] = (f, engine0, B)
# 3. the 8-K of 2017-12-22 read as a GAAP EPS guide: the Q3 2017 range less the $6-6.5 billion net tax expense over the Q3 2017
#    release's 733M diluted shares (derived; no filing prints it)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["doc"] == "8-K of 2017-12-22":
        g["eps_guide"] = [round(10.96 - 6500 / 733, 2), round(11.20 - 6000 / 733, 2)]
V["the tax reform 8-K read as a derived GAAP EPS guide"] = (f, engine0, B)
# 4. the 8-K of 2016-10-31 not a vintage (the FY2015 10-K stands to the FY2016 10-K)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if "recast_note" not in v]
V["the recast 8-K of 2016-10-31 not a vintage"] = (f, engine0, B)
# 5. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and')
V["a five-year P/E window"] = (facts0, engine0, mod)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-36.0", "-2.0", "-460.0", "-10630.0")), ("XBULL", ("44.0", "123.0", "51.0", "220.0", "5040.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
