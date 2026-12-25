#!/usr/bin/env python3
"""How far each HPQ 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hpq/sens_hpq_2014.py <scratch-out> [variant index ...]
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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
json.dump(base, open(os.path.join(OUT, "main_hpq_2014.json"), "w"), indent=0)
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


UNDO = "    undo = lambda d: math.prod(x[\"yahoo_factor\"][0] / x[\"yahoo_factor\"][1] for x in dists if d < x[\"effective\"])\n"
WIN = "window = [d for d in days if d > minus_years(as_of, 10) and"
FWD = '        fwd = [latest["sales_pct"]] * 2\n'
GAP = ('window = [d for d in window if fy(d) not in excluded]', 'window = [d for d in window if fy(d) not in excluded and fy(d) in eps]')
YOY = "EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]"
copyf = lambda: copy.deepcopy(facts0)
recast = [v for v in facts0["history_vintages"] if v.get("basis") == "continuing operations"]
assert len(recast) == 3

V["the distribution read as a split (Yahoo's factor kept: earlier prices without the enterprise businesses)"] = (
    facts0, engine0, variant((UNDO, "    undo = lambda d: 1.0\n")))
V["one footing: from the recast on, window days of fiscal 2011-2015 priced without the enterprise businesses too"] = (facts0, engine0, variant(
    ("    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n",
     "    pe = {d: px[d][2] / (undo(d) if h.get('basis') == 'continuing operations' and fy(d) > 2010 else 1) / eps[fy(d)] for d in window}\n")))
V["linked bases (the MO encoding): each window day on the EPS with the businesses it then held, growth on fiscal 2011 on only"] = (
    facts0, engine0, variant(
        ("    eps = {**eps_hist, cur_fy: eps_now} ", "    if h.get('basis') == 'continuing operations':\n"
         "        eps_hist = {y: x for y, x in eps_hist.items() if y > 2010}\n        rev = {y: x for y, x in rev.items() if y > 2010}\n"
         "    linked = {2006: 2.18, 2007: 2.68, 2008: 3.25, 2009: 3.14, 2010: 3.69, 2011: 3.32, 2013: 2.62, 2014: 2.62, 2015: 2.48}\n"
         "    eps = {**(eps_hist if h.get('basis') != 'continuing operations' else {**eps_hist, **linked}), cur_fy: eps_now} "),
        ("window = [d for d in window if fy(d) not in excluded]", "window = [d for d in window if fy(d) not in excluded and fy(d) != 2012]")))
V["the FY10-FY11 seam left out of the one-year changes, the two-year runs and the CAGR"] = (facts0, engine0.replace(
    YOY, YOY.replace("if y - 1 in EPS_NORM]", "if y - 1 in EPS_NORM and not (y == 2011 and EPS_NORM[2011] < 2)]")).replace(
    "for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and not (y in (2011, 2012) and EPS_NORM[2011] < 2)]").replace(
    "_CAGR_ALL         = _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]) if len(_FY) > 1 else None",
    "_F0 = 2011 if EPS_NORM.get(2011, 9) < 2 else _FY[0]\n_CAGR_ALL         = _cagr(EPS_NORM[_F0], EPS_NORM[_FY[-1]], _FY[-1] - _F0) if len(_FY) > 1 else None"), B)
f = copyf()
for v in f["history_vintages"]:
    if v.get("basis") == "continuing operations":
        v["pe_window_start"] = "2010-11-01"
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            v[k] = {y: x for y, x in v[k].items() if int(y) > 2010}
V["the history and the window from fiscal 2011 once it is restated (no seam)"] = (f, engine0, B)
V["the P/E window from the distribution on"] = (facts0, engine0, variant(
    ("    window = [d for d in window if fy(d) not in excluded]\n",
     "    window = [d for d in window if fy(d) not in excluded and (not dists or d >= dists[-1]['effective'])]\n")))
f = copyf()
for v in f["history_vintages"]:
    if v.get("basis") == "continuing operations" and "2012" in v["eps_normalized"]:
        v["eps_normalized"].pop("2012")
        v["eps_excluded"] = {"2012": "left out"}
V["fiscal 2012 still left out after the recast ($0.90)"] = (f, engine0, B)
f = copyf()
f["history_vintages"] = [v for v in f["history_vintages"] if "recast" not in v or v["published"] < "2014"]
V["the recast 8-K of April 2016 unused: the FY2016 10-K restates"] = (f, engine0, B)
f = copyf()
for v in f["history_vintages"]:
    if "2012" in v["eps_excluded"]:
        v["eps_excluded"], v["eps_normalized"] = {}, dict(sorted({**v["eps_normalized"], "2012": 4.05}.items()))
V["fiscal 2012 kept at the non-GAAP $4.05 before the recast"] = (f, engine0, B)
V["the outlook for HP Inc. of September 2015 as current EPS on the three dates before the Q4 FY15 release"] = (facts0, engine0, variant(
    ("    # (2014-2017) the separation: what", "    if public(\"distributions\") and public(\"distributions\")[-1][\"effective\"] <= as_of and cur_fy < 2016:\n"
     "        eps_now = 1.60\n    # (2014-2017) the separation: what")))
V["BASE after the Q4 FY15 release on personal systems and printing alone (-14.2%)"] = (facts0, engine0, variant(
    (FWD, '        fwd = [-14.2 if latest["quarter"] == "Q4 FY15" else latest["sales_pct"]] * 2\n')))
V["growth without currency where it stands in for a guide"] = (facts0, engine0, variant((FWD, '        fwd = [float(latest["sales_cc_pct"])] * 2\n')))
f = copyf()
f["fy_guides"] = []
V["no EPS guide used: the last full year's EPS stands"] = (f, engine0, B)
# the releases' non-GAAP EPS (fiscal 2011-2014 without the enterprise businesses: none published, so GAAP) and the non-GAAP ranges
NG = {"2006": 2.38, "2007": 2.93, "2008": 3.62, "2009": 3.85, "2010": 4.58, "2011": 4.88, "2012": 4.05, "2013": 3.56, "2014": 3.74, "2015": 3.59}
NC = {"2015": 1.46, "2016": 1.60, "2017": 1.65}
RNG = {"2013-10-10": (3.55, 3.75), "2013-11-27": (3.55, 3.75), "2014-02-21": (3.60, 3.75), "2014-05-22": (3.63, 3.75), "2014-08-21": (3.70, 3.74), "2014-10-06": (3.70, 3.74),
       "2014-11-26": (3.83, 4.03), "2015-02-25": (3.53, 3.73), "2015-05-22": (3.53, 3.73), "2015-08-21": (3.59, 3.65), "2015-09-16": (1.67, 1.77), "2015-11-25": (1.59, 1.69),
       "2016-02-25": (1.59, 1.69), "2016-05-26": (1.59, 1.65), "2016-06-22": (1.59, 1.65), "2016-08-25": (1.59, 1.62), "2016-10-14": (1.55, 1.65), "2016-11-23": (1.55, 1.65),
       "2017-05-25": (1.59, 1.66), "2017-08-24": (1.63, 1.66), "2017-10-13": (1.74, 1.84), "2017-11-22": (1.75, 1.85)}
f = copyf()
for v in f["history_vintages"]:
    cont = v.get("basis") == "continuing operations"
    if not cont:
        v["eps_excluded"] = {}
        v["eps_normalized"]["2012"] = 4.05
    v["eps_normalized"] = {y: (NC.get(y, x) if cont and int(y) > 2010 else NG.get(y, x)) for y, x in sorted(v["eps_normalized"].items())}
for p in f["prints"]:
    if "fy_actual" in p:
        y = str(p["fy_actual"]["fy"])
        p["fy_actual"]["eps_normalized"] = NC[y] if int(y) > 2015 else NG[y]
for g in f["fy_guides"]:
    if g["published"] in RNG and not (g["published"] == "2014-10-06" and g["fy"] == 2015):
        g["eps_range"] = list(RNG[g["published"]])
V["the releases' non-GAAP EPS and ranges"] = (f, engine0, B)
b_ = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(b_) == 1
V["no net buyback in BASE"] = (facts0, engine0.replace(b_, "BUYBACK           = 0.0"), B)
SIG = ('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])', 'float(LATEST["inventory_gap_pp"])',
       'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])')
for lab, inv in (("BEAR", 22.0), ("XBULL", -24.0)):                     # the three prints whose inventory growth is n/r
    f = copyf()
    V[f"the n/r inventory signal at its {lab} value"] = (f, engine0, variant(
        ('INV_NR = [(\'float(LATEST["inventory_gap_pp"])\', "None")', f'INV_NR = [(\'float(LATEST["inventory_gap_pp"])\', "{inv}")')))
for lab, vals in (("BEAR", ("-25.0", "-450.0", "20.0", "22.0", "-320.0")), ("XBULL", ("29.0", "90.0", "-10.0", "-24.0", "580.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index('(THEME_SIGNAL_NAME, "/4"')
    blk = e[i0:i1]
    for key, val in zip(SIG, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], variant(('INV_NR = [(\'float(LATEST["inventory_gap_pp"])\', "None"), ', "INV_NR = [")))
V["a five-year P/E window"] = (facts0, engine0, variant((WIN, WIN.replace("10)", "5)"))))
V["a three-year P/E window"] = (facts0, engine0, variant((WIN, WIN.replace("10)", "3)"))))
f = copyf()
for v in f["history_vintages"]:
    for k in YRS:
        v[k].pop("2005", None)
V["fiscal 2005 excluded too (its days leave the window)"] = (f, engine0, variant(GAP))
V = {k: x for i, (k, x) in enumerate(V.items()) if not only or str(i) in only}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v" + "".join(only), mod)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
