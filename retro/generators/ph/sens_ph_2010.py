#!/usr/bin/env python3
"""How far each PH 2010-2013 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ph/sens_ph_2010.py SCRATCH [--jobs 4]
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
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(raw), facts0["prints"])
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


def facts(fn):
    f = copy.deepcopy(facts0)
    fn(f)
    return f


def eps08_gaap(f):
    for v in f["history_vintages"]:
        if "2008" in v["eps_normalized"]:
            v["eps_normalized"]["2008"] = 5.53
    for p in f["prints"]:
        if p.get("fy_actual", {}).get("fy") == 2008:
            p["fy_actual"]["eps_normalized"] = 5.53


def no_2002(f):
    for v in f["history_vintages"]:
        for k in ("eps_normalized",):
            v[k].pop("2002", None)
        v["eps_excluded"] = {"2002": "test"}


TOT = '    gt = next((g for g in reversed(guides) if "total_sales_guide" in g), None)\n'
SEG_TOTAL = ('    if ge and not gt:\n'
             '        fwd = [round(sum(ge["seg_base_m"][k] * ge["seg_sales_guide"][k][j] for k in ge["seg_base_m"]) / sum(ge["seg_base_m"].values()), 1) for j in (0, 1)]\n')
SEG_MARGIN = ('        _w = {k: ge["seg_base_m"][k] * (1 + sum(ge["seg_sales_guide"][k]) / 200) for k in ge["seg_base_m"]}\n'
              '        margin_guided, fy_margin_base = True, round(sum(_w[k] * sum(ge["seg_margin_guide"][k]) / 2 for k in _w) / sum(_w.values()), 3)\n')
STEP = '        margin_guided, fy_margin_base = True, round(sum(gt["total_margin_guide"]) / 2, 3)\n'
YTD4 = '        eps_now = round(sum(ge["eps_guide"]) / 2, 4)\n'
WIN = 'd > minus_years(as_of, 10) and'


def fy14(q4, q1):
    """The FY2014 EPS ranges of the Q4 FY13 and Q1 FY14 releases (None: as in the fact sheet)."""
    def fn(f):
        for g in f["guides"]:
            if g["fy"] == 2014:
                g["eps_guide"] = (q4 if g["source"] == "PN40" else q1) or g["eps_guide"]
    return fn


def friday(f):
    """The two releases accepted during the session on a Friday count from the Monday after."""
    for k in ("prints", "guides"):
        for x in f[k]:
            x["published"] = {"2012-10-19": "2012-10-22", "2013-01-18": "2013-01-22"}.get(x["published"], x["published"])
    for x in f["sources"].values():
        x["published"] = {"2012-10-19": "2012-10-22", "2013-01-18": "2013-01-22"}.get(x["published"], x["published"])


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
    "FY2008 at GAAP ($5.53)": (facts(eps08_gaap), engine0, ()),
    "FY2002 as a gap (its days out of the window)": (facts(no_2002), engine0, ()),
    "no EPS guide used: the last full year's EPS": (facts0, engine0, ((YTD4, "        eps_now = eps_hist[last_fy]\n"),)),
    "BASE on the segment sales guides, summed on last year's sales": (facts0, engine0, ((TOT, TOT + SEG_TOTAL),)),
    "the segment guides summed for sales and for a guided margin step": (facts0, engine0, ((TOT, TOT + SEG_TOTAL + SEG_MARGIN),)),
    "the company's stated totals not used (the latest quarter's growth, no margin step)": (facts0, engine0, ((TOT, "    gt = None\n"),)),
    "the stated sales total without the guided margin step": (facts0, engine0, ((STEP, ""),)),
    "FY2014 without the joint-venture gain from the first guide on ($5.85-6.65)": (facts(fy14([5.85, 6.65], None)), engine0, ()),
    "FY2014 with the joint-venture gain throughout ($7.78-8.38)": (facts(fy14(None, [7.78, 8.38])), engine0, ()),
    "FY2014 without the gain and the restructuring throughout": (facts(fy14([6.17, 6.97], [6.57, 7.17])), engine0, ()),
    "the two in-session Friday releases from the Monday after": (facts(friday), engine0, ()),
    "a five-year P/E window": (facts0, engine0, ((WIN, "d > minus_years(as_of, 5) and"),)),
    "no net buyback in BASE": (facts0, engine0.replace('FWD_MID + MARGIN_CONTRIB + BUYBACK', 'FWD_MID + MARGIN_CONTRIB'), ()),
    "every data signal at its BEAR value": (facts0, signals({"na_pct": "-21.0", "intl_pct": "-14.0", "sales_pct": "-5.0", "segm_bp": "-860.0", "ptm_bp": "-1120.0"}), ()),
    "every data signal at its XBULL value": (facts0, signals({"na_pct": "18.0", "intl_pct": "34.0", "sales_pct": "17.0", "segm_bp": "260.0", "ptm_bp": "230.0"}), ()),
    "total orders growth in place of net sales growth as the third signal": (facts0, signals({"sales_pct": 'float(LATEST["orders_pct"])'}), ()),
}


def run(name):
    f, e, edits = V[name]
    m = module(*edits) if edits else B
    out = os.path.join(OUT, "sens_" + str(list(V).index(name)))
    shutil.rmtree(out, ignore_errors=True)
    res = {}
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            m.build(d, f, raw, spx, e, out)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return name, res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with Pool(JOBS) as pool:
        R = dict(pool.map(run, list(V), chunksize=1))
    b = R["main"]
    print("main:", dict(Counter(x[0] for x in b.values())), dict(Counter(x[1] for x in b.values())))
    for n, r in R.items():
        if n != "main":
            ch = [d for d in dates if r[d][0] != b[d][0]]
            print(f"{n}: {len(ch)} classes, {sum(r[d][1] != b[d][1] for d in dates)} tiers "
                  f"{dict(Counter(b[d][0] + '->' + r[d][0] for d in ch))} {(ch[0], ch[-1]) if ch else ''}")
