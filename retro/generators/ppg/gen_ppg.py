#!/usr/bin/env python3
"""
Generate retro/facts/PPG.json (PPG Industries, Inc., NYSE: PPG, CIK 79879) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/ppg/gen_ppg.py FILINGS_DIR [--check]

FILINGS_DIR is the edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 79879 DIR
    python3 retro/tools/edgar.py fetch 79879 DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 79879 DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
Every figure is read from its own row (a release's condensed statement of operations and business segment information, a 10-K's
statement of income, selected financial data, earnings-per-share note, segment note, cash flow statement and balance sheet), every
rate is computed, every quoted sentence is asserted present in its own filing, and DIR/checklist.json is written for
retro/tools/verbatim.py. The FY1998-FY2001 annual reports (exhibit 13) are plain text, read on whitespace-collapsed text without the
table rules. Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next
trading day (PPG's own price series); before 2003 EDGAR gives the filing date only. --check compares the output with the committed
fact sheet.

Later ranges extend this file: add their 10-Ks to VINTAGES, their releases to REL and their 10-Qs to TENQ, keeping every source id
already given (PP1-PP32) so the 2008-2009 facts stay byte for byte.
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
OUT = os.path.join(ROOT, "retro", "facts", "PPG.json")
ET = ZoneInfo("America/New_York")
CIK = "79879"
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("PPG")
_q = _c["indicators"]["quote"][0]
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
BARS = {_day(t): (h, l, c) for t, h, l, c in zip(_c["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
DAYS = sorted(BARS)
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):        # EDGAR gives the filing date only (before 2003)
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(p for p in glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


def text(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def tok(c):
    """One cell or token as a number (None for a dash); '$', '%' and thousands commas dropped, parentheses negative."""
    c = c.strip().replace("$", "").replace("%", "").replace(",", "").replace(" ", "")
    if c in ("-", "—", "–", ""):
        return None
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()"))
    return -v if neg else v


def cells(line):
    """A converted row's cells after the label, as numbers in place (None for a dash), text dropped (PPG's footnote markers sit in the
    label, and a cell '(7)' is a figure). A negative percent the converter split across two cells ('(4.9 | ) %') is joined first."""
    line = re.sub(r"\(([\d.,]+) \| \) ?%", r"(\1)%", line)
    out = []
    for c in line.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\$?\s*\(?\s*[\d,]+(\.\d+)?\s*\)?\s*%?", c) or c in ("-", "—", "–"):
            out.append(tok(c))
    return out


def rows(p, label):
    """Every row of a converted (.rows.txt) file whose first cell is exactly label and which holds figures: [(line, numbers)]."""
    return [(l, cells(l)) for l in text(p).split("\n") if "|" in l and l.split("|")[0].strip() == label and cells(l)]


def row(p, label, nth=0):
    rs = rows(p, label)
    assert len(rs) > nth, (p, label, nth)
    quote(p, rs[nth][0])
    return rs[nth][1]


def rowp(p, prefix, nth=0):
    """The nth row whose first cell starts with prefix (a label with a note reference that varies by filing)."""
    rs = [(l, cells(l)) for l in text(p).split("\n") if "|" in l and l.split("|")[0].strip().startswith(prefix) and cells(l)]
    assert len(rs) > nth, (p, prefix, nth)
    quote(p, rs[nth][0])
    return rs[nth][1]


NUMTOK = r"(?:\$\s*)?(?:\(?\d[\d,]*(?:\.\d+)?\)?|\.\d+|--)"
RULE = re.compile(r"^\s*(?:[-=]\s*)*[-=]{3,}\s*$")


def flat(p):
    """A plain-text exhibit's text: table rules dropped, whitespace collapsed."""
    return norm("\n".join(l for l in text(p).split("\n") if not RULE.match(l)))


def plain(p, label, nth=0):
    """The nth 'label' followed by its figures in a plain-text exhibit (FY1998-FY2001)."""
    ms = list(re.finditer(re.escape(label) + r"((?:\s+" + NUMTOK + r")+)", flat(p)))
    assert len(ms) > nth, (p, label, nth)
    PLAIN.setdefault(p, []).append(ms[nth].group(0))
    return [0.0 if x.replace("$", "").strip() == "--" else tok(x) for x in re.findall(NUMTOK, ms[nth].group(1))]


PLAIN = {}      # figures read from the plain-text exhibits (their rows are asserted by the pattern itself)
SRC = {}
FORMS = {"tenk": "tenk", "tenq": "tenq", "eightk": "eightk"}


def source(sid, sub, acc, title, supports):
    pub, filed = dated(acc)
    SRC[sid] = {"published": pub, "filed": filed, "title": title,
                "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return pub


# ── sources ──────────────────────────────────────────────────────────────────
TENK = {1998: ("PP1", "0000950132-99-000123"), 1999: ("PP2", "0000950132-00-000083"), 2000: ("PP3", "0000950132-01-000119"),
        2001: ("PP4", "0001021408-02-002741"), 2002: ("PP5", "0000927016-03-000839"), 2003: ("PP6", "0001193125-04-026989"),
        2004: ("PP7", "0001193125-05-031817"), 2005: ("PP8", "0001193125-06-033428"), 2006: ("PP9", "0001193125-07-036001"),
        2007: ("PP16", "0001193125-08-035206"), 2008: ("PP25", "0001193125-09-032796")}
K = lambda y: TENK[y][0]
WHAT_K = {1998: "statements of income 1996-1998, segment information, earnings-per-share note",
          1999: "statements of income 1997-1999, segment information, earnings-per-share note",
          2000: "statements of income 1998-2000 (net sales reclassified for freight, EITF 00-10), segments, EPS note and the EPS "
                "excluding charges of 1998 and 1999",
          2001: "statements of income 1999-2001, segments, EPS note, eleven-year digest",
          2002: "statements of income 2000-2002, segments, EPS note, EPS excluding non-recurring items 2000-2002, selected data",
          2003: "statements of income 2001-2003, segments, EPS note, selected data",
          2004: "statements of income 2002-2004, segments, EPS note, selected data",
          2005: "statements of income 2003-2005, segments, EPS note, selected data",
          2006: "statements of income 2004-2006, segments, EPS note, selected data, dividend, business description, risk factors",
          2007: "selected data and statements of income (automotive glass and fine chemicals discontinued), segments, business "
                "description, risk factors",
          2008: "selected data and statements of income (automotive glass back in continuing operations), segments, dividend, business "
                "description, risk factors"}
for y, (sid, acc) in TENK.items():
    source(sid, "tenk", acc, f"PPG Industries FY{y} {ALLROWS[acc][2]}", WHAT_K[y])


def kx(y, pat):
    return path("tenk", TENK[y][1], pat)


EX13 = {1998: "EX-13__7", 1999: "EX-13__3", 2000: "EX-13__0007.txt", 2001: "EX-13__dex13.txt"}
P13 = {y: kx(y, f) for y, f in EX13.items()}
P10 = {y: kx(y, "10-K__d10k.rows.txt") for y in range(2002, 2009)}
PSEL = {**{y: kx(y, "EX-99.2__dex992.rows.txt") for y in range(2002, 2007)}, **{y: kx(y, "EX-13.2__dex132.rows.txt") for y in (2007, 2008)}}

# quarterly releases: (source id, accession, quarter, fy, q, next print label)
REL = [("PP10", "0001193125-07-157673", "Q2 2007", 2007, 2, "Q3 2007 print (mid-October)"),
       ("PP12", "0001193125-07-220841", "Q3 2007", 2007, 3, "Q4 2007 print (mid-January)"),
       ("PP15", "0001193125-08-007756", "Q4 2007", 2007, 4, "Q1 2008 print (mid-April)"),
       ("PP17", "0001193125-08-083216", "Q1 2008", 2008, 1, "Q2 2008 print (mid-July)"),
       ("PP19", "0001193125-08-152405", "Q2 2008", 2008, 2, "Q3 2008 print (mid-October)"),
       ("PP21", "0001193125-08-211324", "Q3 2008", 2008, 3, "Q4 2008 print (mid-January)"),
       ("PP24", "0001193125-09-007163", "Q4 2008", 2008, 4, "Q1 2009 print (mid-April)"),
       ("PP27", "0001193125-09-080343", "Q1 2009", 2009, 1, "Q2 2009 print (mid-July)"),
       ("PP29", "0001193125-09-149821", "Q2 2009", 2009, 2, "Q3 2009 print (mid-October)"),
       ("PP31", "0001193125-09-208165", "Q3 2009", 2009, 3, "Q4 2009 print (mid-January)")]
for sid, acc, q, *_ in REL:
    source(sid, "eightk", acc, f"PPG Industries {q} earnings release (8-K Item 2.02, exhibit 99)",
           f"{q} statement of operations, business segment information, Regulation G reconciliation")
# the 10-Qs whose results discussion splits the quarter's sales change (the releases do not): (id, accession, quarter, sentence,
# total change, currency points)
TENQ = [("PP11", "0001193125-07-165246", "Q2 2007",
         ["Sales increased 12% for the second quarter of 2007 to $3,173 million compared to $2,824 million for the second quarter of 2006.",
          "The positive effects of foreign currency translation accounted for an increase of 2% while selling prices were essentially flat."],
         12, 2.0),
        ("PP13", "0001193125-07-228042", "Q3 2007",
         ["Sales for the third quarter of 2007 increased 13% to $2,823 million compared to $2,504 million for the third quarter of 2006.",
          "Sales related to acquisitions in our Performance and Applied coatings segment, higher volumes in all business segments and the "
          "positive effects of foreign currency translation each increased sales by 4%."], 13, 4.0),
        ("PP18", "0001193125-08-092618", "Q1 2008",
         ["Sales increased 41% for the first quarter of 2008 to $3,720 million compared to $2,632 million for the first quarter of 2007.",
          "Sales related to acquisitions accounted for an increase of 30% and the positive effects of foreign currency translation "
          "accounted for an increase of 6%."], 41, 6.0),
        ("PP20", "0001193125-08-158853", "Q2 2008",
         ["Sales increased 42% in the second quarter of 2008 to $4,474 million compared to $3,155 million for the second quarter of 2007.",
          "Sales related to acquisitions accounted for an increase of 32% and the positive effect of foreign currency translation "
          "accounted for an increase of 5%."], 42, 5.0),
        ("PP22", "0001193125-08-216731", "Q3 2008",
         ["Sales increased 37% in the third quarter of 2008 to $4,225 million compared to $3,073 million for the third quarter of 2007.",
          "The positive effect of foreign currency translation accounted for an increase of 2% while lower volumes decreased sales by 1%."],
         37, 2.0),
        ("PP28", "0001193125-09-088263", "Q1 2009",
         ["Sales decreased 30% for the first quarter of 2009 to $2,783 million compared to $3,962 million for the first quarter of 2008.",
          "weaker foreign currency accounted for a decrease of 7% and the absence of sales from the divested automotive glass and services "
          "business accounted for a decrease of 6%."], -30, -7.0),
        ("PP30", "0001193125-09-155628", "Q2 2009",
         ["Sales decreased 30% in the second quarter of 2009 to $3,115 million compared to $4,474 million for the second quarter of 2008.",
          "weaker foreign currency and the absence of sales from the divested automotive glass and services business each accounted for a "
          "decrease of 6%."], -30, -6.0),
        ("PP32", "0001193125-09-213623", "Q3 2009",
         ["Sales decreased 24% in the third quarter of 2009 to $3,225 million compared to $4,225 million for the third quarter of 2008.",
          "The remaining decrease of 7% was split equally between weaker foreign currency and lower selling prices, primarily in the "
          "Commodity Chemicals segment."], -24, -3.5)]
for sid, acc, q, *_ in TENQ:
    source(sid, "tenq", acc, f"PPG Industries {q} 10-Q", f"{q} results discussion: the currency effect on the quarter's sales" +
           ("; dividends per common share $0.52" if q == "Q3 2007" else ""))
source("PP14", "eightk", "0001193125-07-233844", "PPG Industries 8-K of 2007-11-02 (Item 7.01): 2006 and its quarters recast",
       "FY2006 with the automotive glass and fine chemicals businesses as discontinued operations: sales, segments, income, EPS")
source("PP23", "eightk", "0000950152-08-010572", "PPG Industries 8-K of 2008-12-22 (Item 8.01, exhibit 99)", "Q4 2008 EPS range")
source("PP26", "eightk", "0000950152-09-002573", "PPG Industries 8-K of 2009-03-13 (Items 2.05 and 8.01, exhibit 99)",
       "Q1 2009 adjusted EPS range and the restructuring charge")
pub = lambda sid: SRC[sid]["published"]

# ── prices: the 10-Ks' quarterly high and low (as traded) against Yahoo's series times two (the 2015 split) ─────────────────────
CLOSE_CHECK = 0
for y, pat in ((2006, "EX-99.1__dex991.rows.txt"), (2007, "EX-13.1__dex131.rows.txt"), (2008, "EX-13.1__dex131.rows.txt")):
    p = kx(y, pat)
    for lab, a, b in (("March 31", "01-01", "03-31"), ("June 30", "04-01", "06-30"),
                      ("Sept. 30" if y == 2006 else "September 30", "07-01", "09-30"),
                      ("Dec. 31" if y == 2006 else "December 31", "10-01", "12-31")):
        v = row(p, lab)
        for k, yy in enumerate((y, y - 1)):
            dd = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
            hi, lo = 2 * max(BARS[d][0] for d in dd), 2 * min(BARS[d][1] for d in dd)
            assert abs(hi - v[2 * k]) < 0.35 and abs(lo - v[2 * k + 1]) < 0.35, (y, lab, yy, hi, lo, v)
            CLOSE_CHECK += 2

# ── annual figures, each statement of income by its own filing ───────────────
IS = {}          # IS[filing year][fiscal year] = (net sales, cost of sales, pre-tax)
for f in (1998, 1999, 2000, 2001):
    s, c, t = plain(P13[f], "Net sales"), plain(P13[f], "Cost of sales"), plain(P13[f], "Income before income taxes and minority interest")
    g = plain(P13[f], "Gross profit")
    for k in range(3):
        assert s[k] - c[k] == g[k], (f, k)
        IS.setdefault(f, {})[f - k] = (s[k], c[k], t[k])
for f in range(2002, 2009):
    p = P10[f]
    s, c = row(p, "Net sales"), rowp(p, "Cost of sales")
    lab = {2002: "(Loss) income before income taxes, minority interest and cumulative effect of accounting change",
           2003: "Income (loss) before income taxes, minority interest and cumulative effect of accounting change",
           2004: "Income (loss) before income taxes, minority interest and", 2005: "Income before income taxes, minority interest and",
           2006: "Income before income taxes and minority interest",
           2007: "Income from continuing operations before income taxes and minority interest",
           2008: "Income from continuing operations before income taxes and minority interest"}[f]
    t = rowp(p, lab)
    assert len(s) == len(c) == len(t) == 3, (f, s, c, t)
    for k in range(3):
        IS.setdefault(f, {})[f - k] = (s[k], c[k], t[k])
for f in range(1999, 2007):               # each year a later statement repeats agrees, but for the 2000 freight reclassification
    for y in (f - 1, f - 2):
        if y in IS.get(f - 1, {}) and f != 2000:
            assert IS[f][y] == IS[f - 1][y], (f, y, IS[f][y], IS[f - 1][y])
        if y in IS.get(f - 1, {}) and f == 2000:
            assert IS[f][y][0] - IS[f][y][1] == IS[f - 1][y][0] - IS[f - 1][y][1] and IS[f][y][2] == IS[f - 1][y][2], (f, y)

SEG = {}         # SEG[filing year][fiscal year] = (coatings, chemicals and optical, glass, total): net sales to external customers
for f in (1998, 1999, 2000, 2001):
    lab = "Net sales to external customers"
    for k in range(3):
        v = plain(P13[f], lab, k)
        assert len(v) == 5 and v[0] + v[1] + v[2] == v[4] == IS[f][f - k][0], (f, k, v)
        SEG.setdefault(f, {})[f - k] = (v[0], v[2], v[1], v[4])
for f in range(2002, 2009):
    for k in range(3):
        v = [x or 0.0 for x in row(P10[f], "Net sales to external customers", k)]
        if f <= 2005:                      # Coatings, Glass, Chemicals
            a = (v[0], v[2], v[1], v[4])
        elif f in (2006, 2007):            # two coatings segments, Optical and Specialty Materials, Commodity Chemicals, Glass
            a = (v[0] + v[1], v[2] + v[3], v[4], v[6])
        else:                              # with Architectural Coatings - EMEA
            a = (v[0] + v[1] + v[2], v[3] + v[4], v[5], v[7])
        assert sum(a[:3]) == a[3] == IS[f][f - k][0], (f, k, v)
        SEG.setdefault(f, {})[f - k] = a
# the chemicals signal's seam at the 2006 segment change: the old Chemicals segment is Optical and Specialty Materials plus Commodity
# Chemicals; the coatings and glass lines moved by $20-30 million
assert SEG[2005][2005][1] == SEG[2006][2005][1] and SEG[2005][2004][1] == SEG[2006][2004][1]
assert abs(SEG[2005][2005][0] - SEG[2006][2005][0]) < 30

SH = {}          # SH[filing year][fiscal year] = diluted average shares (the earnings-per-share note)
for f, lab in ((1999, "Adjusted common shares outstanding"), (2000, "Adjusted common shares outstanding"),
               (2001, "Adjusted weighted average common shares outstanding")):
    v = plain(P13[f], lab)
    SH[f] = {f - k: v[k] for k in range(3)}
for f in range(2002, 2009):
    v = rowp(P10[f], "Adjusted weighted average")
    SH[f] = {f - k: v[k] for k in range(3)}

# ── EPS before accounting changes (from 2003 in the FY2007 10-K on, from continuing operations), diluted ──
dig = plain(P13[2001], "assuming dilution", 2)             # the eleven-year digest's diluted row (2001 first)
assert dig[:5] == [2.29, 3.57, 3.23, 4.48, 3.94], dig
digs = plain(P13[2001], "Net sales", 2)
assert digs[:5] == [8169.0, 8629.0, 7995.0, 7751.0, 7631.0], digs
SEL = {}         # SEL[filing year][fiscal year] = (net sales, diluted EPS as the vintage uses it)
for f in range(2002, 2007):
    s = row(PSEL[f], "Net sales")
    order = [f - 4 + k for k in range(5)] if f in (2002, 2003) else [f - k for k in range(5)]
    SEL[f] = dict(zip(order, s))
for f in (2007, 2008):
    s, e = row(PSEL[f], "Net sales"), row(PSEL[f], "Income from continuing operations", 2)
    SEL[f] = {f - k: s[k] for k in range(5)}
    SEL[(f, "eps")] = {f - k: e[k] for k in range(5)}
e05 = row(P10[2005], "Income before cumulative effect of accounting change", 2)
assert e05 == [3.49, 3.95, 2.92], e05
e06 = rowp(P10[2006], "Earnings per common share - assuming dilution")
assert e06[:3] == [4.27, 3.49, 3.95], e06
# the company's figures excluding charges, from the latest filing that prints them (the ACN and SHW rule): 1998-2002
Q99 = quote(P13[2000].replace("EX-13__0007.txt", "EX-13__0007.txt"), "net income and earnings per share, diluted, for 1999 were $647 "
            "million and $3.68, respectively, compared to $738 million or $4.13, respectively, in 1998.")
x02 = row(P10[2002], "Net income, excluding non-recurring items", 0)
x01 = row(P10[2002], "Net income, excluding non-recurring items", 1)
assert x02 == [476.0, 2.80, 458.0, 2.71] and x01 == [458.0, 2.71, 658.0, 3.79], (x02, x01)
r02 = row(P10[2002], "Net (loss) income, as reported")
a02 = rowp(P10[2002], "Asbestos settlement, net (See Note 13)")
s02 = rowp(P10[2002], "Restructuring charge (See Note 2)")
assert r02[:2] == [-69.0, -0.41] and a02[:2] == [484.0, 2.85] and s02 == [52.0, 0.31, 71.0, 0.42], (r02, a02, s02)
assert r02[0] + a02[0] + s02[0] + 9 == 476
g02 = row(P10[2002], "(Loss) income before cumulative effect of accounting change", 2)
assert g02 == [-0.36, 2.29, 3.57], g02
GAAP0 = {1997: 3.94, 1998: 4.48, 1999: 3.23, 2000: 3.57, 2001: 2.29, 2002: -0.36, 2003: 2.92, 2004: 3.95, 2005: 3.49, 2006: 4.27}
NORM0 = {**GAAP0, 1998: 4.13, 1999: 3.68, 2000: 3.79, 2001: 2.71, 2002: 2.80}
EPS_SRC0 = {1997: K(2001), 1998: K(2000), 1999: K(2000), 2000: K(2002), 2001: K(2002), 2002: K(2002), 2003: K(2005), 2004: K(2006),
            2005: K(2006), 2006: K(2006)}
REV0 = {1997: digs[4], 1998: SEL[2002][1998], 1999: SEL[2003][1999], 2000: SEL[2004][2000], 2001: SEL[2005][2001],
        **{y: SEL[2006][y] for y in range(2002, 2007)}}
REV_SRC0 = {1997: K(2001), 1998: K(2002), 1999: K(2003), 2000: K(2004), 2001: K(2005), **{y: K(2006) for y in range(2002, 2007)}}
SH0 = {1997: SH[1999][1997], 1998: SH[2000][1998], 1999: SH[2001][1999], 2000: SH[2002][2000], 2001: SH[2003][2001],
       2002: SH[2004][2002], 2003: SH[2005][2003], **{y: SH[2006][y] for y in (2004, 2005, 2006)}}
SH_SRC0 = {1997: K(1999), 1998: K(2000), 1999: K(2001), 2000: K(2002), 2001: K(2003), 2002: K(2004), 2003: K(2005),
           **{y: K(2006) for y in (2004, 2005, 2006)}}


def over(base, new, lo):
    return {y: v for y, v in {**base, **new}.items() if y >= lo}


GAAP1 = over(GAAP0, SEL[(2007, "eps")], 1998)
NORM1 = over(NORM0, SEL[(2007, "eps")], 1998)
EPS_SRC1 = over(EPS_SRC0, {y: K(2007) for y in range(2003, 2008)}, 1998)
REV1, REV_SRC1 = over(REV0, SEL[2007], 1998), over(REV_SRC0, {y: K(2007) for y in range(2003, 2008)}, 1998)
SH1, SH_SRC1 = over(SH0, SH[2007], 1998), over(SH_SRC0, {y: K(2007) for y in (2005, 2006, 2007)}, 1998)
GAAP2 = over(GAAP1, SEL[(2008, "eps")], 1999)
NORM2 = over(NORM1, SEL[(2008, "eps")], 1999)
EPS_SRC2 = over(EPS_SRC1, {y: K(2008) for y in range(2004, 2009)}, 1999)
REV2, REV_SRC2 = over(REV1, SEL[2008], 1999), over(REV_SRC1, {y: K(2008) for y in range(2004, 2009)}, 1999)
SH2, SH_SRC2 = over(SH1, SH[2008], 1999), over(SH_SRC1, {y: K(2008) for y in (2006, 2007, 2008)}, 1999)
assert NORM1[2007] == 4.91 and NORM1[2006] == 3.92 and NORM2[2007] == 5.16 and NORM2[2008] == 3.25

# ── the one-off tests (the AAPL FY2002 test and its mirror), per share, after tax, on the items the filings list ──
rel_path = {q: path("eightk", acc, "EX-99__dex99.rows.txt") for _, acc, q, *_ in REL}
TEST = {"2002": {"eps": -0.36, "listed": round(a02[1] + s02[1], 2)}}
i06 = row(rel_path["Q4 2007"], "Adjusted Net Income", 3)
i07 = row(rel_path["Q4 2008"], "Adjusted Net Income", 1)
i08 = row(rel_path["Q4 2008"], "Adjusted Net Income", 0)
assert (i06[1], i07[1], i08[1]) == (4.80, 5.34, 4.59), (i06, i07, i08)
for y, e, adj in ((2006, 3.92, 4.80), (2007, 5.16, 5.34), (2008, 3.25, 4.59)):
    TEST[str(y)] = {"eps": e, "listed": round(adj - e, 2)}
    assert adj - e < e, (y, "a distorted year")            # reported EPS is over half the EPS without the listed items
for y in (1998, 1999, 2000, 2001):
    TEST[str(y)] = {"eps": GAAP0[y], "listed": round(NORM0[y] - GAAP0[y], 2)}
    assert abs(NORM0[y] - GAAP0[y]) < GAAP0[y] / 2
q05 = quote(P10[2005], "Net income in 2005 included aftertax charges of $117 million, or 68 cents a share, for legal settlements net of insurance")

# ── rule T over fiscal 1997-2006: each change from the latest 10-K public on 2008-01-04 whose tables report both years ──
RT = {k: {"raw": {}, "values": {}, "sources": {}} for k in ("coat", "gross_margin", "sales", "chem", "pretax_margin")}
for y in range(1997, 2007):
    f = {1997: 1998, 1998: 1999}.get(y, min(y + 1, 2006))
    (s1, c1, t1), (s0, c0, t0) = IS[f][y], IS[f][y - 1]
    g1, g0 = SEG[f][y], SEG[f][y - 1]
    raws = {"coat": {"sales_m": [g0[0], g1[0]]}, "chem": {"sales_m": [g0[1], g1[1]]}, "sales": {"sales_m": [s0, s1]},
            "gross_margin": {"sales_m": [s0, s1], "cost_of_sales_m": [c0, c1]}, "pretax_margin": {"sales_m": [s0, s1], "pretax_m": [t0, t1]}}
    for k, r in raws.items():
        a0, a1 = r["sales_m"]
        if k in ("coat", "chem", "sales"):
            v = round((a1 / a0 - 1) * 100, 2)
        elif k == "gross_margin":
            v = round(((a1 - c1) / a1 - (a0 - c0) / a0) * 10000, 1)
        else:
            v = round((t1 / a1 - t0 / a0) * 10000, 1)
        RT[k]["raw"][str(y)], RT[k]["values"][str(y)], RT[k]["sources"][str(y)] = r, v, K(f)


def thresholds(vals, unit):
    v = sorted(vals)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(v[0] + v[0] - med), "BASE": r(v[0]), "BULL": r(med), "XBULL": r(v[-1])}


for k, u in (("coat", 1), ("chem", 1), ("sales", 1), ("gross_margin", 10), ("pretax_margin", 10)):
    RT[k].update(unit=u, lower_is_better=False, thresholds=thresholds(RT[k]["values"].values(), u))
RT["coat"]["note"] = ("net sales to external customers of the coatings segments (Coatings to the FY2005 10-K; Industrial Coatings plus "
                      "Performance and Applied Coatings in the FY2006 10-K)")
RT["chem"]["note"] = ("net sales to external customers of the chemicals segments (Chemicals to the FY2005 10-K; Optical and Specialty "
                      "Materials plus Commodity Chemicals in the FY2006 10-K, the same total for 2004 and 2005)")
RT["gross_margin"]["note"] = "net sales less cost of sales (exclusive of depreciation and amortization, separate lines) over net sales"
RT["sales"]["note"] = "net sales, statements of income"
RT["pretax_margin"]["note"] = ("income before income taxes and minority interest over net sales, as reported: 2002's $(28) million "
                               "carries the $755 million asbestos settlement charge, for which no filing prints a pre-tax figure "
                               "without it")
assert rowp(P10[2002], "Asbestos settlement, net (See Notes 9 and 13)")[0] == 755
# ── vintages ─────────────────────────────────────────────────────────────────
S = lambda d: {str(y): v for y, v in d.items()}
QK = lambda y, s: f"'{quote(P10[y], s)}' (FY{y} 10-K)"
HIGHLY = ("However, the diversification of product lines and worldwide markets served tend to minimize the impact on PPG’s total sales and "
          "earnings {} changes in demand for a particular product line or in a particular geographic area.")
WHY = {
    2006: [QK(2006, "PPG Industries, Inc., incorporated in Pennsylvania in 1883, is comprised of five reportable business segments: Industrial "
                    "Coatings, Performance and Applied Coatings, Optical and Specialty Materials, Commodity Chemicals and Glass."),
           QK(2006, "Each of the business segments in which PPG is engaged is highly competitive. " + HIGHLY.format("of")),
           QK(2006, "Our operating results are significantly affected by the cost of raw materials and energy, including natural gas."),
           QK(2006, "The North American automotive industry continues to experience structural change, including the loss of U.S. market share by "
                    "General Motors, Ford and Daimler- Chrysler.")],
    2007: [QK(2007, "PPG Industries, Inc., incorporated in Pennsylvania in 1883, is comprised of five reportable business segments: Performance "
                    "Coatings, Industrial Coatings, Optical and Specialty Materials, Commodity Chemicals and Glass."),
           QK(2007, "Each of the business segments in which PPG is engaged is highly competitive. " + HIGHLY.format("from")),
           QK(2007, "On January 2, 2008, we completed the acquisition of SigmaKalon, a worldwide coatings producer based in Uithoorn, Netherlands. "
                    "The total cost of the transaction, including assumed debt, was approximately $3.2 billion."),
           QK(2007, "Overall demand for our products could be reduced as a direct result of an economic recession.")],
    2008: [QK(2008, "PPG Industries, Inc., incorporated in Pennsylvania in 1883, is comprised of six reportable business segments: Performance "
                    "Coatings, Industrial Coatings, Architectural Coatings – EMEA (Europe, Middle East and Africa), Optical and Specialty "
                    "Materials, Commodity Chemicals and Glass."),
           QK(2008, "Each of the business segments in which PPG is engaged is highly competitive. " + HIGHLY.format("from")),
           QK(2008, "The current U.S. and worldwide recession and credit crisis could have a continuing negative impact on our results of "
                    "operations and cash flows.")]}
for y in (2006, 2007, 2008):              # the MU and CAT rule: CYCLICAL needs the company's own words
    assert "cyclic" not in text(P10[y]).lower(), y

NORMTXT = ("diluted EPS before accounting changes, each year from the latest filing that reports it; 1998-2002 at the company's figures "
           "excluding charges and gains it calls non-recurring ($4.13, $3.68, $3.79, $2.71, $2.80; GAAP $4.48, $3.23, $3.57, $2.29 and "
           "$(0.36), 2002 after the $2.85 a share asbestos settlement charge), the ACN and SHW rule; from 2003 GAAP: the 'adjusted' figures "
           "of the releases also remove the asbestos settlement's change in value, booked in every year from 2002, so they do not exclude only "
           "one-offs and are shown only (the NKE FY2007 and PFE rule)")


def vint(y, pubsrc, norms, gaap, esrc, rev, rsrc, sh, ssrc, groups, extra_note, cash_lab, div):
    p = P10[y]
    s, c, t = IS[y][y]
    s0 = IS[y][y - 1][0]
    tax = rowp(p, "Income tax expense (See Note")[0]
    ocf = row(p, "Cash from operating activities – continuing operations" if y >= 2007 else "Cash from operating activities")[0]
    capex = -row(p, "Additions to property and investments")[0]
    cash = row(p, "Cash and cash equivalents")[0]
    bb3 = [r for r in rows(p, "Purchase of treasury stock") if len(r[1]) == 3]      # the cash flow row (the equity rows are longer)
    assert len(bb3) == 1, (y, bb3)
    quote(p, bb3[0][0])
    bb = -bb3[0][1][0]
    g, g0 = SEG[y][y], SEG[y][y - 1]
    fl = f"FY{y % 100:02d}"
    return {"published": pub(pubsrc), "sources": [], "company": "PPG Industries, Inc.", "exchange": "NYSE", "fy_label": fl,
            "business_line": "coatings, optical and specialty materials, commodity chemicals and glass",
            "eps_gaap": S(gaap), "eps_normalized": S(norms), "eps_sources": S(esrc), "revenue_usd_b": S({k: round(v / 1000, 3) for k, v in rev.items()}),
            "revenue_sources": S(rsrc), "revenue_label": "net sales", "diluted_shares_m": S(sh), "shares_sources": S(ssrc),
            "shares_note": "adjusted weighted average common shares outstanding, diluted, millions (the earnings-per-share notes)",
            "pe_window_start": None, "normalization": NORMTXT + extra_note, "margin_signal_name": "Pre-tax margin change",
            "prev_fy_pretax_margin": round(t / s * 100, 2),
            "prev_fy_pretax_margin_note": f"{fl} income before income taxes and minority interest ${t:,.0f}M / net sales ${s:,.0f}M (FY{y} 10-K)",
            "prev_fy_gross_margin": round((s - c) / s * 100, 2), "prev_fy_sales_growth": round((s / s0 - 1) * 100, 1),
            "prev_fy_coat_pct": round((g[0] / g0[0] - 1) * 100, 1), "prev_fy_chem_pct": round((g[1] / g0[1] - 1) * 100, 1),
            "tax_rate": round(tax / t, 4), "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${t:,.0f}M (FY{y} 10-K)",
            "fcf_label": fl, "fcf_b": round((ocf - capex) / 1000, 3),
            "fcf_note": f"cash from operating activities{' of continuing operations' if y >= 2007 else ''} ${ocf:,.0f}M less additions to "
                        f"property and investments ${capex:,.0f}M", "cash_b": round(cash / 1000, 3),
            "cash_note": f"cash and cash equivalents ${cash:,.0f}M at {fl} year end", "dividend_annual": div[0], "dividend_note": div[1],
            "cash_return_text": f"purchase of treasury stock ${bb:,.0f}M in {fl} (FY{y} 10-K, statement of cash flows)",
            "groups": groups, "groups_basis": f"{fl} net sales by reportable segment (FY{y} 10-K, segment note)", "why": "; ".join(WHY[y])}


def grp(now, prior):
    return sorted([[n, round(v / 1000, 3), round((v / prior[n] - 1) * 100, 1) if prior and prior.get(n) else None] for n, v in now.items()],
                  key=lambda x: -x[1])


SEGN = {2006: ["Industrial Coatings", "Performance and Applied Coatings", "Optical and Specialty Materials", "Commodity Chemicals", "Glass"],
        2007: ["Performance Coatings", "Industrial Coatings", "Optical and Specialty Materials", "Commodity Chemicals", "Glass"],
        2008: ["Performance Coatings", "Industrial Coatings", "Architectural Coatings - EMEA", "Optical and Specialty Materials",
               "Commodity Chemicals", "Glass"]}
GR = {}
for y in (2006, 2007, 2008):
    a, b = (dict(zip(SEGN[y], [x or 0.0 for x in row(P10[y], "Net sales to external customers", k)])) for k in (0, 1))
    GR[y] = grp(a, b)
DIVQ = {2006: ("PPG has paid uninterrupted dividends since 1899. The latest quarterly dividend of 50 cents per share was approved by the board "
               "of directors on Jan. 18, 2007.", 0.50, "EX-99.1__dex991.rows.txt"),
        2007: ("The latest quarterly dividend of 52 cents per share was approved by the board of directors on January 17, 2008", 0.52,
               "EX-13.1__dex131.rows.txt"),
        2008: ("The latest quarterly dividend of 53 cents per share was approved by the board of directors on January 15, 2009", 0.53,
               "EX-13.1__dex131.rows.txt")}
DIVN = {y: (round(q * 4, 2), f"${q:.2f} a quarter: '{quote(kx(y, pat), s)}' (FY{y} 10-K)") for y, (s, q, pat) in DIVQ.items()}
v0 = vint(2006, K(2006), NORM0, GAAP0, EPS_SRC0, REV0, REV_SRC0, SH0, SH_SRC0, GR[2006], "", "", DIVN[2006])
v1 = vint(2007, K(2007), NORM1, GAAP1, EPS_SRC1, REV1, REV_SRC1, SH1, SH_SRC1, GR[2007],
          "; 2003-2007 from continuing operations with the automotive glass and fine chemicals businesses discontinued (FY2007 10-K), a seam "
          "against the total-company years before 2003", "", DIVN[2007])
v2 = vint(2008, K(2008), NORM2, GAAP2, EPS_SRC2, REV2, REV_SRC2, SH2, SH_SRC2, GR[2008],
          "; 2004-2008 from continuing operations with the automotive glass and services business back in them (FY2008 10-K), 2003 from the "
          "FY2007 10-K without it, a seam as published", "", DIVN[2008])
for v, dsets in ((v0, (EPS_SRC0, REV_SRC0, SH_SRC0)), (v1, (EPS_SRC1, REV_SRC1, SH_SRC1)), (v2, (EPS_SRC2, REV_SRC2, SH_SRC2))):
    ids = {i for d in dsets for i in d.values()}
    v["sources"] = sorted(ids, key=lambda x: int(x[2:]))

# the 8-K of 2007-11-02 recasting fiscal 2006 for the discontinued automotive glass and fine chemicals businesses
p8 = path("eightk", "0001193125-07-233844", "8-K__d8k.rows.txt")
s6 = [row(p8, n)[4] for n in ("Performance and Applied Coatings", "Industrial Coatings", "Optical and Specialty Materials",
                              "Commodity Chemicals", "Glass")]
_tot = [r for r in rows(p8, "TOTAL") if r[1][-1:] == [9861.0]]
assert sum(s6) == 9861 and _tot
quote(p8, _tot[0][0])
t6 = [r for r in rows(p8, "INCOME BEFORE INCOME TAXES AND MINORITY INTEREST")][-1]
quote(p8, t6[0])
x6 = row(p8, "Income tax expense")
e6 = [r for r in rows(p8, "Income from continuing operations")][1]
quote(p8, e6[0])
assert t6[1][4] == 962 and e6[1][4] == 3.92 and x6[4] == 241, (t6, e6, x6)
RESTATE = [{"published": pub("PP14"), "source": "PP14", "eps_normalized": {"2006": 3.92}, "revenue_usd_b": {"2006": 9.861},
            "diluted_shares_m": {"2006": SH0[2006]},
            "note": "FY06 $3.92 from continuing operations ($4.27 in total) and net sales $9,861M from the 8-K of 2007-11-02, which recasts "
                    "2006 with the automotive glass and fine chemicals businesses discontinued; earlier years as last published, a seam",
            "prev_fy": {"fy": 2006, "prev_fy_pretax_margin": round(962 / 9861 * 100, 2),
                        "prev_fy_pretax_margin_note": "FY06 income before income taxes and minority interest $962M / net sales $9,861M (8-K of "
                                                      "2007-11-02)",
                        "tax_rate": round(241 / 962, 4), "tax_note": "FY06 income tax expense $241M / pre-tax $962M (8-K of 2007-11-02)",
                        "groups": grp(dict(zip(("Performance and Applied Coatings", "Industrial Coatings", "Optical and Specialty Materials",
                                                "Commodity Chemicals", "Glass"), s6)), None),
                        "groups_basis": "FY06 net sales by reportable segment (8-K of 2007-11-02, recast)"}}]

# ── prints ───────────────────────────────────────────────────────────────────
PRINTS = []
COAT = ("Performance and Applied Coatings", "Performance Coatings", "Industrial Coatings", "Architectural Coatings EMEA",
        "Architectural Coatings - EMEA")
CHEM = ("Optical and Specialty Materials", "Commodity Chemicals")
MON = {1: "Jan", 4: "Apr", 7: "Jul", 10: "Oct"}


def adjusted(p, q):
    """The release's adjusted diluted EPS from continuing operations: this quarter's and the year-ago one's (None where not given)."""
    if q == "Q2 2007":
        return None, None
    if q == "Q4 2008":             # the release reconciles the quarter and the year; the quarter's rows precede the year's or follow it
        return None, None
    if q == "Q2 2008":
        r = [cells(l) for l in text(p).split("\n") if l.startswith("Earnings per common share – assuming dilution |")]
        return r[0][-1], r[1][-1]
    r = rows(p, "Adjusted Net Income")
    quote(p, r[0][0])
    quote(p, r[1][0])
    return r[0][1][1], r[1][1][1]


for sid, acc, q, fy, n, nxt in REL:
    p = rel_path[q]
    s, c = row(p, "Net sales"), rowp(p, "Cost of sales, exclusive of depreciation and amortization")
    tl = next(x for x in ("INCOME BEFORE INCOME TAXES AND MINORITY INTEREST", "INCOME BEFORE INCOME TAXES", "(LOSS) INCOME BEFORE INCOME TAXES")
              if any(l.split("|")[0].strip().startswith(x) for l in text(p).split("\n") if "|" in l))
    t = rowp(p, tl)
    if q == "Q2 2007":
        e = rowp(p, "Earnings per common share—assuming dilution")
    elif fy < 2009:
        e = rowp(p, "Income from continuing operations", 1)
    else:
        e = rowp(p, "(Loss) earnings per common share - assuming dilution" if n == 1 else "Earnings per common share - assuming dilution")
    sh = [r for r in (cells(l) for l in text(p).split("\n") if re.match(r"Average shares outstanding ?[—-] ?assuming dilution \|", l))][0]
    seg = {}
    for l in text(p).split("\n"):
        name = l.split("|")[0].strip().replace(" (Note A)", "") if "|" in l else ""
        if name in COAT + CHEM + ("Glass", "TOTAL") and name not in seg:      # the first block is net sales, the second segment income
            seg[name] = [x or 0.0 for x in cells(l)]
            quote(p, l)
    assert seg["TOTAL"][:2] == s[:2], q
    coat, chem = [sum(seg[k][j] for k in COAT if k in seg) for j in (0, 1)], [sum(seg[k][j] for k in CHEM) for j in (0, 1)]
    assert all(coat[j] + chem[j] + seg["Glass"][j] == s[j] for j in (0, 1)), q
    parts = lambda names, j: " + ".join(f"${seg[k][j]:,.0f}M" for k in names if k in seg and seg[k][j])
    gm, gm0 = (s[0] - c[0]) / s[0] * 100, (s[1] - c[1]) / s[1] * 100
    pm, pm0 = t[0] / s[0] * 100, t[1] / s[1] * 100
    adj, adj0 = adjusted(p, q)
    g = lambda a: round((a[0] / a[1] - 1) * 100, 1)
    r = {"quarter": q, "fy": fy, "q": n, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7])]} {int(pub(sid)[8:])}", "release_time": f"8-K accepted {SRC[sid]['filed']}",
         "raw": {"rev_m": s[0], "rev_prior_m": s[1], "cos_m": c[0], "cos_prior_m": c[1], "pretax_m": t[0], "pretax_prior_m": t[1],
                 "diluted_shares_m": sh[0], "coat_m": coat[0], "coat_prior_m": coat[1], "chem_m": chem[0], "chem_prior_m": chem[1],
                 "glass_m": seg["Glass"][0], "glass_prior_m": seg["Glass"][1]},
         "sales_b": round(s[0] / 1000, 3), "sales_pct": g(s), "coat_pct": g(coat), "chem_pct": g(chem),
         "seg_note": f"coatings segments {parts(COAT, 0)} against {parts(COAT, 1)}, optical and specialty materials with commodity chemicals "
                     f"{parts(CHEM, 0)} against {parts(CHEM, 1)}, glass {parts(('Glass',), 0)} against {parts(('Glass',), 1)} (the release's "
                     "segment table)",
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(pm, 2),
         "pretax_margin_bp": round((pm - pm0) * 100, 1), "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "next_print": nxt,
         "eps_note": f"GAAP diluted EPS{' from continuing operations' if q != 'Q2 2007' and fy < 2009 else ''} "
                     f"{'$%.2f' % e[0] if e[0] >= 0 else '$(%.2f)' % -e[0]} against ${e[1]:.2f}" +
                     (f"; the company's adjusted ${adj:.2f} against ${adj0:.2f}{', the automotive glass and services business left out too' if q == 'Q2 2008' else ''} (shown only)" if adj is not None else "")}
    if n == 4:
        ey, sy, cy, ty = e[2:4], s[2:4], c[2:4], t[2:4]
        tax = row(p, "Income tax expense")[2]
        cy4 = [sum(seg[k][j] for k in COAT if k in seg) for j in (2, 3)]
        ch4 = [sum(seg[k][j] for k in CHEM) for j in (2, 3)]
        fl, fp = f"FY{fy % 100:02d}", f"FY{(fy - 1) % 100:02d}"
        adjy = {2007: "$5.03", 2008: "$4.59"}[fy]
        r["fy_actual"] = {
            "fy": fy, "fy_label": fl, "eps_normalized": ey[0], "revenue_usd_b": round(sy[0] / 1000, 3), "revenue_label": "net sales",
            "diluted_shares_m": sh[2], "normalization_note": f"{fl} ${ey[0]:.2f} GAAP diluted EPS from continuing operations from the {q} release "
            f"(the company's adjusted {adjy} also removes the asbestos settlement's change in value: shown only)",
            "pretax_margin": round(ty[0] / sy[0] * 100, 2),
            "pretax_margin_note": f"{fl} income before income taxes and minority interest ${ty[0]:,.0f}M / net sales ${sy[0]:,.0f}M ({q} release)",
            "gross_margin": round((sy[0] - cy[0]) / sy[0] * 100, 2), "sales_growth": g(sy), "coat_pct": g(cy4), "chem_pct": g(ch4),
            "tax_rate": round(tax / ty[0], 4), "tax_note": f"{fl} income tax expense ${tax:,.0f}M / pre-tax ${ty[0]:,.0f}M",
            "restates_eps": {str(fy - 1): ey[1]}, "restates_eps_note": f"{fp} ${ey[1]:.2f} from continuing operations as that release prints it",
            "restates_revenue": {str(fy - 1): round(sy[1] / 1000, 3)}, "restates_revenue_note": f"{fp} net sales ${sy[1]:,.0f}M as that release prints them"}
        # the 10-K that follows prints the same year
        f = fy
        assert ey[0] == SEL[(f, "eps")][f] and ey[1] == SEL[(f, "eps")][f - 1] and sy[0] == SEL[f][f] and sh[2] == SH[f][f], q
    PRINTS.append(r)
by = {p["quarter"]: p for p in PRINTS}
# the year-ago columns: Q1 and Q2 2008 as the 2009 releases show them; Q1 2008's sales are restated for the automotive glass business
assert by["Q2 2009"]["raw"]["rev_prior_m"] == by["Q2 2008"]["raw"]["rev_m"] and by["Q3 2009"]["raw"]["rev_prior_m"] == by["Q3 2008"]["raw"]["rev_m"]
assert (by["Q1 2009"]["raw"]["rev_prior_m"], by["Q1 2008"]["raw"]["rev_m"]) == (3962.0, 3720.0)

# ── the currency effect on each quarter's sales, from its 10-Q's date ────────
FX = []
for sid, acc, q, qs, tot, cur in TENQ:
    p = path("tenq", acc, "10-Q__d10q.rows.txt")
    for s in qs:
        quote(p, s)
    assert abs(by[q]["sales_pct"] - tot) < 0.56, (q, by[q]["sales_pct"], tot)
    FX.append({"quarter": q, "published": pub(sid), "source": sid, "total_pct": float(tot), "fx_pct": cur,
               "lc_pct": round(by[q]["sales_pct"] - cur + 0.0, 1),
               "note": f"'{qs[1]}'" + (" ('split equally': 3.5 points each)" if q == "Q3 2009" else "")})

# ── quarter EPS ranges (text only: no fiscal-year range is published in the period) ──
p1, p2 = path("eightk", "0000950152-08-010572", "EX-99__*.rows.txt"), path("eightk", "0000950152-09-002573", "EX-99__*.rows.txt")
QG = [{"fy": 2008, "quarter": "Q4 2008", "published": pub("PP23"), "source": "PP23", "doc": "8-K of 2008-12-22", "q_eps": [0.35, 0.45],
       "basis": "as reported", "quote": quote(p1, "its fourth quarter 2008 earnings per share will likely be in the range of $0.35 to $0.45")},
      {"fy": 2009, "quarter": "Q1 2009", "published": pub("PP26"), "source": "PP26", "doc": "8-K of 2009-03-13", "q_eps": [-0.79, -0.74],
       "basis": "as reported, $0.10-0.15 on the company's adjusted basis",
       "quote": quote(p2, "it expects first quarter 2009 adjusted earnings per share to be in the range of 10 cents to 15 cents per share")}]
quote(p2, "(Loss) earnings per share | $(0.79) to (0.74)")

p3 = path("tenq", "0001193125-07-228042", "10-Q__d10q.rows.txt")
assert row(p3, "Dividends per common share")[:2] == [0.52, 0.48]
DIV = [{"published": pub("PP13"), "source": "PP13", "quarterly": 0.52,
        "note": "$0.52 a quarter: 'Dividends per common share | 0.52 | 0.48' (Q3 2007 10-Q, the first filing that states the rate)"}]

DOC = ("Point-in-time fact sheet for PPG retrospectives (retro/build_ppg.py), generated by retro/generators/ppg/gen_ppg.py from the filings. Every "
       "value is tied to a source and becomes visible only on or after that source's 'published' date. A filing accepted after the 16:00 ET "
       "close is dated the next trading day ('filed' keeps the acceptance time, US Eastern; EDGAR gives only the filing date before 2003). The "
       "builder uses the latest history vintage published by AS_OF, 'history_restatements' published after it (the 8-K of 2007-11-02 recasting "
       "2006), the prints published by AS_OF that report a fiscal year after that history (a Q4 print extends it until the 10-K), each quarter's "
       "currency effect ('fx_effects') from its 10-Q's date, and the quarter EPS ranges ('quarter_guides', shown only). Per-share facts are as "
       "published then, before the two-for-one split of June 2015; the builder puts Yahoo's prices on that basis.")
facts = {"_doc": DOC, "ticker": "PPG", "sources": dict(sorted(SRC.items(), key=lambda x: int(x[0][2:]))),
         "history_vintages": [v0, v1, v2], "history_restatements": RESTATE, "prints": PRINTS, "fx_effects": FX, "guides": [],
         "quarter_guides": QG, "dividends": DIV, "events": [], "company_names": [], "splits": [], "distributions": [], "rule_t": RT,
         "one_off_tests": TEST,
         "price_basis": "Yahoo PPG, adjusted for the two-for-one split of 2015-06-15: its prices times two are as traded in 2007-2009 (the quarterly "
                        f"highs and lows of the FY2006-FY2008 10-Ks, 2005-2008, agree on {CLOSE_CHECK} figures); the split of 1994-06-13 precedes the "
                        "P/E window and every per-share fact"}
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
n = sum(len(s) for s in CHECKLIST.values())
if CHECK:
    same = open(OUT, encoding="utf-8").read() == out
    print("fact sheet", "matches" if same else "DIFFERS", f"; {n} strings, {CLOSE_CHECK} price checks")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(SRC)} sources, {len(PRINTS)} prints, {n} strings, {CLOSE_CHECK} price checks")
for k in RT:
    print(k, list(RT[k]["values"].values()), RT[k]["thresholds"])
for p in PRINTS:
    print(p["quarter"], p["published"], p["sales_pct"], p["coat_pct"], p["chem_pct"], p["gross_margin_bp"], p["pretax_margin_bp"], p["eps_q"], p["eps_note"])
print([(f["quarter"], f["published"], f["lc_pct"]) for f in FX])
for v in (v0, v1, v2):
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["fcf_b"], v["cash_b"], v["cash_return_text"])
