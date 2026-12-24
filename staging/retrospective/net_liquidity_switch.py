#!/usr/bin/env python3
"""
HINDSIGHT: NET LIQUIDITY SWITCH, on the 68 US stocks, monthly, with the 10% stop.
- Net liquidity above its 100-day average (UP): hold the stocks our models read as most bullish on fundamentals.
- Below it (DOWN): hold the calmest third.
Prints the tables quoted in staging/retrospective/NET_LIQUIDITY_SWITCH.md.

FIXED in this docstring on 2026-12-06, before the first run; every book and every measure is printed.

THE REGIME
- Net liquidity = the Fed's total assets less the Treasury General Account less the reverse repurchase agreements with
  others (H.4.1 Wednesday levels: data/fed_total_assets_h41.csv, data/fed_tga_h41.csv, data/fed_rrp_others_h41.csv).
  Each level is used strictly after the Friday after its Wednesday (regime_momentum.py's convention).
- On each trading day the level is the latest usable one. The 100-day average is the mean of those daily levels over
  the 100 trading days before the decision day.
- UP if the latest level is above that average, else DOWN. The decision day is dollar_gold_combo.py's (the day before
  the purchase).

THE BULL MEASURES. The candidates, each read from the month's first model (analysis.json, public on its as-of date):
1. FUND: metrics.proxy_composite, the fundamental signals' weighted score (1 BEAR, 2 BASE, 3 BULL, 4 XBULL, on each
   ticker's frozen rule-T bands). The top third; ties broken by ADJ, then by ticker.
2. LABEL: every stock whose FUND reads closer to BULL or XBULL than to BASE (>= 2.375, the midpoint of the engine's
   BASE and BULL centres, 2.0 and 2.75), equal weight. With fewer than three, FUND's top third.
3. ADJ: metrics.adj_composite, FUND plus the structural factors and the EPP-distance adjustment.
4. GAP: metrics.adj_gap, ADJ less the composite the price implies (the engine's valuation verdict).
5. FEV: the fundamental expected return. The engine's expected price from FUND's softmax probabilities (T 0.60,
   centres 1.25 / 2.0 / 2.75 / 3.75) over the four scenario prices, divided by the price, less 1.
6. XUP: the XBULL price over the price, less 1.

THE CHOICE: the measure whose switch book (below; all 68, with the stop) has the highest Sharpe over 2008-2016. Ties go
in the order above. 2017-2026 is then out of sample for the choice.

THE BOOK (NL SWITCH)
- UP: the chosen measure's top third (LABEL: its set).
- DOWN: the third with the lowest 252-day volatility (regime_select.py's vol_of).
- Each book holds its last three monthly picks equally.
- The stop (FIX10) and the costs (0.10% of turnover, two trades per stop) are dollar_gold_combo.py's.

THE COMPARISONS
- NL MIX FIX10, the static control: every month, the bull pick and the calm third at the shares of UP and DOWN months.
- EQUAL FIX10.
- Shown, not chosen among:
  - FLIP (UP calm, DOWN bull), ALWAYS BULL and ALWAYS CALM, all with the stop;
  - the gold sleeve and THREE (three_sleeve_combo.py), with the stop;
  - half NL SWITCH, half the gold sleeve, with the stop;
  - NL SWITCH without the stop, EQUAL and SPY.

THE PASS RULE (dollar_gold_combo.py's)
NL SWITCH, with the stop, passes if:
- its Sharpe beats EQUAL FIX10's and NL MIX FIX10's in 2008-2016 and in 2017-2026, on all 68, A, B and NEW44; AND
- its worst drawdown on all 68 is no deeper than EQUAL FIX10's.

THE QUESTIONS
(a) Does the regime matter? NL SWITCH against FLIP, ALWAYS BULL and ALWAYS CALM, Sharpe in both halves on all 68.
(b) Does the measure pick bulls? For every measure, the bull pick's average monthly return over equal weight in UP
    and in DOWN months, with the calm third's beside it. Gross, no stop, one-month holding, per half, with a t-stat.

ROBUSTNESS (shown):
- the average at 50 and 200 days;
- the 20-week average of the weekly levels;
- one-month picks;
- costs 0.20%;
- the stop at 15%;
- the second-best measure.

NOW: the target for the next purchase.

In sample: the idea (net liquidity, bulls when it rises, calm when it falls) came from the owner after REGIME_MOMENTUM.md
had shown net liquidity cells. Every month from 2026-12-06 is a true test. Labels only: nothing here may enter a model,
a fact sheet, a builder or a method rule (retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/net_liquidity_switch.py                  # every table
    python3 staging/retrospective/net_liquidity_switch.py --json out.json  # also the chart data
    python3 staging/retrospective/net_liquidity_switch.py posthoc          # POST-HOC, added after the first run

POST-HOC (added after the first run, labelled where printed). The run failed the pass rule: the calm third lagged
equal weight in DOWN months too, and NL SWITCH's excess correlated -0.19 with the gold sleeve's. On all 68, A, B and
NEW44, with the stop:
- BULL/EQUAL: UP the chosen measure's pick, DOWN equal weight; and the same on LABEL, the literal Bull/XBULL set;
- NL + GOLD: half NL SWITCH, half the gold sleeve, against the gold sleeve alone and THREE.
"""
import bisect
import contextlib
import csv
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
    import dollar_gold_combo as DG  # noqa: E402
    import three_sleeve_combo as TS  # noqa: E402
RG, RS, B, P = DG.RG, DG.RS, DG.B, DG.P
X = B.X
MONTHS, DAYS, NDAYS, UNIVERSES = DG.MONTHS, DG.DAYS, DG.NDAYS, DG.UNIVERSES
st, fmt, cohorts, mixw = DG.st, DG.fmt, DG.cohorts, TS.mixw
PER = TS.PER
MEASURES = ("FUND", "LABEL", "ADJ", "GAP", "FEV", "XUP")
LABEL_CUT = 2.375
CENTRES = {"BEAR": 1.25, "BASE": 2.0, "BULL": 2.75, "XBULL": 3.75}


# ---- net liquidity ----
def load_csv(name):
    with open(os.path.join(HERE, "data", name)) as fh:
        rows = sorted((r["date"], float(r["value"])) for r in csv.DictReader(l for l in fh if not l.startswith("#")))
    assert all(v > -9000 for _, v in rows), name
    return rows


TA, TGA, RRP = (dict(load_csv(f)) for f in ("fed_total_assets_h41.csv", "fed_tga_h41.csv", "fed_rrp_others_h41.csv"))
NL_DATES = sorted(set(TA) & set(TGA) & set(RRP))
assert len(NL_DATES) == len(TA)
NL = [TA[d] - TGA[d] - RRP[d] for d in NL_DATES]
NL_USE = [(datetime.date.fromisoformat(d) + datetime.timedelta(days=2)).isoformat() for d in NL_DATES]
SPYD = B.IDX["SPY"][0]


def nl_on(t):
    """The level usable on trading day t: the latest one used strictly after its Friday."""
    i = bisect.bisect_left(NL_USE, t) - 1
    return NL[i] if i >= 0 else None


NLD = [nl_on(t) for t in SPYD]


def nl_state(d, n=100):
    i = bisect.bisect_left(SPYD, d) - 1               # the last trading day strictly before d
    if i < n:
        return None
    w = NLD[i - n + 1:i + 1]
    if None in w:
        return None
    return "UP" if w[-1] > statistics.fmean(w) else "DOWN"


def nl_state_weekly(d, k=20):
    i = bisect.bisect_left(NL_USE, d) - 1
    if i < k - 1:
        return None
    return "UP" if NL[i] > statistics.fmean(NL[i - k + 1:i + 1]) else "DOWN"


# ---- the measures ----
def load_metrics(t, as_of):
    a = json.load(open(os.path.join(X.ROOT, X.SERIES[t], as_of, "analysis.json")))
    me, px = a["metrics"], a["price"]
    sc = {k: me["scenarios"][k]["price"] for k in CENTRES}
    raw = {k: math.exp(-abs(me["proxy_composite"] - c) / 0.60) for k, c in CENTRES.items()}
    tot = sum(raw.values())
    fev = sum(raw[k] / tot * sc[k] for k in CENTRES) / px - 1
    return {"FUND": me["proxy_composite"], "ADJ": me["adj_composite"], "GAP": me["adj_gap"], "FEV": fev,
            "XUP": sc["XBULL"] / px - 1, "as_of": as_of}


MEAS = {m: {t: load_metrics(t, r["as_of"]) for t, r in B.FIRST[m].items()} for m in sorted(B.FIRST)}


def bull_pick(rows, names, measure):
    """rows: {ticker: metrics}. The bull pick as equal weights, or None."""
    names = [t for t in names if t in rows]
    if measure in ("FUND", "LABEL"):
        if measure == "LABEL":
            s = [t for t in names if rows[t]["FUND"] >= LABEL_CUT]
            if len(s) >= 3:
                return {t: 1 / len(s) for t in s}
        return DG.third(names, lambda t: (rows[t]["FUND"], rows[t]["ADJ"]), True)
    return DG.third(names, lambda t: rows[t][measure], True)


def calm_pick(names, d):
    return DG.third(names, lambda t: RG.vol_of(t, d), False)


STATE_FN = nl_state          # the regime rule; net_liquidity_slope.py swaps it, with STATE and ROBUST_STATES


def robust_states():
    """(label, state function) for the robustness section."""
    return ([(f"Average over {n} days", lambda d, n=n: nl_state(d, n)) for n in (50, 200)]
            + [("20-week average of the weekly levels", nl_state_weekly)])


ROBUST_STATES = robust_states
STATE = {m: STATE_FN(DG.DEC[m]) for m in MONTHS}


def picks(u, measure, states, mode="SWITCH"):
    out = {}
    for m in MONTHS:
        names, d, s = DG.listed(m, u), DG.DEC[m], states[m]
        bull = bull_pick(MEAS[m], names, measure)
        calm = calm_pick(names, d)
        if mode == "BULL":
            out[m] = bull
        elif mode == "CALM":
            out[m] = calm
        elif s is None:
            out[m] = None
        elif mode == "SWITCH":
            out[m] = bull if s == "UP" else calm
        elif mode == "BULLEQ":                      # post-hoc: UP bulls, DOWN equal weight
            out[m] = bull if s == "UP" else None
        else:  # FLIP
            out[m] = calm if s == "UP" else bull
    return out


def book(u, measure, states=None, mode="SWITCH", H=3):
    return cohorts(picks(u, measure, states or STATE, mode), u, H)


def static_mix(u, measure, states=None, H=3):
    states = states or STATE
    pu = sum(1 for m in MONTHS if states[m] == "UP") / sum(1 for m in MONTHS if states[m])
    out = {}
    for m in MONTHS:
        names, d, eq = DG.listed(m, u), DG.DEC[m], RS.equal(m, u)
        w = {}
        for p, x in ((bull_pick(MEAS[m], names, measure), pu), (calm_pick(names, d), 1 - pu)):
            for t, y in (p or eq).items():
                w[t] = w.get(t, 0) + x * y
        out[m] = w
    return cohorts(out, u, H), pu


def ex_stats(xs):
    if len(xs) < 3:
        return float("nan"), float("nan"), len(xs)
    mu, sd = statistics.fmean(xs), statistics.stdev(xs)
    return mu, mu / (sd / math.sqrt(len(xs))) if sd else float("nan"), len(xs)


def main(json_path=None):
    print("HINDSIGHT (see the docstring: the idea came after REGIME_MOMENTUM.md; the measure is chosen on 2008-2016).")
    print(f"Days {DAYS[0]} to {DAYS[-1]}; formations {MONTHS[0]} to {MONTHS[-1]}; after costs.\n")
    ups = [m for m in MONTHS if STATE[m] == "UP"]
    spells, prev = 0, None
    for m in MONTHS:
        spells += STATE[m] != prev
        prev = STATE[m]
    print(f"Net liquidity UP in {len(ups)} of {len(MONTHS)} months ({len(ups) / len(MONTHS) * 100:.0f}%); "
          f"{spells} spells; UP 2008-16 {sum(1 for m in ups if m < '2017')} of {sum(1 for m in MONTHS if m < '2017')}, "
          f"2017-26 {sum(1 for m in ups if m >= '2017')} of {sum(1 for m in MONTHS if m >= '2017')}.\n")

    u68 = RS.ALL68
    print("## 1. Choosing the measure: each measure's switch book, all 68, with the stop\n")
    print("| Measure | Full | 2008-16 | 2017-26 |\n|---|---|---|---|")
    S, W = {}, {}
    for ms in MEASURES:
        W[("All 68", ms)] = book(u68, ms)
        S[("All 68", ms)] = RS.daily(W[("All 68", ms)], "FIX10")
        r = S[("All 68", ms)]
        print(f"| {ms} | {fmt(st(r))} | {fmt(st(r, None, '2016'))} | {fmt(st(r, '2017', None))} |")
    rank = sorted(MEASURES, key=lambda ms: (-st(S[("All 68", ms)], None, "2016")["sharpe"], MEASURES.index(ms)))
    CH, SECOND = rank[0], rank[1]
    print(f"\nChosen on 2008-2016 Sharpe: **{CH}** (second: {SECOND}).")

    print("\n## 2. Does the measure pick bulls? Monthly return over equal weight, gross, one month, no stop (all 68)\n")
    print("| Pick | UP 2008-16 | UP 2017-26 | DOWN 2008-16 | DOWN 2017-26 |\n|---|---|---|---|---|")
    EXC = {}
    for ms in MEASURES + ("CALM",):
        cells = []
        for s in ("UP", "DOWN"):
            for lo, hi in (("2008", "2016"), ("2017", "2026")):
                xs = []
                for m in MONTHS:
                    if STATE[m] != s or not (lo <= m[:4] <= hi):
                        continue
                    names = [t for t in DG.listed(m, u68) if t in B.RET[m]]
                    p = calm_pick(names, DG.DEC[m]) if ms == "CALM" else bull_pick(MEAS[m], names, ms)
                    if not p:
                        continue
                    xs.append(sum(B.RET[m][t] * x for t, x in p.items()) - statistics.fmean(B.RET[m][t] for t in names))
                mu, tt, n = ex_stats(xs)
                EXC[f"{ms}|{s}|{lo}"] = {"mean": mu, "t": tt, "n": n}
                cells.append(f"{mu * 100:+.2f}% (t {tt:+.1f}, {n})")
        print(f"| {ms if ms != 'CALM' else 'CALM third'} | " + " | ".join(cells) + " |")

    print(f"\n## 3. The backtest: NL SWITCH on {CH} (return / Sharpe / worst drawdown; volatility; beta)\n")
    for un, u in UNIVERSES:
        W[(un, "SWITCH")] = W[("All 68", CH)] if un == "All 68" else book(u, CH)
        W[(un, "MIX")], pu = static_mix(u, CH)
        W[(un, "EQUAL")] = {m: RS.equal(m, u) for m in MONTHS}
        for k, lab in (("SWITCH", "NL SWITCH FIX10"), ("MIX", "NL MIX FIX10"), ("EQUAL", "EQUAL FIX10")):
            S[(un, lab)] = RS.daily(W[(un, k)], "FIX10")
    D, G, R, _, _ = TS.sleeves(u68)
    extra = (("FLIP FIX10", book(u68, CH, mode="FLIP")), ("ALWAYS BULL FIX10", book(u68, CH, mode="BULL")),
             ("ALWAYS CALM FIX10", book(u68, CH, mode="CALM")), ("GOLD SLEEVE FIX10", G),
             ("THREE FIX10", mixw([(D, 1 / 3), (G, 1 / 3), (R, 1 / 3)])),
             ("NL + GOLD FIX10", mixw([(W[("All 68", "SWITCH")], 0.5), (G, 0.5)])))
    for k, Wk in extra:
        W[("All 68", k)] = Wk
        S[("All 68", k)] = RS.daily(Wk, "FIX10")
    S[("All 68", "NL SWITCH, no stop")] = RS.daily(W[("All 68", "SWITCH")], "NONE")
    S[("All 68", "EQUAL")] = RS.daily(W[("All 68", "EQUAL")], "NONE")
    print("| Book | Result | Volatility | Beta | 2008-16 | 2017-26 |\n|---|---|---|---|---|---|")
    order = ["NL SWITCH FIX10", "NL MIX FIX10", "EQUAL FIX10", "FLIP FIX10", "ALWAYS BULL FIX10", "ALWAYS CALM FIX10",
             "GOLD SLEEVE FIX10", "THREE FIX10", "NL + GOLD FIX10", "NL SWITCH, no stop", "EQUAL"]
    for k in order + ["SPY"]:
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        s, a, b = st(r), st(r, None, "2016"), st(r, "2017", None)
        print(f"| {k} | {fmt(s)} | {s['vol'] * 100:.1f}% | {s['beta']:.2f} | {fmt(a)} | {fmt(b)} |")
    _, pu68 = static_mix(u68, CH)
    print(f"\n(The static mix holds the bull pick at {pu68 * 100:.0f}% and the calm third at {(1 - pu68) * 100:.0f}%.)")
    print("\nBy period (return / Sharpe / worst drawdown):\n")
    print("| Book | " + " | ".join(p[0] for p in PER) + " |\n|---|" + "---|" * len(PER))
    for k in ("NL SWITCH FIX10", "NL MIX FIX10", "EQUAL FIX10", "GOLD SLEEVE FIX10", "SPY"):
        r = P.SPY if k == "SPY" else S[("All 68", k)]
        print(f"| {k} | " + " | ".join(fmt(st(r, a, b)) for _, a, b in PER) + " |")
    me = DG.monthly(S[("All 68", "EQUAL FIX10")])
    ex = {k: DG.monthly(S[("All 68", k)]) for k in ("NL SWITCH FIX10", "GOLD SLEEVE FIX10", "THREE FIX10")}
    ks = sorted(me)
    xs = {k: [v[m] - me[m] for m in ks] for k, v in ex.items()}
    CORR = {"GOLD": statistics.correlation(xs["NL SWITCH FIX10"], xs["GOLD SLEEVE FIX10"]),
            "THREE": statistics.correlation(xs["NL SWITCH FIX10"], xs["THREE FIX10"])}
    print(f"\nMonthly correlation of NL SWITCH's excess over EQUAL FIX10 with the gold sleeve's {CORR['GOLD']:+.2f}, "
          f"with THREE's {CORR['THREE']:+.2f}.")
    TURN = {k: DG.turnover(W[("All 68", k)]) for k in ("SWITCH", "MIX", "EQUAL")}
    print("One-way turnover a year: " + ", ".join(f"{k} {v * 100:.0f}%" for k, v in TURN.items()))

    print("\n## 4. The pass rule: Sharpe with the stop, NL SWITCH against EQUAL FIX10 and NL MIX FIX10\n")
    print("| Stocks | 2008-16: switch / equal / mix | 2017-26: switch / equal / mix | Worst drawdown: switch / equal | Passes |\n|---|---|---|---|---|")
    ok_all = True
    for un, _ in UNIVERSES:
        cells, ok = [], True
        for lo, hi in ((None, "2016"), ("2017", None)):
            x, e, mx = (st(S[(un, k)], lo, hi)["sharpe"] for k in ("NL SWITCH FIX10", "EQUAL FIX10", "NL MIX FIX10"))
            ok &= x > e and x > mx
            cells.append(f"{x:.2f} / {e:.2f} / {mx:.2f}")
        dx, de = st(S[(un, "NL SWITCH FIX10")])["mdd"], st(S[(un, "EQUAL FIX10")])["mdd"]
        if un == "All 68":
            ok &= dx >= de
        ok_all &= ok
        print(f"| {un} | {cells[0]} | {cells[1]} | {dx * 100:.0f}% / {de * 100:.0f}% | {'**yes**' if ok else 'no'} |")
    print(f"\nPasses (every set of stocks in both halves, and the drawdown on all 68): {'YES' if ok_all else 'NO'}")

    print("\n## 5. Does the regime matter? Sharpe with the stop, all 68\n")
    print("| Book | 2008-16 | 2017-26 | Full |\n|---|---|---|---|")
    for k in ("NL SWITCH FIX10", "FLIP FIX10", "ALWAYS BULL FIX10", "ALWAYS CALM FIX10", "NL MIX FIX10"):
        r = S[("All 68", k)]
        print(f"| {k} | {st(r, None, '2016')['sharpe']:.2f} | {st(r, '2017', None)['sharpe']:.2f} | {fmt(st(r))} |")

    print("\n## 6. Robustness, all 68 (NL SWITCH with the stop unless stated)\n")
    print("| Variant | Result | Sharpe 2008-16 ; 2017-26 | Beats EQUAL FIX10's Sharpe in both halves |\n|---|---|---|---|")
    e1, e2 = st(S[("All 68", "EQUAL FIX10")], None, "2016")["sharpe"], st(S[("All 68", "EQUAL FIX10")], "2017", None)["sharpe"]
    ROB = []

    def rob(label, r):
        a, b = st(r, None, "2016")["sharpe"], st(r, "2017", None)["sharpe"]
        ROB.append({"label": label, "full": st(r), "a": a, "b": b, "ok": a > e1 and b > e2})
        print(f"| {label} | {fmt(st(r))} | {a:.2f} ; {b:.2f} | {'yes' if a > e1 and b > e2 else 'no'} |")
    rob("As fixed", S[("All 68", "NL SWITCH FIX10")])
    for label, fn in ROBUST_STATES():
        rob(label, RS.daily(book(u68, CH, {m: fn(DG.DEC[m]) for m in MONTHS}), "FIX10"))
    rob("One-month picks, no cohorts", RS.daily(book(u68, CH, H=1), "FIX10"))
    rob("Costs 0.20%", DG.daily_cost(W[("All 68", "SWITCH")], "FIX10", 0.002))
    rob("Stop at 15%", RS.daily(W[("All 68", "SWITCH")], "FIX15"))
    rob(f"The second-best measure, {SECOND}", S[("All 68", SECOND)])

    print("\n## 7. Calendar years, all 68\n")
    keys = ["NL SWITCH FIX10", "NL MIX FIX10", "EQUAL FIX10", "GOLD SLEEVE FIX10"]
    Y = {k: DG.years(S[("All 68", k)]) for k in keys}
    Y["SPY"] = DG.years(P.SPY)
    upm = {}
    for m in MONTHS:
        upm.setdefault(m[:4], [0, 0])
        upm[m[:4]][0] += STATE[m] == "UP"
        upm[m[:4]][1] += 1
    print("| Year | UP months | NL SWITCH | NL MIX | EQUAL FIX10 | GOLD SLEEVE | SPY | SWITCH - EQUAL FIX10 |\n|---|---|---|---|---|---|---|---|")
    ahead = 0
    for y in sorted(Y["NL SWITCH FIX10"]):
        dlt = Y["NL SWITCH FIX10"][y] - Y["EQUAL FIX10"][y]
        ahead += dlt > 0
        um = f"{upm[y][0]} / {upm[y][1]}" if y in upm else "-"
        print(f"| {y} | {um} | " + " | ".join(f"{Y[k][y] * 100:+.1f}%" for k in keys + ["SPY"]) + f" | {dlt * 100:+.1f}pp |")
    print(f"\nAhead of EQUAL FIX10 in {ahead} of {len(Y['NL SWITCH FIX10'])} calendar years.")
    mt, mp = DG.monthly(S[("All 68", "NL SWITCH FIX10")]), DG.monthly(P.SPY)
    print("\nThe worst months: " + "; ".join(f"{k} {mt[k] * 100:+.1f}% (EQUAL FIX10 {me[k] * 100:+.1f}%, SPY {mp[k] * 100:+.1f}%)"
                                          for k in sorted(mt, key=mt.get)[:6]))

    print("\n## 8. Now\n")
    last = DAYS[-1]
    d_now = next(x for x in (RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    names_now = [t for t in RS.ALL68 if DG.level_before(t, d_now)]
    hist = {}
    for r in sorted(X.R, key=lambda r: r["as_of"]):
        hist.setdefault(r["ticker"], []).append(r["as_of"])

    def rows_before(d, month):
        out = dict(MEAS.get(month, {}))
        for t in names_now:
            if t not in out:
                ds_ = [x for x in hist.get(t, []) if x < d]
                if ds_:
                    out[t] = load_metrics(t, ds_[-1])
        return out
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
        else:
            formed = max(r["as_of"] for r in B.FIRST[lab].values())
            d = RG.plus(next(x for x in SPYD if x > formed), -1)
        s = STATE_FN(d)
        rows = rows_before(d, lab if back_m else "none")
        p = bull_pick(rows, names_now, CH) if s == "UP" else calm_pick(names_now, d)
        rows_out.append([lab, d, s, sorted(p or {}), {t: rows[t][CH if CH != "LABEL" else "FUND"] for t in (p or {}) if t in rows}])
        for t, x in (p or {t: 1 / len(names_now) for t in names_now}).items():
            target[t] = target.get(t, 0) + x / 3
    i = bisect.bisect_left(SPYD, d_now) - 1
    avg = statistics.fmean(NLD[i - 99:i + 1])
    i_w = bisect.bisect_left(NL_USE, d_now) - 1                 # the newest level, usable from d_now
    i_u = bisect.bisect_left(NL_USE, SPYD[i]) - 1               # the level the state uses (the last trading day before)
    LEVELS = {"level": NLD[i], "week": NL_DATES[i_u], "avg": avg, "dist": NLD[i] / avg - 1, "state": STATE_FN(d_now),
              "avg20": statistics.fmean(NLD[i - 119:i - 19])}
    print(f"- Net liquidity ${NLD[i] / 1e6:.3f} trillion (H.4.1 of {NL_DATES[i_u]}) against its 100-day average "
          f"${avg / 1e6:.3f} trillion ({(NLD[i] / avg - 1) * 100:+.1f}%): {'above' if NLD[i] > avg else 'below'} it")
    print(f"- Its 100-day average ${avg / 1e6:.3f} trillion against ${LEVELS['avg20'] / 1e6:.3f} trillion twenty trading "
          f"days earlier ({(avg / LEVELS['avg20'] - 1) * 100:+.2f}%): {'rising' if avg > LEVELS['avg20'] else 'falling'}")
    print(f"- The regime the book reads: {LEVELS['state']}")
    for j in range(i_w - 7, i_w + 1):
        print(f"  - {NL_DATES[j]}: total assets {TA[NL_DATES[j]] / 1e6:.3f}, TGA {TGA[NL_DATES[j]] / 1e6:.3f}, "
              f"RRP {RRP[NL_DATES[j]] / 1e6:.3f}, net {NL[j] / 1e6:.3f} ($ trillion)")
    print("\n| Formation | Decision day | Net liquidity | Pick |\n|---|---|---|---|")
    for lab, d, s, names, _ in rows_out:
        print(f"| {lab} | {d} | {s} ({'bulls' if s == 'UP' else 'calm'}) | {', '.join(names)} |")
    tgt = sorted(target.items(), key=lambda x: (-x[1], x[0]))
    groups = {}
    for t, x in tgt:
        groups.setdefault(round(x * 100, 1), []).append(t)
    print(f"\nTarget for the purchase on {d_now} ({len(tgt)} names; each monthly pick a third of the money; 10% stop on each):\n")
    print("| Weight | Names |\n|---|---|")
    for w in sorted(groups, reverse=True):
        print(f"| {w:.1f}% each | {', '.join(groups[w])} |")
    rows_now = rows_before(d_now, "none")
    top = sorted(names_now, key=lambda t: (-rows_now[t]["FUND"], -rows_now[t]["ADJ"]))[:24] if all(t in rows_now for t in names_now) else []
    print(f"\nIf net liquidity were UP today, the {CH} pick would be: {', '.join(sorted(bull_pick(rows_now, names_now, CH) or {}))}")
    print("The highest fundamental composites today: " + ", ".join(f"{t} {rows_now[t]['FUND']:.2f}" for t in top))

    if json_path:
        week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
        keep = [j for j in range(NDAYS) if j == 0 or j == NDAYS - 1 or week[j] != week[j + 1]]
        curves = {}
        for k in ("NL SWITCH FIX10", "NL MIX FIX10", "EQUAL FIX10", "GOLD SLEEVE FIX10", "SPY"):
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
        out = {"dates": [DAYS[j] for j in keep], "curves": curves, "stats": stats, "years": Y, "chosen": CH,
               "second": SECOND, "excess": EXC, "regime": [[B.ENTRY[m], STATE[m]] for m in MONTHS], "robust": ROB,
               "turnover": TURN, "passes": ok_all, "corr": CORR,
               "now": {"date": d_now, "rows": rows_out, "target": tgt, "levels": LEVELS}}
        with open(json_path, "w") as fh:
            json.dump(out, fh)


def posthoc(title="## POST-HOC (added after the first run)"):
    print(f"{title}: Sharpe with the stop, 2008-16 ; 2017-26 ; full result\n")
    u68 = RS.ALL68
    rank = sorted(MEASURES, key=lambda ms: (-st(RS.daily(book(u68, ms), "FIX10"), None, "2016")["sharpe"], MEASURES.index(ms)))
    ch = rank[0]
    print(f"(chosen measure as in the main run: {ch})\n")
    print(f"| Stocks | EQUAL FIX10 | NL SWITCH ({ch}) | BULL/EQUAL ({ch}) | BULL/EQUAL (LABEL) | GOLD SLEEVE | NL + GOLD | THREE |\n|---|---|---|---|---|---|---|---|")
    for un, u in UNIVERSES:
        D, G, R, _, _ = TS.sleeves(u)
        sw = book(u, ch)
        books = [{m: RS.equal(m, u) for m in MONTHS}, sw, book(u, ch, mode="BULLEQ"), book(u, "LABEL", mode="BULLEQ"), G,
                 mixw([(sw, 0.5), (G, 0.5)]), mixw([(D, 1 / 3), (G, 1 / 3), (R, 1 / 3)])]
        cells = []
        for Wk in books:
            r = RS.daily(Wk, "FIX10")
            cells.append(f"{st(r, None, '2016')['sharpe']:.2f} ; {st(r, '2017', None)['sharpe']:.2f} ; {fmt(st(r))}")
        print(f"| {un} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "posthoc" in args:
        posthoc()
    else:
        main(args[args.index("--json") + 1] if "--json" in args else None)
