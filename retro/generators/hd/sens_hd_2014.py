#!/usr/bin/env python3
"""How far each HD 2014-2017 encoding choice moves the classes (retro/README.md, "HD 2014-2017"): the 208 dates are rebuilt in a scratch folder
with one choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/hd/sens_hd_2014.py <scratch folder>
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
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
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


def v_items(f):
    """fiscal 2014-2016 without the HD Supply gains and the data breach costs, derived from the per-share sizes the company gives"""
    for y, v in ((2014, 4.58), (2015, 5.45), (2016, 6.47)):
        norm(f, y, v)


def v_gaap(f):
    for y, v in ((2008, 1.37), (2009, 1.55), (2010, 2.01), (2012, 3.00)):
        norm(f, y, v)


V["fiscal 2014-2016 EPS without the HD Supply gains and data breach costs ($4.58, $5.45, $6.47, derived)"] = (facts(v_items), engine0, None)
V["every year's EPS as reported ($1.37, $1.55, $2.01, $3.00)"] = (facts(v_gaap), engine0, None)
V["fiscal 2008 at the reported $1.37"] = (facts(lambda f: norm(f, 2008, 1.37)), engine0, None)
V["fiscal 2014 guides without the HD Supply gains and data breach costs ($4.38, $4.48, $4.47, derived)"] = (facts(lambda f: [G(f, d).update(eps_guide=[x, x]) for d, x in (
    ("Q1 FY14 release", 4.38), ("Q2 FY14 release", 4.48), ("8-K of 2014-09-18", 4.47), ("Q3 FY14 release", 4.47))]), engine0, None)
V["no guide from the 8-K of 2014-09-18"] = (facts(lambda f: f["guides"].remove(G(f, "8-K of 2014-09-18"))), engine0, None)


def v_end(i):
    def fn(f):                                    # the guides of fiscal 2015 and 2016 that are ranges
        for g in f["guides"]:
            if g["fy"] in (2015, 2016) and g["published"] >= "2015":
                g["eps_guide"], g["rev_guide"] = [g["eps_guide"][i]] * 2, [g["rev_guide"][i]] * 2
    return fn


V["the fiscal 2015 and 2016 guides at their low end (current exchange rates)"] = (facts(v_end(0)), engine0, None)
V["the fiscal 2015 and 2016 guides at their high end (the prior year's exchange rates)"] = (facts(v_end(1)), engine0, None)


def v_nomargin(f):
    for g in f["guides"]:
        for k in ("op_margin_guide_bp", "op_margin_guide_pct"):
            g.pop(k, None)


V["no guided margin step (the latest quarter's margin change as the signal)"] = (facts(v_nomargin), engine0, None)


def v_week(f):
    P(f, "Q4 FY13")["raw"].pop("company_growth_pct")
    P(f, "Q4 FY13").pop("growth_note")
    reprint(P(f, "Q4 FY13"))


V["Q4 FY13 sales growth as reported, against 14 weeks"] = (facts(v_week), engine0, None)
V["no vintage from the recast 8-K of 2015-08-25"] = (facts(lambda f: f.update(history_vintages=[h for h in f["history_vintages"] if "events_from" not in h])), engine0, None)
V["no ECOMMERCE on the watch list"] = (facts(lambda f: f.update(events=[])), engine0, None)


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
