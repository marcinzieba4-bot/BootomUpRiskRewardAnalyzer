#!/usr/bin/env python3
"""Compare the quarterly highs and lows that MetLife's FY2013-FY2016 10-Ks print with the prices the MET models of 2014-2017 use: Yahoo's
closes as traded (its 1122:1000 of 2017-08-07 undone for the days before). No model is read or written.

    python3 retro/generators/met/price_check_2014.py --filings <dir>
"""
import glob
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import retro_tool as T  # noqa: E402
from build_acn import load_series  # noqa: E402

root = sys.argv[sys.argv.index("--filings") + 1]
raw, chart = load_series("MET"), T.chart("MET")
bad = rows = 0
for y, acc in ((2013, "0000937834-14-000011"), (2014, "0000937834-15-000009"), (2015, "0000937834-16-000077"), (2016, "0000937834-17-000003")):
    ls = open(glob.glob(os.path.join(root, "tenk", acc, "10-K__*.rows.txt"))[0], encoding="utf-8").read().split("\n")
    i = ls.index("Common Stock Price")                  # the first table is the 10-K's own year
    assert ls[i + 3] == str(y - 1), (y, ls[i + 3])
    for k, (lab, fn) in enumerate((("High", max), ("Low", min)), 1):
        got = [float(x) for x in re.findall(r"\d+\.\d\d", ls[i + k])]
        assert ls[i + k].startswith(lab) and len(got) == 4
        for q, g in enumerate(got):
            ms = [f"{y}-{m:02d}" for m in range(3 * q + 1, 3 * q + 4)]
            v = round(fn(p[2] * T.split_factor(chart, d) for d, p in raw.items() if d[:7] in ms), 2)
            rows += 1
            if abs(v - g) > 0.011:
                bad += 1
                print(y, f"Q{q + 1}", lab, "10-K", g, "Yahoo", v)
print(f"{rows - bad} of {rows} quarterly highs and lows match to the cent")
