#!/usr/bin/env python3
"""How far each PH 2022-2026 judgement call moves the classes: rebuild the 259 dates with one encoding changed (into a scratch folder) and
classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/ph/sens_ph_2022.py SCRATCH [--jobs 4]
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
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(raw), facts0["prints"])
assert len(dates) == 259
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



CO_EPS = {2019: 13.01, 2020: 12.47, 2021: 15.04, 2022: 18.72, 2023: 21.55, 2024: 25.44, 2025: 27.33, 2026: 32.31}     # the company's figures without the amortization (from FY2019 as printed)
CO_MARGIN = {"FY21": 21.1, "FY22": 22.3, "FY23": 22.9, "FY24": 24.9, "FY25": 26.1, "FY26": 27.3}                        # adjusted segment margins, from the Q4 releases
ORGANIC = {"PN83": [10, 12], "PN84": [11, 11], "PN86": [2, 5], "PN88": [4.5, 7.5], "PN89": [6, 8], "PN90": [10, 10], "PN91": [1.5, 1.5], "PN93": [1.5, 1.5], "PN94": [1.5, 1.5],
           "PN95": [1.5, 1.5], "PN96": [2, 5], "PN98": [1.5, 4.5], "PN99": [2, 2], "PN100": [1, 1], "PN101": [3, 3], "PN103": [4, 4], "PN104": [5, 5], "PN105": [5.5, 5.5],
           "PN107": [5.5, 8.5], "PN109": [7.5, 10.5]}      # the organic growth of each guide of the range, as its release or slides state it


def company_guides(f):
    """The company's adjusted EPS ranges, without the amortization; the history and margins as built."""
    for g in f["guides"]:
        if "eps_guide_company" in g:
            g["eps_guide"] = g["eps_guide_company"]


def company_basis(f):
    """The company's adjusted basis on both sides: ranges, margins, and FY2019-FY2026 as the company prints them."""
    company_guides(f)
    for g in f["guides"]:
        if "total_margin_company" in g:
            g["total_margin_guide"] = g["total_margin_company"]
    for v in f["history_vintages"]:
        if v["published"] >= "2021-08-01":
            v["eps_normalized"].update({str(y): x for y, x in CO_EPS.items() if str(y) in v["eps_normalized"]})
            v["prev_fy_op_margin"] = CO_MARGIN[v["fy_label"]]
    for p in f["prints"]:
        a = p.get("fy_actual", {})
        if a.get("fy", 0) >= 2021:
            a["eps_normalized"], a["op_margin"] = CO_EPS[a["fy"]], CO_MARGIN[a["fy_label"]]


def year_2022(x):
    """FY2022's EPS at x."""
    def fn(f):
        for v in f["history_vintages"]:
            if "2022" in v["eps_normalized"]:
                v["eps_normalized"]["2022"] = x
        next(p for p in f["prints"] if p["quarter"] == "Q4 FY22")["fy_actual"]["eps_normalized"] = x
    return fn


def organic(f):
    """The guides' organic sales growth in place of the reported total, which holds bought and sold businesses and currency."""
    for g in f["guides"]:
        if g["source"] in ORGANIC:
            g["total_sales_guide"] = ORGANIC[g["source"]]


def meggitt_deck(f):
    """The presentation of 2022-09-28: its preliminary Meggitt forecast (-$1.83 a share, midpoint) added to the August range, which it does not restate."""
    g = copy.deepcopy(next(g for g in f["guides"] if g["source"] == "PN86"))
    g.update(published="2022-09-28", eps_guide=[round(x - 1.83, 2) for x in g["eps_guide"]])
    f["guides"].insert([x["source"] for x in f["guides"]].index("PN86") + 1, g)


def table_dividends(f):
    """Each dividend only from the first release whose table prints it."""
    for d in f["dividends"]:
        d["published"] = {"PN85": "2022-08-04", "PN90": "2023-08-03", "PN95": "2024-08-08", "PN100": "2025-08-07", "PN106": "2026-08-06"}.get(d["source"], d["published"])


STEP = '        margin_guided, fy_margin_base = True, round(sum(gt["total_margin_guide"]) / 2, 3)\n'
TOT = '    gt = next((g for g in reversed(guides) if "total_sales_guide" in g), None)\n'
YTD4 = '        eps_now = round(sum(ge["eps_guide"]) / 2, 4)\n'
WIN = 'd > minus_years(as_of, 10) and'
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


G22 = (('eps_hist = {int(k): v for k, v in h["eps_normalized"].items()}', 'eps_hist = {int(k): v for k, v in h["eps_normalized"].items() if k != "2022"}'),
       ('excluded = {int(k): v for k, v in h.get("eps_excluded", {}).items()}', 'excluded = {2022: 0} if "2022" in h["eps_normalized"] else {}'))
V = {
    "main": (facts0, engine0, ()),
    "FY2022 as a gap, its days out of the window": (facts0, engine0, G22),
    "FY2022 without its listed one-offs, derived at a 23% tax rate ($16.89, no company figure)": (facts(year_2022(16.89)), engine0, ()),
    "the company's adjusted EPS ranges, the history and margins as built": (facts(company_guides), engine0, ()),
    "the company's adjusted basis throughout: ranges, margins, FY2019-FY2026": (facts(company_basis), engine0, ()),
    "no EPS guide used: the last full year's EPS": (facts0, engine0, ((YTD4, "        eps_now = eps_hist[last_fy]\n"),)),
    "the guides' organic sales growth in place of the total": (facts(organic), engine0, ()),
    "the stated sales total without the guided margin step": (facts0, engine0, ((STEP, ""),)),
    "the company's stated totals not used (the latest quarter's growth, no margin step)": (facts0, engine0, ((TOT, "    gt = None\n"),)),
    "the Meggitt presentation of 2022-09-28 added to the August EPS range": (facts(meggitt_deck), engine0, ()),
    "a five-year P/E window": (facts0, engine0, ((WIN, "d > minus_years(as_of, 5) and"),)),
    "no net buyback in BASE": (facts0, engine0.replace('FWD_MID + MARGIN_CONTRIB + BUYBACK', 'FWD_MID + MARGIN_CONTRIB'), ()),
    "each dividend only from the first release table that prints it": (facts(table_dividends), engine0, ()),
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
