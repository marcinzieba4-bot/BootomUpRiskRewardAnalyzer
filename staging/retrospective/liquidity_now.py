#!/usr/bin/env python3
"""
LiquidityBulls' two filters today, in seconds and without the engine: the BAND25 net-liquidity regime
(net_liquidity_switch.py + net_liquidity_smooth.py, replicated) and SPY's total-return index against its 200-day average
(net_liquidity_gate.py). Reads data/fed_*_h41.csv and Yahoo's SPY (retro_tool's cache). Prints the state, the last
switches and what it takes for liquidity to turn UP. A check, not a model: it writes nothing.

    python3 staging/retrospective/liquidity_now.py
"""
import bisect
import csv
import datetime
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "retro"))
import retro_tool as rt  # noqa: E402

BAND = 0.0025


def load(name):
    with open(os.path.join(HERE, "data", name)) as fh:
        return dict(sorted((r["date"], float(r["value"])) for r in csv.DictReader(l for l in fh if not l.startswith("#"))))


def main():
    TA, TGA, RRP = (load(f) for f in ("fed_total_assets_h41.csv", "fed_tga_h41.csv", "fed_rrp_others_h41.csv"))
    ds = sorted(set(TA) & set(TGA) & set(RRP))
    NL = [TA[d] - TGA[d] - RRP[d] for d in ds]
    USE = [(datetime.date.fromisoformat(d) + datetime.timedelta(days=2)).isoformat() for d in ds]   # used after its Friday
    closes, divs = rt.fetch_prices("SPY")
    days = sorted(closes)
    NLD = [NL[i] if (i := bisect.bisect_left(USE, t) - 1) >= 0 else None for t in days]
    N = len(days)
    F = next(i for i in range(99, N) if None not in NLD[i - 99:i + 1])
    MA = [None] * N
    for i in range(F, N):
        MA[i] = statistics.fmean(NLD[i - 99:i + 1])
    st, s, c20 = [None] * N, None, [None] * N
    for i in range(F + 20, N):
        c20[i] = MA[i] / MA[i - 20] - 1
        s = ("UP" if c20[i] > 0 else "DOWN") if s is None else ("UP" if c20[i] > BAND else "DOWN" if c20[i] < -BAND else s)
        st[i] = s
    cash = {}                                                      # SPY total-return index, dividends on the ex-date
    for d, a in divs:
        k = bisect.bisect_left(days, d)
        if k < N:
            cash[days[k]] = cash.get(days[k], 0.0) + a
    tr, v = [1.0], 1.0
    for k in range(1, N):
        v *= (closes[days[k]] + cash.get(days[k], 0.0)) / closes[days[k - 1]]
        tr.append(v)
    trend = [k >= 199 and tr[k] > statistics.fmean(tr[k - 199:k + 1]) for k in range(N)]
    i = N - 1
    need = statistics.fmean(NLD[i - 99:i - 79]) + 5 * BAND * MA[i]
    gap = tr[i] / statistics.fmean(tr[i - 199:i + 1]) - 1
    sw = lambda xs: [(days[k], xs[k]) for k in range(1, N) if xs[k] != xs[k - 1] and xs[k - 1] is not None][-3:]
    print(f"Close of {days[i]} (H.4.1 to {ds[-1]}, usable from the Monday after its Friday)")
    print(f"  Liquidity: {st[i]}  (20-day change of the 100-day average {c20[i] * 100:+.2f}%; UP above +{BAND * 100:.2f}%, "
          f"DOWN below -{BAND * 100:.2f}%)")
    print(f"    level ${NLD[i] / 1e6:.3f}T, 100-day average ${MA[i] / 1e6:.3f}T; to turn UP within 20 trading days it must "
          f"average about ${need / 1e6:.3f}T over them")
    print(f"    last switches: {sw(st)}")
    print(f"  Trend: {'UP' if trend[i] else 'DOWN'}  (SPY total return {gap * 100:+.2f}% against its 200-day average; "
          f"close ${closes[days[i]]:,.2f})")
    print(f"    last switches: {[(d, 'UP' if x else 'DOWN') for d, x in sw(trend)]}")
    print(f"  LiquidityBulls: {'INVESTED' if st[i] == 'UP' and trend[i] else 'CASH'} from the next trading day")


if __name__ == "__main__":
    main()
