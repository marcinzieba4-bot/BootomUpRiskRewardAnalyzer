#!/usr/bin/env python3
"""How far each EXC 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/exc/sens_exc.py <scratch-out>

The alternative figures are the filings' own (each read in gen_exc.py or printed beside a value it reads): GAAP diluted EPS from
continuing operations for 2001-2005 from the FY2005 10-K's selected data (2.24, 2.60, 1.36, 2.79, 1.40; revenues and diluted shares
from the same table); the adjusted (non-GAAP) operating EPS from continuing operations of 2005 and 2006 (the Q4 2006 release: 3.11,
3.22) and 2007 and 2008 (the Q4 releases: 4.31, 4.20).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_exc as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("EXC"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_exc with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_exc_variant")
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


def add_years(v, rows, start):
    for y, e_, r_, s_ in rows:
        v["eps_normalized"] = dict(sorted({y: e_, **v["eps_normalized"]}.items()))
        v["eps_gaap"] = dict(sorted({y: e_, **v["eps_gaap"]}.items()))
        v["revenue_usd_b"] = dict(sorted({y: r_, **v["revenue_usd_b"]}.items()))
        v["diluted_shares_m"] = dict(sorted({y: s_, **v["diluted_shares_m"]}.items()))
        v["fiscal_year_ends"] = dict(sorted({y: f"{y}-12-31", **v["fiscal_year_ends"]}.items()))
    v["pe_window_start"] = start


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_exc.json"), "w"), indent=0)
V = {}
# 1. FY2005 kept at GAAP ($1.40, the FY2006 10-K): history and window from 2005-01-01
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    add_years(v, [("2005", 1.40, 15.357, 676.0)], "2005-01-01")
V["FY2005 kept at GAAP: history and window from 2005-01-01"] = (f, engine0, B)
# 2. the combined company's years kept at GAAP: FY2001-FY2005 (the FY2005 10-K), history and window from 2001-01-01
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    add_years(v, [("2005", 1.40, 15.357, 676.0), ("2004", 2.79, 14.133, 669.0), ("2003", 1.36, 15.148, 657.0),
                  ("2002", 2.60, 14.060, 649.0), ("2001", 2.24, 13.978, 645.0)], "2001-01-01")
# the window then reaches before the 2004 split: Yahoo's prices are on the post-split basis there, as the FY2005 10-K's EPS is, so the
# builder's assertion that the window starts after the split is lifted for this variant only
mod2 = variant_module('''    assert window[0] >= FIRST_PER_SHARE, (as_of, "the window's days are after the 2004 split")\n''', "")
V["FY2001-FY2005 kept at GAAP (window from 2001)"] = (f, engine0, mod2)
# 3. the company's adjusted (non-GAAP) operating EPS throughout: the history (2006-2008) and every guide (adjusted ranges as fields);
#    FY2005 stays excluded
ADJ = {"2005": 3.11, "2006": 3.22, "2007": 4.31, "2008": 4.20}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: ADJ[y] for y in v["eps_normalized"]}
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = ADJ[str(p["fy"])]
f["eps_guides"] = ([dict(g, eps_guide=g["adjusted_shown"]) for g in f["eps_guides"] if "adjusted_shown" in g]
                   + [g for g in f["eps_guides"] if g["basis"] == "adjusted"])
for g in f["eps_guides"]:
    g["basis"] = "GAAP"
    g.pop("adjusted_shown", None)
f["eps_guides"].sort(key=lambda g: (g["published"], int(g["source"][2:])))
V["adjusted (non-GAAP) operating EPS throughout (history 2006-2008 and guides)"] = (f, engine0, B)
# 4. the same, FY2005 at its adjusted $3.11 too (history and window from 2005-01-01)
f2 = copy.deepcopy(f)
for v in f2["history_vintages"]:
    add_years(v, [("2005", 3.11, 15.357, 676.0)], "2005-01-01")
V["adjusted EPS throughout, FY2005 at $3.11 (window from 2005)"] = (f2, engine0, B)
# 5. no EPS guide used: the last full year's GAAP EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's GAAP EPS"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-3.0", "-5.0", "-15.0", "-1380.0", "-116.0")), ("XBULL", ("16.0", "5.0", "9.0", "890.0", "105.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["nuc_pct"])', '_f(LATEST["dlv_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
