#!/usr/bin/env python3
"""How far each TJX 2010-2013 encoding choice moves the classes (retro/README.md, "TJX 2010-2013"): the 209 dates are rebuilt in a scratch folder with one
choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/tjx/sens_tjx_2010.py <scratch folder>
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
WITH = {"Q2 FY11 release": [3.28, 3.38], "Q3 FY11 release": [3.35, 3.40], "Q4 FY11 release": [3.63, 3.78], "Q1 FY12 release": [3.70, 3.82], "Q2 FY12 release": [3.78, 3.86], "Q3 FY12 release": [3.82, 3.86],
        "Q3 FY14 release": [2.91, 2.94]}


def v_reported(f):
    for y in (2009, 2010, 2011, 2012, 2013):
        v = next(v for v in f["history_vintages"] if v["fy_label"] == f"FY{y % 100}" or v["fy_label"] == f"FY0{y % 100}")
        v["eps_normalized"] = dict(v["eps_gaap"])
        if v.get("eps_published"):                # the vintages after the split: 2008 on are on the new shares as reported
            v["eps_published"] = dict(v["eps_published"], **{k: v["published"] for k in ("2008", "2009") if k in v["eps_published"]})
    for q in ("Q4 FY10", "Q4 FY11", "Q4 FY12", "Q4 FY13"):
        P(f, q)["fy_actual"]["eps_normalized"] = P(f, q)["fy_actual"]["eps_reported"]
    for d, x in WITH.items():
        G(f, d)["eps_guide"] = list(x)


def v_ajw(f):
    H(f, 2011)["2011"] = 3.28
    H(f, 2012).update({"2011": 1.64, "2012": 1.93})
    H(f, 2013).update({"2011": 1.64, "2012": 1.93})
    P(f, "Q4 FY11")["fy_actual"]["eps_normalized"], P(f, "Q4 FY12")["fy_actual"]["eps_normalized"] = 3.28, 1.93
    for d in ("Q4 FY11 release", "Q1 FY12 release", "Q2 FY12 release", "Q3 FY12 release"):
        G(f, d)["eps_guide"] = list(WITH[d])


def v_0809(f):
    for v in f["history_vintages"]:
        for k, x in (("2008", 1.68), ("2009", 2.08)):
            if k in v["eps_normalized"] and v["published"] > "2009-03-01":
                v["eps_normalized"][k] = x


def v_0506(f):
    for v in f["history_vintages"]:
        if v["published"] > "2009-03-01":
            v["eps_normalized"].update({k: x for k, x in (("2005", 1.25), ("2006", 1.29)) if k in v["eps_normalized"]})


def v_week53(f):
    for d in ("Q4 FY12 release", "Q1 FY13 release", "Q2 FY13 release", "Q3 FY13 release"):
        G(f, d)["eps_guide"] = [round(x - 0.07, 2) for x in G(f, d)["eps_guide"]]
    P(f, "Q4 FY13")["fy_actual"]["eps_normalized"] = 2.47
    H(f, 2013)["2013"] = 2.47


def v_seam(f):
    for v in f["history_vintages"]:
        if "2001" in v["eps_normalized"]:
            v["eps_normalized"]["2001"] = v["eps_normalized"]["2002"]


def v_comps(f):
    for d, r in (("Q3 FY10", [5, 5]), ("Q4 FY10", [1, 2]), ("Q1 FY11", [2, 3]), ("Q2 FY11", [2, 3]), ("Q3 FY11", [2, 3]), ("Q4 FY11", [1, 2]), ("Q1 FY12", [1, 2]), ("Q2 FY12", [2, 3]), ("Q3 FY12", [3, 3]),
                 ("Q4 FY12", [1, 2]), ("Q1 FY13", [2, 3]), ("Q2 FY13", [4, 5]), ("Q3 FY13", [5, 6]), ("Q4 FY13", [1, 2]), ("Q1 FY14", [1, 2]), ("Q2 FY14", [2, 3]), ("Q3 FY14", [3, 3])):
        G(f, d + " release").update(rev_guide=r, rev_guide_note="test")


def v_weeks(f, which=("Q4 FY10", "Q4 FY13")):
    """the 14-week quarter at 13/14 of its net sales, for the growth rate only"""
    for q in which:
        p = P(f, q)
        r = p["raw"]
        k = "rev_prior_k" if q == "Q4 FY10" else "rev_k"
        j = "cogs_prior_k" if q == "Q4 FY10" else "cogs_k"
        o = "op_prior_k" if q == "Q4 FY10" else "op_k"
        i = 1 if q == "Q4 FY10" else 0
        for x in (k, j, o):
            r[x] *= 13 / 14
        for x in ("pretax_k", "interest_k", "intrusion_k"):
            r[x][i] *= 13 / 14
        reprint(p)


def v_noajw(f):
    """net sales growth without A.J. Wright in either year, from the releases' own division lines"""
    for q, a, b in (("Q4 FY11", 278.942, 220.0), ("Q1 FY12", 9.229, 211.379), ("Q2 FY12", 0, 193.219), ("Q3 FY12", 0, 204.824), ("Q4 FY12", 0, 278.942), ("Q1 FY13", 0, 9.229)):
        p = P(f, q)
        if q == "Q4 FY11":                        # the year-ago division figure stands in the print's own rows
            b = float(next(x for x in p["rows"] if x.startswith("A.J. Wright |")).split("|")[2].replace(",", "")) / 1000
        r = p["raw"]
        s, s0 = r["rev_k"], r["rev_prior_k"]
        g = (s - a * 1000) / (s0 - b * 1000)
        r["adjusted_m"] = r.get("adjusted_m") or {"net_sales": s, "cost_of_sales": r["cogs_k"], "pretax": r["op_k"], "interest": 0}
        r["adjusted_m_prior"] = r.get("adjusted_m_prior") or {"net_sales": s0, "cost_of_sales": r["cogs_prior_k"], "pretax": r["op_prior_k"], "interest": 0}
        r["rev_prior_k"] = s / g
        reprint(p)


def v_margins(f):
    for p in f["prints"]:
        if p["raw"].pop("adjusted_m", None) is not None or p["raw"].pop("adjusted_m_prior", None) is not None:
            p["raw"].pop("adjusted_m_prior", None)
            reprint(p)


def v_one(f, d):
    G(f, d)["eps_guide"] = list(WITH[d])


V["reported EPS throughout, the one-offs in"] = (facts(v_reported), engine0, None)
V["the A.J. Wright closing and conversion costs left in (2011 $3.28, 2012 $1.93, the fiscal 2012 guides on the reported basis)"] = (facts(v_ajw), engine0, None)
V["fiscal 2008 and 2009 at reported EPS ($1.68, $2.08)"] = (facts(v_0809), engine0, None)
V["fiscal 2005 and 2006 at the older adjusted $1.25 and $1.29"] = (facts(v_0506), engine0, None)
V["fiscal 2013 without the 53rd week (guides less $0.07, then $2.47)"] = (facts(v_week53), engine0, None)
V["the third-quarter tax benefit left in fiscal 2014's guide ($2.91-2.94)"] = (facts(lambda f: v_one(f, "Q3 FY14 release")), engine0, None)
V["no seam at 2002 (BEAR flat to February 2011)"] = (facts(v_seam), engine0, None)
V["the year's comparable store sales outlook as forward growth, not the latest quarter's net sales"] = (facts(v_comps), engine0, None)
V["the 14-week quarters at 13/14 of their sales (Q4 FY10 +18.9%, Q4 FY13 +6.9%)"] = (facts(v_weeks), engine0, None)
V["Q4 FY13 alone on 13 weeks"] = (facts(lambda f: v_weeks(f, ("Q4 FY13",))), engine0, None)
V["net sales growth without A.J. Wright in both years"] = (facts(v_noajw), engine0, None)
V["quarterly margins as reported, the A.J. Wright costs in"] = (facts(v_margins), engine0, None)
RD = "int(round(SCENARIO_EPS[k] * eps_mult * pe[k]))"
assert engine0.count(RD) == 1
V["scenario prices not rounded to whole dollars"] = (facts0, engine0.replace(RD, "round(SCENARIO_EPS[k] * eps_mult * pe[k], 2)"), None)
# five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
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
