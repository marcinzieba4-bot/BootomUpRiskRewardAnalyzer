#!/usr/bin/env python3
"""How far each HON 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hon/sens_hon_1013.py <scratch-out>

The alternative figures are the filings' own, as gen_hon_1013.py asserts them: diluted EPS (from continuing operations where the 10-K
splits it) from the FY2010 10-K's Item 6 (2006 $2.76, 2007 $3.35, 2008 $1.08, 2009 $2.05, 2010 $2.59, on the mark-to-market pension
accounting), the FY2011 10-K's (2007 $3.27, 2008 $1.06, 2009 $1.98, 2010 $2.49, 2011 $2.35) and the FY2012 10-K's (2012 $3.69); net
sales from the FY2011 10-K (2007 $33.462B, 2008 $35.520B) and the FY2012 10-K; 2003-2005 as the FY2009 vintage holds them.
"""
import contextlib, copy, io, json, os, runpy, shutil, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hon as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("HON"), load_series("^GSPC")
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
VI = {v["published"]: i for i, v in enumerate(facts0["history_vintages"])}
I09, I8K, I10, I11, I12 = (VI[d] for d in ("2010-02-16", "2010-11-16", "2011-02-11", "2012-02-17", "2013-02-15"))
OLD = facts0["history_vintages"][I09]          # the FY2009 10-K vintage: 2003-2009 on the earlier pension accounting


def classify_all(facts, engine, tag):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        with contextlib.redirect_stdout(io.StringIO()):
            B.build(d, facts, raw, spx, engine, out)
        mp = os.path.join(out, d, "model.py")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(mp, run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def diff(a, b):
    mv = {}
    for d in dates:
        if a[d][0] != b[d][0]:
            k = f"{a[d][0]}->{b[d][0]}"
            mv[k] = mv.get(k, 0) + 1
    ch = [d for d in dates if a[d][0] != b[d][0]]
    return len(ch), sum(a[d][1] != b[d][1] for d in dates), mv, (ch[0], ch[-1]) if ch else None


def backfill(v, eps, excluded=None):
    """A vintage whose history runs from 2003 again: eps as given, net sales and shares from the FY2009 vintage where the vintage
    itself has none; the window from 2003-01-01."""
    rev = {**OLD["revenue_usd_b"], **v["revenue_usd_b"]}
    sh = {**OLD["diluted_shares_m"], **v["diluted_shares_m"]}
    v.update(eps_normalized={str(y): x for y, x in sorted(eps.items())}, revenue_usd_b=dict(sorted(rev.items())),
             diluted_shares_m=dict(sorted(sh.items())), pe_window_start="2003-01-01",
             fiscal_year_ends={str(y): f"{y}-12-31" for y in range(2003, int(max(rev)) + 1)},
             eps_excluded=excluded or {}, eps_first_excluded=OLD["eps_first_excluded"])


E0305 = {2003: 1.52, 2004: 1.45, 2005: 1.84}
CO = {2009: 2.69, 2010: 3.00, 2011: 4.05, 2012: 4.48}
V = {}
# 1. the MTM adjustment read as recurring: GAAP throughout (2008 kept at $1.08, then $1.06; the window from 2003), and every guide from
#    2010-11-16 (each excludes the MTM adjustment) display only, so the last full year's GAAP EPS stands
f = copy.deepcopy(facts0)
hv = f["history_vintages"]
backfill(hv[I8K], {**E0305, 2006: 2.51, 2007: 3.16, 2008: 1.08, 2009: 2.05})
backfill(hv[I10], {**E0305, 2006: 2.76, 2007: 3.35, 2008: 1.08, 2009: 2.05, 2010: 2.59})
hv[I11]["revenue_usd_b"].update({"2007": 33.462, "2008": 35.520})
backfill(hv[I11], {**E0305, 2006: 2.76, 2007: 3.27, 2008: 1.06, 2009: 1.98, 2010: 2.49, 2011: 2.35})
hv[I12]["revenue_usd_b"].update({"2007": 33.462, "2008": 35.520})
backfill(hv[I12], {**E0305, 2006: 2.76, 2007: 3.27, 2008: 1.06, 2009: 1.98, 2010: 2.49, 2011: 2.35, 2012: 3.69})
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and a["fy"] >= 2010:
        a["eps_normalized"] = {2010: 2.59, 2011: 2.35, 2012: 3.69}[a["fy"]]
        a.pop("restates", None)
for g in f["guides"]:
    if g["published"] >= "2010-11-16":
        g["eps_guide"] = None
V["the pension MTM adjustment as recurring: GAAP throughout, FY2008 kept, the MTM-free guides display only"] = (f, engine0)
# 2. FY2008 a gap only (its own days out of the window, 'ex-FY08'), 2003-2007 kept beside the company figures from 2009
f = copy.deepcopy(facts0)
hv = f["history_vintages"]
X = {"2008": "distorted by the pension MTM adjustment (test)"}
backfill(hv[I8K], {**E0305, 2006: 2.51, 2007: 3.16, 2009: 2.05}, X)
backfill(hv[I10], {**E0305, 2006: 2.76, 2007: 3.35, **{y: CO[y] for y in (2009, 2010)}}, X)
hv[I11]["revenue_usd_b"].update({"2007": 33.462, "2008": 35.520})
backfill(hv[I11], {**E0305, 2006: 2.76, 2007: 3.27, **{y: CO[y] for y in (2009, 2010, 2011)}}, X)
hv[I12]["revenue_usd_b"].update({"2007": 33.462, "2008": 35.520})
backfill(hv[I12], {**E0305, 2006: 2.76, 2007: 3.27, **CO}, X)
V["FY2008 a gap only ('ex-FY08'), 2003-2007 kept"] = (f, engine0)
# 3. FY2008 at the FY2009 10-K's $3.76 (the earlier pension accounting), kept
f = copy.deepcopy(facts0)
hv = f["history_vintages"]
backfill(hv[I8K], {**E0305, 2006: 2.51, 2007: 3.16, 2008: 3.76, 2009: 2.05})
backfill(hv[I10], {**E0305, 2006: 2.76, 2007: 3.35, 2008: 3.76, **{y: CO[y] for y in (2009, 2010)}})
hv[I11]["revenue_usd_b"].update({"2007": 33.462, "2008": 35.520})
backfill(hv[I11], {**E0305, 2006: 2.76, 2007: 3.27, 2008: 3.76, **{y: CO[y] for y in (2009, 2010, 2011)}})
hv[I12]["revenue_usd_b"].update({"2007": 33.462, "2008": 35.520})
backfill(hv[I12], {**E0305, 2006: 2.76, 2007: 3.27, 2008: 3.76, **CO})
V["FY2008 at the FY2009 10-K's $3.76 (earlier pension accounting), 2003-2007 kept"] = (f, engine0)
# 4. 2011 at GAAP from continuing operations ($2.35), the company's $4.05 including CPG's discontinued operations left out
f = copy.deepcopy(facts0)
for i in (I11, I12):
    f["history_vintages"][i]["eps_normalized"]["2011"] = 2.35
next(p for p in f["prints"] if p["quarter"] == "Q4 2011")["fy_actual"]["eps_normalized"] = 2.35
V["FY2011 at GAAP from continuing operations, $2.35"] = (f, engine0)
# 5. the 8-K of 2010-11-16 not a vintage: the FY2009 10-K's history stands until the Q4 2010 print and the FY2010 10-K
f = copy.deepcopy(facts0)
del f["history_vintages"][I8K]
V["the 8-K of 2010-11-16 not a vintage (no restatement before the FY2010 10-K)"] = (f, engine0)
# 6. no EPS guide used: the last full year's EPS stands
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = None
V["no EPS guide used: the last full year's EPS"] = (f, engine0)
# 7. no sales guide used: BASE on the latest quarter's net sales growth
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["rev_guide_usd_b"] = None
V["BASE on the latest quarter's sales growth, not the fiscal-year sales guide"] = (f, engine0)
# 8. no guided margin step: the segment margin ranges left out
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("seg_margin_guide", None)
V["no guided margin step (the segment margin ranges left out)"] = (f, engine0)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-17.0", "-13.0", "-16.0", "-650.0", "-2280.0")), ("XBULL", ("18.0", "21.0", "13.0", "150.0", "1130.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["aero_pct"])', '_f(LATEST["acs_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["segm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["ptm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:])

base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_hon_1013.json"), "w"), indent=0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
