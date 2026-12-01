#!/usr/bin/env python3
"""How far each HON 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hon/sens_hon_1821.py <scratch-out>

The alternative figures are the filings' own, as gen_hon_1013.py, gen_hon_1417.py and gen_hon_1821.py assert them: GAAP diluted EPS
(2009 $1.98 to 2012 $3.69 from the FY2013 10-K; 2013 $4.92 to 2016 $6.20 and 2017 $2.14 from the FY2017 10-K; 2014 $5.36, 2016 $6.21,
2017 $2.00 as the FY2018 10-K revises them; 2018 $8.98, 2019 $8.41, 2020 $6.72); the Q3 2020 table's EPS row including the year's listed
items ($6.78-6.83); the Q4 2018 to Q3 2019 tables' organic growth ranges (2-5%, 3-6%, 4-6%, 4-5%).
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
NEWV = [i for i, v in enumerate(facts0["history_vintages"]) if v["published"] >= "2018-01-01"]
assert len(NEWV) == 5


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


def sig_engine(repl):
    """the engine with signal values replaced in the SIGNALS block (key -> replacement expression)"""
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in repl.items():
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    return e[:i0] + blk + e[i1:]


GAAP_FIRST = {2009: 1.98, 2010: 2.49, 2011: 2.35, 2012: 3.69, 2013: 4.92, 2014: 5.33, 2015: 6.04, 2016: 6.20, 2017: 2.14}
GAAP_REV = {**GAAP_FIRST, 2014: 5.36, 2016: 6.21, 2017: 2.00, 2018: 8.98, 2019: 8.41, 2020: 6.72}
V = {}
# 1. GAAP throughout (the MTM adjustment and every listed item as recurring): each vintage's years at GAAP (as revised from the 8-K of
#    2018-08-23), each Q4 print's year at GAAP, every guide (each excludes them) display only, so the last full year's GAAP EPS stands
f = copy.deepcopy(facts0)
for i in NEWV:
    v = f["history_vintages"][i]
    g = GAAP_FIRST if v["published"] < "2018-08-23" else GAAP_REV
    v["eps_normalized"] = {y: g[int(y)] for y in v["eps_normalized"]}
for p in f["prints"]:
    if p["published"] >= "2018-01-01" and p.get("fy_actual"):
        p["fy_actual"]["eps_normalized"] = p["fy_actual_gaap_eps"]
for g in f["guides"]:
    if g["published"] >= "2018-01-01":
        g["eps_guide"] = None
V["GAAP throughout (the MTM adjustment and the listed items as recurring), every guide display only"] = (f, engine0)
# 2. FY2017 at GAAP ($2.14, then $2.00): the Tax Act charge and the separation costs kept in
f = copy.deepcopy(facts0)
for i in NEWV:
    v = f["history_vintages"][i]
    if "2017" in v["eps_normalized"]:
        v["eps_normalized"]["2017"] = 2.14 if v["published"] < "2018-08-23" else 2.00
next(p for p in f["prints"] if p["quarter"] == "Q4 2017")["fy_actual"]["eps_normalized"] = 2.14
V["FY2017 at GAAP ($2.14, then $2.00 as revised)"] = (f, engine0)
# 3. FY2020 at GAAP ($6.72): the Garrett charges and the separation-related tax benefit kept in
f = copy.deepcopy(facts0)
for i in NEWV:
    v = f["history_vintages"][i]
    if "2020" in v["eps_normalized"]:
        v["eps_normalized"]["2020"] = 6.72
next(p for p in f["prints"] if p["quarter"] == "Q4 2020")["fy_actual"]["eps_normalized"] = 6.72
V["FY2020 at GAAP ($6.72)"] = (f, engine0)
# 4. the 8-K of 2018-08-23 not a vintage: FY2017 stays $7.11 until the Q4 2018 print
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2018-08-23"]
V["the 8-K of 2018-08-23 not a vintage (FY17 $7.11 until the Q4 2018 print)"] = (f, engine0)
# 5. no EPS guide used
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["eps_guide"] = None
V["no EPS guide used: the last full year's EPS"] = (f, engine0)
# 6. no FY2021 EPS guide (the guides that exclude the Garrett equity securities' fair value changes read as unusable)
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if g["fy"] == 2021:
        g["eps_guide"] = None
V["no FY2021 EPS guide (FY20's $7.10 stands through 2021)"] = (f, engine0)
# 7. the Q3 2020 table's EPS row with the listed items ($6.78-6.83) instead of the adjusted row
f = copy.deepcopy(facts0)
next(g for g in f["guides"] if g["doc"] == "Q3 2020 release")["eps_guide"] = [6.78, 6.83]
V["the Q3 2020 guide's EPS with the listed items ($6.78-6.83)"] = (f, engine0)
# 8. the 2020 suspension not encoded: the Q4 2019 guide stands until the Q3 2020 one
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if not g.get("withdrawn")]
V["the 2020 suspension not encoded (the Q4 2019 guide stands to 2020-10-30)"] = (f, engine0)
# 9. BASE on the latest quarter's sales growth
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g["rev_guide_usd_b"] = None
V["BASE on the latest quarter's sales growth, not the fiscal-year sales guide"] = (f, engine0)
# 10. the FY2019 sales guides read as their organic growth ranges (the spun businesses out of the base) on FY18's net sales
f = copy.deepcopy(facts0)
ORG = {"Q4 2018 release": (2, 5), "Q1 2019 release": (3, 6), "Q2 2019 release": (4, 6), "Q3 2019 release": (4, 5)}
for g in f["guides"]:
    if g["doc"] in ORG:
        g["rev_guide_usd_b"] = [round(41.802 * (1 + x / 100), 4) for x in ORG[g["doc"]]]
V["FY2019 BASE at the guides' organic growth (2-5% to 4-5%), not the reported sales on FY18's"] = (f, engine0)
# 11. no guided margin step
f = copy.deepcopy(facts0)
for g in f["guides"]:
    g.pop("seg_margin_guide", None)
V["no guided margin step (the segment margin ranges left out)"] = (f, engine0)
# 12. the spin-off quarters' segment and sales signals n/r (scored at BASE): Q4 2018 to Q3 2019
SPQ = '("Q4 2018", "Q1 2019", "Q2 2019", "Q3 2019")'
e = sig_engine({k: f'(None if LATEST["quarter"] in {SPQ} else {k})' for k in
                ('_f(LATEST["aero_pct"])', '_f(LATEST["acs_pct"])', '_f(LATEST["sales_pct"])')})
V["the spin-off quarters' Aerospace, ACS and net sales signals n/r (Q4 2018-Q3 2019)"] = (facts0, e)
# 13./14. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-17.0", "-13.0", "-16.0", "-650.0", "-2280.0")), ("XBULL", ("18.0", "21.0", "13.0", "150.0", "1130.0"))):
    keys = ('_f(LATEST["aero_pct"])', '_f(LATEST["acs_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["segm_bp"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["ptm_bp"])')
    V[f"every data signal at its {lab} value"] = (facts0, sig_engine(dict(zip(keys, vals))))
B_minus = B.minus_years

base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_hon_1821.json"), "w"), indent=0)
for name, (f, e) in V.items():
    r = classify_all(f, e, "v")
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
# a five-year P/E window (the builder's ten-year cap at five), the facts unchanged
B.minus_years = lambda d, n: B_minus(d, 5 if n == 10 else n)
r = classify_all(facts0, engine0, "v")
B.minus_years = B_minus
c, t, mv, span = diff(base, r)
print(f"a five-year P/E window: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
