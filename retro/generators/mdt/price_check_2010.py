#!/usr/bin/env python3
"""Compare Yahoo's MDT prices with the quarterly highs and lows of the FY2010-FY2013 10-Ks (fiscal 2010-2013).

    python3 retro/generators/mdt/price_check_2010.py <dir>     # <dir>: the downloads of gen_mdt_2010.py's docstring

The FY2010 and FY2011 reports print closing quotations, the later 10-Ks "market sales quotations"; each figure is held against Yahoo's close
and against its intraday price, and the nearer one counts. A 53-week year (fiscal 2010) has its extra week in the first quarter.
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
END = {2009: "2009-04-24", 2010: "2010-04-30", 2011: "2011-04-29", 2012: "2012-04-27", 2013: "2013-04-26"}
SRC = {2010: ("0000897101-10-001328", "EX-13"), 2011: ("0000897101-11-001132", "EX-13"), 2012: ("0000897101-12-001054", "10-K"),
       2013: ("0000064670-13-000006", "10-K")}
n = bad = 0
for fy, (acc, pat) in SRC.items():
    L = open(glob.glob(os.path.join(SP, "tenk", acc, pat + "__*.rows.txt"))[0], encoding="utf-8").read().splitlines()
    i = next(k for k, l in enumerate(L) if re.match(rf"{fy} High \|", l))
    e, q = dt.date.fromisoformat(END[fy]), []
    for k in (3, 2, 1, 0):                                         # quarter k + 1 ends 13 * (3 - k) weeks before the year does
        a = dt.date.fromisoformat(END[fy - 1]) if k == 0 else e - dt.timedelta(weeks=13)
        q.insert(0, (a.isoformat(), e.isoformat()))
        e = a
    for lab, l in (("High", L[i]), ("Low", next(x for x in L[i:i + 3] if x.startswith(f"{fy} Low")))):
        vals = [float(x) for x in re.findall(r"\d+\.\d\d", l)]
        assert len(vals) == 4, l
        for (a, b), v in zip(q, vals):
            d = [raw[x] for x in raw if a < x <= b]
            ys = (max(x[2] for x in d), max(x[0] for x in d)) if lab == "High" else (min(x[2] for x in d), min(x[1] for x in d))
            y = min(ys, key=lambda x: abs(x / v - 1))
            n += 1
            if abs(y / v - 1) > 0.012:
                bad += 1
                print(f"FY{fy} quarter to {b} {lab}: report {v:.2f}, Yahoo {ys[0]:.2f} close, {ys[1]:.2f} intraday")
print(f"{n} printed quarterly highs and lows of fiscal 2010-2013, {bad} differ from Yahoo's by more than 1.2%")
