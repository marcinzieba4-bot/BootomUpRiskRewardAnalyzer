#!/usr/bin/env python3
"""How far each PH 2018-2021 judgement call moves the classes: rebuild the 209 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ph/sens_ph_2018.py SCRATCH [--jobs 4]
"""
import contextlib
import copy
import functools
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

T.chart = functools.lru_cache(None)(T.chart)      # the same price file for every build of this process

OUT = sys.argv[1]
JOBS = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
facts0 = json.load(open(B.FACTS, encoding="utf-8"))
engine0 = open(B.ENGINE, encoding="utf-8").read()
raw, spx = B.load_series(B.SYMBOL), B.load_series("^GSPC")
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(raw), facts0["prints"])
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


YEARS = {2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020}


def gaap_history(years, first="2018-01-01"):
    """The named fiscal years at reported EPS, in the vintages and Q4 releases published from 'first' on (the year's own print's figure)."""
    def fn(f):
        for v in f["history_vintages"]:
            for y in years:
                if str(y) in v["eps_normalized"] and v["published"] >= first:
                    v["eps_normalized"][str(y)] = v["eps_detail"][str(y)]["gaap"]
        for p in f["prints"]:
            a = p.get("fy_actual", {})
            if a.get("fy") in years and p["published"] >= first:
                a["eps_normalized"] = a["gaap_eps"]
                if a["fy"] == 2020:                # with the Q4 FY20 print the older years of the vintage in force change too
                    a["eps_restated"] = {k: d["gaap"] for k, d in next(v for v in f["history_vintages"] if v["fy_label"] == "FY19")["eps_detail"].items() if k != "2010"}
    return fn


def early_vintage_gaap(f):
    """The vintage in force on 2018-01-05 (the FY2017 10-K) at reported EPS too."""
    v = next(v for v in f["history_vintages"] if v["fy_label"] == "FY17")
    for k, d in v["eps_detail"].items():
        if int(k) >= 2013:
            v["eps_normalized"][k] = d["gaap"]


def gaap_guides(f):
    """The EPS range as reported, where the adjusted one is used."""
    for g in f["guides"]:
        if g["fy"] >= 2018 and "eps_guide_published" in g:
            g["eps_guide"] = g["eps_guide_published"]


def new_basis_guides(f):
    """From fiscal 2021 the company's adjusted EPS range, without the amortization."""
    for g in f["guides"]:
        if "eps_guide_company" in g:
            g["eps_guide"] = g["eps_guide_company"]


def new_basis_margins(f):
    """From fiscal 2021 the adjusted margin ranges, from the year's margin on the same basis (Q4 FY20 slides 18.9%; Q4 FY21 release 21.1%)."""
    for g in f["guides"]:
        if "total_margin_company" in g:
            g["total_margin_guide"] = g["total_margin_company"]
    set_margin(f, {"FY20": 18.9, "FY21": 21.1})


def set_margin(f, m):
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy_label") in m:
            a["op_margin"] = m[a["fy_label"]]
    for v in f["history_vintages"]:
        v["prev_fy_op_margin"] = m.get(v["fy_label"], v["prev_fy_op_margin"])


def new_basis_history(f):
    """Fiscal 2019-2021 as the company restates them without the amortization, each from the filing that prints it: $13.01 and $12.47 (Q4 FY20 slides), $15.04."""
    new = {"2019": 13.01, "2020": 12.47, "2021": 15.04}
    for v in f["history_vintages"]:
        if v["published"] >= "2020-08-06":
            v["eps_normalized"].update({k: x for k, x in new.items() if k in v["eps_normalized"]})
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy") in (2020, 2021):
            a["eps_normalized"] = new[str(a["fy"])]
            if a["fy"] == 2020:
                a["eps_restated"] = {"2019": 13.01}


def reported_base(f):
    """The guided margin step on the ranges and years as reported, throughout."""
    for g in f["guides"]:
        if "total_margin_reported" in g:
            g["total_margin_guide"] = g["total_margin_reported"]
    set_margin(f, {"FY17": 14.88, "FY18": 15.66, "FY19": 16.98})


def no_withdrawal(f):
    """The FY2020 withdrawal ignored: the Q2 FY20 ranges stand."""
    f["guides"] = [g for g in f["guides"] if not g.get("withdrawn")]


def organic_2020(f):
    """The FY2020 ranges with LORD and Exotic Metals not used: the last without them (Q4 FY19) stands to the withdrawal, sales and margin only."""
    g0 = next(g for g in f["guides"] if g["source"] == "PN70")
    for g in f["guides"]:
        if g["source"] in ("PN72", "PN73"):
            g["total_sales_guide"], g["total_margin_guide"] = g0["total_sales_guide"], g0["total_margin_guide"]


def exclude_2018_tax(f):
    """FY2018 at GAAP ($7.83, with the tax reform's $1.72)."""
    gaap_history({2018})(f)


def adjusted_segment_margin(f):
    """The fourth signal on the company's adjusted segment margins, where the slides print both quarters on the old basis."""
    for p in f["prints"]:
        r = p["raw"]
        if "sp_adj_m" in r:
            p["segm_bp"] = round((r["sp_adj_m"] / r["rev_m"] - r["sp_adj_prior_m"] / r["rev_prior_m"]) * 10000, 1)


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
    "FY2021 on at the company's adjusted ranges, the history and margins as built": (facts(new_basis_guides), engine0, ()),
    "FY2021 on at the company's new adjusted basis throughout: ranges, margins, FY2019-FY2021": (facts(new_basis_guides, new_basis_margins, new_basis_history), engine0, ()),
    "only the margin step on the new adjusted basis from FY2021": (facts(new_basis_margins), engine0, ()),
    "every year of the history GAAP from the Q4 FY20 release on": (facts(gaap_history(YEARS, "2020-08-06")), engine0, ()),
    "EPS as reported throughout, history and guides": (facts(gaap_history(YEARS), early_vintage_gaap, gaap_guides), engine0, ()),
    "FY2018 at GAAP ($7.83, with the tax reform)": (facts(exclude_2018_tax), engine0, ()),
    "the withdrawal of 2020-04-30 ignored (the Q2 FY20 ranges stand)": (facts(no_withdrawal), engine0, ()),
    "the FY2020 sales and margin ranges with LORD and Exotic Metals not used": (facts(organic_2020), engine0, ()),
    "no EPS guide used: the last full year's EPS": (facts0, engine0, ((YTD4, "        eps_now = eps_hist[last_fy]\n"),)),
    "the guided margin step as reported throughout": (facts(reported_base), engine0, ()),
    "the stated sales total without the guided margin step": (facts0, engine0, ((STEP, ""),)),
    "the company's stated totals not used (the latest quarter's growth, no margin step)": (facts0, engine0, ((TOT, "    gt = None\n"),)),
    "the segment margin signal on the company's adjusted margins (to Q4 FY20)": (facts(adjusted_segment_margin), engine0, ((CHK, "        pass\n"),)),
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
