#!/usr/bin/env python3
"""Compare Yahoo's BIIB highs and lows with the quarterly high and low prices the registrant's 10-Ks print (1997-2017; the later ones print no table).

    python3 retro/generators/biib/price_check.py <dir>     # <dir>: the downloads of gen_biib.py's docstring

The registrant is the former IDEC Pharmaceuticals (Nasdaq: IDPH to 2003-11-12, BIIB after). Each table is on the share of its own 10-K: the
FY1998 one (fractions) is before the splits of 1999-12-21 (2-for-1) and 2001-01-18 (3-for-1), the FY1999 one before the second, so those are
divided by 6 and 3. Tables print sales prices during the session, so Yahoo's daily highs and lows are used.
"""
import glob
import os
import re
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from build_acn import load_series  # noqa: E402
SP = sys.argv[1]
raw = load_series("BIIB")
SRC = {"0000936392-99-000364": (1998, 1997, 6), "0000936392-00-000180": (1999, 1998, 3), "0000912057-01-506405": (2000, 1999, 1),
       "0000912057-02-012961": (2001, 2000, 1), "0001047469-03-011017": (2002, 2001, 1), "0000950135-04-001180": (2003, 2002, 1),
       "0000950135-05-001792": (2004, 2003, 1), "0000950135-06-001384": (2005, 2004, 1), "0000950135-07-000981": (2006, 2005, 1),
       "0000950135-08-001029": (2007, 2006, 1), "0000950135-09-000730": (2008, 2007, 1),
       "0000950123-10-010528": (2009, 2008, 1), "0000950123-11-009300": (2010, 2009, 1), "0001193125-12-039072": (2011, 2010, 1),
       "0000875045-13-000006": (2012, 2011, 1), "0000875045-14-000004": (2013, 2012, 1), "0000875045-15-000005": (2014, 2013, 1),
       "0000875045-16-000042": (2015, 2014, 1), "0000875045-17-000009": (2016, 2015, 1), "0000875045-18-000005": (2017, 2016, 1)}
QS = ("First", "Second", "Third", "Fourth")


def price(tok):
    m = re.fullmatch(r"(\d+)(?: (\d+)/(\d+))?(\.\d+)?", tok.strip())
    return float(m[1]) + (int(m[2]) / int(m[3]) if m[2] else 0) + float("0" + (m[4] or ""))


def table(acc):
    """[(year, quarter, high, low)] as printed"""
    ps = [p for p in glob.glob(os.path.join(SP, "tenk", acc, "10-K*")) if p.endswith(".rows.txt")]
    y, y0, _ = SRC[acc]
    if y >= 2001:
        rows = [l.split("|") for l in open(ps[0], encoding="utf-8", errors="replace") if re.match(r"(First|Second|Third|Fourth) Quarter \|.*\d\.\d\d", l)][:4]
        return [(yy, k, price(r[1 + 2 * c]), price(r[2 + 2 * c])) for k, r in enumerate(rows) for c, yy in enumerate((y, y0))]
    txt = [p for p in glob.glob(os.path.join(SP, "tenk", acc, "10-K*")) if not p.endswith(".rows.txt")][0]
    out = []
    for l in open(txt, encoding="utf-8", errors="replace"):
        m = re.match(r"\s*(First|Second|Third|Fourth) Quarter[. ]*(.*)$", l)
        v = re.findall(r"\d+(?:\.\d\d| \d+/\d+)?", m[2].replace("$", " ")) if m else []
        if len(v) == 2 and len(out) < 8:
            out.append((y if len(out) < 4 else y0, QS.index(m[1]), price(v[0]), price(v[1])))
    return out


bad = n = 0
for acc, (_, _, div) in SRC.items():
    t = table(acc)
    assert len(t) == 8, (acc, t)
    for y, k, hi, lo in t:
        ds = [d for d in raw if f"{y}-{3 * k + 1:02d}" <= d[:7] <= f"{y}-{3 * k + 3:02d}"]
        for lab, v, c in (("high", hi / div, max(raw[d][0] for d in ds)), ("low", lo / div, min(raw[d][1] for d in ds))):
            n += 1
            if abs(c / v - 1) > 0.012:
                bad += 1
                print(f"{acc} {y} Q{k + 1} {lab}: 10-K {v:.2f}, Yahoo {c:.2f} ({(c / v - 1) * 100:+.1f}%)")
print(f"{n} printed quarterly highs and lows of 1997-2017, {bad} differ from Yahoo's by more than 1.2%")
