#!/usr/bin/env python3
"""How far each HPQ 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hpq/sens_hpq_2018.py <scratch-out> [variant index ...]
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
json.dump(base, open(os.path.join(OUT, "main_hpq_2018.json"), "w"), indent=0)
V = {}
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
YOY = "EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]"
copyf = lambda: copy.deepcopy(facts0)
cont = lambda f: [v for v in f["history_vintages"] if v.get("basis") == "continuing operations"]


def without(year, note="left out"):
    """The fact sheet with one fiscal year out of the EPS history, from its Q4 release on."""
    f = copyf()
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == year:
            p["fy_actual"].update(eps_normalized=None, excluded_note=note)
    for v in cont(f):
        if str(year) in v["eps_normalized"]:
            v["eps_normalized"].pop(str(year))
            v["eps_excluded"] = {**v["eps_excluded"], str(year): note}
    return f


def restated(eps, ranges=None):
    """The fact sheet with other EPS figures for some fiscal years (and other ranges, by publication date)."""
    f = copyf()
    for v in cont(f):
        v["eps_normalized"] = {y: eps.get(y, x) for y, x in v["eps_normalized"].items()}
    for p in f["prints"]:
        if str(p.get("fy_actual", {}).get("fy")) in eps and p["fy_actual"]["fy"] > 2015:
            p["fy_actual"]["eps_normalized"] = eps[str(p["fy_actual"]["fy"])]
    for g in f["fy_guides"]:
        if ranges and g["published"] in ranges:
            g["eps_range"] = list(ranges[g["published"]])
    return f


V["the distribution read as a split (Yahoo's factor kept: earlier prices without the enterprise businesses)"] = (
    facts0, engine0, variant((UNDO, "    undo = lambda d: 1.0\n")))
V["the P/E window from the distribution on"] = (facts0, engine0, variant(
    ("    window = [d for d in window if fy(d) not in excluded]\n",
     "    window = [d for d in window if fy(d) not in excluded and (not dists or d >= dists[-1]['effective'])]\n")))
V["one footing: window days of fiscal 2011-2015 priced without the enterprise businesses too"] = (facts0, engine0, variant(
    ("    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n",
     "    pe = {d: px[d][2] / (undo(d) if fy(d) > 2010 else 1) / eps[fy(d)] for d in window}\n")))
V["linked bases (the MO encoding): each window day on the EPS with the businesses it then held, growth on fiscal 2011 on only"] = (
    facts0, engine0, variant(
        ("    eps = {**eps_hist, cur_fy: eps_now} ", "    eps_hist = {y: x for y, x in eps_hist.items() if y > 2010}\n    rev = {y: x for y, x in rev.items() if y > 2010}\n"
         "    linked = {2008: 3.25, 2009: 3.14, 2010: 3.69, 2011: 3.32, 2013: 2.62, 2014: 2.62, 2015: 2.48}\n"
         "    eps = {**eps_hist, **linked, cur_fy: eps_now} "),
        ("window = [d for d in window if fy(d) not in excluded]", "window = [d for d in window if fy(d) not in excluded and fy(d) != 2012]")))
V["the FY10-FY11 seam left out of the one-year changes, the two-year runs and the CAGR"] = (facts0, engine0.replace(
    YOY, YOY.replace("if y - 1 in EPS_NORM]", "if y - 1 in EPS_NORM and y != 2011]")).replace(
    "for y in _FY[1:] if y - 2 in EPS_NORM]", "for y in _FY[1:] if y - 2 in EPS_NORM and y not in (2011, 2012)]").replace(
    "_CAGR_ALL         = _cagr(EPS_NORM[_FY[0]], EPS_NORM[_FY[-1]], _FY[-1] - _FY[0]) if len(_FY) > 1 else None",
    "_F0 = max(2011, _FY[0])\n_CAGR_ALL         = _cagr(EPS_NORM[_F0], EPS_NORM[_FY[-1]], _FY[-1] - _F0) if len(_FY) > 1 else None"), B)
f = copyf()
for v in cont(f):
    v["pe_window_start"] = "2010-11-01"
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
        v[k] = {y: x for y, x in v[k].items() if int(y) > 2010}
V["the history and the window from fiscal 2011 (no seam)"] = (f, engine0, B)
V["fiscal 2018 left out from its release on (the mirror test on the 10-K's gross $2.8 billion)"] = (without(2018), engine0, B)
V["fiscal 2021 left out from its release on (the Oracle proceeds)"] = (without(2021), engine0, B)
V["fiscal 2018 and 2021 at the non-GAAP $2.02 and $3.79, every other year GAAP"] = (restated({"2018": 2.02, "2021": 3.79}), engine0, B)
NG = {"2015": 1.46, "2016": 1.60, "2017": 1.65, "2018": 2.02, "2019": 2.24, "2020": 2.28, "2021": 3.79}
RNG = {"2017-10-13": (1.74, 1.84), "2017-11-22": (1.75, 1.85), "2018-02-23": (1.90, 2.00), "2018-05-30": (1.97, 2.02), "2018-08-24": (2.00, 2.03), "2018-10-04": (2.12, 2.22),
       "2018-11-30": (2.12, 2.22), "2019-02-28": (2.12, 2.22), "2019-05-24": (2.14, 2.21), "2019-08-23": (2.18, 2.22), "2019-10-04": (2.22, 2.32), "2019-11-27": (2.24, 2.32),
       "2020-02-25": (2.33, 2.43), "2020-08-28": (2.16, 2.20), "2021-02-25": (3.15, 3.25), "2021-05-28": (3.40, 3.50), "2021-08-27": (3.69, 3.75), "2021-10-21": (4.07, 4.27),
       "2021-11-24": (4.07, 4.27)}
V["the releases' non-GAAP EPS from fiscal 2015 on, and the non-GAAP ranges"] = (restated(NG, RNG), engine0, B)
V["fiscal 2018's guided year on the non-GAAP range too, with fiscal 2018 at $2.02 (the tax items out of the year throughout)"] = (
    restated({"2018": 2.02}, {k: x for k, x in RNG.items() if "2018-02" <= k <= "2018-09"}), engine0, B)
f = copyf()
f["fy_guides"] = [g for g in f["fy_guides"] if "withdrawn" not in g]
V["the withdrawal of May 2020 ignored ($2.08 stands)"] = (f, engine0, B)
V["the days of the Xerox proposal (2019-12-13 to 2020-04-07) left out of the P/E window"] = (facts0, engine0, variant(
    ("    window = [d for d in window if fy(d) not in excluded]\n",
     "    window = [d for d in window if fy(d) not in excluded and (d == as_of or not '2019-12-13' <= d <= '2020-04-07')]\n")))
V["growth without currency where it stands in for a guide"] = (facts0, engine0, variant((FWD, '        fwd = [float(latest["sales_cc_pct"])] * 2\n')))
f = copyf()
f["fy_guides"] = []
V["no EPS guide used: the last full year's EPS stands"] = (f, engine0, B)
b_ = "BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0"
assert engine0.count(b_) == 1
V["no net buyback in BASE"] = (facts0, engine0.replace(b_, "BUYBACK           = 0.0"), B)
SIG = ('float(LATEST["sales_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["opex_gap_pp"])', 'float(LATEST["inventory_gap_pp"])',
       'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])')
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
V = {k: x for i, (k, x) in enumerate(V.items()) if not only or str(i) in only}
for name, (f, e, mod) in V.items():
    r = classify_all(f, e, "v" + "".join(only), mod)
    json.dump(r, open(os.path.join(OUT, f"variant_{len(name)}_{name[:24].replace(' ', '_')}.json"), "w"), indent=0)      # for findings_tables_1821.py --split
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
