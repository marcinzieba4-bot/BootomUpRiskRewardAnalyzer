#!/usr/bin/env python3
"""How far each MDLZ 2010-2013 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The method of sens_mdlz.py (2008-2009).

    python3 retro/generators/mdlz/sens_mdlz_2010.py <scratch-out> [k/n]
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SHARD = sys.argv[2] if len(sys.argv) > 2 else "0/1"
OUT = os.path.join(sys.argv[1], SHARD.replace("/", "_"))
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_mdlz as B  # noqa: E402
import retro_tool as T  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series("MDLZ"), B.load_series("^GSPC")
dates = [d for d in B.weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"]) if not B.gate(d, facts0)]
assert len(dates) == 208
tax = T.load_taxonomy()


def variant(*pairs):
    """A copy of build_mdlz with some lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, (src.count(old), old)
        src = src.replace(old, new)
    m = types.ModuleType("build_mdlz_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, mod=B):
    shutil.rmtree(OUT, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, OUT)
            g = runpy.run_path(os.path.join(OUT, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


V = {}
F = lambda: copy.deepcopy(facts0)
WIN = 'eps_of = lambda d: k_eps[min(fiscal_year(d), max(k_eps))] if d < since else own[fy(d)]'
WLINE = '    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n'
SCALE = 'k[d] = (y0, v[d][y0] / kv[d][y0])'
MIXWIN = (WIN, 'eps_of = lambda d: own[fy(d)] if fy(d) in own else k_eps[fy(d)]')
DROP = (WLINE, WLINE + '    window = [d for d in window if not (dist and d[:4] in h["eps_excluded"] and d[:4] >= "2009")]\n')
NOSCALE = (SCALE, "k[d] = (y0, 1.0)")
# 1. the seam of ABT, SO and HON: each year from the latest filing that reports it (a distorted year's own days leave the window)
V["the seam: P/E window on mixed bases"] = (facts0, engine0, variant(MIXWIN, DROP))
V["the seam: growth on mixed bases"] = (facts0, engine0, variant(NOSCALE))
V["the seam: both"] = (facts0, engine0, variant(MIXWIN, DROP, NOSCALE))
V["the window from the spin-off only"] = (facts0, engine0, variant((WLINE, WLINE + '    window = [d for d in window if not dist or d >= dist["effective"]]\n')))
V["the January to September 2012 days left out once spun off"] = (facts0, engine0, variant(
    (WLINE, WLINE + '    window = [d for d in window if not (dist and d[:4] == "2012" and d < dist["effective"])]\n')))
# 2. the years distorted on the share's basis kept
f = F()
for v in f["history_vintages"]:
    for y, x in v["eps_excluded"].items():
        v["eps_normalized"][y] = x["eps"]
        v["eps_sources"][y] = v["sources"][0]
        v["op_margins"].setdefault(y, 0.0)
    v["eps_excluded"] = {}
V["FY2008 and FY2010 kept without the grocery business"] = (f, engine0, B)
f = F()
for v in f["history_vintages"]:
    if "2010" in v["eps_excluded"]:
        x = v["eps_excluded"].pop("2010")
        v["eps_normalized"]["2010"], v["eps_sources"]["2010"] = x["eps"], v["sources"][0]
V["FY2010 alone kept (FY2008 out)"] = (f, engine0, B)
f = F()
for v in f["history_vintages"]:
    if v["published"] == "2012-10-08":
        v["eps_normalized"]["2011"] = 1.02
V["FY2011 at the printed pro forma $1.02"] = (f, engine0, B)
# 3. the company's EPS without listed items (Operating or Adjusted EPS)


def op_guides(f):
    for g in f["guides"]:
        if g["kind"] == "op_eps":
            g.update(kind="eps", eps_guide=g["level"])
            g.pop("why"), g.pop("level")
    return f


V["Operating EPS guides for the current year, GAAP history"] = (op_guides(F()), engine0, B)
f = op_guides(F())
KEX = {"2004": 1.82, "2005": 1.88, "2006": 1.94, "2007": 1.67, "2008": 1.81, "2009": 1.93, "2010": 2.02, "2011": 2.29}
SEX = {"2010": 1.06, "2011": 1.38, "2012": 1.39}     # the FY2012 10-K; FY2009 without the grocery business has no such figure
for v in f["history_vintages"]:
    if v.get("basis") == "snacks":
        v["eps_normalized"], v["eps_excluded"] = {y: e for y, e in SEX.items() if y <= "20" + v["fy_label"][2:]}, {}
        v["eps_sources"] = {y: v["sources"][0] for y in v["eps_normalized"]}
    elif v.get("basis"):
        v["eps_normalized"].update({y: e for y, e in KEX.items() if y in v["eps_normalized"]})
for p in f["prints"]:
    if "fy_actual" in p and p["fy"] >= 2009:
        p["fy_actual"]["eps"] = {**KEX, "2012": 1.39}[str(p["fy"])]
for r in f["restatements"]:
    if r["published"] == "2011-02-11":
        r["eps"] = {"2009": 1.93}
V["Operating EPS for the history and the guides"] = (f, engine0, B)


def points(f, kinds):
    for g in f["guides"]:
        if g["kind"] in kinds and g["published"] >= "2010":
            g.update({"eps_bound": dict(kind="eps", eps_guide=[g["level"]] * 2), "org_bound": dict(kind="fy_org", org_pct=[g["level"]] * 2)}[g["kind"]])
            for k in ("why", "level", "ex_items"):
                g.pop(k, None)
    return f


V["the EPS bounds as points"] = (points(F(), ("eps_bound",)), engine0, B)
V["the organic bounds as points"] = (points(F(), ("org_bound",)), engine0, B)
f = F()
f["guides"] = [g for g in f["guides"] if g["kind"] not in ("fy_org", "org_bound")]
V["no organic guide (the latest quarter's organic growth)"] = (f, engine0, B)
f = F()
for g in f["guides"]:
    if g["kind"] == "fy_org" and g["org_pct"] == [5, 7]:
        g["org_pct"] = [5, 5]
V["the 'low end of 5 to 7 percent' as 5%"] = (f, engine0, B)
f = F()
for g in f["guides"]:
    if g["fy"] == 2012:
        g.update(basis="snacks")
f["guides"] += [g for g in copy.deepcopy(facts0["guides"]) if g["fy"] == 2012]
f["guides"].sort(key=lambda g: g["published"])
V["the 2012 guide of the company with the grocery business kept after the spin-off"] = (f, engine0, B)
f = F()
for p in f["prints"]:
    c = {"Q1 FY10": 3.9, "Q2 FY10": 2.2, "Q3 FY10": 2.1, "Q4 FY10": 5.7}.get(p["quarter"])
    if c:
        p["org_pct"] = p["raw"]["org_pct"] = c
        p["raw"]["drivers_pp"] = [p["vol_pct"], round(c - p["vol_pct"], 1)]
V["Combined Organic Net Revenues (with Cadbury) in 2010"] = (f, engine0, B)
f = F()
for p in f["prints"]:
    if p["quarter"] == "Q3 FY12":
        r = p["raw"]
        r.update(sales_m=12909.0, sales_prior_m=13226.0, gm_m=4718.0, gm_prior_m=4615.0, oi_m=1652.0, oi_prior_m=1698.0, org_pct=2.1, drivers_pp=[0.6, 1.5],
                 sales_pct_stated=-2.4)
        a, b = B.__dict__["money"], lambda x, s: round(x / s * 100 + 0.0, 2)
        p.update(sales_b=12.909, sales_pct=-2.4, org_pct=2.1, vol_pct=0.6, gm=b(4718, 12909), opm=b(1652, 12909),
                 gm_bp=round((b(4718, 12909) - b(4615, 13226)) * 100, 1), opm_bp=round((b(1652, 12909) - b(1698, 13226)) * 100, 1))
V["the Q3 FY12 print as reported, with the grocery business"] = (f, engine0, B)
f = F()
f["restatements"] = [r for r in f["restatements"] if r["published"] < "2010"]
V["FY2009 without the pizza business only from the FY2010 10-K"] = (f, engine0, B)
V["a five-year P/E window"] = (facts0, engine0, variant((WLINE, WLINE.replace("as_of, 10", "as_of, 5"))))
for lab, vals in (("BEAR", ("0.0", "-1.0", "-8.0", "-510.0", "-930.0")), ("XBULL", ("5.0", "3.0", "26.0", "220.0", "400.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["org_pct"])', '_f(LATEST["vol_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["gm_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)

cnt = lambda r, i: {k: sum(x[i] == k for x in r.values()) for k in sorted({x[i] for x in r.values()})}
base = classify_all(facts0, engine0)
if SHARD.startswith("0/"):
    print("main:", cnt(base, 0), cnt(base, 1), flush=True)
k_, n_ = map(int, SHARD.split("/"))
for name, (f, e, m) in list(V.items())[k_::n_]:
    r = classify_all(f, e, m)
    ch = [d for d in dates if r[d][0] != base[d][0]]
    print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {cnt(r, 0)} {(ch[0], ch[-1]) if ch else ''}", flush=True)
shutil.rmtree(OUT, ignore_errors=True)
