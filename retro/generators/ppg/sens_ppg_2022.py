#!/usr/bin/env python3
"""How far each PPG 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ppg/sens_ppg_2022.py <scratch-out> [--jobs 4]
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
dates = weekly_dates("2022-01-01", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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
    """Replace annual EPS: vint(vintage) -> {year: eps} for each vintage in force from 2022, prints {quarter: (the year's eps, the year before's or None)}."""
    for v in f["history_vintages"]:
        if v["published"] >= "2021-01-01":
            v["eps_normalized"].update({y: e for y, e in vint(v).items() if y in v["eps_normalized"]})
    for p in f["prints"]:
        if p["quarter"] in prints:
            a, (e, e0) = p["fy_actual"], prints[p["quarter"]]
            a["eps_normalized"] = e
            if e0 is not None:
                a.update(restates_eps={str(p["fy"] - 1): e0}, restates_eps_note="variant")


#          selling prices and sales volumes alone, from each release or 10-Q (no acquired or divested sales, no currency); Q4 2024 weighted from the segments
ORGANIC = {"Q4 2021": 4, "Q1 2022": 7, "Q2 2022": 8, "Q3 2022": 9, "Q4 2022": 6, "Q1 2023": 5, "Q2 2023": 4, "Q3 2023": 1, "Q4 2023": 1, "Q1 2024": -2, "Q2 2024": 0,
           "Q3 2024": 0, "Q4 2024": -1.9, "Q1 2025": 1, "Q2 2025": 2, "Q3 2025": 2, "Q4 2025": 3, "Q1 2026": 1, "Q2 2026": 4, "Q3 2026": 5}
#          the currency effect weighted from the segments' points where nothing states the total's
SEGFX = {"Q2 2023": 0.2, "Q4 2023": 2.6, "Q1 2024": 0.6, "Q4 2024": -1.6, "Q2 2025": 0.7, "Q4 2025": 3.7}
RUNS = '_RUNS             = [_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[1:] if y - 2 in EPS_NORM]'
YOY = 'EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]'
CHEM = '_f(LATEST["chem_pct"])'
assert engine0.count(RUNS) == 1 and engine0.count(YOY) == 1 and engine0.count(CHEM) == 1


def variants():
    V = {}
    fresh = lambda: copy.deepcopy(facts0)
    late = lambda f: [v for v in f["history_vintages"] if v["published"] >= "2022-01-01"]
    recast = lambda v: v["published"] >= "2025-01-01"
    # 1.-3. 2021 and later at other readings of the company's adjusted figure (2022 and 2023 on each vintage's own operations)
    adj = lambda v: {"2021": 6.77, "2022": 5.84 if recast(v) else 6.05, "2023": 7.42 if recast(v) else 7.67, "2024": 7.87, "2025": 7.58}
    amo = lambda v: {"2021": 0.55, "2022": 0.46 if recast(v) else 0.53, "2023": 0.48 if recast(v) else 0.51, "2024": 0.42, "2025": 0.41}
    back = lambda v: {y: round(e - amo(v)[y], 2) for y, e in adj(v).items()}
    f = fresh()
    set_eps(f, back, {"Q4 2021": (6.22, None), "Q4 2022": (5.52, None), "Q4 2023": (7.16, None), "Q4 2024": (7.45, 6.94), "Q4 2025": (7.17, None)})
    V["2021 on at the adjusted figure with the amortization put back ($6.22, $5.52, $7.16, $7.45, $7.17)"] = (f, engine0, B)
    PA = {"Q4 2021": (6.77, None), "Q4 2022": (6.05, None), "Q4 2023": (7.67, None), "Q4 2024": (7.87, 7.42), "Q4 2025": (7.58, None)}
    f = fresh()
    set_eps(f, adj, PA)
    V["2021 on at the company's adjusted EPS as printed, without amortization"] = (f, engine0, B)
    f = fresh()
    set_eps(f, adj, PA)
    for g in f["guides"]:
        if "eps_exam" in g and g["published"] >= "2022-01-01":
            g["eps_guide"] = g["eps_exam"]
    V["the same, with its fiscal-year EPS ranges as the current year's EPS"] = (f, engine0, B)
    f = fresh()
    for g in f["guides"]:
        if "eps_exam" in g and g["published"] >= "2022-01-01":
            g["eps_guide"] = g["eps_exam"]
    V["the fiscal-year EPS ranges used beside the GAAP history"] = (f, engine0, B)
    # 4.-7. the older years
    f = fresh()
    set_eps(f, lambda v: {y: e for y, e in v["eps_gaap"].items() if y >= "2015"}, {})
    V["GAAP EPS in every year, 2015-2020 too"] = (f, engine0, B)
    f = fresh()
    set_eps(f, lambda v: {"2016": 2.04}, {})
    V["2016 alone at GAAP $2.04"] = (f, engine0, B)
    f = fresh()
    set_eps(f, lambda v: {"2020": 4.44}, {})
    V["2020 alone at GAAP $4.44"] = (f, engine0, B)
    f = fresh()
    set_eps(f, lambda v: {"2013": 3.83, "2014": 4.75}, {})
    V["2013 and 2014 at the company's figures, glass included ($3.83, $4.75)"] = (f, engine0, B)
    f = fresh()
    set_eps(f, lambda v: {"2022": 5.14 if recast(v) else 5.23}, {"Q4 2022": (5.23, None)})
    V["2022 alone without its $0.90 of impairment charges"] = (f, engine0, B)
    # 8. the U.S. and Canada architectural coatings business left in 2022 and 2023
    f = fresh()
    for v in late(f):
        if recast(v):
            v["eps_normalized"].update({"2022": 4.33, "2023": 5.35})
            v["revenue_usd_b"].update({"2022": 17.652, "2023": 18.246})
    a = next(p for p in f["prints"] if p["quarter"] == "Q4 2024")["fy_actual"]
    for k in ("restates_eps", "restates_eps_note", "restates_revenue", "restates_revenue_note"):
        a.pop(k)
    V["the recast of 2022 and 2023 without the sold business unread"] = (f, engine0, B)
    # 9. organic sales in words read as numbers
    f = fresh()
    for g in f["guides"]:
        r = {"PP146": [1.0, 3.0], "PP147": [0.0, 3.0], "PP149": [0.0, 0.0], "PP151": [1.0, 3.0], "PP157": [0.0, 3.0]}.get(g["source"])
        if r:
            g.update(rev_lc=r, rev_quote="variant")
    V["the year's organic sales words read as ranges (a low single digit as 1-3%)"] = (f, engine0, B)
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
    V["BASE on prices and volumes alone (no acquired or divested sales)"] = (f, engine0, B)
    f = fresh()
    f["fx_effects"] += [{"quarter": q, "published": by[q]["published"], "source": by[q]["source"], "note": "variant", "fx_pct": x} for q, x in SEGFX.items()]
    V["the currency effect weighted from the segments where no total is stated (six quarters)"] = (f, engine0, B)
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
