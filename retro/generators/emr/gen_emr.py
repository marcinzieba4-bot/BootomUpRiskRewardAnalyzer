#!/usr/bin/env python3
"""
Generate retro/facts/EMR.json (Emerson Electric Co., NYSE: EMR, CIK 32604) from the company's SEC filings (retro/README.md, "EMR").

    python3 retro/tools/edgar.py index 32604 DIR
    python3 retro/tools/edgar.py fetch 32604 DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 32604 DIR --from 2005-10-15 --to 2005-12-20 --forms 8-K
    python3 retro/tools/edgar.py fetch 32604 DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/emr/gen_emr.py DIR          # -> retro/facts/EMR.json, DIR/checklist_emr.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_emr.json

Every figure is read from its own labelled row of its own filing (row(); trow() in the plain-text annual reports before 2003), and every
quotation is asserted word for word. The generator asserts: the segments less eliminations add to net sales; the lines of each statement add
to pre-tax earnings; each quarter's operating and pre-tax margins equal the ones the release prints; each year-ago quarter equals that
quarter's own release (or the recast of 2008-05-20); the quarters add to the year; each full year agrees between the release and the 10-K that
follows; every converted guide equals the figures printed; and the quarterly high and low prices of the 10-Ks equal Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002.

Split. The 2-for-1 split of December 2006 (Yahoo: 2006-12-12) is inside the ten-year window: a per-share figure or a share count published
before it is halved or doubled here, each with its printed value and source beside it ('eps_detail', 'shares_detail').

Extending: append the later filings to SRC, PRINTS, GUIDES, ORDERS and TEN_K and keep every earlier entry as it is.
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
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "EMR.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
SPLIT = "2006-12-12"
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "EM1": ("0000032604-99-000014", "tenk", "FY1999 Form 10-K", "rule T's FY1998 margin changes"),
    "EM2": ("0000032604-01-500018", "tenk", "FY2000 Form 10-K/A (Amendment No. 1)", "FY1998 diluted shares; rule T's FY1999 margin changes and FY2000 underlying sales growth"),
    "EM3": ("0000032604-01-500032", "tenk", "FY2001 Form 10-K", "FY1999 diluted shares; FY2001 EPS without the repositioning charge; rule T's FY1998 sales and EPS and FY2000 margin changes"),
    "EM4": ("0000032604-02-000022", "tenk", "FY2002 Form 10-K", "FY1998 net sales and EPS; FY2000 diluted shares; rule T's FY1999 sales and FY2001 margin changes"),
    "EM5": ("0000032604-03-000015", "tenk", "FY2003 Form 10-K", "FY1999 net sales and EPS; FY2001 diluted shares; rule T's FY2000 sales and FY2002 changes"),
    "EM6": ("0000032604-04-000033", "tenk", "FY2004 Form 10-K", "FY2000 net sales and EPS; FY2002 diluted shares; rule T's FY2001 sales and FY2003 changes"),
    "EM7": ("0001193125-05-230745", "tenk", "FY2005 Form 10-K", "FY2001 net sales and EPS; FY2003 diluted shares; rule T's FY2002 sales and FY2004 changes"),
    "EM8": ("0000950138-05-001061", "eightk", "Q4 and full-year FY2005 results (8-K)", "FY2005 EPS without the tax on repatriated earnings"),
    "EM9": ("0001193125-06-239412", "tenk", "FY2006 Form 10-K", "FY2002 net sales and EPS; FY2004 diluted shares; rule T's FY2003 sales and FY2005-FY2006 changes"),
    "EM10": ("0000950138-07-000626", "eightk", "Q3 FY2007 results (8-K)", "the Q3 FY2007 print"),
    "EM11": ("0000950138-07-000881", "eightk", "Q4 and full-year FY2007 results (8-K)", "the Q4 FY2007 print, the FY2008 guide and the $0.30 dividend"),
    "EM12": ("0001144204-07-063041", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage: FY2003-FY2007; the business and risk sentences; the FY2008 outlook"),
    "EM13": ("0000950138-08-000071", "eightk", "Q1 FY2008 results (8-K)", "the Q1 FY2008 print and the FY2008 guide"),
    "EM14": ("0000950138-08-000336", "eightk", "Q2 FY2008 results (8-K)", "the Q2 FY2008 print and the FY2008 guide"),
    "EM15": ("0001144204-08-026482", "tenq", "Q2 FY2008 Form 10-Q", "FY2007 EPS from continuing operations without the European appliance motor and pump business"),
    "EM16": ("0000950138-08-000375", "eightk", "April 2008 orders and reclassified FY2007 results (8-K)", "FY2007 without the European appliance motor and pump business; the FY2008 guide reaffirmed; orders"),
    "EM17": ("0000950138-08-000543", "eightk", "Q3 FY2008 results (8-K)", "the Q3 FY2008 print and the FY2008 guide"),
    "EM18": ("0001144204-08-044085", "tenq", "Q3 FY2008 Form 10-Q", "the FY2008 underlying sales outlook"),
    "EM19": ("0000950138-08-000781", "eightk", "Q4 and full-year FY2008 results (8-K)", "the Q4 FY2008 print, the FY2008 figures and the $0.33 dividend"),
    "EM20": ("0000950138-08-000786", "eightk", "FY2009 outlook slides (8-K)", "the FY2009 guide"),
    "EM21": ("0001144204-08-066523", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage: FY2004-FY2008; the business and risk sentences; the FY2009 outlook"),
    "EM22": ("0000950138-09-000052", "eightk", "Q1 FY2009 results (8-K)", "the Q1 FY2009 print and the FY2009 guide"),
    "EM23": ("0000950138-09-000288", "eightk", "FY2009 outlook release (8-K)", "the FY2009 guide lowered"),
    "EM24": ("0000950138-09-000333", "eightk", "Q2 FY2009 results (8-K)", "the Q2 FY2009 print and the FY2009 guide"),
    "EM25": ("0000950138-09-000507", "eightk", "Q3 FY2009 results (8-K)", "the Q3 FY2009 print and the FY2009 guide"),
    "EM26": ("0000950103-09-002633", "eightk", "Avocent merger agreement (8-K)", "the agreed purchase of Avocent (display only)"),
    "EM27": ("0000950138-09-000712", "eightk", "Q4 and full-year FY2009 results (8-K)", "the Q4 FY2009 print, the FY2009 figures, the FY2010 guide and the $0.335 dividend"),
    "EM28": ("0001144204-09-061535", "tenk", "FY2009 Form 10-K", "the FY2009 history vintage: FY2005-FY2009; the business and risk sentences; the FY2010 outlook"),
}
# the monthly order 8-Ks (item 7.01): the source id, the accession and the month; EM16 carries April 2008's
ORDERS = [("EMO1", "0000950138-07-000967", "October 2007"), ("EMO2", "0000950138-07-001019", "November 2007"), ("EMO3", "0000950138-08-000165", "January 2008"),
          ("EMO4", "0000950138-08-000250", "February 2008"), ("EM16", None, "April 2008"), ("EMO5", "0000950138-08-000452", "May 2008"),
          ("EMO6", "0000950138-08-000648", "July 2008"), ("EMO7", "0000950138-08-000703", "August 2008"), ("EMO8", "0000950138-08-000910", "October 2008"),
          ("EMO9", "0000950138-08-000962", "November 2008"), ("EMO10", "0000950138-09-000155", "January 2009"), ("EMO11", "0000950138-09-000226", "February 2009"),
          ("EMO12", "0000950138-09-000360", "April 2009"), ("EMO13", "0000950138-09-000427", "May 2009"), ("EMO14", "0000950138-09-000540", "July 2009"),
          ("EMO15", "0000950138-09-000632", "August 2009"), ("EMO16", "0000950138-09-000774", "October 2009"), ("EMO17", "0000950138-09-000820", "November 2009")]
for sid, acc, month in ORDERS:
    if acc:
        SRC[sid] = (acc, "eightk", f"{month} orders (8-K)", "trailing three-month orders (display only)")
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(doc):
    """doc: a source id for the filing's main document (an 8-K's release where it has one), or id + 'x' for a 10-K's annual report exhibit."""
    if doc in TXT:
        return doc
    ex = doc.endswith("x")
    acc, folder = SRC[doc.rstrip("x")][:2]
    pats = {"tenk": ["EX-13__*", "EX-99__*"] if ex else ["10-K__*", "10-K_A__*"], "tenq": ["10-Q__*"], "eightk": ["EX-99.1__*", "8-K__*"]}[folder]
    fs = next(x for x in ([f for f in glob.glob(os.path.join(DIR, folder, acc, p)) if not f.endswith(".htm")] for p in pats) if x)
    assert len(fs) == 1, (doc, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[doc], TXT[doc], ROWS[doc] = fs[0], norm(t), t.splitlines()
    return doc


def need(doc, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(doc)
    assert norm(s) in TXT[doc], (doc, "not in the filing", s)
    c = CHECK.setdefault(FILE[doc], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").strip()
    if c in ("-", "–", "—", "−"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—", "−")


def sec(doc, start, nth=0, end=None):
    """The rows from the nth one matching 'start' (to the first later one matching 'end')."""
    load(doc)
    hits = [i for i, l in enumerate(ROWS[doc]) if re.search(start, norm(l))]
    assert len(hits) > nth or nth < 0, (doc, start, len(hits))
    a = hits[nth]
    b = next((i for i in range(a + 1, len(ROWS[doc])) if end and re.search(end, norm(ROWS[doc][i]))), len(ROWS[doc]))
    return doc, a, b


def row(s, label, n, after=None):
    """The first n numbers of the first row in the section whose first cell matches, after the row matching 'after'."""
    doc, a, b = s
    on = after is None
    for line in ROWS[doc][a:b]:
        if not on:
            on = re.search(after, norm(line)) is not None
            continue
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0]):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                need(doc, line)
                return [num(c) for c in v[:n]]
    raise SystemExit(f"{doc}: no row {label!r} with {n} numbers after {after!r}")


def trow(doc, label, n, after, nth=0):
    """The same in a plain-text filing: the numbers after the label on its line, in the nth block that 'after' opens."""
    s, a, b = sec(doc, after, nth)
    for line in ROWS[doc][a:b]:
        m = re.match(rf"\s*(?:{label})(?=[\s$.])", line)
        if m:
            v = re.findall(r"\(\s*[\d,.]+\s*\)|\d[\d,]*\.?\d*", line[m.end():])
            if len(v) >= n:
                need(doc, line)
                return [num(x) for x in v[:n]]
    raise SystemExit(f"{doc}: no line {label!r} after {after!r}")


def prices():
    c = retro_tool.chart("EMR")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): v["numerator"] / v["denominator"] for v in c["events"]["splits"].values()}
    assert sp == {"1997-03-11": 2.0, SPLIT: 2.0}, sp
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):          # before May 2002 EDGAR gives the filing date only
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Emerson Electric Co., {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/32604/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/32604/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
f_ = lambda sid: 2 if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
money = lambda v: f"{v:.2f}" if round(v, 2) == round(v, 4) else f"{v:.3f}"
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── Item 6 of the 10-Ks: five years of net sales and diluted EPS from continuing operations ──
FIVE = {}
TEN_K = {"EM3": 2001, "EM4": 2002, "EM5": 2003, "EM6": 2004, "EM7": 2005, "EM9": 2006, "EM12": 2007, "EM21": 2008, "EM28": 2009}
for sid, last in TEN_K.items():
    s = sec(sid, r"^Item 6\.(?: \|)? Selected Financial Data", 0, r"^Item 7\.")
    sales = row(s, "Net sales", 5)
    eps = row(s, r"(?:Earnings from continuing operations per common share \(diluted\)|Diluted earnings from continuing operations per common share|Diluted earnings per common share)", 5)
    ys = [last - i for i in range(5)] if sid == "EM3" else [last - 4 + i for i in range(5)]      # the FY2001 table runs from the latest year back
    FIVE[sid] = {y: dict(sales=sales[i], eps=eps[i]) for i, y in enumerate(ys)}
# average diluted shares: each annual report's earnings-per-share note, three years
SH = {}
for sid, last in (("EM2", 2000), ("EM3", 2001), ("EM4", 2002)):
    v = trow(sid + "x", r"Diluted\s*\.*", 3, r"share and diluted earnings per common share follow")
    SH[sid] = {last - i: v[i] for i in range(3)} if sid != "EM4" else {last - 2 + i: v[i] for i in range(3)}
for sid, last in (("EM5", 2003), ("EM6", 2004), ("EM7", 2005), ("EM9", 2006), ("EM12", 2007), ("EM21", 2008)):
    v = row(sec(sid + "x", r"^Basic earnings per common share consider only"), "Diluted", 3)
    SH[sid] = {last - 2 + i: v[i] for i in range(3)}
SH["EM28"] = dict(zip((2007, 2008, 2009), row(sec("EM28x", r"^Basic earnings per common share consider only"), "Diluted shares outstanding", 3)))

# the company's own figures without a one-off item (the ACN rule)
need("EM3x", "Excluding the repositioning charge, earnings were $1.3 billion and\nearnings per share were $3.01 in 2001")
need("EM7", "(a) Fiscal 2001 includes a charge of $260 million ($0.61 per share) of which $248 million ($0.58 per share) was reported in continuing operations, primarily for the disposition of facilities and exiting of product lines.")
need("EM8", "Earnings per Share of $3.55, up 19 percent excluding tax provision for earnings repatriation")
need("EM12", "(a) Fiscal 2005 includes a tax expense of $63 million ($0.07 per share) related to the one-time opportunity to repatriate foreign earnings under the American Jobs Creation Act of 2004.")
CO = {2001: ("EM3", 3.01, "without the $260M after-tax repositioning charge"), 2005: ("EM8", 3.55, "without the $63M tax on repatriated foreign earnings")}
ORDER = ["EM28", "EM21", "EM12", "EM9", "EM7", "EM6", "EM5", "EM4", "EM3"]
SHORD = ["EM28", "EM21", "EM12", "EM9", "EM7", "EM6", "EM5", "EM4", "EM3", "EM2"]


def history(sid):
    """The ten fiscal years to the 10-K's own, each from the latest 10-K published by then that reports it."""
    last = TEN_K[sid]
    tenks, shks = ORDER[ORDER.index(sid):], SHORD[SHORD.index(sid):]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, set()
    for y in range(last - 9, last + 1):
        k, c = next(s for s in tenks if y in FIVE[s]), next(s for s in shks if y in SH[s])
        d = FIVE[k][y]
        rev[str(y)], sh[str(y)] = r4(d["sales"] / 1000), r4(SH[c][y] * f_(c))
        ds[str(y)] = {"printed_m": SH[c][y], "source": c, "times": f_(c)}
        gaap = r4(d["eps"] / f_(k))
        if y in CO:
            o, v, w = CO[y]
            eps[str(y)] = r4(v / f_(o))
            de[str(y)] = {"printed": v, "source": o, "divided_by": f_(o), "gaap": gaap, "gaap_source": k, "basis": w + ", as the company published it"}
            src.add(o)
        else:
            eps[str(y)] = gaap
            de[str(y)] = {"printed": d["eps"], "source": k, "divided_by": f_(k), "gaap": gaap, "gaap_source": k, "basis": "GAAP"}
        src |= {k, c}
    return eps, rev, sh, de, ds, [sid] + sorted(src - {sid}, key=lambda s: int(s[2:]), reverse=True)


# one-off test (the AAPL FY2002 rule and its mirror): the largest items listed, after tax, against the year's income from continuing operations
need("EM5x", "Rationalization of operations and these costs totaled $277 ($187 after-tax), while gains from divestitures of businesses were $231 ($135 after-tax) in 2002.")
ONE_OFF = {"2001": ("EM5", -248, 1049, "the repositioning charge within continuing operations"), "2002": ("EM5", -187, 1076, "rationalization and related costs, against $135M of gains on divestitures"),
           "2005": ("EM7", -63, 1422, "the tax on repatriated foreign earnings")}
for y, (_, c, i, _) in ONE_OFF.items():
    assert 0.5 < i / (i - c) < 2, y

# ── rule T: annual changes FY1998-FY2007, each from the latest 10-K public on 2008-01-04 that reports both years ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("underlying", 1), ("eps", 1), ("sales", 1), ("op_margin", 10), ("pt_margin", 10))}
UND = {2000: ("EM2x", "Underlying sales grew over 7 percent excluding\nacquisitions, divestitures and currency exchange.", 7),
       2002: ("EM5x", "Underlying sales decreased 11 percent from 2001", -11),
       2003: ("EM6x", "Underlying sales decreased 1 percent from the prior year", -1),
       2004: ("EM7x", "with an underlying sales increase of 8 percent ($1,181 million)", 8),
       2005: ("EM7x", "with an underlying sales (which exclude acquisitions, divestitures and currency) increase of 6 percent ($895 million)", 6),
       2006: ("EM9x", "with an underlying sales (which exclude acquisitions, divestitures and foreign currency translation) increase of more than 12 percent ($2,119 million)", 12),
       2007: ("EM12x", "with an approximate 7 percent ($1,359 million) increase in underlying sales", 7)}
NR = {1998: ("EM1x", "modest\nunderlying sales growth"), 1999: ("EM2x", "modest underlying sales growth"), 2001: ("EM4x", "Underlying\nsales realized slight growth")}
for y, (doc, q, v) in UND.items():
    need(doc, q)
    RT["underlying"]["raw"][str(y)] = {"source": doc.rstrip("x"), "pct": v, "quote": norm(q)}
for y, (doc, q) in NR.items():
    need(doc, q)
RT["underlying"]["not_in_numbers"] = {str(y): {"source": d.rstrip("x"), "quote": norm(q)} for y, (d, q) in NR.items()}
E07 = history("EM12")[0]
E07 = {"1997": r4(FIVE["EM3"][1997]["eps"] / 2), **E07}
for y in range(1998, 2008):
    k = next(s for s in ORDER[ORDER.index("EM12"):] if y in FIVE[s] and y - 1 in FIVE[s])
    RT["sales"]["raw"][str(y)] = {"source": k, "x": [FIVE[k][y - 1]["sales"], FIVE[k][y]["sales"]]}
    RT["eps"]["raw"][str(y)] = {"source": "the FY2007 vintage" + (" and EM3" if y == 1998 else ""), "x": [E07[str(y - 1)], E07[str(y)]]}
STM = {}
T_ = r"^\s*Net sales\s+\$\s*1[0-9],[0-9]{3}(?:\.[0-9])?\s+1[0-9],[0-9]{3}"
for sid, last, desc in (("EM1", 1999, True), ("EM2", 2000, True), ("EM3", 2001, True), ("EM4", 2002, False)):
    d = sid + "x"
    sx = lambda lab, n=3: trow(d, lab, n, T_)
    s0, c0, g0 = sx("Net sales"), sx("Cost of sales"), sx("Selling, general and administrative expenses")
    i0, o0 = sx("Interest expense(?:, net)?"), sx("Other deductions, net")
    for i in range(3):
        STM.setdefault(sid, {})[last - i if desc else last - 2 + i] = (s0[i], c0[i], g0[i], round(s0[i] - c0[i] - g0[i] - i0[i] - o0[i], 1))
    pt = [STM[sid][y][3] for y in sorted(STM[sid], reverse=desc)]
    if sid != "EM4":                                       # the FY2002 statement's pre-tax line is split over two lines; its sum is asserted below
        assert pt == trow(d, "Income before income taxes", 3, T_), (sid, pt)
    else:
        assert pt == [2178.0, 1589.0, 1565.0] and trow(d, r"\s*Income before income taxes \.*", 3, r"Income before income taxes consists") == pt, pt
STAT = r"^Net sales \| [\d,]+ \| [\d,]+ \| [\d,]+$"
PTL = r"(?:Earnings from continuing operations before income taxes|Earnings before income taxes)"
for sid, last in (("EM5", 2003), ("EM6", 2004), ("EM7", 2005), ("EM9", 2006), ("EM12", 2007), ("EM21", 2008), ("EM28", 2009)):
    s = sec(sid + "x", STAT)
    g = lambda lab: row((s[0], s[1], s[1] + 16), lab, 3)
    s0, c0, g0, o0, i0, p0 = g("Net sales"), g("Cost of sales"), g("Selling, general and administrative expenses"), g("Other deductions, net"), g(r"Interest expense.*"), g(PTL)
    for i in range(3):
        assert abs(s0[i] - c0[i] - g0[i] - o0[i] - i0[i] - p0[i]) <= 1, (sid, i)
        STM.setdefault(sid, {})[last - 2 + i] = (s0[i], c0[i], g0[i], p0[i])
for y in range(1998, 2008):
    k = next(s for s in ["EM12", "EM9", "EM7", "EM6", "EM5", "EM4", "EM3", "EM2", "EM1"] if y in STM[s] and y - 1 in STM[s])
    a, b = STM[k][y - 1], STM[k][y]
    RT["op_margin"]["raw"][str(y)] = {"source": k, "x": [round(a[0] - a[1] - a[2], 1), round(b[0] - b[1] - b[2], 1)], "s": [a[0], b[0]]}
    RT["pt_margin"]["raw"][str(y)] = {"source": k, "x": [a[3], b[3]], "s": [a[0], b[0]]}
for k, t in RT.items():
    for y, r in t["raw"].items():
        x = r.get("x")
        t["values"][y] = float(r["pct"]) if "pct" in r else round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints ──
SEGS = ["Process Management", "Industrial Automation", "Network Power", "Climate Technologies", "Appliance and Tools"]
UQ = {   # underlying sales growth of the quarter, as the release states it
    "EM10": ("For the quarter, underlying sales increased 9 percent", 9), "EM11": ("The Company achieved underlying sales growth in the quarter of 7 percent", 7),
    "EM13": ("This sales increase included 7 percent growth in underlying sales", 7), "EM14": ("Underlying sales increased 6 percent in the quarter", 6),
    "EM17": ("For the quarter, underlying sales increased 7 percent", 7), "EM19": ("Underlying sales in the quarter grew 7 percent", 7),
    "EM22": ("This includes underlying sales (which exclude acquisitions, divestitures and foreign currency translation) that were essentially flat", 0),
    "EM24": ("Underlying sales (which exclude acquisitions, divestitures and foreign currency translation) decreased 11 percent in the quarter", -11),
    "EM25": ("Underlying sales in the quarter declined 19 percent", -19), "EM27": ("Underlying sales in the quarter declined 20 percent", -20)}
OUTLOOK = {   # the release's own sentence on its markets or on what comes next
    "EM10": "The consumer exposures in this segment, primarily related to big box retailers and residential construction, were soft and led to the negative underlying sales growth.",
    "EM11": "Order trends for Emerson’s businesses continue to track expectations and the Company has positive momentum heading into fiscal 2008.",
    "EM13": "Sales were strong globally, driven primarily by increased energy sector demand and increased market penetration.",
    "EM14": "Weakness in consumer spending and residential investment continued to contribute to the negative underlying sales growth.",
    "EM17": "Weakness in the consumer-related businesses continued to dampen overall segment growth.",
    "EM19": "While the year ahead will present significant challenges and uncertainty, we are confident the diversity of our business portfolio, innovative technologies and services, our balanced global position, strong balance sheet and an incredibly talented and committed team of employees will help us outperform in a difficult environment.",
    "EM22": "Cost reduction initiatives and restructuring benefits mitigated deterioration of the operating profit margin in a challenging environment of increased commodity inflation and volume deleverage.",
    "EM24": "“The global recession has significantly reduced demand across all of our business segments.",
    "EM25": "The bottom of the global economic recession is forming and we expect to see the bottom in the global GFI (gross fixed investment) decline in our fourth fiscal quarter, but we do not expect to see any significant recovery until late 2010.",
    "EM27": "We are well positioned for economic recovery, but the shape and speed of the recovery remains unknown and we expect weakness to continue in the near-term."}
PRINTS = [("Q3 FY07", "EM10"), ("Q4 FY07", "EM11"), ("Q1 FY08", "EM13"), ("Q2 FY08", "EM14"), ("Q3 FY08", "EM17"), ("Q4 FY08", "EM19"), ("Q1 FY09", "EM22"),
          ("Q2 FY09", "EM24"), ("Q3 FY09", "EM25"), ("Q4 FY09", "EM27")]
QEND = {1: "December 31", 2: "March 31", 3: "June 30", 4: "September 30"}
SPAN = {1: "three", 2: "six", 3: "nine", 4: "twelve"}
SAL, SGA, OTH, INT = "Net sales", "SG&A expenses", "Other deductions, net", "Interest expense, net"
EPL = (r"(?:Earnings from continuing operations|Diluted earnings per common share)", r"^Diluted (?:avg\. shares|earnings per common share)")
m = lambda x, s: x / s * 100


def statement(doc, nth):
    """The nth table of operating results of a release: this period first, then the year-ago one."""
    s = sec(doc, r"^Net sales \| [\d,]+ \| [\d,]+ \| ", nth)
    s = (s[0], s[1], s[1] + 22)
    g = lambda lab, after=None: row(s, lab, 2, after)[::-1]
    d = dict(sales=g(SAL), cogs=g("Cost of sales"), sga=g(SGA), oth=g(OTH), int=g(INT), pt=g(PTL), tax=g("Income taxes"), sh=g(r"Diluted avg\. shares outstanding(?: \(millions\))?"),
             eps=g(EPL[0], r"^Diluted avg\. shares"))
    for i in (0, 1):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["oth"][i] - d["int"][i] - d["pt"][i]) <= 1, (doc, nth, i)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] for i in (0, 1)]
    return d


def segments(doc, nth):
    s = sec(doc, r"^Process Management \| [\d,]+ \| [\d,]+$", nth)
    s = (s[0], s[1], s[1] + 9)
    g = {n: row(s, n, 2)[::-1] for n in SEGS}
    return g, row(s, "Eliminations", 2)[::-1]


out, by = [], {}
for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    d = statement(sid, 0)
    sg, el = segments(sid, 0)
    assert all(abs(sum(v[i] for v in sg.values()) + el[i] - d["sales"][i]) <= 1 for i in (0, 1)), (sid, "segments")
    need(sid, UQ[sid][0]), need(sid, OUTLOOK[sid])
    rat = row(sec(sid, r"^Other deductions, net$"), "Rationalization of operations", 2)[::-1]
    gains = [abs(x) for x in row(sec(sid, r"^Other deductions, net$"), r"Gains(?:, net)?", 2)[::-1]]
    b = sec(sid, r"^CONSOLIDATED BALANCE SHEETS$")
    cash, std, ltd = (row(b, x, 2)[1] for x in ("Cash and equivalents", "Short-term borrowings and current maturities of long-term debt", "Long-term debt"))
    cf = sec(sid, r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$")
    cx, bb = (abs(row(cf, x, 2)[1]) for x in ("Capital expenditures", "Purchases of treasury stock"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["underlying_pct"] = UQ[sid][1]
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i], d["sales"][i]) for i in (0, 1)]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "underlying_pct": UQ[sid][1], "underlying_quote": UQ[sid][0],
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": d["eps"][0], "eps_q_prior": d["eps"][1], "eps_pct": pct(d["eps"][1], d["eps"][0]),
         "segments_note": ", ".join(f"{n} {pct(v[1], v[0]):+.1f}%" for n, v in sg.items()),
         "items_note": f"rationalization of operations ${rat[0]:.0f}M vs ${rat[1]:.0f}M; gains in other deductions ${gains[0]:.0f}M vs ${gains[1]:.0f}M",
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + ltd - cash, "net_debt_date": f"{QEND[q]}, {fy - (q == 1)}",
         "capex_note": f"${cx:,.0f}M in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}", "buyback_note": f"${bb:,.0f}M of shares bought in the {SPAN[q]} months to {QEND[q]}, {fy - (q == 1)}",
         "outlook": OUTLOOK[sid], "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by.get(f"Q{q} FY{(fy - 1) % 100:02d}")
    if ago and qn not in ("Q3 FY08", "Q4 FY08", "Q1 FY09"):       # those year-ago quarters are recast (checked below)
        assert ago["raw"]["sales"] == d["sales"][1] and ago["raw"]["pt"] == d["pt"][1] and ago["eps_q"] == d["eps"][1], (qn, "year-ago")
    if q == 4:
        a = statement(sid, 1)
        ag, ae = segments(sid, 3)
        assert all(abs(sum(v[i] for v in ag.values()) + ae[i] - a["sales"][i]) <= 1 for i in (0, 1)), (sid, "full-year segments")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a["eps"][0], "revenue_usd_b": r4(a["sales"][0] / 1000), "diluted_shares_m": a["sh"][0],
                          "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0], a["sales"][0]), 2), "pretax_margin_note": f"earnings from continuing operations before income taxes, ${a['pt'][0]:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(a["tax"][0] / a["pt"][0]), "tax_note": f"${a['tax'][0]:,.0f}M on the same earnings",
                          "groups": [[n, v[0], pct(v[1], v[0])] for n, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment sales before eliminations, $M ({sid})"}
    by[qn] = p
    out.append(p)
# the operating and pre-tax margins the releases print, one decimal
for sid, qn, a, b in (("EM10", "Q3 FY07", 16.1, 14.0), ("EM11", "Q4 FY07", 16.6, 14.8), ("EM14", "Q2 FY08", 16.4, 14.5), ("EM17", "Q3 FY08", 16.6, 14.4), ("EM19", "Q4 FY08", 17.5, 14.9),
                      ("EM22", "Q1 FY09", 14.8, 12.3), ("EM24", "Q2 FY09", 14.1, 10.8), ("EM25", "Q3 FY09", 14.7, 10.7), ("EM27", "Q4 FY09", None, 12.3)):
    assert (a is None or abs(by[qn]["op_margin"] - a) < 0.051) and abs(by[qn]["pt_margin"] - b) < 0.051, (qn, by[qn]["op_margin"], by[qn]["pt_margin"])

# ── recasts between the 10-Ks: FY2007 without the European appliance motor and pump business ──
s = sec("EM16", r"^Q1 \| Q2 \| Q3 \| Q4 \| Total \| Q1$")
g = lambda lab: row(s, lab, 6)
r_ = {k: g(v) for k, v in dict(sales=SAL, cogs="Cost of sales", sga=SGA, pt=PTL, tax="Income taxes", eps=r"Diluted EPS - continuing operations").items()}
for i, qn in ((2, "Q3 FY08"), (3, "Q4 FY08"), (5, "Q1 FY09")):
    x = by[qn]["raw"]
    assert all(abs(x[k + "_prior"] - r_[k][i]) <= (0.011 if k == "eps" else 1) for k in ("sales", "cogs", "sga", "pt")) and x["eps_prior"] == r_["eps"][i], (qn, "recast year-ago quarter")
need("EM15", "the Company expects to generate 2008 earnings per share from continuing operations of $3.00 to $3.10 compared with $2.65 per share in fiscal 2007.")
assert r_["eps"][4] == 2.65
S07, OP07 = r_["sales"][4], r_["sales"][4] - r_["cogs"][4] - r_["sga"][4]
WB = "without the European appliance motor and pump business"
RECASTS = [{"published": pub("EM15"), "source": "EM15", "fy": 2007, "eps_normalized": 2.65, "note": f"2007 $2.65 {WB}, from the Q2 FY2008 10-Q"},
           {"published": pub("EM16"), "source": "EM16", "fy": 2007, "revenue_usd_b": r4(S07 / 1000), "note": f"2007 net sales {WB}, from the 8-K of 2008-05-20",
            "vintage": {"prev_fy_sales_growth": None, "prev_fy_op_margin": round(m(OP07, S07), 2), "prev_fy_pretax_margin": round(m(r_["pt"][4], S07), 2),
                        "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes, ${r_['pt'][4]:,.0f}M on ${S07:,.0f}M of net sales, {WB}",
                        "tax_rate": r4(r_["tax"][4] / r_["pt"][4]), "tax_note": f"${r_['tax'][4]:,.0f}M on the same earnings (EM16)"}}]
del RECASTS[1]["vintage"]["prev_fy_sales_growth"]             # the 8-K gives no FY2006 on this basis: the 10-K's growth stands

# ── guides for the fiscal year ──
def guide(sid, fy, doc, quotes, **k):
    return {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


OP07A = STM["EM12"][2007][0] - STM["EM12"][2007][1] - STM["EM12"][2007][2]
B07A = [round(m(OP07A, STM["EM12"][2007][0]), 2), f"FY07's as the release prints it, ${OP07A:,.0f}M on ${STM['EM12'][2007][0]:,.0f}M"]
B07B = [round(m(OP07, S07), 2), f"FY07's {WB}, ${OP07:,.0f}M on ${S07:,.0f}M"]
o8 = STM["EM21"][2008]
B08 = [round(m(o8[0] - o8[1] - o8[2], o8[0]), 2), f"FY08's, ${o8[0] - o8[1] - o8[2]:,.0f}M on ${o8[0]:,.0f}M"]
assert (round(B07A[0], 1), round(B07B[0], 1), round(B08[0], 1)) == (15.6, 15.8, 16.5)
growth = lambda lo, hi, base: [r4(base * (1 + lo / 100)), r4(base * (1 + hi / 100))]
G_10_15 = growth(10, 15, 2.66)
GUIDES = [
    guide("EM11", 2008, "Q4 FY07 release", ["Underlying sales growth for fiscal 2008 is expected to be in the range of 5 to 7 percent and reported sales growth is expected to be in the range of 7 to 10 percent.",
          "the Company expects to generate 2008 earnings per share growth in the range of 10 to 15 percent above the $2.66 per share earned in 2007."],
          eps_guide=G_10_15, eps_note="10 to 15 percent above FY07's $2.66", underlying=[5, 7], reported=[7, 10]),
    guide("EM12", 2008, "FY2007 10-K", ["Underlying sales growth for fiscal 2008 is expected to be in the range of 5 percent to 7 percent", "Reported sales growth is expected to be in the range of 7 percent to 10 percent.",
          "the Company expects to generate 2008 earnings per share growth in the range of 10 percent to 15 percent above the $2.66 per share earned in fiscal 2007."],
          eps_guide=G_10_15, eps_note="10 to 15 percent above FY07's $2.66", underlying=[5, 7], reported=[7, 10]),
    guide("EM13", 2008, "Q1 FY08 release", ["Emerson expects full year earnings per share from continuing operations in the range of $2.95 to $3.05", "underlying sales growth in the range of 5 percent to 7 percent, reported sales growth in the range of 9 percent to 11 percent, and operating profit margin improvement of 40 to 60 basis points.",
          "Operating Profit Margin % (Non-GAAP) | 15.6% | 16.0% - 16.2% | 0.4% - 0.6%"],
          eps_guide=[2.95, 3.05], eps_note="continuing operations", underlying=[5, 7], reported=[9, 11], op_margin=[16.0, 16.2], op_margin_base=B07A),
    guide("EM14", 2008, "Q2 FY08 release", ["The company now expects earnings per share from continuing operations in the range of $3.00-$3.10.", "Emerson still expects full year underlying sales growth in the range of 5 to 7 percent and reported sales of approximately $25 billion, an increase of 11 to 13 percent over fiscal year 2007 sales of $22.1 billion, excluding discontinued operations."],
          eps_guide=[3.00, 3.10], eps_note="continuing operations", underlying=[5, 7], reported=[11, 13]),
    guide("EM16", 2008, "8-K of 2008-05-20", ["Mr. Farr will reaffirm that the Company expects sales growth in the range of 11% to 13% or approximately $25 billion and earnings per share from continuing operations in the range of $3.00 to $3.10."],
          eps_guide=[3.00, 3.10], eps_note="continuing operations", reported=[11, 13]),
    guide("EM17", 2008, "Q3 FY08 release", ["Emerson now expects full year earnings per share from continuing operations in the range of $3.05 to $3.10.", "Reported sales are still expected to be approximately $25 billion, an increase of 11 to 13 percent over fiscal year 2007 sales of $22.1 billion, excluding discontinued operations.",
          "The Company expects operating profit margin for the year to be in the range of 16.2 to 16.4 percent"],
          eps_guide=[3.05, 3.10], eps_note="continuing operations", reported=[11, 13], op_margin=[16.2, 16.4], op_margin_base=B07B),
    guide("EM18", 2008, "Q3 FY08 10-Q", ["underlying sales growth for fiscal 2008 is expected to be approximately 6 percent"], underlying=[6, 6]),
    guide("EM20", 2009, "8-K of 2008-11-04", ["EPS (continuing operations) +17% $3.11 $2.80 to $3.20", "Underlying* sales growth: -4% to +4%", "Operating Margin* +70 basis 16.5% 16.0 – 16.6%", "(5) to 3%"],
          eps_guide=[2.80, 3.20], eps_note="continuing operations", underlying=[-4, 4], reported=[-5, 3], op_margin=[16.0, 16.6], op_margin_base=B08),
    guide("EM21", 2009, "FY2008 10-K", ["Reported sales are forecast to be in the range of $23.5 billion to $25.5 billion, or negative 5 percent to positive 3 percent compared to 2008 sales of $24.8 billion.", "Underlying sales growth is expected to be in the range of negative 4 percent to positive 4 percent",
          "the Company forecasts 2009 earnings per share in the range of $2.80 to $3.20."], eps_guide=[2.80, 3.20], eps_note="full-year earnings per share", underlying=[-4, 4], reported=[-5, 3]),
    guide("EM22", 2009, "Q1 FY09 release", ["Emerson expects full year earnings per share in the range of $2.70 to $2.95. This estimate is based on an anticipated underlying sales decline in the range of 3 percent to 6 percent.", "resulting in a reported sales decline in the range of 5 percent to 8 percent, or $23 to $23.7 billion.",
          "Operating profit margin and pre-tax margin are expected to be in the range of 15.9 to 16.4 percent and 13.0 to 13.8 percent respectively."],
          eps_guide=[2.70, 2.95], eps_note="full-year earnings per share", underlying=[-6, -3], reported=[-8, -5], op_margin=[15.9, 16.4], op_margin_base=B08),
    guide("EM23", 2009, "8-K of 2009-04-07", ["Emerson expects full year earnings per share in the range of $2.40 to $2.60, with underlying sales", "declining by approximately 9 to 11 percent from 2008 levels.", "resulting in a net sales decline in the range of 13 to 15 percent, or $21.0 to $21.7 billion.",
          "Operating profit margin and pre-tax margin for fiscal 2009 are expected to be in the range of 15.7 to 16.0 percent and 12.6 to 13.2 percent respectively."],
          eps_guide=[2.40, 2.60], eps_note="full-year earnings per share", underlying=[-11, -9], reported=[-15, -13], op_margin=[15.7, 16.0], op_margin_base=B08),
    guide("EM24", 2009, "Q2 FY09 release", ["Emerson still expects underlying sales to decline 9 to 11 percent from 2008 levels", "The full-year earnings per share target remains $2.40 to $2.60. Operating profit margin and pretax margin are still expected to be in the range of 15.7 to 16.0 percent and 12.6 to 13.2 percent respectively."],
          eps_guide=[2.40, 2.60], eps_note="full-year earnings per share", underlying=[-11, -9], reported=[-15, -13], op_margin=[15.7, 16.0], op_margin_base=B08),
    guide("EM25", 2009, "Q3 FY09 release", ["Emerson expects full year earnings per share in the range of $2.20-$2.30. Underlying sales are expected to decline 12 to 13 percent from 2008 levels", "resulting in a net sales decline in the range of 15 to 16 percent to $20.8 to $21.1 billion."],
          eps_guide=[2.20, 2.30], eps_note="full-year earnings per share", underlying=[-13, -12], reported=[-16, -15]),
    guide("EM27", 2010, "Q4 FY09 release", ["Underlying sales for fiscal 2010 are expected to be down 5 to 7 percent. First quarter underlying sales are expected to be down 17 to 20 percent. Operating profit margin for fiscal year 2010 is expected to be flat to slightly down.",
          "Consolidated Sales | -12 to -15% | +2 to -2%"], underlying=[-7, -5], reported=[-2, 2], q_underlying={"quarter": "Q1 FY10", "pct": [-20, -17]}, margin_words="flat to slightly down"),
    guide("EM28", 2010, "FY2009 10-K", ["Underlying sales for fiscal year 2010 are expected to decline in the range of negative 5 percent to negative 7 percent", "Reported sales for the year are forecast to be in the range of positive 2 percent to negative 2 percent compared with 2009 sales of $20.9 billion. The Company also expects the operating profit margin to be flat to slightly down for the full year."],
          underlying=[-7, -5], reported=[-2, 2], margin_words="flat to slightly down"),
]

# ── the monthly orders and the agreed purchase of Avocent: display only ──
NOTES = []
for sid, _, month in ORDERS:
    s = sec(sid, r"^Total Emerson \| ")
    line = need(sid, ROWS[sid][s[1]].strip())
    hd = norm(ROWS[sid][next(i for i in range(s[1], 0, -1) if ROWS[sid][i].startswith("Process Management |")) - 1])
    mon, yy = month.split()
    last = [x.strip() for x in hd.split("|")][-1]
    assert last.startswith(mon[:3]) and last.endswith(yy[-2:]), (sid, hd)
    need(sid, f"{month} Order Comments:")
    cells = [c.strip() for c in line.split(" | ")]
    assert len(cells) == 4, (sid, line)
    NOTES.append({"published": pub(sid), "source": sid, "topic": "orders", "month": month, "total": cells[3].replace("–", "-"),
                  "text": f"Emerson's orders in the three months to {month}, currency included, against a year earlier (percent): {cells[3]}, after {cells[2]} the month before"})
NOTES.append({"published": pub("EM26"), "source": "EM26", "topic": "deal", "text": "The agreed purchase of Avocent",
              "quote": need("EM26", "Emerson agreed to acquire Avocent Corporation for approximately $1.2 billion in cash.")})

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": q, "quote": need(s, t), "note": f"${money(q)} a quarter, {w}"} for s, q, t, w in (
    ("EM11", 0.30, "the Board of Directors has voted to increase the quarterly cash dividend by 14 percent from twenty-six and one-quarter cents ($0.2625) to thirty cents ($0.30) per share of common stock.", "raised in November 2007"),
    ("EM19", 0.33, "The Board of Directors yesterday voted to increase the quarterly cash dividend by 10 percent from thirty cents ($0.30) to thirty-three cents ($0.33) per share of common stock.", "raised in November 2008"),
    ("EM27", 0.335, "The Board of Directors voted yesterday to increase the quarterly cash dividend from thirty-three cents ($0.33) to thirty-three and a half cents ($0.335) per share of common stock, an increase of 1.5 percent.", "raised in November 2009"))]

# ── vintages ──
BIZ = "Having expanded its product lines through internal growth and acquisition, Emerson today is designing and supplying product technology and delivering engineering services{} in a wide range of industrial, commercial and consumer markets around the world."
RISK = "Future downturns in any of the markets that we serve could adversely affect our overall sales and operating results."
RISK9 = "Segment revenues, operating results and cash flows have varied in the past and may be exposed to significant volatility from quarter to quarter in the future due to changes in general economic conditions, recessions or adverse conditions in the end markets we serve."
COMP = "Our businesses operate in markets that are highly competitive"
WHY = {"EM12": (BIZ.format(""), COMP, RISK), "EM21": (BIZ.format(""), COMP, RISK), "EM28": (BIZ.format(" and solutions"), None, RISK9)}
VINT = []
for sid in ("EM12", "EM21", "EM28"):
    y = TEN_K[sid]
    for doc in (sid, sid + "x"):
        assert not re.search(r"\bcyclical", TXT[load(doc)], re.I), (doc, "the word cyclical")
    eps, rev, sh, de, ds, srcs = history(sid)
    a, a0 = STM[sid][y], STM[sid][y - 1]
    ws = [need(sid, x).rstrip(".") for x in WHY[sid] if x]
    s = sec(sid + "x", r"^Process Management \| [\d,]+ \| [\d,]+ \| [\d,]+ \| [\d,]+ \| ", 0)
    s = (s[0], s[1], s[1] + 9)
    gr = {n: row(s, n, 3) for n in SEGS}
    el = row(s, r"Sales eliminations(?: ?/ ?Interest)?", 3)
    assert all(abs(sum(v[i] for v in gr.values()) + el[i] - STM[sid][y - 2 + i][0]) <= 1 for i in range(3)), (sid, "segments")
    stx = sec(sid + "x", STAT)
    tax = row((stx[0], stx[1], stx[1] + 16), r"Income taxes.*", 3)[2]
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": f"FY{y % 100:02d}", "company": "Emerson Electric Co.", "exchange": "NYSE", "symbol": "EMR",
                 "business_line": "industrial technology (Process Management; Industrial Automation; Network Power; Climate Technologies; Appliance and Tools)",
                 "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
                 "normalization": "GAAP diluted EPS from continuing operations before the 2002 accounting change, but 2001 ($1.505, reported $1.22) and 2005 "
                                  f"($1.775, reported ${de['2005']['gaap']:.2f}) are the company's own figures without the repositioning charge and without the tax on repatriated earnings; "
                                  "figures printed before the 2-for-1 split of 2006-12-12 are halved",
                 "pe_window_start": None, "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ONE_OFF.items() if k in eps},
                 "prev_fy_sales_growth": pct(a0[0], a[0]), "prev_fy_op_margin": round(m(a[0] - a[1] - a[2], a[0]), 2), "prev_fy_pretax_margin": round(m(a[3], a[0]), 2),
                 "prev_fy_pretax_margin_note": f"earnings {'' if y == 2007 else 'from continuing operations '}before income taxes, ${a[3]:,.0f}M on ${a[0]:,.0f}M of net sales",
                 "tax_rate": r4(tax / a[3]), "tax_note": f"${tax:,.0f}M on the same earnings ({sid})",
                 "groups": [[n, v[2], pct(v[1], v[2])] for n, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment sales before eliminations, $M ({sid})",
                 "why": "DURABLE: the 10-K does not call its business cyclical. The business: '" + ws[0] + "'; " + (f"'{ws[1]}'; " if len(ws) > 2 else "") + f"the risk: '{ws[-1]}'"})
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][str(a["fy"])] == a[k], (p["quarter"], k, v[k][str(a["fy"])], a[k])
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], p["quarter"]
        ytd = [x for x in out if x["fy"] == a["fy"]]
        if a["fy"] == 2009:
            assert abs(sum(x["raw"]["sales"] for x in ytd) - a["revenue_usd_b"] * 1000) <= 2 and abs(sum(x["raw"]["pt"] for x in ytd) - 2417) <= 2, "the quarters add to the year"
assert VINT[1]["eps_normalized"]["2007"] == RECASTS[0]["eps_normalized"] and VINT[1]["revenue_usd_b"]["2007"] == RECASTS[1]["revenue_usd_b"], "FY2007 recast against the FY2008 10-K"

# ── prices: the fiscal quarters' highs and lows the 10-Ks print (closing prices), against Yahoo's; before the split, halved ──
pc, off_ = 0, []
Q_ = [("10-01", "12-31", -1), ("01-01", "03-31", 0), ("04-01", "06-30", 0), ("07-01", "09-30", 0)]
for sid, y in (("EM5", 2003), ("EM7", 2005), ("EM12", 2007), ("EM28", 2009)):
    sx = sec(sid + "x", r"^Common stock prices:?")
    hi, lo = row(sx, "High", 8), row(sx, "Low", 8)
    for i, (a, b, dy) in enumerate(Q_):
        for j, yy in ((0, y - 1), (1, y)):
            ds_ = [d for d in DAYS if f"{yy + dy}-{a}" <= d <= f"{yy + dy}-{b}"]
            for v, w in ((hi[2 * i + j] / f_(sid), max(PX[d][2] for d in ds_)), (lo[2 * i + j] / f_(sid), min(PX[d][2] for d in ds_))):
                pc += 1
                if abs(v / w - 1) > 0.002:
                    off_.append((yy, i + 1, round(v, 2), round(w, 2)))
print("price checks:", pc, "off by more than 0.2%:", off_)

facts = {
    "_doc": "Dated facts for the EMR retrospectives (Emerson Electric Co.). Generated by retro/generators/emr/gen_emr.py from the filings: do not edit by hand (retro/README.md, 'EMR').",
    "ticker": "EMR", "company": "Emerson Electric Co.", "sources": SOURCES,
    "rule_t": RT, "history_vintages": VINT, "recasts": RECASTS, "prints": out, "guides": GUIDES, "notes": NOTES, "dividends": DIV, "events": [], "company_names": [], "splits": [],
    "price_basis": ("Yahoo's EMR series is adjusted for the 2-for-1 splits of 1997-03-11 and 2006-12-12, both before every date built, so a close from 2006-12-12 is the price as traded; "
                    "it books no other factor")}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_emr.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {len(NOTES)} notes, {sum(map(len, CHECK.values()))} strings on the checklist")
