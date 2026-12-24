#!/usr/bin/env python3
"""Is Yahoo's QCOM series the priced share? Compare it with the prices Qualcomm's own 10-Ks print (retro/facts/QCOM.json, printed_prices): the high
and low sale price of 56 fiscal quarters of 1997-2009, each on its own 10-K's share basis, and the closing price each of the twelve 10-Ks states.

    python3 retro/generators/qcom/price_check_qcom.py

The fiscal quarters end on the last Sunday of December, March, June and September. Quarters before the spin-off of September 1998 are compared
too: Yahoo books it as a cash distribution, so its closes stay as traded.
"""
import datetime as dt
import json
import os
import sys

RETRO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RETRO)
from build_acn import load_series  # noqa: E402
f = json.load(open(os.path.join(RETRO, "facts", "QCOM.json"), encoding="utf-8"))
raw = load_series("QCOM")
FACTOR = {"before 1999-05-11": 16.0, "from 1999-05-11": 8.0, "from 1999-12-31": 2.0, "from 2004-08-16": 1.0}     # Yahoo's price is on today's basis


def last_sunday(y, m):
    d = dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(1)
    return d - dt.timedelta((d.weekday() - 6) % 7)


worst = bad = n = 0
for sid, t in f["printed_prices"]["quarters"].items():
    k = FACTOR[t["basis"]]
    for q, (hi, lo) in t["quarters"].items():
        qn, fy = int(q[1]), int(q[-4:])
        ends = [last_sunday(fy - 1, 9), last_sunday(fy - 1, 12), last_sunday(fy, 3), last_sunday(fy, 6), last_sunday(fy, 9)]
        ends = [e + dt.timedelta(7) if e.month == 3 and fy in (2001, 2007) or e.month == 6 and fy in (2001, 2007) or e.month == 12 and e.day < 25 else e for e in ends]
        a, b = ends[qn - 1].isoformat(), ends[qn].isoformat()
        ds = [d for d in raw if a < d <= b]
        h, l = max(raw[d][0] for d in ds) * k, min(raw[d][1] for d in ds) * k
        e = max(abs(h / hi - 1), abs(l / lo - 1)) * 100
        n += 1
        worst = max(worst, e)
        if e > 1:
            bad += 1
            print(f"{sid} {q}: printed {hi} / {lo}, Yahoo {h:.2f} / {l:.2f} ({e:.1f}%)")
print(f"{n} quarters: {n - bad} within 1% of the printed high and low, largest gap {worst:.1f}%")
for c in f["printed_prices"]["closes"]:
    y = raw[c["date"]][2] * FACTOR[c["basis"]]
    print(f"{c['date']}: printed close {c['close']}, Yahoo {y:.2f}")
    assert abs(y - c["close"]) < 0.011
