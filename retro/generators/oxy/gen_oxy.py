#!/usr/bin/env python3
"""Generate retro/facts/OXY.json (2008-2009) from Occidental Petroleum Corporation's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual reports of FY1997-FY2004 and the plain-text
releases of 2001-2005: from a typed snippet asserted in the filing, whitespace, '$' and dot leaders flattened); every rate, margin, change
and rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the
verbatim checklist (retro/tools/verbatim.py). Only filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 797468 <dir>
    python3 retro/tools/edgar.py fetch 797468 <dir> --from 1997-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 797468 <dir> --from 2007-01-01 --to 2010-01-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 797468 <dir> --acc 0000797468-98-000005 0000797468-99-000002 0000797468-00-000001 \\
        0000797468-01-500002 0000797468-02-000002 0000797468-03-000019 0000797468-04-000003 0000797468-05-000013 0000797468-05-000020 \\
        0000797468-06-000007 0001104659-06-048194

    python3 -I retro/generators/oxy/gen_oxy.py --filings <dir> [--out retro/facts/OXY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_oxy.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "OXY.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 797468
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("OXY")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
FX = retro_tool.split_factor(chart, CUT)                      # Yahoo's factors after the range: its series times this is the price as traded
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


def S(p, snippet):
    """The snippet is in the plain-text filing p (flattened); returns its figures in order (labels, footnotes, percent changes out)."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    LAST_ROW.append(f)
    f = re.sub(r"\([a-z]\)", " ", f)                        # footnote letters, some of them attached to a figure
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

# ── sources: the annual reports (rule T and the history), the Q4 releases with the company's core figures, the vintages ─────────
NAME = "Occidental Petroleum Corporation"
CORE = "earnings per share before special items / core earnings per share, the year"
F97 = src("OX1", "0000950148-98-000611", f"{NAME} FY1997 10-K405", "rule T: production 1997 against 1996")
F98 = src("OX2", "0000944209-99-000281", f"{NAME} FY1998 10-K405", "rule T: 1997 against 1996 (chemical sales, pre-tax margin), production 1998 against 1997")
F99 = src("OX3", "0000950148-00-000407", f"{NAME} FY1999 10-K405", "rule T: 1998 against 1997 (chemical sales, pre-tax margin), production 1999 against 1998")
F00 = src("OX4", "0000797468-01-500004", f"{NAME} FY2000 10-K", "rule T: 1997 against 1996 (net sales), 1999 against 1998 (chemical sales, pre-tax margin)")
F01 = src("OX5", "0000797468-02-000010", f"{NAME} FY2001 10-K", "rule T: 1998 against 1997 (net sales), 2000 against 1999; diluted shares 1999; the 1997 and 1998 exclusions")
F02 = src("OX6", "0000797468-03-000111", f"{NAME} FY2002 10-K", "rule T: 1999 against 1998 (net sales), 2001 against 2000; diluted shares 2000; core earnings of 1998 and 1999 in dollars")
F03 = src("OX7", "0000797468-04-000033", f"{NAME} FY2003 10-K", "rule T: 2000 against 1999 (net sales), 2002 against 2001; net sales 1999; diluted shares 2001")
F04 = src("OX8", "0000797468-05-000041", f"{NAME} FY2004 10-K", "rule T: 2001 against 2000 (net sales), 2003 against 2002; net sales 2000; diluted shares 2002")
F05 = src("OX9", "0000797468-06-000031", f"{NAME} FY2005 10-K", "rule T: 2002 against 2001 (net sales), 2004 against 2003; net sales 2001; diluted shares 2003")
F06 = src("OX10", "0000797468-07-000027", f"{NAME} FY2006 10-K", "history vintage FY2006 (2002-2006); rule T: 2003-2006; the dividend; the 'why'")
F07 = src("OX11", "0000797468-08-000026", f"{NAME} FY2007 10-K", "history vintage FY2007 (2003-2007); the dividend; the 'why'")
F08 = src("OX12", "0000797468-09-000015", f"{NAME} FY2008 10-K", "history vintage FY2008 (2004-2008); the dividend; the 'why'")
R00 = src("OX13", "0000797468-01-500002", "Occidental Q4 2000 results (8-K)", CORE + " 1999")
R01 = src("OX14", "0000797468-02-000002", "Occidental Q4 2001 results (8-K)", CORE + " 2000")
R02 = src("OX15", "0000797468-03-000019", "Occidental Q4 2002 results (8-K)", CORE + " 2001")
R03 = src("OX16", "0000797468-04-000003", "Occidental Q4 2003 results (8-K exhibit 99.1)", CORE + " 2002")
R04 = src("OX17", "0000797468-05-000013", "Occidental Q4 2004 results (8-K exhibit 99.1)", CORE + " 2003")
R05 = src("OX18", "0000797468-06-000007", "Occidental Q4 2005 results (8-K exhibit 99.1)", CORE + " 2004")
SPL = src("OX19", "0001104659-06-048194", "Occidental 8-K: dividend increase and 2-for-1 stock split (exhibit 99.1)", "the split of August 2006")
R06 = src("OX20", "0000797468-07-000004", "Occidental Q4 2006 results (8-K exhibit 99.1)", CORE + " 2005 and 2006")
D = {F97: path("0000950148-98-000611", "10-K405__1"), F98: path("0000944209-99-000281", "10-K405__1"), F99: path("0000950148-00-000407", "10-K405__1"),
     F00: path("0000797468-01-500004", "10-K__form-10k2000.txt"), F01: path("0000797468-02-000010", "10-K__form10k-20020313.txt"),
     F02: path("0000797468-03-000111", "10-K__form10k-20021231.txt"), F03: path("0000797468-04-000033", "10-K__form10k-20031231.txt"),
     F04: path("0000797468-05-000041", "10-K__form10k-20041231.txt"), F05: path("0000797468-06-000031", "10-K__*.rows.txt"),
     F06: path("0000797468-07-000027", "10-K__*.rows.txt"), F07: path("0000797468-08-000026", "10-K__*.rows.txt"), F08: path("0000797468-09-000015", "10-K__*.rows.txt"),
     R00: path("0000797468-01-500002", "8-K__oxy-4q008k.txt"), R01: path("0000797468-02-000002", "8-K__form8k-20000131.txt"),
     R02: path("0000797468-03-000019", "8-K__form8k-20030129.txt"), R03: path("0000797468-04-000003", "EX-99__ex991-20040122.txt"),
     R04: path("0000797468-05-000013", "EX-99__ex991-20050124.txt"), R05: path("0000797468-06-000007", "EX-99__ex991-20060207.rows.txt"),
     R06: path("0000797468-07-000004", "EX-99__ex991-20070125.rows.txt"), SPL: path("0001104659-06-048194", "EX-99.1__*.rows.txt")}
yrs = lambda last, n: [str(last - k) for k in range(n)]   # the newest year first, as the filings print them
Z = lambda last, v: dict(zip(yrs(last, len(v)), v))

# ── five-year net sales; three-year chemical net sales, pre-tax income and net sales of the same table; production; diluted shares ──
REV = {F00: Z(2000, S(D[F00], "Net sales 13,574 7,820 6,805 8,325 8,278")), F01: Z(2001, S(D[F01], "Net sales 13,985 13,574 7,820 6,805 8,325")),
       F02: Z(2002, S(D[F02], "Net sales 7,338 8,102 8,504 5,594 5,015")), F03: Z(2003, S(D[F03], "Net sales 9,326 7,338 8,102 8,504 5,594")),
       F04: Z(2004, S(D[F04], "Net sales 11,368 9,240 7,247 8,012 8,399")), F05: Z(2005, row(D[F05], "Net sales", 5)),
       F06: Z(2006, row(D[F06], "Net sales", 5)), F07: Z(2007, row(D[F07], "Net sales", 5)), F08: Z(2008, row(D[F08], "Net sales", 5))}


def seg(p, *snips):
    """the chemical column of each year's segment table: 'Net sales <oil and gas> <chemical> [<corporate>] <total>' (their sum is checked)"""
    out = []
    for s in snips:
        v = S(p, s)
        assert sum(v[:-1]) == v[-1], s
        out.append(v[1])
    return out


CHEM = {F98: Z(1998, seg(D[F98], "Net sales...................... $ 3,621 (a) $ 2,975 (b) $ -- $ 6,596", "Net sales...................... $ 3,667 (a) $ 4,349 (l) $ -- $ 8,016",
                         "Net sales...................... $ 3,680 (a) $ 4,307 (p) $ -- $ 7,987")),
        F99: Z(1999, seg(D[F99], "Net sales $ 4,572(a) $ 3,038(b) $ -- $ 7,610", "Net sales $ 3,621(a) $ 2,975(l) $ -- $ 6,596", "Net sales $ 3,667(a) $ 4,349(p) $ -- $ 8,016")),
        F00: Z(2000, seg(D[F00], "Net sales (a) $ 9,779 (b) $ 3,795 (c) $ -- $ 13,574", "Net sales (a) $ 4,599 (b) $ 3,221 (p) $ -- $ 7,820", "Net sales (a) $ 3,650 (b) $ 3,155 (q) $ -- $ 6,805")),
        F01: Z(2001, seg(D[F01], "Net sales(a) $ 10,893 (b) $ 3,092 (c) $ -- $ 13,985", "Net sales(a) $ 9,779 (b) $ 3,795 (c) $ -- $ 13,574", "Net sales(a) $ 4,599 (b) $ 3,221 (c) $ -- $ 7,820")),
        F02: Z(2002, seg(D[F02], "Net sales $ 4,634 (a) $ 2,704 (b) $ -- $ 7,338", "Net sales $ 5,134 (a) $ 2,968 (b) $ -- $ 8,102", "Net sales $ 4,875 (a) $ 3,629 (b) $ -- $ 8,504")),
        F03: Z(2003, seg(D[F03], "Net sales $ 6,003 (a) $ 3,178 (b) $ 145 (i) $ 9,326", "Net sales $ 4,634 (a) $ 2,704 (b) $ -- $ 7,338", "Net sales $ 5,134 (a) $ 2,968 (b) $ -- $ 8,102")),
        F04: Z(2004, seg(D[F04], "Net sales $ 7,582 (a) $ 3,675 (b) $ 111 (i) $ 11,368", "Net sales $ 6,003 (a) $ 3,092 (b) $ 145 (i) $ 9,240", "Net sales $ 4,634 (a) $ 2,613 (b) $ -- $ 7,247")),
        F05: Z(2005, row(D[F05], "Chemical", 3)), F06: Z(2006, row(D[F06], "Chemical", 3)), F07: Z(2007, row(D[F07], "Chemical", 3)), F08: Z(2008, row(D[F08], "Chemical", 3))}
S3 = {F98: Z(1998, S(D[F98], "Net sales and operating revenues..................... $6,596 $8,016 $7,987")),
      F99: Z(1999, S(D[F99], "Net sales and operating revenues $ 7,610 $ 6,596 $ 8,016"))}      # net sales of the income statement; later: the five-year table's
CB = "INCOME FROM CONTINUING OPERATIONS BEFORE TAXES"
PT = {F98: Z(1998, S(D[F98], CB + "......... 688 528 856")), F99: Z(1999, S(D[F99], CB + " 1,199 688 528")), F00: Z(2000, S(D[F00], CB + " 3,011 1,199 688")),
      F01: Z(2001, S(D[F01], CB + " 1,749 3,011 1,199")), F02: Z(2002, S(D[F02], "INCOME BEFORE TAXES AND OTHER ITEMS 1,923 2,382 3,109")),
      F03: Z(2003, S(D[F03], "INCOME BEFORE TAXES AND OTHER ITEMS 2,893 1,923 2,382")), F04: Z(2004, S(D[F04], "INCOME BEFORE TAXES AND OTHER ITEMS 4,155 2,903 1,952"))}
for s, y in ((F05, 2005), (F06, 2006), (F07, 2007), (F08, 2008)):
    PT[s] = Z(y, row(D[s], "INCOME BEFORE (INCOME )?TAXES AND OTHER ITEMS", 3))


def boe(p, liq, gas, y, *frags):
    """a year and the one before it from the 10-K405's own sentence: liquids and natural gas at 6,000 cubic feet a barrel"""
    for f in frags:
        quote(p, f)
    return {k: {"liquids": a, "gas_mmcf": b, "mboed": round(a + b / 6, 3)} for k, a, b in ((str(y), liq[0], gas[0]), (str(y - 1), liq[1], gas[1]))}


BOE = {F97: boe(D[F97], (277, 286), (706, 716), 1997, "Net daily worldwide oil production averaged 277,000 barrels per day compared to 286,000 barrels per day in 1996, and net "
                "worldwide natural gas production averaged 706 MMcf per day compared to 716 MMcf per day in 1996."),
       F98: boe(D[F98], (321, 277), (703, 706), 1998, "Net daily worldwide oil production in 1998 averaged 321,000 barrels per day, compared with 277,000 barrels per day in 1997, and net "
                "worldwide natural gas production averaged 703 MMcf per day, compared with 706 MMcf per day in 1997."),
       F99: boe(D[F99], (306.4, 321), (714, 703), 1999, "Net daily worldwide oil (and liquids) production in 1999 averaged 306,400 barrels per day, compared with 321,000 barrels per day in 1998, "
                "and net worldwide natural gas production averaged 714 million cubic feet (\"MMcf\") per day, compared with 703 MMcf per day in 1998.")}
for s, y, said in ((F97, "1997", "394,100 net barrels per day in 1997"), (F98, "1998", "438,200 net barrels per day in 1998"), (F99, "1999", "425,400 net barrels per day in 1999")):
    quote(D[s], said)                                      # the company's own total, within 0.6 thousand barrels a day of the sum
    assert abs(BOE[s][y]["mboed"] - float(said.split()[0].replace(",", "")) / 1000) < 0.6, y
PROD = {**{s: {y: x["mboed"] for y, x in v.items()} for s, v in BOE.items()},
        F01: Z(2001, S(D[F01], "BARRELS OF OIL EQUIVALENT (MBOE) 476 461 425")), F02: Z(2002, S(D[F02], "TOTAL WORLDWIDE PRODUCTION 515 476 461")),
        F03: Z(2003, S(D[F03], "TOTAL WORLDWIDE PRODUCTION 547 515 476")), F04: Z(2004, S(D[F04], "TOTAL WORLDWIDE PRODUCTION 566 547 515")),
        F05: Z(2005, row(D[F05], r"\(MBOE\)", 3)), F06: Z(2006, row(D[F06], r"Total Worldwide Production \(MBOE\) \(d\)", 3)),
        F07: Z(2007, row(D[F07], r"\(MBOE\) \(b\)", 3)), F08: Z(2008, row(D[F08], r"Total Worldwide Production \(MBOE\) \(b\)", 3))}
SH = {F01: Z(2001, S(D[F01], "Dilutive shares 374.2 369.2 355.5")), F02: Z(2002, S(D[F02], "Dilutive Shares 379.5 374.3 369.2")),
      F03: Z(2003, S(D[F03], "Dilutive Shares 388.6 379.5 374.3")), F04: Z(2004, S(D[F04], "Dilutive Shares 401.1 388.6 379.5"))}
for s, y in ((F05, 2005), (F06, 2006), (F07, 2007), (F08, 2008)):
    SH[s] = Z(y, row(D[s], "Dilutive Shares", 3))

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# that tabulates both years, as tabulated ──
UP = [F97, F98, F99, F00, F01, F02, F03, F04, F05, F06]
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("prod", 1), ("chem", 1), ("revenue", 1), ("eps", 1), ("margin", 10))}
last_with = lambda T, a, b: [s for s in UP if s in T and a in T[s] and b in T[s]][-1]
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    s = last_with(REV, a, b)
    RT["revenue"]["raw"][b] = {"source": s, "revenue_m": [REV[s][a], REV[s][b]]}
    s = last_with(CHEM, a, b)
    RT["chem"]["raw"][b] = {"source": s, "chem_m": [CHEM[s][a], CHEM[s][b]]}
    s = last_with(PROD, a, b)
    RT["prod"]["raw"][b] = {"source": s, "mboed": [PROD[s][a], PROD[s][b]]}
    if s in BOE:
        RT["prod"]["raw"][b]["parts"] = [[BOE[s][k]["liquids"], BOE[s][k]["gas_mmcf"]] for k in (a, b)]
    s = last_with(PT, a, b)
    r = S3[s] if s in S3 else REV[s]
    RT["margin"]["raw"][b] = {"source": s, "pretax_m": [PT[s][a], PT[s][b]], "revenue_m": [r[a], r[b]]}
for k, f in (("revenue", "revenue_m"), ("chem", "chem_m"), ("prod", "mboed")):
    RT[k]["values"] = {y: pct(*r[f]) for y, r in RT[k]["raw"].items()}
for y, r in RT["margin"]["raw"].items():
    (p0, p1), (s0, s1) = r["pretax_m"], r["revenue_m"]
    RT["margin"]["values"][y] = round((p1 / s1 - p0 / s0) * 10000 + 0.0, 1)

# ── EPS: the company's per-share figure without special items / core results, each from the latest filing that prints it ──
E99 = S(D[R00], "BASIC EARNINGS PER SHARE $ 1.24 $ 0.69")[1]
E00 = S(D[R01], "BASIC EARNINGS PER SHARE $ 4.26 $ 3.60")[1]
E01 = S(D[R02], "NET INCOME $ 3.10 $ 3.35")[1]
E02 = S(D[R03], "TOTAL CORE EARNINGS $ 1,635 $ 4.26 $ 999 $ 2.66")[3]
E03 = S(D[R04], "TOTAL CORE EARNINGS $ 2,489 $ 6.29 $ 1,641 $ 4.27")[3]
E04 = row(D[R05], "TOTAL CORE EARNINGS", 4, nth=1)[3]
_v = row(D[R06], "TOTAL CORE EARNINGS", 4, nth=1)
E06, E05 = _v[1], _v[3]
for core, sh, e in ((999, 376.19, E02), (1641, 383.943, E03), (2499, 395.58, E04)):       # to 2004 the divisor is the basic share count
    assert abs(core / sh - e) < 0.01, e
EPS = {"1999": (E99, R00), "2000": (E00, R01), "2001": (E01, R02), "2002": (E02, R03), "2003": (E03, R04), "2004": (E04, R05), "2005": (E05, R06), "2006": (E06, R06)}

# ── the years kept out: 1997 and 1998 (the one-off test and its mirror; their earnings before special items are published in dollars only) ──
c5 = S(D[F01], "Income from continuing operations 1,186 1,569 568 325 217")
b5 = S(D[F01], "Earnings before special items(b) 1,328 1,326 253 104 691")
core02 = S(D[F02], "Core earnings(b) 999 1,246 1,349 37 9")
assert c5[4] < 0.5 * b5[4] and c5[3] > 2 * b5[3]
X97 = {"1998": f"the mirror of the AAPL FY2002 test (one-off benefits larger than the income without them): ${c5[3]:,.0f}M from continuing operations against ${b5[3]:,.0f}M before special items (FY2001 "
               f"10-K; ${core02[4]:,.0f}M of core earnings in the FY2002 10-K), in dollars only; excluded, and not being the latest year it takes the years before it (the ACN "
               "FY02 rule): the history and the P/E window start with FY1999 (1999-01-01)",
       "1997": f"the AAPL FY2002 test: ${c5[4]:,.0f}M from continuing operations against ${b5[4]:,.0f}M before special items (FY2001 10-K), in dollars only; it falls before FY1998 in any case"}

# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────
NORM = ("the company's earnings per share excluding significant items ('earnings before special items', then 'core earnings' or 'core results'), each year from the latest "
        "filing that prints it per share (the ACN, XOM and COP rule): 1999-2004 on basic shares, the only per-share figure published, from 2005 on diluted shares")


def hist(last, order, eps):
    o = {"eps_normalized": {}, "eps_sources": {}, "revenue_usd_b": {}, "revenue_sources": {}, "diluted_shares_m": {}, "shares_sources": {}}
    for y in range(max(1999, last - 9), last + 1):
        k = str(y)
        o["eps_normalized"][k], o["eps_sources"][k] = eps[k]
        s = [s for s in order if k in REV[s]][-1]
        o["revenue_usd_b"][k], o["revenue_sources"][k] = round(REV[s][k] / 1e3, 6), s
        s = [s for s in order if s in SH and k in SH[s]][-1]
        o["diluted_shares_m"][k], o["shares_sources"][k] = SH[s][k], s
    return o


def why(sid, *sentences):
    label = {F06: "FY2006", F07: "FY2007", F08: "FY2008"}[sid]
    assert not re.search(r"cyclical|commodit(y|ies) business", text(D[sid])[0], re.I), sid
    return " ".join(f"'{quote(D[sid], s)}'" for s in sentences) + (f" (the {label} 10-K's own words; it does not call its business or its markets "
                                                                   "cyclical, so DURABLE, the MU rule)")


def vint(sid, last, order, eps, whys, extra, first_ex):
    p = D[sid]
    y, y0 = str(last), str(last - 1)
    fl = f"FY{last % 100:02d}"
    r, t = REV[sid], PT[sid]
    tx = row(p, r"Provision for domestic and foreign income( and other)? taxes", 3)[0]
    cf = row(p, "Net cash provided by operating activities", 3, after=r"^CASH FLOW FROM OPERATING ACTIVITIES")[0]
    cx = -row(p, r"Capital expenditures", 3, after=r"^CASH FLOW FROM OPERATING ACTIVITIES")[0]
    ca = row(p, "Cash and cash equivalents", 2)[0]
    g = {k: row(p, k, 3)[:2] for k in ("Oil and Gas", "Chemical")}
    if sid == F08:                                         # the third segment of the FY2008 10-K, after the intersegment eliminations
        m = row(p, "Midstream, Marketing and Other", 3)[:2]
        g["Midstream and marketing, net of eliminations"] = [r[k] - g["Oil and Gas"][i] - g["Chemical"][i] for i, k in enumerate((y, y0))]
        assert 0 < g["Midstream and marketing, net of eliminations"][0] < m[0]
    else:
        g["Other"] = [r[k] - g["Oil and Gas"][i] - g["Chemical"][i] for i, k in enumerate((y, y0))]
    pr, ch = PROD[sid], CHEM[sid]
    return {"company": NAME, "exchange": "NYSE", "business_line": "oil and gas exploration and production; chemicals" + ("; midstream and marketing" if sid == F08 else ""),
            "margin_signal_name": "Pre-tax margin change", **hist(last, order, eps), "eps_excluded": {}, "eps_first_excluded": first_ex,
            "published": SOURCES[sid]["published"], "sources": [sid] + sorted({s for s in [eps[k][1] for k in eps if int(k) > last - 10]}, key=lambda s: -int(s[2:])),
            "note_sources": sorted({s for s in order if s != sid} | ({F01, F02} if first_ex else set()), key=lambda s: -int(s[2:])),
            "fy_label": fl, "pe_window_start": "1999-01-01" if first_ex else None, "prev_fy_margin": round(t[y] / r[y] * 100, 2),
            "prev_fy_margin_note": f"{fl} income before taxes and other items {mil(t[y])} / net sales ${r[y]:,.0f}M (FY{last} 10-K)",
            "tax_rate": round(tx / t[y], 4), "tax_note": f"{fl} income taxes ${tx:,.0f}M / pre-tax {mil(t[y])} (FY{last} 10-K)",
            "prev_fy_sales_growth": pct1(r[y0], r[y]), "prev_fy_prod": pr[y], "prev_fy_prod_pct": pct1(pr[y0], pr[y]), "prev_fy_chem": ch[y],
            "prev_fy_chem_pct": pct1(ch[y0], ch[y]), "franchise_source": f"FY{last} 10-K", "last_eps_basis": "core results per diluted share",
            "cash_b": round(ca / 1e3, 3), "fcf_b": round((cf - cx) / 1e3, 3), "fcf_label": fl,
            "fcf_note": f"operating cash flow ${cf:,.0f}M less capital expenditures ${cx:,.0f}M (FY{last} 10-K)",
            "groups": [[lab, round(v[0] / 1e3, 6), pct1(v[1], v[0])] for lab, v in g.items()], "groups_basis": f"{fl} net sales by segment (FY{last} 10-K)",
            "kind": "DURABLE", "why": why(sid, *whys), "normalization": NORM + extra}


# ── the quarterly prints: the earnings releases (8-K exhibits 99.1 to 99.3), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}


def exhibit(acc, k):
    h = [x for x in glob.glob(os.path.join(SP, "eightk", acc, "EX-99*.rows.txt")) if re.search(rf"ex99{k}-|ex99d{k}\.", x)]
    assert len(h) == 1, (acc, k, h)
    return h[0]


def prt(sid, acc, q, fy, release, cash, fya=None):
    p, sc, p3 = (exhibit(acc, k) for k in (1, 2, 3))
    quarter = f"Q{q} {fy}"
    n = 2 if q == 1 else 4
    src(sid, acc, f"Occidental {quarter} results (8-K exhibits 99.1 to 99.3)", f"{quarter}: net sales, chemical net sales, production, pre-tax income, core results per share, cash and debt")
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    rev, chem = row(p, "Net sales", n), row(p, "Chemical", n)
    prod = row(p, r"Total Worldwide Production.*MBOE.*|MBOE \(a\)", n)
    pt = row(p3, "Pre-tax income", 3 if q == 1 else 5)                 # the quarter, the quarter before, the year-ago quarter, the year, the year before
    sh = row(p, "DILUTED", n, after=r"^AVERAGE (BASIC )?COMMON SHARES OUTSTANDING")
    debt = row(p3, "Total Debt", 2)[0]
    if (q, fy) == (2, 2007):                                          # this release prints core results in dollars only
        gaap = row(p, "DILUTED", n)
        e, e0 = gaap[0], gaap[1]
        eps_note = f"diluted EPS {usd(e)} vs {usd(e0)}, on net income (the release gives core results in dollars only)"
    else:
        gaap = row(p, r"(Income from continuing )?operations|Income from continuing operations", n, after=r"^DILUTED EARNINGS PER COMMON SHARE")
        core = row(p, "TOTAL CORE RESULTS", 4)
        e, e0 = core[1], core[3]
        eps_note = f"core results per diluted share {usd(e)} vs {usd(e0)} (GAAP from continuing operations {usd(gaap[0])} vs {usd(gaap[1])})"
    quote(sc, cash[1])
    m, m0 = pt[0] / rev[0] * 100, pt[2] / rev[1] * 100
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": release, "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[2], "prod_mboed": prod[0], "prod_prior_mboed": prod[1],
                 "chem_m": chem[0], "chem_prior_m": chem[1]}, "rows": None,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "prod_pct": pct1(prod[1], prod[0]), "chem_pct": pct1(chem[1], chem[0]),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_pct": pct1(e0, e), "diluted_shares_m": sh[0], "cash_b": cash[0], "debt_note": f"total debt ${debt / 1e3:.3f}B",
         "rev_note": f"net sales ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier", "prod_note": f"production {prod[0]:,.0f} thousand BOE a day vs {prod[1]:,.0f}",
         "chem_note": f"chemical net sales ${chem[0]:,.0f}M vs ${chem[1]:,.0f}M", "eps_note": eps_note, "next_print": NEXT[q]}
    if fya:
        assert q == 4
        tot = row(p3, "Total", 5, after=r"^Pre-tax income")            # reported income taxes, the same table
        cy = row(p, "TOTAL CORE RESULTS", 4, nth=1)
        cx = row(p, "CAPITAL EXPENDITURES", 4)
        cf = row(p3, "Cash Flow from Operations", 2)
        fl = f"FY{fy % 100:02d}"
        a = {"fy": fy, "fy_label": fl, "eps": cy[1], "restates": {str(fy - 1): cy[3]}, "eps_basis": "core results per diluted share", "revenue_usd_b": round(rev[2] / 1000, 6),
             "diluted_shares_m": sh[2], "margin": round(pt[3] / rev[2] * 100, 2), "margin_note": f"{fl} pre-tax income {mil(pt[3])} / net sales ${rev[2]:,.0f}M ({quarter} release)",
             "tax_rate": round(tot[3] / pt[3], 4), "tax_note": f"{fl} income taxes ${tot[3]:,.0f}M / pre-tax {mil(pt[3])} ({quarter} release)",
             "sales_growth": pct1(rev[3], rev[2]), "prod": prod[2], "prod_pct": pct1(prod[3], prod[2]), "chem": chem[2], "chem_pct": pct1(chem[3], chem[2]),
             "cash_b": cash[0], "fcf_b": round((cf[0] - cx[2]) / 1000, 3),
             "fcf_note": f"operating cash flow ${cf[0]:,.0f}M, as rounded there, less capital expenditures ${cx[2]:,.0f}M ({quarter} release)", "note": fya}
        d["fy_actual"] = a
    d["rows"] = LAST_ROW[k0:]
    PR.append(d)


prt("OX21", "0000797468-07-000106", 2, 2007, "Jul 24", (1.5, "to $1.5 billion at June 30."))
prt("OX22", "0000797468-07-000134", 3, 2007, "Oct 24", (1.5, "to $1.5 billion at September 30."))
prt("OX23", "0001104659-08-005330", 4, 2007, "Jan 29", (2.0, "to $2.0 billion at December 31."),
    "core results of $5.25 a diluted share (GAAP $6.05 from continuing operations), and 2006 restated to $4.78 for the operations discontinued in 2007")
prt("OX24", "0000797468-08-000047", 1, 2008, "Apr 24", (1.5, "to $1.5 billion at March 31."))
prt("OX25", "0001104659-08-047375", 2, 2008, "Jul 24", (1.5, "to $1.5 billion at June 30."))
prt("OX26", "0000797468-08-000111", 3, 2008, "Oct 28", (1.45, "to $1.45 billion at September 30."))
prt("OX27", "0000797468-09-000002", 4, 2008, "Jan 29", (1.8, "to $1.8 billion at December 31."), "core results of $8.95 a diluted share (GAAP $8.33 from continuing operations)")
prt("OX28", "0000797468-09-000029", 1, 2009, "Apr 23", (1.1, "to $1.1 billion at March 31."))
prt("OX29", "0000797468-09-000092", 2, 2009, "Jul 23", (1.8, "The cash balance at June 30 was $1.8 billion."))
prt("OX30", "0001104659-09-059897", 3, 2009, "Oct 22", (1.6, "million to $1.6 billion at September 30."))
P_ = {p["quarter"]: p for p in PR}
A7, A8 = P_["Q4 2007"]["fy_actual"], P_["Q4 2008"]["fy_actual"]
for w, a in (("GAAP $6.05", "Q4 2007"), ("GAAP $8.33", "Q4 2008")):                        # the two notes' GAAP figures, read from the releases
    acc = {"Q4 2007": "0001104659-08-005330", "Q4 2008": "0000797468-09-000002"}[a]
    assert w == "GAAP " + usd(row(exhibit(acc, 1), "Income from continuing operations", 4, after=r"^DILUTED EARNINGS PER COMMON SHARE")[2]) and w in P_[a]["fy_actual"]["note"]
assert (A7["eps"], A7["restates"]["2006"], A8["eps"], A8["restates"]["2007"]) == (5.25, 4.78, 8.95, 5.25)

VV = "Volatile global commodity pricing strongly affects Occidental’s results of operations."
CS = "Occidental’s financial results typically correlate closely to the volatile prices it obtains for its commodities."
E7 = {**EPS, "2006": (A7["restates"]["2006"], "OX23"), "2007": (A7["eps"], "OX23")}
E8 = {**E7, "2007": (A8["restates"]["2007"], "OX27"), "2008": (A8["eps"], "OX27")}
V = [vint(F06, 2006, [F01, F02, F03, F04, F05, F06], EPS, [VV, CS], "; the two years before FY1999 are excluded", X97),
     vint(F07, 2007, [F01, F02, F03, F04, F05, F06, F07], E7, [VV, CS], "; the two years before FY1999 are excluded; 2006 on the 2007 basis (Horn Mountain and Pakistan discontinued)", X97),
     vint(F08, 2008, [F01, F02, F03, F04, F05, F06, F07, F08], E8, ["Occidental’s financial results typically correlate closely to the prices it obtains for its products."], "", {})]

h0 = V[0]["eps_normalized"]
SPLIT_AT = "2006-08-16"
post = lambda y: h0[y] / (2 if SOURCES[V[0]["eps_sources"][y]]["published"] < SPLIT_AT else 1)
for y in range(2000, 2007):                                  # EPS rule T on the history of the vintage public on 2008-01-04, after the split
    a, b = post(str(y - 1)), post(str(y))
    RT["eps"]["raw"][str(y)] = {"source": V[0]["eps_sources"][str(y)], "eps": [a, b]}
    RT["eps"]["values"][str(y)] = pct(a, b)
for k, r in RT.items():
    v = sorted(r["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(v[0] + (v[0] - med)), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── the outlooks in the releases' filed remarks (8-K exhibit 99.2): production and chemical segment earnings, display only ──
U_P = "a volume outlook, no input of method r2 (the XOM production rule)"
U_C = "one segment's earnings, no input of method r2 (the MSFT segment rule)"


def outlook(sid, acc, items):
    q = next(p["quarter"] for p in PR if p["source"] == sid)
    for kind, fy, qq, s in items:
        GUIDES.append({"fy": fy, "q": qq, "kind": kind, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} remarks", "display": quote(exhibit(acc, 2), s),
                       "unused": U_P if kind == "production" else U_C})


EX = "We expect oil and gas production to be in the range of "
CH = "We expect chemical segment earnings "
outlook("OX22", "0000797468-07-000134", [("production", 2007, 4, EX + "600,000 to 615,000 BOE per day during the fourth quarter."),
                                         ("chemical", 2007, 4, CH + "to be in the range of $100 to $140 million, compared to the $212 million in the third quarter.")])
outlook("OX23", "0001104659-08-005330", [("production", 2008, None, "We expect the production rate for the 2008 full year to increase to approximately 620,000 to 630,000 BOE per day, at "
                                          "about $80 oil, from 2007."), ("production", 2008, 1, EX + "600,000 to 615,000 BOE per day during the first quarter, at last quarter’s $90 oil price."),
                                         ("chemical", 2008, 1, CH + "to be in the range of $100 to $125 million, compared to $94 million in the fourth quarter.")])
outlook("OX24", "0000797468-08-000047", [("production", 2008, 2, EX + "610,000 to 620,000 BOE per day during the second quarter, at $100 oil prices."),
                                         ("chemical", 2008, 2, "However, we reasonably expect chemical segment earnings to be in the range of $120 to $140 million, compared to $179 million in the first quarter.")])
outlook("OX25", "0001104659-08-047375", [("production", 2008, None, "Production is expected to be 610,000 BOE per day in the second half of 2008 and total growth in 2008 will be 6%."),
                                         ("production", 2008, 3, EX + "590,000 to 600,000 BOE per day during the third quarter, at approximately $125 WTI price."),
                                         ("chemical", 2008, 3, CH + "for the third quarter to be similar to the second quarter results with a range of $135 to $150"),
                                         ("production", 2009, None, "Production is expected to be 650,000 BOE per day in 2009 and 705,000 BOE per day in 2010.")])
outlook("OX26", "0000797468-08-000111", [("production", 2008, 4, EX + "610,000 to 625,000 BOE per day during the fourth quarter, at approximately current oil prices."),
                                         ("chemical", 2008, 4, CH + "for the fourth quarter to be about $150 million.")])
outlook("OX27", "0000797468-09-000002", [("production", 2009, None, "The effect of this program on our production should be fairly modest this year, around 10,000 BOE per day, resulting in a "
                                          "probable production range of 620,000 to 660,000 BOE per day and with about 630,000 to 650,000 BOE per day in the first quarter."),
                                         ("chemical", 2009, 1, CH + "for the first quarter to be $100 million.")])
outlook("OX28", "0000797468-09-000029", [("production", 2009, 2, "We expect oil and gas production sales volumes to be in the range of 640,000 to 660,000 BOE per day during the second quarter, at "
                                          "about current oil prices."), ("chemical", 2009, 2, CH + "for the second quarter to be $100 million.")])
outlook("OX29", "0000797468-09-000092", [("production", 2009, 3, "We expect oil and gas sales volumes to be similar to second quarter levels, at about current oil prices."),
                                         ("chemical", 2009, 3, "We expect the third quarter chemical earnings to fall at least 50 percent from the second quarter level.")])
outlook("OX30", "0001104659-09-059897", [("production", 2009, 4, "We expect oil and gas sales volumes to increase to about 650,000 to 660,000 BOE/day at about current oil prices.")])
GUIDES.sort(key=lambda g: (g["published"], g["fy"], g["q"] or 0, g["kind"]))

# ── dividends and repurchases, dated records ──
src("OX31", "0000797468-07-000113", "Occidental Q2 2007 10-Q", "dividend rate, repurchase program")
src("OX32", "0000797468-08-000056", "Occidental 8-K: presentation to the 2008 annual meeting (exhibit 99.1)", "dividend rate")
src("OX33", "0001047469-08-008716", "Occidental Q2 2008 10-Q", "dividends declared, repurchase program")
src("OX34", "0000797468-09-000095", "Occidental Q2 2009 10-Q", "dividends declared")
Q207, Q208, Q209 = path("0000797468-07-000113", "10-Q__*.rows.txt"), path("0001047469-08-008716", "10-Q__*.rows.txt"), path("0000797468-09-000095", "10-Q__*.rows.txt")
MTG = path("0000797468-08-000056", "EX-99__*.rows.txt")
quote(MTG, "Rising Dividends $/Share at Year-End")
quote(MTG, "$1.00 2007 $1.28 2008")
assert [row(x, "DIVIDENDS PER COMMON SHARE", 4)[0] for x in (Q208, Q209)] == [0.32, 0.33]
C06 = quote(D[F06], "In February 2007, Occidental increased the number of shares authorized for its previously announced share repurchase program from 40 million to 55 million.")
C07 = quote(D[F07], "In February 2008, Occidental increased the number of shares authorized for its previously announced share repurchase program from 55 to 75 million.")
C208 = quote(Q208, "In February 2008 and July 2008, Occidental increased the number of shares authorized for its previously announced share repurchase program from 55 million to 75 "
             "million and from 75 million to 95 million, respectively.")
C08 = quote(D[F08], "In February 2008 and July 2008, Occidental increased the number of shares authorized for its share repurchase program from 55 to 75 million and from 75 to 95 million, "
            "respectively.")
rec = lambda sid, q, note, cap: {"published": SOURCES[sid]["published"], "source": sid, "quarterly": q, "note": note, "capital": cap}  # noqa: E731
DIV = [
    rec(F06, 0.22, "$0.22 a quarter: '" + quote(D[F06], "On February 15, 2007, a quarterly dividend of $0.22 per share ($0.88 on an annualized basis) was declared on the common stock") + "'",
        f"dividend $0.22 a quarter; '{C06}'"),
    rec("OX31", 0.25, "$0.25 a quarter: '" + quote(Q207, "In July 2007, Occidental’s Board of Directors authorized an increase in the quarterly dividend to $0.25 per share of common stock "
        "compared to the previous quarterly rate of $0.22 per share.") + "'", "dividend raised to $0.25 a quarter; a repurchase program of 55 million shares"),
    rec(F07, 0.25, "$0.25 a quarter: '" + quote(D[F07], "On February 14, 2008, a quarterly dividend of $0.25 per share ($1.00 on an annualized basis) was declared on the common stock") + "'",
        f"dividend $0.25 a quarter; '{C07}'"),
    rec("OX32", 0.32, "$0.32 a quarter: a yearly rate of $1.28 a share in the annual meeting's chart of dividends 'at Year-End'", "dividend raised to $0.32 a quarter; a repurchase "
        "program of 75 million shares"),
    rec("OX33", 0.32, "$0.32 a quarter: declared in the second quarter (Q2 2008 10-Q)", f"dividend $0.32 a quarter; '{C208}'"),
    rec(F08, 0.32, "$0.32 a quarter: '" + quote(D[F08], "On February 5, 2009, a quarterly dividend of $0.32 per share ($1.28 on an annualized basis) was declared on the common stock") + "'",
        f"dividend $0.32 a quarter; '{C08}'"),
    rec("OX34", 0.33, "$0.33 a quarter: declared in the second quarter (Q2 2009 10-Q)", "dividend raised to $0.33 a quarter; a repurchase program of 95 million shares")]

# ── the split of August 2006, the listing, and the price series against the 10-Ks' own price tables ──
quote(D[SPL], "the Board authorized a two-for-one split of its common stock. The stock split will be payable on August 15, 2006")
SPLITS = [{"published": SOURCES[SPL]["published"], "effective": SPLIT_AT, "ratio": 2, "source": SPL, "note": "two for one, payable 2006-08-15; first traded split 2006-08-16"}]


def price_check(p, ys, div=1):
    worst = 0
    for i, y in enumerate(ys):
        hi, lo = row(p, "High", 4, nth=i), row(p, "Low", 4, nth=i)
        for q in range(4):
            ds = [d for d in TDAYS if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == q]
            worst = max(worst, abs(max(PX[d][0] for d in ds) * FX * div / hi[q] - 1), abs(min(PX[d][1] for d in ds) * FX * div / lo[q] - 1))
    return round(worst * 100, 2)


CHK = {"FY2005 10-K, 2005 and 2004 (before the split)": price_check(D[F05], (2005, 2004), 2), "FY2006 10-K, 2006": price_check(D[F06], (2006,)),
       "FY2008 10-K, 2008 and 2007": price_check(D[F08], (2008, 2007))}
print("largest gap between Yahoo's quarterly highs and lows, as traded, and the 10-Ks', %:", CHK)
quote(D[F08], "Common Stock | New York Stock Exchange")
LIST = [{"published": SOURCES[F05]["published"], "effective": SOURCES[F05]["published"], "exchange": "NYSE", "symbol": "OXY", "source": F05, "note": "NYSE: OXY"}]
quote(D[F05], "Common Stock | New York Stock Exchange")

OUT = {"_doc": "Dated facts for the OXY retrospectives (retro/README.md, 'OXY'). Generated by retro/generators/oxy/gen_oxy.py from the "
               "company's filings; do not edit by hand.",
       "ticker": "OXY", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V,
       "prints": PR, "guides": GUIDES, "dividends": DIV, "listings": LIST, "events": [], "splits": SPLITS, "distributions": [], "company_names": [],
       "price_check_pct": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_oxy.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for k, r in RT.items():
    print(k, list(r["values"].values()), r["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_b"], p["sales_pct"], "prod", p["raw"]["prod_mboed"], p["prod_pct"], "chem", p["chem_pct"], "m", p["pretax_margin"], p["margin_bp"],
          "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"], p["eps_note"])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"], v["prev_fy_prod"],
          v["prev_fy_prod_pct"], v["prev_fy_chem_pct"], v["cash_b"], v["sources"], v["note_sources"])
print(A7, A8)
for d in DIV:
    print(d["published"], d["quarterly"])
