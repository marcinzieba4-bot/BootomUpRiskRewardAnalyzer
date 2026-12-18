#!/usr/bin/env python3
"""
HINDSIGHT: the strategies chosen in this staging series, re-run WITHOUT CHANGE on the wider universe of 68 US-listed
retrospective series (the 24 they were built on, plus 44 tickers built afterwards). Prints the tables quoted in
staging/retrospective/WIDE_BACKTEST.md.

Why it matters: every rule below was chosen after looking at the 24 (PE_PCTL_HEDGE.md, STYLE_SWITCH.md,
BASKET_SELECTION.md, TILT_SWITCH.md, COMBO_BOOK.md, COMBO_RISK.md). The 44 newer tickers were never used to choose
anything, so NEW44 is an out-of-sample test across stocks over the same years. It is not out of sample in time, and the
44 were also chosen in 2026, so survivorship remains.

FIXED in this docstring before the first run; every cell is printed.
- Universes, each loaded in its own process (the engine forms its baskets at import):
  - WIDE68: the 24 + the 44 (RETRO_UNIVERSE=wide).
  - NEW44: the 44 alone (RETRO_UNIVERSE=wide_new). The out-of-sample test.
  - ORIG24: the 24 (RETRO_UNIVERSE=all). Reproduces the earlier documents.
  BMW is left out of all three: its series is in euros (Xetra), and these books are in dollars with a SPY hedge.
- Strategies. The rules are unchanged, so the baskets are still thirds of whichever universe is loaded. After
  tilt_switch.py's 0.10% cost charge unless stated.
  - SPY.
  - EQUAL: every listed member, equal weight, rebalanced monthly. No costs.
  - TOP3 P/E + HEDGE: PE_PCTL_HEDGE.md's pick. The 3 highest own P/E percentiles, 6-month cohorts, short 50% SPY while
    the S&P is below its 100-day average. Costs: a sixth of the book each way a month, plus hedge switches.
  - Y6 WHOLE SWITCH: the whole basket the 10-year yield trend favours, 1-month hold, no stop (STYLE_SWITCH.md).
  - YIELD SWITCH: 2 picks, all in the favoured sleeve, 1-month hold, TRAIL15 (TILT_SWITCH.md).
  - COMBINED 50/50: 2 growth picks + 2 value picks, 1-month hold, TRAIL15 (COMBO_BOOK.md).
  - COMBINED + YIELD TILT: the same, 75/25 to the favoured sleeve (COMBO_BOOK.md's main).
  - + VOL25 50%, + MA200 50%, + MA100 50%: the main book with COMBO_RISK.md's hedges.
  - FIX10 + DD10 50%: COMBO_RISK.md's combined pick (C).
- Checks, named before the run:
  - Sleeve size. The baskets hold about 22 names on WIDE68 and 15 on NEW44, against 8 on ORIG24, so 2 picks are a
    narrower cut. The main book is also run with 4 and 7 picks a sleeve; 7 of 22 is about ORIG24's 2 of 7.
  - COMBO_RISK.md's rule re-judged on each universe: FIX10 and TRAIL15 against no stop, and the three hedges against
    the main book. A control passes on a higher Sharpe in both 2008-2016 and 2017-2026 plus a shallower worst drawdown.
  - Picks against whole baskets, per sleeve, and each sleeve inside the two yield regimes (1 month, no stop, no costs).
  - Concentration, on WIDE68: each name's share of the main book's summed monthly returns (before stops). TECH here is
    the 14 information-technology and internet names: AAPL, MSFT, AVGO, ACN, NVDA, ADBE, AMD, CRM, IBM, INTC, MU, GOOG,
    META, NFLX.
- Stats: annual return / Sharpe / worst drawdown; 2008-2016 and 2017-2026; beta; years positive; calendar years.

Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/wide_backtest.py                    # all three universes, then the tables
    python3 staging/retrospective/wide_backtest.py --json out.json    # also the chart data
"""
import datetime
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
UNIVERSES = (("WIDE68", "wide"), ("NEW44", "wide_new"), ("ORIG24", "all"))
STRATS = ("SPY", "EQUAL (no costs)", "TOP3 P/E + HEDGE", "Y6 WHOLE SWITCH", "YIELD SWITCH", "COMBINED 50/50",
          "COMBINED + YIELD TILT", "+ VOL25 50%", "+ MA200 50%", "+ MA100 50%", "FIX10 + DD10 50%")
MAIN = "COMBINED + YIELD TILT"
TECH = ("AAPL", "MSFT", "AVGO", "ACN", "NVDA", "ADBE", "AMD", "CRM", "IBM", "INTC", "MU", "GOOG", "META", "NFLX")
WINDOWS = None


def one(out_path):
    """Run in a child process with RETRO_UNIVERSE set: compute every series and write the results."""
    import collections
    import contextlib
    import io
    sys.path.insert(0, HERE)
    with contextlib.redirect_stdout(io.StringIO()):
        import combo_risk as CR  # noqa: E402
    C, TS, P = CR.C, CR.TS, CR.P
    DAYS, MONTHS, NDAYS = CR.DAYS, CR.MONTHS, CR.NDAYS

    def st(r, lo=None, hi=None):
        c, v, sh, dd, b = P.stats(r, lo, hi)
        return [c, v, sh, dd, b]

    def years(r):
        out = collections.defaultdict(lambda: 1.0)
        for d, x in zip(DAYS[1:], r[1:]):
            out[d[:4]] *= 1 + x
        return {y: v - 1 for y, v in out.items()}

    S = {}
    S["SPY"] = P.SPY
    S["EQUAL (no costs)"] = P.daily({m: P.equal_w(m, P.ALL) for m in MONTHS}, 1)
    r3, w3 = P.book_for(P.ALL, 6)
    S["TOP3 P/E + HEDGE"] = TS.costed(P.hedged(r3, P.FLAG100, 0.5), {"W": w3, "exits": 0, "entries": 0}, 6, True)
    S["Y6 WHOLE SWITCH"] = C.book("WHOLE SWITCH", 1, "NONE")
    S["YIELD SWITCH"] = C.book("YIELD SWITCH", 1, "TRAIL15")
    S["COMBINED 50/50"] = C.book("COMBINED 50/50", 1, "TRAIL15")
    S[MAIN] = CR.base("TRAIL15")
    for o in ("VOL25 50%", "MA200 50%", "MA100 50%"):
        S["+ " + o] = CR.overlay(o, CR.base("TRAIL15"))[0]
    S["FIX10 + DD10 50%"] = CR.overlay("DD10 50%", CR.base("FIX10"))[0]

    res = {"tickers": len(P.B.TICKERS), "months": [MONTHS[0], MONTHS[-1]], "days": [DAYS[0], DAYS[-1]],
           "basket_size": {b: sum(len(C.SS.BASKETS[m][b]) for m in MONTHS) / len(MONTHS) for b in ("growth", "value")},
           "stats": {k: {"full": st(r), "a": st(r, hi="2016"), "b": st(r, lo="2017"), "years": years(r)} for k, r in S.items()}}
    # sleeve size
    res["sleeves_n"] = {n: {"full": st(C.book(MAIN, 1, "TRAIL15", n)), "a": st(C.book(MAIN, 1, "TRAIL15", n), hi="2016"),
                            "b": st(C.book(MAIN, 1, "TRAIL15", n), lo="2017")} for n in (2, 4, 7)}
    # the COMBO_RISK rule
    ref_none, ref_main = CR.base("NONE"), CR.base("TRAIL15")
    res["rule"] = {"FIX10 vs no stop": CR.judge(CR.base("FIX10"), ref_none), "TRAIL15 vs no stop": CR.judge(ref_main, ref_none)}
    for o in ("VOL25 50%", "MA200 50%", "MA100 50%"):
        res["rule"][f"{o} on TRAIL15"] = CR.judge(S["+ " + o], ref_main)
    res["no_stop"] = st(ref_none)
    # picks against whole baskets, and the regimes
    reg = C.regime_days()
    res["sleeve"] = {}
    for name in ("GROWTH PICKS", "VALUE PICKS", "WHOLE GROWTH", "WHOLE VALUE", "SPY"):
        r = P.SPY if name == "SPY" else C.book(name, 1, "NONE", costs=False)
        row = {"all": P.stats(r)[0]}
        for want in ("value", "growth"):
            xs = [x for x, g in zip(r[1:], reg[1:]) if g == want]
            row[want] = math.prod(1 + x for x in xs) ** (252 / len(xs)) - 1
        res["sleeve"][name] = row
    # concentration (before stops), the main book
    contrib, wsum = collections.Counter(), collections.Counter()
    L = TS.LEVEL
    for i, m in enumerate(MONTHS):
        e = CR.DAY_POS[CR.ENTRY[m]]
        x = CR.DAY_POS[CR.ENTRY[MONTHS[i + 1]]] if i + 1 < len(MONTHS) else NDAYS - 1
        for t, w in C.weights(MAIN, m).items():
            contrib[t] += w * (L[t][x] / L[t][e] - 1)
            wsum[t] += w
    tot, wt = sum(contrib.values()), sum(wsum.values())
    res["contrib"] = {"top": [(t, c / tot, wsum[t] / wt) for t, c in contrib.most_common(12)],
                      "tech_ret": sum(c for t, c in contrib.items() if t in TECH) / tot,
                      "tech_w": sum(w for t, w in wsum.items() if t in TECH) / wt, "names": len(contrib)}
    # the newest month
    m = MONTHS[-1]
    res["now"] = {"month": m, "bought": CR.ENTRY[m], "regime": TS.basket(m), "weights": C.weights(MAIN, m),
                  "growth3": C.growth_sleeve(m, 3), "value3": C.value_sleeve(m, 3),
                  "readings": {t: [C.BS.val(m, t, "pe_pctl"), C.BS.val(m, t, "e2_rev")] for t in C.growth_sleeve(m, 3) + C.value_sleeve(m, 3)}}
    # weekly curves for the page
    week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
    keep = [j for j in range(NDAYS) if j == 0 or j == NDAYS - 1 or week[j] != week[j + 1]]
    curves = {}
    for k, r in S.items():
        v, pk, eq, dd = 1.0, 1.0, [], []
        for j, x in enumerate(r):
            v *= 1 + (x if j else 0.0)
            pk = max(pk, v)
            eq.append(v)
            dd.append(v / pk - 1)
        curves[k] = {"eq": [round(eq[j], 5) for j in keep], "dd": [round(dd[j], 5) for j in keep]}
    res["dates"], res["curves"] = [DAYS[j] for j in keep], curves
    with open(out_path, "w") as fh:
        json.dump(res, fh)


def f(c):
    return f"{c[0] * 100:+.1f}% / {c[2]:.2f} / {c[3] * 100:.0f}%"


def report(R):
    print(f"HINDSIGHT (rules chosen on the 24; re-run unchanged). Daily data, after costs unless stated.")
    for u, _ in UNIVERSES:
        x = R[u]
        print(f"- {u}: {x['tickers']} tickers, formations {x['months'][0]} to {x['months'][1]}, days {x['days'][0]} to "
              f"{x['days'][1]}; baskets average {x['basket_size']['growth']:.1f} growth / {x['basket_size']['value']:.1f} value names.")
    print("\n### 1. Every strategy on every universe (annual return / Sharpe / worst drawdown, 2008-2026)\n")
    print("| Strategy | " + " | ".join(u for u, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for k in STRATS:
        print(f"| {k} | " + " | ".join(f(R[u]["stats"][k]["full"]) for u, _ in UNIVERSES) + " |")
    print("\n### 2. The halves (annual return / Sharpe, 2008-2016 ; 2017-2026)\n")
    print("| Strategy | " + " | ".join(u for u, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for k in STRATS:
        cells = []
        for u, _ in UNIVERSES:
            a, b = R[u]["stats"][k]["a"], R[u]["stats"][k]["b"]
            cells.append(f"{a[0] * 100:+.1f}% / {a[2]:.2f} ; {b[0] * 100:+.1f}% / {b[2]:.2f}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    print("\n### 3. Beta to SPY and years positive\n")
    print("| Strategy | " + " | ".join(u for u, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for k in STRATS:
        cells = []
        for u, _ in UNIVERSES:
            s = R[u]["stats"][k]
            yrs = s["years"]
            cells.append(f"{s['full'][4]:.2f} ; {sum(v > 0 for v in yrs.values())} of {len(yrs)}")
        print(f"| {k} | " + " | ".join(cells) + " |")
    print("\n### 4. Check: picks a sleeve for the main book (TRAIL15, after costs)\n")
    print("| Picks a sleeve | " + " | ".join(f"{u}: full ; 2008-16 ; 2017-26" for u, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for n in ("2", "4", "7"):
        print(f"| {n} | " + " | ".join(f"{f(R[u]['sleeves_n'][n]['full'])} ; {R[u]['sleeves_n'][n]['a'][0] * 100:+.1f}% ; "
                                       f"{R[u]['sleeves_n'][n]['b'][0] * 100:+.1f}%" for u, _ in UNIVERSES) + " |")
    print("\n### 5. Check: COMBO_RISK.md's rule re-judged\n")
    print("| Control | " + " | ".join(u for u, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for k in R["WIDE68"]["rule"]:
        print(f"| {k} | " + " | ".join("passes" if R[u]["rule"][k] else "fails" for u, _ in UNIVERSES) + " |")
    print("| (no stop, no hedge: the base) | " + " | ".join(f(R[u]["no_stop"]) for u, _ in UNIVERSES) + " |")
    print("\n### 6. Check: each sleeve, and inside the yield regimes (1 month, no stop, no costs; annualised)\n")
    print("| Sleeve | " + " | ".join(f"{u}: all ; yields up ; yields down" for u, _ in UNIVERSES) + " |\n|---|" + "---|" * len(UNIVERSES))
    for k in ("GROWTH PICKS", "VALUE PICKS", "WHOLE GROWTH", "WHOLE VALUE", "SPY"):
        print(f"| {k} | " + " | ".join(f"{R[u]['sleeve'][k]['all'] * 100:+.1f}% ; {R[u]['sleeve'][k]['value'] * 100:+.1f}% ; "
                                       f"{R[u]['sleeve'][k]['growth'] * 100:+.1f}%" for u, _ in UNIVERSES) + " |")
    print("\n### 7. Check: concentration of the main book (summed monthly returns before stops)\n")
    for u, _ in UNIVERSES:
        c = R[u]["contrib"]
        print(f"- {u}: {c['names']} names ever held; tech and internet {c['tech_w'] * 100:.0f}% of the weight, "
              f"{c['tech_ret'] * 100:.0f}% of the return. Top: " + ", ".join(f"{t} {s * 100:.0f}%" for t, s, _ in c["top"][:10]))
    yrs = sorted(R["WIDE68"]["stats"]["SPY"]["years"])
    cols = [("WIDE68", MAIN), ("WIDE68", "+ VOL25 50%"), ("NEW44", MAIN), ("ORIG24", MAIN), ("WIDE68", "EQUAL (no costs)"), ("WIDE68", "SPY")]
    print("\n### 8. Calendar years\n")
    print("| Year | " + " | ".join(f"{u} {k}" for u, k in cols) + " |\n|---|" + "---|" * len(cols))
    for y in yrs:
        print(f"| {y} | " + " | ".join(f"{R[u]['stats'][k]['years'].get(y, float('nan')) * 100:+.1f}%" for u, k in cols) + " |")
    print("\n### 9. The newest month\n")
    for u, _ in UNIVERSES:
        n = R[u]["now"]
        w = sorted(n["weights"].items(), key=lambda kv: -kv[1])
        print(f"- {u} ({n['month']}, bought {n['bought']}; the yield trend favours {n['regime'].upper()}): "
              + ", ".join(f"{t} {x * 100:.1f}%" for t, x in w)
              + f". Third picks: growth {(n['growth3'][2:3] or ['-'])[0]}, value {(n['value3'][2:3] or ['-'])[0]}.")
        print("  - readings (own P/E percentile, 26-week change in the floor's EPS): "
              + ", ".join(f"{t} {v[0]} / {v[1] * 100:+.0f}%" if v[1] is not None else f"{t} {v[0]} / n/a" for t, v in n["readings"].items()))


def main():
    args = sys.argv[1:]
    if "--one" in args:
        one(args[args.index("--one") + 1])
        return
    R = {}
    with tempfile.TemporaryDirectory() as tmp:
        procs = {}
        for u, env in UNIVERSES:
            path = os.path.join(tmp, f"{u}.json")
            procs[u] = (subprocess.Popen([sys.executable, os.path.abspath(__file__), "--one", path],
                                         env={**os.environ, "RETRO_UNIVERSE": env}), path)
        for u, (p, path) in procs.items():
            if p.wait() != 0:
                raise SystemExit(f"{u} failed")
            R[u] = json.load(open(path))
    report(R)
    if "--json" in args:
        with open(args[args.index("--json") + 1], "w") as fh:
            json.dump(R, fh)


if __name__ == "__main__":
    main()
