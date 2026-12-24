#!/usr/bin/env python3
"""
Extend retro/facts/RHO.json (Roche Holding Ltd, SIX Swiss Exchange: RO, Swiss francs) with 2010-2013: the facts public from 2010-01-01 to
2013-12-31, from the company's reports and releases.

    python3 retro/generators/rho/fetch_rho.py DIR
    python3 -I retro/generators/rho/gen_rho.py DIR                  # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/rho/gen_rho_2010.py DIR [--check]
    python3 -I retro/tools/verbatim.py DIR/checklist_rho_2010.json

Every earlier source, vintage, print, outlook, dividend and note is asserted unchanged (BASE_SHA is the committed 2008-2009 sheet): this script
only appends. Every figure is read by a pattern in its own document and every rate is computed. From the accounts of 2010 the company prints no
'EPS before exceptional items' but a table that leads from IFRS to Core results: EPS is then Core EPS with the amortisation of intangible assets
put back (the same rule: the listed one-offs out, amortisation kept), and 2009 is taken from the 2010 report on that basis.
--check compares the output with the committed sheet (cut back to its base first). Later ranges append to this sheet: keep it byte-stable.
"""
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "retro", "facts", "RHO.json")
sys.path[:0] = [os.path.join(ROOT, "retro"), HERE]
import retro_tool  # noqa: E402
from fetch_rho import URLS  # noqa: E402

D, CHECK = sys.argv[1], "--check" in sys.argv
FIRST, CUT, BASE_SOURCES = "2010-01-01", "2013-12-31", 20
BASE_SHA = "4f2a7486764ede7b5de4ec94eae04c97e372d271cadecaeaaa8c05f689cf9147"
CHECKLIST = {}
_c = retro_tool.chart("RO.SW")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
_q = _c["indicators"]["quote"][0]
PX = {_day(t): _q["close"][i] for i, t in enumerate(_c["timestamp"]) if _q["close"][i] is not None and _q["volume"][i]}      # a row without volume is no trade
DAYS = sorted(PX)
nxt = lambda day: next(d for d in DAYS if d > day)

# ── the base: the 2008-2009 sheet (a sheet already extended is cut back to it) ──
LISTS = ("history_vintages", "prints", "unreached_prints", "guides", "dividends", "notes", "events", "company_names", "splits", "distributions")
NEW_KEYS = ("_doc_2010_2013", "price_basis_2010_2013", "theme_reads", "release_dates_2010_2013")
with open(OUT, encoding="utf-8") as fh:
    SHEET = fh.read()
dump = lambda f: json.dumps(f, ensure_ascii=False, indent=1) + "\n"
BASE = json.loads(SHEET)
for k in NEW_KEYS:
    BASE.pop(k, None)
BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= BASE_SOURCES}
for k in LISTS:
    BASE[k] = [x for x in BASE[k] if x["published"] < FIRST]
assert hashlib.sha256(dump(BASE).encode()).hexdigest() == BASE_SHA, "the 2008-2009 facts differ from the committed sheet"
F = copy.deepcopy(BASE)
norm = lambda s: re.sub(r"\s+", " ", s)
_TXT = {}


def text(f):
    if f not in _TXT:
        with open(os.path.join(D, f + ".txt"), encoding="utf-8", errors="replace") as fh:
            _TXT[f] = norm(fh.read())
    return _TXT[f]


def quote(f, s):
    """Assert s (whitespace collapsed) is in document f; record it for verbatim.py."""
    s = norm(s)
    assert s in text(f), (f, s[:200])
    lst = CHECKLIST.setdefault(os.path.join(D, f + ".txt"), [])
    if s not in lst:
        lst.append(s)
    return s


N = r"(\(?[-–+]?\d{1,3}(?:,\d{3})*(?:\.\d+)?\)?|(?<= )–(?= ))"      # a figure: commas between thousands, a decimal point, brackets or a dash for a minus; a lone dash is nil


def num(t):
    if t in "–-":
        return 0.0
    neg = t.startswith("(") or t[0] in "-–"
    return (-1 if neg else 1) * float(re.sub(r"[(),+–-]", "", t))


def grab(f, pat, nth=0, after=None):
    """The figures at the '#' marks of the nth match of a pattern (after an anchor); the matched text goes to the checklist."""
    t = text(f)
    lo = 0 if after is None else re.search(after, t).start()
    ms = list(re.finditer(pat.replace("#", N), t[lo:]))
    assert len(ms) > nth, (f, pat, len(ms))
    quote(f, ms[nth].group(0))
    v = [num(x) for x in ms[nth].groups()]
    return v[0] if len(v) == 1 else v


pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
# ══════════════════════════════════════════════════════════════════
# 1. Sources. Roche releases before the open; each counts from the next trading day. An annual report comes out with the year's results.
# ══════════════════════════════════════════════════════════════════
SID, PUB, DATES = {}, {}, {}
NEXT = "so used from the next trading day"
OWN = "the company's own server"


def source(f, title, supports, day, filed=None, evidence=None, published=None):
    sid = f"RH{BASE_SOURCES + 1 + len(SID)}"
    published = published or day
    assert FIRST <= published <= CUT, (f, published)
    SID[f], PUB[f] = sid, published
    F["sources"][sid] = {"published": published, "filed": filed or f"released {day}, {NEXT}", "title": title, "url": URLS[f], "supports": supports, "file": f + ".txt"}
    if evidence:
        DATES[sid] = evidence
    return f


WP, MP = "reprinted by World Pharma News", "reprinted by Marktpuls"
RP = lambda d: f"the reprint is dated {d}"
AR09 = source("ar2009", "Roche Annual Report 2009 (Business Report and Finance Report)", "2009 results before exceptional items, ten-year overview, dividend, 2010 outlook, share prices", "2010-02-03",
              f"released 2010-02-03 with the annual results, {NEXT}", "news items of 3 February 2010 (swissinfo.ch 07:10 UTC, thepharmaletter.com); the finance report's own file was made on 26 January 2010")
Q110 = source("q12010", f"Roche first-quarter 2010 sales release ({WP})", "Q1 2010 sales growth", "2010-04-15", evidence="news item of 15 April 2010 (thepharmaletter.com 10:03 UTC); " + RP("28 April 2010"))
H110 = source("h12010", f"Roche half-year 2010 release ({WP})", "H1 2010 sales growth", "2010-07-22", evidence="the Half-Year Report 2010 was approved for issue on 21 July 2010; " + RP("23 July 2010"))
HY10 = source("hy2010", f"Roche Half-Year Report 2010 ({OWN})", "H1 2010 operating profit and EPS before exceptional items, 2010 outlook", "2010-07-22", evidence="approved for issue by the board on 21 July 2010, published with the release")
S310 = source("9m2010", f"Roche nine-month 2010 sales release ({WP})", "nine-month 2010 sales growth, outlook", "2010-10-14", evidence="the release's own dateline (Basel, 14 October 2010) as a search result shows it; " + RP("20 October 2010"))
OPEX = source("opex", f"Roche release on the Operational Excellence programme ({WP})", "savings, jobs and costs planned", "2010-11-17", evidence="the reprint's date; the Annual Report 2010 names 17 November 2010")
AR10 = source("ar2010", "Roche Business Report 2010", "2011 outlook", "2011-02-02", f"released 2011-02-02 with the annual results, {NEXT}", "World Pharma News reprints the results release under 2 February 2011")
FR10 = source("fr2010", "Roche Finance Report 2010", "2009 and 2010 Core results reconciled to IFRS, ten-year overview, dividend, share prices", "2011-02-02", f"released 2011-02-02 with the annual results, {NEXT}",
              "the file was closed on 31 January 2011")
Q111 = source("q12011", f"Roche first-quarter 2011 sales release ({WP})", "Q1 2011 sales growth, outlook", "2011-04-14", evidence="the company's own copy is dated Basel, 14 April 2011; " + RP("18 April 2011"))
H111 = source("r2011h1", f"Roche half-year 2011 release ({OWN})", "H1 2011 sales growth and Core results reconciled to IFRS, outlook", "2011-07-21", evidence="dated Basel, 21 July 2011")
S311 = source("9m2011", f"Roche nine-month 2011 sales release ({WP})", "nine-month 2011 growth by division, outlook", "2011-10-13", evidence="the company's own copy is dated Basel, 13 October 2011; " + RP("14 October 2011"))
T311 = source("r20119m", f"Roche nine-month 2011 sales release ({OWN})", "nine-month 2011 Group sales", "2011-10-13", evidence="dated Basel, 13 October 2011")
IL1 = source("illumina1", "Roche media release on its proposal for Illumina (SEC, Schedule TO-C)", "Illumina offer price", "2012-01-25", f"filed with the SEC on 2012-01-25, {NEXT}", published=nxt("2012-01-25"))
FR11 = source("fr2011", "Roche Finance Report 2011", "2011 Core results reconciled to IFRS, ten-year overview, dividend, share prices", "2012-02-01", f"released 2012-02-01 with the annual results, {NEXT}",
              "the file was closed on 27 January 2012; the results release is dated Basel, 1 February 2012")
AR11 = source("ar2011", f"Roche Annual Report 2011 ({OWN})", "read for the themes only", "2012-02-01", f"released 2012-02-01 with the annual results, {NEXT}", "the file was closed on the morning of 1 February 2012")
Y11 = source("fy2011", f"Roche full-year 2011 release ({WP})", "2012 outlook", "2012-02-01", evidence="the company's own copy is dated Basel, 1 February 2012; " + RP("7 February 2012"))
Q112 = source("q12012", f"Roche first-quarter 2012 sales release ({WP})", "Q1 2012 sales growth, outlook, Illumina", "2012-04-12", evidence="the company's own copy is dated Basel, 12 April 2012; " + RP("13 April 2012"))
T112 = source("r2012q1", f"Roche first-quarter 2012 sales release ({OWN})", "Q1 2012 sales growth in francs", "2012-04-12", evidence="dated Basel, 12 April 2012")
IL2 = source("illumina2", "Roche media release on not extending its offer for Illumina (SEC, Schedule TO exhibit (a)(5)(xxxiv))", "Illumina offer not extended", "2012-04-18",
             f"filed with the SEC on 2012-04-18 after the Zurich close, {NEXT}", published=nxt("2012-04-18"))
IL3 = source("illumina3", "Schedule TO amendment on the expired offer for Illumina (SEC)", "Illumina offer expired", "2012-04-20", f"filed with the SEC on 2012-04-20 after the Zurich close, {NEXT}", published=nxt("2012-04-20"))
NUT = source("nutley", f"Roche release on the closure of Nutley ({WP})", "site closure and jobs", "2012-06-26", evidence="the reprint's date")
H112 = source("r2012h1", f"Roche half-year 2012 release ({OWN})", "H1 2012 sales growth, outlook", "2012-07-26", evidence="dated Basel, 26 July 2012")
HY12 = source("hy2012", f"Roche Half-Year Report 2012 ({OWN})", "H1 2012 Core results reconciled to IFRS", "2012-07-26", evidence="the file was closed on 24 July 2012, published with the release")
S312 = source("9m2012", f"Roche nine-month 2012 sales release ({WP})", "nine-month 2012 sales growth, outlook", "2012-10-16", evidence="the reprint's date and the company's own copy")
T312 = source("r20129m", f"Roche nine-month 2012 sales release ({OWN})", "nine-month 2012 sales growth in francs and by division", "2012-10-16", evidence="dated Basel, 16 October 2012")
FR12 = source("fr2012", "Roche Finance Report 2012", "2012 Core results reconciled to IFRS, ten-year overview, dividend, share prices", "2013-01-30", f"released 2013-01-30 with the annual results, {NEXT}",
              "the file was closed on the morning of 30 January 2013")
Y12 = source("fy2012", f"Roche full-year 2012 release ({MP})", "2013 outlook", "2013-01-30", evidence="the reprint is stamped 30 January 2013, 07:02")
IAS = source("ias19", f"Roche investor update on IAS 19 revised ({MP})", "2012 results restated", "2013-03-21", evidence="the reprint is stamped 21 March 2013, 07:13; the Half-Year Report 2013 names the update of 21 March 2013")
Q113 = source("q12013", f"Roche first-quarter 2013 sales release ({WP})", "Q1 2013 sales growth", "2013-04-11", evidence="the reprint's date and the company's own copy")
T113 = source("r2013q1", f"Roche first-quarter 2013 sales release ({OWN})", "Q1 2013 sales growth in francs and by division, outlook", "2013-04-11", evidence="dated Basel, 11 April 2013")
H113 = source("r2013h1", f"Roche half-year 2013 release ({OWN})", "H1 2013 sales growth, outlook", "2013-07-25", evidence="dated Basel, 25 July 2013")
HY13 = source("hy2013", f"Roche Half-Year Report 2013 ({OWN})", "H1 2013 Core results reconciled to IFRS", "2013-07-25", evidence="the file was closed on 24 July 2013, published with the release")
S313 = source("9m2013", f"Roche nine-month 2013 sales release ({WP})", "nine-month 2013 sales growth", "2013-10-17", evidence="the reprint's date and the company's own copy")
T313 = source("r20139m", f"Roche nine-month 2013 sales release ({OWN})", "nine-month 2013 sales growth in francs and by division, outlook", "2013-10-17", evidence="dated Basel, 17 October 2013")
for f, s in ((AR09, "Annual General Meeting on 2 March 2010"), (Q110, "28 April 2010"), (H110, "23 July 2010"), (HY10, "approved for issue by the Board of Directors on 21 July 2010"), (S310, "20 October 2010"),
             (OPEX, "17 November 2010"), (AR10, "On 17 November 2010 the Group announced"), (AR10, "Annual General Meeting on 1 March 2011"), (Q111, "18 April 2011"), (H111, "Basel, 21 July 2011"),
             (S311, "14 October 2011"), (T311, "Basel, 13 October 2011"), (Y11, "07 February 2012"), (Q112, "13 April 2012"), (T112, "Basel, 12 April 2012"), (NUT, "26 June 2012"),
             (H112, "Basel, 26 July 2012"), (S312, "16 October 2012"), (T312, "Basel, 16 October 2012"), (Y12, "Basel, 30 January 2013"), (IAS, "21. März 2013 - 07:13"), (Q113, "11 April 2013"),
             (T113, "Basel, 11 April 2013"), (H113, "Basel, 25 July 2013"), (HY13, "Investor Update on 21 March 2013"), (S313, "17 October 2013"), (T313, "Basel, 17 October 2013")):
    quote(f, s)

# ══════════════════════════════════════════════════════════════════
# 2. Annual history: 2009 as its own report prints it (before exceptional items), then Core EPS with amortisation put back
# ══════════════════════════════════════════════════════════════════
ov = {}
for f, y0, e3, e7 in ((AR09, 2000, "11,126", None), (FR10, 2001, "6,438", None), (FR11, 2002, "7,993", None), (FR12, 2003, "8,609", None)):
    a = grab(f, rf"Sales # # # EBITDA {e3}")
    b = grab(f, " ".join(str(y) for y in range(y0 + 3, y0 + 10)) + " # # # # # # #")
    ov[f] = dict(zip(range(y0, y0 + 10), a + b))
SALES = {int(y): x * 1000 for v in BASE["history_vintages"] for y, x in v["revenue_chf_b"].items()}
SALES.update({y: ov[f][y] for f, y in ((AR09, 2009), (FR10, 2010), (FR11, 2011), (FR12, 2012))})
assert [SALES[y] for y in (2009, 2010, 2011, 2012)] == [49051, 47473, 42531, 45499]
assert all(abs(SALES[y] - x) < 0.5 for v in ov.values() for y, x in v.items()), "an overview restates an older year"

e09 = grab(AR09, r"Earnings per share \(diluted\) \(CHF\) # # # #")
assert e09 == [11.37, 10.28, 12.19, 11.04]
CORE = {2010: grab(FR10, r"Core earnings per share \(diluted\) \(CHF\) # #"), 2011: grab(FR11, r"Core earnings per share \(diluted\) \(CHF\) # #"), 2012: grab(FR12, r"Core earnings per share \(diluted\) \(CHF\) # #")}
CNT = {2010: grab(FR10, r"in issue used to calculate diluted earnings per share # # Core"), 2011: grab(FR11, r"used to calculate diluted earnings per share # # Core"),
       2012: grab(FR12, r"used to calculate diluted earnings per share # # Core")}
assert CORE == {2010: [12.78, 12.34], 2011: [12.30, 12.78], 2012: [13.62, 12.30]} and CNT == {2010: [857, 859], 2011: [851, 857], 2012: [855, 851]}, (CORE, CNT)
# the reconciliations: one row holds IFRS, global restructuring, intangibles amortisation, impairment, alliances, legal, (global issues,) tax benefit, core
ANCH = lambda y: rf"Core results reconciliation – {y} (?:\| )?in millions of CHF"
row = lambda f, y, lab, n: grab(f, lab + " #" * n, 0, ANCH(y))
ROCHE = "– \\x07?Roche shareholders"      # the 2012 report holds a control character there
COLS = {(2009, FR10): 8, (2010, FR10): 8, (2010, FR11): 8, (2011, FR11): 9, (2011, FR12): 9, (2012, FR12): 9}
REC = {}
for (y, f), n in COLS.items():
    op, sh, sales = row(f, y, "Operating profit", n), row(f, y, ROCHE, n), row(f, y, "Sales", n)
    assert sales[0] == sales[-1] == SALES[y] and abs(sum(op[:-1]) - op[-1]) < 1.5 and abs(sum(sh[:-1]) - sh[-1]) < 1.5, (y, f, op, sh)
    v = {"core_op": op[-1], "amort_op": op[2], "core_net": sh[-1], "amort_net": sh[2], "ifrs_net": sh[0]}
    assert REC.setdefault(y, v) == v, (y, f, "a later report restates the table")
kept = lambda core, amort, shares: round(core - amort / shares, 2)      # Core EPS with the amortisation of intangible assets put back
EPS = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_normalized"].items()}
NEW = {2009: kept(CORE[2010][1], REC[2009]["amort_net"], CNT[2010][1]), 2010: kept(CORE[2010][0], REC[2010]["amort_net"], CNT[2010][0]),
       2011: kept(CORE[2011][0], REC[2011]["amort_net"], CNT[2011][0]), 2012: kept(CORE[2012][0], REC[2012]["amort_net"], CNT[2012][0])}
assert NEW == {2009: 11.81, 2010: 12.30, 2011: 11.90, 2012: 13.21}, NEW
quote(AR09, "Does not include impairment of intangible assets of 286 million Swiss francs")
quote(FR10, "Amortisation and impairment of intangible assets (see Note 14) are excluded.")
quote(FR11, "Previously only core EPS")
quote(FR11, "This is the same concept that was previously labelled as ‘Local currencies’")

# the restated 2012 (IAS 19 revised), from its own release
ri = grab(IAS, r"Net income 11,878 \(113\) # 6,035 \(56\) # Attributable to - Roche shareholders 11,643 \(112\) # 5,922 \(56\) #")
rc = grab(IAS, r"Diluted \(CHF\) 13\.62 \(0\.13\) # 6\.94 \(0\.06\) #")
rr = grab(IAS, r"Diluted \(CHF\) 11\.16 \(0\.13\) # 4\.99 \(0\.06\) #")
rt = grab(IAS, r"Profit before taxes 12,323 \(164\) # 5,511 \(81\) 5,430 Income taxes \(2,550\) 51 #")
assert ri == [11765, 5979, 11531, 5866] and rc == [13.49, 6.88] and rr == [11.03, 4.93] and rt == [12159, -2499], (ri, rc, rr, rt)
R12 = kept(rc[0], REC[2012]["amort_net"], CNT[2012][0])
assert R12 == 13.08, R12

REP = {int(y): x for v in BASE["history_vintages"] for y, x in v["eps_reported"].items()}
REP[2009] = grab(FR10, r"\(CHF\) 10\.11 # \+12 Dividend")
d11, d12 = grab(FR11, r"Diluted EPS \(CHF\) # #"), grab(FR12, r"Diluted EPS \(CHF\) # #")
REP.update({2010: d11[1], 2011: d11[0], 2012: d12[0]})
assert [REP[y] for y in (2009, 2010, 2011, 2012)] == [9.02, 10.11, 10.98, 11.16] and d12[1] == 10.98, REP
SH = {int(y): x for v in BASE["history_vintages"] for y, x in v["shares_m"].items()}
c09 = grab(AR09, r"securities in issue used to calculate diluted earnings per share # # # # Earnings")
SH.update({2009: c09[0], 2010: CNT[2010][0], 2011: CNT[2011][0], 2012: CNT[2012][0]})
assert c09 == [859, 861, 859, 861]

# ── the accounts of the latest years ──
S2 = {2009: [49051.0, 45617.0], 2010: [47473.0, 49051.0], 2011: [42531.0, 47473.0], 2012: [45499.0, 42531.0]}
o9 = grab(AR09, r"Operating profit before exceptional items # # \+8 \+14")
OP = {2009: o9, **{y: [REC[y]["core_op"] - REC[y]["amort_op"], REC[y - 1]["core_op"] - REC[y - 1]["amort_op"]] for y in (2010, 2011, 2012)}}
assert OP == {2009: [15012, 13896], 2010: [15972, 15560], 2011: [14629, 15972], 2012: [16630, 14629]}, OP
NET = {2009: grab(AR09, r"\(before exceptional items\) # 9,001"), **{y: REC[y]["core_net"] - REC[y]["amort_net"] for y in (2010, 2011, 2012)}}
PRE, TAX, CF, CX, DEBT, DIV = {}, {}, {}, {}, {}, {}
t9 = grab(FR10, r"Profit before taxes 11,211 # \+10"), grab(FR10, r"Income taxes \(2,320\) # \+35")
PRE[2009], TAX[2009] = grab(AR09, r"Profit before taxes # 14,161"), grab(AR09, r"Income taxes # \(3,305\)") + grab(AR09, r"Income taxes on exceptional items # \(12\)")
assert t9 == (PRE[2009], TAX[2009]) == (10232, -1722), (t9, PRE, TAX)      # exceptional items included, as in the earlier years
for y, f in ((2010, FR10), (2011, FR11), (2012, FR12)):
    PRE[y], TAX[y] = row(f, y, "Profit before taxes", COLS[y, f])[0], row(f, y, "Income taxes", COLS[y, f])[0]
for y, f in ((2009, AR09), (2010, FR10), (2011, FR11), (2012, FR12)):
    CF[y] = grab(f, r"Total cash flows from operating activities # #")[0]
    a = grab(f, r"Purchase of property, plant and equipment # # Purchase of intangible assets # #")
    CX[y] = [a[0], a[2]]
DEBT = {2009: grab(AR09, r"Net cash \(debt\) # 16,682"), 2010: grab(FR10, r"Net cash \(debt\) # \(23,867\)"), 2011: grab(FR11, r"Net debt # \(19,157\)"), 2012: grab(FR12, r"Net debt # \(15,566\)")}
DIV = {2009: grab(AR09, r"Dividend per share 2\) in CHF # 5\.00"), 2010: grab(FR10, r"Dividend per share # 6\.00 \+10"), 2011: grab(FR11, r"Dividend per share \(CHF\) 1\) # 6\.60"),
       2012: grab(FR12, r"Dividend per share \(CHF\) 1\) # 6\.80")}
assert CF == {2009: 16877, 2010: 14342, 2011: 12954, 2012: 15005} and DEBT == {2009: -23867, 2010: -19157, 2011: -15566, 2012: -10599} and DIV == {2009: 6.0, 2010: 6.6, 2011: 6.8, 2012: 7.35}, (CF, DEBT, DIV)
DV = {2009: grab(AR09, r"Sales # # – 49,051"), 2010: grab(FR10, r"Sales # # – 47,473"), 2011: grab(FR11, r"Sales # # – 42,531"), 2012: grab(FR12, r"Sales # # – 45,499")}
LG = {2009: r"Pharmaceuticals 2009 # 36\.3 2008 \+4\.7 36\.1 Diagnostics 2009 # 11\.9 2008 \+10\.5 12\.3 Group 2009 # 30\.6", 2010: r"Pharmaceuticals 2010 # 39\.9 2009 \+10\.9 38\.0 Diagnostics 2010 # 21\.1 2009 \+8\.7 17\.3 Group 2010 # 34\.9",
      2011: r"Pharmaceuticals 2011 # 40\.9 2010 –1\.6 39\.9 Diagnostics 2011 # 22\.4 2010 \+7\.6 21\.1 Group 2011 # 35\.6", 2012: r"Pharmaceuticals 2012 # 44\.0 2011 \+0\.1 40\.9 Diagnostics 2012 # 21\.3 2011 \+5\.9 22\.4 Group 2012 # 37\.7"}
LC = {y: grab(f, LG[y]) for y, f in ((2009, AR09), (2010, FR10), (2011, FR11), (2012, FR12))}
assert LC == {2009: [10.9, 8.7, 10.5], 2010: [-1.6, 7.6, 0.3], 2011: [0.1, 5.9, 1.4], 2012: [4.7, 3.9, 4.5]}, LC

# ══════════════════════════════════════════════════════════════════
# 3. The results published: a half-year or a full year, each against the year before as public on its day
# ══════════════════════════════════════════════════════════════════
half = lambda core, amort, sales, eps, eps_amort, shares, **more: {
    "sales": sales, "op": [a - b for a, b in zip(core, amort)], "eps": [round(a - b, 2) for a, b in zip(eps, eps_amort)], "shares_m": shares,
    "core_op": core, "amortisation": amort, "core_eps": eps, **more}
hy = grab(HY10, r"Sales # # \+3 \+5"), grab(HY10, r"Operating profit before exceptional items # # \+10 \+11"), grab(HY10, r"Earnings per share \(diluted\) \(CHF\) # # # #")
hn = grab(HY10, r"securities in issue used to calculate diluted earnings per share # # # # Earnings")
assert hy == ([24636, 24006], [8756, 7970], [6.58, 6.03, 6.91, 6.32]) and hn[0] == 859, (hy, hn)
# H1 2011, against H1 2010: the release prints its own per-share table; 2010's amortisation is in the Half-Year Report 2010 (after tax with the impairments, split by amount)
q = lambda f, lab, n, a: grab(f, lab + " #" * n, 0, a)
HR = r"Core results reconciliation [-–] six months ended 30 June {} (?:\| )?in millions of CHF"
quote(H111, "EPS 6.04 0.32 0.20 0.05 0.00 0.00 0.04 0.03 6.68")
quote(H111, "Operating profit 7,460 391 267 64 3 2 64 - 8,251")
o11 = grab(H111, r"Core operating profit # # -10 \+5")
c11 = grab(H111, r"Core Earnings per Share \(CHF\) # # -4 \+10")
s11 = grab(H111, r"Group sales # # -12 0")
ap = grab(HY10, r"Amortisation of intangible assets 2 # 396"), grab(HY10, r"Amortisation and impairment of intangible assets 1\) # 408 — Income taxes \(135\) \(142\) — Non-controlling interests – \(13\) # 253")
assert o11 == [8251, 9159] and c11 == [6.68, 6.95] and s11 == [21671, 24636] and ap == (311, [413, 278]), (o11, c11, s11, ap)
am10 = round(ap[0] * ap[1][1] / ap[1][0] / hn[2], 4)
r12 = {k: q(HY12, lab, n, HR.format(y)) for k, lab, n, y in (("op", "Operating profit", 8, 2012), ("net", ROCHE, 8, 2012), ("op0", "Operating profit", 9, 2011), ("net0", ROCHE, 9, 2011))}
r13 = {k: q(HY13, lab, 8, HR.format(y)) for k, lab, y in (("op", "Operating profit", 2013), ("net", ROCHE, 2013), ("op0", "Operating profit", 2012), ("net0", ROCHE, 2012))}
e12, n12 = grab(HY12, r"Core earnings per share \(diluted\) \(CHF\) # #"), grab(HY12, r"used to calculate diluted earnings per share # # Core")
e13, n13 = grab(HY13, r"Core earnings per share \(diluted\) \(CHF\) # #"), grab(HY13, r"used to calculate diluted earnings per share \(millions\) 14 # #")
s12, s13 = grab(HY12, r"Sales # # \+3 \+4"), grab(HY13, r"Sales # # \+4 \+5")
assert e12 == [6.94, 6.68] and e13 == [7.58, 6.88] and s12 == [22423, 21671] and s13 == [23295, 22423] and n12 == [853, 853] and n13 == [864, 853], (e12, e13, s12, s13, n12, n13)
assert (r12["op"][-1], r12["op"][2], r12["op0"][-1], r12["op0"][2]) == (8641, 266, 8251, 267) and (r13["op"][-1], r13["op"][2]) == (9488, 253) and r13["op0"][-1] == 8641, (r12, r13)
RES = {"FY 2009": {"sales": S2[2009], "op": OP[2009], "eps": e09[:2], "shares_m": c09[0]},
       "H1 2010": {"sales": hy[0], "op": hy[1], "eps": hy[2][:2], "shares_m": hn[0]},
       "FY 2010": {"sales": S2[2010], "op": OP[2010], "eps": [NEW[2010], NEW[2009]], "shares_m": CNT[2010][0]},
       "H1 2011": half(o11, [267.0, ap[0]], s11, c11, [0.20, am10], CNT[2010][0]),      # the release prints no share count: the last one published stands
       "FY 2011": {"sales": S2[2011], "op": OP[2011], "eps": [NEW[2011], NEW[2010]], "shares_m": CNT[2011][0]},
       "H1 2012": half([r12["op"][-1], r12["op0"][-1]], [r12["op"][2], r12["op0"][2]], s12, e12, [r12["net"][2] / n12[0], r12["net0"][2] / n12[1]], n12[0]),
       "FY 2012": {"sales": S2[2012], "op": OP[2012], "eps": [NEW[2012], NEW[2011]], "shares_m": CNT[2012][0]},
       "H1 2013": half([r13["op"][-1], r13["op0"][-1]], [r13["op"][2], r13["op0"][2]], s13, e13, [r13["net"][2] / n13[0], r13["net0"][2] / n13[1]], n13[0])}

# ══════════════════════════════════════════════════════════════════
# 4. The history vintages: the four annual reports, and 2012 restated on 21 March 2013
# ══════════════════════════════════════════════════════════════════
shift = lambda s: "".join(chr(ord(c) + 1) for c in s)      # the Annual Report 2009's business part is set in a font whose letters extract one place on
for f in (AR09, AR10, FR10, AR11, FR11, FR12, Y12):
    assert not re.search(r"(?i)\bcyclical", text(f)) and not (f == AR09 and re.search("(?i)" + shift("cyclical"), text(f))), (f, "read the wording first")
WHY = {2009: "'The Group remains firmly focused on prescription drugs and in vitro diagnostics' (Annual Report 2009), which nowhere calls the business cyclical",
       2010: "'Despite strong pressure on prices in the US and in Europe, the Pharmaceuticals and Diagnostics Divisions both posted good results' (Business Report 2010), which nowhere calls the business cyclical",
       2011: "'Continued pressure on prices was more than compensated by increased sales volume and efficiency measures' (release on the 2011 results); the Annual Report 2011 nowhere calls the business cyclical",
       2012: "'We met our financial targets, grew faster than the market' (release on the 2012 results); the Finance Report 2012 nowhere calls the business cyclical"}
quote(AR09, "The Group remains ﬁrmly focused on prescription drugs and in vitro diagnostics.")
quote(AR10, "Despite strong pressure on prices in the US and in Europe, the Pharmaceuticals and Diagnostics Divisions both posted good results")
quote(Y11, "Continued pressure on prices was more than compensated by increased sales volume and efficiency measures.")
quote(Y12, "We met our financial targets, grew faster than the market")
NORM = {2009: BASE["history_vintages"][-1]["normalization"]}
NORM[2010] = NORM[2009].replace("from 2004 'continuing businesses before exceptional items'", "2004-2008 'continuing businesses before exceptional items', from 2009 Core EPS with the amortisation of intangible assets put back")
assert NORM[2010] != NORM[2009]
NORM[2011] = NORM[2012] = NORM[2010]
quote(Q110, "Genentech, United States, is a wholly owned member of the Roche Group. Roche has a majority stake in Chugai Pharmaceutical, Japan")
EV = {2009: {**EPS, 2009: e09[0]}, 2010: {**EPS, **{y: NEW[y] for y in (2009, 2010)}}, 2011: {**EPS, **{y: NEW[y] for y in (2009, 2010, 2011)}}, 2012: {**EPS, **NEW}}


def actuals(fy):
    l, f1 = f"FY{fy % 100:02d}", lambda a: f"CHF {a:,.0f}M"
    (o, o0), (s, s0), e = OP[fy], S2[fy], EV[fy]
    kind = "operating profit before exceptional items" if fy == 2009 else "core operating profit less the amortisation of intangible assets"
    return {"prev_fy_op_margin": round(o / s * 100, 2), "prev_fy_op_margin_note": f"{l} {kind} {f1(o)} / sales {f1(s)}",
            "prev_fy_rec_margin": round(NET[fy] / s * 100, 2), "prev_fy_sales_growth": pct(s, s0), "prev_fy_op_growth": pct(o, o0), "prev_fy_eps_growth": pct(e[fy], e[fy - 1]),
            "tax_rate": round(-TAX[fy] / PRE[fy], 4), "tax_note": f"{l} income taxes {f1(-TAX[fy])} / profit before taxes {f1(PRE[fy])}",
            "fcf_label": l, "cf_b": round(CF[fy] / 1000, 4), "fcf_b": round((CF[fy] + sum(CX[fy])) / 1000, 4), "net_debt_b": -DEBT[fy] / 1000,
            "groups": [["Pharmaceuticals", DV[fy][0] / 1000, LC[fy][0]], ["Diagnostics", DV[fy][1] / 1000, LC[fy][1]]],
            "groups_basis": f"{l} sales by division, growth in local currencies" + (" (the company's 'constant exchange rates')" if fy > 2010 else "")}


OLD = {1998: "RH1", 2000: "RH2", 2002: "RH3", 2003: "RH4", 2004: "RH5", 2005: "RH6", 2006: "RH9", 2008: "RH12"}      # the report each older year comes from
VINT = {}
for fy, f, extra in ((2009, AR09, ()), (2010, FR10, (AR10,)), (2011, FR11, (Y11,)), (2012, FR12, (Y12, FR11, FR10))):
    ys = range(fy - 9, fy + 1)
    if fy == 2011:
        extra = (Y11, FR10)
    VINT[fy] = {
        "published": PUB[f], "sources": [SID[f]] + [SID[x] for x in extra] + [s for y, s in OLD.items() if y in ys or (y == 2006 and 2007 in ys)], "company": "Roche Holding Ltd",
        "exchange": "SIX Swiss Exchange", "listed_symbol": "RO", "fy_label": f"FY{fy % 100:02d}",
        "business_line": "prescription medicines and diagnostics; Genentech fully owned, majority holding in Chugai, consolidated",
        "eps_normalized": {str(y): round(EV[fy][y], 4) for y in ys}, "eps_reported": {str(y): REP[y] for y in ys}, "revenue_chf_b": {str(y): SALES[y] / 1000 for y in ys},
        "revenue_label": "Group sales as reported in each year (the report's ten-year overview)", "shares_m": {str(y): SH[y] for y in ys}, "margin_signal_name": "Operating margin change",
        **actuals(fy), "dividend_annual": DIV[fy], "dividend_note": f"the dividend for {fy}, as proposed", "kind": "DURABLE", "why": WHY[fy], "pe_window_start": f"{fy - 9}-01-01", "normalization": NORM[fy]}
    F["history_vintages"].append(VINT[fy])
w = copy.deepcopy(VINT[2012])
w["eps_normalized"]["2012"], w["eps_reported"]["2012"] = R12, rr[0]
w.update(published=PUB[IAS], sources=[SID[IAS]] + w["sources"], prev_fy_eps_growth=pct(R12, NEW[2011]), prev_fy_rec_margin=round((ri[2] - REC[2012]["amort_net"]) / 45499 * 100, 2),
         tax_rate=round(-rt[1] / rt[0], 4), tax_note=f"FY12 income taxes CHF {-rt[1]:,.0f}M / profit before taxes CHF {rt[0]:,.0f}M, restated for IAS 19 revised",
         normalization=NORM[2012] + "; 2012 as restated on 21 March 2013 for IAS 19 revised (CHF 0.13 less), the years before it not restated")
F["history_vintages"].append(w)

# ══════════════════════════════════════════════════════════════════
# 5. The prints: whole percentages in the releases, a decimal in the annual reports, for the months of the year so far
# ══════════════════════════════════════════════════════════════════
def reprint(f, pat, want):
    """A growth or sales figure the reprint words, checked against the company's own table"""
    v = grab(f, pat)
    assert v == want, (f, v, want)


a10 = grab(Q110, r"Group sales grew #% in local currencies \(#% in Swiss francs; 15% in US dollars\) to # billion"), grab(Q110, r"sales increased #% in local currencies \(6% in Swiss francs; 15%"), grab(Q110, r"with sales increasing #% in local currencies \(7%")
b10 = grab(H110, r"Group sales grew by #% in local currencies \(#% in Swiss francs; 7% in US dollars\) to # billion"), grab(H110, r"increased its sales by #% in local currencies"), grab(H110, r"a #% growth rate in local currencies \(7% in Swiss francs")
c10 = grab(S310, r"Group sales rose #% in local currencies \(#% in Swiss francs; 3% in US dollars\) to # billion"), grab(S310, r"an increase of #% in local currencies \(-2%"), grab(S310, r"advancing #% in local currencies \(5% in Swiss francs")
quote(Q111, "Group sales remained stable in local currencies")
a11 = [0.0] + grab(Q111, r"\(#% in Swiss francs; \+2% in US dollars\) at # billion"), -grab(Q111, r"a decline of #% in local currencies \(-10%"), grab(Q111, r"advancing #% in local currencies \(-4%")
b11 = [0.0, -12.0, s11[0] / 1000], grab(H111, r"Pharmaceuticals Division 16,815 19,386 -13 #"), grab(H111, r"Diagnostics Division 4,856 5,250 -8 #")
quote(H111, "Group sales 21,671 24,636 -12 0")
t11 = grab(T311, r"Roche Group 31,492 36,127 # #"), grab(T311, r"Pharmaceuticals Division 24,397 28,395 # -14"), grab(T311, r"Diagnostics Division 7,095 7,732 # -8")
c11q = [t11[0][0], t11[0][1], 31.492], -grab(S311, r"Including Tamiflu, sales declined by #% at constant exchange rates"), grab(S311, r"advancing #% at constant exchange rates \(-8%")
assert t11[1] == c11q[1] == -1 and t11[2] == c11q[2] == 6
t12 = grab(T112, r"Group Sales # 11,120 100 100 # #")
a12 = [grab(Q112, r"Group sales rose #% in constant currencies to 11\.0 billion"), t12[2], t12[0] / 1000], grab(Q112, r"sales increased #% to 8\.6 billion"), grab(Q112, r"2\.4 billion Swiss francs, an increase of #%")
assert t12[1] == a12[0][0]
u12 = grab(H112, r"Group Sales # 21,671 100 100 # #")
b12 = [u12[1], u12[2], u12[0] / 1000], grab(H112, r"Pharmaceuticals Division 17,409 16,815 78 78 # 4"), grab(H112, r"Diagnostics Division 5,014 4,856 22 22 # 3")
v12 = grab(T312, r"Group Sales # 31,492 100 100 # # 0")
c12 = [grab(S312, r"Roche sales grew #% to 33\.7 billion"), v12[2], v12[0] / 1000], grab(S312, r"Sales in the Pharmaceuticals Division rose #% to 26\.2 billion"), grab(T312, r"Diagnostics Division 7,496 7,095 22 23 # 6")
assert v12[1] == c12[0][0]
w13 = grab(T113, r"Group Sales # 11,027 100 100 # # \+4")
a13 = [grab(Q113, r"Group sales rose #% to 11\.6 billion"), w13[2], w13[0] / 1000], grab(Q113, r"Sales in the Pharmaceuticals Division rose #% to 9\.2 billion"), grab(T113, r"Diagnostics Division 2,419 2,403 21 22 # \+1")
assert w13[1] == a13[0][0]
x13 = grab(H113, r"Group Sales # 22,423 # # 3")
b13 = [x13[1], x13[2], x13[0] / 1000], grab(H113, r"Pharmaceuticals Division 18,162 17,409 # 4"), grab(H113, r"Diagnostics Division 5,133 5,014 # 2")
y13 = grab(T313, r"Group Sales # 33,694 100 100 # # \+4")
c13 = [grab(S313, r"Group sales rose #% to 34\.9 billion"), y13[2], y13[0] / 1000], grab(S313, r"Sales in the Pharmaceuticals Division rose #% to 27\.2 billion"), grab(T313, r"Diagnostics Division 7,677 7,496 22 22 # \+2")
assert y13[1] == c13[0][0]
fy = lambda y: ([LC[y][2], pct(*S2[y]), S2[y][0] / 1000], LC[y][0], LC[y][1])
# quarter, source, other sources, span, (growth in local currencies, in francs, sales in CHF bn), pharmaceuticals, diagnostics, results on hand, what
P = [("Q4 2009", AR09, (), "full year 2009", *fy(2009), "FY 2009", "annual report"),
     ("Q1 2010", Q110, (), "first quarter of 2010", *a10, "FY 2009", "first-quarter sales"),
     ("Q2 2010", H110, (HY10,), "first half of 2010", *b10, "H1 2010", "half-year results"),
     ("Q3 2010", S310, (), "first nine months of 2010", *c10, "H1 2010", "nine-month sales"),
     ("Q4 2010", FR10, (AR10,), "full year 2010", *fy(2010), "FY 2010", "annual report"),
     ("Q1 2011", Q111, (), "first quarter of 2011", *a11, "FY 2010", "first-quarter sales"),
     ("Q2 2011", H111, (HY10,), "first half of 2011", *b11, "H1 2011", "half-year results"),
     ("Q3 2011", S311, (T311,), "first nine months of 2011", *c11q, "H1 2011", "nine-month sales"),
     ("Q4 2011", FR11, (Y11,), "full year 2011", *fy(2011), "FY 2011", "annual report"),
     ("Q1 2012", Q112, (T112,), "first quarter of 2012", *a12, "FY 2011", "first-quarter sales"),
     ("Q2 2012", H112, (HY12,), "first half of 2012", *b12, "H1 2012", "half-year results"),
     ("Q3 2012", S312, (T312,), "first nine months of 2012", *c12, "H1 2012", "nine-month sales"),
     ("Q4 2012", FR12, (Y12,), "full year 2012", *fy(2012), "FY 2012", "annual report"),
     ("Q1 2013", Q113, (T113,), "first quarter of 2013", *a13, "FY 2012", "first-quarter sales"),
     ("Q2 2013", H113, (HY13,), "first half of 2013", *b13, "H1 2013", "half-year results"),
     ("Q3 2013", S313, (T313,), "first nine months of 2013", *c13, "H1 2013", "nine-month sales")]
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
NXT = {1: "Q2 {y} print (half-year results, July)", 2: "Q3 {y} print (nine-month sales, October)", 3: "Q4 {y} print (annual results, late January or early February)", 4: "Q1 {n} print (first-quarter sales, April)"}
for quarter, f, also, span, (lc, chf, sb), pha, dia, per, what in P:
    qn, y, r, day = int(quarter[1]), int(quarter[3:]), RES[per], PUB[f]
    mg = [r["op"][i] / r["sales"][i] * 100 for i in (0, 1)]
    cer = day >= PUB[S311]                         # from the nine-month 2011 release the company says 'constant exchange rates' for the same measure
    F["prints"].append({
        "quarter": quarter, "fy": y, "q": qn, "published": day, "source": SID[f], "also": [SID[x] for x in also], "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}, {what}",
        "release_time": F["sources"][SID[f]]["filed"], "raw": {"results": {k: x for k, x in r.items() if k != "shares_m"}}, "span": span, "sales_b": round(sb, 3), "sales_pct": chf, "lc_pct": lc,
        "pharma_pct": pha, "diag_pct": dia, "fwd_note": f"sales in local currencies {lc:+g}% in the {span}, as stated" + (" at constant exchange rates" if cer else "") + f"; {chf:+g}% in Swiss francs",
        "period": per, "results_new": what in ("annual report", "half-year results"), "op_margin": round(mg[0], 2), "op_margin_bp": round((mg[0] - mg[1]) * 100, 1),
        "eps": r["eps"][0], "eps_prior": r["eps"][1], "eps_pct": pct(*r["eps"]), "shares_m": r["shares_m"], "next_print": NXT[qn].format(y=y, n=y + 1)})

# ══════════════════════════════════════════════════════════════════
# 6. Outlooks (words, or a target for Core EPS at constant exchange rates: no field), dividends, notes, theme readings
# ══════════════════════════════════════════════════════════════════
def guide(year, f, what, words, *parts):
    for s in parts:
        quote(f, s)
    F["guides"].append({"fy": year, "published": PUB[f], "source": SID[f], "doc": what, "words": words})


guide(2010, AR09, "Annual Report 2009", "another double-digit rise in Core EPS", "Roche anticipates another double-digit rise in Core EPS in 2010.")
guide(2010, Q110, "first-quarter 2010 sales release", "'We are thus fully on track for 2010'; no figure", "We are thus fully on track for 2010.")
guide(2010, HY10, "half-year 2010 report", "mid-single-digit sales growth in local currencies for the Group and Pharmaceuticals without Tamiflu; double-digit growth in Core EPS at constant exchange rates",
      "mid-single-digit sales growth for the Roche Group", "aiming to achieve a double-digit increase in core earnings per share at constant exchange")
guide(2010, S310, "nine-month 2010 sales release", "mid-single-digit sales growth in local currencies for the Group and Pharmaceuticals without Tamiflu; double-digit growth in Core EPS at constant exchange rates",
      "Roche expects local-currency sales growth in the mid-single-digit range for the Group and the Pharmaceuticals Division in 2010 (excluding Tamiflu sales)",
      "aiming for double-digit growth in core earnings per share at constant exchange rates")
guide(2011, AR10, "Business Report 2010", "low single-digit sales growth in local currencies for the Group and Pharmaceuticals without Tamiflu; high single-digit growth in Core EPS at constant exchange rates",
      "Tamiflu) are expected to grow at low single-digit", "high-single digit rate in 2011 at constant exchange")
guide(2011, Q111, "first-quarter 2011 sales release", "low single-digit sales growth in local currencies for the Group and Pharmaceuticals without Tamiflu; high single-digit growth in Core EPS at constant exchange rates",
      "Group and Pharmaceuticals sales (excluding Tamiflu) are expected to grow at low single-digit rates in local currencies", "Roche aims for Core Earnings per Share to grow at a high single-digit rate at constant exchange rates in 2011")
guide(2011, H111, "half-year 2011 release", "the Core EPS target rises to growth of around 10% in local currencies; the sales outlook stands", "Core EPS target increases to around 10% in local currencies")
guide(2011, S311, "nine-month 2011 sales release", "low single-digit sales growth at constant exchange rates for the Group and Pharmaceuticals without Tamiflu; Core EPS growth of around 10% at constant exchange rates",
      "Group and Pharmaceuticals sales (excluding Tamiflu) are expected to grow at low single-digit rates at constant exchange rates", "Roche is targeting Core EPS growth of around 10% at constant exchange rates")
guide(2012, Y11, "release on the 2011 results", "low to mid-single-digit sales growth at constant exchange rates; high single-digit growth in Core EPS",
      "For 2012 we expect Group sales to grow at a low to mid-single-digit rate and we have set ourselves the target of high single-digit Core Earnings per Share")
guide(2012, Q112, "first-quarter 2012 sales release", "low to mid-single-digit sales growth at constant exchange rates for the Group and Pharmaceuticals; high single-digit growth in Core EPS",
      "Roche expects low to mid-single-digit sales growth at constant exchange rates for the Group and the Pharmaceuticals Division in 2012", "Roche is aiming for a high single-digit increase in Core Earnings per Share")
guide(2012, H112, "half-year 2012 release", "confirmed: low to mid-single-digit sales growth at constant exchange rates; high single-digit growth in Core EPS", "Roche confirms full-year outlook.")
guide(2012, S312, "nine-month 2012 sales release", "low to mid-single-digit sales growth at constant exchange rates for the Group and Pharmaceuticals; high single-digit growth in Core EPS",
      "Sales by the Diagnostics Division are expected to again outpace the market.", "Roche is aiming for a high single-digit increase in")
guide(2013, Y12, "release on the 2012 results", "sales to grow in line with 2012's growth at constant exchange rates; Core EPS to grow ahead of sales",
      "Roche expects Group sales in 2013 to increase in line with the sales growth recorded in 2012 at constant exchange rates. Core EPS is targeted to grow ahead of sales.")
guide(2013, IAS, "investor update of 21 March 2013", "not changed by the restatement: sales to grow in line with 2012, Core EPS ahead of sales", "No impact on 2013 outlook as communicated at FY 2012 results")
for f, what in ((T113, "first-quarter 2013 sales release"), (H113, "half-year 2013 release"), (T313, "nine-month 2013 sales release")):
    guide(2013, f, what, "confirmed: sales to grow in line with 2012's growth at constant exchange rates; Core EPS to grow ahead of sales", "targeted to grow ahead of sales")
F["dividends"] += [{"published": PUB[f], "source": SID[f], "annual": DIV[y], "note": f"the dividend for {y} the board proposed"} for y, f in ((2009, AR09), (2010, FR10), (2011, FR11), (2012, FR12))]


def note(kind, f, en, *parts):
    for s in parts:
        quote(f, s)
    F["notes"].append({"kind": kind, "published": PUB[f], "source": SID[f], "text": en})


note("results", AR09, "Results: the full year 2009 before exceptional items (CHF 2.4 billion for changes in the Group's organisation, 0.3 billion for major legal cases, 0.4 billion of financing costs); as reported diluted EPS fell 12%",
     "During 2009 expenses of 2,415 million Swiss francs were incurred", "Provisions for major legal cases increased by 320 million Swiss francs", "Exceptional financing costs (377)", "EPS decreased by 12%")
note("results", HY10, "Results: the first half of 2010 before exceptional items; as reported diluted EPS was CHF 6.37 (4.00)", "Diluted EPS (CHF) 6.37 4.00 +59")
note("results", FR10, "Results: the full year 2010. The report prints Core results in place of the figures before exceptional items; EPS here is Core EPS (CHF 12.78) with the amortisation of intangible assets put back, "
     "and 2009 is taken from the same tables. As reported diluted EPS was CHF 10.11 (9.02)", "(CHF) 10.11 9.02 +12 Dividend per share")
note("results", H111, "Results: the first half of 2011, Core EPS (CHF 6.68) with amortisation put back; as reported diluted EPS was CHF 6.04. The franc's rise took 12 points off sales growth", "Diluted (CHF) 6.04")
note("results", FR11, "Results: the full year 2011, Core EPS (CHF 12.30) with amortisation put back; as reported diluted EPS was CHF 10.98 (10.11)", "Diluted EPS (CHF) 10.98 10.11 +9 +25")
note("results", HY12, "Results: the first half of 2012, Core EPS (CHF 6.94) with amortisation put back; as reported diluted EPS was CHF 4.99 (6.04) after the restructuring charges", "Diluted EPS (CHF) 4.99 6.04 –17 –13")
note("results", FR12, "Results: the full year 2012, Core EPS (CHF 13.62) with amortisation put back; as reported diluted EPS was CHF 11.16 (10.98)", "Diluted EPS (CHF) 11.16 10.98 +2 +2")
note("results", IAS, "Results: the full year 2012, restated on 21 March 2013 for IAS 19 revised in the history (Core EPS CHF 13.49, was 13.62); the EPS growth shown is the one first published",
     "The revised version of IAS 19 was adopted by Roche on 1 January 2013. It will be implemented in the 2013 results and the 2012 results will be restated retrospectively.")
note("results", HY13, "Results: the first half of 2013, Core EPS (CHF 7.58) with amortisation put back, against 2012 restated for IAS 19 revised; as reported diluted EPS was CHF 6.88 (4.93)", "EPS (CHF) – Diluted 6.88 4.93 +40 +42")
note("genentech", AR09, "Genentech: fully owned since 26 March 2009; paying for it turned net cash of CHF 16.7 billion into net debt of CHF 23.9 billion at the end of 2009",
     "Effective 26 March 2009 the Group obtained full-ownership of Genentech", "Swing of 40.6 billion Swiss francs from a net cash position of 16.7 billion Swiss francs at 31 December 2008")
note("genentech", H110, "Genentech: fully owned since March 2009; 27% of the notes and bonds sold to pay for it had been repaid by 30 June 2010", "On 30 June 2010, 27% of the notes and bonds had already been repaid.")
note("genentech", FR10, "Genentech: fully owned since March 2009; net debt was CHF 19.2 billion at the end of 2010, down from 23.9 billion", "Net debt position of 19.2 billion Swiss francs at 31 December 2010, down 4.7 billion")
note("genentech", FR11, "Genentech: fully owned since March 2009; net debt was CHF 15.6 billion at the end of 2011", "Net debt position improved by 3.6 billion Swiss francs to 15.6 billion Swiss francs.")
note("genentech", FR12, "Genentech: fully owned since March 2009; net debt was CHF 10.6 billion at the end of 2012", "Net debt position improved by 5.0 billion Swiss francs to 10.6 billion Swiss francs.")
note("ventana", AR09, "Ventana: bought in February 2008, the Tissue Diagnostics business of Diagnostics (CHF 480 million of sales in 2009)", "Sales totalled 480 million Swiss francs, a 29% increase over the eleven months")
note("tamiflu", AR09, "Tamiflu: CHF 3.2 billion of sales in 2009, up 2.6 billion on the influenza pandemic", "Tamiflu sales grew sharply by 2.6 billion Swiss francs to 3.2 billion Swiss francs")
note("tamiflu", H110, "Tamiflu: sales fell in the first half of 2010; without it Pharmaceuticals grew 6% in local currencies", "Excluding Tamiflu, sales growth was 6% in local currencies")
note("tamiflu", S310, "Tamiflu: up to CHF 1 billion expected for 2010 after 3.2 billion; without it the Group grew 6% in the first nine months of 2010", "expected to total up to 1 billion Swiss francs in the current year, down from 3.2 billion Swiss francs in 2009",
     "Excluding Tamiflu sales, which as expected were significantly lower than in the previous year, Group sales increased 6%")
note("tamiflu", AR10, "Tamiflu: sales fell by CHF 2.3 billion in 2010; without it Pharmaceuticals grew 5% in local currencies", "Tamiflu sales, which were down 2.3 billion Swiss francs for the year")
note("tamiflu", Q111, "Tamiflu: CHF 252 million of sales in the first quarter of 2011 after 517 million; without it the Group grew 2% in local currencies", "from 517 million to 252 million francs", "Group sales increased 2%")
note("tamiflu", H111, "Tamiflu: without it the Group grew 2% in local currencies in the first half of 2011", "excl. Tamiflu 21,409 23,926 -11 +2")
note("tamiflu", T311, "Tamiflu: without it the Group grew 2% in local currencies in the first nine months of 2011", "Excluding Tamiflu 31,191 35,319 2 -12 7")
note("tamiflu", Y11, "Tamiflu: without it the Group grew 2% in local currencies in 2011", "Excluding Tamiflu, sales increased by 2% in constant currencies.")
note("tamiflu", Q112, "Tamiflu: without it the Group grew 3% in local currencies in the first quarter of 2012", "Excluding Tamiflu, sales for the Group and Pharma rose 3%.")
note("tamiflu", Q113, "Tamiflu: sales rose 84% in the first quarter of 2013 on a severe flu season in North America", "strong demand for Tamiflu (+84%) due to a severe flu season in North America")
note("programme", OPEX, "Operational Excellence: on 17 November 2010 Roche announced 4,800 job cuts, savings of CHF 2.4 billion a year and restructuring costs of CHF 2.7 billion from 2010 through 2012",
     "The initiative is expected to result in annual cost savings of 2.4 billion Swiss francs.", "reducing the work force by 4,800 positions worldwide", "restructuring costs totalling 2.7 billion Swiss francs from 2010 through 2012")
note("programme", NUT, "Nutley: on 26 June 2012 Roche announced the closure of its New Jersey research site and about 1,000 job cuts; the 2012 outlook is unchanged",
     "expected to result in a reduction of around 1'000 positions", "The financial outlook for 2012 remains unchanged.")
note("programme", H112, "Nutley: the closure of the New Jersey research site announced in June 2012 costs CHF 858 million and is to save CHF 370 million a year", "related one-off closure costs 858 million Swiss francs", "result in annual savings of 370")
note("illumina", IL1, "Illumina: on 25 January 2012 Roche proposed to buy the DNA sequencing company for $44.50 a share in cash", "for $44.50 per share in cash")
note("illumina", Q112, "Illumina: Roche has raised its offer from $44.50 to $51.00 a share; it is due to expire on 20 April 2012", "Illumina to 51.00 US dollars per share in cash. The offer is scheduled to expire on April 20.")
note("illumina", IL2, "Illumina: on 18 April 2012 Roche decided not to extend its offer of $51.00 a share, which expires on 20 April 2012", "Roche has decided not to extend its $51.00 cash tender offer for all of the shares of Illumina.")
note("illumina", IL3, "Illumina: Roche's offer of $51.00 a share expired on 20 April 2012; it bought no shares", "The Offer expired at 6:00 p.m., New York City time, on April 20, 2012.", "No Shares were purchased by Purchaser in the Offer")
_nb = len(BASE["notes"])
F["notes"][_nb:] = sorted(F["notes"][_nb:], key=lambda n: n["published"])

READS = []
for y, fs, name in ((2009, (AR09,), "the Annual Report 2009"), (2010, (FR10, AR10), "the Business Report and the Finance Report 2010"), (2011, (FR11, AR11), "the Annual Report 2011"), (2012, (FR12, Y12), "the Finance Report 2012 and the release on the 2012 results")):
    hits = [h for f in fs for h in re.findall(r"(?i)\bcloud", text(f))] + (re.findall("(?i)" + shift("cloud"), text(AR09)) if y == 2009 else [])
    assert not hits, (fs, hits)
    READS.append({"theme": "CLOUD", "published": PUB[fs[0]], "source": SID[fs[0]], "applies": False, "text": f"{name} nowhere {'name' if ' and the ' in name else 'names'} cloud computing", "searched": "cloud"})
F["theme_reads"] = READS

# ══════════════════════════════════════════════════════════════════
# 7. The closes against the prices the company prints (daily closing prices of the bearer share)
# ══════════════════════════════════════════════════════════════════
PB = {}
for y, f in ((2009, AR09), (2010, FR10), (2011, FR11), (2012, FR12)):
    v = grab(f, r"Stock price of share b\) Opening" + r" [\d.]+" * 5 + r" High" + r" [\d.]+" * 4 + " # Low" + r" [\d.]+" * 4 + " # Year-end" + r" [\d.]+" * 4 + " #")
    c = [PX[d] for d in DAYS if d[:4] == str(y)]
    have = [max(c), min(c), c[-1]]
    assert all(abs(a - b) < 0.011 for a, b in zip(v, have)), (y, v, have, "the prices are not as traded")
    PB[str(y)] = {"source": SID[f], "high_low_close": v}
F["price_basis_2010_2013"] = {"years": PB, "note": "each year's highest, lowest and last closing price of the bearer share as the finance reports print them; the series equals all twelve"}
F["release_dates_2010_2013"] = DATES
F["_doc_2010_2013"] = "2010-2013 appended by retro/generators/rho/gen_rho_2010.py (retro/README.md, 'RHO 2010-2013')."
for k in LISTS:                                    # every earlier fact stands unchanged, in its place
    assert F[k][:len(BASE[k])] == BASE[k], (k, "an earlier fact changed")
    new = [x["published"] for x in F[k][len(BASE[k]):]]
    assert new == sorted(new), (k, "not in date order")
assert {k: v for k, v in F["sources"].items() if k in BASE["sources"]} == BASE["sources"]
out = dump({k: F[k] for k in [k for k in BASE] + list(NEW_KEYS)})
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if SHEET == out else "DIFFERS", n, "strings")
    sys.exit(0 if SHEET == out else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
with open(os.path.join(D, "checklist_rho_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
print(OUT, len(F["prints"]), "prints", len(F["history_vintages"]), "vintages", len(F["sources"]), "sources", n, "strings")
