#!/usr/bin/env python3
"""Yahoo's HPQ series, put back to the price as traded, against the quarterly price ranges Hewlett-Packard's own annual reports print, for
every fiscal quarter of FY1998-FY2009 (the ten years before the range and the range itself): lowest and highest closing prices, except
that the FY2009 10-K prints the range of stock prices (highs and lows) for FY2009 and FY2008. The FY2008 10-K prints the same FY2008
figures under the word 'closing'; they are the day's highs and lows, as the FY2009 10-K's heading says, so FY2008 is read there.

    python3 -I retro/generators/hpq/price_check.py --filings <dir>        # gen_hpq.py's downloads; exits non-zero on a miss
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
fx = retro_tool.split_factor(retro_tool.chart("HPQ"), "2009-12-31")       # Yahoo's factor after the range; the split of 2000 stays in
raw = {d: tuple(v * fx for v in x) for d, x in load_series("HPQ").items()}


def path(acc):
    return [x for x in sorted(glob.glob(os.path.join(SP, "tenk", acc, "10-K__*"))) if not x.endswith(".htm")]


def frac(s):
    """'36 1/8' -> 36.125"""
    a = s.split()
    return float(a[0]) + (float(a[1].split("/")[0]) / float(a[1].split("/")[1]) if len(a) > 1 else 0)


Q = {}                                          # (fiscal year, quarter) -> (low, high, source, closing prices?)
# the FY1998 annual report prints dollars before the two-for-one split of October 2000: halved here
ex = glob.glob(os.path.join(SP, "tenk", "0001047469-99-001318", "EX-13__5"))[0]
ln = [x for x in open(ex, encoding="latin-1").read().splitlines() if re.match(r"\s*Range of stock prices\s", x)][0]
NUM = r"(\d+(?: \d+/\d+)?)-(\d+(?: \d+/\d+)?)"
v = re.findall(NUM, ln)
assert len(v) == 4, ln
for i, (lo, hi) in enumerate(v):
    Q[1998, i + 1] = (frac(lo) / 2, frac(hi) / 2, "FY1998", True)
# the FY2000 10-K prints FY2000 and FY1999 on the basis after the split
t = open([x for x in path("0000912057-01-002796") if x.endswith("k.txt")][0], encoding="latin-1").read().splitlines()
rows = [re.findall(NUM, x) for i, x in enumerate(t) if re.match(r"\s*NYSE\.+", x) and "Range of closing stock prices" in t[i - 1]]
assert [len(r) for r in rows] == [4, 4]
for fy, r in zip((2000, 1999), rows):
    for i, (lo, hi) in enumerate(r):
        Q[fy, i + 1] = (frac(lo), frac(hi), "FY2000", True)
# from the FY2002 10-K on: a 'Low' and a 'High' row for the year and the year before
for acc, fy, years in (("0001047469-03-002015", 2002, 2), ("0001047469-05-000929", 2004, 2), ("0001047469-06-015253", 2006, 2),
                       ("0001047469-08-013240", 2007, 1), ("0001047469-09-010806", 2009, 2)):
    t = open([x for x in path(acc) if x.endswith(".rows.txt")][0], encoding="utf-8").read().splitlines()
    at = [i for i, x in enumerate(t) if re.match(r"Range of per share (closing )?stock prices", x)]
    assert len(at) == 2, (acc, at)
    if fy == 2007:                                                # the FY2008 10-K's second table: FY2007
        at = at[1:]
    for k in range(years):
        lo, hi = ([float(c) for c in t[at[k] + j].split("|")[1:]] for j in (1, 2))
        assert t[at[k] + 1].startswith("Low |") and t[at[k] + 2].startswith("High |") and len(lo) == len(hi) == 4
        for i in range(4):
            Q[fy - k, i + 1] = (lo[i], hi[i], f"FY{fy}", "closing" in t[at[k]])
bad, worst, stretch = 0, 0.0, {}
for (fy, q), (lo, hi, src, closing) in sorted(Q.items()):
    s = dt.date(fy - 1, 11, 1) if q == 1 else dt.date(fy, {2: 2, 3: 5, 4: 8}[q], 1)
    e = {1: dt.date(fy, 2, 1), 2: dt.date(fy, 5, 1), 3: dt.date(fy, 8, 1), 4: dt.date(fy, 11, 1)}[q]
    days = [d for d in raw if s.isoformat() <= d < e.isoformat()]
    L, H = min(raw[d][2 if closing else 1] for d in days), max(raw[d][2 if closing else 0] for d in days)
    off = max(abs(L / lo - 1), abs(H / hi - 1)) * 100
    worst = max(worst, off)
    stretch.setdefault("FY1998-FY2002" if fy < 2003 else "FY2003-FY2009", []).append(off)
    if off > 1:
        bad += 1
        print(f"FY{fy} Q{q} ({src} 10-K): report {lo:.2f} - {hi:.2f}, Yahoo {L:.2f} - {H:.2f} ({off:.2f}%)")
assert len(Q) == 48
print(f"{len(Q)} fiscal quarters FY1998-FY2009 (factor {fx:g}): {len(Q) - bad} within 1% on the low and the high, worst {worst:.2f}%; "
      + "; ".join(f"{k}: worst {max(v):.2f}%" for k, v in stretch.items()))
sys.exit(1 if any(o > 1 for o in stretch["FY2003-FY2009"]) else 0)
