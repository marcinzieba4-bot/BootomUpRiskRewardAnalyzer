#!/usr/bin/env python3
"""Compare Yahoo's MDT series with the prices printed in the FY2018-FY2021 10-Ks: the quarterly highs and lows of fiscal 2018 (the last 10-K
that prints them) and the closing price on the cover of each 10-K. <dir> is gen_mdt_2018.py's.

    python3 retro/generators/mdt/price_check_2018.py <dir>
"""
import datetime as dt
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from build_acn import load_series  # noqa: E402

SP, raw = sys.argv[1], load_series("MDT")
SRC = {2018: "0001613103-18-000024", 2019: "0001613103-19-000028", 2020: "0001613103-20-000021", 2021: "0001613103-21-000027"}
n = bad = 0
for fy, acc in SRC.items():
    L = open(glob.glob(os.path.join(SP, "plc", "tenk", acc, "10-K__*.rows.txt"))[0], encoding="utf-8").read().splitlines()
    m = next(m for l in L[:60] for m in [re.search(r"as of ([A-Z][a-z]+ \d+, \d{4}), based on the closing price of \$([\d.]+)", l)] if m)
    d, v = dt.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat(), float(m.group(2))
    n += 1
    bad += abs(raw[d][2] / v - 1) > 0.012
    print(f"FY{fy} cover, close of {d}: report {v:.2f}, Yahoo {raw[d][2]:.2f}")
    if fy > 2018:
        continue
    e, q = dt.date(2018, 4, 27), []
    for k in (3, 2, 1, 0):                                         # quarter k + 1 ends 13 * (3 - k) weeks before the year does
        a = dt.date(2017, 4, 28) if k == 0 else e - dt.timedelta(weeks=13)
        q.insert(0, (a.isoformat(), e.isoformat()))
        e = a
    for lab in ("High", "Low"):
        vals = [float(x) for x in re.findall(r"\d+\.\d\d", next(x for x in L if x.startswith(f"2018 {lab} |")))]
        assert len(vals) == 4
        for (a, b), v in zip(q, vals):
            ds = [raw[x] for x in raw if a < x <= b]
            ys = (max(x[2] for x in ds), max(x[0] for x in ds)) if lab == "High" else (min(x[2] for x in ds), min(x[1] for x in ds))
            n += 1
            if abs(min(ys, key=lambda x: abs(x / v - 1)) / v - 1) > 0.012:
                bad += 1
                print(f"FY2018 quarter to {b} {lab}: report {v:.2f}, Yahoo {ys[0]:.2f} close, {ys[1]:.2f} intraday")
print(f"{n} printed prices, {bad} differ from Yahoo's by more than 1.2%")
