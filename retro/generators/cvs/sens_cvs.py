"""How far each encoding choice of the CVS series moves its classes and tiers, 2008-2009 (retro/README.md, "CVS"). Point-in-time outputs only: no
outcome is read.

    python3 retro/generators/cvs/sens_cvs.py <scratch>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cvs as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CVS"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_cvs with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_cvs_variant")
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
json.dump(base, open(os.path.join(OUT, "main_cvs.json"), "w"), indent=0)
V = {}


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    p["sales_pct"] = round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1)
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


# 1. the merger and Longs quarters: the whole-company growth replaced
def growth(fn):
    def f_(f):
        for p in f["prints"]:
            g = fn(p)
            if g is not None:
                p["raw"]["rev_prior_m"] = p["raw"]["rev_m"] / (1 + g / 100)
                r = p["raw"]
                for k, lab in (("gp_prior_m", "gross_margin"), ("op_prior_m", "op_margin")):        # keep the year-ago margins, only growth moves
                    r[k] = r["rev_prior_m"] * (p[lab] - p[lab + "_bp"] / 100) / 100
                reprint(p)
                for k, a, b in (("gross_margin", "gp_m", "gp_prior_m"), ("op_margin", "op_m", "op_prior_m")):
                    p[k + "_bp"] = round((r[a] / r["rev_m"] - r[b] / r["rev_prior_m"]) * 1e4, 1)
    return f_


MQ = ("Q2 FY07", "Q3 FY07", "Q4 FY07", "Q1 FY08")
LQ = ("Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09")
# the pharmacy services segment's growth on the releases' comparable basis (Caremark in both years) and the retail segment's as reported, weighted
# by revenue: 10,554.1/10,309.9, 10,662.6/10,089.7, 11,611.4/10,301.6 and 10,764.7/10,520.9
PBM = {"Q2 FY07": 10554.1 / 10309.9, "Q3 FY07": 10662.6 / 10089.7, "Q4 FY07": 11611.4 / 10301.6, "Q1 FY08": 10764.7 / 10520.9}


def comparable(p):
    if p["quarter"] in PBM:
        (_, a, ga), (_, b, _) = p["segments"]
        return round(((a + b) / (a / (1 + ga / 100) + b / PBM[p["quarter"]]) - 1) * 100, 1)


V["the four Caremark quarters' growth on the segments' comparable basis"] = (facts(growth(comparable)), engine0, None)
V["the four Caremark quarters' growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"] if p["quarter"] in MQ else None)), engine0, None)
V["the four Caremark quarters' growth at 0%"] = (facts(growth(lambda p: 0.0 if p["quarter"] in MQ else None)), engine0, None)
V["the Longs quarters' growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"] if p["quarter"] in LQ else None)), engine0, None)
V["every quarter's growth at same-store sales"] = (facts(growth(lambda p: p["comps_pct"])), engine0, None)


# 2. no share-count term
BB = "BUYBACK           = _cagr("
assert engine0.count(BB) == 1
V["no share-count term (the merger's shares not read as dilution)"] = (facts0, engine0.replace(BB, "BUYBACK           = 0 * _cagr("), None)


# 3. EPS as reported in every year
def gaap(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_gaap"])


V["every year at reported EPS (2001 $1.00, 1997 $0.19)"] = (facts(gaap), engine0, None)


# 4. 'adjusted EPS' for 2007-2009, which adds back amortization: $2.07, $2.44 and the ranges of 2009
def adj(f):
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] = {2007: 2.07, 2008: 2.44}[a["fy"]]
    for v in f["history_vintages"]:
        for y, x in (("2006", 1.72), ("2007", 2.07), ("2008", 2.44)):
            if y in v["eps_normalized"]:
                v["eps_normalized"][y] = x
    for g in f["guides"]:
        if g["published"] == "2009-08-04":
            g["eps_guide"] = [2.59, 2.64]
        if g["published"] == "2009-11-05":
            g.update(eps_guide=[2.61, 2.64], eps_guide_note="test")


V["2006-2009 on the company's adjusted EPS, amortization added back"] = (facts(adj), engine0, None)


# 5. the 2009 range of January 2009, known from the August release only, from the Q4 print on (a test only)
def jan09(f):
    f["guides"].append({"fy": 2009, "published": "2009-02-19", "source": "CV22", "doc": "test", "eps_guide": [2.37, 2.45], "eps_guide_note": "test"})
    f["guides"].sort(key=lambda g: g["published"])


V["fiscal 2009 EPS at $2.37-2.45 from 2009-02-19"] = (facts(jan09), engine0, None)
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
for lab, k in (("BEAR", 0), ("XBULL", 3)):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for sig, key in (("comps", 'LATEST["comps_pct"]'), ("gross_margin", 'float(LATEST["gross_margin_bp"])'), ("revenue", 'float(LATEST["sales_pct"])'),
                     ("inventory_gap", 'float(LATEST["inventory_gap_pp"])'), ("op_margin", 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])')):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, str(float(B.ENGINE_THRESHOLDS[sig][k])))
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
