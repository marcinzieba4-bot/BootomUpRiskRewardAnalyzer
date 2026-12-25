#!/usr/bin/env python3
"""How far each TJX 2014-2017 encoding choice moves the classes (retro/README.md, "TJX 2014-2017"): the 208 dates are rebuilt in a scratch folder with one
choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/tjx/sens_tjx_2014.py <scratch folder>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tjx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TJX"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_tjx with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_tjx_variant")
    m.__file__ = B.__file__
    exec(compile(src.replace(old, new), B.__file__, "exec"), m.__dict__)
    return m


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


V = {}


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    b = [(r["rev_k"], r["cogs_k"], r["op_k"]), (r["rev_prior_k"], r["cogs_prior_k"], r["op_prior_k"])]
    for k, key in enumerate(("adjusted_m", "adjusted_m_prior")):
        if key in r:
            b[k] = (r[key]["net_sales"], r[key]["cost_of_sales"], r[key]["pretax"] + r[key]["interest"])
    m, o = [(1 - c / v) * 100 for v, c, _ in b], [x / v * 100 for v, _, x in b]
    p.update(sales_pct=round((r["rev_k"] / r["rev_prior_k"] - 1) * 100, 1), sales_b=round(r["rev_k"] / 1e6, 3), gross_margin=round(m[0], 2), gross_margin_bp=round((m[0] - m[1]) * 100, 1),
             op_margin=round(o[0], 2), op_margin_bp=round((o[0] - o[1]) * 100, 1))
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
G = lambda f, doc: next(g for g in f["guides"] if g["doc"] == doc)
H = lambda f, y: next(v for v in f["history_vintages"] if v["fy_label"] == f"FY{y % 100}")["eps_normalized"]
WITH = {"Q3 FY14 release": [2.91, 2.94], "Q2 FY15 release": [3.08, 3.16], "Q3 FY15 release": [3.07, 3.11], "Q3 FY17 release": [3.39, 3.41]}


def rep(f, years, docs):
    """the listed fiscal years at reported EPS, wherever they stand, and the listed guides on the reported basis"""
    for v in f["history_vintages"]:
        if v["fy_label"] in ("FY13", "FY14", "FY15", "FY16", "FY17"):
            for y in set(years) & set(v["eps_normalized"]):
                v["eps_normalized"][y] = v["eps_gaap"][y]
                v["eps_published"][y] = v["published"]           # reported figures of 2008 on stand in the shares after the split
    for p in f["prints"]:
        if p.get("fy_actual") and str(p["fy"]) in years:
            p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_reported"]
    for d in docs:
        G(f, d)["eps_guide"] = list(WITH[d])


def v_0506(f):
    for v in f["history_vintages"]:
        if v["published"] > "2009-03-01":
            v["eps_normalized"].update({k: x for k, x in (("2005", 1.25), ("2006", 1.29)) if k in v["eps_normalized"]})


def v_week53(f, y13=True, y18=True):
    for g in f["guides"]:
        if g["fy"] == 2018 and y18:
            g["eps_guide"] = [round(x - 0.11, 2) for x in g["eps_guide"]]
    for v in f["history_vintages"]:
        if "2013" in v["eps_normalized"] and y13:
            v["eps_normalized"]["2013"] = 2.47


OUTLOOK = {"Q3 FY14": [3, 3], "Q4 FY14": [1, 2], "Q1 FY15": [1, 2], "Q2 FY15": [1, 2], "Q3 FY15": [1, 2], "Q4 FY15": [1, 2], "Q1 FY16": [2, 3], "Q2 FY16": [3, 4], "Q3 FY16": [4, 5], "Q4 FY16": [1, 2],
           "Q1 FY17": [2, 3], "Q2 FY17": [3, 4], "Q3 FY17": [4, 4], "Q4 FY17": [1, 2], "Q1 FY18": [1, 2], "Q2 FY18": [1, 2], "Q3 FY18": [1, 2]}


def v_comps(f):
    for d, r in OUTLOOK.items():
        g = G(f, d + " release")
        w = f"{r[0]}% to {r[1]}%" if r[0] != r[1] else f"{r[0]}%"
        assert g["rev_words"].endswith(w), (d, g["rev_words"])
        g.update(rev_guide=r, rev_guide_note="test")


def v_weeks(f):
    """Q4 FY14's year-ago quarter, 14 weeks, at 13/14 of its net sales, for the growth rate only"""
    r = P(f, "Q4 FY14")["raw"]
    for x in ("rev_prior_k", "cogs_prior_k", "op_prior_k"):
        r[x] *= 13 / 14
    for x in ("pretax_k", "interest_k"):
        r[x][1] *= 13 / 14
    reprint(P(f, "Q4 FY14"))


def v_margins(f):
    for p in f["prints"]:
        x = p["raw"].pop("one_offs_k", None)
        if x:
            p["raw"]["op_k"] -= x[0]
            p["raw"]["op_prior_k"] -= x[1]
            reprint(p)


def v_anchor(f):
    for g in f["guides"]:
        if g["fy"] >= 2014:
            g.pop("eps_guide")


def v_inventory(f):
    """Q3 FY16's inventory less the acquired chain's is not published: the quarters from the purchase to its anniversary as not reported"""
    for q in ("Q3 FY16", "Q4 FY16", "Q1 FY17", "Q2 FY17"):
        p = P(f, q)
        p["raw"]["inv_prior_m"] = p["inventory_pct"] = p["inventory_gap_pp"] = None


V["reported EPS throughout, the one-offs in"] = (facts(lambda f: rep(f, ("2008", "2009", "2011", "2012", "2014", "2015", "2017"), list(WITH))), engine0, None)
V["fiscal 2014 with its tax benefit ($2.94, the guide $2.91-2.94)"] = (facts(lambda f: rep(f, ("2014",), ["Q3 FY14 release"])), engine0, None)
V["fiscal 2015 and 2017 with their charges ($3.15, $3.46, the guides too)"] = (facts(lambda f: rep(f, ("2015", "2017"), ["Q2 FY15 release", "Q3 FY15 release", "Q3 FY17 release"])), engine0, None)
V["fiscal 2008 and 2009 at reported EPS"] = (facts(lambda f: rep(f, ("2008", "2009"), [])), engine0, None)
V["fiscal 2005 and 2006 at the older adjusted $1.25 and $1.29"] = (facts(v_0506), engine0, None)
V["no 53rd week (the fiscal 2018 guides less $0.11, fiscal 2013 at $2.47)"] = (facts(v_week53), engine0, None)
V["the 53rd week out of the fiscal 2018 guides alone"] = (facts(lambda f: v_week53(f, y13=False)), engine0, None)
V["the 53rd week out of fiscal 2013 alone"] = (facts(lambda f: v_week53(f, y18=False)), engine0, None)
V["the last full year's EPS as the anchor, not the guide's midpoint"] = (facts(v_anchor), engine0, None)
V["the year's comparable store sales outlook as forward growth, not the latest quarter's net sales"] = (facts(v_comps), engine0, None)
V["the last full year's net sales growth as forward growth"] = (facts0, engine0, ('fwd = [latest["sales_pct"]] * 2', 'fwd = [h["prev_fy_sales_growth"]] * 2'))
V["Q4 FY14's growth on equal weeks (+8.9%)"] = (facts(v_weeks), engine0, None)
V["quarterly margins as reported, the debt and pension charges in"] = (facts(v_margins), engine0, None)
V["inventory growth not reported for the four quarters after the Australian purchase"] = (facts(v_inventory), engine0, None)
V["no ECOMMERCE on the watch list"] = (facts(lambda f: f["events"].clear()), engine0, None)
RD = "int(round(SCENARIO_EPS[k] * eps_mult * pe[k]))"
assert engine0.count(RD) == 1
V["scenario prices not rounded to whole dollars"] = (facts0, engine0.replace(RD, "round(SCENARIO_EPS[k] * eps_mult * pe[k], 2)"), None)
# five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
V["a three-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 3) and"))
# the EPP floor at the 10th-percentile P/E instead of the median of the yearly lows
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-1.0", "-170.0", "5.0", "31.0", "-160.0")), ("XBULL", ("6.0", "190.0", "14.0", "-12.0", "170.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'LATEST["inventory_gap_pp"]',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    return name, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B)


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(os.cpu_count()) as pool:
        r0 = pool.apply_async(classify_all, (facts0, engine0, "main"))
        res = pool.imap(one, range(len(V)))
        base = r0.get()
        cnt, tiers = {}, {}
        for d in dates:
            cnt[base[d][0]], tiers[base[d][1]] = cnt.get(base[d][0], 0) + 1, tiers.get(base[d][1], 0) + 1
        print("main:", cnt, tiers, flush=True)
        for name, r in res:
            c, t, mv, span = diff(base, r)
            print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
