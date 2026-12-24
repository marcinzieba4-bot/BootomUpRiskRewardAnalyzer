#!/usr/bin/env python3
"""How far each HD 2018-2021 encoding choice moves the classes (retro/README.md, "HD 2018-2021"): the 209 dates are rebuilt in a scratch folder
with one choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/hd/sens_hd_2018.py <scratch folder>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


def v_items(f):
    """fiscal 2017-2020 without the one-off items whose per-share size a release or 10-K gives (tax charge, bonus, impairment, benefits for associates in Q1 FY20, HD Supply costs), derived"""
    for y, v in ((2017, 7.46), (2018, 9.89), (2020, 12.63)):
        norm(f, y, v)


def v_gaap(f):
    for y, v in ((2008, 1.37), (2009, 1.55), (2010, 2.01), (2012, 3.00)):
        norm(f, y, v)


V["fiscal 2017, 2018 and 2020 EPS without the sized one-offs ($7.46, $9.89, $12.63, derived)"] = (facts(v_items), engine0, None)
V["every year's EPS as reported ($1.37, $1.55, $2.01, $3.00)"] = (facts(v_gaap), engine0, None)
V["fiscal 2008 at the reported $1.37"] = (facts(lambda f: norm(f, 2008, 1.37)), engine0, None)


def v_weeks(f):
    """fiscal 2018 on 52 weeks: $9.52 for the year, its guides without the $0.19 and $1.6 billion (1.6 points) of the extra week; fiscal 2019's sales guides on equal weeks"""
    norm(f, 2018, 9.52)
    for g in f["guides"]:
        if g["fy"] == 2018:
            g["eps_guide"], g["rev_guide"] = [x - 0.19 for x in g["eps_guide"]], [x - 1.6 for x in g["rev_guide"]]
        if g["fy"] == 2019:
            g["rev_guide"] = [x + 1.6 for x in g["rev_guide"]]


V["fiscal 2018 and its guides without the 53rd week, fiscal 2019's sales guides on equal weeks (derived)"] = (facts(v_weeks), engine0, None)


def v_week(f):
    for q, a, b in (("Q4 FY18", 1700, 0), ("Q4 FY19", 0, 1700)):
        r = P(f, q)["raw"]
        r["company_growth_pct"] = round(((r["rev_m"] - a) / (r["rev_prior_m"] - b) - 1) * 100, 1)
        reprint(P(f, q))


V["Q4 FY18 and Q4 FY19 sales growth on 13 weeks against 13 (derived)"] = (facts(v_week), engine0, None)


def v_asu(f):
    for q in ("Q1 FY18", "Q2 FY18", "Q3 FY18", "Q4 FY18"):
        p = P(f, q)
        r = p["raw"]
        r.update(r["reported_m"])
        p["gross_margin_bp"] = round((r["gp_m"] / r["margin_rev_m"] - r["gp_prior_m"] / r["margin_rev_prior_m"]) * 1e4, 1)
        p["op_margin_bp"] = round((r["op_m"] / r["margin_rev_m"] - r["op_prior_m"] / r["margin_rev_prior_m"]) * 1e4, 1)


V["the 2018 quarters' margin changes against the reported year-ago margins"] = (facts(v_asu), engine0, None)
V["the fiscal 2020 guide standing after its suspension"] = (facts(lambda f: f.update(guides=[g for g in f["guides"] if "withdrawn" not in g])), engine0, None)


def v_words21(f):
    """the conditional words of February 2021 read as a guide: flat sales, a 14% margin from fiscal 2020's 13.84%"""
    G(f, "Q4 FY20 release").update(rev_guide=[0, 0], rev_guide_note="VARIANT", op_margin_guide_pct=[14, 14], fy_margin_guide_base=13.84, fy_margin_guide_note="VARIANT", margin_note="VARIANT")


V["the conditional words of 2021-02-23 read as a guide (flat sales, a 14% margin)"] = (facts(v_words21), engine0, None)


def v_flat(f):
    G(f, "Q1 FY20 release").update(rev_guide=[0, 0], rev_guide_note="VARIANT")
    G(f, "Q4 FY20 release").update(rev_guide=[0, 0], rev_guide_note="VARIANT")


V["no sales growth assumed where no guide stands"] = (facts(v_flat), engine0, None)


def v_ttm(f):
    """where no guide stands, the EPS of the last four reported quarters instead of the last full year's"""
    pr = f["prints"]
    for i, p in enumerate(pr):
        if p["quarter"] in ("Q1 FY20", "Q2 FY20", "Q3 FY20", "Q1 FY21", "Q2 FY21", "Q3 FY21"):
            f["guides"].append({"fy": p["fy"], "published": p["published"], "source": p["source"], "doc": f"{p['quarter']} release", "eps_guide": [round(sum(x["eps_q"] for x in pr[i - 3:i + 1]), 2)] * 2, "eps_guide_note": "VARIANT"})


V["the last four quarters' EPS where no guide stands (derived)"] = (facts(v_ttm), engine0, None)


def v_nomargin(f):
    for g in f["guides"]:
        for k in ("op_margin_guide_bp", "op_margin_guide_pct"):
            g.pop(k, None)


V["no guided margin step (the latest quarter's margin change as the signal)"] = (facts(v_nomargin), engine0, None)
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
