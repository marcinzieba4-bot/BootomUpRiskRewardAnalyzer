#!/usr/bin/env python3
"""How far each PPG 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ppg/sens_ppg_2010.py <scratch-out> [--jobs 4]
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
dates = weekly_dates("2010-01-01", "2013-12-31", sorted(raw), facts0["prints"])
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


def each_eps(f, fn):
    """Apply fn(year, eps, published, recast) to every annual EPS of the vintages and Q4 prints."""
    for v in f["history_vintages"]:
        for y in list(v["eps_normalized"]):
            v["eps_normalized"][y] = fn(y, v["eps_normalized"][y], v["published"], bool(v.get("recast")))
    for p in f["prints"]:
        a = p.get("fy_actual")
        if a:
            a["eps_normalized"] = fn(str(a["fy"]), a["eps_normalized"], p["published"], False)
            a["restates_eps"] = {y: fn(y, e, p["published"], False) for y, e in a["restates_eps"].items()}


ORGANIC = {"Q1 2010": 7.0, "Q2 2010": 11.0, "Q1 2012": 5.0, "Q2 2012": 2.0, "Q3 2012": 1.0, "Q3 2011": 6.0, "Q1 2013": -2.0, "Q2 2013": 0.0,
           "Q3 2013": 3.0}      # volume and price alone, from each 10-Q's own points (Q1, Q2 2011 have no acquisitions named)
RUNS = '_RUNS             = [_cagr(EPS_NORM[y - 2], EPS_NORM[y], 2) for y in _FY[1:] if y - 2 in EPS_NORM]'
YOY = 'EPS_YOY           = [EPS_NORM[y] / EPS_NORM[y - 1] - 1 for y in _FY[1:] if y - 1 in EPS_NORM]'
assert engine0.count(RUNS) == 1 and engine0.count(YOY) == 1


def variants():
    V = {}
    fresh = lambda: copy.deepcopy(facts0)
    # 1. GAAP throughout from 2003: 2010 $4.63, 2012 $6.06 and $4.69 on the recast basis
    f = fresh()
    each_eps(f, lambda y, e, pub, rc: {"2010": 3.96 if rc else 4.63, "2012": 4.69 if rc else 6.06}.get(y, e))
    V["GAAP EPS in every year from 2003"] = (f, engine0, B)
    # 2. the company's adjusted EPS for 2006-2010 too, asbestos change included in what they remove
    f = fresh()

    def adj(y, e, pub, rc):
        if rc:
            return {"2008": 3.30, "2009": 2.29, "2010": 4.40}.get(y, e)     # the sum of the 8-K of 2013-04-18's adjusted quarters
        return {"2006": 4.80, "2007": 5.34, "2008": 4.59, "2009": 2.94, "2010": 5.18 if pub < "2012" else 5.14}.get(y, e)
    each_eps(f, adj)
    V["the releases' adjusted EPS for 2006-2010"] = (f, engine0, B)
    # 3. 2009 alone at its adjusted $2.94
    f = fresh()
    each_eps(f, lambda y, e, pub, rc: 2.94 if y == "2009" and not rc else e)
    V["2009 at the company's adjusted $2.94"] = (f, engine0, B)
    # 4. 2010 left at GAAP, 2012 at the company's figure
    f = fresh()
    each_eps(f, lambda y, e, pub, rc: 4.63 if y == "2010" and not rc else e)
    V["2010 at GAAP $4.63"] = (f, engine0, B)
    # 5. the recast 8-K unread: the FY2012 10-K's vintage to the end
    f = fresh()
    f["history_vintages"] = [v for v in f["history_vintages"] if not v.get("recast")]
    V["the 8-K of 2013-07-29 unread (FY12 $7.94)"] = (f, engine0, B)
    # 6. the recast from the Q1 2013 release, whose exhibit prints the adjusted continuing quarters (they add to $6.44)
    f = fresh()
    next(v for v in f["history_vintages"] if v.get("recast"))["published"] = "2013-04-18"
    f["sources"]["PP66"]["published"] = "2013-04-18"
    V["the recast history from the Q1 2013 release"] = (f, engine0, B)
    # 7. the 2007-2008 step of the recast vintage (total company to continuing operations) left out of BEAR and XBULL
    f = fresh()
    e = engine0.replace(YOY, YOY.replace("if y - 1 in EPS_NORM", "if y - 1 in EPS_NORM and not (y == 2008 and EPS_NORM[y] == 2.01)")) \
        .replace(RUNS, RUNS.replace("if y - 2 in EPS_NORM", "if y - 2 in EPS_NORM and not (y in (2008, 2009) and EPS_NORM[2008] == 2.01)"))
    V["the recast's 2007-2008 seam left out of the growth rates"] = (f, e, B)
    # 8. the recast years alone: history and window from 2008
    f = fresh()
    for v in f["history_vintages"]:
        if v.get("recast"):
            for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[k] = {y: x for y, x in v[k].items() if y >= "2008"}
            v["pe_window_start"] = "2008-01-01"
    V["the recast vintage from 2008 only (no seam)"] = (f, engine0, B)
    # 9. BASE on net sales growth as reported throughout
    f = fresh()
    f["fx_effects"], f["fx_words"] = [], []
    V["BASE on net sales growth as reported"] = (f, engine0, B)
    # 10. BASE on volume and price alone from each 10-Q
    f = fresh()
    by, src = {p["quarter"]: p for p in f["prints"]}, {x["quarter"]: x for x in f["fx_effects"] + f["fx_words"]}
    keep = [x for x in f["fx_effects"] if x["quarter"] not in ORGANIC]
    f["fx_effects"] = keep + [{"quarter": q, "published": src[q]["published"], "source": src[q]["source"], "note": "organic",
                               "fx_pct": round(by[q]["sales_pct"] - g, 1)} for q, g in ORGANIC.items()]
    V["BASE on volume and price alone from each 10-Q"] = (f, engine0, B)
    # 11. a five-year P/E window
    V["a five-year P/E window"] = (facts0, engine0, [('    window = [d for d in days if d > minus_years(as_of, 10)',
                                                     '    window = [d for d in days if d > minus_years(as_of, 5)')])
    # 12./13. every data signal at its BEAR or XBULL value (the prints' values pass the builder's check first)
    keys = ('_f(LATEST["coat_pct"])', 'float(LATEST["gross_margin_bp"])', 'float(LATEST["sales_pct"])', '_f(LATEST["chem_pct"])',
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
