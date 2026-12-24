#!/usr/bin/env python3
"""
Extend retro/facts/INTU.json with 2014-2017 (the facts public from 2014-01-01 to 2017-12-31) from Intuit Inc.'s own filings (CIK 896878).

The 2008-2013 sheet (gen_intu.py, then gen_intu_2010.py) is the base: every earlier source, vintage, print, guide, dividend, split, one-off
test, printed price and the rule-T block are asserted unchanged, and this script only appends. As in those scripts, every raw figure is read
from its labelled row of its own filing (the row string is kept in the fact and written to the verbatim checklist), every rate, margin and gap
is computed here, never typed, every identity a statement carries is asserted, and every quoted sentence is asserted word for word in its own
filing. Only filings accepted by 2017-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 896878 DIR
    python3 retro/tools/edgar.py fetch 896878 DIR --from 2006-06-01 --to 2018-01-01 --forms 8-K 8-K/A 10-K 10-Q
    python3 retro/tools/edgar.py fetch 896878 DIR --from 1997-01-01 --to 2006-06-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/intu/gen_intu.py DIR               # the 2008-2009 sheet
    python3 -I retro/generators/intu/gen_intu_2010.py DIR          # appends 2010-2013: the base
    python3 -I retro/generators/intu/gen_intu_2014.py DIR          # appends to retro/facts/INTU.json; DIR/checklist_intu_2014.json
    python3 -I retro/generators/intu/gen_intu_2014.py DIR --check  # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_intu_2014.json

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
CUT = "2017-12-31"
DOC_ADD = " Extended to 2017-12-31 by retro/generators/intu/gen_intu_2014.py, which appends and changes no earlier fact."
PRICE_ADD = "; and for every close to 2017-12-31 (no split)"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or len(BASE["sources"]) > 50:      # the sheet already holds this range: the base is its 2008-2013 part
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 50}
    for k in ("history_vintages", "prints", "guides", "dividends"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2014-01-01"]
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2013}
    pp = BASE["printed_prices"]
    pp["quarters"] = {k: v for k, v in pp["quarters"].items() if int(k[2:]) <= 50}
    pp["closes"] = [c for c in pp["closes"] if int(c["source"][2:]) <= 50]
    BASE["_doc"] = BASE["_doc"].split(DOC_ADD)[0]
    BASE["price_basis"] = BASE["price_basis"].split(PRICE_ADD)[0]
BASE0 = copy.deepcopy(BASE)
assert len(BASE["sources"]) == 50 and [len(BASE[k]) for k in ("history_vintages", "prints", "guides", "dividends")] == [7, 26, 29, 10]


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
    2014: ("IN51", "0000896878-14-000163", "2014-09-12", "accepted 2014-09-12 15:19 ET (during the session)"),
    2015: ("IN52", "0000896878-15-000116", "2015-09-02", "accepted 2015-09-01 16:06 ET (after the close); public before the open of 2015-09-02"),
    2016: ("IN53", "0000896878-16-000286", "2016-09-02", "accepted 2016-09-01 16:23 ET (after the close); public before the open of 2016-09-02"),
    2017: ("IN54", "0000896878-17-000130", "2017-09-05",
           "accepted 2017-09-01 16:13 ET (after the close); public before the open of 2017-09-05, the next trading day (Labor Day between)"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance in ET)
    "Q2 FY14": ("IN55", "0000896878-14-000037", "2014-02-21", "February 20", "2014-02-20 16:11"),
    "Q3 FY14": ("IN56", "0000896878-14-000049", "2014-05-21", "May 20", "2014-05-20 16:02"),
    "Q4 FY14": ("IN57", "0000896878-14-000117", "2014-08-22", "August 21", "2014-08-21 16:02"),
    "Q1 FY15": ("IN58", "0000896878-14-000184", "2014-11-21", "November 20", "2014-11-20 16:02"),
    "Q2 FY15": ("IN59", "0000896878-15-000032", "2015-02-20", "February 19", "2015-02-19 16:03"),
    "Q3 FY15": ("IN60", "0000896878-15-000048", "2015-05-22", "May 21", "2015-05-21 16:12"),
    "Q4 FY15": ("IN61", "0000896878-15-000111", "2015-08-21", "August 20", "2015-08-20 16:02"),
    "Q1 FY16": ("IN62", "0000896878-15-000138", "2015-11-20", "November 19", "2015-11-19 16:03"),
    "Q2 FY16": ("IN63", "0000896878-16-000195", "2016-02-26", "February 25", "2016-02-25 16:04"),
    "Q3 FY16": ("IN64", "0000896878-16-000223", "2016-05-25", "May 24", "2016-05-24 16:02"),
    "Q4 FY16": ("IN65", "0000896878-16-000275", "2016-08-24", "August 23", "2016-08-23 16:02"),
    "Q1 FY17": ("IN66", "0000896878-16-000314", "2016-11-18", "November 17", "2016-11-17 16:03"),
    "Q2 FY17": ("IN67", "0000896878-17-000028", "2017-02-24", "February 23", "2017-02-23 16:06"),
    "Q3 FY17": ("IN68", "0000896878-17-000047", "2017-05-24", "May 23", "2017-05-23 16:03"),
    "Q4 FY17": ("IN69", "0000896878-17-000117", "2017-08-23", "August 22", "2017-08-22 16:03"),
    "Q1 FY18": ("IN70", "0000896878-17-000168", "2017-11-21", "November 20", "2017-11-20 16:02"),
}
UPD = {  # an 8-K between two earnings releases that changes a guided number: (id, accession, published, acceptance in ET, title)
    "2014-02-11": ("IN71", "0000896878-14-000030", "2014-02-12", "2014-02-11 16:35",
                   "Intuit 8-K (Items 2.02, 5.02, 9.01), 2014-02-11: Intuit Updates Second-quarter Outlook to Reflect Later Tax Season Opening"),
    "2017-02-08": ("IN72", "0000896878-17-000024", "2017-02-08", "2017-02-08 14:55",
                   "Intuit 8-K (Items 2.02, 9.01), 2017-02-08: Intuit Adjusts Second Quarter Outlook Reflecting Slow Start for Overall Tax Market"),
}
BASE_REL = {"Q1 FY13": ("IN43", "0000896878-12-000159"), "Q2 FY13": ("IN44", "0000896878-13-000043"), "Q3 FY13": ("IN45", "0000896878-13-000065"),
            "Q4 FY13": ("IN46", "0000896878-13-000112"), "Q1 FY14": ("IN47", "0000896878-13-000161")}
SRC = {}
SUPPORT = {fy: f"the fiscal {fy} history vintage (five-year summary {fy - 4}-{fy}, statements {fy - 2}-{fy}), segments"
           + (", the quarters of fiscal 2015 without the businesses held for sale" if fy == 2015 else "") for fy in TENK}
for fy, (sid, acc, pub, filed) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Intuit Inc. 10-K for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=SUPPORT[fy])
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=f"Intuit {q} earnings release (8-K exhibit 99.01)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the {q} statement of operations, balance sheet and the guidance table")
for d, (sid, acc, pub, acc_t, title) in UPD.items():
    SRC[sid] = dict(published=pub, filed=(f"accepted {acc_t} ET (after the close); public before the open of {pub}" if acc_t[11:] >= "16:00" else
                                          f"accepted {acc_t} ET (during the session)"), title=title,
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports="the revised ranges of its guidance table")
    assert pub == acc_t[:10] or acc_t[11:] >= "16:00"
assert all(s["published"] <= CUT for s in SRC.values()) and not set(SRC) & set(BASE["sources"])
K = {fy: doc(v[1], "tenk", "10-K__*.rows.txt") for fy, v in TENK.items()}
K13 = doc("0000896878-13-000149", "tenk", "10-K__*.rows.txt")          # the FY2013 10-K (IN31), in the base
KID = {**{fy: v[0] for fy, v in TENK.items()}, 2003: "IN7", 2004: "IN8", 2005: "IN9", 2006: "IN10", 2007: "IN11", 2008: "IN12", 2009: "IN13",
       2010: "IN28", 2011: "IN29", 2012: "IN30", 2013: "IN31"}
R = {q: doc(v[1], "eightk", "EX-99.01*.rows.txt") for q, v in {**REL, **BASE_REL}.items()}
U = {d: doc(v[1], "eightk", "EX-99.01*.rows.txt") for d, v in UPD.items()}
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
                                                           ("Goodwill and intangible asset impairment charge", "Goodwill and intangible asset impairment charges",
                                                            "Goodwill impairment charge"))]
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
        if ln.strip().endswith("CONSOLIDATED STATEMENTS OF OPERATIONS") and any(x.strip().startswith("Net revenue") for x in L[i:i + 6]):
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
    assert re.sub(r" \(1\)", "", L[f + 1]).endswith(" | ".join(str(fy - k) for k in range(5))), fy
    rv, ec, et = row(path, "Total net revenue", 5, f, f + 25), row(path, CONT, 5, f, f + 25), row(path, TOT, 5, f, f + 25)
    FIVE[fy] = {fy - k: dict(eps=ec[1][k], eps_total=et[1][k], revenue_k=rv[1][k] * 1000) for k in range(5)}
    FIVE[fy]["rows"] = [rv[0], ec[0], et[0]]
    for y in (fy, fy - 1, fy - 2):
        assert IS[fy][y]["revenue_k"] == FIVE[fy][y]["revenue_k"], (fy, y)
    s3 = row(path, CONT, 3, i, j)
    assert s3[1] == ec[1][:3], (fy, "EPS in the statement against the five-year summary")
old = BASE["history_vintages"][-1]
FIVE[2013] = {y: dict(eps=old["eps_normalized"][str(y)], eps_total=old["eps_total"][str(y)], revenue_k=round(old["revenue_usd_b"][str(y)] * 1e6))
              for y in range(2009, 2014)}
for a, b in ((2013, 2014), (2014, 2015), (2015, 2016), (2016, 2017)):      # total EPS never changes between two 10-Ks: only businesses are reclassified
    for y in range(b - 4, a + 1):
        assert FIVE[a][y]["eps_total"] == FIVE[b][y]["eps_total"], (a, b, y)
    same = all(FIVE[a][y]["eps"] == FIVE[b][y]["eps"] and FIVE[a][y]["revenue_k"] == FIVE[b][y]["revenue_k"] for y in range(b - 4, a + 1))
    assert same == (b != 2015), (a, b)                        # recast in the FY2015 10-K only

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each new year's own statement ─────────────────────────────────────────
ONE_OFF = {}
LISTED = [("goodwill and intangible asset impairment", ("Goodwill and intangible asset impairment charges",)),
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
HELP = ("Intuit Inc. creates business and financial management solutions that help simplify the business of life for small businesses, consumers, and "
        "accounting professionals.")
OPEN = {2014: HELP, 2015: HELP, 2016: HELP,
        2017: "Intuit helps consumers, small businesses, and the self-employed prosper by delivering financial management and compliance products and services."}
COMP = "We face intense competition in all of our businesses, both domestically and internationally."
SAGE = ("Our small business products and services face competitive challenges from companies such as The Sage Group plc, which offers software and "
        "associated services that directly target small business customers.")
SAGE_D = SAGE.replace("Our small business products", "Our small business desktop products")
BLOCK = "In the U.S. private sector we face intense competition from H&R Block, which provides tax preparation services in its stores and a competing software offering"
RIVALS = {2014: (SAGE, "In the private sector we face intense competition from H&R Block, which provides assisted tax preparation services in its stores and a "
                       "competing software offering called H&R Block At Home"),
          2015: (SAGE, BLOCK + " called H&R Block At Home"), 2016: (SAGE_D, BLOCK), 2017: (SAGE_D, BLOCK)}
SEASON = {2014: "Our businesses are highly seasonal and our quarterly results could fluctuate significantly.",
          2015: "Our businesses are highly seasonal and our quarterly results could fluctuate significantly.",
          2016: "Our Consumer Tax business is highly seasonal and our quarterly results could fluctuate significantly.",
          2017: "Our tax business is highly seasonal and our quarterly results could fluctuate significantly."}
OFFSH = "We outsource to several firms domestically and internationally."
LISTING = "Intuit’s common stock is quoted on the NASDAQ Global Select Market under the symbol “INTU.”"
DIVA = {2014: 1.00, 2015: 1.20, 2016: 1.36, 2017: 1.56}
DIVQ = {fy: f"In August {fy} our Board of Directors declared a quarterly cash dividend of ${v / 4:.2f} per share of outstanding common stock" for fy, v in DIVA.items()}
GROW = ("an increasingly borderless world, the prevalence of mobile devices, and the scalability of the cloud – we see significant opportunities "
        "to drive future growth")
CLOUD = {   # the company's own cloud words (text only)
    2014: (K[2014], "the FY2014 10-K", GROW), 2015: (K[2015], "the FY2015 10-K", GROW),
    2016: (K[2016], "the FY2016 10-K", "We’ve adapted our product line, moving from the desktop to the cloud and mobile devices."),
    2017: (K[2017], "the FY2017 10-K", "ProConnect Tax Online is our cloud-based solution which is designed for year-round practices"),
}
CLOUD_RIVAL = "There are also large, cloud-based service companies who innovate quickly and serve small businesses and consumers."
RETAIL = ("We sell these products and services directly and through distributors to office supply superstores, warehouse clubs, consumer electronics "
          "retailers, general mass merchandisers, online retailers, and catalogs.")
NO_WORDS = {"STREAMING": r"streaming|cord-cutting|pay-tv|cable network", "ENERGY_TRANSITION": r"climate change|greenhouse|fossil|decarboni|carbon|paris agreement|coal\b|refining"}
LINE = {2014: "financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Lacerte, Quicken)",
        **{y: "financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Lacerte, ProSeries)" for y in (2015, 2016, 2017)}}
for fy in TENK:
    for s in (OPEN[fy], COMP, *RIVALS[fy], SEASON[fy], OFFSH, LISTING, DIVQ[fy], CLOUD_RIVAL, RETAIL):
        quote(K[fy], s)
    assert text(K[fy]).lower().count("cyclical") == 0, fy
for fy in TENK:                        # the themes live in the range: no 10-K of it holds one of these words
    for th, rx in NO_WORDS.items():
        assert not re.search(rx, text(K[fy]).lower()), (fy, th)
for p, _, s in CLOUD.values():
    quote(p, s)
SEG = {2014: ["Small Business", "Consumer", "Professional Tax"], 2015: ["Small Business", "Consumer Tax", "Professional Tax"],
       2016: ["Small Business", "Consumer Tax", "ProConnect"], 2017: ["Small Business", "Consumer Tax", "ProConnect"]}


def segments(fy):
    """Each segment's 'Total segment revenue' row in the segment discussion of the 10-K, this year and the year before."""
    path = K[fy]
    L = lines(path)
    s0 = max(k for k, ln in enumerate(L) if ln.strip() == "Segment Results")
    cur, prv, rows = [], [], []
    for n in SEG[fy]:
        k = next(x for x in range(s0, s0 + 160) if L[x].strip() == n and any(y.startswith("(Dollars in millions)") for y in L[x + 1:x + 5]))
        ln = next(y for y in L[k:k + 9] if y.startswith("Total segment revenue | "))
        note(path, ln)
        v = nums(ln)
        cur.append(v[0]), prv.append(v[1]), rows.append(f"{n}: {ln}")
    assert abs(sum(cur) * 1000 - IS[fy][fy]["revenue_k"]) <= 3000 and abs(sum(prv) * 1000 - IS[fy][fy - 1]["revenue_k"]) <= 3000, (fy, sum(cur), sum(prv))
    return sorted([[n, round(cur[k] / 1e3, 4), r1(pct(prv[k], cur[k]))] for k, n in enumerate(SEG[fy])], key=lambda x: -x[1]), rows


V, STATE = [], {}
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
    c0 = max(k for k, ln in enumerate(L) if ln.strip().endswith("CONSOLIDATED STATEMENTS OF CASH FLOWS")
             and any(x.startswith("Net cash provided by operating activities | ") for x in L[k:k + 40]))
    cfo = row(path, "Net cash provided by operating activities", 3, c0, c0 + 60)
    capx, soft = row(path, "Purchases of property and equipment", 3, c0, c0 + 60), row(path, "Capitalization of internal use software", 3, c0, c0 + 60)
    tre = row(path, ("Purchases of treasury stock", "Cash paid for purchases of treasury stock"), 3, c0, c0 + 70)
    dvp = row(path, ("Cash dividends paid to stockholders", "Dividends and dividend rights paid"), 3, c0, c0 + 70)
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
                       + "; the 10-Ks restate their five years without the businesses they report as discontinued operations, the years before them stay as "
                       "the last 10-K that reported them had them"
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
        v.update(cloud_doc=CLOUD[fy][1], cloud_quote=CLOUD[fy][2], cloud_rival_quote=CLOUD_RIVAL)
    v["theme_words"] = dict(ECOMMERCE=quote(path, RETAIL))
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
                                                            ("cur", ("Short-term debt", "Current portion of long-term debt")))}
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
IFS, DQQ = "Intuit Financial Services and Intuit Health", "Demandforce, QuickBase and Quicken"
SEAM = {  # the quarters whose year-ago column leaves out a business the year-ago release still held
    "Q2 FY14": IFS, "Q3 FY14": IFS, "Q4 FY15": DQQ, "Q1 FY16": DQQ, "Q2 FY16": DQQ, "Q3 FY16": DQQ}
RECAST = {}
for q in QUARTERS:
    a, own = D[q]["st"][1]["revenue_k"], own_rev(YEAR_AGO[q])
    if abs(a - own) > 1000:
        assert q in SEAM and a < own, (q, a, own)
        RECAST[q] = (own, a)
assert set(RECAST) == set(SEAM), (set(RECAST) ^ set(SEAM))
NEXT_MONTH = {1: "February", 2: "May", 3: "August", 4: "November"}
WORDS = {
    "Q2 FY14": ("Total second-quarter revenue declined 12 percent to $782 million, reflecting processing delays and changes in Intuit's tax offerings that will "
                "shift revenue into the third quarter.",),
    "Q3 FY14": ("TurboTax Online units grew 14 percent in the season and total TurboTax units climbed 10 percent.",),
    "Q4 FY14": ("As a result, desktop software license revenue will be recognized as services are delivered, rather than up front.",
                "GAAP and non-GAAP fourth-quarter and full-year results include a restructuring charge of $42 million."),
    "Q1 FY15": ("Small business online ecosystem revenue grew 30 percent, with customer acquisition continuing to drive growth.",),
    "Q2 FY15": ("Consumer Tax revenue grew 54 percent, benefitting from an earlier start to this year’s tax season compared with last year.",),
    "Q3 FY15": ("Due to a bill payment strategy shift in the Consumer Ecosystem Group, the company recorded a $263 million goodwill impairment charge. This "
                "charge impacted third-quarter GAAP operating income by $263 million and GAAP earnings per share by $0.93.",),
    "Q4 FY15": ("Intuit today announced its intent to divest Demandforce, QuickBase and Quicken to focus on and invest in businesses that strengthen the ecosystem",
                "revenue in fiscal 2016 will be reduced by approximately $250 million and non-GAAP earnings per share will be reduced by approximately $0.10, as "
                "the company reports these held-for-sale assets as discontinued operations."),
    "Q1 FY16": ("The segment results below reflect the treatment of assets held for sale as discontinued operations.",),
    "Q2 FY16": ("Reported 23 percent revenue growth, which includes the impact of ratable revenue recognition for certain desktop software offerings and an "
                "extra weekend day in January versus last year for tax filers.",),
    "Q3 FY16": ("The segment results below exclude results for QuickBase, Quicken and Demandforce, which were recently sold, and reported as discontinued "
                "operations.",),
    "Q4 FY16": ("Increased total QuickBooks Online subscribers 41 percent, to finish the year with 1,513,000 paid subscribers.",),
    "Q1 FY17": ("Small business online ecosystem revenue grew 26 percent, driven by online customer acquisition.",),
    "Q2 FY17": ("On Feb. 8, the company announced that revenue and operating income, and diluted earnings per share from its second fiscal quarter were lower than "
                "expected due to the tax season forming more slowly than usual.",),
    "Q3 FY17": ("Q3 FY16 GAAP earnings per share included $0.68 per share for the sale of discontinued operations.",),
    "Q4 FY17": ("Grew Small Business online ecosystem revenue by 33 percent for the quarter.",),
    "Q1 FY18": ("Increased online ecosystem revenue by 35 percent.",),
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
    if fy in QREV:        # the quarter's own year's 10-K prints it (the FY2015 one without the businesses held for sale)
        assert abs(QREV[fy][q] - raw["sales_k"]) <= (62000 if fy == 2015 and n != 4 else 0), (q, QREV[fy][q])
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
        debt_note=(f"long-term debt {M(d['debt'][1][0])}" + (f" and short-term debt {M(cur)}" if cur else "")
                   + f", long-term investments {M(d['lti'][1][0])} apart"),
        note=" ".join(f"'{quote(R[q], w)}'" for w in WORDS[q]) + f" ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
for q in ("Q4 FY14", "Q4 FY15", "Q4 FY16", "Q4 FY17"):       # the full years (each extends the history from its release until the 10-K)
    path, d, fy = R[q], D[q], 2000 + int(q[-2:])
    c, c0 = d["st"][2], d["st"][3]
    pre, tax = row(path, PRE, 4, d["i"], d["j"]), row(path, ("Income tax provision", "Income tax provision (benefit)"), 4, d["i"], d["j"])
    pk, tk = pre[1][2] * 1000, tax[1][2] * 1000
    eps, shy, yy = d["eps"][1][2], round(d["sh"][1][2] / 1000, 3), f"FY{fy % 100:02d}"
    vv = next(v for v in V if v["fy_label"] == yy)
    same = c == IS[fy][fy] and eps == FIVE[fy][fy]["eps"] and (pk, tk) == STATE[fy]
    assert same == (fy != 2014) and shy == vv["diluted_shares_m"][str(fy)] and c["revenue_k"] == IS[fy][fy]["revenue_k"], q
    if fy == 2014:      # the FY2014 10-K books $16M less general and administrative expense than the release: each dated fact keeps its own filing's figure
        assert {k for k in c if c[k] != IS[fy][fy][k]} == {"ga_k", "op_income_k"} and (eps, FIVE[fy][fy]["eps"]) == (2.93, 2.96)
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


STATED = {    # guide document: the release's own growth rates, where no filing to date reports the year-ago quarter without the business sold
    "Q4 FY15 release": ("Revenue of $660 million to $680 million, growth of 8 to 11 percent.", [8.0, 11.0], DQQ),
}
GROWTH = {    # the growth rates printed for the same ranges, against the ones computed here (a check, display only)
    "Q1 FY16 release": ("Revenue of $880 million to $900 million, growth of 17 to 20 percent.", 17, 20),
    "Q2 FY16 release": ("Revenue of $2.21 billion to $2.26 billion, growth of 4 to 6 percent.", 4, 6),
    "Q4 FY16 release": ("Revenue of $740 million to $760 million, growth of 4 to 7 percent.", 4, 7),
    "Q1 FY17 release": ("Revenue of $1.045 billion to $1.065 billion, growth of 13 to 15 percent.", 13, 15),
    "Q2 FY17 release": ("Revenue of $2.50 billion to $2.55 billion, growth of 9 to 11 percent.", 9, 11),
    "Q3 FY17 release": ("Revenue of $795 million to $815 million, growth of 5 to 8 percent.", 5, 8),
    "Q4 FY17 release": ("Revenue of $840 million to $860 million, growth of 8 to 11 percent.", 8, 11),
    "Q1 FY18 release": ("Revenue of $1.160 billion to $1.180 billion, growth of 14 to 16 percent.", 14, 16)}
TEN_K_PRIOR = {"8-K of 2014-02-11": 2013, "Q2 FY14 release": 2013, "Q1 FY16 release": 2015, "Q2 FY16 release": 2015,
               "Q3 FY16 release": 2015}      # the year-ago quarter from a 10-K's selected quarterly data (the latest filing that reports it)
s13 = next(k for k, ln in enumerate(lines(K13)) if ln.strip() == "Fiscal 2013 Quarter Ended")
q13 = row(K13, "Total net revenue", 4, s13, s13 + 4)
QREV[2013], QROW[2013] = {f"Q{n + 1} FY13": q13[1][n] * 1000 for n in range(4)}, {f"Q{n + 1} FY13": q13[0] for n in range(4)}
GAIN = {      # documents whose fiscal-year GAAP range includes a gain from discontinued operations, by the table's own footnote
    **{d: "the net gain on discontinued operations of $46 million" for d in ("8-K of 2014-02-11", "Q2 FY14 release", "Q3 FY14 release")},
    "Q3 FY16 release": "the $173 million net gain on the sale of discontinued operations"}
ASU = quote(R["Q1 FY17"], "except for higher GAAP earnings per share guidance due to the early adoption of the accounting standard update")
NOTES = {     # other documents whose fiscal-year GAAP range holds an item the text should name
    "Q3 FY15 release": ("by the table's own footnote the GAAP range includes a goodwill impairment charge of approximately $263 million; the release gives the charge's "
                        "effect on the quarter's EPS ($0.93) but no range without it, so it is used as published (a per-share effect is no EPS without the item)"),
    "Q1 FY17 release": (f"the revenue and operating income ranges are the ones of August, the EPS range is higher ('{ASU}'); no filing gives a range without the "
                        "accounting change, so it is used as published")}
GUIDES = []
DOCS = [(REL[q][2], f"{q} release", R[q], REL[q][0], int(q[1]) % 4 + 1, 2000 + int(q[-2:]) + (q[1] == "4")) for q in QUARTERS] + \
       [(UPD[d][2], f"8-K of {d}", U[d], UPD[d][0], n, fy) for d, n, fy in (("2014-02-11", 2, 2014), ("2017-02-08", 2, 2017))]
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
        if dname in TEN_K_PRIOR:
            t = TEN_K_PRIOR[dname]
            prior, psrc, prow = QREV[t][ya], KID[t], QROW[t][ya]
            note(K13 if t == 2013 else K[t], prow)
            assert SRC.get(psrc, BASE["sources"].get(psrc))["published"] <= pub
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
        assert any("impairment" in x for x in foot.values()) == (dname == "Q3 FY15 release"), dname
        g.update(eps_guide=nums(er)[:2], eps_quote=f"{yb['head']}: {cut(path, er)}", eps_guide_note="GAAP diluted EPS, as published",
                 eps_non_gaap=f"non-GAAP {ng[0]} to {ng[1]}", eps_adjustments=ft)
        if dname in GAIN:
            g["note"] = (f"by the table's own footnote the GAAP range includes {GAIN[dname]}, and no filing to date prints it without that, so it is used as "
                         "published; the history is EPS from continuing operations")
        if dname in NOTES:
            g["note"] = NOTES[dname]
    else:
        raise AssertionError((dname, "a guidance table without an EPS range"))
    if dname in GROWTH:
        s, lo, hi = GROWTH[dname]
        assert abs(g["yoy_pct"][0] - lo) <= 0.6 and abs(g["yoy_pct"][1] - hi) <= 0.6, (dname, g["yoy_pct"])
        g["growth_quote"] = quote(path, s)
    GUIDES.append(g)

# ── dividends: the quarterly rate each release announces, from its own publication ──────────────────────────────────────────────────
DIVS = {
    "Q2 FY14": (0.19, "Approved a quarterly cash dividend of $0.19 per share, payable on April 18"),
    "Q3 FY14": (0.19, "The company also approved a quarterly cash dividend of $0.19 per share, payable on July 18"),
    "Q4 FY14": (0.25, "The first quarterly dividend of $0.25 per share will be payable on Oct. 20."),
    "Q1 FY15": (0.25, "Intuit’s board approved a dividend of $0.25 per share for the fiscal second quarter, payable on Jan. 20."),
    "Q2 FY15": (0.25, "Intuit’s board of directors approved a $0.25 dividend for the fiscal third quarter, payable on April 20."),
    "Q3 FY15": (0.25, "Received board approval for a $0.25 dividend per share for the fiscal fourth quarter, payable on July 20."),
    "Q4 FY15": (0.30, "Received board approval for a $0.30 per share dividend for the fiscal first quarter, payable on Oct. 19."),
    "Q1 FY16": (0.30, "Received board approval for a $0.30 per share dividend for the fiscal second quarter, payable on Jan. 19."),
    "Q2 FY16": (0.30, "Received board approval for a $0.30 per share dividend for the fiscal third quarter, payable on April 18."),
    "Q3 FY16": (0.30, "Received board approval for a $0.30 per share dividend for the fiscal fourth quarter, payable on July 18."),
    "Q4 FY16": (0.34, "Received board approval for a $0.34 per share dividend for the first quarter of fiscal 2017, payable on Oct. 18."),
    "Q1 FY17": (0.34, "Received board approval for a $0.34 per share dividend for the second quarter of fiscal 2017, payable on Jan. 18, 2017."),
    "Q2 FY17": (0.34, "Received board approval for a $0.34 per share dividend for the third quarter of fiscal 2017, payable on April 18."),
    "Q3 FY17": (0.34, "Received board approval for a $0.34 per share dividend payable on July 18, 2017."),
    "Q4 FY17": (0.39, "Received board approval for a $0.39 per share dividend payable on Oct. 18, 2017."),
    "Q1 FY18": (0.39, "Received board approval for a $0.39 per share dividend for the second quarter of fiscal 2018, payable on January 18, 2018"),
}
assert list(DIVS) == QUARTERS
DIVIDENDS = [dict(published=REL[q][2], source=REL[q][0], quarterly=x, note=f"${x:.2f} a quarter, annualized: '{quote(R[q], s)}' ({q} release)")
             for q, (x, s) in DIVS.items()]

# ── prices printed in the 10-Ks (price_check_intu.py) ───────────────────────────────────────────────────────────────────────────────
PRICES = {}
for fy, fyears in ((2014, (2013, 2014)), (2016, (2015, 2016)), (2017, (2016, 2017))):
    v = []
    for ln in lines(K[fy]):
        if re.match(r"(First|Second|Third|Fourth) quarter \| ", ln) and len(nums(ln)) == 2 and len(v) < 8:
            note(K[fy], ln), v.append(nums(ln))
    assert len(v) == 8, (fy, v)
    PRICES[KID[fy]] = dict(basis="from 2006-07-07", quarters={f"Q{k % 4 + 1} FY{fyears[k // 4]}": v[k] for k in range(8)})
CLOSES = [(2014, "2014-08-29", 83.18), (2014, "2014-01-31", 73.25), (2015, "2015-08-24", 84.25), (2015, "2015-01-30", 86.82),
          (2016, "2016-08-25", 110.00), (2016, "2016-01-29", 95.51), (2017, "2017-08-25", 137.35), (2017, "2017-01-31", 118.58)]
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
facts["dividends"] += DIVIDENDS
facts["one_off_tests"].update(ONE_OFF)
facts["printed_prices"]["quarters"].update(PRICES)
facts["printed_prices"]["closes"] += CL
for k in ("history_vintages", "prints", "guides", "dividends"):           # every earlier fact unchanged, everything new later than it
    n = len(BASE0[k])
    assert facts[k][:n] == BASE0[k] and [x["published"] for x in facts[k]] == sorted(x["published"] for x in facts[k]), k
    assert all("2014-01-01" <= x["published"] <= CUT for x in facts[k][n:]), k
for k in ("sources", "one_off_tests"):
    assert all(facts[k][x] == v for x, v in BASE0[k].items()), k
for k in ("ticker", "company", "cik", "fiscal_calendar", "events", "company_names", "distributions", "splits", "rule_t"):
    assert facts[k] == BASE0[k], k
assert list(facts) == list(BASE0)
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_intu_2014.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends; checklist {sum(map(len, CHECKLIST.values()))} strings")
