#!/usr/bin/env python3
"""
HINDSIGHT: NET LIQUIDITY GATE. Since 2017, hold the stocks our models read as bullish on fundamentals only while the
smoothed liquidity regime (NET_LIQUIDITY_SMOOTH.md's BAND25) reads UP; otherwise hold cash. The owner's aim is to cut
drawdowns. Prints the tables quoted in staging/retrospective/NET_LIQUIDITY_GATE.md.

FIXED in this docstring on 2026-12-06, before the first run; every book is printed.

THE REGIME: BAND25's daily state (net_liquidity_smooth.py): UP once the 100-day average of net liquidity has risen
more than 0.25% over 20 trading days, DOWN once it has fallen more than 0.25%, else unchanged. Every day's state uses
only H.4.1 levels usable that day.

THE BULLISH STOCKS (the primary pick, LABEL)
- Every listed stock whose fundamental composite (metrics.proxy_composite) reads Bull or Extreme Bull: at least 2.375,
  the midpoint of the engine's BASE and BULL centres. Equal weight. With fewer than three, FUND's top third.
- Read from each month's first model (analysis.json, public on its as-of date), as in the earlier studies.
- Each month's book holds the last three monthly picks equally, with the 10% stop (FIX10) and 0.10% costs.
- No return was used to pick it: it is the models' own label, the stocks the owner asked to see.
- Shown, not chosen among: the top third by each of the five other measures (FUND, ADJ, GAP, FEV, XUP). XUP was chosen
  on 2008-2016 in the three earlier regime studies, and those studies already showed FEV doing well in UP months after
  2016; neither is chosen here.

THE GATE (primary: daily)
- On trading day j the money is in the bull book if the regime read UP at the close of day j-1, else in cash.
- Cash earns the effective federal funds rate (H.15) of day j-1, over the calendar days to day j, on a 360-day year.
- Re-entering buys the book as the monthly rules hold it that day: positions the stop has closed stay in cash until
  the next monthly purchase.
- Each switch costs 0.10% of the money moved.

THE BOOKS (all 68 unless stated)
1. GATED BULLS FIX10 (the primary).
2. BULLS FIX10: the same bull book, always held.
3. EQUAL FIX10.
4. SPY.
5. GATED SPY: SPY in UP, cash in DOWN. This separates the regime's effect from the stock choice.
Shown variants of 1:
- no stop;
- a monthly gate (the whole month follows the decision day's state, as in the earlier studies);
- half in DOWN (50% bulls, 50% cash);
- cash at 0%;
- with a trend filter: invested only if, at the previous close, SPY is also above its 200-day average;
- the five other measures;
- the A, B and NEW44 sets of stocks.

THE PERIOD: 2017-2026 (to the last price). Also printed: 2017-2021, 2022-2026, and the same rules over 2008-2016, the
era in which the regime pointed the other way.

THE DRAWDOWN MEASURES
- the worst drawdown;
- Calmar: the annual return over the worst drawdown;
- the ulcer index: the root mean square of the daily drawdown;
- the longest time under water, in trading days;
- the share of days invested;
- the worst calendar month.
Also: SPY's five worst drawdowns since 2017, with each book's return over the same peak-to-trough windows; and the
gated book's own five worst drawdowns.

THE VERDICT ("the gate cuts drawdowns"): GATED BULLS FIX10, 2017-2026, cash at the federal funds rate, must have
(a) a worst drawdown shallower than BULLS FIX10's, EQUAL FIX10's and SPY's; AND
(b) a higher Calmar than all three; AND
(c) a worst drawdown shallower than BULLS FIX10's in 2017-2021 and in 2022-2026 separately.
Whether (a) and (b) hold on A, B and NEW44 is printed beside it.

THE LIST
- For each UP stretch since 2017: its dates, the bullish names on its first day (the newest monthly set), and the
  gated book's and SPY's return over the stretch.
- How often each stock was in the bullish set in UP months since 2017.
- Now: the regime, today's bullish names (each with its composite), and what would turn the regime UP.

In sample: BAND25 was chosen on the 2008-2026 liquidity path. NET_LIQUIDITY_SMOOTH.md's section 3, seen before this
study, already showed SPY rising +24% a year in UP stretches against +6% in DOWN since 2017, so gating on this regime
since 2017 was bound to look good for SPY. The stock choice (LABEL) uses no return. Every day from 2026-12-07 is a
true test. Labels only: nothing here may enter a model, a fact sheet, a builder or a method rule (retro/README.md,
"The one rule"). Reads only.

    python3 staging/retrospective/net_liquidity_gate.py                  # every table
    python3 staging/retrospective/net_liquidity_gate.py --json out.json  # also the chart data
    python3 staging/retrospective/net_liquidity_gate.py posthoc          # POST-HOC, added after the first run

ADDED AFTER THE FIRST RUN (labelled where printed). The verdict failed on (b): the worst drawdown since 2017, the
2020 crash, came in an UP regime, so the gate kept it. The shown variant with the SPY trend filter cut it most. To see
which half does the work: the bulls with the SPY trend filter alone (no liquidity gate), beside the gate alone and
both, in every period and on every set of stocks.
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
    import net_liquidity_smooth as SM  # noqa: E402
NLS = SM.NLS
DG, RS, B, P, RG, X = NLS.DG, NLS.RS, NLS.B, NLS.P, NLS.RG, NLS.X
MONTHS, DAYS, NDAYS, UNIVERSES = NLS.MONTHS, NLS.DAYS, NLS.NDAYS, NLS.UNIVERSES
SPYD = NLS.SPYD
REG = SM.CANDS["BAND25"]
POS = {d: i for i, d in enumerate(SPYD)}
STATE_D = [REG[POS[d]] for d in DAYS]                       # the regime at each engine day's close
COST = RS.COST
OTHERS = ("FUND", "ADJ", "GAP", "FEV", "XUP")
PERIODS = (("2017-2026", "2017", None), ("2017-2021", "2017", "2021"), ("2022-2026", "2022", None),
           ("2008-2016", None, "2016"))


# ---- cash ----
def load_ff():
    with open(os.path.join(HERE, "data", "fed_funds_effective_h15.csv")) as fh:
        rows = sorted((r["date"], float(r["value"])) for r in csv.DictReader(l for l in fh if not l.startswith("#")))
    return [d for d, _ in rows], [v for _, v in rows]


FF_D, FF_V = load_ff()


def cash_ret(j):
    """Cash from the close of day j-1 to the close of day j at the federal funds rate of day j-1 (or the latest before)."""
    k = bisect.bisect_right(FF_D, DAYS[j - 1]) - 1
    days = (datetime.date.fromisoformat(DAYS[j]) - datetime.date.fromisoformat(DAYS[j - 1])).days
    return FF_V[k] / 100 * days / 360


CASH = [0.0] + [cash_ret(j) for j in range(1, NDAYS)]
ZERO = [0.0] * NDAYS


# ---- the gate ----
def month_of(j):
    """The cohort month whose holding covers day j's return (entered at or before day j-1)."""
    i = bisect.bisect_right([B.ENTRY[m] for m in MONTHS], DAYS[j - 1]) - 1
    return MONTHS[i] if i >= 0 else None


MONTH_J = [None] + [month_of(j) for j in range(1, NDAYS)]
MSTATE = {m: SM.state_fn("BAND25")(DG.DEC[m]) for m in MONTHS}
SPY_LV = B.IDX["SPY"]


def spy_trend_up(d):
    """SPY above its 200-day average at the close of day d."""
    days, v = SPY_LV
    i = bisect.bisect_right(days, d) - 1
    return i >= 199 and v[i] > statistics.fmean(v[i - 199:i + 1])


TREND = [spy_trend_up(d) for d in DAYS]


def frac(kind):
    """The share invested on each day j (decided at the close of day j-1)."""
    f = [0.0] * NDAYS
    for j in range(1, NDAYS):
        s = STATE_D[j - 1]
        if kind == "daily":
            f[j] = 1.0 if s == "UP" else 0.0
        elif kind == "half":
            f[j] = 1.0 if s == "UP" else 0.5
        elif kind == "trend":
            f[j] = 1.0 if s == "UP" and TREND[j - 1] else 0.0
        elif kind == "monthly":
            m = MONTH_J[j]
            f[j] = 1.0 if m and MSTATE[m] == "UP" else 0.0
        elif kind == "trendonly":                  # post-hoc
            f[j] = 1.0 if TREND[j - 1] else 0.0
        elif kind == "always":
            f[j] = 1.0
    return f


FRAC = {k: frac(k) for k in ("daily", "half", "trend", "monthly", "always", "trendonly")}


def gate(r, kind="daily", cash=None):
    cash = CASH if cash is None else cash
    f = FRAC[kind]
    out = [0.0] * NDAYS
    for j in range(1, NDAYS):
        out[j] = f[j] * r[j] + (1 - f[j]) * cash[j] - COST * abs(f[j] - f[j - 1])
    return out


# ---- the measures ----
def bull_book(u, measure="LABEL"):
    return NLS.book(u, measure, mode="BULL")


def path(r, lo=None, hi=None):
    ds = [(d, x) for d, x in zip(DAYS[1:], r[1:]) if (lo is None or d[:4] >= lo) and (hi is None or d[:4] <= hi)]
    v, pk, out = 1.0, 1.0, []
    for d, x in ds:
        v *= 1 + x
        pk = max(pk, v)
        out.append((d, v, v / pk - 1))
    return out


def dd_stats(r, lo=None, hi=None, f=None):
    s = RS.st(r, lo, hi)
    pth = path(r, lo, hi)
    ulcer = math.sqrt(statistics.fmean(dd * dd for _, _, dd in pth))
    longest, run = 0, 0
    for _, _, dd in pth:
        run = run + 1 if dd < 0 else 0
        longest = max(longest, run)
    mo = {}
    for d, x in zip(DAYS[1:], r[1:]):
        if (lo is None or d[:4] >= lo) and (hi is None or d[:4] <= hi):
            mo[d[:7]] = mo.get(d[:7], 1.0) * (1 + x)
    wm = min(mo, key=mo.get)
    inv = None
    if f is not None:
        js = [j for j in range(1, NDAYS) if (lo is None or DAYS[j][:4] >= lo) and (hi is None or DAYS[j][:4] <= hi)]
        inv = statistics.fmean(f[j] for j in js)
    return {**s, "calmar": s["cagr"] / -s["mdd"] if s["mdd"] < 0 else float("inf"), "ulcer": ulcer,
            "under": longest, "worst_m": (wm, mo[wm] - 1), "inv": inv}


def episodes(r, lo="2017", n=5):
    """The n deepest drawdowns from lo: (peak day, trough day, recovery day or None, depth)."""
    pth = path(r, lo)
    out, i = [], 0
    pk_i = 0
    while i < len(pth):
        if pth[i][2] == 0:
            pk_i = i
            i += 1
            continue
        start = pk_i
        tr_i = i
        while i < len(pth) and pth[i][2] < 0:
            if pth[i][2] < pth[tr_i][2]:
                tr_i = i
            i += 1
        rec = pth[i][0] if i < len(pth) else None
        out.append((pth[start][0], pth[tr_i][0], rec, pth[tr_i][2]))
    return sorted(out, key=lambda e: e[3])[:n]


def window_ret(r, a, b):
    """The compounded return from the close of day a to the close of day b."""
    ia, ib = DAYS.index(a), DAYS.index(b)
    return math.prod(1 + x for x in r[ia + 1:ib + 1]) - 1


def row(name, r, lo, hi, f=None):
    s = dd_stats(r, lo, hi, f)
    inv = f"{s['inv'] * 100:.0f}%" if s["inv"] is not None else "100%"
    return (f"| {name} | {s['cagr'] * 100:+.1f}% | {s['vol'] * 100:.1f}% | {s['sharpe']:.2f} | **{s['mdd'] * 100:.0f}%** | "
            f"{s['calmar']:.2f} | {s['ulcer'] * 100:.1f}% | {s['under']} | {s['worst_m'][0]} {s['worst_m'][1] * 100:+.1f}% | {inv} |"), s


HEAD = ("| Book | Return a year | Volatility | Sharpe | Worst drawdown | Calmar | Ulcer | Longest under water (days) | "
        "Worst month | Invested |\n|---|---|---|---|---|---|---|---|---|---|")


def main(json_path=None):
    print("HINDSIGHT (see the docstring: BAND25 was chosen on the 2008-2026 liquidity path, and SPY's 2017-2026 return by")
    print("regime had been seen). The stock choice uses no return.")
    print(f"Days {DAYS[0]} to {DAYS[-1]}; after costs; cash at the effective federal funds rate unless stated.\n")
    u68 = RS.ALL68
    W = {"LABEL": bull_book(u68)}
    R = {"BULLS FIX10": RS.daily(W["LABEL"], "FIX10"), "BULLS, no stop": RS.daily(W["LABEL"], "NONE"),
         "EQUAL FIX10": RS.daily({m: RS.equal(m, u68) for m in MONTHS}, "FIX10"), "SPY": P.SPY}
    G = {"GATED BULLS FIX10": gate(R["BULLS FIX10"]), "GATED SPY": gate(P.SPY),
         "Gated bulls, no stop": gate(R["BULLS, no stop"]), "Gated bulls, monthly gate": gate(R["BULLS FIX10"], "monthly"),
         "Gated bulls, half in DOWN": gate(R["BULLS FIX10"], "half"),
         "Gated bulls, cash at 0%": gate(R["BULLS FIX10"], cash=ZERO),
         "Gated bulls + SPY trend": gate(R["BULLS FIX10"], "trend")}
    FK = {"GATED BULLS FIX10": "daily", "GATED SPY": "daily", "Gated bulls, no stop": "daily",
          "Gated bulls, monthly gate": "monthly", "Gated bulls, half in DOWN": "half", "Gated bulls, cash at 0%": "daily",
          "Gated bulls + SPY trend": "trend"}
    upd = sum(1 for j in range(1, NDAYS) if DAYS[j] >= "2017" and FRAC["daily"][j])
    alld = sum(1 for j in range(1, NDAYS) if DAYS[j] >= "2017")
    sw = sum(1 for j in range(2, NDAYS) if DAYS[j] >= "2017" and FRAC["daily"][j] != FRAC["daily"][j - 1])
    print(f"Since 2017 the regime held the bulls on {upd} of {alld} trading days ({upd / alld * 100:.0f}%), with {sw} switches.\n")

    STATS = {}
    for title, lo, hi in PERIODS:
        print(f"## {title}: drawdowns first (all 68)\n")
        print(HEAD)
        for k in ("GATED BULLS FIX10", "BULLS FIX10", "EQUAL FIX10", "SPY", "GATED SPY"):
            line, s = row(k, G.get(k) or R[k], lo, hi, FRAC[FK[k]] if k in FK else None)
            STATS[(title, k)] = s
            print(line)
        if title == "2017-2026":
            print("\nVariants of the gated bulls (shown, not chosen among):\n")
            print(HEAD)
            for k in ("Gated bulls, no stop", "Gated bulls, monthly gate", "Gated bulls, half in DOWN",
                      "Gated bulls, cash at 0%", "Gated bulls + SPY trend", "BULLS, no stop"):
                line, s = row(k, G.get(k) or R[k], lo, hi, FRAC[FK[k]] if k in FK else None)
                STATS[(title, k)] = s
                print(line)
        print()

    g, b_, e, sp = (STATS[("2017-2026", k)] for k in ("GATED BULLS FIX10", "BULLS FIX10", "EQUAL FIX10", "SPY"))
    va = all(g["mdd"] > x["mdd"] for x in (b_, e, sp))
    vb = all(g["calmar"] > x["calmar"] for x in (b_, e, sp))
    vc = all(STATS[(p, "GATED BULLS FIX10")]["mdd"] > STATS[(p, "BULLS FIX10")]["mdd"] for p in ("2017-2021", "2022-2026"))
    print("## The verdict (2017-2026, all 68)\n")
    print(f"- (a) worst drawdown shallower than BULLS FIX10's, EQUAL FIX10's and SPY's: {'yes' if va else 'no'} "
          f"({g['mdd'] * 100:.1f}% against {b_['mdd'] * 100:.1f}%, {e['mdd'] * 100:.1f}%, {sp['mdd'] * 100:.1f}%)")
    print(f"- (b) higher Calmar than all three: {'yes' if vb else 'no'} "
          f"({g['calmar']:.2f} against {b_['calmar']:.2f}, {e['calmar']:.2f}, {sp['calmar']:.2f})")
    print(f"- (c) shallower than BULLS FIX10 in 2017-2021 and in 2022-2026: {'yes' if vc else 'no'} "
          + "; ".join(f"{p} {STATS[(p, 'GATED BULLS FIX10')]['mdd'] * 100:.1f}% against {STATS[(p, 'BULLS FIX10')]['mdd'] * 100:.1f}%"
                      for p in ("2017-2021", "2022-2026")))
    VERDICT = va and vb and vc
    print(f"\n**The gate cuts drawdowns (all three): {'YES' if VERDICT else 'NO'}**\n")

    print("### The same on the other sets of stocks (2017-2026; worst drawdown and Calmar: gated / always / equal)\n")
    print("| Stocks | Gated bulls | Bulls always | Equal | (a) and (b) vs bulls, equal and SPY |\n|---|---|---|---|---|")
    SETS = {}
    for un, u in UNIVERSES:
        if un == "All 68":
            rb, re_ = R["BULLS FIX10"], R["EQUAL FIX10"]
        else:
            rb = RS.daily(bull_book(u), "FIX10")
            re_ = RS.daily({m: RS.equal(m, u) for m in MONTHS}, "FIX10")
        rg = gate(rb)
        sg, sb, se = (dd_stats(x, "2017") for x in (rg, rb, re_))
        ok = all(sg["mdd"] > x["mdd"] for x in (sb, se, sp)) and all(sg["calmar"] > x["calmar"] for x in (sb, se, sp))
        SETS[un] = {"gated": sg, "always": sb, "equal": se, "ok": ok}
        print(f"| {un} | {sg['mdd'] * 100:.0f}% / {sg['calmar']:.2f} ({sg['cagr'] * 100:+.1f}%) | "
              f"{sb['mdd'] * 100:.0f}% / {sb['calmar']:.2f} ({sb['cagr'] * 100:+.1f}%) | "
              f"{se['mdd'] * 100:.0f}% / {se['calmar']:.2f} ({se['cagr'] * 100:+.1f}%) | {'yes' if ok else 'no'} |")

    print("\n### The other measures, gated the same way (all 68, 2017-2026; shown, not chosen among)\n")
    print(HEAD)
    for ms in OTHERS:
        rb = RS.daily(NLS.book(u68, ms, mode="BULL"), "FIX10")
        line, s = row(f"Gated {ms} top third", gate(rb), "2017", None, FRAC["daily"])
        STATS[("2017-2026", f"Gated {ms}")] = s
        print(line)

    print("\n## SPY's five worst drawdowns since 2017: each book's return over the same window\n")
    keys = ("GATED BULLS FIX10", "BULLS FIX10", "EQUAL FIX10", "GATED SPY", "Gated bulls + SPY trend")
    print("| SPY peak | SPY trough | SPY | Regime over the window | " + " | ".join(keys) + " |\n|---|---|---|---|" + "---|" * len(keys))
    EPI = []
    for pk, tr, rec, depth in episodes(P.SPY):
        ia, ib = DAYS.index(pk), DAYS.index(tr)
        upf = statistics.fmean(FRAC["daily"][j] for j in range(ia + 1, ib + 1))
        cells = [window_ret(G.get(k) or R[k], pk, tr) for k in keys]
        EPI.append({"peak": pk, "trough": tr, "spy": depth, "invested": upf, "books": dict(zip(keys, cells))})
        print(f"| {pk} | {tr} | {depth * 100:.1f}% | UP on {upf * 100:.0f}% of days | " + " | ".join(f"{c * 100:+.1f}%" for c in cells) + " |")

    print("\n## The gated book's own five worst drawdowns since 2017\n")
    print("| Peak | Trough | Recovered | Depth | SPY over the window |\n|---|---|---|---|---|")
    OWN = []
    for pk, tr, rec, depth in episodes(G["GATED BULLS FIX10"]):
        OWN.append({"peak": pk, "trough": tr, "rec": rec, "depth": depth, "spy": window_ret(P.SPY, pk, tr)})
        print(f"| {pk} | {tr} | {rec or 'not yet'} | {depth * 100:.1f}% | {window_ret(P.SPY, pk, tr) * 100:+.1f}% |")

    print("\n## Calendar years (all 68)\n")
    ys = {k: DG.years(G.get(k) or R[k]) for k in ("GATED BULLS FIX10", "BULLS FIX10", "EQUAL FIX10", "GATED SPY", "SPY")}
    print("| Year | Invested | Gated bulls | Bulls always | Equal FIX10 | Gated SPY | SPY |\n|---|---|---|---|---|---|---|")
    for y in sorted(ys["SPY"]):
        if y < "2017":
            continue
        js = [j for j in range(1, NDAYS) if DAYS[j][:4] == y]
        inv = statistics.fmean(FRAC["daily"][j] for j in js)
        print(f"| {y} | {inv * 100:.0f}% | " + " | ".join(f"{ys[k][y] * 100:+.1f}%" for k in ys) + " |")

    print("\n## The list: the bullish names in each UP stretch since 2017\n")
    i17 = bisect.bisect_left(SPYD, "2017-01-01")
    STRETCH = []
    print("| UP from | to | Days | Gated bulls | SPY | Bullish names on the first day (newest monthly set) |\n|---|---|---|---|---|---|")
    for s, a, b in SM.spells(REG, i17):
        if s != "UP" or SPYD[a] > DAYS[-1]:
            continue
        ja = bisect.bisect_left(DAYS, SPYD[a])
        jb = min(bisect.bisect_left(DAYS, SPYD[b]) + 1, NDAYS - 1)
        first = ja + 1 if ja + 1 < NDAYS else ja
        m = MONTH_J[first]
        names = sorted(NLS.bull_pick(NLS.MEAS[m], DG.listed(m, u68), "LABEL") or {})
        gr = math.prod(1 + x for x in G["GATED BULLS FIX10"][ja + 1:jb + 1]) - 1
        sr = math.prod(1 + x for x in P.SPY[ja + 1:jb + 1]) - 1
        STRETCH.append({"from": SPYD[a], "to": SPYD[b] if b < len(SPYD) - 1 else None, "days": b - a + 1, "month": m,
                        "gated": gr, "spy": sr, "names": names})
        print(f"| {SPYD[a]} | {SPYD[b] if b < len(SPYD) - 1 else 'now'} | {b - a + 1} | {gr * 100:+.1f}% | {sr * 100:+.1f}% | "
              f"{len(names)}: {', '.join(names)} |")
    cnt, upm = {}, 0
    for m in MONTHS:
        if m < "2017" or MSTATE[m] != "UP":
            continue
        upm += 1
        for t in NLS.bull_pick(NLS.MEAS[m], DG.listed(m, u68), "LABEL") or {}:
            cnt[t] = cnt.get(t, 0) + 1
    print(f"\nHow often each stock was bullish in the {upm} UP months since 2017 (most first):\n")
    srt = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))
    print(", ".join(f"{t} {c}" for t, c in srt))
    never = sorted(t for t in u68 if t not in cnt)
    print(f"\nNever bullish in an UP month: {', '.join(never) or 'none'}")

    print("\n## Now\n")
    last = DAYS[-1]
    d_now = next(x for x in (RG.plus(last, k) for k in range(1, 8)) if datetime.date.fromisoformat(x).weekday() < 5)
    i = len(SPYD) - 1
    sp_now = SM.spells(REG)[-1]
    c20 = SM.chg(i, 20)
    leave = statistics.fmean(NLS.NLD[i - 99:i - 79])
    need = leave + 5 * 0.0025 * SM.MA[i]
    print(f"- The regime: **{REG[i]}** since {SPYD[sp_now[1]]} (so the book is in cash).")
    print(f"- The 100-day average's 20-day change: {c20 * 100:+.2f}% (UP needs more than +0.25%).")
    print(f"- To turn UP within 20 trading days, net liquidity must average about ${need / 1e6:.3f} trillion over them "
          f"(the latest level ${NLS.NLD[i] / 1e6:.3f} trillion; the 20 days leaving the average ${leave / 1e6:.3f} trillion).")
    names_now = [t for t in u68 if DG.level_before(t, d_now)]
    hist = {}
    for r_ in sorted(X.R, key=lambda r_: r_["as_of"]):
        hist.setdefault(r_["ticker"], []).append(r_["as_of"])
    rows_now = {}
    for t in names_now:
        ds_ = [x for x in hist.get(t, []) if x < d_now]
        if ds_:
            rows_now[t] = NLS.load_metrics(t, ds_[-1])
    bull_now = sorted((t for t in rows_now if rows_now[t]["FUND"] >= NLS.LABEL_CUT), key=lambda t: (-rows_now[t]["FUND"], t))
    print(f"- Bullish on fundamentals today ({len(bull_now)} of {len(rows_now)}; composite, latest model): "
          + ", ".join(f"{t} {rows_now[t]['FUND']:.2f}" for t in bull_now))

    if json_path:
        week = [datetime.date.fromisoformat(x).isocalendar()[:2] for x in DAYS]
        keep = [j for j in range(NDAYS) if DAYS[j] >= "2017" and (j == NDAYS - 1 or week[j] != week[j + 1])]
        curves = {}
        for k in ("GATED BULLS FIX10", "BULLS FIX10", "EQUAL FIX10", "SPY", "GATED SPY", "Gated bulls + SPY trend"):
            pth = {d: (v, dd) for d, v, dd in path(G.get(k) or R[k], "2017")}
            curves[k] = {"eq": [round(pth[DAYS[j]][0], 5) for j in keep], "dd": [round(pth[DAYS[j]][1], 5) for j in keep]}
        out = {"dates": [DAYS[j] for j in keep], "inv": [FRAC["daily"][j + 1] if j + 1 < NDAYS else FRAC["daily"][j] for j in keep],
               "curves": curves, "stats": {f"{p}|{k}": v for (p, k), v in STATS.items()}, "verdict": VERDICT,
               "sets": SETS, "episodes": EPI, "own": OWN, "stretches": STRETCH, "count": srt, "upm": upm,
               "years": ys, "now": {"state": REG[i], "since": SPYD[sp_now[1]], "c20": c20, "need": need,
                                    "level": NLS.NLD[i], "leave": leave,
                                    "bulls": [[t, rows_now[t]["FUND"]] for t in bull_now], "date": d_now}}
        with open(json_path, "w") as fh:
            json.dump(out, fh, default=str)


def posthoc():
    print("## ADDED AFTER THE FIRST RUN: which half cuts the drawdowns, the liquidity gate or the SPY trend filter?\n")
    print("The bulls with the 10% stop: always held; the liquidity gate alone; the SPY trend filter alone (SPY above its")
    print("200-day average at the previous close); both. Cash at the federal funds rate.\n")
    u68 = RS.ALL68
    rb = RS.daily(bull_book(u68), "FIX10")
    books = (("Bulls always", rb, "always"), ("Liquidity gate", gate(rb), "daily"),
             ("SPY trend only", gate(rb, "trendonly"), "trendonly"), ("Both", gate(rb, "trend"), "trend"),
             ("SPY", P.SPY, None), ("SPY, trend only", gate(P.SPY, "trendonly"), "trendonly"))
    for title, lo, hi in PERIODS:
        print(f"### {title} (all 68)\n")
        print(HEAD)
        for k, r, fk in books:
            print(row(k, r, lo, hi, FRAC[fk] if fk else None)[0])
        print()
    print("### SPY's five worst drawdowns since 2017\n")
    print("| SPY peak | SPY trough | SPY | " + " | ".join(k for k, _, _ in books[:4]) + " |\n|---|---|---|" + "---|" * 4)
    for pk, tr, rec, depth in episodes(P.SPY):
        print(f"| {pk} | {tr} | {depth * 100:.1f}% | " + " | ".join(f"{window_ret(r, pk, tr) * 100:+.1f}%" for _, r, _ in books[:4]) + " |")
    print("\n### Every set of stocks, 2017-2026 and 2008-2016 (worst drawdown / Calmar / return)\n")
    print("| Stocks | Period | Bulls always | Liquidity gate | SPY trend only | Both |\n|---|---|---|---|---|---|")
    for un, u in UNIVERSES:
        r0 = rb if un == "All 68" else RS.daily(bull_book(u), "FIX10")
        rs_ = (r0, gate(r0), gate(r0, "trendonly"), gate(r0, "trend"))
        for title, lo, hi in (("2017-2026", "2017", None), ("2008-2016", None, "2016")):
            cells = []
            for x in rs_:
                s_ = dd_stats(x, lo, hi)
                cells.append(f"{s_['mdd'] * 100:.0f}% / {s_['calmar']:.2f} / {s_['cagr'] * 100:+.1f}%")
            print(f"| {un} | {title} | " + " | ".join(cells) + " |")
    sw = {k: sum(1 for j in range(2, NDAYS) if DAYS[j] >= "2017" and FRAC[k][j] != FRAC[k][j - 1])
          for k in ("daily", "trendonly", "trend")}
    print(f"\nSwitches since 2017: liquidity gate {sw['daily']}, SPY trend only {sw['trendonly']}, both {sw['trend']}.")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "posthoc" in args:
        posthoc()
        sys.exit()
    main(args[args.index("--json") + 1] if "--json" in args else None)
