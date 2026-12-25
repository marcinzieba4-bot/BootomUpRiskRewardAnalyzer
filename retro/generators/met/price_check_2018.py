#!/usr/bin/env python3
"""Compare the prices that MetLife's filings of 2018-2021 print with those the MET models of 2018-2021 use (Yahoo's closes and daily ranges
as traded). The FY2017 10-K prints the quarterly closing highs and lows of 2017, those before the distribution of August 2017 over Yahoo's
1.122; later 10-Ks print none, so each month's average repurchase price is held against that month's daily range. No model is read or written.

    python3 retro/generators/met/price_check_2018.py --filings <dir>
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from build_acn import load_series  # noqa: E402

root = sys.argv[sys.argv.index("--filings") + 1]
raw = load_series("MET")                                # Yahoo's series: the days before 2017-08-07 are already over 1.122
rd = lambda p: open(p, encoding="utf-8").read().split("\n")
ls = rd(glob.glob(os.path.join(root, "tenk", "0000937834-18-000005", "10-K__*.rows.txt"))[0])
i = ls.index("Common Stock Price")
ok = 0
for k, fn in ((1, max), (2, min)):
    for q, g in enumerate(float(x) for x in re.findall(r"\d+\.\d\d", ls[i + k])):
        v = round(fn(p[2] for d, p in raw.items() if d[:7] in [f"2017-{m:02d}" for m in range(3 * q + 1, 3 * q + 4)]), 2)
        ok += abs(v - g) < 0.011
        if abs(v - g) >= 0.011:
            print("2017", f"Q{q + 1}", ls[i + k][:4], "10-K", g, "Yahoo", v)
print(f"{ok} of 8 quarterly closing highs and lows of 2017 match to the cent")
MON = "January February March April May June July August September October November December".split()
n = bad = 0
for p in sorted(glob.glob(os.path.join(root, "ten[kq]", "*", "10-[KQ]__*.rows.txt"))):
    for ln in rd(p):
        m = re.match(r"(%s) 1\s*[-—–]+\s*(?:\1|%s) \d+, (20(?:1[89]|2[01])) \| ([\d,]+) \| \$? ?(\d+\.\d\d)" % ("|".join(MON), "|".join(MON)), ln)
        if m:
            ym = f"{m[2]}-{MON.index(m[1]) + 1:02d}"
            days = [v for d, v in raw.items() if d.startswith(ym)]
            lo, hi, n = min(v[1] for v in days), max(v[0] for v in days), n + 1
            if not lo - 0.01 <= float(m[4]) <= hi + 0.01:
                bad += 1
                print(ym, "average price paid", m[4], "outside the month's range", round(lo, 2), round(hi, 2))
print(f"{n - bad} of {n} monthly average repurchase prices of 2018-2021 lie inside the month's daily range")
