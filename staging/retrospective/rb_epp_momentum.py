#!/usr/bin/env python3
"""
HINDSIGHT: short-term momentum signals built from Ratio B and the EPP distance, weekly, on the 68 US stocks, 2008-2026.
Prints the tables quoted in staging/retrospective/RB_EPP_MOMENTUM.md.

FIXED in this docstring on 2026-12-06, before the first run; every signal and cell is printed.

THE DATA
Every weekly model (analysis.json) of the 68, read as published at each as-of date:
- the price (as traded);
- the EPP floor (`metrics.epp`: today's EPS x the median calendar-year low P/E) and the EPP gap (price / floor - 1);
- the BEAR and BULL scenario prices. Ratio B is (price - BEAR) / (BULL - price), infinite once the price is past BULL.
  Here it is read through its finite, monotone twin, the BAND POSITION z = (price - BEAR) / (BULL - BEAR), with
  Ratio B = z / (1 - z) for z < 1.
- Per-share figures are put on one basis across splits with each ticker's `splits` facts (cross_ticker_oos.splits).
- A week is an ISO week. The book is bought at the first close after the week's latest as-of date and held to the next
  week's purchase. Returns come from each name's total-return index (ratio_b_basket.IDX). Costs are 0.10% of turnover.

THE SIGNALS (each at lookbacks of 1, 4 and 13 weeks)
- PRICE L (the control): the log change of the split-adjusted price.
- GAP L: the change in log(1 + EPP gap), which is PRICE L minus FLOOR L.
- POS L: the change in the band position z (Ratio B's momentum, kept finite).
- FLOOR L: the log change of the split-adjusted EPP floor, its fundamental part. Mostly EPS. The floor P/E moves only
  when a calendar year's low enters or leaves the window.
- BAND L: the log change of the split-adjusted band midpoint (BEAR + BULL) / 2. Its EPS and its window P/E
  percentiles both drift with time and with price.
- FLOOR|PRICE L and BAND|PRICE L: the same, less their weekly cross-sectional regression on PRICE L (ranks). This is the
  fundamental part with price taken out.

THE HYPOTHESES (the direction each signal is judged in; the other direction is printed too)
- FLOOR, BAND and their |PRICE versions: rising is bullish (fundamental momentum, like estimate revisions).
- PRICE, GAP and POS at 1 and 4 weeks: falling is bullish (short-term reversal toward the floor or BEAR).
- PRICE, GAP and POS at 13 weeks: rising is bullish (momentum).

THE BOOKS
- Each week, rank the listed names by the signal in its stated direction. Hold the top third, equal weight, against
  EQUAL (all listed names).
- H = 1: rebuilt every week.
- H = 4: four overlapping cohorts, each held 4 weeks, so a quarter of the book is replaced each week.
- Also printed: the bottom third and the top-minus-bottom spread.
- Also printed: the weekly rank IC with the next week's return.

THE PASS RULE (H = 4)
A signal passes if all of these hold:
- the top third's excess over EQUAL is above 0 in all four cells (robust_search.py's stock halves A and B, each in
  2008-2016 and 2017-2026) and on NEW44;
- its t is at least 2 on all 68;
- it beats the PRICE book of the same lookback and direction in all four cells. Otherwise it only repackages price.
  This rule does not apply to PRICE itself, which is judged by the first two rules alone.
There are 21 signals, so one false pass is about what chance gives.

PART 2, THE EVENTS (crossings in the week just ended)
| Event | Crossing |
|---|---|
| E1 | below BEAR: z from >= 0 to < 0 (Ratio B turns negative) |
| E2 | back above BEAR: z from < 0 to >= 0 |
| E3 | to the floor: gap from > 0 to <= 0 |
| E4 | back above the floor: gap from <= 0 to > 0 |
| E5 | above BULL: z from < 1 to >= 1 (Ratio B turns infinite) |
| E6 | back below BULL: z from >= 1 to < 1 |

For each event, the excess over EQUAL is measured from the purchase after the event week over 1, 4 and 13 weeks:
mean, median and hit rate.
- t is over events: overlapping windows make it optimistic.
- A cell REPLICATES if |t| >= 2 and the 2008-2016 and 2017-2026 means have the same sign as the whole.
- 18 tests: about one false replication by chance.

Labels only: nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md, "The one
rule"). Reads only.

    python3 staging/retrospective/rb_epp_momentum.py            # Parts 1-3 (fixed above)
    python3 staging/retrospective/rb_epp_momentum.py posthoc    # Part 4, POST-HOC, labelled

PART 4, POST-HOC (added after the first run, which passed nothing)
- The floor and band books were mostly ties. 94% of name-weeks have no 1-week change in the floor, and 80% none over
  4 weeks. Ties are broken alphabetically, so the FLOOR 1w and 4w books tested little.
- R1, floor and band revisions as events. In the week just ended:
  - the EPP floor rises (F-UP) or falls (F-DOWN) by at least 3%, and separately by at least 10%;
  - the band midpoint does the same at 5% (B-UP, B-DOWN).
  - Each is measured like Part 2.
- R2, the reversal before costs. PRICE, GAP and POS at 1 week, falling in the stated direction, with H = 1, at zero
  cost. Also printed: the weekly turnover and the cost per trade at which each book's excess is zero.
- R3, the bottom thirds before costs. Part 1's significant bottom thirds (H = 4) at zero cost and at 0.10%, top and
  bottom, with each book's weekly turnover.
"""
import bisect
import contextlib
import datetime as dt
import io
import json
import math
import os
import statistics
import sys
from collections import defaultdict

os.environ.setdefault("RETRO_UNIVERSE", "wide")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import ratio_b_basket as B  # noqa: E402  (IDX: total-return indexes; X: the series and splits)
X = B.X
COST = 0.001
ALL68 = tuple(sorted(B.TICKERS))
HALF = {"A": ALL68[0::2], "B": ALL68[1::2]}
NEW44 = tuple(sorted(X.WIDE))
assert len(ALL68) == 68 and len(NEW44) == 44
SPY_DAYS = B.IDX["SPY"][0]


# ---- the weekly panel ----
def load():
    rows = {}
    for t in ALL68:
        base = os.path.join(X.ROOT, X.SERIES[t])
        sp = X.splits(t)
        for d in sorted(x for x in os.listdir(base) if len(x) == 10 and x[4] == "-" and x[:4].isdigit()):
            a = json.load(open(os.path.join(base, d, "analysis.json")))
            m = a["metrics"]
            # one basis: the cumulative split factor after d (later per-share figures are smaller by it)
            f = math.prod(x for e, x in sp if e > dt.date.fromisoformat(d))
            bear, bull, epp = m["scenarios"]["BEAR"]["price"], m["scenarios"]["BULL"]["price"], m["epp"]
            p = a["price"]
            rows[(t, d)] = {"p": p / f, "epp": epp / f if epp and epp > 0 else None,
                            "gap": p / epp - 1 if epp and epp > 0 else None,
                            "z": (p - bear) / (bull - bear) if bull > bear else None,
                            "mid": (bear + bull) / 2 / f if bear + bull > 0 else None}
    return rows


ROWS = load()
WEEKS = defaultdict(dict)                       # ISO week -> {ticker: as_of}
for (t, d) in ROWS:
    WEEKS[dt.date.fromisoformat(d).isocalendar()[:2]][t] = d
WK = sorted(WEEKS)
ENTRY = {}
for w in WK:
    last = max(WEEKS[w].values())
    ENTRY[w] = SPY_DAYS[bisect.bisect_right(SPY_DAYS, last)] if bisect.bisect_right(SPY_DAYS, last) < len(SPY_DAYS) else None
WK = [w for w in WK if ENTRY[w] is not None]
END = SPY_DAYS[-1]


def level(t, d):
    days, v = B.IDX[t]
    i = bisect.bisect_right(days, d) - 1
    return v[i] if i >= 0 else None


RET = []                                         # per week k: {ticker: return from ENTRY[k] to ENTRY[k+1]}
for k, w in enumerate(WK):
    e0, e1 = ENTRY[w], ENTRY[WK[k + 1]] if k + 1 < len(WK) else END
    RET.append({t: level(t, e1) / level(t, e0) - 1 for t in WEEKS[w] if level(t, e0) and e1 > e0})
HALF_YEAR = [ENTRY[w] <= "2016-12-31" for w in WK]


def raw(t, k, L, name):
    w0, w1 = WK[k], WK[k - L] if k - L >= 0 else None
    if w1 is None or t not in WEEKS[w1]:
        return None
    a, b = ROWS[(t, WEEKS[w0][t])], ROWS[(t, WEEKS[w1][t])]
    if name == "PRICE":
        return math.log(a["p"] / b["p"])
    if name == "GAP":
        return None if a["gap"] is None or b["gap"] is None or a["gap"] <= -1 or b["gap"] <= -1 else math.log((1 + a["gap"]) / (1 + b["gap"]))
    if name == "POS":
        return None if a["z"] is None or b["z"] is None else a["z"] - b["z"]
    if name == "FLOOR":
        return None if a["epp"] is None or b["epp"] is None else math.log(a["epp"] / b["epp"])
    if name == "BAND":
        return None if a["mid"] is None or b["mid"] is None else math.log(a["mid"] / b["mid"])


def ranks(d):
    xs = sorted(d, key=lambda t: (d[t], t))
    n = len(xs)
    return {t: i / (n - 1) if n > 1 else 0.5 for i, t in enumerate(xs)}


SIG = {}


def signal(name, L, k):
    """{ticker: score} for week k, in the signal's raw orientation (not yet signed)."""
    key = (name, L, k)
    if key not in SIG:
        if "|" in name:
            base = name.split("|")[0]
            f = {t: raw(t, k, L, base) for t in WEEKS[WK[k]]}
            p = {t: raw(t, k, L, "PRICE") for t in WEEKS[WK[k]]}
            ok = [t for t in f if f[t] is not None and p[t] is not None]
            if len(ok) < 9:
                SIG[key] = {}
            else:
                rf, rp = ranks({t: f[t] for t in ok}), ranks({t: p[t] for t in ok})
                mp, mf = statistics.fmean(rp.values()), statistics.fmean(rf.values())
                vp = sum((rp[t] - mp) ** 2 for t in ok)
                b = sum((rp[t] - mp) * (rf[t] - mf) for t in ok) / vp if vp else 0.0
                SIG[key] = {t: rf[t] - mf - b * (rp[t] - mp) for t in ok}
        else:
            s = {t: raw(t, k, L, name) for t in WEEKS[WK[k]]}
            SIG[key] = {t: v for t, v in s.items() if v is not None}
    return SIG[key]


def pick(name, L, sign, k, u, part):
    s = {t: sign * v for t, v in signal(name, L, k).items() if t in u and t in RET[k]}
    if len(s) < 9:
        return None
    xs = sorted(s, key=lambda t: (-s[t], t))
    n = round(len(xs) / 3)
    chosen = xs[:n] if part == "top" else xs[-n:]
    return {t: 1 / n for t in chosen}


def book(name, L, sign, u, H=4, part="top", cost=COST, turn_log=None):
    """Weekly returns (book, EQUAL) after costs; H overlapping cohorts."""
    cohorts, rb, re_, prev_b, prev_e = [], [], [], {}, {}
    for k in range(len(WK)):
        names = [t for t in RET[k] if t in u]
        eq = {t: 1 / len(names) for t in names} if names else {}
        sel = pick(name, L, sign, k, u, part)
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
            if turn_log is not None and out is rb:
                turn_log.append(turn)
        prev_b, prev_e = w, eq
    return rb, re_


def ex_stats(rb, re_, mask=None):
    idx = [i for i in range(len(rb)) if mask is None or mask[i]]
    d = [rb[i] - re_[i] for i in idx]
    mu, sd = statistics.fmean(d), statistics.stdev(d)
    sh = lambda r: statistics.fmean(r) / statistics.stdev(r) * math.sqrt(52)
    return {"ex": mu * 52, "t": mu / sd * math.sqrt(len(d)) if sd else 0.0,
            "sh_b": sh([rb[i] for i in idx]), "sh_e": sh([re_[i] for i in idx])}


FIRST, SECOND = HALF_YEAR, [not x for x in HALF_YEAR]


def judge(name, L, sign, H=4):
    c = {}
    for h in ("A", "B"):
        rb, re_ = book(name, L, sign, HALF[h], H)
        c[h + "1"], c[h + "2"] = ex_stats(rb, re_, FIRST), ex_stats(rb, re_, SECOND)
    rb, re_ = book(name, L, sign, ALL68, H)
    c["all"] = ex_stats(rb, re_)
    c["_rb"], c["_re"] = rb, re_
    rb2, re2 = book(name, L, sign, NEW44, H)
    c["new"] = ex_stats(rb2, re2)
    return c


def ic(name, L, sign):
    vals = []
    for k in range(len(WK)):
        s = {t: sign * v for t, v in signal(name, L, k).items() if t in RET[k]}
        if len(s) < 9:
            continue
        rs, rr = ranks(s), ranks({t: RET[k][t] for t in s})
        ts = list(s)
        ms, mr = statistics.fmean(rs[t] for t in ts), statistics.fmean(rr[t] for t in ts)
        num = sum((rs[t] - ms) * (rr[t] - mr) for t in ts)
        den = math.sqrt(sum((rs[t] - ms) ** 2 for t in ts) * sum((rr[t] - mr) ** 2 for t in ts))
        vals.append(num / den if den else 0.0)
    return statistics.fmean(vals), statistics.fmean(vals) / statistics.stdev(vals) * math.sqrt(len(vals))


SIGNALS = [(n, L) for n in ("PRICE", "GAP", "POS", "FLOOR", "BAND", "FLOOR|PRICE", "BAND|PRICE") for L in (1, 4, 13)]


def hyp_sign(name, L):
    if name.split("|")[0] in ("FLOOR", "BAND"):
        return +1
    return -1 if L in (1, 4) else +1


def part1():
    print(f"HINDSIGHT. {len(WK)} weeks, {ENTRY[WK[0]]} to {END}; 68 tickers; weekly, after 0.10% costs.\n")
    print("## 1. Each signal in its stated direction: the top third held 4 weeks (H=4), excess over EQUAL (%/yr)\n")
    print("| Signal | Direction | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | NEW44 | Sharpe book / EQUAL | "
          "vs PRICE (same L, sign): A1, A2, B1, B2 | IC 1w (t) | H=1 all 68: excess, t | Bottom third H=4 | Top - bottom H=4 | Passes |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    J, out = {}, []
    for name, L in SIGNALS:
        sg = hyp_sign(name, L)
        c = judge(name, L, sg)
        J[(name, L, sg)] = c
        ctrl = J.get(("PRICE", L, sg)) or judge("PRICE", L, sg)
        J[("PRICE", L, sg)] = ctrl
        vs = [c[k]["ex"] - ctrl[k]["ex"] for k in ("A1", "A2", "B1", "B2")]
        ok = all(c[k]["ex"] > 0 for k in ("A1", "A2", "B1", "B2")) and c["new"]["ex"] > 0 and c["all"]["t"] >= 2
        if name != "PRICE":
            ok = ok and all(v > 0 for v in vs)
        i, it = ic(name, L, sg)
        rb1, re1 = book(name, L, sg, ALL68, 1)
        h1 = ex_stats(rb1, re1)
        rbb, reb = book(name, L, sg, ALL68, 4, "bottom")
        bot = ex_stats(rbb, reb)
        rbt, _ = book(name, L, sg, ALL68, 4)
        spr = ex_stats(rbt, rbb)
        out.append((name, L, sg, ok, c))
        print(f"| {name} {L}w | {'rising' if sg > 0 else 'falling'} | " + " | ".join(f"{c[k]['ex'] * 100:+.1f}" for k in ("A1", "A2", "B1", "B2"))
              + f" | {c['all']['ex'] * 100:+.1f}, {c['all']['t']:+.2f} | {c['new']['ex'] * 100:+.1f} | {c['all']['sh_b']:.2f} / {c['all']['sh_e']:.2f} | "
              + ("-" if name == "PRICE" else ", ".join(f"{v * 100:+.1f}" for v in vs))
              + f" | {i:+.3f} ({it:+.1f}) | {h1['ex'] * 100:+.1f}, {h1['t']:+.2f} | {bot['ex'] * 100:+.1f}, {bot['t']:+.2f} | {spr['ex'] * 100:+.1f}, {spr['t']:+.2f} | {'**yes**' if ok else 'no'} |")
    passes = [f"{n} {L}w" for n, L, _, ok, _ in out if ok]
    print(f"\nPasses: {', '.join(passes) or 'none'} (of {len(out)}; about 1 expected by chance)")
    print("\nCorrelation of each signal with PRICE at the same lookback (mean weekly rank correlation):\n")
    for name in ("GAP", "POS", "FLOOR", "BAND"):
        cells = []
        for L in (1, 4, 13):
            cs = []
            for k in range(L, len(WK), 4):
                a, p = signal(name, L, k), signal("PRICE", L, k)
                ts = [t for t in a if t in p]
                if len(ts) >= 9:
                    ra, rp = ranks({t: a[t] for t in ts}), ranks({t: p[t] for t in ts})
                    ma, mp = statistics.fmean(ra.values()), statistics.fmean(rp.values())
                    den = math.sqrt(sum((ra[t] - ma) ** 2 for t in ts) * sum((rp[t] - mp) ** 2 for t in ts))
                    cs.append(sum((ra[t] - ma) * (rp[t] - mp) for t in ts) / den if den else 0)
            cells.append(f"{L}w {statistics.fmean(cs):+.2f}")
        print(f"- {name}: " + ", ".join(cells))
    zero = {}
    for name in ("FLOOR", "BAND"):
        for L in (1, 4, 13):
            n0 = n = 0
            for k in range(L, len(WK)):
                s = signal(name, L, k)
                n += len(s)
                n0 += sum(1 for v in s.values() if abs(v) < 1e-9)
            zero[(name, L)] = n0 / n
    print("\nShare of name-weeks with no change at all: " + ", ".join(f"{n} {L}w {v * 100:.0f}%" for (n, L), v in zero.items()))
    return J, out


def part2():
    print("\n## 2. Events: the excess over EQUAL after a crossing in the week just ended\n")
    ev = defaultdict(list)
    for k in range(1, len(WK)):
        for t in WEEKS[WK[k]]:
            if t not in WEEKS[WK[k - 1]] or t not in RET[k]:
                continue
            a, b = ROWS[(t, WEEKS[WK[k]][t])], ROWS[(t, WEEKS[WK[k - 1]][t])]
            z0, z1, g0, g1 = b["z"], a["z"], b["gap"], a["gap"]
            hits = []
            if z0 is not None and z1 is not None:
                hits += ["E1 below BEAR"] if z0 >= 0 > z1 else []
                hits += ["E2 back above BEAR"] if z0 < 0 <= z1 else []
                hits += ["E5 above BULL"] if z0 < 1 <= z1 else []
                hits += ["E6 back below BULL"] if z0 >= 1 > z1 else []
            if g0 is not None and g1 is not None:
                hits += ["E3 to the floor"] if g0 > 0 >= g1 else []
                hits += ["E4 back above the floor"] if g0 <= 0 < g1 else []
            for h in hits:
                ev[h].append((k, t))
    print("| Event | Count | Horizon | Mean excess | Median | Hit rate | t | 2008-16 ; 2017-26 | Replicates |\n|---|---|---|---|---|---|---|---|---|")
    reps = []
    for e in sorted(ev):
        for H in (1, 4, 13):
            xs, halves = [], {True: [], False: []}
            for k, t in ev[e]:
                if k + H > len(WK):
                    continue
                g = 1.0
                ge = 1.0
                okk = True
                for j in range(k, k + H):
                    if t not in RET[j]:
                        okk = False
                        break
                    g *= 1 + RET[j][t]
                    ge *= 1 + statistics.fmean(RET[j].values())
                if okk:
                    xs.append(g - ge)
                    halves[HALF_YEAR[k]].append(g - ge)
            if len(xs) < 10:
                continue
            mu, sd = statistics.fmean(xs), statistics.stdev(xs)
            t_ = mu / sd * math.sqrt(len(xs))
            h1 = statistics.fmean(halves[True]) if halves[True] else None
            h2 = statistics.fmean(halves[False]) if halves[False] else None
            ok = abs(t_) >= 2 and h1 is not None and h2 is not None and (h1 > 0) == (h2 > 0) == (mu > 0)
            if ok:
                reps.append(f"{e} {H}w {mu * 100:+.1f}%")
            f = lambda x: "-" if x is None else f"{x * 100:+.1f}%"
            print(f"| {e} | {len(xs)} | {H}w | {mu * 100:+.2f}% | {statistics.median(xs) * 100:+.2f}% | "
                  f"{sum(1 for x in xs if x > 0) / len(xs) * 100:.0f}% | {t_:+.2f} | {f(h1)} ; {f(h2)} | {'**yes**' if ok else 'no'} |")
    print(f"\nReplicating: {'; '.join(reps) or 'none'}")
    return ev


def part3(out, ev):
    k = len(WK) - 1
    print(f"\n## 3. Now (week of {WEEKS[WK[k]] and max(WEEKS[WK[k]].values())}, purchase {ENTRY[WK[k]]})\n")
    for name, L, sg, ok, _ in out:
        if ok:
            s = {t: sg * v for t, v in signal(name, L, k).items()}
            xs = sorted(s, key=lambda t: -s[t])
            n = round(len(xs) / 3)
            print(f"- {name} {L}w top third: {', '.join(sorted(xs[:n]))}")
    for e in sorted(ev):
        now = [t for kk, t in ev[e] if kk == k]
        if now:
            print(f"- {e} this week: {', '.join(sorted(now))}")


def event_table(ev, title):
    print(title)
    print("| Event | Count | Horizon | Mean excess | Median | Hit rate | t | 2008-16 ; 2017-26 | Replicates |\n|---|---|---|---|---|---|---|---|---|")
    reps = []
    for e in ev:
        for H in (1, 4, 13):
            xs, halves = [], {True: [], False: []}
            for k, t in ev[e]:
                if k + H > len(WK) or any(t not in RET[j] for j in range(k, k + H)):
                    continue
                g = math.prod(1 + RET[j][t] for j in range(k, k + H))
                ge = math.prod(1 + statistics.fmean(RET[j].values()) for j in range(k, k + H))
                xs.append(g - ge)
                halves[HALF_YEAR[k]].append(g - ge)
            if len(xs) < 10:
                print(f"| {e} | {len(xs)} | {H}w | too few | | | | | |")
                continue
            mu, sd = statistics.fmean(xs), statistics.stdev(xs)
            t_ = mu / sd * math.sqrt(len(xs))
            h1 = statistics.fmean(halves[True]) if halves[True] else None
            h2 = statistics.fmean(halves[False]) if halves[False] else None
            ok = abs(t_) >= 2 and h1 is not None and h2 is not None and (h1 > 0) == (h2 > 0) == (mu > 0)
            if ok:
                reps.append(f"{e} {H}w {mu * 100:+.1f}%")
            f = lambda x: "-" if x is None else f"{x * 100:+.1f}%"
            print(f"| {e} | {len(xs)} | {H}w | {mu * 100:+.2f}% | {statistics.median(xs) * 100:+.2f}% | "
                  f"{sum(1 for x in xs if x > 0) / len(xs) * 100:.0f}% | {t_:+.2f} | {f(h1)} ; {f(h2)} | {'**yes**' if ok else 'no'} |")
    print(f"\nReplicating: {'; '.join(reps) or 'none'}")


def posthoc():
    print("# PART 4, POST-HOC (labelled; see the docstring). Hypotheses, never inputs.\n")
    ev = {}
    for nm, field, thr in (("F-UP 3%", "epp", 0.03), ("F-UP 10%", "epp", 0.10), ("F-DOWN 3%", "epp", -0.03), ("F-DOWN 10%", "epp", -0.10),
                           ("B-UP 5%", "mid", 0.05), ("B-DOWN 5%", "mid", -0.05)):
        ev[nm] = []
        for k in range(1, len(WK)):
            for t in WEEKS[WK[k]]:
                if t not in WEEKS[WK[k - 1]] or t not in RET[k]:
                    continue
                a, b = ROWS[(t, WEEKS[WK[k]][t])][field], ROWS[(t, WEEKS[WK[k - 1]][t])][field]
                if a is None or b is None:
                    continue
                c = a / b - 1
                if (thr > 0 and c >= thr) or (thr < 0 and c <= thr):
                    ev[nm].append((k, t))
    event_table(ev, "## R1. Floor and band revisions as events (excess over EQUAL from the next purchase)\n")
    print("\n## R2. The 1-week reversal before costs (H = 1, all 68; falling last week = bought)\n")
    print("| Signal | Gross excess, t | Weekly turnover | Cost per trade that zeroes it | After 0.10%: excess, t | Gross 2008-16 ; 2017-26 |\n|---|---|---|---|---|---|")
    for name in ("PRICE", "GAP", "POS"):
        tl = []
        rb, re_ = book(name, 1, -1, ALL68, 1, cost=0.0, turn_log=tl)
        g = ex_stats(rb, re_)
        rbc, rec = book(name, 1, -1, ALL68, 1)
        n = ex_stats(rbc, rec)
        a, b = ex_stats(rb, re_, FIRST), ex_stats(rb, re_, SECOND)
        to = statistics.fmean(tl[1:])
        print(f"| {name} 1w | {g['ex'] * 100:+.1f}%, {g['t']:+.2f} | {to * 100:.0f}% | {g['ex'] / (to * 52) * 100:.3f}% | "
              f"{n['ex'] * 100:+.1f}%, {n['t']:+.2f} | {a['ex'] * 100:+.1f}% ; {b['ex'] * 100:+.1f}% |")
    print("\n## R3. Part 1's bottom thirds before costs (H = 4, all 68; excess over EQUAL %/yr, t)\n")
    print("| Signal | Top gross | Top net | Bottom gross | Bottom net | Weekly turnover (bottom) |\n|---|---|---|---|---|---|")
    for name, L in (("PRICE", 1), ("GAP", 1), ("POS", 1), ("POS", 4), ("GAP", 4), ("FLOOR", 4)):
        sg, cells = hyp_sign(name, L), []
        for part in ("top", "bottom"):
            tl = []
            g = ex_stats(*book(name, L, sg, ALL68, 4, part, cost=0.0, turn_log=tl))
            n = ex_stats(*book(name, L, sg, ALL68, 4, part))
            cells += [f"{g['ex'] * 100:+.1f}, {g['t']:+.2f}", f"{n['ex'] * 100:+.1f}, {n['t']:+.2f}"]
        print(f"| {name} {L}w | " + " | ".join(cells) + f" | {statistics.fmean(tl[4:]) * 100:.0f}% |")


if __name__ == "__main__" and sys.argv[1:] == ["posthoc"]:
    posthoc()
elif __name__ == "__main__":
    J, out = part1()
    ev = part2()
    part3(out, ev)
