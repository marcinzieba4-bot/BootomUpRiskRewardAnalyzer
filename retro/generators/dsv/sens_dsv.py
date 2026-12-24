#!/usr/bin/env python3
"""How far each DSV 2008-2009 judgement call moves the classes: rebuild the 101 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/rho/sens_dsv.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_dsv as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("DSV.CO"), B.load_series("^GSPC")
dates = B.weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 101
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_dsv with passages of its source replaced (the module on disk is untouched): variant_module(old, new, ...)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in zip(pairs[::2], pairs[1::2]):
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_dsv_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B, raw=raw):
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


base = classify_all(facts0, engine0, "main" + os.environ.get("PART", "0/1")[0])
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_dsv.json"), "w"), indent=0)
V = {}


W = "if d > minus_years(as_of, 10)"
FY = "    fy = lambda d: min(fiscal_year(d), cur_fy)     # a day past the last guided year keeps that year's EPS"
PG = 'and p["published"] <= as_of'


def older(f, eps, y0=None):
    """the history taken back before 2005: reported EPS per share of DKK 1 (basic to 2003, Danish GAAP) with their revenue; shares stay from 2005"""
    rev = {1997: 1.416, 1998: 2.694, 1999: 3.643, 2000: 4.371, 2002: 17.933, 2003: 17.676, 2004: 18.092}
    for v in f["history_vintages"]:
        v["eps_normalized"] = {**{str(y): e for y, e in eps.items() if y > max(map(int, v["eps_normalized"])) - 10}, **v["eps_normalized"]}
        v["revenue_dkk_b"] = {**{str(y): rev[y] for y in eps if y > max(map(int, v["revenue_dkk_b"])) - 10}, **v["revenue_dkk_b"]}
        v["pe_window_start"] = y0
    return f


def fwd(f, fn):
    for g in f["guides"]:
        fn(g)
    return f


OLD = {1997: 0.43, 1998: 0.48, 1999: 0.71, 2000: 0.90, 2002: 1.66, 2003: 1.52}      # 21.4 and 24.2 per DKK 10; 7.1, 9.0, 16.6 and 15.2 per DKK 2 (AR 1998/99, 2003, 2006)
YEARS = "    window = [d for d in days if d > minus_years(as_of, 10) and (not h[\"pe_window_start\"] or d >= h[\"pe_window_start\"])]"
ALL = variant_module(FY, "    fy = lambda d: 2000 if d < '2000-08-01' else min(fiscal_year(d), cur_fy)", YEARS,
                     "    window = [d for d in days if d > minus_years(as_of, 10) and fy(d) in eps and not '2000-08-01' <= d < '2002-01-01']")
V["the full history from 1997 (without the 17 months to 2001 and without 2004)"] = (older(copy.deepcopy(facts0), OLD), engine0, ALL)
V["2004 kept at the reported 5.39 (history and window from 2004)"] = (older(copy.deepcopy(facts0), {2004: 5.39}, "2004-01-01"), engine0, B)
f = copy.deepcopy(facts0)
ADJ = {"2005": 3.36, "2006": 4.5, "2007": 5.8, "2008": 6.1}      # the company's adjusted diluted EPS (annual reports 2006 to 2008)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: ADJ[y] for y in v["eps_normalized"]}
f["np_guides"] = []
V["the company's adjusted EPS, last full year standing"] = (f, engine0, B)
g_ = copy.deepcopy(facts0)
g_["np_guides"] = []
V["the last full year's EPS stands throughout (the first build)"] = (g_, engine0, B)
g_ = copy.deepcopy(facts0)
for n in g_["np_guides"]:
    if not n["shareholders_m"]:
        n.update(shareholders_m=round(n["total_m"] * 493 / 500, 1))
        n["eps"] = round(n["shareholders_m"] / n["shares_m"], 3)
V["the 2009 budget's minority share (7M of 500M) deducted from the 400M and 300M"] = (g_, engine0, B)
g_ = copy.deepcopy(facts0)
for n in g_["np_guides"]:
    if n["total_m"] == 300:
        n.update(shares_m=200.078, eps=round(300 / 200.078, 3))
V["the nine-month report's period shares (200.078M) in place of the quarter's"] = (g_, engine0, B)
g_ = copy.deepcopy(facts0)
g_["np_guides"] = [n for n in g_["np_guides"] if n["shareholders_m"]]
V["the 400M and 300M left out, their minority share not being printed (the second build)"] = (g_, engine0, B)
g_ = copy.deepcopy(facts0)
g_["np_guides"] = [n for n in g_["np_guides"] if n["fy"] != 2007]
V["the 2007 net profit budget ended by the raised outlook of October 2007"] = (g_, engine0, B)
V["the company's adjusted EPS, with its outlook for the current year (6.1 for 2008, 5.2 for 2009)"] = (f, engine0, variant_module(
    "    eps_now = eps_hist[last_fy]                    # the last full year's EPS stands (the rollover rule), unless a net profit outlook is in force", "    eps_now = {2008: 6.1, 2009: 5.2}.get(cur_fy, eps_hist[last_fy])"))
V["a three-year P/E window"] = (facts0, engine0, variant_module(W, "if d > minus_years(as_of, 3)"))
V["the year's outlook in place of the quarter budgets"] = (fwd(copy.deepcopy(facts0), lambda g: g.update(quarter=None)), engine0, B)


def organic(g):
    if g["year_m"][0] == 44014:
        g.update(year_pct=[-9.4, -9.4])


NOCHECK = ("        check_guide(g)\n", "        pass\n")
V["2009's outlook as DSV states it, -9.4% without acquisitions and currencies (2009-03-25 to 2009-07-24)"] = (fwd(copy.deepcopy(facts0), organic), engine0, variant_module(*NOCHECK))
V["no guided margin step"] = (fwd(copy.deepcopy(facts0), lambda g: g.update(margin=None)), engine0, B)
AMT = {"2007-10-31": 5.3, "2009-04-29": 4.5, "2009-07-31": 4.6, "2009-10-30": 4.8}      # guided profit before special items / guided revenue
V["a margin step derived from the two guided amounts where none is stated"] = (fwd(copy.deepcopy(facts0), lambda g: g.update(margin=AMT.get(g["published"], g["margin"]), margin_words=g["margin_words"] or "derived")), engine0, B)
V["BASE at 0% revenue growth"] = (fwd(copy.deepcopy(facts0), lambda g: g.update(year_pct=[0.0, 0.0], quarter=None)), engine0, variant_module(*NOCHECK))
e = engine0.replace('"BASE":  FWD_MID + MARGIN_CONTRIB + BUYBACK,', '"BASE":  FWD_MID + MARGIN_CONTRIB,')
assert e != engine0
V["no net buyback in BASE"] = (facts0, e, B)
f = copy.deepcopy(facts0)      # the quarter alone: the year to date less the report before, in both columns
for a, b in zip(facts0["prints"], f["prints"]):
    if a["q"] > 1 and a["quarter"] != "Q2 2007":
        pr = next(p for p in facts0["prints"] if (p["fy"], p["q"]) == (a["fy"], a["q"] - 1))
        for n in ("group", "road", "airsea"):
            for k in ("sales", "gross", "ebita"):
                b["raw"][n][k] = [a["raw"][n][k][x] - pr["raw"][n][k][x] for x in (0, 1)]
        g = b["raw"]["group"]
        m = lambda k: [g[k][x] / g["sales"][x] * 100 for x in (0, 1)]
        b.update(sales_b=round(g["sales"][0] / 1000, 3), sales_pct=B.growth(g["sales"]), op_margin=round(m("ebita")[0], 2), op_margin_bp=round((m("ebita")[0] - m("ebita")[1]) * 100, 1),
                 gross_margin=round(m("gross")[0], 2), gross_margin_bp=round((m("gross")[0] - m("gross")[1]) * 100, 1), road_pct=B.growth(b["raw"]["road"]["ebita"]),
                 airsea_pct=B.growth(b["raw"]["airsea"]["ebita"]))
V["the signals on the quarter alone (the year to date less the report before)"] = (f, engine0, B)
V["Yahoo's rows without volume kept"] = (facts0, engine0, variant_module("    check_price_basis(facts, px, as_of)\n", ""), B._load_series("DSV.CO"))
for lab, vals in (("BEAR", ("-39.0", "-720.0", "0.0", "12.0", "-230.0")), ("XBULL", ("90.0", "50.0", "32.0", "41.0", "180.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["sales_pct"])', 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])', '_f(LATEST["road_pct"])',
                         '_f(LATEST["airsea_pct"])', 'float(LATEST["gross_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
PART = [int(x) for x in os.environ.get("PART", "0/1").split("/")]      # PART=k/n runs every nth variant (independent parts)
for name, (f, e, m, *rest) in list(V.items())[PART[0]::PART[1]]:
    r = classify_all(f, e, f"v{PART[0]}", m, *rest)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
if PART[0] == 0:                                   # the refused dates, had they been built on the outlook before
    m = variant_module("known < u[\"published\"] <= as_of", "False")
    dates = [d for d in B._weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"] + facts0["unreached_prints"]) if d not in dates]
    r = classify_all(facts0, engine0, "refused", m)
    print(f"the {len(dates)} refused dates on the outlook before: {r}")
