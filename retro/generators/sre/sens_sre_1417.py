#!/usr/bin/env python3
"""How far each SRE 2014-2017 judgement call moves the classes: rebuild the 208 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sre/sens_sre_1417.py <scratch-out>
"""
import contextlib, copy, io, json, os, runpy, shutil, sys, types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_sre as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("SRE"), load_series("^GSPC")
dates = weekly_dates("2014-01-06", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 208
tax = T.load_taxonomy()


def variant_module(old, new):
    """A copy of build_sre with one line of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    assert src.count(old) == 1, old
    m = types.ModuleType("build_sre_variant")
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
json.dump(base, open(os.path.join(OUT, "main_sre_1417.json"), "w"), indent=0)
V = {}


def from_year(f, y0):
    """The history and the P/E window start with y0 (the years before it leave every vintage)."""
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends", "eps_sources", "eps_rows",
                  "revenue_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = max(v["pe_window_start"], f"{y0}-01-01")



g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)


def set_eps(p, e1, e0):
    p.update(eps_q=e1, eps_q_prior=e0, eps_pct=g1(e0, e1))


# 1. the LNG development expenses read as a one-off: FY2015 at the Q4 2015 release's adjusted $5.21, the 2015 ranges used as
#    published, the 2015 quarters' and Q1 2016's EPS at the releases' adjusted figures
ADJ_LNG = {"Q1 2015": (1.71, 1.03), "Q2 2015": (1.03, 1.08), "Q3 2015": (1.00, 1.39), "Q4 2015": (1.47, 1.23), "Q1 2016": (1.47, 1.71)}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] == "FY15":
        v["eps_normalized"]["2015"] = 5.21
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] != 2015]
for p in f["prints"]:
    if p["quarter"] in ADJ_LNG:
        p["raw"]["eps_adj"], p["raw"]["eps_adj_prior"] = ADJ_LNG[p["quarter"]]
        set_eps(p, *ADJ_LNG[p["quarter"]])
V["the LNG development expenses read as a one-off (FY2015 $5.21, the 2015 ranges used, adjusted quarters)"] = (f, engine0, B)
# 2. only the 2015 ranges used as published (the history and prints as decided)
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] != 2015]
V["the 2015 ranges used as published"] = (f, engine0, B)
# 3. GAAP throughout: the history's 2011-2016 at GAAP, the GAAP ranges where a release gives one, the prints as reported
GAAP = {"2011": 5.51, "2012": 3.48, "2013": 4.01, "2014": 4.63, "2015": 5.37, "2016": 5.46}
GAAP_G = {("SE59", 2016): [5.00, 5.40], ("SE63", 2017): [4.95, 5.25]}
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2014-01-01":
        v["eps_normalized"].update({y: x for y, x in GAAP.items() if y in v["eps_normalized"]})
for g in f["eps_guides"]:
    if (g["source"], g["fy"]) in GAAP_G:
        g["eps_guide"] = GAAP_G[(g["source"], g["fy"])]
for p in f["prints"]:
    if p["published"] >= "2014-01-01" and "eps_adj" in p["raw"]:
        r = p["raw"]
        del r["eps_adj"], r["eps_adj_prior"]
        set_eps(p, r["eps_q"], r["eps_q_prior"])
V["GAAP throughout (history 2011-2016, GAAP ranges where given, prints as reported)"] = (f, engine0, B)
# 4. the California utilities' earnings as reported (no SDG&E or SoCalGas adjusted figure)
f = copy.deepcopy(facts0)
for p in f["prints"]:
    r = p["raw"]
    if p["published"] >= "2014-01-01" and "util_adj_m" in r:
        del r["util_adj_m"], r["util_adj_prior_m"]
        p["util_pct"] = g1(r["util_prior_m"], r["util_m"])
V["the California utilities' earnings as reported"] = (f, engine0, B)
# 5. no EPS guide used: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-46.0", "-58.0", "-57.0", "-1060.0", "-79.0")), ("XBULL", ("31.0", "28.0", "30.0", "850.0", "34.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["urev_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["ptm_bp"])',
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
