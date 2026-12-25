#!/usr/bin/env python3
"""Compare Yahoo's BAX prices, as traded, with the quarterly highs and lows Baxter's annual reports print (1997-2008).

    python3 -I retro/generators/bax/price_check.py <dir>     # <dir>: the downloads of gen_bax.py's docstring

The report for 1998 prints intraday highs and lows for 1997 and 1998; the later ones print closes. A report published before the two-for-one
split of 2001-05-31 prints prices on the share of its day, so the traded price of that day is compared (every factor after the day undone).
"""
import glob
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import retro_tool  # noqa: E402
from build_acn import load_series  # noqa: E402
SP = sys.argv[1]
raw, chart = load_series("BAX"), retro_tool.chart("BAX")
SRC = {"0000950131-99-001586": (1998, 1997), "0000950131-01-500106": (2000, 1999), "0000950131-02-000882": (2001,), "0000950131-03-001306": (2002,),
       "0001193125-04-040579": (2003,), "0001193125-05-052405": (2004,), "0000950137-06-002686": (2005,), "0000950137-07-002905": (2006,),
       "0000950137-08-002771": (2007,), "0000950137-09-001173": (2008,)}
bad = n = 0
worst = 0.0
for acc, years in SRC.items():
    ps = sorted(glob.glob(os.path.join(SP, "tenk", acc, "EX-13*")))
    p = next((x for x in ps if x.endswith(".rows.txt") and acc >= "0000950137" or x.endswith(".rows.txt") and acc.startswith("0001193125")),
             next(x for x in ps if not x.endswith(".rows.txt")))
    lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
    pick = lambda lab: [[float(x) for x in re.findall(r"\d+\.\d+", l)] for l in lines if re.match(r"^\s*" + lab + r"\b", l) and len(re.findall(r"\d+\.\d+", l)) == 5]
    hi, lo = pick("High"), pick("Low")
    for k, y in enumerate(years):
        for side, vals in (("high", hi[k]), ("low", lo[k])):
            for q in range(4):
                ds = [d for d in raw if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == q]
                col = 2 if y >= 1999 else 0 if side == "high" else 1
                f = retro_tool.split_factor(chart, ds[-1] if y <= 2000 else "2009-12-31")     # from the report for 2001 on, on the share after the split
                v = (max if side == "high" else min)(raw[d][col] * f for d in ds)
                e = v / vals[q] - 1
                n, worst = n + 1, max(worst, abs(e))
                if abs(e) > 0.005:
                    bad += 1
                    print(f"{y} Q{q + 1} {side}: report {vals[q]:.2f}, Yahoo as traded {v:.2f} ({e * 100:+.1f}%)")
print(f"{n} printed quarterly highs and lows of 1997-2008: {bad} differ by more than 0.5%, the largest difference is {worst * 100:.2f}%")
