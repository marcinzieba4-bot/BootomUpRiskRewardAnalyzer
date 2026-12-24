#!/usr/bin/env python3
"""How far each MDLZ 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a scratch folder)
and classify offline with retro_tool's own classifier. No outcome is read. The method of sens_mdlz_2010.py.

    python3 retro/generators/mdlz/sens_mdlz_2014.py <scratch-out> [k/n]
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
dates = [d for d in B.weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"]) if not B.gate(d, facts0)]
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
GONE = '        window = [d for d in window if d < since or fy(d) not in gone]\n'
SCALE = 'k[d] = (y0, v[d][y0] / kv[d][y0])'
MARGIN = '    fy_margin_base, margin_guided = prev_margin, False\n'
# mixed bases: a day takes the latest filing's EPS for its year; FY08 and FY10 without the grocery business are excluded, so their days leave
MIXWIN = (WIN, 'eps_of = lambda d: own[fy(d)] if fy(d) in own else k_eps[fy(d)]')
DROP = (GONE, GONE + '        window = [d for d in window if not (d[:4] in h["eps_excluded"] and d[:4] >= "2009")]\n')
NOSCALE = (SCALE, "k[d] = (y0, 1.0)")
V["the seam: P/E window on mixed bases"] = (facts0, engine0, variant(MIXWIN, DROP))
V["the seam: growth on mixed bases"] = (facts0, engine0, variant(NOSCALE))
V["the seam: both"] = (facts0, engine0, variant(MIXWIN, DROP, NOSCALE))
V["the window from the spin-off only"] = (facts0, engine0, variant((WLINE, WLINE + '    window = [d for d in window if d >= dist["effective"]]\n')))
V["a five-year P/E window"] = (facts0, engine0, variant((WLINE, WLINE.replace("as_of, 10", "as_of, 5"))))


def keep(f, vals):
    """Excluded years put back into the EPS history at the given figures."""
    for v in f["history_vintages"]:
        for y, x in vals.items():
            if v.get("basis") == "snacks" and y in v["eps_excluded"]:
                v["eps_excluded"].pop(y)
                v["eps_normalized"][y], v["eps_sources"][y] = x, v["sources"][0]
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if "excluded" in a and str(a["fy"]) in vals:
            a.pop("excluded")
            a["eps"] = vals[str(a["fy"])]
    return f


V["FY2015 kept at $4.44"] = (keep(F(), {"2015": 4.44}), engine0, B)
V["FY2015 at $0.39, without the gain on the coffee business"] = (keep(F(), {"2015": 0.39}), engine0, B)
V["FY2015 out of the history, its days in the window at FY2014's EPS"] = (facts0, engine0, variant(
    (GONE, "        own.update({int(y): own[last_fy] for y in excluded if int(y) == 2015})\n        gone = []\n")))
V["FY2008 and FY2010 kept without the grocery business"] = (keep(F(), {"2008": 0.09, "2010": 0.38}), engine0, B)


def adj_guides(f):
    for g in f["guides"]:
        if g["kind"] == "op_eps" and "level" in g:
            g.update(kind="eps", eps_guide=g["level"])
            g.pop("why"), g.pop("level")
    return f


V["Adjusted EPS guides for the current year (numbers for FY2014 only), GAAP history"] = (adj_guides(F()), engine0, B)
# Adjusted EPS for the whole history, each year as the latest filing public on the date prints it (FY2009 without the grocery business has none)
KEX = {"2004": 1.82, "2005": 1.88, "2006": 1.94, "2007": 1.67, "2008": 1.81, "2009": 1.93, "2010": 2.02, "2011": 2.29}
SEX = {"FY11": {"2010": 1.06, "2011": 1.38}, "FY12": {"2010": 1.06, "2011": 1.38, "2012": 1.39}, "FY13": {"2010": 1.06, "2011": 1.38, "2012": 1.41, "2013": 1.51},
       "FY14": {"2010": 1.06, "2011": 1.38, "2012": 1.41, "2013": 1.54, "2014": 1.76},
       "FY15": {"2010": 1.06, "2011": 1.38, "2012": 1.41, "2013": 1.54, "2014": 1.75, "2015": 1.75},
       "FY16": {"2010": 1.06, "2011": 1.38, "2012": 1.41, "2013": 1.54, "2014": 1.75, "2015": 1.62, "2016": 1.94}}
f = adj_guides(F())
for v in f["history_vintages"]:
    if v.get("basis") == "snacks":
        v["eps_normalized"], v["eps_excluded"] = dict(SEX[v["fy_label"]]), {}
        v["eps_sources"] = {y: v["sources"][0] for y in v["eps_normalized"]}
    elif v.get("basis"):
        v["eps_normalized"].update({y: e for y, e in KEX.items() if y in v["eps_normalized"]})
for p in f["prints"]:
    if "fy_actual" in p and p["fy"] >= 2009:
        p["fy_actual"]["eps"] = {**KEX, "2012": 1.39, "2013": 1.51, "2014": 1.76, "2015": 1.75, "2016": 1.94}[str(p["fy"])]
        p["fy_actual"].pop("excluded", None)
for r in f["restatements"]:
    r["eps"] = {"2011-02-11": {"2009": 1.93}, "2014-02-13": {"2012": 1.41}}.get(r["published"], r["eps"])
V["Adjusted EPS for the history and the guides"] = (f, engine0, B)
V["the Adjusted Operating Income margin guide as a guided step"] = (facts0, engine0, variant((MARGIN, MARGIN + (
    '    om = [g for g in gl if g["kind"] == "op_margin" and g["fy"] == cur_fy and "level" in g][-1:]\n'
    '    if om:\n        fy_margin_base, margin_guided, prev_margin = sum(om[0]["level"]) / 2, True, om[0]["base"]\n'))))
f = F()
for g in f["guides"]:
    if g["kind"] == "org_bound" and g["published"] >= "2014":
        g.update(kind="fy_org", org_pct=[g["level"]] * 2)
        g.pop("why"), g.pop("level")
V["the organic bounds as points"] = (f, engine0, B)
f = F()
f["guides"] = [g for g in f["guides"] if g["kind"] not in ("fy_org", "org_bound")]
V["no organic guide (the latest quarter's organic growth)"] = (f, engine0, B)
f = F()
f["restatements"] = [r for r in f["restatements"] if r["published"] != "2014-02-13"]
V["FY2012 at $0.88 only from the FY2013 10-K"] = (f, engine0, B)
f = F()
for p in f["prints"]:                                # the coffee and Venezuela items out of operating income, in the quarter and the year-ago one
    r, d = p["raw"], {"Q3 FY15": (-7122, 0), "Q4 FY15": (778 + 313, 0), "Q3 FY16": (0, -7122), "Q4 FY16": (0, 778 + 313)}.get(p["quarter"])
    if d:
        r["oi_m"], r["oi_prior_m"] = r["oi_m"] + d[0], r["oi_prior_m"] + d[1]
        m = lambda x, y: round(x / y * 100 + 0.0, 2)
        p["opm"] = m(r["oi_m"], r["sales_m"])
        p["opm_bp"] = round((p["opm"] - m(r["oi_prior_m"], r["sales_prior_m"])) * 100, 1)
V["the operating margin change without the coffee and Venezuela items"] = (f, engine0, B)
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
