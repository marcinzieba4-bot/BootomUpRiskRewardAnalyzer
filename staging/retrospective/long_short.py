#!/usr/bin/env python3
"""
HINDSIGHT: GOLD LONG/SHORT. gold_switch.py's signal run as long/short books on the 68 US stocks. Prints the tables
quoted in staging/retrospective/LONG_SHORT.md.

THE BOOKS (fixed in this docstring on 2026-12-06, before the first run)
The signal is gold_switch.py's. Each month, read the gold futures close against its 100-day average.
- FAVOURED third: the high-volatility third when gold is above its average, the low-volatility third when below.
- OTHER third: the opposite end.
- The thirds use 252-day volatility, equal weight within each leg. The calendar, universe and thirds are
  gold_switch.py's.

Each book is rebalanced to its target notionals at each month's purchase and left to drift until the next. Notionals
are per dollar of capital: a month's value is 1 + long x (long leg's return) - short x (short leg's return).
- LS-DOLLAR: long the favoured third 100%, short the other third 100%. No stops.
- LS-BETA: long the favoured third 100%, short the other third at beta(long) / beta(short), clipped to 0.5-2.0.
  - Each leg's beta is the equal-weight mean of its names' 252-day betas against SPY, from daily total returns before
    the purchase day.
  - A name with fewer than 126 days counts as 1.0.
  - No stops.
- LS-SPY: long the favoured third 100%, short SPY at the long leg's beta, clipped to 0.3-1.5. No stops.
- 130/30: long the favoured third 130% with gold_switch.py's 10% stop on each position, short the other third 30%
  with no stop. The stopped cash earns 0%.

Costs:
- 0.10% of the change in the signed position per name, so a name moving from long to short pays both legs;
- two trades for each stop on the long leg;
- a 0.5% a year borrow fee on the short notional, charged daily.

There is no interest on cash or short proceeds, so each book's return is close to an excess return. Its Sharpe is
mean over standard deviation, the same measure as every other study here.

THE CONTROLS (fixed with them)
- STATIC H-L: always long the high third and short the low third, 100% / 100%, and its mirror, STATIC L-H. The
  switch's average net position is 23% x (long high, short low), because it is risk-on in 62% of months. A static
  book at that scale has STATIC H-L's Sharpe, so the switch must beat STATIC H-L to show that the timing adds
  anything.
- LS-SPY's control: MIX-SPY, gold_switch.py's static mix held long with SPY short at its beta.
- 130/30's control: gold_switch.py's long-only GOLD SWITCH (the high or low third, with the stop).

THE PASS RULES (fixed with them)
- LS-DOLLAR and LS-BETA pass if:
  - the return is above 0 in all four cells (robust_search.py's stock halves A and B, each in 2008-2016 and
    2017-2026) and on NEW44;
  - the t (Sharpe x the square root of the years) is at least 2 on all 68;
  - the Sharpe beats STATIC H-L's in all four cells.
- LS-SPY passes if:
  - the return is above 0 in all four cells and on NEW44, with t >= 2 on all 68;
  - the Sharpe beats MIX-SPY's in all four cells.
- 130/30 passes if its Sharpe beats GOLD SWITCH's in both halves on A, B and NEW44.

POST-HOC (added after the first run, which failed every pass rule): each book split into its static part and its
timing part.
- LS-DOLLAR minus (2p-1) x STATIC H-L, where p is the share of months risk-on.
- LS-SPY minus MIX-SPY.
- Each difference is taken day by day and judged as a return series of its own.

As gold_switch.py: gold's direction was chosen on 2008-2016 alone. The rest of the design saw every year; the long/short
form is new here. Every month from 2026-12-06 is a true test. Labels only: nothing here may enter a model, a fact
sheet, a builder or a method rule (retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/long_short.py                  # every table
    python3 staging/retrospective/long_short.py --json out.json  # also the chart data
"""
import bisect
import contextlib
import datetime
import io
import json
import math
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import gold_switch as GS  # noqa: E402  (the signal, the thirds, the static mix, the long-only switch)
RG, RS, B, P = GS.RG, GS.RS, GS.B, GS.P
CR = RS.CR
MONTHS, DAYS, NDAYS, COST = RS.MONTHS, RS.DAYS, RS.NDAYS, RS.COST
FEE = 0.005
NONE = next(s for s in CR.STOPS if s[0] == "NONE")
FIX10 = next(s for s in CR.STOPS if s[0] == "FIX10")
SPY_L = [1.0]
for x in P.SPY[1:]:
    SPY_L.append(SPY_L[-1] * (1 + x))
GP = GS.gold_pick(100)
SIDE = {m: GP(m) for m in MONTHS}

# ---- betas: 252 days of daily total returns before the purchase day, against SPY ----
SPY_DAYS, SPY_V = B.IDX["SPY"]
SPY_AT = dict(zip(SPY_DAYS, SPY_V))
BETA = {}


def beta(t, d):
    k = (t, d)
    if k not in BETA:
        days, v = B.IDX[t]
        i = bisect.bisect_left(days, d) - 1
        lo = max(0, i - 252)
        pts = [(days[j], v[j]) for j in range(lo, i + 1) if days[j] in SPY_AT]
        if len(pts) < 127:
            BETA[k] = 1.0
        else:
            a = [y[1] / x[1] - 1 for x, y in zip(pts, pts[1:])]
            s = [SPY_AT[y[0]] / SPY_AT[x[0]] - 1 for x, y in zip(pts, pts[1:])]
            ms, ma = statistics.fmean(s), statistics.fmean(a)
            BETA[k] = sum((x - ma) * (y - ms) for x, y in zip(a, s)) / sum((y - ms) ** 2 for y in s)
    return BETA[k]


def leg_beta(w, m):
    return statistics.fmean(beta(t, B.ENTRY[m]) for t in w) if w else 1.0


def legs(u):
    fav = {m: RG.third_book(lambda mm: SIDE[mm])(m, u) for m in MONTHS}
    oth = {m: RG.third_book(lambda mm: 2 - SIDE[mm])(m, u) for m in MONTHS}
    hi = {m: RG.third_book(lambda mm: 2)(m, u) for m in MONTHS}
    lo = {m: RG.third_book(lambda mm: 0)(m, u) for m in MONTHS}
    return fav, oth, hi, lo


def run(WL, WS, hL, hS, stopL=NONE, short_spy=False, log=None):
    """Daily returns of a monthly-rebalanced long/short book. hL, hS: month -> notional per dollar of capital."""
    rets = [0.0] * NDAYS
    prev = {}
    for ci, m in enumerate(MONTHS):
        e, TL, exits, _ = CR.cohort_path(ci, WL[m], stopL)
        TL = [x / TL[0] for x in TL]
        if short_spy:
            TS = [SPY_L[e + k] / SPY_L[e] for k in range(len(TL))]
        else:
            _, TS, _, _ = CR.cohort_path(ci, WS[m], NONE)
            TS = [x / TS[0] for x in TS]
        hl, hs = hL(m), hS(m)
        V = [1 + hl * (a - 1) - hs * (b - 1) for a, b in zip(TL, TS)]
        for k in range(1, len(V)):
            rets[e + k] = V[k] / V[k - 1] - 1 - hs * FEE / 252 / V[k - 1]
        pos = {t: hl * x for t, x in WL[m].items()}
        key = "SPY" if short_spy else None
        for t, x in ({key: 1.0} if short_spy else WS[m]).items():
            pos[t] = pos.get(t, 0) - hs * x
        turn = sum(abs(pos.get(t, 0) - prev.get(t, 0)) for t in set(pos) | set(prev))
        if e + 1 < NDAYS:
            rets[e + 1] -= COST * (turn + 2 * hl * exits / max(1, len(WL[m])))
        prev = pos
        if log is not None:
            log[m] = (hl, hs)
    return rets


def st(r, lo=None, hi=None):
    return RS.st(r, lo, hi)


def tstat(r, lo=None, hi=None):
    xs = [x for d, x in zip(DAYS[1:], r[1:]) if (lo is None or d[:4] >= lo) and (hi is None or d[:4] <= hi)]
    return statistics.fmean(xs) / statistics.pstdev(xs) * math.sqrt(len(xs))


def corr(a, b):
    a, b = a[1:], b[1:]
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def fmt(s):
    return f"{s['cagr'] * 100:+.1f}% / {s['sharpe']:.2f} / {s['mdd'] * 100:.0f}%"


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


def books(u, full=False):
    fav, oth, hi, lo = legs(u)
    one = lambda m: 1.0
    hb = {}

    def h_beta(m):
        if m not in hb:
            hb[m] = min(2.0, max(0.5, leg_beta(fav[m], m) / max(1e-6, leg_beta(oth[m], m))))
        return hb[m]
    hs_ = {}

    def h_spy(m):
        if m not in hs_:
            hs_[m] = min(1.5, max(0.3, leg_beta(fav[m], m)))
        return hs_[m]
    out = {
        "LS-DOLLAR": run(fav, oth, one, one),
        "LS-BETA": run(fav, oth, one, h_beta),
        "LS-SPY": run(fav, None, one, h_spy, short_spy=True),
        "130/30": run(fav, oth, lambda m: 1.3, lambda m: 0.3, stopL=FIX10),
        "STATIC H-L": run(hi, lo, one, one),
        "STATIC L-H": run(lo, hi, one, one),
        "GOLD SWITCH": RS.daily(fav, "FIX10"),
    }
    mix = RG.mix_weights(GP, u)
    hm = {}

    def h_mix(m):
        if m not in hm:
            hm[m] = min(1.5, max(0.3, leg_beta(mix[m], m)))
        return hm[m]
    out["MIX-SPY"] = run(mix, None, one, h_mix, short_spy=True)
    if full:
        out["_hb"], out["_hs"], out["_fav"], out["_oth"] = hb, hs_, fav, oth
    return out


def main(json_path=None):
    print("HINDSIGHT (see the docstring). Days", DAYS[0], "to", DAYS[-1], "; after costs and a 0.5%/yr borrow fee; no interest on cash.\n")
    U = (("All 68", RS.ALL68), ("A", RS.HALF["A"]), ("B", RS.HALF["B"]), ("NEW44", RS.NEW44))
    S = {}
    for un, u in U:
        for k, r in books(u, full=(un == "All 68")).items():
            S[(un, k)] = r
    order = ["LS-DOLLAR", "LS-BETA", "LS-SPY", "130/30", "STATIC H-L", "STATIC L-H", "MIX-SPY", "GOLD SWITCH"]
    print("## 1. All 68 (return / Sharpe / worst drawdown; volatility; beta; correlation with SPY; t; 2008-16 ; 2017-26)\n")
    print("| Book | Result | Volatility | Beta | Corr. SPY | t | 2008-16 | 2017-26 |\n|---|---|---|---|---|---|---|---|")
    for k in order + ["SPY"]:
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        s = st(r)
        print(f"| {k} | {fmt(s)} | {s['vol'] * 100:.1f}% | {s['beta']:+.2f} | {corr(r, P.SPY):+.2f} | {tstat(r):+.2f} | "
              f"{fmt(st(r, None, '2016'))} | {fmt(st(r, '2017', None))} |")
    hb, hs_ = S[("All 68", "_hb")], S[("All 68", "_hs")]
    print(f"\nLS-BETA short notional: median {statistics.median(hb.values()):.2f} (range {min(hb.values()):.2f}-{max(hb.values()):.2f}); "
          f"risk-on months median {statistics.median(v for m, v in hb.items() if SIDE[m] == 2):.2f}, "
          f"risk-off {statistics.median(v for m, v in hb.items() if SIDE[m] == 0):.2f}. "
          f"LS-SPY short notional median {statistics.median(hs_.values()):.2f}.")

    print("\n## 2. The pass rules\n")
    print("| Book | Return >0 in A1, A2, B1, B2 | NEW44 | t all 68 | Sharpe vs control: A1, A2, B1, B2 | Passes |\n|---|---|---|---|---|---|")
    verdict = {}
    for k, ctrl in (("LS-DOLLAR", "STATIC H-L"), ("LS-BETA", "STATIC H-L"), ("LS-SPY", "MIX-SPY")):
        cells = [(h, lo, hi) for h in ("A", "B") for lo, hi in ((None, "2016"), ("2017", None))]
        rets = [st(S[(h, k)], lo, hi)["cagr"] for h, lo, hi in cells]
        vs = [(st(S[(h, k)], lo, hi)["sharpe"], st(S[(h, ctrl)], lo, hi)["sharpe"]) for h, lo, hi in cells]
        nw, t = st(S[("NEW44", k)])["cagr"], tstat(S[("All 68", k)])
        ok = all(x > 0 for x in rets) and nw > 0 and t >= 2 and all(a > b for a, b in vs)
        verdict[k] = ok
        print(f"| {k} (control {ctrl}) | " + ", ".join(f"{x * 100:+.1f}%" for x in rets) + f" | {nw * 100:+.1f}% | {t:+.2f} | "
              + ", ".join(f"{a:.2f} vs {b:.2f}" for a, b in vs) + f" | {'**yes**' if ok else 'no'} |")
    cells = []
    ok = True
    for un in ("A", "B", "NEW44"):
        for lo, hi in ((None, "2016"), ("2017", None)):
            a, b = st(S[(un, "130/30")], lo, hi)["sharpe"], st(S[(un, "GOLD SWITCH")], lo, hi)["sharpe"]
            ok &= a > b
            cells.append(f"{un} {'08-16' if hi else '17-26'} {a:.2f} vs {b:.2f}")
    verdict["130/30"] = ok
    print(f"| 130/30 (control GOLD SWITCH) | | | | " + ", ".join(cells) + f" | {'**yes**' if ok else 'no'} |")

    print("\n## 3. Every book in every universe (return / Sharpe / worst drawdown)\n")
    print("| Book | " + " | ".join(un for un, _ in U) + " |\n|---|" + "---|" * len(U))
    for k in order:
        print(f"| {k} | " + " | ".join(fmt(st(S[(un, k)])) for un, _ in U) + " |")

    print("\n## 4. By period, all 68 (return / Sharpe / worst drawdown)\n")
    PER = (("2008-2009", "2008", "2009"), ("2010-2016", "2010", "2016"), ("2017-2026", "2017", None))
    print("| Book | " + " | ".join(p[0] for p in PER) + " |\n|---|" + "---|" * len(PER))
    for k in order:
        print(f"| {k} | " + " | ".join(fmt(st(S[('All 68', k)], a, b)) for _, a, b in PER) + " |")

    print("\n## 5. Calendar years, all 68\n")
    yk = ["LS-DOLLAR", "LS-BETA", "LS-SPY", "130/30", "GOLD SWITCH", "STATIC H-L"]
    Y = {k: years(S[("All 68", k)]) for k in yk}
    Y["SPY"] = years(P.SPY)
    print("| Year | " + " | ".join(yk + ["SPY"]) + " |\n|---|" + "---|" * (len(yk) + 1))
    for y in sorted(Y["SPY"]):
        print(f"| {y} | " + " | ".join(f"{Y[k][y] * 100:+.1f}%" for k in yk + ["SPY"]) + " |")
    for k in ("LS-DOLLAR", "LS-BETA", "LS-SPY"):
        print(f"- {k}: positive in {sum(1 for v in Y[k].values() if v > 0)} of {len(Y[k])} years")

    print("\n## 6. The worst months, all 68\n")
    M = {k: monthly(S[("All 68", k)]) for k in ("LS-DOLLAR", "LS-BETA", "LS-SPY")}
    mp = monthly(P.SPY)
    print("| Book | Worst months (book ; SPY) |\n|---|---|")
    for k, mm in M.items():
        print(f"| {k} | " + "; ".join(f"{x} {mm[x] * 100:+.1f}% ({mp[x] * 100:+.1f}%)" for x in sorted(mm, key=mm.get)[:5]) + " |")

    print("\n## 8. POST-HOC (added after the first run): the timing part alone, day by day\n")
    p_on = sum(1 for m in MONTHS if SIDE[m] == 2) / len(MONTHS)
    k = 2 * p_on - 1
    print(f"Risk-on share p = {p_on:.3f}, so the static part of LS-DOLLAR is {k:.2f} x STATIC H-L.\n")
    print("| Timing part | Universe | Return a year | Sharpe | t | 2008-16 Sharpe | 2017-26 Sharpe |\n|---|---|---|---|---|---|---|")
    timing = {}
    for un, _ in U:
        for nm, a, b, kk in (("LS-DOLLAR minus static", "LS-DOLLAR", "STATIC H-L", k), ("LS-SPY minus MIX-SPY", "LS-SPY", "MIX-SPY", 1.0)):
            r = [x - kk * y for x, y in zip(S[(un, a)], S[(un, b)])]
            timing[(un, nm)] = r
            print(f"| {nm} | {un} | {st(r)['cagr'] * 100:+.1f}% | {st(r)['sharpe']:.2f} | {tstat(r):+.2f} | "
                  f"{st(r, None, '2016')['sharpe']:.2f} | {st(r, '2017', None)['sharpe']:.2f} |")
    print("\n## 7. Now\n")
    last = DAYS[-1]
    d_now = next(x for x in (RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    gs = RG.state_n("GOLD", d_now, 100)
    vols = sorted((v, t) for t in RS.ALL68 for v in [RG.vol_of(t, d_now)] if v is not None)
    k3 = round(len(vols) / 3)
    lo_now, hi_now = sorted(t for _, t in vols[:k3]), sorted(t for _, t in vols[-k3:])
    fav_now, oth_now = (hi_now, lo_now) if gs == "UP" else (lo_now, hi_now)
    bl = statistics.fmean(beta(t, d_now) for t in fav_now)
    bs = statistics.fmean(beta(t, d_now) for t in oth_now)
    hbn = min(2.0, max(0.5, bl / bs))
    print(f"- Purchase {d_now}: gold {gs} -> long the {'high' if gs == 'UP' else 'low'}-volatility third, short the "
          f"{'low' if gs == 'UP' else 'high'}-volatility third.")
    print(f"- Long ({len(fav_now)}; beta {bl:.2f}): {', '.join(fav_now)}")
    print(f"- Short ({len(oth_now)}; beta {bs:.2f}): {', '.join(oth_now)}")
    print(f"- Notionals: LS-DOLLAR 100/100; LS-BETA 100/{hbn * 100:.0f}; LS-SPY 100 long, SPY short {min(1.5, max(0.3, bl)) * 100:.0f}; "
          f"130/30 130/30.")

    if json_path:
        week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
        keep = [j for j in range(NDAYS) if j == 0 or j == NDAYS - 1 or week[j] != week[j + 1]]
        curves = {}
        for k in ("LS-DOLLAR", "LS-BETA", "LS-SPY", "130/30", "STATIC H-L", "GOLD SWITCH", "SPY"):
            r = P.SPY if k == "SPY" else S[("All 68", k)]
            v, pk, eq, dd = 1.0, 1.0, [], []
            for j, x in enumerate(r):
                v *= 1 + (x if j else 0.0)
                pk = max(pk, v)
                eq.append(v)
                dd.append(v / pk - 1)
            curves[k] = {"eq": [round(eq[j], 4) for j in keep], "dd": [round(dd[j], 3) for j in keep]}
        rd = lambda s: {a: round(b, 4) for a, b in s.items()}
        stats = {f"{un}|{k}": {"full": rd(st(S[(un, k)])), "a": rd(st(S[(un, k)], None, "2016")), "b": rd(st(S[(un, k)], "2017", None))}
                 for un, _ in U for k in order}
        stats["All 68|SPY"] = {"full": rd(st(P.SPY)), "a": rd(st(P.SPY, None, "2016")), "b": rd(st(P.SPY, "2017", None))}
        extra = {k: {"t": round(tstat(S[("All 68", k)]), 2), "corr": round(corr(S[("All 68", k)], P.SPY), 2)} for k in order}
        periods = {k: {nm: rd(st(S[("All 68", k)], a, b)) for nm, a, b in PER} for k in order}
        out = {"dates": [DAYS[j] for j in keep], "curves": curves, "stats": stats, "extra": extra, "periods": periods,
               "years": {k: {y: round(v, 4) for y, v in Y[k].items()} for k in Y}, "verdict": verdict, "end": DAYS[-1],
               "regime": [[B.ENTRY[m], SIDE[m]] for m in MONTHS],
               "now": {"date": d_now, "state": gs, "long": fav_now, "short": oth_now, "beta_long": round(bl, 2),
                       "beta_short": round(bs, 2), "h_beta": round(hbn, 2), "h_spy": round(min(1.5, max(0.3, bl)), 2)}}
        with open(json_path, "w") as fh:
            json.dump(out, fh, separators=(",", ":"))


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[args.index("--json") + 1] if "--json" in args else None)
