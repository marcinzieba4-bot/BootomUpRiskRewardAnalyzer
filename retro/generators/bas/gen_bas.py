#!/usr/bin/env python3
"""
Generate retro/facts/BAS.json (BASF, Ludwigshafen; Xetra: BAS) for 2008-2009 from BASF's own reports.

    python3 -I retro/generators/bas/gen_bas.py DIR [--check]
    python3 -I retro/generators/bas/gen_bas.py --urls          # the document URLs, one per line

DIR holds the PDFs under their own file names, converted by retro/tools/pdf2text.py (one .txt beside each .pdf; never committed). A
document's URL is https://www.basf.com/dam/<jcr id><path>, both from BASF's publication finder (its JSON answers a generic client name).
Every figure is read from its own labelled row, every rate is computed, every quotation is asserted in its own report, and
DIR/checklist_bas.json is written for retro/tools/verbatim.py. Dates are the ones the reports print themselves ('Published on ...', 'was
published on ...'); none prints an hour, so each document counts from the next Xetra trading day (the BMW rule). The finder's own dates
are not used: it dates the Annual Report 2008, published 2009-03-12, to December 2009.
--check compares the output with the committed fact sheet. Later ranges append to this sheet (a gen_bas_2010.py), so keep it byte-stable.
"""
import datetime as dt
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "BAS.json")
REP = "/basf/www/global/documents/en/investor-relations/calendar-and-publications/reports/"
FINDER = ("https://www.basf.com/api/content/delivery/overview/search/basf/www/global/en/investors/calendar-and-publications/"
          "publication-finder/main/overview_copy?limit=100&skip=0")
# id: (jcr id, path, title, the day the report prints as its publication, the words that say so and the file they are in, supports)
_JCR = json.load(open(os.path.join(HERE, "documents.json"), encoding="utf-8"))
_PUB = lambda s: ("own", s)
DOCS = {
    "BF1": ("2000/BASF_Annual_Report_1999.pdf", "BASF Annual Report 1999", "2000-03-15", _PUB("March 15, 2000."),
            "1997-1999 income from operations by segment (rule T); 1999's and 1998's net special items"),
    "BF2": ("2001/BASF_Financial_Report_2000.pdf", "BASF Financial Report 2000", "2001-03-14", _PUB("and was published on March 14, 2001."),
            "2000 and 1999 income from operations by segment (rule T)"),
    "BF3": ("2002/BASF_Financial_Report_2001.pdf", "BASF Financial Report 2001", "2002-03-14",
            _PUB("This report went to press on February 27, 2002 and was published on March 14, 2002."),
            "2001 and 2000 income from operations by segment (rule T); 2001's extraordinary income and earnings per share without it"),
    "BF4": ("2003/BASF_Financial_Report_2002.pdf", "BASF Financial Report 2002", "2003-03-18", _PUB("and was published on March 18, 2003."),
            "2002 and 2001 income from operations by segment (rule T); 2002's special items"),
    "BF5": ("2004/BASF_Financial_Report_2003.pdf", "BASF Financial Report 2003", "2004-03-17", _PUB("on March 17, 2004."),
            "2003 and 2002 income from operations by segment (rule T)"),
    "BF6": ("2005/BASF_Financial_Report_2004.pdf", "BASF Financial Report 2004", "2005-03-09", _PUB("and was published on March 9, 2005."),
            "the ten-year summary 1995-2004 under German GAAP and 2004's segments (rule T); 2003's and 2004's special items"),
    "BF7": ("2006/BASF_Financial_Report_2005.pdf", "BASF Financial Report 2005", "2006-03-14", _PUB("and was published on March 14, 2006."),
            "2005 and 2004 income from operations by segment under IFRS (rule T)"),
    "BF8": ("2007/BASF_Financial_Report_2006.pdf", "BASF Financial Report 2006", "2007-03-14", _PUB("and was published on March 14, 2007."),
            "the ten-year summary 1997-2006 (sales, earnings per share, shares, dividend), the 2006 segments, cash flow and taxes; its "
            "words on cyclicality"),
    "BF9": ("2007/BASF_Interim_Financial_Statements_Second-Quarter_2007.pdf", "BASF Group Second-Quarter Results 2007", "2007-08-01", _PUB("Published on August 1, 2007"),
            "Q2 2007 and Q2 2006 sales, income, segments"),
    "BF10": ("2007/BASF_Third-Quarter_Results_2007.pdf", "BASF Group Third-Quarter Results 2007", "2007-10-30",
             _PUB("Published on October 30, 2007"), "Q3 2007 and Q3 2006 sales, income, segments; the 2007 outlook"),
    "BF11": ("2008/Annual_Press_Conference_Report_2008.pdf", "BASF Annual Press Conference Report 2008", "2008-02-21",
             _PUB("Published on February 21, 2008"), "Q4 2007 and the full year 2007: sales, income, segments, earnings per share; the 2008 outlook"),
    "BF12": ("2008/BASF_Report_2007.pdf", "BASF Report 2007", "2008-03-12",
             ("BF11", "will be published on March 12, 2008."), "the ten-year summary 1998-2007, the 2007 segments, cash flow and taxes, the proposed "
             "dividend; its words on cyclicality"),
    "BF13": ("2008/BASF_First-Quarter_Results_2008.pdf", "BASF Group First-Quarter Results 2008", "2008-04-24",
             _PUB("Published on April 24, 2008"), "Q1 2008 and Q1 2007 sales, income, segments; the 2008 outlook; the proposed share split"),
    "BF14": ("2008/BASF_First-Half_Results_2008.pdf", "BASF Group First-Half Results 2008", "2008-07-31",
             _PUB("Published on July 31, 2008"), "Q2 2008 and Q2 2007 sales, income, segments; the 2008 outlook"),
    "BF15": ("2008/BASF_Third-Quarter_Results_2008.pdf", "BASF Group Third-Quarter Results 2008", "2008-10-30",
             _PUB("Published on October 30, 2008"), "Q3 2008 and Q3 2007 sales, income, segments; the 2008 outlook"),
    "BF16": ("2009/Annual_Press_Conference_Report_2009.pdf", "BASF Annual Press Conference Report 2009", "2009-02-26",
             _PUB("Published on February 26, 2009"), "Q4 2008 and the full year 2008: sales, income, segments, earnings per share; the 2009 outlook"),
    "BF17": ("2009/BASF_Report_2008.pdf", "BASF Report 2008", "2009-03-12",
             ("BF16", "will be published on March 12, 2009."), "the ten-year summary 1999-2008, the 2008 segments, cash flow and taxes, the proposed "
             "dividend; its words on cyclicality"),
    "BF18": ("2009/BASF_First_Quarter_Results_2009.pdf", "BASF Group First-Quarter Results 2009", "2009-04-30",
             _PUB("Published on April 30, 2009"), "Q1 2009 and Q1 2008 sales, income, segments; the 2009 outlook"),
    "BF19": ("2009/BASF_Second_Quarter_Results_2009.pdf", "BASF Group First-Half Results 2009", "2009-07-30",
             _PUB("Published on July 30, 2009"), "Q2 2009 and Q2 2008 sales, income, segments; the 2009 outlook"),
    "BF20": ("2009/BASF_Third_Quarter_Results_2009.pdf", "BASF Group Third-Quarter Results 2009", "2009-10-29",
             _PUB("Published on October 29, 2009"), "Q3 2009 and Q3 2008 sales, income, segments; the 2009 outlook"),
}
url = lambda sid: f"https://www.basf.com/dam/{_JCR[DOCS[sid][0]]}{REP}{DOCS[sid][0]}"
if "--urls" in sys.argv:
    print("\n".join(url(s) for s in DOCS))
    sys.exit(0)
D = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST, _TXT = {}, {}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\u00ad", ""))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("BAS.DE")
_q = _c["indicators"]["quote"][0]["close"]
CLOSES = {dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat(): c
          for t, c in zip(_c["timestamp"], _q) if c is not None}
DAYS = sorted(CLOSES)
path = lambda sid: os.path.join(D, os.path.basename(DOCS[sid][0])[:-4] + ".txt")


def text(sid):
    if sid not in _TXT:
        with open(path(sid), encoding="utf-8", errors="replace") as fh:
            _TXT[sid] = fh.read()
    return _TXT[sid]


def quote(sid, s):
    """Assert s (whitespace collapsed) is in the report; record it for verbatim.py."""
    assert re.sub(r"\s+", " ", s) in re.sub(r"\s+", " ", text(sid)), (sid, s[:140])
    if s not in CHECKLIST.setdefault(path(sid), []):
        CHECKLIST[path(sid)].append(s)
    return s


def column_quote(sid, s):
    """Assert a sentence set in one of two printed columns (pdftotext interleaves them): each of its printed lines, joined with '|', must be
    in the report; returns the sentence with the end-of-line hyphens closed ('growt-|h' is written 'growt=|h' and keeps no hyphen)."""
    for part in s.split("|"):
        quote(sid, part.replace("=", "-").strip())
    return re.sub(r"\s+", " ", s.replace("=|", "").replace("|", " ")).strip()


TOK = r"(?:\([\d.,]+\)|[\d][\d.,]*|[–-]|\.)"


def num(t):
    t = t.strip()
    if t in ("–", "-", "."):
        return None
    v = float(t.strip("()").replace(",", ""))
    return -v if t.startswith("(") else v


def row(sid, label, n, after=None, tokens=None, nth=0, last=False):
    """The first n numbers of the first line that starts with label (a regex) and holds at least `tokens` numbers, after the first (or last) line that
    matches `after`."""
    lines = text(sid).splitlines()
    i0 = 0
    if after:
        i0 = [i for i, l in enumerate(lines) if re.search(after, l)][-1 if last else 0]
    hits = 0
    for l0 in lines[i0:]:
        l = re.sub(r"[\x00-\x08\x0b-\x1f\xa0]", " ", l0)      # stray control characters of the conversion
        m = re.match(rf"\s*(?:{label})\s+(?={TOK}(?:\s|$))", l)
        if not m:
            continue
        toks = re.findall(rf"(?<!\S){TOK}(?!\S)", l[m.end():].replace("¹", ""))
        if len(toks) < (tokens or n):
            continue
        if hits == nth:
            quote(sid, l0.strip())
            return [num(t) for t in toks[:n]]
        hits += 1
    raise AssertionError((sid, label, "row not found"))


def next_day(day):
    return next(d for d in DAYS if d > day)


SOURCES = {}
for sid, (p, title, day, ev, sup) in DOCS.items():
    if ev:
        quote(sid if ev[0] == "own" else ev[0], ev[1])
    said = (f"published {day}, as the report itself says" if ev and ev[0] == "own" else
            f"published {day}, the day the press conference report gives" if ev else f"published by {day}")
    SOURCES[sid] = {"published": next_day(day), "release_time": f"{said}; no hour is stated, so it counts from the next Xetra trading day",
                    "title": title, "url": url(sid), "supports": sup}
# two reports set the date in a narrow column
quote("BF1", "March 1, 2000, and published on")
quote("BF5", "This report went to press")
PUB = {s: v["published"] for s, v in SOURCES.items()}
yy = lambda y: f"{int(y) % 100:02d}"
pct = lambda a, b: round((a / b - 1) * 100 + 0.0, 1)
half = lambda x, k: math.floor(x * 10 ** k + 0.5) / 10 ** k

# ── the ten-year summaries: the annual history of each vintage ──
TEN = {"BF8": (1997, 2006), "BF12": (1998, 2007), "BF17": (1999, 2008)}


def ten(sid):
    y0, y1 = TEN[sid]
    ys = range(y0, y1 + 1)
    a = r"\s+".join(str(y) for y in ys)                      # the table's own heading: its ten years
    r = {"sales": row(sid, "Sales", 10, a, 10, last=True), "ebit": row(sid, r"Income from operations \(EBIT\)", 10, a, 10, last=True),
         "ordinary": row(sid, "Income from ordinary activities", 10, a, 10, last=True), "net": row(sid, "Net income", 10, a, 10, last=True)}
    # earnings per share: 2001 carries a footnote mark ('9.722', '4.86 2') that belongs to the figure's note, not to it
    line = next(l for l in text(sid).splitlines() if re.match(r"\s*Earnings per share \(€\)(?: 8)?\s", l) and len(re.findall(r"\d+\.\d\d", l)) == 10)
    quote(sid, line.strip())
    r["eps"] = [float(x) for x in re.findall(r"\d+\.\d\d", line)]
    line = next(l for l in text(sid).splitlines() if re.match(r"\s*(?:\(in thousands\)7|\(million\) 7, 8)\s", l))
    quote(sid, line.strip())
    r["shares"] = [float(x.replace(",", "")) / (1 if sid == "BF17" else 1000) for x in re.split(r"\s{2,}", line.strip())[1:] for x in x.split()]
    assert all(len(v) == 10 for v in r.values()), (sid, {k: len(v) for k, v in r.items()})
    return {k: {str(y): x for y, x in zip(ys, v)} for k, v in r.items()}


T8, T12, T17 = ten("BF8"), ten("BF12"), ten("BF17")
for a, b, k in ((T8, T12, 1), (T12, T17, 2)):                  # the same year agrees from report to report, the split aside
    for y in set(a["eps"]) & set(b["eps"]):
        assert a["sales"][y] == b["sales"][y] and a["net"][y] == b["net"][y], (y, a["sales"], b["sales"], a["net"], b["net"])
        assert abs(a["eps"][y] / k - b["eps"][y]) <= 0.0051, (y, a["eps"][y], b["eps"][y])

# ── 2001: the extraordinary income of the pharmaceuticals business ──
quote("BF3", "Earnings per share were €9.72 in 2001, compared with €2.02 in 2000. Of this, €9.92 related to extraordinary income.")
quote("BF3", "This consists of extraordinary income of €5,976 million net of the related taxes and a loss of €118 million in income from current operations.")
quote("BF8", "Including extraordinary income")
EXCL = {"2001": {"note": ("2001 leaves the history: €9.72 a share as reported, of which €9.92 extraordinary income (the pharmaceuticals business "
                          "sold to Abbott), so the company's own figure without it is a loss"), "source": "BF3"}}
quote("BF3", "Abbott")

# ── the one-off tests of the years kept: net special items before tax (income from operations and financial result) ──
SPECIAL = {"1998": 199.0, "1999": -189.0}
quote("BF1", "Net special items                                      –189           199")
v = row("BF4", r"110\s+\(173\)\s+\(5\)\s+\(447\)\s+6\s+\(19\)\s+\(50\)\s+\(510\)", 1)
SPECIAL["2002"] = v[0]
v = row("BF6", r"\(121\)\s+\(2\)\s+\(17\)\s+\(61\)\s+\(112\)\s+\(56\)\s+\(405\)\s+\(379\)", 2)
SPECIAL["2004"], SPECIAL["2003"] = v
v = row("BF8", r"\(16\)\s+\(64\)\s+\(113\)\s+\(70\)\s+\(177\)\s+157\s+\(201\)\s+\(109\)", 2)
SPECIAL["2006"], SPECIAL["2005"] = v
v = row("BF3", "Special items", 2)                             # 2000: income from operations only
SPECIAL["2000"] = v[1]
quote("BF16", "special charges of €393 million in 2008 compared with")
quote("BF16", "€298 million in 2007.")
SPECIAL["2007"], SPECIAL["2008"] = -298.0, -393.0
ONE_OFF = {y: {"net_special_items_m": SPECIAL[y], "net_income_m": T17["net"].get(y, T12["net"].get(y))} for y in sorted(SPECIAL)}
for y, o in ONE_OFF.items():                                    # neither the AAPL FY2002 test nor its mirror is met
    assert abs(o["net_special_items_m"]) < 0.6 * o["net_income_m"], (y, o)

# ── rule T: 1998-2006, each change on one accounting basis (German GAAP to 2004, IFRS from 2005) ──
h6 = {k: row("BF6", lab, 10, tokens=10) for k, lab in (("sales", "Sales"), ("ebit", r"Income from operations \(EBIT\)"),
                                                       ("ordinary", "Income from ordinary activities"))}
HGB = {k: {str(y): x for y, x in zip(range(1995, 2005), v)} for k, v in h6.items()}
SEG = {}      # (this year, the year before) of income from operations by segment, from the last report that prints both
c, o = row("BF1", "Chemicals", 9, tokens=9), row("BF1", "Oil & Gas", 9, tokens=9)
SEG["1999"], SEG["1998"] = (o[3], o[4], c[3], c[4], "BF1"), (o[4], o[5], c[4], c[5], "BF1")
c, o = row("BF2", r"Chemicals\*?", 6, tokens=6), row("BF2", "Oil & Gas", 6, tokens=6)
SEG["2000"] = (o[2], o[3], c[2], c[3], "BF2")
c, o = row("BF3", "Chemicals", 6, tokens=6), row("BF3", "Oil & Gas", 6, tokens=6)
SEG["2001"] = (o[2], o[3], c[2], c[3], "BF3")
c, o = row("BF4", "Chemicals", 6, tokens=6), row("BF4", "Oil & Gas", 6, tokens=6)
SEG["2002"] = (o[2], o[3], c[2], c[3], "BF4")
for y, sid in (("2003", "BF5"), ("2004", "BF6"), ("2005", "BF7"), ("2006", "BF8")):       # the second segment table: EBIT first
    c, o = row(sid, "Chemicals", 6, tokens=6, nth=1), row(sid, "Oil & Gas", 6, tokens=6, nth=1)
    SEG[y] = (o[0], o[1], c[0], c[1], sid)
RAW = {k: {} for k in ("oil_gas", "chemicals", "sales", "ebit_margin", "pretax_margin")}
for y in range(1998, 2007):
    t, src = (HGB, "BF6") if y <= 2004 else (T8, "BF8")
    y, y0 = str(y), str(y - 1)
    s = [t["sales"][y0], t["sales"][y]]
    RAW["oil_gas"][y] = {"ebit_m": [SEG[y][1], SEG[y][0]], "source": SEG[y][4]}
    RAW["chemicals"][y] = {"ebit_m": [SEG[y][3], SEG[y][2]], "source": SEG[y][4]}
    RAW["sales"][y] = {"sales_m": s, "source": src}
    RAW["ebit_margin"][y] = {"sales_m": s, "income_m": [t["ebit"][y0], t["ebit"][y]], "source": src}
    RAW["pretax_margin"][y] = {"sales_m": s, "income_m": [t["ordinary"][y0], t["ordinary"][y]], "source": src}


def rt_value(k, r):
    if k in ("oil_gas", "chemicals", "sales"):
        a, b = r["sales_m" if k == "sales" else "ebit_m"]
        return round((b / a - 1) * 100, 2)
    (a0, a1), (p0, p1) = r["sales_m"], r["income_m"]
    return round((p1 / a1 - p0 / a0) * 10000, 1)


RULE_T = {}
for k, u in (("oil_gas", 1), ("chemicals", 1), ("sales", 1), ("ebit_margin", 10), ("pretax_margin", 10)):
    vals = {y: rt_value(k, r) for y, r in RAW[k].items()}
    s = sorted(vals.values())
    med = s[len(s) // 2]
    assert len(s) == 9
    rd = lambda x: math.floor(x / u + 0.5) * u
    RULE_T[k] = {"unit": u, "lower_is_better": False, "raw": RAW[k], "values": vals,
                 "thresholds": {"BEAR": rd(s[0] + s[0] - med), "BASE": rd(s[0]), "BULL": rd(med), "XBULL": rd(s[-1])}}

# ── quarterly prints ──
CALL = {"BF9": ("Q2 2007", 2007, 2, "Q3 2007 print (October 2007)"),
        "BF10": ("Q3 2007", 2007, 3, "Q4 2007 print (February 21, 2008)"),
        "BF11": ("Q4 2007", 2007, 4, "Q1 2008 print (April 24, 2008)"),
        "BF13": ("Q1 2008", 2008, 1, "Q2 2008 print (July 31, 2008)"),
        "BF14": ("Q2 2008", 2008, 2, "Q3 2008 print (October 30, 2008)"),
        "BF15": ("Q3 2008", 2008, 3, "Q4 2008 print (February 26, 2009)"),
        "BF16": ("Q4 2008", 2008, 4, "Q1 2009 print (April 30, 2009)"),
        "BF18": ("Q1 2009", 2009, 1, "Q2 2009 print (July 30, 2009)"),
        "BF19": ("Q2 2009", 2009, 2, "Q3 2009 print (October 29, 2009)"),
        "BF20": ("Q3 2009", 2009, 3, "Q4 2009 print (February 25, 2010)")}
# the calendar on each report's back pages dates the next one
quote("BF10", "Annual Results 2007:")
quote("BF10", "February 21, 2008")
for sid, words in (("BF11", "April 24, 2008"), ("BF13", "July 31, 2008"), ("BF14", "Oct. 30, 2008"), ("BF15", "Feb. 26, 2009"),
                   ("BF16", "April 30, 2009"), ("BF18", "2009"), ("BF19", "2009"), ("BF20", "2010")):
    quote(sid, words)
PRINTS = []
for sid, (q, fy, n, nxt) in CALL.items():
    e_ = r"(?:Income from operations(?: \(EBIT\))?)"
    after = r"^\s+4th Quarter\s+Full Year" if sid == "BF11" else None
    sales = row(sid, "Sales", 2, after, tokens=3)
    ebit = row(sid, e_, 2, after, tokens=3)
    pre = row(sid, r"Income before taxes and minority inter(?:ests|ets)", 2, after, tokens=3)
    net = row(sid, "Net income", 2, after, tokens=2)
    eps = row(sid, r"Earnings per shares? \(€\)\s?1?", 2, after, tokens=2)
    og, ch = row(sid, r"Oil & Gas", 12, tokens=12), row(sid, "Chemicals", 12, tokens=12)
    if q[0:2] == "Q4":
        shares = T12["shares"]["2007"] if fy == 2007 else half(918478.694 / 1000, 3)
        fx, vol, pri, port = None, None, None, None
        basis = "the report prints no quarterly average: shares outstanding at year-end"
        if fy == 2008:
            shares = T17["shares"]["2008"]
    else:
        w = row(sid, r"Number of outstanding shares \(weighted average\)\s+(?:\(Thousand\)|1,000)", 2)
        shares, basis = w[0] / 1000, "weighted average of the quarter"
        a_ = r"^\s*Factors influencing sales"
        vol, pri, port, fx = (row(sid, lab, 1, a_)[0] or 0.0 for lab in ("Volumes", "Prices", "Acquisitions/divestitures", "Currencies"))
        rep = pct(*sales)
        assert abs(vol + pri + port + fx - rep) <= 1.6, (q, vol, pri, port, fx, rep)
    raw = {"sales_m": sales, "ebit_m": ebit, "pretax_m": pre, "net_m": net, "og_ebit_m": [og[9], og[10]], "ch_ebit_m": [ch[9], ch[10]],
           "og_sales_m": og[:2], "ch_sales_m": ch[:2], "fx_points": fx, "volume_points": vol, "price_points": pri, "portfolio_points": port}
    assert abs(net[0] / eps[0] - shares) / shares < 0.03, (q, net[0] / eps[0], shares)
    m, m0, t, t0 = ebit[0] / sales[0] * 100, ebit[1] / sales[1] * 100, pre[0] / sales[0] * 100, pre[1] / sales[1] * 100
    rep = pct(*sales)
    p = {"quarter": q, "fy": fy, "q": n, "published": PUB[sid], "source": sid, "release": f"released {DOCS[sid][2]}",
         "release_time": "released the trading day before: public by that day's Xetra close", "raw": raw,
         "sales_b": round(sales[0] / 1000, 3), "sales_pct": rep, "og_pct": pct(og[9], og[10]), "ch_pct": pct(ch[9], ch[10]),
         "ebit_margin": round(m, 2), "ebit_margin_bp": round((m - m0) * 100, 1), "pretax_margin": round(t, 2),
         "pretax_margin_bp": round((t - t0) * 100, 1), "eps_q": eps[0], "eps_q_prior": eps[1], "shares_m": round(shares, 3), "shares_basis": basis,
         "lc_pct": round(rep - fx, 1) if fx is not None else rep,
         "lc_note": (f"sales {rep:+.1f}% as reported less {fx:+g} points of currencies" if fx is not None else
                     f"sales {rep:+.1f}% as reported: the report states the currency effect for the year only"),
         "factors_note": (f"volumes {vol:+g}%, prices {pri:+g}%, acquisitions and divestitures {port:+g}%, currencies {fx:+g}%" if fx is not None else
                          "volumes, prices and currencies stated for the year only"),
         "next_print": nxt}
    PRINTS.append(p)
BY = {p["quarter"]: p for p in PRINTS}

# ── the annual vintages and the full-year actuals of the Q4 reports ──
CF = r"(?:Payments related to (?:tangible and intangible assets|property, plant and equipment and intangible assets))"


def groups(sid, names, sales_after=None):
    out = []
    for n, lab in names:
        r = row(sid, lab, 2, sales_after, tokens=4)
        out.append([n, round(r[0] / 1000, 3), pct(r[0], r[1])])
    return out


def vintage(sid, y, T, names, why, buyback, after=None):
    ys, y_ = [k for k in T["eps"] if k not in EXCL], str(y)
    fcf = row(sid, "Cash provided by operating activities", 1, after, tokens=2)[0]
    pay = row(sid, CF, 1, tokens=2)[0]
    cash = row(sid, r"Cash and cash equivalents as of end of year", 1, tokens=2)[0]
    # the 2006 row opens with its note number, '(8)'
    tax = row("BF8", "Income taxes", 2, tokens=3)[1] if sid == "BF8" else row({"BF12": "BF11", "BF17": "BF16"}[sid], "Income taxes", 5, tokens=6)[3]
    e, s, o_ = T["ebit"][y_], T["sales"][y_], T["ordinary"][y_]
    div = {"BF8": 3.00, "BF12": 3.90, "BF17": 1.95}[sid]
    y0 = str(y - 1)
    if sid == "BF8":
        c, g = SEG["2006"][2:4], SEG["2006"][0:2]
    elif sid == "BF12":
        c, g = [row("BF11", n, 12, tokens=12, nth=1)[9:11] for n in ("Chemicals", "Oil & Gas")]
    else:
        c, g = [row("BF17", n, 6, tokens=6, nth=1)[0:2] for n in ("Chemicals", "Oil & Gas")]
    return {"published": PUB[sid], "sources": [sid], "company": "BASF Aktiengesellschaft" if sid == "BF8" else "BASF SE", "exchange": "Xetra",
            "listed_symbol": "BAS", "fy_label": f"FY{yy(y)}", "business_line": "chemicals, plastics, performance and crop protection products, oil and gas",
            "eps_normalized": {k: T["eps"][k] for k in ys}, "eps_as_reported": T["eps"], "excluded_years": {k: v for k, v in EXCL.items() if k in T["eps"]},
            "revenue_eur_b": {k: round(v / 1000, 3) for k, v in T["sales"].items()}, "revenue_label": "sales",
            "shares_m": {k: round(v, 3) for k, v in T["shares"].items()},
            "margin_signal_name": "Pre-tax margin change", "prev_fy_pretax_margin": round(o_ / s * 100, 2),
            "prev_fy_pretax_margin_note": f"FY{yy(y)} income before taxes and minority interests €{o_:,.0f}M / sales €{s:,.0f}M ({DOCS[sid][1]})",
            "prev_fy_ebit_margin": round(e / s * 100, 2), "prev_fy_sales_growth": pct(s, T["sales"][y0]),
            "prev_fy_og_pct": pct(*g), "prev_fy_ch_pct": pct(*c),
            "tax_rate": round(tax / o_, 4), "tax_note": f"FY{yy(y)} income taxes €{tax:,.0f}M / €{o_:,.0f}M ({DOCS[sid][1]})",
            "fcf_label": f"FY{yy(y)}", "fcf_b": round((fcf + pay) / 1000, 2),
            "fcf_note": f"cash provided by operating activities €{fcf:,.0f}M less payments for property, plant and equipment and intangible assets €{-pay:,.0f}M",
            "cash_b": round(cash / 1000, 2), "dividend_annual": div, "dividend_note": f"the FY{y} dividend proposed to the annual meeting ({DOCS[sid][1]})",
            "cash_return_text": buyback, "groups": names, "groups_basis": f"FY{yy(y)} sales by segment ({DOCS[sid][1]})", "why": why,
            "pe_window_start": None,
            "normalization": ("earnings per share as BASF's ten-year summary prints them: IFRS from 2004, German GAAP to 2003; " + EXCL["2001"]["note"])}


assert "Net income/earnings per share" in norm(text("BF8"))
for sid, s in (("BF8", "The proposed dividend of €3.00 per share"), ("BF12", "The proposed dividend of €3.90 per share"),
               ("BF17", "Proposed dividend of €1.95 per share")):
    quote(sid, s)
OLD = [("Plastics", "Plastics"), ("Chemicals", "Chemicals"), ("Oil & Gas", "Oil & Gas"), ("Performance Products", "Performance Products"),
       ("Agricultural Products & Nutrition", "Agricultural Products & Nutrition"), ("Other", r"Other\*")]
g8 = groups("BF8", OLD)
g12 = []
for n, a in (("Chemicals", "14,162 11,572 22.4"), ("Plastics", "13,496 12,775 5.6"), ("Performance Products", "11,697 10,133 15.4"),
             ("Oil & Gas", "10,517 10,687 (1.6)"), ("Agricultural Products & Nutrition", "4,989 4,934 1.1")):
    v = [num(x) for x in a.split()[:2]]
    line = next(l for l in text("BF11").splitlines() if re.match(r"\s*Sales\s", l) and norm(" ".join(re.findall(TOK, l)))[:len(a)] == a)
    quote("BF11", line.strip()[:line.strip().index(a.split()[2]) + len(a.split()[2])])
    g12.append([n, round(v[0] / 1000, 3), pct(v[0], v[1])])
g12.append(["Other", round(57.951 - sum(x[1] for x in g12), 3), pct(57951 - 14162 - 13496 - 11697 - 10517 - 4989, 2509)])
g17 = groups("BF17", [("Oil & Gas", "Oil & Gas"), ("Chemicals", "Chemicals"), ("Plastics", "Plastics"), ("Functional Solutions", "Functional Solutions"),
                      ("Performance Products", "Performance Products"), ("Agricultural Solutions", "Agricultural Solutions"), ("Other", "Other 1")])
for g, s in ((g8, T8["sales"]["2006"]), (g12, T12["sales"]["2007"]), (g17, T17["sales"]["2008"])):
    assert abs(sum(x[1] for x in g) - s / 1000) < 0.002, (g, s)
g8, g12, g17 = (sorted(g[:-1], key=lambda x: -x[1]) + g[-1:] for g in (g8, g12, g17))

W8 = ("'" + column_quote("BF8", "Cyclical fluctuations in demand in key customer seg=|ments, as well as intense competition in sales markets,|"
                         "present operating risks in our Chemicals, Performance|Products and Plastics segments.") + "' (Financial Report 2006)")
W12 = ("the 2007 report counts '" + quote("BF12", "Cyclical fluctuations in our important markets") + "' among the risks that could influence operating "
       "income and says the acquisitions reduced its dependency on '" + quote("BF12", "the cyclicality of the chemical industry") + "' (BASF Report 2007)")
W17 = ("'" + column_quote("BF17", "We strengthen our position and reduce the cyclical nature|of our business through acquisitions.") + "' (BASF Report 2008)")
B8 = "BASF bought back 14.7 million of its shares for about €938 million in 2006"
column_quote("BF8", "In 2006, BASF Aktiengesellschaft bought back 14.7 million|€938 million and an average price of €63.84 per share.")
B12 = "BASF bought back 21.5 million of its shares for €1.9 billion in 2007"
column_quote("BF12", "In 2007, BASF bought back 21.5 million shares for €1.9 bil=|lion at an average price of €88.35 per share.")
B17 = "BASF bought back 37.9 million of its shares for €1.6 billion in 2008 and stopped the programme in the fourth quarter"
column_quote("BF17", "In 2008, BASF bought back 37.9 million shares for|total of €1,618 million.")
quote("BF16", "New share buyback program started in July 2008 stopped in the fourth quarter due to financial and economic crisis")
VINTAGES = [vintage("BF8", 2006, T8, g8, W8, B8, r"^Million €"), vintage("BF12", 2007, T12, g12, W12, B12), vintage("BF17", 2008, T17, g17, W17, B17)]


def seg_row(sid, i):
    """The i-th six-figure 'Income from operations (EBIT)' row of a press conference report."""
    try:
        return row(sid, r"Income from operations \(EBIT\)", 6, tokens=6, nth=i)
    except AssertionError:
        return None


for q, y, sid, T in (("Q4 2007", 2007, "BF11", T12), ("Q4 2008", 2008, "BF16", T17)):
    v = VINTAGES[1 if y == 2007 else 2]
    if y == 2007:
        f = [row(sid, lab, 1, tokens=3)[0] for lab in ("Sales", r"Income from operations \(EBIT\)", "Income before taxes and minority interests", "Net income", r"Earnings per share \(€\)")]
    else:
        f = [row(sid, lab, 5, tokens=5)[3 if lab != "Net income" else 3] for lab in
             ("Sales", r"Income from operations \(EBIT\)", "Income before taxes and minority interests", "Net income", r"Earnings per share \(€\) 1")]
    assert f == [T["sales"][str(y)], T["ebit"][str(y)], T["ordinary"][str(y)], T["net"][str(y)], T["eps"][str(y)]], (q, f)
    # the two segments' full-year income from operations, from their own key data: quarter, prior, %, year, prior, %
    raw = BY[q]["raw"]
    c, g = ([x[3:5] for i in range(12) for x in [seg_row(sid, i)] if x and x[:2] == raw[k]][0] for k in ("ch_ebit_m", "og_ebit_m"))
    assert (pct(*g), pct(*c)) == (v["prev_fy_og_pct"], v["prev_fy_ch_pct"]), (q, g, c)
    BY[q]["fy_actual"] = {"fy": y, "fy_label": f"FY{yy(y)}", "eps_normalized": f[4], "revenue_eur_b": round(f[0] / 1000, 3),
                          "shares_m": round(T["shares"][str(y)], 3), "pretax_margin": v["prev_fy_pretax_margin"], "ebit_margin": v["prev_fy_ebit_margin"],
                          "pretax_margin_note": f"FY{yy(y)} income before taxes and minority interests €{f[2]:,.0f}M / sales €{f[0]:,.0f}M ({DOCS[sid][1]})",
                          "sales_growth": v["prev_fy_sales_growth"], "og_pct": pct(*g), "ch_pct": pct(*c), "tax_rate": v["tax_rate"],
                          "tax_note": v["tax_note"].replace(DOCS[{"BF11": "BF12", "BF16": "BF17"}[sid]][1], DOCS[sid][1]),
                          "normalization_note": f"FY{y} €{f[4]:.2f} from the annual press conference report"}

# ── outlooks: one is a figure (the 2007 sales), the rest are words ──
gs = quote("BF10", "We expect sales of close to €58 billion in 2007.")
G = lambda fy, sid, words, **k: {"fy": fy, "published": PUB[sid], "source": sid, "doc": f"{DOCS[sid][1]}", "words": words, **k}
GUIDES = [
    G(2007, "BF10", column_quote("BF10", "we expect EBIT before special items in 2007 to ex=|ceed the previous year’s record level."), sales_b=58.0,
      sales_growth=pct(58000.0, T8["sales"]["2006"]), sales_quote=gs),
    G(2008, "BF11", quote("BF11", "Increase sales and slightly improve income from operations before special items")),
    G(2008, "BF13", quote("BF13", "Higher sales and slightly higher income from operations before special items")),
    G(2008, "BF14", column_quote("BF14", "folio, we aim to increase sales and to improve EBIT before|special items slightly.")),
    G(2008, "BF15", column_quote("BF15", "we will increase|sales in 2008 and make every effort to match the excellent|EBIT before special items recorded the previous year.")),
    G(2009, "BF16", quote("BF16", "we expect a decline in sales compared with 2008 and an even greater decline in income from operations.")),
    G(2009, "BF18", quote("BF18", "Decline in sales and even greater decline in income from operations expected in 2009 despite the acquisitions of Ciba Holding AG and Revus Energy ASA")),
    G(2009, "BF19", column_quote("BF19", "we anticipate|a significant decline in sales and earnings.")),
    G(2009, "BF20", column_quote("BF20", "we anticipate a significant decline in sales|and earnings for full year 2009.") + " " +
      quote("BF20", "Fourth quarter of 2009: sales expected to be at the level of the previous quarter")),
]
GUIDES[3]["words"] = GUIDES[3]["words"].replace("folio, ", "")

# ── the change of legal form and the share split ──
SOURCES["BF21"] = {"published": next_day("2008-01-14"), "release_time": "company release of 2008-01-14; the hour is not known, so it counts from the next Xetra trading day",
                   "title": "BASF release of 2008-01-14: the conversion into a European Company (Societas Europaea) is complete with its entry in the commercial register",
                   "url": "https://www.agribusinessglobal.com/markets/europe/basf-officially-a-european-company/",
                   "supports": "the name BASF SE"}
quote("BF12", "January 14, 2008 (day of entry of BASF SE in the commercial register of")
NAMES = [{"published": SOURCES["BF21"]["published"], "source": "BF21", "name": "BASF SE",
          "note": "the conversion of BASF Aktiengesellschaft; the shares, the listing and the symbol do not change"}]
column_quote("BF13", "Meeting 2008. Shareholders would receive one additional|no-par share for each BASF share held.")
column_quote("BF14", "deposit accounts and the stock exchange listing took|place on June 27, 2008.")
SPLITS = [{"effective": "2008-06-27", "ratio": 2.0, "published": PUB["BF13"], "source": "BF13",
           "note": "one additional share for each share held, proposed in the first-quarter report to the annual meeting of April 24, 2008"}]
SPLIT_EVIDENCE = {"sources": ["BF14"], "note": "the First-Half Results 2008 print the day the listing was adjusted, June 27, 2008; Yahoo's split date and ratio agree"}

# ── prices: the share tables of the reports against Yahoo's closes, as traded before the split ──
PX = {}
for y in range(2001, 2008):
    cl = [c * 2 for d, c in CLOSES.items() if d[:4] == str(y)]
    PX[str(y)] = [round(max(cl), 2), round(min(cl), 2), round(cl[-1], 2)]
s = [l for l in text("BF8").splitlines() if re.match(r"Year(?:-end price| high| low) \(€\)", l)]
r = [[float(x) for x in re.findall(r"\d+\.\d\d", l)] for l in s[:3]]
assert all(PX[str(2002 + i)] == [r[1][i], r[2][i], r[0][i]] for i in range(5)), (PX, r)
for l in s[:3]:
    quote("BF8", l.strip())
for lab, k in (("Year-end price", 2), ("Year high", 0), ("Year low", 1)):
    l = next(l for l in text("BF12").splitlines() if re.match(rf"\s*{lab}\s+€", re.sub(r"[\x00-\x08]", "", l)))
    quote("BF12", l.strip())
    assert float(re.findall(r"\d+\.\d\d", l)[-1]) == PX["2007"][k], (lab, l)
PRICE = {"yahoo_symbol": "BAS.DE", "sources": ["BF8", "BF12"], "yearly_close_high_low_last": {y: PX[y] for y in sorted(PX) if y >= "2002"},
         "note": "each year's highest, lowest and last Xetra close as the reports' share tables print them, before the split; twice Yahoo's closes give them to the cent"}

FACTS = {"_doc_2008_2009": ("BASF (Xetra: BAS) 2008-2009, generated by retro/generators/bas/gen_bas.py from BASF's own reports (retro/README.md, 'BAS'). "
                            "Method r2. Do not edit by hand."),
         "ticker": "BAS", "listed_on": FINDER, "sources": SOURCES, "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "dividends": [],
         "events": [], "company_names": NAMES, "splits": SPLITS, "split_evidence": SPLIT_EVIDENCE, "distributions": [], "one_off_tests": ONE_OFF,
         "rule_t": RULE_T, "price_basis": PRICE}
out = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
n = sum(len(v) for v in CHECKLIST.values())
if CHECK:
    print("identical" if open(OUT, encoding="utf-8").read() == out else "DIFFERS", n, "strings")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    with open(os.path.join(D, "checklist_bas.json"), "w", encoding="utf-8") as fh:
        json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
    print(OUT, len(PRINTS), "prints", len(VINTAGES), "vintages", n, "strings")
    for k, r in RULE_T.items():
        print(k, list(r["values"].values()), tuple(r["thresholds"].values()))
