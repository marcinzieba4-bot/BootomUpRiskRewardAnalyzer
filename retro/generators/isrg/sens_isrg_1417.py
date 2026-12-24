#!/usr/bin/env python3
"""How far each ISRG 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/isrg/sens_isrg_1417.py <scratch-out>

The figures the variants use that the fact sheet does not carry are the company's own, from the filings read in the same session
(retro/README.md, "ISRG 2014-2017"): GAAP FY2012 $15.98 and FY2013 $16.73 (Item 6), the Q1 2014 revenue excluding the Xi trade-out
deferral (down 20%, the 8-K of 2014-04-08), and FY2014's $82.4 million of pre-tax product liability litigation charges (the Q4 2014
release), taken off at the year's 23.72% tax rate and 37.7 million diluted shares (a derived figure, never published).
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_isrg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("ISRG"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(*pairs):
    """A copy of build_isrg with lines of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in pairs:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    m = types.ModuleType("build_isrg_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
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


def rederive(p):
    r = p["raw"]
    mg = lambda x, y: round(x / y * 100, 2)
    gr = lambda x, y: round((x / y - 1) * 100 + 0.0, 1)
    g, g0 = mg(r["gp_m"], r["rev_m"]), mg(r["gp_prior_m"], r["rev_prior_m"])
    m, m0 = mg(r["oi_m"], r["rev_m"]), mg(r["oi_prior_m"], r["rev_prior_m"])
    t, t0 = mg(r["pti_m"], r["rev_m"]), mg(r["pti_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=gr(r["rev_m"], r["rev_prior_m"]), ia_pct=gr(r["ia_m"], r["ia_prior_m"]),
             sys_pct=gr(r["sys_m"], r["sys_prior_m"]), gm=g, gm_bp=round((g - g0) * 100, 1), opm=m, opm_bp=round((m - m0) * 100, 1),
             ptm=t, ptm_bp=round((t - t0) * 100, 1), eps_q=r["eps_q"], eps_pct=gr(r["eps_q"], r["eps_q_prior"]))


base = classify_all(facts0, engine0, "main")
cnt, tiers = {}, {}
for d in dates:
    cnt[base[d][0]] = cnt.get(base[d][0], 0) + 1
    tiers[base[d][1]] = tiers.get(base[d][1], 0) + 1
print("main:", cnt, tiers, flush=True)
json.dump(base, open(os.path.join(OUT, "main_isrg_1417.json"), "w"), indent=0)
V = {}
# 1. GAAP throughout: FY2012 and FY2013 at GAAP, no restatement from the Q4 2013 release
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for y, e in (("2012", 15.98), ("2013", 16.73)):
        if y in v["eps_normalized"]:
            v["eps_normalized"][y] = e
for p in f["prints"]:
    if p["quarter"] == "Q4 2013":
        p["fy_actual"]["eps_normalized"] = 16.73
        p["fy_actual"].pop("restates")
V["GAAP throughout (FY2012 $15.98, FY2013 $16.73)"] = (f, engine0, B)
# 2. the 2008-2009 call: FY2004-FY2005 out of the EPS history and the window (from FY2006)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: x for y, x in v["eps_normalized"].items() if int(y) >= 2006}
    v["pe_window_start"] = "2006-01-01"
V["FY2004-FY2005 EPS out (EPS history and window from FY2006)"] = (f, engine0, B)
# 3. FY2014 without its litigation charges (derived)
f = copy.deepcopy(facts0)
e14 = round(11.11 + 82.4 * (1 - 0.2372) / 37.7, 2)
for v in f["history_vintages"]:
    if "2014" in v["eps_normalized"]:
        v["eps_normalized"]["2014"] = e14
for p in f["prints"]:
    if p["quarter"] == "Q4 2014":
        p["fy_actual"]["eps_normalized"] = e14
V[f"FY2014 without its litigation charges (derived ${e14})"] = (f, engine0, B)
# 4. the preliminary-results estimates unused (2014-2017)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g["published"] < "2014-01-01" or "q_rev_guide" not in g]
V["the preliminary-results 8-Ks' quarter estimates unused"] = (f, engine0, B)
# 5. the Q1 2014 estimate excluding the Xi trade-out deferral
f = copy.deepcopy(facts0)
for g in f["guides"]:
    for qg in g.get("q_rev_guide", []):
        if qg["quarter"] == "Q1 2014":
            qg["pct"] = [-20, -20]
V["the Q1 2014 estimate excluding the Xi deferral (-20%)"] = (f, engine0, B)
# 6. the procedure growth estimates read as the year's revenue guide
f = copy.deepcopy(facts0)
for g in f["guides"]:
    if "procedure_growth" in g:
        g["rev_growth"], g["rev_basis"] = g.pop("procedure_growth"), "procedure growth (variant)"
        g.pop("revenue_words", None)
V["the procedure growth estimates as the year's revenue guide"] = (f, engine0, B)
# 7. no net buyback term
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 8. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, variant_module(
    ('    window = [d for d in days if d > minus_years(as_of, 10) and', '    window = [d for d in days if d > minus_years(as_of, 5) and')))
# 9./10. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("43.0", "-8.0", "-9.0", "-1800.0", "-760.0")), ("XBULL", ("102.0", "65.0", "161.0", "10810.0", "2260.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["ia_pct"])', '_f(LATEST["sys_pct"])', '_f(LATEST["sales_pct"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else _f(LATEST["opm_bp"])',
                         '_f(LATEST["gm_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
