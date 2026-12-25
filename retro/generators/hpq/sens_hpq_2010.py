#!/usr/bin/env python3
"""How far each HPQ 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hpq/sens_hpq_2010.py <scratch-out> [variant index ...]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT, only = sys.argv[1], sys.argv[2:]      # a subset of the variants by index, so they can run in parallel
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hpq as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("HPQ"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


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


base = classify_all(facts0, engine0, "main" + "".join(only))
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_hpq_2010.json"), "w"), indent=0)
V = {}
YRS = ("eps_normalized", "revenue_usd_b", "diluted_shares_m")
src = open(B.__file__, encoding="utf-8").read()


def variant(*changes):
    t = src
    for old, new in changes:
        assert t.count(old) == 1, old
        t = t.replace(old, new)
    m = types.ModuleType("build_hpq_variant")
    m.__file__ = B.__file__
    exec(compile(t, B.__file__, "exec"), m.__dict__)
    return m


GAP = ('window = [d for d in window if fy(d) not in excluded]', 'window = [d for d in window if fy(d) not in excluded and fy(d) in eps]')
NG = {"2006": 2.38, "2007": 2.93, "2008": 3.62, "2009": 3.85, "2010": 4.58, "2011": 4.88, "2012": 4.05, "2013": 3.56}      # the releases' non-GAAP EPS
# the non-GAAP range (or bound, read as a point) beside each fiscal-year GAAP guide, by its date
RNG = {"2009-09-25": (4.20, 4.30), "2009-11-12": (4.25, 4.35), "2009-11-24": (4.25, 4.35), "2010-02-18": (4.37, 4.44), "2010-05-19": (4.45, 4.50),
       "2010-08-09": (4.49, 4.51), "2010-08-20": (4.49, 4.51), "2010-09-29": (5.05, 5.15), "2010-11-23": (5.16, 5.26), "2011-02-23": (5.20, 5.28),
       "2011-05-17": (5.00, 5.00), "2011-08-19": (4.82, 4.86), "2011-11-22": (4.00, 4.00), "2012-02-23": (4.00, 4.00), "2012-05-24": (4.05, 4.10),
       "2012-08-23": (4.05, 4.07), "2012-10-03": (3.40, 3.60), "2012-11-20": (3.40, 3.60), "2013-02-22": (3.40, 3.60), "2013-05-23": (3.50, 3.60),
       "2013-08-22": (3.53, 3.57), "2013-10-10": (3.55, 3.75), "2013-11-27": (3.55, 3.75)}


def fy12(f, eps):
    """FY2012 in the EPS history at a figure."""
    for v in f["history_vintages"]:
        if "2012" in v["eps_excluded"]:
            v["eps_excluded"] = {}
            v["eps_normalized"] = dict(sorted({**v["eps_normalized"], "2012": eps}.items()))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == 2012:
            a["eps_normalized"] = eps
    return f


V["FY2012 kept at the non-GAAP $4.05"] = (fy12(copy.deepcopy(facts0), 4.05), engine0, B)
# FY2012 without its listed charges other than amortization: the non-GAAP $4.05 less the year's amortization of $1,784M before taxes at the
# 10-K's 1,984M shares, no tax effect taken: derived here only, a floor (about $3.15)
V["FY2012 kept at a derived $3.15 (amortization left in)"] = (fy12(copy.deepcopy(facts0), 3.15), engine0, B)
f = copy.deepcopy(facts0)                                  # FY2012 takes the years before it: the first kept year after it is FY2013
V["FY2012 takes the years before it from the Q4 FY13 print"] = (f, engine0, variant(
    ("    excluded = {int(k): v for k, v in h[\"eps_excluded\"].items()}\n",
     "    excluded = {int(k): v for k, v in h[\"eps_excluded\"].items()}\n    if 2012 in excluded and last_fy > 2012:\n"
     "        eps_hist, rev, shares = ({y: x for y, x in t.items() if y > 2012} for t in (eps_hist, rev, shares))\n"
     "        h[\"pe_window_start\"] = \"2012-11-01\"\n")))
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in YRS:
        v[k].pop("2005", None)
V["FY2005 excluded too (its days leave the window)"] = (f, engine0, variant(GAP))
f = fy12(copy.deepcopy(facts0), 4.05)
for v in f["history_vintages"]:
    v["eps_normalized"].update({y: x for y, x in NG.items() if y in v["eps_normalized"]})
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = NG[str(p["fy_actual"]["fy"])]
for g in f["fy_guides"]:
    if g["published"] in RNG:
        for k in ("eps_bound", "eps_loss_range"):
            g.pop(k, None)
        g["eps_range"] = list(RNG[g["published"]])
V["the releases' non-GAAP EPS from FY2006 on, and their ranges"] = (f, engine0, B)
f = copy.deepcopy(facts0)
for g in f["fy_guides"]:
    if "eps_bound" in g:
        g["eps_range"] = [g.pop("eps_bound")] * 2
V["'at least $4.27' read as a point"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["fy_guides"] = [g for g in f["fy_guides"] if "eps_loss_range" not in g]
V["the guided loss dropped: $2.25-$2.30 stands"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["fy_guides"] = []
V["no EPS guide used: the last full year's EPS stands"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["guides"] = []
V["no revenue guide used: the latest quarter's growth"] = (f, engine0, B)
V["growth without currency where it stands in for a guide"] = (facts0, engine0, variant(
    ('        fwd = [latest["sales_pct"]] * 2\n', '        fwd = [float(latest["sales_cc_pct"] if latest["sales_cc_pct"] is not None else -6)] * 2\n')))
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] != "2010-08-09"]
f["fy_guides"] = [g for g in f["fy_guides"] if g["published"] != "2010-08-09"]
V["the preliminary-results 8-K of August 2010 unused"] = (f, engine0, B)
f = copy.deepcopy(facts0)
f["history_vintages"] = [v for v in f["history_vintages"] if "recast" not in v]
f["print_revisions"], f["dividends"] = [], []
V["the segment recast, the print revision and the dividend increases unused"] = (f, engine0, B)
b_ = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(b_) == 1
V["no net buyback in BASE"] = (facts0, engine0.replace(b_, "BUYBACK           = 0.0"), B)
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-25.0", "-450.0", "20.0", "22.0", "-320.0")), ("XBULL", ("29.0", "90.0", "-10.0", "-24.0", "580.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])',
                         'float(LATEST["inventory_gap_pp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
old = "window = [d for d in days if d > minus_years(as_of, 10) and"
V["a five-year P/E window"] = (facts0, engine0, variant((old, old.replace("10)", "5)"))))
V["a three-year P/E window"] = (facts0, engine0, variant((old, old.replace("10)", "3)"))))
# the operating-margin signal at BASE where an impairment or its base year distorts it (Q4 FY11, Q3 FY12-Q4 FY13)
f = copy.deepcopy(facts0)
key = 'float(LATEST["op_margin_bp"])'
assert engine0.count(key) == 1
V["the operating-margin signal at BASE when a quarter holds an impairment or is compared with one"] = (facts0, engine0.replace(
    key, '(0.0 if LATEST["quarter"] in ("Q4 FY11", "Q3 FY12", "Q4 FY12", "Q3 FY13", "Q4 FY13") else float(LATEST["op_margin_bp"]))'), B)
V = {k: x for i, (k, x) in enumerate(V.items()) if not only or str(i) in only}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v" + "".join(only), mod)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
