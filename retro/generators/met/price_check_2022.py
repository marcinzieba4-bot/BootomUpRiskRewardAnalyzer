#!/usr/bin/env python3
"""Compare the prices that MetLife's filings of 2022-2026 print with those the MET models of 2022-2026 use (Yahoo's closes and daily ranges
as traded). The filings print no quarterly highs and lows, so each month's average repurchase price is held against that month's daily
range. No model is read or written.

    python3 retro/generators/met/price_check_2022.py --filings <dir>
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from build_acn import load_series  # noqa: E402

root = sys.argv[sys.argv.index("--filings") + 1]
raw = load_series("MET")
MON = "January February March April May June July August September October November December".split()
seen, bad = set(), 0
for p in sorted(glob.glob(os.path.join(root, "ten[kq]", "*-2[2-6]-*", "10-[KQ]__*.rows.txt"))):
    for ln in open(p, encoding="utf-8"):
        m = re.match(r"(%s) 1\s*[-—–]+\s*(?:\1|%s) \d+, (202[2-6]) \| ([\d,]+) \| \$? ?(\d+\.\d\d)" % ("|".join(MON), "|".join(MON)), ln)
        if m:
            ym = f"{m[2]}-{MON.index(m[1]) + 1:02d}"
            days = [v for d, v in raw.items() if d.startswith(ym)]
            lo, hi = min(v[1] for v in days), max(v[0] for v in days)
            seen.add(ym)
            if not lo - 0.01 <= float(m[4]) <= hi + 0.01:
                bad += 1
                print(ym, "average price paid", m[4], "outside the month's range", round(lo, 2), round(hi, 2))
want = [f"{y}-{m:02d}" for y in range(2022, 2027) for m in range(1, 13) if (y, m) <= (2026, 9)]
print(f"{len(seen) - bad} of {len(seen)} monthly average repurchase prices of 2022-2026 lie inside the month's daily range; months with none read: {[x for x in want if x not in seen]}")
