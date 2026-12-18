#!/usr/bin/env python3
"""
HINDSIGHT: GOLD SWITCH, a regime switch between the high- and low-volatility thirds of the 68 US stocks, keyed on
gold's trend. The rule comes from REGIME_SELECT.md's post-hoc Part 3. It is in sample except as stated below. Prints
the tables quoted in staging/retrospective/GOLD_SWITCH.md.

THE STRATEGY (fixed in this docstring on 2026-12-06, before the first run)
- Universe: the 68 US stocks (RETRO_UNIVERSE=wide), each month the names listed at the month's first as-of date.
- Timing: the engine's calendar. Each month's book is bought at the close after the month's first as-of date and held
  to the next month's purchase.
- Signal: the gold futures close (Yahoo GC=F) against its 100-day average, read from closes before the purchase
  (regime_select.py's GOLD state).
  - Gold ABOVE its average (RISK-ON): hold the third of the names with the HIGHEST 252-day volatility.
  - Gold BELOW its average (RISK-OFF): hold the third with the LOWEST.
  - Volatility is 252 days of each name's total-return index before the decision day. Names are equal weight within
    the third.
- Stop: each position is sold if it falls 10% below its purchase price (combo_risk.py's FIX10). The cash earns 0% until
  the next month.
- Costs: 0.10% of turnover, plus two trades for each stop.

THE COMPARISONS (fixed with it)
- EQUAL FIX10: equal weight of all listed names with the same stop. The robust book of ROBUST_SEARCH.md.
- MIX FIX10: the switch's average holdings, held every month (regime_select.py's mix_weights). The switch spends 62%
  of months risk-on, so this is 62% in the high third and 38% in the low third, every month. A switch adds value only
  if it beats this.
- ALWAYS HIGH FIX10 and ALWAYS LOW FIX10: one third, always.
- SPY.
- Variants, shown and not chosen among:
  - BOTH FIX10: hold a third only when gold and the dollar index (DX-Y.NYB vs its 100-day average) agree, else equal
    weight.
  - CORE + SWITCH FIX10: half EQUAL, half the switch, every month.
  - WALK-FORWARD FIX10: regime_select.py's H5 SWITCH-GOLD, which learns the direction from past months only.
  - GOLD SWITCH without the stop.
- Robustness: gold's average at 50, 100, 150 and 200 days.

THE PASS RULE (fixed with it)
The switch passes if, with the stop:
- its Sharpe beats both EQUAL FIX10's and MIX FIX10's in 2008-2016 and in 2017-2026, on robust_search.py's stock
  halves A and B and on the 44 newer stocks (NEW44); AND
- its worst drawdown on all 68 is shallower than EQUAL FIX10's.

WHAT IS AND IS NOT OUT OF SAMPLE
- REGIME_SELECT.md's H3 chose gold, with high volatility when gold is up, from 2008-2016 alone. Its 2017-2026 was not
  used for that choice.
- The 100-day average, the volatility thirds and the stop were set after seeing the full 2008-2026 map. They are in
  sample.
- From 2026-12-06 every month is a true test.

Labels only: nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one
rule"). Reads only.

    python3 staging/retrospective/gold_switch.py                  # every table
    python3 staging/retrospective/gold_switch.py --json out.json  # also the chart data
"""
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


def gold_pick(n=100):
    cache = {}

    def pick(m):
        if m not in cache:
            cache[m] = {"UP": 2, "DOWN": 0}.get(RG.state_n("GOLD", RG.PAST[RG.LIVE_I[m]][1], n))
        return cache[m]
    return pick


def both_pick(m):
    d = RG.PAST[RG.LIVE_I[m]][1]
    g, u = RG.state_n("GOLD", d, 100), RG.state_n("USD", d, 100)
    return 2 if (g, u) == ("UP", "DOWN") else 0 if (g, u) == ("DOWN", "UP") else None


def walk_forward_pick(u):
    """regime_select.py's H5 SWITCH-GOLD: high third if HIGH minus LOW was larger in past same-state months."""
    hl = []
    for i, (lab, d, rets, live) in enumerate(RG.PAST):
        lo, _, hi = RG.thirds(i, u)
        a, b = [rets[t] for t in hi], [rets[t] for t in lo]
        hl.append(statistics.fmean(a) - statistics.fmean(b) if a and b else None)
    out = {}
    for m in MONTHS:
        i, s0 = RG.LIVE_I[m], RG.STATE[m]["GOLD"]
        other = "DOWN" if s0 == "UP" else "UP"
        same = [hl[k] for k in range(i) if RG.STATE[RG.PAST[k][0]]["GOLD"] == s0 and hl[k] is not None]
        oth = [hl[k] for k in range(i) if RG.STATE[RG.PAST[k][0]]["GOLD"] == other and hl[k] is not None]
        out[m] = None if s0 is None or len(same) < 12 or len(oth) < 12 else 2 if statistics.fmean(same) > statistics.fmean(oth) else 0
    return lambda m: out[m]


def book(pick, u):
    ch = RG.third_book(pick)
    return {m: ch(m, u) for m in MONTHS}


def blend(W1, W2, a=0.5):
    out = {}
    for m in MONTHS:
        w = {t: a * x for t, x in W1[m].items()}
        for t, x in W2[m].items():
            w[t] = w.get(t, 0) + (1 - a) * x
        out[m] = w
    return out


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


def main(json_path=None):
    print("HINDSIGHT (see the docstring: gold's direction was chosen on 2008-16 alone; the rest is in sample).")
    print(f"Days {DAYS[0]} to {DAYS[-1]}; formations {MONTHS[0]} to {MONTHS[-1]}; after costs.\n")
    gp = gold_pick(100)
    S, W, TURN = {}, {}, {}
    for un, u in UNIVERSES:
        W[(un, "GOLD SWITCH")] = book(gp, u)
        W[(un, "MIX")] = RG.mix_weights(gp, u)
        W[(un, "EQUAL")] = {m: RS.equal(m, u) for m in MONTHS}
        W[(un, "BOTH")] = book(both_pick, u)
        W[(un, "CORE + SWITCH")] = blend(W[(un, "EQUAL")], W[(un, "GOLD SWITCH")])
        S[(un, "GOLD SWITCH")] = RS.daily(W[(un, "GOLD SWITCH")], "FIX10")
        S[(un, "MIX FIX10")] = RS.daily(W[(un, "MIX")], "FIX10")
        S[(un, "EQUAL FIX10")] = RS.daily(W[(un, "EQUAL")], "FIX10")
        S[(un, "BOTH FIX10")] = RS.daily(W[(un, "BOTH")], "FIX10")
        S[(un, "CORE + SWITCH FIX10")] = RS.daily(W[(un, "CORE + SWITCH")], "FIX10")
    u = RS.ALL68
    W[("All 68", "ALWAYS HIGH")] = book(lambda m: 2, u)
    W[("All 68", "ALWAYS LOW")] = book(lambda m: 0, u)
    W[("All 68", "WALK-FORWARD")] = book(walk_forward_pick(u), u)
    S[("All 68", "GOLD SWITCH, no stop")] = RS.daily(W[("All 68", "GOLD SWITCH")], "NONE")
    S[("All 68", "EQUAL")] = RS.daily(W[("All 68", "EQUAL")], "NONE")
    S[("All 68", "ALWAYS HIGH FIX10")] = RS.daily(W[("All 68", "ALWAYS HIGH")], "FIX10")
    S[("All 68", "ALWAYS LOW FIX10")] = RS.daily(W[("All 68", "ALWAYS LOW")], "FIX10")
    S[("All 68", "WALK-FORWARD FIX10")] = RS.daily(W[("All 68", "WALK-FORWARD")], "FIX10")
    for k in ("GOLD SWITCH", "MIX", "EQUAL", "ALWAYS HIGH", "BOTH", "CORE + SWITCH"):
        TURN[k] = turnover(W[("All 68", k)])
    picks = [gp(m) for m in MONTHS]
    switches = sum(1 for a, b in zip(picks, picks[1:]) if a != b)

    print("## 1. The backtest, all 68 (return / Sharpe / worst drawdown; volatility; beta; Sharpe 2008-16 ; 2017-26)\n")
    print("| Book | Result | Volatility | Beta | 2008-16 | 2017-26 |\n|---|---|---|---|---|---|")
    order = ["GOLD SWITCH", "MIX FIX10", "EQUAL FIX10", "ALWAYS HIGH FIX10", "ALWAYS LOW FIX10", "BOTH FIX10",
             "CORE + SWITCH FIX10", "WALK-FORWARD FIX10", "GOLD SWITCH, no stop", "EQUAL"]
    for k in order + ["SPY"]:
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        s, a, b = st(r), st(r, None, "2016"), st(r, "2017", None)
        print(f"| {k} | {fmt(s)} | {s['vol'] * 100:.1f}% | {s['beta']:.2f} | {fmt(a)} | {fmt(b)} |")
    print("\nBy period, added after the first run (return / Sharpe / worst drawdown):\n")
    PER = (("2008-2009", "2008", "2009"), ("2010-2016", "2010", "2016"), ("2017-2026", "2017", None), ("2010-2026", "2010", None))
    print("| Book | " + " | ".join(p[0] for p in PER) + " |\n|---|" + "---|" * len(PER))
    for k in ("GOLD SWITCH", "MIX FIX10", "EQUAL FIX10", "ALWAYS HIGH FIX10", "SPY"):
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        print(f"| {k} | " + " | ".join(fmt(st(r, a, b)) for _, a, b in PER) + " |")
    print(f"\nRisk-on (the high third) in {picks.count(2)} of {len(MONTHS)} months; {switches} switches. One-way "
          "turnover a year: " + ", ".join(f"{k} {v * 100:.0f}%" for k, v in TURN.items()))

    print("\n## 2. The pass rule: Sharpe with the stop, GOLD SWITCH against EQUAL FIX10 and MIX FIX10\n")
    print("| Stocks | 2008-16: switch / equal / mix | 2017-26: switch / equal / mix | Worst drawdown: switch / equal | Passes |\n|---|---|---|---|---|")
    ok_all = True
    for un, _ in UNIVERSES:
        cells, ok = [], True
        for lo, hi in ((None, "2016"), ("2017", None)):
            x, e, mx = (st(S[(un, k)], lo, hi)["sharpe"] for k in ("GOLD SWITCH", "EQUAL FIX10", "MIX FIX10"))
            ok &= x > e and x > mx
            cells.append(f"{x:.2f} / {e:.2f} / {mx:.2f}")
        dx, de = st(S[(un, "GOLD SWITCH")])["mdd"], st(S[(un, "EQUAL FIX10")])["mdd"]
        if un == "All 68":
            ok &= dx > de
        else:
            ok_all &= ok
        if un == "All 68":
            ok_all &= ok
        print(f"| {un} | {cells[0]} | {cells[1]} | {dx * 100:.0f}% / {de * 100:.0f}% | {'**yes**' if ok else 'no'} |")
    print(f"\nPasses (A, B and NEW44 in both halves, and the drawdown on all 68): {'YES' if ok_all else 'NO'}")

    print("\n## 3. Every book in every universe (return / Sharpe / worst drawdown)\n")
    print("| Book | " + " | ".join(un for un, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for k in ("GOLD SWITCH", "MIX FIX10", "EQUAL FIX10", "BOTH FIX10", "CORE + SWITCH FIX10"):
        print(f"| {k} | " + " | ".join(fmt(st(S[(un, k)])) for un, _ in UNIVERSES) + " |")

    print("\n## 4. Robustness: the length of gold's average (all 68, with the stop; Sharpe 2008-16 ; 2017-26)\n")
    print("| Average | Months risk-on | Switches | GOLD SWITCH | Its MIX | Beats its MIX and EQUAL FIX10 in both halves |\n|---|---|---|---|---|---|")
    e1, e2 = st(S[("All 68", "EQUAL FIX10")], None, "2016")["sharpe"], st(S[("All 68", "EQUAL FIX10")], "2017", None)["sharpe"]
    plateau = []
    for n in (50, 100, 150, 200):
        pk = gold_pick(n)
        r = S[("All 68", "GOLD SWITCH")] if n == 100 else RS.daily(book(pk, u), "FIX10")
        rm = S[("All 68", "MIX FIX10")] if n == 100 else RS.daily(RG.mix_weights(pk, u), "FIX10")
        a, b, ma, mb = st(r, None, "2016")["sharpe"], st(r, "2017", None)["sharpe"], st(rm, None, "2016")["sharpe"], st(rm, "2017", None)["sharpe"]
        ps = [pk(m) for m in MONTHS]
        ok = a > max(ma, e1) and b > max(mb, e2)
        plateau.append({"n": n, "on": ps.count(2), "switches": sum(1 for x, y in zip(ps, ps[1:]) if x != y),
                        "full": st(r), "a": a, "b": b, "ma": ma, "mb": mb, "ok": ok})
        print(f"| {n} days | {ps.count(2)} | {plateau[-1]['switches']} | {fmt(st(r))} ; {a:.2f} ; {b:.2f} | {ma:.2f} ; {mb:.2f} | {'yes' if ok else 'no'} |")

    print("\n## 5. Calendar years, all 68\n")
    keys = ["GOLD SWITCH", "MIX FIX10", "EQUAL FIX10"]
    Y = {k: years(S[("All 68", k)]) for k in keys}
    Y["SPY"] = years(P.SPY)
    reg = {}
    for m, p in zip(MONTHS, picks):
        reg.setdefault(m[:4], []).append(p)
    print("| Year | Months risk-on | GOLD SWITCH | MIX FIX10 | EQUAL FIX10 | SPY | Switch minus EQUAL FIX10 |\n|---|---|---|---|---|---|---|")
    ahead = 0
    for y in sorted(Y["GOLD SWITCH"]):
        dlt = Y["GOLD SWITCH"][y] - Y["EQUAL FIX10"][y]
        ahead += dlt > 0
        print(f"| {y} | {reg.get(y, []).count(2)} of {len(reg.get(y, []))} | " + " | ".join(f"{Y[k][y] * 100:+.1f}%" for k in keys + ["SPY"])
              + f" | {dlt * 100:+.1f}pp |")
    print(f"\nAhead of EQUAL FIX10 in {ahead} of {len(Y['GOLD SWITCH'])} calendar years.")

    print("\n## 6. The worst months\n")
    ms, me, mp = monthly(S[("All 68", "GOLD SWITCH")]), monthly(S[("All 68", "EQUAL FIX10")]), monthly(P.SPY)
    def held(k):
        m = max(x for x in MONTHS if B.ENTRY[x] <= k + "-15")
        return {2: "high", 0: "low"}[gp(m)]
    print("| Month | GOLD SWITCH | EQUAL FIX10 | SPY | Third held mid-month |\n|---|---|---|---|---|")
    for k in sorted(ms, key=ms.get)[:6]:
        print(f"| {k} | {ms[k] * 100:+.1f}% | {me[k] * 100:+.1f}% | {mp[k] * 100:+.1f}% | {held(k)} |")

    print("\n## 7. Now\n")
    last = DAYS[-1]
    d_now = next(x for x in (RG.plus(last, k) for k in range(1, 8))
                 if datetime.date.fromisoformat(x).weekday() < 5)
    gs = RG.state_n("GOLD", d_now, 100)
    i = RG.bisect.bisect_left(RG.GK, d_now) - 1
    avg = statistics.fmean(RG.GOLD[RG.GK[k]] for k in range(i - 99, i + 1))
    dist = RG.GOLD[RG.GK[i]] / avg - 1
    usd = RG.state_n("USD", d_now, 100)
    vols = sorted((v, t) for t in RS.ALL68 for v in [RG.vol_of(t, d_now)] if v is not None)
    k3 = round(len(vols) / 3)
    lo_now, hi_now = [t for _, t in vols[:k3]], [t for _, t in vols[-k3:]]
    hold_now = hi_now if gs == "UP" else lo_now
    hist = [(m, B.ENTRY[m], RG.STATE[m]["GOLD"]) for m in MONTHS[-12:]]
    print(f"- Next purchase {d_now}: gold {RG.GOLD[RG.GK[i]]:.1f} on {RG.GK[i]} against its 100-day average {avg:.1f} "
          f"({dist * 100:+.1f}%): {gs} -> {'RISK-ON, the high-volatility third' if gs == 'UP' else 'RISK-OFF, the low-volatility third'}.")
    print(f"- The dollar index is {usd} against its average (BOTH would {'agree' if (gs, usd) in (('UP', 'DOWN'), ('DOWN', 'UP')) else 'hold EQUAL'}).")
    print(f"- Holding ({len(hold_now)} names, {100 / len(hold_now):.2f}% each, 10% stop): {', '.join(sorted(hold_now))}")
    print(f"- The other third ({'low' if gs == 'UP' else 'high'} volatility): {', '.join(sorted(lo_now if gs == 'UP' else hi_now))}")
    print("- The last 12 formations: " + ", ".join(f"{m} {s}" for m, _, s in hist))

    if json_path:
        week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
        keep = [j for j in range(NDAYS) if j == 0 or j == NDAYS - 1 or week[j] != week[j + 1]]
        curves = {}
        for k in ("GOLD SWITCH", "MIX FIX10", "EQUAL FIX10", "ALWAYS HIGH FIX10", "SPY"):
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
                            for k in ("GOLD SWITCH", "MIX FIX10", "EQUAL FIX10", "ALWAYS HIGH FIX10", "SPY")}
        out = {"dates": [DAYS[j] for j in keep], "curves": curves, "stats": stats,
               "years": {k: Y[k] for k in Y}, "regime": [[B.ENTRY[m], gp(m)] for m in MONTHS], "end": DAYS[-1],
               "plateau": plateau, "eq_halves": [e1, e2], "turnover": TURN, "switches": switches, "passes": ok_all,
               "now": {"date": d_now, "gold": round(RG.GOLD[RG.GK[i]], 1), "gold_day": RG.GK[i], "avg": round(avg, 1),
                       "dist": dist, "state": gs, "usd": usd, "hold": sorted(hold_now),
                       "other": sorted(lo_now if gs == "UP" else hi_now)}}
        with open(json_path, "w") as fh:
            json.dump(out, fh)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[args.index("--json") + 1] if "--json" in args else None)
