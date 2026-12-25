#!/usr/bin/env python3
"""Is Yahoo's EBAY series the priced share? Compare it with the high and low sale price of every quarter the 10-Ks of fiscal 1998 to 2012
print (retro/facts/EBAY.json, printed_prices), each table on its own filing's share basis (the splits effective after the filing undone).
The FY2011 and later 10-Ks print closing sale prices, so a price may match the quarter's extreme close instead. The quarter of the
distribution of PayPal is printed in two parts ("a" to July 17, 2015, "b" from July 20): the days before it are compared as traded.

    python3 retro/generators/ebay/price_check_ebay.py
"""
import json
import math
import os
import sys

RETRO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, RETRO)
import retro_tool  # noqa: E402
from build_acn import load_series  # noqa: E402
f = json.load(open(os.path.join(RETRO, "facts", "EBAY.json"), encoding="utf-8"))
raw = load_series("EBAY")
last = max(s["effective"] for s in f["splits"])
later = retro_tool.split_factor(retro_tool.chart("EBAY"), "2009-12-31")      # puts Yahoo's price on the basis after the sheet's last split
CUT = next(x["effective"] for x in f["distributions"])                       # from this day Yahoo's price is the price as traded
n = near = closes = 0
worst = 0.0
for sid, t in f["printed_prices"].items():
    k0 = later * math.prod(s["ratio"] for s in f["splits"] if s["effective"] > t["filed"])
    for q, (hi, lo) in t["quarters"].items():
        ds = [d for d in raw if d[:4] == q[:4] and (int(d[5:7]) - 1) // 3 + 1 == int(q[5]) and (q[6:] != "a" or d < CUT) and (q[6:] != "b" or d >= CUT)]
        assert len({d < CUT for d in ds}) == 1, q
        k = k0 if ds[0] < CUT else 1.0
        h, l = max(raw[d][0] for d in ds) * k, min(raw[d][1] for d in ds) * k
        hc, lc = max(raw[d][2] for d in ds) * k, min(raw[d][2] for d in ds) * k
        for nm, a, b, c in (("high", hi, h, hc), ("low", lo, l, lc)):
            n += 1
            if abs(a - b) >= 0.0051 * max(1, k0 / later) and abs(a - c) < 0.0051 * max(1, k0 / later):      # the extreme close, to the cent
                closes += 1
                continue
            e = abs(b / a - 1) * 100
            worst = max(worst, e)
            near += abs(a - b) < 0.0051 * max(1, k0 / later)
            if e > 1:
                print(f"{sid} {q} {nm}: printed {a}, Yahoo {b:.2f} ({e:.1f}%)")
print(f"{n} printed prices in {len(f['printed_prices'])} 10-Ks: {near} match the quarter's extreme to the cent, {closes} its extreme close, largest gap of the others {worst:.2f}%")
