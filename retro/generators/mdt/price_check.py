#!/usr/bin/env python3
"""Compare Yahoo's MDT closes with the quarterly high and low closes Medtronic's annual reports print (fiscal 1998-2009).

    python3 retro/generators/mdt/price_check.py <dir>     # <dir>: the downloads of gen_mdt.py's docstring

Each annual report says "Prices are closing quotations." A report published before the two-for-one split of 1999-09-27 prints prices on
the share of its day, so those are halved. Fiscal quarters end on the company's own dates (thirteen weeks back from the year end).
"""
import datetime as dt
import glob
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from build_acn import load_series  # noqa: E402
SP = sys.argv[1]
raw = load_series("MDT")
END = {1997: "1997-04-30", 1998: "1998-04-30", 1999: "1999-04-30", 2000: "2000-04-30", 2001: "2001-04-27", 2002: "2002-04-26",
       2003: "2003-04-25", 2004: "2004-04-30", 2005: "2005-04-29", 2006: "2006-04-28", 2007: "2007-04-27", 2008: "2008-04-25",
       2009: "2009-04-24"}
SRC = {"0000897101-99-000722": (1998, 1999, 2), "0000897101-00-000720": (2000, 2000, 1), "0000897101-01-500449": (2001, 2001, 1),
       "0000912057-02-027975": (2002, 2002, 1), "0001047469-03-024039": (2003, 2003, 1), "0001047469-04-022170": (2004, 2004, 1),
       "0000897101-05-001490": (2005, 2005, 1), "0000897101-06-001326": (2006, 2006, 1), "0000897101-07-001326": (2007, 2007, 1),
       "0000897101-08-001392": (2008, 2008, 1), "0000897101-09-001266": (2009, 2009, 1)}


def quarters(fy):
    """Fiscal quarter ends: calendar months to fiscal 2000 (July, October, January, April), then 13 weeks each (the extra week of a
    53-week year last)."""
    if fy <= 2000:
        e = [f"{fy - 1}-04-30", f"{fy - 1}-07-31", f"{fy - 1}-10-31", f"{fy}-01-31", f"{fy}-04-30"]
    else:
        s = dt.date.fromisoformat(END[fy - 1])
        e = [END[fy - 1]] + [(s + dt.timedelta(weeks=13 * k)).isoformat() for k in (1, 2, 3)] + [END[fy]]
    return list(zip(e[:-1], e[1:]))


bad = n = 0
for acc, (a, b, div) in SRC.items():
    p = [x for x in glob.glob(os.path.join(SP, "tenk", acc, "EX-13*")) if x.endswith(".rows.txt")] or \
        glob.glob(os.path.join(SP, "tenk", acc, "EX-13*"))
    t = open(p[0], encoding="utf-8", errors="replace").read()
    t = t[[m.start() for m in re.finditer(r"(?i)price range of medtronic stock", t) if re.search(r"High", t[m.end():m.end() + 900])][-1]:]
    for fy in range(a, b + 1):
        blk = t[t.index(str(fy)):]
        for k, lab in ((0, "High"), (1, "Low")):
            vals = [float(x) / div for x in re.findall(r"\d+\.\d\d", blk[blk.index(lab):])[:4]]
            for (s, e), v in zip(quarters(fy), vals):
                c = [raw[d][2] for d in raw if s < d <= e]
                y = max(c) if lab == "High" else min(c)
                n += 1
                if abs(y / v - 1) > 0.012:
                    bad += 1
                    print(f"FY{fy} quarter to {e} {lab}: report {v:.2f}, Yahoo {y:.2f} ({(y / v - 1) * 100:+.1f}%)")
print(f"{n} printed quarterly highs and lows of fiscal 1998-2009, {bad} differ from Yahoo's closes by more than 1.2%")
