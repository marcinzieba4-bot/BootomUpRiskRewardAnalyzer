#!/usr/bin/env python3
"""How far each ISRG 2008-2009 judgement call moves the classes: rebuild the 105 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/isrg/sens_isrg.py <scratch-out>

The figures the variants use that the fact sheet does not carry are the company's own, from the filings read in the same session
(retro/README.md, "ISRG"): the Q2 2009 release's figures excluding the Si upgrade deferral (Q1 2009 revenue $208.5 million and EPS
$1.02; Q2 2009 $246.8 million and $1.40) and the Q1 2009 release's split of the deferral ($18.0 million of system revenue and $2.1
million of accessory revenue; the Q2 2009 release's $12.4 million of the $13.8 million recognized was systems revenue).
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
dates = weekly_dates("2008-01-01", "2009-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 105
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
json.dump(base, open(os.path.join(OUT, "main_isrg.json"), "w"), indent=0)
V = {}
# 1. FY2005 excluded as distorted (its $22.2M one-time deferred tax benefit read against the year's income, and the 2004-2005 years taxed
#    at little or nothing): not the latest year, so it takes the years before it and the history and the window start with FY2006
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = {y: x for y, x in v["eps_normalized"].items() if int(y) >= 2006}   # revenue and shares kept (the
    v["pe_window_start"] = "2006-01-01"                                                          # engine's median needs two years)
V["FY2004-FY2005 EPS out (EPS history and window from FY2006)"] = (f, engine0, B)
# 2. the 8-K of 2009-01-07 unused (its Q4 2008 estimate and its 2009 'approximately 15%'): BASE the latest quarter's growth
f = copy.deepcopy(facts0)
f["guides"] = []
V["the 8-K of 2009-01-07 unused (no guide)"] = (f, engine0, B)
# 3. the Q1 and Q2 2009 prints at the company's figures excluding the Si upgrade deferral (no cost was deferred, so gross profit,
#    operating and pre-tax income move with revenue)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if p["quarter"] in ("Q1 2009", "Q2 2009"):
        d_rev, d_sys, d_eps = (20.1, 18.0, 1.02) if p["quarter"] == "Q1 2009" else (-13.8, -12.4, 1.40)
        r = p["raw"]
        r["rev_m"] += d_rev
        r["sys_m"] += d_sys
        r["ia_m"] += round(d_rev - d_sys, 1)
        for k in ("gp_m", "oi_m", "pti_m"):
            r[k] += d_rev
        r["eps_q"] = d_eps
        rederive(p)
mod3 = variant_module(('    for p in [p for p in facts["prints"] if p["published"] <= as_of]:   # a print public on AS_OF must match its raw figures\n'
                       '        check_print(p)\n', ''))
V["Q1-Q2 2009 at the figures excluding the Si deferral"] = (f, engine0, mod3)
# 4. no net buyback term (the 2004-2008 share issuance not read as dilution in BASE)
e4 = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[_SY[-1]], SHARES_HIST[_SY[0]], _SY[-1] - _SY[0]) if len(_SY) > 1 else 0.0",
                     "BUYBACK           = 0.0")
assert e4 != engine0
V["no net buyback term"] = (facts0, e4, B)
# 5. rule T without the start-up years (revenue and margin changes from 2002, as the product lines): thresholds over 2002-2006
#    (revenue 3/27/51/64%, operating margin -1790/-140/1500/2820bp, gross margin -630/-100/420/1540bp, by rule T's own arithmetic)
e5 = engine0
for old, new in (('("Revenue growth", "% YoY", -9.0, 27.0, 64.0, 161.0,', '("Revenue growth", "% YoY", 3.0, 27.0, 51.0, 64.0,'),
                 ('(MARGIN_SIGNAL_NAME, "bp YoY", -1800.0, -140.0, 1510.0, 10810.0,', '(MARGIN_SIGNAL_NAME, "bp YoY", -1790.0, -140.0, 1500.0, 2820.0,'),
                 ('("Gross margin change (GAAP)", "bp YoY", -760.0, -100.0, 550.0, 2260.0,', '("Gross margin change (GAAP)", "bp YoY", -630.0, -100.0, 420.0, 1540.0,')):
    assert old in e5, old
    e5 = e5.replace(old, new)
V["rule T from 2002 (start-up years out)"] = (facts0, e5, B)
# 6./7. every data signal at its BEAR or XBULL value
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
