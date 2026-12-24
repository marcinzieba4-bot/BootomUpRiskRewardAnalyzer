#!/usr/bin/env python3
"""
HINDSIGHT: mid- and long-term momentum from Ratio B and the EPP distance, switched by four macro regimes (gold, the
dollar, the ISM, net liquidity), weekly, on the 68 US stocks, 2008-2026. Prints the tables quoted in
staging/retrospective/REGIME_MOMENTUM.md.

FIXED in this docstring on 2026-12-06, before the first run; every signal, cell and book is printed.

THE DATA
- The panel is rb_epp_momentum.py's: weekly models as published, ISO weeks, bought at the first close after the
  week's latest as-of date. Total-return indexes, 0.10% costs on turnover.
- The regimes are read on the purchase day from data public strictly before it:
  - GOLD: the gold futures close above its 100-day average: UP, else DOWN (regime_select.py).
  - USD: the dollar index above its 100-day average: UP, else DOWN (regime_select.py).
  - ISM: the PMI proxy above its level three months earlier: UP, else DOWN (regime_select.py).
  - NETLIQ (new): net liquidity = the Fed's total assets less the Treasury General Account less the reverse
    repurchase agreements with others. All three are H.4.1 Wednesday levels (data/fed_total_assets_h41.csv,
    data/fed_tga_h41.csv, data/fed_rrp_others_h41.csv), each used from the Friday after. NETLIQ is UP if the latest
    level is above the average of the last 20 levels (about 100 trading days, like gold and the dollar), else DOWN.

THE SIGNALS (10)
PRICE, GAP, POS, FLOOR and BAND as defined in rb_epp_momentum.py, at lookbacks L of 26 and 52 weeks:
- PRICE, GAP and POS skip the latest 4 weeks, so they measure weeks k-L to k-4. This avoids the 1-4 week reversal
  rb_epp_momentum.py found.
- FLOOR and BAND run to week k.
- Momentum is the stated direction: rising is bullish.

THE BOOK
- The top third of the listed names by the signal, equal weight.
- H = 13: thirteen overlapping cohorts, each held 13 weeks, so a thirteenth is replaced each week.
- Benchmark: EQUAL (all listed names).
- The bottom third is built the same way. The SPREAD is the top third's weekly return less the bottom third's.

PART 1, UNCONDITIONAL. Each signal's top third against EQUAL. The pass rule of rb_epp_momentum.py:
- the excess is above 0 in all four cells (stock halves A and B, each in 2008-2016 and 2017-2026) and on NEW44;
- t >= 2 on all 68;
- beyond PRICE, it beats the PRICE book of the same lookback in all four cells.
10 signals: about half a false pass by chance.

PART 2, THE MAP.
- For each signal and regime, the mean weekly SPREAD in one state against the other (Welch t).
- A cell REPLICATES if |t| >= 2 and the difference has the same sign in 2008-2016 and in 2017-2026.
- 40 cells: about two false replications by chance.
- t is optimistic, because states persist and cohorts overlap.

PART 3, THE STRATEGIES.
There are 20 candidates: each signal's top third (momentum) or its bottom third (reversal). Each week the chosen
candidate forms the new cohort; no choice means an EQUAL cohort. The book is always the mean of the last 13 cohorts,
so a switch happens gradually.
- RM-WF, walk-forward:
  - Learning sums are kept per candidate and per regime state. They use the SPREAD of the weeks already realized
    (j < k), from the 14th week after each signal's first pick.
  - Each regime in a known state gives a candidate its past mean signed SPREAD in that state, with at least 52 weeks
    in the state.
  - The score is the mean over the regimes that give one, at least 2 of 4.
  - Hold the best candidate if its score is above 0.
  - Control C-WF: the same with the unconditional past mean, over at least 104 weeks.
  - Learned and run inside each universe (A, B, all 68, NEW44).
  - PASSES if:
    - its excess over EQUAL is above 0 in all four cells and on NEW44;
    - t >= 2 on all 68;
    - it beats C-WF in all four cells.
- RM-SPLIT-GOLD, -USD, -ISM, -NETLIQ and -ALL, chosen on 2008-2016 and judged on 2017-2026:
  - For each regime and state, the candidate with the best mean signed SPREAD over the 2008-2016 weeks in that
    state, with at least 52 weeks.
  - -ALL scores each candidate by the mean over the four regimes of its 2008-2016 mean in each regime's current
    state, and holds the best if above 0.
  - Control C-SPLIT: the best candidate over all 2008-2016 weeks, held throughout.
  - Learned inside each universe.
  - PASSES if, in 2017-2026:
    - its excess over EQUAL is above 0 on A, on B and on NEW44;
    - t >= 2 on all 68;
    - it beats C-SPLIT on A, on B and on all 68.
- 6 strategies: about a third of a false pass by chance.
- Also printed: CAGR, volatility, Sharpe and worst drawdown on the weekly path, for each book against EQUAL and SPY,
  2008-2026 and 2017-2026.

PART 4, NOW: the four states this week and each strategy's current choice.

Labels only: nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one
rule"). Reads only.

    python3 staging/retrospective/regime_momentum.py             # Parts 1-4 (fixed above)
    python3 staging/retrospective/regime_momentum.py posthoc     # Part 5, POST-HOC, labelled

PART 5, POST-HOC (added after the first run, which passed nothing). Of the map's 40 cells, one replicated: PRICE 26w
under USD. Its spread was -15.9 points a year (momentum when the dollar is down, reversal when it is up), -15.4 in
2008-2016 and -16.0 in 2017-2026. That is 1 of 40, about what chance gives, but it agrees with regime_select.py's
dollar and gold risk axis. Everything below is read from that cell, IN SAMPLE.
- D1, DOLLAR MOMENTUM SWITCH. USD DOWN: hold PRICE 26w's top third. USD UP: hold its bottom third. H = 13.
  - Judged by Part 1's rule against EQUAL: the four cells, NEW44 and t >= 2 on all 68.
  - The plateau around it:
    - the dollar's average at 50 and 200 days;
    - lookbacks of 13 and 52 weeks;
    - GAP (the EPP distance) and POS (Ratio B) in place of PRICE.
- D2, the long/short form: long D1's third and short the opposite third. Gross of borrowing costs.
- D3, RISK AXIS: gold and the dollar must agree. Gold UP with the dollar DOWN: the top third. Gold DOWN with the
  dollar UP: the bottom third. Otherwise an EQUAL cohort.
- D4, NETLIQ FLOOR: NETLIQ UP: FLOOR 52w's top third. Otherwise an EQUAL cohort. Read from the map's FLOOR and
  NETLIQ cells (+7.1 and +9.2, the same sign in both halves, t 1.6-1.7).
- D5, COMBO (added after the first post-hoc run showed D1 and the VOL SWITCH barely correlated): D1 and the VOL
  SWITCH 50/50, rebalanced weekly. Judged like D1.
- Every D book's excess over EQUAL on 2010-2026 alone, without 2009's rebound.
- The overlap with GOLD_SWITCH.md: the weekly correlation of D1's excess with a weekly H = 13 VOL SWITCH. The VOL
  SWITCH holds the high-volatility third when gold is UP and the low third when it is DOWN.
- The weekly path (CAGR, volatility, Sharpe, worst drawdown) by period:
  - D1 to D4 and VOL SWITCH;
  - D1 blended 50/50 with EQUAL, rebalanced weekly;
  - EQUAL and SPY.
- Now: each book's current choice.
"""
import bisect
import contextlib
import csv
import datetime as dt
import io
import math
import os
import statistics
import sys
from collections import defaultdict

os.environ.setdefault("RETRO_UNIVERSE", "wide")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import rb_epp_momentum as M  # noqa: E402  (the weekly panel)
    import regime_select as RG   # noqa: E402  (gold, dollar and ISM states)

WK, RET, ENTRY, WEEKS = M.WK, M.RET, M.ENTRY, M.WEEKS
NW = len(WK)
COST = M.COST
ALL68, HALF, NEW44 = M.ALL68, M.HALF, M.NEW44
UNIV = {"A": HALF["A"], "B": HALF["B"], "all": ALL68, "new": NEW44}
FIRST = M.HALF_YEAR
SECOND = [not x for x in FIRST]
H = 13
SKIP = 4
LOOKS = (26, 52)
NAMES = ("PRICE", "GAP", "POS", "FLOOR", "BAND")
SIGS = [(n, L) for n in NAMES for L in LOOKS]
CANDS = [(n, L, s) for (n, L) in SIGS for s in (1, -1)]
REG = ("GOLD", "USD", "ISM", "NETLIQ")


# ---- regimes ----
def load_csv(name):
    with open(os.path.join(HERE, "data", name)) as fh:
        rows = sorted((r["date"], float(r["value"])) for r in csv.DictReader(l for l in fh if not l.startswith("#")))
    assert all(v > -9000 for _, v in rows), name
    return rows


TA, TGA, RRP = (dict(load_csv(f)) for f in ("fed_total_assets_h41.csv", "fed_tga_h41.csv", "fed_rrp_others_h41.csv"))
NL_DATES = sorted(set(TA) & set(TGA) & set(RRP))
assert len(NL_DATES) >= 1200 and len(NL_DATES) == len(TA), (len(NL_DATES), len(TA))
NL = [TA[d] - TGA[d] - RRP[d] for d in NL_DATES]
NL_USE = [(dt.date.fromisoformat(d) + dt.timedelta(days=2)).isoformat() for d in NL_DATES]


def netliq(d):
    i = bisect.bisect_left(NL_USE, d) - 1          # the last level usable strictly before d
    if i < 19:
        return None
    return "UP" if NL[i] > statistics.fmean(NL[i - 19:i + 1]) else "DOWN"


STATES = {r: [] for r in REG}
for k in range(NW):
    d = ENTRY[WK[k]]
    g = RG.regimes(d)
    STATES["GOLD"].append(g["GOLD"])
    STATES["USD"].append(g["USD"])
    STATES["ISM"].append(g["ISM"])
    STATES["NETLIQ"].append(netliq(d))
PAIR = {r: ("UP", "DOWN") for r in REG}


# ---- signals ----
SIG = {}


def signal(name, L, k):
    key = (name, L, k)
    if key not in SIG:
        out = {}
        if k - L >= 0:
            for t in WEEKS[WK[k]]:
                if name in ("PRICE", "GAP", "POS"):
                    if t not in WEEKS[WK[k - SKIP]]:
                        continue
                    v = M.raw(t, k - SKIP, L - SKIP, name)
                else:
                    v = M.raw(t, k, L, name)
                if v is not None:
                    out[t] = v
        SIG[key] = out
    return SIG[key]


def pick(name, L, sign, k, u, part="top"):
    s = {t: sign * v for t, v in signal(name, L, k).items() if t in u and t in RET[k]}
    if len(s) < 9:
        return None
    xs = sorted(s, key=lambda t: (-s[t], t))
    n = round(len(xs) / 3)
    chosen = xs[:n] if part == "top" else xs[-n:]
    return {t: 1 / n for t in chosen}


def run(chooser, u, cost=COST):
    """chooser(k) -> weights or None (an EQUAL cohort). Weekly (book, EQUAL) returns after costs, H cohorts."""
    cohorts, rb, re_, prev_b, prev_e = [], [], [], {}, {}
    for k in range(NW):
        names = [t for t in RET[k] if t in u]
        eq = {t: 1 / len(names) for t in names} if names else {}
        sel = chooser(k)
        cohorts = ([sel if sel is not None else eq] + cohorts)[:H]
        w = defaultdict(float)
        for c in cohorts:
            for t, x in c.items():
                if t in RET[k]:
                    w[t] += x / len(cohorts)
        tot = sum(w.values())
        w = {t: x / tot for t, x in w.items()} if tot else eq
        for ww, prev, out in ((w, prev_b, rb), (eq, prev_e, re_)):
            turn = sum(abs(ww.get(t, 0) - prev.get(t, 0)) for t in set(ww) | set(prev))
            out.append(sum(x * RET[k][t] for t, x in ww.items()) - cost * turn)
        prev_b, prev_e = w, eq
    return rb, re_


def ex_stats(rb, re_, mask=None):
    idx = [i for i in range(len(rb)) if mask is None or mask[i]]
    d = [rb[i] - re_[i] for i in idx]
    mu, sd = statistics.fmean(d), statistics.stdev(d)
    return {"ex": mu * 52, "t": mu / sd * math.sqrt(len(d)) if sd else 0.0}


# ---- the candidate books, per universe ----
TOP, BOT, START = {}, {}, {}
for (n, L) in SIGS:
    START[(n, L)] = next(k for k in range(NW) if pick(n, L, 1, k, ALL68) is not None) + H
    for un, u in UNIV.items():
        TOP[(n, L, un)] = run(lambda k, n=n, L=L, u=u: pick(n, L, 1, k, u, "top"), u)
        BOT[(n, L, un)] = run(lambda k, n=n, L=L, u=u: pick(n, L, 1, k, u, "bottom"), u)


def spread(n, L, un):
    return [a - b for a, b in zip(TOP[(n, L, un)][0], BOT[(n, L, un)][0])]


SPREAD = {(n, L, un): spread(n, L, un) for (n, L) in SIGS for un in UNIV}
CELLS = (("A1", "A", FIRST), ("A2", "A", SECOND), ("B1", "B", FIRST), ("B2", "B", SECOND))


def judge(rb_of):
    """rb_of(un) -> (book, EQUAL) weekly returns. The four cells, all 68 and NEW44."""
    c = {}
    for key, un, mask in CELLS:
        c[key] = ex_stats(*rb_of(un), mask)
    c["all"] = ex_stats(*rb_of("all"))
    c["new"] = ex_stats(*rb_of("new"))
    return c


def welch(a, b):
    if len(a) < 10 or len(b) < 10:
        return None
    va, vb = statistics.variance(a), statistics.variance(b)
    return (statistics.fmean(a) - statistics.fmean(b)) / math.sqrt(va / len(a) + vb / len(b))


# ---- part 1 ----
def part1():
    print(f"HINDSIGHT. {NW} weeks, {ENTRY[WK[0]]} to {M.END}; 68 tickers; H = {H}; after 0.10% costs.\n")
    print("## 1. Unconditional momentum: the top third against EQUAL (%/yr)\n")
    print("| Signal | First week | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | NEW44 | vs PRICE: A1, A2, B1, B2 | "
          "Bottom third (t) | Top - bottom (t) | Corr. with PRICE | Passes |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    J = {}
    for (n, L) in SIGS:
        c = judge(lambda un: TOP[(n, L, un)])
        J[(n, L)] = c
        ctrl = J[("PRICE", L)]
        vs = [c[k]["ex"] - ctrl[k]["ex"] for k in ("A1", "A2", "B1", "B2")]
        ok = all(c[k]["ex"] > 0 for k in ("A1", "A2", "B1", "B2")) and c["new"]["ex"] > 0 and c["all"]["t"] >= 2
        if n != "PRICE":
            ok = ok and all(v > 0 for v in vs)
        bot = ex_stats(*BOT[(n, L, "all")])
        sp = SPREAD[(n, L, "all")][START[(n, L)]:]
        spt = statistics.fmean(sp) / statistics.stdev(sp) * math.sqrt(len(sp))
        cs = []
        for k in range(START[(n, L)], NW, 4):
            a, p = signal(n, L, k), signal("PRICE", L, k)
            ts = [t for t in a if t in p]
            if len(ts) >= 9:
                ra, rp = M.ranks({t: a[t] for t in ts}), M.ranks({t: p[t] for t in ts})
                ma, mp = statistics.fmean(ra.values()), statistics.fmean(rp.values())
                den = math.sqrt(sum((ra[t] - ma) ** 2 for t in ts) * sum((rp[t] - mp) ** 2 for t in ts))
                cs.append(sum((ra[t] - ma) * (rp[t] - mp) for t in ts) / den if den else 0)
        print(f"| {n} {L}w | {ENTRY[WK[START[(n, L)]]]} | " + " | ".join(f"{c[k]['ex'] * 100:+.1f}" for k in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}, {c['all']['t']:+.2f} | {c['new']['ex'] * 100:+.1f} | "
              + ("-" if n == "PRICE" else ", ".join(f"{v * 100:+.1f}" for v in vs))
              + f" | {bot['ex'] * 100:+.1f} ({bot['t']:+.2f}) | {statistics.fmean(sp) * 5200:+.1f} ({spt:+.2f}) | {statistics.fmean(cs):+.2f} | "
              + ("**yes**" if ok else "no") + " |")
    return J


# ---- part 2 ----
def part2():
    print("\n## 2. The map: the SPREAD (top third less bottom third, %/yr) in each regime state\n")
    print("| Signal | Regime | UP | DOWN | UP - DOWN | Welch t | 2008-16 ; 2017-26 | Weeks UP / DOWN | Replicates |")
    print("|---|---|---|---|---|---|---|---|---|")
    reps = []
    for (n, L) in SIGS:
        sp = SPREAD[(n, L, "all")]
        for r in REG:
            by = {s: [sp[k] for k in range(START[(n, L)], NW) if STATES[r][k] == s] for s in PAIR[r]}
            t_ = welch(by["UP"], by["DOWN"])
            halves = []
            for mask in (FIRST, SECOND):
                u_ = [sp[k] for k in range(START[(n, L)], NW) if mask[k] and STATES[r][k] == "UP"]
                d_ = [sp[k] for k in range(START[(n, L)], NW) if mask[k] and STATES[r][k] == "DOWN"]
                halves.append(statistics.fmean(u_) - statistics.fmean(d_) if len(u_) > 4 and len(d_) > 4 else None)
            diff = statistics.fmean(by["UP"]) - statistics.fmean(by["DOWN"])
            ok = t_ is not None and abs(t_) >= 2 and None not in halves and all((h > 0) == (diff > 0) for h in halves)
            if ok:
                reps.append(f"{n} {L}w {r} {diff * 5200:+.1f}")
            f = lambda x: "-" if x is None else f"{x * 5200:+.1f}"
            print(f"| {n} {L}w | {r} | {statistics.fmean(by['UP']) * 5200:+.1f} | {statistics.fmean(by['DOWN']) * 5200:+.1f} | "
                  f"{diff * 5200:+.1f} | {t_:+.2f} | {f(halves[0])} ; {f(halves[1])} | {len(by['UP'])} / {len(by['DOWN'])} | "
                  f"{'**yes**' if ok else 'no'} |")
    print(f"\nReplicating: {'; '.join(reps) or 'none'} (of {len(SIGS) * len(REG)}; about two expected by chance)")


# ---- part 3: strategies ----
def wf_choosers(un):
    """(RM-WF, C-WF) choosers for universe un, learning only from realized weeks."""
    sums = defaultdict(float)
    cnt = defaultdict(int)
    choice = {"rm": [None] * NW, "c": [None] * NW}
    for k in range(NW):
        j = k - 1
        if j >= 0:
            for (n, L) in SIGS:
                if j < START[(n, L)]:
                    continue
                x = SPREAD[(n, L, un)][j]
                sums[(n, L, "ALL")] += x
                cnt[(n, L, "ALL")] += 1
                for r in REG:
                    s = STATES[r][j]
                    if s is not None:
                        sums[(n, L, r, s)] += x
                        cnt[(n, L, r, s)] += 1
        best_rm = best_c = None
        for (n, L, sg) in CANDS:
            parts = []
            for r in REG:
                s = STATES[r][k]
                if s is not None and cnt[(n, L, r, s)] >= 52:
                    parts.append(sg * sums[(n, L, r, s)] / cnt[(n, L, r, s)])
            if len(parts) >= 2:
                v = statistics.fmean(parts)
                if v > 0 and (best_rm is None or v > best_rm[0]):
                    best_rm = (v, (n, L, sg))
            if cnt[(n, L, "ALL")] >= 104:
                v = sg * sums[(n, L, "ALL")] / cnt[(n, L, "ALL")]
                if v > 0 and (best_c is None or v > best_c[0]):
                    best_c = (v, (n, L, sg))
        choice["rm"][k] = best_rm[1] if best_rm else None
        choice["c"][k] = best_c[1] if best_c else None
    return choice


def as_chooser(ch, u):
    return lambda k: None if ch[k] is None else pick(ch[k][0], ch[k][1], ch[k][2], k, u, "top")


def split_choices(un):
    """{book: [choice per week]} for the RM-SPLIT books and C-SPLIT, learned on the 2008-2016 weeks of un."""
    train = {}
    for (n, L) in SIGS:
        sp = SPREAD[(n, L, un)]
        ks = [k for k in range(START[(n, L)], NW) if FIRST[k]]
        train[(n, L, "ALL")] = (statistics.fmean(sp[k] for k in ks), len(ks))
        for r in REG:
            for s in PAIR[r]:
                xs = [sp[k] for k in ks if STATES[r][k] == s]
                train[(n, L, r, s)] = (statistics.fmean(xs) if xs else 0.0, len(xs))
    ctrl = max(CANDS, key=lambda c: c[2] * train[(c[0], c[1], "ALL")][0])
    out = {"C-SPLIT": [ctrl] * NW}
    for r in REG:
        best = {}
        for s in PAIR[r]:
            ok = [c for c in CANDS if train[(c[0], c[1], r, s)][1] >= 52]
            best[s] = max(ok, key=lambda c: c[2] * train[(c[0], c[1], r, s)][0]) if ok else ctrl
        out[f"RM-SPLIT-{r}"] = [best.get(STATES[r][k], ctrl) if STATES[r][k] else ctrl for k in range(NW)]
        out[f"_rule_{r}"] = best
    ch = []
    for k in range(NW):
        bestv = None
        for c in CANDS:
            parts = [c[2] * train[(c[0], c[1], r, STATES[r][k])][0] for r in REG
                     if STATES[r][k] is not None and train[(c[0], c[1], r, STATES[r][k])][1] >= 52]
            if len(parts) >= 2:
                v = statistics.fmean(parts)
                if v > 0 and (bestv is None or v > bestv[0]):
                    bestv = (v, c)
        ch.append(bestv[1] if bestv else None)
    out["RM-SPLIT-ALL"] = ch
    out["_ctrl"] = ctrl
    return out


def path_stats(r, mask=None):
    xs = [r[i] for i in range(len(r)) if mask is None or mask[i]]
    v, peak, mdd = 1.0, 1.0, 0.0
    for x in xs:
        v *= 1 + x
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    yrs = len(xs) / 52.18
    sd = statistics.stdev(xs)
    return {"cagr": v ** (1 / yrs) - 1, "vol": sd * math.sqrt(52), "sh": statistics.fmean(xs) / sd * math.sqrt(52), "mdd": mdd}


def spy_weekly():
    out = []
    for k in range(NW):
        e0, e1 = ENTRY[WK[k]], ENTRY[WK[k + 1]] if k + 1 < NW else M.END
        out.append(M.level("SPY", e1) / M.level("SPY", e0) - 1 if e1 > e0 else 0.0)
    return out


def fmt_choice(c):
    return "EQUAL" if c is None else f"{c[0]} {c[1]}w {'top (momentum)' if c[2] > 0 else 'bottom (reversal)'}"


def part3():
    print("\n## 3. The strategies\n")
    WF = {un: wf_choosers(un) for un in UNIV}
    SP = {un: split_choices(un) for un in UNIV}
    BOOKS = {}
    for un, u in UNIV.items():
        BOOKS[("RM-WF", un)] = run(as_chooser(WF[un]["rm"], u), u)
        BOOKS[("C-WF", un)] = run(as_chooser(WF[un]["c"], u), u)
        for b in ("RM-SPLIT-GOLD", "RM-SPLIT-USD", "RM-SPLIT-ISM", "RM-SPLIT-NETLIQ", "RM-SPLIT-ALL", "C-SPLIT"):
            BOOKS[(b, un)] = run(as_chooser(SP[un][b], u), u)

    print("### 3a. RM-WF, walk-forward (excess over EQUAL, %/yr)\n")
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | NEW44 | vs C-WF: A1, A2, B1, B2 | Passes |")
    print("|---|---|---|---|---|---|---|---|---|")
    cw = judge(lambda un: BOOKS[("C-WF", un)])
    for b in ("RM-WF", "C-WF"):
        c = judge(lambda un: BOOKS[(b, un)])
        vs = [c[k]["ex"] - cw[k]["ex"] for k in ("A1", "A2", "B1", "B2")]
        ok = (b == "RM-WF" and all(c[k]["ex"] > 0 for k in ("A1", "A2", "B1", "B2")) and c["new"]["ex"] > 0
              and c["all"]["t"] >= 2 and all(v > 0 for v in vs))
        print(f"| {b} | " + " | ".join(f"{c[k]['ex'] * 100:+.1f}" for k in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}, {c['all']['t']:+.2f} | {c['new']['ex'] * 100:+.1f} | "
              + ("-" if b == "C-WF" else ", ".join(f"{v * 100:+.1f}" for v in vs)) + f" | {'-' if b == 'C-WF' else ('**yes**' if ok else 'no')} |")
    share = defaultdict(int)
    for c in WF["all"]["rm"]:
        share[fmt_choice(c)] += 1
    print("\nRM-WF's choices on all 68 (weeks): " + "; ".join(f"{k} {v}" for k, v in sorted(share.items(), key=lambda x: -x[1])))
    share = defaultdict(int)
    for c in WF["all"]["c"]:
        share[fmt_choice(c)] += 1
    print("C-WF's choices on all 68 (weeks): " + "; ".join(f"{k} {v}" for k, v in sorted(share.items(), key=lambda x: -x[1])))

    print("\n### 3b. RM-SPLIT, chosen on 2008-2016, judged on 2017-2026 (excess over EQUAL, %/yr)\n")
    print("The rules chosen on all 68's 2008-2016 weeks:\n")
    for r in REG:
        rule = SP["all"][f"_rule_{r}"]
        print(f"- {r}: UP -> {fmt_choice(rule['UP'])}; DOWN -> {fmt_choice(rule['DOWN'])}")
    print(f"- C-SPLIT (no regime): {fmt_choice(SP['all']['_ctrl'])}\n")
    print("| Book | A 17-26 | B 17-26 | NEW44 17-26 | All 68 17-26: excess, t | vs C-SPLIT: A, B, all | 2008-16 all 68 (in sample) | Passes |")
    print("|---|---|---|---|---|---|---|---|")
    cs = {un: ex_stats(*BOOKS[("C-SPLIT", un)], SECOND) for un in UNIV}
    for b in ("RM-SPLIT-GOLD", "RM-SPLIT-USD", "RM-SPLIT-ISM", "RM-SPLIT-NETLIQ", "RM-SPLIT-ALL", "C-SPLIT"):
        c = {un: ex_stats(*BOOKS[(b, un)], SECOND) for un in UNIV}
        ins = ex_stats(*BOOKS[(b, "all")], FIRST)
        vs = [c[un]["ex"] - cs[un]["ex"] for un in ("A", "B", "all")]
        ok = (b != "C-SPLIT" and c["A"]["ex"] > 0 and c["B"]["ex"] > 0 and c["new"]["ex"] > 0 and c["all"]["t"] >= 2
              and all(v > 0 for v in vs))
        print(f"| {b} | {c['A']['ex'] * 100:+.1f} | {c['B']['ex'] * 100:+.1f} | {c['new']['ex'] * 100:+.1f} | "
              f"{c['all']['ex'] * 100:+.1f}, {c['all']['t']:+.2f} | "
              + ("-" if b == "C-SPLIT" else ", ".join(f"{v * 100:+.1f}" for v in vs))
              + f" | {ins['ex'] * 100:+.1f}, {ins['t']:+.2f} | {'-' if b == 'C-SPLIT' else ('**yes**' if ok else 'no')} |")

    print("\n### 3c. The books on the weekly path, all 68\n")
    spy = spy_weekly()
    eq = BOOKS[("C-WF", "all")][1]
    rows = [("EQUAL", eq), ("SPY", spy)] + [(b, BOOKS[(b, "all")][0]) for b in
            ("RM-WF", "C-WF", "RM-SPLIT-GOLD", "RM-SPLIT-USD", "RM-SPLIT-ISM", "RM-SPLIT-NETLIQ", "RM-SPLIT-ALL", "C-SPLIT")]
    print("| Book | 2008-2026: CAGR, vol, Sharpe, worst DD | 2017-2026: CAGR, vol, Sharpe, worst DD |")
    print("|---|---|---|")
    for name, r in rows:
        a, b = path_stats(r), path_stats(r, SECOND)
        f = lambda s: f"{s['cagr'] * 100:+.1f}%, {s['vol'] * 100:.0f}%, {s['sh']:.2f}, {s['mdd'] * 100:.0f}%"
        print(f"| {name} | {f(a)} | {f(b)} |")
    return WF, SP, BOOKS


def part4(WF, SP):
    k = NW - 1
    print(f"\n## 4. Now (week of {WK[k][0]}-W{WK[k][1]:02d}, purchase {ENTRY[WK[k]]})\n")
    print("- States: " + ", ".join(f"{r} {STATES[r][k]}" for r in REG))
    for b, ch in (("RM-WF", WF["all"]["rm"][k]), ("C-WF", WF["all"]["c"][k]),
                  *[(x, SP["all"][x][k]) for x in ("RM-SPLIT-GOLD", "RM-SPLIT-USD", "RM-SPLIT-ISM", "RM-SPLIT-NETLIQ", "RM-SPLIT-ALL", "C-SPLIT")]):
        names = "" if ch is None else ", ".join(sorted(pick(ch[0], ch[1], ch[2], k, ALL68, "top")))
        print(f"- {b}: {fmt_choice(ch)}" + (f": this week's new cohort {names}" if names else ""))


# ---- part 5: POST-HOC ----
def posthoc():
    print("# PART 5, POST-HOC (labelled; IN SAMPLE, read from the map's one replicating cell). Hypotheses, never inputs.\n")

    def usd(k, n=100):
        return RG.state_n("USD", ENTRY[WK[k]], n)

    def gold(k, n=100):
        return RG.state_n("GOLD", ENTRY[WK[k]], n)

    def d1(sig="PRICE", L=26, n=100):
        def ch(u):
            def f(k):
                s = usd(k, n)
                return None if s is None else pick(sig, L, 1, k, u, "top" if s == "DOWN" else "bottom")
            return f
        return ch

    def d3(u):
        def f(k):
            g, d = gold(k), usd(k)
            if g == "UP" and d == "DOWN":
                return pick("PRICE", 26, 1, k, u, "top")
            if g == "DOWN" and d == "UP":
                return pick("PRICE", 26, 1, k, u, "bottom")
            return None
        return f

    def d4(u):
        return lambda k: pick("FLOOR", 52, 1, k, u, "top") if STATES["NETLIQ"][k] == "UP" else None

    VOLS = {}

    def vol_pick(k, u, hi):
        key = (k, u, hi)
        if key not in VOLS:
            vs = sorted((x, t) for t in RET[k] if t in u for x in [RG.vol_of(t, ENTRY[WK[k]])] if x is not None)
            m = round(len(vs) / 3)
            names = [t for _, t in (vs[-m:] if hi else vs[:m])]
            VOLS[key] = {t: 1 / len(names) for t in names} if len(names) >= 3 else None
        return VOLS[key]

    def volsw(u):
        def f(k):
            g = gold(k)
            return None if g is None else vol_pick(k, u, g == "UP")
        return f

    def judge_ch(mk):
        books = {un: run(mk(u), u) for un, u in UNIV.items()}
        return judge(lambda un: books[un]), books

    print("## D1. The dollar momentum switch and its plateau (excess over EQUAL, %/yr; H = 13)\n")
    print("| Variant | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | NEW44 | Would pass |\n|---|---|---|---|---|---|---|---|")
    D = {}
    for label, args in (("D1: PRICE 26w, USD 100d", ("PRICE", 26, 100)), ("USD 50d", ("PRICE", 26, 50)), ("USD 200d", ("PRICE", 26, 200)),
                        ("PRICE 13w", ("PRICE", 13, 100)), ("PRICE 52w", ("PRICE", 52, 100)),
                        ("GAP 26w (EPP distance)", ("GAP", 26, 100)), ("POS 26w (Ratio B)", ("POS", 26, 100)),
                        ("GAP 52w", ("GAP", 52, 100)), ("POS 52w", ("POS", 52, 100))):
        c, books = judge_ch(d1(*args))
        D[label] = (c, books)
        ok = all(c[x]["ex"] > 0 for x in ("A1", "A2", "B1", "B2")) and c["new"]["ex"] > 0 and c["all"]["t"] >= 2
        print(f"| {label} | " + " | ".join(f"{c[x]['ex'] * 100:+.1f}" for x in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}, {c['all']['t']:+.2f} | {c['new']['ex'] * 100:+.1f} | {'yes' if ok else 'no'} |")

    print("\n## D2-D4 and the VOL SWITCH (excess over EQUAL, %/yr; H = 13)\n")
    print("| Book | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | NEW44 | Would pass |\n|---|---|---|---|---|---|---|---|")

    def opp(u):
        def f(k):
            s = usd(k)
            return None if s is None else pick("PRICE", 26, 1, k, u, "bottom" if s == "DOWN" else "top")
        return f
    ls = {}
    for un, u in UNIV.items():
        lo, eq = D["D1: PRICE 26w, USD 100d"][1][un]
        sh, _ = run(opp(u), u)
        ls[un] = ([a - b for a, b in zip(lo, sh)], [0.0] * NW)
    c2 = judge(lambda un: ls[un])
    c3, b3 = judge_ch(d3)
    c4, b4 = judge_ch(d4)
    cv, bv = judge_ch(volsw)
    for label, c in (("D2 long/short (return, not excess)", c2), ("D3 RISK AXIS", c3), ("D4 NETLIQ FLOOR", c4), ("VOL SWITCH (weekly)", cv)):
        ok = all(c[x]["ex"] > 0 for x in ("A1", "A2", "B1", "B2")) and c["new"]["ex"] > 0 and c["all"]["t"] >= 2
        print(f"| {label} | " + " | ".join(f"{c[x]['ex'] * 100:+.1f}" for x in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}, {c['all']['t']:+.2f} | {c['new']['ex'] * 100:+.1f} | {'yes' if ok else 'no'} |")

    combo = {un: ([(a + b) / 2 for a, b in zip(D["D1: PRICE 26w, USD 100d"][1][un][0], bv[un][0])], bv[un][1]) for un in UNIV}
    c5 = judge(lambda un: combo[un])
    ok = all(c5[x]["ex"] > 0 for x in ("A1", "A2", "B1", "B2")) and c5["new"]["ex"] > 0 and c5["all"]["t"] >= 2
    print(f"| D5 COMBO (D1 + VOL SWITCH, 50/50) | " + " | ".join(f"{c5[x]['ex'] * 100:+.1f}" for x in ("A1", "A2", "B1", "B2"))
          + f" | {c5['all']['ex'] * 100:+.1f}, {c5['all']['t']:+.2f} | {c5['new']['ex'] * 100:+.1f} | {'yes' if ok else 'no'} |")
    no09 = [ENTRY[WK[k]] >= "2010-01-01" for k in range(NW)]
    print("\nWithout 2009 (2010-2026, all 68; excess over EQUAL %/yr, t): " + "; ".join(
        f"{lab} {ex_stats(*bk, no09)['ex'] * 100:+.1f}, {ex_stats(*bk, no09)['t']:+.2f}" for lab, bk in
        (("D1", D["D1: PRICE 26w, USD 100d"][1]["all"]), ("D3", b3["all"]), ("D4", b4["all"]), ("VOL SWITCH", bv["all"]), ("D5 COMBO", combo["all"]))))
    rb1, eq = D["D1: PRICE 26w, USD 100d"][1]["all"]
    x1 = [a - b for a, b in zip(rb1, eq)]
    xv = [a - b for a, b in zip(bv["all"][0], eq)]
    x3 = [a - b for a, b in zip(b3["all"][0], eq)]
    corr = lambda a, b: statistics.correlation(a[60:], b[60:])
    print(f"\nWeekly correlation of the excess over EQUAL: D1 with VOL SWITCH {corr(x1, xv):+.2f}; D3 with VOL SWITCH {corr(x3, xv):+.2f}")
    up = [k for k in range(NW) if usd(k) == "UP"]
    print(f"USD UP in {len(up)} of {NW} weeks; gold and dollar agree (risk-on or risk-off) in "
          f"{sum(1 for k in range(NW) if (gold(k), usd(k)) in (('UP', 'DOWN'), ('DOWN', 'UP')))} weeks")

    print("\n## The weekly path, all 68 (CAGR, volatility, Sharpe, worst drawdown)\n")
    spy = spy_weekly()
    blend = [0.5 * a + 0.5 * b for a, b in zip(rb1, eq)]
    rows = [("EQUAL", eq), ("SPY", spy), ("D1 DOLLAR MOMENTUM", rb1), ("D1 50/50 with EQUAL", blend),
            ("D2 long/short (gross of borrow)", ls["all"][0]), ("D3 RISK AXIS", b3["all"][0]), ("D4 NETLIQ FLOOR", b4["all"][0]),
            ("VOL SWITCH (weekly)", bv["all"][0]), ("D5 COMBO", combo["all"][0])]
    print("| Book | 2008-2026 | 2008-2016 | 2017-2026 |\n|---|---|---|---|")
    f = lambda s: f"{s['cagr'] * 100:+.1f}%, {s['vol'] * 100:.0f}%, {s['sh']:.2f}, {s['mdd'] * 100:.0f}%"
    for name, r in rows:
        print(f"| {name} | {f(path_stats(r))} | {f(path_stats(r, FIRST))} | {f(path_stats(r, SECOND))} |")
    print("\nCalendar years, all 68 (return %)\n")
    yrs = defaultdict(lambda: [1.0, 1.0, 1.0, 1.0, 1.0])
    for k in range(NW):
        y = ENTRY[WK[k]][:4]
        for i, r in enumerate((eq, spy, rb1, bv["all"][0], combo["all"][0])):
            yrs[y][i] *= 1 + r[k]
    print("| Year | EQUAL | SPY | D1 | VOL SWITCH | D5 COMBO | COMBO - EQUAL |\n|---|---|---|---|---|---|---|")
    for y in sorted(yrs):
        a, sp_, b, c, d = (v - 1 for v in yrs[y])
        print(f"| {y} | {a * 100:+.1f} | {sp_ * 100:+.1f} | {b * 100:+.1f} | {c * 100:+.1f} | {d * 100:+.1f} | {(d - a) * 100:+.1f} |")

    k = NW - 1
    print(f"\n## Now (purchase {ENTRY[WK[k]]}): USD {usd(k)}, GOLD {gold(k)}, NETLIQ {STATES['NETLIQ'][k]}\n")
    for label, mk in (("D1", d1()), ("D3", d3), ("D4", d4), ("VOL SWITCH", volsw)):
        w = mk(ALL68)(k)
        print(f"- {label}: " + ("an EQUAL cohort" if w is None else ", ".join(sorted(w))))
    s = usd(k)
    print(f"- D1 holds PRICE 26w's {'top' if s == 'DOWN' else 'bottom'} third (weeks k-26 to k-4) as its new cohort.")


if __name__ == "__main__" and sys.argv[1:] == ["posthoc"]:
    posthoc()
elif __name__ == "__main__":
    J = part1()
    passes = [f"{n} {L}w" for (n, L), c in J.items()
              if all(c[x]["ex"] > 0 for x in ("A1", "A2", "B1", "B2")) and c["new"]["ex"] > 0 and c["all"]["t"] >= 2
              and (n == "PRICE" or all(c[x]["ex"] > J[("PRICE", L)][x]["ex"] for x in ("A1", "A2", "B1", "B2")))]
    print(f"\nPasses: {', '.join(passes) or 'none'} (of {len(SIGS)}; about half a false pass expected by chance)")
    part2()
    WF, SP, BOOKS = part3()
    part4(WF, SP)
