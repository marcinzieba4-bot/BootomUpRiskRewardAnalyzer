#!/usr/bin/env python3
"""Compare Yahoo's BAX closes, as traded, with the quarterly highs and lows the FY2009-FY2012 10-Ks print (2009-2012).

    python3 -I retro/generators/bax/price_check_2010.py <dir>     # <dir>: the downloads of gen_bax_2010.py's docstring
"""
import glob
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import retro_tool  # noqa: E402
from build_acn import load_series  # noqa: E402
raw, chart = load_series("BAX"), retro_tool.chart("BAX")
fx = retro_tool.split_factor(chart, "2013-12-31")
SRC = {2009: "0000950123-10-015380", 2010: "0000950123-11-017190", 2011: "0001193125-12-075661", 2012: "0001193125-13-069609"}
bad = n = 0
worst = 0.0
for y, acc in SRC.items():
    lines = open(glob.glob(os.path.join(sys.argv[1], "tenk", acc, "10-K__*.rows.txt"))[0], encoding="utf-8").read().splitlines()
    k = next(i for i, l in enumerate(lines) if l.startswith("Market price"))
    for side, l in zip(("high", "low"), lines[k + 1:k + 3]):
        assert l.lower().startswith(side), l
        vals = [float(x) for x in re.findall(r"\d+\.\d+", l)]
        for q in range(4):
            v = (max if side == "high" else min)(raw[d][2] * fx for d in raw if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == q)
            e = v / vals[q] - 1
            n, worst = n + 1, max(worst, abs(e))
            if abs(e) > 0.005:
                bad += 1
                print(f"{y} Q{q + 1} {side}: 10-K {vals[q]:.2f}, Yahoo's close as traded {v:.2f} ({e * 100:+.1f}%)")
print(f"{n} printed quarterly highs and lows of 2009-2012: {bad} differ by more than 0.5%, the largest difference is {worst * 100:.2f}%")
