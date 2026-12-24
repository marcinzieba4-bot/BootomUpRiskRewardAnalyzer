#!/usr/bin/env python3
"""Yahoo's CSCO series against the prices Cisco's own annual reports print, for every fiscal quarter of the ten years before the range and
the range itself: the quarterly high and low (closing prices in the reports to FY2002, sales prices after), read from each report.

    python3 -I retro/generators/csco/price_check.py --filings <dir>        # gen_csco.py's downloads; exits non-zero on a miss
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
END = {1997: "1997-07-26", 1998: "1998-07-25", 1999: "1999-07-31", 2000: "2000-07-29", 2001: "2001-07-28", 2002: "2002-07-27", 2003: "2003-07-26",
       2004: "2004-07-31", 2005: "2005-07-30", 2006: "2006-07-29", 2007: "2007-07-28", 2008: "2008-07-26", 2009: "2009-07-25",
       2010: "2010-07-31", 2011: "2011-07-30", 2012: "2012-07-28", 2013: "2013-07-27", 2014: "2014-07-26", 2015: "2015-07-25", 2016: "2016-07-30", 2017: "2017-07-29"}
# report -> (its fiscal year, which columns pair with which year, closing prices?, the file); the FY2000 report's basis is after the 2000 split
REP = {"0001095811-00-003692": (2000, 3, True, "10-K__f65797e10-k.txt"), "0000891618-02-004345": (2002, 2, True, "EX-13__*.rows.txt"),
       "0001193125-04-158427": (2004, 2, False, "EX-13.1__*.rows.txt"), "0001193125-06-192133": (2006, 2, False, "EX-13.1__*.rows.txt"),
       "0001193125-08-195608": (2008, 2, False, "EX-13.1__*.rows.txt"), "0001193125-09-190326": (2009, 1, False, "EX-13.1__*.rows.txt"),
       "0001193125-11-247394": (2011, 2, False, "10-K__*.rows.txt"), "0000858877-13-000049": (2013, 2, False, "10-K__*.rows.txt"),   # (2010-2013)
       "0000858877-15-000070": (2015, 2, False, "10-K__*.rows.txt"), "0000858877-17-000016": (2017, 2, False, "10-K__*.rows.txt")}   # (2014-2017)
worst, n, bad = 0.0, 0, 0
for acc, (fy, ny, closing, pat) in REP.items():
    p = [x for x in glob.glob(os.path.join(SP, "*", acc, pat)) if not x.endswith(".htm")][0]
    lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
    got = {}
    for q, name in enumerate(("First", "Second", "Third", "Fourth")):
        for ln in lines:
            if re.match(rf"\s*{name} quarter\b", ln):
                v = [float(x) for x in re.findall(r"\d+\.\d\d", ln)]
                if len(v) >= 2 * ny and len(v) in (4, 6):
                    got[q] = v
                    break
    assert len(got) == 4, (acc, got)
    for i in range(ny):
        y = fy - i
        s0, e0 = dt.date.fromisoformat(END[y - 1]) + dt.timedelta(1), dt.date.fromisoformat(END[y])
        cuts = [s0 + dt.timedelta(91 * k) for k in range(4)] + [e0 + dt.timedelta(1)]
        if (e0 - s0).days > 366:                    # a 53-week year (FY1999, FY2004, FY2010, FY2016): the extra week's quarter
            cuts = [s0] + [s0 + dt.timedelta(91 * k + (7 if (y, k) in ((1999, 3), (2004, 3), (2010, 3), (2016, 3)) else 0)) for k in (1, 2, 3)] + cuts[-1:]
        for q in range(4):
            hi, lo = got[q][2 * i], got[q][2 * i + 1]
            days = [d for d in raw if cuts[q].isoformat() <= d < cuts[q + 1].isoformat()]
            H = max(raw[d][2 if closing else 0] for d in days)
            L = min(raw[d][2 if closing else 1] for d in days)
            off = max(abs(H / hi - 1), abs(L / lo - 1)) * 100
            n += 1
            worst = max(worst, off)
            if off > 1:
                bad += 1
                print(f"FY{y} Q{q + 1}: report {hi} / {lo}, Yahoo {H:.2f} / {L:.2f} ({off:.2f}%)")
print(f"{n} fiscal quarters FY1998-FY2017: {n - bad} within 1% on the high and the low, worst {worst:.2f}%")
sys.exit(1 if bad else 0)
