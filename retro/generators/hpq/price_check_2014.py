#!/usr/bin/env python3
"""Yahoo's HPQ series, put back to the price as traded, against the quarterly ranges of stock prices (highs and lows) that the FY2014-FY2017
10-Ks print: sixteen fiscal quarters, FY2014-FY2017. Yahoo's 2202:1000 of 2015-11-02 (the distribution of Hewlett Packard Enterprise) is undone for
the days before it, as the builder does.

    python3 -I retro/generators/hpq/price_check_2014.py --filings <dir>        # gen_hpq_2014.py's downloads; exits non-zero on a miss
"""
import argparse
import datetime as dt
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402
from build_acn import load_series  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--filings", required=True)
SP = ap.parse_args().filings
chart = retro_tool.chart("HPQ")
raw = {d: tuple(v * retro_tool.split_factor(chart, d) for v in x) for d, x in load_series("HPQ").items() if "2013-10-01" < d < "2018-01-01"}
bad, worst, n = 0, 0.0, 0
for acc, fy in (("0001047469-14-009977", 2014), ("0001047469-15-009251", 2015), ("0000047217-16-000093", 2016), ("0000047217-17-000043", 2017)):
    t = open(glob.glob(os.path.join(SP, "tenk", acc, "10-K__*.rows.txt"))[0], encoding="utf-8").read().splitlines()
    i = next(k for k, x in enumerate(t) if re.match(r"Range of per share stock prices", x))
    lo, hi = ([float(c) for c in t[i + j].split("|")[1:]] for j in (1, 2))
    assert t[i + 1].startswith("Low |") and t[i + 2].startswith("High |") and len(lo) == len(hi) == 4
    for q in range(4):
        s = [dt.date(fy - 1, 11, 1), dt.date(fy, 2, 1), dt.date(fy, 5, 1), dt.date(fy, 8, 1), dt.date(fy, 11, 1)]
        days = [d for d in raw if s[q].isoformat() <= d < s[q + 1].isoformat()]
        L, H = min(raw[d][1] for d in days), max(raw[d][0] for d in days)
        off = max(abs(L / lo[q] - 1), abs(H / hi[q] - 1)) * 100
        worst, n = max(worst, off), n + 1
        if off > 0.1:
            print(f"FY{fy} Q{q + 1}: report {lo[q]:.2f} - {hi[q]:.2f}, Yahoo {L:.2f} - {H:.2f} ({off:.2f}%)")
        bad += off > 1
print(f"{n} fiscal quarters FY2014-FY2017: {n - bad} within 1% on the low and the high, worst {worst:.2f}%; "
      f"last close before the distribution {raw['2015-10-30'][2]:.2f}, first after it {raw['2015-11-02'][2]:.2f}")
sys.exit(1 if bad else 0)
