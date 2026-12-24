#!/usr/bin/env python3
"""
Extend retro/facts/INTU.json with 2010-2013 (the facts public from 2010-01-01 to 2013-12-31) from Intuit Inc.'s own filings (CIK 896878).

The 2008-2009 sheet (gen_intu.py) is the base: every earlier source, vintage, print, guide, split, one-off test, printed price and the
rule-T block are asserted unchanged, and this script only appends. As in gen_intu.py, every raw figure is read from its labelled row of
its own filing (the row string is kept in the fact and written to the verbatim checklist), every rate, margin and gap is computed here,
never typed, every identity a statement carries is asserted, and every quoted sentence is asserted word for word in its own filing. Only
filings accepted by 2013-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 896878 DIR
    python3 retro/tools/edgar.py fetch 896878 DIR --from 2006-06-01 --to 2014-01-01 --forms 8-K 8-K/A 10-K 10-Q
    python3 retro/tools/edgar.py fetch 896878 DIR --from 1997-01-01 --to 2006-06-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/intu/gen_intu.py DIR               # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/intu/gen_intu_2010.py DIR          # appends to retro/facts/INTU.json; DIR/checklist_intu_2010.json
    python3 -I retro/generators/intu/gen_intu_2010.py DIR --check  # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_intu_2010.json

Run with python3 -I: the filings are untrusted input and are only read as text. A later range extends this sheet with its own generator,
appending to what this script writes.
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "INTU.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/896878/"
CUT = "2013-12-31"
DOC_ADD = " Extended to 2013-12-31 by retro/generators/intu/gen_intu_2010.py, which appends and changes no earlier fact."
PRICE_ADD = "; the same holds for every close to 2013-12-31 (no split)"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or len(BASE["sources"]) > 27:      # the sheet already holds this range: the base is its 2008-2009 part
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 27}
    for k in ("history_vintages", "prints", "guides"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2010-01-01"]
    BASE["dividends"] = []
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2009}
    pp = BASE["printed_prices"]
    pp["quarters"] = {k: v for k, v in pp["quarters"].items() if int(k[2:]) <= 27}
    pp["closes"] = [c for c in pp["closes"] if int(c["source"][2:]) <= 27]
    BASE["_doc"] = BASE["_doc"].split(DOC_ADD)[0]
    BASE["price_basis"] = BASE["price_basis"].split(PRICE_ADD)[0]
BASE0 = copy.deepcopy(BASE)
assert len(BASE["sources"]) == 27 and [len(BASE[k]) for k in ("history_vintages", "prints", "guides")] == [3, 10, 10]


def note(path, s):
    CHECKLIST.setdefault(path, [])
    if s not in CHECKLIST[path]:
        CHECKLIST[path].append(s)
    return s


def doc(acc, kind, pattern):
    hits = glob.glob(os.path.join(DIR, kind, acc, pattern))
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


_T = {}


def text(path):
    if path not in _T:
        with open(path, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        _T[path] = (raw.split("\n"), re.sub(r"\s+", " ", raw))
    return _T[path][1]


def lines(path):
    text(path)
    return _T[path][0]


def quote(path, s):
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:110])
    return note(path, s)


def num(cell):
    c = cell.strip().replace("$", "").replace(",", "").strip()
    if c in ("—", "-", "--", "---"):
        return 0.0
    neg = c.startswith("(")
    c = c.strip("()").strip()
    return -float(c) if neg else float(c)


def nums(ln):
    out = []
    for c in ln.split(" | ")[1:]:
        try:
            out.append(num(c))
        except ValueError:
            pass
    return out


def label(ln):
    return re.sub(r" \[\w\]$", "", ln.split(" | ")[0].strip().rstrip(". ").strip())


def row(path, labels, n, start=0, end=None):
    """The first row in lines[start:end] whose label is one of `labels` (or matches it, a compiled regex) with at least n numeric cells."""
    labels = (labels,) if isinstance(labels, str) else labels
    hit = labels.fullmatch if hasattr(labels, "fullmatch") else (lambda s: s in labels)
    for ln in lines(path)[start:end]:
        if " | " in ln and hit(label(ln)):
            v = nums(ln)
            if len(v) >= n:
                note(path, ln)
                return ln, v[:n]
    raise AssertionError((path, labels, start, end))


def maybe(path, labels, n, start, end):
    try:
        return row(path, labels, n, start, end)
    except AssertionError:
        return None, [0.0] * n


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
M = lambda k: f"${k / 1000:,.1f}M" if k >= 0 else f"$({-k / 1000:,.1f})M"       # $ thousands
E = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources ─────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, published, filed text)
    2010: ("IN28", "0000950123-10-086635", "2010-09-16", "accepted 2010-09-16 14:33 ET (during the session)"),
    2011: ("IN29", "0000896878-11-000093", "2011-09-14", "accepted 2011-09-14 14:52 ET (during the session)"),
    2012: ("IN30", "0000896878-12-000146", "2012-09-13", "accepted 2012-09-13 15:49 ET (during the session)"),
    2013: ("IN31", "0000896878-13-000149", "2013-09-16",
           "accepted 2013-09-13 16:00 ET (38 seconds after the close); public before the open of 2013-09-16"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance in ET)
    "Q2 FY10": ("IN32", "0000950123-10-014121", "2010-02-19", "February 18", "2010-02-18 16:14"),
    "Q3 FY10": ("IN33", "0000950123-10-051570", "2010-05-21", "May 20", "2010-05-20 16:07"),
    "Q4 FY10": ("IN34", "0000950123-10-079160", "2010-08-20", "August 19", "2010-08-19 16:08"),
    "Q1 FY11": ("IN35", "0000950123-10-107033", "2010-11-19", "November 18", "2010-11-18 16:09"),
    "Q2 FY11": ("IN36", "0000950123-11-015163", "2011-02-18", "February 17", "2011-02-17 16:10"),
    "Q3 FY11": ("IN37", "0000950123-11-052073", "2011-05-20", "May 19", "2011-05-19 16:11"),
    "Q4 FY11": ("IN38", "0001193125-11-226502", "2011-08-19", "August 18", "2011-08-18 16:05"),
    "Q1 FY12": ("IN39", "0001193125-11-315656", "2011-11-18", "November 17", "2011-11-17 16:09"),
    "Q2 FY12": ("IN40", "0000896878-12-000035", "2012-02-22", "February 21", "2012-02-21 16:02"),
    "Q3 FY12": ("IN41", "0000896878-12-000061", "2012-05-18", "May 17", "2012-05-17 16:07"),
    "Q4 FY12": ("IN42", "0000896878-12-000118", "2012-08-22", "August 21", "2012-08-21 16:08"),
    "Q1 FY13": ("IN43", "0000896878-12-000159", "2012-11-16", "November 15", "2012-11-15 16:03"),
    "Q2 FY13": ("IN44", "0000896878-13-000043", "2013-02-22", "February 21", "2013-02-21 16:03"),
    "Q3 FY13": ("IN45", "0000896878-13-000065", "2013-05-22", "May 21", "2013-05-21 16:07"),
    "Q4 FY13": ("IN46", "0000896878-13-000112", "2013-08-21", "August 20", "2013-08-20 16:08"),
    "Q1 FY14": ("IN47", "0000896878-13-000161", "2013-11-22", "November 21", "2013-11-21 16:08"),
}
UPD = {  # an 8-K between two earnings releases that changes a guided number: (id, accession, published, acceptance in ET, title)
    "2013-02-07": ("IN48", "0000896878-13-000036", "2013-02-08", "2013-02-07 16:03",
                   "Intuit 8-K (Items 2.02, 9.01), 2013-02-07: Intuit Updates Second-quarter Outlook Due to Late Start of Tax Season"),
    "2013-04-24": ("IN49", "0000896878-13-000059", "2013-04-25", "2013-04-24 16:47",
                   "Intuit 8-K (Items 7.01, 9.01), 2013-04-24: Intuit Reports Season Results for TurboTax; Revises Guidance"),
    "2013-08-01": ("IN50", "0000896878-13-000095", "2013-08-05", "2013-08-02 16:39",
                   "Intuit 8-K (Items 2.01, 7.01, 9.01), 2013-08-01: Intuit Closes Financial Services Transaction; Updates Fourth-quarter and Full-year Guidance"),
}
BASE_REL = {"Q3 FY09": ("IN25", "0000950134-09-011167"), "Q1 FY09": ("IN23", "0000950134-08-020911"), "Q2 FY09": ("IN24", "0000950134-09-003292"),
            "Q4 FY09": ("IN26", "0000950123-09-036939"), "Q1 FY10": ("IN27", "0000950123-09-064345")}
SRC = {}
SUPPORT = {
    2010: "the fiscal 2010 history vintage (five-year summary 2006-2010, statements 2008-2010), segments",
    2011: "the fiscal 2011 history vintage (five-year summary 2007-2011, statements 2009-2011), segments",
    2012: "the fiscal 2012 history vintage (five-year summary 2008-2012, statements 2010-2012), segments, the quarters of fiscal 2012 without Intuit Websites",
    2013: "the fiscal 2013 history vintage (five-year summary 2009-2013, statements 2011-2013), segments, the quarters of fiscal 2013 without the businesses sold"}
for fy, (sid, acc, pub, filed) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Intuit Inc. 10-K for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=SUPPORT[fy])
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=f"Intuit {q} earnings release (8-K exhibit 99.01)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the {q} statement of operations, balance sheet and the guidance table")
for d, (sid, acc, pub, acc_t, title) in UPD.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}", title=title,
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports="the revised ranges of its guidance table"
                    + ("; the pro forma statements without the Financial Services business (exhibit 99.02)" if d == "2013-08-01" else ""))
assert all(s["published"] <= CUT for s in SRC.values()) and not set(SRC) & set(BASE["sources"])
K = {fy: doc(v[1], "tenk", "10-K__*.rows.txt") for fy, v in TENK.items()}
K9 = doc("0000950123-09-043307", "tenk", "10-K__*10vk.rows.txt")          # the FY2009 10-K (IN13), in the base
KID = {**{fy: v[0] for fy, v in TENK.items()}, 2003: "IN7", 2004: "IN8", 2005: "IN9", 2006: "IN10", 2007: "IN11", 2008: "IN12", 2009: "IN13"}
R = {q: doc(v[1], "eightk", "EX-99.01*.rows.txt") for q, v in {**REL, **BASE_REL}.items()}
U = {d: doc(v[1], "eightk", "EX-99.01*.rows.txt") for d, v in UPD.items()}
PF = doc(UPD["2013-08-01"][1], "eightk", "EX-99.02*.rows.txt")
RID = {q: v[0] for q, v in {**REL, **BASE_REL}.items()}
with open(os.path.join(DIR, "allrows.json"), encoding="utf-8") as fh:      # each acceptance time against EDGAR's index (UTC)
    IDX = {r[3]: r for r in json.load(fh)}
for acc, et in [(v[1], v[4]) for v in REL.values()] + [(v[1], v[3]) for v in UPD.values()] + [(v[1], v[3][9:25]) for v in TENK.values()]:
    u, d0 = dt.datetime.fromisoformat(IDX[acc][1][:16]), dt.datetime.fromisoformat(et)
    h = (u - d0).total_seconds() / 3600
    mar = dt.date(d0.year, 3, 8) + dt.timedelta(days=(6 - dt.date(d0.year, 3, 8).weekday()) % 7)       # US summer time: second Sunday of
    nov = dt.date(d0.year, 11, 1) + dt.timedelta(days=(6 - dt.date(d0.year, 11, 1).weekday()) % 7)     # March to the first of November
    assert h == (4 if mar <= d0.date() < nov else 5), (acc, u, et)

# ── the statements of operations ($ millions in every filing of the range; the sheet keeps $ thousands) ────────────────────────────────
KEYS = {
    "rev": ("Total net revenue",), "c1": ("Cost of product revenue",), "c2": ("Cost of service and other revenue",),
    "c4": ("Amortization of purchased intangible assets", "Amortization of acquired technology"),
    "ms": ("Selling and marketing",), "rd": ("Research and development",), "ga": ("General and administrative",),
    "tc": ("Total costs and expenses",),
    "op": re.compile(r"(Operating (income|loss|income \(loss\)))( from continuing operations)?"),
}


def statement(path, n, start, end):
    d = {k: row(path, labs, n, start, end) for k, labs in KEYS.items()}
    other = [maybe(path, labs, n, start, end) for labs in (("Acquisition-related charges", "Amortization of other acquired intangible assets",
                                                            "Amortization of other purchased intangible assets"),
                                                           ("Goodwill and intangible asset impairment charge",))]
    out = []
    for j in range(n):
        g = lambda k: d[k][1][j]
        assert abs(g("rev") - g("tc") - g("op")) < 1.5, (path, j, "operating income")
        lines_ = sum(g(k) for k in ("c1", "c2", "c4", "ms", "rd", "ga")) + sum(v[j] for _, v in other)
        assert abs(lines_ - g("tc")) < 3.5, (path, j, "the cost lines", lines_, g("tc"))      # rounding of eight lines
        out.append(dict(revenue_k=g("rev") * 1000, cost_of_revenue_k=(g("c1") + g("c2") + g("c4")) * 1000, ms_k=g("ms") * 1000,
                        rd_k=g("rd") * 1000, ga_k=g("ga") * 1000, op_income_k=g("op") * 1000))
    return out, [v[0] for v in d.values()] + [s for s, v in other if s]


OPEX = ("ms_k", "rd_k", "ga_k")
PRE = re.compile(r"(Income|Loss|Income \(loss\)) from continuing operations before income taxes|Loss before income taxes")
CONT = re.compile(r"(Basic and diluted|Diluted) net (income|loss|income ?\(loss\)) ?per share from continuing operations")
TOT = re.compile(r"(Basic and diluted|Diluted) net (income|loss|income \(loss\)) per share")
SHR = re.compile(r"Shares used in (basic and )?diluted per share (amounts|calculations)")


def st_lines(path):
    L = lines(path)
    for i, ln in enumerate(L):
        if ln.strip() == "CONSOLIDATED STATEMENTS OF OPERATIONS" and any(x.strip().startswith("Net revenue") for x in L[i:i + 6]):
            return i, next(k for k in range(i, i + 60) if L[k].startswith("See accompanying notes"))
    raise AssertionError(path)


IS, SHARES, FIVE = {}, {}, {}
for fy in TENK:
    path = K[fy]
    i, j = st_lines(path)
    assert any(ln.endswith(f"{fy} | {fy - 1} | {fy - 2}") for ln in lines(path)[i:i + 4]), fy
    out, rows = statement(path, 3, i, j)
    IS[fy] = {fy - k: out[k] for k in range(3)}
    sh = row(path, SHR, 3, i, j)
    SHARES[fy] = (sh[0], {fy - k: sh[1][k] for k in range(3)})
    L = lines(path)
    f = next(k for k, ln in enumerate(L) if ln.startswith("Consolidated Statement of Operations Data"))
    assert L[f + 1].endswith(" | ".join(str(fy - k) for k in range(5))), fy
    rv, ec, et = row(path, "Total net revenue", 5, f, f + 25), row(path, CONT, 5, f, f + 25), row(path, TOT, 5, f, f + 25)
    FIVE[fy] = {fy - k: dict(eps=ec[1][k], eps_total=et[1][k], revenue_k=rv[1][k] * 1000) for k in range(5)}
    FIVE[fy]["rows"] = [rv[0], ec[0], et[0]]
    for y in (fy, fy - 1, fy - 2):
        assert IS[fy][y]["revenue_k"] == FIVE[fy][y]["revenue_k"], (fy, y)
    s3 = row(path, CONT, 3, i, j)
    assert s3[1] == ec[1][:3], (fy, "EPS in the statement against the five-year summary")
for a, b in ((2010, 2011), (2011, 2012), (2012, 2013)):      # total EPS never changes between two 10-Ks: only businesses are reclassified
    for y in range(b - 4, a + 1):
        assert FIVE[a][y]["eps_total"] == FIVE[b][y]["eps_total"], (a, b, y)
    same = all(FIVE[a][y]["eps"] == FIVE[b][y]["eps"] and FIVE[a][y]["revenue_k"] == FIVE[b][y]["revenue_k"] for y in range(b - 4, a + 1))
    assert same == (b == 2011), (a, b)                        # recast in the FY2012 and FY2013 10-Ks, not in the FY2011 one

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each new year's own statement ─────────────────────────────────────────
ONE_OFF = {}
LISTED = [("goodwill and intangible asset impairment", ("Goodwill and intangible asset impairment charge",)),
          ("acquisition-related charges", ("Acquisition-related charges",))]
for fy in TENK:
    path = K[fy]
    i, j = st_lines(path)
    pre, net = row(path, PRE, 3, i, j), row(path, "Net income from continuing operations", 3, i, j)
    items = [(nm,) + maybe(path, labs, 3, i, j) for nm, labs in LISTED]
    ch = {nm: v[0] * 1000 for nm, s, v in items if s and v[0]}
    c, p, n = sum(ch.values()), pre[1][0] * 1000, net[1][0] * 1000
    assert n > 0 and c < 0.25 * (p + c), (fy, "a year near the one-off tests: decide it before building")
    ONE_OFF[str(fy)] = dict(source=KID[fy], charges_k=ch, gains_k={}, pretax_k=p, net_income_continuing_k=n, pretax_without_k=p + c,
                            rows=[s for nm, s, v in items if s and v[0]] + [pre[0], net[0]], kept=True, verdict="kept",
                            share_of_pretax_without_pct=r1(c / (p + c) * 100))

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {
    2010: "Intuit Inc. is a leading provider of business and financial management solutions for small and medium-sized businesses, consumers, "
          "accounting professionals and financial institutions.",
    2011: "Intuit Inc. is a leading provider of innovative business and financial management solutions for small and medium-sized businesses, "
          "consumers, accounting professionals and financial institutions.",
    2012: "Intuit Inc. is a leading provider of innovative business and financial management solutions for small businesses, consumers, accounting "
          "professionals and financial institutions.",
    2013: "Intuit Inc. is a leading provider of innovative business and financial management solutions for small businesses, consumers and "
          "accounting professionals."}
COMP = "We face intense competition in all of our businesses, both domestically and internationally."
SAGE = ("Our small business products and services face competitive challenges from companies such as The Sage Group plc, which offers software and "
        "associated services that directly target small business customers.")
BLOCK = ("In the private sector we face intense competition from H&R Block, which provides assisted tax preparation services in its stores and a "
         "competing software offering called H&R Block At Home")
RIVALS = {2010: ("Our small business products and services face competitive challenges from companies such as NetSuite Inc. and The Sage Group plc, "
                 "which offer software and associated services that directly target small business customers.", BLOCK),
          2011: (SAGE, BLOCK), 2012: (SAGE, BLOCK), 2013: (SAGE, BLOCK)}
SEASON = {2010: "Our revenue and earnings are highly seasonal and our quarterly results fluctuate significantly.",
          **{y: "Our businesses are highly seasonal and our quarterly results could fluctuate significantly." for y in (2011, 2012, 2013)}}
OFFSH = "We outsource to several firms domestically and internationally."
LISTING = "Intuit’s common stock is quoted on the NASDAQ Global Select Market under the symbol “INTU.”"
DIVQ = {2010: "Intuit has never paid any cash dividends on its common stock.",
        2011: "In August 2011 our Board of Directors declared the first cash dividend in our history of $0.15 per share of outstanding common stock",
        2012: "In August 2012 our Board of Directors declared a quarterly cash dividend of $0.17 per share of outstanding common stock",
        2013: "In August 2013 our Board of Directors declared a quarterly cash dividend of $0.19 per share of outstanding common stock"}
DIVA = {2010: 0.0, 2011: 0.60, 2012: 0.68, 2013: 0.76}
CLOUD = {   # the company's own cloud words, for the dates from the CLOUD theme's live date on (text only)
    2012: (R["Q4 FY12"], "the Q4 FY12 release (the FY2012 10-K does not use the word)",
           "driven by strong adoption of mobile and cloud services and higher revenue per customer."),
    2013: (K[2013], "the FY2013 10-K",
           "an increasingly borderless world, the prevalence of mobile devices, and the scalability of the cloud – we see significant opportunities "
           "to drive future growth"),
}
CLOUD_RIVAL = quote(K[2013], "There are also large, cloud-based service companies who innovate quickly and serve small businesses and consumers.")
LINE = {2010: "financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Lacerte, Quicken) and online banking services",
        2011: "financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Lacerte, Quicken) and online banking services",
        2012: "financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Lacerte, Quicken) and online banking services",
        2013: "financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Lacerte, Quicken)"}
for fy in TENK:
    for s in (OPEN[fy], COMP, *RIVALS[fy], SEASON[fy], OFFSH, LISTING, DIVQ[fy]):
        quote(K[fy], s)
    assert text(K[fy]).lower().count("cyclical") == 0, fy
assert "cloud" not in text(K[2012]).lower()
for p, _, s in CLOUD.values():
    quote(p, s)
SEG = {fy: ["Financial Management Solutions", "Employee Management Solutions", "Payment Solutions", "Consumer Tax", "Accounting Professionals"]
       + (["Financial Services"] if fy < 2013 else []) + ["Other Businesses"] for fy in TENK}


def segments(fy):
    """Each segment's 'Total segment revenue' row in the segment discussion of the 10-K, this year and the year before."""
    path = K[fy]
    L = lines(path)
    s0 = max(k for k, ln in enumerate(L) if ln.strip() == "Business Segment Results")
    cur, prv, rows = [], [], []
    for n in SEG[fy]:
        k = next(x for x in range(s0, s0 + 160) if L[x].strip() == n and any(y.startswith("(Dollars in millions)") for y in L[x + 1:x + 4]))
        ln = next(y for y in L[k:k + 9] if y.startswith("Total segment revenue | "))
        note(path, ln)
        v = nums(ln)
        cur.append(v[0]), prv.append(v[1]), rows.append(f"{n}: {ln}")
    assert abs(sum(cur) * 1000 - IS[fy][fy]["revenue_k"]) <= 3000 and abs(sum(prv) * 1000 - IS[fy][fy - 1]["revenue_k"]) <= 3000, (fy, sum(cur), sum(prv))
    return sorted([[n, round(cur[k] / 1e3, 4), r1(pct(prv[k], cur[k]))] for k, n in enumerate(SEG[fy])], key=lambda x: -x[1]), rows


V, STATE = [], {}
old = BASE["history_vintages"][-1]
for fy in TENK:
    path = K[fy]
    years = list(range(max(2003, fy - 9), fy + 1))
    eps, es, ep, tot, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}, {}
    prev = V[-1] if V else old
    for y in years:                   # a year from this 10-K's five-year summary (its statement for the shares), else as the vintage before had it
        ys = str(y)
        if y >= fy - 4:
            eps[ys], es[ys], ep[ys], tot[ys] = FIVE[fy][y]["eps"], KID[fy], TENK[fy][2], FIVE[fy][y]["eps_total"]
            rev[ys], rs[ys] = round(FIVE[fy][y]["revenue_k"] / 1e6, 6), KID[fy]
        else:
            eps[ys], es[ys], ep[ys], tot[ys] = (prev[k][ys] for k in ("eps_normalized", "eps_sources", "eps_published", "eps_total"))
            rev[ys], rs[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y >= fy - 2:
            sh[ys], ss[ys] = SHARES[fy][1][y], KID[fy]
        else:
            sh[ys], ss[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
    st = IS[fy][fy]
    i, j = st_lines(path)
    pre, tax = row(path, PRE, 3, i, j), row(path, "Income tax provision", 3, i, j)
    gp = st["revenue_k"] - st["cost_of_revenue_k"]
    groups, seg_rows = segments(fy)
    L = lines(path)
    c0 = max(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cfo = row(path, "Net cash provided by operating activities", 3, c0, c0 + 60)
    capx, soft = row(path, "Purchases of property and equipment", 3, c0, c0 + 60), row(path, "Capitalization of internal use software", 3, c0, c0 + 60)
    tre = row(path, "Purchases of treasury stock", 3, c0, c0 + 70)
    dvp = row(path, "Cash dividends paid to stockholders", 3, c0, c0 + 70) if fy >= 2012 else (None, [0.0])
    fcf = cfo[1][0] + capx[1][0] + soft[1][0]
    yy, first = f"FY{fy % 100:02d}", years[0]
    pk, tk = pre[1][0] * 1000, tax[1][0] * 1000
    v = dict(
        published=TENK[fy][2], published_note=f"FY{fy} 10-K",
        sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values()} - {KID[fy]}, key=lambda s: int(s[2:])),
        fy_label=yy, company="Intuit Inc.", exchange="Nasdaq", fiscal_year="ends on July 31", kind="DURABLE",
        why=(f"'{OPEN[fy]}' '{COMP}' '{RIVALS[fy][0]}' Consumer tax: '{RIVALS[fy][1]}' (FY{fy} 10-K). '{SEASON[fy]}' (the same 10-K): seasonal within the "
             f"year, so every growth rate here is against the same quarter a year before; DURABLE: the 10-K does not call the business cyclical (the word "
             f"does not appear in it)"),
        offshore_quote=OFFSH, business_line=LINE[fy],
        eps_normalized=eps, eps_sources=es, eps_published=ep, eps_total=tot, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh,
        shares_sources=ss, pe_window_start=old["pe_window_start"], eps_first_excluded=old["eps_first_excluded"],
        normalization=(f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (the five-year summary of the FY{fy} "
                       f"10-K for {fy - 4}-{fy}, earlier years from the 10-Ks before it)"
                       + ("; that 10-K restates its five years without the businesses it reports as discontinued operations, the years before them stay as "
                          "their own 10-Ks reported them" if fy >= 2012 else "")
                       + (f"; the ten fiscal years to FY{fy}; " if first > 2003 else
                          "; FY2002 and the years before it are excluded (losses, or distorted by one-off items larger than the year's income), so the "
                          "history and the P/E window start with FY2003; ")
                       + "the company's non-GAAP figures also exclude share-based compensation and the amortization of acquired "
                       "intangibles, which recur, so GAAP stands (the ADBE, CRM and AVGO rule)"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_k"] / st["revenue_k"] * 100),
        prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_k'])} / revenue {M(st['revenue_k'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pk / st["revenue_k"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income from continuing operations before income taxes {M(pk)} / revenue {M(st['revenue_k'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["revenue_k"] * 100), prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["revenue_k"], st["revenue_k"])),
        tax_rate=round(tk / pk, 3), tax_note=f"{yy} income tax provision {M(tk)} / pre-tax {M(pk)} (FY{fy} 10-K)",
        fcf_b=round(fcf / 1e3, 3), fcf_label=yy,
        fcf_note=(f"operating cash flow {M(cfo[1][0] * 1000)} less purchases of property and equipment {M(-capx[1][0] * 1000)} and "
                  f"internal use software {M(-soft[1][0] * 1000)}"),
        dividend_annual=DIVA[fy], dividend_note=(f"none: '{DIVQ[fy]}' (FY{fy} 10-K)" if not DIVA[fy] else
                                                 f"${DIVA[fy] / 4:.2f} a quarter, annualized: '{DIVQ[fy]}' (FY{fy} 10-K)"),
        groups=groups, groups_basis=f"{yy} segment revenue (FY{fy} 10-K)",
        cash_return_text=(f"repurchases ${-tre[1][0] / 1e3:.2f}B in {yy} (purchases of treasury stock); "
                          + (f"cash dividends ${-dvp[1][0] / 1e3:.3f}B" if dvp[0] else f"no dividend paid in {yy}")),
        rows=dict(five_year=FIVE[fy]["rows"], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0], software=soft[0], treasury=tre[0],
                  shares=SHARES[fy][0]),
        listing_quote=LISTING)
    if dvp[0]:
        v["rows"]["dividends"] = dvp[0]
    if fy in CLOUD:
        v.update(cloud_doc=CLOUD[fy][1], cloud_quote=CLOUD[fy][2], cloud_rival_quote=CLOUD_RIVAL if fy == 2013 else "")
    V.append(v)
    STATE[fy] = (pk, tk)

# ── quarters: the statements of operations and balance sheets of the releases ────────────────────────────────────────────────────────
QUARTERS = list(REL)
MONTH_END = {1: "October 31", 2: "January 31", 3: "April 30", 4: "July 31"}
OLD = {p["quarter"]: p for p in BASE["prints"]}
PERIOD_END, D = {}, {}
for q in QUARTERS:
    n, y = int(q[1]), 2000 + int(q[-2:])
    PERIOD_END[q] = {1: f"{y - 1}-10-31", 2: f"{y}-01-31", 3: f"{y}-04-30", 4: f"{y}-07-31"}[n]
    path = R[q]
    L = lines(path)
    cols = 2 if n == 1 else 4
    i = next(k for k, ln in enumerate(L) if ln.strip() == "GAAP CONSOLIDATED STATEMENTS OF OPERATIONS")
    j = next(k for k in range(i, i + 60) if L[k].startswith("See accompanying "))
    assert any("In millions" in x for x in L[i:i + 3]), q
    cy = y - 1 if n == 1 else y
    head = " ".join(L[i:i + 8])
    assert MONTH_END[n].split()[0] in head and re.search(rf"{cy}( \| |.*?,\s*){cy - 1}", head), (q, head)
    st, rows = statement(path, cols, i, j)
    tot = row(path, TOT, cols, i, j)
    eps = row(path, CONT, cols, i, j) if any("discontinued" in x for x in L[i:j]) else tot
    sh = row(path, SHR, cols, i, j)
    b = next(k for k, ln in enumerate(L) if ln.strip() == "CONDENSED CONSOLIDATED BALANCE SHEETS")
    bs = {k: maybe(path, lab, 2, b, b + 50) for k, lab in (("def", "Deferred revenue"), ("cash", "Cash and cash equivalents"), ("inv", "Investments"),
                                                            ("lti", "Long-term investments"), ("debt", "Long-term debt"),
                                                            ("cur", "Current portion of long-term debt"))}
    assert all(bs[k][0] for k in ("def", "cash", "inv", "lti", "debt")), q
    D[q] = dict(st=st, rows=rows, eps=eps, tot=tot, sh=(sh[0], [x * 1000 for x in sh[1]]), i=i, j=j,
                **{k: (s, [z * 1000 for z in v]) for k, (s, v) in bs.items()})
QREV, QROW = {}, {}       # each quarter's revenue as the 10-Ks' selected quarterly data print it: {fiscal year of the 10-K: {quarter: $K}}
for fy in TENK:
    path = K[fy]
    L = lines(path)
    for y in (fy, fy - 1):
        i = next(k for k, ln in enumerate(L) if ln.strip() == f"Fiscal {y} Quarter Ended")
        s, v = row(path, "Total net revenue", 4, i, i + 4)
        assert abs(sum(v) * 1000 - IS[fy][y]["revenue_k"]) <= 2000, (fy, y)
        for n in range(4):
            QREV.setdefault(fy, {})[f"Q{n + 1} FY{y % 100:02d}"], QROW.setdefault(fy, {})[f"Q{n + 1} FY{y % 100:02d}"] = v[n] * 1000, s
YEAR_AGO = {q: f"{q[:2]} FY{int(q[-2:]) - 1:02d}" for q in QUARTERS}
own_rev = lambda q: D[q]["st"][0]["revenue_k"] if q in D else OLD[q]["raw"]["sales_k"]
own_def = lambda q: (D[q]["def"][1][0], D[q]["def"][0]) if q in D else (OLD[q]["raw"]["deferred_k"], OLD[q]["rows"]["deferred"])
SEAM = {  # the quarters whose year-ago column leaves out a business the year-ago release still held
    "Q2 FY10": "Intuit Real Estate Solutions", "Q3 FY10": "Intuit Real Estate Solutions", "Q4 FY10": "Intuit Real Estate Solutions",
    "Q1 FY11": "Intuit Real Estate Solutions", "Q4 FY12": "Intuit Websites", "Q1 FY13": "Intuit Websites", "Q2 FY13": "Intuit Websites",
    "Q3 FY13": "Intuit Websites", "Q4 FY13": "Intuit Financial Services and Intuit Health", "Q1 FY14": "Intuit Financial Services and Intuit Health"}
RECAST = {}
for q in QUARTERS:
    a, own = D[q]["st"][1]["revenue_k"], own_rev(YEAR_AGO[q])
    if abs(a - own) > 1000:
        assert q in SEAM and a < own, (q, a, own)
        RECAST[q] = (own, a)
assert set(RECAST) == set(SEAM), (set(RECAST) ^ set(SEAM))
NEXT_MONTH = {1: "February", 2: "May", 3: "August", 4: "November"}
WORDS = {
    "Q2 FY10": ("Revenue was more than $20 million higher than guidance adjusted for the sale of the Intuit Real Estate Solutions business.",
                "Total TurboTax federal units were up 11 percent through Feb. 13."),
    "Q3 FY10": ("The Consumer Tax group generated revenue of $871 million in the third quarter, growing 12 percent over the previous year.",
                "Financial Management Solutions revenue increased 16 percent over the prior year, led by strong growth in QuickBooks for the desktop, "
                "QuickBooks Online and Intuit Websites."),
    "Q4 FY10": ("Small Business delivered strong revenue growth of 16 percent for the quarter.",),
    "Q1 FY11": ("QuickBooks Online subscriptions grew 46 percent year over year, and the active customer base is now roughly 217,000.",),
    "Q2 FY11": ("On Jan. 7, Intuit estimated that approximately $40 million to $60 million of tax revenue and operating income (GAAP and non-GAAP) would "
                "shift from its second fiscal quarter to its third fiscal quarter due to the Internal Revenue Service not accepting certain e-filed tax "
                "returns until mid-February.",
                "Intuit’s Small Business Group revenue increased 15 percent compared to the year-ago quarter."),
    "Q3 FY11": ("For the season, total TurboTax units were up 11 percent, with TurboTax Online units up 18 percent.",),
    "Q4 FY11": ("The company recorded an after-tax non-cash goodwill and intangible asset impairment charge of $30 million related to its Healthcare "
                "business during the quarter, equating to $0.09 in GAAP earnings per share.",),
    "Q1 FY12": ("QuickBooks Online increased subscribers 40 percent, to over 300,000.",),
    "Q2 FY12": ("Consumer Tax revenue totaled $295 million, up 44 percent.",
                "The IRS was unable to accept certain returns until mid-February last season, which contributed to a year-over-year decline in Consumer "
                "Tax revenue in the second quarter of fiscal 2011."),
    "Q3 FY12": ("Grew Consumer Tax revenue 11 percent for the fiscal year to date, with 7 percent growth in paid units for the season.",),
    "Q4 FY12": ("Intuit Websites contributed $76 million in revenue for Intuit in fiscal 2012 and has been treated as discontinued operations.",
                "This charge reduced GAAP and non-GAAP earnings per share by $0.03."),
    "Q1 FY13": ("Increased Small Business Group revenue 18 percent overall, including Payment Solutions revenue growth of 21 percent.",
                "GAAP EPS for the first quarter of fiscal 2013 includes a gain of $0.11 on the sale of Intuit Websites."),
    "Q2 FY13": ("Recorded second-quarter revenue of $968 million, down 3 percent from last year and in line with the revised outlook provided on Feb. 7.",),
    "Q3 FY13": ("GAAP diluted EPS of $2.77 to $2.81, growth of 7 to 8 percent, which includes a $0.14 charge recorded in the third quarter related to the "
                "impairment of Intuit Health.",),
    "Q4 FY13": ("All reported results and fiscal 2014 guidance exclude Intuit Financial Services and Intuit Health, which have been sold and "
                "reclassified to discontinued operations.",),
    "Q1 FY14": ("Entered into an accelerated share repurchase agreement to buy back $1.4 billion in shares; $2 billion remains on the current "
                "authorization, which Intuit’s board of directors approved in August.",),
}
PRINTS = []
for q in QUARTERS:
    d, ya = D[q], YEAR_AGO[q]
    prev_q = f"Q{(int(q[1]) - 2) % 4 + 1} FY{int(q[-2:]) - (q[1] == '1'):02d}"
    n, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    c, p0 = d["st"][0], d["st"][1]
    gpk = lambda s: s["revenue_k"] - s["cost_of_revenue_k"]
    if n == 4:       # the Q4 release's balance sheet prints the prior fiscal year end beside it
        dp, dps, dpr = d["def"][1][1], sid, d["def"][0]
    else:            # the year-ago quarter end from the year-ago release's own balance sheet
        (dp, dpr), dps = own_def(ya), RID[ya]
        note(R[ya], dpr)
    prow = D[prev_q]["rows"][0] if prev_q in D else OLD[prev_q]["rows"]["statement"][0]
    note(R[prev_q], prow)
    raw = dict(sales_k=c["revenue_k"], sales_prior_k=p0["revenue_k"], gross_profit_k=gpk(c), gross_profit_prior_k=gpk(p0),
               opex_k=sum(c[k] for k in OPEX), opex_prior_k=sum(p0[k] for k in OPEX), op_income_k=c["op_income_k"], op_income_prior_k=p0["op_income_k"],
               deferred_k=d["def"][1][0], deferred_prior_k=dp, sales_prev_q_k=own_rev(prev_q))
    if fy in QREV and fy <= 2012 or q == "Q4 FY13":        # the quarter's own year's 10-K prints it (on the 10-K's basis)
        assert abs(QREV[fy][q] - raw["sales_k"]) <= (0 if fy in (2010, 2011) or n == 4 else 25000), (q, QREV[fy][q])
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, sg = pct(raw["opex_prior_k"], raw["opex_k"]), pct(raw["sales_prior_k"], raw["sales_k"])
    eq, eq0, et, sh = d["eps"][1][0], d["eps"][1][1], d["tot"][1][0], d["sh"][1][0]
    recast = seam = ""
    if q in RECAST:
        recast = f"; the year-ago quarter as this release restates it without {SEAM[q]}, discontinued operations ({M(RECAST[q][0])} first reported)"
        if n != 4:
            seam = f"; the year-ago balance is the {ya} release's own, before the reclassification of {SEAM[q]}"
    cur = d["cur"][1][0]
    PRINTS.append(dict(
        quarter=q, fy=fy, q=n, published=pub, source=sid, release=day,
        release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
        period_end=PERIOD_END[q], raw=raw,
        rows=dict(statement=d["rows"], eps=d["eps"][0], eps_total=d["tot"][0], shares=d["sh"][0], deferred=d["def"][0], cash=d["cash"][0],
                  investments=d["inv"][0], **{k: d[k][0] for k in ("lti", "debt", "cur") if d[k][0]}),
        deferred_prior_row={"source": dps, "row": dpr}, sales_prev_q_row={"source": RID[prev_q], "row": prow},
        extra_sources=sorted({RID[prev_q], dps} - {sid}, key=lambda s: int(s[2:])),
        sales_b=round(raw["sales_k"] / 1e6, 4), sales_pct=r1(sg), seq_pct=r1(pct(raw["sales_prev_q_k"], raw["sales_k"])),
        deferred_b=round(raw["deferred_k"] / 1e6, 4), deferred_pct=r1(pct(dp, raw["deferred_k"])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), eps_q=eq, eps_q_prior=eq0, diluted_shares_m=round(sh / 1000, 3),
        cash_b=round((d["cash"][1][0] + d["inv"][1][0]) / 1e6, 4),
        sales_note=(f"revenue {M(raw['sales_k'])} vs {M(raw['sales_prior_k'])} a year earlier, {M(raw['sales_prev_q_k'])} the quarter before"
                    + (" as first reported" if q in RECAST else "") + f" (a seasonal business){recast}"),
        deferred_note=f"deferred revenue {M(raw['deferred_k'])} ({PERIOD_END[q]}) vs {M(dp)} a year earlier (the balance sheets){seam}",
        eps_note=(f"GAAP diluted EPS from continuing operations {E(eq)} vs {E(eq0)}" + (f" ({E(et)} with discontinued operations)" if et != eq else "")),
        shares_note=f"diluted shares {sh / 1000:,.1f}M" + (" (a loss quarter: the basic count)" if eq < 0 else ""),
        debt_note=(f"long-term debt {M(d['debt'][1][0])}" + (f" and its current portion {M(cur)}" if cur else "")
                   + f", long-term investments {M(d['lti'][1][0])} apart"),
        note=" ".join(f"'{quote(R[q], w)}'" for w in WORDS[q]) + f" ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
for q in ("Q4 FY10", "Q4 FY11", "Q4 FY12", "Q4 FY13"):       # the full years (each extends the history from its release until the 10-K)
    path, d, fy = R[q], D[q], 2000 + int(q[-2:])
    c, c0 = d["st"][2], d["st"][3]
    pre, tax = row(path, PRE, 4, d["i"], d["j"]), row(path, ("Income tax provision", "Income tax provision (benefit)"), 4, d["i"], d["j"])
    pk, tk = pre[1][2] * 1000, tax[1][2] * 1000
    eps, shy, yy = d["eps"][1][2], round(d["sh"][1][2] / 1000, 3), f"FY{fy % 100:02d}"
    vv = next(v for v in V if v["fy_label"] == yy)
    assert c == IS[fy][fy] and eps == FIVE[fy][fy]["eps"] and shy == vv["diluted_shares_m"][str(fy)] and (pk, tk) == STATE[fy], q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = dict(
        fy=fy, fy_label=yy, eps_normalized=eps, eps_total=d["tot"][1][2], revenue_usd_b=round(c["revenue_k"] / 1e6, 6), diluted_shares_m=shy,
        normalization_note=f"{yy} GAAP diluted EPS from continuing operations {E(eps)} from the {q} release" +
                           (f" ({E(d['tot'][1][2])} with discontinued operations)" if d["tot"][1][2] != eps else ""),
        op_margin=r2(c["op_income_k"] / c["revenue_k"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_k'])} / revenue {M(c['revenue_k'])} ({q} release)",
        pretax_margin=r2(pk / c["revenue_k"] * 100),
        pretax_margin_note=f"{yy} income from continuing operations before income taxes {M(pk)} / revenue {M(c['revenue_k'])} ({q} release)",
        gross_margin=r2((c["revenue_k"] - c["cost_of_revenue_k"]) / c["revenue_k"] * 100), sales_growth=r1(pct(c0["revenue_k"], c["revenue_k"])),
        tax_rate=round(tk / pk, 3), tax_note=f"{yy} income tax provision {M(tk)} / pre-tax {M(pk)}", rows=[pre[0], tax[0]])

# ── guides: each release's guidance table, its GAAP columns, and the three 8-Ks between releases that revise it ───────────────────────
LONG = MONTH_END


def cut(path, ln, n=3):
    """The first n cells of a table row, as printed (a word-for-word piece of the row)."""
    return note(path, " | ".join(ln.split(" | ")[:n]))


def table(path):
    L = lines(path)
    i = next(k for k, ln in enumerate(L) if "Range of Estimate | " in ln)
    assert any("In millions" in x for x in L[i - 8:i]), path
    blocks, cur, foot = {}, None, {}
    for k in range(i + 1, min(i + 34, len(L))):
        ln = L[k].strip()
        m = re.match(r"(Three|Twelve) Months (Ending|Ended)( \w+ \d+, \d{4})?$", ln)
        f = re.match(r"\[(\w)\] \| (.*)", ln)
        if m:                                       # the Q2 FY10 table prints the date on its own line
            when = m.group(3) or " " + L[k + 1].strip()
            assert re.match(r" \w+ \d+, \d{4}$", when), (path, ln)
            note(path, ln), note(path, when.strip())
            cur = blocks.setdefault(f"{m.group(1)} Months{when}", dict(head=f"{m.group(1)} Months {m.group(2)}{when}"))
        elif f:
            foot.setdefault(f.group(1), f.group(2))
        elif cur is not None and " | " in ln:
            lab = label(ln)
            assert lab != "Operating margin", (path, "a guided operating margin: encode it (op_margin_guide_pct)")
            kind = "rev" if lab == "Revenue" else "op" if lab.startswith("Operating ") else "eps" if lab.endswith("per share") else None
            if kind:
                cur[kind] = ln
    return blocks, foot


ytd = lambda q: row(R[q], "Total net revenue", 4, D[q]["i"], D[q]["j"])
pf9 = next(k for k, ln in enumerate(lines(PF)) if ln.strip() == "FOR THE NINE MONTHS ENDED APRIL 30, 2012")
pf12 = next(k for k, ln in enumerate(lines(PF)) if ln.strip() == "FOR THE TWELVE MONTHS ENDED JULY 31, 2012")
a9, a12 = row(PF, "Total net revenue", 3, pf9, pf9 + 12), row(PF, "Total net revenue", 3, pf12, pf12 + 12)
h1 = ytd("Q2 FY10")
IMPLIED = {   # guide document: the year-ago quarter as a difference (both totals in one filing)
    "Q4 FY10 release": dict(m=h1[1][2] - h1[1][0], src="IN32", row=h1[0],
                            words=(f"without Intuit Real Estate Solutions, the six months' ${h1[1][2]:,.0f}M less the second quarter's ${h1[1][0]:,.0f}M in the Q2 "
                                   "FY10 release")),
    "8-K of 2013-08-01": dict(m=a12[1][2] - a9[1][2], src="IN50", row=f"{a12[0]} // {a9[0]}",
                              words=(f"pro forma without Intuit Financial Services, fiscal 2012's ${a12[1][2]:,.0f}M less its first nine months' ${a9[1][2]:,.0f}M in "
                                     "the same 8-K's exhibit 99.02; Intuit Health, which the range also leaves out, is still in it")),
}
assert IMPLIED["Q4 FY10 release"]["m"] * 1000 == QREV[2010]["Q1 FY10"], "the later 10-K's own figure"
STATED = {    # guide document: the release's own growth rates, where no filing to date reports the year-ago quarter without the business sold
    "Q2 FY10 release": ("Revenue of $1.51 billion to $1.59 billion, growth of 7 to 12 percent.", [7.0, 12.0], "Intuit Real Estate Solutions"),
    "Q4 FY12 release": ("Revenue of $630 million to $640 million, growth of 10 to 11 percent.", [10.0, 11.0], "Intuit Websites"),
    "Q4 FY13 release": ("Revenue of $595 million to $605 million, growth of 6 to 8 percent.", [6.0, 8.0], "Intuit Financial Services and Intuit Health"),
}
GROWTH = {    # the growth rates printed for the same ranges, against the ones computed here (a check, display only)
    "Q4 FY10 release": ("Revenue of $515 million to $525 million, or growth of 9 to 11 percent compared to the year-ago quarter.", 9, 11),
    "Q1 FY11 release": ("Revenue of $920 million to $940 million, growth of 10 to 12 percent.", 10, 12),
    "Q2 FY11 release": ("Revenue of $1.76 billion to $1.83 billion, growth of 10 to 14 percent.", 10, 14),
    "Q3 FY12 release": ("Revenue of $647 million to $662 million, growth of 9 to 12 percent.", 9, 12),
    "Q2 FY13 release": ("Revenue of $2.215 billion to $2.275 billion, growth of 15 to 18 percent.", 15, 18)}
TEN_K_PRIOR = {"Q3 FY10 release": 2009, "Q1 FY13 release": 2012, "8-K of 2013-02-07": 2012, "Q2 FY13 release": 2012, "8-K of 2013-04-24": 2012,
               "Q1 FY14 release": 2013}      # the year-ago quarter from a 10-K's selected quarterly data (the latest filing that reports it)
s9 = next(k for k, ln in enumerate(lines(K9)) if ln.strip() == "Fiscal 2009 Quarter Ended")
q9 = row(K9, "Total net revenue", 4, s9, s9 + 4)
QREV[2009], QROW[2009] = {f"Q{n + 1} FY09": q9[1][n] for n in range(4)}, {f"Q{n + 1} FY09": q9[0] for n in range(4)}
GAIN = {      # documents whose fiscal-year GAAP range includes a gain from discontinued operations, by the table's own footnote
    "Q2 FY10 release": "a net gain from discontinued operations of about $35 million (Intuit Real Estate Solutions, sold in January 2010)",
    "Q3 FY10 release": "a net gain from discontinued operations of about $35 million (Intuit Real Estate Solutions, sold in January 2010)",
    "8-K of 2013-04-24": "a gain on discontinued operations", "8-K of 2013-08-01": "net income from discontinued operations",
    "Q4 FY13 release": "the estimated net gain on the disposal of Intuit Financial Services",
    "Q1 FY14 release": "the net gain on discontinued operations of $46 million"}
GUIDES = []
DOCS = [(REL[q][2], f"{q} release", R[q], REL[q][0], int(q[1]) % 4 + 1, 2000 + int(q[-2:]) + (q[1] == "4")) for q in QUARTERS] + \
       [(UPD[d][2], f"8-K of {d}", U[d], UPD[d][0], n, 2013) for d, n in (("2013-02-07", 2), ("2013-04-24", 3), ("2013-08-01", 4))]
for pub, dname, path, sid, nn, fy in sorted(DOCS):
    blocks, foot = table(path)
    nq = f"Q{nn} FY{fy % 100:02d}"
    qb = blocks[f"Three Months {LONG[nn]}, {fy - 1 if nn == 1 else fy}"]
    yb = blocks[f"Twelve Months July 31, {fy}"]
    lv = nums(qb["rev"])[:2]
    ya = f"Q{nn} FY{fy % 100 - 1:02d}"
    g = dict(fy=fy, published=pub, source=sid, doc=dname, quarter=nq, level_stated=True, level_m=lv, prior_label=ya)
    if dname in STATED:
        s, rate, biz = STATED[dname]
        old_m, old_src = own_rev(ya) / 1000, RID[ya]
        g.update(prior_sales_m=round(old_m, 3), prior_source=old_src, prior_row=(D[ya]["rows"][0] if ya in D else OLD[ya]["rows"]["statement"][0]),
                 yoy_pct=rate, yoy_stated=quote(path, s),
                 prior_basis=f"no filing to date reports {ya} without {biz}, which the range leaves out (${old_m:,.1f}M with it), so the document's own growth rates are used")
        lo, hi = ((x / old_m - 1) * 100 for x in lv)
        assert lo < rate[0] and hi < rate[1], dname           # the business sold is in the year-ago figure
        nxt = min(p2 for p2, *_ in DOCS if p2 > pub)           # the next guide; a 10-K public before it may print the quarter restated
        for t, (kid, _, kpub, _) in TENK.items():
            if pub < kpub < nxt and ya in QREV[t]:
                note(K[t], QROW[t][ya])
                g["prior_updates"] = [dict(published=kpub, source=kid, prior_sales_m=round(QREV[t][ya] / 1000, 3), prior_row=QROW[t][ya],
                                           prior_basis=f"without {biz}, from the FY{t} 10-K's quarterly data")]
                x = [pct(QREV[t][ya] / 1000, y) for y in lv]
                assert abs(x[0] - rate[0]) < 0.6 and abs(x[1] - rate[1]) < 0.6, (dname, x)
    else:
        if dname in IMPLIED:
            m = IMPLIED[dname]
            prior, psrc, prow = m["m"] * 1000, m["src"], m["row"]
            g["prior_basis"] = m["words"]
        elif dname in TEN_K_PRIOR:
            t = TEN_K_PRIOR[dname]
            prior, psrc, prow = QREV[t][ya], KID[t], QROW[t][ya]
            note(K9 if t == 2009 else K[t], prow)
            assert SRC.get(psrc, BASE["sources"].get(psrc))["published"] <= pub
            if dname == "Q3 FY10 release":
                g["prior_basis"] = ("the latest filing that reports the quarter, the FY2009 10-K, still with Intuit Real Estate Solutions, which the range leaves "
                                    "out: the growth is understated, and no filing to date prints the quarter without it")
        else:
            assert ya in D or ya in OLD
            prior, psrc, prow = own_rev(ya), RID[ya], (D[ya]["rows"][0] if ya in D else OLD[ya]["rows"]["statement"][0])
        pm = round(prior / 1000, 3)
        g.update(prior_sales_m=pm, prior_source=psrc, prior_row=prow, yoy_pct=[r1((x / pm - 1) * 100) for x in lv])
    dk = "eps" if "eps" in qb else "op"
    g.update(quote=f"{qb['head']}: {cut(path, qb['rev'])}", display=f"{qb['head']}: {cut(path, qb[dk])}",
             rev_guide_m=nums(yb["rev"])[:2], rev_quote=f"{yb['head']}: {cut(path, yb['rev'])}",
             op_income_guide_m=nums(yb["op"])[:2], op_income_quote=f"{yb['head']}: {cut(path, yb['op'])}")
    if "eps" in yb:
        er = yb["eps"]
        ng = [c for c in er.split(" | ") if re.fullmatch(r"\(?\d+\.\d\d\)?", c.strip())][-2:]
        ft = quote(path, foot[re.search(r"\[(\w)\]", er).group(1)])
        assert ("discontinued" in ft or "disposal" in ft) == (dname in GAIN), (dname, ft)
        g.update(eps_guide=nums(er)[:2], eps_quote=f"{yb['head']}: {cut(path, er)}", eps_guide_note="GAAP diluted EPS, as published",
                 eps_non_gaap=f"non-GAAP {ng[0]} to {ng[1]}", eps_adjustments=ft)
        if dname in GAIN:
            g["note"] = (f"by the table's own footnote the GAAP range includes {GAIN[dname]}, and no filing to date prints it without that, so it is used as "
                         "published; the history is EPS from continuing operations")
    else:
        assert dname == "8-K of 2013-02-07"                  # revenue and operating income only: the last stated EPS range stands
    if dname in GROWTH:
        s, lo, hi = GROWTH[dname]
        assert abs(g["yoy_pct"][0] - lo) <= 0.6 and abs(g["yoy_pct"][1] - hi) <= 0.6, (dname, g["yoy_pct"])
        g["growth_quote"] = quote(path, s)
    GUIDES.append(g)

# ── dividends: the quarterly rate each release announces, from its own publication ──────────────────────────────────────────────────
DIVS = {
    "Q4 FY11": (0.15, "Intuit’s board of directors approved a quarterly cash dividend. The cash dividend will be paid on Oct. 18 to shareholders of record as of "
                      "the close of business on Oct. 10. The dividend will be $0.15 a share."),
    "Q1 FY12": (0.15, "In November the company’s board of directors approved a quarterly cash dividend of $0.15 per share"),
    "Q2 FY12": (0.15, "In February the board of directors approved a new quarterly cash dividend of $0.15 per share"),
    "Q3 FY12": (0.15, "In May the board of directors approved a new quarterly cash dividend of $0.15 per share"),
    "Q4 FY12": (0.17, "In August, Intuit's board of directors approved a new quarterly cash dividend of $0.17 per share"),
    "Q1 FY13": (0.17, "cash dividend of $0.17 per share to be paid on January 18, 2013"),
    "Q2 FY13": (0.17, "Intuit's board of directors approved a new quarterly cash dividend of $0.17 to be paid on April 18"),
    "Q3 FY13": (0.17, "Intuit's board of directors approved a new quarterly cash dividend of $0.17 to be paid on July 18"),
    "Q4 FY13": (0.19, "In August, Intuit's board of directors approved a new quarterly cash dividend of $0.19 per share"),
    "Q1 FY14": (0.19, "In October, Intuit’s board of directors approved a new quarterly cash dividend of $0.19 per share"),
}
DIVIDENDS = [dict(published=REL[q][2], source=REL[q][0], quarterly=x, note=f"${x:.2f} a quarter, annualized: '{quote(R[q], s)}' ({q} release)")
             for q, (x, s) in DIVS.items()]
for q in QUARTERS[:6]:
    assert not re.search(r"cash dividend", text(R[q])), q

# ── prices printed in the 10-Ks (price_check_intu.py) ───────────────────────────────────────────────────────────────────────────────
PRICES = {}
for fy, fyears in ((2011, (2010, 2011)), (2013, (2012, 2013))):
    v = []
    for ln in lines(K[fy]):
        if re.match(r"(First|Second|Third|Fourth) quarter \| ", ln) and len(nums(ln)) == 2 and len(v) < 8:
            note(K[fy], ln), v.append(nums(ln))
    assert len(v) == 8, (fy, v)
    PRICES[KID[fy]] = dict(basis="from 2006-07-07", quarters={f"Q{k % 4 + 1} FY{fyears[k // 4]}": v[k] for k in range(8)})
CLOSES = [(2010, "2010-08-31", 42.74), (2010, "2010-01-29", 29.61), (2011, "2011-08-31", 49.33), (2011, "2011-01-31", 46.93),
          (2012, "2012-08-31", 58.54), (2012, "2012-01-31", 56.44), (2013, "2013-08-30", 63.53), (2013, "2013-01-31", 62.38)]
CL = []
for fy, d, c in CLOSES:
    x = dt.date.fromisoformat(d)
    s = (f"The closing price of Intuit’s common stock on {x:%B} {x.day}, {x.year} was ${c:.2f}." if x.month == 8 else
         f"based on the closing price of ${c:.2f} reported by the NASDAQ Global Select Market on that date")
    if x.month == 1:
        quote(K[fy], f"held by non-affiliates of Intuit as of {x:%B} {x.day}, {x.year}")
    CL.append(dict(source=KID[fy], date=d, close=c, quote=quote(K[fy], s)))

# ── the sheet ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
facts = copy.deepcopy(BASE)
facts["_doc"] += DOC_ADD
facts["price_basis"] += PRICE_ADD
facts["sources"].update(sorted(SRC.items(), key=lambda kv: int(kv[0][2:])))
facts["history_vintages"] += V
facts["prints"] += PRINTS
facts["guides"] += GUIDES
facts["dividends"] = DIVIDENDS
facts["one_off_tests"].update(ONE_OFF)
facts["printed_prices"]["quarters"].update(PRICES)
facts["printed_prices"]["closes"] += CL
for k in ("history_vintages", "prints", "guides"):           # every earlier fact unchanged, everything new later than it
    n = len(BASE0[k])
    assert facts[k][:n] == BASE0[k] and [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
    assert all("2010-01-01" <= x["published"] <= CUT for x in facts[k][n:]), k
for k in ("sources", "one_off_tests"):
    assert all(facts[k][x] == v for x, v in BASE0[k].items()), k
for k in ("ticker", "company", "cik", "fiscal_calendar", "events", "company_names", "distributions", "splits", "rule_t"):
    assert facts[k] == BASE0[k], k
assert list(facts) == list(BASE0)
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_intu_2010.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends; checklist {sum(map(len, CHECKLIST.values()))} strings")
