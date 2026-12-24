#!/usr/bin/env python3
"""
Generate retro/facts/QCOM.json (the 2008-2009 sheet) from Qualcomm Incorporated's own filings (CIK 804328).

    python3 retro/tools/edgar.py index 804328 DIR
    python3 retro/tools/edgar.py fetch 804328 DIR --from 1997-01-01 --to 2006-06-01 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 804328 DIR --from 2006-06-01 --to 2010-02-15 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/qcom/gen_qcom.py DIR            # writes retro/facts/QCOM.json and DIR/checklist_qcom.json
    python3 -I retro/generators/qcom/gen_qcom.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_qcom.json

Every raw figure is read from its own row by label (the row string is kept in the fact sheet and checked word for word against its filing by
verbatim.py), every growth rate, margin, gap and rule-T value is computed here, never typed, and the identities the statements carry are
asserted (total operating expenses, operating income, the five-year data against the statements, each year-ago column against the filing
that first printed it). The guided ranges are typed once and asserted against the numbers of their own table row. Quoted sentences are
asserted present in their own filing. Run with python3 -I: the filings are untrusted input and are only read as text.

Units: $ millions. The 10-Ks to fiscal 2003 print thousands; their figures are divided by 1,000.
A later range extends this sheet with its own generator, appending to what this script writes.
"""
import glob
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "QCOM.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/804328/"


def note(path, s):
    """Record a string that must appear word for word in its own filing."""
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
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:90])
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
    return re.sub(r" ?\((?:Notes? [\w ,]+|\d)\)$", "", ln.split(" | ")[0].strip())


def row(path, labels, n, start=0, end=None):
    """The first row in lines[start:end] whose label is one of `labels` with at least n numeric cells: (row string, [n numbers])."""
    labels = (labels,) if isinstance(labels, str) else labels
    for ln in lines(path)[start:end]:
        if " | " in ln and label(ln) in labels:
            v = nums(ln)
            if len(v) >= n:
                note(path, ln)
                return ln, v[:n]
    raise AssertionError((path, labels, start, end))


def trow(t0, path, lab, n):
    """The same for the plain-text 10-Ks of 1998-2000, in the passage t0 of the filing's text."""
    m = re.search(re.escape(lab) + r"[ .]*((?:\s*\$?\s*(?:\(?[\d,]+\)?|--?)(?=\s)){%d})" % n, t0 + " ")
    assert m, (path, lab)
    s = m.group(0).strip()
    note(path, s)
    return s, [num(x) for x in re.findall(r"\(?[\d,]+\)?|--?", m.group(1))][:n]


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
M = lambda m: f"${m:,.0f}M" if m >= 0 else f"$({-m:,.0f})M"
E = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
Y2 = lambda fy: f"FY{fy % 100:02d}"

# ── sources ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
DAY = "(EDGAR gives the date only)"
AFTER = "(after the close); public before the open of"
TENK = {  # fiscal year: (id, accession, file pattern, published, filed text)
    1998: ("QC1", "0000936392-98-001564", "10-K__1", "1998-11-23", f"filed 1998-11-23 {DAY}"),
    1999: ("QC2", "0000936392-99-001354", "10-K405__1", "1999-11-17", f"filed 1999-11-17 {DAY}"),
    2000: ("QC3", "0000912057-00-047095", "10-K__a2029329z10-k.txt", "2000-11-03", f"filed 2000-11-03 {DAY}"),
    2001: ("QC4", "0000936392-01-500225", "10-K__*.rows.txt", "2001-11-09", f"filed 2001-11-09 {DAY}"),
    2002: ("QC5", "0000936392-02-001489", "10-K__*.rows.txt", "2002-11-27", f"accepted 2002-11-26 17:05 ET {AFTER} 2002-11-27"),
    2003: ("QC6", "0000936392-03-001502", "10-K__*.rows.txt", "2003-11-06", f"accepted 2003-11-05 17:15 ET {AFTER} 2003-11-06"),
    2004: ("QC7", "0000936392-04-000858", "10-K__*.rows.txt", "2004-11-04", f"accepted 2004-11-03 17:24 ET {AFTER} 2004-11-04"),
    2005: ("QC8", "0000936392-05-000362", "10-K__*.rows.txt", "2005-11-03", f"accepted 2005-11-02 17:17 ET {AFTER} 2005-11-03"),
    2006: ("QC9", "0000936392-06-000996", "10-K__*.rows.txt", "2006-11-03", f"accepted 2006-11-02 16:24 ET {AFTER} 2006-11-03"),
    2007: ("QC10", "0000936392-07-000836", "10-K__*.rows.txt", "2007-11-09", f"accepted 2007-11-08 16:03 ET {AFTER} 2007-11-09"),
    2008: ("QC11", "0000936392-08-000707", "10-K__*.rows.txt", "2008-11-07", f"accepted 2008-11-06 16:23 ET {AFTER} 2008-11-07"),
    2009: ("QC12", "0000950123-09-057827", "10-K__*.rows.txt", "2009-11-05", f"accepted 2009-11-04 20:21 ET {AFTER} 2009-11-05"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance in ET)
    "Q3 FY06": ("QC28", "0000936392-06-000708", "2006-07-20", "July 19", "2006-07-19 16:08"),
    "Q4 FY06": ("QC13", "0000936392-06-000995", "2006-11-03", "November 2", "2006-11-02 16:21"),
    "Q1 FY07": ("QC14", "0000936392-07-000045", "2007-01-25", "January 24", "2007-01-24 16:10"),
    "Q2 FY07": ("QC15", "0000936392-07-000326", "2007-04-26", "April 25", "2007-04-25 16:06"),
    "Q3 FY07": ("QC16", "0000936392-07-000601", "2007-07-26", "July 25", "2007-07-25 16:26"),
    "Q4 FY07": ("QC17", "0000936392-07-000837", "2007-11-09", "November 8", "2007-11-08 16:07"),
    "Q1 FY08": ("QC18", "0000936392-08-000070", "2008-01-24", "January 23", "2008-01-23 16:08"),
    "Q2 FY08": ("QC19", "0000936392-08-000287", "2008-04-24", "April 23", "2008-04-23 16:10"),
    "Q3 FY08": ("QC20", "0000936392-08-000470", "2008-07-24", "July 23", "2008-07-23 20:43"),
    "Q4 FY08": ("QC21", "0000936392-08-000705", "2008-11-07", "November 6", "2008-11-06 16:08"),
    "Q1 FY09": ("QC22", "0000936392-09-000031", "2009-01-29", "January 28", "2009-01-28 16:08"),
    "Q2 FY09": ("QC24", "0000950134-09-008414", "2009-04-27", "April 27", "2009-04-27 07:40"),
    "Q3 FY09": ("QC25", "0000950123-09-024347", "2009-07-23", "July 22", "2009-07-22 16:08"),
    "Q4 FY09": ("QC26", "0000950123-09-057673", "2009-11-05", "November 4", "2009-11-04 17:06"),
}
APR = ("QC23", "0000936392-09-000201", "2009-04-23", "2009-04-22 19:30")      # the 8-K that postpones the Q2 FY09 release
AMD_ = ("QC27", "0000950123-09-072780", "2009-12-23", "2009-12-22 17:23")     # the FY2009 10-K/A
QUARTERS = list(REL)
SRC = {}
for fy, (sid, acc, pat, pub, filed) in TENK.items():
    form = "10-K405" if fy == 1999 else "10-K"
    SRC[sid] = dict(published=pub, filed=filed, title=f"Qualcomm Incorporated {form} for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    when = "(before the open); public that day" if q == "Q2 FY09" else f"{AFTER} {pub}"
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET {when}", title=f"Qualcomm {q} earnings release (8-K exhibit 99.1)",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the {q} statement of operations and balance sheet" + ("" if q == "Q3 FY08" or QUARTERS.index(q) < 5 else ", the business outlook"))
SRC[APR[0]] = dict(published=APR[2], filed=f"accepted {APR[3]} ET {AFTER} {APR[2]}", title="Qualcomm 8-K of April 22, 2009: the Q2 FY09 release postponed (exhibit 99.1)",
                   url=f"{EDGAR}{APR[1].replace('-', '')}/{APR[1]}.txt", supports="words on the quarter against the last guided range, no number")
SRC[AMD_[0]] = dict(published=AMD_[2], filed=f"accepted {AMD_[3]} ET {AFTER} {AMD_[2]}", title="Qualcomm Incorporated 10-K/A for fiscal 2009",
                    url=f"{EDGAR}{AMD_[1].replace('-', '')}/{AMD_[1]}.txt", supports="one schedule in interactive data format; no figure of the 10-K changes")
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, pub, filed) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1*.rows.txt") for q, (sid, acc, *_x) in REL.items()}
P_APR = doc(APR[1], "eightk", "EX-99.1*.rows.txt")
P_AMD = doc(AMD_[1], "tenk", "10-K_A__*.rows.txt")
KID = {fy: v[0] for fy, v in TENK.items()}
SNO = lambda s: int(s[2:])
with open(os.path.join(DIR, "allrows.json"), encoding="utf-8") as fh:      # each acceptance time against EDGAR's index (UTC, less 4 or 5 hours)
    IDX = {r[3]: r for r in json.load(fh)}
STAMPS = [(v[1], v[4]) for v in REL.values()] + [(APR[1], APR[3]), (AMD_[1], AMD_[3])] + \
         [(v[1], v[4][9:25]) for v in TENK.values() if v[4].startswith("accepted")]
for acc, e in STAMPS:
    u = next(x for x in IDX[acc] if isinstance(x, str) and re.match(r"\d{4}-\d\d-\d\dT", x))
    assert u[14:16] == e[14:16] and (int(u[11:13]) - int(e[11:13])) % 24 in (4, 5), (acc, u, e)

# ── the statements of operations of the 10-Ks: {10-K fiscal year: {year: figures, "rows"}}, $M ─────────────────────────────────────────
KEYS = {"rev": ("Revenues", "Total revenues"), "cost": ("Cost of equipment and services revenues", "Cost of revenues"),
        "rd": ("Research and development",), "sga": ("Selling, general and administrative",),
        "tot": ("Total operating expenses",), "op": ("Operating income", "Operating income (loss)", "Operating (loss) income")}


def statement(path, n, start, end, scale=1.0):
    """The n columns of a statement of operations: revenues, cost, R&D, SG&A and operating income ($M); operating expenses other than
    these three lines stay in operating income ('other_m')."""
    d = {}
    for k, labs in KEYS.items():
        if k == "rev" and any(ln.strip() == "Revenues:" for ln in lines(path)[start:end]):
            try:
                d[k] = row(path, "Total revenues", n, start, end)
            except AssertionError:       # the FY2002-FY2005 10-Ks print the total without a label
                i = next(j for j in range(start, end) if lines(path)[j].startswith("Licensing and royalty fees | "))
                ln = lines(path)[i + 1]
                v = [num(c) for c in ln.split(" | ")][:n]
                assert len(v) == n
                d[k] = (note(path, ln), v)
        else:
            d[k] = row(path, labs, n, start, end)
    out = []
    for j in range(n):
        g = lambda k: d[k][1][j] / scale
        assert abs(g("rev") - g("tot") - g("op")) < 1.01 / scale + 1e-6, (path, j, "operating income")
        oth = g("tot") - g("cost") - g("rd") - g("sga")
        out.append(dict(sales_m=g("rev"), cost_m=g("cost"), rd_m=g("rd"), sga_m=g("sga"), op_income_m=g("op"), other_m=round(oth, 3)))
    return out, [d[k][0] for k in KEYS]


def find(path, head, need, start=0, span=14):
    """The line of the heading `head` followed within `span` lines by a line starting with `need`."""
    L = lines(path)
    for i in range(start, len(L)):
        if L[i].strip() == head and any(x.strip().startswith(need) for x in L[i:i + span]):
            return i
    raise AssertionError((path, head, need))


IS, ISPOS = {}, {}
for fy in (1999, 2000):       # plain text
    path = K[fy]
    t = text(path)
    i = next(m.start() for m in re.finditer("CONSOLIDATED STATEMENTS OF INCOME", t) if "Research and development" in t[m.start():m.start() + 1500])
    t0 = t[i:i + 4500]
    assert f"{fy} {fy - 1} {fy - 2}" in t0[:330], (fy, t0[:330])
    g = {k: trow(t0, path, lab, 3) for k, lab in (("rev", "Revenues"), ("cost", "Cost of revenues"), ("rd", "Research and development"),
                                                ("sga", "Selling, general and administrative"), ("tot", "Total operating expenses"), ("op", "Operating income"))}
    IS[fy] = {}
    for j, y in enumerate((fy, fy - 1, fy - 2)):
        v = {k: g[k][1][j] / 1000 for k in g}
        assert abs(v["rev"] - v["tot"] - v["op"]) < 0.0015, (fy, y)
        IS[fy][y] = dict(sales_m=v["rev"], cost_m=v["cost"], rd_m=v["rd"], sga_m=v["sga"], op_income_m=v["op"],
                         other_m=round(v["tot"] - v["cost"] - v["rd"] - v["sga"], 3))
    IS[fy]["rows"] = [g[k][0] for k in g]
for fy in range(2001, 2010):
    path = K[fy]
    i = find(path, "CONSOLIDATED STATEMENTS OF OPERATIONS", "Operating expenses:")
    j = next(k for k in range(i, i + 60) if lines(path)[k].startswith("See accompanying notes"))
    out, rows = statement(path, 3, i, j, 1000.0 if fy <= 2003 else 1.0)
    head = " ".join(lines(path)[i:i + 8])
    assert re.search(rf"{fy}\*? \| {fy - 1}\*? \| {fy - 2}\*?", head) or f"{fy}, | " in head or str(fy) in head, (fy, head)
    IS[fy] = {fy - k: out[k] for k in range(3)}
    IS[fy]["rows"], ISPOS[fy] = rows, (i, j)

# ── the five-year summaries: revenues, operating income, diluted EPS from continuing operations ─────────────────────────────────────────
FIVE = {}
CONT = ("Income from continuing operations", "Income (loss) from continuing operations before accounting change", "Income (loss) before accounting change",
        "(Loss) income before accounting change", "Income from continuing operations — diluted", "Net income — diluted")
for fy in range(2001, 2010):
    path = K[fy]
    i = next(k for k, ln in enumerate(lines(path)) if ln.strip() == "Statement of Operations Data:")
    sc = 1000.0 if fy <= 2003 else 1.0
    rv, op = row(path, "Revenues", 5, i, i + 12), row(path, "Operating income", 5, i, i + 12)
    if fy <= 2006:
        d = next(k for k in range(i, i + 40) if lines(path)[k].startswith("Diluted ") and lines(path)[k].rstrip().rstrip(":").count("per common share"))
        ec = row(path, CONT[:4], 5, d, d + 4)
    else:
        try:
            ec = row(path, CONT[4:5], 5, i, i + 16)
        except AssertionError:      # no discontinued operations in any of the five years
            ec = row(path, CONT[5:], 5, i, i + 16)
    FIVE[fy] = {fy - k: dict(eps=ec[1][k], sales_m=rv[1][k] / sc, op_income_m=op[1][k] / sc) for k in range(5)}
    FIVE[fy]["rows"] = [rv[0], op[0], ec[0]]
    for y in (fy, fy - 1, fy - 2):
        assert abs(IS[fy][y]["sales_m"] - FIVE[fy][y]["sales_m"]) < 0.001 and abs(IS[fy][y]["op_income_m"] - FIVE[fy][y]["op_income_m"]) < 0.001, (fy, y)
assert FIVE[2005][2001]["eps"] < 0 and FIVE[2003][2001]["eps"] < 0
for a in (2006, 2007, 2008):         # successive 10-Ks on one share basis restate no year of the history
    for y in range(a - 3, a + 1):
        assert FIVE[a][y]["eps"] == FIVE[a + 1][y]["eps"] and FIVE[a][y]["sales_m"] == FIVE[a + 1][y]["sales_m"], (a, y)
# diluted shares: (row, figure) by fiscal year, from the statements (FY2006 10-K's five-year table for 2002 and 2003)
SHARES = {}
p6 = K[2006]
i6 = next(k for k, ln in enumerate(lines(p6)) if ln.strip() == "Statement of Operations Data:")
sr = row(p6, "Diluted", 5, i6, i6 + 30)
for k, y in enumerate((2006, 2005, 2004, 2003, 2002)):
    SHARES.setdefault(2006, {})[y] = (sr[1][k], sr[0])
for fy in (2007, 2008, 2009):
    s = row(K[fy], "Diluted", 3, *ISPOS[fy])
    for k in range(3):
        SHARES.setdefault(fy, {})[fy - k] = (s[1][k], s[0])
    for y in (fy - 1, fy - 2):
        assert SHARES[fy - 1][y][0] == s[1][fy - y], (fy, y)

# ── the one-off tests (the AAPL FY2002 test and its mirror), fiscal 2002-2009 ───────────────────────────────────────────────────────────
otti02 = row(K[2002], "Other-than-temporary losses on marketable securities and other investments", 3, ISPOS[2002][1])
ni02 = row(K[2002], "Income (loss) before accounting changes", 3, *ISPOS[2002])
gw02 = row(K[2002], "Amortization of goodwill and other acquisition-related intangible assets", 3, *ISPOS[2002])
co04 = row(K[2004], "Income from continuing operations", 3, *ISPOS[2004])
imp04 = row(K[2004], "Asset impairment charges", 3, *ISPOS[2004])
ni = {fy: row(K[fy], ("Net income", "Income from continuing operations"), 3, *ISPOS[fy]) for fy in (2006, 2007, 2008, 2009)}
imp09 = row(K[2009], "Net impairment losses on marketable securities and other investments", 3, ISPOS[2009][1])
TAX07 = quote(R["Q4 FY07"], "Effective tax rate: negative 19 percent, due to a $331 million benefit as a result of completing audits of prior years’ tax returns.")
NOK08 = quote(R["Q4 FY09"], "The fourth quarter of fiscal 2008 results included $560 million in revenues, or $0.20 diluted earnings per share, as a result of the execution of "
                            "license and settlement agreements with Nokia Corporation/Nokia Inc. (Nokia).")
NOK08R = quote(R["Q4 FY08"], "During the fourth quarter of fiscal 2008, we recognized $560 million (attributable to both fiscal 2008 and 2007) in licensing and royalty revenues as a "
                             "result of the execution of the agreements.")
BRC09 = quote(R["Q4 FY09"], "Fiscal 2009 results included a $783 million charge, or $0.45 diluted loss per share, related to a litigation settlement and patent agreement with "
                            "Broadcom Corporation")
KFTC09 = quote(R["Q4 FY09"], "The fourth quarter of fiscal 2009 results included a $230 million charge, or $0.14 diluted loss per share, related to an estimated fine expected to be "
                             "levied by the Korea Fair Trade Commission.")
TAX09 = quote(R["Q4 FY09"], "The fourth quarter of fiscal 2009 GAAP results included a $155 million tax benefit, or $0.09 diluted earnings per share, related to prior years as a "
                            "result of tax audits.")
sh09 = SHARES[2009][2009][0]
e09, items09 = FIVE[2009][2009]["eps"], 0.45 + 0.14 - 0.09
t09 = row(K[2009], "Income tax expense", 3, *ISPOS[2009])
imp_ps = imp09[1][0] * 0.65 / sh09          # the impairments after a 35% tax rate, a share
ONE_OFF = {
    "2001": dict(source=KID[2003], kept=False, verdict="a loss from continuing operations", eps=FIVE[2003][2001]["eps"], rows=[FIVE[2003]["rows"][2]]),
    "2002": dict(source=KID[2002], kept=True, verdict="kept: the listed one-off items are below the year's income",
                 charges_m={"other-than-temporary losses on investments": r1(otti02[1][0] / 1000)}, income_m=r1(ni02[1][0] / 1000),
                 income_continuing_m=co04[1][2], recurring_not_counted_m={"amortization of goodwill and acquired intangibles (fiscal 2000-2002)": r1(gw02[1][0] / 1000)},
                 rows=[otti02[0], ni02[0], gw02[0]]),
    "2003": dict(source=KID[2004], kept=True, verdict="kept: the listed one-off items are below the year's income", charges_m={"asset impairment": imp04[1][1]},
                 income_continuing_m=co04[1][1], rows=[imp04[0], co04[0]]),
    "2007": dict(source=REL["Q4 FY07"][0], kept=True, verdict="kept: the listed benefit is a tenth of the year's income", gains_m={"tax benefit of prior years": 331.0},
                 income_m=ni[2007][1][0], quotes=[TAX07], rows=[ni[2007][0]]),
    "2008": dict(source=REL["Q4 FY08"][0], kept=True, verdict="kept: the listed revenue, before tax, is under a fifth of the year's income",
                 gains_m={"revenue on the Nokia agreements": 560.0}, income_m=ni[2008][1][0], quotes=[NOK08R], rows=[ni[2008][0]]),
    "2009": dict(source=REL["Q4 FY09"][0], kept=True, verdict="kept: reported EPS is more than half the year's EPS without the listed items",
                 charges_m={"Broadcom settlement": 783.0, "Korea Fair Trade Commission fine": 230.0}, gains_m={"tax benefit of prior years": 155.0},
                 income_m=ni[2009][1][0], eps=e09, eps_items=r2(items09), eps_without=r2(e09 + items09), share_pct=r1(e09 / (e09 + items09) * 100),
                 impairments_m=imp09[1][0], impairments_other_years_m=imp09[1][1:3],
                 with_impairments=dict(note="counting the investment impairments too, which recur in every year of the history, after a 35% tax rate",
                                       eps_without=r2(e09 + items09 + imp_ps), share_pct=r1(e09 / (e09 + items09 + imp_ps) * 100)),
                 quotes=[BRC09, KFTC09, TAX09], rows=[ni[2009][0], imp09[0]]),
}
assert ONE_OFF["2002"]["charges_m"]["other-than-temporary losses on investments"] < ONE_OFF["2002"]["income_m"] < co04[1][2]
assert 783 + 230 < ni[2009][1][0] and ONE_OFF["2009"]["share_pct"] > 50 and ONE_OFF["2009"]["with_impairments"]["share_pct"] > 50
EXCLUDED = {"2001": (f"a loss from continuing operations, {E(FIVE[2003][2001]['eps'])} a diluted share before the 2004 split (the FY2003 10-K); it takes the years "
                     "before it (the PFE 2003 and MU FY2003 rule)")}

# ── rule T: annual changes over fiscal 1998-2007, each from the latest 10-K published by 2008-01-04 that reports the lines for both years ──
RT5 = {y: min(max(y + 3, 2001), 2007) for y in range(1998, 2008)}        # revenue and operating income: the five-year data
RT3 = {y: min(y + 1, 2007) for y in range(1998, 2008)}                   # cost of revenues, R&D and SG&A: the statements


def inventories(fy):
    """Inventories at the fiscal year end and the year before ($M), from the fiscal year's own balance sheet."""
    path = K[fy]
    if fy <= 2000:
        t = text(path)
        i = next(m.start() for m in re.finditer("CONSOLIDATED BALANCE SHEETS", t) if "Inventories, net" in t[m.start():m.start() + 2500])
        assert f"{fy} {fy - 1}" in t[i:i + 500]
        s, v = trow(t[i:i + 3000], path, "Inventories, net", 2)
        return [v[1] / 1000, v[0] / 1000], s
    i = find(path, "CONSOLIDATED BALANCE SHEETS", "Cash and cash equivalents", span=16)
    s, v = row(path, ("Inventories, net", "Inventories"), 2, i, i + 25)
    sc = 1000.0 if fy <= 2003 else 1.0
    return [v[1] / sc, v[0] / sc], s


RULE_T = {k: {"values": {}, "raw": {}} for k in ("revenue", "gross_margin", "opex_gap", "inventory_gap", "op_margin")}
for y in range(1998, 2008):
    f5, st, s5, s3 = FIVE[RT5[y]], IS[RT3[y]], KID[RT5[y]], KID[RT3[y]]
    a, b = st[y - 1], st[y]
    five = [f5[y - 1]["sales_m"], f5[y]["sales_m"]]
    opi = [f5[y - 1]["op_income_m"], f5[y]["op_income_m"]]
    s = [a["sales_m"], b["sales_m"]]
    gp = [round(a["sales_m"] - a["cost_m"], 3), round(b["sales_m"] - b["cost_m"], 3)]
    ox = [round(a["rd_m"] + a["sga_m"], 3), round(b["rd_m"] + b["sga_m"], 3)]
    RULE_T["revenue"]["raw"][str(y)] = dict(source=s5, sales_m=five, rows=f5["rows"][:1])
    RULE_T["revenue"]["values"][str(y)] = r2(pct(*five))
    RULE_T["op_margin"]["raw"][str(y)] = dict(source=s5, op_income_m=opi, sales_m=five, rows=f5["rows"][:2])
    RULE_T["op_margin"]["values"][str(y)] = r1((opi[1] / five[1] - opi[0] / five[0]) * 10000)
    RULE_T["gross_margin"]["raw"][str(y)] = dict(source=s3, gross_profit_m=gp, sales_m=s, rows=st["rows"][:2])
    RULE_T["gross_margin"]["values"][str(y)] = r1((gp[1] / s[1] - gp[0] / s[0]) * 10000)
    RULE_T["opex_gap"]["raw"][str(y)] = dict(source=s3, opex_m=ox, sales_m=s, rows=st["rows"][2:4])
    RULE_T["opex_gap"]["values"][str(y)] = r2(pct(*ox) - pct(*s))
    iv, irow = inventories(y)
    own = IS[y] if y in IS else IS[1999]       # the year's own 10-K; fiscal 1997 and 1998 revenues as the FY1999 10-K405 prints them
    os_ = [own[y - 1]["sales_m"], own[y]["sales_m"]]
    RULE_T["inventory_gap"]["raw"][str(y)] = dict(source=KID[y], sales_source=KID[y] if y in IS else KID[1999], inventory_m=iv, sales_m=os_, rows=[irow])
    RULE_T["inventory_gap"]["values"][str(y)] = r2(pct(*iv) - pct(*os_))
UNITS = {"revenue": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "inventory_gap": (1, True), "op_margin": (10, False)}
MEASURE = {"revenue": "revenue growth, %", "gross_margin": "gross margin change, bp (revenues less cost of equipment and services revenues)",
           "opex_gap": "growth of R&D plus SG&A less revenue growth, pp", "inventory_gap": "growth of year-end inventories less revenue growth, pp",
           "op_margin": "operating margin change, bp"}
for k, (unit, lower) in UNITS.items():
    v = sorted(RULE_T[k]["values"].values())
    assert len(v) == 10
    med = (v[4] + v[5]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RULE_T[k].update(measure=MEASURE[k], unit=unit, lower_is_better=lower, thresholds=dict(BEAR=rr(worst + (worst - med)), BASE=rr(worst), BULL=rr(med), XBULL=rr(best)))
RULE_T["_doc"] = ("Rule T (the ACN and CRM rule): each signal's thresholds from its annual values over fiscal 1998-2007, the decade of the FY2007 10-K, the latest annual "
                  "history public on 2008-01-04: XBULL the best year, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst (lower is better for "
                  "the two gaps), rounded half up to whole percent or points and to 10 bp. Each change comes from the latest 10-K published by then that reports the lines "
                  "for both years; years out of the EPS history keep their operating values; charges and seams stay as published (the infrastructure and handset "
                  "businesses sold in 1999 and 2000, the asset impairments of 2001, the Vésper operations discontinued in fiscal 2004, share-based compensation from fiscal 2006)")

# ── vintages ────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {
    2007: "We design, manufacture, have manufactured on our behalf and market digital wireless telecommunications products and services based on our CDMA technology and other "
          "technologies. We derive revenue principally from sales of integrated circuit products, from license fees and royalties for use of our intellectual property, from "
          "services and related hardware sales and from software development and licensing and related services.",
    2008: "We design, manufacture, have manufactured on our behalf and market digital wireless telecommunications products and services based on our CDMA technology and other "
          "technologies. We derive revenues principally from sales of integrated circuit products, license fees and royalties for use of our intellectual property, messaging and "
          "other services and related hardware sales, software development and licensing and related services, software hosting services and services related to delivery of "
          "multimedia content."}
OPEN[2009] = ("We design, manufacture, have manufactured on our behalf and market digital wireless telecommunications products and services based on our CDMA technology and other "
              "technologies.")          # its next sentence is cut by a page break in the filing
COMP = {2007: "The markets in which our QCT segment operates are intensely competitive.", 2008: "The markets in which our QCT segment operates are intensely competitive.",
        2009: "The market in which our QCT segment operates is intensely competitive."}
CUST = {2007: "three", 2008: "two", 2009: "four"}
LICS = "We derive a significant portion of our royalty revenues in our QTL segment from a limited number of licensees"
IPR = "The enforcement and protection of our intellectual property rights may be expensive and could divert our valuable resources."
LISTING = {2007: "Our common stock is traded on the NASDAQ Stock Market under the symbol “QCOM.”",
           2008: "Our common stock is traded on the NASDAQ Global Select Market under the symbol “QCOM.”"}
LISTING[2009] = LISTING[2008]
MSM = {2007: "We shipped approximately 253 million Mobile Station Modem (MSM) integrated circuits for CDMA-based wireless devices and data modules, an increase of 22%",
       2008: "We shipped approximately 336 million Mobile Station Modem (MSM) integrated circuits for CDMA-based wireless devices, an increase of 33%",
       2009: "We shipped approximately 317 million Mobile Station Modem (MSM) integrated circuits for CDMA-based wireless devices, a decrease of 6%"}
DIVS = {2007: (0.14, "On March 13, 2007, we announced an increase in our quarterly dividend from $0.12 to $0.14 per share of common stock."),
        2008: (0.16, "On March 11, 2008, we announced an increase in our quarterly dividend from $0.14 to $0.16 per share of common stock."),
        2009: (0.17, "On March 3, 2009, we announced an increase in our quarterly dividend from $0.16 to $0.17 per share of common stock.")}
SEGN = {"QCT": "QCT (chips)", "QTL": "QTL (licensing)", "QWI": "QWI (wireless & internet)", "QSI": "QSI (strategic initiatives)"}
WEEKS = {2007: 53, 2008: 52, 2009: 52}


def segments(fy):
    """Segment revenues of the year and the year before, from the 10-K's segment note."""
    path = K[fy]
    L = lines(path)
    i = next(k for k, ln in enumerate(L) if re.match(r"QCT ?\*? \| QTL ?\*? \| QWI ?\*? \| QSI \| ", ln) and L[k + 1].strip() == str(fy))
    v = []
    for y in (fy, fy - 1):
        k = next(x for x in range(i, i + 12) if L[x].strip() == str(y))
        assert L[k + 1].startswith("Revenues | ")
        note(path, L[k + 1])
        v.append((L[k + 1], nums(L[k + 1])))
        assert abs(sum(v[-1][1][:5]) - v[-1][1][5]) < 1.01 and v[-1][1][5] == IS[fy][y]["sales_m"], (fy, y, v[-1])
    c, p = v[0][1], v[1][1]
    g = [[SEGN[n], round(c[k] / 1000, 4), r1(pct(p[k], c[k])) if p[k] else None] for k, n in enumerate(SEGN)]
    return g, c[4], [f"{y}: {x[0]}" for y, x in zip((fy, fy - 1), v)]


V = []
for fy in (2007, 2008, 2009):
    path = K[fy]
    for s in (OPEN[fy], COMP[fy], LICS, IPR, LISTING[fy], MSM[fy]):
        quote(path, s)
    cust = quote(path, f"We derive a significant portion of our QCT segment revenues from {CUST[fy]} major customers.")
    quote(path, DIVS[fy][1])
    assert "cyclic" not in text(path).lower(), fy
    eps, es, ep, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}
    for y in range(2002, fy + 1):
        f5 = min(y + 4, fy)                    # the latest five-year summary public that reports the year
        eps[str(y)], es[str(y)], ep[str(y)] = FIVE[f5][y]["eps"], KID[f5], TENK[f5][3]
        rev[str(y)], rs[str(y)] = round(FIVE[f5][y]["sales_m"] / 1000, 6), KID[f5]
        fs = 2006 if y <= 2004 else min(y + 2, fy)
        sh[str(y)], ss[str(y)] = SHARES[fs][y][0], KID[fs]
    st = IS[fy][fy]
    pre, tax = row(path, "Income before income taxes", 3, *ISPOS[fy]), row(path, "Income tax expense", 3, *ISPOS[fy])
    groups, rec, seg_rows = segments(fy)
    cfo = row(path, "Net cash provided by operating activities", 3, ISPOS[fy][1])
    capx = row(path, "Capital expenditures", 3, ISPOS[fy][1])
    rep = row(path, "Repurchase and retirement of common stock", 3, ISPOS[fy][1])
    i5 = next(k for k, ln in enumerate(lines(path)) if ln.strip() == "Statement of Operations Data:")
    lease = row(path, ("Long-term debt", "Capital lease obligations", "Capital lease obligations(2)"), 5, i5, i5 + 30)
    gp = st["sales_m"] - st["cost_m"]
    yy = Y2(fy)
    V.append(dict(
        published=TENK[fy][3], published_note=f"FY{fy} 10-K",
        sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values(), KID[2003]} - {KID[fy]}, key=SNO),
        fy_label=yy, company="QUALCOMM Incorporated", exchange="Nasdaq", fiscal_year="ends on the last Sunday in September", weeks=WEEKS[fy], kind="DURABLE",
        why=(f"'{OPEN[fy]}' Chips: '{COMP[fy]}' '{cust}' Licensing: '{LICS}'; '{IPR}' '{MSM[fy]}' (FY{fy} 10-K); DURABLE: the 10-K does not call the business "
             "cyclical (the word does not appear in it)"),
        business_line="CDMA chipsets for wireless devices (QCT), patent licences and royalties (QTL), wireless and internet services (QWI), strategic investments (QSI)",
        eps_normalized=eps, eps_sources=es, eps_published=ep, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh, shares_sources=ss,
        pe_window_start="2001-10-01", eps_first_excluded=EXCLUDED,
        normalization=(f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (the five-year data of the FY{fy} 10-K for "
                       f"{max(fy - 4, 2002)}-{fy}, earlier years from the 10-Ks before it); FY2001, a loss, is excluded and takes the years before it, so the history and the "
                       "P/E window start with FY2002; the company's pro forma figures also leave out share-based compensation, which recurs, and its strategic investments "
                       "segment, so GAAP stands (the AVGO, NVDA and MU rule); share-based compensation is in the GAAP figures from FY2006"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_m"] / st["sales_m"] * 100), prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_m'])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pre[1][0] / st["sales_m"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income before income taxes {M(pre[1][0])} / revenues {M(st['sales_m'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["sales_m"] * 100), prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["sales_m"], st["sales_m"])),
        tax_rate=round(-tax[1][0] / pre[1][0], 3), tax_note=f"{yy} income tax expense {M(-tax[1][0])} / pre-tax {M(pre[1][0])} (FY{fy} 10-K)",
        fcf_b=round((cfo[1][0] + capx[1][0]) / 1000, 3), fcf_label=yy, fcf_note=f"operating cash flow {M(cfo[1][0])} less capital expenditures {M(-capx[1][0])}",
        debt_note=f"no borrowings but capital leases of {M(lease[1][0])} (FY{fy} 10-K)",
        dividend_annual=round(DIVS[fy][0] * 4, 4), dividend_note=f"${DIVS[fy][0]:.2f} a quarter: '{DIVS[fy][1]}' (FY{fy} 10-K)",
        groups=groups, groups_basis=f"{yy} segment revenues (FY{fy} 10-K), reconciling items of {M(rec)} left out",
        cash_return_text=f"repurchases ${-rep[1][0] / 1000:.2f}B in {yy}; dividend ${DIVS[fy][0]:.2f} a quarter as of the {yy} 10-K",
        rows=dict(five_year=FIVE[fy]["rows"], statement=IS[fy]["rows"], shares=SHARES[fy][fy][1], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0],
                  repurchases=rep[0], leases=lease[0]),
        listing_quote=LISTING[fy]))

# ── quarters: the statements of operations and balance sheets of the releases ─────────────────────────────────────────────────────────────
D = {}
for q in QUARTERS:
    path = R[q]
    L = lines(path)
    n = int(q[1])
    cols = 2 if n == 1 else 4
    i = max(k for k, ln in enumerate(L) if ln.strip() in ("CONSOLIDATED STATEMENTS OF OPERATIONS", "CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS")
            and any(x.startswith("Three Months Ended") for x in L[k:k + 6]) and any(x.startswith("Total operating expenses | ") for x in L[k:k + 24]))
    j = i + 36
    st, rows = statement(path, cols, i, j)
    e, s = row(path, "Diluted earnings per common share", cols, i, j) if q != "Q2 FY09" else row(
        path, ("Diluted (loss) earnings per common share", "Diluted earnings (loss) per common share"), cols, i, j), row(path, "Diluted", cols, i, j)
    b = max(k for k, ln in enumerate(L) if ln.strip() in ("CONSOLIDATED BALANCE SHEETS", "CONDENSED CONSOLIDATED BALANCE SHEETS"))
    inv = row(path, "Inventories", 2, b, b + 20)
    ms = [ln for ln in L[b:b + 24] if ln.startswith("Marketable securities | ")]
    ca = row(path, "Cash and cash equivalents", 2, b, b + 14)
    assert len(ms) == 2, q
    dates = [x for x in L[i:i + 8] if re.search(r"(December|March|April|June|July|September) \d+, \|", x)][0]
    yrs = next(x for x in L[i:i + 9] if re.match(r"\d{4} \| \d{4}", x))
    md = re.match(r"(\w+) (\d+),", dates)
    end = f"{yrs[:4]}-{ {'December': 12, 'March': 3, 'April': 4, 'June': 6, 'July': 7, 'September': 9}[md.group(1)]:02d}-{int(md.group(2)):02d}"
    D[q] = dict(st=st, rows=rows, eps=e, sh=s, inv=inv, cash=ca, ms=[note(path, x) for x in ms], cash_m=ca[1][0] + sum(nums(x)[0] for x in ms), i=i, j=j, end=end)
YEAR_AGO = {q: f"{q[:2]} FY{int(q[-2:]) - 1:02d}" for q in QUARTERS}
for q in QUARTERS[4:]:       # each release's year-ago column is the year-ago release's own: no quarter of the sheet is restated
    a, own = D[q]["st"][1], D[YEAR_AGO[q]]["st"][0]
    assert all(abs(a[k] - own[k]) < 0.5 for k in ("sales_m", "op_income_m", "cost_m", "rd_m", "sga_m")), (q, a, own)
NEXT_MONTH = {1: "April", 2: "July", 3: "November", 4: "January"}


def segment_text(q):
    """The first segment table of the release (the quarter's own): segment revenues and earnings before taxes."""
    L = lines(R[q])
    i = next(k for k, ln in enumerate(L) if ln.startswith("Segments | QCT | QTL | QWI | "))
    rv = next(x for x in L[i:i + 5] if x.startswith("Revenues | "))
    eb = next(x for x in L[i:i + 12] if x.startswith("EBT | "))
    note(R[q], rv), note(R[q], eb)
    a, b = nums(rv), nums(eb)
    assert a[-1] == D[q]["st"][0]["sales_m"], (q, rv)
    return (f"segments: chips (QCT) revenue {M(a[0])}, earnings before taxes {M(b[0])}; licensing (QTL) {M(a[1])}, {M(b[1])}; wireless and internet (QWI) {M(a[2])}, {M(b[2])}",
            [rv, eb])


WORDS = {
    "Q3 FY07": [("Our record revenue and earnings this quarter reflect continued worldwide demand for innovative third- generation devices and services.",)],
    "Q4 FY07": [("We are engaged in multiple disputes with Nokia Corp., including arbitration over Nokia’s obligation to pay royalties for the use of certain of our patents.",),
                (TAX07,)],
    "Q1 FY08": [("As a result, under generally accepted accounting principles, we are not recording royalty revenue attributable to Nokia’s sales after April 9, 2007 until an "
                 "arbitrator (or court) awards damages or the disputes are otherwise resolved by agreement with Nokia.",),
                ("On December 31, 2007, the Federal District Court in Santa Ana, California issued an injunction as to certain of our products, while enjoining but mandating a "
                 "limited license with respect to other products.",)],
    "Q2 FY08": [("During the second quarter of 2008, we entered into an agreement with Nokia Corp. to consolidate the arbitration we had filed against Nokia into the pre-existing "
                 "litigation in Delaware originally filed by Nokia.",),
                ("In March 2008, the parties resolved the dispute as to both past and future sales.",)],
    "Q3 FY08": [("I am also pleased to announce that we have reached a settlement agreement with Nokia that resolves all litigation between the companies",)],
    "Q4 FY08": [(NOK08R,)],
    "Q1 FY09": [("The continuing global financial crisis and the resulting slowdown in the worldwide economy is causing contraction in the CDMA-based channel inventory, resulting in "
                 "lower demand for CDMA-based MSM integrated circuits, adversely affecting our revenues and operating results.",)],
    "Q2 FY09": [("The second quarter of fiscal 2009 operating expenses included a $748 million litigation settlement charge related to a settlement and patent agreement with Broadcom.",)],
    "Q3 FY09": [("We are also anticipating that the KFTC will impose a fine and, while we cannot estimate the amount or a reasonable range of potential loss, we expect it will be "
                 "substantial and could have a material impact on our results of operations.",)],
    "Q4 FY09": [(KFTC09,), (BRC09,)],
}
PRINTS = []
for q in QUARTERS[4:]:
    d, ya = D[q], D[YEAR_AGO[q]]
    prev_q = QUARTERS[QUARTERS.index(q) - 1]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    c, p0 = d["st"][0], d["st"][1]
    if n == 4:       # the Q4 release's balance sheet prints the prior fiscal year end beside it
        ip, ips, ipr = d["inv"][1][1], sid, d["inv"][0]
        assert ip == ya["inv"][1][0], q
    else:            # the year-ago quarter end from the year-ago release's own balance sheet
        ip, ips, ipr = ya["inv"][1][0], REL[YEAR_AGO[q]][0], ya["inv"][0]
    raw = dict(sales_m=c["sales_m"], sales_prior_m=p0["sales_m"], sales_prev_q_m=D[prev_q]["st"][0]["sales_m"],
               gross_profit_m=c["sales_m"] - c["cost_m"], gross_profit_prior_m=p0["sales_m"] - p0["cost_m"], opex_m=c["rd_m"] + c["sga_m"],
               opex_prior_m=p0["rd_m"] + p0["sga_m"], op_income_m=c["op_income_m"], op_income_prior_m=p0["op_income_m"],
               inventory_m=d["inv"][1][0], inventory_prior_m=ip)
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    sg, ox, ig = pct(raw["sales_prior_m"], raw["sales_m"]), pct(raw["opex_prior_m"], raw["opex_m"]), pct(raw["inventory_prior_m"], raw["inventory_m"])
    segt, segr = segment_text(q)
    w = " ".join(f"'{quote(R[q], x[0])}'" for x in WORDS[q])
    oth = c["other_m"]
    PRINTS.append(dict(
        quarter=q, fy=fy, q=n, published=pub, source=sid, release=day,
        release_time=(f"before the open on {day}: 8-K accepted {acc_t} ET; public that day" if q == "Q2 FY09" else
                      f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}"),
        period_end=d["end"], raw=raw,
        rows=dict(statement=d["rows"], eps=d["eps"][0], shares=d["sh"][0], inventories=d["inv"][0], cash=d["cash"][0], marketable=d["ms"], segments=segr),
        inventory_prior_row={"source": ips, "row": ipr}, sales_prev_q_row={"source": REL[prev_q][0], "row": D[prev_q]["rows"][0]},
        extra_sources=sorted({REL[prev_q][0], ips} - {sid}, key=SNO),
        sales_b=round(raw["sales_m"] / 1000, 4), sales_pct=r1(sg), seq_pct=r1(pct(raw["sales_prev_q_m"], raw["sales_m"])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), inventory_b=round(raw["inventory_m"] / 1000, 4), inventory_pct=r1(ig), inventory_gap_pp=r1(ig - sg),
        eps_q=d["eps"][1][0], eps_q_prior=d["eps"][1][1], diluted_shares_m=d["sh"][1][0], cash_b=round(d["cash_m"] / 1000, 4),
        sales_note=f"revenues {M(raw['sales_m'])} vs {M(raw['sales_prior_m'])} a year earlier, {M(raw['sales_prev_q_m'])} the quarter before; {segt}",
        inventory_note=f"inventories {M(raw['inventory_m'])} ({d['end']}) vs {M(ip)} a year earlier",
        eps_note=f"GAAP diluted EPS {E(d['eps'][1][0])} vs {E(d['eps'][1][1])}"
                 + (f"; operating income is after {M(oth)} of other operating expenses, as published" if oth > 1 else ""),
        shares_note=f"diluted shares {d['sh'][1][0]:,.0f}M" + (" (a loss quarter: the basic count)" if d["eps"][1][0] < 0 else ""),
        note=f"{w} ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))
assert [p["period_end"] for p in PRINTS] == ["2007-07-01", "2007-09-30", "2007-12-30", "2008-03-30", "2008-06-29", "2008-09-28", "2008-12-28", "2009-03-29", "2009-06-28", "2009-09-27"]
for q, fy in (("Q4 FY07", 2007), ("Q4 FY08", 2008), ("Q4 FY09", 2009)):      # the Q4 prints' full years: the 10-K of the same evening carries them too
    path, d, yy = R[q], D[q], Y2(fy)
    c, c0 = d["st"][2], d["st"][3]
    pre = row(path, "Income before income taxes", 4, d["i"], d["j"])
    tax = row(path, ("Income tax (expense) benefit", "Income tax benefit (expense)", "Income tax expense"), 4, d["i"], d["j"])
    eps, shy = d["eps"][1][2], d["sh"][1][2]
    v = V[fy - 2007]
    assert eps == v["eps_normalized"][str(fy)] and shy == v["diluted_shares_m"][str(fy)] and c["sales_m"] == IS[fy][fy]["sales_m"] and TENK[fy][3] == REL[q][2], q
    fa = dict(fy=fy, fy_label=yy, eps_normalized=eps, revenue_usd_b=round(c["sales_m"] / 1000, 6), diluted_shares_m=shy,
              normalization_note=f"{yy} GAAP diluted EPS {E(eps)} from the {q} release",
              op_margin=r2(c["op_income_m"] / c["sales_m"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_m'])} / revenues {M(c['sales_m'])} ({q} release)",
              pretax_margin=r2(pre[1][2] / c["sales_m"] * 100), pretax_margin_note=f"{yy} income before income taxes {M(pre[1][2])} / revenues {M(c['sales_m'])} ({q} release)",
              gross_margin=r2((c["sales_m"] - c["cost_m"]) / c["sales_m"] * 100), sales_growth=r1(pct(c0["sales_m"], c["sales_m"])),
              tax_rate=round(-tax[1][2] / pre[1][2], 3), tax_note=f"{yy} income tax expense {M(-tax[1][2])} / pre-tax {M(pre[1][2])}", rows=[pre[0], tax[0]])
    assert (fa["op_margin"], fa["pretax_margin"], fa["tax_rate"]) == (v["prev_fy_op_margin"], v["prev_fy_pretax_margin"], v["tax_rate"]), q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = fa

# ── guides: the GAAP rows of each release's 'Business Outlook Summary' ───────────────────────────────────────────────────────────────────
ORD = {1: "FIRST", 2: "SECOND", 3: "THIRD", 4: "FOURTH"}
GTAB = {  # release: next quarter's revenue ($B), its EPS or operating income; the year's revenue, EPS, operating income
    "Q4 FY07": ((2.3, 2.4), ("eps", 0.42, 0.44), (9.5, 9.9), (1.68, 1.74), None),
    "Q1 FY08": ((2.4, 2.5), ("eps", 0.42, 0.44), (9.6, 10.0), (1.67, 1.73), None),
    "Q2 FY08": ((2.5, 2.7), ("eps", 0.41, 0.43), (10.0, 10.4), (1.71, 1.76), None),
    "Q4 FY08": ((2.3, 2.5), ("eps", 0.35, 0.39), (10.2, 10.8), (1.61, 1.71), None),
    "Q1 FY09": ((2.25, 2.45), ("op", 0.50, 0.60), (9.3, 9.8), None, (2.2, 2.5)),
    "Q2 FY09": ((2.40, 2.60), ("op", 0.55, 0.65), (9.85, 10.25), None, (1.95, 2.15)),
    "Q3 FY09": ((2.55, 2.75), ("op", 0.70, 0.80), (10.25, 10.45), None, (2.34, 2.44)),
    "Q4 FY09": ((2.55, 2.75), ("eps", 0.41, 0.45), (10.50, 11.30), (1.56, 1.76), (2.80, 3.30)),
}
EPSL, OPL = ("Diluted earnings per share (EPS)", "Diluted EPS"), ("Operating income",)


def grow(path, labs, a, b, want):
    """The guided range at the end of a GAAP row of the outlook table (the current guidance is the last column)."""
    ln = next(x for x in lines(path)[a:b] if x.split(" | ")[0].strip() in labs)
    f = [float(x) for x in re.findall(r"\d+\.\d+", ln)]
    assert tuple(f[-2:]) == tuple(want), (path, ln, want)
    return note(path, ln)


GUIDES = []
for q in QUARTERS[5:]:        # the Q3 FY07 release's outlook was superseded before 2008-01-04
    path, L = R[q], lines(R[q])
    n, fy0 = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    if q not in GTAB:
        assert "Business Outlook" not in L and "SECOND FISCAL QUARTER" not in L, q
        p = next(x for x in PRINTS if x["quarter"] == q)
        p["no_outlook"] = True
        p["no_outlook_quote"] = quote(path, "I look forward to providing our updated guidance tomorrow morning.")
        continue
    nn, fy = n % 4 + 1, fy0 + (1 if n == 4 else 0)
    nq = f"Q{nn} FY{fy % 100:02d}"
    rq, nx, ry, ey, oy = GTAB[q]
    a = next(k for k, ln in enumerate(L) if ln.strip() == f"{ORD[nn]} FISCAL QUARTER")
    b = next(k for k in range(a, a + 60) if L[k].strip() == "FISCAL YEAR")
    z = next(k for k in range(b, b + 60) if L[k].startswith("Metrics"))
    ga = next(k for k in range(a, b) if L[k].strip() in ("Total Qualcomm (GAAP)", "GAAP"))
    gb = next(k for k in range(b, z) if L[k].strip() in ("Total Qualcomm (GAAP)", "GAAP"))
    hq, hy = note(path, L[a].strip()), note(path, L[b].strip())
    rr = grow(path, ("Revenues",), ga, b, rq)
    lv = [round(x * 1000, 3) for x in rq]
    ya = f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}"
    prior = D[ya]["st"][0]["sales_m"]
    sub = grow(path, EPSL if nx[0] == "eps" else OPL, ga, b, nx[1:])
    msm = next(x for x in L[a:b] if x.startswith("MSM shipments | "))
    note(path, msm)
    g = dict(fy=fy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=lv, prior_label=ya, prior_sales_m=prior, prior_source=REL[ya][0],
             prior_row=D[ya]["rows"][0], yoy_pct=[r1((x / prior - 1) * 100) for x in lv], quote=f"{hq}, GAAP: {rr}", display=f"{hq}, GAAP: {sub}; {msm}",
             rev_guide_m=[round(x * 1000, 3) for x in ry], rev_quote=f"{hy}, GAAP: {grow(path, ('Revenues',), gb, z, ry)}")
    gyoy = next(x for x in L[ga:b] if x.startswith("Year-over-year change | "))
    g["growth_quote"] = note(path, gyoy)
    st_ = [int(x) for x in re.findall(r"\d+", gyoy)]
    assert sorted(abs(x) for x in g["yoy_pct"]) and all(min(abs(abs(x) - y) for x in g["yoy_pct"]) <= 0.65 for y in st_), (q, g["yoy_pct"], gyoy)
    if ey:
        pf = next(x for x in L[b:gb] if x.split(" | ")[0].strip() in EPSL)
        g.update(eps_guide=list(ey), eps_quote=f"{hy}, GAAP: {grow(path, EPSL, gb, z, ey)}", eps_guide_note="GAAP diluted EPS, as published",
                 eps_non_gaap=f"pro forma: '{note(path, pf)}'")
        g["eps_adjustments"] = quote(path, "Pro forma results exclude the Qualcomm Strategic Initiatives (QSI) segment, certain estimated share-based compensation, certain tax items "
                                           "related to prior years and acquired in-process research and development (R&D) expense.")
    else:
        g["eps_suspended"] = quote(path, "while we are providing revenue, operating income and our other standard guidance, we are not providing earnings per share guidance.")
    if oy:
        g.update(op_income_guide_m=[round(x * 1000, 3) for x in oy], op_income_quote=f"{hy}, GAAP: {grow(path, OPL, gb, z, oy)}")
    if q == "Q1 FY08":
        pr = next(x for x in L[gb:z] if x.split(" | ")[0].strip() in EPSL)
        assert "1.66-$1.72" in pr
        g["note"] = (f"the same row's 'Prior Guidance' column gives $1.66-$1.72, where the Q4 FY07 release gave $1.68-$1.74: no filing in between prints that range, so it is not carried "
                     "back (the ACN rule on assumptions stated only later)")
    if fy == 2008:
        g["note"] = (g["note"] + "; " if g.get("note") else "") + "the year's ranges leave out the royalties the company says Nokia owes it for sales after April 9, 2007"
        quote(path, "We have excluded from our fiscal 2008 revenue and earnings guidance our estimate of royalties which we believe Nokia is required to report and pay to us")
    if q == "Q3 FY09":
        g["note"] = "the outlook leaves out any fine by the Korea Fair Trade Commission"
        quote(path, "our outlook does not include provisions for the consequences of injunctions, damages or fines related to any pending legal matters.")
    GUIDES.append(g)
GUIDES.append(dict(fy=2009, published=APR[2], source=APR[0], doc="8-K of April 22, 2009",
                   fy_words=quote(P_APR, "Revenue and operating income for the second quarter of fiscal 2009, excluding the potential impact of the Broadcom agreement, met or exceeded prior "
                                         "guidance.")))
GUIDES.sort(key=lambda g: g["published"])
g9 = next(g for g in GUIDES if g.get("quarter") == "Q4 FY09")
g9["note"] += "; the year-ago quarter holds the $560M of revenues on the Nokia agreements, as published"

# ── dividends: each new quarterly rate from the first filing that states it ─────────────────────────────────────────────────────────────
DIVIDENDS = []
for q, r, s in (("Q2 FY08", 0.16, "During the second quarter of fiscal 2008, we increased our quarterly dividend from $0.14 to $0.16 per share."),
                ("Q2 FY09", 0.17, "During the second quarter of fiscal 2009, we increased our quarterly dividend from $0.16 to $0.17 per share.")):
    DIVIDENDS.append(dict(published=REL[q][2], source=REL[q][0], quarterly=r, note=f"${r:.2f} a quarter: '{quote(R[q], s)}' ({q} release)"))

# ── splits: Yahoo's events inside the ten years before 2008 ─────────────────────────────────────────────────────────────────────────────
S4 = quote(K[2004], "On July 13, 2004, we announced a two-for-one stock split in the form of a stock dividend. Stock was distributed on August 13, 2004 to stockholders of record as of "
                    "July 23, 2004.")
SPLITS = [dict(published="1999-11-17", source="QC2", effective="1999-05-11", ratio=2, label="two-for-one",
               note="'" + quote(K[1999], "The stock dividend was distributed on May 10, 1999 to stockholders of record on April 21, 1999.") + "' (FY1999 10-K405)"),
          dict(published="2000-11-03", source="QC3", effective="1999-12-31", ratio=4, label="four-for-one", note="the FY2000 10-K prints every per-share figure on the basis after it; the "
               "FY2001 10-K: '" + quote(K[2001], "On November 2, 1999, our Board of Directors declared a four-for-one stock split of our common stock") + "'"),
          dict(published="2004-11-04", source="QC7", effective="2004-08-16", ratio=2, label="two-for-one", note=f"'{S4}' (FY2004 10-K)")]

# ── prices printed in the 10-Ks (price_check_qcom.py): quarterly highs and lows, and closing prices ───────────────────────────────────────
PRICES = {}
for fy, basis in ((1998, "before 1999-05-11"), (1999, "from 1999-05-11"), (2001, "from 1999-12-31"), (2003, "from 1999-12-31"), (2005, "from 2004-08-16"), (2007, "from 2004-08-16"),
                  (2009, "from 2004-08-16")):
    path, v = K[fy], []
    if fy <= 1999:
        t = text(path)
        t0 = t[re.search(r"FISCAL 199\d (First|Second) Quarter", t).start():][:900]
        for m in re.finditer(r"(First|Second|Third|Fourth) Quarter[ .]*\$? ?([\d.]+) \$? ?([\d.]+)", t0):
            note(path, m.group(0)), v.append([float(m.group(2)), float(m.group(3))])
        v = (v[4:8] + v[:4]) if len(v) == 8 else v          # the later year is printed first
    else:
        for ln in lines(path):
            if re.match(r"(First|Second|Third|Fourth) quarter \| ", ln, re.I) and len(nums(ln)) == 2 and len(v) < 8:
                note(path, ln), v.append(nums(ln))
    assert len(v) == 8, (fy, v)
    PRICES[KID[fy]] = dict(basis=basis, quarters={f"Q{k % 4 + 1} FY{fy - 1 + k // 4}": v[k] for k in range(8)})
CLOSES = []
for fy, d, c, b in ((1998, "1998-11-16", 54.25, "before 1999-05-11"), (1999, "1999-11-15", 368.00, "from 1999-05-11"), (2000, "2000-10-31", 65.11, "from 1999-12-31"),
                    (2001, "2001-11-02", 53.52, "from 1999-12-31"), (2002, "2002-11-20", 39.15, "from 1999-12-31"), (2003, "2003-11-03", 48.25, "from 1999-12-31"),
                    (2004, "2004-11-01", 40.56, "from 2004-08-16"), (2005, "2005-10-31", 39.76, "from 2004-08-16"), (2006, "2006-10-31", 36.39, "from 2004-08-16"),
                    (2007, "2007-11-06", 41.56, "from 2004-08-16"), (2008, "2008-11-04", 37.96, "from 2004-08-16"), (2009, "2009-11-02", 41.81, "from 2004-08-16")):
    m = re.search(r"On (\w+ \d+, \d{4}), the last sale price reported on the [^.]*? (?:common stock|Common Stock) was \$([\d.]+) per share\.", text(K[fy]))
    assert m and float(m.group(2)) == c, (fy, m and m.group(0))
    CLOSES.append(dict(source=KID[fy], date=d, close=c, basis=b, quote=note(K[fy], m.group(0))))

quote(P_AMD, "for the sole purpose of furnishing in interactive data format Schedule II, “Valuation and Qualifying Accounts,” which was inadvertently omitted from the interactive data submission.")
FYE = {2007: quote(K[2007], "Our fiscal year ends on the last Sunday in September. The fiscal year ended September 30, 2007 included 53 weeks."),
       2003: quote(K[2003], "Our fiscal year ends on the last Sunday in September. As a result, fiscal 2001 includes 53 weeks.")}
SUPPORT = {
    "QC1": "the balance sheets of September 1997 and 1998 (rule T), stock prices for fiscal 1997-1998", "QC2": "the statements of income for fiscal 1997-1999 (rule T), stock prices for fiscal 1998-1999",
    "QC3": "the statements of income for fiscal 1998-2000 (rule T)", "QC4": "the five-year data for fiscal 1997-2001 and the statements for fiscal 1999-2001 (rule T), stock prices",
    "QC5": "the five-year data for fiscal 1998-2002 and the statements for fiscal 2000-2002 (rule T), the one-off test on 2002",
    "QC6": "the five-year data for fiscal 1999-2003 (rule T; the loss of fiscal 2001), the statements for fiscal 2001-2003",
    "QC7": "the five-year data for fiscal 2000-2004 and the statements for fiscal 2002-2004 (rule T), the 2004 split", "QC8": "the five-year data for fiscal 2001-2005 and the statements for fiscal 2003-2005 (rule T)",
    "QC9": "the five-year data for fiscal 2002-2006 (EPS and shares of 2002-2004; rule T), the statements for fiscal 2004-2006",
    "QC10": "the fiscal 2007 history vintage (five-year data 2003-2007, statements 2005-2007), segments", "QC11": "the fiscal 2008 history vintage (five-year data 2004-2008, statements 2006-2008), segments",
    "QC12": "the fiscal 2009 history vintage (five-year data 2005-2009, statements 2007-2009), segments"}
for k, v in SUPPORT.items():
    SRC[k]["supports"] = v
facts = {
    "_doc": ("Point-in-time fact sheet for QCOM retrospectives (retro/build_qcom.py), generated by retro/generators/qcom/gen_qcom.py from Qualcomm Incorporated's own filings: every raw "
             "figure is the row string it appears in (kept in 'rows'), checked against its filing, and every growth rate, margin and rule-T value is computed from those figures ($ millions). "
             "Every value carries a source with the date it became public (EDGAR's acceptance time in ET; after the close, the next trading day)."),
    "ticker": "QCOM", "company": "QUALCOMM Incorporated", "cik": "0000804328",
    "sources": dict(sorted(SRC.items(), key=lambda kv: SNO(kv[0]))),
    "fiscal_calendar": {"note": f"the fiscal year ends on the last Sunday in September and carries the year it ends in: '{FYE[2007]}' (FY2007 10-K); '{FYE[2003]}' (FY2003 10-K)"},
    "price_basis": ("Yahoo's QCOM series is adjusted for the splits of 1999-05-11 (2:1), 1999-12-31 (4:1) and 2004-08-16 (2:1) and books none after them, so every close from then on is the price as "
                    "traded, and the P/E window's earlier days are on the basis of the per-share figures the FY2006-FY2009 10-Ks print"),
    "history_vintages": V, "prints": PRINTS, "guides": GUIDES, "dividends": DIVIDENDS, "events": [], "company_names": [], "distributions": [], "splits": SPLITS,
    "one_off_tests": ONE_OFF, "rule_t": RULE_T,
    "printed_prices": {"note": "high and low sale prices by fiscal quarter as each 10-K prints them, and the closing price each 10-K states", "quarters": PRICES, "closes": CLOSES},
    "adds_nothing": [dict(source=AMD_[0], published=AMD_[2], note="the FY2009 10-K/A furnishes one omitted schedule in interactive data format; no figure changes")],
}
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_qcom.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; checklist {sum(map(len, CHECKLIST.values()))} strings")
for k in UNITS:
    print(k, RULE_T[k]["values"], RULE_T[k]["thresholds"])
