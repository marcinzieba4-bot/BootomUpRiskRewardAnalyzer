#!/usr/bin/env python3
"""How far each HD 2008-2009 encoding choice moves the classes (retro/README.md, "HD"): the 105 dates are rebuilt in a scratch folder with one
choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/hd/sens_hd.py <scratch folder>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_hd as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("HD"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_hd.json"), "w"), indent=0)
V = {}


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    p["sales_pct"] = r.get("company_growth_pct", round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1))
    if r["inv_prior_m"]:
        p["inventory_pct"] = round((r["inv_m"] / r["inv_prior_m"] - 1) * 100, 1)
        p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
G = lambda f, doc: next(g for g in f["guides"] if g["doc"] == doc)


def v_week53(f):
    G(f, "Q3 FY07 10-Q")["eps_guide"] = [2.27, 2.27]


V["fiscal 2007 EPS on 52 weeks ($2.27, without the 53rd week's five cents)"] = (facts(v_week53), engine0, None)


def v_restate(f):
    P(f, "Q4 FY07").pop("restates")


V["fiscal 2006 not restated by the Q4 FY07 release ($2.79 until the FY2007 10-K)"] = (facts(v_restate), engine0, None)


def v_eight(f):
    G(f, "Q3 FY08 release")["rev_guide"] = [-8, -8]
    G(f, "Q3 FY08 release")["rev_guide_note"] = "test"


V["fiscal 2008 sales at -8% from the Q3 FY08 release, not -5%"] = (facts(v_eight), engine0, None)


def v_nomargin(f):
    for g in f["guides"]:
        g.pop("op_margin_guide_bp", None)


V["no guided margin step (the latest quarter's margin change as the signal)"] = (facts(v_nomargin), engine0, None)


def v_gaap08(f):
    P(f, "Q4 FY08")["fy_actual"]["eps_normalized"] = 1.37
    f["history_vintages"][2]["eps_normalized"]["2008"] = 1.37


V["fiscal 2008 at the reported $1.37 in the history"] = (facts(v_gaap08), engine0, None)


def v_gaap09(f):
    G(f, "Q2 FY09 release")["eps_guide"] = [1.37, 1.47]
    G(f, "Q3 FY09 release")["eps_guide"] = [1.50, 1.50]


V["fiscal 2009 EPS on the reported basis all year ($1.42, then $1.50)"] = (facts(v_gaap09), engine0, None)


def v_adj09(f):
    for doc in ("Q4 FY08 release", "Q1 FY09 release"):
        G(f, doc)["eps_guide"] = [1.32, 1.32]


V["fiscal 2009 EPS at $1.32 to August 2009 (the $132 million of expense taxed at 36% and added back)"] = (facts(v_adj09), engine0, None)


def v_rep(f):
    for q in ("Q4 FY07", "Q4 FY08"):
        P(f, q)["raw"].pop("company_growth_pct")
        P(f, q).pop("growth_note")
        reprint(P(f, q))


V["Q4 growth as reported, the extra week in"] = (facts(v_rep), engine0, None)


def v_lfl(f):
    for q, c in (("Q2 FY08", -7.2), ("Q3 FY08", -7.1), ("Q4 FY08", -11.5)):
        P(f, q)["comps_pct"] = c


V["comparable store sales without the calendar shift"] = (facts(v_lfl), engine0, None)


def v_inv(f):
    for q, x in (("Q3 FY07", 13707), ("Q4 FY07", 12822), ("Q1 FY08", 14413)):
        P(f, q)["raw"]["inv_prior_m"] = x
        reprint(P(f, q))


V["inventory growth as the releases show it, HD Supply in the year-ago figure"] = (facts(v_inv), engine0, None)


def v_noguide(f):
    for g in f["guides"]:
        for k in ("rev_guide", "rev_guide_base_b"):
            g.pop(k, None)


V["the latest quarter's sales growth instead of the fiscal-year guide"] = (facts(v_noguide), engine0, None)
# five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# the EPP floor at the 10th-percentile P/E instead of the median of the yearly lows
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-9.0", "-180.0", "7.0", "26.0", "-220.0")), ("XBULL", ("10.0", "120.0", "27.0", "-13.0", "110.0"))):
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
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line, flush=True)
