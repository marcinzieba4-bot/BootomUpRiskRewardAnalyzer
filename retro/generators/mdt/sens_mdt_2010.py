#!/usr/bin/env python3
"""How far each MDT 2010-2013 judgement call moves the classes and tiers: rebuild the 209 dates with one encoding changed (in a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mdt/sens_mdt_2010.py <scratch-out>
"""
import contextlib
import copy
import functools
import io
import os
import re
import runpy
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sens_mdt as M  # noqa: E402  (its helpers; its own dates and variants are not used)

B, T, OUT = M.B, M.T, sys.argv[1]
T.chart, T.load_taxonomy = functools.lru_cache(None)(T.chart), functools.lru_cache(None)(T.load_taxonomy)
dates = B.weekly_dates("2010-01-04", "2013-12-31", sorted(M.raw), M.facts0["prints"])
assert len(dates) == 209
REP = {2008: 1.95, 2009: 2.04, 2010: 2.79, 2011: 2.86, 2012: 3.41, 2013: 3.37}       # the Q4 releases' figures as reported
# the after-tax interest a share: fiscal 2007-2008 from the FY2010 10-K's restated EPS, then each Q4 release's reconciliation line
CONV = {2007: .09, 2008: .08, 2009: .09, 2010: .09, 2011: .10, 2012: .05, 2013: .06}
IPRD = {2002: .24, 2003: .09, 2004: .03, 2006: .24, 2008: .34, 2009: .55, 2010: .02}  # as in sens_mdt.py; fiscal 2010's line of its Q4 release
NAMES = ["main", "reported EPS throughout, no EPS range", "the convertible-debt interest kept in", "in-process and acquisition items kept in to fiscal 2010",
         "fiscal 2011 without its $0.10 of one-time tax benefits", "the EPS ranges not used (the last full year stands)",
         "the revenue outlooks not used (the latest quarter stands)", "BASE at 0% growth where the latest quarter sets it",
         "fiscal 2011 not recast before the FY2012 10-K", "Q1 FY11 against a year-ago quarter without its extra week",
         "a P/E window of 5 years", "a P/E window of 3 years", "every data signal at BEAR", "every data signal at XBULL"]


def shift(f, amount):
    """Take `amount` of a fiscal year off its EPS in every vintage and Q4 print."""
    M.eps_years(f, lambda y, v: round(v["eps_normalized"][str(y)] - amount.get(y, 0), 2))
    for p in f["prints"]:
        if "fy_actual" in p:
            a = p["fy_actual"]
            a["eps_normalized"] = round(a["eps_normalized"] - amount.get(a["fy"], 0), 2)


def variant(name):
    f, e, m = copy.deepcopy(M.facts0), M.engine0, B
    if name == NAMES[1]:
        M.eps_years(f, lambda y, v: v["eps_reported"][str(y)], REP)
        for g in f["guides"]:
            g.pop("eps_guide")
    elif name == NAMES[2]:
        shift(f, CONV)
        for g in f["guides"]:                                        # a year's range less the last full year's interest
            if g["fy"] < 2014:
                g["eps_guide"] = [round(x - CONV[g["fy"] - 1], 2) for x in g["eps_guide"]]
    elif name == NAMES[3]:
        shift(f, IPRD)
    elif name == NAMES[4]:
        shift(f, {2011: .10})
    elif name == NAMES[5]:
        for g in f["guides"]:
            g.pop("eps_guide")
    elif name == NAMES[6]:
        for g in f["guides"]:
            g.pop("rev_guide_cc", None)
    elif name == NAMES[7]:
        m = M.with_source('fwd = [latest["cc_pct"]] * 2', "fwd = [0.0, 0.0]")
    elif name == NAMES[8]:
        f["history_vintages"] = [v for v in f["history_vintages"] if v["published"] != "2012-02-21"]
    elif name == NAMES[9]:
        p = next(p for p in f["prints"] if p["quarter"] == "Q1 FY11")
        r = p["raw"]
        k = (r["rev_prior_m"] - 200) / r["rev_prior_m"]              # the release's $200 million; the same share of cardiac rhythm sales
        r.update(rev_prior_m=r["rev_prior_m"] - 200, cost_prior_m=r["cost_prior_m"] * k, crdm_prior_m=r["crdm_prior_m"] * k, eps_q_prior=.74)
        pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
        p.update(sales_pct=pct(r["rev_prior_m"], r["rev_m"]), cc_pct=pct(r["rev_prior_m"], r["comparable_m"]),
                 crdm_pct=pct(r["crdm_prior_m"], r["crdm_m"]), eps_q_prior=.74, eps_pct=pct(.74, r["eps_q"]))
    elif name.startswith("a P/E window of"):
        m = M.with_source(M.WIN, M.WIN.replace("10)", name.split()[4] + ")"))
    elif name == NAMES[12]:
        e = M.signals_at((-1.0, 2.0, 3.0, -150.0, -8.0))
    elif name == NAMES[13]:
        e = M.signals_at((24.0, 23.0, 24.0, 110.0, 23.0))
    elif name != "main":
        raise SystemExit(name)
    out, res = os.path.join(OUT, re.sub(r"\W+", "_", name)), {}
    shutil.rmtree(out, ignore_errors=True)
    for d in dates:
        buf = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()):
            m.build(d, f, M.raw, M.spx, e, out)
        with contextlib.redirect_stdout(buf):
            g = runpy.run_path(os.path.join(out, d, "model.py"), run_name="__retro__")
        q = T.retro_classify(dict(g["RESULT"], report=buf.getvalue()), g["PIT_PROFILE"], M.tax)
        res[d] = (q["price_state"], g["RESULT"]["signal_short"])
    shutil.rmtree(out, ignore_errors=True)
    return res


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        R = dict(zip(NAMES, ex.map(variant, NAMES)))
    base = R.pop("main")
    count = lambda k: {s: sum(v[k] == s for v in base.values()) for s in sorted({v[k] for v in base.values()})}
    print("main:", count(0), count(1))
    for n, r in R.items():
        ch, mv = [d for d in dates if r[d][0] != base[d][0]], {}
        for d in ch:
            k = f"{base[d][0]}->{r[d][0]}"
            mv[k] = mv.get(k, 0) + 1
        print(f"{n}: {len(ch)} classes, {sum(r[d][1] != base[d][1] for d in dates)} tiers {mv or ''} {(ch[0], ch[-1]) if ch else ''}")
