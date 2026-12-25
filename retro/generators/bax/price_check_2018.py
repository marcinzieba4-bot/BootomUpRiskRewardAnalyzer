#!/usr/bin/env python3
"""Compare Yahoo's BAX prices of 2017-2020 with the prices Baxter's 10-Ks print: the quarterly highs and lows of closes for 2017, the closing price
on each cover page, and the average prices paid in the monthly repurchase tables (each must lie within that month's range). No factor of
Yahoo's falls in these years, so its series is the price as traded.

    python3 -I retro/generators/bax/price_check_2018.py <dir>     # <dir>: the downloads of gen_bax_2018.py's docstring
"""
import datetime as dt
import glob
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from build_acn import load_series  # noqa: E402
raw = load_series("BAX")
ACC = {2017: "0001564590-18-002954", 2018: "0001564590-19-003727", 2019: "0001628280-20-003693", 2020: "0001628280-21-001867"}
T = {y: open(glob.glob(os.path.join(sys.argv[1], "tenk", a, "10-K__*.rows.txt"))[0], encoding="utf-8").read() for y, a in ACC.items()}
n = bad = 0
L = T[2017].splitlines()
k = next(i for i, l in enumerate(L) if l.startswith("Market price per common share"))
for side, l in ((max, L[k + 1]), (min, L[k + 2])):
    assert l.startswith("High" if side is max else "Low"), l
    for q, v in enumerate([float(x) for x in re.findall(r"\d+\.\d\d", l)][:4]):
        y = side(raw[d][2] for d in raw if d[:4] == "2017" and (int(d[5:7]) - 1) // 3 == q)
        n, bad = n + 1, bad + (abs(y / v - 1) > 0.001)
print(f"2017: {n} quarterly highs and lows of closes, {bad} differ")
for y, t in T.items():
    m = re.search(r"as of (June \d+, \d{4}) .{0,120}?per share closing sale price of \$([\d.]+)", re.sub(r"\s+", " ", t))
    d = dt.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
    print(f"FY{y} 10-K cover, {d}: ${m.group(2)}; Yahoo ${raw[d][2]:.2f}")
    bad += abs(raw[d][2] - float(m.group(2))) > 0.005
    for mon, year, p in re.findall(r"^(\w+) 1, (\d{4}) through [^|]*\| [\d,]+ \| ([\d.]+) \|", t, re.M):
        mm = dt.datetime.strptime(f"{mon} {year}", "%B %Y").strftime("%Y-%m")
        lo, hi = min(raw[d][1] for d in raw if d.startswith(mm)), max(raw[d][0] for d in raw if d.startswith(mm))
        ok = lo <= float(p) <= hi
        bad += not ok
        print(f"  {mm}: average price paid ${p}, Yahoo's range ${lo:.2f}-{hi:.2f}: {'inside' if ok else 'OUTSIDE'}")
print("all agree" if not bad else f"{bad} differ")
sys.exit(1 if bad else 0)
