#!/usr/bin/env python3
"""
HINDSIGHT: DOLLAR-GOLD COMBO, half a dollar momentum switch and half the gold volatility switch, on the 68 US stocks,
monthly with a 10% stop. Built from REGIME_MOMENTUM.md's post-hoc D5 (weekly engine) for the engine that
GOLD_SWITCH.md and ROBUST_SEARCH.md use. Prints the tables quoted in staging/retrospective/DOLLAR_GOLD_COMBO.md.

THE STRATEGY (fixed in this docstring on 2026-12-06, before the first run)
- Universe and timing: as GOLD_SWITCH.md.
  - The 68 US stocks (RETRO_UNIVERSE=wide), each month the names listed at the month's first as-of date.
  - Each month's book is bought at the close after that date and held to the next month's purchase.
  - Regimes are read from closes before the purchase.
- DOLLAR HALF (50% of the money), a momentum switch on the dollar:
  - Momentum: each name's total-return index on the last close before (decision day - 28 days), over its value on the
    last close before (decision day - 182 days), less 1. That is about weeks k-26 to k-4, the last month skipped.
  - Dollar index (Yahoo DX-Y.NYB) BELOW its 100-day average: the third with the HIGHEST momentum (winners).
  - ABOVE it: the third with the LOWEST momentum (losers).
- GOLD HALF (50%), GOLD_SWITCH.md's rule:
  - Gold (Yahoo GC=F) ABOVE its 100-day average: the third with the HIGHEST 252-day volatility.
  - BELOW it: the LOWEST third.
- Cohorts: each half holds the mean of its last three monthly picks (each pick a third, equal weight), so a third of
  each half is replaced each month. This mirrors the weekly test's 13-week holding.
  - A pick with no regime reading, or with fewer than 3 names, is EQUAL.
  - Names no longer listed in a month are dropped and the half is renormalized.
- Stop: each position is sold if it falls 10% below the month's purchase price (combo_risk.py's FIX10). The cash earns
  0% until the next month.
- Costs: 0.10% of turnover, plus two trades for each stop.

THE COMPARISONS (fixed with it)
- EQUAL FIX10: the robust book of ROBUST_SEARCH.md.
- COMBO MIX FIX10, the static control. Each half's average holdings, held every month, with the same cohorts:
  - the dollar half: its share of months with the dollar below its average in the winners' third, the rest in the
    losers' third;
  - the gold half: likewise for the high- and low-volatility thirds.
  A switch adds value only if it beats this.
- DOLLAR HALF FIX10 and GOLD HALF FIX10, each alone.
- CORE + COMBO FIX10 (half EQUAL, half COMBO), COMBO without the stop, EQUAL without the stop, SPY.

THE PASS RULE (fixed with it)
The COMBO, with the stop, passes if:
- its Sharpe beats both EQUAL FIX10's and COMBO MIX FIX10's in 2008-2016 and in 2017-2026, on robust_search.py's
  stock halves A and B, on NEW44 and on all 68; AND
- its worst drawdown on all 68 is no deeper than EQUAL FIX10's.

ROBUSTNESS (shown, not chosen among)
- Both averages at 50 and 200 days.
- Momentum lookbacks: 13 weeks (decision day -91 to -28) and 52 weeks (-364 to -28).
- One-month picks without cohorts.
- Costs of 0.20%.
- The stop at 15%.

WHAT IS AND IS NOT OUT OF SAMPLE
- GOLD: REGIME_SELECT.md chose gold's direction (high volatility when gold is up) from 2008-2016 alone.
- DOLLAR: REGIME_MOMENTUM.md's map found the dollar's momentum switch on 2008-2026 (1 of 40 cells, the same sign in
  both halves), so it is in sample. The pre-declared version chosen on 2008-2016 (RM-SPLIT-USD) picked 52-week
  momentum for a weak dollar and earned +1.2%/yr (t 0.58) on 2017-2026.
- The 50/50 mix, the cohorts and the stop were set after seeing those results.
- From 2026-12-06 every month is a true test.

Labels only: nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one
rule"). Reads only.

    python3 staging/retrospective/dollar_gold_combo.py                  # every table
    python3 staging/retrospective/dollar_gold_combo.py --json out.json  # also the chart data
"""
import bisect
import contextlib
import datetime
import io
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import regime_select as RG  # noqa: E402  (the regimes, the volatility thirds, the 68's monthly engine)
RS, B = RG.RS, RG.B
P = RS.P
MONTHS, DAYS, NDAYS = RS.MONTHS, RS.DAYS, RS.NDAYS
UNIVERSES = (("All 68", RS.ALL68), ("A", RS.HALF["A"]), ("B", RS.HALF["B"]), ("NEW44", RS.NEW44))
DEC = {m: RG.PAST[RG.LIVE_I[m]][1] for m in MONTHS}


def level_before(t, d):
    days, v = B.IDX[t]
    i = bisect.bisect_left(days, d) - 1
    return v[i] if i >= 0 and days[i] >= RG.plus(d, -7) else None


def momentum(t, d, back=182, skip=28):
    a, b = level_before(t, RG.plus(d, -back)), level_before(t, RG.plus(d, -skip))
    return b / a - 1 if a and b else None


def listed(m, u):
    return [t for t in RS.equal(m, u)]


def third(names, score, top):
    xs = sorted((s, t) for t in names for s in [score(t)] if s is not None)
    k = round(len(xs) / 3)
    if k < 3:
        return None
    chosen = [t for _, t in (xs[-k:] if top else xs[:k])]
    return {t: 1 / len(chosen) for t in chosen}


def dollar_pick(m, u, n=100, back=182, d=None, names=None):
    d = d or DEC[m]
    s = RG.state_n("USD", d, n)
    if s is None:
        return None, None
    return third(names or listed(m, u), lambda t: momentum(t, d, back), s == "DOWN"), s


def gold_pick(m, u, n=100, d=None, names=None):
    d = d or DEC[m]
    s = RG.state_n("GOLD", d, n)
    if s is None:
        return None, None
    return third(names or listed(m, u), lambda t: RG.vol_of(t, d), s == "UP"), s


def cohorts(picks, u, H=3):
    """picks[m] -> weights or None (EQUAL). The mean of the last H picks, on the names listed in m."""
    out = {}
    for i, m in enumerate(MONTHS):
        eq = RS.equal(m, u)
        w = {}
        last = [picks[MONTHS[j]] for j in range(max(0, i - H + 1), i + 1)]
        for p in last:
            for t, x in (p if p is not None else eq).items():
                if t in eq:
                    w[t] = w.get(t, 0) + x / len(last)
        tot = sum(w.values())
        out[m] = {t: x / tot for t, x in w.items()} if tot else eq
    return out


def blend(W1, W2, a=0.5):
    out = {}
    for m in MONTHS:
        w = {t: a * x for t, x in W1[m].items()}
        for t, x in W2[m].items():
            w[t] = w.get(t, 0) + (1 - a) * x
        out[m] = w
    return out


def halves(u, n=100, back=182, H=3):
    dp = {m: dollar_pick(m, u, n, back) for m in MONTHS}
    gp = {m: gold_pick(m, u, n) for m in MONTHS}
    D = cohorts({m: dp[m][0] for m in MONTHS}, u, H)
    G = cohorts({m: gp[m][0] for m in MONTHS}, u, H)
    return D, G, {m: dp[m][1] for m in MONTHS}, {m: gp[m][1] for m in MONTHS}


def mix(u, dstate, gstate, back=182, H=3):
    """The static control: each half's average shares of its two thirds, every month."""
    pd = sum(1 for m in MONTHS if dstate[m] == "DOWN") / len(MONTHS)
    pg = sum(1 for m in MONTHS if gstate[m] == "UP") / len(MONTHS)
    dp, gp = {}, {}
    for m in MONTHS:
        names, d = listed(m, u), DEC[m]
        win, lose = third(names, lambda t: momentum(t, d, back), True), third(names, lambda t: momentum(t, d, back), False)
        hi, lo = third(names, lambda t: RG.vol_of(t, d), True), third(names, lambda t: RG.vol_of(t, d), False)
        w = {}
        for p, x in ((win, pd), (lose, 1 - pd)):
            for t, y in (p or RS.equal(m, u)).items():
                w[t] = w.get(t, 0) + x * y
        dp[m] = w
        w = {}
        for p, x in ((hi, pg), (lo, 1 - pg)):
            for t, y in (p or RS.equal(m, u)).items():
                w[t] = w.get(t, 0) + x * y
        gp[m] = w
    return blend(cohorts(dp, u, H), cohorts(gp, u, H)), pd, pg


def st(r, lo=None, hi=None):
    return RS.st(r, lo, hi)


def fmt(s):
    return f"{s['cagr'] * 100:+.1f}% / {s['sharpe']:.2f} / {s['mdd'] * 100:.0f}%"


def turnover(W):
    prev, tot = {}, 0.0
    for m in MONTHS:
        tot += sum(abs(W[m].get(t, 0) - prev.get(t, 0)) for t in set(W[m]) | set(prev)) / 2
        prev = W[m]
    return tot / ((NDAYS - 1) / 252)


def years(r):
    out = {}
    for d, x in zip(DAYS[1:], r[1:]):
        out[d[:4]] = out.get(d[:4], 1.0) * (1 + x)
    return {y: v - 1 for y, v in out.items()}


def monthly(r):
    out = {}
    for d, x in zip(DAYS[1:], r[1:]):
        out[d[:7]] = out.get(d[:7], 1.0) * (1 + x)
    return {k: v - 1 for k, v in out.items()}


def daily_cost(W, stop, cost):
    if cost == RS.COST:
        return RS.daily(W, stop)
    old = RS.COST
    RS.COST = cost
    try:
        return RS.daily(W, stop)
    finally:
        RS.COST = old


def main(json_path=None):
    print("HINDSIGHT (see the docstring: gold's direction was chosen on 2008-16 alone; the dollar half is in sample).")
    print(f"Days {DAYS[0]} to {DAYS[-1]}; formations {MONTHS[0]} to {MONTHS[-1]}; after costs.\n")
    S, W, TURN, STATES = {}, {}, {}, {}
    for un, u in UNIVERSES:
        D, G, ds, gs = halves(u)
        STATES[un] = (ds, gs)
        W[(un, "COMBO")] = blend(D, G)
        W[(un, "DOLLAR")], W[(un, "GOLD")] = D, G
        W[(un, "MIX")], pd, pg = mix(u, ds, gs)
        W[(un, "EQUAL")] = {m: RS.equal(m, u) for m in MONTHS}
        S[(un, "COMBO FIX10")] = RS.daily(W[(un, "COMBO")], "FIX10")
        S[(un, "COMBO MIX FIX10")] = RS.daily(W[(un, "MIX")], "FIX10")
        S[(un, "EQUAL FIX10")] = RS.daily(W[(un, "EQUAL")], "FIX10")
        S[(un, "DOLLAR HALF FIX10")] = RS.daily(D, "FIX10")
        S[(un, "GOLD HALF FIX10")] = RS.daily(G, "FIX10")
        if un == "All 68":
            PD, PG = pd, pg
    u = RS.ALL68
    W[("All 68", "CORE + COMBO")] = blend(W[("All 68", "EQUAL")], W[("All 68", "COMBO")])
    S[("All 68", "CORE + COMBO FIX10")] = RS.daily(W[("All 68", "CORE + COMBO")], "FIX10")
    S[("All 68", "COMBO, no stop")] = RS.daily(W[("All 68", "COMBO")], "NONE")
    S[("All 68", "EQUAL")] = RS.daily(W[("All 68", "EQUAL")], "NONE")
    for k in ("COMBO", "DOLLAR", "GOLD", "MIX", "EQUAL", "CORE + COMBO"):
        TURN[k] = turnover(W[("All 68", k)])
    ds, gs = STATES["All 68"]

    print("## 1. The backtest, all 68 (return / Sharpe / worst drawdown; volatility; beta; 2008-16 ; 2017-26)\n")
    print("| Book | Result | Volatility | Beta | 2008-16 | 2017-26 |\n|---|---|---|---|---|---|")
    order = ["COMBO FIX10", "COMBO MIX FIX10", "EQUAL FIX10", "DOLLAR HALF FIX10", "GOLD HALF FIX10", "CORE + COMBO FIX10",
             "COMBO, no stop", "EQUAL"]
    for k in order + ["SPY"]:
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        s, a, b = st(r), st(r, None, "2016"), st(r, "2017", None)
        print(f"| {k} | {fmt(s)} | {s['vol'] * 100:.1f}% | {s['beta']:.2f} | {fmt(a)} | {fmt(b)} |")
    PER = (("2008-2009", "2008", "2009"), ("2010-2016", "2010", "2016"), ("2017-2026", "2017", None), ("2010-2026", "2010", None))
    print("\nBy period (return / Sharpe / worst drawdown):\n")
    print("| Book | " + " | ".join(p[0] for p in PER) + " |\n|---|" + "---|" * len(PER))
    for k in ("COMBO FIX10", "COMBO MIX FIX10", "EQUAL FIX10", "DOLLAR HALF FIX10", "GOLD HALF FIX10", "SPY"):
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        print(f"| {k} | " + " | ".join(fmt(st(r, a, b)) for _, a, b in PER) + " |")
    dsw = sum(1 for a, b in zip(MONTHS, MONTHS[1:]) if ds[a] != ds[b])
    gsw = sum(1 for a, b in zip(MONTHS, MONTHS[1:]) if gs[a] != gs[b])
    print(f"\nDollar below its average in {sum(1 for m in MONTHS if ds[m] == 'DOWN')} of {len(MONTHS)} months ({dsw} switches); "
          f"gold above its average in {sum(1 for m in MONTHS if gs[m] == 'UP')} ({gsw} switches). One-way turnover a year: "
          + ", ".join(f"{k} {v * 100:.0f}%" for k, v in TURN.items()))
    md, mg, me = monthly(S[("All 68", "DOLLAR HALF FIX10")]), monthly(S[("All 68", "GOLD HALF FIX10")]), monthly(S[("All 68", "EQUAL FIX10")])
    ks = sorted(md)
    corr = statistics.correlation([md[k] - me[k] for k in ks], [mg[k] - me[k] for k in ks])
    print(f"Monthly correlation of the two halves' excess over EQUAL FIX10: {corr:+.2f}")

    print("\n## 2. The pass rule: Sharpe with the stop, COMBO against EQUAL FIX10 and COMBO MIX FIX10\n")
    print("| Stocks | 2008-16: combo / equal / mix | 2017-26: combo / equal / mix | Worst drawdown: combo / equal | Passes |\n|---|---|---|---|---|")
    ok_all = True
    for un, _ in UNIVERSES:
        cells, ok = [], True
        for lo, hi in ((None, "2016"), ("2017", None)):
            x, e, mx = (st(S[(un, k)], lo, hi)["sharpe"] for k in ("COMBO FIX10", "EQUAL FIX10", "COMBO MIX FIX10"))
            ok &= x > e and x > mx
            cells.append(f"{x:.2f} / {e:.2f} / {mx:.2f}")
        dx, de = st(S[(un, "COMBO FIX10")])["mdd"], st(S[(un, "EQUAL FIX10")])["mdd"]
        if un == "All 68":
            ok &= dx >= de
        ok_all &= ok
        print(f"| {un} | {cells[0]} | {cells[1]} | {dx * 100:.0f}% / {de * 100:.0f}% | {'**yes**' if ok else 'no'} |")
    print(f"\nPasses (every universe in both halves, and the drawdown on all 68): {'YES' if ok_all else 'NO'}")

    print("\n## 3. Every book in every universe (return / Sharpe / worst drawdown)\n")
    print("| Book | " + " | ".join(un for un, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for k in ("COMBO FIX10", "COMBO MIX FIX10", "EQUAL FIX10", "DOLLAR HALF FIX10", "GOLD HALF FIX10"):
        print(f"| {k} | " + " | ".join(fmt(st(S[(un, k)])) for un, _ in UNIVERSES) + " |")

    print("\n## 4. Robustness, all 68 (COMBO with the stop unless stated; full / Sharpe 2008-16 ; 2017-26)\n")
    print("| Variant | Result | Sharpe 2008-16 ; 2017-26 | Beats EQUAL FIX10's Sharpe in both halves |\n|---|---|---|---|")
    e1, e2 = st(S[("All 68", "EQUAL FIX10")], None, "2016")["sharpe"], st(S[("All 68", "EQUAL FIX10")], "2017", None)["sharpe"]
    ROB = []

    def rob(label, r):
        a, b = st(r, None, "2016")["sharpe"], st(r, "2017", None)["sharpe"]
        ROB.append({"label": label, "full": st(r), "a": a, "b": b, "ok": a > e1 and b > e2})
        print(f"| {label} | {fmt(st(r))} | {a:.2f} ; {b:.2f} | {'yes' if a > e1 and b > e2 else 'no'} |")
    rob("As fixed (100-day averages, 26-4 weeks, 3 cohorts, 0.10%, FIX10)", S[("All 68", "COMBO FIX10")])
    for n in (50, 200):
        D, G, _, _ = halves(u, n=n)
        rob(f"Both averages at {n} days", RS.daily(blend(D, G), "FIX10"))
    for back, lab in ((91, "13"), (364, "52")):
        D, G, _, _ = halves(u, back=back)
        rob(f"Momentum over {lab}-4 weeks", RS.daily(blend(D, G), "FIX10"))
    D, G, _, _ = halves(u, H=1)
    rob("One-month picks, no cohorts", RS.daily(blend(D, G), "FIX10"))
    rob("Costs 0.20%", daily_cost(W[("All 68", "COMBO")], "FIX10", 0.002))
    rob("Stop at 15%", RS.daily(W[("All 68", "COMBO")], "FIX15"))

    print("\n## 5. Calendar years, all 68\n")
    keys = ["COMBO FIX10", "COMBO MIX FIX10", "EQUAL FIX10"]
    Y = {k: years(S[("All 68", k)]) for k in keys}
    Y["SPY"] = years(P.SPY)
    reg = {}
    for m in MONTHS:
        reg.setdefault(m[:4], []).append((ds[m], gs[m]))
    print("| Year | Months dollar down / gold up | COMBO FIX10 | COMBO MIX FIX10 | EQUAL FIX10 | SPY | Combo minus EQUAL FIX10 |\n|---|---|---|---|---|---|---|")
    ahead = 0
    for y in sorted(Y["COMBO FIX10"]):
        dlt = Y["COMBO FIX10"][y] - Y["EQUAL FIX10"][y]
        ahead += dlt > 0
        r = reg.get(y, [])
        print(f"| {y} | {sum(1 for a, _ in r if a == 'DOWN')} / {sum(1 for _, b in r if b == 'UP')} of {len(r)} | "
              + " | ".join(f"{Y[k][y] * 100:+.1f}%" for k in keys + ["SPY"]) + f" | {dlt * 100:+.1f}pp |")
    print(f"\nAhead of EQUAL FIX10 in {ahead} of {len(Y['COMBO FIX10'])} calendar years.")

    print("\n## 6. The worst months, all 68\n")
    mc, mp = monthly(S[("All 68", "COMBO FIX10")]), monthly(P.SPY)

    def held(k):
        m = max(x for x in MONTHS if B.ENTRY[x] <= k + "-15")
        return f"dollar {ds[m]}, gold {gs[m]}"
    print("| Month | COMBO FIX10 | EQUAL FIX10 | SPY | Regimes at the month's purchase |\n|---|---|---|---|---|")
    for k in sorted(mc, key=mc.get)[:6]:
        print(f"| {k} | {mc[k] * 100:+.1f}% | {me[k] * 100:+.1f}% | {mp[k] * 100:+.1f}% | {held(k)} |")

    print("\n## 7. Now\n")
    last = DAYS[-1]
    d_now = next(x for x in (RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    names_now = [t for t in RS.ALL68 if level_before(t, d_now)]
    spy_days = B.IDX["SPY"][0]

    def first_day(month):
        return next(x for x in spy_days if x[:7] == month)
    dates = {"now": d_now}
    for back_m in (1, 2):
        y, mo = int(d_now[:4]), int(d_now[5:7]) - back_m
        while mo < 1:
            y, mo = y - 1, mo + 12
        lab = f"{y}-{mo:02d}"
        dates[lab] = DEC[lab] if lab in DEC else RG.plus(first_day(lab), -1)
    target, rows = {}, []
    for lab, d in dates.items():
        dpk, dst = dollar_pick(None, u, d=d, names=names_now)
        gpk, gst = gold_pick(None, u, d=d, names=names_now)
        rows.append((lab, d, dst, gst, sorted(dpk or {}), sorted(gpk or {})))
        for p in (dpk, gpk):
            for t, x in (p or {t: 1 / len(names_now) for t in names_now}).items():
                target[t] = target.get(t, 0) + x / 6
    LEVELS = {}
    for k in ("USD", "GOLD"):
        keys_, closes = (RG.DK, RG.DXY) if k == "USD" else (RG.GK, RG.GOLD)
        i = bisect.bisect_left(keys_, d_now) - 1
        avg = statistics.fmean(closes[keys_[j]] for j in range(i - 99, i + 1))
        LEVELS[k] = {"close": round(closes[keys_[i]], 2), "day": keys_[i], "avg": round(avg, 2),
                     "dist": closes[keys_[i]] / avg - 1, "state": RG.state_n(k, d_now, 100)}
        print(f"- {'Dollar index' if k == 'USD' else 'Gold'} {closes[keys_[i]]:.2f} on {keys_[i]} against its 100-day average "
              f"{avg:.2f} ({(closes[keys_[i]] / avg - 1) * 100:+.1f}%): {RG.state_n(k, d_now, 100)}")
    print("\n| Formation | Decision day | Dollar | Gold | Dollar half's third | Gold half's third |\n|---|---|---|---|---|---|")
    for lab, d, dst, gst, dn, gn in rows:
        print(f"| {lab} | {d} | {dst} ({'winners' if dst == 'DOWN' else 'losers'}) | {gst} ({'high vol' if gst == 'UP' else 'low vol'}) | "
              f"{', '.join(dn)} | {', '.join(gn)} |")
    tgt = sorted(target.items(), key=lambda x: (-x[1], x[0]))
    print(f"\nTarget for the purchase on {d_now} ({len(tgt)} names; each pick a sixth of the money; 10% stop on each position):\n")
    print("| Name | Weight | From |\n|---|---|---|")
    for t, x in tgt:
        src = []
        for lab, d, dst, gst, dn, gn in rows:
            if t in dn:
                src.append(f"dollar {lab}")
            if t in gn:
                src.append(f"gold {lab}")
        print(f"| {t} | {x * 100:.1f}% | {', '.join(src)} |")

    if json_path:
        week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
        keep = [j for j in range(NDAYS) if j == 0 or j == NDAYS - 1 or week[j] != week[j + 1]]
        curves = {}
        for k in ("COMBO FIX10", "COMBO MIX FIX10", "EQUAL FIX10", "DOLLAR HALF FIX10", "GOLD HALF FIX10", "SPY"):
            r = P.SPY if k == "SPY" else S[("All 68", k)]
            v, pk_, eq, dd = 1.0, 1.0, [], []
            for j, x in enumerate(r):
                v *= 1 + (x if j else 0.0)
                pk_ = max(pk_, v)
                eq.append(v)
                dd.append(v / pk_ - 1)
            curves[k] = {"eq": [round(eq[j], 5) for j in keep], "dd": [round(dd[j], 5) for j in keep]}
        stats = {f"{un}|{k}": {"full": st(S[(un, k)]), "a": st(S[(un, k)], None, "2016"), "b": st(S[(un, k)], "2017", None)}
                 for (un, k) in S}
        stats["All 68|SPY"] = {"full": st(P.SPY), "a": st(P.SPY, None, "2016"), "b": st(P.SPY, "2017", None)}
        stats["periods"] = {k: {nm: st(P.SPY if k == "SPY" else S[("All 68", k)], a, b) for nm, a, b in PER}
                            for k in ("COMBO FIX10", "COMBO MIX FIX10", "EQUAL FIX10", "DOLLAR HALF FIX10", "GOLD HALF FIX10", "SPY")}
        out = {"dates": [DAYS[j] for j in keep], "curves": curves, "stats": stats, "years": Y,
               "regime": [[B.ENTRY[m], ds[m], gs[m]] for m in MONTHS], "end": DAYS[-1], "robust": ROB,
               "turnover": TURN, "passes": ok_all, "corr": corr, "pd": PD, "pg": PG,
               "now": {"date": d_now, "rows": [list(r) for r in rows], "target": tgt, "levels": LEVELS}}
        with open(json_path, "w") as fh:
            json.dump(out, fh)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[args.index("--json") + 1] if "--json" in args else None)
