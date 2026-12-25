#!/usr/bin/env python3
"""How far each MDT 2022-2026 judgement call moves the classes and tiers: rebuild the 259 dates with one encoding changed (in a scratch
folder) and classify offline with retro_tool's own classifier. No outcome is read.

    python3 retro/generators/mdt/sens_mdt_2022.py <scratch-out> [variant numbers]     # e.g. 1-9 beside 10-18, to run in parallel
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
import sens_mdt_2018 as S8  # noqa: E402  (its helpers and its tables of the company's figures; its own dates and variants are not used)

S4 = S8.S4
M, B, T, PCT, OUT = S4.M, S4.B, S4.T, S4.PCT, sys.argv[1]
dates = B.weekly_dates("2022-01-03", "2026-12-18", sorted(M.raw), M.facts0["prints"])
assert len(dates) == 259
OWN = {**S8.OWN, 2022: 5.55, 2023: 5.29, 2024: 5.20, 2025: 5.49, 2026: 5.53}           # the company's figures without amortization too (Q4 releases)
AMORT = {**S8.AMORT, 2022: 1.09, 2023: 1.08, 2024: 1.08, 2025: 1.14, 2026: 1.12}       # the amortization line of the same reconciliations
QF = S8.QF
NAMES = ["main", "the company's EPS without amortization from fiscal 2015, its ranges as guides", "fiscal 2015-2026 without listed charges, amortization in (derived)",
         "reported EPS throughout", "fiscal 2015 as the first year of the window and the history (one EPS basis)", "the revenue outlooks not used (the latest quarter stands)",
         "currency-only growth in place of organic growth from the Q4 FY23 release", "the extra week taken out of Q1 FY27", "Q2 FY27 EPS without the MiniMed gain ($0.64, derived)",
         "Q2 FY23 and Q2 FY24 EPS growth without the tax reserve ($0.89, derived)", "the exchange read as a distribution (earlier prices cut by 4%)",
         "BEAR on fiscal 2015's fall as reported (-20.2%)", "no net buyback or issue in BASE", "a P/E window of 5 years", "a P/E window of 3 years", "every data signal at BEAR",
         "every data signal at XBULL"]
PICK = {i for a in sys.argv[2:] for x in [a.split("-")] for i in range(int(x[0]), int(x[-1]) + 1)} or set(range(len(NAMES)))


def eps(f, q, now=None, prior=None):
    p = next(p for p in f["prints"] if p["quarter"] == q)
    for k, v in (("eps_q", now), ("eps_q_prior", prior)):
        if v is not None:
            p["raw"][k] = p[k] = v
    p["eps_pct"] = PCT(p["eps_q_prior"], p["eps_q"])


def variant(name):
    f, e, m = copy.deepcopy(M.facts0), M.engine0, B
    k = NAMES.index(name)
    if k == 1:
        S4.years(f, {y: v for y, v in OWN.items() if y > 2014})
        for g in f["guides"]:
            if "eps_guide_amort" in g:
                x = [float(t) for t in re.findall(r"\d\.\d\d", g["eps_guide_amort"])] or [round(4.60 * 1.09, 2), round(4.60 * 1.10, 2)]
                x = [round(4.10 + t, 2) for t in x] if "for Q4 FY22" in g["eps_guide_amort"] else x        # the three quarters before it: $1.41, $1.32, $1.37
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
        for v in f["history_vintages"]:
            v["pe_window_start"] = "2014-04-26"
            for key in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
                v[key] = {y: x for y, x in v[key].items() if y >= "2015"} or v[key]
    elif k == 5:
        for g in f["guides"]:
            g.pop("rev_guide_cc", None), g.pop("rev_base_b", None)
    elif k == 6:
        for p in f["prints"]:
            if p["published"] > "2023-05-01":
                fx = [c for c in p["rows"][2].split(" | ")[1:] if not re.fullmatch(r"\)?%", c.strip())][3]
                r, x = p["raw"], float(re.sub(r"[(),]", "", fx)) * (-1 if fx.startswith("(") else 1)
                r["comparable_m"] = r["rev_m"] - x
                r.pop("comparable_prior_m", None)
                p["cc_pct"] = PCT(r["rev_prior_m"], r["comparable_m"])
    elif k == 7:                                                     # $570 million of net sales, cost and the line in proportion, EPS untouched (no figure given)
        p = next(p for p in f["prints"] if p["quarter"] == "Q1 FY27")
        r = p["raw"]
        w = (r["rev_m"] - 570) / r["rev_m"]
        r["cost_m"], r["crdm_m"], r["comparable_m"], r["rev_m"] = r["cost_m"] * w, r["crdm_m"] * w, r["comparable_m"] - 570, r["rev_m"] - 570
        gm = lambda c, n: round((n - c) / n * 100, 2)
        a, b = gm(r["cost_m"], r["rev_m"]), gm(r["cost_prior_m"], r["rev_prior_m"])
        p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=PCT(r["rev_prior_m"], r["rev_m"]), cc_pct=PCT(r["comparable_prior_m"], r["comparable_m"]),
                 crdm_pct=PCT(r["crdm_prior_m"], r["crdm_m"]), gross_margin=a, gross_margin_bp=round((a - b) * 100, 1))
    elif k == 8:
        eps(f, "Q2 FY27", now=round(2.20 - 1983 / 1271.3, 2))
    elif k == 9:
        eps(f, "Q2 FY23", now=round(0.32 + 764 / 1332.0, 2)), eps(f, "Q2 FY24", prior=round(0.32 + 764 / 1332.0, 2))
    elif k == 10:
        # $5.3 billion of Medtronic shares taken in (10-Q for Q2 FY27) on about 1,280 million shares at that day's close
        w = 1 - 5300 / (1280 * M.raw["2026-10-15"][2])
        m = M.with_source("px = {d: tuple(v * fx for v in hlc) for d, hlc in raw.items()}",
                          f'px = {{d: tuple(v * fx * ({w} if d < "2026-10-15" and as_of >= "2026-10-20" else 1) for v in hlc) for d, hlc in raw.items()}}')
    elif k == 11:
        old = '"BEAR":  min([0.0] + EPS_YOY)'
        assert e.count(old) == 1
        e = e.replace(old, '"BEAR":  min([0.0] + [EPS_NORM[y] / EPS_NORM[y - 1] - 1 if y != 2015 else 2.41 / 3.02 - 1 for y in _FY[1:] if y - 1 in EPS_NORM])')
    elif k == 12:
        e = re.sub(r"(?m)^BUYBACK .*$", "BUYBACK = 0.0", e)
        assert "BUYBACK = 0.0" in e
    elif name.startswith("a P/E window of"):
        m = M.with_source(M.WIN, M.WIN.replace("10)", name.split()[4] + ")"))
    elif k == 15:
        e = M.signals_at((-1.0, 2.0, 3.0, -150.0, -8.0))
    elif k == 16:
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
        todo = [n for i, n in enumerate(NAMES) if i in PICK | {0}]
        R = dict(zip(todo, ex.map(variant, todo)))
    base = R.pop("main")
    count = lambda k: {s: sum(v[k] == s for v in base.values()) for s in sorted({v[k] for v in base.values()})}
    print("main:", count(0), count(1))
    for n, r in R.items():
        ch, tr, mv = [d for d in dates if r[d][0] != base[d][0]], [d for d in dates if r[d][1] != base[d][1]], {}
        for d in ch:
            mv[f"{base[d][0]}->{r[d][0]}"] = mv.get(f"{base[d][0]}->{r[d][0]}", 0) + 1
        print(f"{n}: {len(ch)} classes {mv or ''} {(ch[0], ch[-1]) if ch else ''}, {len(tr)} tiers {(tr[0], tr[-1]) if tr else ''}")
