#!/usr/bin/env python3
"""Generate retro/facts/APA.json (2008-2009) from Apache Corporation's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual reports of FY1998-FY2004: from a typed
snippet asserted in the filing, whitespace, '$' and dot leaders flattened); every rate, margin, change and rule-T value is computed,
never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 6769 <dir>
    python3 retro/tools/edgar.py fetch 6769 <dir> --from 1998-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 6769 <dir> --from 2007-01-01 --to 2010-01-05 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A

    python3 -I retro/generators/apa/gen_apa.py --filings <dir> [--out retro/facts/APA.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_apa.json
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "APA.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 6769
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("APA")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–-]$")


def row(p, label, n, after=None, nth=0):
    """The n figures of the row whose first cell matches `label` (a regular expression), the nth such row after the line matching
    `after`: cells that are not figures (percent changes, footnotes) are dropped, a dash is zero. Returns the figures and keeps the row."""
    lines = text(p)[2]
    i0 = 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    cells = [c.strip() for c in x.split("|")[1:]]
    v = [num(c) for c in cells if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


LAST_ROW = []


def total(p, n, after, nth=0):
    """The nth row without a label (its first cell is a figure) after the line matching `after`: a statement's total line."""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and NUM.match(x.split("|")[0].strip())]
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")) if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def S(p, snippet):
    """The snippet is in the plain-text filing p (flattened); returns its figures in order (labels, footnotes, percent changes out)."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    LAST_ROW.append(f)
    return [num(t) for t in f.split() if re.fullmatch(r"\(?[\d,]*\.?\d+\)?", t)]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT, acc
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0          # + 0.0: no "-0.0"
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── sources: the decade's annual reports (rule T and the history), the vintages ──────────────────────────────────────────────
NAME = "Apache Corporation"
F98 = src("AP1", "0000950129-99-001119", f"{NAME} FY1998 10-K", "rule T: 1997 against 1996 (income statement, production table)")
F99 = src("AP2", "0000950129-00-001479", f"{NAME} FY1999 10-K", "rule T: 1998 against 1997 (income statement, production table); the 1998 loss")
F00 = src("AP3", "0000950129-01-001592", f"{NAME} FY2000 10-K", "rule T: 1999 against 1998 (income statement, production table), 1997 against 1996 (Item 6)")
F01 = src("AP4", "0000950134-02-002442", f"{NAME} FY2001 10-K", "rule T: 2000 against 1999 (income statement, production), 1998 against 1997 (Item 6); 1999 diluted shares")
F02 = src("AP5", "0000950129-04-000264", f"{NAME} FY2002 10-K/A", "rule T: 2001 against 2000 (income statement, production), 1999 against 1998 (Item 6); 2000 EPS and shares")
F03 = src("AP6", "0000950129-04-001232", f"{NAME} FY2003 10-K", "rule T: 2002 against 2001 (income statement, production), 2000 against 1999 (Item 6); 1999 EPS, 2001 shares")
F04 = src("AP7", "0000950129-05-002495", f"{NAME} FY2004 10-K", "rule T: 2003 against 2002 (income statement, production), 2001 against 2000 (Item 6); 2002 shares")
F05 = src("AP8", "0000950129-06-002614", f"{NAME} FY2005 10-K", "rule T: 2004 against 2003 (income statement, production), 2002 against 2001 (Item 6); 2001 and 2003 EPS")
F06 = src("AP9", "0000950129-07-001091", f"{NAME} FY2006 10-K", "history vintage FY2006 (1999-2006); rule T: 2005-2006 (income statement, production), 2003-2006 (Item 6); "
          "the dividend; the listing; the 'why'")
F07 = src("AP10", "0000950129-08-001358", f"{NAME} FY2007 10-K", "history vintage FY2007 (1999-2007); the 2008 budget; the dividend; the 'why'")
F08 = src("AP11", "0000950129-09-000708", f"{NAME} FY2008 10-K", "history vintage FY2008 (1999-2008); the dividend; the 'why'")
R10 = "10-K__*.rows.txt"
D = {F98: path("0000950129-99-001119", "10-K__1"), F99: path("0000950129-00-001479", "10-K__1"), F00: path("0000950129-01-001592", "10-K__h84997e10-k.txt"),
     F01: path("0000950134-02-002442", "10-K__h95124e10-k.txt"), F02: path("0000950129-04-000264", "10-K_A__h11890e10vkza.txt"),
     F03: path("0000950129-04-001232", "10-K__h13064e10vk.txt"), F04: path("0000950129-05-002495", "10-K__h23217e10vk.txt"),
     F05: path("0000950129-06-002614", R10), F06: path("0000950129-07-001091", R10), F07: path("0000950129-08-001358", R10), F08: path("0000950129-09-000708", R10)}
LAST = {F98: 1998, F99: 1999, F00: 2000, F01: 2001, F02: 2002, F03: 2003, F04: 2004, F05: 2005, F06: 2006, F07: 2007, F08: 2008}
ORDER = list(LAST)
k3 = lambda v: [round(x / 1e3, 6) for x in v]             # thousands to millions
yrs = lambda last, n: [str(last - k) for k in range(n)]

# ── Item 6, five years each: total revenues ($M) ──
I6 = {F00: S(D[F00], "Total revenues........................ $2,283,904 $1,146,553 $ 760,470 $ 980,979 $ 836,968"),
      F01: S(D[F01], "Total revenues................... $2,777,126 $2,283,904 $1,146,553 $ 760,470 $ 980,979"),
      F02: S(D[F02], "Total revenues................... $2,559,873 $2,809,391 $2,301,978 $1,161,697 $ 772,791"),
      F03: S(D[F03], "Total revenues and other........ $ 4,190,299 $2,559,873 $2,809,391 $2,301,978 $1,161,697"),
      F04: S(D[F04], "Total revenues..................... $ 5,332,577 $ 4,190,299 $2,559,873 $2,809,391 $2,301,978"),
      **{s: row(D[s], "Total revenues", 5) for s in (F05, F06, F07, F08)}}
I6 = {s: dict(zip(yrs(LAST[s], 5), k3(v))) for s, v in I6.items()}

# ── the income statements, three years each: total revenues, income before income taxes, lease operating costs ($M) ──
PTL, LOEL = "INCOME BEFORE INCOME TAXES", r"Lease operating (costs|expenses)"
T = {F98: {"rev": S(D[F98], "Other revenues............................................ 840 (2,768) 1,400 ------------ ----------- ----------- 875,715 1,176,273 977,151")[3:],
           "pt": S(D[F98], "INCOME (LOSS) BEFORE INCOME TAXES........................... (187,563) 258,640 200,195")},
     F99: {"rev": S(D[F99], "Other revenues......................................... 2,454 840 (2,768) ----------- ----------- ----------- 1,300,505 875,715 1,176,273")[3:],
           "pt": S(D[F99], "INCOME (LOSS) BEFORE INCOME TAXES........................ 344,573 (187,563) 258,640")},
     F00: {"rev": S(D[F00], "Other revenues......................................... (7,717) 2,454 840 ----------- ----------- ----------- 2,283,904 1,146,553 760,470")[3:],
           "pt": S(D[F00], "INCOME (LOSS) BEFORE INCOME TAXES........................ 1,203,681 344,573 (187,563)"),
           "loe": S(D[F00], "Lease operating costs.................................. 255,251 190,576 182,138")},
     F01: {"rev": S(D[F01], "Other revenues (losses)........................ (13,568) (6,855) 2,607 ----------- ----------- ----------- 2,777,126 2,283,904 1,146,553")[3:],
           "pt": S(D[F01], "INCOME BEFORE INCOME TAXES....................... 1,199,254 1,203,681 344,573"),
           "loe": S(D[F01], "Lease operating costs.......................... 407,133 255,251 190,576")},
     F02: {"rev": S(D[F02], "Other.................................................. 125 (13,568) (6,855) ----------- ----------- ----------- 2,559,873 2,809,391 2,301,978")[3:],
           "pt": S(D[F02], "INCOME BEFORE INCOME TAXES............................... 898,970 1,199,254 1,203,681"),
           "loe": S(D[F02], "Lease operating costs.................................. 462,124 404,814 253,709")},
     F03: {"rev": I6[F03], "pt": S(D[F03], "INCOME BEFORE INCOME TAXES........................ 1,922,257 898,970 1,199,254"),
           "loe": S(D[F03], "Lease operating costs........................... 699,663 457,903 399,919")},
     F04: {"rev": I6[F04], "pt": S(D[F04], "INCOME BEFORE INCOME TAXES........................ 2,663,083 1,922,257 898,970"),
           "loe": S(D[F04], "Lease operating costs........................... 864,378 699,663 457,903")},
     **{s: {"rev": total(D[s], 3, r"^REVENUES AND OTHER:"), "pt": row(D[s], PTL, 3),
            "loe": row(D[s], LOEL, 3, after=r"^REVENUES AND OTHER:")} for s in (F05, F06, F07, F08)}}
# production, three years each: oil, NGLs (thousand barrels), gas (million cubic feet) and, to FY1999, the average production cost per Boe
OIL3 = {F98: [S(D[F98], x) for x in ("1998........................ 26,611 1,052 215,389 $2.88", "1997........................ 24,291 843 222,237 3.07",
                                     "1996........................ 19,465 713 205,305 3.43")],
        F99: [S(D[F99], x) for x in ("1999..................... 33,223 1,437 239,484 $2.56", "1998..................... 26,611 1,052 215,389 2.88",
                                     "1997..................... 24,291 843 222,237 3.07")],
        F00: [S(D[F00], x) for x in ("2000.................... 41,920 2,648 303,980 $2.68", "1999.................... 33,223 1,437 239,484 2.56",
                                     "1998.................... 26,611 1,052 215,389 2.87")],
        F02: [S(D[F02], x) for x in ("Total......................... 55,837 3,083 394,341 4.12", "Total......................... 53,764 3,267 411,455 3.69",
                                     "Total......................... 41,920 2,648 303,980 3.22")],
        F03: [S(D[F03], x) for x in ("Total............. 74,968 3,337 444,262 5.27", "Total............. 55,837 3,083 394,341 4.12", "Total............. 53,764 3,267 411,455 3.69")],
        F04: [S(D[F04], x) for x in ("Total............. 84,736 3,973 452,049 $5.73", "Total............. 74,968 3,337 444,262 $5.27",
                                     "Total............. 55,837 3,083 394,341 $4.12")]}
for s in (F98, F99, F00):
    OIL3[s] = [v[1:] for v in OIL3[s]]                # the year is the first figure of these rows
for s in (F05, F06, F07, F08):
    hits = [re.sub(r"\s+", " ", x).strip() for x in text(D[s])[2] if re.fullmatch(r"Total \| \d\d,\d{3} \| \d,\d{3} \| \d{3},\d{3} \|.*", re.sub(r"\s+", " ", x).strip())]
    assert len(hits) == 3, (s, hits)
    CHECK.setdefault(D[s], []).extend(hits)
    OIL3[s] = [[num(c.strip()) for c in x.split("|")[1:]] for x in hits]
for s, t in T.items():
    y3 = yrs(LAST[s], 3)
    for k in ("rev", "pt", "loe"):
        if k in t:
            t[k] = t[k] if isinstance(t[k], dict) else dict(zip(y3, k3(t[k])))
    if s == F01:                                     # the FY2001 10-K tabulates production by the day; its reserve table gives the year's Mboe
        t["boe"] = {"2001": round(S(D[s], "(42,684) (236) (411,455) (125,608)")[3] / -1e3, 6), "2000": round(S(D[s], "(39,489) -- (303,980) (95,231)")[2] / -1e3, 6),
                    "1999": round(S(D[s], "(27,820) (1,003) (239,484) (74,574)")[3] / -1e3, 6)}
    else:
        t["boe"] = dict(zip(y3, [round((v[0] + v[1] + v[2] / 6) / 1e3, 3) for v in OIL3[s]]))
    if s in (F98, F99):                              # operating costs include severance taxes: the printed production cost per Boe leaves them out
        t["cost"] = dict(zip(y3, [v[3] for v in OIL3[s]]))
    else:
        t["cost"] = {y: round(t["loe"][y] / t["boe"][y], 2) for y in y3}
assert all(abs(T[F01]["boe"][y] - T[F00]["boe"][y]) < 0.002 for y in ("1999", "2000"))
assert [T[F00]["cost"][y] for y in ("2000", "1999", "1998")] == [2.68, 2.56, 2.87], "the computed cost is the printed one"
assert (T[F06]["cost"]["2006"], T[F06]["cost"]["2005"], T[F07]["cost"]["2007"]) == (7.45, 6.27, 8.33), "and the results tables' figure"

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# that tabulates both years, as tabulated ──
RT = {k: {"unit": u, "lower_is_better": lo, "values": {}, "raw": {}} for k, u, lo in
      (("boe", 1, False), ("loe", 1, True), ("revenue", 1, False), ("eps", 1, False), ("margin", 10, False))}
UPTO06 = [s for s in ORDER if LAST[s] <= 2006]
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    s5 = [s for s in UPTO06 if s in I6 and a in I6[s] and b in I6[s]][-1]
    RT["revenue"]["raw"][b] = {"source": s5, "revenue_m": [I6[s5][a], I6[s5][b]]}
    RT["revenue"]["values"][b] = pct(I6[s5][a], I6[s5][b])
    sid = [s for s in UPTO06 if a in T[s]["pt"] and b in T[s]["pt"]][-1]
    t = T[sid]
    RT["boe"]["raw"][b] = {"source": sid, "mmboe": [t["boe"][a], t["boe"][b]]}
    RT["boe"]["values"][b] = pct(t["boe"][a], t["boe"][b])
    RT["margin"]["raw"][b] = {"source": sid, "pretax_m": [t["pt"][a], t["pt"][b]], "revenue_m": [t["rev"][a], t["rev"][b]]}
    RT["margin"]["values"][b] = round((t["pt"][b] / t["rev"][b] - t["pt"][a] / t["rev"][a]) * 10000 + 0.0, 1)
    v = [t["cost"][a], t["cost"][b]]
    RT["loe"]["raw"][b] = {"source": sid, "usd_per_boe": v, "basis": "printed, without severance taxes" if sid in (F98, F99) else "lease operating costs over production"}
    RT["loe"]["values"][b] = pct(*v)

# ── diluted EPS before the cumulative effect of accounting changes, on the shares after the 2-for-1 split, and diluted shares (millions) ──
BC, DN = "Before change in accounting principle", r"^DILUTED NET INCOME PER COMMON SHARE:"
EPS = {F02: dict(zip(yrs(2002, 3), S(D[F02], "DILUTED NET INCOME PER COMMON SHARE: Before change in accounting principle.................. $ 1.80 $ 2.37 $ 2.49"))),
       F03: dict(zip(yrs(2003, 5), S(D[F03], "Diluted....................... 3.43 1.80 2.37 2.46 .74"))),
       F05: {**dict(zip(yrs(2005, 5), row(D[F05], "Diluted", 5))), **dict(zip(yrs(2005, 3), row(D[F05], BC, 3, after=DN)))},
       F06: {**dict(zip(yrs(2006, 5), row(D[F06], "Diluted", 5))), **dict(zip(yrs(2006, 3), row(D[F06], BC, 3, after=DN)))},
       F07: dict(zip(yrs(2007, 5), row(D[F07], "Diluted", 5))), F08: dict(zip(yrs(2008, 5), row(D[F08], "Diluted", 5)))}
for s, y in ((F03, "2000"), (F06, "2003"), (F07, "2003"), (F07, "2004"), (F08, "2004")):       # these rows are net of the accounting changes of 2000, 2003, 2004
    EPS[s].pop(y)
assert (EPS[F02]["2000"], EPS[F05]["2003"], EPS[F06]["2004"]) == (2.49, 3.35, 5.04)
C3 = "Income attributable to common stock, including assumed conversions"
FAC = 1.05 * 2                                        # the 5% stock dividend of 2003 and the 2-for-1 split of 2004, both after the FY2001 10-K
SH = {F01: {"1999": round(S(D[F01], "assumed conversions....... $717,750 144,403 $4.97 $707,375 137,188 $5.16 $186,406 119,189 $1.56")[7] / 1e3 * FAC, 3)},
      F02: {"2000": S(D[F02], "conversions........ $548,663 304,612 $1.80 $717,750 303,246 $2.37 $707,375 288,094 $2.46")[7] / 1e3},
      F03: {"2001": S(D[F03], "assumed conversions...... $1,116,205 325,330 $3.43 $548,663 304,612 $1.80 $717,750 303,246 $2.37")[7] / 1e3},
      F04: dict(zip(("2003", "2002"), [x / 1e3 for x in S(D[F04], "assumed conversions.... $1,663,074 330,477 $5.03 $1,116,205 325,330 $3.43 $548,663 304,612 $1.80")[4::3]])),
      **{s: dict(zip(yrs(LAST[s], 3), [x / 1e3 for x in row(D[s], C3, 9)[1::3]])) for s in (F06, F07, F08)}}

# ── the years kept out and the one-off tests ──
assert T[F99]["pt"]["1998"] < 0
S(D[F98], "Additional............................................. 243,178 -- --")
S(D[F98], "INCOME (LOSS) ATTRIBUTABLE TO COMMON STOCK.................. $ (131,391) $ 154,896 $121,427")
loss98 = S(D[F02], "Diluted.......................... 1.80 2.37 2.46 .74 (.58)")[4]
X98 = {"1998": f"a loss: {usd(loss98)} a diluted share (FY2002 10-K/A) after a $243.2M full cost write-down before tax (FY1998 10-K), so it is excluded and, not being the "
               "latest year, takes the year before it (the ACN FY02 rule): the history and the P/E window start with FY1999 (1999-01-01)"}
ITEMS = {"2001": (65.000, T[F03]["pt"]["2001"]), "2002": (19.600, T[F04]["pt"]["2002"]), "2004": (71.216, T[F06]["pt"]["2004"]), "2006": (173.545, T[F06]["pt"]["2006"])}
S(D[F02], "International impairments.............................. 19,600 65,000 --")
assert row(D[F05], "China litigation provision", 3)[1] == 71216 and row(D[F06], "Gain on China divestiture", 3)[0] == 173545
assert all(i / p < 0.06 for i, p in ITEMS.values()), "the listed items of the kept years are small"

# ── history vintages: each year from the latest filing that reports it ───────────────────────────────────────────────────────
MARKS = ("the releases' 'adjusted earnings' leave out the foreign currency effect on deferred tax expense in each period shown as well, so they do not exclude only "
         "one-offs and GAAP stands (the PEP core-earnings rule)")
NORM = ("GAAP diluted EPS before the cumulative effect of accounting changes, on the shares after the 2-for-1 split of January 2004, each year from the latest "
        "filing that reports it so (1999's diluted share count, from the FY2001 10-K, is multiplied by 2.1 for the 5% stock dividend and the split); " + MARKS)


def hist(last, order):
    o = {"eps_normalized": {}, "eps_sources": {}, "revenue_usd_b": {}, "revenue_sources": {}, "diluted_shares_m": {}, "shares_sources": {}}
    for y in range(max(1999, last - 9), last + 1):
        k = str(y)
        for d, e, tab, m in (("eps_normalized", "eps_sources", EPS, 1), ("revenue_usd_b", "revenue_sources", I6, 1e3), ("diluted_shares_m", "shares_sources", SH, 1)):
            s = [s for s in order if k in tab.get(s, {})][-1]
            o[d][k], o[e][k] = round(tab[s][k] / m, 6), s
    return o


WHY = ("Apache Corporation, a Delaware corporation formed in 1954, is an independent energy company that explores for, develops and produces natural gas, "
       "crude oil and natural gas liquids.",
       "Our estimated proved reserves, revenues, profitability, operating cash flows and future rate of growth are highly dependent on the prices of crude oil, "
       "natural gas and NGLs, which are affected by numerous factors beyond our control.")


def why(sid):
    assert not re.search(r"cyclical|commodity business", text(D[sid])[0], re.I), sid
    return " ".join(f"'{quote(D[sid], s)}'" for s in WHY) + (f" (the FY{LAST[sid]} 10-K's own words; it does not call its business or its markets "
                                                             "cyclical, so DURABLE, the MU rule)")


def vint(sid, n, extra):
    p, t, last = D[sid], T[sid], LAST[sid]
    order = [s for s in ORDER if LAST[s] <= last]
    y, y0 = str(last), str(last - 1)
    fl = f"FY{last % 100:02d}"
    tx = row(p, "Provision for income taxes", 3)[0] / 1e3 if sid != F08 else sum(row(p, x, 3)[0] for x in ("Current income tax provision", r"Deferred income tax provision( \(benefit\))?")) / 1e3
    cf = row(p, "NET CASH PROVIDED BY OPERATING ACTIVITIES", 3)[0] / 1e3
    cx = -(row(p, "Additions to (oil and gas property|property and equipment)", 3)[0]
           + row(p, "Additions to (gas )?gathering, transmission and processing facilities", 3)[0]) / 1e3
    ca = row(p, "CASH AND CASH EQUIVALENTS AT END OF YEAR", 3)[0] / 1e3
    st = row(p, "Short-term investments", 2, after=r"^CASH AND CASH EQUIVALENTS AT END OF YEAR")[0] / 1e3 if sid == F08 else 0.0
    PRODS = ("Oil", "Natural gas", "Natural gas liquids")
    if sid == F08:                                # the FY2008 10-K gives the products by year in its price and volume analysis
        now, was = (row(p, f"{k} Revenues", 4) for k in (y, y0))
        g = {k: k3([now[i], was[i]]) for i, k in enumerate(PRODS)}
    else:
        g = {k: k3(row(p, k, 3, after=r"^Results of Operations|^ITEM 7\. \|"))[:2] for k in PRODS}
    pr = k3(row(p, "Oil and gas production revenues", 3))[:2]
    assert abs(sum(v[0] for v in g.values()) - pr[0]) < 0.01, (sid, g, pr)
    g["Other revenues"] = [t["rev"][y] - pr[0], t["rev"][y0] - pr[1]]
    v = {"company": NAME, "exchange": "NYSE", "business_line": "oil and gas exploration and production", "margin_signal_name": "Pre-tax margin change",
         **hist(last, order), "eps_excluded": {}, "eps_first_excluded": X98, "published": SOURCES[sid]["published"], "sources": [sid],
         "note_sources": [F98, n], "fy_label": fl, "pe_window_start": "1999-01-01", "prev_fy_margin": round(t["pt"][y] / t["rev"][y] * 100, 2),
         "prev_fy_margin_note": f"{fl} income before income taxes {mil(t['pt'][y])} / total revenues ${t['rev'][y]:,.0f}M (FY{last} 10-K)",
         "tax_rate": round(tx / t["pt"][y], 4), "tax_note": f"{fl} provision for income taxes {mil(tx)} / pre-tax {mil(t['pt'][y])} (FY{last} 10-K)",
         "prev_fy_sales_growth": pct1(t["rev"][y0], t["rev"][y]), "prev_fy_boe": round(t["boe"][y], 1), "prev_fy_boe_pct": pct1(t["boe"][y0], t["boe"][y]),
         "prev_fy_loe": t["cost"][y], "prev_fy_loe_pct": pct1(t["cost"][y0], t["cost"][y]), "franchise_source": f"FY{last} 10-K",
         "cash_b": round((ca + st) / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
         "fcf_note": f"operating cash flow ${cf:,.0f}M less additions to oil and gas property and to gathering, transmission and processing facilities ${cx:,.0f}M "
                     f"(FY{last} 10-K)",
         "groups": [[k, round(a / 1e3, 6), pct1(b, a)] for k, (a, b) in g.items()], "groups_basis": f"{fl} revenues by product (FY{last} 10-K)",
         "kind": "DURABLE", "why": why(sid)}
    v["sources"] += [s for s in reversed(order) if s != sid and s in {*v["eps_sources"].values(), *v["revenue_sources"].values(), *v["shares_sources"].values()}]
    assert v["prev_fy_sales_growth"] == pct1(I6[sid][y0], I6[sid][y])
    v["normalization"] = NORM + extra
    return v


KEPT = ("The kept years' listed items are small against their pre-tax income: impairments of $65M in 2001 and $20M in 2002, a $71M litigation provision in 2004, "
        "a $174M gain on the sale of the China business in 2006")
V = [vint(F06, "AP13", "; " + KEPT), vint(F07, "AP14", "; " + KEPT), vint(F08, "AP18", "; " + KEPT)]

R408 = path("0000950134-09-003265", "EX-99.1__*.rows.txt")
quote(R408, "Apache’s 2008 adjusted earnings,* which exclude the write-down and certain other items that impact the comparability of operating results, totaled $3.8 "
      "billion, or $11.22 per share.")
fx = row(R408, "Foreign currency fluctuation impact on deferred tax expense", 4)
cut = row(R408, "Additional depletion, net of tax", 2)
inc = row(R408, r"Income Attributable to Common Stock \(GAAP\)", 4)
assert fx[2] != 0 and fx[3] != 0 and cut[1] == 3647745
assert inc[2] < 0.5 * (inc[2] + cut[1]), "the AAPL FY2002 test"
EXCL08 = (f"the AAPL FY2002 test: $2.09 a diluted share after a full cost write-down of $5,334M before tax and ${cut[1] / 1e3:,.0f}M after tax, against $"
          f"{inc[2] / 1e3:,.0f}M of income; the Q4 2008 release's $11.22 of 'adjusted earnings' also leaves out the foreign currency effect on deferred taxes, listed "
          "for 2007 as well, so no figure excludes only the one-offs (the PEP core-earnings rule); excluded as the latest year, its own days leave the P/E window")
assert row(R408, "Additional", 4)[2] == 5333821
h8 = V[2]
assert h8["eps_normalized"].pop("2008") == 2.09
h8["eps_sources"].pop("2008")
h8["eps_excluded"] = {"2008": EXCL08}

h0 = V[0]["eps_normalized"]
for y in range(2000, 2007):               # EPS rule T on the history of the vintage public on 2008-01-04
    a, b = h0[str(y - 1)], h0[str(y)]
    RT["eps"]["raw"][str(y)] = {"source": V[0]["eps_sources"][str(y)], "eps": [a, b]}
    RT["eps"]["values"][str(y)] = pct(a, b)
for k, r in RT.items():
    v = sorted(r["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if r["lower_is_better"] else (v[0], v[-1])
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(worst + (worst - med)), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (February)", 4: "Q1 print (around the start of May)"}
DAYS = lambda y, q: (dt.date(y + (q == 4), q * 3 % 12 + 1, 1) - dt.date(y, q * 3 - 2, 1)).days  # noqa: E731
OPS = r"^REVENUES AND OTHER:"


def prt(sid, acc, q, fy, release, adj, fya=None):
    p = path(acc, "EX-99.1__*.rows.txt")
    quarter = f"Q{q} {fy}"
    n = 2 if q == 1 else 4
    src(sid, acc, f"Apache {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, production, lease operating expenses, pre-tax income, diluted EPS, cash and debt")
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    oil, gas, ngl = (row(p, "Total", n, after=x) for x in (r"^OIL VOLUME", r"^NATURAL GAS VOLUME", r"^NGL VOLUME"))
    rate = lambda i: round((oil[i] + ngl[i] + gas[i] / 6) / 1000, 3)          # thousand Boe a day, gas at 6,000 cubic feet a barrel
    rev = k3(total(p, n, r"^Oil and gas production revenues"))
    loe = k3(row(p, LOEL, n, after=OPS))
    pt = k3(row(p, r"INCOME( \(LOSS\))? BEFORE INCOME TAXES", n, after=OPS))
    e = row(p, "Diluted", n, after=r"^NET INCOME( \(LOSS\))? PER COMMON SHARE")
    sh = [x / 1e3 for x in row(p, "Diluted Shares Outstanding", n)]
    cash = row(p, "Cash and Cash Equivalents", 2)[0] / 1e3
    if fy == 2009:
        sti = row(p, "Short-term Investments", 2)[0] / 1e3
    elif quarter == "Q4 2008":
        quote(p, "Includes $792 million of six-month Treasury Bills maturing April 2, 2009.")
        sti = 792.0
    else:
        sti = 0.0
    debt = row(p, "Long-Term Debt", 2)[0] / 1e3
    rows_ = LAST_ROW[k0:]
    days, days0 = DAYS(fy, q), DAYS(fy - 1, q)
    b, b0 = round(rate(0) * days / 1000, 4), round(rate(1) * days0 / 1000, 4)
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    u, u0 = loe[0] / b, loe[1] / b0
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "boe_d": rate(0), "boe_d_prior": rate(1), "days": days,
                 "days_prior": days0, "boe_mm": b, "boe_prior_mm": b0, "loe_m": loe[0], "loe_prior_m": loe[1]}, "rows": rows_,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "boe_pct": pct1(rate(1), rate(0)), "loe_boe": round(u, 2),
         "loe_pct": pct1(u0, u), "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2),
         "margin_bp": round((m - m0) * 100 + 0.0, 1), "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0],
         "shares_label": "diluted shares", "cash_b": round((cash + sti) / 1000, 3), "debt_note": f"long-term debt ${debt / 1e3:.3f}B",
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier",
         "boe_note": f"production {rate(0):.1f} thousand Boe a day vs {rate(1):.1f}", "loe_note": f"lease operating expenses ${loe[0]:,.0f}M, ${u:.2f} a Boe vs ${u0:.2f}",
         "eps_note": f"GAAP diluted EPS {usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q]}
    if adj:
        a = row(p, "Diluted", n if quarter != "Q3 2007" else 2, after=r"^Adjusted Earnings Per Share \(Non-GAAP\)")
        assert row(p, "Foreign currency fluctuation impact on deferred tax expense", len(a))[0] != 0
        d["adj_note"] = f"the company's 'adjusted earnings' of {usd(a[0])} a diluted share vs {usd(a[1])}, which leave out foreign currency effects on deferred taxes in both quarters"
    if fya:
        assert q == 4
        y_ = lambda v, k: v[2 + k]
        dy, dy0 = (dt.date(fy + 1, 1, 1) - dt.date(fy, 1, 1)).days, (dt.date(fy, 1, 1) - dt.date(fy - 1, 1, 1)).days
        B, B0 = rate(2) * dy / 1000, rate(3) * dy0 / 1000
        fr, fp = rev[2:], pt[2:]
        k1 = len(LAST_ROW)
        tx = row(p, "Provision for income taxes", 4)[2] / 1e3 if fy == 2007 else sum(row(p, x, 4)[2] for x in ("Current income tax provision", "Deferred income tax provision")) / 1e3
        cf = row(p, "Net cash provided by operating activities", 4)[2] / 1e3
        cx = total(p, 4, r"^International exploration and development")[2] / 1e3
        d["rows"] = rows_ + LAST_ROW[k1:]
        c, c0 = loe[2] / B, loe[3] / B0
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": e[2], "revenue_usd_b": round(fr[0] / 1000, 6), "diluted_shares_m": sh[2],
             "margin": round(fp[0] / fr[0] * 100, 2), "margin_note": f"FY{fy % 100:02d} income before income taxes {mil(fp[0])} / revenues ${fr[0]:,.0f}M ({quarter} release)",
             "tax_rate": round(tx / fp[0], 4), "tax_note": f"FY{fy % 100:02d} income taxes {mil(tx)} / pre-tax {mil(fp[0])} ({quarter} release)",
             "sales_growth": pct1(fr[1], fr[0]), "boe": round(B, 1), "boe_pct": pct1(B0, B), "loe": round(c, 2), "loe_pct": pct1(c0, c), "cash_b": d["cash_b"],
             "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"operating cash flow ${cf:,.0f}M less exploration and development costs incurred ${cx:,.0f}M, acquisitions apart "
             f"({quarter} release)", "note": fya["note"]}
        if fya.get("eps_excluded"):
            a["eps_excluded"] = fya["eps_excluded"]
        d["fy_actual"] = a
    PR.append(d)


prt("AP12", "0000950134-07-015900", 2, 2007, "Jul 26", False)
prt("AP13", "0000950129-07-005040", 3, 2007, "Oct 25", True)
prt("AP14", "0000950129-08-000584", 4, 2007, "Feb 7", True, {"note": "GAAP diluted EPS $8.39"})
prt("AP15", "0000950129-08-002581", 1, 2008, "May 1", True)
prt("AP16", "0000950134-08-013770", 2, 2008, "Jul 31", True)
prt("AP17", "0000950129-08-005364", 3, 2008, "Oct 30", True)
prt("AP18", "0000950134-09-003265", 4, 2008, "Feb 19", True, {"eps_excluded": EXCL08, "note": "distorted by its write-down, excluded"})
prt("AP19", "0000950129-09-001409", 1, 2009, "Apr 30", True)
prt("AP20", "0000950123-09-027374", 2, 2009, "Jul 30", True)
prt("AP21", "0000950123-09-054545", 3, 2009, "Oct 29", True)
P_ = {p["quarter"]: p for p in PR}
for q_, e_ in (("Q4 2007", 8.39), ("Q4 2008", 2.09)):
    assert P_[q_]["fy_actual"]["eps"] == e_
for q_, words in (("Q2 2007", "Production totaled 572,000 barrels of oil equivalent (boe) per day"), ("Q3 2008", "to 510,672 barrels of oil equivalent (boe) per day"),
                  ("Q1 2009", "Apache produced 548,279 barrels of oil equivalent (boe) per day in the first quarter"), ("Q3 2009", "The company produced 607,118 boe per day in the third quarter.")):
    acc = SOURCES[P_[q_]["source"]]["url"].split("/")[-1][:-4]
    quote(path(acc, "EX-99.1__*.rows.txt"), words)
    said = float(re.search(r"[\d,]{7}", words)[0].replace(",", ""))
    assert abs(P_[q_]["raw"]["boe_d"] * 1000 - said) < (500 if said % 1000 == 0 else 2), (q_, said)

# ── the outlooks in numbers (display only) ──
VOL = "a volume, no input of method r2 (the XOM production rule)"
CAPX = "a capital budget, no input of method r2"


def outlook(sid, p, doc, fy, s, unused):
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "display": quote(p, s), "unused": unused})


E = "EX-99.1__*.rows.txt"
outlook("AP12", path("0000950134-07-015900", E), "Q2 2007 release", 2007, "With our strong first-half performance, we are well on our way to achieving growth at the top of our "
        "expected range of 9-12 percent in 2007.", VOL)
outlook("AP13", path("0000950129-07-005040", E), "Q3 2007 release", 2007, "We remain on track to achieve the top end of our targeted range of 9-12 percent production growth in 2007", VOL)
outlook(F07, D[F07], "FY2007 10-K", 2008, "In 2008, we are planning another active year of drilling and have set a preliminary exploration and development budget of approximately $4.6 "
        "billion, or nine percent more than 2007.", CAPX)
outlook("AP18", R408, "Q4 2008 release", 2009, "we are projecting production growth of 6 to 14 percent in 2009, depending on capital availability.", VOL)
outlook("AP19", path("0000950129-09-001409", E), "Q1 2009 release", 2009, "Although we are maintaining our production growth target of 6-14 percent, we expect to come in at the lower "
        "end of the range", VOL)
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))

# ── dividends and repurchases, dated records ──
src("AP22", "0000950129-07-005513", "Apache Q3 2007 10-Q", "dividend rate")
src("AP23", "0000950129-08-002932", "Apache Q1 2008 10-Q", "the special dividend of March 2008")
Q307, Q108 = path("0000950129-07-005513", "10-Q__*.rows.txt"), path("0000950129-08-002932", "10-Q__*.rows.txt")
UP = quote(D[F06], "increased its quarterly cash dividend 50 percent, to 15 cents per share from 10 cents per share, effective with the November 2006 dividend payment.")
quote(Q307, UP)
BB = quote(D[F07], "authorized the purchase of up to 15 million shares of the Company’s common stock")
quote(D[F08], "authorized the purchase of up to 15 million shares of the Company’s common stock")
SPEC = quote(D[F07], "declared a special cash dividend of 10 cents per common share payable on March 18, 2008, to stockholders of record on February 26, 2008.")
RG = quote(D[F07], "The regular dividend on the common shares is payable on May 22, 2008, to stockholders of record on April 22, 2008, at the rate of 15 cents per share.")
PD = quote(Q108, "including a special cash dividend of 10 cents per common share paid on March 18, 2008.")
D8 = quote(D[F08], "The Company paid common stock dividends of $.70, $.60 and $.45 per share in 2008, 2007 and 2006, respectively. The 2008 dividends include a special cash dividend of "
           "10 cents per common share")
rec = lambda sid, note, cap: {"published": SOURCES[sid]["published"], "source": sid, "quarterly": 0.15, "note": note, "capital": cap}  # noqa: E731
BUY = f"a repurchase program announced in April 2006 ('{BB}', "
DIV = [rec(F06, f"$0.15 a quarter: the Company '{UP}'", "dividend $0.15 a quarter; a repurchase program of up to 15 million shares announced in April 2006"),
       rec("AP22", f"$0.15 a quarter: the company '{UP}'", "dividend $0.15 a quarter; a repurchase program of up to 15 million shares announced in April 2006"),
       rec(F07, f"$0.15 a quarter: '{RG}' A special dividend is not in the rate: '{SPEC}'", f"dividend $0.15 a quarter and a special $0.10 in March 2008; {BUY}FY2007 10-K)"),
       rec("AP23", f"$0.15 a quarter; the special dividend is not in the rate: '{PD}'", f"dividend $0.15 a quarter, after a special $0.10 in March 2008; {BUY}FY2007 10-K)"),
       rec(F08, f"$0.15 a quarter: '{D8}'", f"dividend $0.15 a quarter; {BUY}FY2008 10-K)")]
quote(D[F06], "15 million shares")

# ── the listing and the price series against the 10-Ks' own price tables ──
QN = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def frac(t):
    a, _, b = t.partition(" ")
    return float(a) + (lambda x: float(x[0]) / float(x[1]))(b.split("/")) if b else float(a)


def gap(year, tab, factor):
    """the largest gap between Yahoo's quarterly highs and lows and the printed ones (as printed over `factor`), in percent"""
    worst = 0
    for (a, b), (hi, lo) in zip(QN.values(), tab):
        ds = [d for d in TDAYS if d[:4] == str(year) and a <= int(d[5:7]) <= b]
        worst = max(worst, abs(max(PX[d][0] for d in ds) * factor / hi - 1), abs(min(PX[d][1] for d in ds) * factor / lo - 1))
    return round(worst * 100, 2)


def tab(s, col):
    """the four quarters' highs and lows of the year in block `col` (0 the latest year, 1 the year before)"""
    out = []
    for q_ in QN:
        ln = next(flat(x) for x in text(D[s])[2] if re.match(rf"\s*{q_} Quarter\W.*\d\.\d\d", x))
        c = [x for x in ln.split() if re.fullmatch(r"\d*\.\d+", x) and float(x) > 5]
        out.append((float(c[2 * col]), float(c[2 * col + 1])))
    return out


F99T = [("28 9/16", "17 5/8"), ("39 7/8", "25 1/16"), ("49 15/16", "37"), ("44", "30")]
for q_, (a, b) in zip(QN, F99T):
    assert flat(f"{q_} Quarter {a} {b} .07") in re.sub(r"(Quarter)\.+", r"\1", text(D[F99])[1]), (q_, a, b)
CHK = {"FY1999 10-K, 1999 (before the 10% and 5% stock dividends and the split)": gap(1999, [(frac(a), frac(b)) for a, b in F99T], 2.31),
       "FY2001 10-K, 2000 (before the 5% stock dividend and the split)": gap(2000, tab(F01, 1), 2.1), "FY2001 10-K, 2001": gap(2001, tab(F01, 0), 2.1),
       "FY2003 10-K, 2002 (after the split)": gap(2002, tab(F03, 1), 1), "FY2003 10-K, 2003": gap(2003, tab(F03, 0), 1),
       "FY2005 10-K, 2004": gap(2004, tab(F05, 1), 1), "FY2005 10-K, 2005": gap(2005, tab(F05, 0), 1), "FY2007 10-K, 2006": gap(2006, tab(F07, 1), 1),
       "FY2008 10-K, 2007": gap(2007, tab(F08, 1), 1), "FY2008 10-K, 2008": gap(2008, tab(F08, 0), 1)}
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", CHK)
quote(D[F06], "was traded on the New York and Chicago Stock exchanges, and the NASDAQ National Market under the symbol APA.")
LIST = [{"published": SOURCES[F06]["published"], "effective": "2006-12-31", "exchange": "NYSE", "symbol": "APA", "source": F06,
         "note": "on the New York and Chicago stock exchanges and the NASDAQ National Market (FY2006 10-K)"}]

OUT = {"_doc": "Dated facts for the APA retrospectives (retro/README.md, 'APA'). Generated by retro/generators/apa/gen_apa.py from the "
               "company's filings; do not edit by hand.",
       "ticker": "APA", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V,
       "prints": PR, "guides": GUIDES, "dividends": DIV, "listings": LIST, "events": [], "splits": [], "distributions": [], "company_names": [],
       "price_check_pct": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_apa.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for k, r in RT.items():
    print(k, list(r["values"].values()), r["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "boe", p["boe_pct"], "loe", p["loe_boe"], p["loe_pct"], "m", p["pretax_margin"], p["margin_bp"],
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_boe"], v["prev_fy_boe_pct"], v["prev_fy_loe"], v["prev_fy_loe_pct"], v["cash_b"])
