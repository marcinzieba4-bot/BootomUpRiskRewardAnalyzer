#!/usr/bin/env python3
"""How far each KO 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/ko/sens_ko.py <scratch-out>
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ko as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("KO"), load_series("^GSPC")
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_ko with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_ko_variant")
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
json.dump(base, open(os.path.join(OUT, "main_ko.json"), "w"), indent=0)
V = {}
FWD = '    fwd = [latest["sales_exfx_pct"]] * 2\n'
WIN = "if d > minus_years(as_of, 10) and"


def eps_basis(change):
    """every vintage's EPS history and the Q4 prints' full years, changed in place"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        change(v["eps_normalized"], v["eps_gaap"])
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            e = {str(a["fy"]): a["eps"]}
            change(e, {str(a["fy"]): a["eps_gaap"]})
            a["eps"] = e[str(a["fy"])]
    return f


def without(v, _):
    for y, x in (("1999", 0.38), ("2000", 0.60)):
        if y in v:
            v[y] = round(v[y] + x, 2)


V["GAAP diluted EPS in every year (2002 $1.60, 2006 $2.16, 2007 $2.57, 2008 $2.49)"] = (eps_basis(lambda e, g: e.update(g)), engine0, None)
V["1999 and 2000 derived without the listed items ($1.36, $1.48)"] = (eps_basis(without), engine0, None)
V["1999 and 2000 out: the history and the P/E window from 2001"] = (copy.deepcopy(facts0), engine0, None)
for v in V["1999 and 2000 out: the history and the P/E window from 2001"][0]["history_vintages"]:
    v["pe_window_start"] = "2001-01-01"
    for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m"):
        for y in [y for y in v[k] if y < "2001"]:
            del v[k][y]
V["BASE on net revenue growth as reported, currency in"] = (facts0, engine0, (FWD, '    fwd = [latest["sales_pct"]] * 2\n'))
V["BASE excluding currency and structural changes"] = (facts0, engine0, (FWD, '    fwd = [latest["sales_exfx_pct"] - latest["structural_pts"]] * 2\n'))
V["BASE on unit case volume growth"] = (facts0, engine0, (FWD, '    fwd = [latest["volume_pct"]] * 2\n'))
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    r["oi_m"], r["oi_prior_m"] = r["oi_gaap_m"], r["oi_gaap_prior_m"]
    m, m0 = r["oi_m"] / r["rev_m"] * 100, r["oi_prior_m"] / r["rev_prior_m"] * 100
    p.update(op_margin=round(m, 2), op_margin_prior=round(m0, 2), margin_bp=round((m - m0) * 100 + 0.0, 1))
V["the quarters' operating margin at GAAP"] = (f, engine0, None)
V["a five-year P/E window"] = (facts0, engine0, (WIN, "if d > minus_years(as_of, 5) and"))
# every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("0.0", "-440.0", "-8.0", "7.0", "-1330.0")), ("XBULL", ("9.0", "430.0", "12.0", "-3.0", "920.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["volume_pct"])', 'float(LATEST["gross_bp"])', 'float(LATEST["sales_pct"])', 'float(LATEST["sga_gap"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["margin_bp"])']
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
            print(line)
