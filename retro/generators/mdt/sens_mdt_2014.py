#!/usr/bin/env python3
"""How far each MDT 2014-2017 judgement call moves the classes and tiers: rebuild the 208 dates with one encoding changed (in a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mdt/sens_mdt_2014.py <scratch-out>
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
dates = B.weekly_dates("2014-01-06", "2017-12-31", sorted(M.raw), M.facts0["prints"])
assert len(dates) == 208
REP = {2013: 3.37, 2014: 3.02, 2015: 2.41, 2016: 2.48, 2017: 2.89}                     # the Q4 releases' figures as reported
OWN = {2014: 4.04, 2015: 4.28, 2016: 4.37, 2017: 4.60}                                 # the company's figures without amortization too
AMORT = {2015: .49, 2016: 1.03, 2017: 1.05}                                            # the amortization line of the same reconciliations
Q_OWN = {"Q4 FY15": (1.16, 1.18), "Q1 FY16": (1.02, .99), "Q2 FY16": (1.03, 1.02), "Q3 FY16": (1.06, 1.06), "Q4 FY16": (1.27, 1.16), "Q1 FY17": (1.03, 1.02),
         "Q2 FY17": (1.12, 1.03), "Q3 FY17": (1.12, 1.06), "Q4 FY17": (1.33, 1.27), "Q1 FY18": (1.12, 1.03), "Q2 FY18": (1.07, 1.12)}
NAMES = ["main", "the company's EPS without amortization from fiscal 2015, its ranges as guides", "fiscal 2015-2017 without listed charges, amortization in (derived)",
         "reported EPS throughout, no EPS range", "the fiscal 2015 range dropped at the Covidien closing", "the EPS ranges not used (the last full year stands)",
         "the revenue outlooks not used (the latest quarter stands)", "the latest quarter in place of the 5-6% outlook once the company lowers it in words",
         "the extra week taken out of Q1 FY16 and Q1 FY17", "the Q4 FY16 EPS growth at XBULL, not n/r", "BEAR on fiscal 2015's fall as reported (-20.2%)",
         "no net buyback or issue in BASE", "a P/E window of 5 years", "a P/E window of 3 years", "every data signal at BEAR", "every data signal at XBULL"]
PCT = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def years(f, fig):
    """Set the EPS of the years in `fig` in every vintage and Q4 print."""
    M.eps_years(f, lambda y, v: fig.get(y, v["eps_normalized"][str(y)]))
    for p in f["prints"]:
        if "fy_actual" in p and p["fy_actual"]["fy"] in fig:
            p["fy_actual"]["eps_normalized"] = fig[p["fy_actual"]["fy"]]


def variant(name):
    f, e, m = copy.deepcopy(M.facts0), M.engine0, B
    k = NAMES.index(name)
    if k == 1:
        years(f, {y: v for y, v in OWN.items() if y > 2014})
        for g in f["guides"]:
            if "eps_guide_amort" in g:
                x = [float(t) for t in re.findall(r"\d\.\d\d", g["eps_guide_amort"])] or [round(4.60 * 1.09, 2), round(4.60 * 1.10, 2)]
                g.update(eps_guide=x, eps_guide_note="variant")
        for p in f["prints"]:
            if p["quarter"] in Q_OWN:
                p["raw"]["eps_q"], p["raw"]["eps_q_prior"] = p["eps_q"], p["eps_q_prior"] = Q_OWN[p["quarter"]]
                p["eps_pct"] = PCT(p["eps_q_prior"], p["eps_q"])
    elif k == 2:
        years(f, {y: round(OWN[y] - a, 2) for y, a in AMORT.items()})
    elif k == 3:
        M.eps_years(f, lambda y, v: v["eps_reported"][str(y)])
        for p in f["prints"]:
            if "fy_actual" in p and p["fy_actual"]["fy"] in REP:
                p["fy_actual"]["eps_normalized"] = REP[p["fy_actual"]["fy"]]
        for g in f["guides"]:
            g.pop("eps_guide", None)
    elif k == 4:
        # the closing's day: a guide record without a range cannot withdraw one, so the builder forgets the older ranges from that day
        m = M.with_source('stated = lambda k: next((g for g in reversed(guides) if k in g), None)',
                          'stated = lambda k: next((g for g in reversed(guides) if k in g and not (k == "eps_guide" and g["fy"] == 2015 and as_of >= "2015-01-27")), None)')
    elif k == 5:
        for g in f["guides"]:
            g.pop("eps_guide", None)
    elif k == 6:
        for g in f["guides"]:
            g.pop("rev_guide_cc", None), g.pop("rev_base_b", None)
    elif k == 7:
        m = M.with_source('ge, gr = stated("eps_guide"), stated("rev_guide_cc")',
                          'ge, gr = stated("eps_guide"), (stated("rev_guide_cc") if not (cur_fy == 2017 and as_of > "2016-11-22") else None)')
    elif k == 8:
        for q, side in (("Q1 FY16", "now"), ("Q1 FY17", "prior")):       # about $450 million of net sales (the Q1 FY17 release); $0.09 a share, the middle of $0.08-0.10
            p = next(p for p in f["prints"] if p["quarter"] == q)
            r, now = p["raw"], side == "now"
            rk, ck, dk, ek = ("rev_m", "cost_m", "crdm_m", "eps_q") if now else ("rev_prior_m", "cost_prior_m", "crdm_prior_m", "eps_q_prior")
            w = (r[rk] - 450) / r[rk]
            r[rk], r[ck], r[dk], r[ek] = r[rk] - 450, r[ck] * w, r[dk] * w, round(r[ek] - .09, 2)
            if now:
                r["comparable_m"] -= 450
            gm = lambda c, n: round((n - c) / n * 100, 2)
            a, b = gm(r["cost_m"], r["rev_m"]), gm(r["cost_prior_m"], r["rev_prior_m"])
            p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=PCT(r["rev_prior_m"], r["rev_m"]), cc_pct=PCT(r.get("comparable_prior_m", r["rev_prior_m"]), r["comparable_m"]),
                     crdm_pct=PCT(r["crdm_prior_m"], r["crdm_m"]), gross_margin=a, gross_margin_bp=round((a - b) * 100, 1), eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"],
                     eps_pct=PCT(r["eps_q_prior"], r["eps_q"]))
    elif k == 9:
        m = M.with_source("LATEST = {k: latest.get(k) for k in latest_keys}",
                          'LATEST = {k: latest.get(k) for k in latest_keys}; LATEST["eps_pct"] = 99.0 if latest["eps_pct"] is None else latest["eps_pct"]')
    elif k == 10:
        old = '"BEAR":  min([0.0] + EPS_YOY)'
        assert e.count(old) == 1
        e = e.replace(old, '"BEAR":  min([0.0] + [EPS_NORM[y] / EPS_NORM[y - 1] - 1 if y != 2015 else 2.41 / 3.02 - 1 for y in _FY[1:] if y - 1 in EPS_NORM])')
    elif k == 11:
        e = re.sub(r"(?m)^BUYBACK .*$", "BUYBACK = 0.0", e)
        assert "BUYBACK = 0.0" in e
    elif name.startswith("a P/E window of"):
        m = M.with_source(M.WIN, M.WIN.replace("10)", name.split()[4] + ")"))
    elif k == 14:
        e = M.signals_at((-1.0, 2.0, 3.0, -150.0, -8.0))
    elif k == 15:
        e = M.signals_at((24.0, 23.0, 24.0, 110.0, 23.0))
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
