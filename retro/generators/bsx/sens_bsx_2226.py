#!/usr/bin/env python3
"""How far each BSX 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/bsx/sens_bsx_2226.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_bsx as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("BSX"), load_series("^GSPC")
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259, len(dates)
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_bsx with one passage of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_bsx_variant")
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
json.dump(base, open(os.path.join(OUT, "main_bsx_2226.json"), "w"), indent=0)
V = {}
NEW = lambda x: x["published"] >= "2022-01-01"


def keep_year(f, y, label):
    """A year excluded by the one-off tests kept at its GAAP EPS (from its Q4 print and in every later vintage)."""
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a and a["fy"] == y:
            a.update(eps_normalized=a["eps_gaap"], eps_basis="GAAP")
    for v in f["history_vintages"]:
        if str(y) in v["eps_excluded"]:
            v["eps_excluded"].pop(str(y))
            v["eps_normalized"][str(y)] = v["eps_gaap"][str(y)]
            v["eps_basis"][str(y)] = "GAAP"
    V[label] = (f, engine0, B)


# 1. FY2022 kept at GAAP ($0.45: its listed one-offs, summed, $1,121M against $698M of net income; the AAPL FY2002 test not applied)
keep_year(copy.deepcopy(facts0), 2022, "FY2022 kept at GAAP (the AAPL FY2002 test not applied)")
# 2./3. the earlier ranges' calls, still in the ten-year window: FY2017 and FY2019 kept at GAAP
keep_year(copy.deepcopy(facts0), 2017, "FY2017 kept at GAAP (the 2018-2021 call)")
keep_year(copy.deepcopy(facts0), 2019, "FY2019 kept at GAAP (the 2018-2021 call)")
# 4. the company's adjusted EPS throughout (amortization read as a one-off): every year at its adjusted figure and the adjusted
#    guides as current-year EPS (the 2014-2017 figures for 2012-2016, the releases' for 2017-2025)
f = copy.deepcopy(facts0)
adj = {"2012": 0.66, "2013": 0.73, "2014": 0.84, "2015": 0.93, "2016": 1.11, "2017": 1.26, "2018": 1.47, "2019": 1.58, "2020": 0.96,
       "2021": 1.63, "2022": 1.71, "2023": 2.05, "2024": 2.51, "2025": 3.06}
for v in f["history_vintages"]:
    if not NEW(v):
        continue
    for y in list(v["eps_excluded"]) + list(v["eps_normalized"]):
        v["eps_normalized"][y] = adj[y]
    v["eps_excluded"] = {}
for p in f["prints"]:
    a = p.get("fy_actual")
    if a and NEW(p):
        a.update(eps_normalized=adj[str(a["fy"])], eps_basis="adjusted")
for g in f["guides"]:
    if NEW(g) and g.get("eps_adj"):
        g["eps_guide"] = list(g["eps_adj"])
        g.pop("adj_only", None)
    if NEW(g) and g.get("scope") == "eps":
        g["withdrawn"] = False
V["adjusted EPS throughout (amortization as a one-off)"] = (f, engine0, B)
# 5. the 8-K of 2025-05-28 unread (the FY2025 GAAP EPS guide of the Q1 2025 release stands)
f = copy.deepcopy(facts0)
f["guides"] = [g for g in f["guides"] if g.get("scope") != "eps"]
V["the 2025 GAAP EPS guide's non-reaffirmation unread"] = (f, engine0, B)
# 6. the 8-K of 2026-09-08 unread (the Q3 2026 guide of the Q2 2026 release stands)
f = copy.deepcopy(facts0)
f["q_updates"] = [x for x in f["q_updates"] if not (x["kind"] == "withdrawn" and NEW(x))]
f["guides"] = [g for g in f["guides"] if not (g.get("withdrawn") and NEW(g) and g.get("scope") != "eps")]
V["the 2026-09-08 withdrawal unread"] = (f, engine0, B)
# 7. the releases' U.S. and international dollars unused (n/r)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    if NEW(p) and p["raw"]["us_m"] is not None:
        p["raw"].update(us_m=None, us_prior_m=None, intl_m=None, intl_prior_m=None, divested_m=None, divested_prior_m=None)
        p.update(us_pct=None, intl_pct=None)
V["the U.S. and international dollars unused (n/r)"] = (f, engine0, B)
# 5. a five-year P/E window
mod = variant_module("d > minus_years(as_of, 10) and", "d > minus_years(as_of, 5) and")
V["a five-year P/E window"] = (facts0, engine0, mod)
# 6. BASE on the latest quarter's constant-currency growth on every date (no guide, estimate or withdrawal read)
mod = variant_module('    qg = latest["q_guide"]\n',
                     '    qg = {"quarter": "X", "eps_gaap": [0, 0], "rev_usd_b": [1, 1], "lc_range": [latest["lc_pct"]] * 2, "lc_quote": "CONTROL", "year_ago_source": latest["source"]}\n')
V["BASE on the latest quarter's constant-currency growth"] = (facts0, engine0, mod)
# 7. no net buyback term
e = engine0.replace("BUYBACK           = _cagr(SHARES_HIST[max(SHARES_HIST)], SHARES_HIST[min(SHARES_HIST)], max(SHARES_HIST) - min(SHARES_HIST))",
                    "BUYBACK           = 0.0")
assert e != engine0
V["no net buyback term"] = (facts0, e, B)
# 8./9. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-29.0", "-17.0", "-31.0", "-1190.0", "-11470.0")), ("XBULL", ("82.0", "37.0", "62.0", "470.0", "3210.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("(THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["us_pct"])', '_f(LATEST["intl_pct"])', 'float(LATEST["sales_pct"])',
                         'float(LATEST["gross_margin_bp"])',
                         'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])'), vals):
        assert key in blk, key
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B)
for name, (f, e, m) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff(base, r)
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
