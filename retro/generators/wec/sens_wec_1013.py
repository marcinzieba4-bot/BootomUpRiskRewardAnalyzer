#!/usr/bin/env python3
"""How far each WEC 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/wec/sens_wec_1013.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_wec as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("WEC"), load_series("^GSPC")
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_wec with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_wec_variant")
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
json.dump(base, open(os.path.join(OUT, "main_wec_1013.json"), "w"), indent=0)
V = {}
# 1. GAAP throughout: the history, the Q4 prints' years and the quarters at GAAP EPS from continuing operations (the guides are GAAP)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    v["eps_normalized"] = dict(v["eps_gaap"])
for p in f["prints"]:
    if "fy_actual" in p:
        p["fy_actual"]["eps_normalized"] = p["fy_actual"]["eps_gaap"]
    r = p["raw"]
    r["eps_q"], r["eps_q_prior"] = r["eps_gaap_q"], r["eps_gaap_q_prior"]
    p.update(eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"], eps_pct=B.g1(r["eps_q_prior"], r["eps_q"]))
V["GAAP EPS from continuing operations throughout (2004-2006 unadjusted, the quarters too)"] = (f, engine0, B)
# 2. no EPS guide used: the last full year's EPS on every date (the rollover rule)
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 3. the investor presentations' ranges unused (only the ranges a release or a text 8-K states in words)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not g["doc"].startswith("investor presentation")]
V["the Item 7.01 investor presentations' ranges unused (releases and text 8-Ks only)"] = (f, engine0, B)
# 4. the 8-K dividend declarations unused (the releases' quarterly dividends and the vintages only)
f = copy.deepcopy(facts0)
f["dividends"] = [d for d in f["dividends"] if not d.get("declared")]
V["the 8-K dividend declarations unused"] = (f, engine0, B)
# 4b. 2000 excluded as if distorted (its $1.27 on net income, with the WICOR merger's costs and shares, sets BEAR's -29.1%): not
#     being the latest year, it takes the years before it, so the history and the P/E window start with 2001 (method r2)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    for k in ("eps_normalized", "eps_gaap", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends"):
        for y in ("1997", "1998", "1999", "2000"):
            v[k].pop(y, None)
    v["pe_window_start"] = "2001-01-01"
V["2000 excluded: history and window from 2001 (BEAR 2001-2002's -27.3%)"] = (f, engine0, B)
# 5. electric MWh n/r on every date (the latest print's signal at BASE throughout)
f = copy.deepcopy(facts0)
for p, nxt in zip(f["prints"], f["prints"][1:] + [{"published": "2099-01-01"}]):
    p["mwh"]["published"] = nxt["published"]       # public only once the print is the previous one (PREV_SEG's text)
V["electric MWh n/r on every latest print (the 10-Q or 10-K table unused)"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-7.0", "-27.0", "-1620.0", "-1210.0", "-72.0")), ("XBULL", ("8.0", "48.0", "410.0", "230.0", "206.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["mwh_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["opm_bp"])', '_f(LATEST["ptm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
