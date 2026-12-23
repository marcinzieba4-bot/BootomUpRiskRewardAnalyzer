#!/usr/bin/env python3
"""
Generate retro/facts/ENI.json (Eni S.p.A., Borsa Italiana: ENI, CIK 1002242) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/eni/gen_eni.py DIR [--check]

DIR is an edgar.py download directory (session scratchpad, never committed) with one more file, the FY2001 20-F (filed on paper):
    python3 retro/tools/edgar.py index 1002242 DIR
    python3 retro/tools/edgar.py fetch 1002242 DIR --from 2003-01-01 --to 2009-12-31 --forms 20-F 20-F/A
    python3 retro/tools/edgar.py fetch 1002242 DIR --from 2007-04-01 --to 2009-12-31 --forms 6-K 6-K/A
    curl -o DIR/iaENIa2001ieng.pdf https://ddd.uab.cat/pub/infanu/29794/iaENIa2001ieng.pdf
    python3 -I retro/tools/pdf2text.py DIR/iaENIa2001ieng.pdf
Every figure is read from its own labelled row, every rate is computed, every quotation is asserted in its own document, and
DIR/checklist_eni.json is written for retro/tools/verbatim.py.
A 6-K collects a month's releases, so a release counts from its own dateline ('sixk_accepted' keeps the 6-K's time, outside the
sources, so that no model prints it). A 20-F counts from EDGAR's acceptance in Milan time: from 17:30, the next trading day.
--check compares the output with the committed fact sheet. A later range goes into a gen_eni_NNNN.py that runs this file and
appends, so keep this output byte-stable.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "ENI.json")
MILAN = ZoneInfo("Europe/Rome")
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("ENI.MI")
_q = _c["indicators"]["quote"][0]
CLOSE = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): _q["close"][i]
         for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(CLOSE)
with open(os.path.join(D, "allrows.json"), encoding="utf-8") as fh:
    ALLROWS = {r[3]: r for r in json.load(fh)}


def accepted(acc):
    """EDGAR's acceptance time (UTC) in Milan time."""
    return dt.datetime.fromisoformat(ALLROWS[acc][1].replace("Z", "+00:00")).astimezone(MILAN)


def path(acc, pat):
    ps = sorted(glob.glob(os.path.join(D, "other", acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:160])
    CHECKLIST.setdefault(p, []).append(norm(s).strip())
    return s


def sentence(p, regex, lo=0):
    m = re.search(regex, norm("\n".join(text(p).split("\n")[lo:])))
    assert m, (p, regex)
    return quote(p, m.group(0))


NUM = re.compile(r"\(?[\d,]+(\.\d+)?\)?")
num = lambda t: (-1 if t.startswith("(") else 1) * float(t.strip("()").replace(",", ""))
pct = lambda a, b, n=1: round((b / a - 1) * 100, n)


def at(p, rx, lo=0):
    """Index of the first line from lo on that matches rx."""
    return next(i for i, l in enumerate(text(p).split("\n")) if i >= lo and re.search(rx, l.strip()))


def split_row(p, label, lo=0, nth=0):
    """(numeric cells before the label, after it) of the nth row whose label cell matches; a unit cell is skipped."""
    hits = []
    for l in text(p).split("\n")[lo:]:
        c = [x.strip() for x in l.split("|")]
        k = next((i for i, x in enumerate(c) if re.fullmatch(label, x)), None)
        if len(c) > 1 and k is not None:
            hits.append((l, c, k))
            if len(hits) > nth:
                break
    assert len(hits) > nth, (p, label)
    l, c, k = hits[nth]
    quote(p, l)
    f = lambda xs: [num(x) for x in xs if NUM.fullmatch(x)]
    return f(c[:k]), f(c[k + 1:])


def row(p, label, n, lo=0, nth=0):
    v = split_row(p, label, lo, nth)[1]
    if len(v) == n + 1 and -100 < v[0] < 0 and v[0] == int(v[0]):       # a note reference, '(34)', before the figures
        v = v[1:]
    assert len(v) == n, (p, label, v)
    return v


def quarter(p, label, nq, lo=0, nth=0):
    """(this quarter, the year-ago quarter) of a release row: 'year-ago | previous | quarter | % | label | ...', and in a first
    quarter 'previous | label | year-ago | quarter | %'."""
    b, a = split_row(p, label, lo, nth)
    return (a[1], a[0]) if nq == 1 else (b[2], b[0])


# ══════════════════════════════════════════════════════════════════
# 1. Sources
# ══════════════════════════════════════════════════════════════════
F20 = {2002: ("EN2", "0001156973-03-001025"), 2003: ("EN3", "0001292814-04-000046"), 2004: ("EN4", "0001311435-05-000018"),
       2005: ("EN5", "0001311435-06-000012"), 2006: ("EN6", "0001311435-07-000014"), 2007: ("EN12", "0001311435-08-000008"),
       2008: ("EN17", "0001311435-09-000006")}
P20 = {y: path(acc, "20-F__*.rows.txt") for y, (_, acc) in F20.items()}
P20[2001] = os.path.join(D, "iaENIa2001ieng.txt")
K = {2001: "EN1", **{y: s for y, (s, _) in F20.items()}}
# quarter: (id, the 6-K that carries the release, release date, title words, dateline)
REL = {"Q2 2007": ("EN7", "0001311435-07-000016", "2007-07-26", "San Donato Milanese, July 26, 2007 - Eni, the international oil and gas company today announces its group results for the second quarter"),
       "Q3 2007": ("EN8", "0001311435-07-000020", "2007-10-31", "San Donato Milanese, October 31, 2007 - Eni, the international oil and gas company, today announces its group results for the third quarter"),
       "Q4 2007": ("EN9", "0001311435-08-000004", "2008-02-15", "San Donato Milanese, February 15, 2008 - Eni, the international oil and gas company today announces its group results for the fourth quarter"),
       "Q1 2008": ("EN11", "0001311435-08-000007", "2008-04-24", "San Donato Milanese, April 24, 2008 - Eni, the international oil and gas company, today announces its group results for the first quarter"),
       "Q2 2008": ("EN13", "0001311435-08-000012", "2008-07-31", "San Donato Milanese, July 31, 2008 - Eni, the international oil and gas company, today announces its group results for the second quarter"),
       "Q3 2008": ("EN14", "0001311435-08-000015", "2008-10-31", "Rome, October 31, 2008 - Eni, the international oil and gas company, today announces its group results for the third quarter"),
       "Q4 2008": ("EN15", "0001311435-09-000003", "2009-02-13", "San Donato Milanese, February 13, 2009 - Yesterday evening, Eni’s Board of Directors took notice of the Group preliminary results for the fourth quarter"),
       "Q1 2009": ("EN16", "0001311435-09-000005", "2009-04-24", "Rome, April 24, 2009 - Eni, the international oil and gas company, today announces its group results for the first quarter"),
       "Q2 2009": ("EN18", "0001311435-09-000010", "2009-07-31", "San Donato Milanese, July 31, 2009 - Eni, the international oil and gas company, today announces its group results for the second quarter"),
       "Q3 2009": ("EN19", "0001311435-09-000015", "2009-10-29", "San Donato Milanese, October 29, 2009 - Eni, the international oil and gas company, today announces its group results for the third quarter")}
PREL = {q: path(v[1], "6-K__*.rows.txt") for q, v in REL.items()}
START = {}
for q, (_, _, _, line) in REL.items():
    quote(PREL[q], line)
    START[q] = at(PREL[q], "^" + re.escape(line))
url = lambda acc, p: f"https://www.sec.gov/Archives/edgar/data/1002242/{acc.replace('-', '')}/" + os.path.basename(p).split("__")[1].replace(".rows.txt", ".htm")
SOURCES, SIXK = {}, {}
quote(P20[2001], "For the fiscal year ended December 31, 2001")
SOURCES["EN1"] = {"published": ALLROWS["9999999997-02-038162"][0], "title": "Eni 20-F for FY2001 (filed on paper)",
                  "url": "https://ddd.uab.cat/pub/infanu/29794/iaENIa2001ieng.pdf",
                  "filed": "EDGAR's index lists the paper filing of 2002-07-01; read from the copy in the annual-report collection of the Universitat Autònoma de Barcelona",
                  "supports": "1997 EPS, revenue and shares; rule T"}
WHAT = {2002: "1998 EPS, revenue and shares; rule T", 2003: "1999 EPS, revenue and shares; rule T",
        2004: "2000-2003 EPS and revenue, the last year under Italian GAAP; rule T", 2005: "the first year reported under IFRS; rule T"}
for y, (sid, acc) in F20.items():
    t = accepted(acc)
    day, hm = t.date().isoformat(), t.strftime("%H:%M")
    late = hm >= "17:30"
    pub = next(d for d in DAYS if d > day) if late else day
    SOURCES[sid] = {"published": pub, "title": f"Eni 20-F for FY{y}", "url": url(acc, P20[y]),
                    "filed": f"accepted by EDGAR {day} {hm} Milan time, " + ("after the 17:30 close" if late else "before the close"),
                    "supports": WHAT.get(y, f"FY{y} history vintage: selected data, statements, segment sales, operating data, risk factors")}
for q, (sid, acc, day, _) in REL.items():
    SOURCES[sid] = {"published": day, "title": f"Eni {q} results (press release)", "url": url(acc, PREL[q]), "filed": f"dated {day}",
                    "supports": f"{q} results, operating data, outlook"}
    SIXK[sid] = accepted(acc).strftime("%Y-%m-%d %H:%M") + " Milan time"
# the strategic plans, presented on the day of a Q4 release at an hour the documents do not all give: from the next trading day
for sid, q, line in (("EN10", "Q4 2007", "San Donato Milanese (Milan), February 15, 2008 - Paolo Scaroni, CEO of Eni, today presented the company's 2008-2011 strategic plan"),
                     ("EN20", "Q4 2008", "London, February 13, 2009 - Paolo Scaroni, CEO of Eni, today presented the company's 2009-2012 strategic plan")):
    quote(PREL[q], line)
    acc, day = REL[q][1], REL[q][2]
    SOURCES[sid] = {"published": next(d for d in DAYS if d > day), "title": f"Eni strategic plan (press release of {day})", "url": url(acc, PREL[q]),
                    "filed": f"dated {day}, no hour given: used from the next trading day", "supports": "the year's production target"}
    SIXK[sid] = accepted(acc).strftime("%Y-%m-%d %H:%M") + " Milan time"
FB_ACC = "0001311435-07-000012"           # the 6-K with the Fact Book 2006 and its ten-year tables
FB = path(FB_ACC, "6-K__*.rows.txt")
_t = accepted(FB_ACC)
SOURCES["EN21"] = {"published": next(d for d in DAYS if d > _t.date().isoformat()) if _t.strftime("%H:%M") >= "17:30" else _t.date().isoformat(),
                   "title": "Eni Fact Book 2006 (6-K)", "url": url(FB_ACC, FB), "filed": f"6-K accepted {_t:%Y-%m-%d %H:%M} Milan time",
                   "supports": "Eni's own ten-year tables, 1997-2006, across the change from Italian GAAP to IFRS; rule T"}
SOURCES = dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:])))
pub = lambda sid: SOURCES[sid]["published"]

# the hour of each release, from the company's own words (its financial calendars are 6-K exhibits)
CAL08, CAL09 = path("0001311435-08-000001", "6-K__*.rows.txt"), path("0001311435-09-000001", "6-K__*.rows.txt")
AUG07, JUL09 = path("0001311435-07-000018", "6-K__*.rows.txt"), PREL["Q2 2009"]
NT08 = quote(CAL08, "Press Releases will be issued in the morning (non trading hours)")
NT09 = quote(CAL09, "Press Releases will be issued in the morning (non trading hours)")
quote(CAL08, "Press Release and conference call** | October 30, 2008October 31, 2008")
quote(CAL09, "Press Release and conference call** | April 24, 2009")
quote(CAL09, "Press Release and conference call** | October 29, 2009")
H = {"Q2 2007": "no hour given: used from the next trading day",
     "Q3 2007": f"'{quote(AUG07, 'The related press release will be issued on October 31, 2007 during non trading hours')}' (notice of 2007-09-05); used from the next trading day",
     "Q4 2007": f"public by that day's Milan close: the release says '{quote(PREL['Q4 2007'], 'Eni will present in detail its strategy, targets and outlook for its 2008-2011 plan at 4:00 P.M.CET today.')}'",
     "Q1 2008": "in the morning, during trading hours (financial calendar of 2007-12-20); used from the next trading day",
     "Q2 2008": f"'{NT08}' (financial calendar of 2007-12-20); used from the next trading day",
     "Q3 2008": f"public by that day's Milan close: '{NT08}' (financial calendar of 2007-12-20)",
     "Q4 2008": f"public by that day's Milan close: the release says '{quote(PREL['Q4 2008'], 'Eni will present in detail its strategy, targets and outlook for its 2009-2012 plan at 12:00 noon (London Time) today')}'",
     "Q1 2009": f"public by that day's Milan close: '{NT09}' (financial calendar of 2008-12-17)",
     "Q2 2009": f"public by that day's Milan close: '{quote(JUL09, 'The related press release will be issued on July 31, 2009 during non trading hours')}' (notice of 2009-07-24)",
     "Q3 2009": f"'{NT09}' (financial calendar of 2008-12-17); used from the next trading day"}

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each 20-F
# ══════════════════════════════════════════════════════════════════
def pdf_row(label, n, after, nth=0):
    """A row of the FY2001 document's text: the label, dot leaders ('*'), then the figures ('4' stands for the euro sign)."""
    p, lines = P20[2001], text(P20[2001]).split("\n")
    hits = [l for l in lines[at(p, after):] if re.match(label, l.strip())]
    l = hits[nth]
    v = [num(re.sub(r"^4 ", "", x)) for x in re.split(r"\s{2,}", re.sub(r"\*+", "  ", l).strip())[1:]]
    assert len(v) == n, (label, l, v)
    quote(p, l)
    return v


A = {}                 # (20-F year, basis) -> {year: {rev, pretax, net, eps, shares}}; basis IT (Italian GAAP) or IFRS
HEAD = r"^CONSOLIDATED INCOME STATEMENT DATA"
yrs = range(1997, 2002)
g = {"rev": pdf_row(r"Net sales from operations", 5, HEAD), "pretax": pdf_row(r"Income before extraordinary items and income taxes", 5, HEAD),
     "net": pdf_row(r"Net income\(2\)\(4\)", 5, HEAD), "eps": pdf_row(r"Net income \*", 5, r"^Data per ordinary share"),
     "shares": pdf_row(r"Weighted average number outstanding of ordinary shares", 5, HEAD)}
A[(2001, "IT")] = {y: {k: g[k][i] for k in g} for i, y in enumerate(yrs)}
for v, eps_rx in ((2002, r"Net income"), (2003, r"Net income: basic and diluted"), (2004, r"Net income: basic and diluted")):
    p, lo = P20[v], at(P20[v], HEAD)
    g = {"rev": row(p, r"Net sales from operations ?(\(\d\))?", 5, lo), "pretax": row(p, r"Income before extraordinary items and income taxes ?\([34]\)", 5, lo),
         "net": row(p, r"Net income ?(\(\d\) ?)+", 5, lo), "eps": row(p, eps_rx, 5, at(p, r"^Data per ordinary share", lo)),
         "shares": row(p, r"Weighted average number (outstanding of ordinary shares|of ordinary shares outstanding) \(shares million\)", 5, lo)}
    A[(v, "IT")] = {y: {k: g[k][i] for k in g} for i, y in enumerate(range(v - 4, v + 1))}
for v in range(2005, 2009):                 # IFRS: the selected data give 2004 on; the statements the last three years (two in FY2005)
    p, lo = P20[v], at(P20[v], r"^CONSOLIDATED PROFIT STATEMENT DATA")
    n = v - 2003
    e = row(p, r"Net profit( pertaining to Eni| attributable to Eni)?:? basic and diluted", n, lo)
    rev = row(p, r"Net sales from operations", n, lo)
    net = row(p, r"Net profit (pertaining|attributable) to Eni", n, lo)
    sh = row(p, r"Weighted average number of ordinary shares outstanding \((fully diluted - )?shares million\)", 5, lo)[-n:]
    A[(v, "IFRS")] = {y: {"rev": rev[i], "net": net[i], "eps": e[i], "shares": sh[i]} for i, y in enumerate(range(2004, v + 1))}
    m = 2 if v == 2005 else 3
    s = at(p, r"(?i)^Profit before income taxes \|")
    for i, y in enumerate(range(v - m + 1, v + 1)):
        A[(v, "IFRS")][y]["pretax"] = row(p, r"(?i)Profit before income taxes", m, s)[i]
        A[(v, "IFRS")][y]["tax"] = -row(p, r"Income taxes", m, s)[i]

for (k, b), t in A.items():                 # the same year on the same basis agrees across the 20-Fs (a wrong table would not)
    for (k2, b2), t2 in A.items():
        for y in set(t) & set(t2) if b == b2 and k < k2 else ():
            assert all(abs(t[y][z] / t2[y][z] - 1) < (0.02 if z == "eps" else 0.002) for z in t[y] if z in t2[y]), (k, k2, y, t[y], t2[y])


def latest(y, v, key, basis=None):
    """(value, source id): the year's figure in the latest 20-F up to FY v that reports it (Italian GAAP to 2003, IFRS from 2004)."""
    b = basis or ("IT" if y <= 2003 else "IFRS")
    k = max(k for k, bb in A if bb == b and k <= v and y in A[(k, bb)] and key in A[(k, bb)][y])
    return A[(k, b)][y][key], K[k]


# operating data, thousand barrels of oil equivalent a day, million tonnes, billion cubic metres
SEL = r"^Selected Operating Information"
OP = {}                 # 20-F year -> {year: {production, refining, gas}}; gas is each document's widest total
v5 = pdf_row(r"Total hydrocarbons\(6\)", 5, r"^Average daily production of"), pdf_row(r"Refined products production", 5, SEL), pdf_row(r"Natural gas sales of primary distribution in Italy", 5, SEL)
OP[2001] = {y: {"production": v5[0][i], "refining": v5[1][i], "gas": v5[2][i]} for i, y in enumerate(range(1997, 2002))}
GAS = {2002: r"Natural gas sales of primary distribution in Italy \(8\)", 2003: r"Natural gas sales to third parties and natural gas consumed by Eni\(8\)",
       2004: r"Total sales and own consumption of natural gas \(7\)", 2005: r"Total sales and own consumption of natural gas \(7\)",
       2006: r"Worldwide natural gas sales \(7\)", 2007: r"Worldwide natural gas sales", 2008: r"Worldwide natural gas sales \(6\)"}
for v in range(2002, 2009):
    p = P20[v]
    lo = at(p, SEL)
    pr = row(p, r"Average daily production of hydrocarbons( available for sale)? ?(in KBOE/d|\(KBOE/d\)) ?\(\d\)", 5, lo)
    rf = row(p, r"(Refined products production|Refinery throughputs) ?\(\d+\)", 5, lo)
    gs = row(p, GAS[v], 5, lo)
    OP[v] = {y: {"production": pr[i], "refining": rf[i], "gas": gs[i]} for i, y in enumerate(range(v - 4, v + 1))}

# Eni's own ten-year tables print the same EPS for every year of 1997-2006; its volumes there are on the quarterly releases' own bases
TEN = range(1997, 2007)
lo = at(FB, r"^ENI FACT BOOK / IENI")
e10 = row(FB, r"Net profit \(1\)", 11, lo)[1:] if len(split_row(FB, r"Net profit \(1\)", lo)[1]) == 11 else row(FB, r"Net profit \(1\)", 10, lo)
assert e10 == [latest(y, 2006, "eps")[0] for y in TEN], e10
FBT = {k: dict(zip(TEN, row(FB, lab, 10, lo))) for k, lab in (("production", r"Daily production of hydrocarbons"), ("refining", r"Throughputs on own account"),
                                                              ("gas", r"Worldwide"), ("shares", r"Average number of share outstanding in the year \(5\) \(fully diluted\)"))}
adj = row(FB, r"Adjusted net profit", 6, lo)       # 2001-2006, million euro: for the sensitivity test only

# the one-off tests: the company's own sums of items it names as non-recurring or special, after tax (million euro; + is a benefit)
assert row(P20[2002], r"Non-recurring items after taxes", 3) == [-33, 1994, -330]
b, a = split_row(PREL["Q4 2007"], r"Exclusion of special items", START["Q4 2007"], 1)
assert a == [1162, -42], a
b, a = split_row(PREL["Q4 2008"], r"Exclusion of special items", START["Q4 2008"], 1)
ONE_OFF = {"2000": -33, "2001": 1994, "2002": -330, "2006": -1162, "2007": 42, "2008": -a[1]}
for y, x in ONE_OFF.items():                # neither test is met: no charge exceeds the year's profit, no benefit exceeds the profit without it
    n = latest(int(y), 2008, "net")[0]
    assert -x < n and x < n - x, (y, x, n)

# ══════════════════════════════════════════════════════════════════
# 3. Prints: each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NEXT = {1: "late July", 2: "late October", 3: "mid-February", 4: "late April"}
QN = {1: "first", 2: "second", 3: "third", 4: "fourth"}
EPS_RX = r"(- )?per ordinary share( \(c\))?( \(euro\))?( \(c\))?"
PRINTS = []
for q, (sid, acc, day, _) in REL.items():
    p, s, nq, fy = PREL[q], START[q], int(q[1]), int(q[3:])
    rev = quarter(p, r"Net sales from operations", nq, s)
    pl = at(p, r"\| (Depreciation, depletion|Depreciation, amortization|Depreciation, depletion and amortization)", s)
    pre = quarter(p, r"Profit before income taxes", nq, s)
    e, ea = quarter(p, EPS_RX, nq, s), quarter(p, EPS_RX, nq, s, 1)
    oe = quarter(p, r"Production of hydrocarbons( \(kboe/d\))?", nq, s)
    gs = quarter(p, r"(- )?Worldwide gas sales( \(bcm\))?", nq, s)
    it = quarter(p, r"Refin(ing|ery) throughputs on own account Italy", nq, s)
    ab = quarter(p, r"Refin(ing|ery) throughputs on own account [Rr]est of Europe", nq, s)
    ref = [round(it[i] + ab[i], 2) for i in (0, 1)]
    sh = quarter(p, r"Weighted average number of outstanding shares.*", nq, s)[0]
    cap = quarter(p, r"Capital expenditures?", nq, s)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    note = sentence(p, rf"Oil and natural gas production for the {QN[nq]} quarter.{{0,140}}?(compared with|from) the {QN[nq]} quarter of {fy - 1}", s)
    d = dt.date.fromisoformat(day)
    P = {"quarter": q, "fy": fy, "q": nq, "published": day, "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": H[q],
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": oe[0], "oe_prior_kbd": oe[1],
                 "gas_bcm": gs[0], "gas_prior_bcm": gs[1], "ref_mt": ref[0], "ref_prior_mt": ref[1]},
         "sales_note": f"net sales from operations €{rev[0]:,.0f}M vs €{rev[1]:,.0f}M",
         "pretax_margin_note": f"profit before income taxes €{pre[0]:,.0f}M vs €{pre[1]:,.0f}M", "production_note": note,
         "eps_q": e[0], "eps_q_prior": e[1],
         "eps_note": f"the company's adjusted net profit per share (before inventory holding gains or losses and special items) €{ea[0]:.2f} vs €{ea[1]:.2f}, shown only",
         "diluted_shares_m": sh, "capex_note": f"€{cap[0]:,.0f}M vs €{cap[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "production_pct": pct(oe[1], oe[0]), "gas_pct": pct(gs[1], gs[0]), "refining_pct": pct(ref[1], ref[0])}
    if nq == 4:
        Y = lambda lab, nth=0: split_row(p, lab, s, nth)[1][:2]
        r, t, x, w, o = Y(r"Net sales from operations"), Y(r"Profit before income taxes"), Y(r"Income taxes"), Y(r"Weighted average number of outstanding shares.*"), Y(r"Production of hydrocarbons( \(kboe/d\))?")
        ye = Y(EPS_RX)
        P["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[1], "revenue_eur_b": r[1] / 1000, "diluted_shares_m": w[1],
            "normalization_note": f"FY{fy % 100:02d} €{ye[1]:.2f} net profit per share, fully diluted, from the {q} release",
            "pretax_margin": round(t[1] / r[1] * 100, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} profit before income taxes €{t[1]:,.0f}M / net sales from operations €{r[1]:,.0f}M ({q} release)",
            "sales_growth": pct(r[0], r[1]), "production_pct": pct(o[0], o[1]),
            "production_note": f"{o[1]:,.0f} thousand barrels of oil equivalent a day vs {o[0]:,.0f}, {q} release",
            "tax_rate": round(abs(x[1]) / t[1], 4),
            "tax_note": f"FY{fy % 100:02d} effective rate: income taxes €{abs(x[1]):,.0f}M / profit before income taxes €{t[1]:,.0f}M"}
        assert (ye[1], t[1], abs(x[1])) == tuple(A[(fy, "IFRS")][fy][k] for k in ("eps", "pretax", "tax")), (q, "the 20-F's figures")
    PRINTS.append(P)

# ══════════════════════════════════════════════════════════════════
# 4. The production outlook, display only (method r2 has no volume input); no document guides earnings, sales or margins
# ══════════════════════════════════════════════════════════════════
G = [("Q3 2007", 2007, None, r"Production of liquids and natural gas is forecast to be in line with the previous year \(actual oil and gas production averaged 1\.77 mmboe/d in 2006\)"),
     ("Q4 2007", 2008, None, r"Production of liquids and natural gas is forecast to increase \(actual oil and gas production averaged 1\.736 mmboe/d in 2007\)"),
     ("Q4 2007", 2008, "EN10", r"In 2008 hydrocarbon production will exceed 1\.8 million boe/day, based on Eni’s \$64 per barrel price scenario\."),
     ("Q1 2008", 2008, None, r"Management expects a full-year production level in excess of 1\.8 mmboe/d assuming Eni’s original planning scenario for Brent prices at \$64/bl\."),
     ("Q2 2008", 2008, None, r"production of liquids and natural gas is forecasted to increase by approximately 2% from 2007"),
     ("Q3 2008", 2008, None, r"Production of liquids and natural gas is forecasted to increase by approximately 3% from 2007"),
     ("Q4 2008", 2009, None, r"Production of liquids and natural gas is forecast to increase from 2008"),
     ("Q4 2008", 2009, "EN20", r"In 2009, hydrocarbon production will exceed 1\.8 million boe/day, based on a \$43 per barrel price scenario\."),
     ("Q1 2009", 2009, None, r"the Company guides for a partial downward revision of its growth rate compared to its initial plans for a 3% growth rate for 2009"),
     ("Q2 2009", 2009, None, r"our guidance of a 2% growth rate for 2009 when excluding the impact of OPEC cuts, is appropriate"),
     ("Q3 2009", 2009, None, r"the Company guides for a production level roughly in line with the volume of 1\.797 kboe/d achieved in 2008, when excluding the impact of OPEC cuts")]
GUIDES = []
for q, fy, sid, rx in G:
    src = sid or REL[q][0]
    GUIDES.append({"fy": fy, "published": pub(src), "source": src, "doc": f"{q} release" if not sid else f"strategic plan of {REL[q][2]}",
                   "production_quote": sentence(PREL[q], rx, 0 if sid else START[q])})

# ══════════════════════════════════════════════════════════════════
# 5. History vintages: the ten fiscal years to the latest one, each year from the latest 20-F that reports it
# ══════════════════════════════════════════════════════════════════
PRICE_LINE = {2006: "The exploration and production of oil and gas is a commodity business with a history of price volatility. The single largest variable that affects the company’s results of operations and financial condition is crude oil prices.",
              2007: "The exploration and production of oil and gas is a commodity business with a history of price volatility. The single largest variable that affects the Company’s results of operations and financial condition is crude oil prices."}
PRICE_LINE[2008] = PRICE_LINE[2007]
GHG = "governmental and intergovernmental regulations, including the implementation of national or international laws or regulations intended to limit greenhouse gas emissions, which could impact the prices of hydrocarbons"
BIZ = "is engaged in the oil and gas, electricity generation, petrochemicals, oilfield services and engineering industries"
COMP = "There is strong competition worldwide, both within the oil industry and with other industries, to supply energy to the industrial, commercial and residential energy markets."
SEGS = ("Exploration & Production", "Gas & Power", "Refining & Marketing", "Petrochemicals", "Engineering & Construction")
DIV = {2006: 1.25, 2007: 1.30, 2008: 1.30}
VINTAGES = []
for v in (2006, 2007, 2008):
    p, ys = P20[v], range(v - 9, v + 1)
    e, r, s = ({y: latest(y, v, k) for y in ys} for k in ("eps", "rev", "shares"))
    c = A[(v, "IFRS")][v]
    ocf = row(p, r"Net cash provided by operating activities", 3)[2]
    cap = abs(row(p, r"Capital expenditures?", 3, at(p, r"^Net cash provided by operating activities \|"))[2])
    cf = at(p, r"^Net purchase of treasury shares \|")
    bb = abs(row(p, r"Net purchase of treasury shares", 3, cf)[2])
    dv = abs(row(p, r"(Dividends paid to )?Eni’s shareholders", 3, cf - 4)[2])
    cash = row(p, r"Cash and cash equivalents?( -)? (at )?end of (the )?year", 3, cf)[2]
    seg0 = at(p, r"^Exploration & Production \| [\d,]+ \| [\d,]+ \| [\d,]+$", at(p, r"^The table below sets forth, for the periods indicated,( the)? net sales from operations"))
    groups = []
    for name in SEGS:
        a_, b_, c_ = row(p, re.escape(name), 3, seg0)
        groups.append([name, c_ / 1000, pct(b_, c_)])
    dps = row(p, r"Dividend per share \(euro\)", 5)
    assert dps[4] == DIV[v], (v, dps)
    o1, o0 = OP[v][v]["production"], OP[v][v - 1]["production"]
    first = v - 9
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + (["EN21"] if v == 2006 else []) + sorted({x[1] for d in (e, r, s) for x in d.values()}, key=lambda t: -int(t[2:])))),
        "company": "Eni S.p.A.", "exchange": "Borsa Italiana", "listed_symbol": "ENI", "fy_label": f"FY{v % 100:02d}",
        "why": (f"Eni '{quote(p, BIZ)}'; '{quote(p, PRICE_LINE[v])}'; '{quote(p, COMP)}'; and among the factors its risk factors name for oil and gas "
                f"prices, '{quote(p, GHG)}' (its own 20-F for FY{v}): earnings that move with the commodity cycle, by the company's own account; no "
                "disruption theme is live for an oil and gas producer, so the greenhouse-gas wording stays here"),
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "revenue_eur_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(c["pretax"] / c["rev"] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{v % 100:02d} profit before income taxes €{c['pretax']:,.0f}M / net sales from operations €{c['rev']:,.0f}M (20-F for FY{v})",
        "prev_fy_sales_growth": pct(A[(v, "IFRS")][v - 1]["rev"], c["rev"]), "prev_fy_production_pct": pct(o0, o1),
        "prev_fy_production_note": f"{o1:,.0f} thousand barrels of oil equivalent a day available for sale vs {o0:,.0f}, 20-F for FY{v}",
        "tax_rate": round(c["tax"] / c["pretax"], 4),
        "tax_note": f"FY{v % 100:02d} effective rate: income taxes €{c['tax']:,.0f}M / profit before income taxes €{c['pretax']:,.0f}M (20-F for FY{v})",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": f"FY{v % 100:02d}", "fcf_note": f"operating cash flow €{ocf:,.0f}M less capital expenditures €{cap:,.0f}M",
        "cash_b": round(cash / 1000, 3),
        "cash_return_text": f"€{bb:,.0f}M of net purchases of treasury shares and €{dv:,.0f}M of dividends paid to Eni's shareholders in FY{v % 100:02d}",
        "business_line": "Exploration & Production, Gas & Power, Refining & Marketing, Petrochemicals, Engineering & Construction",
        "normalization": (f"reported net profit per share, basic and diluted, each year from the latest 20-F that reports it: Italian GAAP for {first}-2003 and IFRS from 2004, as "
                          "published (a seam); years before 2001 on the shares after the grouping of two into one of 2001-06-18; the company's adjusted net profit also "
                          "leaves out inventory holding gains and losses, which recur every year, so it is not used; no year is excluded"),
        "groups": groups, "groups_basis": f"FY{v % 100:02d} net sales from operations, inter-segment sales included (20-F for FY{v}; other activities, corporate and eliminations not shown)",
        "dividend_annual": DIV[v], "dividend_note": f"the FY{v} dividend, €{DIV[v]:.2f} (20-F for FY{v})"})

DIVIDENDS = []
for q, rx in (("Q4 2007", r"distributing a cash dividend of euro 1\.30 per share"), ("Q4 2008", r"distributing a cash dividend of euro 1\.30 per share")):
    DIVIDENDS.append({"published": pub(REL[q][0]), "source": REL[q][0], "annual": 1.30,
                      "note": f"the FY{q[3:]} dividend the Board proposes ({q} release: '{sentence(PREL[q], rx, START[q])}')"})
# interim dividends: a part of a year's dividend, recorded and not used
INTERIM = [{"published": pub(REL[q][0]), "source": REL[q][0], "fy": int(q[3:]), "interim": x, "quote": sentence(PREL[q], rx)}
           for q, x, rx in (("Q2 2007", 0.60, r"INTERIM DIVIDEND PROPOSAL OF EURO 0\.60 PER SHARE"),
                            ("Q2 2008", 0.65, r"(?i)interim dividend[^.]{0,60}euro 0\.65 per share"),
                            ("Q2 2009", 0.50, r"Interim dividend proposal of euro 0\.50 per share"))]

# ══════════════════════════════════════════════════════════════════
# 6. Rule T: the annual changes the documents public on 2008-01-04 report, each with both years on one basis
# ══════════════════════════════════════════════════════════════════
RT = {k: {"unit": u, "lower_is_better": False, "raw": {}, "values": {}, "sources": {}}
      for k, u in (("production", 1), ("gas", 1), ("revenue", 1), ("refining", 1), ("pretax_margin", 10))}
for y in range(1998, 2007):
    for key in ("production", "gas", "refining"):       # the ten-year table; worldwide gas counts upstream sales in Europe only from 2004 there,
        t, src = (OP[2006], K[2006]) if key == "gas" and y >= 2003 else (None, "EN21")      # so 2003-2006 come from the 20-F that gives all four years on one basis
        a, b = (t[y - 1][key], t[y][key]) if t else (FBT[key][y - 1], FBT[key][y])
        RT[key]["raw"][str(y)], RT[key]["values"][str(y)], RT[key]["sources"][str(y)] = [a, b], pct(a, b, 2), src
    basis = "IFRS" if y >= 2005 else "IT"               # 2004 against 2003 is Italian GAAP in both years (20-F for FY2004)
    k = max(k for k, bb in A if bb == basis and k <= 2006 and all(z in A[(k, bb)] and "pretax" in A[(k, bb)][z] for z in (y - 1, y)))
    a, b = A[(k, basis)][y - 1], A[(k, basis)][y]
    RT["revenue"]["raw"][str(y)], RT["revenue"]["values"][str(y)] = [a["rev"], b["rev"]], pct(a["rev"], b["rev"], 2)
    RT["pretax_margin"]["raw"][str(y)] = [a["rev"], b["rev"], a["pretax"], b["pretax"]]
    RT["pretax_margin"]["values"][str(y)] = round((b["pretax"] / b["rev"] - a["pretax"] / a["rev"]) * 10000, 1)
    RT["revenue"]["sources"][str(y)] = RT["pretax_margin"]["sources"][str(y)] = K[k]
for k, t in RT.items():
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": r(2 * v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}

# ══════════════════════════════════════════════════════════════════
# 7. The closes as traded against the reference prices the 20-Fs print (each year's highest and lowest)
# ══════════════════════════════════════════════════════════════════
TABLE = {}
for v in (2008, 2007, 2004, 2002):
    p = P20[v]
    lo = at(p, r"^\(euro per [sS]hare\) \| ")
    for l in text(p).split("\n")[lo + 1:lo + 8]:
        m = re.match(r"(\d{4}) \| ([\d.]+) \| ([\d.]+) \|", l)
        if m and m.group(1) not in TABLE:
            quote(p, l)
            TABLE[m.group(1)] = [float(m.group(2)), float(m.group(3)), K[v]]
for y, (h, l, _) in sorted(TABLE.items()):
    c = [x for d, x in CLOSE.items() if d[:4] == y]
    tol = 0.003 if y >= "2002" else 0.0125
    assert abs(max(c) / h - 1) < tol and abs(min(c) / l - 1) < tol, (y, max(c), h, min(c), l)
PRICE = {"yahoo_symbol": "ENI.MI", "yearly_high_low": {y: TABLE[y][:2] for y in sorted(TABLE)}, "sources": {y: TABLE[y][2] for y in sorted(TABLE)},
         "note": "each year's highest and lowest reference price on Borsa Italiana's Telematico as the 20-Fs print them; the highest and lowest closes used lie within 0.3% from 2002, within 1.25% before"}

FACTS = {
    "_doc": ("Point-in-time fact sheet for ENI retrospectives (retro/build_eni.py), generated by retro/generators/eni/gen_eni.py from the 20-F and 6-K filings of "
             "CIK 1002242 and the paper-filed 20-F for FY2001 (retro/README.md, 'ENI'). Every value becomes visible only on or after its source's 'published' "
             "date. Extend the generator, never this file by hand."),
    "ticker": "ENI", "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVIDENDS,
    "interim_dividends": INTERIM, "adjusted_net_profit_m": {str(y): x for y, x in zip(range(2001, 2007), adj)}, "events": [], "company_names": [], "splits": [], "one_off_after_tax_m": ONE_OFF, "price_basis": PRICE, "rule_t": RT, "sixk_accepted": SIXK}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("ENI.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(VINTAGES)} vintages, {len(SOURCES)} sources")
    for k, t in RT.items():
        print(k, t["values"], tuple(t["thresholds"].values()))
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_eni.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
