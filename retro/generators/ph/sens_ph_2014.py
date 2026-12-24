#!/usr/bin/env python3
"""How far each PH 2014-2017 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ph/sens_ph_2014.py SCRATCH [--jobs 4]
"""
import contextlib
import copy
import io
import json
import os
import runpy
import shutil
import sys
import types
from collections import Counter
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import build_ph as B  # noqa: E402
import retro_tool as T  # noqa: E402

OUT = sys.argv[1]
JOBS = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2014-01-01", "2017-12-31", sorted(raw), facts0["prints"])
assert len(dates) == 209
tax = T.load_taxonomy()
SRC = open(B.__file__, encoding="utf-8").read()


def module(*edits):
    """A copy of build_ph with lines of its source replaced (the module on disk is untouched)."""
    src = SRC
    for old, new in edits:
        assert src.count(old) == 1, (src.count(old), old)
        src = src.replace(old, new)
    m = types.ModuleType("build_ph_variant")
    m.__file__ = B.__file__
    exec(compile(src, B.__file__, "exec"), m.__dict__)
    return m


def facts(*fns):
    f = copy.deepcopy(facts0)
    for fn in fns:
        fn(f)
    return f


def gaap_history(years):
    """The named fiscal years at reported EPS, in the vintages and in the Q4 releases."""
    def fn(f):
        for v in f["history_vintages"]:
            for y in years:
                if str(y) in v["eps_normalized"]:
                    v["eps_normalized"][str(y)] = v["eps_detail"][str(y)]["gaap"]
        for p in f["prints"]:
            a = p.get("fy_actual", {})
            if a.get("fy") in years:
                a["eps_normalized"] = a["gaap_eps"]
            if 2013 in years:
                a.pop("eps_restated", None)
    return fn


def gaap_guides(f):
    """From FY2015 the EPS range as reported, where the release prints both."""
    for g in f["guides"]:
        if g["fy"] >= 2015:
            g["eps_guide"] = g["eps_guide_published"]


def reported_base(f):
    """The guided margin step measured from the last year's margin as reported."""
    rep = {}
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if "op_margin_reported" in a:
            rep[a["fy_label"]] = a["op_margin"] = a["op_margin_reported"]
    for v in f["history_vintages"]:
        v["prev_fy_op_margin"] = rep.get(v["fy_label"], v["prev_fy_op_margin"])


def adjusted_segment_margin(f):
    """The fourth signal on the company's adjusted segment margins, where the slides print both quarters."""
    for p in f["prints"]:
        r = p["raw"]
        if "sp_adj_m" in r:
            p["segm_bp"] = round((r["sp_adj_m"] / r["rev_m"] - r["sp_adj_prior_m"] / r["rev_prior_m"]) * 10000, 1)


def before_clarcor(f):
    """No sales guide with Clarcor in it: the last range without it (Q2 FY17) stands for fiscal 2017 and 2018."""
    for g in f["guides"]:
        if g["source"] in ("PN59", "PN60", "PN62"):
            g["total_sales_guide"] = [-2.3, 1.3]


STEP = '        margin_guided, fy_margin_base = True, round(sum(gt["total_margin_guide"]) / 2, 3)\n'
TOT = '    gt = next((g for g in reversed(guides) if "total_sales_guide" in g), None)\n'
YTD4 = '        eps_now = round(sum(ge["eps_guide"]) / 2, 4)\n'
WIN = 'd > minus_years(as_of, 10) and'
CHK = '        check_print(p)\n'
GUIDED = 'round((FY_MARGIN_BASE - PREV_FY_MARGIN) * 100, 1) if MARGIN_GUIDED else '


def signals(vals):
    e = engine0
    if "ptm_bp" in vals:
        assert e.count(GUIDED) == 1
        e = e.replace(GUIDED, "")
    for k, val in vals.items():
        old = f'_f(LATEST["{k}"])'
        assert e.count(old) == 1, k
        e = e.replace(old, val)
    return e


V = {
    "main": (facts0, engine0, ()),
    "EPS as reported: FY2013-FY2017 history and the guides from FY2015": (facts(gaap_history({2013, 2014, 2015, 2016, 2017}), gaap_guides), engine0, ()),
    "the history as reported, the guides adjusted": (facts(gaap_history({2013, 2014, 2015, 2016, 2017})), engine0, ()),
    "FY2013 at GAAP ($6.26) throughout": (facts(gaap_history({2013})), engine0, ()),
    "FY2008 at GAAP ($5.53)": (facts(gaap_history({2008})), engine0, ()),
    "no EPS guide used: the last full year's EPS": (facts0, engine0, ((YTD4, "        eps_now = eps_hist[last_fy]\n"),)),
    "the guided margin step from the margin as reported": (facts(reported_base), engine0, ()),
    "the stated sales total without the guided margin step": (facts0, engine0, ((STEP, ""),)),
    "the company's stated totals not used (the latest quarter's growth, no margin step)": (facts0, engine0, ((TOT, "    gt = None\n"),)),
    "the sales guides without Clarcor (Q2 FY17's range from 2017-04-27)": (facts(before_clarcor), engine0, ()),
    "the segment margin signal on the company's adjusted margins": (facts(adjusted_segment_margin), engine0, ((CHK, "        pass\n"),)),
    "a five-year P/E window": (facts0, engine0, ((WIN, "d > minus_years(as_of, 5) and"),)),
    "no net buyback in BASE": (facts0, engine0.replace('FWD_MID + MARGIN_CONTRIB + BUYBACK', 'FWD_MID + MARGIN_CONTRIB'), ()),
    "every data signal at its BEAR value": (facts0, signals({"na_pct": "-21.0", "intl_pct": "-14.0", "sales_pct": "-5.0", "segm_bp": "-860.0", "ptm_bp": "-1120.0"}), ()),
    "every data signal at its XBULL value": (facts0, signals({"na_pct": "18.0", "intl_pct": "34.0", "sales_pct": "17.0", "segm_bp": "260.0", "ptm_bp": "230.0"}), ()),
    "total orders growth in place of net sales growth as the third signal": (facts0, signals({"sales_pct": 'float(LATEST["orders_pct"])'}), ()),
}


def run(job):
    name, part = job
    f, e, edits = V[name]
    m = module(*edits) if edits else B
    out = os.path.join(OUT, f"sens_{list(V).index(name)}_{part}")
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates[part::4]:
        with contextlib.redirect_stdout(io.StringIO()):
            m.build(d, f, raw, spx, e, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"], round(g["RESULT"].get("gap", 0) or 0, 2) if isinstance(g["RESULT"].get("gap", 0), (int, float)) else None)
    shutil.rmtree(out, ignore_errors=True)
    return name, res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    R = {n: {} for n in V}
    with Pool(JOBS) as pool:
        for n, r in pool.imap_unordered(run, [(n, k) for n in V for k in range(4)], chunksize=1):
            R[n].update(r)
    b = R["main"]
    print("main:", dict(Counter(x[0] for x in b.values())), dict(Counter(x[1] for x in b.values())))
    for n, r in R.items():
        if n != "main":
            ch = [d for d in dates if r[d][0] != b[d][0]]
            print(f"{n}: {len(ch)} classes, {sum(r[d][1] != b[d][1] for d in dates)} tiers "
                  f"{dict(Counter(b[d][0] + '->' + r[d][0] for d in ch))} {(ch[0], ch[-1]) if ch else ''}")
