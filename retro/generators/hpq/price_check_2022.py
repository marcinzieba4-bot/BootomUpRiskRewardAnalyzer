#!/usr/bin/env python3
"""Yahoo's HPQ closes against the average prices HP paid for its own shares, month by month, that the 10-Qs and 10-Ks of fiscal 2022-2026 print (the
10-Ks from fiscal 2018 on no longer print quarterly price ranges): each average must lie between the month's low and high.

    python3 -I retro/generators/hpq/price_check_2022.py --filings <dir>        # gen_hpq_2022.py's downloads; exits non-zero on a miss
"""
import argparse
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
raw = {d: tuple(v * retro_tool.split_factor(chart, d) for v in x) for d, x in load_series("HPQ").items() if "2021-10-01" < d < "2027-01-01"}
M = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
ROW = re.compile(r"(?:Month #\d \()?(" + "|".join(M) + r") (20\d\d)\)? \| [\d,]+ \| \$? ?(\d+\.\d+) \|")
seen = {}
for p in sorted(glob.glob(os.path.join(SP, "ten[kq]", "*", "10-*__*.rows.txt"))):
    for ln in open(p, encoding="utf-8"):
        m = ROW.match(ln)
        if m and m[2] + f"-{M.index(m[1]) + 1:02d}" >= "2021-11":
            seen[f"{m[2]}-{M.index(m[1]) + 1:02d}"] = float(m[3])
bad = late = 0
for k, avg in sorted(seen.items()):
    days = [d for d in raw if d.startswith(k)]
    lo, hi = min(raw[d][1] for d in days), max(raw[d][0] for d in days)
    if not lo <= avg <= hi:                    # a purchase settles two trading days later, so a month's first shares may be bought in the month before
        days = [d for d in sorted(raw) if d < k][-2:] + days
        lo2, hi2 = min(raw[d][1] for d in days), max(raw[d][0] for d in days)
        ok = lo2 <= avg <= hi2
        bad += not ok
        late += ok
        print(f"{k}: average paid {avg:.2f}, Yahoo {lo:.2f} - {hi:.2f}; with the two trading days before the month {lo2:.2f} - {hi2:.2f}")
print(f"{len(seen)} months {min(seen)} to {max(seen)}: {len(seen) - bad - late} averages inside the month's range, {late} with the two trading days before it")
sys.exit(1 if bad or len(seen) < 38 else 0)
