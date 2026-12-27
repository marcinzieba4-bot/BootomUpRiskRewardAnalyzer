#!/usr/bin/env python3
"""
HINDSIGHT: what works across the wide universe? A replication test of 13 point-in-time readings on 68 US-listed
retrospective series, judged against equal weight of the same stocks. Prints the tables quoted in
staging/retrospective/ROBUST_SEARCH.md.

Why this design: WIDE_BACKTEST.md showed that the books chosen on 24 stocks were fitted to them. That came from three
things: concentrated picks (2 a sleeve), a small universe, and choosing after looking. This test answers each one.
- Broad books: the top third of the universe, never a handful of names.
- Two independent halves of the stocks.
- Every rule, candidate and direction is fixed here before the first run.
- The benchmark is equal weight of the same stocks. Survivorship flatters both sides of that comparison alike,
  which SPY cannot offer.

FIXED in this docstring before the first run; every cell is printed.
- Universe: WIDE68 (RETRO_UNIVERSE=wide; BMW out, euros). Stock halves: the 68 tickers sorted alphabetically,
  A = positions 0, 2, 4, ..., B = positions 1, 3, 5, .... NEW44 (the tickers never used to choose a rule) is reported
  as a check.
- Readings: each ticker's first as-of date of each month (pattern_search_24.py / basket_selection.py; entry at the
  next close). The 13 candidates, each with its direction declared from its source, never from this run:
  - the four that replicated on the 24 (PATTERN_SEARCH_24.md):
    - epp_gap +
    - pe_pctl +
    - vol +
    - dy -
  - the literature's:
    - mom_12_1 + (price momentum)
    - dd_52w + (near the 52-week high)
    - e2_rev + (the EPS estimate rising over 26 weeks)
    - eps_q_g + (the latest quarter's EPS growth)
    - eps_downyears - (steady earnings)
    - peg - (growth at a reasonable price)
  - the house model's own view:
    - rb - (Ratio B)
    - cons2y + (the conservative two-year return)
    - base_up + (the upside to BASE)
- Book (stage 1, monthly): each month, the universe's listed names with the reading are ranked in the declared
  direction (ties by ticker). The top third (round(n / 3), at least 1) is held at equal weight for one month. With
  fewer than 6 names with the reading, the book holds the universe's equal weight that month.
  - Benchmark: EQUAL, every listed name of the same universe at equal weight.
  - Costs: 0.10% of each month's one-way turnover (weights against last month's, drift ignored), on both.
- REPLICATES: the book's monthly excess over EQUAL, after costs, has a positive mean in all four cells (A and B, each
  in 2008-2016 and 2017-2026), and its t-stat on all 68 over 2008-2026 is 2 or more. With 13 candidates, about one
  false pass is possible by chance, so the four-cell rule is the guard.
- COMPOSITE: if two or more replicate, the average of their signed monthly percentile ranks. A name needs at least
  half of the replicating readings. It is run as one more book and judged by the same rule. If only one replicates,
  that one is the composite; if none does, there is none.
- Stage 2 (daily, with the stops of COMBO_RISK.md): the composite book and EQUAL, each with NONE, TRAIL15 and
  FIX10. One-month cohorts; a stopped position sits in cash at 0% to the next month.
  - Costs: 0.10% of each month's turnover, plus two trades of each stopped position.
  - A stop is ADOPTED if COMBO_RISK.md's rule passes on all 68 AND on A AND on B: a higher Sharpe in both time halves,
    and a shallower worst drawdown, against the same book without the stop.
- WORKS: the composite, with its adopted stop if any, beats EQUAL with no stop on Sharpe in both time halves on A, on B
  and on NEW44, after costs. If it does not, nothing here "works" beyond equal weight. EQUAL with an adopted stop is
  judged the same way.

Everything printed is a label or a hypothesis: nothing here may enter a model, a fact sheet, a builder or a method rule
(retro/README.md, "The one rule"). Reads only.

    python3 staging/retrospective/robust_search.py            # every pre-declared table
    python3 staging/retrospective/robust_search.py posthoc    # POST-HOC checks, added after reading the first run

POST-HOC (added after the first run, labelled where printed; none of it changes a verdict above):
- vol, the one reading that replicated: each name's share of its top-third book's summed monthly returns, and its
  excess over EQUAL without the five largest contributors. In a universe chosen in 2026, volatile stocks that
  recovered are in the sample and those that failed are not, so the high-vol tilt is where survivorship would show.
- base_up and cons2y, the house readings that missed one cell each:
  - their rank correlation with vol;
  - a vol-neutral book: each month, split the universe at its median vol and take the top third by the reading
    inside each half;
  - the plain book with FIX10 against EQUAL with FIX10, daily, on all 68, A, B and NEW44.
"""
import contextlib
import io
import math
import os
import statistics
import sys

if os.environ.get("RETRO_UNIVERSE") not in ("wide182", "more"):   # liquidity_bulls_wide.py sets wide182
    os.environ["RETRO_UNIVERSE"] = "wide"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()):
    import combo_risk as CR  # noqa: E402
C, P, TS = CR.C, CR.P, CR.TS
B, X, BS = P.B, P.B.X, C.BS
MONTHS, DAYS, NDAYS = CR.MONTHS, CR.DAYS, CR.NDAYS
COST = 0.001

ALL68 = tuple(sorted(B.TICKERS))
HALF = {"A": ALL68[0::2], "B": ALL68[1::2]}
NEW44 = tuple(sorted(X.WIDE))
CANDIDATES = (("epp_gap", +1, "the 24"), ("pe_pctl", +1, "the 24"), ("vol", +1, "the 24"), ("dy", -1, "the 24"),
              ("mom_12_1", +1, "literature"), ("dd_52w", +1, "literature"), ("e2_rev", +1, "literature"),
              ("eps_q_g", +1, "literature"), ("eps_downyears", -1, "literature"), ("peg", -1, "literature"),
              ("rb", -1, "house"), ("cons2y", +1, "house"), ("base_up", +1, "house"))
HALF_A = [m for m in MONTHS if m <= "2016-12"]
HALF_B = [m for m in MONTHS if m >= "2017-01"]


def listed(m, u):
    return [t for t in B.FIRST[m] if t in u]


def equal(m, u):
    names = listed(m, u)
    return {t: 1 / len(names) for t in names}


def top_third(m, u, score):
    """score(m, t) -> a number where higher is better, or None."""
    pts = sorted(((s, t) for t in listed(m, u) for s in [score(m, t)] if s is not None), key=lambda p: (-p[0], p[1]))
    if len(pts) < 6:
        return equal(m, u)
    k = max(1, round(len(pts) / 3))
    return {t: 1 / k for _, t in pts[:k]}


def val(m, t, sig):
    return BS.val(m, t, sig) if (m, t) in BS.PS.ROWS else None


def signal_score(sig, sign):
    return lambda m, t: None if val(m, t, sig) is None else sign * val(m, t, sig)


def composite_score(sigs, u_cache={}):
    """The average signed percentile rank of the replicating readings, within the month's universe."""
    def score_for(u):
        key = (tuple(sigs), u)
        if key not in u_cache:
            out = {}
            for m in MONTHS:
                names = listed(m, u)
                pct = {}
                for sig, sign in sigs:
                    vals = sorted((sign * val(m, t, sig), t) for t in names if val(m, t, sig) is not None)
                    n = len(vals)
                    for i, (_, t) in enumerate(vals):
                        pct.setdefault(t, []).append(i / (n - 1) if n > 1 else 0.5)
                for t, ps in pct.items():
                    if len(ps) * 2 >= len(sigs):
                        out[(m, t)] = statistics.fmean(ps)
            u_cache[key] = out
        return u_cache[key]
    return score_for


def monthly(u, chooser):
    """(book, equal) monthly returns after costs, one per month."""
    prev_b, prev_e, rb, re_ = {}, {}, [], []
    for m in MONTHS:
        wb, we = chooser(m, u), equal(m, u)
        for w, prev, out in ((wb, prev_b, rb), (we, prev_e, re_)):
            turn = sum(abs(w.get(t, 0) - prev.get(t, 0)) for t in set(w) | set(prev))
            out.append(sum(x * B.RET[m][t] for t, x in w.items()) - COST * turn)
        prev_b, prev_e = wb, we
    return rb, re_


def excess_stats(rb, re_, months):
    idx = [i for i, m in enumerate(MONTHS) if m in months]
    ex = [rb[i] - re_[i] for i in idx]
    mu, sd = statistics.fmean(ex), statistics.pstdev(ex)
    t = mu / sd * math.sqrt(len(ex)) if sd else 0.0
    sh = lambda xs: statistics.fmean(xs) / statistics.pstdev(xs) * math.sqrt(12)
    return {"ex": mu * 12, "t": t, "sh_b": sh([rb[i] for i in idx]), "sh_e": sh([re_[i] for i in idx])}


def judge_signal(chooser):
    cells = {}
    for h in ("A", "B"):
        rb, re_ = monthly(HALF[h], chooser)
        cells[h + "1"], cells[h + "2"] = excess_stats(rb, re_, HALF_A), excess_stats(rb, re_, HALF_B)
    rb, re_ = monthly(ALL68, chooser)
    cells["all"] = excess_stats(rb, re_, MONTHS)
    rb, re_ = monthly(NEW44, chooser)
    cells["new"] = excess_stats(rb, re_, MONTHS)
    cells["replicates"] = all(cells[c]["ex"] > 0 for c in ("A1", "A2", "B1", "B2")) and cells["all"]["t"] >= 2
    return cells


# ---- stage 2: daily books with stops ----
def daily(W, stop_name):
    stop = next(s for s in CR.STOPS if s[0] == stop_name)
    rets = [0.0] * NDAYS
    prev = {}
    for ci, m in enumerate(MONTHS):
        e, total, exits, entries = CR.cohort_path(ci, W[m], stop)
        for k in range(1, len(total)):
            rets[e + k] = total[k] / total[k - 1] - 1
        turn = sum(abs(W[m].get(t, 0) - prev.get(t, 0)) for t in set(W[m]) | set(prev))
        if e + 1 < NDAYS:
            rets[e + 1] -= COST * (turn + 2 * exits / max(1, len(W[m])))
        prev = W[m]
    return rets


def st(r, lo=None, hi=None):
    c, v, sh, dd, b = P.stats(r, lo, hi)
    return {"cagr": c, "vol": v, "sharpe": sh, "mdd": dd, "beta": b}


def fmt(s):
    return f"{s['cagr'] * 100:+.1f}% / {s['sharpe']:.2f} / {s['mdd'] * 100:.0f}%"


def main():
    print("HINDSIGHT. WIDE68, 2008-01 to 2026-10 formations, after 0.10% costs. A = ", " ".join(HALF["A"]))
    print("B = ", " ".join(HALF["B"]))
    print("\n### 1. The 13 readings: top third against EQUAL (annual excess after costs; t; Sharpe book vs EQUAL)\n")
    print("| Reading (direction, source) | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | All 68 Sharpe: book / EQUAL | NEW44: excess, t | Replicates |")
    print("|---|---|---|---|---|---|---|---|---|")
    passed = []
    for sig, sign, src in CANDIDATES:
        c = judge_signal(lambda m, u, sig=sig, sign=sign: top_third(m, u, signal_score(sig, sign)))
        cell = lambda k: f"{c[k]['ex'] * 100:+.1f}%"
        print(f"| {sig} {'+' if sign > 0 else '-'} ({src}) | {cell('A1')} | {cell('A2')} | {cell('B1')} | {cell('B2')} | "
              f"{c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | {c['all']['sh_b']:.2f} / {c['all']['sh_e']:.2f} | "
              f"{c['new']['ex'] * 100:+.1f}%, {c['new']['t']:+.2f} | {'**yes**' if c['replicates'] else 'no'} |")
        if c["replicates"]:
            passed.append((sig, sign))
    print(f"\nReplicating: {', '.join(s for s, _ in passed) or 'none'}")
    if not passed:
        print("No composite: nothing replicates.")
    comp = composite_score(passed) if passed else None
    choose_comp = (lambda m, u: top_third(m, u, lambda mm, t: comp(u).get((mm, t)))) if passed else None
    if passed:
        c = judge_signal(choose_comp)
        print("\n### 2. The composite of the replicating readings\n")
        print("| Cell | A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68 | NEW44 |")
        print("|---|---|---|---|---|---|---|")
        print("| excess, t | " + " | ".join(f"{c[k]['ex'] * 100:+.1f}%, {c[k]['t']:+.2f}" for k in ("A1", "A2", "B1", "B2", "all", "new")) + " |")
        print("| Sharpe book / EQUAL | " + " | ".join(f"{c[k]['sh_b']:.2f} / {c[k]['sh_e']:.2f}" for k in ("A1", "A2", "B1", "B2", "all", "new")) + " |")
        print(f"\nComposite replicates: {'yes' if c['replicates'] else 'no'}")

    print("\n### 3. Daily books with stops (return / Sharpe / worst drawdown; 2008-16 Sharpe ; 2017-26 Sharpe)\n")
    universes = (("All 68", ALL68), ("A", HALF["A"]), ("B", HALF["B"]), ("NEW44", NEW44))
    books = {}
    for un, u in universes:
        Weq = {m: equal(m, u) for m in MONTHS}
        Wc = {m: choose_comp(m, u) for m in MONTHS} if passed else None
        for stop in ("NONE", "TRAIL15", "FIX10"):
            books[(un, "EQUAL", stop)] = daily(Weq, stop)
            if passed:
                books[(un, "COMPOSITE", stop)] = daily(Wc, stop)
    print("| Book | " + " | ".join(un for un, _ in universes) + " |")
    print("|---|" + "---|" * len(universes))
    for name in ("EQUAL", "COMPOSITE") if passed else ("EQUAL",):
        for stop in ("NONE", "TRAIL15", "FIX10"):
            cells = []
            for un, _ in universes:
                r = books[(un, name, stop)]
                cells.append(f"{fmt(st(r))} ; {st(r, hi='2016')['sharpe']:.2f} ; {st(r, lo='2017')['sharpe']:.2f}")
            print(f"| {name} {stop} | " + " | ".join(cells) + " |")
    print(f"| SPY | {fmt(st(P.SPY))} ; {st(P.SPY, hi='2016')['sharpe']:.2f} ; {st(P.SPY, lo='2017')['sharpe']:.2f} | | | |")

    print("\n### 4. The stop rule (COMBO_RISK.md's, against the same book without the stop)\n")
    adopted = {}
    print("| Book, stop | All 68 | A | B | NEW44 | Adopted |")
    print("|---|---|---|---|---|---|")
    for name in ("EQUAL", "COMPOSITE") if passed else ("EQUAL",):
        adopted[name] = None
        for stop in ("TRAIL15", "FIX10"):
            j = {un: CR.judge(books[(un, name, stop)], books[(un, name, "NONE")]) for un, _ in universes}
            ok = j["All 68"] and j["A"] and j["B"]
            if ok and adopted[name] is None:
                adopted[name] = stop
            print(f"| {name} {stop} | " + " | ".join("passes" if j[un] else "fails" for un, _ in universes)
                  + f" | {'yes' if ok else 'no'} |")
    print("\n(the first adopted stop in the order TRAIL15, FIX10 is used below)")

    print("\n### 5. WORKS? Sharpe against EQUAL with no stop, each time half (book / EQUAL)\n")
    print("| Candidate | A 08-16 | A 17-26 | B 08-16 | B 17-26 | NEW44 08-16 | NEW44 17-26 | Works |")
    print("|---|---|---|---|---|---|---|---|")
    final = []
    for name in ("EQUAL", "COMPOSITE") if passed else ("EQUAL",):
        for stop in ("NONE", adopted[name]) if adopted[name] else ("NONE",):
            if name == "EQUAL" and stop == "NONE":
                continue
            cells, ok = [], True
            for un in ("A", "B", "NEW44"):
                for lo, hi in ((None, "2016"), ("2017", None)):
                    a = st(books[(un, name, stop)], lo, hi)["sharpe"]
                    b = st(books[(un, "EQUAL", "NONE")], lo, hi)["sharpe"]
                    ok &= a > b
                    cells.append(f"{a:.2f} / {b:.2f}")
            final.append((name, stop, ok))
            print(f"| {name} {stop} | " + " | ".join(cells) + f" | {'**yes**' if ok else 'no'} |")

    print("\n### 6. Calendar years, all 68 (after costs)\n")
    keys = [("EQUAL", "NONE")] + [(n, s) for n, s, _ in final]
    print("| Year | " + " | ".join(f"{n} {s}" for n, s in keys) + " | SPY |")
    print("|---|" + "---|" * (len(keys) + 1))
    yr = lambda r: {y: math.prod(1 + x for d, x in zip(DAYS[1:], r[1:]) if d[:4] == y) - 1 for y in sorted({d[:4] for d in DAYS[1:]})}
    Y = [yr(books[("All 68", n, s)]) for n, s in keys] + [yr(P.SPY)]
    for y in sorted(Y[0]):
        print(f"| {y} | " + " | ".join(f"{v[y] * 100:+.1f}%" for v in Y) + " |")

    if passed:
        m = MONTHS[-1]
        w = choose_comp(m, ALL68)
        print(f"\n### 7. The newest month ({m}, bought {B.ENTRY[m]}): the composite's top third of all 68\n")
        sc = comp(ALL68)
        print(", ".join(f"{t} ({sc[(m, t)]:.2f})" for t in sorted(w, key=lambda t: -sc[(m, t)])))


def spearman(xs, ys):
    def rank(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        for k, i in enumerate(o):
            r[i] = k
        return r
    return statistics.correlation(rank(xs), rank(ys))


def posthoc():
    import collections
    print("POST-HOC (added after reading the first run). WIDE68, after 0.10% costs.\n")
    vol = lambda m, u: top_third(m, u, signal_score("vol", +1))
    contrib = collections.Counter()
    for m in MONTHS:
        w, we = vol(m, ALL68), equal(m, ALL68)
        for t, x in w.items():
            contrib[t] += x * B.RET[m][t]
        for t, x in we.items():
            contrib[t] -= x * B.RET[m][t]
    tot = sum(contrib.values())
    print("### P1. The vol book's excess over EQUAL by name (summed monthly, share of the total)\n")
    print(", ".join(f"{t} {v / tot * 100:+.0f}%" for t, v in contrib.most_common(10)))
    top5 = tuple(t for t, _ in contrib.most_common(5))
    u = tuple(t for t in ALL68 if t not in top5)
    rb, re_ = monthly(u, vol)
    a, b1, b2 = excess_stats(rb, re_, MONTHS), excess_stats(rb, re_, HALF_A), excess_stats(rb, re_, HALF_B)
    print(f"\nWithout {', '.join(top5)} (both sides): excess {a['ex'] * 100:+.1f}%, t {a['t']:+.2f}; "
          f"2008-16 {b1['ex'] * 100:+.1f}%, 2017-26 {b2['ex'] * 100:+.1f}%; Sharpe {a['sh_b']:.2f} / {a['sh_e']:.2f}")

    print("\n### P2. The house readings against vol\n")
    print("| Reading | mean monthly rank corr. with vol | vol-neutral book: A 08-16 | A 17-26 | B 08-16 | B 17-26 | All 68: excess, t | Sharpe book / EQUAL | NEW44: excess, t |")
    print("|---|---|---|---|---|---|---|---|---|")
    for sig in ("base_up", "cons2y"):
        cs = []
        for m in MONTHS:
            pts = [(val(m, t, sig), val(m, t, "vol")) for t in ALL68 if val(m, t, sig) is not None and val(m, t, "vol") is not None]
            if len(pts) >= 8:
                cs.append(spearman([p[0] for p in pts], [p[1] for p in pts]))

        def neutral(m, uu, sig=sig):
            names = [t for t in listed(m, uu) if val(m, t, "vol") is not None and val(m, t, sig) is not None]
            if len(names) < 6:
                return equal(m, uu)
            vs = sorted(names, key=lambda t: (val(m, t, "vol"), t))
            w = {}
            for half in (vs[:len(vs) // 2], vs[len(vs) // 2:]):
                part = top_third(m, tuple(half), signal_score(sig, +1))
                for t, x in part.items():
                    w[t] = w.get(t, 0) + x / 2
            return w
        c = judge_signal(neutral)
        cell = lambda k: f"{c[k]['ex'] * 100:+.1f}%"
        print(f"| {sig} + | {statistics.fmean(cs):+.2f} | {cell('A1')} | {cell('A2')} | {cell('B1')} | {cell('B2')} | "
              f"{c['all']['ex'] * 100:+.1f}%, {c['all']['t']:+.2f} | {c['all']['sh_b']:.2f} / {c['all']['sh_e']:.2f} | "
              f"{c['new']['ex'] * 100:+.1f}%, {c['new']['t']:+.2f} |")

    print("\n### P3. Daily, with FIX10 (return / Sharpe / worst drawdown ; 2008-16 Sharpe ; 2017-26 Sharpe)\n")
    universes = (("All 68", ALL68), ("A", HALF["A"]), ("B", HALF["B"]), ("NEW44", NEW44))
    print("| Book | " + " | ".join(un for un, _ in universes) + " |")
    print("|---|" + "---|" * len(universes))
    for name, ch in (("EQUAL", None), ("base_up +", "base_up"), ("cons2y +", "cons2y")):
        for stop in ("NONE", "FIX10"):
            cells = []
            for un, uu in universes:
                W = {m: equal(m, uu) if ch is None else top_third(m, uu, signal_score(ch, +1)) for m in MONTHS}
                r = daily(W, stop)
                cells.append(f"{fmt(st(r))} ; {st(r, hi='2016')['sharpe']:.2f} ; {st(r, lo='2017')['sharpe']:.2f}")
            print(f"| {name} {stop} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    posthoc() if "posthoc" in sys.argv[1:] else main()
