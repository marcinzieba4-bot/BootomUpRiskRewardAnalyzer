#!/usr/bin/env python3
"""How far each CVX 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read. Variants run in parallel processes.

    python3 retro/generators/cvx/sens_cvx_2022.py <scratch-out> [K/N]   # K/N: every Nth variant only
"""
import contextlib, copy, io, json, multiprocessing, os, re, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_cvx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("CVX"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_cvx with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_cvx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_cvx.json"), "w"), indent=0)
V = {}


def without(y):
    """year y excluded as distorted: out of the history (the NKE FY2018 rule), its own days out of the P/E window"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if y in v["eps_normalized"]:
            del v["eps_normalized"][y]
            v["eps_excluded"] = {**v.get("eps_excluded", {}), y: "variant"}
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"].update(eps_normalized=None, excluded_note="variant")
    return f


def annual(y, eps):
    """another EPS for year y, in the Q4 release's full-year actuals and in every vintage (an excluded year comes back in)"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if y in v["eps_normalized"] or y in v.get("eps_excluded", {}):
            v["eps_normalized"][y] = eps
            v.get("eps_excluded", {}).pop(y, None)
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == int(y):
            p["fy_actual"]["eps_normalized"] = eps
    return f


GAAP = {"2018": 7.74, "2019": 1.54, "2021": 8.14, "2022": 18.28, "2023": 11.36, "2024": 9.72, "2025": 6.63}


def gaap_only():
    """GAAP for every year the company also gives without special items (2019, distorted at GAAP, kept in)"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        v["eps_normalized"].update({y: x for y, x in GAAP.items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and str(a["fy"]) in GAAP:
            a["eps_normalized"] = GAAP[str(a["fy"])]
            a.pop("restates", None)
    return f


def recast20():
    """FY2020 at the $0.09 of the Q4 2021 release, from that release on (the FY2020 vintage keeps it excluded until then)"""
    f = copy.deepcopy(facts0)
    for v in f["history_vintages"]:
        if v["published"] > "2022-01-28":
            v["eps_normalized"]["2020"] = 0.09
            v["eps_excluded"].pop("2020")
    return f


# 1. the company's figures replaced by GAAP
V["GAAP for 2018 to 2025 in the place of the company's figures"] = (gaap_only(), engine0, None)
V["2020 kept in at the recast $0.09, from the FY2021 10-K"] = (recast20(), engine0, None)
# 2. years out of the history, their days out of the window
V["2015 excluded: out of the history, its days out of the window"] = (without("2015"), engine0, None)
V["2022 excluded: out of the history, its days out of the window"] = (without("2022"), engine0, None)
V["2016 derived without its named charges and gains ($1.01), kept in"] = (annual("2016", 1.01), engine0, None)
# 3. the other reading of BASE where the latest quarter compares with a 2020 quarter (prints of Q3 and Q4 2021) or grows by more than 40%
FWD = '    fwd = [latest["sales_pct"]] * 2\n'
V["BASE 0% where the latest quarter compares with a 2020 quarter"] = (facts0, engine0, (FWD, '    fwd = [0.0 if latest["fy"] == 2021 else latest["sales_pct"]] * 2\n'))
V["BASE capped at 40% revenue growth"] = (facts0, engine0, (FWD, '    fwd = [min(latest["sales_pct"], 40.0)] * 2\n'))
V["BASE at the decade's median revenue growth"] = (facts0, engine0, (FWD, """    rv_ = {int(k): v for k, v in h["revenue_usd_b"].items()}
    ys_ = sorted(rv_)
    gr_ = sorted((rv_[b] / rv_[a] - 1) * 100 for a, b in zip(ys_, ys_[1:]))
    fwd = [round(gr_[len(gr_) // 2] if len(gr_) % 2 else (gr_[len(gr_) // 2 - 1] + gr_[len(gr_) // 2]) / 2, 1)] * 2
"""))
# 6. BASE on the latest quarter's production growth instead of revenue growth (the XOM test)
V["BASE on the latest quarter's oil-equivalent production growth"] = (facts0, engine0, (FWD, '    fwd = [latest["production_pct"]] * 2\n'))
# 7. a five-year P/E window
V["a five-year P/E window"] = (facts0, engine0, ("if d > minus_years(as_of, 10) and", "if d > minus_years(as_of, 5) and"))
# 8. the EPS anchor: the four quarters reported by AS_OF instead of the last full year (no such rule in r2; shown for scale)
V["trailing four quarters' EPS as the current year's"] = (facts0, engine0, ("    eps_now = eps_hist[last_fy]\n",
    "    q4_ = round(sum([p['eps_q'] for p in facts['prints'] if p['published'] <= as_of][-4:]), 2)\n    eps_now = q4_ if q4_ > 0 else eps_hist[last_fy]\n"))
# 9. without the energy-transition factor pair (it nets to zero)
SIG = '        sig_name = "Energy transition: net effect on hydrocarbon demand"\n'
V["without the energy-transition factor pair"] = (facts0, engine0, (SIG, "        factors = []\n" + SIG))
# 10./11. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-8.0", "-16.0", "-74.0", "-15.0", "-1270.0")), ("XBULL", ("6.0", "7.0", "39.0", "6.0", "630.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    keys = ['float(LATEST["production_pct"])', 'float(LATEST["product_sales_pct"])', 'float(LATEST["sales_pct"])', 'float(LATEST["refinery_pct"])',
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])']
    for key, val in zip(keys, vals):
        assert blk.count(key) == 1, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], None)


def one(i):
    name = list(V)[i]
    f, e, sub = V[name]
    c, t, mv, span = diff(base, classify_all(f, e, f"v{sys.argv[2].replace(chr(47), chr(95)) if len(sys.argv) > 2 else 0}_{i}", variant_module(*sub) if sub else B))
    return f"{name}: {c} classes, {t} tiers {mv} {span or ''}"


if __name__ == "__main__":
    if len(sys.argv) > 2:
        k, n = map(int, sys.argv[2].split("/"))
        V = dict(list(V.items())[k - 1::n])
    with multiprocessing.get_context("fork").Pool(4) as pool:
        for line in pool.imap(one, range(len(V))):
            print(line)
