#!/usr/bin/env python3
"""
Extend retro/facts/INTU.json with 2018-2021 (the facts public from 2018-01-01 to 2021-12-31) from Intuit Inc.'s own filings (CIK 896878).

The 2008-2017 sheet (gen_intu.py, then gen_intu_2010.py and gen_intu_2014.py) is the base: every earlier source, vintage, print, guide, dividend, split, one-off
test, printed price and the rule-T block are asserted unchanged, and this script only appends. As in those scripts, every raw figure is read
from its labelled row of its own filing (the row string is kept in the fact and written to the verbatim checklist), every rate, margin and gap
is computed here, never typed, every identity a statement carries is asserted, and every quoted sentence is asserted word for word in its own
filing. Only filings accepted by 2021-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 896878 DIR
    python3 retro/tools/edgar.py fetch 896878 DIR --from 2006-06-01 --to 2022-01-01 --forms 8-K 8-K/A 10-K 10-Q
    python3 retro/tools/edgar.py fetch 896878 DIR --from 1997-01-01 --to 2006-06-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/intu/gen_intu.py DIR               # the 2008-2009 sheet
    python3 -I retro/generators/intu/gen_intu_2010.py DIR          # appends 2010-2013
    python3 -I retro/generators/intu/gen_intu_2014.py DIR          # appends 2014-2017: the base
    python3 -I retro/generators/intu/gen_intu_2018.py DIR          # appends to retro/facts/INTU.json; DIR/checklist_intu_2018.json
    python3 -I retro/generators/intu/gen_intu_2018.py DIR --check  # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_intu_2018.json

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
CUT = "2021-12-31"
DOC_ADD = " Extended to 2021-12-31 by retro/generators/intu/gen_intu_2018.py, which appends and changes no earlier fact."
PRICE_ADD = "; and for every close to 2021-12-31 (no split)"

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK or len(BASE["sources"]) > 72:      # the sheet already holds this range: the base is its 2008-2017 part
    BASE["sources"] = {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 72}
    for k in ("history_vintages", "prints", "guides", "dividends"):
        BASE[k] = [x for x in BASE[k] if x["published"] < "2018-01-01"]
    BASE["one_off_tests"] = {y: v for y, v in BASE["one_off_tests"].items() if int(y) <= 2017}
    pp = BASE["printed_prices"]
    pp["quarters"] = {k: v for k, v in pp["quarters"].items() if int(k[2:]) <= 72}
    pp["closes"] = [c for c in pp["closes"] if int(c["source"][2:]) <= 72]
    BASE["_doc"] = BASE["_doc"].split(DOC_ADD)[0]
    BASE["price_basis"] = BASE["price_basis"].split(PRICE_ADD)[0]
BASE0 = copy.deepcopy(BASE)
assert len(BASE["sources"]) == 72 and [len(BASE[k]) for k in ("history_vintages", "prints", "guides", "dividends")] == [11, 42, 47, 26]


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
    2018: ("IN73", "0000896878-18-000171", "2018-09-04",
           "accepted 2018-08-31 17:05 ET (after the close); public before the open of 2018-09-04, the next trading day (Labor Day between)"),
    2019: ("IN74", "0000896878-19-000132", "2019-09-03",
           "accepted 2019-08-30 16:30 ET (after the close); public before the open of 2019-09-03, the next trading day (Labor Day between)"),
    2020: ("IN75", "0000896878-20-000148", "2020-09-01", "accepted 2020-08-31 16:31 ET (after the close); public before the open of 2020-09-01"),
    2021: ("IN76", "0000896878-21-000233", "2021-09-09", "accepted 2021-09-08 16:09 ET (after the close); public before the open of 2021-09-09"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance in ET)
    "Q2 FY18": ("IN77", "0000896878-18-000034", "2018-02-23", "February 22", "2018-02-22 16:05"),
    "Q3 FY18": ("IN78", "0000896878-18-000073", "2018-05-23", "May 22", "2018-05-22 16:07"),
    "Q4 FY18": ("IN79", "0000896878-18-000162", "2018-08-24", "August 23", "2018-08-23 16:10"),
    "Q1 FY19": ("IN80", "0000896878-18-000209", "2018-11-20", "November 19", "2018-11-19 16:01"),
    "Q2 FY19": ("IN81", "0000896878-19-000040", "2019-02-22", "February 21", "2019-02-21 16:06"),
    "Q3 FY19": ("IN82", "0000896878-19-000076", "2019-05-24", "May 23", "2019-05-23 16:02"),
    "Q4 FY19": ("IN83", "0000896878-19-000128", "2019-08-23", "August 22", "2019-08-22 16:02"),
    "Q1 FY20": ("IN84", "0000896878-19-000172", "2019-11-22", "November 21", "2019-11-21 16:06"),
    "Q2 FY20": ("IN85", "0001193125-20-046463", "2020-02-25", "February 24", "2020-02-24 16:28"),
    "Q3 FY20": ("IN86", "0000896878-20-000063", "2020-05-22", "May 21", "2020-05-21 16:03"),
    "Q4 FY20": ("IN87", "0000896878-20-000143", "2020-08-26", "August 25", "2020-08-25 16:02"),
    "Q1 FY21": ("IN88", "0000896878-20-000221", "2020-11-20", "November 19", "2020-11-19 16:01"),
    "Q2 FY21": ("IN89", "0000896878-21-000057", "2021-02-24", "February 23", "2021-02-23 16:03"),
    "Q3 FY21": ("IN90", "0000896878-21-000114", "2021-05-26", "May 25", "2021-05-25 16:01"),
    "Q4 FY21": ("IN91", "0000896878-21-000205", "2021-08-25", "August 24", "2021-08-24 16:02"),
    "Q1 FY22": ("IN92", "0000896878-21-000258", "2021-11-19", "November 18", "2021-11-18 16:05"),
}
UPD = {  # an 8-K between two earnings releases that changes a guided number: (id, accession, published, acceptance in ET, title)
    "2018-02-09": ("IN93", "0000896878-18-000030", "2018-02-12", "2018-02-09 16:52",
                   "Intuit 8-K (Items 2.02, 9.01), 2018-02-09: Intuit Shifts Quarterly Outlook Citing Late Opening to the Tax Season; Raises Full "
                   "Year Earnings Per Share Guidance due to New U.S. Tax Legislation"),
    "2018-07-18": ("IN94", "0000896878-18-000109", "2018-07-18", "2018-07-18 08:54",
                   "Intuit 8-K (Items 2.02, 9.01), 2018-07-18: the sale of the Quincy data center and the revised GAAP operating income ranges"),
    "2020-05-07": ("IN95", "0000896878-20-000053", "2020-05-08", "2020-05-07 16:03",
                   "Intuit 8-K (Items 2.02, 2.03, 9.01), 2020-05-07: the third quarter's ranges lowered, the fiscal 2020 guidance withdrawn"),
    "2020-12-07": ("IN96", "0001628280-20-017160", "2020-12-08", "2020-12-07 16:04",
                   "Intuit 8-K (Items 2.02, 9.01), 2020-12-07: guidance updated to include Credit Karma from December 3, 2020"),
    "2021-02-09": ("IN97", "0000896878-21-000049", "2021-02-09", "2021-02-09 08:09",
                   "Intuit 8-K (Items 2.02, 9.01), 2021-02-09: the second quarter's ranges lowered for the later start of the tax season"),
    "2021-05-11": ("IN98", "0000896878-21-000108", "2021-05-12", "2021-05-11 16:03",
                   "Intuit 8-K (Items 2.02, 9.01), 2021-05-11: the third quarter's ranges lowered for the extended tax filing deadline"),
}
BASE_REL = {"Q1 FY17": ("IN66", "0000896878-16-000314"), "Q2 FY17": ("IN67", "0000896878-17-000028"), "Q3 FY17": ("IN68", "0000896878-17-000047"),
            "Q4 FY17": ("IN69", "0000896878-17-000117"), "Q1 FY18": ("IN70", "0000896878-17-000168")}
SRC = {}
SUPPORT = {2018: "the fiscal 2018 history vintage (five-year summary 2014-2018, statements 2016-2018, fiscal 2017-2018 as adjusted for Topic 606)",
           2019: "the fiscal 2019 history vintage (five-year summary 2015-2019, statements 2017-2019), segments",
           2020: "the fiscal 2020 history vintage (five-year summary 2016-2020, statements 2018-2020), segments",
           2021: "the fiscal 2021 history vintage (statements 2019-2021; no five-year summary), segments"}
for fy, (sid, acc, pub, filed) in TENK.items():
    SRC[sid] = dict(published=pub, filed=filed, title=f"Intuit Inc. 10-K for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports=SUPPORT[fy])
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=f"Intuit {q} earnings release (8-K exhibit 99.01)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the {q} statement of operations, balance sheet and the guidance table")
for d, (sid, acc, pub, acc_t, title) in UPD.items():
    SRC[sid] = dict(published=pub, filed=(f"accepted {acc_t} ET (after the close); public before the open of {pub}" if acc_t[11:] >= "16:00" else
                                          f"accepted {acc_t} ET " + ("(before the open)" if acc_t[11:] < "09:30" else "(during the session)")), title=title,
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt", supports="the revised ranges of its guidance table")
    assert pub == acc_t[:10] or acc_t[11:] >= "16:00"
assert all(s["published"] <= CUT for s in SRC.values()) and not set(SRC) & set(BASE["sources"])
K = {fy: doc(v[1], "tenk", "10-K__*.rows.txt") for fy, v in TENK.items()}
KID = {**{fy: v[0] for fy, v in TENK.items()}, 2014: "IN51", 2015: "IN52", 2016: "IN53", 2017: "IN54", 2003: "IN7", 2004: "IN8", 2005: "IN9", 2006: "IN10", 2007: "IN11", 2008: "IN12", 2009: "IN13",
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
PRE = re.compile(r"(Income|Loss|Income \(loss\))( from continuing operations)? before income taxes")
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
    s3, t3 = row(path, CONT if fy == 2018 else TOT, 3, i, j), row(path, TOT, 3, i, j)
    if fy == 2021:      # Item 6 is "Omitted at registrant's option.": the three years of the statements (the ACN rule for a 10-K without the summary)
        quote(path, "Omitted at registrant’s option.")
        rv = row(path, "Total net revenue", 3, i, j)
        FIVE[fy] = {fy - k: dict(eps=s3[1][k], eps_total=t3[1][k], revenue_k=rv[1][k] * 1000) for k in range(3)}
        FIVE[fy]["rows"] = [rv[0], s3[0]]
        continue
    f = next(k for k, ln in enumerate(L) if ln.startswith("Consolidated Statement of Operations Data"))
    assert re.sub(r" \(1\)", "", L[f + 1]).endswith(" | ".join(str(fy - k) for k in range(5))), fy
    rv, ec, et = row(path, "Total net revenue", 5, f, f + 25), row(path, CONT, 5, f, f + 25), row(path, TOT, 5, f, f + 25)
    FIVE[fy] = {fy - k: dict(eps=ec[1][k], eps_total=et[1][k], revenue_k=rv[1][k] * 1000) for k in range(5)}
    FIVE[fy]["rows"] = [rv[0], ec[0], et[0]]
    for y in (fy, fy - 1, fy - 2):
        assert IS[fy][y]["revenue_k"] == FIVE[fy][y]["revenue_k"], (fy, y)
    assert s3[1] == ec[1][:3], (fy, "EPS in the statement against the five-year summary")
old = BASE["history_vintages"][-1]

# ── the new revenue standard (Topic 606): fiscal 2017 and 2018 restated, first in the Q4 FY18 release's Tables E to I, then in the FY2018
# 10-K's "As Adjusted" columns with the same figures; the FY2019 10-K's own statements repeat them ───────────────────────────────────
P18, L18 = R["Q4 FY18"], lines(R["Q4 FY18"])
e0 = next(k for k, ln in enumerate(L18) if ln.strip() == "GAAP CONSOLIDATED STATEMENTS OF OPERATIONS RESTATED FOR NEW REVENUE STANDARD")
e1 = next(k for k in range(e0, e0 + 40) if L18[k].strip() == "TABLE F1")
assert [x.strip() for x in L18[e0 + 3:e0 + 6]] == ["Restated for New Revenue Standard | As Reported | Change",
                                                  "Twelve Months Ended July 31, | Twelve Months Ended July 31, | Twelve Months Ended July 31,",
                                                  "2018 | 2017 | 2018 | 2017 | 2018 | 2017"]
RS, RS_ROWS = statement(P18, 6, e0, e1)
assert RS[2:4] == [IS[2018][2018], IS[2018][2017]]                         # its "As Reported" columns are the 10-K's own statement
pre18, tax18, eps18 = row(P18, PRE, 6, e0, e1), row(P18, "Income tax provision", 6, e0, e1), row(P18, TOT, 6, e0, e1)
NEW = {}                                                                   # fiscal year: the figures on the new standard
for k, y in enumerate((2018, 2017)):
    NEW[y] = dict(st=RS[k], eps=eps18[1][k], pretax_k=pre18[1][k] * 1000, tax_k=tax18[1][k] * 1000)
ADJ = {}                                                                   # the 10-K's "As Adjusted" columns
LK = lines(K[2018])
for y in (2018, 2017):
    a0 = next(k for k, ln in enumerate(LK) if ln.strip() == f"Twelve Months Ended July 31, {y}")
    assert LK[a0 + 1].endswith("As Reported | Topic 606 Adjustment | As Adjusted")
    ADJ[y] = {k: row(K[2018], lab, 3, a0, a0 + 10) for k, lab in (("rev", "Net revenue"), ("cost", "Cost of revenue"), ("op", "Operating income"),
                                                                  ("tax", "Income tax provision"), ("net", "Net income"), ("eps", "Diluted earnings per share"))}
    a, n = {k: v[1][2] for k, v in ADJ[y].items()}, NEW[y]
    assert (a["rev"] * 1000, a["cost"] * 1000, a["op"] * 1000, a["tax"] * 1000, a["eps"], (a["net"] + a["tax"]) * 1000) == \
           (n["st"]["revenue_k"], n["st"]["cost_of_revenue_k"], n["st"]["op_income_k"], n["tax_k"], n["eps"], n["pretax_k"]), (y, a, n)
    assert IS[2019][y] == n["st"] and FIVE[2019][y]["eps"] == n["eps"], y   # the FY2019 10-K's statements
q0 = next(k for k, ln in enumerate(L18) if ln.strip() == "GAAP QUARTERLY INFORMATION RESTATED FOR NEW REVENUE STANDARD")
QNEW, QNEW_ROW = {}, {}                                                    # the quarters of fiscal 2017 and 2018, restated (Table I)
for y in (2018, 2017):
    q1 = next(k for k in range(q0, q0 + 40) if L18[k].strip() == f"Fiscal {y} Quarter Ended")
    s, v = row(P18, "Total net revenue", 8, q1, q1 + 4)
    assert abs(sum(v[::2]) * 1000 - NEW[y]["st"]["revenue_k"]) <= 2000 and abs(sum(v[1::2]) * 1000 - IS[2018][y]["revenue_k"]) <= 2000, y
    for n in range(4):
        QNEW[f"Q{n + 1} FY{y % 100}"], QNEW_ROW[f"Q{n + 1} FY{y % 100}"] = v[2 * n] * 1000, s
h0 = next(k for k, ln in enumerate(L18) if ln.strip() == "GAAP SEGMENT INFORMATION RESTATED FOR NEW REVENUE STANDARD")
SEG18 = [(n, *row(P18, n, 6, h0, h0 + 12)) for n in ("Small Business & Self-Employed", "Consumer", "Strategic Partner")]
assert sum(v[0] for _, _, v in SEG18) * 1000 == NEW[2018]["st"]["revenue_k"]
FULL = quote(P18, "The company elected to adopt ASC606 under the full retrospective method for comparability, and is providing restated financial information "
                  "for fiscal years 2017 and 2018.")
for y in (2018, 2017):
    FIVE[2018][y].update(eps=NEW[y]["eps"], eps_total=NEW[y]["eps"], revenue_k=NEW[y]["st"]["revenue_k"])
for y in range(2014, 2017):                                                # fiscal 2014-2016 as the FY2017 vintage has them
    assert (FIVE[2018][y]["eps"], round(FIVE[2018][y]["revenue_k"] / 1e6, 6)) == (old["eps_normalized"][str(y)], old["revenue_usd_b"][str(y)]), y
for a, b in ((2018, 2019), (2019, 2020), (2020, 2021)):                    # no other 10-K of the range restates a year
    for y in range(max(b - 4, min(k for k in FIVE[b] if k != "rows")), a + 1):
        assert FIVE[a][y] == FIVE[b][y], (a, b, y)

# ── the one-off tests (the AAPL FY2002 test and its mirror) on each new year, from its own Q4 release's non-GAAP reconciliation ───────
ONE_OFF = {}
LISTED = [("loss on sale of long-lived assets", ("Loss on sale of long-lived assets",)),
          ("professional fees for business combinations", ("Professional fees for business combinations",))]
for fy in TENK:
    path, rp = K[fy], R[f"Q4 FY{fy % 100}"]
    i, j = st_lines(path)
    pre, net = row(path, PRE, 3, i, j), row(path, "Net income" if fy != 2018 else "Net income from continuing operations", 3, i, j)
    b0 = next(k for k, ln in enumerate(lines(rp)) if ln.strip() == f"Fiscal {fy}")
    items = [(nm,) + maybe(rp, labs, 5, b0, b0 + 12) for nm, labs in LISTED]
    ch = {nm: v[4] * 1000 for nm, s, v in items if s and v[4]}
    tx = maybe(rp, ("2017 Tax Act",), 5, b0, b0 + 26)
    if tx[0]:
        ch["provisional tax charge of the 2017 Tax Act (after tax)"] = tx[1][4] * 1000
    c, p, n = sum(ch.values()), pre[1][0] * 1000, net[1][0] * 1000
    assert n > 0 and 0 <= c < 0.25 * (p + c), (fy, "a year near the one-off tests: decide it before building", ch)
    ONE_OFF[str(fy)] = dict(source=KID[fy], items_source=RID[f"Q4 FY{fy % 100}"], charges_k=ch, gains_k={}, pretax_k=p, net_income_continuing_k=n,
                            pretax_without_k=p + c, rows=[s for nm, s, v in items if s and v[4]] + [x for x in (tx[0], pre[0], net[0]) if x], kept=True,
                            verdict="kept", share_of_pretax_without_pct=r1(c / (p + c) * 100))

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = ("Intuit helps consumers, small businesses, and the self-employed prosper by delivering financial management and compliance products and services.")
COMP = "We face intense competition in all of our businesses, both domestically and internationally."
SAGE = ("Our small business desktop products and services face competitive challenges from companies such as The Sage Group plc, which offers software and "
        "associated services that directly target small business customers.")
XERO = ("We compete to help small businesses get their books right with Xero, The Sage Group plc, and FreshBooks, among others, which offer software and "
        "associated services as well as online accounting offerings that directly serve small business customers.")
BLOCK = "private sector we face intense competition from H&R Block, which provides tax preparation services in its stores and a competing software offering"
RIVALS = {2018: SAGE, 2019: XERO.replace("Xero, The Sage Group plc, and FreshBooks", "The Sage Group plc, Xero and FreshBooks"), 2020: XERO, 2021: XERO}
SEASON = {fy: "Our tax business is highly seasonal and our quarterly results " + ("could fluctuate" if fy < 2020 else "fluctuate") + " significantly." for fy in TENK}
OFFSH = "We outsource to several firms domestically and internationally."
LISTING = "Intuit’s common stock is quoted on the Nasdaq Global Select Market under the symbol “INTU.”"
DIVA = {2018: 1.88, 2019: 2.12, 2020: 2.36, 2021: 2.72}
DIVQ = {fy: f"In August {fy} our Board of Directors declared a quarterly cash dividend of ${v / 4:.2f} per share of outstanding common stock" for fy, v in DIVA.items()}
CLOUD = {   # the company's own cloud words (text only)
    2018: "ProConnect Tax Online is our cloud-based solution, which is designed for full-service year-round practices",
    2019: ("We continue to execute on a multi-year plan to transition the systems, networks and databases required to operate these online offerings to public "
           "cloud providers, such as Amazon Web Services (AWS)."),
    2020: "QuickBooks Online Advanced, Intuit’s cloud-based offering specifically designed for high-growth, mid-market small businesses",
    2021: "QuickBooks Online Advanced, Intuit’s cloud-based offering, is specifically designed for high-growth, mid-market small businesses"}
CLOUD_RIVAL = {2018: "Among cloud-based service companies, free business models and micro-job solutions are also becoming more prevalent within the industry."}
RETAIL = {2018: ("We sell these products and services directly and through distributors to office supply superstores, warehouse clubs, consumer electronics "
                 "retailers, general mass merchandisers, online retailers, and catalogs."),
          **{fy: "Because many customers shop across multiple channels, we continue to coordinate our online, offline, and retail presence and promotions"
             for fy in (2019, 2020, 2021)}}
PAY = ("In our merchant services business we help our customers get paid faster and compete directly with large financial institutions such as Wells Fargo, "
       "JP Morgan Chase, and Bank of America and with many payment processors, including First Data Corporation, Elavon, Global Payments, Fidelity National "
       "Information Services, PayPal, and Square.")
HAZARD = "are vulnerable to damage or interruption from natural disasters, climate change, human error"
NO_WORDS = {"STREAMING": r"streaming|cord-cutting|pay-tv|cable network", "EV": r"electric vehicle|battery-electric|automotive",
            "ENERGY_TRANSITION": r"climate change|greenhouse|fossil|decarboni|carbon|paris agreement|coal\b|refining",
            "CRYPTO": r"crypto|bitcoin|blockchain|virtual currenc|digital currenc|digital asset|decentralized"}
LINE = {**{y: "financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Mint, Lacerte, ProSeries)" for y in (2018, 2019, 2020)},
        2021: "financial management, payroll, payments, tax and personal finance platforms (QuickBooks, TurboTax, Credit Karma, Mint, Lacerte)"}
for fy in TENK:
    for s in (OPEN, COMP, RIVALS[fy], BLOCK, SEASON[fy], OFFSH, LISTING, DIVQ[fy], RETAIL[fy], CLOUD[fy]):
        quote(K[fy], s)
    assert text(K[fy]).lower().count("cyclical") == 0, fy
    for th, rx in NO_WORDS.items():    # the themes live in the range: no 10-K of it holds one of these words, but for one hazard list
        hit = re.findall(rx, text(K[fy]).lower())
        assert hit == (["climate change"] if (fy, th) == (2021, "ENERGY_TRANSITION") else []), (fy, th, hit)
    if fy in CLOUD_RIVAL:
        quote(K[fy], CLOUD_RIVAL[fy])
for fy in (2020, 2021):
    quote(K[fy], PAY)
quote(K[2021], HAZARD)
SEG = {2019: ["Small Business & Self-Employed", "Consumer", "Strategic Partner"], 2020: ["Small Business & Self-Employed", "Consumer", "Strategic Partner"],
       2021: ["Small Business & Self-Employed", "Consumer", "Credit Karma", "ProConnect"]}


def segments(fy):
    """Each segment's 'Total segment revenue' row in the segment discussion of the 10-K, this year and the year before; fiscal 2018 on the new
    revenue standard, from the Q4 FY18 release's Table H."""
    if fy == 2018:
        return sorted([[n, round(v[0] / 1e3, 4), r1(pct(v[1], v[0]))] for n, _, v in SEG18], key=lambda x: -x[1]), [s for _, s, _ in SEG18]
    path = K[fy]
    L = lines(path)
    s0 = max(k for k, ln in enumerate(L) if ln.strip() == "Segment Results")
    at = [k for k in range(s0, s0 + 160) if L[k].startswith("Total segment revenue | ")]
    assert len(at) == len(SEG[fy])
    out, rows, tot, last = [], [], [0, 0], s0
    for n, k in zip(SEG[fy], at):
        assert any(x.startswith(n) for x in L[last:k]), (fy, n)
        note(path, L[k])
        cells = L[k].split(" | ")
        v = [num(c) for c in cells[1:3]]
        tot = [tot[0] + v[0], tot[1] + v[1]]
        out.append([n, round(v[0] / 1e3, 4), r1(pct(v[1], v[0])) if v[1] else None])
        rows.append(f"{n}: {L[k]}")
        last = k
    assert abs(tot[0] * 1000 - IS[fy][fy]["revenue_k"]) <= 3000 and abs(tot[1] * 1000 - IS[fy][fy - 1]["revenue_k"]) <= 3000, (fy, tot)
    return sorted(out, key=lambda x: -x[1]), rows


V, STATE = [], {}
for fy in TENK:
    path = K[fy]
    years = list(range(fy - 9, fy + 1))
    eps, es, ep, tot, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}, {}
    prev = V[-1] if V else old
    for y in years:                   # a year from this 10-K (its five-year summary, its statements), else as the vintage before had it
        ys = str(y)
        if y in FIVE[fy]:
            eps[ys], es[ys], ep[ys], tot[ys] = FIVE[fy][y]["eps"], KID[fy], TENK[fy][2], FIVE[fy][y]["eps_total"]
            rev[ys], rs[ys] = round(FIVE[fy][y]["revenue_k"] / 1e6, 6), KID[fy]
        else:
            eps[ys], es[ys], ep[ys], tot[ys] = (prev[k][ys] for k in ("eps_normalized", "eps_sources", "eps_published", "eps_total"))
            rev[ys], rs[ys] = prev["revenue_usd_b"][ys], prev["revenue_sources"][ys]
        if y >= fy - 2:
            sh[ys], ss[ys] = SHARES[fy][1][y], KID[fy]
        else:
            sh[ys], ss[ys] = prev["diluted_shares_m"][ys], prev["shares_sources"][ys]
    i, j = st_lines(path)
    pre, tax = row(path, PRE, 3, i, j), row(path, "Income tax provision", 3, i, j)
    st, st0, pk, tk = IS[fy][fy], IS[fy][fy - 1], pre[1][0] * 1000, tax[1][0] * 1000
    basis = ""
    if fy == 2018:
        st, st0, pk, tk, basis = NEW[2018]["st"], NEW[2017]["st"], NEW[2018]["pretax_k"], NEW[2018]["tax_k"], ", as adjusted for Topic 606"
    gp = st["revenue_k"] - st["cost_of_revenue_k"]
    groups, seg_rows = segments(fy)
    L = lines(path)
    c0 = next(k for k, ln in enumerate(L) if ln.strip().endswith("CONSOLIDATED STATEMENTS OF CASH FLOWS")
              and any(x.startswith("Net cash provided by operating activities | ") for x in L[k:k + 40]))
    cfo = row(path, "Net cash provided by operating activities", 3, c0, c0 + 60)
    capx, soft = row(path, "Purchases of property and equipment", 3, c0, c0 + 60), row(path, "Capitalization of internal use software", 3, c0, c0 + 60)
    tre = row(path, "Cash paid for purchases of treasury stock", 3, c0, c0 + 70)
    dvp = row(path, "Dividends and dividend rights paid", 3, c0, c0 + 70)
    fcf = cfo[1][0] + capx[1][0] + soft[1][0]
    yy = f"FY{fy % 100:02d}"
    src_words = {2018: "the five-year summary of the FY2018 10-K for 2014-2016 and its 'As Adjusted' columns for 2017-2018",
                 2021: "the statements of the FY2021 10-K for 2019-2021"}.get(fy, f"the five-year summary of the FY{fy} 10-K for {fy - 4}-{fy}")
    v = dict(
        published=TENK[fy][2], published_note=f"FY{fy} 10-K",
        sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values(), *(["IN79"] if fy == 2018 else [])} - {KID[fy]}, key=lambda s: int(s[2:])),
        fy_label=yy, company="Intuit Inc.", exchange="Nasdaq", fiscal_year="ends on July 31", kind="DURABLE",
        why=(f"'{OPEN}' '{COMP}' '{RIVALS[fy]}' Consumer tax: '{BLOCK}' (FY{fy} 10-K). '{SEASON[fy]}' (the same 10-K): seasonal within the "
             f"year, so every growth rate here is against the same quarter a year before; DURABLE: the 10-K does not call the business cyclical (the word "
             f"does not appear in it)"),
        offshore_quote=OFFSH, business_line=LINE[fy],
        eps_normalized=eps, eps_sources=es, eps_published=ep, eps_total=tot, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh,
        shares_sources=ss, pe_window_start=old["pe_window_start"], eps_first_excluded=old["eps_first_excluded"],
        normalization=(f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it ({src_words}, earlier years from the "
                       "10-Ks before it); fiscal 2017 on is on the new revenue standard (Topic 606), the years before it are on the earlier one, as published"
                       f"; the ten fiscal years to FY{fy}; the company's non-GAAP figures also exclude share-based compensation and the amortization of acquired "
                       "intangibles, which recur, so GAAP stands (the ADBE, CRM and AVGO rule)"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_k"] / st["revenue_k"] * 100),
        prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_k'])} / revenue {M(st['revenue_k'])} (FY{fy} 10-K{basis})",
        prev_fy_pretax_margin=r2(pk / st["revenue_k"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income before income taxes {M(pk)} / revenue {M(st['revenue_k'])} (FY{fy} 10-K{basis})",
        prev_fy_gross_margin=r2(gp / st["revenue_k"] * 100), prev_fy_sales_growth=r1(pct(st0["revenue_k"], st["revenue_k"])),
        tax_rate=round(tk / pk, 3), tax_note=f"{yy} income tax provision {M(tk)} / pre-tax {M(pk)} (FY{fy} 10-K{basis})",
        fcf_b=round(fcf / 1e3, 3), fcf_label=yy,
        fcf_note=(f"operating cash flow {M(cfo[1][0] * 1000)} less purchases of property and equipment {M(-capx[1][0] * 1000)} and "
                  f"internal use software {M(-soft[1][0] * 1000)}"),
        dividend_annual=DIVA[fy], dividend_note=f"${DIVA[fy] / 4:.2f} a quarter, annualized: '{DIVQ[fy]}' (FY{fy} 10-K)",
        groups=groups, groups_basis=f"{yy} segment revenue " + ("(restated for the new revenue standard, Q4 FY18 release)" if fy == 2018 else f"(FY{fy} 10-K)"),
        cash_return_text=(f"repurchases ${-tre[1][0] / 1e3:.2f}B in {yy} (purchases of treasury stock); cash dividends ${-dvp[1][0] / 1e3:.3f}B"),
        rows=dict(five_year=FIVE[fy]["rows"], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0], software=soft[0], treasury=tre[0],
                  shares=SHARES[fy][0], dividends=dvp[0]),
        listing_quote=LISTING, cloud_doc=f"the FY{fy} 10-K", cloud_quote=CLOUD[fy], cloud_rival_quote=CLOUD_RIVAL.get(fy, ""),
        theme_words=dict(ECOMMERCE=RETAIL[fy]))
    if fy == 2018:
        v["rows"]["as_adjusted"] = [ADJ[y][k][0] for y in (2018, 2017) for k in ("rev", "op", "eps")]
    if fy >= 2020:
        v["theme_words"]["CRYPTO"] = PAY
    if fy == 2021:
        v["theme_words"]["ENERGY_TRANSITION"] = HAZARD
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
QREV, QROW = {}, {}       # each quarter's revenue as the 10-Ks' selected quarterly data print it (the FY2021 10-K has none)
for fy in (2018, 2019, 2020):
    path = K[fy]
    L = lines(path)
    for y in (fy, fy - 1):
        i = next(k for k, ln in enumerate(L) if ln.strip() == f"Fiscal {y} Quarter Ended")
        s, v = row(path, "Total net revenue", 4, i, i + 4)
        assert abs(sum(v) * 1000 - IS[fy][y]["revenue_k"]) <= 2000, (fy, y)
        for n in range(4):
            QREV.setdefault(fy, {})[f"Q{n + 1} FY{y % 100:02d}"], QROW.setdefault(fy, {})[f"Q{n + 1} FY{y % 100:02d}"] = v[n] * 1000, s
assert "Quarter Ended" not in " ".join(x for x in lines(K[2021]) if x.startswith("Fiscal 20"))
assert abs(sum(D[f"Q{n} FY21"]["st"][0]["revenue_k"] for n in (1, 2, 3, 4)) - IS[2021][2021]["revenue_k"]) <= 2000
for y in (18, 17):
    for n in (1, 2, 3, 4):
        assert (QREV[2019][f"Q{n} FY{y}"] == QNEW[f"Q{n} FY{y}"]) if y == 18 else True      # the FY2019 10-K repeats Table I
YEAR_AGO = {q: f"{q[:2]} FY{int(q[-2:]) - 1:02d}" for q in QUARTERS}
own_rev = lambda q: D[q]["st"][0]["revenue_k"] if q in D else OLD[q]["raw"]["sales_k"]
own_def = lambda q: (D[q]["def"][1][0], D[q]["def"][0]) if q in D else (OLD[q]["raw"]["deferred_k"], OLD[q]["rows"]["deferred"])
SEAM = ("Q1 FY19", "Q2 FY19", "Q3 FY19", "Q4 FY19")       # the quarters whose year-ago column is restated for the new revenue standard
RECAST = {}
for q in QUARTERS:
    a, own = D[q]["st"][1]["revenue_k"], own_rev(YEAR_AGO[q])
    if a != own:
        assert q in SEAM and a == QNEW[YEAR_AGO[q]], (q, a, own)
        RECAST[q] = (own, a)
assert set(RECAST) == set(SEAM), RECAST
for q, (sid, acc) in {"Q1 FY19": ("", "0000896878-18-000212"), "Q2 FY19": ("", "0000896878-19-000042"), "Q3 FY19": ("", "0000896878-19-000077")}.items():
    v = {tuple(nums(ln)) for ln in lines(doc(acc, "tenq", "10-Q__*.rows.txt")) if ln.startswith("Deferred revenue | ")}
    b = next(x for x in v if x[0] * 1000 == D[q]["def"][1][0])         # the 10-Q's balance sheet beside it holds July 31, 2018 only
    assert b[1] == 581 and D[q]["def"][1][1] == 581000, (q, v)
NEXT_MONTH = {1: "February", 2: "May", 3: "August", 4: "November"}


def line(q, start):
    """The full bullet or paragraph of a release that starts with these words."""
    hits = [x for x in dict.fromkeys(re.sub(r"^•( \| )?", "", ln).strip() for ln in lines(R[q])) if x.startswith(start)]
    assert len(hits) == 1, (q, start, hits)
    return hits[0]


WORDS = {
    "Q2 FY18": (line("Q2 FY18", "Increased Small Business and Self-Employed Online Ecosystem revenue by 39 percent"),),
    "Q3 FY18": (line("Q3 FY18", "Online Ecosystem revenue grew 41 percent."),),
    "Q4 FY18": ("GAAP earnings per share for the fourth quarter include a $79 million charge from the sale of our data center in Quincy, Washington.",
                "Intuit adopted the new revenue recognition standard, ASC606, in fiscal year 2019, which began August 1, 2018.", FULL),
    "Q1 FY19": (line("Q1 FY19", "Increased Online Ecosystem revenue by 42 percent."),),
    "Q2 FY19": (line("Q2 FY19", "Increased Small Business Online Ecosystem revenue by 38 percent."),),
    "Q3 FY19": (line("Q3 FY19", "Increased TurboTax Online share within the DIY category by an estimated half a point."),),
    "Q4 FY19": (line("Q4 FY19", "Grew Online Ecosystem revenue by 35 percent."),),
    "Q1 FY20": (line("Q1 FY20", "Small Business Online Ecosystem revenue by 35 percent."),),
    "Q2 FY20": (line("Q2 FY20", "Reported $224 million of professional tax revenue in the Strategic Partner Group for the second quarter"),),
    "Q3 FY20": ("However, the COVID-19 pandemic resulted in the IRS extending the tax filing deadline to July 15. This caused the timing of millions of tax "
                "filings to shift later in the season, resulting in total revenue declining 8 percent in the quarter,",),
    "Q4 FY20": ("Revenue growth reflects a shift of a significant portion of tax filings and related revenue out of the third quarter and into the fourth quarter.",),
    "Q1 FY21": ("Intuit expects to use approximately $3.6 billion of cash as part of consideration for the Credit Karma acquisition.",),
    "Q2 FY21": (line("Q2 FY21", "Credit Karma revenue of $144 million since the acquisition closed on Dec. 3."),
                line("Q2 FY21", "Consumer Group revenue declined 71 percent to $147 million, driven by the later IRS opening this year.")),
    "Q3 FY21": (line("Q3 FY21", "Credit Karma revenue of $316 million, a quarterly record for the business."),),
    "Q4 FY21": (line("Q4 FY21", "Total revenue of $2.6 billion, up 41 percent from $1.8 billion in the prior year, including the addition of Credit Karma."),),
    "Q1 FY22": (line("Q1 FY22", "Reported a total cash and investments balance of approximately $3.3 billion as of Oct. 31."),),
}
PRINTS = []
FIVE17 = (old["eps_normalized"]["2017"], round(old["revenue_usd_b"]["2017"] * 1e6))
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
    odef = dp
    if q in RECAST and n != 4:      # no filing gives the year-ago quarter end's balance on the new revenue standard: not comparable (the MSFT Q1 FY18 rule)
        dp = None
    prow = D[prev_q]["rows"][0] if prev_q in D else OLD[prev_q]["rows"]["statement"][0]
    prk = own_rev(prev_q)
    if q == "Q1 FY19":              # the quarter before on the new revenue standard too (Table I of the Q4 FY18 release)
        prk, prow = QNEW[prev_q], QNEW_ROW[prev_q]
    note(R[prev_q], prow)
    raw = dict(sales_k=c["revenue_k"], sales_prior_k=p0["revenue_k"], gross_profit_k=gpk(c), gross_profit_prior_k=gpk(p0),
               opex_k=sum(c[k] for k in OPEX), opex_prior_k=sum(p0[k] for k in OPEX), op_income_k=c["op_income_k"], op_income_prior_k=p0["op_income_k"],
               deferred_k=d["def"][1][0], deferred_prior_k=dp, sales_prev_q_k=prk)
    if fy in QREV:        # the quarter's own year's 10-K prints it
        assert QREV[fy][q] == raw["sales_k"], (q, QREV[fy][q])
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, sg = pct(raw["opex_prior_k"], raw["opex_k"]), pct(raw["sales_prior_k"], raw["sales_k"])
    eq, eq0, et, sh = d["eps"][1][0], d["eps"][1][1], d["tot"][1][0], d["sh"][1][0]
    recast = seam = ""
    if q in RECAST:
        recast = f"; the year-ago quarter as this release restates it for the new revenue standard ({M(RECAST[q][0])} first reported)"
        if n != 4:
            seam = (f"; not comparable with the year before: the {ya} release's own {M(odef)} is on the earlier revenue standard, and no filing to date gives "
                    "that balance on the new one")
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
        deferred_b=round(raw["deferred_k"] / 1e6, 4), deferred_pct=None if dp is None else r1(pct(dp, raw["deferred_k"])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), eps_q=eq, eps_q_prior=eq0, diluted_shares_m=round(sh / 1000, 3),
        cash_b=round((d["cash"][1][0] + d["inv"][1][0]) / 1e6, 4),
        sales_note=(f"revenue {M(raw['sales_k'])} vs {M(raw['sales_prior_k'])} a year earlier, {M(raw['sales_prev_q_k'])} the quarter before"
                    + (" as restated for the new revenue standard" if q == "Q1 FY19" else "") + f" (a seasonal business){recast}"),
        deferred_note=f"deferred revenue {M(raw['deferred_k'])} ({PERIOD_END[q]})" + (f" vs {M(dp)} a year earlier (the balance sheets)" if dp is not None else "") + seam,
        eps_note=(f"GAAP diluted EPS {E(eq)} vs {E(eq0)}" + (f" ({E(et)} with discontinued operations)" if et != eq else "")),
        shares_note=f"diluted shares {sh / 1000:,.1f}M" + (" (a loss quarter: the basic count)" if eq < 0 else ""),
        debt_note=(f"long-term debt {M(d['debt'][1][0])}" + (f" and short-term debt {M(cur)}" if cur else "")
                   + f", long-term investments {M(d['lti'][1][0])} apart"),
        **({"deferred_not_comparable": True} if dp is None else {}),
        note=" ".join(f"'{quote(R[q], w)}'" for w in WORDS[q]) + f" ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
for q in ("Q4 FY18", "Q4 FY19", "Q4 FY20", "Q4 FY21"):       # the full years (each extends the history from its release until the 10-K)
    path, d, fy = R[q], D[q], 2000 + int(q[-2:])
    c, c0 = d["st"][2], d["st"][3]
    pre, tax = row(path, PRE, 4, d["i"], d["j"]), row(path, ("Income tax provision", "Income tax provision (benefit)"), 4, d["i"], d["j"])
    pk, tk = pre[1][2] * 1000, tax[1][2] * 1000
    eps, shy, yy, basis = d["eps"][1][2], round(d["sh"][1][2] / 1000, 3), f"FY{fy % 100:02d}", ""
    vv = next(v for v in V if v["fy_label"] == yy)
    assert c == IS[fy][fy] and shy == vv["diluted_shares_m"][str(fy)], q
    rows_, more = [pre[0], tax[0]], {}
    if fy == 2018:      # the year on the new revenue standard, with fiscal 2017 restated beside it (Table E of the same release)
        old_eps, old_rev = eps, c["revenue_k"]
        c, c0, pk, tk, eps, basis = NEW[2018]["st"], NEW[2017]["st"], NEW[2018]["pretax_k"], NEW[2018]["tax_k"], NEW[2018]["eps"], ", restated for the new revenue standard"
        rows_ += [RS_ROWS[0], pre18[0], tax18[0], eps18[0]]
        more = dict(restates={"2017": dict(eps_normalized=NEW[2017]["eps"], revenue_usd_b=round(c0["revenue_k"] / 1e6, 6))},
                    restates_note=(f"FY2017 {E(NEW[2017]['eps'])} and revenue {M(c0['revenue_k'])} as the same release restates them for the new revenue standard "
                                   f"({E(FIVE17[0])} and {M(FIVE17[1])} first reported)"))
    assert eps == FIVE[fy][fy]["eps"] and (pk, tk) == STATE[fy] and c["revenue_k"] == FIVE[fy][fy]["revenue_k"], q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = dict(
        fy=fy, fy_label=yy, eps_normalized=eps, eps_total=eps, revenue_usd_b=round(c["revenue_k"] / 1e6, 6), diluted_shares_m=shy,
        normalization_note=f"{yy} GAAP diluted EPS {E(eps)} from the {q} release{basis}" +
                           (f" ({E(old_eps)} and revenue {M(old_rev)} on the earlier standard)" if fy == 2018 else ""),
        op_margin=r2(c["op_income_k"] / c["revenue_k"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_k'])} / revenue {M(c['revenue_k'])} ({q} release{basis})",
        pretax_margin=r2(pk / c["revenue_k"] * 100),
        pretax_margin_note=f"{yy} income before income taxes {M(pk)} / revenue {M(c['revenue_k'])} ({q} release{basis})",
        gross_margin=r2((c["revenue_k"] - c["cost_of_revenue_k"]) / c["revenue_k"] * 100), sales_growth=r1(pct(c0["revenue_k"], c["revenue_k"])),
        tax_rate=round(tk / pk, 3), tax_note=f"{yy} income tax provision {M(tk)} / pre-tax {M(pk)}", rows=rows_, **more)

# ── guides: each release's guidance table, its GAAP columns, and the six 8-Ks between releases that revise it ───────────────────────
LONG = MONTH_END


def cut(path, ln, n=3):
    """The first n cells of a table row, as printed (a word-for-word piece of the row)."""
    return note(path, " | ".join(ln.split(" | ")[:n]))


def table(path):
    L = lines(path)
    i = next(k for k, ln in enumerate(L) if "Range of Estimate | " in ln)
    assert any("In millions" in x for x in L[i - 8:i]), path
    blocks, cur, foot, earlier = {}, None, {}, False
    for k in range(i + 1, min(i + 34, len(L))):
        ln = L[k].strip()
        m = re.match(r"(Three|Twelve) Months (Ending|Ended)( \w+ \d+, \d{4})?$", ln)
        if ln.startswith("Previous Revenue Standard"):      # the Q4 FY18 table repeats the year on the earlier standard, for comparison only
            earlier = True
        f = re.match(r"\[(\w)\] (?:\| )?(.*)", ln)
        if earlier and not f:
            continue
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


GROWTH = {    # the growth rates printed for the same ranges, against the ones computed here (a check, display only)
    "Q2 FY18 release": ("Revenue of $2.785 billion to $2.835 billion, growth of 10 to 12 percent.", 10, 12),
    "Q3 FY18 release": ("Revenue of $940 million to $960 million, growth of 12 to 14 percent.", 12, 14),
    "8-K of 2018-07-18": ("Revenue of $940 million to $960 million, growth of 12 to 14 percent.", 12, 14),
    "Q4 FY18 release": ("Revenue of $955 million to $975 million, growth of 5 to 7 percent.", 5, 7),
    "Q1 FY19 release": ("Revenue of $1.470 billion to $1.490 billion, growth of 10 to 11 percent.", 10, 11),
    "Q2 FY19 release": ("Revenue growth of 10 to 12 percent,", 10, 12), "Q3 FY19 release": ("Revenue growth of 10 to 12 percent,", 10, 12),
    "Q4 FY19 release": ("Revenue of $1.105 billion to $1.125 billion, growth of 9 to 11 percent.", 9, 11),
    "Q1 FY20 release": ("Revenue growth of 11 to 13 percent,", 11, 13), "Q2 FY20 release": ("Revenue growth of 10 to 11 percent,", 10, 11),
    "Q1 FY21 release": ("Revenue growth of approximately 8 to 9 percent.", 8, 9),
    "8-K of 2020-12-07": ("Revenue of $1.935 billion to $1.965 billion, growth of approximately 14 to 16 percent.", 14, 16),
    "Q2 FY21 release": ("Revenue growth of approximately 53 to 55 percent.", 53, 55), "Q3 FY21 release": ("Revenue growth of approximately 26 to 28 percent.", 26, 28),
    "Q4 FY21 release": ("Revenue growth of approximately 36 to 38 percent, including Credit Karma.", 36, 38),
    "Q1 FY22 release": ("Revenue growth of approximately 73 to 74 percent.", 73, 74)}
U_ = lambda d, s: quote(U[d], s)
WITHDRAWN = {"8-K of 2020-05-07": U_("2020-05-07", "The company is also withdrawing its previously provided fiscal 2020 guidance.")}
FY_WORDS = {"8-K of 2021-05-11": U_("2021-05-11", "expects to exceed the high end of its full year total company revenue, GAAP and Non-GAAP operating income, and GAAP and "
                                                  "Non-GAAP earnings per share guidance provided on its fiscal second quarter earnings call on February 23")}
NOTES = {     # documents whose fiscal-year GAAP range holds an item or a basis the text should name
    "8-K of 2018-02-09": ("the EPS range is higher than November's 'due to the impact of the Tax Act' and includes the tax charge of re-measuring deferred taxes, by the "
                          "table's own footnote; no filing gives a range without it, so it is used as published"),
    "Q4 FY18 release": ("the ranges are on the new revenue standard ('" + quote(R["Q4 FY18"], "First quarter and full-year fiscal 2019 guidance are reported under ASC606.")
                        + "'); the same release gives $5.35 to $5.45 on the earlier one, for comparison only"),
    "8-K of 2020-12-07": ("'" + U_("2020-12-07", "This fiscal 2021 guidance includes Credit Karma beginning Dec. 3.") + "' '" +
                          U_("2020-12-07", "Fiscal 2021 GAAP operating income for Intuit includes $343 million for stock-based compensation expense and $174 million for "
                                           "amortization expense associated with the acquisition of Credit Karma.") + "': used as published, as every GAAP range"),
    "Q1 FY22 release": ("the ranges include Mailchimp from November 1, 2021 ('" + quote(R["Q1 FY22"], "growth of approximately 26 to 28 percent, including Mailchimp as of "
                        "Nov. 1 and a full year of Credit Karma") + "'): used as published")}
U_("2018-02-09", "Intuit also adjusted earnings expectations for the full year earnings per share due to the impact of the Tax Act.")
NOTES["8-K of 2018-02-09"] = NOTES["8-K of 2018-02-09"].replace("'due to the impact of the Tax Act'", "('" + U_("2018-02-09", "due to the impact of the Tax Act") + "')")
NO_TABLE = ("Q3 FY20", "Q4 FY20")       # two releases without a guidance table or a forward range (asserted)
for q in NO_TABLE:
    assert not any("Range of Estimate" in x or "The company expects:" in x or "Forward-looking Guidance" in x for x in lines(R[q])), q
    assert not re.search(r"(revenue|per share|income) of \$[\d.,]+ (billion|million)? ?to \$", text(R[q])), q
    next(p for p in PRINTS if p["quarter"] == q)["no_outlook"] = True
GUIDES = []
DOCS = [(REL[q][2], f"{q} release", R[q], REL[q][0], int(q[1]) % 4 + 1, 2000 + int(q[-2:]) + (q[1] == "4")) for q in QUARTERS if q not in NO_TABLE] + \
       [(UPD[d][2], f"8-K of {d}", U[d], UPD[d][0], n, fy) for d, n, fy in (("2018-02-09", 2, 2018), ("2018-07-18", 4, 2018), ("2020-05-07", 3, 2020),
                                                                          ("2020-12-07", 2, 2021), ("2021-02-09", 2, 2021), ("2021-05-11", 3, 2021))]
for pub, dname, path, sid, nn, fy in sorted(DOCS):
    blocks, foot = table(path)
    nq = f"Q{nn} FY{fy % 100:02d}"
    qb = blocks[f"Three Months {LONG[nn]}, {fy - 1 if nn == 1 else fy}"]
    yb = blocks.get(f"Twelve Months July 31, {fy}")
    assert (yb is None) == (dname in WITHDRAWN or dname in FY_WORDS), dname
    lv = nums(qb["rev"])[:2]
    ya = f"Q{nn} FY{fy % 100 - 1:02d}"
    g = dict(fy=fy, published=pub, source=sid, doc=dname, quarter=nq, level_stated=True, level_m=lv, prior_label=ya)
    if fy == 2019:            # the range is on the new revenue standard: the year-ago quarter from the filing that restates it
        prior, psrc, prow = QNEW[ya], RID["Q4 FY18"], QNEW_ROW[ya]
        note(R["Q4 FY18"], prow)
        g["prior_basis"] = f"on the new revenue standard, as the Q4 FY18 release restates it (${own_rev(ya) / 1000:,.1f}M first reported)"
    else:
        prior, psrc, prow = own_rev(ya), RID[ya], (D[ya]["rows"][0] if ya in D else OLD[ya]["rows"]["statement"][0])
        note(R[ya], prow)
    pm = round(prior / 1000, 3)
    g.update(prior_sales_m=pm, prior_source=psrc, prior_row=prow, yoy_pct=[r1((x / pm - 1) * 100) for x in lv])
    g.update(quote=f"{qb['head']}: {cut(path, qb['rev'])}", display=f"{qb['head']}: {cut(path, qb['eps'])}")
    if yb is not None:
        er = yb["eps"]
        ng = [c for c in er.split(" | ") if re.fullmatch(r"\(?\d+\.\d\d\)?", c.strip())][-2:]
        ft = quote(path, foot[re.search(r"\[(\w)( \| )?\]", er).group(1)])
        assert "impairment" not in " ".join(foot.values()) and "discontinued" not in ft, dname
        g.update(rev_guide_m=nums(yb["rev"])[:2], rev_quote=f"{yb['head']}: {cut(path, yb['rev'])}",
                 op_income_guide_m=nums(yb["op"])[:2], op_income_quote=f"{yb['head']}: {cut(path, yb['op'])}",
                 eps_guide=nums(er)[:2], eps_quote=f"{yb['head']}: {cut(path, er)}", eps_guide_note="GAAP diluted EPS, as published",
                 eps_non_gaap=f"non-GAAP {ng[0]} to {ng[1]}", eps_adjustments=ft)
        assert 0 < g["eps_guide"][0] <= g["eps_guide"][1] < float(ng[0]), dname
        if dname in NOTES:
            g["note"] = NOTES[dname]
    if dname in WITHDRAWN:
        g.update(withdrawn=True, withdrawn_quote=WITHDRAWN[dname])
    if dname in FY_WORDS:
        g["fy_words"] = FY_WORDS[dname]
    if dname in GROWTH:
        s, lo, hi = GROWTH[dname]
        assert abs(g["yoy_pct"][0] - lo) <= 0.6 and abs(g["yoy_pct"][1] - hi) <= 0.6, (dname, g["yoy_pct"])
        g["growth_quote"] = quote(path, s)
    GUIDES.append(g)
assert set(GROWTH) | set(WITHDRAWN) | set(FY_WORDS) | {"8-K of 2018-02-09", "8-K of 2021-02-09"} == {x[1] for x in DOCS}

# ── dividends: the quarterly rate each release announces, from its own publication ──────────────────────────────────────────────────
DIVR = {"Q2 FY18": 0.39, "Q3 FY18": 0.39, "Q4 FY18": 0.47, "Q1 FY19": 0.47, "Q2 FY19": 0.47, "Q3 FY19": 0.47, "Q4 FY19": 0.53, "Q1 FY20": 0.53, "Q2 FY20": 0.53,
        "Q3 FY20": 0.53, "Q4 FY20": 0.59, "Q1 FY21": 0.59, "Q2 FY21": 0.59, "Q3 FY21": 0.59, "Q4 FY21": 0.68, "Q1 FY22": 0.68}
DIVS = {}
for q, x in DIVR.items():
    hit = [m for ln in lines(R[q]) for m in re.findall(r"(?:Received board approval for|The board approved) a [^.]*\$\d\.\d\d per share[^$]*?\d{4}", ln, re.I)]
    assert len(hit) == 1 and f"${x:.2f} per share" in hit[0], (q, hit)
    DIVS[q] = (x, hit[0])
assert list(DIVS) == QUARTERS
DIVIDENDS = [dict(published=REL[q][2], source=REL[q][0], quarterly=x, note=f"${x:.2f} a quarter, annualized: '{quote(R[q], s)}' ({q} release)")
             for q, (x, s) in DIVS.items()]

# ── prices printed in the 10-Ks (price_check_intu.py): from the FY2019 10-K on, closing prices only ─────────────────────────────────
PRICES = {}
v = []
for ln in lines(K[2018]):
    if re.match(r"(First|Second|Third|Fourth) quarter \| ", ln) and len(nums(ln.replace("$", ""))) == 2 and len(v) < 8:
        note(K[2018], ln), v.append(nums(ln))
assert len(v) == 8, v
PRICES[KID[2018]] = dict(basis="from 2006-07-07", quarters={f"Q{k % 4 + 1} FY{(2017, 2018)[k // 4]}": v[k] for k in range(8)})
CL = []
for fy, d, c, s in ((2018, "2018-08-24", 216.63, "The closing price of Intuit’s common stock on August 24, 2018 was $216.63."),
                    (2018, "2018-01-31", 167.90, "based on the closing price of $167.90 reported by the Nasdaq Global Select Market on that date"),
                    (2019, "2019-01-31", 215.82, "based on the closing price of $215.82 reported by the Nasdaq Global Select Market on that date"),
                    (2020, "2020-01-31", 280.38, "based on the closing price of $280.38 reported by the Nasdaq Global Select Market on that date"),
                    (2021, "2021-01-29", 361.23, "based on the closing price of $361.23 reported by the Nasdaq Global Select Market on that date"),
                    (2021, "2020-12-02", 355.49, "The fair value of the stock consideration is based on the December 2, 2020 closing price of Intuit common stock of $355.49.")):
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
    assert all("2018-01-01" <= x["published"] <= CUT for x in facts[k][n:]), k
for k in ("sources", "one_off_tests"):
    assert all(facts[k][x] == v for x, v in BASE0[k].items()), k
for k in ("ticker", "company", "cik", "fiscal_calendar", "events", "company_names", "distributions", "splits", "rule_t"):
    assert facts[k] == BASE0[k], k
assert list(facts) == list(BASE0)
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_intu_2018.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: +{len(V)} vintages, +{len(PRINTS)} prints, +{len(GUIDES)} guides, +{len(DIVIDENDS)} dividends; checklist {sum(map(len, CHECKLIST.values()))} strings")
