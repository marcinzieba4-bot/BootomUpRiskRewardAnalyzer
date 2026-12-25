#!/usr/bin/env python3
"""How far each HPQ 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/hpq/sens_hpq_2022.py <scratch-out> [variant index ...]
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
dates = weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
json.dump(base, open(os.path.join(OUT, "main_hpq_2022.json"), "w"), indent=0)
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
V["linked bases (the MO encoding): each window day on the EPS with the businesses it then held"] = (
    facts0, engine0, variant(
        ("    eps = {**eps_hist, cur_fy: eps_now} ", "    linked = {2011: 3.32, 2013: 2.62, 2014: 2.62, 2015: 2.48}\n"
         "    eps = {**{y: x for y, x in all_eps.items() if y < cur_fy}, **eps_hist, cur_fy: eps_now} "),
        ("    pe = {d: px[d][2] / eps[fy(d)] for d in window}\n",
         "    pe = {d: px[d][2] / (linked.get(fy(d), eps[fy(d)]) if dists and d < dists[-1]['effective'] else eps[fy(d)]) for d in window}\n"),
        ("    eps_hist, rev, shares = keep(", "    all_eps = {int(k): v for k, v in h['eps_normalized'].items()}\n    eps_hist, rev, shares = keep("),
        ("window = [d for d in window if fy(d) not in excluded]", "window = [d for d in window if fy(d) not in excluded and fy(d) != 2012]")))
V["fiscal 2018 left out from its release on (the mirror test on the 10-K's gross $2.8 billion)"] = (without(2018), engine0, B)
V["fiscal 2021 left out from its release on (the Oracle proceeds)"] = (without(2021), engine0, B)
f = without(2018)
for p in f["prints"]:
    if p.get("fy_actual", {}).get("fy") == 2021:
        p["fy_actual"].update(eps_normalized=None, excluded_note="left out")
for v in cont(f):
    if "2021" in v["eps_normalized"]:
        v["eps_normalized"].pop("2021")
        v["eps_excluded"] = {**v["eps_excluded"], "2021": "left out"}
V["fiscal 2018 and 2021 both left out"] = (f, engine0, B)
V["fiscal 2018 and 2021 at the non-GAAP $2.02 and $3.79, every other year GAAP"] = (restated({"2018": 2.02, "2021": 3.79}), engine0, B)
# the releases' own non-GAAP figures as first published; the FY2023 release gives fiscal 2022 as revised
NG = {"2015": 1.46, "2016": 1.60, "2017": 1.65, "2018": 2.02, "2019": 2.24, "2020": 2.28, "2021": 3.79, "2022": 4.08, "2023": 3.28, "2024": 3.38, "2025": 3.12, "2026": 3.33}
RNG = {"2021-10-21": (4.07, 4.27), "2021-11-24": (4.07, 4.27), "2022-03-01": (4.18, 4.38), "2022-06-01": (4.24, 4.38), "2022-08-31": (4.02, 4.12), "2022-11-23": (3.20, 3.60),
       "2023-03-01": (3.20, 3.60), "2023-05-31": (3.30, 3.50), "2023-08-30": (3.23, 3.35), "2023-10-11": (3.25, 3.65), "2023-11-22": (3.25, 3.65), "2024-02-29": (3.25, 3.65),
       "2024-05-30": (3.30, 3.60), "2024-08-29": (3.35, 3.45), "2024-11-27": (3.45, 3.75), "2025-02-28": (3.45, 3.75), "2025-05-29": (3.00, 3.30), "2025-11-26": (2.90, 3.20),
       "2026-02-04": (2.90, 3.20), "2026-02-25": (2.90, 3.20), "2026-05-28": (2.90, 3.10), "2026-08-27": (3.19, 3.29), "2026-11-25": (3.15, 3.45)}
f = restated(NG, RNG)
for g in f["fy_guides"]:
    if g.pop("nongaap_only", None):
        g.pop("reason")
        g["eps_range"] = [3.15, 3.45]
assert {g["published"] for g in f["fy_guides"] if g["published"] > "2021-10-01"} <= set(RNG)
V["the releases' non-GAAP EPS from fiscal 2015 on, and the non-GAAP ranges"] = (f, engine0, B)
f = copyf()
for g in f["fy_guides"]:
    if g.pop("nongaap_only", None):
        g.pop("reason")
        g["eps_range"] = [2.40, 2.70]
V["fiscal 2027 at the non-GAAP range less the $0.75 the release excludes"] = (f, engine0, B)
f = copyf()
for g in f["fy_guides"]:
    if g["published"] == "2026-02-25":
        g["eps_range"] = [2.47, 2.47]
V["the lower end of the fiscal 2026 range from February 2026 ($2.47)"] = (f, engine0, B)
f = copyf()
f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2023-09-12"]
V["the 10-K/A of September 2023 unused until the FY2023 10-K"] = (f, engine0, B)
f = copyf()
for p in f["prints"]:
    if p["quarter"] in ("Q3 FY26", "Q4 FY26") and "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = 2.36
for v in cont(f):
    if "2026" in v["eps_normalized"]:
        v["eps_normalized"]["2026"] = 2.36
for g in f["fy_guides"]:
    if g["published"] == "2026-08-27":
        g["eps_range"] = [2.33, 2.43]
V["the tariff refunds taken out of fiscal 2026 ($0.26, and $0.19 of its range)"] = (f, engine0, B)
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
    json.dump(r, open(os.path.join(OUT, f"variant_{len(name)}_{name[:24].replace(' ', '_').replace('/', '-')}.json"), "w"), indent=0)      # for findings_tables_2226.py --split
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
