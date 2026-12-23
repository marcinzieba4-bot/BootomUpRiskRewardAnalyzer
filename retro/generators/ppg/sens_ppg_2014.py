#!/usr/bin/env python3
"""How far each PPG 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ppg/sens_ppg_2014.py <scratch-out> [--jobs 4]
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
dates = weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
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
    """Replace annual EPS: vint {fy_label: {year: eps}}, prints {quarter: (the year's eps, the year before's)}, each on its own filing's basis."""
    for v in f["history_vintages"]:
        if v["published"] >= "2014-01-01":
            v["eps_normalized"].update(vint.get(v["fy_label"], {}))
    for p in f["prints"]:
        if p["quarter"] in prints:
            a, (e, e0) = p["fy_actual"], prints[p["quarter"]]
            a["eps_normalized"], a["restates_eps"] = e, {str(p["fy"] - 1): e0}


ORGANIC = {"Q1 2014": 6.0, "Q2 2014": 4.0, "Q3 2014": 4.0, "Q4 2014": 4.0, "Q1 2015": 1.0, "Q2 2015": 1.0, "Q3 2015": -1.0, "Q4 2015": 2.0,
           "Q1 2016": 1.0, "Q2 2016": 0.0, "Q3 2016": 1.6, "Q4 2016": 2.0, "Q1 2017": 2.0, "Q2 2017": 0.0, "Q3 2017": 1.0}
#          volume (and price where a point is given) alone, from each release or 10-Q
DOLLARS = {"Q4 2014": -130, "Q1 2015": -260, "Q2 2015": -320, "Q3 2015": -310, "Q4 2015": -250, "Q1 2016": -140, "Q2 2016": -95, "Q3 2016": -65,
           "Q4 2016": -100, "Q1 2017": -65, "Q2 2017": -65, "Q3 2017": 65}
RUNS = '_RUNS             = [_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[1:] if y - 2 in EPS_NORM]'
YOY = 'EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]'
CHEM = '_f(LATEST["chem_pct"])'
assert engine0.count(RUNS) == 1 and engine0.count(YOY) == 1 and engine0.count(CHEM) == 1


def add_restated_eps(f, published, source, eps):
    f["history_restatements"].append({"published": published, "source": source, "eps_normalized": eps, "revenue_usd_b": {}, "diluted_shares_m": {},
                                      "note": "variant"})


def variants():
    V = {}
    fresh = lambda: copy.deepcopy(facts0)
    # 1. GAAP in every year from 2012
    f = fresh()
    set_eps(f, {v["fy_label"]: {y: e for y, e in v["eps_gaap"].items() if y >= "2012"} for v in facts0["history_vintages"] if v["published"] >= "2014"},
            {"Q4 2013": (7.13, 4.69), "Q4 2014": (8.10, 6.55), "Q4 2015": (5.14, 4.05), "Q4 2016": (2.11, 4.89)})
    next(v for v in f["history_vintages"] if v["fy_label"] == "FY15")["eps_normalized"]["2012"] = 4.27       # the FY2014 10-K's, before the split
    next(v for v in f["history_vintages"] if v.get("recast"))["eps_normalized"]["2012"] = 4.69
    V["GAAP EPS in every year"] = (f, engine0, B)
    # 2. 2016 alone at GAAP
    f = fresh()
    set_eps(f, {"FY16": {"2016": 2.11}}, {"Q4 2016": (2.11, 5.43)})
    V["2016 alone at GAAP $2.11"] = (f, engine0, B)
    # 3. 2012 and 2013 in the FY2016 vintage at the company's figures, flat glass included, instead of GAAP
    f = fresh()
    set_eps(f, {"FY16": {"2012": 2.925, "2013": 3.83}}, {})
    V["2012 and 2013 at the company's figures in the FY2016 vintage"] = (f, engine0, B)
    # 4. 2008-2010 without their listed one-offs (the 8-K of 2013-04-18's quarters, 2010's tax charge)
    f = fresh()
    set_eps(f, {k: {y: e for y, e in {"2008": 3.30, "2009": 2.29, "2010": 4.40 if k == "FY13" else 3.67}.items()} for k in ("FY13", "FY14", "FY15", "FY16")}, {})
    next(v for v in f["history_vintages"] if v.get("recast"))["eps_normalized"].update({"2008": 3.30, "2009": 2.29, "2010": 4.40})
    V["2008-2010 without their listed one-offs"] = (f, engine0, B)
    # 5. a full year added up from the adjusted quarters of each recast, from its date
    f = fresh()
    add_restated_eps(f, "2014-04-17", "PP71", {"2013": 7.67})
    add_restated_eps(f, "2016-09-16", "PP88", {"2015": 5.43})
    add_restated_eps(f, "2017-07-20", "PP94", {"2016": 5.64})
    f["history_restatements"].sort(key=lambda r: r["published"])
    V["the last year's EPS restated at each disposal, summed from quarters"] = (f, engine0, [('x["published"] < sp["effective"] <= as_of and x["published"] > "2015-01-01"', "False")])
    # 6. the recast full-year sales of 2014-04-17 and 2016-09-16 unread
    f = fresh()
    f["history_restatements"] = [r for r in f["history_restatements"] if r["published"] < "2014"]
    V["2013's and 2015's recast sales unread"] = (f, engine0, B)
    # 7. the 2007-2008 seam left out of the growth rates; 8. the years from 2008 only
    f = fresh()
    e = engine0.replace(YOY, YOY.replace("if y - 1 in EPS_NORM", "if y - 1 in EPS_NORM and y != 2008")) \
        .replace(RUNS, RUNS.replace("if y - 2 in EPS_NORM", "if y - 2 in EPS_NORM and y not in (2008, 2009)"))
    V["the 2007-2008 seam left out of the growth rates"] = (f, e, B)
    f = fresh()
    for v in f["history_vintages"]:
        if v["published"] >= "2013-07-01":
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if y >= "2008"}
            v["pe_window_start"] = "2008-01-01"
    V["history and window from 2008 only (no 2007-2008 seam)"] = (f, engine0, B)
    # 9.-11. BASE's growth: as reported, volume and price alone, the currency effect in dollars
    f = fresh()
    f["fx_effects"], f["fx_words"] = [], []
    V["BASE on net sales growth as reported"] = (f, engine0, B)
    by = {p["quarter"]: p for p in facts0["prints"]}
    src = {x["quarter"]: x for x in facts0["fx_effects"] + facts0["fx_words"]}
    for lab, eff in (("BASE on volume and price alone", {q: round(by[q]["sales_pct"] - g, 1) for q, g in ORGANIC.items()}),
                     ("the currency effect from its dollar figure", {q: round(d / by[q]["raw"]["rev_prior_m"] * 100, 1) for q, d in DOLLARS.items()})):
        f = fresh()
        f["fx_effects"] = [x for x in f["fx_effects"] if x["quarter"] not in eff] + [
            {"quarter": q, "published": src[q]["published"], "source": src[q]["source"], "note": "variant", "fx_pct": e} for q, e in eff.items()]
        V[lab] = (f, engine0, B)
    # 12. a five-year P/E window
    V["a five-year P/E window"] = (facts0, engine0, [('    window = [d for d in days if d > minus_years(as_of, 10)',
                                                     '    window = [d for d in days if d > minus_years(as_of, 5)')])
    # 13. the empty optical slot at its worst and best, or on the Glass segment's sales while it reports them
    V["the empty optical slot at BEAR"] = (facts0, engine0.replace(CHEM, '(-18.0 if LATEST["chem_pct"] is None else float(LATEST["chem_pct"]))'), B)
    V["the empty optical slot at XBULL"] = (facts0, engine0.replace(CHEM, '(18.0 if LATEST["chem_pct"] is None else float(LATEST["chem_pct"]))'), B)
    gl = {p["quarter"]: round((p["raw"]["glass_m"] / p["raw"]["glass_prior_m"] - 1) * 100, 1) for p in facts0["prints"] if p.get("no_optical") and not p.get("no_glass")}
    V["the empty optical slot on Glass sales"] = (facts0, engine0.replace(CHEM, f'({gl!r}.get(LATEST["quarter"], LATEST["chem_pct"]))'), B)
    # 14. the pension settlement charge of Q3 2016 left out of the pre-tax margin, then and as the year-ago quarter
    f = fresh()
    for p in f["prints"]:
        k = {"Q3 2016": "pretax_m", "Q3 2017": "pretax_prior_m"}.get(p["quarter"])
        if k:
            r = p["raw"]
            r[k] += 968.0
            m, m0 = r["pretax_m"] / r["rev_m"] * 100, r["pretax_prior_m"] / r["rev_prior_m"] * 100
            p.update(pretax_margin=round(m, 2), pretax_margin_bp=round((m - m0) * 100, 1))
    V["the $968M pension settlement left out of the pre-tax margin"] = (f, engine0, B)
    # 15./16. every data signal at its BEAR or XBULL value (the prints' values pass the builder's check first)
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
