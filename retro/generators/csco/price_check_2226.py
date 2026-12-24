#!/usr/bin/env python3
"""Yahoo's CSCO series against the prices in Cisco's own filings of 2022-2026. Since the FY2018 10-K the annual reports no longer print the
quarterly high and low that price_check.py reads, but every 10-Q and 10-K prints the average price paid per share for each fiscal month in
which Cisco repurchased stock (Issuer Purchases of Equity Securities): each must lie between Yahoo's low and high of that month.

    python3 -I retro/generators/csco/price_check_2226.py --filings <dir>        # exits non-zero on a miss
"""
import argparse
import datetime as dt
import glob
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(REPO, "retro"))
from build_acn import load_series  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--filings", required=True)
SP = ap.parse_args().filings
raw = load_series("CSCO")
DAY = r"([A-Z][a-z]+ \d{1,2}, 20\d\d)"
iso = lambda s: dt.datetime.strptime(s, "%B %d, %Y").date().isoformat()  # noqa: E731
got, files = {}, 0
for p in sorted(glob.glob(os.path.join(SP, "ten[kq]", "0000858877-*", "10-[KQ]__*.rows.txt"))):
    if not "22" <= os.path.basename(os.path.dirname(p)).split("-")[1] <= "26":
        continue
    files += 1
    for ln in open(p, encoding="utf-8", errors="replace"):
        m = re.match(rf"{DAY} to {DAY} \| ([\d,]+) \| \$? ?(\d+\.\d\d) \|", ln)
        if m:
            got[(iso(m.group(1)), iso(m.group(2)))] = float(m.group(4))
bad = 0
for (a, b), x in sorted(got.items()):
    days = [d for d in raw if a <= d <= b]
    lo, hi = min(raw[d][1] for d in days), max(raw[d][0] for d in days)
    if not lo - 0.01 <= x <= hi + 0.01:
        bad += 1
        print(f"{a} to {b}: average paid {x}, Yahoo {lo:.2f}-{hi:.2f}")
print(f"{files} filings, {len(got)} fiscal months with repurchases, {min(got)[0]} to {max(got)[1]}: {len(got) - bad} averages inside Yahoo's range")
sys.exit(1 if bad or files != 20 or len(got) < 48 else 0)
