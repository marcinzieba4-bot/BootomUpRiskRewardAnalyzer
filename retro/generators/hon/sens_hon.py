#!/usr/bin/env python3
"""How far each HON 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hon/sens_hon.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hon as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("HON"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_hon with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_hon_variant")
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
json.dump(base, open(os.path.join(OUT, "main_hon.json"), "w"), indent=0)
V = {}
# 1. FY2001 and FY2002 as gaps (their own days out of the window, "ex-FY01 ex-FY02") instead of taking the years before them: 1999
#    $1.90 and 2000 $2.05 (net earnings per diluted share, the FY2004 10-K's Item 6, the latest filing that reports them) join the
#    history and the window starts on 1999-01-01 (a partial test: revenues and shares keep 2003 on)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {"1999": 1.90, "2000": 2.05, **v["eps_normalized"]}
    v["eps_excluded"] = {"2001": "a loss", "2002": "a loss"}
    v["pe_window_start"] = "1999-01-01"
V["FY2001-FY2002 as gaps: 1999-2000 in, window from 1999-01-01 ex-FY01 ex-FY02"] = (f, engine0, B)
# 2. no EPS guide used: the last full year's EPS stands (the rollover rule without the guide midpoints)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = None
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 3. no sales guide used: BASE on the latest quarter's net sales growth (the UNP rule) instead of the fiscal-year guide in dollars
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["rev_guide_usd_b"] = None
V["BASE on the latest quarter's sales growth, not the fiscal-year sales guide"] = (f, engine0, B)
# 4. each 10-K's '10 percent increase' in the dividend rate read as a rate from the 10-K ($0.275 from 2008-02-15, $0.3025 from 2009-02-13)
f = copy.deepcopy(facts0)
f["dividends"] += [{"published": f["history_vintages"][1]["published"], "quarterly": 0.275, "source": "HN9", "note": "test"},
                   {"published": f["history_vintages"][2]["published"], "quarterly": 0.3025, "source": "HN10", "note": "test"}]
f["dividends"].sort(key=lambda d: d["published"])
mod = variant_module('    divs.append((h["published"], h["dividend_annual"], h["dividend_note"], None))\n', '    pass\n')
V["the 10-Ks' 10 percent dividend increases as rates from the 10-K"] = (f, engine0, mod)
# 5./6. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-17.0", "-13.0", "-16.0", "-650.0", "-2280.0")), ("XBULL", ("18.0", "21.0", "13.0", "150.0", "1130.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["aero_pct"])', '_f(LATEST["acs_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["segm_bp"])',
                         '_f(LATEST["ptm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
