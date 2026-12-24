#!/usr/bin/env python3
"""
Generate retro/facts/INTU.json (the 2008-2009 sheet) from Intuit Inc.'s own filings (CIK 896878).

    python3 retro/tools/edgar.py index 896878 DIR
    python3 retro/tools/edgar.py fetch 896878 DIR --from 2006-06-01 --to 2010-01-01 --forms 8-K 8-K/A 10-K 10-Q
    python3 retro/tools/edgar.py fetch 896878 DIR --from 1997-01-01 --to 2006-06-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/intu/gen_intu.py DIR            # writes retro/facts/INTU.json and DIR/checklist_intu.json
    python3 -I retro/generators/intu/gen_intu.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_intu.json

Every raw figure is read from its own row by label (the row string is kept in the fact sheet and checked word for word against its
filing by verbatim.py), every growth rate, margin, gap and rule-T value is computed here, never typed, and the identities the
statements carry are asserted (total costs, operating income, the five-year data against the statements, each year-ago column against
the filing that first printed it on the same basis). Quoted sentences are asserted present in their own filing. Run with python3 -I:
the filings are untrusted input and are only read as text.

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
OUT = os.path.join(ROOT, "retro", "facts", "INTU.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/896878/"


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
    return re.sub(r" \[\w\]$", "", ln.split(" | ")[0].strip().rstrip(". ").strip())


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
    """The same for the plain-text 10-Ks of 1998-2000 (dotted leaders, no table cells), in the passage t0 of the filing's text."""
    m = re.search(re.escape(lab) + r"\s*\.{2,}\s*((?:\$?\s*(?:\(?[\d,]+\)?|--)\s+){%d})" % n, t0 + " ")
    assert m, (path, lab)
    s = m.group(0).rstrip()
    note(path, s)
    return s, [num(x) for x in re.findall(r"\(?[\d,]+\)?|--", m.group(1))][:n]


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100
M = lambda k: f"${k / 1000:,.1f}M" if k >= 0 else f"$({-k / 1000:,.1f})M"
E = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
DAY = "(EDGAR gives the date only)"
TENK = {  # fiscal year: (id, accession, file pattern, published, filed text)
    1997: ("IN1", "0000891618-97-004134", "10-K405__1.rows.txt", "1997-10-15", f"filed 1997-10-15 {DAY}"),
    1998: ("IN2", "0000891618-98-004415", "10-K__1.rows.txt", "1998-10-06", f"filed 1998-10-06 {DAY}"),
    1999: ("IN3", "0000891618-99-004510", "10-K__1.rows.txt", "1999-10-12", f"filed 1999-10-12 {DAY}"),
    2000: ("IN4", "0000891618-00-004850", "10-K405__*10-k405.rows.txt", "2000-10-13", f"filed 2000-10-13 {DAY}"),
    2001: ("IN5", "0001095811-01-505435", "10-K405__*10-k405.rows.txt", "2001-10-05", f"filed 2001-10-05 {DAY}"),
    2002: ("IN6", "0000891618-02-004433", "10-K__*10vk.rows.txt", "2002-09-26",
           "accepted 2002-09-25 17:14 ET (after the close); public before the open of 2002-09-26"),
    2003: ("IN7", "0000891618-03-004854", "10-K__*10vk.rows.txt", "2003-09-22",
           "accepted 2003-09-19 17:08 ET (after the close); public before the open of 2003-09-22"),
    2004: ("IN8", "0000950134-04-014081", "10-K__*10vk.rows.txt", "2004-09-24", "accepted 2004-09-24 12:44 ET (during the session)"),
    2005: ("IN9", "0000950134-05-018355", "10-K__*10vk.rows.txt", "2005-09-27",
           "accepted 2005-09-26 17:21 ET (after the close); public before the open of 2005-09-27"),
    2006: ("IN10", "0000950134-06-017817", "10-K__*10vk.rows.txt", "2006-09-15", "accepted 2006-09-15 13:08 ET (during the session)"),
    2007: ("IN11", "0000950134-07-020001", "10-K__*10vk.rows.txt", "2007-09-17",
           "accepted 2007-09-14 16:56 ET (after the close); public before the open of 2007-09-17"),
    2008: ("IN12", "0000950134-08-016540", "10-K__*10vk.rows.txt", "2008-09-12", "accepted 2008-09-12 13:43 ET (during the session)"),
    2009: ("IN13", "0000950123-09-043307", "10-K__*10vk.rows.txt", "2009-09-16",
           "accepted 2009-09-15 16:14 ET (after the close); public before the open of 2009-09-16"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance in ET)
    "Q4 FY06": ("IN14", "0000950134-06-016638", "2006-08-23", "August 22", "2006-08-22 16:09"),
    "Q1 FY07": ("IN15", "0000950134-06-021794", "2006-11-17", "November 16", "2006-11-16 16:13"),
    "Q2 FY07": ("IN16", "0000950134-07-003873", "2007-02-23", "February 22", "2007-02-22 16:13"),
    "Q3 FY07": ("IN17", "0000950134-07-011863", "2007-05-18", "May 17", "2007-05-17 16:08"),
    "Q4 FY07": ("IN18", "0000891618-07-000516", "2007-08-23", "August 22", "2007-08-22 16:38"),
    "Q1 FY08": ("IN19", "0000950134-07-024095", "2007-11-16", "November 15", "2007-11-15 16:10"),
    "Q2 FY08": ("IN20", "0000950134-08-003160", "2008-02-22", "February 21", "2008-02-21 16:11"),
    "Q3 FY08": ("IN21", "0000950134-08-009958", "2008-05-21", "May 20", "2008-05-20 16:10"),
    "Q4 FY08": ("IN22", "0000950134-08-015571", "2008-08-22", "August 21", "2008-08-21 16:14"),
    "Q1 FY09": ("IN23", "0000950134-08-020911", "2008-11-20", "November 19", "2008-11-19 16:08"),
    "Q2 FY09": ("IN24", "0000950134-09-003292", "2009-02-20", "February 19", "2009-02-19 16:16"),
    "Q3 FY09": ("IN25", "0000950134-09-011167", "2009-05-21", "May 20", "2009-05-20 16:06"),
    "Q4 FY09": ("IN26", "0000950123-09-036939", "2009-08-21", "August 20", "2009-08-20 16:28"),
    "Q1 FY10": ("IN27", "0000950123-09-064345", "2009-11-20", "November 19", "2009-11-19 16:27"),
}
SRC = {}
for fy, (sid, acc, pat, pub, filed) in TENK.items():
    form = "10-K405" if "10-K405" in pat else "10-K"
    SRC[sid] = dict(published=pub, filed=filed, title=f"Intuit Inc. {form} for fiscal {fy}", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=f"Intuit {q} earnings release (8-K exhibit 99.01)", url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=f"the {q} statement of operations, balance sheet and the guidance table")
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, pub, filed) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.01*.rows.txt") for q, (sid, acc, *_x) in REL.items()}
KID = {fy: v[0] for fy, v in TENK.items()}
with open(os.path.join(DIR, "allrows.json"), encoding="utf-8") as fh:      # each acceptance time against EDGAR's index (UTC, less 4 or 5 hours)
    IDX = {r[3]: r for r in json.load(fh)}
for q, (sid, acc, pub, day, acc_t) in REL.items():
    u, e = IDX[acc][1], acc_t
    assert u[14:16] == e[14:16] and (int(u[11:13]) - int(e[11:13])) % 24 in (4, 5), (q, u, e)

# ── the statements of operations ─────────────────────────────────────────────────────────────────────────────────────────────────
KEYS = {
    "rev": ("Total net revenue",),
    "c1": ("Cost of product revenue", "Cost of products", "Cost of products sold"),
    "c2": ("Cost of service revenue", "Cost of services", "Cost of service and other revenue"),
    "c3": ("Cost of other revenue",),
    "c4": ("Amortization of purchased software", "Amortization of purchased intangible assets"),
    "cs": ("Customer service and technical support",),
    "ms": ("Selling and marketing",), "rd": ("Research and development",), "ga": ("General and administrative",),
    "tc": ("Total costs and expenses",),
    "op": ("Income (loss) from operations", "Income (loss) from continuing operations", "Income from continuing operations",
           "Operating income from continuing operations", "Operating income (loss) from continuing operations",
           "Operating loss from continuing operations", "Operating loss", "Operating income (loss)", "Operating income"),
}
OPTIONAL = {"c3", "cs"}


def statement(path, n, start, end):
    """The n columns of a statement of operations' cost lines: cost of revenue (with the amortization shown in it), the four operating
    expense lines (customer service and technical support, a line of its own to fiscal 2004, belongs to them) and operating income."""
    d = {}
    for k, labs in KEYS.items():
        try:
            d[k] = row(path, labs, n, start, end)
        except AssertionError:
            if k not in OPTIONAL:
                raise
            d[k] = (None, [0.0] * n)
    out = []
    for j in range(n):
        g = lambda k: d[k][1][j]
        assert abs(g("rev") - g("tc") - g("op")) < 1.5, (path, j, "operating income")
        out.append(dict(revenue_k=g("rev"), cost_of_revenue_k=g("c1") + g("c2") + g("c3") + g("c4"), cs_k=g("cs"), ms_k=g("ms"),
                        rd_k=g("rd"), ga_k=g("ga"), op_income_k=g("op")))
    rows = [d[k][0] for k in KEYS if d[k][0]]
    return out, rows


def st_lines(path, head="CONSOLIDATED STATEMENTS OF OPERATIONS"):
    """First and last line of the 10-K's statement of operations (its heading followed within 12 lines by 'Net revenue')."""
    L = lines(path)
    for i, ln in enumerate(L):
        if ln.strip() == head and any(x.strip().lower().startswith("net revenue") for x in L[i:i + 12]):
            j = next(k for k in range(i, i + 80) if L[k].startswith("See accompanying notes"))
            return i, j
    raise AssertionError((path, head))


IS = {}   # 10-K fiscal year -> {year: figures}, "rows"
TEXT_COST = {1999: ("Product", "Amortization of purchased software and other"),
             2000: ("Product and service", "Amortization of purchased software and other")}
for fy in (1999, 2000):       # plain text
    path = K[fy]
    t = text(path)
    i = next(m.start() for m in re.finditer("CONSOLIDATED STATEMENTS OF OPERATIONS", t) if "Customer service" in t[m.start():m.start() + 2500])
    t0 = t[i:i + 4500]
    years = [fy - 2, fy - 1, fy]
    head = " ".join(str(y) for y in years)
    assert head in t0[:200]
    if fy == 1999:
        s = re.search(r"Net revenue \(1\) \.{2,} \$ ([\d,]+) \$ ([\d,]+) \$ ([\d,]+)", t0)
    else:
        s = re.search(r"Net revenue\.{2,} \$([\d,]+) \$([\d,]+) \$([\d,]+)", t0)
    note(path, s.group(0))
    rev = [num(x) for x in s.groups()]
    c1s, c1 = trow(t0, path, TEXT_COST[fy][0], 3)
    c4s, c4 = trow(t0, path, TEXT_COST[fy][1], 3)
    lab = [("cs", "Customer service and technical support"), ("ms", "Selling and marketing"), ("rd", "Research and development"),
           ("ga", "General and administrative"), ("tc", "Total costs and expenses"), ("op", "Income (loss) from operations")]
    g = {k: trow(t0, path, x, 3) for k, x in lab}
    IS[fy] = {y: dict(revenue_k=rev[j], cost_of_revenue_k=c1[j] + c4[j], cs_k=g["cs"][1][j], ms_k=g["ms"][1][j], rd_k=g["rd"][1][j],
                      ga_k=g["ga"][1][j], op_income_k=g["op"][1][j]) for j, y in enumerate(years)}
    for j in range(3):
        assert abs(rev[j] - g["tc"][1][j] - g["op"][1][j]) < 1.5, (fy, j)
    IS[fy]["rows"] = [s.group(0), c1s, c4s] + [g[k][0] for k, _ in lab]
SHARES_ROW = {}
for fy in range(2001, 2010):
    path = K[fy]
    i, j = st_lines(path)
    years = [fy - 2, fy - 1, fy] if fy <= 2004 else [fy, fy - 1, fy - 2]
    hdr = " | ".join(str(y) for y in years)
    h = next(x for x in lines(path)[i:i + 8] if x.endswith(hdr))
    note(path, h)
    out, rows = statement(path, 3, i, j)
    IS[fy] = {y: out[k] for k, y in enumerate(years)}
    IS[fy]["rows"] = rows
    sh_s, sh = row(path, ("Shares used in diluted per share amounts", "Shares used in diluted net income (loss) per share amounts"), 3, i, j)
    SHARES_ROW[fy] = (sh_s, dict(zip(years, sh)))

# ── the five-year summaries: diluted EPS from continuing operations and total net revenue ────────────────────────────────────────────
FIVE = {}
EPS_LAB = ("Diluted net income per share from continuing operations",
           "Diluted net income (loss) per share from continuing operations before cumulative effect of accounting change",
           "Diluted income (loss) per share from continuing operations before cumulative effect of accounting change")
TOTAL_LAB = ("Diluted net income per share", "Diluted net income (loss) per share")
for fy in range(2001, 2010):
    path = K[fy]
    L = lines(path)
    i = next(k for k, ln in enumerate(L) if ln.strip() == "FIVE-YEAR SUMMARY")
    years = [fy - 4 + k for k in range(5)] if fy <= 2004 else [fy - k for k in range(5)]
    hdr = " | ".join(f"{y}(1)" if fy == 2001 and y < 2000 else str(y) for y in years)
    assert any(ln.endswith(hdr) for ln in L[i:i + 6]), (fy, hdr)
    rv = row(path, "Total net revenue", 5, i, i + 45)
    ec = row(path, EPS_LAB, 5, i, i + 45)
    et = row(path, TOTAL_LAB, 5, i, i + 45)
    FIVE[fy] = {y: dict(eps=ec[1][k], eps_total=et[1][k], revenue_k=rv[1][k]) for k, y in enumerate(years)}
    FIVE[fy]["rows"] = [rv[0], ec[0], et[0]]
    for y in (fy, fy - 1, fy - 2):
        assert IS[fy][y]["revenue_k"] == FIVE[fy][y]["revenue_k"], (fy, y)
for a, b in ((2006, 2007), (2007, 2008), (2008, 2009)):       # how two 10-Ks on one share basis differ: only by a business reclassified
    for y in range(b - 4, a + 1):
        same = FIVE[a][y]["revenue_k"] == FIVE[b][y]["revenue_k"] and FIVE[a][y]["eps"] == FIVE[b][y]["eps"]
        assert same or a == 2006, (a, b, y)
        assert FIVE[a][y]["eps_total"] == FIVE[b][y]["eps_total"], (a, b, y)

# ── the one-off tests (the AAPL FY2002 test and its mirror), fiscal 1998-2009, on the items the latest statement in the sheet lists ──
ONE_OFF = {}


def judge(y, src, charges, gains, pretax, net, basis, rows):
    c, g = sum(charges.values()), sum(gains.values())
    without = pretax + c - g
    d = dict(source=src, charges_k=charges, gains_k=gains, pretax_k=pretax, net_income_continuing_k=net, pretax_without_k=round(without, 1),
             rows=rows)
    if net <= 0:
        d.update(kept=False, verdict="a loss from continuing operations")
    elif c - g > net and pretax < 0.5 * without:
        d.update(kept=False, verdict="the AAPL FY2002 test: the listed one-off items, net, exceed the year's net income")
    elif g - c > without and pretax > 2 * without:
        d.update(kept=False, verdict="the mirror of the AAPL FY2002 test: the listed gains, net, exceed the year's income without them")
    else:
        assert abs(c - g) < 0.25 * without, (y, "a year near the one-off tests: decide it before building")
        d.update(kept=True, verdict="kept", share_of_pretax_without_pct=r1((c - g) / without * 100))
    ONE_OFF[str(y)] = d


def oneoff_row(path, labs, n, i, j):
    try:
        return row(path, labs, n, i, j)
    except AssertionError:
        return None, [0.0] * n


LISTED = [  # item, labels, sign (+1 a charge as printed, -1 a gain as printed)
    ("purchased research and development", ("Charge for purchased research and development",), 1),
    ("vacant facilities", ("Charge for vacant facilities", "Charge (credit) for vacant facilities"), 1),
    ("reorganization costs", ("Reorganization costs",), 1),
    ("impairment of goodwill and purchased intangible assets", ("Loss on impairment of goodwill and purchased intangible assets",), 1),
    ("impairment of long-lived asset", ("Loss on impairment of long-lived asset",), 1),
    ("marketable securities and other investments", ("Gains (losses) on marketable securities and other investments, net",
                                                     "Gains on marketable equity securities and other investments, net"), -1),
    ("divestitures", ("Gains (losses) on divestiture of businesses, net", "Gain on divestiture of business", "Net loss on divestitures"), -1),
    ("sale of outsourced payroll assets", ("Gain on sale of outsourced payroll assets",), -1),
]
PRE = ("Income from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes",
       "Income (loss) from continuing operations before income taxes and cumulative effect of accounting change")
NET = ("Net income from continuing operations", "Net income (loss) from continuing operations before cumulative effect of accounting change")
for src_fy, years in ((2002, (2000, 2001)), (2004, (2002,)), (2005, (2003,)), (2006, (2004,)), (2007, (2005, 2006)), (2009, (2007, 2008, 2009))):
    path = K[src_fy]
    i, j = st_lines(path)
    cols = [src_fy - 2, src_fy - 1, src_fy] if src_fy <= 2004 else [src_fy, src_fy - 1, src_fy - 2]
    items = [(nm, sg) + oneoff_row(path, labs, 3, i, j) for nm, labs, sg in LISTED]
    pre, net = row(path, PRE, 3, i, j), row(path, NET, 3, i, j)
    for y in years:
        k = cols.index(y)
        ch, ga = {}, {}
        for nm, sg, s, v in items:
            x = v[k] * sg
            if x > 0:
                ch[nm] = x
            elif x < 0:
                ga[nm] = -x
        judge(y, KID[src_fy], ch, ga, pre[1][k], net[1][k], "", [s for _, _, s, v in items if s and v[k]] + [pre[0], net[0]])
# 1999: the FY2001 10-K's statement (its columns 1999-2001); 1998: a loss from continuing operations in the FY2002 10-K's five-year data
path = K[2001]
i, j = st_lines(path)
g99 = row(path, "Gains (losses) on marketable securities and other investments, net", 3, i, j)
p99 = row(path, "Income (loss) before income taxes, minority interest and cumulative accounting change", 3, i, j)
n99 = row(path, "Income (loss) before cumulative effect of accounting change", 3, i, j)
judge(1999, KID[2001], {}, {"marketable securities and other investments": g99[1][0]}, p99[1][0], n99[1][0], "", [g99[0], p99[0], n99[0]])
path = K[2002]
i = next(k for k, ln in enumerate(lines(path)) if ln.strip() == "FIVE-YEAR SUMMARY")
n98 = row(path, "Income (loss) from continuing operations before cumulative effect of accounting change", 5, i, i + 45)
assert n98[1][0] < 0 and FIVE[2002][1998]["eps"] < 0
ONE_OFF["1998"] = dict(source=KID[2002], net_income_continuing_k=n98[1][0], rows=[n98[0], FIVE[2002]["rows"][1]], kept=False,
                       verdict="a loss from continuing operations")
ONE_OFF = dict(sorted(ONE_OFF.items()))
assert [y for y, d in ONE_OFF.items() if not d["kept"]] == ["1998", "1999", "2000", "2001", "2002"], {y: d["verdict"] for y, d in ONE_OFF.items()}
d02 = ONE_OFF["2002"]
tax02 = row(K[2004], "Income tax provision", 3, *st_lines(K[2004]))
net02 = sum(d02["charges_k"].values()) - sum(d02["gains_k"].values())
rate02 = tax02[1][0] / d02["pretax_k"]
d02["listed_net_k"] = net02
d02["readings"] = {
    "pre-tax items against net income (AAPL's own comparison)": [net02, d02["net_income_continuing_k"], True],
    "pre-tax items against pre-tax income": [net02, d02["pretax_k"], net02 > d02["pretax_k"]],
    f"items after the year's own tax rate ({rate02 * 100:.1f}%) against net income": [r1(net02 * (1 - rate02)), d02["net_income_continuing_k"],
                                                                                 net02 * (1 - rate02) > d02["net_income_continuing_k"]],
    "items after a 35% tax rate against net income": [r1(net02 * .65), d02["net_income_continuing_k"], net02 * .65 > d02["net_income_continuing_k"]]}
d02["rows"].append(tax02[0])
assert [v[2] for v in d02["readings"].values()] == [True, True, True, False]
EXCLUDED = {
    "1998": f"a loss from continuing operations, {E(FIVE[2002][1998]['eps'])} a diluted share (the FY2002 10-K's five-year summary)",
    "1999": (f"a year distorted by one-off benefits (the mirror of the AAPL FY2002 test): gains of {M(579211)} on marketable securities against "
             f"{M(p99[1][0])} of pre-tax income (the FY2001 10-K)"),
    "2000": (f"a year distorted by one-off benefits (the mirror of the AAPL FY2002 test): gains of {M(481130)} on marketable securities against "
             f"{M(ONE_OFF['2000']['pretax_k'])} of pre-tax income (the FY2002 10-K)"),
    "2001": f"a loss from continuing operations, {E(FIVE[2005][2001]['eps'])} a diluted share before the 2006 split (the FY2005 10-K)",
    "2002": (f"a distorted year (the AAPL FY2002 test): the items the FY2004 10-K lists ({', '.join(f'{k} {M(v)}' for k, v in d02['charges_k'].items())}, "
             f"less a {M(sum(d02['gains_k'].values()))} divestiture gain; {M(net02)} net) exceed the year's {M(d02['net_income_continuing_k'])} net income "
             f"from continuing operations, and no filing to date prints an EPS without only them (the company's pro forma figure also removes amortization)"),
}
quote(K[2002], "Company pro forma net income excludes acquisition-related charges, such as amortization of goodwill and intangibles and impairment charges")

# ── rule T: annual changes over fiscal 1998-2007, each from the latest 10-K published by 2008-01-04 that reports both years ────────────
RT_SRC = {y: min(y + 1, 2007) for y in range(1998, 2008)}


def deferred_bs(fy):
    """Deferred revenue at the fiscal year end and the year before, from the fiscal year's own balance sheet (current liabilities)."""
    path = K[fy]
    if fy <= 2000:
        t = text(path)
        for m in re.finditer("CONSOLIDATED BALANCE SHEETS", t):
            t0 = t[m.start():m.start() + 4500]
            if "Deferred revenue" in t0 and "Accrued compensation" in t0:
                s, v = trow(t0, path, "Deferred revenue", 2)
                assert re.search(rf"{fy - 1} {fy} -", t0[:220]), (fy, t0[:220])
                return v, s
        raise AssertionError(fy)
    L = lines(path)
    i = next(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED BALANCE SHEETS" and any("ASSETS" == x.strip() for x in L[k:k + 9]))
    asc = any(x.strip().endswith(f"{fy - 1} | {fy}") for x in L[i:i + 6])
    assert asc or any(x.strip().endswith(f"{fy} | {fy - 1}") for x in L[i:i + 6]), (fy, L[i:i + 6])
    s, v = row(path, "Deferred revenue", 2, i, i + 60)
    return (v if asc else v[::-1]), s


OPEX = ("cs_k", "ms_k", "rd_k", "ga_k")
RULE_T = {k: {"values": {}, "raw": {}} for k in ("rev", "deferred", "gross_margin", "opex_gap", "op_margin")}
for y in range(1998, 2008):
    st = IS[RT_SRC[y]]
    a, b = st[y - 1], st[y]
    src = KID[RT_SRC[y]]
    pair = lambda k: [a[k], b[k]]
    rr = [a["revenue_k"], b["revenue_k"]]
    gp = [a["revenue_k"] - a["cost_of_revenue_k"], b["revenue_k"] - b["cost_of_revenue_k"]]
    ox = [sum(a[k] for k in OPEX), sum(b[k] for k in OPEX)]
    RULE_T["rev"]["raw"][str(y)] = dict(source=src, revenue_k=rr, rows=st["rows"][:1])
    RULE_T["rev"]["values"][str(y)] = r2(pct(*rr))
    RULE_T["gross_margin"]["raw"][str(y)] = dict(source=src, gross_profit_k=gp, revenue_k=rr, rows=st["rows"])
    RULE_T["gross_margin"]["values"][str(y)] = r1((gp[1] / rr[1] - gp[0] / rr[0]) * 10000)
    RULE_T["op_margin"]["raw"][str(y)] = dict(source=src, op_income_k=pair("op_income_k"), revenue_k=rr)
    RULE_T["op_margin"]["values"][str(y)] = r1((b["op_income_k"] / rr[1] - a["op_income_k"] / rr[0]) * 10000)
    RULE_T["opex_gap"]["raw"][str(y)] = dict(source=src, **{k: pair(k) for k in OPEX}, revenue_k=rr)
    RULE_T["opex_gap"]["values"][str(y)] = r2(pct(*ox) - pct(*rr))
    dv, ds = deferred_bs(y)
    RULE_T["deferred"]["raw"][str(y)] = dict(source=KID[y], deferred_k=dv, rows=[ds])
    RULE_T["deferred"]["values"][str(y)] = r2(pct(*dv))
UNITS = {"rev": (1, False), "deferred": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}
MEASURE = {"rev": "total net revenue growth, %", "deferred": "deferred revenue growth (fiscal year end), %",
           "gross_margin": "gross margin change, bp (revenue less cost of revenue, the amortization shown in it included)",
           "opex_gap": "customer service, selling and marketing, R&D and G&A growth less revenue growth, pp", "op_margin": "operating margin change, bp"}
for k, (unit, lower) in UNITS.items():
    v = sorted(RULE_T[k]["values"].values())
    med = (v[4] + v[5]) / 2
    assert len(v) == 10
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RULE_T[k].update(measure=MEASURE[k], unit=unit, lower_is_better=lower,
                     thresholds=dict(BEAR=rr(worst + (worst - med)), BASE=rr(worst), BULL=rr(med), XBULL=rr(best)))
RULE_T["_doc"] = ("Rule T (the ACN and CRM rule): each signal's thresholds from its annual values over fiscal 1998-2007, the decade of the FY2007 "
                  "10-K, the latest annual history public on 2008-01-04: XBULL the best year, BULL the median, BASE the worst, BEAR one "
                  "median-to-worst step beyond the worst (lower is better for the opex gap), rounded half up to whole percent or points and to "
                  "10 bp. Each change comes from the latest 10-K published by then that reports both years; a year out of the EPS history keeps "
                  "its operating values; seams stay as published (customer service and technical support, a line of its own to the FY2004 10-K, is "
                  "inside selling and marketing and the other lines from the FY2005 10-K, so it is counted in the operating expenses throughout)")

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {
    2007: "Intuit Inc. is a leading provider of business and financial management solutions for small and medium sized businesses; financial "
          "institutions, including banks and credit unions; consumers; and accounting professionals.",
    2008: "Intuit Inc. is a leading provider of business and financial management solutions for small and medium sized businesses, financial "
          "institutions, consumers, and accounting professionals.",
    2009: "Intuit Inc. is a leading provider of business and financial management solutions for small and medium-sized businesses, consumers, "
          "accounting professionals and financial institutions."}
COMP = "We face intense competition in all of our businesses, both domestically and internationally."
RIVALS = {
    2007: ("We face significant competitive challenges in our QuickBooks business and our Payroll and Payments business from Microsoft "
           "Corporation, which in September 2005 launched accounting software and associated services that directly target small business "
           "customers.", "In the private sector we face intense competition primarily from H&R Block, the makers of TaxCut software"),
    2008: ("We face competitive challenges in our QuickBooks business and our Payroll and Payments business from Microsoft Corporation, which "
           "offers accounting software and associated services that directly target small business customers.",
           "In the private sector we face intense competition primarily from H&R Block, the makers of TaxCut software"),
    2009: ("Our small business products and services face competitive challenges from companies such as NetSuite Inc. and The Sage Group plc, "
           "that offer software and associated services that directly target small business customers.",
           "In the private sector we face intense competition from H&R Block, which provides assisted tax preparation services in its stores and "
           "a competing software offering called TaxCut")}
SEASON = "Our revenue and earnings are highly seasonal and our quarterly results fluctuate significantly."
OFFSH = "We outsource a substantial portion of our customer service and technical support activities to domestic and international third-party service providers"
LISTING = "Intuit’s common stock is quoted on the NASDAQ Global Select Market under the symbol “INTU.”"
DIVQ = "Intuit has never paid any cash dividends on its common stock."
for fy in (2007, 2008, 2009):
    for s in (OPEN[fy], COMP, *RIVALS[fy], SEASON, OFFSH, LISTING, DIVQ):
        quote(K[fy], s)
    assert text(K[fy]).lower().count("cyclical") == (1 if fy == 2007 else 0), fy
CYC = quote(K[2007], "short-term liquidity requirements that may arise from the highly seasonal and cyclical nature of our businesses. Because of our "
                     "significant business seasonality")
CYCLICAL_WORDS = {
    2007: (f"DURABLE: the 10-K's one use of the word cyclical is an accounting policy's reason for holding short-term investments, about the seasons "
           f"('{CYC}')"),
    **{y: "DURABLE: the 10-K does not call the business cyclical (the word does not appear in it)" for y in (2008, 2009)}}
SPLIT_2006 = quote(K[2007], "On July 6, 2006 we implemented a two-for-one stock split in the form of a 100% stock dividend.")
SEG = {2007: ["QuickBooks", "Payroll and Payments", "Consumer Tax", "Professional Tax", "Financial Institutions", "Other Businesses"],
       2008: ["QuickBooks", "Payroll and Payments", "Consumer Tax", "Accounting Professionals", "Financial Institutions", "Other Businesses"],
       2009: ["Financial Management Solutions", "Employee Management Solutions", "Payments Solutions", "Consumer Tax", "Accounting Professionals",
              "Financial Institutions", "Other Businesses"]}


def segments(fy):
    path = K[fy]
    L = lines(path)
    if fy == 2009:       # one 'Subtotal' row per segment, three years
        i = next(k for k, ln in enumerate(L) if ln.strip() == SEG[fy][0] and L[k + 1].startswith("Product revenue | "))
        cur, prv, rows = [], [], []
        for n in SEG[fy]:
            k = next(x for x in range(i, i + 40) if L[x].strip() == n)
            assert L[k + 3].startswith("Subtotal | ")
            v = nums(L[k + 3])
            note(path, L[k + 3])
            cur.append(v[0]), prv.append(v[1]), rows.append(f"{n}: {L[k + 3]}")
        tot = nums(next(x for x in L[i:i + 40] if x.startswith("Total net revenue | ")))
    else:
        rows, out = [], []
        for y in (fy, fy - 1):
            i = next(k for k, ln in enumerate(L) if ln.strip() == f"Twelve Months Ended July 31, {y}" and L[k + 1].startswith("Product revenue | "))
            ln = next(x for x in L[i:i + 5] if x.startswith("Total net revenue | "))
            note(path, ln), rows.append(ln)
            out.append(nums(ln))
        cur, prv = out[0][:6], out[1][:6]
        tot = [out[0][-1], out[1][-1]]
    assert abs(sum(cur) - tot[0]) < 1.5 and abs(sum(prv) - tot[1]) < 1.5 and tot[0] == IS[fy][fy]["revenue_k"], (fy, sum(cur), tot)
    g = [[n, round(cur[k] / 1e6, 4), r1(pct(prv[k], cur[k]))] for k, n in enumerate(SEG[fy])]
    return sorted(g, key=lambda x: -x[1]), rows


def cash_flow(fy):
    path = K[fy]
    L = lines(path)
    i = max(k for k, ln in enumerate(L) if ln.strip() == "CONSOLIDATED STATEMENTS OF CASH FLOWS")
    a = row(path, ("Net cash provided by operating activities of continuing operations (1)", "Net cash provided by operating activities (1)"), 3, i, i + 60)
    b = row(path, "Purchases of property and equipment", 3, i, i + 60)
    c = row(path, "Capitalization of internal use software", 3, i, i + 60)
    d = row(path, ("Purchase of treasury stock", "Purchases of treasury stock", "Purchase of treasury stock (2)"), 3, i, i + 70)
    return a, b, c, d


V = []
STATE = {}
for fy in (2007, 2008, 2009):
    path = K[fy]
    years = list(range(2003, fy + 1))
    eps, es, ep, rev, rs, sh, ss = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        f5 = min(y + 4, fy)                    # the latest five-year summary public that reports the year
        eps[str(y)], es[str(y)], ep[str(y)] = FIVE[f5][y]["eps"], KID[f5], TENK[f5][3]
        rev[str(y)], rs[str(y)] = round(FIVE[f5][y]["revenue_k"] / 1e6, 6), KID[f5]
        fs = min(y + 2, fy)                    # the latest three-year statement that reports it
        sh[str(y)], ss[str(y)] = round(SHARES_ROW[fs][1][y] / 1000, 3), KID[fs]
        note(K[fs], SHARES_ROW[fs][0])
    st = IS[fy][fy]
    i, j = st_lines(path)
    pre = row(path, PRE, 3, i, j)
    tax = row(path, "Income tax provision", 3, i, j)
    gp = st["revenue_k"] - st["cost_of_revenue_k"]
    groups, seg_rows = segments(fy)
    cfo, capx, soft, tre = cash_flow(fy)
    fcf = cfo[1][0] + capx[1][0] + soft[1][0]
    yy = f"FY{fy % 100:02d}"
    tot = {str(y): FIVE[min(y + 4, fy)][y]["eps_total"] for y in years}
    V.append(dict(
        published=TENK[fy][3], published_note=f"FY{fy} 10-K",
        sources=[KID[fy]] + sorted({*es.values(), *rs.values(), *ss.values(), KID[2005], KID[2004], KID[2002], KID[2001]} - {KID[fy]}, key=lambda s: int(s[2:])),
        fy_label=yy, company="Intuit Inc.", exchange="Nasdaq", fiscal_year="ends on July 31", kind="DURABLE",
        why=(f"'{OPEN[fy]}' '{COMP}' '{RIVALS[fy][0]}' Consumer tax: '{RIVALS[fy][1]}' (FY{fy} 10-K). '{SEASON}' (the same 10-K): seasonal within the "
             f"year, so every growth rate here is against the same quarter a year before; {CYCLICAL_WORDS[fy]}"),
        offshore_quote=OFFSH,
        business_line="financial management, payroll, payments and tax software and services (QuickBooks, TurboTax, Lacerte, Quicken) and online banking services",
        eps_normalized=eps, eps_sources=es, eps_published=ep, eps_total=tot, revenue_usd_b=rev, revenue_sources=rs, diluted_shares_m=sh,
        shares_sources=ss, pe_window_start="2002-08-01", eps_first_excluded=EXCLUDED,
        normalization=(f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it (the five-year summary of the FY{fy} "
                       f"10-K for {max(fy - 4, 2003)}-{fy}" + ("" if fy == 2007 else ", earlier years from the 10-Ks before it") + "); FY2002 and the years "
                       "before it are excluded (losses, or distorted by one-off items larger than the year's income), so the history and the P/E window start "
                       "with FY2003; the company's non-GAAP figures also exclude share-based compensation and the amortization of purchased "
                       "intangibles, which recur, so GAAP stands (the ADBE, CRM and AVGO rule)"),
        margin_signal_name="Operating margin change",
        prev_fy_op_margin=r2(st["op_income_k"] / st["revenue_k"] * 100),
        prev_fy_op_margin_note=f"{yy} operating income {M(st['op_income_k'])} / revenue {M(st['revenue_k'])} (FY{fy} 10-K)",
        prev_fy_pretax_margin=r2(pre[1][0] / st["revenue_k"] * 100),
        prev_fy_pretax_margin_note=f"{yy} income from continuing operations before income taxes {M(pre[1][0])} / revenue {M(st['revenue_k'])} (FY{fy} 10-K)",
        prev_fy_gross_margin=r2(gp / st["revenue_k"] * 100), prev_fy_sales_growth=r1(pct(IS[fy][fy - 1]["revenue_k"], st["revenue_k"])),
        tax_rate=round(tax[1][0] / pre[1][0], 3), tax_note=f"{yy} income tax provision {M(tax[1][0])} / pre-tax {M(pre[1][0])} (FY{fy} 10-K)",
        fcf_b=round(fcf / 1e6, 3), fcf_label=yy,
        fcf_note=(f"operating cash flow of continuing operations {M(cfo[1][0])} less purchases of property and equipment {M(-capx[1][0])} and "
                  f"internal use software {M(-soft[1][0])}"),
        dividend_annual=0.0, dividend_note=f"none: '{DIVQ}' (FY{fy} 10-K)",
        groups=groups, groups_basis=f"{yy} segment revenue (FY{fy} 10-K)",
        cash_return_text=f"repurchases ${-tre[1][0] / 1e6:.2f}B in {yy} (purchase of treasury stock); no dividend",
        rows=dict(five_year=FIVE[fy]["rows"], pretax=pre[0], tax=tax[0], segments=seg_rows, cfo=cfo[0], capex=capx[0], software=soft[0], treasury=tre[0]),
        listing_quote=LISTING))
    STATE[fy] = (pre[1][0], tax[1][0])

# ── quarters: the statements of operations and balance sheets of the releases ────────────────────────────────────────────────────────
QUARTERS = list(REL)
PERIOD_END = {}
for q in QUARTERS:
    n, y = int(q[1]), 2000 + int(q[-2:])
    PERIOD_END[q] = {1: f"{y - 1}-10-31", 2: f"{y}-01-31", 3: f"{y}-04-30", 4: f"{y}-07-31"}[n]
MONTH_END = {1: "October 31", 2: "January 31", 3: "April 30", 4: "July 31"}
D = {}
for q in QUARTERS:
    path = R[q]
    L = lines(path)
    n = int(q[1])
    cols = 2 if n == 1 else 4
    i = next(k for k, ln in enumerate(L) if ln.strip() == "GAAP CONSOLIDATED STATEMENTS OF OPERATIONS")
    j = next(k for k in range(i, i + 90) if L[k].startswith("See accompanying "))
    unit = 1000.0 if any("In millions" in x for x in L[i:i + 3]) else 1.0
    y = 2000 + int(q[-2:])
    py = y - 1 if n == 1 else y
    assert any(ln.startswith(MONTH_END[n]) for ln in L[i:i + 8]), q
    assert any(ln.startswith(f"{py} | {py - 1}") for ln in L[i:i + 9]), q
    st, rows = statement(path, cols, i, j)
    for s in st:
        for k in s:
            s[k] *= unit
    EPSL = ("Diluted net income (loss) per share from continuing operations", "Diluted net income per share from continuing operations",
            "Basic and diluted net loss per share from continuing operations")
    EPST = ("Diluted net income (loss) per share", "Diluted net income per share", "Basic and diluted net loss per share")
    eps = tot = sh = (None, [0.0] * cols)
    if q in QUARTERS[4:]:                          # the four quarters before the first print supply revenue and deferred revenue only
        tot = row(path, EPST, cols, i, j)
        disc = any("discontinued" in x for x in L[i:j])      # without discontinued operations in either column: one line
        eps = row(path, EPSL, cols, i, j) if disc else tot
        sh = row(path, ("Shares used in diluted per share amounts", "Shares used in diluted per share calculations",
                        "Shares used in basic and diluted per share amounts", "Shares used in basic and diluted per share calculations"), cols, i, j)
    b = next(k for k, ln in enumerate(L) if ln.strip() == "CONDENSED CONSOLIDATED BALANCE SHEETS")
    dr = row(path, "Deferred revenue", 2, b, b + 55)
    ca, iv = row(path, "Cash and cash equivalents", 2, b, b + 20), row(path, "Investments", 2, b, b + 20)
    try:
        lt = row(path, "Long-term investments", 2, b, b + 30)
    except AssertionError:
        lt = (None, [0.0, 0.0])
    try:
        de = row(path, "Long-term debt", 2, b, b + 55)
    except AssertionError:
        de = (None, [0.0, 0.0])
    D[q] = dict(st=st, rows=rows, eps=eps, tot=tot, sh=(sh[0], [x * unit for x in sh[1]]), i=i, j=j,
                **{k: (x[0], [z * unit for z in x[1]]) for k, x in (("def", dr), ("cash", ca), ("inv", iv), ("lti", lt), ("debt", de))})
QROW, QREV = {}, {}      # each quarter's revenue as the 10-Ks' selected quarterly data print it: {fiscal year of the 10-K: {quarter: $K}}
for fy in (2007, 2008, 2009):
    path = K[fy]
    L = lines(path)
    for y in (fy, fy - 1):
        i = next(k for k, ln in enumerate(L) if ln.strip() == f"Fiscal {y} Quarter Ended")
        s, v = row(path, "Total net revenue", 4, i, i + 4)
        assert sum(v) == IS[fy][y]["revenue_k"], (fy, y)
        for n in range(4):
            QREV.setdefault(fy, {})[f"Q{n + 1} FY{y % 100:02d}"] = v[n]
            QROW.setdefault(fy, {})[f"Q{n + 1} FY{y % 100:02d}"] = s
YEAR_AGO = {q: f"{q[:2]} FY{int(q[-2:]) - 1:02d}" for q in QUARTERS}
RECAST = {}
for q in QUARTERS[4:]:      # each release's year-ago column: the year-ago release's own figure, or the figure recast for IDMS
    ya = YEAR_AGO[q]
    a, own = D[q]["st"][1]["revenue_k"], D[ya]["st"][0]["revenue_k"]
    if abs(a - own) > (1000 if q == "Q1 FY10" else 0.5):
        assert ya.endswith("FY06") or QREV[2007][ya] == a, (q, a, own)
        RECAST[q] = (own, a)
assert set(RECAST) == {"Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08"}, RECAST     # the four quarters after IDMS was reclassified
IDMS = quote(R["Q1 FY08"], "In August 2007 we sold our Intuit Distribution Management Solutions (IDMS) business for approximately $100 million in cash.")
NEXT_MONTH = {1: "February", 2: "May", 3: "August", 4: "November"}


def segment_words(q):
    out = []
    for ln in lines(R[q]):
        s = ln.replace("• | ", "").strip()
        if re.match(r"(QuickBooks|Consumer Tax|Financial Management Solutions) revenue was ", s) and len(out) < 2:
            m = re.match(r".*?\.(?=\s|$)", s)
            if m and not any(x.startswith(s[:9]) for x in out):
                out.append(quote(R[q], m.group(0)))
    return out


EXTRA = {
    "Q2 FY08": "Operating income and net income for the quarter reflect the deferral of approximately $23 million of ProTax revenue to the third quarter",
    "Q2 FY09": "Revenue would have grown 2 percent without shifts of Consumer Tax and Accounting Professionals revenue due to the timing of revenue "
               "recognition for services bundled with the offerings.",
    "Q1 FY10": "Revenue for the segment, including QuickBooks, of $134 million, down 7 percent from the prior year.",
}
PRINTS = []
for q in QUARTERS[4:]:
    d, ya = D[q], D[YEAR_AGO[q]]
    prev_q = QUARTERS[QUARTERS.index(q) - 1]
    n, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    c, p0 = d["st"][0], d["st"][1]
    gpk = lambda s: s["revenue_k"] - s["cost_of_revenue_k"]
    if n == 4:       # the Q4 release's balance sheet prints the year-ago quarter end (the prior fiscal year end) beside it
        dp, dps, dpr = d["def"][1][1], sid, d["def"][0]
    else:            # the year-ago quarter end from the year-ago release's own balance sheet
        dp, dps, dpr = ya["def"][1][0], REL[YEAR_AGO[q]][0], ya["def"][0]
    raw = dict(sales_k=c["revenue_k"], sales_prior_k=p0["revenue_k"], gross_profit_k=gpk(c), gross_profit_prior_k=gpk(p0),
               opex_k=sum(c[k] for k in OPEX), opex_prior_k=sum(p0[k] for k in OPEX), op_income_k=c["op_income_k"], op_income_prior_k=p0["op_income_k"],
               deferred_k=d["def"][1][0], deferred_prior_k=dp, sales_prev_q_k=D[prev_q]["st"][0]["revenue_k"])
    if QREV.get(fy, {}).get(q):              # the quarter's own year's 10-K prints the same quarter
        assert QREV[fy][q] == raw["sales_k"], (q, QREV[fy][q])
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, sg = pct(raw["opex_prior_k"], raw["opex_k"]), pct(raw["sales_prior_k"], raw["sales_k"])
    eq, eq0, et, sh = d["eps"][1][0], d["eps"][1][1], d["tot"][1][0], d["sh"][1][0]
    words = segment_words(q)
    if q in EXTRA:
        words.append(quote(R[q], EXTRA[q]))
    seam = (f"; the year-ago balance is the {YEAR_AGO[q]} release's own, before IDMS was reclassified" if q in RECAST and n != 4 else "")
    recast = (f"; the year-ago quarter as this release restates it for IDMS, a discontinued operation ({M(RECAST[q][0])} first reported)" if q in RECAST else "")
    PRINTS.append(dict(
        quarter=q, fy=fy, q=n, published=pub, source=sid, release=day,
        release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
        period_end=PERIOD_END[q], raw=raw,
        rows=dict(statement=d["rows"], eps=d["eps"][0], eps_total=d["tot"][0], shares=d["sh"][0], deferred=d["def"][0], cash=d["cash"][0],
                  investments=d["inv"][0], **{k: d[k][0] for k in ("lti", "debt") if d[k][0]}),
        deferred_prior_row={"source": dps, "row": dpr}, sales_prev_q_row={"source": REL[prev_q][0], "row": D[prev_q]["rows"][0]},
        extra_sources=sorted({REL[prev_q][0], dps} - {sid}, key=lambda s: int(s[2:])),
        sales_b=round(raw["sales_k"] / 1e6, 4), sales_pct=r1(sg), seq_pct=r1(pct(raw["sales_prev_q_k"], raw["sales_k"])),
        deferred_b=round(raw["deferred_k"] / 1e6, 4), deferred_pct=r1(pct(dp, raw["deferred_k"])),
        gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
        opex_pct=r1(ox), opex_gap_pp=r1(ox - sg), eps_q=eq, eps_q_prior=eq0, diluted_shares_m=round(sh / 1000, 3),
        cash_b=round((d["cash"][1][0] + d["inv"][1][0]) / 1e6, 4),
        sales_note=f"revenue {M(raw['sales_k'])} vs {M(raw['sales_prior_k'])} a year earlier, {M(raw['sales_prev_q_k'])} the quarter before (a seasonal business){recast}",
        deferred_note=f"deferred revenue {M(raw['deferred_k'])} ({PERIOD_END[q]}) vs {M(dp)} a year earlier (the balance sheets){seam}",
        eps_note=(f"GAAP diluted EPS from continuing operations {E(eq)} vs {E(eq0)}" + (f" ({E(et)} with discontinued operations)" if et != eq else "")),
        shares_note=f"diluted shares {sh / 1000:,.1f}M" + (" (a loss quarter: the basic count)" if eq < 0 else ""),
        debt_note=f"long-term debt {M(d['debt'][1][0])}" + (f", long-term investments {M(d['lti'][1][0])} apart" if d["lti"][1][0] else ""),
        note=" ".join(f"'{w}'" for w in words) + f" ({q} release)",
        next_print=f"Q{n % 4 + 1} FY{(fy + (1 if n == 4 else 0)) % 100:02d} print ({NEXT_MONTH[n]})"))

# the Q4 prints' full years (each extends the history from its release until the 10-K)
for q, fy in (("Q4 FY07", 2007), ("Q4 FY08", 2008), ("Q4 FY09", 2009)):
    path, d = R[q], D[q]
    c, c0 = d["st"][2], d["st"][3]
    pre = row(path, PRE, 4, d["i"], d["j"])
    tax = row(path, ("Income tax provision (benefit)", "Income tax (benefit) provision"), 4, d["i"], d["j"])
    eps, shy = d["eps"][1][2], round(d["sh"][1][2] / 1000, 3)
    yy = f"FY{fy % 100:02d}"
    assert c["revenue_k"] == IS[fy][fy]["revenue_k"] and eps == FIVE[fy][fy]["eps"] and shy == V[fy - 2007]["diluted_shares_m"][str(fy)], q
    assert c["op_income_k"] == IS[fy][fy]["op_income_k"] and (pre[1][2], tax[1][2]) == STATE[fy], q
    next(p for p in PRINTS if p["quarter"] == q)["fy_actual"] = dict(
        fy=fy, fy_label=yy, eps_normalized=eps, eps_total=d["tot"][1][2], revenue_usd_b=round(c["revenue_k"] / 1e6, 6), diluted_shares_m=shy,
        normalization_note=f"{yy} GAAP diluted EPS from continuing operations {E(eps)} from the {q} release" +
                           (f" ({E(d['tot'][1][2])} with discontinued operations)" if d["tot"][1][2] != eps else ""),
        op_margin=r2(c["op_income_k"] / c["revenue_k"] * 100), op_margin_note=f"{yy} operating income {M(c['op_income_k'])} / revenue {M(c['revenue_k'])} ({q} release)",
        pretax_margin=r2(pre[1][2] / c["revenue_k"] * 100),
        pretax_margin_note=f"{yy} income from continuing operations before income taxes {M(pre[1][2])} / revenue {M(c['revenue_k'])} ({q} release)",
        gross_margin=r2((c["revenue_k"] - c["cost_of_revenue_k"]) / c["revenue_k"] * 100), sales_growth=r1(pct(c0["revenue_k"], c["revenue_k"])),
        tax_rate=round(tax[1][2] / pre[1][2], 3), tax_note=f"{yy} income tax provision {M(tax[1][2])} / pre-tax {M(pre[1][2])}", rows=[pre[0], tax[0]])

# ── guides: each release's guidance table (Table E), its GAAP columns ────────────────────────────────────────────────────────────────
GUIDES = []
LONG = {1: "October 31", 2: "January 31", 3: "April 30", 4: "July 31"}


def cut(path, ln, n=3):
    """The first n cells of a table row, as printed (a word-for-word piece of the row)."""
    return note(path, " | ".join(ln.split(" | ")[:n]))


def table(path):
    L = lines(path)
    i = next(k for k, ln in enumerate(L) if ln.startswith("Range of Estimate"))
    unit = next(1.0 if "In millions" in x else 0.001 for x in reversed(L[i - 8:i]) if "In millions" in x or "In thousands" in x)
    blocks, cur, foot = {}, None, {}
    for ln in L[i + 2:i + 42]:
        m = re.match(r"(Three|Twelve) Months Ending (\w+ \d+, \d{4})", ln)
        f = re.match(r"\[(\w)\] \| (.*)", ln)
        if m:
            cur = blocks.setdefault(ln.strip(), {})
        elif f:
            foot[f.group(1)] = ln
        elif cur is not None and " | " in ln and label(ln) in ("Revenue", "Operating income", "Operating loss", "Operating margin",
                                                             "Diluted earnings per share", "Diluted loss per share"):
            cur[label(ln)] = ln
    return blocks, foot, unit


for q in QUARTERS[4:]:
    path = R[q]
    blocks, foot, unit = table(path)
    n, fy0 = int(q[1]), 2000 + int(q[-2:])
    nn, fy = n % 4 + 1, fy0 + (1 if n == 4 else 0)
    nq = f"Q{nn} FY{fy % 100:02d}"
    hq = f"Three Months Ending {LONG[nn]}, {fy - 1 if nn == 1 else fy}"
    hy = f"Twelve Months Ending July 31, {fy}"
    qb, yb = blocks[hq], blocks[hy]
    note(path, hq), note(path, hy)
    lv = [round(num(x) * unit, 3) for x in qb["Revenue"].split(" | ")[1:3]]
    ya = YEAR_AGO.get(nq) or f"{nq[:2]} FY{int(nq[-2:]) - 1:02d}"
    if nq in ("Q2 FY08", "Q3 FY08", "Q4 FY08"):      # the year-ago quarter without IDMS, from the FY2007 10-K's selected quarterly data
        prior, psrc, prow = QREV[2007][ya], KID[2007], QROW[2007][ya]
    else:
        prior, psrc, prow = D[ya]["st"][0]["revenue_k"], REL[ya][0], D[ya]["rows"][0]
    prior_m = round(prior / 1000, 3)
    sid, acc, pub, day, acc_t = REL[q]
    eq = next(k for k in qb if k.startswith("Diluted"))
    er = yb["Diluted earnings per share"]
    ec = er.split(" | ")
    ng = [c for c in ec if re.fullmatch(r"\(?\d+\.\d\d\)?", c.strip())][-2:]
    fk = re.search(r"\[(\w)\]", er).group(1)
    ft = quote(path, foot[fk].split(" | ", 1)[1])
    g = dict(fy=fy, published=pub, source=sid, doc=f"{q} release", quarter=nq, level_stated=True, level_m=lv, prior_label=ya, prior_sales_m=prior_m,
             prior_source=psrc, prior_row=prow, yoy_pct=[r1((x / prior_m - 1) * 100) for x in lv],
             quote=f"{hq}: {cut(path, qb['Revenue'])}", display=f"{hq}: {cut(path, qb[eq])}",
             eps_guide=[num(x) for x in ec[1:3]], eps_quote=f"{hy}: {cut(path, er)}", eps_guide_note="GAAP diluted EPS, as published",
             eps_non_gaap=f"non-GAAP {ng[0]} to {ng[1]}", eps_adjustments=ft,
             rev_guide_m=[round(num(x) * unit, 3) for x in yb["Revenue"].split(" | ")[1:3]], rev_quote=f"{hy}: {cut(path, yb['Revenue'])}",
             op_income_guide_m=[round(num(x) * unit, 3) for x in yb["Operating income"].split(" | ")[1:3]],
             op_income_quote=f"{hy}: {cut(path, yb['Operating income'])}")
    if "Operating margin" in yb:
        mr = cut(path, yb["Operating margin"])
        g.update(op_margin_guide_pct=[float(x.strip().rstrip("%")) for x in mr.split(" | ")[1:3]], margin_row=f"{hy}: {mr}")
    if "discontinued" in ft:
        g["note"] = (f"the GAAP range includes a net gain from discontinued operations (IDMS) and no filing to date prints it without that gain, so it is used "
                     f"as published; the history is EPS from continuing operations")
    if q == "Q4 FY07":
        g["prior_note"] = "as first reported, before IDMS was reclassified"
    GUIDES.append(g)
GROWTH = {  # the growth rates the releases print for the same quarter ranges, against the ones computed here (a check, display only)
    "Q1 FY08": ("Revenue of $833 million to $848 million, or growth of 11 percent to 13 percent.", 11, 13),
    "Q4 FY08": ("Revenue of $480 million to $492 million, or growth of 8 percent to 11 percent.", 8, 11),
    "Q1 FY09": ("Revenue of $860 million to $880 million, or growth of 3 percent to 5 percent.", 3, 5),
    "Q4 FY09": ("Revenue of $479 million to $493 million, or growth of zero to 2 percent.", 0, 2),
    "Q1 FY10": ("Revenue of $800 million to $835 million, or growth of 1 to 6 percent.", 1, 6)}
for q, (s, lo, hi) in GROWTH.items():
    g = next(x for x in GUIDES if x["doc"] == f"{q} release")
    quote(R[q], s)
    assert abs(g["yoy_pct"][0] - lo) <= 0.6 and abs(g["yoy_pct"][1] - hi) <= 0.6, (q, g["yoy_pct"])
    g["growth_quote"] = s

# ── splits: Yahoo's two events inside the ten years before 2008 ─────────────────────────────────────────────────────────────────────
SPLITS = [dict(published="1999-10-12", source="IN3", effective="1999-10-01", ratio=3, label="three-for-one",
               note="Yahoo's split event of 1999-10-01 (3:1), the first trading day on the new basis; the FY1999 10-K's quarterly prices are on it"),
          dict(published="2006-09-15", source="IN10", effective="2006-07-07", ratio=2, label="two-for-one",
               note="Yahoo's split event of 2006-07-07 (2:1), the first trading day on the new basis; the FY2006 10-K prints every per-share figure on it. The FY2007 10-K: '"
                    + SPLIT_2006 + "'")]

# ── prices printed in the 10-Ks: the quarterly high and low sale prices, for the check of the price series (price_check_intu.py) ──────
PRICES = {}
for fy, fyears, basis in ((1997, (1996, 1997), "before 1999-10-01"), (1998, (1997, 1998), "before 1999-10-01"), (1999, (1998, 1999), "from 1999-10-01"),
                          (2001, (2000, 2001), "from 1999-10-01"), (2003, (2002, 2003), "from 1999-10-01"), (2005, (2004, 2005), "from 1999-10-01"),
                          (2007, (2006, 2007), "from 2006-07-07"), (2009, (2008, 2009), "from 2006-07-07")):
    path = K[fy]
    v = []
    if fy <= 1999:
        t = text(path)
        t0 = t[re.search(r"(?i)high low -", t).start():][:1100]
        for m in re.finditer(r"(First|Second|Third|Fourth) quarter\.{2,} \$?\s*([\d.]+) \$?\s*([\d.]+)", t0):
            note(path, m.group(0)), v.append([float(m.group(2)), float(m.group(3))])
    else:
        L = lines(path)
        for ln in L:
            if re.match(r"(First|Second|Third|Fourth) quarter \| ", ln) and len(nums(ln)) == 2 and len(v) < 8:
                note(path, ln), v.append(nums(ln))
    assert len(v) == 8, (fy, v)
    PRICES[KID[fy]] = dict(basis=basis, quarters={f"Q{k % 4 + 1} FY{fyears[k // 4]}": v[k] for k in range(8)})
CLOSES = [("IN12", 2008, "The closing price of Intuit’s common stock on August 29, 2008 was $30.07.", "2008-08-29", 30.07),
          ("IN13", 2009, "The closing price of Intuit’s common stock on August 31, 2009 was $27.77.", "2009-08-31", 27.77),
          ("IN12", 2008, "based on the closing price of $30.69 reported by the NASDAQ Global Select Market on that date", "2008-01-31", 30.69),
          ("IN13", 2009, "based on the closing price of $22.65 reported by the NASDAQ Global Select Market on that date", "2009-01-30", 22.65)]
for sid, fy, s, _, _ in CLOSES:
    quote(K[fy], s)

SUPPORT = {
    "IN1": "quarterly stock prices for fiscal 1996-1997 (the price check)", "IN2": "the balance sheets of July 1997 and 1998 (rule T), stock prices for fiscal 1997-1998",
    "IN3": "the statements of operations for fiscal 1997-1999 (rule T), stock prices after the three-for-one split", "IN4": "the statements of operations for fiscal 1998-2000 (rule T)",
    "IN5": "the statements of operations for fiscal 1999-2001 (rule T, the one-off test on 1999)", "IN6": "the statements for fiscal 2000-2002 (rule T, the one-off tests on 2000 and 2001), the five-year summary with fiscal 1998",
    "IN7": "the statements of operations for fiscal 2001-2003 (rule T)", "IN8": "the statements of operations for fiscal 2002-2004 (rule T, the one-off test on 2002)",
    "IN9": "the statements for fiscal 2003-2005 (rule T, the diluted shares of 2003)", "IN10": "the statements for fiscal 2004-2006 (rule T, the diluted shares of 2004), the 2006 split basis",
    "IN11": "the fiscal 2007 history vintage (five-year summary 2003-2007, statements 2005-2007), segments, the quarters of fiscal 2006-2007 without IDMS",
    "IN12": "the fiscal 2008 history vintage (five-year summary 2004-2008, statements 2006-2008), segments",
    "IN13": "the fiscal 2009 history vintage (five-year summary 2005-2009, statements 2007-2009), segments"}
for k, v in SUPPORT.items():
    SRC[k]["supports"] = v

facts = {
    "_doc": ("Point-in-time fact sheet for INTU retrospectives (retro/build_intu.py), generated by retro/generators/intu/gen_intu.py from Intuit Inc.'s "
             "own filings: every raw figure is the row string it appears in (kept in 'rows'), checked against its filing, and every growth rate, "
             "margin and rule-T value is computed from those figures. Every value carries a source with the date it became public (EDGAR's "
             "acceptance time in ET; after the close, the next trading day)."),
    "ticker": "INTU", "company": "Intuit Inc.", "cik": "0000896878",
    "sources": dict(sorted(SRC.items(), key=lambda kv: int(kv[0][2:]))),
    "fiscal_calendar": {"note": "the fiscal year ends on July 31 and carries the year it ends in (each 10-K: 'July 31' balance sheets)", "month_day": "07-31"},
    "price_basis": ("Yahoo's INTU series is adjusted for the three-for-one split of 1999-10-01 and the two-for-one split of 2006-07-07 and books none after "
                    "them, so every 2008-2009 close is the price as traded; per-share facts published before a split are put on the AS_OF basis by the "
                    "builder (splits)"),
    "history_vintages": V, "prints": PRINTS, "guides": GUIDES,
    "dividends": [], "events": [], "company_names": [], "distributions": [], "splits": SPLITS,
    "one_off_tests": ONE_OFF, "rule_t": RULE_T,
    "printed_prices": {"note": "high and low sale prices by fiscal quarter as each 10-K prints them, and closing prices the 10-Ks state", "quarters": PRICES,
                       "closes": [dict(source=s, date=d, close=c, quote=t) for s, _, t, d, c in CLOSES]},
}
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_intu.json"), "w", encoding="utf-8") as fh:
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
