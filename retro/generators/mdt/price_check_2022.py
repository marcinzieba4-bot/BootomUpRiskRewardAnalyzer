#!/usr/bin/env python3
"""Compare Yahoo's MDT series with the closing price on the cover of the FY2022-FY2026 10-Ks. <dir> is gen_mdt_2022.py's.

    python3 retro/generators/mdt/price_check_2022.py <dir>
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
SRC = {2022: "0001613103-22-000023", 2023: "0001613103-23-000040", 2024: "0001613103-24-000072", 2025: "0001613103-25-000091", 2026: "0001628280-26-044354"}
n = bad = 0
for fy, acc in SRC.items():
    L = open(glob.glob(os.path.join(SP, "plc", "tenk", acc, "10-K__*.rows.txt"))[0], encoding="utf-8").read().splitlines()
    m = next(m for l in L[:60] for m in [re.search(r"as of ([A-Z][a-z]+ \d+, \d{4}), based on the closing price of \$([\d.]+)", l)] if m)
    d, v = dt.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat(), float(m.group(2))
    n += 1
    bad += abs(raw[d][2] / v - 1) > 0.012
    print(f"FY{fy} cover, close of {d}: report {v:.2f}, Yahoo {raw[d][2]:.2f}")
print(f"{n} printed prices, {bad} differ from Yahoo's by more than 1.2%")
