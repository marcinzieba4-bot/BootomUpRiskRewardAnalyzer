#!/usr/bin/env python3
"""How far each HD 2010-2013 encoding choice moves the classes (retro/README.md, "HD 2010-2013"): the 209 dates are rebuilt in a scratch folder
with one choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/hd/sens_hd_2010.py <scratch folder>
"""
import contextlib, copy, io, json, multiprocessing, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hd as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("HD"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_hd with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_hd_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


def classify_all(facts, engine, tag, mod=B):
    out = os.path.join(OUT, tag)
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.build(d, facts, raw, spx, engine, out)
            buf.truncate(0)
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    return res


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
G = lambda f, doc: next(g for g in f["guides"] if g["doc"] == doc)
V = {}


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    p["sales_pct"] = r.get("company_growth_pct", round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1))
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


def norm(f, year, v):
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == year:
            p["fy_actual"]["eps_normalized"] = v
    for h in f["history_vintages"]:
        if str(year) in h["eps_normalized"]:
            h["eps_normalized"][str(year)] = v


def v_gaap(f):
    for y, v in ((2008, 1.37), (2009, 1.55), (2010, 2.01), (2012, 3.00)):
        norm(f, y, v)


V["every year's EPS as reported ($1.37, $1.55, $2.01, $3.00)"] = (facts(v_gaap), engine0, None)
V["fiscal 2008 at the reported $1.37"] = (facts(lambda f: norm(f, 2008, 1.37)), engine0, None)
V["fiscal 2012 at the reported $3.00"] = (facts(lambda f: norm(f, 2012, 3.00)), engine0, None)
V["fiscal 2010 at the reported $2.01"] = (facts(lambda f: norm(f, 2010, 2.01)), engine0, None)


def v_base(f):
    G(f, "Q4 FY09 release")["fy_margin_guide_base"] = 7.50
    g = G(f, "Q4 FY12 release")                  # the same 11.04% level, stepped from the margin without the charges
    g.pop("op_margin_guide_bp")
    g["op_margin_guide_pct"], g["fy_margin_guide_base"] = [11.04, 11.04], 10.58


V["the margin guides of fiscal 2010 and 2013 stepped from the margin without the charges (+50 and +46 bp)"] = (facts(v_base), engine0, None)


def v_nomargin(f):
    for g in f["guides"]:
        for k in ("op_margin_guide_bp", "op_margin_guide_pct"):
            g.pop(k, None)


V["no guided margin step (the latest quarter's margin change as the signal)"] = (facts(v_nomargin), engine0, None)
V["fiscal 2010 EPS with the $0.02 loan guarantee charge added back"] = (facts(lambda f: [G(f, d).update(eps_guide=[x, x]) for d, x in (
    ("Q1 FY10 release", 1.90), ("Q2 FY10 release", 1.92), ("Q3 FY10 release", 1.96))]), engine0, None)
V["fiscal 2012 EPS at $2.72, before the planned share repurchases"] = (facts(lambda f: G(f, "Q4 FY11 release").update(eps_guide=[2.72, 2.72])), engine0, None)
V["fiscal 2012 EPS without the $0.03 loan guarantee benefit"] = (facts(lambda f: [G(f, d).update(eps_guide=[x, x]) for d, x in (
    ("Q1 FY12 release", 2.87), ("Q2 FY12 release", 2.92), ("Q3 FY12 release", 3.00))]), engine0, None)
V["fiscal 2012 EPS at the reported $2.92 from the Q3 FY12 release"] = (facts(lambda f: G(f, "Q3 FY12 release").update(eps_guide=[2.92, 2.92])), engine0, None)


def v_52(f):
    """the 53rd week out of the fiscal 2012 sales guides ($1.0 billion) and in fiscal 2013's base ($1.2 billion)"""
    for d in ("Q4 FY11 release", "Q1 FY12 release", "Q2 FY12 release", "Q3 FY12 release"):
        G(f, d)["rev_guide"] = [round(x - 1.0 / 70.395 * 100, 1) for x in G(f, d)["rev_guide"]]
    for d in ("Q4 FY12 release", "Q1 FY13 release", "Q2 FY13 release", "Q3 FY13 release"):
        G(f, d)["rev_guide"] = [round(((1 + x / 100) * 74.754 / (74.754 - 1.2) - 1) * 100, 1) for x in G(f, d)["rev_guide"]]


V["the sales guides of fiscal 2012 and 2013 on equal weeks"] = (facts(v_52), engine0, None)


def v_shift(f):
    P(f, "Q4 FY12")["raw"].pop("company_growth_pct")
    P(f, "Q4 FY12").pop("growth_note")
    P(f, "Q1 FY13")["raw"]["company_growth_pct"] = round((19124 - 574) / 17808 * 100 - 100, 1)
    P(f, "Q2 FY13")["raw"]["company_growth_pct"] = round((22522 + 249) / 20570 * 100 - 100, 1)
    for q in ("Q4 FY12", "Q1 FY13", "Q2 FY13"):
        reprint(P(f, q))


V["quarterly sales growth: Q4 FY12 with the 14th week, Q1 and Q2 FY13 without the calendar shift"] = (facts(v_shift), engine0, None)


def v_noguide(f):
    for g in f["guides"]:
        for k in ("rev_guide", "rev_guide_base_b"):
            g.pop(k, None)


V["the latest quarter's sales growth instead of the fiscal-year guide"] = (facts(v_noguide), engine0, None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
for lab, vals in (("BEAR", ("-9.0", "-180.0", "7.0", "26.0", "-220.0")), ("XBULL", ("10.0", "120.0", "27.0", "-13.0", "110.0"))):
    i0, i1 = engine0.index("SIGNALS = ["), engine0.index("THEME_SIGNAL_NAME, \"/4\"")
    if lab == "BEAR":                             # sales growth's BASE floor is 7%: a value below it scores BEAR
        vals = ("-9.0", "-180.0", "6.0", "26.0", "-220.0")
    blk = engine0[i0:i1]
    for key, val in zip(('LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'LATEST["inventory_gap_pp"]',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])'), vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], None)


def one(i):
    if i < 0:
        return i, classify_all(facts0, engine0, "main")
    f, e, sub = V[list(V)[i]]
    return i, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        res = dict(pool.imap_unordered(one, range(-1, len(V))))
    base = res[-1]
    n = lambda k: {c: sum(v[k] == c for v in base.values()) for c in sorted({v[k] for v in base.values()})}
    print("main:", n(0), n(1))
    for i, name in enumerate(V):
        ch = [d for d in dates if base[d][0] != res[i][d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{res[i][d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(base[d][1] != res[i][d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
