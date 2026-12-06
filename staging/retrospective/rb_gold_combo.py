#!/usr/bin/env python3
"""
HINDSIGHT: RB-GOLD COMBO. DOLLAR_GOLD_COMBO.md's combo with Ratio B in place of momentum in the dollar half, on the 68
US stocks, monthly, with the 10% stop. Prints the tables quoted in staging/retrospective/RB_GOLD_COMBO.md.

FIXED in this docstring on 2026-12-06, before the first run; every book is printed.

THE STRATEGY
- Everything as dollar_gold_combo.py (the universe, timing, gold half, cohorts, stop and costs), except the dollar
  half's ranking.
- Ratio B is each name's analysis.json `metrics.ratio_b` at the month's first as-of date (ratio_b_basket.py's
  FIRST), the same reading the engine buys on. Names are ranked with ratio_b_basket.py's rank_key: lower Ratio B
  first, and above BULL (infinite) last, ordered by how far above BULL.
- The direct swap. High Ratio B (near or past BULL) is where recent winners sit; low (near or below BEAR) is where
  losers sit.
  - Dollar index below its 100-day average: the third with the HIGHEST Ratio B.
  - Above it: the third with the LOWEST Ratio B.

THE COMPARISONS
- RB-COMBO MIX FIX10, the static control: the dollar half's average shares of its two Ratio B thirds, every month,
  with the gold half's mix as in dollar_gold_combo.py.
- EQUAL FIX10.
- COMBO FIX10: dollar_gold_combo.py's momentum version.
- Shown, not chosen among:
  - RB-FLIP: the reverse mapping. Dollar below its average: the lowest Ratio B; above: the highest.
  - RB-LOW: always the lowest Ratio B third in the dollar half, with no dollar switch (Ratio B as value).
  - RB+MOM: the dollar half ranks by the mean of the momentum and Ratio B percentile ranks.
  - The dollar halves alone.
  - SPY.

THE PASS RULE (dollar_gold_combo.py's)
RB-COMBO, with the stop, passes if:
- its Sharpe beats both EQUAL FIX10's and RB-COMBO MIX FIX10's in 2008-2016 and 2017-2026, on the stock halves A and
  B, on NEW44 and on all 68; AND
- its worst drawdown on all 68 is no deeper than EQUAL FIX10's.

THE QUESTION ASKED
Is Ratio B a better dollar-half signal than momentum? Answered by RB-COMBO's Sharpe against COMBO's in both halves on
the four sets of stocks. Also printed: the mean monthly rank correlation of Ratio B with momentum, and the overlap of
the thirds they pick.

ROBUSTNESS: both averages at 50 and 200 days; one-month picks; costs 0.20%.
NOW: the target portfolio for the next purchase.

In sample, as dollar_gold_combo.py: the dollar rule was found on 2008-2026. Labels only: nothing here may enter a
model, a fact sheet, a builder or a method rule (retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/rb_gold_combo.py              # every table above (fixed first)
    python3 staging/retrospective/rb_gold_combo.py posthoc      # POST-HOC, labelled

POST-HOC (added after the first run: RB-COMBO failed and trailed the momentum COMBO in 7 of 8 cells, while RB-LOW
COMBO, shown and not chosen, matched the COMBO's Sharpe of 1.13 on all 68).
- RB-LOW COMBO on the four sets of stocks: Sharpe in both halves against EQUAL FIX10 and against the momentum COMBO,
  and the worst drawdown.
- The monthly correlation of the RB-LOW half's excess with the gold half's.
- The target for the next purchase.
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
    import dollar_gold_combo as DG  # noqa: E402  (the combo's engine)
RG, RS, B, P = DG.RG, DG.RS, DG.B, DG.P
X = B.X
MONTHS, DAYS, NDAYS, UNIVERSES = DG.MONTHS, DG.DAYS, DG.NDAYS, DG.UNIVERSES
st, fmt, blend, cohorts = DG.st, DG.fmt, DG.blend, DG.cohorts


def rb_order(rows, names):
    """Names with a Ratio B row, most attractive (lowest Ratio B) first."""
    return [r["ticker"] for r in sorted((rows[t] for t in names if t in rows), key=B.rank_key)]


def rb_third(rows, names, high):
    xs = rb_order(rows, names)
    k = round(len(xs) / 3)
    if k < 3:
        return None
    chosen = xs[-k:] if high else xs[:k]
    return {t: 1 / len(chosen) for t in chosen}


def pct_ranks(score):
    xs = sorted(score, key=lambda t: (score[t], t))
    n = len(xs)
    return {t: i / (n - 1) for i, t in enumerate(xs)} if n > 1 else {}


def rbmom_third(rows, names, d, high):
    mom = {t: v for t in names for v in [DG.momentum(t, d)] if v is not None}
    order = {t: i for i, t in enumerate(rb_order(rows, names))}
    both = [t for t in mom if t in order]
    if len(both) < 9:
        return None
    rm = pct_ranks({t: mom[t] for t in both})
    rr = pct_ranks({t: order[t] for t in both})            # higher = higher Ratio B
    sc = {t: (rm[t] + rr[t]) / 2 for t in both}
    xs = sorted(both, key=lambda t: (sc[t], t))
    k = round(len(xs) / 3)
    chosen = xs[-k:] if high else xs[:k]
    return {t: 1 / len(chosen) for t in chosen}


def dollar_half(u, mode="RB", n=100, H=3):
    picks, states = {}, {}
    for m in MONTHS:
        d, names, rows = DG.DEC[m], DG.listed(m, u), B.FIRST[m]
        s = RG.state_n("USD", d, n)
        states[m] = s
        if mode == "LOW":
            picks[m] = rb_third(rows, names, False)
        elif s is None:
            picks[m] = None
        elif mode == "RB":
            picks[m] = rb_third(rows, names, s == "DOWN")
        elif mode == "FLIP":
            picks[m] = rb_third(rows, names, s == "UP")
        elif mode == "RBMOM":
            picks[m] = rbmom_third(rows, names, d, s == "DOWN")
    return cohorts(picks, u, H), states


def gold_half(u, n=100, H=3):
    return cohorts({m: DG.gold_pick(m, u, n)[0] for m in MONTHS}, u, H)


def rb_mix(u, dstates, H=3):
    pd = sum(1 for m in MONTHS if dstates[m] == "DOWN") / len(MONTHS)
    pg = sum(1 for m in MONTHS if RG.state_n("GOLD", DG.DEC[m], 100) == "UP") / len(MONTHS)
    dp, gp = {}, {}
    for m in MONTHS:
        names, rows, d = DG.listed(m, u), B.FIRST[m], DG.DEC[m]
        eq = RS.equal(m, u)
        w = {}
        for p, x in ((rb_third(rows, names, True), pd), (rb_third(rows, names, False), 1 - pd)):
            for t, y in (p or eq).items():
                w[t] = w.get(t, 0) + x * y
        dp[m] = w
        w = {}
        for p, x in ((DG.third(names, lambda t: RG.vol_of(t, d), True), pg), (DG.third(names, lambda t: RG.vol_of(t, d), False), 1 - pg)):
            for t, y in (p or eq).items():
                w[t] = w.get(t, 0) + x * y
        gp[m] = w
    return blend(cohorts(dp, u, H), cohorts(gp, u, H))


def main():
    print("HINDSIGHT (the dollar rule was found on 2008-2026; see the docstring).")
    print(f"Days {DAYS[0]} to {DAYS[-1]}; formations {MONTHS[0]} to {MONTHS[-1]}; after costs.\n")
    S = {}
    for un, u in UNIVERSES:
        G = gold_half(u)
        Drb, ds = dollar_half(u, "RB")
        Dmom = DG.halves(u)[0]
        S[(un, "RB-COMBO FIX10")] = RS.daily(blend(Drb, G), "FIX10")
        S[(un, "RB-COMBO MIX FIX10")] = RS.daily(rb_mix(u, ds), "FIX10")
        S[(un, "EQUAL FIX10")] = RS.daily({m: RS.equal(m, u) for m in MONTHS}, "FIX10")
        S[(un, "COMBO FIX10 (momentum)")] = RS.daily(blend(Dmom, G), "FIX10")
        if un == "All 68":
            for mode, lab in (("FLIP", "RB-FLIP"), ("LOW", "RB-LOW"), ("RBMOM", "RB+MOM")):
                D_, _ = dollar_half(u, mode)
                S[(un, f"{lab} COMBO FIX10")] = RS.daily(blend(D_, G), "FIX10")
                S[(un, f"{lab} dollar half alone FIX10")] = RS.daily(D_, "FIX10")
            S[(un, "RB dollar half alone FIX10")] = RS.daily(Drb, "FIX10")
            S[(un, "Momentum dollar half alone FIX10")] = RS.daily(Dmom, "FIX10")
            S[(un, "GOLD HALF FIX10")] = RS.daily(G, "FIX10")
            DS = ds

    print("## 1. The backtest, all 68 (return / Sharpe / worst drawdown)\n")
    print("| Book | Full | 2008-16 | 2017-26 | 2010-26 |\n|---|---|---|---|---|")
    order = ["RB-COMBO FIX10", "RB-COMBO MIX FIX10", "COMBO FIX10 (momentum)", "EQUAL FIX10", "RB-FLIP COMBO FIX10",
             "RB-LOW COMBO FIX10", "RB+MOM COMBO FIX10", "RB dollar half alone FIX10", "Momentum dollar half alone FIX10",
             "RB-FLIP dollar half alone FIX10", "RB-LOW dollar half alone FIX10", "RB+MOM dollar half alone FIX10", "GOLD HALF FIX10"]
    for k in order + ["SPY"]:
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        print(f"| {k} | {fmt(st(r))} | {fmt(st(r, None, '2016'))} | {fmt(st(r, '2017', None))} | {fmt(st(r, '2010', None))} |")

    print("\n## 2. The pass rule: Sharpe with the stop, RB-COMBO against EQUAL FIX10 and RB-COMBO MIX FIX10\n")
    print("| Stocks | 2008-16: rb-combo / equal / mix | 2017-26: rb-combo / equal / mix | Worst drawdown: rb-combo / equal | Passes |\n|---|---|---|---|---|")
    ok_all = True
    for un, _ in UNIVERSES:
        cells, ok = [], True
        for lo, hi in ((None, "2016"), ("2017", None)):
            x, e, mx = (st(S[(un, k)], lo, hi)["sharpe"] for k in ("RB-COMBO FIX10", "EQUAL FIX10", "RB-COMBO MIX FIX10"))
            ok &= x > e and x > mx
            cells.append(f"{x:.2f} / {e:.2f} / {mx:.2f}")
        dx, de = st(S[(un, "RB-COMBO FIX10")])["mdd"], st(S[(un, "EQUAL FIX10")])["mdd"]
        if un == "All 68":
            ok &= dx >= de
        ok_all &= ok
        print(f"| {un} | {cells[0]} | {cells[1]} | {dx * 100:.0f}% / {de * 100:.0f}% | {'**yes**' if ok else 'no'} |")
    print(f"\nPasses: {'YES' if ok_all else 'NO'}")

    print("\n## 3. Ratio B against momentum in the dollar half (Sharpe with the stop: RB-COMBO / COMBO)\n")
    print("| Stocks | 2008-16 | 2017-26 | Full: return / Sharpe / worst, RB-COMBO ; COMBO |\n|---|---|---|---|")
    wins = 0
    for un, _ in UNIVERSES:
        a = [st(S[(un, "RB-COMBO FIX10")], lo, hi)["sharpe"] for lo, hi in ((None, "2016"), ("2017", None))]
        b = [st(S[(un, "COMBO FIX10 (momentum)")], lo, hi)["sharpe"] for lo, hi in ((None, "2016"), ("2017", None))]
        wins += sum(x > y for x, y in zip(a, b))
        print(f"| {un} | {a[0]:.2f} / {b[0]:.2f} | {a[1]:.2f} / {b[1]:.2f} | {fmt(st(S[(un, 'RB-COMBO FIX10')]))} ; {fmt(st(S[(un, 'COMBO FIX10 (momentum)')]))} |")
    print(f"\nRatio B ahead in {wins} of 8 cells.")
    cs, ov = [], []
    for m in MONTHS:
        names, rows, d = DG.listed(m, RS.ALL68), B.FIRST[m], DG.DEC[m]
        mom = {t: v for t in names for v in [DG.momentum(t, d)] if v is not None}
        order_ = {t: i for i, t in enumerate(rb_order(rows, names))}
        both = [t for t in mom if t in order_]
        if len(both) >= 9:
            rm, rr = pct_ranks({t: mom[t] for t in both}), pct_ranks({t: order_[t] for t in both})
            cs.append(statistics.correlation([rm[t] for t in both], [rr[t] for t in both]))
            hi_m = set(DG.third(both, lambda t: mom[t], True) or {})
            hi_r = set(rb_third(rows, both, True) or {})
            lo_m = set(DG.third(both, lambda t: mom[t], False) or {})
            lo_r = set(rb_third(rows, both, False) or {})
            if hi_m and lo_m:
                ov.append((len(hi_m & hi_r) / len(hi_m), len(lo_m & lo_r) / len(lo_m)))
    print(f"Mean monthly rank correlation of Ratio B with 26-4 week momentum: {statistics.fmean(cs):+.2f}. "
          f"Overlap of the thirds: high Ratio B with the winners {statistics.fmean(o[0] for o in ov) * 100:.0f}%, "
          f"low Ratio B with the losers {statistics.fmean(o[1] for o in ov) * 100:.0f}% (a third would be chance).")
    md = DG.monthly(S[("All 68", "RB dollar half alone FIX10")])
    mm = DG.monthly(S[("All 68", "Momentum dollar half alone FIX10")])
    mg = DG.monthly(S[("All 68", "GOLD HALF FIX10")])
    me = DG.monthly(S[("All 68", "EQUAL FIX10")])
    ks = sorted(md)
    ex = lambda x: [x[k] - me[k] for k in ks]
    print(f"Monthly correlation of excess over EQUAL FIX10: RB half with the gold half {statistics.correlation(ex(md), ex(mg)):+.2f}; "
          f"momentum half with the gold half {statistics.correlation(ex(mm), ex(mg)):+.2f}; RB half with the momentum half "
          f"{statistics.correlation(ex(md), ex(mm)):+.2f}")

    print("\n## 4. Robustness, all 68 (RB-COMBO with the stop; full / Sharpe 2008-16 ; 2017-26)\n")
    e1, e2 = st(S[("All 68", "EQUAL FIX10")], None, "2016")["sharpe"], st(S[("All 68", "EQUAL FIX10")], "2017", None)["sharpe"]
    print("| Variant | Result | Sharpe 2008-16 ; 2017-26 | Beats EQUAL FIX10 in both halves |\n|---|---|---|---|")
    u = RS.ALL68

    def rob(label, r):
        a, b = st(r, None, "2016")["sharpe"], st(r, "2017", None)["sharpe"]
        print(f"| {label} | {fmt(st(r))} | {a:.2f} ; {b:.2f} | {'yes' if a > e1 and b > e2 else 'no'} |")
    rob("As fixed", S[("All 68", "RB-COMBO FIX10")])
    for n in (50, 200):
        rob(f"Both averages at {n} days", RS.daily(blend(dollar_half(u, "RB", n)[0], gold_half(u, n)), "FIX10"))
    rob("One-month picks, no cohorts", RS.daily(blend(dollar_half(u, "RB", H=1)[0], gold_half(u, H=1)), "FIX10"))
    W = blend(dollar_half(u, "RB")[0], gold_half(u))
    rob("Costs 0.20%", DG.daily_cost(W, "FIX10", 0.002))

    print("\n## 5. Calendar years, all 68\n")
    keys = ["RB-COMBO FIX10", "COMBO FIX10 (momentum)", "EQUAL FIX10"]
    Y = {k: DG.years(S[("All 68", k)]) for k in keys}
    print("| Year | RB-COMBO | COMBO (momentum) | EQUAL FIX10 | RB-COMBO - COMBO |\n|---|---|---|---|---|")
    ahead = 0
    for y in sorted(Y[keys[0]]):
        a, b, c = (Y[k][y] for k in keys)
        ahead += a > b
        print(f"| {y} | {a * 100:+.1f}% | {b * 100:+.1f}% | {c * 100:+.1f}% | {(a - b) * 100:+.1f}pp |")
    print(f"\nRB-COMBO ahead of the momentum COMBO in {ahead} of {len(Y[keys[0]])} years.")

    print("\n## 6. Now\n")
    last = DAYS[-1]
    d_now = next(x for x in (RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    names_now = [t for t in RS.ALL68 if DG.level_before(t, d_now)]
    latest = {}
    for r in sorted(X.R, key=lambda r: r["as_of"]):
        latest.setdefault(r["ticker"], []).append(r["as_of"])

    def rows_before(d, month):
        out = dict(B.FIRST.get(month, {}))
        for t in names_now:
            if t not in out:
                ds_ = [x for x in latest.get(t, []) if x < d]
                if ds_:
                    a = json.load(open(os.path.join(X.ROOT, X.SERIES[t], ds_[-1], "analysis.json")))
                    out[t] = {"ticker": t, "as_of": ds_[-1], "rb": a["metrics"]["ratio_b"],
                              "up": a["metrics"]["scenarios"]["BULL"]["price"] / a["price"] - 1}
        return out
    spy_days = B.IDX["SPY"][0]
    forms = []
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
        rows = rows_before(d, lab if back_m else "none")
        s = RG.state_n("USD", d, 100)
        dp = rb_third(rows, names_now, s == "DOWN")
        gp, gs = DG.gold_pick(None, u, d=d, names=names_now)
        forms.append((lab, d, s, gs, dp, gp, min(r["as_of"] for r in rows.values()), max(r["as_of"] for r in rows.values())))
    print("| Formation | Decision day | Ratio B readings | Dollar | Dollar half's third (Ratio B) | Gold | Gold half's third |\n|---|---|---|---|---|---|---|")
    target = {}
    for lab, d, s, gs, dp, gp, a0, a1 in forms:
        print(f"| {lab} | {d} | {a0} to {a1} | {s} ({'highest' if s == 'DOWN' else 'lowest'}) | {', '.join(sorted(dp or {}))} | "
              f"{gs} ({'volatile' if gs == 'UP' else 'calm'}) | {', '.join(sorted(gp or {}))} |")
        for p in (dp, gp):
            for t, x in (p or {}).items():
                target[t] = target.get(t, 0) + x / 6
    tgt = sorted(target.items(), key=lambda x: (-x[1], x[0]))
    groups = {}
    for t, x in tgt:
        groups.setdefault(round(x * 100, 1), []).append(t)
    print(f"\nTarget for the purchase on {d_now} ({len(tgt)} names; 10% stop on each):\n")
    print("| Weight | Names |\n|---|---|")
    for w in sorted(groups, reverse=True):
        print(f"| {w:.1f}% each | {', '.join(groups[w])} |")


def posthoc():
    print("# POST-HOC (labelled): RB-LOW COMBO, the dollar half replaced by the lowest Ratio B third, no dollar switch\n")
    S = {}
    for un, u in UNIVERSES:
        G = gold_half(u)
        S[(un, "LOW")] = RS.daily(blend(dollar_half(u, "LOW")[0], G), "FIX10")
        S[(un, "MOM")] = RS.daily(blend(DG.halves(u)[0], G), "FIX10")
        S[(un, "EQ")] = RS.daily({m: RS.equal(m, u) for m in MONTHS}, "FIX10")
        if un == "All 68":
            S[(un, "LOWHALF")] = RS.daily(dollar_half(u, "LOW")[0], "FIX10")
            S[(un, "GOLD")] = RS.daily(G, "FIX10")
    print("| Stocks | 2008-16: rb-low / equal / momentum combo | 2017-26 | Full: rb-low ; momentum combo | Worst: rb-low / equal | Beats equal in both halves | Beats momentum in both |")
    print("|---|---|---|---|---|---|---|")
    for un, _ in UNIVERSES:
        h = [[st(S[(un, k)], lo, hi)["sharpe"] for k in ("LOW", "EQ", "MOM")] for lo, hi in ((None, "2016"), ("2017", None))]
        print(f"| {un} | {' / '.join(f'{x:.2f}' for x in h[0])} | {' / '.join(f'{x:.2f}' for x in h[1])} | "
              f"{fmt(st(S[(un, 'LOW')]))} ; {fmt(st(S[(un, 'MOM')]))} | {st(S[(un, 'LOW')])['mdd'] * 100:.0f}% / {st(S[(un, 'EQ')])['mdd'] * 100:.0f}% | "
              f"{'yes' if all(x[0] > x[1] for x in h) else 'no'} | {'yes' if all(x[0] > x[2] for x in h) else 'no'} |")
    ml, mg, me = (DG.monthly(S[("All 68", k)]) for k in ("LOWHALF", "GOLD", "EQ"))
    ks = sorted(ml)
    print(f"\nMonthly correlation of excess over EQUAL FIX10, the RB-LOW half with the gold half: "
          f"{statistics.correlation([ml[k] - me[k] for k in ks], [mg[k] - me[k] for k in ks]):+.2f}")
    print("\nCalendar years, all 68 (RB-LOW COMBO / momentum COMBO / EQUAL FIX10):")
    Y = {k: DG.years(S[("All 68", k)]) for k in ("LOW", "MOM", "EQ")}
    print(", ".join(f"{y} {Y['LOW'][y] * 100:+.0f}/{Y['MOM'][y] * 100:+.0f}/{Y['EQ'][y] * 100:+.0f}" for y in sorted(Y["LOW"])))


if __name__ == "__main__" and sys.argv[1:] == ["posthoc"]:
    posthoc()
elif __name__ == "__main__":
    main()
