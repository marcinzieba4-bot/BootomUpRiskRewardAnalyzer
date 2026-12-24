#!/usr/bin/env python3
"""How far each SRE 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sre/sens_sre_1013.py <scratch-out>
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
dates = weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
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
json.dump(base, open(os.path.join(OUT, "main_sre_1013.json"), "w"), indent=0)
V = {}


def from_year(f, y0):
    """The history and the P/E window start with y0 (the years before it leave every vintage)."""
    for v in f["history_vintages"]:
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "fiscal_year_ends", "eps_sources", "eps_rows",
                  "revenue_sources", "shares_sources"):
            v[k] = {y: x for y, x in v[k].items() if int(y) >= y0}
        v["pe_window_start"] = max(v["pe_window_start"], f"{y0}-01-01")



GAAP = {"FY10": {"2010": 2.98}, "FY11": {"2010": 2.98, "2011": 5.62}, "FY12": {"2011": 5.51, "2012": 3.48}}
GAAP_G = {("SE32", 2011): [5.15, 5.45], ("SE33", 2011): [5.14, 5.44], ("SE38", 2012): [3.46, 3.76], ("SE39", 2012): [3.21, 3.51]}


def gaap_prints(f):
    for p in f["prints"]:
        r = p["raw"]
        if "eps_adj" in r:
            del r["eps_adj"], r["eps_adj_prior"]
            g = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)
            p.update(eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"], eps_pct=g(r["eps_q_prior"], r["eps_q"]))


# 1. GAAP throughout: the history's 2010-2012 at GAAP, the guides at the GAAP ranges where given (the SONGS-excluded 2013 range has no
#    GAAP range and stays), the prints' EPS as reported
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] >= "2010-01-01" and v["fy_label"] in GAAP and v["published"] != "2012-05-14":
        v["eps_normalized"].update(GAAP[v["fy_label"]])
for g in f["eps_guides"]:
    if (g["source"], g["fy"]) in GAAP_G:
        g["eps_guide"] = GAAP_G[(g["source"], g["fy"])]
gaap_prints(f)
V["GAAP throughout (history, guides where a GAAP range is given, prints)"] = (f, engine0, B)
# 2. the prints' EPS as reported only
f = copy.deepcopy(facts0)
gaap_prints(f)
V["the prints' EPS as reported (no adjusted quarter)"] = (f, engine0, B)
# 3. the 2010 range 'excluding Sempra Commodities' used as published (no basis statement)
f = copy.deepcopy(facts0)
f["basis_statements"] = []
V["the Q3 2010 range excluding Sempra Commodities used as published"] = (f, engine0, B)
# 4. the flow-through adjusted 2010 ($3.93) and 2011 ($4.47) kept after the 2012 recast (the recast and FY2012 vintages)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["published"] in ("2012-05-14",):
        v["eps_normalized"].update({"2010": 3.93, "2011": 4.47})
    if v["fy_label"] == "FY12":
        v["eps_normalized"].update({"2010": 3.93})
V["the flow-through adjusted 2010-2011 kept after the 2012 recast"] = (f, engine0, B)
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
