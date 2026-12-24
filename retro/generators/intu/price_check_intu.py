#!/usr/bin/env python3
"""Is Yahoo's INTU series the priced share? Compare it with the prices Intuit's own 10-Ks print (retro/facts/INTU.json, printed_prices): the
high and low sale price of every fiscal quarter of 1996-2009, each on its own 10-K's share basis, and the closing prices the 10-Ks state.
The 10-Ks to fiscal 1999 print closing highs and lows, the later ones intraday: each is compared on its own measure.

    python3 retro/generators/intu/price_check_intu.py
"""
import json
import os
import sys

RETRO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RETRO)
from build_acn import load_series  # noqa: E402
f = json.load(open(os.path.join(RETRO, "facts", "INTU.json"), encoding="utf-8"))
raw = load_series("INTU")
FACTOR = {"before 1999-10-01": 6.0, "from 1999-10-01": 2.0, "from 2006-07-07": 1.0}     # Yahoo's price is on today's basis
worst = bad = n = 0
for sid, t in f["printed_prices"]["quarters"].items():
    k = FACTOR[t["basis"]]
    hi_c, lo_c = (2, 2) if sid in ("IN1", "IN2", "IN3") else (0, 1)
    for q, (hi, lo) in t["quarters"].items():
        qn, fy = int(q[1]), int(q[-4:])
        a, b = {1: (f"{fy - 1}-08-01", f"{fy - 1}-10-31"), 2: (f"{fy - 1}-11-01", f"{fy}-01-31"), 3: (f"{fy}-02-01", f"{fy}-04-30"),
                4: (f"{fy}-05-01", f"{fy}-07-31")}[qn]
        ds = [d for d in raw if a <= d <= b]
        h, l = max(raw[d][hi_c] for d in ds) * k, min(raw[d][lo_c] for d in ds) * k
        e = max(abs(h / hi - 1), abs(l / lo - 1)) * 100
        n += 1
        worst = max(worst, e)
        if e > 1:
            bad += 1
            print(f"{sid} {q}: printed {hi} / {lo}, Yahoo {h:.2f} / {l:.2f} ({e:.1f}%)")
print(f"{n} quarters: {n - bad} within 1% of the printed high and low, largest gap {worst:.1f}%")
for c in f["printed_prices"]["closes"]:
    y = raw[c["date"]][2]
    print(f"{c['date']}: printed close {c['close']}, Yahoo {y:.2f}")
    assert abs(y - c["close"]) < 0.006
