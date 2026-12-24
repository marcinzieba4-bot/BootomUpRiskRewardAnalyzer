#!/usr/bin/env python3
"""
Generate retro/facts/MBG.json (DaimlerChrysler AG, Daimler AG from October 2007; Xetra: DAI) for 2008-2009 from the company's filings.

    python3 -I retro/generators/mbg/gen_mbg.py DIR [--check]
    python3 -I retro/generators/mbg/gen_mbg.py --urls          # the filing URLs, one per line

DIR is the folder of retro/tools/edgar.py (index and fetch 1067318: forms 20-F and 6-K of 1998 to March 2010; never committed). Every figure is
read from its own labelled row, every rate is computed, every quotation is asserted in its own filing, and DIR/checklist_mbg.json is written for
retro/tools/verbatim.py. A filing's date is EDGAR's acceptance in Stuttgart time: accepted before the Xetra close (17:30) it is public by that
day's close; accepted later, or with no hour (to 2003), it counts from the next Xetra trading day.
--check compares the output with the committed fact sheet. Later ranges append to this sheet (a gen_mbg_2010.py), so keep it byte-stable.
"""
import datetime as dt
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MBG.json")
BERLIN = ZoneInfo("Europe/Berlin")
R1 = "6-K__%s.rows.txt"
# id: accession, document (converted text), title, supports
DOCS = {
    "MB1": ("0001047469-99-012557", "20-F__1", "DaimlerChrysler AG, Form 20-F for 1998",
            "1997 and 1998 earnings per share excluding non-recurring items; 1998 and 1997 unit sales, revenues and operating profit (rule T)"),
    "MB2": ("0000912057-00-008581", "20-F__1", "DaimlerChrysler AG, Form 20-F for 1999",
            "1999 and 1998 unit sales, revenues and operating profit (rule T); the 1999 share prices"),
    "MB3": ("0000912057-01-004206", "6-K__a2037392z6-k.txt", "DaimlerChrysler release of the 2000 results (Form 6-K)",
            "1999 and 2000 earnings per share adjusted for one-time effects"),
    "MB4": ("0000912057-01-006601", "20-F__a2037004z20-f.txt", "DaimlerChrysler AG, Form 20-F for 2000",
            "2000 and 1999 unit sales, revenues and operating profit (rule T)"),
    "MB5": ("0000912057-02-004214", "6-K__a2069772z6-k.txt", "DaimlerChrysler release of the 2001 results (Form 6-K)",
            "2001 earnings per share adjusted for one-time effects"),
    "MB6": ("0000912057-02-006905", "20-F__a2070224z20-f.txt", "DaimlerChrysler AG, Form 20-F for 2001",
            "1997 revenues and shares; 2001 and 2000 unit sales, revenues and operating profit (rule T)"),
    "MB7": ("0001047469-03-003858", "6-K__a2102360z6-k.txt", "DaimlerChrysler release of the 2002 results (Form 6-K)",
            "2002 earnings per share excluding one-time effects"),
    "MB8": ("0001047469-03-006136", "20-F__a2102841z20-f.txt", "DaimlerChrysler AG, Form 20-F for 2002",
            "1998 revenues and shares; 2002 and 2001 unit sales, revenues and operating profit (rule T)"),
    "MB9": ("0001047469-04-004930", "20-F__a2128675z20-f.rows.txt", "DaimlerChrysler AG, Form 20-F for 2003",
            "1999 revenues and shares; 2003 and 2002 unit sales, revenues and operating profit (rule T)"),
    "MB10": ("0001047469-05-004930", "20-F__a2152389z20-f.rows.txt", "DaimlerChrysler AG, Form 20-F for 2004",
             "2000 revenues and shares; 2004 and 2003 unit sales, revenues and operating profit (rule T)"),
    "MB11": ("0000912057-06-000280", "20-F__a2167867z20-f.rows.txt", "DaimlerChrysler AG, Form 20-F for 2005",
             "2001 revenues and shares; 2005 and 2004 unit sales, revenues and operating profit (rule T)"),
    "MB12": ("0001104659-07-010850", R1 % "a07-4166_26k", "DaimlerChrysler annual press conference of 2007-02-14 (Form 6-K)",
             "its words on market cycles"),
    "MB13": ("0001047469-07-001419", "20-F__a2175644z20-f.rows.txt", "DaimlerChrysler AG, Form 20-F for 2006",
             "2002-2006 earnings per share, revenues and shares under U.S. GAAP; 2006 and 2005 unit sales, revenues and operating profit (rule T); share prices"),
    "MB14": ("0001104659-07-031810", R1 % "a07-12111_16k", "DaimlerChrysler, IFRS consolidated financial statements 2006 (Form 6-K)",
             "2005 and 2006 earnings per share, revenues, EBIT, cash and dividend under IFRS"),
    "MB15": ("0001104659-07-031811", R1 % "a07-12111_26k", "DaimlerChrysler release on the 2006 financial statements according to IFRS (Form 6-K)",
             "the 2006 free cash flow of the industrial business"),
    "MB16": ("0001104659-07-065740", R1 % "a07-22686_16k", "DaimlerChrysler Interim Report Q2 2007 (Form 6-K)",
             "Q2 2007 and Q2 2006 unit sales, revenues, EBIT and earnings per share; the 2007 outlook"),
    "MB17": ("0001104659-07-076868", R1 % "a07-27256_16k", "Daimler Interim Report Q3 2007 (Form 6-K)",
             "Q3 2007 and Q3 2006 unit sales, revenues, EBIT and earnings per share; 2006 revenues and EBIT of the Group in its new structure; the 2007 outlook"),
    "MB18": ("0001104659-08-010304", R1 % "a08-5529_16k", "Daimler release of the 2007 results with tables (Form 6-K)",
             "Q4 2007 and the full year 2007: unit sales, revenue, EBIT, earnings per share, shares, special items, dividend; the 2008 outlook"),
    "MB19": ("0001047469-08-001782", "20-F__a2182013z20-f.rows.txt", "Daimler AG, Form 20-F for 2007",
             "2005-2007 earnings per share from continuing operations, revenue and shares; share buyback; share prices"),
    "MB20": ("0001104659-08-027572", R1 % "a08-12644_16k", "Daimler Interim Report Q1 2008 (Form 6-K)",
             "Q1 2008 and Q1 2007 unit sales, revenue, EBIT and earnings per share; the 2008 outlook"),
    "MB21": ("0001104659-08-047308", R1 % "a08-19732_16k", "Daimler Interim Report Q2 2008 (Form 6-K)",
             "Q2 2008 and Q2 2007 unit sales, revenue, EBIT and earnings per share; the 2008 outlook"),
    "MB22": ("0001104659-08-065341", R1 % "a08-26461_16k", "Daimler Interim Report Q3 2008 (Form 6-K)",
             "Q3 2008 and Q3 2007 unit sales, revenue, EBIT and earnings per share; the 2008 outlook"),
    "MB23": ("0001104659-09-009829", R1 % "a09-5675_26k", "Daimler release of the 2008 results (Form 6-K)",
             "2008 special items, dividend and free cash flow; the 2009 outlook; its words on the commercial vehicle cycle"),
    "MB24": ("0001104659-09-009830", R1 % "a09-5675_16k", "Daimler annual press conference of 2009-02-17 with tables (Form 6-K)",
             "Q4 2008 and the full year 2008: unit sales, revenue, EBIT, earnings per share, shares"),
    "MB25": ("0001047469-09-001917", "20-F__a2190793z20-f.rows.txt", "Daimler AG, Form 20-F for 2008",
             "2005-2008 earnings per share from continuing operations, revenue and shares; the statutory tax rate; share buyback; share prices"),
    "MB26": ("0001104659-09-026530", R1 % "a09-10896_16k", "Daimler Interim Report Q1 2009 (Form 6-K)",
             "Q1 2009 and Q1 2008 unit sales, revenue, EBIT and earnings per share; the 2009 outlook"),
    "MB27": ("0001104659-09-045335", R1 % "a09-19726_26k", "Daimler Interim Report Q2 2009 (Form 6-K)",
             "Q2 2009 and Q2 2008 unit sales, revenue, EBIT and earnings per share; the 2009 outlook"),
    "MB28": ("0001104659-09-059359", R1 % "a09-30844_16k", "Daimler release of preliminary third-quarter figures, 2009-10-19 (Form 6-K)",
             "preliminary Q3 2009 revenue and EBIT (text)"),
    "MB29": ("0001104659-09-060491", R1 % "a09-32160_16k", "Daimler Interim Report Q3 2009 (Form 6-K)",
             "Q3 2009 and Q3 2008 unit sales, revenue, EBIT and earnings per share; the 2009 outlook"),
}
url = lambda s: f"https://www.sec.gov/Archives/edgar/data/1067318/{DOCS[s][0].replace('-', '')}/{DOCS[s][0]}-index.htm"
if "--urls" in sys.argv:
    print("\n".join(url(s) for s in DOCS))
    sys.exit(0)
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, _TXT = {}, {}
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MBG.DE")
_day = lambda t: dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
CLOSES = {_day(t): c for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None}
CLOSES = {d: c * retro_tool.split_factor(_c, d) for d, c in CLOSES.items()}          # as traded
DAYS = sorted(CLOSES)


def path(sid):
    acc, doc = DOCS[sid][:2]
    p = os.path.join(D, "other", acc, doc)
    if not os.path.exists(p):                          # the name of a 6-K's document, when not known beforehand
        c = [x for x in os.listdir(os.path.dirname(p)) if x.startswith("6-K") and x.endswith(".rows.txt")]
        assert len(c) == 1, (sid, c)
        p = os.path.join(os.path.dirname(p), c[0])
    return p


def text(sid):
    if sid not in _TXT:
        with open(path(sid), encoding="utf-8", errors="replace") as fh:
            _TXT[sid] = fh.read()
    return _TXT[sid]


def quote(sid, s):
    """Assert s (whitespace collapsed) is in the filing; record it for verbatim.py."""
    assert re.sub(r"\s+", " ", s) in re.sub(r"\s+", " ", text(sid)), (sid, s[:160])
    if s not in CHECKLIST.setdefault(path(sid), []):
        CHECKLIST[path(sid)].append(s)
    return s


TOK = r"\(\d(?:[\d.,]*\d)?\)?|\d(?:[\d.,]*\d)?|—|·"


def num(t):
    if t in ("—", "·"):
        return None
    v = float(t.strip("()").replace(",", ""))
    return -v if t.startswith("(") else v


def nums(line):
    return [num(t) for t in re.findall(rf"(?<![\w.,])(?:{TOK})(?![\w%])", line.replace("[EURO]", " ").replace("€", " ").replace("|", " | "))]


def row(sid, label, after=None, nth=0, least=2, last=False):
    """The numbers of the nth line that starts with label (a regex) and holds at least `least` of them, below the first (last) line matching `after`."""
    lines = text(sid).splitlines()
    i0 = 0
    if after:
        i0 = [i for i, l in enumerate(lines) if re.search(after, l)][-1 if last else 0]
    hits = 0
    for l in lines[i0:]:
        m = re.match(rf"\s*(?:{label})", l)
        if not m:
            continue
        v = nums(re.sub(r"\.{2,}", " ", l[m.end():]))
        if len(v) < least:
            continue
        if hits == nth:
            quote(sid, l.strip())
            return v
        hits += 1
    raise AssertionError((sid, label, after, "row not found"))


with open(os.path.join(D, "allrows.json"), encoding="utf-8") as fh:
    ACCEPT = {r[3]: (r[0], r[1]) for r in json.load(fh)}
SOURCES = {}
for sid, (acc, doc, title, sup) in DOCS.items():
    filed, stamp = ACCEPT[acc]
    t = dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if t.astimezone(ZoneInfo("America/New_York")).strftime("%H:%M") == "00:00" or filed < "2003":
        pub, said = next(d for d in DAYS if d > filed), f"filed {filed}, no hour used: it counts from the next Xetra trading day"
    else:
        loc = t.astimezone(BERLIN)
        day = loc.date().isoformat()
        if loc.strftime("%H:%M") < "17:30":
            pub, said = day, f"accepted by EDGAR {day} {loc:%H:%M} Stuttgart time: public by that day's Xetra close"
        else:
            pub = next(d for d in DAYS if d > day)
            said = f"accepted by EDGAR {day} {loc:%H:%M} Stuttgart time, after the Xetra close: it counts from the next trading day"
    assert pub in CLOSES, (sid, pub)
    SOURCES[sid] = {"published": pub, "release_time": said, "title": title, "url": url(sid), "supports": sup}
PUB = {s: v["published"] for s, v in SOURCES.items()}
for sid, words in (("MB17", "October 25, 2007"), ("MB18", "February 14, 2008"), ("MB20", "April 29, 2008"), ("MB21", "July 24, 2008"), ("MB22", "October 23, 2008"),
                   ("MB23", "February 17, 2009"), ("MB26", "April 28, 2009"), ("MB27", "July 29, 2009"), ("MB28", "October 19, 2009"), ("MB29", "October 27, 2009")):
    quote(sid, words)                                   # the releases' own dates are their filing days
    d_ = dt.datetime.strptime(words, "%B %d, %Y").date().isoformat()
    assert PUB[sid] == (d_ if sid != "MB28" else "2009-10-20"), (sid, PUB[sid])
yy = lambda y: f"{int(y) % 100:02d}"
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
near = lambda a, b, e=1e-9: abs(a - b) <= e

# ── the annual history: earnings per share (basic), revenue and average shares of each year ──
EPS_US, REV, SHARES = {}, {}, {}
v = row("MB1", r"Basic earnings per share excluding non-recurring items")
EPS_US["1998"], EPS_US["1997"] = v[:2]
quote("MB1", "Non-recurring items comprise merger costs of")
v = row("MB3", r"EARNINGS PER SHARE ADJUSTED \(IN")
EPS_US["2000"], EPS_US["1999"] = v[1:3]
v = row("MB5", r"Per Share \(EPS\), adjusted 2\)")
EPS_US["2001"] = v[1]
assert v[2] == EPS_US["2000"]
v = row("MB7", r"per share \(EPS\) \(in US-\$/\[EURO\]\)")
EPS_US["2002"] = v[1]
assert v[2] == EPS_US["2001"]
v = row("MB13", r"Basic earnings \(loss\) per share", least=5)          # continuing operations: 2006, 2005, 2004, 2003, 2002
LOSS03 = v[3]
EPS_US["2004"] = v[2]
US06, US05 = v[0], v[1]
assert LOSS03 == -0.41
v = row("MB14", r"Basic \|")
T06, T05 = v[:2]                                                         # IFRS, the whole Group with Chrysler
REV["1997"], SHARES["1997"] = row("MB6", r"Revenues\.+", least=6)[5], row("MB6", r"Basic\.+", least=6)[5]
REV["1998"], SHARES["1998"] = row("MB8", r"Revenues\.+", least=6)[5], row("MB8", r"Basic\.+", least=5)[-1]


def selected(sid, k):
    """The k-th year of a five-year table whose cells may be followed by a footnote mark (a lone '2' or '3')."""
    r = [x for x in row(sid, "Revenues", least=5) if x is None or x > 1000]
    s = [x for x in row(sid, "Basic", after="Weighted average number of shares outstanding", least=5) if x and x > 900]
    return r[k], s[k]


REV["1999"], SHARES["1999"] = selected("MB9", -1)
REV["2000"], SHARES["2000"] = selected("MB10", -1)
REV["2001"], SHARES["2001"] = selected("MB11", -1)
for k, y in ((-1, "2002"), (-2, "2003"), (-3, "2004")):
    REV[y], SHARES[y] = selected("MB13", k)
S06, S05 = selected("MB13", 0)[1], selected("MB13", 1)[1]
R06T, R05T = row("MB14", "Revenues")[:2]
assert (R06T, R05T, T06, T05) == (152809.0, 150790.0, 3.66, 4.09)
c19 = row("MB19", r"Net profit from continuing operations", after="^Basic", least=3)[:3]            # 2007, 2006, 2005
r19 = row("MB19", "Revenue", least=3)[:3]
s19 = row("MB19", "Basic", after="Weighted average number of shares outstanding", least=3)[:3]
c25 = row("MB25", r"Net profit from continuing operations", after="^Basic", least=4)[:4]            # 2008, 2007, 2006, 2005
r25 = row("MB25", "Revenue", least=4)[:4]
s25 = row("MB25", "Basic", after="Weighted average number of shares outstanding", least=4)[:4]
assert c25[1:] == c19 and r25[1:] == r19 and s25[1:] == s19 and s19[1:] == [S06, S05]

# ── the year columns of the two results releases: quarter by quarter, this year | the year before, a change after Q4 and after the year ──
def cols(sid, label, nth=0):
    """[(this year, year before)] of Q1 to Q4 and the year from a release's table (the change columns, printed with % or a dash, are dropped).
    nth: the row's place, or for a division the kind of figure, told by the year's size: units (the first such table), revenue or EBIT."""
    lines = [l for l in text(sid).splitlines() if re.match(rf"(?:{label}) \|", l) and l.count("|") >= 11]
    if isinstance(nth, tuple):
        lines = [l for l in lines if nth[0] <= abs(num(l.split("|")[10].strip()) or 0) < nth[1]]
        nth = 0
    l = lines[nth]
    quote(sid, l.strip())
    c = [x.strip() for x in l.split("|")[1:]]
    assert len(c) in (11, 12), (sid, l)
    c = c[:8] + c[9:11]                                # Q1..Q4 pairs, then the full year's pair after the quarter's change
    x = [num(t) for t in c]
    return [(x[i], x[i + 1]) for i in range(0, 10, 2)]


UNITS, REVS, EBITS = (2e5, 1e8), (1e4, 2e5), (0, 1e4)
A7 = {k: cols("MB18", lab, n) for k, lab, n in (
    ("rev", "Revenue", 0), ("ebit", "EBIT", 0), ("net", "Net Profit, continuing operations", 0), ("eps", "continuing operations, basic", 0),
    ("shares", "basic", 1), ("cars", "Mercedes-Benz Cars", UNITS), ("cars_rev", "Mercedes-Benz Cars", REVS), ("cars_ebit", "Mercedes-Benz Cars", EBITS),
    ("trucks", "Daimler Trucks", UNITS), ("trucks_rev", "Daimler Trucks", REVS), ("trucks_ebit", "Daimler Trucks", EBITS))}
A8 = {k: cols("MB24", lab, n) for k, lab, n in (
    ("rev", "Revenue", 0), ("ebit", "EBIT", 0), ("net", "Net Profit, continuing operations", 0), ("eps", "continuing operations, basic", 0),
    ("shares", "basic", 1), ("cars", "Mercedes-Benz Cars", UNITS), ("cars_rev", "Mercedes-Benz Cars", REVS), ("cars_ebit", "Mercedes-Benz Cars", EBITS),
    ("trucks", "Daimler Trucks", UNITS), ("trucks_rev", "Daimler Trucks", REVS), ("trucks_ebit", "Daimler Trucks", EBITS))}
assert A7["eps"][4] == (4.67, 3.06) and A8["eps"][4] == (1.71, 4.67) and A7["shares"][4] == (1037.8, 1022.1) and A8["shares"][4] == (957.7, 1037.8)
for k in A7:                                           # the year before in the later release is the year of the earlier one
    assert [a for a, _ in A7[k]] == [b for _, b in A8[k]], (k, A7[k], A8[k])

# ── the one-off tests: the company's own lists of special items, before tax, against the year's profit for the shareholders ──
def items(sid, year_col):
    """The special items of a results release (its two-column tables), this year (0) or the year before (1)."""
    ls = text(sid).splitlines()
    i = next(i for i, l in enumerate(ls) if "the development of earnings was affected by special items, which are shown in detail" in l)
    out = {}
    for l in ls[i + 1:]:
        if "preliminary and have neither been approved" in l:
            break
        c = [x.strip() for x in l.split("|")]
        if len(c) == 3 and not c[0].startswith("Amounts"):
            t = c[1 + year_col].replace("1.573", "1,573")          # the 2007 release prints its thousands with a point there
            quote(sid, l.strip())
            if t != "—":
                x = -float(t[1:].replace(",", "")) if t.startswith("-") else num(t)
                out[c[0]] = out.get(c[0], 0) + x
    return out


IT = {"2006": items("MB18", 1), "2007": items("MB18", 0), "2008": items("MB23", 0)}
assert IT["2008"]["At-equity result from Chrysler"] == -1390 and IT["2008"]["Impairments of loans and other Chrysler-related assets"] == -1838
assert items("MB23", 1) == {**{k: v for k, v in items("MB23", 1).items()}}
NETP = {y: round(e * s) for y, e, s in (("2006", c19[1], s19[1]), ("2007", c19[0], s19[0]), ("2008", c25[0], s25[0]))}
quote("MB25", "In total, the tax rate applied")
STAT = 0.29825
quote("MB25", "German combined statutory rate of 29.825%")
quote("MB13", "the realignment of the smart business model in 2005 resulted in charges of €1.1 billion")
quote("MB13", "€0.3 billion in 2006 compared to €0.6 billion in 2005")
quote("MB10", "€0.5 billion charge for quality and recall actions at MFTBC")
ONE_OFF = {"2004": {"special_items_m": {"quality and recall actions at MFTBC": -500.0}, "net_income_m": round(EPS_US["2004"] * SHARES["2004"])},
           "2005": {"special_items_m": {"realignment of the smart business": -1100.0, "staff reductions (CORE)": -600.0}, "net_income_m": round(c19[2] * s19[2])}}
for y in ("2006", "2007", "2008"):
    ONE_OFF[y] = {"special_items_m": IT[y], "net_income_m": NETP[y]}
for y, o in ONE_OFF.items():
    s, n = sum(o["special_items_m"].values()), o["net_income_m"]
    o["special_items_total_m"] = s
    o["share_before_tax"] = round(n / (n - s), 3)                                  # the year's profit over its profit without the items
    o["share_with_full_tax_relief"] = round(n / (n - s * (1 - STAT)), 3)
    o["distorted"] = max(o["share_before_tax"], o["share_with_full_tax_relief"]) < 0.5       # the AAPL FY2002 test, on both readings
assert [y for y, o in ONE_OFF.items() if o["distorted"]] == ["2008"]
E8 = ONE_OFF["2008"]
quote("MB9", "impairment")
EX03 = {"note": (f"2003 leaves the history: a loss from continuing operations (€{LOSS03:.2f} a share) after the write-down of the investment in EADS, and no "
                 "published earnings per share without it"), "source": "MB13"}
EX08 = {"note": (f"2008 leaves the history: the special items the company lists (net -€{-E8['special_items_total_m']:,.0f}M before tax, Chrysler the largest) take the "
                 f"€{c25[0]:.2f} from continuing operations to under half of what it is without them, and no earnings per share without them is published"),
        "source": "MB23"}

# ── rule T: 1998-2006, each change from the last 20-F that prints both years ──
UN = {}                                                 # (this year, the year before): cars, trucks (commercial vehicles; the Truck Group in 2006)
def total(sid, a, b, after=None):
    """The 'Total' (or 'World') row of a unit-sales table whose first two figures are a and b."""
    for l in text(sid).splitlines():
        if re.match(r"\s*(Total|World)\b", l) and nums(re.sub(r"\.{2,}", " ", l))[:1] == [a] and b in nums(re.sub(r"\.{2,}", " ", l)):
            quote(sid, l.strip())
            return (a, b)
    raise AssertionError((sid, a, b))


SRC = {"1998": "MB1", "1999": "MB2", "2000": "MB4", "2001": "MB6", "2002": "MB8", "2003": "MB9", "2004": "MB10", "2005": "MB11", "2006": "MB13"}
CAR = {"1997": 715100, "1998": 922800, "1999": 1080300, "2000": 1154900, "2001": 1229700, "2002": 1232300, "2003": 1216900, "2004": 1226800,
       "2005": 1216800, "2006": 1251800}
TRK = {"1997": 417400, "1998": 489700, "1999": 554900, "2000": 549000, "2001": 492900, "2002": 485400, "2003": 501000, "2004": 712200, "2005": 824900}
for y, sid in SRC.items():
    y0 = str(int(y) - 1)
    total(sid, CAR[y], CAR[y0])
    if y != "2006":
        total(sid, TRK[y], TRK[y0])
total("MB13", 537000, 529500)
quote("MB13", "Worldwide unit sales of the Truck Group increased 1% from 529,500 vehicles in 2005 to 537,000 vehicles in 2006.")
TPAIR = {y: ([TRK[str(int(y) - 1)], TRK[y]] if y != "2006" else [529500, 537000]) for y in SRC}
SEG, GRP = {}, {}                                       # cars: [revenues, operating profit] of both years; the Group likewise
def four(sid, label):
    """Revenues and operating profit of this year and the year before: the first such row, told from the assets table by the sizes."""
    for n in range(12):
        v = [x for x in row(sid, label, nth=n, least=4) if x is not None][:4]
        if len(v) == 4 and 2e4 < v[0] < 6e4 and 2e4 < v[2] < 6e4 and abs(v[1]) < 5000 and abs(v[3]) < 5000:
            return v


SEG["1998"] = four("MB1", r"Passenger Cars Mercedes-Benz, smart\.+")
SEG["1999"], SEG["2000"], SEG["2001"] = (four(s, r"\s*smart\.+") for s in ("MB2", "MB4", "MB6"))
SEG["2002"] = four("MB8", r"Mercedes Car Group\.+")
for y in ("2003", "2004", "2005", "2006"):
    SEG[y] = four(SRC[y], r"Mercedes Car Group \|")
for y in ("1998", "1999", "2000", "2001", "2002"):
    GRP[y] = next(v[:4] for n in range(9) for v in [row(SRC[y], r"Total\.+", nth=n, least=4)] if v[0] and v[0] == {
        "1998": 131782, "1999": 149985, "2000": 162384, "2001": 152873, "2002": 149583}[y])
for y in ("2003", "2004", "2005", "2006"):
    GRP[y] = next(v[:4] for n in range(40) for v in [row(SRC[y], r"Total \|", nth=n, least=4)] if v[0] in (136437.0, 142059.0, 149776.0, 151589.0))
for y in SRC:
    assert SEG[y][0] > 20000 and SEG[y][2] > 20000 and abs(SEG[y][1]) < 5000 and GRP[y][0] > 1e5 and GRP[y][2] > 1e5, (y, SEG[y], GRP[y])
RAW = {k: {} for k in ("cars", "trucks", "revenue", "cars_ros", "ebit_margin")}
for y, sid in SRC.items():
    y0 = str(int(y) - 1)
    RAW["cars"][y] = {"units": [CAR[y0], CAR[y]], "source": sid}
    RAW["trucks"][y] = {"units": TPAIR[y], "source": sid}
    RAW["revenue"][y] = {"units": [GRP[y][2], GRP[y][0]], "source": sid}
    RAW["cars_ros"][y] = {"revenue_m": [SEG[y][2], SEG[y][0]], "profit_m": [SEG[y][3], SEG[y][1]], "source": sid}
    RAW["ebit_margin"][y] = {"revenue_m": [GRP[y][2], GRP[y][0]], "profit_m": [GRP[y][3], GRP[y][1]], "source": sid}


def rt_value(r):
    if "units" in r:
        a, b = r["units"]
        return round((b / a - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["revenue_m"], r["profit_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RULE_T = {}
for k, u in (("cars", 1), ("trucks", 1), ("revenue", 1), ("cars_ros", 10), ("ebit_margin", 10)):
    vals = {y: rt_value(r) for y, r in RAW[k].items()}
    s = sorted(vals.values())
    med = s[len(s) // 2]
    assert len(s) == 9
    rd = lambda x: math.floor(x / u + 0.5) * u
    RULE_T[k] = {"unit": u, "lower_is_better": False, "raw": RAW[k], "values": vals,
                 "thresholds": {"BEAR": rd(s[0] + s[0] - med), "BASE": rd(s[0]), "BULL": rd(med), "XBULL": rd(s[-1])}}

# ── quarterly prints ──
PRINTS = []


def interim(sid, q, fy, n, nxt, growth, words):
    c, t = r"(?:Mercedes Car Group|Mercedes-Benz Cars) \|", r"(?:Truck Group|Daimler Trucks) \|"
    ebit_c, ebit_t = row(sid, c), row(sid, t)
    ls = text(sid).splitlines()
    # the division's own table: EBIT | Revenue(s) | Unit sales, in that order, opening with the EBIT of the summary
    def division(e):
        for i, l in enumerate(ls):
            if re.match(r"EBIT \|", l) and nums(l)[:2] == e[:2] and re.match(r"Revenues? \|", ls[i + 1]) and re.match(r"Unit sales \|", ls[i + 2]):
                for x in ls[i:i + 3]:
                    quote(sid, x.strip())
                u = [x for x in nums(re.sub(r"\(1\)", "", ls[i + 2])) if x and x > 1000]
                return nums(ls[i + 1])[:2], u[:2]
        raise AssertionError((sid, e))
    if sid == "MB21" or sid >= "MB26":                 # the first division rows are the EBIT ones in every report
        assert abs(ebit_c[0]) < 5000, (sid, ebit_c)
    rc, uc = division(ebit_c)
    rt, ut = division(ebit_t)
    ls_e = [i for i, l in enumerate(ls) if re.match(r"EBIT( |,|\|)", l)]
    rev = next(v for k in range(9) for v in [row(sid, r"Revenues?(?:, in millions)? \|", nth=k)] if v[0] > 18000)[:2]
    ebit = next(v for k in range(12) for v in [row(sid, r"EBIT(?:, in millions)? \|", nth=k)] if v[0] not in (ebit_c[0], ebit_t[0]) or v[1] != ebit_c[1])[:2]
    eps = row(sid, r"Net profit(?: \(loss\))? from continuing operations \|", after="^Basic", least=2)[:2]
    try:
        sh = row(sid, r"[Ww]eighted average number of shares outstanding[,—– ]+basic", least=2)[0]
        basis = "weighted average of the quarter (basic)"
    except AssertionError:
        sh, basis = None, None
    put(sid, q, fy, n, nxt, rev, ebit, rc, ebit_c[:2], rt, ebit_t[:2], uc, ut, eps, sh, basis, growth, words)


def put(sid, q, fy, n, nxt, rev, ebit, rc, ec, rt, et, uc, ut, eps, sh, basis, growth, words):
    rep = pct(*rev)
    m = [e / r * 100 for e, r in zip(ec, rc)]
    g = [e / r * 100 for e, r in zip(ebit, rev)]
    raw = {"revenue_m": list(rev), "ebit_m": list(ebit), "cars_revenue_m": list(rc), "cars_ebit_m": list(ec), "trucks_revenue_m": list(rt),
           "trucks_ebit_m": list(et), "cars_units": list(uc), "trucks_units": list(ut), "adjusted_growth": growth}
    if growth is not None:
        quote(sid, words)
        assert abs(growth - rep) <= 6, (q, growth, rep)
    if sh is None:
        sh, basis = PRINTS[-1]["shares_m"], "the report prints no share count: the last average published stands"
    PRINTS.append({
        "quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "release": f"published {PUB[sid]}",
        "release_time": SOURCES[sid]["release_time"], "raw": raw, "revenue_b": round(rev[0] / 1000, 3), "revenue_pct": rep,
        "cars_pct": pct(*uc), "trucks_pct": pct(*ut), "cars_ros": round(m[0], 2), "cars_ros_bp": round((m[0] - m[1]) * 100, 1),
        "ebit_margin": round(g[0], 2), "ebit_margin_bp": round((g[0] - g[1]) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
        "shares_m": sh, "shares_basis": basis, "lc_pct": float(growth) if growth is not None else rep,
        "lc_note": (f"revenue {rep:+.1f}% as reported, {growth:+g}% on the company's own adjusted basis ('{words}')" if growth is not None else
                    f"revenue {rep:+.1f}% as reported: the release states the currency effect for the year only"),
        "divisions_note": (f"EBIT Mercedes-Benz Cars €{ec[0]:,.0f}M (€{ec[1]:,.0f}M a year earlier), Daimler Trucks €{et[0]:,.0f}M (€{et[1]:,.0f}M), "
                           f"Group €{ebit[0]:,.0f}M (€{ebit[1]:,.0f}M)").replace("€-", "-€"),
        "next_print": nxt})
    if sid == "MB16":                                  # the divisions as that report names them
        PRINTS[-1]["divisions_note"] = PRINTS[-1]["divisions_note"].replace("Mercedes-Benz Cars", "Mercedes Car Group").replace("Daimler Trucks", "Truck Group")


def fourth(sid, A, fy, nxt):
    g = lambda k: A[k][3]
    put(sid, f"Q4 {fy}", fy, 4, nxt, g("rev"), g("ebit"), g("cars_rev"), g("cars_ebit"), g("trucks_rev"), g("trucks_ebit"), g("cars"), g("trucks"),
        g("eps"), g("shares")[0], "weighted average of the quarter (basic)", None, None)


interim("MB16", "Q2 2007", 2007, 2, "Q3 2007 print (October 25, 2007)", 0,
        "adjusted for exchange-rate effects and changes in the consolidated group, revenues were at the same level of the previous year.")
interim("MB17", "Q3 2007", 2007, 3, "Q4 2007 print (February 14, 2008)", 9, "Adjusted for exchange-rate effects, revenues increased by 9%.")
quote("MB17", "February 14, 2008")
fourth("MB18", A7, 2007, "Q1 2008 print (April 29, 2008)")
quote("MB17", "April 29, 2008")
interim("MB20", "Q1 2008", 2008, 1, "Q2 2008 print (July 24, 2008)", 4,
        "Adjusted for exchange-rate effects and changes in the consolidated group, revenue growth amounted to 4%.")
quote("MB20", "July 24, 2008")
interim("MB21", "Q2 2008", 2008, 2, "Q3 2008 print (October 23, 2008)", 11,
        "Adjusted for exchange-rate effects and changes in the consolidated group, revenue growth amounted to 11%.")
quote("MB21", "October 23, 2008")
interim("MB22", "Q3 2008", 2008, 3, "Q4 2008 print (February 17, 2009)", -5,
        "Adjusted for exchange-rate effects and changes in the consolidated group, the revenue decrease amounted to 5%.")
quote("MB22", "February 17, 2009")
fourth("MB24", A8, 2008, "Q1 2009 print (April 28, 2009)")
quote("MB22", "April 28, 2009")
interim("MB26", "Q1 2009", 2009, 1, "Q2 2009 print (July 29, 2009)", -25, "Adjusted for exchange-rate effects, revenue fell by 25%.")
quote("MB26", "July 29, 2009")
interim("MB27", "Q2 2009", 2009, 2, "Q3 2009 print (October 27, 2009)", -27, "Adjusted for exchange-rate effects, revenue fell by 27%.")
quote("MB27", "October 27, 2009")
interim("MB29", "Q3 2009", 2009, 3, "Q4 2009 print (February 18, 2010)", -22, "Adjusted for exchange-rate effects, revenue fell by 22%.")
quote("MB29", "February 18, 2010")
BY = {p["quarter"]: p for p in PRINTS}
for i, q in enumerate(("Q1 2008", "Q2 2008", "Q3 2008")):          # the interim reports agree with the year's own table
    r = BY[q]["raw"]
    assert r["revenue_m"][0] == A8["rev"][i][0] and r["ebit_m"] == list(A8["ebit"][i]) and r["cars_units"] == list(A8["cars"][i]) and \
        r["trucks_units"] == list(A8["trucks"][i]) and r["cars_ebit_m"] == list(A8["cars_ebit"][i]) and BY[q]["eps_q"] == A8["eps"][i][0], (q, r)

# ── the annual vintages: the 20-F and each results release, which carries the full year and its restated comparison ──
W_CYC = "'" + quote("MB12", "MANAGEMENT OF CYCLES: SUSTAINABLE PROFITABILITY IMPROVEMENT") + "' is the heading of its truck plan (annual press conference of 2007-02-14)"
quote("MB17", "a drop in demand for cyclical reasons")
WHY6 = (W_CYC + ", and the third-quarter report of 2007 puts part of the fall in truck sales down to 'a drop in demand for cyclical reasons'")
quote("MB18", "a cyclical decline in the US market")
quote("MB18", "throughout the market and product cycles")
WHY7 = ("the release of the 2007 results speaks of 'a cyclical decline in the US market' for trucks and sets its return targets 'throughout the market and "
        "product cycles'")
quote("MB23", "the commercial vehicle business is at the beginning of a distinct cyclical downturn phase")
WHY8 = "the release of the 2008 results says that in Western Europe 'the commercial vehicle business is at the beginning of a distinct cyclical downturn phase'"
NAMES4 = ("Mercedes-Benz Cars", "Daimler Trucks", "Daimler Financial Services", "Vans, Buses, Other")
v = [row("MB19", re.escape(n) + r" \|", after=r"^Revenue \| EBIT1 \| Revenue", least=4)[:3] for n in NAMES4]
G7 = [[n, round(x[0] / 1000, 3), pct(x[0], x[2])] for n, x in zip(NAMES4, v)]
v = [row("MB25", re.escape(n) + r" \|", after=r"^Revenue \| EBIT1 \| Revenue", least=4)[:3] for n in NAMES4]
G8 = [[n, round(x[0] / 1000, 3), pct(x[0], x[2])] for n, x in zip(NAMES4, v)]
for k, A, g in ((0, A7, G7), (0, A8, G8)):              # the releases print the same figures for the cars and the trucks
    assert round(A["cars_rev"][4][0] / 1000, 3) == g[0][1] and round(A["trucks_rev"][4][0] / 1000, 3) == g[1][1]
# the releases' own rows for the other two divisions
def rel_group(sid, A, G):
    out = [list(x) for x in G[:2]]
    for n in NAMES4[2:]:
        for l in text(sid).splitlines():
            if re.match(re.escape(n) + r" \|", l) and l.count("|") >= 11:
                c = [num(x.strip()) for x in l.split("|")[10:12]]
                if c[0] and 8000 < c[0] < 2e4:
                    quote(sid, l.strip())
                    out.append([n, round(c[0] / 1000, 3), pct(c[0], c[1])])
                    break
    assert out == G, (sid, out, G)
    return out


rel_group("MB18", A7, G7)
rel_group("MB24", A8, G8)
M9 = [("Mercedes-Benz Cars", 38705, 37015), ("Daimler Trucks", 21227, 23828), ("Daimler Financial Services", 6460, 6017), ("Vans, Buses, Other", 9815, 9553)]
for n, a, b in M9:
    quote("MB17", next(l for l in text("MB17").splitlines() if re.match(r"Revenues", l) and nums(l)[:2] == [a, b]).strip())
G9M = [[n, round(a / 1000, 3), pct(a, b)] for n, a, b in M9]
quote("MB17", "we continue to anticipate total revenues of the same magnitude as in 2006 (€99 billion)")
quote("MB17", "to achieve EBIT of at least €8.5 billion in 2007 (2006: €5.0 billion)")
FCF6 = float(re.search(r"Free Cash Flow \(Industrial\)([\d,]{5})([\d,]{5})", text("MB15")).group(2).replace(",", ""))
quote("MB15", "Free Cash Flow (Industrial)2,4232,679")
quote("MB23", "the free cash flow of the industrial business for the full year of minus €3.9 billion was not satisfactory (2007: plus €7.6 billion)")
quote("MB24", "(3,915) 7,637 Free cash flow")
cash6 = row("MB14", r"Cash and cash equivalents \|", least=2)[0]
cash7, cash8 = (row(s, "Cash and cash equivalents at the end of the period", least=3)[0] for s in ("MB19", "MB25"))
quote("MB17", "the Group has bought back 15,765,000 ordinary shares of Daimler AG for €1,048 million")
quote("MB19", "At December 31, 2007, Daimler AG had repurchased 49,960,000 shares at an average per share price of €69.66 for an aggregate consideration of €3.48 billion.")
quote("MB18", "Share buyback will be continued, effective today")
B6 = "Daimler bought back 15.8 million of its shares for €1.05 billion between August 30 and September 30, 2007"
B7 = "Daimler bought back 50.0 million of its shares for €3.48 billion in 2007"
B7R = "a share buyback that the release of 2008-02-14 continues"
B8 = "a dividend cut from €2.00 for 2007"
quote("MB23", "Dividend to amount to €0.60 per share (2007 €2.00)")
quote("MB18", "Dividend to rise to €2.00 per share (2006 €1.50)")
assert row("MB14", r"Dividend per share \(in €\)")[0] == 1.5
US = {y: EPS_US[y] for y in sorted(EPS_US)}
HIST = {"MB17": {**US, "2005": T05, "2006": T06}, "MB18": {**US, "2005": T05, "2006": A7["eps"][4][1], "2007": A7["eps"][4][0]},
        "MB19": {**US, "2005": c19[2], "2006": c19[1], "2007": c19[0]}}
HIST["MB24"] = {**HIST["MB19"], "2008": A8["eps"][4][0]}
HIST["MB25"] = {**US, "2005": c25[3], "2006": c25[2], "2007": c25[1], "2008": c25[0]}
R_ = {"MB17": {**REV, "2005": R05T, "2006": 99000.0}, "MB18": {**REV, "2005": R05T, "2006": A7["rev"][4][1], "2007": A7["rev"][4][0]},
      "MB19": {**REV, "2005": r19[2], "2006": r19[1], "2007": r19[0]}}
R_["MB24"] = {**R_["MB19"], "2008": A8["rev"][4][0]}
R_["MB25"] = {**REV, "2005": r25[3], "2006": r25[2], "2007": r25[1], "2008": r25[0]}
SH = {**SHARES, "2005": S05, "2006": S06}


def vintage(sid, srcs, y, company, ebit, taxed, groups, basis, why, buyback, fcf, fcf_note, cash, div, div_note, note):
    ys = [str(k) for k in range(y - 9, y + 1)]
    hist = {**HIST[sid], "2003": LOSS03}
    excl = {k: e for k, e in (("2003", EX03), ("2008", EX08)) if k in ys}
    sh = {**SH, "2007": A7["shares"][4][0], "2008": A8["shares"][4][0]}
    rev, y_ = R_[sid], str(y)
    e, r, n = ebit
    pair = {2006: ((CAR["2006"], CAR["2005"]), (537000, 529500)), 2007: (A7["cars"][4], A7["trucks"][4]), 2008: (A8["cars"][4], A8["trucks"][4])}[y]
    return {"published": PUB[sid], "sources": srcs, "company": company, "exchange": "Xetra", "listed_symbol": "DAI", "fy_label": f"FY{yy(y)}",
            "business_line": "premium cars, trucks, vans, buses and vehicle finance",
            "eps_normalized": {k: hist[k] for k in ys if k not in excl}, "eps_as_reported": {k: hist[k] for k in ys}, "excluded_years": excl,
            "revenue_eur_b": {k: round(rev[k] / 1000, 3) for k in ys}, "revenue_label": "revenue", "shares_m": {k: sh[k] for k in ys},
            "margin_signal_name": "Group EBIT margin change", "prev_fy_ebit_margin": round(e / r * 100, 2),
            "prev_fy_ebit_margin_note": f"FY{yy(y)} EBIT €{e:,.0f}M / revenue €{r:,.0f}M",
            "prev_fy_revenue_growth": pct(rev[y_], rev[str(y - 1)]) if y > 2006 else None, "prev_fy_cars_pct": pct(*pair[0]), "prev_fy_trucks_pct": pct(*pair[1]),
            "tax_rate": round(1 - n[0] / n[1], 4), "tax_note": taxed, "fcf_label": f"FY{yy(y)}", "fcf_b": fcf, "fcf_note": fcf_note, "cash_b": cash,
            "dividend_annual": div, "dividend_note": div_note, "cash_return_text": buyback, "groups": groups, "groups_basis": basis, "why": why,
            "history_sources": ["MB1", "MB3", "MB5", "MB7"], "pe_window_start": None, "normalization": "; ".join([note] + [x["note"] for x in excl.values()])}


BASIC = ("basic earnings per share from continuing operations: under U.S. GAAP to 2004, without one-time effects as the company printed it for 1997-2002; under IFRS from 2005")
N6 = ("basic earnings per share under U.S. GAAP to 2004, without one-time effects as the company printed it for 1997-2002; under IFRS for 2005 and 2006, the whole Group "
      "with Chrysler, as published on 2007-04-26 (no 2006 figure for the Group in its new structure is published)")
INT = lambda y, n, e: f"FY{yy(y)}: 1 less net profit from continuing operations €{n:,.0f}M / EBIT €{e:,.0f}M (tax, interest)"
n6, e6 = row("MB14", r"Net profit \|", least=2)[0], row("MB14", r"EBIT\w? ?\|?", after=r"^Revenues \| 4 \|", least=2)
e6 = 5489.0
quote("MB15", "EBIT6,0765,489")
VINTAGES = [
    vintage("MB17", ["MB13", "MB14", "MB15", "MB17"], 2006, "Daimler AG", (5000.0, 99000.0, (n6, e6)),
            f"FY06: 1 less net profit €{n6:,.0f}M / EBIT €{e6:,.0f}M of the whole Group (tax, interest)", G9M,
            "9M07 revenue by division (Interim Report Q3 2007)", WHY6, B6, round(FCF6 / 1000, 2), "free cash flow of the industrial business, 2006, with Chrysler",
            round(cash6 / 1000, 2), 1.50, "the FY2006 dividend (IFRS statements 2006)", N6),
    vintage("MB18", ["MB18"], 2007, "Daimler AG", (A7["ebit"][4][0], A7["rev"][4][0], (A7["net"][4][0], A7["ebit"][4][0])),
            INT(2007, A7["net"][4][0], A7["ebit"][4][0]), G7, "FY07 revenue by division (release of the 2007 results)", WHY7, B7R, None, None, None, 2.00,
            "the FY2007 dividend proposed on 2008-02-14", BASIC.replace("; under IFRS from 2005", "; under IFRS from 2005 (2005 still with Chrysler)")),
    vintage("MB19", ["MB19"], 2007, "Daimler AG", (A7["ebit"][4][0], r19[0], (A7["net"][4][0], A7["ebit"][4][0])),
            INT(2007, A7["net"][4][0], A7["ebit"][4][0]), G7, "FY07 revenue by division (Form 20-F for 2007)", WHY7, B7, None, None, round(cash7 / 1000, 2), 2.00,
            "the FY2007 dividend proposed to the annual meeting (Form 20-F for 2007)", BASIC),
    vintage("MB24", ["MB23", "MB24"], 2008, "Daimler AG", (A8["ebit"][4][0], A8["rev"][4][0], (A8["net"][4][0], A8["ebit"][4][0])),
            INT(2008, A8["net"][4][0], A8["ebit"][4][0]), G8, "FY08 revenue by division (release of the 2008 results)", WHY8, B8, -3.92,
            "free cash flow of the industrial business, 2008", None, 0.60, "the FY2008 dividend proposed on 2009-02-17", BASIC),
    vintage("MB25", ["MB23", "MB24", "MB25"], 2008, "Daimler AG", (A8["ebit"][4][0], r25[0], (A8["net"][4][0], A8["ebit"][4][0])),
            INT(2008, A8["net"][4][0], A8["ebit"][4][0]), G8, "FY08 revenue by division (Form 20-F for 2008)", WHY8, B8, -3.92,
            "free cash flow of the industrial business, 2008", round(cash8 / 1000, 2), 0.60, "the FY2008 dividend proposed to the annual meeting (Form 20-F for 2008)",
            BASIC),
]
assert row("MB19", r"EBIT|Earnings before interest and taxes \(EBIT\)1 \|", least=3)[0] == A7["ebit"][4][0]
quote("MB18", "The Annual Report 2007 will be published on the Internet on February 27")

# ── outlooks: a revenue figure for 2007, EBIT in words or euro bounds (text), words for 2009 ──
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": DOCS[sid][2].replace(" (Form 6-K)", ""), "words": quote(sid, words), **k}
GUIDES = [
    G(2007, "MB17", "EBIT of at least €8.5 billion anticipated for full-year 2007 (FY 2006: €5.0 billion)", revenue_b=99.0, revenue_growth=0.0,
      revenue_quote=quote("MB17", "we continue to anticipate total revenues of the same magnitude as in 2006 (€99 billion)")),
    G(2008, "MB18", "Daimler expects to post EBIT from continuing operations of well above the prior-year level in 2008"),
    G(2008, "MB20", "the Daimler Group continues to expect to post EBIT from ongoing operations of well above the prior-year level"),
    G(2008, "MB21", "the Daimler Group expects to post EBIT from ongoing operations of more than €7 billion in 2008"),
    G(2008, "MB22", "the Daimler Group expects to post EBIT from ongoing operations of more than €6 billion in 2008"),
    G(2009, "MB23", "the Daimler Group expects total unit sales to decrease significantly in 2009"),
    G(2009, "MB26", "the Daimler Group anticipates a gradual improvement in operating profitability as the year progresses. Earnings in the second quarter are "
                    "expected to be significantly negative once again, however"),
    G(2009, "MB27", "we anticipate a gradual improvement in the Daimler Group’s operating profitability in the course of the year"),
    G(2009, "MB28", "Group revenue amounted to €19.3 billion, while Group EBIT including adjustments and special items at Freightliner and Fuso amounted to €470 million"),
    G(2009, "MB29", "Daimler anticipates significant decreases in unit sales and revenue in full-year 2009"),
]
GUIDES[8]["preliminary"] = "Q3 2009"

# ── prices: the 20-Fs' Frankfurt share prices against Yahoo's closes as traded ──
PX = {}
for y, sid in (("1999", "MB2"), ("2004", "MB13"), ("2005", "MB13"), ("2006", "MB13"), ("2007", "MB19"), ("2008", "MB25")):
    v = row(sid, rf"{y}(?:\.+| \|)", after=r"[Aa]nnual highs and lows")
    cl = [c for d, c in CLOSES.items() if d[:4] == y]
    assert near(v[0], max(cl), 0.006) and near(v[1], min(cl), 0.006), (y, v, max(cl), min(cl))
    PX[y] = {"high": v[0], "low": v[1], "source": sid}
quote("MB18", "Share price Frankfurt (at period end, in EUR) | 61.40 | 47.40 | 68.59 | 38.63 | 70.64 | 39.41 | 66.50 | 46.80 | +42%")
for d, x in (("2007-03-30", 61.40), ("2007-06-29", 68.59), ("2007-09-28", 70.64), ("2007-12-28", 66.50), ("2006-12-29", 46.80)):
    assert near(CLOSES[d], x, 0.006), (d, CLOSES[d], x)
PRICE = {"yahoo_symbol": "MBG.DE", "sources": ["MB2", "MB13", "MB18", "MB19", "MB25"], "yearly_close_high_low": PX,
         "note": "each year's highest and lowest Frankfurt price as the 20-Fs print them; the closes used give them to the cent"}

FACTS = {"_doc_2008_2009": ("Daimler (Xetra: DAI) 2008-2009, generated by retro/generators/mbg/gen_mbg.py from the company's Forms 20-F and 6-K (retro/README.md, 'MBG'). "
                            "Method r2. Do not edit by hand."),
         "ticker": "MBG", "cik": 1067318, "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": [],
         "events": [], "company_names": [], "splits": [], "distributions": [], "one_off_tests": ONE_OFF, "rule_t": RULE_T, "price_basis": PRICE,
         "alternatives": {"eps_us_gaap_2005_2006": [US05, US06]}}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(D, "checklist_mbg.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
    print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
    for k, r in RULE_T.items():
        print(k, list(r["values"].values()), tuple(r["thresholds"].values()))
    for y, o in ONE_OFF.items():
        print(y, o["special_items_total_m"], o["net_income_m"], o["share_before_tax"], o["share_with_full_tax_relief"], o["distorted"])
