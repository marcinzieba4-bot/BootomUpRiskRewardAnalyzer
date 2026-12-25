#!/usr/bin/env python3
"""How far each TJX 2008-2009 encoding choice moves the classes (retro/README.md, "TJX"): the 105 dates are rebuilt in a scratch folder with one
choice changed and classified; the repository is untouched and no outcome is read.

    python3 retro/generators/tjx/sens_tjx.py <scratch folder>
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers)
json.dump(base, open(os.path.join(OUT, "main_tjx.json"), "w"), indent=0)
V = {}


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    o, o0 = r["op_k"] / r["rev_k"] * 100, r["op_prior_k"] / r["rev_prior_k"] * 100
    p.update(op_margin=round(o, 2), op_margin_bp=round((o - o0) * 100, 1))
    if r["inv_prior_m"]:
        p["inventory_pct"] = round((r["inv_m"] / r["inv_prior_m"] - 1) * 100, 1)
        p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


P = lambda f, q: next(p for p in f["prints"] if p["quarter"] == q)
G = lambda f, doc: next(g for g in f["guides"] if g["doc"] == doc)
H = lambda f, k: f["history_vintages"][k]["eps_normalized"]


def v_reported(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_gaap"])
    for q in ("Q4 FY08", "Q4 FY09"):
        a = P(f, q)["fy_actual"]
        a["eps_normalized"] = a["eps_reported"]
        for x in P(f, q).get("restates", {}).values():
            x["eps_normalized"] = x["eps_reported"]
    G(f, "Q3 FY08 release")["eps_guide"] = [1.58, 1.60]


V["reported EPS throughout, the one-offs in"] = (facts(v_reported), engine0, None)


def v_hist(f):
    for k in (0, 1):
        H(f, k).update({"2005": 1.21, "2006": 1.41})


V["fiscal 2005 and 2006 at reported EPS ($1.21, $1.41) to the FY2009 10-K"] = (facts(v_hist), engine0, None)


def v_hist9(f):
    H(f, 2).update({"2005": 1.25, "2006": 1.29})


V["fiscal 2005 and 2006 at the older adjusted $1.25 and $1.29 from the FY2009 10-K too"] = (facts(v_hist9), engine0, None)


def v_restate(f):
    P(f, "Q4 FY09").pop("restates")


V["fiscal 2008 not restated by the Q4 FY09 release"] = (facts(v_restate), engine0, None)


def v_adj09(f):
    G(f, "Q3 FY09 release")["eps_guide"] = [2.11, 2.15]


V["fiscal 2009 on the company's adjusted $2.11-2.15 (currency effects out) from the Q3 FY09 release"] = (facts(v_adj09), engine0, None)


def v_week53(f):
    for d in ("Q4 FY08 release", "Q1 FY09 release", "Q2 FY09 release", "Q3 FY09 release"):
        G(f, d)["eps_guide"] = [round(x - 0.09, 2) for x in G(f, d)["eps_guide"]]
    P(f, "Q4 FY09")["fy_actual"]["eps_normalized"] = 1.92
    H(f, 2)["2009"] = 1.92


V["fiscal 2009 without the 53rd week's nine cents"] = (facts(v_week53), engine0, None)


def v_seam(f):
    for v in f["history_vintages"]:
        v["eps_normalized"]["2001"] = v["eps_normalized"]["2002"]


V["no seam at 2002 (no fall in EPS in the history, BEAR flat)"] = (facts(v_seam), engine0, None)


def v_comps(f):
    for d, r in (("Q3 FY08", [4, 4]), ("Q4 FY08", [2, 3]), ("Q1 FY09", [2, 3]), ("Q2 FY09", [3, 3]), ("Q3 FY09", [1, 1]), ("Q2 FY10", [2, 3]), ("Q3 FY10", [5, 5])):
        G(f, d + " release").update(rev_guide=r, rev_guide_note="test")


V["the year's comparable store sales outlook as forward growth, not the latest quarter's net sales"] = (facts(v_comps), engine0, None)


def v_inv(f):
    for q, x in (("Q3 FY09", 3364.5), ("Q4 FY09", 2737.4), ("Q1 FY10", 2899.8), ("Q2 FY10", 3104.8)):
        P(f, q)["raw"]["inv_prior_m"] = x
        reprint(P(f, q))


V["inventory growth as the releases show it, Bob's Stores in the year-ago figure"] = (facts(v_inv), engine0, None)


def v_cc(f):
    P(f, "Q3 FY09")["comps_pct"] = 1


V["Q3 FY09 comparable store sales without foreign currency (+1%, not -1%)"] = (facts(v_cc), engine0, None)


def v_op(f):
    for p in f["prints"]:
        r = p["raw"]
        r["op_k"], r["op_prior_k"] = r["op_k"] - r["intrusion_k"][0] - r["impairment_k"][0], r["op_prior_k"] - r["intrusion_k"][1] - r["impairment_k"][1]
        r["intrusion_k"], r["impairment_k"] = [0.0, 0.0], [0.0, 0.0]
        reprint(p)


V["operating margins as reported, the computer intrusion provision in"] = (facts(v_op), engine0, None)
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
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line, flush=True)
