#!/usr/bin/env python3
"""How far each SRE 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (in memory, into a
scratch folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/sre/sens_sre_1821.py <scratch-out>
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
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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
json.dump(base, open(os.path.join(OUT, "main_sre_1821.json"), "w"), indent=0)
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



def diff_in(a, b, lo, hi):
    ds = [d for d in dates if lo <= d <= hi]
    ch = [d for d in ds if a[d][0] != b[d][0]]
    mv = {}
    for d in ch:
        k = f"{a[d][0]}->{b[d][0]}"
        mv[k] = mv.get(k, 0) + 1
    return len(ch), sum(a[d][1] != b[d][1] for d in ds), mv, (ch[0], ch[-1]) if ch else None


NEW = lambda v: v["published"] >= "2018-01-01"
# 1. GAAP throughout: each new vintage's years at the 10-K's own GAAP figures (FY2017 at $1.01, then $1.24 from continuing operations,
#    excluded by the AAPL FY2002 test: the TCJA's $870 million exceeds its income), 2011-2012 at GAAP, the GAAP ranges where a release
#    gives one, the prints as reported
GAAP_V = {"FY17": {"2013": 4.01, "2014": 4.63, "2015": 5.37, "2016": 5.46},
          "FY18": {"2014": 4.63, "2015": 5.37, "2016": 5.46, "2018": 3.42},
          "FY19": {"2015": 4.71, "2016": 4.65, "2018": 2.84, "2019": 6.13},
          "FY20": {"2015": 4.71, "2016": 4.65, "2018": 2.84, "2019": 6.13, "2020": 6.58}}
GAAP_G = {("SE69", 2018): [2.83, 3.44], ("SE70", 2018): [2.83, 3.44], ("SE75", 2019): [6.50, 7.00], ("SE76", 2020): [12.78, 14.26],
          ("SE78", 2020): [11.88, 13.02], ("SE79", 2020): [12.59, 13.19]}


def gaap_hist(f, keys):
    for v in f["history_vintages"]:
        if NEW(v):
            v["eps_normalized"].update({"2011": 5.51, "2012": 3.48} if "2011" in v["eps_normalized"] else {"2012": 3.48})
            v["eps_normalized"].update({y: x for y, x in GAAP_V[v["fy_label"]].items() if y in keys})
            if "2017" in v["eps_normalized"]:
                del v["eps_normalized"]["2017"]
                v["eps_excluded"] = {"2017": "a GAAP year below half its EPS without the TCJA (sensitivity)"}


f = copy.deepcopy(facts0)
gaap_hist(f, {str(y) for y in range(2011, 2021)})
for g in f["eps_guides"]:
    if (g["source"], g["fy"]) in GAAP_G:
        g["eps_guide"] = GAAP_G[(g["source"], g["fy"])]
for p in f["prints"]:
    if NEW(p) and "eps_adj" in p["raw"]:
        r = p["raw"]
        del r["eps_adj"], r["eps_adj_prior"]
        set_eps(p, r["eps_q"], r["eps_q_prior"])
V["GAAP throughout (the 10-Ks' GAAP years, FY2017 excluded; GAAP ranges where given; prints as reported)"] = (f, engine0, B, None)
# 2. the basis rule: in the FY2019 and FY2020 vintages the years the 10-K restates without the South American businesses (2015 on)
#    at GAAP from continuing operations, as the company's adjusted figures keep those businesses (FY2017 excluded as above)
f = copy.deepcopy(facts0)
for v in f["history_vintages"]:
    if v["fy_label"] in ("FY19", "FY20"):
        v["eps_normalized"].update(GAAP_V[v["fy_label"]])
        del v["eps_normalized"]["2017"]
        v["eps_excluded"] = {"2017": "a GAAP year below half its EPS without the TCJA (sensitivity)"}
V["the continuing-operations basis in the FY2019 and FY2020 vintages (2015 on at GAAP, FY2017 excluded)"] = (f, engine0, B, None)
# 3. the 2021 marks read as one-offs: the 2021 adjusted ranges used, the 2021 prints at the releases' adjusted EPS
ADJ21 = {"Q1 2021": (2.95, 2.47), "Q2 2021": (1.63, 1.71), "Q3 2021": (1.70, 1.49)}
ADJ21_G = {"SE83": [7.50, 8.10], "SE84": [7.75, 8.35], "SE85": [7.75, 8.35]}
f = copy.deepcopy(facts0)
f["basis_statements"] = [b for b in f["basis_statements"] if b["fy"] != 2021]
for g in f["eps_guides"]:
    if g["source"] in ADJ21_G and g["fy"] == 2021:
        g["eps_guide"] = ADJ21_G[g["source"]]
        del g["basis"]
for p in f["prints"]:
    if p["quarter"] in ADJ21:
        p["raw"]["eps_adj"], p["raw"]["eps_adj_prior"] = ADJ21[p["quarter"]]
        set_eps(p, *ADJ21[p["quarter"]])
V["the 2021 marks read as one-offs (adjusted 2021 ranges and quarters)"] = (f, engine0, B, None)
# 4. the Q2 2019 range's wildfire fund exclusion read as a recurring cost: no usable 2019 range from the Q2 2019 release to the Q3 2019
#    release, so FY18's $5.57 stands (compared on those dates only)
f = copy.deepcopy(facts0)
f["eps_guides"] = [g for g in f["eps_guides"] if not (g["fy"] == 2019 and g["source"] in ("SE71", "SE73", "SE74"))]
V["the Q2 2019 wildfire fund exclusion read as recurring (FY18's $5.57 to the Q3 2019 range)"] = (f, engine0, B, ("2019-08-02", "2019-10-31"))
# 5. no EPS guide used: the last full year's EPS on every date
f = copy.deepcopy(facts0)
f["eps_guides"] = []
V["no EPS guide used: the last full year's EPS"] = (f, engine0, B, None)
# 6./7. every data signal at its BEAR or XBULL value
for lab, vals in (("BEAR", ("-46.0", "-58.0", "-57.0", "-1060.0", "-79.0")), ("XBULL", ("31.0", "28.0", "30.0", "850.0", "34.0"))):
    e = engine0
    i0, i1 = e.index("SIGNALS = ["), e.index("THEME_SIGNAL_NAME, \"/4\"")
    blk = e[i0:i1]
    for key, val in zip(('_f(LATEST["util_pct"])', '_f(LATEST["urev_pct"])', '_f(LATEST["sales_pct"])', '_f(LATEST["ptm_bp"])',
                         '_f(LATEST["eps_pct"])'), vals):
        assert key in blk
        blk = blk.replace(key, val)
    V[f"every data signal at its {lab} value"] = (facts0, e[:i0] + blk + e[i1:], B, None)
# 8. a five-year P/E window
mod = variant_module('    window = [d for d in days if d > minus_years(as_of, 10) and d >= h["pe_window_start"]]\n',
                     '    window = [d for d in days if d > minus_years(as_of, 5) and d >= h["pe_window_start"]]\n')
V["a five-year P/E window"] = (facts0, engine0, mod, None)
for name, (f, e, m, win) in V.items():
    r = classify_all(f, e, "v", m)
    c, t, mv, span = diff_in(base, r, *(win or (dates[0], dates[-1])))
    print(f"{name}: {c} classes, {t} tiers {mv} {span or ''}", flush=True)
