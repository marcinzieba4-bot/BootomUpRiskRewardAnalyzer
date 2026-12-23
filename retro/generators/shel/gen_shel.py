#!/usr/bin/env python3
"""
Generate retro/facts/SHEL.json (Royal Dutch Shell plc, NYSE: RDS.A, CIK 1306965; SHEL is the series key) for 2008-2009 from the
filings' converted rows.

    python3 -I retro/generators/shel/gen_shel.py DIR [--check]

DIR holds two edgar.py download directories (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 1306965 DIR/shel; python3 retro/tools/edgar.py index 85486 DIR/rd
    python3 retro/tools/edgar.py fetch 1306965 DIR/shel --from 2007-01-01 --to 2009-12-31 --forms 20-F 6-K 6-K/A
    python3 retro/tools/edgar.py fetch 1306965 DIR/shel --from 2006-01-01 --to 2006-12-31 --forms 20-F
    python3 retro/tools/edgar.py fetch 85486 DIR/rd --from 2002-01-01 --to 2006-12-31 --forms 20-F 20-F/A
Every figure is read from its own labelled row, every rate is computed, every quoted sentence is asserted present in its own
filing, and DIR/checklist_shel.json is written for retro/tools/verbatim.py. --check compares the output with the committed sheet.

Share basis (recorded once, here and in the sheet's 'ads_ratio'): one Class A ADR is two ordinary shares, and one Royal Dutch
share became two Class A ordinary shares, so one ADR, in 2005. Every per-share fact is put on the ADR: per ordinary share x 2,
per Royal Dutch share x 1; ordinary share counts / 2.
A later range appends in a gen_shel_NNNN.py that runs this file and requires its output byte for byte.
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
OUT = os.path.join(ROOT, "retro", "facts", "SHEL.json")
ET = ZoneInfo("America/New_York")
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
RATIO = 2                  # ordinary shares to one Class A ADR

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("SHEL")
_q = _c["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(_c["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
DAYS = sorted(PX)
ROWS = {s: {r[3]: r for r in json.load(open(os.path.join(D, s, "allrows.json"), encoding="utf-8"))} for s in ("shel", "rd")}
CIK = {"shel": 1306965, "rd": 85486}


def dated(co, acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ROWS[co][acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):          # EDGAR gives the date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return next(d for d in DAYS if d > day), f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, " + ("before the open" if hm < "09:30" else "during the session")


def path(co, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, co, "other", acc, pat)))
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
    assert norm(s) in norm(text(p)), (p, s[:200])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


NUM = r"\(?\s*[\d,]+(\.\d+)?\s*\)?|—|–|-"


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "")
    if t in ("—", "-", "–"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


def find(p, label, after=None, nth=0):
    """The nth row that has a cell matching label, after the lines matching `after` in turn."""
    lines, lo = text(p).split("\n"), 0
    for a in ([after] if isinstance(after, str) else after or []):
        lo = next((i for i, l in enumerate(lines) if i >= lo and re.search(a, l)), None)
        assert lo is not None, (os.path.basename(p), label, "no line matches", a)
        lo += 1
    hits = [l for l in lines[lo:] if "|" in l and any(re.fullmatch(label, c.strip()) for c in l.split("|"))]
    assert hits, (os.path.basename(p), label, after)
    quote(p, hits[nth])
    return hits[nth]


def row(p, label, n, after=None, nth=0):
    """The n numeric cells of a row that starts with its label (n may be a set of allowed counts)."""
    line = find(p, label, after, nth)
    v = [num(c) for c in (x.strip() for x in line.split("|")[1:]) if re.fullmatch(NUM, c)]
    assert len(v) in (n if isinstance(n, tuple) else (n,)), (p, label, line, v)
    return v


def qrow(p, label, after=None, nth=0):
    """A results release's row: (quarter, year-ago quarter, [the cells after the label]). First-quarter releases put the label first
    and three quarters after it; the others put three quarters (latest, previous, year-ago), a change, the label, then year to date."""
    cs = [c.strip() for c in find(p, label, after, nth).split("|")]
    i = next(k for k, c in enumerate(cs) if re.fullmatch(label, c))
    if i == 0:
        a = [num(c) for c in cs[1:4]]
        return a[0], a[2], []
    a = [num(c) for c in cs[:3]]
    return a[0], a[2], [num(c) for c in cs[i + 1:i + 3]]


pct = lambda a, b, n=1: round((b / a - 1) * 100, n)
url = lambda co, acc, p: f"https://www.sec.gov/Archives/edgar/data/{CIK[co]}/{acc.replace('-', '')}/" + os.path.basename(p).split("__")[1].replace(".rows.txt", ".htm")

# ══════════════════════════════════════════════════════════════════
# 1. Sources (each filing once, dated by its acceptance time)
# ══════════════════════════════════════════════════════════════════
RD, SH = "Royal Dutch Petroleum and Shell Transport", "Royal Dutch Shell"
ANN = {  # key: (id, folder, accession, file, title, supports)
    2001: ("RS1", "rd", "0000950123-02-003657", "20-F__*.rows.txt", f"{RD} FY2001 20-F", "rule T: 2000 pre-tax margin"),
    2002: ("RS2", "rd", "0001156973-05-000272", "20-F_A__*.rows.txt", f"{RD} FY2002 20-F/A, amendment no. 2",
           "1998-2002 as restated: 1998 net income, 2000 earnings per Royal Dutch share in dollars; rule T"),
    2003: ("RS3", "rd", "0001156973-05-000273", "20-F_A__*.rows.txt", f"{RD} FY2003 20-F/A, amendment no. 2",
           "1999 net income, share count and net proceeds as restated; rule T"),
    2004: ("RS4", "rd", "0001156973-05-000623", "20-F_A__*.rows.txt", f"{RD} FY2004 20-F/A, amendment no. 1",
           "2000 income from continuing operations, share count and net proceeds; rule T"),
    2005: ("RS5", "shel", "0001156973-06-000289", "20-F__*.rows.txt", f"{SH} FY2005 20-F", "2001 EPS, revenue and diluted shares (US GAAP); rule T"),
    2006: ("RS6", "shel", "0001156973-07-000388", "20-F__*.rows.txt", f"{SH} FY2006 20-F",
           "FY2006 history vintage: five-year data, statements, revenue by segment, volumes, risk factors; the 2007 production outlook"),
    2007: ("RS12", "shel", "0001156973-08-000312", "20-F__*.rows.txt", f"{SH} FY2007 20-F",
           "FY2007 history vintage: statements, revenue by segment, volumes, risk factors; the 2008 production outlook"),
    2008: ("RS20", "shel", "0001156973-09-000153", "20-F__*.rows.txt", f"{SH} FY2008 20-F",
           "FY2008 history vintage: five-year data, statements, revenue by segment, volumes, risk factors; the 2009 production outlook"),
}
SOURCES = {}


def add(sid, co, acc, title, p, supports):
    pub, filed = dated(co, acc)
    SOURCES[sid] = {"published": pub, "title": title, "url": url(co, acc, p), "filed": filed, "supports": supports}


P20 = {y: path(co, acc, pat) for y, (_, co, acc, pat, _, _) in ANN.items()}
K = {y: v[0] for y, v in ANN.items()}
for y, (sid, co, acc, _, title, sup) in ANN.items():
    add(sid, co, acc, title, P20[y], sup)
# quarter: (results id, accession, dividend id, accession)
PRINT_SPEC = [("Q2 2007", "RS7", "0001156973-07-001150", "RS8", "0001309014-07-000454"),
              ("Q3 2007", "RS9", "0001156973-07-001552", "RS21", "0001309014-07-000678"),
              ("Q4 2007", "RS10", "0001193125-08-016378", "RS11", "0001193125-08-016445"),
              ("Q1 2008", "RS13", "0001156973-08-000479", "RS14", "0001309014-08-000242"),
              ("Q2 2008", "RS15", "0001156973-08-000739", "RS22", "0001309014-08-000451"),
              ("Q3 2008", "RS16", "0001156973-08-000906", "RS23", "0001309014-08-000625"),
              ("Q4 2008", "RS17", "0001156973-09-000046", "RS18", "0001309014-09-000072"),
              ("Q1 2009", "RS24", "0001156973-09-000245", "RS25", "0001309014-09-000287"),
              ("Q2 2009", "RS26", "0000950123-09-027417", "RS27", "0001309014-09-000611"),
              ("Q3 2009", "RS28", "0000950123-09-054700", "RS29", "0000950123-09-054691")]
SUPP = path("shel", "0000950123-09-054700", "EX-99.2__*.rows.txt")
PREL, PDIV = {}, {}
for q, sid, acc, dsid, dacc in PRINT_SPEC:
    PREL[q] = path("shel", acc, "EX-99.1__*.rows.txt" if q == "Q3 2009" else "6-K__*.rows.txt")
    PDIV[q] = path("shel", dacc, "6-K__*.rows.txt")
    add(sid, "shel", acc, f"{SH} {q} results (6-K)", PREL[q], f"{q} results, volumes, capital investment")
    add(dsid, "shel", dacc, f"{SH} {q} interim dividend (6-K)", PDIV[q], f"the {q} interim dividend per share and per ADR")
add("RS30", "shel", "0000950123-09-054700", f"{SH} Q3 2009 results, supplementary data (6-K, exhibit 99.2)", SUPP, "Q3 2009 and Q3 2008 production and oil products sales")
pub = lambda sid: SOURCES[sid]["published"]
for q, sid, _, dsid, _ in PRINT_SPEC:
    assert pub(sid) == pub(dsid), q                       # results and dividend are announced the same day
for y in (2006, 2007, 2008):
    assert "| RDS.A | RDS.B" in find(P20[y], r"RDS\.A", r"^Ticker symbol . Amsterdam")

# ══════════════════════════════════════════════════════════════════
# 2. The share basis and the price series across the unification
# ══════════════════════════════════════════════════════════════════
swap = sentence(P20[2006], r"holders of Royal Dutch New York Shares received one Royal Dutch Shell plc Class A ADR for each Royal Dutch New York Share\. Each Royal Dutch Shell plc Class A ADR represents two Royal Dutch Shell plc Class A ordinary shares\.")
adr = sentence(P20[2006], r"One Class A ADR represents two Class A ordinary shares of €0\.07 each\.")
hl = lambda a, b: (max(PX[d][0] for d in DAYS if a <= d <= b), min(PX[d][1] for d in DAYS if a <= d <= b))
CHECKED, GAPS = 0, []


def near(got, v, lab):
    g = max(abs(x - y) for x, y in zip(got, v))
    assert g < 0.055, (lab, got, v)
    GAPS.append(g)


for lab, a, b, p, after in [(r"1999", "1999-01-01", "1999-12-31", P20[2001], r"^1998 \| 56\.95"), (r"2000", "2000-01-01", "2000-12-31", P20[2001], r"^1998 \| 56\.95"),
                            (r"2001", "2001-01-01", "2001-12-31", P20[2001], r"^1998 \| 56\.95")]:
    v = row(p, lab, 4, after)
    got = hl(a, b)
    near(got, v[2:], lab)
    CHECKED += 1
SP = [r"^SHARE PRICES", r"^Royal Dutch ordinary shares/Royal Dutch New York Shares"]
for lab, a, b, after in [("2004", "2004-01-01", "2004-12-31", SP), (r"2005 \(Jul 20 – Dec 31\)", "2005-07-20", "2005-12-31", SP + [r"^RDSA/RDS Class A ADRs"])] + \
                        [(str(y), f"{y}-01-01", f"{y}-12-31", SP + [r"^RDSA/RDS Class A ADRs"]) for y in (2006, 2007, 2008)]:
    v = row(P20[2008], lab, 6 if lab == "2004" else 9, after)[-3:]
    got = (*hl(a, b), PX[max(d for d in DAYS if d <= b)][2])
    near(got, v, lab)
    CHECKED += 1
for y, blk in ((2007, r"^2007$"), (2008, r"^2008$")):
    for k in range(4):
        v = row(P20[2008], f"Q{k + 1}", 8, [r"^Class A shares \| Class B shares \| Class A ADRs \| Class B ADRs", blk])[4:6]
        got = hl(f"{y}-{3 * k + 1:02d}-01", f"{y}-{3 * k + 3:02d}-31")
        near(got, v, (y, k))
        CHECKED += 1

# ══════════════════════════════════════════════════════════════════
# 3. The annual figures: EPS on the ADR, revenue, diluted shares
# ══════════════════════════════════════════════════════════════════
five = lambda y: range(y, y - 5, -1)
IFRS, USG = r"(?i)^CONSOLIDATED STATEMENT OF INCOME DATA(\[A\])?( \||$)", r"(?i)^CONSOLIDATED STATEMENT OF INCOME DATA \(US GAAP\)"
CONT = r"(– )?from continuing operations"
DIL = r"^Diluted earnings per €0\.07 ordinary share"
EPSO, REV = {}, {}        # (annual report, year, basis) -> diluted EPS from continuing operations per ordinary share / revenue, $M
for y, n in ((2005, 2), (2006, 3), (2007, 4), (2008, 5)):
    p = P20[y]
    anchors = [r"(?i)^SELECTED FINANCIAL DATA$", r"(?i)^(CONSOLIDATED STATEMENT OF INCOME DATA)( ?\[A\])?( \| \$ million)?$"]
    for yy, e, r in zip(range(y, y - n, -1), row(p, CONT, n, anchors + [DIL]), row(p, r"Revenue", n, anchors)):
        EPSO[(y, yy, "IFRS")], REV[(y, yy, "IFRS")] = e, r
for y in (2005, 2006):
    p = P20[y]
    for yy, e, r in zip(five(y), row(p, CONT, 5, [USG, DIL]), row(p, r"Revenue", 5, USG)):
        EPSO[(y, yy, "US GAAP")], REV[(y, yy, "US GAAP")] = e, r
GSUM = r"^Summarised Financial Data \(US GAAP\)"
NETP = {}
for y in (2002, 2003, 2004):
    for yy, r in zip(five(y), row(P20[y], r"Net proceeds(b)?", 5, GSUM)):
        NETP[(y, yy)] = r
NI = {y: dict(zip(five(y), row(P20[y], r"Net income", 5, GSUM))) for y in (2002, 2003, 2004)}
CONT04 = dict(zip(five(2004), row(P20[2004], r"Income from continuing operations", 5, GSUM)))
# 1999 and 2000: the filings give the Group's dollars and Royal Dutch's euros per share, so the dollar EPS is 60% of the Group's income over
# Royal Dutch's own diluted shares; the same arithmetic gives the dollar figure the FY2002 20-F/A prints for 2000
sixty = sentence(P20[2001], r"The amount dealt with under this heading in the Profit and Loss Account has been calculated as 60% of the net income of the Royal Dutch/Shell Group")
n99 = sentence(P20[2003], r"2000: 2,128,592,305; 1999: 2,132,712,920\)"), sentence(P20[2003], r"2000: 1,394,975; 1999: 987,827\)")
n00 = sentence(P20[2004], r"2001: 2,095,731,261; 2000: 2,128,592,305\)"), sentence(P20[2004], r"2001: 1,124,897; 2000: 1,394,975\)")
RDSH = {1999: (2132712920 + 987827) / 1e6, 2000: (2128592305 + 1394975) / 1e6}
dil00 = row(P20[2002], r"Diluted earnings per share attributable to Royal Dutch \(\$\)", 6, nth=-1)       # as restated and pro forma: 2002, 2001, 2000
assert dil00 == [2.81, 2.76, 2.95, 2.92, 3.61, 3.60] and round(0.6 * NI[2004][2000] / RDSH[2000], 2) == dil00[4]
DERIVED = {1999: (round(0.6 * NI[2003][1999] / RDSH[1999], 4), "RS3"), 2000: (round(0.6 * CONT04[2000] / RDSH[2000], 4), "RS4")}
# 1998: the AAPL FY2002 test on the figures the filings list, as restated and as first reported
ccs = row(P20[2001], r"Earnings on an estimated current cost of supplies \(CCS\) basisb", 5)
adj = row(P20[2001], r"CCS adjustment", 5)
ni01 = row(P20[2001], r"Net income", 5, r"CCS adjustment \|")
assert (ccs[3], adj[3], ni01[3], NI[2002][1998]) == (901, -551, 350, 103) and abs(adj[3]) > ni01[3] and ni01[3] < ccs[3] / 2
SHO = {}                   # diluted ordinary shares, millions
m = sentence(P20[2005], r"2005: 6,694,427,705; 2004: 6,776,396,429; 2003: 6,813,444,740; 2002: 6,878,412,716; 2001: 7,105,915,746")
SHO.update({(2005, 2000 + k): v for k, v in ((5, 6694.427705), (4, 6776.396429), (3, 6813.444740), (2, 6878.412716), (1, 7105.915746))})
for y, n in ((2007, 4), (2008, 5)):
    for yy, v in zip(range(y, y - n, -1), row(P20[y], r"Diluted weighted average number of Class A and B shares", n)):
        SHO[(y, yy)] = v / 1e6
n06 = find(P20[2006], r"6,439,977,316")
SHO[(2006, 2006)] = 6439.977316
assert "6,439,977,316" in n06


def eps_of(y, v):
    """(EPS on the ADR, source): the latest annual report to v that reports the year; IFRS where a report gives it."""
    if y in DERIVED:
        return DERIVED[y]
    b = "IFRS" if y >= 2004 else "US GAAP"
    k = max(k for k, yy, bb in EPSO if yy == y and bb == b and k <= v)
    return round(EPSO[(k, y, b)] * RATIO, 2), K[k]


def rev_of(y, v):
    if y <= 2000:
        k = {1999: 2003, 2000: 2004}[y]
        return NETP[(k, y)], K[k]
    b = "IFRS" if y >= 2004 else "US GAAP"
    k = max(k for k, yy, bb in REV if yy == y and bb == b and k <= v)
    return REV[(k, y, b)], K[k]


def shares_of(y, v):
    k = max(k for k, yy in SHO if yy == y and k <= v)
    return round(SHO[(k, y)] / RATIO, 3), K[k]


# ══════════════════════════════════════════════════════════════════
# 4. Prints: each results release (its own rows; per share on the ADR)
# ══════════════════════════════════════════════════════════════════
MONTH = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
PROD = {"Q2 2007": r"Second quarter 2007 production was 3,178 thousand boe per day compared to 3,253 thousand boe per day a year ago\.",
        "Q3 2007": r"Third quarter 2007 production was 3,137 thousand barrels of oil equivalent per day compared to 3,251 thousand barrels of oil equivalent per day a year ago\.",
        "Q4 2007": r"Oil and gas production, including oil sands production, for the fourth quarter 2007 was 3,436 thousand barrels of oil equivalent per day \(boe/d\), compared to 3,645 thousand boe/d in the same quarter last year\.",
        "Q1 2008": r"Oil and gas production, including oil sands production, for the first quarter 2008 was 3,522 thousand barrels of oil equivalent per day \(boe/d\), compared to 3,509 thousand boe/d in the same quarter last year\.",
        "Q2 2008": r"Oil and gas production, including oil sands bitumen production, for the second quarter 2008 was 3,126 thousand barrels of oil equivalent per day \(boe/d\), compared to 3,178 thousand boe/d in the same quarter last year\.",
        "Q3 2008": r"Third quarter 2008 production \(excluding oil sands bitumen production\) was 2,854 thousand barrels of oil equivalent per day \(boe/d\) compared to 3,055 thousand boe/d a year ago\.",
        "Q4 2008": r"Fourth quarter 2008 production \(excluding oil sands bitumen production\) was 3,336 thousand barrels of oil equivalent per day \(boe/d\) compared to 3,381 thousand boe/d a year ago\.",
        "Q1 2009": r"First quarter 2009 production \(excluding oil sands bitumen production\) was 3,321 thousand barrels of oil equivalent per day \(boe/d\) compared to 3,438 thousand boe/d a year ago\.",
        "Q2 2009": r"Second quarter 2009 production \(excluding oil sands bitumen production\) was 2,882 thousand boe/d compared to 3,054 thousand boe/d a year ago\.",
        "Q3 2009": r"Third quarter 2009 production was 2,926 thousand boe/d compared to 2,931 thousand boe/d a year ago\."}
CASHQ = r"Total (cash returned to shareholders|dividends paid to shareholders)[^.]*(quarter 200\d)[^.]*\$\d+\.\d billion"
NEXT = {"Q2 2007": r"Third quarter results are expected to be announced on (October 25, 2007)\.",
        "Q3 2007": r"Fourth quarter results for 2007 are expected to be announced on (January 31, 2008)\.",
        "Q4 2007": r"First quarter results for 2008 are expected to be announced on (April 29, 2008)",
        "Q1 2008": r"Second quarter results are expected to be announced on (July 31, 2008)",
        "Q2 2008": r"Third quarter results are expected to be announced on (October 30, 2008)",
        "Q3 2008": r"Fourth quarter and full year 2008 results are expected to be announced on (January 29, 2009)\.",
        "Q4 2008": r"First quarter results for 2009 are expected to be announced on (April 29, 2009)",
        "Q1 2009": r"Second quarter 2009 results are expected to be announced on (July 30, 2009)",
        "Q2 2009": r"Third quarter results are expected to be announced on (October 29, 2009)\.",
        "Q3 2009": r"Fourth quarter and full year 2009 results are expected to be announced on (February 4, 2010)\."}
STMT = r"(?i)^(SUMMARISED )?STATEMENT OF INCOME(3| \(SEE NOTES? 1\))?$"
STMT_ANY = r"(?i)^(SUMMARISED )?STATEMENT OF INCOME"
DILQ = r"(?i)^DILUTED EARNINGS PER SHARE( \(SEE NOTES|3$)"
usd = lambda x: f"-${-x:.2f}" if x < 0 else f"${x:.2f}"
PRINTS, DIVIDENDS = [], []
for q, sid, acc, dsid, dacc in PRINT_SPEC:
    p, nq, fy = PREL[q], int(q[1]), int(q[3:])
    # the statement of income is the appendix's: the last heading of that name
    lines = text(p).split("\n")
    heads = [l for l in lines if re.search(STMT_ANY, l) and "|" not in l]
    assert heads, q
    after = "^" + re.escape(heads[-1]) + "$"
    rev = qrow(p, r"Revenue2?", after)
    pre = qrow(p, r"Income before taxation", after)
    tax = qrow(p, r"Taxation", after)
    eps = qrow(p, r"Earnings per share \(\$\)", DILQ)
    ce = qrow(p, r"(Diluted )?CCS earnings per share \(\$\)", DILQ)
    if q == "Q3 2009":
        hdr = r"^Q1 2007 \| Q2 2007 \| Q3 2007 \| Q4 2007 \| 2007 \| Q1 2008 \| Q2 2008 \| Q3 2008 \| Q4 2008 \| 2008 \| Q1 2009 \| Q2 2009 \| Q3 2009 \| 2009"
        pick = lambda lab, a: (lambda v: (v[12], v[7], []))(row(SUPP, lab, 14, a))
        prod = pick(r"Total production", [hdr, r"^Total production in barrels of oil equivalent \(thousand boe/d3\)$", r"^Total production in barrels of oil equivalent \(thousand boe/d3\)$"])
        oil = pick(r"Total oil products \*", [r"^Total oil products \*"])
        chem = qrow(p, r"Chemicals sales volumes \(thousand tonnes\)")
        dsh = qrow(p, r"Diluted earnings per share", r"^Weighted average number of shares as the basis for:")
        cap = pick(r"Total Capital Investment\*", [r"^Capital Investment Back to Index", r"^Capital Investment Back to Index"])
    else:
        prod = qrow(p, r"Total production including oil sands")
        oil = qrow(p, r"Total oil products \*")
        chem = qrow(p, r"Sales volumes \(thousand tonnes\)")
        s = row(p, r"Royal Dutch Shell (ordinary )?shares of €0\.07( each)?", (3, 5), r"^Diluted earnings per share calculations are based on")
        dsh = (s[0], s[2], s[3:])
        cap = qrow(p, r"(?i)Total capital investment\*[23]?")
    item = qrow(p, r"CCS earnings impact")
    cash = row(p, r"Cash and cash equivalents", 3)
    pubd, filed = dated("shel", acc)
    d = dt.date.fromisoformat(pubd)
    relday = f"{MONTH[d.month]} {d.day}, {d.year}"
    quote(p, relday)
    m1, m0 = pre[0] / rev[0] * 100, pre[1] / rev[1] * 100
    nx = re.search(NEXT[q], norm(text(p)))
    quote(p, nx.group(0))
    y_end = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}[nq]
    # the dividend: per share and per ADR, in the announcement of the same day
    dq = re.search(r"interim dividend in respect of the (first|second|third|fourth) quarter of (200\d) of US\$(0\.\d\d) per A and B (ordinary )?share", norm(text(PDIV[q])))
    quote(PDIV[q], dq.group(0))
    assert (dq.group(1), int(dq.group(2))) == (["first", "second", "third", "fourth"][nq - 1], fy), q
    rate = round(float(dq.group(3)) * RATIO, 2)
    if q == "Q3 2009":
        assert row(PDIV[q], r"RDS A ADRs \(US\$\)", 1) == [rate]
    DIVIDENDS.append({"published": pub(dsid), "source": dsid, "quarterly": rate,
                      "note": f"${dq.group(3)} per ordinary share, ${rate:.2f} per ADR for {q} (interim dividend announcement of the same day as the results)"})
    P = {"quarter": q, "fy": fy, "q": nq, "published": pubd, "source": sid, "release": f"{MONTH[d.month]} {d.day}",
         "release_time": f"announced {relday}; 6-K accepted {filed.split(' ', 1)[1]}", "period_end": f"{fy}-{y_end}",
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pre[0], "pretax_prior_m": pre[1], "oe_kbd": prod[0], "oe_prior_kbd": prod[1],
                 "pps_kbd": oil[0], "pps_prior_kbd": oil[1], "chem_kt": chem[0], "chem_prior_kt": chem[1]},
         "sales_note": f"revenue ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M",
         "pretax_margin_note": f"income before taxation {'-' if pre[0] < 0 else ''}${abs(pre[0]):,.0f}M vs ${pre[1]:,.0f}M",
         "production_note": sentence(p, PROD[q]),
         "eps_q": round(eps[0] * RATIO, 2), "eps_q_prior": round(eps[1] * RATIO, 2),
         "eps_note": (f"diluted EPS {usd(eps[0])} vs {usd(eps[1])} per ordinary share, two to one ADR; shown only: on the company's current-cost-of-supplies basis "
                      f"{usd(ce[0])} vs {usd(ce[1])}, and identified items of {'-' if item[0] < 0 else '+'}${abs(item[0]):,.0f}M in it"),
         "diluted_shares_m": round(dsh[0] / RATIO, 3), "cash_b": round(cash[0] / 1000, 3),
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M",
         "capex_note": f"${cap[0]:,.0f}M vs ${cap[1]:,.0f}M",
         "next_print": f"Q{nq % 4 + 1} {fy + (nq == 4)} results (expected {nx.group(1)})",
         "cash_return_text": f"'{sentence(p, CASHQ)}'",
         "sales_b": rev[0] / 1000, "sales_pct": pct(rev[1], rev[0]), "pretax_margin": round(m1, 2), "pretax_margin_bp": round((m1 - m0) * 100, 1),
         "production_pct": pct(prod[1], prod[0]), "product_sales_pct": pct(oil[1], oil[0]), "chemical_sales_pct": pct(chem[1], chem[0])}
    if q == "Q3 2009":
        P["extra_sources"] = ["RS30"]
    if nq == 4:
        fr, fp, ft, fe, fo = rev[2], pre[2], tax[2], eps[2], prod[2]
        lab = f"FY{fy % 100:02d}"
        P["fy_actual"] = {
            "fy": fy, "fy_label": lab, "eps_normalized": round(fe[0] * RATIO, 2), "revenue_usd_b": fr[0] / 1000,
            "diluted_shares_m": round(dsh[2][0] / RATIO, 3),
            "normalization_note": f"{lab} ${fe[0] * RATIO:.2f}, twice the {q} release's diluted ${fe[0]:.2f} per ordinary share",
            "pretax_margin": round(fp[0] / fr[0] * 100, 2),
            "pretax_margin_note": f"{lab} income before taxation ${fp[0]:,.0f}M / revenue ${fr[0]:,.0f}M ({q} release)",
            "sales_growth": pct(fr[1], fr[0]), "production_pct": pct(fo[1], fo[0]),
            "production_note": f"{fo[0]:,.0f} thousand boe a day vs {fo[1]:,.0f}, oil sands included, {q} release",
            "tax_rate": round(ft[0] / fp[0], 4),
            "tax_note": f"{lab} effective rate: taxation ${ft[0]:,.0f}M / income before taxation ${fp[0]:,.0f}M"}
    PRINTS.append(P)
# each year-ago column equals the year-ago release's own figure, except where a release says otherwise (listed in the README)
RECAST = []
for i, p in enumerate(PRINTS):
    for o in PRINTS[:i]:
        if (o["fy"], o["q"]) == (p["fy"] - 1, p["q"]):
            RECAST += [(p["quarter"], k, o["raw"][k], p["raw"][k.replace("_m", "_prior_m").replace("_kbd", "_prior_kbd").replace("_kt", "_prior_kt")])
                       for k in ("rev_m", "pretax_m", "oe_kbd", "pps_kbd", "chem_kt")
                       if o["raw"][k] != p["raw"][k.replace("_m", "_prior_m").replace("_kbd", "_prior_kbd").replace("_kt", "_prior_kt")]]
assert RECAST == [], RECAST

# ══════════════════════════════════════════════════════════════════
# 5. History vintages: the ten fiscal years to the latest one, from 1999 (1998 is distorted, so history and window start after it)
# ══════════════════════════════════════════════════════════════════
WHO = {2006: r"The Group constitutes one of the largest independent oil and gas enterprises in the world",
       2007: r"Shell constitutes one of the largest independent oil and gas enterprises in the world",
       2008: r"Shell is one of the world’s largest independent oil and gas companies in terms of market capitalisation, operating cash flow and oil and gas production\."}
PRICES = {2006: r"Price fluctuations can test our business assumptions, and can affect the Group’s investment decisions, operational performance and financial position\.",
          2007: r"Price fluctuations can test our business assumptions, and can affect Shell’s investment decisions, operational performance and financial position\.",
          2008: r"Shell’s operating results and financial condition are exposed to fluctuating prices for oil, natural gas, oil products and chemicals\."}
RIVALS = {2006: r"Furthermore, Shell is increasingly in competition with state run oil companies with access to significant resources\.",
          2007: r"We face significant competition in each of our businesses", 2008: r"We face significant competition in each of our businesses"}
CLIMATE = {2006: r"Concerns over climate change and any resulting challenges from society and governments could lead to project delays and compliance risks for existing assets\.",
           2007: r"Emissions of greenhouse gases and associated climate change are real risks to the company and society in general\.",
           2008: r"Rising climate change concerns could lead to additional regulatory measures that may result in project delays and higher cost\."}
CYCLE = {2006: f" (it says '{sentence(P20[2006], r'Over time and across the commodity cycle the Group has achieved higher earnings and returns on investment in the upstream')}')"}
OUTLOOK = {2006: (r"The Group’s production for 2007 is expected to be around 3\.3-3\.5 million boe per day\.", "a level, against 2006's 3,473 thousand boe a day"),
           2007: (r"2008 production is likely to decline slightly from 2007 levels, if 2007 operating and security conditions in Nigeria continue in 2008, and previously announced disposals are completed\.",
                  "words, no figure"),
           2008: (r"Oil and gas production in 2009 is expected to be broadly similar to, or slightly down on, 2008 levels\.", "words, no figure")}
SEGHEAD = {2006: (r"^REVENUE BY BUSINESS SEGMENT", ["EXPLORATION & PRODUCTION", "GAS & POWER", "OIL PRODUCTS", "CHEMICALS"]),
           2007: (r"^REVENUE BY BUSINESS SEGMENT", ["EXPLORATION & PRODUCTION", "GAS & POWER", "OIL SANDS", "OIL PRODUCTS", "CHEMICALS"]),
           2008: (r"^REVENUE BY BUSINESS SEGMENT", ["Exploration & Production", "Gas & Power", "Oil Sands", "Oil Products", "Chemicals"])}
CFO = {2006: r"Cash flow from operating activities", 2007: r"Cash flow from operating activities", 2008: r"Net cash from operating activities"}
CFH = r"^CONSOLIDATED STATEMENT OF CASH FLOWS .*\| \$ million$"
OILGAS = {}
for v in (2006, 2007, 2008):
    p = P20[v]
    liq = row(p, r"Grand total", 3, r"(?i)^CRUDE OIL AND NATURAL GAS LIQUIDS( PRODUCTION|$)")
    gas = row(p, r"Grand total", 3, r"(?i)^NATURAL GAS PRODUCTION AVAILABLE( FOR SALE|$)")
    OILGAS[v] = [round(a + b / 5.8, 1) for a, b in zip(liq, gas)]
VINTAGES, GUIDES = [], []
for v in (2006, 2007, 2008):
    p, yrs = P20[v], range(max(1999, v - 9), v + 1)
    e, r = {y: eps_of(y, v) for y in yrs}, {y: rev_of(y, v) for y in yrs}
    s = {y: shares_of(y, v) for y in yrs if y >= 2001}
    stm = r"(?i)^CONSOLIDATED STATEMENT OF INCOME( \(see Note[^|]*\))? \| \$ million$"
    rv, pr, tx = row(p, r"Revenue", 4, stm)[1:], row(p, r"Income before taxation", 3, stm), row(p, r"Taxation", 4, stm)[1:]
    assert rv[0] == r[v][0]
    ocf = row(p, CFO[v], 3, CFH, nth=0)[0]
    cap = -row(p, r"Capital expenditure", 3, CFH)[0]
    paid = -row(p, r"(Shareholders of Royal Dutch Shell plc|Royal Dutch Shell plc shareholders)", 3, CFH)[0]
    bb = -row(p, r"(Net issue/\(repurchase\) of shares|Repurchases of shares)", 3, CFH)[0]
    seg = []
    head, names = SEGHEAD[v]
    for nm in names:
        a, b, _ = row(p, r"Third parties ?(\[[AB]\])?", 3, [head, "^" + re.escape(nm) + "$"])
        seg.append([nm.title(), a / 1000, pct(b, a)])
    ck, rk, cl, who = (sentence(p, x[v]) for x in (PRICES, RIVALS, CLIMATE, WHO))
    oq, onote = OUTLOOK[v]
    note = ("diluted EPS from continuing operations before accounting changes, on the Class A ADR (two ordinary shares; one Royal Dutch share before the 2005 "
            "unification), each year from the latest annual report that gives it: IFRS from 2004, US GAAP before; 1999 and 2000 are 60% of the Group's income "
            f"(${NI[2003][1999]:,.0f}M as restated, ${CONT04[2000]:,.0f}M from continuing operations) over Royal Dutch's own diluted shares, as the filings give no "
            "dollar EPS on this basis; "
            "current-cost-of-supplies figures are not used: they leave out the effect of price changes on inventory, which recurs"
            + ("; 1998 is excluded as distorted (net income $350M after a $551M inventory charge, $103M as restated), so the history and the P/E window start in 1999" if v < 2008 else ""))
    VINTAGES.append({
        "published": pub(K[v]), "source": K[v],
        "sources": list(dict.fromkeys([K[v]] + sorted({x[1] for dd in (e, r, s) for x in dd.values()} | ({"RS1", "RS2"} if v < 2008 else {"RS2"}), key=lambda t: -int(t[2:])))),
        "company": "Royal Dutch Shell plc", "exchange": "NYSE", "listed_symbol": "RDS.A", "fy_label": f"FY{v % 100:02d}", "kind": "DURABLE",
        "why": (f"'{who}'; '{ck}' '{rk}'; and among its risk factors '{cl}' (its own FY{v} 20-F); the report calls neither the business cyclical nor itself a "
                f"commodity business, though prices move its earnings{CYCLE.get(v, '')}; no disruption theme is live for an oil and gas producer, so the climate wording stays here"),
        "fiscal_year_ends": {str(v): f"{v}-12-31"},
        "eps_normalized": {str(y): x[0] for y, x in e.items()}, "eps_sources": {str(y): x[1] for y, x in e.items()},
        "revenue_usd_b": {str(y): x[0] / 1000 for y, x in r.items()}, "revenue_sources": {str(y): x[1] for y, x in r.items()},
        "diluted_shares_m": {str(y): x[0] for y, x in s.items()}, "shares_sources": {str(y): x[1] for y, x in s.items()},
        "pe_window_start": "1999-01-01", "margin_signal_name": "Pre-tax margin change",
        "prev_fy_pretax_margin": round(pr[0] / rv[0] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{v % 100:02d} income before taxation ${pr[0]:,.0f}M / revenue ${rv[0]:,.0f}M (FY{v} 20-F)",
        "prev_fy_sales_growth": pct(rv[1], rv[0]), "prev_fy_production_pct": pct(OILGAS[v][1], OILGAS[v][0]),
        "prev_fy_production_note": f"{OILGAS[v][0]:,.0f} thousand boe a day vs {OILGAS[v][1]:,.0f}, oil sands excluded, FY{v} 20-F",
        "tax_rate": round(tx[0] / pr[0], 4),
        "tax_note": f"FY{v % 100:02d} effective rate: taxation ${tx[0]:,.0f}M / income before taxation ${pr[0]:,.0f}M (FY{v} 20-F)",
        "fcf_b": round((ocf - cap) / 1000, 2), "fcf_label": f"FY{v % 100:02d}",
        "fcf_note": f"operating cash flow ${ocf:,.0f}M less capital expenditure ${cap:,.0f}M",
        "cash_return_text": f"${bb:,.0f}M of share repurchases and ${paid:,.0f}M of dividends paid in FY{v % 100:02d}",
        "business_line": "oil and gas exploration and production, gas and power, oil products and chemicals", "normalization": note,
        "groups": seg, "groups_basis": f"FY{v % 100:02d} revenue from third parties by segment (FY{v} 20-F; corporate not shown)"})
    GUIDES.append({"fy": v + 1, "published": pub(K[v]), "source": K[v], "doc": f"FY{v} 20-F", "production_quote": sentence(p, oq), "note": onote})
assert [round(OILGAS[2007][0]), round(OILGAS[2008][0])] == [3234, 3170]
sentence(P20[2007], r"hydrocarbon production \(excluding production from oil sands\) was 3,234 thousand boe per day")
sentence(P20[2008], r"hydrocarbon production \(excluding production from oil sands\) was 3,170 thousand boe/d")

# ══════════════════════════════════════════════════════════════════
# 6. Rule T: the annual changes 2000-2006 the filings public on 2008-01-04 report, each from the latest filing that reports both years
# ══════════════════════════════════════════════════════════════════
RT = {k: {"unit": 1, "lower_is_better": False, "raw": {}, "values": {}, "sources": {}} for k in ("production", "product_sales", "revenue", "chemical_sales")}
RT["pretax_margin"] = {"unit": 10, "lower_is_better": False, "raw": {}, "values": {}, "sources": {}}


def put(key, y, a, b, sid):
    RT[key]["raw"][str(y)], RT[key]["values"][str(y)], RT[key]["sources"][str(y)] = [a, b], pct(a, b, 2), sid


LIQ, GAS = r"(?i)^Crude oil and natural gas liquids productiona?", r"(?i)^Natural gas production available for salea? \| million standard cubic feet/day"
VOL = {}
for y in (2003, 2004):
    a, b = row(P20[y], r"Total", 5, LIQ), row(P20[y], r"Total", 5, GAS)
    VOL[y] = {yy: round(l + g / 5.8, 1) for yy, l, g in zip(five(y), a, b)}
sentence(P20[2004], r"production of synthetic crude oil commenced from the Athabasca Oil Sands Project, which added 46,000 boe/d to overall hydrocarbon production")
VOL[2004][2003] = round(VOL[2004][2003] + 46, 1)           # oil sands start in 2003
sentence(P20[2004], r"Total underlying hydrocarbon production \(including oil sands\) was 3% lower in 2004 than in 2003, at 3,772 thousand boe per day\.")
sentence(P20[2005], r"In 2005, total hydrocarbon production \(including oil sands\) was 3,518 thousand barrels of oil equivalent \(boe\) per day")
sentence(P20[2005], r"This was 7% lower than in 2004\.")
sentence(P20[2006], r"In 2006, total hydrocarbon production \(including oil sands\) was 3,473 thousand boe per day\. This was 1% lower than in 2005 and 8% lower than in 2004\.")
put("production", 2000, VOL[2003][1999], VOL[2003][2000], "RS3")
for y in (2001, 2002, 2003):
    put("production", y, VOL[2004][y - 1], VOL[2004][y], "RS4")
put("production", 2004, VOL[2004][2003], 3772.0, "RS4")
put("production", 2005, 3772.0, 3518.0, "RS5")
put("production", 2006, 3518.0, 3473.0, "RS6")
assert [round(RT["production"]["values"][y]) for y in ("2003", "2004", "2005", "2006")] == [-1, -3, -7, -1]    # the reports' own words
OILS = {y: dict(zip(five(y), row(P20[y], r"Total oil products", 5, r"(?i)^Total oil sales volumes"))) for y in (2003, 2004, 2005, 2006)}
CHEM = {}
for y in (2003, 2004):       # the total row of the table has no label
    L = text(P20[y]).split("\n")
    i = next(k for k, l in enumerate(L) if l.startswith("Sales volumes by main product category"))
    j = next(k for k in range(i, i + 10) if L[k].startswith("Other |")) + 1
    CHEM[y] = dict(zip(five(y), [num(c) for c in quote(P20[y], L[j]).split("|")]))
L = text(P20[2005]).split("\n")
i = next(k for k, l in enumerate(L) if re.match(r"(?i)sales volumes by main product category", l))
j = next(k for k in range(i, i + 12) if re.match(r"(Total \| )?2[0-9],\d{3} \|", L[k]))
CHEM[2005] = dict(zip(five(2005), [num(c) for c in quote(P20[2005], L[j]).replace("Total | ", "").split("|")]))
CHEM[2006] = dict(zip(five(2006), row(P20[2006], r"Total", 5, r"^SALES VOLUMES BY MAIN PRODUCT CATEGORY")))
for y in range(2000, 2007):
    for key, tab in (("product_sales", OILS), ("chemical_sales", CHEM)):
        k = max(k for k in tab if y in tab[k] and y - 1 in tab[k])
        put(key, y, tab[k][y - 1], tab[k][y], K[k])
# revenue and pre-tax income on one basis in both years
put("revenue", 2000, NETP[(2003, 1999)], NETP[(2003, 2000)], "RS3")
put("revenue", 2001, NETP[(2004, 2000)], NETP[(2004, 2001)], "RS4")
put("revenue", 2002, REV[(2005, 2001, "US GAAP")], REV[(2005, 2002, "US GAAP")], "RS5")
put("revenue", 2003, REV[(2006, 2002, "US GAAP")], REV[(2006, 2003, "US GAAP")], "RS6")
put("revenue", 2004, REV[(2006, 2003, "US GAAP")], REV[(2006, 2004, "US GAAP")], "RS6")
put("revenue", 2005, REV[(2006, 2004, "IFRS")], REV[(2006, 2005, "IFRS")], "RS6")
put("revenue", 2006, REV[(2006, 2005, "IFRS")], REV[(2006, 2006, "IFRS")], "RS6")
INC = {}
for y, after, lab in ((2001, r"^Statement of Income", r"Net proceeds"), (2002, r"^Statement of Income", r"Net proceeds"), (2003, r"^Statement of Income", r"Net proceedsa?"),
                      (2004, r"^Statement of Income", r"Net proceeds")):
    L = [l for l in text(P20[y]).split("\n")]
    c = [l for l in L if re.match(r"Income before taxation \| [\d,]+ \| [\d,]+ \| [\d,]+$", l) and num(l.split("|")[1]) > 17000]
    n = [l for l in L if re.match(lab + r" \| [\d,]+ \| [\d,]+ \| [\d,]+$", l) and num(l.split("|")[1]) > 100000]
    assert c and (n or y == 2004), (y, c, n)
    cc = [num(x) for x in quote(P20[y], c[0]).split("|")[1:]]
    nn = [num(x) for x in quote(P20[y], n[0]).split("|")[1:]] if n else [NETP[(2004, yy)] for yy in (2004, 2003, 2002)]
    INC[y] = {yy: (nn[i], cc[i]) for i, yy in enumerate(range(y, y - 3, -1))}
stm = r"^CONSOLIDATED STATEMENT OF INCOME \| \$ million$"
INC[2006] = {yy: (a, b) for yy, a, b in zip((2006, 2005, 2004), row(P20[2006], r"Revenue", 4, stm)[1:], row(P20[2006], r"Income before taxation", 3, stm))}
for y in range(2000, 2007):
    k = max(k for k in INC if y in INC[k] and y - 1 in INC[k])
    (ra, pa), (rb, pb) = INC[k][y - 1], INC[k][y]
    RT["pretax_margin"]["raw"][str(y)] = [ra, rb, pa, pb]
    RT["pretax_margin"]["values"][str(y)] = round((pb / rb - pa / ra) * 10000, 1)
    RT["pretax_margin"]["sources"][str(y)] = K[k]
for k, t in RT.items():
    x = sorted(t["values"].values())
    n, u = len(x), t["unit"]
    med = x[n // 2] if n % 2 else (x[n // 2 - 1] + x[n // 2]) / 2
    r5 = lambda z: math.floor(z / u + 0.5) * u
    t["thresholds"] = {"BEAR": r5(x[0] + (x[0] - med)), "BASE": r5(x[0]), "BULL": r5(med), "XBULL": r5(x[-1])}

# ── dividends: a vintage carries the latest declaration public on its date ──
for v, h in zip((2006, 2007, 2008), VINTAGES):
    prev = [x for x in DIVIDENDS if x["published"] <= h["published"]]
    if prev:
        h["dividend_annual"], h["dividend_note"], h["dividend_published"] = round(prev[-1]["quarterly"] * 4, 2), prev[-1]["note"], prev[-1]["published"]
    else:                  # before the first declaration in the sheet: the annual report's own table of dividends per ADR
        d06 = row(P20[2006], r"Royal Dutch Shell Class A shares \(\$\)", 4)
        h["dividend_annual"], h["dividend_note"], h["dividend_published"] = round(d06[3] * 4, 2), f"${d06[3]:.2f} per ADR for Q4 2006 (FY2006 20-F)", h["published"]

used = {x for h in VINTAGES for x in h["sources"]} | {p["source"] for p in PRINTS} | {d["source"] for d in DIVIDENDS} | {"RS30"}
assert used == set(SOURCES), used ^ set(SOURCES)
FACTS = {
    "ticker": "SHEL",
    "note": ("Dated fact sheet for the SHEL series (Royal Dutch Shell plc, the Class A ADR, NYSE: RDS.A on these dates; SHEL is the series key). Generated by "
             "retro/generators/shel/gen_shel.py from the filings; do not edit by hand. Per-share facts are on the ADR (ads_ratio)."),
    "ads_ratio": {"ordinary_per_adr": RATIO, "royal_dutch_new_york_share_per_adr": 1, "quotes": [swap, adr], "source": "RS6",
                  "price_checks": f"{CHECKED} annual and quarterly New York price ranges of the 20-Fs (1999-2001, 2004-2008) match Yahoo's highs, lows and year-end closes: {sum(g < 0.011 for g in GAPS)} within a cent, the widest gap ${max(GAPS):.2f}"},
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: (kv[1]["published"], int(kv[0][2:])))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": DIVIDENDS, "splits": [], "company_names": [], "events": [], "rule_t": RT,
}
blob = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(D, "checklist_shel.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    same = open(OUT, encoding="utf-8").read() == blob
    print("identical" if same else "DIFFERENT")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(blob)
print(OUT, len(SOURCES), "sources,", sum(map(len, CHECKLIST.values())), "strings,", CHECKED, "price ranges")
