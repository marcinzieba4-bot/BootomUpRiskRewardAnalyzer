#!/usr/bin/env python3
"""
Generate retro/facts/VLO.json (Valero Energy Corporation, NYSE: VLO, CIK 1035002) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/vlo/gen_vlo.py VLO_DIR [--check]

VLO_DIR is an edgar.py download directory (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1035002 VLO_DIR
    python3 retro/tools/edgar.py fetch 1035002 VLO_DIR --from 2006-10-01 --to 2010-03-05 --forms 8-K 8-K/A 10-Q 10-K 10-K/A 10-Q/A
    python3 retro/tools/edgar.py fetch 1035002 VLO_DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 1035002 VLO_DIR --acc 0000950134-04-000755 0001104659-05-003410 0000950134-06-001502 0000950123-09-010520
Every figure is read from its own labelled row (a release's statement of income and operating highlights; a 10-K's selected data,
statements, operating tables and segment note), every rate is computed, every quoted sentence is asserted present in its own
filing, and VLO_DIR/checklist_vlo.json is written for retro/tools/verbatim.py. Each source's date comes from EDGAR's acceptance
time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading day. --check compares the output with the committed
fact sheet. A later range appends in a gen_vlo_NNNN.py that asserts this file's output unchanged, so keep the sheet byte-stable.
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
OUT = os.path.join(ROOT, "retro", "facts", "VLO.json")
ET = ZoneInfo("America/New_York")
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("VLO")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): (_q["high"][i], _q["low"][i]) for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None}
DAYS = sorted(PX)
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):          # EDGAR gives the date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next(d for d in DAYS if d > day), f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    return next(d for d in DAYS if d >= day), f"{t.strftime('%Y-%m-%d %H:%M')} ET, " + ("before the open" if hm < "09:30" else "during the session")


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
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
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    if t in ("—", "-", "–"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


def cells(line):
    """The numeric cells of a converted row, after its label cells."""
    return [num(c) for c in (x.strip() for x in line.split("|")[1:]) if re.fullmatch(r"\$?\s*\(?\s*[\d,]*(\.\d+)?\s*\)?|—|-|–", c) and re.search(r"\d|—|-|–", c)]


def row(p, label, n, after=None, nth=0):
    """The numeric cells of the nth row whose label matches (fullmatch, case-insensitive) after the lines matching `after`;
    n is the number of cells the row must have."""
    lines = text(p).split("\n")
    lo = 0
    for a in ([after] if isinstance(after, str) else after or []):
        lo = next(i for i, l in enumerate(lines) if i >= lo and re.search(a, l)) + 1
    hits = [l for l in lines[lo:] if "|" in l and re.fullmatch(label, l.split("|")[0].strip(), re.I)]
    v = cells(hits[nth])
    assert len(v) == n, (p, label, hits[nth], v)
    quote(p, hits[nth])
    return v


def fixed(p, label, n, after=None, nth=0):
    """The same for a plain-text table: the figures after the label on its own line, footnote marks such as (2) or (a) dropped."""
    lines = text(p).split("\n")
    lo = 0
    for a in ([after] if isinstance(after, str) else after or []):
        lo = next(i for i, l in enumerate(lines) if i >= lo and re.search(a, l)) + 1
    hits = [l for l in lines[lo:] if re.match(r"\s*" + label, l, re.I)]
    line = hits[nth]
    rest = re.sub(r"\((\w)\)", " ", re.sub(r"^\s*" + label, "", line, flags=re.I))
    v = [num(x) for x in re.findall(r"\$?\s?\(?\$?\s?(?:\d[\d,]*(?:\.\d+)?|\.\d+)\)?", re.sub(r"\.{2,}|(?:\. ){2,}", " ", rest))]
    assert len(v) == n, (p, label, line, v)
    quote(p, line.strip())
    return v


def sentence(p, regex):
    """The passage of file p that matches regex, quoted."""
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


pct = lambda a, b, n=1: round((b / a - 1) * 100, n)
url = lambda acc, p: f"https://www.sec.gov/Archives/edgar/data/1035002/{acc.replace('-', '')}/" + os.path.basename(p).split("__")[1].replace(".rows.txt", ".htm")

# ══════════════════════════════════════════════════════════════════
# 1. Sources (each filing once, dated by its acceptance time)
# ══════════════════════════════════════════════════════════════════
TENK = {1998: ("VL1", "0000950134-99-001346", "10-K__1"), 1999: ("VL2", "0000950134-00-001705", "10-K405__1"),
        2000: ("VL3", "0000950134-01-001719", "10-K405__*k405.txt"), 2001: ("VL4", "0001035704-02-000158", "10-K405__*.txt"),
        2002: ("VL5", "0001110805-03-000007", "10-K__f10k123102.txt"), 2003: ("VL7", "0000950134-04-003420", "10-K__*.rows.txt"),
        2004: ("VL9", "0000950134-05-004779", "10-K__*.rows.txt"), 2005: ("VL11", "0000950134-06-004061", "10-K__*.rows.txt"),
        2006: ("VL13", "0001193125-07-039165", "10-K__*.rows.txt"), 2007: ("VL17", "0000950134-08-003802", "10-K__*.rows.txt"),
        2008: ("VL24", "0000950134-09-003971", "10-K__*.rows.txt")}
P10K = {y: path("tenk", acc, pat) for y, (_, acc, pat) in TENK.items()}
K = {y: sid for y, (sid, _, _) in TENK.items()}
R4Q = {2003: ("VL6", "0000950134-04-000755"), 2004: ("VL8", "0001104659-05-003410"), 2005: ("VL10", "0000950134-06-001502"),
       2006: ("VL12", "0001193125-07-017888")}           # Q4 releases read for the year's EPS excluding special items
PR4 = {y: path("eightk", acc, "EX-99*.rows.txt") for y, (_, acc) in R4Q.items()}
PRINT_SPEC = [("Q2 2007", "VL14", "0000950134-07-016261"), ("Q3 2007", "VL15", "0000950134-07-022957"),
              ("Q4 2007", "VL16", "0000950134-08-001250"), ("Q1 2008", "VL19", "0000950134-08-007722"),
              ("Q2 2008", "VL21", "0000950134-08-013521"), ("Q3 2008", "VL22", "0000950134-08-018566"),
              ("Q4 2008", "VL23", "0000950134-09-001111"), ("Q1 2009", "VL25", "0000950134-09-008567"),
              ("Q2 2009", "VL30", "0000950123-09-026067"), ("Q3 2009", "VL32", "0000950123-09-053435")]
SOURCES = {}


def add(sid, acc, title, p, supports):
    pub_, filed = dated(acc)
    SOURCES[sid] = {"published": pub_, "title": title, "url": url(acc, p), "filed": filed, "supports": supports}


def old_url(acc):
    return f"https://www.sec.gov/Archives/edgar/data/1035002/{acc}.txt"


WHAT = {1998: "rule T", 1999: "1998 net income per share before inventory write-downs; 1997 diluted shares; rule T", 2000: "1998 diluted shares; rule T",
        2001: "1997 EPS and revenue; 1999 diluted shares; rule T", 2002: "1998 revenue; 2000 diluted shares; rule T",
        2003: "1999 EPS and revenue; 2001 diluted shares; rule T", 2004: "2000 EPS and revenue; 2002 diluted shares; the 2004 split; rule T",
        2005: "2001 EPS and revenue; 2003 diluted shares; the 2005 split; rule T"}
for y, (sid, acc, _) in TENK.items():
    add(sid, acc, f"Valero FY{y} 10-K", P10K[y], WHAT.get(y, f"FY{y} history vintage: selected data, statements, operating highlights, segment note, risk factors"))
    if y <= 2000:
        SOURCES[sid]["url"] = old_url(acc)
for y, (sid, acc) in R4Q.items():
    add(sid, acc, f"Valero Q4 {y} results (8-K, exhibit 99.1)", PR4[y], f"{y} net income per share excluding special items")
PREL = {q: path("eightk", acc, "EX-99*.rows.txt") for q, _, acc in PRINT_SPEC}
for q, sid, acc in PRINT_SPEC:
    add(sid, acc, f"Valero {q} results (8-K, exhibit 99.01)", PREL[q], f"{q} results, refining operating highlights, capital spending")
OTHER = {"VL18": ("0000950134-08-005247", "eightk", "EX-99.01__*.rows.txt", "Valero interim update for Q1 2008 (8-K, exhibit 99.01)", "the company's EPS range for Q1 2008 before the release"),
         "VL20": ("0000950134-08-009050", "tenq", "10-Q__*.rows.txt", "Valero Q1 2008 10-Q", "the quarterly dividend rate"),
         "VL26": ("0000950134-09-011173", "eightk", "EX-99.01__*.rows.txt", "Valero 8-K of 2009-05-20 (exhibit 99.01)", "the agreement for 45% of a refinery in the Netherlands"),
         "VL27": ("0000950123-09-010520", "other", "FWP__*.rows.txt", "Valero interim update for Q2 2009 (free writing prospectus)", "the company's EPS figure for Q2 2009 before the release"),
         "VL28": ("0000950123-09-012420", "eightk", "8-K__*.rows.txt", "Valero 8-K of 2009-06-09 (underwriting agreement)", "the sale of 46,000,000 common shares"),
         "VL29": ("0000950123-09-015389", "eightk", "EX-99.1__*.rows.txt", "Valero 8-K of 2009-06-19 (exhibit 99.01)", "the Netherlands agreement not expected to close"),
         "VL31": ("0001181431-09-042962", "eightk", "EX-99.01__*.rows.txt", "Valero 8-K of 2009-09-08 (exhibit 99.01)", "shutdowns at the Delaware City and Aruba refineries"),
         "VL33": ("0000950123-09-058514", "tenq", "10-Q__*.rows.txt", "Valero Q3 2009 10-Q", "Q3 2009 results after an accrual the release did not hold; the dividend statement"),
         "VL34": ("0000950123-09-065478", "eightk", "EX-99.01__*.rows.txt", "Valero 8-K of 2009-11-24 (exhibit 99.01)", "the permanent closure of the Delaware City refinery"),
         "VL35": ("0000950134-08-003800", "eightk", "EX-99.01__*.rows.txt", "Valero 8-K of 2008-02-29 (exhibit 99.01)", "the $3.0 billion repurchase authorization")}
PO = {}
for sid, (acc, sub, pat, title, sup) in OTHER.items():
    PO[sid] = path(sub, acc, pat)
    add(sid, acc, title, PO[sid], sup)
pub = lambda sid: SOURCES[sid]["published"]

# ══════════════════════════════════════════════════════════════════
# 2. The annual figures of each 10-K
# ══════════════════════════════════════════════════════════════════
SEL = r"(?i)^ITEM 6\. ?\|? ?\s*SELECTED FINANCIAL DATA"
REV, EPS = {}, {}         # (10-K year, year) -> revenue in $M; GAAP diluted EPS from continuing operations as that 10-K prints it
for y in (2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008):
    p, yrs = P10K[y], range(y, y - 5, -1)
    if y == 2001:
        r = [x / 1000 for x in fixed(p, r"OPERATING REVENUES", 5, SEL)]
        e = fixed(p, r"Continuing operations", 5, [SEL, r"ASSUMING DILUTION"])
    elif y == 2002:
        r = fixed(p, r"Operating revenues", 5, SEL)
        e = fixed(p, r"- assuming dilution", 5, SEL)
    else:
        r = row(p, r"Operating revenues( \(\w\))?", 5, SEL)
        e = row(p, r"Earnings (\(loss\) )?per common share (from continuing operations )?[-– ]+ ?assuming dilution( \(h\))?", 5, SEL)
    REV.update({(y, yy): x for yy, x in zip(yrs, r)})
    EPS.update({(y, yy): x for yy, x in zip(yrs, e)})
# the company's own EPS without its special items: year -> [(value, source)], a later publication replacing an earlier one
s98 = sentence(P10K[1999], r"Before the effect of the inventory write-downs, net income for the fourth quarter of 1998 was \$\.9 million, or \$\.02 per share, and net income for the full year of 1998 was \$63\.8 million, or \$1\.14 per share\.")
s03 = sentence(PR4[2003], r"Excluding the special items described above, Valero’s net income for 2003 would have been \$627\.1 million, or \$5\.14 per share\.")
s04 = sentence(PR4[2004], r"Excluding the special item described above, Valero’s net income for 2004 would have been \$1\.84 billion, or \$6\.66 per share\.")
s05 = sentence(PR4[2005], r"Excluding the special item discussed above and the \$621 million pre-tax LIFO charge in the third quarter of 2005, the company’s net income for 2005 was \$4 billion, or \$6\.76 per share\.")
s06 = sentence(PR4[2006], r"Excluding all special items for each year, net income for 2006 was \$5\.3 billion, or \$8\.30 per share, and for 2005 was \$4\.0 billion, or \$6\.76 per share\.")
s07 = sentence(PREL["Q4 2007"], r"Excluding the special items discussed in Notes \(4\), \(5\) and \(6\) in the attached financial tables, income from continuing operations for 2007 was \$4\.5 billion or \$7\.79 per share versus income from continuing operations of \$5\.1 billion or \$8\.02 per share for 2006\.")
s08 = sentence(PREL["Q4 2008"], r"Excluding the goodwill impairment loss, full year 2008 net income was \$2\.9 billion, or \$5\.42 per share, which compares to full year 2007 income from continuing operations of \$4\.6 billion, or \$7\.72 per share\.")
ADJ = {1998: [(1.14, "VL2")], 2003: [(5.14, "VL6")], 2004: [(6.66, "VL8")], 2005: [(6.76, "VL12")],
       2006: [(8.30, "VL12"), (8.02, "VL16")], 2007: [(7.79, "VL16")], 2008: [(5.42, "VL23")]}
# diluted shares (millions), each year from the latest 10-K that reports it; before the splits as published
DL = r"(?i)assuming dilution"
sh99 = fixed(P10K[1999], r"\(in thousands\)", 3, r"^Earnings \(loss\) per share of common stock -- assuming", nth=0)
sh00 = fixed(P10K[2000], r"Weighted average common shares outstanding \(in thousands\)", 3, r"^INCOME \(LOSS\) BEFORE INCOME TAXES", nth=1)
sh01 = fixed(P10K[2001], r"\(in thousands\)", 3, [r"^Income before income tax expense", r"^\s+assuming dilution"])
sh02 = fixed(P10K[2002], r"shares outstanding\.+", 3, r"Earnings per Common Share - Assuming Dilution:", nth=0)
WE = r"Weighted.average common equivalent shares outstanding.*"
SH = {1997: (sh99[2] / 1000, "VL2"), 1998: (sh00[2] / 1000, "VL3"), 1999: (sh01[2] / 1000, "VL4"), 2000: (sh02[2], "VL5"),
      2001: (row(P10K[2003], WE, 3)[2], "VL7"), 2002: (row(P10K[2004], WE, 3)[2], "VL9"), 2003: (row(P10K[2005], WE, 3)[2], "VL11")}
for y in (2006, 2007, 2008):
    lab = WE if y == 2006 else r"Weighted-average common shares outstanding [-–] assuming dilution \(in millions\)"
    for yy, s in zip(range(y, y - 3, -1), row(P10K[y], lab, 3)):
        SH[(y, yy)] = s

# ── the closes against the 10-Ks' price tables: every quarter's high and low, 2005 to 2008 ──
WORST = 0.0
for y in (2006, 2007, 2008):
    yy = None
    lines = text(P10K[y]).split("\n")
    lo = next(i for i, l in enumerate(lines) if re.search(r"table shows the high and low sales prices of and dividends declared", l))
    for l in lines[lo:lo + 20]:
        if re.fullmatch(r"20\d\d:", l.strip()):
            yy = int(l.strip()[:4])
        m = re.match(r"(March 31|June 30|September 30|December 31) \| ", l)
        if m and yy:
            hi, lw, _ = cells(l)
            q0, q1 = {"M": ("01-01", "03-31"), "J": ("04-01", "06-30"), "S": ("07-01", "09-30"), "D": ("10-01", "12-31")}[l[0]]
            ds = [d for d in DAYS if f"{yy}-{q0}" <= d <= f"{yy}-{q1}"]
            f = retro_tool.split_factor(_c, "2008-01-04")
            WORST = max(WORST, abs(max(PX[d][0] for d in ds) * f / hi - 1), abs(min(PX[d][1] for d in ds) * f / lw - 1))
assert WORST < 0.02, WORST
print(f"price tables of 2005-2008 against the price series: widest difference {WORST * 100:.2f}%")

# ══════════════════════════════════════════════════════════════════
# 3. Prints: each figure and its year-ago figure from the release's own tables
# ══════════════════════════════════════════════════════════════════
MONTH = {1: "Jan", 4: "Apr", 7: "Jul", 10: "Oct", 11: "Nov"}
NEXT = {1: "late July", 2: "late October or early November", 3: "late January", 4: "late April"}
LEADS = {   # the release's own words: the items it names, its share purchases, its capital spending
    "Q2 2007": (None, r"The company purchased 42\.1 million shares under the ASR, bringing the year-to-date total purchases to approximately 62 million shares\.",
                r"capital spending was \$592 million, of which \$101 million was for turnaround expenditures\."),
    "Q3 2007": (r"Excluding these special items, third quarter 2007 income from continuing operations was \$1\.40 per share\.",
                r"the company purchased approximately seven million shares of its common stock during the third quarter\.",
                r"capital spending was \$619 million, of which \$108 million was for turnaround expenditures\."),
    "Q4 2007": (r"Excluding this gain, fourth quarter 2006 income from continuing operations was \$954 million, or \$1\.53 per share\.",
                r"the company spent \$1\.0 billion to purchase 15\.4 million shares of its common stock during the fourth quarter\.",
                r"capital spending in the fourth quarter was about \$890 million, of which \$180 million was for turnaround expenditures\."),
    "Q1 2008": (r"which includes a pre-tax benefit of \$101 million, or \$0\.12 per share, of business interruption insurance recovery related to the fire at the company’s McKee refinery in the first quarter of 2007\.",
                r"the company spent \$518 million to purchase 8\.8 million shares of its common stock",
                r"capital spending in the first quarter of 2008 was about \$640 million, of which about \$100 million was for turnaround expenditures\."),
    "Q2 2008": (None, r"purchasing 3\.8 million shares of our common stock\.",
                r"now expect this year’s expenditures to be approximately \$3\.8 billion, down \$700 million from our original estimate\."),
    "Q3 2008": (r"Excluding this gain, third quarter 2008 income from continuing operations was \$982 million, or \$1\.86 per share\.",
                r"spent \$74 million to purchase 2 million shares of its common stock\.",
                r"capital spending was \$749 million, of which \$76 million was for turnaround expenditures\."),
    "Q4 2008": (r"reported fourth quarter 2008 net income of \$732 million, or \$1\.41 per share, excluding a noncash loss from the impairment of goodwill of \$4\.1 billion, or \$4\.0 billion after taxes\.",
                r"spent \$181 million to purchase 8\.4 million shares of its common stock during the fourth quarter\.",
                r"fourth quarter 2008 capital spending was \$1\.1 billion, of which \$129 million was for turnaround expenditures\."),
    "Q1 2009": (r"This compares to first quarter 2008 net income of \$261 million, or \$0\.48 per share, which included a pre-tax benefit of \$101 million, or \$0\.12 per share, for an insurance recovery related to the first quarter 2007 fire at the McKee refinery\.",
                None, r"capital spending was \$902 million, of which \$167 million was for turnaround and catalyst expenditures\."),
    "Q2 2009": (None, None, r"\$698 million for capital expenditures, of which \$82 million was for turnaround and catalyst expenditures\."),
    "Q3 2009": (r"reported a net loss of \$219 million, or \$0\.39 per share, for the third quarter of 2009, excluding special items\.",
                None, r"capital spending was \$521 million, of which \$52 million was for turnaround and catalyst expenditures\."),
}
INC = r"^STATEMENT OF INCOME DATA"
PRETAX = r"Income (\(Loss\) )?(from Continuing Operations )?Before Income Tax Expense( \(Benefit\))?"
REGIONS = ("Gulf Coast", "Mid-Continent", "Northeast", "West Coast")
PRINTS = []
for q, sid, acc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    n = 2 if nq == 1 else 4
    rev = row(p, r"Operating Revenues( \(\d+\))*", n, INC)
    pre = row(p, PRETAX, n, INC)
    tax = row(p, r"Income Tax Expense( \(Benefit\))?", n, INC)
    dil_head = r"^Earnings (\(Loss\) )?per Common Share — Assuming Dilution"
    if fy < 2009:
        eps = row(p, r"Continuing Operations( \(\d\))?", n, [INC, dil_head])
    else:
        eps = row(p, r"Earnings (\(Loss\) )?per Common Share — Assuming Dilution", n, INC)
    if q == "Q2 2007":                                # its label runs over two lines
        shs = row(p, r"Outstanding \(in millions\)", n, [INC, r"^Weighted Average Common Equivalent Shares"])
    else:
        shs = row(p, r"Weighted Average Common Shares Outstanding ?[-—–] ?Assuming Dilution \(in millions\)( \(\d\))?", n, INC)
    hi = r"^Operating Highlights"
    thr = row(p, r"Total Throughput Volumes", n, hi)
    tm = row(p, r"Throughput Margin per Barrel( \(\d+\))?", n, hi)
    ox = row(p, r"Refining Operating Expenses", n, hi)
    cash = row(p, r"Cash( and Temporary Cash Investments)?", 2, INC)
    debt = row(p, r"Total Debt", 2)
    reg = {}
    for r_ in REGIONS:
        a = [r"^Refining Operating Highlights by Region", rf"^{r_}( \(\d+\))?( \(\d+\))?:"]
        reg[r_] = (row(p, r"Throughput Volumes \(Mbbls per Day\)\.?", n, a)[:2], row(p, r"Throughput Margin per Barrel( \(\d+\))?", n, a)[:2])
    # the four regions add up to the total
    assert abs(sum(v[0][0] for v in reg.values()) - thr[0]) <= 1, (q, reg, thr)
    pubd, filed = dated(acc)
    d = dt.date.fromisoformat(pubd)
    m, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    item_q, buy_q, cap_q = LEADS[q]
    call = sentence(p, r"1[01] a\.m\. ET")
    y_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq]
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"{MONTH[d.month]} {d.day}; 8-K accepted {filed.split(' ', 1)[1]}; call at {call}",
         "period_end": f"{fy}-{y_end}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "thr_kbd": thr[0], "thr_prior_kbd": thr[1],
                 "tm": tm[0], "tm_prior": tm[1], "opex": ox[0], "opex_prior": ox[1]},
         "sales_note": f"operating revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M, U.S. retail excise taxes included",
         "pretax_margin_note": f"income from continuing operations before income tax expense {'-' if pre[0] < 0 else ''}${abs(pre[0]):,.0f}M vs ${pre[1]:,.0f}M",
         "throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}",
         "tmargin_note": f"${tm[0]:.2f} vs ${tm[1]:.2f}", "opex_note": f"${ox[0]:.2f} vs ${ox[1]:.2f}",
         "region_note": "; ".join(f"{k} {v[0][0]:,.0f} at ${v[1][0]:.2f} (${v[1][1]:.2f} a year earlier)" for k, v in reg.items()),
         "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_note": (f"the release names, among its items: '{sentence(p, item_q)}'" if item_q else ""),
         "diluted_shares_m": shs[0], "cash_b": round(cash[0] / 1000, 3), "debt_b": round(debt[0] / 1000, 3),
         "cash_note": f"cash and temporary cash investments ${cash[0]:,.0f}M, total debt ${debt[0]:,.0f}M",
         "capex_note": f"'{sentence(p, cap_q)}'",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} print ({NEXT[nq]})",
         "cash_return_text": (f"'{sentence(p, buy_q)}' ({q} release)" if buy_q else f"no common stock purchase in the {q} release"),
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
         "throughput_pct": pct(thr[1], thr[0]), "tmargin_pct": pct(tm[1], tm[0]), "opex_pct": pct(ox[1], ox[0])}
    if nq == 4:
        e, items = {2007: (7.79, s07), 2008: (5.42, s08)}[fy]
        assert EPS[(fy, fy)] == eps[2], (fy, eps)
        P["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": e, "revenue_usd_b": rev[2] / 1000, "diluted_shares_m": shs[2],
            "normalization_note": f"FY{fy % 100:02d} ${e:.2f}, {'-' if eps[2] < 0 else ''}${abs(eps[2]):.2f} at GAAP ({q} release: '{items}')",
            "pretax_margin": round(pre[2] / rev[2] * 100, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income from continuing operations before income tax expense ${pre[2]:,.0f}M / operating revenues ${rev[2]:,.0f}M ({q} release)"
                                  + (", after the $4,069M goodwill impairment loss" if fy == 2008 else ""),
            "sales_growth": pct(rev[3], rev[2]), "throughput_pct": pct(thr[3], thr[2]),
            "throughput_note": f"{thr[2]:,.0f} thousand barrels a day vs {thr[3]:,.0f}, {q} release",
            "tax_rate": round(tax[2] / pre[2], 4),
            "tax_note": f"FY{fy % 100:02d} effective rate: income tax expense ${tax[2]:,.0f}M / income from continuing operations before income tax expense ${pre[2]:,.0f}M"}
        if fy == 2007:                                    # the same sentence gives 2006 without Lima and without its gains
            P["fy_actual"]["restates"] = {"2006": 8.02}
            P["fy_actual"]["normalization_note"] += ", so 2006 is $8.02 from this release, without the Lima refinery's earnings"
    PRINTS.append(P)

# the Q3 2009 10-Q holds an accrual the release did not: from its date the quarter takes the 10-Q's figures (the GOOG Q3 2008 encoding)
p = PO["VL33"]
r33 = row(p, r"Operating revenues \(1\)", 4)
p33 = row(p, r"Income \(loss\) before income tax expense \(benefit\)", 4)
e33 = row(p, r"Earnings \(loss\) per common share – assuming dilution", 4, nth=0)
t33 = row(p, r"Throughput margin per barrel \(\w\)", 3)
v33 = row(p, r"Total throughput volumes", 3)
o33 = row(p, r"Refining operating expenses", 3, r"^Throughput margin per barrel")
last = PRINTS[-1]
assert (r33[0], r33[1], p33[1], t33[0], v33[0], o33[0]) == (last["raw"]["rev_m"], last["raw"]["rev_prior_m"], last["raw"]["pretax_prior_m"],
                                                            last["raw"]["tm"], last["raw"]["thr_kbd"], last["raw"]["opex"])
m, m0 = p33[0] / r33[0] * 100, p33[1] / r33[1] * 100
last["restated"] = {
    "published": pub("VL33"), "source": "VL33", "raw": {"pretax_m": p33[0]}, "pretax_margin": round(m, 2), "pretax_margin_bp": round((m - m0) * 100, 1),
    "eps_q": e33[0], "pretax_margin_note": f"income before income tax expense -${abs(p33[0]):,.0f}M vs ${p33[1]:,.0f}M (Q3 2009 10-Q)",
    "eps_note": ("the Q3 2009 10-Q lowers the release's -$0.87: '" + sentence(p, r"A loss contingency accrual of \$140 million \(\$0\.25 per share\) was recorded in the third quarter of 2009 related to our dispute with the Government of Aruba regarding a turnover tax on export sales as well as other tax matters\.") + "'")}
# every other release of the range against its 10-Q: revenue, pre-tax income and EPS agree
for q, acc in (("Q2 2007", "0000950134-07-017331"), ("Q3 2007", "0000950134-07-023179"), ("Q1 2008", "0000950134-08-009050"), ("Q2 2008", "0000950134-08-014673"),
               ("Q3 2008", "0000950134-08-019808"), ("Q1 2009", "0000950134-09-009899"), ("Q2 2009", "0000950123-09-031901")):
    P, pq = next(x for x in PRINTS if x["quarter"] == q), path("tenq", acc, "10-Q__*.rows.txt")
    n = 2 if q[1] == "1" else 4
    a = row(pq, r"Operating revenues( \(\d\))?", n)
    b = row(pq, r"Income (\(loss\) )?(from continuing operations )?before income tax expense( \(benefit\))?", n)
    assert (a[0], b[0], b[1]) == (P["raw"]["rev_m"], P["raw"]["pretax_m"], P["raw"]["pretax_prior_m"]), (q, a, b)

# ══════════════════════════════════════════════════════════════════
# 4. The company's EPS figures for a quarter before its release (numbers, but a quarter's: text only, the UNP 2008 rule)
# ══════════════════════════════════════════════════════════════════
INTERIMS = [{"quarter": "Q1 2008", "published": pub("VL18"), "source": "VL18",
             "quote": sentence(PO["VL18"], r"it expects to report first quarter 2008 net income in the range of \$0\.10 to \$0\.35 per share\.")},
            {"quarter": "Q2 2009", "published": pub("VL27"), "source": "VL27",
             "quote": sentence(PO["VL27"], r"the company expects to report a net loss of approximately \$0\.50 per share for the second quarter of 2009\.")}]

# ══════════════════════════════════════════════════════════════════
# 5. Company matters, text only: public from the first filing read that states them until the next 10-K
# ══════════════════════════════════════════════════════════════════
MATTERS = []


def matter(key, sid, p, doc, regex):
    MATTERS.append({"key": key, "published": pub(sid), "source": sid, "doc": doc, "quote": sentence(p, regex)})


matter("Lima refinery", "VL15", PREL["Q3 2007"], "Q3 2007 release", r"Effective July 1, 2007, Valero Energy Corporation sold its Lima Refinery to Husky Refining Company")
matter("Aruba refinery", "VL15", PREL["Q3 2007"], "Q3 2007 release", r"we have decided to explore strategic alternatives for our Aruba refinery\.")
matter("refineries under review", "VL16", PREL["Q4 2007"], "Q4 2007 release", r"we initiated a process to explore strategic alternatives for our Memphis and Krotz Springs refineries")
matter("share repurchases", "VL35", PO["VL35"], "8-K of 2008-02-29", r"VALERO BOARD APPROVES \$3 BILLION SHARE BUYBACK")
matter("refineries under review", "VL19", PREL["Q1 2008"], "Q1 2008 release", r"we recently initiated a process to explore strategic alternatives for our Ardmore refinery\.")
matter("the cycle", "VL19", PREL["Q1 2008"], "Q1 2008 release", r"The refining business has always been seasonal, volatile, and cyclical\.")
matter("refineries under review", "VL21", PREL["Q2 2008"], "Q2 2008 release", r"we have not yet received a proposal that we believe is in the best interest of our employees and shareholders, so these refineries remain under strategic review\.")
matter("Krotz Springs refinery", "VL22", PREL["Q3 2008"], "Q3 2008 release", r"pre-tax gain of \$305 million on the sale of its Krotz Springs, Louisiana refinery to a subsidiary of Alon USA Energy, Inc\., which was effective July 1, 2008\.")
matter("the cycle", "VL25", PREL["Q1 2009"], "Q1 2009 release", r"the refining business continues to be volatile and cyclical\.")
matter("ethanol", "VL25", PREL["Q1 2009"], "Q1 2009 release", r"we entered the ethanol business by agreeing to buy seven ethanol plants from VeraSun\.")
matter("refinery in the Netherlands", "VL26", PO["VL26"], "8-K of 2009-05-20", r"the company has entered into an agreement to acquire The Dow Chemical Company’s \(NYSE: DOW\) 45% interest in the Total Raffinaderij Nederland N\.V\. \(TRN\) for an enterprise value expected to be approximately \$725 million, including working capital and inventories\.")
matter("share issue", "VL28", PO["VL28"], "8-K of 2009-06-09", r"relating to the issuance and sale of 40,000,000 shares of common stock, par value \$0\.01 per share, of the Company \(the “Shares”\)\.")
matter("refinery in the Netherlands", "VL29", PO["VL29"], "8-K of 2009-06-19", r"the company does not expect to acquire The Dow Chemical Company’s \(NYSE: DOW\) 45% interest in the Total Raffinaderij Nederland N\.V\. \(TRN\)\.")
matter("Aruba refinery", "VL30", PREL["Q2 2009"], "Q2 2009 release", r"The previously announced shutdown of our Aruba refinery was completed in mid-July mainly because of very poor margins\.")
matter("Delaware City refinery", "VL31", PO["VL31"], "8-K of 2009-09-08", r"intends to shut down the coker and gasifier complex at the Delaware City refinery\.")
matter("Aruba refinery", "VL32", PREL["Q3 2009"], "Q3 2009 release", r"we extended the plantwide shutdown of the Aruba refinery\.")
matter("dividend", "VL33", PO["VL33"], "Q3 2009 10-Q", r"we announced that if industry conditions do not improve measurably for 2010, our board of directors would evaluate a reduction in the amount of our quarterly dividend payment\.")
matter("Delaware City refinery", "VL34", PO["VL34"], "8-K of 2009-11-24", r"it intends to permanently shut down its Delaware City refinery due to financial losses caused by very poor economic conditions, significant capital spending requirements and high operating costs\.")
MATTERS.sort(key=lambda m_: m_["published"])

# ══════════════════════════════════════════════════════════════════
# 6. History vintages: the ten fiscal years to the latest one, each year from the latest filing that reports it
# ══════════════════════════════════════════════════════════════════
def eps_of(y, v):
    if y in ADJ:
        return [x for x in ADJ[y] if pub(x[1]) <= pub(K[v])][-1]
    k = max(k for k, yy in EPS if yy == y and k <= v)
    return EPS[(k, y)], K[k]


def rev_of(y, v):
    k = max(k for k, yy in REV if yy == y and k <= v)
    return REV[(k, y)], K[k]


def shares_of(y, v):
    if y in SH:
        return SH[y]
    k = max(k for k, yy in (x for x in SH if isinstance(x, tuple)) if yy == y and k <= v)
    return SH[(k, y)], K[k]


ADJ_DOC = {"VL2": "FY1999 10-K, before inventory write-downs of $1.98 a share", "VL6": "Q4 2003 release", "VL8": "Q4 2004 release", "VL12": "Q4 2006 release",
           "VL16": "Q4 2007 release", "VL23": "Q4 2008 release, before the goodwill impairment loss"}
VINTAGES = []
for v in (2006, 2007, 2008):
    p, yrs = P10K[v], range(v - 9, v + 1)
    e, r, s = ({y: f(y, v) for y in yrs} for f in (eps_of, rev_of, shares_of))
    ST = r"(?i)^CONSOLIDATED STATEMENTS OF INCOME"
    pre3 = row(p, r"Income (\(loss\) )?(from continuing operations )?before income tax expense", 3, ST)
    tax = row(p, r"Income tax expense", 3, ST)[0]
    ocf = row(p, r"Net cash provided by operating activities", 3)[0]
    cap = -row(p, r"Capital expenditures", 3)[0]
    ta = -row(p, r"Deferred turnaround and catalyst costs", 3)[0]
    bb = -row(p, r"Purchase of (treasury stock|common stock for treasury)", 3)[0]
    paid = -row(p, r"(Common stock dividends|Common and preferred stock dividends|Dividends.*)", 3, r"(?i)^CONSOLIDATED STATEMENTS OF CASH FLOWS")[0]
    inc, pre = rev_of(v, v)[0], pre3[0]
    thr = row(p, r"Total throughput volumes", 3, nth=0)
    a = row(p, r"Operating revenues from external customers", 4, nth=0)
    b = row(p, r"Operating revenues from external customers", 4, nth=1)
    assert a[3] == inc and a[0] + a[1] == inc, (v, a, inc)
    biz = sentence(p, r"We own and operate 1\d refineries located in the United States, Canada, and Aruba")
    mk = sentence(p, r"We also sell refined products through a network of (approximately|about) 5,800 retail and wholesale branded outlets in the United States, Canada, and Aruba\.")
    risk = sentence(p, r"Our financial results are affected by volatile refining margins( and global economic activity)?\.")
    hist = sentence(p, r"Historically, refining margins have been volatile, and (they are likely to|we believe they will) continue to be volatile in the future")
    env = sentence(p, r"new environmental laws and regulations are continuously being enacted or proposed, such as those relating to greenhouse gas emissions and climate change")
    cyc = (f" '{sentence(p, r'Management considered the cyclicality of the refining business')}' in its goodwill test;" if v == 2008 else "")
    if v < 2008:
        assert "cyclical" not in text(p).lower(), v
    adj = "; ".join(f"{y} ${e[y][0]:.2f} ({ADJ_DOC[e[y][1]]})" for y in yrs if y in ADJ)
    note = ("diluted EPS from continuing operations, each year from the latest filing that reports it; the company's own figure without its special items replaces it "
            f"where a filing publishes one for the whole year, on the share basis of that filing: {adj}"
            + ("; the 2005 figure still holds the Lima refinery, sold in 2007" if v >= 2007 else "")
            + f"; {'1997 and ' if v == 2006 else ''}1999 to 2002 are GAAP (no filing read gives another figure); no year is excluded"
            + (" (1998 is a GAAP loss of $0.84 on the share basis of the FY1999 10-K)" if v < 2008 else " (1999 is the first of the ten years; 2008 is a GAAP loss of $2.16)"))
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for d_ in (e, r, s) for x in d_.values()}, key=lambda t: -int(t[2:])))),
        "company": "Valero Energy Corporation", "exchange": "NYSE", "fy_label": f"FY{v % 100:02d}",
        "why": (f"Valero: '{biz}'; '{mk}' Its first risk factor: '{risk}' '{hist}';{cyc} and '{env}' (its own FY{v} 10-K): earnings that move with refining "
                "margins, by the company's own account; no disruption theme is live for a refiner, so the greenhouse-gas wording stays here"),
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "eps_published": {str(y): pub(x[1]) for y, x in e.items()},
        "revenue_usd_b": {str(y): round(x[0] / 1000, 4) for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "shares_published": {str(y): pub(x[1]) for y, x in s.items()},
        "pe_window_start": None, "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pre / inc * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{v % 100:02d} income {'from continuing operations ' if v > 2006 else ''}before income tax expense ${pre:,.0f}M / operating revenues ${inc:,.0f}M (FY{v} 10-K)"
                                      + (", after the $4,069M goodwill impairment loss" if v == 2008 else ""),
        "prev_fy_sales_growth": pct(REV[(v, v - 1)], inc), "prev_fy_throughput_pct": pct(thr[1], thr[0]),
        "prev_fy_throughput_note": f"{thr[0]:,.0f} thousand barrels a day vs {thr[1]:,.0f}, FY{v} 10-K",
        "tax_rate": round(tax / pre, 4),
        "tax_note": f"FY{v % 100:02d} effective rate: income tax expense ${tax:,.0f}M / income {'from continuing operations ' if v > 2006 else ''}before income tax expense ${pre:,.0f}M (FY{v} 10-K)",
        "fcf_b": round((ocf - cap - ta) / 1000, 2), "fcf_label": f"FY{v % 100:02d}",
        "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditures ${cap:,.0f}M and deferred turnaround and catalyst costs ${ta:,.0f}M",
        "cash_return_text": f"${bb:,.0f}M of common stock purchases and ${paid:,.0f}M of dividends paid in FY{v % 100:02d}",
        "business_line": "Refining and Retail", "normalization": note,
        "groups": [["Refining", a[0] / 1000, pct(b[0], a[0])], ["Retail", a[1] / 1000, pct(b[1], a[1])]],
        "groups_basis": f"FY{v % 100:02d} operating revenues from external customers (FY{v} 10-K)"})

# ── dividends: each rate from the first filing read that states it ──
RATE = {2006: (0.12, r"On January 18, 2007, our board of directors declared a regular quarterly cash dividend of \$0\.12 per common share"),
        2007: (0.12, r"On January 17, 2008, our board of directors declared a quarterly cash dividend of \$0\.12 per common share"),
        2008: (0.15, r"On January 20, 2009, our board of directors declared a quarterly cash dividend of \$0\.15 per common share")}
for v, h in zip((2006, 2007, 2008), VINTAGES):
    rate, rx = RATE[v]
    h["dividend_annual"] = round(rate * 4, 2)
    h["dividend_note"] = f"'{sentence(P10K[v], rx)}' (FY{v} 10-K)"
D1 = sentence(PO["VL20"], r"On May 1, 2008, our board of directors declared a regular quarterly cash dividend of \$0\.15 per common share")
DIVIDENDS = [{"published": pub("VL20"), "source": "VL20", "quarterly": 0.15, "note": f"'{D1}' (Q1 2008 10-Q)"}]

# ══════════════════════════════════════════════════════════════════
# 7. Rule T: the annual changes the filings public on 2008-01-04 report, each from the latest filing that reports both years
# ══════════════════════════════════════════════════════════════════
OPS = {}                  # (filing year, year) -> (throughput volumes, throughput margin per barrel, refining cash operating expense per barrel)


def ops(y, yrs, thr, tm, ox):
    for i, yy in enumerate(yrs):
        OPS[(y, yy)] = (thr[i], tm[i], ox[i])


for y in (1999, 2000, 2001):
    ops(y, range(y, y - 3, -1), fixed(P10K[y], r"Refinery Throughput Volumes", 3), fixed(P10K[y], r"Average Throughput Margin per Barrel", 3),
        fixed(P10K[y], r"Cash \(Fixed and Variable\)", 3))
# from the FY2002 10-K each operating table compares two years; the second one compares the two earlier years, and each table prints the total
# before its four regions (so the second total is the sixth row of its label, except for the FY2005 and FY2006 'Total throughput volumes')
p = P10K[2002]
TV = r"Throughput volumes \(thousand barrels per day\)( \(\w\))?"
ops(2002, (2001, 2000), fixed(p, TV, 3, nth=5), fixed(p, r"Throughput margin per barrel", 3, nth=5),
    fixed(p, r"Cash \(fixed and variable\)", 3, TV + r"\.+\s+1,001"))
for y, t in ((2003, 1), (2004, 1), (2005, 1), (2006, 0), (2006, 1)):
    p = P10K[y]
    thr = row(p, TV, 3, nth=5 * t) if y < 2005 else row(p, r"Total throughput volumes", 3, nth=t)
    tm = row(p, r"Throughput margin per barrel( \(\w\))?", 3, nth=5 * t)
    ls = [l for l in text(p).split("\n") if re.match(r"(?i)Throughput margin per barrel( \(\w\))? \|", l)]
    ox = row(p, r"Refining operating expenses", 3, "^" + re.escape(ls[5 * t]))
    ops(y, (y - t, y - t - 1), thr, tm, ox)
# revenue and pre-tax income of one statement of income: (filing year, year) -> ($M, $M)
PT = {}
for y, lab_r, lab_p, anc in ((1999, None, r"taxes\.+", r"^Income \(loss\) from continuing operations before income"), (2000, None, r"INCOME \(LOSS\) BEFORE INCOME TAXES", None),
                             (2001, None, r"Income before income tax expense", None), (2002, None, r"Income before income tax expense", None)):
    v3 = fixed(P10K[y], lab_p, 3, anc)
    for yy, x in zip(range(y, y - 3, -1), v3):
        PT[(y, yy)] = x / 1000 if y < 2002 else x
for y in (2003, 2004, 2005, 2006):
    for yy, x in zip(range(y, y - 3, -1), row(P10K[y], r"Income before income tax expense", 3, r"(?i)^CONSOLIDATED STATEMENTS OF INCOME")):
        PT[(y, yy)] = x
rev3 = {1999: [x / 1000 for x in fixed(P10K[1999], r"Operating revenues", 5, SEL)][:3], 2000: [x / 1000 for x in fixed(P10K[2000], r"OPERATING REVENUES", 5, SEL)][:3]}
REVT = {**{k_: x for k_, x in REV.items() if k_[0] <= 2006}, **{(y, y - i): x for y, xs in rev3.items() for i, x in enumerate(xs)}}
KEYS = ("throughput", "tmargin", "opex")
RT = {k_: {"unit": 1, "lower_is_better": k_ == "opex", "raw": {}, "values": {}, "sources": {}} for k_ in ("throughput", "tmargin", "revenue", "opex")}
RT["pretax_margin"] = {"unit": 10, "lower_is_better": False, "raw": {}, "values": {}, "sources": {}}
for y in range(1998, 2007):
    f = max(k_ for k_, yy in OPS if yy == y and (k_, y - 1) in OPS)
    for i, key in enumerate(KEYS):
        a, b = OPS[(f, y - 1)][i], OPS[(f, y)][i]
        RT[key]["raw"][str(y)], RT[key]["values"][str(y)], RT[key]["sources"][str(y)] = [a, b], pct(a, b, 2), K[f]
    f = max(k_ for k_, yy in REVT if yy == y and (k_, y - 1) in REVT)
    a, b = REVT[(f, y - 1)], REVT[(f, y)]
    RT["revenue"]["raw"][str(y)], RT["revenue"]["values"][str(y)], RT["revenue"]["sources"][str(y)] = [a, b], pct(a, b, 2), K[f]
    f = max(k_ for k_, yy in PT if yy == y and (k_, y - 1) in PT)
    a, b, pa, pb = REVT[(f, y - 1)], REVT[(f, y)], PT[(f, y - 1)], PT[(f, y)]
    RT["pretax_margin"]["raw"][str(y)] = [a, b, pa, pb]
    RT["pretax_margin"]["values"][str(y)] = round((pb / b - pa / a) * 10000, 1)
    RT["pretax_margin"]["sources"][str(y)] = K[f]
for k_, t in RT.items():
    x = sorted(t["values"].values())
    n, u = len(x), t["unit"]
    med = x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2
    worst, best = (x[-1], x[0]) if t["lower_is_better"] else (x[0], x[-1])
    r_ = lambda z: math.floor(z / u + 0.5) * u
    t["thresholds"] = {"BEAR": r_(2 * worst - med), "BASE": r_(worst), "BULL": r_(med), "XBULL": r_(best)}
    print(k_, t["values"], t["thresholds"])

FACTS = {
    "_doc": ("Point-in-time fact sheet for VLO retrospectives (retro/build_vlo.py), generated by retro/generators/vlo/gen_vlo.py from Valero's own "
             "filings (CIK 1035002; retro/README.md, 'VLO'). Every value is tied to a source and becomes visible only on or after that source's "
             "'published' date ('filed' keeps the acceptance time, US Eastern; a filing accepted after the 16:00 ET close is dated the next trading "
             "day). Per-share facts published before the two-for-one splits of 2004 and 2005 stay as published; the builder puts them on the AS_OF share "
             "basis ('eps_published', 'shares_published'). A print's growth rates and margin are derived from the raw figures of its own release "
             "('raw'); 'restated' holds what its 10-Q changed, from the 10-Q's date. 'interim_updates' holds the company's EPS figure for a quarter "
             "before its release and 'company_matters' its words on deals and closures, both text only. rule_t holds the annual values behind the "
             "engine's signal thresholds. Extend the generator, never this file by hand."),
    "ticker": "VLO",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": [], "interim_updates": INTERIMS, "company_matters": MATTERS, "dividends": DIVIDENDS,
    "events": [], "company_names": [],
    "splits": [{"published": pub("VL9"), "source": "VL9", "effective": "2004-10-08", "ratio": 2,
                "note": quote(P10K[2004], "a two-for-one stock split, which was effected in the form of a stock dividend distributed on October 7, 2004") + "; split-adjusted trading from October 8, 2004"},
               {"published": pub("VL11"), "source": "VL11", "effective": "2005-12-16", "ratio": 2,
                "note": quote(P10K[2005], "two separate two-for-one stock splits, which were effected in the form of common stock dividends distributed on December 15, 2005 and October 7, 2004") + "; split-adjusted trading from December 16, 2005"}],
    "rule_t": {"_doc": ("Rule T values behind the engine's signal thresholds (retro/README.md, 'VLO'): the changes of 1998 to 2006, inside the decade of the "
                        "FY2006 10-K, the vintage public on 2008-01-04 (1997-2006). Each change comes from the latest filing published by then that "
                        "reports both years on one basis. Operating expense per barrel is the cash (fixed and variable) line to the FY2002 10-K and "
                        "'Refining operating expenses' after it."), **RT},
}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("VLO.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(VINTAGES)} vintages, {len(SOURCES)} sources")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_vlo.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
