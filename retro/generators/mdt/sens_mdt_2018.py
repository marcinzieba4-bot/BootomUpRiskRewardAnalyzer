#!/usr/bin/env python3
"""How far each MDT 2018-2021 judgement call moves the classes and tiers: rebuild the 209 dates with one encoding changed (in a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mdt/sens_mdt_2018.py <scratch-out>
"""
import contextlib
import copy
import io
import os
import re
import runpy
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sens_mdt_2014 as S4  # noqa: E402  (its helpers and its table of the company's figures; its own dates and variants are not used)

M, B, T, PCT, OUT = S4.M, S4.B, S4.T, S4.PCT, sys.argv[1]
dates = B.weekly_dates("2018-01-01", "2021-12-31", sorted(M.raw), M.facts0["prints"])
assert len(dates) == 209
OWN = {**S4.OWN, 2018: 4.77, 2019: 5.22, 2020: 4.59, 2021: 4.44}                       # the company's figures without amortization too (Q4 releases)
AMORT = {**S4.AMORT, 2018: 1.10, 2019: 1.10, 2020: 1.09, 2021: 1.11}                   # the amortization line of the same reconciliations
QF = {q: v[0] for q, v in S4.Q_OWN.items()}
for p_ in M.facts0["prints"]:
    m_ = re.search(r"\(the company's \$(\d\.\d\d) also", p_["note"])
    if m_:
        QF[p_["quarter"]] = float(m_.group(1))
NAMES = ["main", "the company's EPS without amortization from fiscal 2015, its ranges as guides", "fiscal 2015-2021 without listed charges, amortization in (derived)",
         "reported EPS throughout", "fiscal 2018 without its net tax charge ($3.66, derived)", "the revenue outlooks not used (the latest quarter stands)",
         "BASE at 0% growth where the latest quarter sets it", "the Q4 FY20 outlook dropped with the release of 2020-04-21", "the extra week taken out of Q1 FY21 and Q1 FY22",
         "the Q3 FY19 EPS growth n/r, not on the loss's absolute value", "BEAR on fiscal 2015's fall as reported (-20.2%)", "no net buyback or issue in BASE",
         "a P/E window of 5 years", "a P/E window of 3 years", "every data signal at BEAR", "every data signal at XBULL"]


def variant(name):
    f, e, m = copy.deepcopy(M.facts0), M.engine0, B
    k = NAMES.index(name)
    if k == 1:
        S4.years(f, {y: v for y, v in OWN.items() if y > 2014})
        for g in f["guides"]:
            if "eps_guide_amort" in g:
                x = [float(t) for t in re.findall(r"\d\.\d\d", g["eps_guide_amort"])] or [round(4.60 * 1.09, 2), round(4.60 * 1.10, 2)]
                g.update(eps_guide=x, eps_guide_note="variant")
        for p in f["prints"]:
            q = p["quarter"]
            if q in QF and p["published"] > "2018":
                p["raw"]["eps_q"], p["raw"]["eps_q_prior"] = p["eps_q"], p["eps_q_prior"] = QF[q], QF[f"{q[:5]}{int(q[5:]) - 1:02d}"]
                p["eps_pct"] = PCT(p["eps_q_prior"], p["eps_q"])
    elif k == 2:
        S4.years(f, {y: round(OWN[y] - a, 2) for y, a in AMORT.items()})
    elif k == 3:
        M.eps_years(f, lambda y, v: v["eps_reported"][str(y)])
    elif k == 4:
        S4.years(f, {2018: round(2.27 + 1.39, 2)})
    elif k == 5:
        for g in f["guides"]:
            g.pop("rev_guide_cc", None), g.pop("rev_base_b", None)
    elif k == 6:
        m = M.with_source('fwd = [latest["cc_pct"]] * 2', 'fwd = [0.0] * 2')
    elif k == 7:
        m = M.with_source('ge, gr = stated("eps_guide"), stated("rev_guide_cc")',
                          'ge, gr = stated("eps_guide"), (stated("rev_guide_cc") if not (cur_fy == 2020 and as_of >= "2020-04-22") else None)')
    elif k == 8:
        for q, now in (("Q1 FY21", True), ("Q1 FY22", False)):       # $375 million of net sales and $0.08 a share, the middles of the release's $360-390 million and $0.06-0.10
            p = next(p for p in f["prints"] if p["quarter"] == q)
            r = p["raw"]
            rk, ck, dk, ek = ("rev_m", "cost_m", "crdm_m", "eps_q") if now else ("rev_prior_m", "cost_prior_m", "crdm_prior_m", "eps_q_prior")
            w = (r[rk] - 375) / r[rk]
            r[rk], r[ck], r[dk], r[ek] = r[rk] - 375, r[ck] * w, r[dk] * w, round(r[ek] - .08, 2)
            if now:
                r["comparable_m"] -= 375
            gm = lambda c, n: round((n - c) / n * 100, 2)
            a, b = gm(r["cost_m"], r["rev_m"]), gm(r["cost_prior_m"], r["rev_prior_m"])
            p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=PCT(r["rev_prior_m"], r["rev_m"]), cc_pct=PCT(r["rev_prior_m"], r["comparable_m"]),
                     crdm_pct=PCT(r["crdm_prior_m"], r["crdm_m"]), gross_margin=a, gross_margin_bp=round((a - b) * 100, 1), eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"],
                     eps_pct=PCT(r["eps_q_prior"], r["eps_q"]))
    elif k == 9:
        m = M.with_source("LATEST = {k: latest.get(k) for k in latest_keys}",
                          'LATEST = {k: latest.get(k) for k in latest_keys}; LATEST["eps_pct"] = None if latest["eps_q_prior"] < 0 else latest["eps_pct"]')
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
        ch, tr, mv = [d for d in dates if r[d][0] != base[d][0]], [d for d in dates if r[d][1] != base[d][1]], {}
        for d in ch:
            mv[f"{base[d][0]}->{r[d][0]}"] = mv.get(f"{base[d][0]}->{r[d][0]}", 0) + 1
        print(f"{n}: {len(ch)} classes {mv or ''} {(ch[0], ch[-1]) if ch else ''}, {len(tr)} tiers {(tr[0], tr[-1]) if tr else ''}")
