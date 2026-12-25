#!/usr/bin/env python3
"""Compare Yahoo's BAX closes, as traded, with the quarterly highs and lows the FY2013, FY2014 and FY2016 10-Ks print, and Yahoo's factor of
2015-07-01 with the 10-K for 2015, which prints the quarters before the distribution as adjusted closing prices.

    python3 -I retro/generators/bax/price_check_2014.py <dir>     # <dir>: the downloads of gen_bax_2014.py's docstring
"""
import datetime as dt
import glob
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import retro_tool  # noqa: E402
from build_acn import load_series  # noqa: E402
raw, chart = load_series("BAX"), retro_tool.chart("BAX")
EX, FACTOR = "2015-07-01", 1.841
traded = {d: v[2] * (FACTOR if d < EX else 1) for d, v in raw.items() if d >= "2013"}
off = chart["meta"]["gmtoffset"]
div = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["amount"] for v in chart["events"]["dividends"].values()}


def table(acc, nth=0):
    lines = open(glob.glob(os.path.join(sys.argv[1], "tenk", acc, "10-K__*.rows.txt"))[0], encoding="utf-8").read().splitlines()
    k = [i for i, l in enumerate(lines) if l.startswith("Market price per common share")][nth]
    out = []
    for side, l in zip(("high", "low"), lines[k + 1:k + 3]):
        assert l.lower().startswith(side), l
        out.append([float(x) for x in re.findall(r"\d+\.\d\d", l)][:4])
    return out


def ends(series, y, q):
    v = [series[d] for d in series if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == q]
    return max(v), min(v)


n = bad = 0
worst = 0.0
for y, acc, nth in ((2013, "0001193125-14-061654", 0), (2014, "0001193125-15-065871", 0), (2015, "0001193125-16-479471", 0), (2016, "0001564590-17-002240", 0)):
    t = table(acc, nth)
    for q in range(4):
        if y == 2015 and q < 2:                            # adjusted for the separation: below
            continue
        for side in (0, 1):
            v = ends(traded, y, q)[side]
            e = v / t[side][q] - 1
            n, worst = n + 1, max(worst, abs(e))
            if abs(e) > 0.005:
                bad += 1
                print(f"{y} Q{q + 1} {('high', 'low')[side]}: 10-K {t[side][q]:.2f}, Yahoo as traded {v:.2f} ({e * 100:+.1f}%)")
print(f"{n} printed quarterly highs and lows as traded: {bad} differ by more than 0.5%, the largest difference is {worst * 100:.2f}%")
# the adjusted closing prices of 2014 and the first half of 2015: the separation's factor and, by the prints themselves, the dividends to the end of 2015
days = sorted(traded)
adj, f = {}, 1.0
for i in range(len(days) - 1, -1, -1):
    d = days[i]
    if d > "2015-12-31":
        continue
    adj[d] = traded[d] * f / (FACTOR if d < EX else 1)
    if d in div and i:
        a = div[d] * (FACTOR if d < EX else 1)             # the dividend as paid
        f *= 1 - a / traded[days[i - 1]]
for y, nth, qs in ((2015, 0, (0, 1)), (2014, 1, range(4))):
    t = table("0001193125-16-479471", nth)
    for q in qs:
        print(f"{y} Q{q + 1}: 10-K adjusted {t[0][q]:.2f} / {t[1][q]:.2f}; Yahoo's factor and the dividends to 2015-12-31 give {ends(adj, y, q)[0]:.2f} / {ends(adj, y, q)[1]:.2f}")
