#!/usr/bin/env python3
"""How far each PPG 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ppg/sens_ppg_2018.py <scratch-out> [--jobs 4]
"""
import contextlib
import copy
import io
import json
import multiprocessing as mp
import os
import runpy
import shutil
import sys
import types
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
OUT = sys.argv[1]
JOBS = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
sys.path.insert(0, os.path.join(REPO, "retro"))
import build_ppg as B  # noqa: E402
import retro_tool as T  # noqa: E402
from build_acn import load_series, weekly_dates  # noqa: E402
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = load_series("PPG"), load_series("^GSPC")
dates = weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()


def variant_module(*edits):
    """A copy of build_ppg with passages of its source replaced (the module on disk is untouched)."""
    src = open(B.__file__, encoding="utf-8").read()
    for old, new in edits:
        assert src.count(old) == 1, (src.count(old), old)
        src = src.replace(old, new)
    m = types.ModuleType("build_ppg_variant")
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
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


def set_eps(f, vint, prints):
    """Replace annual EPS: vint(vintage) -> {year: eps} for each vintage from 2018, prints {quarter: (the year's eps, the year before's)}."""
    for v in f["history_vintages"]:
        if v["published"] >= "2018-01-01":
            v["eps_normalized"].update({y: e for y, e in vint(v).items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        if p["quarter"] in prints:
            a, (e, e0) = p["fy_actual"], prints[p["quarter"]]
            a["eps_normalized"], a["restates_eps"] = e, {str(p["fy"] - 1): e0}


#          selling prices and sales volumes alone, from each release (no acquired sales, no currency)
ORGANIC = {"Q4 2017": 3.5, "Q1 2018": 2.5, "Q2 2018": 5.5, "Q3 2018": 2.0, "Q4 2018": 1.0, "Q1 2020": -7.0, "Q2 2020": -22.0, "Q3 2020": -3.7, "Q4 2020": 0.0,
           "Q1 2021": 9.0, "Q2 2021": 27.5, "Q3 2021": 4.0}
RUNS = '_RUNS             = [_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[1:] if y - 2 in EPS_NORM]'
YOY = 'EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]'
CHEM = '_f(LATEST["chem_pct"])'
assert engine0.count(RUNS) == 1 and engine0.count(YOY) == 1 and engine0.count(CHEM) == 1


def variants():
    V = {}
    fresh = lambda: copy.deepcopy(facts0)
    late = lambda f: [v for v in f["history_vintages"] if v["published"] >= "2018-01-01"]
    G = {y: e for v in late(facts0) for y, e in v["eps_gaap"].items() if y >= "2015"}
    # 1.-3. the EPS basis
    f = fresh()
    set_eps(f, lambda v: {**{y: e for y, e in G.items()}, **{y: e for y, e in v["eps_gaap"].items() if y >= "2015"}},
            {"Q4 2017": (5.46, 2.05), "Q4 2018": (5.40, 5.31), "Q4 2019": (5.22, 5.40), "Q4 2020": (4.44, 5.22)})
    for g in f["guides"]:
        g.pop("eps_guide", None)                    # the 2019 range is on the adjusted basis
    V["GAAP EPS in every year"] = (f, engine0, B)
    f = fresh()
    set_eps(f, lambda v: {"2016": v["eps_gaap"]["2016"]}, {"Q4 2017": (5.87, 2.05)})
    V["2016 alone at GAAP ($2.05, $2.04)"] = (f, engine0, B)
    f = fresh()
    set_eps(f, lambda v: {"2020": 4.44}, {"Q4 2020": (4.44, 6.22)})
    V["2020 alone at GAAP $4.44"] = (f, engine0, B)
    # 4.-5. the early years
    f = fresh()
    set_eps(f, lambda v: {"2013": 3.83, "2014": 4.75}, {})
    V["2013 and 2014 at the company's figures, glass included ($3.83, $4.75)"] = (f, engine0, B)
    f = fresh()
    for v in late(f):                               # published before the split, so halved from it
        v["eps_normalized"].update({y: e for y, e in {"2008": 3.30, "2009": 2.29, "2010": 3.67}.items() if y in v["eps_normalized"]})
    V["2008-2010 without their listed one-offs"] = (f, engine0, B)
    # 6. 2007 and the 2007-2008 seam kept after the FY2017 10-K dropped them
    f = fresh()
    fy16 = next(v for v in f["history_vintages"] if v["fy_label"] == "FY16")
    old = {**fy16}                                  # every year from 2007 on, each as last published
    for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m", "eps_published", "shares_published"):
        for v in late(f):
            old[k] = {**old[k], **v[k]}
            v[k] = {y: x for y, x in old[k].items() if k not in ("eps_published", "shares_published") or x < "2015-06-15"}
    V["2007 and every later year kept in every vintage (the 2007-2008 seam stays)"] = (f, engine0, B)
    # 7.-8. the restatement
    f = fresh()
    f["history_vintages"] = [v for v in f["history_vintages"] if not v.get("amended")]
    f["print_revisions"] = []
    V["the 10-K/A and the Q1 2018 10-Q unread"] = (f, engine0, B)
    f = fresh()
    a = next(v for v in f["history_vintages"] if v.get("amended"))
    for v in late(f):
        if v["published"] == "2018-02-16":
            for k in ("eps_normalized", "revenue_usd_b"):
                v[k] = dict(a[k])
    r = f["print_revisions"].pop()
    next(p for p in f["prints"] if p["quarter"] == "Q1 2018").update(r["fields"])
    V["the restated figures from the start (hindsight, a size check only)"] = (f, engine0, B)
    # 9.-15. the guides
    f = fresh()
    for g in f["guides"]:
        lo_hi, base = ((7, 10), 5.92) if g["fy"] == 2019 else ((4, 9), 6.22)
        if "eps_words" in g and "eps_guide" not in g:
            g.update(eps_guide=[round(base * (1 + x / 100), 3) for x in lo_hi], eps_quote="variant")
    V["the 2019 and 2020 EPS growth targets read as dollar ranges"] = (f, engine0, B)
    f = fresh()
    for g in f["guides"]:
        if "eps_exam" in g:
            g["eps_guide"] = g["eps_exam"]
    V["the 2021 EPS ranges without amortization used"] = (f, engine0, B)
    f = fresh()
    for g in f["guides"]:
        g.pop("eps_guide", None)
    V["the 2019 EPS range unread ($5.92 stands)"] = (f, engine0, B)
    f = fresh()
    for g in f["guides"]:
        g.pop("rev_lc", None)
    V["the 2019 and 2020 sales guides unread"] = (f, engine0, B)
    f = fresh()
    for g in f["guides"]:
        if g["source"] in ("PP112", "PP113"):       # "a low-single-digit percentage" read as 1-3%
            g.update(rev_lc=[1.0, 3.0], rev_quote="variant")
    V["2019's 'low-single-digit' words read as 1-3%"] = (f, engine0, B)
    f = fresh()
    for g in f["guides"]:
        if "range" in g.get("volume", {}):
            g["q_sales"] = {"quarter": g["volume"]["quarter"], "range": g["volume"]["range"], "quote": "variant"}
    V["the next quarter's volume ranges used as its sales guide"] = (f, engine0, B)
    f = fresh()
    for g in f["guides"]:
        g.pop("q_sales", None)
    V["the Q3 2021 net sales guide unread"] = (f, engine0, B)
    f = fresh()
    f["guides"] = [g for g in f["guides"] if g["source"] != "PP127"]
    V["the withdrawal of 2021-09-07 unread"] = (f, engine0, B)
    # 17.-18. BASE's growth
    f = fresh()
    f["fx_effects"], f["fx_words"] = [], []
    V["BASE on net sales growth as reported"] = (f, engine0, B)
    f = fresh()
    by = {p["quarter"]: p for p in facts0["prints"]}
    f["fx_words"] = []
    f["fx_effects"] = [x for x in f["fx_effects"] if x["quarter"] not in ORGANIC] + [
        {"quarter": q, "published": by[q]["published"], "source": by[q]["source"], "note": "variant", "fx_pct": round(by[q]["sales_pct"] - g, 1)}
        for q, g in ORGANIC.items()]
    V["BASE on prices and volumes alone (no acquired sales)"] = (f, engine0, B)
    # 19. a five-year P/E window
    V["a five-year P/E window"] = (facts0, engine0, [('    window = [d for d in days if d > minus_years(as_of, 10)',
                                                     '    window = [d for d in days if d > minus_years(as_of, 5)')])
    # 20.-21. the empty optical slot; 22.-23. every data signal at its BEAR or XBULL value (the prints' values pass the builder's check first)
    V["the empty optical slot at BEAR"] = (facts0, engine0.replace(CHEM, '(-18.0 if LATEST["chem_pct"] is None else float(LATEST["chem_pct"]))'), B)
    V["the empty optical slot at XBULL"] = (facts0, engine0.replace(CHEM, '(18.0 if LATEST["chem_pct"] is None else float(LATEST["chem_pct"]))'), B)
    keys = ('_f(LATEST["coat_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', CHEM,
            'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else float(LATEST["pretax_margin_bp"])')
    for lab, vals in (("BEAR", ("-19.0", "-220.0", "-16.0", "-18.0", "-1620.0")), ("XBULL", ("17.0", "50.0", "9.0", "18.0", "1000.0"))):
        i0, i1 = engine0.index("SIGNALS = ["), engine0.index('(THEME_SIGNAL_NAME, "/4"')
        blk = engine0[i0:i1]
        for key, val in zip(keys, vals):
            assert key in blk, key
            blk = blk.replace(key, val)
        V[f"every data signal at its {lab} value"] = (facts0, engine0[:i0] + blk + engine0[i1:], B)
    return V


def job(name):
    if name == "main":
        return name, classify_all(facts0, engine0, "main")
    f, e, m = variants()[name]
    return name, classify_all(f, e, "v%d" % list(variants()).index(name), variant_module(*m) if isinstance(m, list) else m)


if __name__ == "__main__":
    with mp.Pool(JOBS) as pool:
        res = dict(pool.imap_unordered(job, ["main", *variants()]))
    base = res.pop("main")
    cnt = lambda k: {s: sum(x[k] == s for x in base.values()) for s in sorted({x[k] for x in base.values()})}
    print("main:", cnt(0), cnt(1))
    for name in variants():
        r = res[name]
        ch = [d for d in dates if r[d][0] != base[d][0]]
        mv = {}
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{name}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv} {(ch[0], ch[-1]) if ch else ''}")
