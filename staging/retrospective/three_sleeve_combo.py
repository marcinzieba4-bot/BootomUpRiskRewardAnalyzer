#!/usr/bin/env python3
"""
HINDSIGHT: THREE-SLEEVE COMBO, a third in each of three sleeves on the 68 US stocks, monthly, with the 10% stop:
- the gold volatility switch (GOLD_SWITCH.md);
- the dollar momentum switch (DOLLAR_GOLD_COMBO.md);
- the lowest Ratio B third (RB_GOLD_COMBO.md's post-hoc RB-LOW).
Prints the tables quoted in staging/retrospective/THREE_SLEEVE_COMBO.md.

FIXED in this docstring on 2026-12-06, before the first run; every book is printed.

THE STRATEGY
- Universe, timing, regimes, the stop (FIX10) and costs (0.10% of turnover, two trades per stop): as
  dollar_gold_combo.py.
- GOLD SLEEVE (1/3): gold above its 100-day average, the third with the highest 252-day volatility; below it, the
  lowest.
- DOLLAR SLEEVE (1/3): the dollar index below its 100-day average, the third with the best total return from 26 to 4
  weeks before the decision day (winners); above it, the worst third (losers).
- RATIO B SLEEVE (1/3): every month, the third with the lowest Ratio B at the month's first as-of date. Ranked with
  ratio_b_basket.py's rank_key; no regime.
- Cohorts: each sleeve holds its last three monthly picks equally, so each monthly pick is a ninth of the money.
  Names no longer listed are dropped, and each sleeve is renormalized.

THE COMPARISONS
- THREE MIX FIX10, the static control, every month: the gold and dollar sleeves' average holdings
  (dollar_gold_combo.py's mix), with the Ratio B sleeve as it is.
- EQUAL FIX10.
- COMBO FIX10: the two-sleeve dollar-gold combo, half gold and half dollar.
- Shown, not chosen among:
  - RB-LOW COMBO: half gold, half Ratio B.
  - Each sleeve alone.
  - GOLD-HEAVY: 50% gold, 25% dollar, 25% Ratio B.
  - CORE + THREE: half EQUAL, half THREE.
  - THREE without the stop, EQUAL without the stop, and SPY.

THE PASS RULE (dollar_gold_combo.py's)
THREE, with the stop, passes if:
- its Sharpe beats both EQUAL FIX10's and THREE MIX FIX10's in 2008-2016 and in 2017-2026, on the stock halves A and
  B, on NEW44 and on all 68; AND
- its worst drawdown on all 68 is no deeper than EQUAL FIX10's.

THE QUESTION ASKED
Does the third sleeve add anything? Answered by THREE's Sharpe against COMBO's in both halves on the four sets of
stocks. Also printed: the three sleeves' monthly excess correlations.

ROBUSTNESS (shown):
- both averages at 50 and 200 days;
- momentum over 13-4 and 52-4 weeks;
- one-month picks;
- costs 0.20%;
- the stop at 15%.

NOW: the target for the next purchase.

In sample: the dollar sleeve was found on 2008-2026, and the Ratio B sleeve was picked after RB_GOLD_COMBO.md's run.
Gold's direction was chosen on 2008-2016 alone. Every month from 2026-12-06 is a true test. Labels only: nothing here
may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/three_sleeve_combo.py                  # every table
    python3 staging/retrospective/three_sleeve_combo.py --json out.json  # also the chart data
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
    import dollar_gold_combo as DG  # noqa: E402
    import rb_gold_combo as RBG     # noqa: E402
RG, RS, B, P = DG.RG, DG.RS, DG.B, DG.P
X = B.X
MONTHS, DAYS, NDAYS, UNIVERSES = DG.MONTHS, DG.DAYS, DG.NDAYS, DG.UNIVERSES
st, fmt, cohorts = DG.st, DG.fmt, DG.cohorts
PER = (("2008-2009", "2008", "2009"), ("2010-2016", "2010", "2016"), ("2017-2026", "2017", None), ("2010-2026", "2010", None))


def mixw(parts):
    """parts: [(W, share)] -> monthly weights."""
    out = {}
    for m in MONTHS:
        w = {}
        for W, a in parts:
            for t, x in W[m].items():
                w[t] = w.get(t, 0) + a * x
        out[m] = w
    return out


def sleeves(u, n=100, back=182, H=3):
    """(dollar, gold, ratio b) monthly weights, and the dollar and gold states."""
    D, G, ds, gs = DG.halves(u, n, back, H)
    R = cohorts({m: RBG.rb_third(B.FIRST[m], DG.listed(m, u), False) for m in MONTHS}, u, H)
    return D, G, R, ds, gs


def static_sleeves(u, ds, gs, back=182, H=3):
    """The dollar and gold sleeves' static controls (their average shares of the two thirds, every month)."""
    pd = sum(1 for m in MONTHS if ds[m] == "DOWN") / len(MONTHS)
    pg = sum(1 for m in MONTHS if gs[m] == "UP") / len(MONTHS)
    dp, gp = {}, {}
    for m in MONTHS:
        names, d, eq = DG.listed(m, u), DG.DEC[m], RS.equal(m, u)
        for target, sc, share in ((dp, lambda t: DG.momentum(t, d, back), pd), (gp, lambda t: RG.vol_of(t, d), pg)):
            w = {}
            for p, x in ((DG.third(names, sc, True), share), (DG.third(names, sc, False), 1 - share)):
                for t, y in (p or eq).items():
                    w[t] = w.get(t, 0) + x * y
            target[m] = w
    return cohorts(dp, u, H), cohorts(gp, u, H)


def main(json_path=None):
    print("HINDSIGHT (see the docstring: the dollar and Ratio B sleeves are in sample; gold's direction was chosen on 2008-16).")
    print(f"Days {DAYS[0]} to {DAYS[-1]}; formations {MONTHS[0]} to {MONTHS[-1]}; after costs.\n")
    S, W, TURN = {}, {}, {}
    third = 1 / 3
    for un, u in UNIVERSES:
        D, G, R, ds, gs = sleeves(u)
        Dm, Gm = static_sleeves(u, ds, gs)
        W[(un, "THREE")] = mixw([(D, third), (G, third), (R, third)])
        W[(un, "MIX")] = mixw([(Dm, third), (Gm, third), (R, third)])
        W[(un, "EQUAL")] = {m: RS.equal(m, u) for m in MONTHS}
        W[(un, "COMBO")] = mixw([(D, 0.5), (G, 0.5)])
        for k, lab in (("THREE", "THREE FIX10"), ("MIX", "THREE MIX FIX10"), ("EQUAL", "EQUAL FIX10"), ("COMBO", "COMBO FIX10")):
            S[(un, lab)] = RS.daily(W[(un, k)], "FIX10")
        if un == "All 68":
            DS, GS = ds, gs
            for k, Wk in (("GOLD SLEEVE FIX10", G), ("DOLLAR SLEEVE FIX10", D), ("RATIO B SLEEVE FIX10", R),
                          ("RB-LOW COMBO FIX10", mixw([(G, 0.5), (R, 0.5)])),
                          ("GOLD-HEAVY FIX10", mixw([(G, 0.5), (D, 0.25), (R, 0.25)])),
                          ("CORE + THREE FIX10", mixw([(W[(un, "EQUAL")], 0.5), (W[(un, "THREE")], 0.5)]))):
                S[(un, k)] = RS.daily(Wk, "FIX10")
                W[(un, k)] = Wk
            S[(un, "THREE, no stop")] = RS.daily(W[(un, "THREE")], "NONE")
            S[(un, "EQUAL")] = RS.daily(W[(un, "EQUAL")], "NONE")
    for k in ("THREE", "COMBO", "MIX", "EQUAL"):
        TURN[k] = DG.turnover(W[("All 68", k)])
    TURN["RATIO B SLEEVE"] = DG.turnover(W[("All 68", "RATIO B SLEEVE FIX10")])

    print("## 1. The backtest, all 68 (return / Sharpe / worst drawdown; volatility; beta; 2008-16 ; 2017-26)\n")
    print("| Book | Result | Volatility | Beta | 2008-16 | 2017-26 |\n|---|---|---|---|---|---|")
    order = ["THREE FIX10", "THREE MIX FIX10", "COMBO FIX10", "EQUAL FIX10", "RB-LOW COMBO FIX10", "GOLD-HEAVY FIX10",
             "GOLD SLEEVE FIX10", "DOLLAR SLEEVE FIX10", "RATIO B SLEEVE FIX10", "CORE + THREE FIX10", "THREE, no stop", "EQUAL"]
    for k in order + ["SPY"]:
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        s, a, b = st(r), st(r, None, "2016"), st(r, "2017", None)
        print(f"| {k} | {fmt(s)} | {s['vol'] * 100:.1f}% | {s['beta']:.2f} | {fmt(a)} | {fmt(b)} |")
    print("\nBy period (return / Sharpe / worst drawdown):\n")
    print("| Book | " + " | ".join(p[0] for p in PER) + " |\n|---|" + "---|" * len(PER))
    for k in ("THREE FIX10", "THREE MIX FIX10", "COMBO FIX10", "EQUAL FIX10", "SPY"):
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        print(f"| {k} | " + " | ".join(fmt(st(r, a, b)) for _, a, b in PER) + " |")
    me = DG.monthly(S[("All 68", "EQUAL FIX10")])
    ex = {k: DG.monthly(S[("All 68", f"{k} SLEEVE FIX10")]) for k in ("GOLD", "DOLLAR", "RATIO B")}
    ks = sorted(me)
    xs = {k: [v[m] - me[m] for m in ks] for k, v in ex.items()}
    CORR = {f"{a}|{b}": statistics.correlation(xs[a], xs[b]) for a, b in (("GOLD", "DOLLAR"), ("GOLD", "RATIO B"), ("DOLLAR", "RATIO B"))}
    print("\nMonthly correlation of the sleeves' excess over EQUAL FIX10: " + "; ".join(f"{k.replace('|', ' with ')} {v:+.2f}" for k, v in CORR.items()))
    print("One-way turnover a year: " + ", ".join(f"{k} {v * 100:.0f}%" for k, v in TURN.items()))

    print("\n## 2. The pass rule: Sharpe with the stop, THREE against EQUAL FIX10 and THREE MIX FIX10\n")
    print("| Stocks | 2008-16: three / equal / mix | 2017-26: three / equal / mix | Worst drawdown: three / equal | Passes |\n|---|---|---|---|---|")
    ok_all = True
    for un, _ in UNIVERSES:
        cells, ok = [], True
        for lo, hi in ((None, "2016"), ("2017", None)):
            x, e, mx = (st(S[(un, k)], lo, hi)["sharpe"] for k in ("THREE FIX10", "EQUAL FIX10", "THREE MIX FIX10"))
            ok &= x > e and x > mx
            cells.append(f"{x:.2f} / {e:.2f} / {mx:.2f}")
        dx, de = st(S[(un, "THREE FIX10")])["mdd"], st(S[(un, "EQUAL FIX10")])["mdd"]
        if un == "All 68":
            ok &= dx >= de
        ok_all &= ok
        print(f"| {un} | {cells[0]} | {cells[1]} | {dx * 100:.0f}% / {de * 100:.0f}% | {'**yes**' if ok else 'no'} |")
    print(f"\nPasses (every set of stocks in both halves, and the drawdown on all 68): {'YES' if ok_all else 'NO'}")

    print("\n## 3. Does the third sleeve add anything? THREE against the two-sleeve COMBO (Sharpe with the stop)\n")
    print("| Stocks | 2008-16: three / combo | 2017-26: three / combo | Full: three ; combo |\n|---|---|---|---|")
    wins = 0
    for un, _ in UNIVERSES:
        a = [st(S[(un, "THREE FIX10")], lo, hi)["sharpe"] for lo, hi in ((None, "2016"), ("2017", None))]
        b = [st(S[(un, "COMBO FIX10")], lo, hi)["sharpe"] for lo, hi in ((None, "2016"), ("2017", None))]
        wins += sum(x > y for x, y in zip(a, b))
        print(f"| {un} | {a[0]:.2f} / {b[0]:.2f} | {a[1]:.2f} / {b[1]:.2f} | {fmt(st(S[(un, 'THREE FIX10')]))} ; {fmt(st(S[(un, 'COMBO FIX10')]))} |")
    print(f"\nTHREE ahead of COMBO in {wins} of 8 cells.")

    print("\n## 4. Robustness, all 68 (THREE with the stop unless stated; full / Sharpe 2008-16 ; 2017-26)\n")
    print("| Variant | Result | Sharpe 2008-16 ; 2017-26 | Beats EQUAL FIX10's Sharpe in both halves |\n|---|---|---|---|")
    e1, e2 = st(S[("All 68", "EQUAL FIX10")], None, "2016")["sharpe"], st(S[("All 68", "EQUAL FIX10")], "2017", None)["sharpe"]
    ROB, u = [], RS.ALL68

    def rob(label, r):
        a, b = st(r, None, "2016")["sharpe"], st(r, "2017", None)["sharpe"]
        ROB.append({"label": label, "full": st(r), "a": a, "b": b, "ok": a > e1 and b > e2})
        print(f"| {label} | {fmt(st(r))} | {a:.2f} ; {b:.2f} | {'yes' if a > e1 and b > e2 else 'no'} |")

    def three(**kw):
        D, G, R, _, _ = sleeves(u, **kw)
        return mixw([(D, third), (G, third), (R, third)])
    rob("As fixed", S[("All 68", "THREE FIX10")])
    for n in (50, 200):
        rob(f"Both averages at {n} days", RS.daily(three(n=n), "FIX10"))
    for back, lab in ((91, "13"), (364, "52")):
        rob(f"Momentum over {lab}-4 weeks", RS.daily(three(back=back), "FIX10"))
    rob("One-month picks, no cohorts", RS.daily(three(H=1), "FIX10"))
    rob("Costs 0.20%", DG.daily_cost(W[("All 68", "THREE")], "FIX10", 0.002))
    rob("Stop at 15%", RS.daily(W[("All 68", "THREE")], "FIX15"))

    print("\n## 5. Calendar years, all 68\n")
    keys = ["THREE FIX10", "COMBO FIX10", "THREE MIX FIX10", "EQUAL FIX10"]
    Y = {k: DG.years(S[("All 68", k)]) for k in keys}
    Y["SPY"] = DG.years(P.SPY)
    print("| Year | THREE | COMBO | THREE MIX | EQUAL FIX10 | SPY | THREE - EQUAL FIX10 |\n|---|---|---|---|---|---|---|")
    ahead = 0
    for y in sorted(Y["THREE FIX10"]):
        dlt = Y["THREE FIX10"][y] - Y["EQUAL FIX10"][y]
        ahead += dlt > 0
        print(f"| {y} | " + " | ".join(f"{Y[k][y] * 100:+.1f}%" for k in keys + ["SPY"]) + f" | {dlt * 100:+.1f}pp |")
    print(f"\nAhead of EQUAL FIX10 in {ahead} of {len(Y['THREE FIX10'])} calendar years.")
    mt, mp = DG.monthly(S[("All 68", "THREE FIX10")]), DG.monthly(P.SPY)
    print("\nThe worst months: " + "; ".join(f"{k} {mt[k] * 100:+.1f}% (EQUAL FIX10 {me[k] * 100:+.1f}%, SPY {mp[k] * 100:+.1f}%)"
                                          for k in sorted(mt, key=mt.get)[:6]))

    print("\n## 6. Now\n")
    last = DAYS[-1]
    d_now = next(x for x in (RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    names_now = [t for t in RS.ALL68 if DG.level_before(t, d_now)]
    hist = {}
    for r in sorted(X.R, key=lambda r: r["as_of"]):
        hist.setdefault(r["ticker"], []).append(r["as_of"])

    def rows_before(d, month):
        out = dict(B.FIRST.get(month, {}))
        for t in names_now:
            if t not in out:
                ds_ = [x for x in hist.get(t, []) if x < d]
                if ds_:
                    a = json.load(open(os.path.join(X.ROOT, X.SERIES[t], ds_[-1], "analysis.json")))
                    out[t] = {"ticker": t, "as_of": ds_[-1], "rb": a["metrics"]["ratio_b"],
                              "up": a["metrics"]["scenarios"]["BULL"]["price"] / a["price"] - 1}
        return out
    spy_days = B.IDX["SPY"][0]
    rows_out, target = [], {}
    for back_m in (2, 1, 0):
        y, mo = int(d_now[:4]), int(d_now[5:7]) - back_m
        while mo < 1:
            y, mo = y - 1, mo + 12
        lab = f"{y}-{mo:02d}"
        if back_m == 0:
            d = d_now
        elif lab in DG.DEC:
            d = DG.DEC[lab]
        elif B.FIRST.get(lab):                      # the engine's rule: the day before the entry after the month's first as-of dates
            formed = max(r["as_of"] for r in B.FIRST[lab].values())
            d = RG.plus(next(x for x in spy_days if x > formed), -1)
        else:
            d = RG.plus(next(x for x in spy_days if x[:7] == lab), -1)
        dp, dst = DG.dollar_pick(None, u, d=d, names=names_now)
        gp, gst = DG.gold_pick(None, u, d=d, names=names_now)
        rp = RBG.rb_third(rows_before(d, lab if back_m else "none"), names_now, False)
        rows_out.append([lab, d, dst, gst, sorted(dp or {}), sorted(gp or {}), sorted(rp or {})])
        for p in (dp, gp, rp):
            for t, x in (p or {t: 1 / len(names_now) for t in names_now}).items():
                target[t] = target.get(t, 0) + x / 9
    LEVELS = {}
    for k in ("USD", "GOLD"):
        keys_, closes = (RG.DK, RG.DXY) if k == "USD" else (RG.GK, RG.GOLD)
        i = RG.bisect.bisect_left(keys_, d_now) - 1
        avg = statistics.fmean(closes[keys_[j]] for j in range(i - 99, i + 1))
        LEVELS[k] = {"close": round(closes[keys_[i]], 2), "day": keys_[i], "avg": round(avg, 2),
                     "dist": closes[keys_[i]] / avg - 1, "state": RG.state_n(k, d_now, 100)}
        print(f"- {'Dollar index' if k == 'USD' else 'Gold'} {closes[keys_[i]]:.2f} on {keys_[i]} against its 100-day average "
              f"{avg:.2f} ({(closes[keys_[i]] / avg - 1) * 100:+.1f}%): {LEVELS[k]['state']}")
    print("\n| Formation | Decision day | Dollar | Gold | Dollar sleeve's third | Gold sleeve's third | Ratio B sleeve's third |\n|---|---|---|---|---|---|---|")
    for lab, d, dst, gst, dn, gn, rn in rows_out:
        print(f"| {lab} | {d} | {dst} ({'winners' if dst == 'DOWN' else 'losers'}) | {gst} ({'volatile' if gst == 'UP' else 'calm'}) | "
              f"{', '.join(dn)} | {', '.join(gn)} | {', '.join(rn)} |")
    tgt = sorted(target.items(), key=lambda x: (-x[1], x[0]))
    groups = {}
    for t, x in tgt:
        groups.setdefault(round(x * 100, 1), []).append(t)
    print(f"\nTarget for the purchase on {d_now} ({len(tgt)} names; each monthly pick a ninth of the money; 10% stop on each):\n")
    print("| Weight | Names |\n|---|---|")
    for w in sorted(groups, reverse=True):
        print(f"| {w:.1f}% each | {', '.join(groups[w])} |")

    if json_path:
        week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
        keep = [j for j in range(NDAYS) if j == 0 or j == NDAYS - 1 or week[j] != week[j + 1]]
        curves = {}
        for k in ("THREE FIX10", "THREE MIX FIX10", "COMBO FIX10", "EQUAL FIX10", "SPY"):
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
                            for k in ("THREE FIX10", "THREE MIX FIX10", "COMBO FIX10", "EQUAL FIX10", "GOLD SLEEVE FIX10",
                                      "DOLLAR SLEEVE FIX10", "RATIO B SLEEVE FIX10", "SPY")}
        out = {"dates": [DAYS[j] for j in keep], "curves": curves, "stats": stats, "years": Y,
               "regime": [[B.ENTRY[m], DS[m], GS[m]] for m in MONTHS], "end": DAYS[-1], "robust": ROB,
               "turnover": TURN, "passes": ok_all, "corr": CORR, "wins_vs_combo": wins,
               "now": {"date": d_now, "rows": rows_out, "target": tgt, "levels": LEVELS}}
        with open(json_path, "w") as fh:
            json.dump(out, fh)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[args.index("--json") + 1] if "--json" in args else None)
