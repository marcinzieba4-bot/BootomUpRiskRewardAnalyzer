import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_tgt as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("TGT"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_tgt with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_tgt_variant")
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
json.dump(base, open(os.path.join(OUT, "main_tgt.json"), "w"), indent=0)
V = {}


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def reprint(p):
    """a print's rates re-derived from its (altered) raw figures, as check_print expects them"""
    r = p["raw"]
    p["sales_pct"] = r.get("company_growth_pct", round((r["rev_m"] / r["rev_prior_m"] - 1) * 100, 1))
    p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


# 1. fiscal 2007 on the last full year's EPS: the $3.60 read as withdrawn by the later 'below $3.60'
def no360(f):
    f["guides"] = [g for g in f["guides"] if "eps_guide" not in g]


V["the $3.60 for fiscal 2007 read as withdrawn, FY06's $3.21 standing"] = (facts(no360), engine0, None)


# 2. the FY2007 10-K's 8-9% sales growth read as withdrawn by the Q1 FY08 10-Q's words, or never entered
def no89(f):
    f["guides"] = [g for g in f["guides"] if "rev_guide" not in g]


V["the 8-9% sales growth for fiscal 2008 not used, the latest quarter's growth instead"] = (facts(no89), engine0, None)


# 3. Q4 FY07 growth as reported against the 14-week quarter
def rep(f):
    p = next(p for p in f["prints"] if p["quarter"] == "Q4 FY07")
    p["raw"].pop("company_growth_pct")
    p.pop("growth_note")
    reprint(p)


V["Q4 FY07 growth as reported (+0.8% against 14 weeks)"] = (facts(rep), engine0, None)


# 4. retail sales alone as the growth measure (BASE, the growth signal, the inventory gap), credit card revenues out
def retail(f):
    for p in f["prints"]:
        if "company_growth_pct" not in p["raw"]:
            r = p["raw"]
            p["sales_pct"] = r["company_growth_pct"] = round((r["sales_m"] / r["sales_prior_m"] - 1) * 100, 1)
            p["inventory_gap_pp"] = round(p["inventory_pct"] - p["sales_pct"], 1)


V["retail sales growth, credit card revenues out"] = (facts(retail), engine0, None)


# 5. 1997-1999 at reported EPS instead of the company's figures before unusual items
def gaap(f):
    for v in f["history_vintages"]:
        v["eps_normalized"] = dict(v["eps_gaap"])


V["1997-1999 at reported EPS"] = (facts(gaap), engine0, None)


# 6. one basis: the history and the P/E window from fiscal 2000, without the years that include Marshall Field's and Mervyn's
def one_basis(f):
    for v in f["history_vintages"]:
        first = min(v["diluted_shares_m"])
        for k in ("eps_normalized", "revenue_usd_b"):
            v[k] = {y: x for y, x in v[k].items() if y >= "2000"}
        v["diluted_shares_m"]["2000"] = 913.0             # FY2002 10-K, diluted average common shares
        v["diluted_shares_m"].pop(first)
        v["pe_window_start"] = "2000-01-30"


V["the history and the P/E window from fiscal 2000, Target alone"] = (facts(one_basis), engine0, None)
# 7. five years of P/E
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 8. the EPP floor at the 10th-percentile P/E instead of the median of the yearly lows
FL = "EPP_MIN_PE = float(math.floor(_median([pe for _, pe, _ in YEARLY_MIN_PE])))"
assert engine0.count(FL) == 1
V["the EPP floor at the 10th-percentile P/E"] = (facts0, engine0.replace(FL, 'EPP_MIN_PE = float(math.floor(PE_PCTL["p10"]))'), None)
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-2.0", "-80.0", "4.0", "17.0", "-60.0")), ("XBULL", ("6.0", "90.0", "13.0", "-6.0", "140.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['LATEST["comps_pct"]', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["inventory_gap_pp"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["op_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


# 11. fiscal 2008 EPS as the words of its last two months imply: nine months' $2.06 plus less than 86 cents, from 2009-02-05 (a test only)
def words08(f):
    f["guides"].append({"fy": 2008, "published": "2009-02-05", "source": "TG32", "doc": "test", "eps_guide": [2.90, 2.90], "eps_guide_note": "test"})


V["fiscal 2008 EPS at $2.90 from 2009-02-05 (nine months plus the words' ceiling)"] = (facts(words08), engine0, None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line, flush=True)
