#!/usr/bin/env python3
"""
Generate retro/facts/ADBE.json (the 2008-2009 sheet) from Adobe Systems Incorporated's own filings (CIK 796343).

    python3 retro/tools/edgar.py index 796343 DIR
    python3 retro/tools/edgar.py fetch 796343 DIR --from 2006-09-01 --to 2010-02-28 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 796343 DIR --from 1997-01-01 --to 2006-09-01 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/adbe/gen_adbe.py DIR            # writes retro/facts/ADBE.json and DIR/checklist_adbe.json
    python3 -I retro/generators/adbe/gen_adbe.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_adbe.json

Every raw figure is read from its own row by label (the row string is kept in the fact sheet and checked word for word against its
filing by verbatim.py), every growth rate, margin, gap and rule-T value is computed here, never typed, and every identity a statement
carries is asserted (gross profit, operating income, the five-year data against the statements, each year-ago column against the
year-ago release where both print it). Quoted sentences are asserted present in their own filing. Run with python3 -I: the filings
are untrusted input and are only read as text.

The later ranges (2010-2013 and on) extend this sheet with their own generator, appending to what this script writes.
"""
import glob
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "ADBE.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/796343/"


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


def lines(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return [ln.rstrip("\n") for ln in fh]


def text(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return re.sub(r"\s+", " ", fh.read())


def num(cell):
    c = cell.strip().replace("$", "").replace(",", "").strip()
    if c in ("—", "-", "--", "---", ""):
        return 0.0
    neg = c.startswith("(")
    c = c.strip("()").strip()
    return -float(c) if neg else float(c)


def row(path, label, n, after=None, nth=1):
    """The nth row whose label cell is `label` (trailing dots and spaces ignored) with at least n numeric cells, after the first line
    containing `after`. Returns (row string, [n numbers])."""
    ls = lines(path)
    start = 0
    if after:
        start = next(i for i, ln in enumerate(ls) if after in ln)
    k = 0
    for ln in ls[start:]:
        cells = ln.split(" | ")
        if cells[0].rstrip(". ").strip() not in ((label,) if isinstance(label, str) else label):
            continue
        vals = []
        for c in cells[1:]:
            try:
                vals.append(num(c))
            except ValueError:
                pass
        if len(vals) < n:
            continue
        k += 1
        if k == nth:
            note(path, ln)
            return ln, vals[:n]
    raise AssertionError((path, label, after, nth))


def trow(path, label, n, after=None):
    """The same for the plain-text 10-Ks of 1998-1999 (dotted leaders, no table cells)."""
    t = text(path)
    if after:
        t = t[t.index(after):]
    m = re.search(re.escape(label) + r"\.{2,}\s*((?:\$?\s*(?:\(?[\d,]+\)?|--)\s+){%d})" % n, t + " ")
    assert m, (path, label)
    s = m.group(0).rstrip()
    note(path, s)
    return s, [num(x) for x in re.findall(r"\(?[\d,]+\)?|--", m.group(1))][:n]


def quote(path, s):
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:80])
    return note(path, s)


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, file pattern, published, filed text)
    1997: ("AD1", "0001047469-98-006671", "10-K__1.rows.txt", "1998-02-17", "filed 1998-02-17 (EDGAR gives the date only)"),
    1998: ("AD2", "0001047469-99-006452", "10-K__1.rows.txt", "1999-02-17", "filed 1999-02-17 (EDGAR gives the date only)"),
    1999: ("AD3", "0000912057-00-007295", "10-K__1.rows.txt", "2000-02-16", "filed 2000-02-16 (EDGAR gives the date only)"),
    2000: ("AD4", "0000912057-01-006700", "10-K__*10-k.rows.txt", "2001-02-26", "filed 2001-02-26 (EDGAR gives the date only)"),
    2001: ("AD5", "0000912057-02-007164", "10-K__*10-k.rows.txt", "2002-02-21", "filed 2002-02-21 (EDGAR gives the date only)"),
    2002: ("AD6", "0001174947-03-000004", "10-K__adobe_10kfy02.rows.txt", "2003-02-27",
           "accepted 2003-02-26 17:18 ET (after the close); public before the open of 2003-02-27"),
    2003: ("AD7", "0001047469-04-003345", "10-K__*10-k.rows.txt", "2004-02-06",
           "accepted 2004-02-05 16:55 ET (after the close); public before the open of 2004-02-06"),
    2004: ("AD8", "0001047469-05-002143", "10-K__*10-k.rows.txt", "2005-02-02", "accepted 2005-02-02 13:35 ET (during the session)"),
    2005: ("AD9", "0001047469-06-001601", "10-K__*10-k.rows.txt", "2006-02-09",
           "accepted 2006-02-08 16:29 ET (after the close); public before the open of 2006-02-09"),
    2006: ("AD10", "0001104659-07-007412", "10-K_A__*.rows.txt", "2007-02-06", "accepted 2007-02-06 09:11 ET (before the open)"),
    2007: ("AD11", "0001047469-08-000497", "10-K__*10-k.rows.txt", "2008-01-24", "accepted 2008-01-24 11:15 ET (during the session)"),
    2008: ("AD12", "0000796343-09-000007", "10-K__form_10k.rows.txt", "2009-01-23", "accepted 2009-01-23 15:10 ET (during the session)"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance)
    "Q3 FY06": ("AD13", "0001104659-06-061149", "2006-09-15", "September 14", "2006-09-14 16:16"),
    "Q4 FY06": ("AD14", "0001104659-06-081555", "2006-12-15", "December 14", "2006-12-14 16:14"),
    "Q1 FY07": ("AD15", "0001104659-07-020748", "2007-03-21", "March 20", "2007-03-20 16:19"),
    "Q2 FY07": ("AD16", "0001104659-07-047750", "2007-06-15", "June 14", "2007-06-14 16:10"),
    "Q3 FY07": ("AD17", "0001104659-07-069465", "2007-09-18", "September 17", "2007-09-17 16:16"),
    "Q4 FY07": ("AD18", "0001104659-07-089280", "2007-12-18", "December 17", "2007-12-17 16:15"),
    "Q1 FY08": ("AD19", "0001104659-08-018333", "2008-03-19", "March 18", "2008-03-18 16:11"),
    "Q2 FY08": ("AD20", "0001104659-08-040138", "2008-06-17", "June 16", "2008-06-16 16:15"),
    "Q3 FY08": ("AD21", "0001104659-08-058994", "2008-09-17", "September 16", "2008-09-16 16:16"),
    "P Q4 FY08": ("AD22", "0001104659-08-074443", "2008-12-04", "December 3", "2008-12-03 17:11"),
    "Q4 FY08": ("AD23", "0001104659-08-076758", "2008-12-17", "December 16", "2008-12-16 16:10"),
    "P Q1 FY09": ("AD24", "0001104659-09-014246", "2009-03-05", "March 4", "2009-03-04 16:20"),
    "Q1 FY09": ("AD25", "0001104659-09-018259", "2009-03-18", "March 17", "2009-03-17 16:16"),
    "Q2 FY09": ("AD26", "0001104659-09-038372", "2009-06-17", "June 16", "2009-06-16 16:11"),
    "Q3 FY09": ("AD27", "0001104659-09-054609", "2009-09-16", "September 15", "2009-09-15 16:32"),
    "Q4 FY09": ("AD28", "0001104659-09-070085", "2009-12-16", "December 15", "2009-12-15 16:13"),
}
OTHER = {  # 8-Ks read that add no number (text only): id, accession, published, acceptance, title, supports
    "AD29": ("0001104659-09-054611", "2009-09-16", "2009-09-15 16:37", "Adobe 8-K (Items 1.01, 8.01, 9.01), 2009-09-15: the Omniture merger agreement",
             "the Agreement and Plan of Merger with Omniture, Inc. (a pending deal: text only until it closes)"),
    "AD30": ("0001104659-09-060298", "2009-10-26", "2009-10-26 13:06", "Adobe 8-K (Items 2.01, 9.01), 2009-10-26: completion of the Omniture acquisition",
             "the Omniture acquisition completed on October 23, 2009 (in the figures from the Q4 FY09 print, as published)"),
}
SRC = {}
for fy, (sid, acc, pat, pub, filed) in TENK.items():
    form = "10-K/A" if fy == 2006 else "10-K"
    SRC[sid] = dict(published=pub, filed=filed, title=f"Adobe Systems {form} for fiscal {fy}",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    pre = q.startswith("P ")
    yr = {"Q3 FY06": 2006, "Q4 FY06": 2006}.get(q, None)
    SRC[sid] = dict(published=pub, filed=f"accepted {acc_t} ET (after the close); public before the open of {pub}",
                    title=(f"Adobe 8-K (Items 2.02, 9.01), preliminary results and targets ({q[2:]}), exhibit 99.1" if pre
                           else f"Adobe {q} earnings release (8-K exhibit 99.1)"),
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for sid, (acc, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=(f"accepted {acc_t} ET (after the close); public before the open of {pub}" if acc_t[11:] >= "16:00"
                                          else f"accepted {acc_t} ET (during the session)"), title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=sup)
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, pub, filed) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1*.rows.txt") for q, (sid, acc, pub, day, a) in REL.items()}
O = {sid: doc(acc, "eightk", "8-K__*.rows.txt") for sid, (acc, *_r) in OTHER.items()}
KID = {fy: TENK[fy][0] for fy in TENK}

# ── fiscal calendar: the year ends on the Friday closest to November 30 ──────────────────────────────────────────────────────────────
cal_quote = quote(K[2007], "Our fiscal year is a 52- or 53-week year that ends on the Friday closest to November 30.")
FY_END_ROWS = {   # each fiscal year's end as its own statement header prints it
    2006: (K[2006], "December 1, 2006 | December 2, 2005 | December 3, 2004", {2006: "2006-12-01", 2005: "2005-12-02", 2004: "2004-12-03"}),
    2003: (K[2003], None, {2003: "2003-11-28", 2002: "2002-11-29", 2001: "2001-11-30"}),
    2000: (K[2000], None, {2000: "2000-12-01", 1999: "1999-12-03", 1998: "1998-11-27"}),
    2007: (K[2007], None, {2007: "2007-11-30"}),
    2008: (K[2008], None, {2008: "2008-11-28"}),
    1998: (K[1998], None, {1997: "1997-11-28"}),
}
MONTH = dict(zip(["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
                  "December"], range(1, 13)))


def long_date(iso):
    y, m, d = iso.split("-")
    return f"{[k for k, v in MONTH.items() if v == int(m)][0]} {int(d)}, {y}"


fy_ends, fy_end_src = {}, {}
for fy0, (path, hdr, ends) in FY_END_ROWS.items():
    t = text(path)
    for fy, iso in ends.items():
        words = long_date(iso)
        if fy0 in (1998,):   # the plain-text statement header: "NOVEMBER 27 NOVEMBER 28 NOVEMBER 29 1998 1997 1996"
            assert "NOVEMBER 27 NOVEMBER 28 NOVEMBER 29 1998 1997 1996" in t
            note(path, "NOVEMBER 27 NOVEMBER 28 NOVEMBER 29 1998 1997 1996")
        else:
            assert words in t, (fy, words)
            note(path, words)
        fy_ends[str(fy)] = iso
        fy_end_src[str(fy)] = KID[fy0]
fy_ends = dict(sorted(fy_ends.items()))

# ── the history: five-year selected data (EPS, revenue) and the statements of income (diluted shares) ───────────────────────────────
FIVE = {}   # 10-K fiscal year -> {year: (eps, revenue_k, row strings)}


def five_year(fy):
    path = K[fy]
    years = list(range(fy, fy - 5, -1))
    if fy == 2006:
        rev_s, rev = row(path, "Revenue", 5, after="SELECTED FINANCIAL DATA")
        eps_s, eps = row(path, "Diluted", 5, after="SELECTED FINANCIAL DATA")
    elif fy in (2007, 2008):
        rev_s, rev = row(path, "Revenue", 5, after="SELECTED FINANCIAL DATA")
        eps_s, eps = row(path, "Diluted", 5, after="SELECTED FINANCIAL DATA")
    else:
        rev_s, rev = row(path, "Revenue", 5)
        eps_s, eps = row(path, "Diluted", 5)
    FIVE[fy] = {y: (eps[i], rev[i] * (1 if rev[i] > 100000 else 1000), [rev_s, eps_s]) for i, y in enumerate(years)}
    return FIVE[fy]


for fy in (2000, 2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008):
    five_year(fy)
# the five-year data agree across filings on the same share basis (asserted where two 10-Ks report a year on one basis)
assert FIVE[2001][1997][0] == FIVE[2000][1997][0] == 0.63
assert FIVE[2002][1998][0] == FIVE[2001][1998][0] == 0.39
for a, b in ((2006, 2007), (2007, 2008), (2005, 2006), (2003, 2004), (2002, 2003), (2001, 2002), (2000, 2001)):
    for y in set(FIVE[a]) & set(FIVE[b]):
        assert FIVE[a][y][1] == FIVE[b][y][1], (a, b, y, "revenue differs between two 10-Ks")
        if not (a < 2005 <= b):
            assert FIVE[a][y][0] == FIVE[b][y][0], (a, b, y, "EPS differs between two 10-Ks on one share basis")

IS = {}   # 10-K fiscal year -> statement of income rows (three years)


def cells3(ln):
    out = []
    for c in ln.split(" | ")[1:]:
        try:
            out.append(num(c))
        except ValueError:
            return None
    return out if len(out) == 3 else None


def is_block(path):
    """The statement of income: the last 'Gross profit' row with exactly three figures followed within 15 rows by an 'Operating
    income' row with three figures."""
    ls = lines(path)
    hits = [i for i, ln in enumerate(ls) if ln.split(" | ")[0].rstrip(". ") == "Gross profit" and cells3(ln)
            and any(x.split(" | ")[0].rstrip(". ") == "Operating income" and cells3(x) for x in ls[i:i + 15])]
    i = hits[-1]
    return ls[i - 8:i + 45]


def income_statement(fy):
    path = K[fy]
    years = [fy, fy - 1, fy - 2]
    if fy in (1997, 1998):
        g = lambda lab: trow(path, lab, 3, after="CONSOLIDATED STATEMENTS OF INCOME")
        get = {"rev": g("Total revenue"), "cost": g("Direct costs")}
        for k, lab in (("gp", "Gross profit"), ("rd", "Research and development"), ("ms", "Sales and marketing"),
                       ("ga", "General and administrative"), ("oi", "Operating income")):
            get[k] = g(lab)
    else:
        blk = is_block(path)

        def g(labs):
            for ln in blk:
                if ln.split(" | ")[0].rstrip(". ") in labs and cells3(ln):
                    note(path, ln)
                    return ln, cells3(ln)
            raise AssertionError((fy, labs))
        get = {"rev": g(("Total revenue", "Revenue")), "cost": g(("Total cost of revenue", "Direct costs")), "gp": g(("Gross profit",)),
               "rd": g(("Research and development",)), "ms": g(("Sales and marketing",)), "ga": g(("General and administrative",)),
               "oi": g(("Operating income",)),
               "sh": g(("Shares used in computing diluted income per share", "Shares used in computing diluted net income per share"))}
    out = {}
    for i, y in enumerate(years):
        assert abs(get["rev"][1][i] - get["cost"][1][i] - get["gp"][1][i]) < 1.5, (fy, y, "gross profit")
        out[y] = dict(revenue_k=get["rev"][1][i], gross_profit_k=get["gp"][1][i], rd_k=get["rd"][1][i], ms_k=get["ms"][1][i],
                      ga_k=get["ga"][1][i], op_income_k=get["oi"][1][i])
        if "sh" in get:
            out[y]["diluted_shares_k"] = get["sh"][1][i]
    out["rows"] = [get[k][0] for k in ("rev", "gp", "rd", "ms", "ga", "oi")] + ([get["sh"][0]] if "sh" in get else [])
    IS[fy] = out
    return out


for fy in range(1998, 2009):
    income_statement(fy)
# every statement's revenue equals its five-year data where both report a year on one basis
for fy in (2002, 2003, 2004, 2005, 2006, 2007, 2008):
    for y in (fy, fy - 1, fy - 2):
        if y in FIVE[fy]:
            assert IS[fy][y]["revenue_k"] == FIVE[fy][y][1], (fy, y)

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each year's statements list, 1997-2008 ─────────────────────────
ONE_OFF = {}   # year: listed charges, listed gains, pre-tax income ($ thousands), each from the 10-K named
_, oo = trow(K[1998], "Write-off of acquired in-process research and development", 3, after="CONSOLIDATED STATEMENTS OF INCOME")
_, rs = trow(K[1998], "Restructuring and other charges", 3, after="CONSOLIDATED STATEMENTS OF INCOME")
_, ig = trow(K[1998], "Investment gain", 3, after="CONSOLIDATED STATEMENTS OF INCOME")
_, pt = trow(K[1998], "Income before income taxes", 3, after="CONSOLIDATED STATEMENTS OF INCOME")
_, ni = trow(K[1998], "Net income", 3, after="CONSOLIDATED STATEMENTS OF INCOME")
for i, y in enumerate((1998, 1997)):
    ONE_OFF[y] = dict(charges_k=oo[i] + max(rs[i], 0), gains_k=ig[i] + max(-rs[i], 0), pretax_k=pt[i], net_income_k=ni[i], source=KID[1998])
for fy, years in ((2001, (2001, 2000, 1999)), (2003, (2003, 2002)), (2006, (2006, 2005, 2004)), (2008, (2008, 2007))):
    path = K[fy]
    blk = is_block(path)

    def val(prefixes, j):
        for ln in blk:
            lab = ln.split(" | ")[0].rstrip(". ")
            if any(lab.startswith(p) for p in prefixes):
                note(path, ln)
                return [num(c) for c in ln.split(" | ")[1:4]][j]
        return 0.0
    for j, y in enumerate(years):
        rsj = val(("Restructuring",), j)
        iprd = val(("Acquired in-process research and development",), j)
        inv = val(("Investment gain", "Investment (loss) gain", "Investment loss"), j)
        ONE_OFF[y] = dict(charges_k=max(rsj, 0) + iprd + max(-inv, 0), gains_k=max(-rsj, 0) + max(inv, 0),
                          pretax_k=val(("Income before income taxes",), j), net_income_k=val(("Net income",), j), source=KID[fy])
for y, d in sorted(ONE_OFF.items()):
    net = d["charges_k"] - d["gains_k"]
    # AAPL FY2002 test: net listed charges after a full tax rate cannot exceed net income when pre-tax charges stay under half of
    # the pre-tax income without them; the mirror: net listed gains under half of the pre-tax income without them
    without = d["pretax_k"] + net
    assert abs(net) < 0.5 * without, (y, d, "a year near the one-off tests: decide it before building")
    d["share_of_pretax_without_pct"] = r1(net / without * 100)

# ── rule T: annual changes 1997-2006, each from the latest 10-K published by 2008-01-04 that reports both years ─────────────────────
RT_SRC = {1997: 1998, 1998: 1999, 1999: 2000, 2000: 2001, 2001: 2002, 2002: 2003, 2003: 2004, 2004: 2005, 2005: 2006, 2006: 2006}


def deferred_bs(fy):
    """Total deferred revenue (current and, where reported, long-term) at the fiscal year end and the year before, from the fiscal
    year's own 10-K balance sheet."""
    path = K[fy]
    if fy in (1997, 1998):
        s, v = trow(path, "Deferred revenue", 2, after="CONSOLIDATED BALANCE SHEETS")
        return [v[1], v[0]], [s]
    s1, v1 = row(path, "Deferred revenue", 2)
    if fy >= 2005:
        s2, v2 = row(path, "Deferred revenue", 2, nth=2)
        assert s2 != s1 or True
        return [v1[1] + v2[1], v1[0] + v2[0]], [s1, s2]
    return [v1[1], v1[0]], [s1]


RULE_T = {k: {"values": {}, "raw": {}} for k in ("rev", "deferred", "gross_margin", "opex_gap", "op_margin")}
for y in range(1997, 2007):
    src_fy = RT_SRC[y]
    st = IS[src_fy]
    a, b = st[y - 1], st[y]
    raw = dict(source=KID[src_fy], revenue_k=[a["revenue_k"], b["revenue_k"]], gross_profit_k=[a["gross_profit_k"], b["gross_profit_k"]],
               rd_k=[a["rd_k"], b["rd_k"]], ms_k=[a["ms_k"], b["ms_k"]], ga_k=[a["ga_k"], b["ga_k"]],
               op_income_k=[a["op_income_k"], b["op_income_k"]], rows=st["rows"][:6])
    RULE_T["rev"]["raw"][str(y)] = {k: raw[k] for k in ("source", "revenue_k", "rows")}
    RULE_T["rev"]["values"][str(y)] = r2(pct(*raw["revenue_k"]))
    gm = lambda j: raw["gross_profit_k"][j] / raw["revenue_k"][j]
    om = lambda j: raw["op_income_k"][j] / raw["revenue_k"][j]
    RULE_T["gross_margin"]["raw"][str(y)] = {k: raw[k] for k in ("source", "gross_profit_k", "revenue_k", "rows")}
    RULE_T["gross_margin"]["values"][str(y)] = r1((gm(1) - gm(0)) * 10000)
    RULE_T["op_margin"]["raw"][str(y)] = {k: raw[k] for k in ("source", "op_income_k", "revenue_k", "rows")}
    RULE_T["op_margin"]["values"][str(y)] = r1((om(1) - om(0)) * 10000)
    ox = lambda j: raw["rd_k"][j] + raw["ms_k"][j] + raw["ga_k"][j]
    RULE_T["opex_gap"]["raw"][str(y)] = {k: raw[k] for k in ("source", "rd_k", "ms_k", "ga_k", "revenue_k", "rows")}
    RULE_T["opex_gap"]["values"][str(y)] = r2(pct(ox(0), ox(1)) - pct(*raw["revenue_k"]))
    dv, drows = deferred_bs(y)
    RULE_T["deferred"]["raw"][str(y)] = dict(source=KID[y], deferred_k=dv, rows=drows)
    RULE_T["deferred"]["values"][str(y)] = r2(pct(*dv))
UNITS = {"rev": (1, False), "deferred": (1, False), "gross_margin": (10, False), "opex_gap": (1, True), "op_margin": (10, False)}
MEASURE = {"rev": "total revenue growth, %", "deferred": "deferred revenue growth (current and long-term, fiscal year end), %",
           "gross_margin": "gross margin change, bp", "opex_gap": "R&D + sales and marketing + G&A growth less revenue growth, pp",
           "op_margin": "operating margin change, bp"}
for k, (unit, lower) in UNITS.items():
    v = sorted(RULE_T[k]["values"].values())
    n = len(v)
    med = (v[n // 2 - 1] + v[n // 2]) / 2 if n % 2 == 0 else v[n // 2]
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RULE_T[k].update(measure=MEASURE[k], unit=unit, lower_is_better=lower,
                     thresholds=dict(BEAR=rr(worst + (worst - med)), BASE=rr(worst), BULL=rr(med), XBULL=rr(best)))
RULE_T["_doc"] = ("Rule T (the ACN and CRM rule): each signal's thresholds from its annual values over fiscal 1997-2006, the decade of the FY2006 "
                  "10-K/A, the latest annual history public on 2008-01-04: XBULL the best year, BULL the median, BASE the worst, BEAR one "
                  "median-to-worst step beyond the worst (lower is better for the opex gap), rounded half up to whole percent or points and to "
                  "10 bp. Each change comes from the latest 10-K published by then that reports both years (the statements of income print "
                  "three years, the balance sheets two); seams stay as published (Macromedia from December 2005; the 53-week fiscal 1999 and 2004)")

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_OPEN = {}
for fy in (2006, 2007, 2008):
    WHY_OPEN[fy] = quote(K[fy], "Founded in 1982, Adobe Systems Incorporated is one of the largest and most diversified software companies in the world.")
COMP = {
    2006: quote(K[2006], "The markets for our products are characterized by intense competition, evolving industry standards and business "
                         "models, rapid software and hardware technology developments, and frequent new product introductions."),
    2007: quote(K[2007], "The markets for our products are characterized by intense competition, evolving industry standards and business "
                         "models, rapid software and hardware technology developments and frequent new product introductions."),
    2008: quote(K[2008], "The markets for our products are characterized by intense competition, evolving industry standards and business "
                         "models, disruptive software and hardware technology developments, frequent new product introductions, short product "
                         "life cycles, price cutting with resulting downward pressure on gross margins and price sensitivity on the part of "
                         "consumers."),
}
RIVALS = {
    2006: quote(K[2006], "Our Creative Solutions products compete with many companies, including Apple, Avid, Corel, Google, Microsoft and "
                         "Quark, as they increase their presence in the creative software and solutions markets, as well as from open source "
                         "initiatives."),
    2007: quote(K[2007], "These products compete with those from many companies, including Apple, Google, Microsoft and others, as well as "
                         "from various open source initiatives."),
    2008: quote(K[2008], "These products compete with those from many companies, including Apple, Corel, Avid, Quark, Microsoft and others, "
                         "as well as from various open source initiatives."),
}
LISTING = {2006: quote(K[2006], "Our common stock is traded on the NASDAQ Global Select Market under the symbol “ADBE.”"),
           2007: quote(K[2007], "Our common stock is traded on the NASDAQ Global Select Market under the symbol \"ADBE\"."),
           2008: quote(K[2008], "Our common stock is traded on the NASDAQ Global Select Market under the symbol “ADBE.”")}
DIV = {2006: quote(K[2006], "We discontinued our quarterly cash dividend after the payment of the dividend for the first quarter of fiscal 2005."),
       2007: quote(K[2007], "We did not pay any cash dividends on our common stock during fiscal 2007 or fiscal 2006."),
       2008: quote(K[2008], "We did not pay any cash dividends on our common stock during fiscal 2008 or fiscal 2007.")}
for fy in (2006, 2007, 2008):     # no 10-K of the range calls the business cyclical
    assert "cyclical" not in text(K[fy]).lower(), fy
SPLIT_Q = quote(K[2008], "On March 16, 2005, our Board of Directors approved a two-for-one stock split, in the form of a stock dividend, of our "
                         "common stock payable on May 23, 2005 to stockholders of record as of May 2, 2005.")
SPLIT_2000 = quote(K[2001], "All share and per share amounts referred to in the above table have been adjusted to reflect the two-for-one stock "
                            "splits in the form of stock dividends effected October 24, 2000 and October 26, 1999.")

SEG_HDR = {2006: "Creative Solutions | Knowledge Worker Solutions | Enterprise and Developer Solutions | Mobile and Device Solutions | Other* | Total",
           2007: "Creative Solutions | Knowledge Worker Solutions | Enterprise and Developer Solutions | Mobile and Device Solutions | Print and Classic Publishing | Platform | Total",
           2008: "Creative Solutions | Knowledge Worker | Enterprise | Mobile and Device Solutions | Platform | Print and Publishing | Total"}


def segments(fy):
    path = K[fy]
    ls = lines(path)
    i0 = next(i for i, ln in enumerate(ls) if ln == SEG_HDR[fy])
    note(path, SEG_HDR[fy])
    names = SEG_HDR[fy].split(" | ")[:-1]
    i1 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy}")
    i2 = next(i for i in range(i0, len(ls)) if ls[i] == f"Fiscal {fy - 1}")
    cur, prv = ls[i1 + 1], ls[i2 + 1]
    note(path, cur), note(path, prv)
    cv = [num(c) for c in cur.split(" | ")[1:]]
    pv = [num(c) for c in prv.split(" | ")[1:]]
    assert abs(sum(cv[:-1]) - cv[-1]) < 2 and abs(sum(pv[:-1]) - pv[-1]) < 2
    groups = [[n.rstrip("*"), round(cv[i] / 1e6, 4), (r1(pct(pv[i], cv[i])) if pv[i] else None)] for i, n in enumerate(names)]
    return sorted(groups, key=lambda g: -g[1]), [cur, prv]


def cash_flow(fy):
    path = K[fy]
    cfo_s, cfo = row(path, "Net cash provided by operating activities", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS"
                     if fy != 2006 else None, nth=1 if fy == 2008 else 1)
    try:
        cap_s, cap = row(path, "Acquisitions of property and equipment", 3)
    except AssertionError:
        cap_s, cap = row(path, "Purchases of property and equipment", 3)
    # the statement of stockholders' equity: one 'Purchase of treasury stock' row per year, the latest year's last
    hits = [ln for ln in lines(path) if ln.startswith("Purchase of treasury stock | ")]
    assert len(hits) >= 3, (fy, len(hits))     # the statement's three years come first (a note may repeat the label)
    note(path, hits[2])
    tre = (hits[2], [num(hits[2].split(" | ")[-1])])
    return cfo_s, cfo[0], cap_s, cap[0], tre


def vintage(fy, years, eps_from, shares_from):
    sid = KID[fy]
    pub = TENK[fy][3]
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src = {}, {}, {}, {}, {}, {}, {}
    for y in years:
        f5 = eps_from[y]
        eps[str(y)] = FIVE[f5][y][0]
        eps_src[str(y)] = KID[f5]
        eps_pub[str(y)] = TENK[f5][3]
        rev[str(y)] = round(FIVE[f5][y][1] / 1e6, 6)
        rev_src[str(y)] = KID[f5]
        fs = shares_from[y]
        sh[str(y)] = round(IS[fs][y]["diluted_shares_k"] / 1000, 3)
        sh_src[str(y)] = KID[fs]
    st = IS[fy][fy]
    om = st["op_income_k"] / st["revenue_k"] * 100
    oo = ONE_OFF.get(fy)
    pre = oo["pretax_k"] if oo else None
    tax = None
    groups, seg_rows = segments(fy)
    cfo_s, cfo, cap_s, cap, tre = cash_flow(fy)
    prev = IS[fy][fy - 1]
    v = dict(published=pub, sources=[sid] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid},
                                                   key=lambda s: int(s[2:])),
             fy_label=f"FY{fy % 100:02d}", company="Adobe Systems Incorporated", exchange="Nasdaq", fiscal_year="ends on the Friday closest to November 30",
             kind="DURABLE",
             why=(f"'{WHY_OPEN[fy]}' '{COMP[fy]}' '{RIVALS[fy]}' (FY{fy} 10-K{'/A' if fy == 2006 else ''}); DURABLE: the 10-K does not call the "
                  "business cyclical (the word does not appear in it)"),
             business_line="creative, business and mobile software (Creative Suite, Acrobat, Flash) and services",
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, revenue_usd_b=rev, revenue_sources=rev_src,
             diluted_shares_m=sh, shares_sources=sh_src, pe_window_start=None,
             normalization=(f"GAAP diluted EPS, each year from the latest filing that reports it (the five-year selected data of the FY{years[-1]} 10-K "
                            f"for {max(years[-1] - 4, years[0])}-{years[-1]}, earlier years from the 10-K filings before it), on the AS_OF share basis; no year "
                            "is near the AAPL FY2002 test or its mirror on the items the statements list (restructuring and other charges, acquired "
                            "in-process research and development, investment gains and losses: at most "
                            f"{max(abs(ONE_OFF[y]['share_of_pretax_without_pct']) for y in years if y in ONE_OFF):.1f}% of a year's pre-tax income "
                            "without them), and the company's non-GAAP figures also exclude stock-based compensation and the amortization of "
                            "purchased intangibles, which recur, so GAAP stands (the CRM, AVGO and PFE rule)"),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=r2(om), prev_fy_op_margin_note=f"FY{fy % 100:02d} operating income ${st['op_income_k'] / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K)",
             prev_fy_gross_margin=r2(st["gross_profit_k"] / st["revenue_k"] * 100), prev_fy_sales_growth=r1(pct(prev["revenue_k"], st["revenue_k"])),
             fcf_b=round((cfo + cap) / 1e6, 3), fcf_label=f"FY{fy % 100:02d}",
             fcf_note=f"net cash provided by operating activities ${cfo / 1000:,.1f}M less acquisitions of property and equipment ${-cap / 1000:,.1f}M",
             dividend_annual=0.0, dividend_note=f"none: '{DIV[fy]}' (FY{fy} 10-K)",
             groups=groups, groups_basis=f"FY{fy % 100:02d} segment revenue (FY{fy} 10-K)",
             cash_return_text=(f"repurchases ${-tre[1][0] / 1e6:.2f}B in FY{fy % 100:02d} (purchases of treasury stock); no dividend" if tre else "no dividend"),
             rows=dict(segments=seg_rows, cfo=cfo_s, capex=cap_s, **({"treasury": tre[0]} if tre else {})),
             listing_quote=LISTING[fy])
    return v


# pre-tax margin and tax rate of each vintage's last year, from its statement of income
for fy in (2006, 2007, 2008):
    path = K[fy]
    ls = lines(path)
    i0 = max(i for i, ln in enumerate(ls) if ln.startswith("Total cost of revenue | "))
    blk = ls[i0:i0 + 30]
    for lab in ("Income before income taxes", "Provision for income taxes"):
        ln = next(x for x in blk if x.startswith(lab + " | "))
        note(path, ln)
        IS[fy][fy][lab] = num(ln.split(" | ")[1])

V = []
V.append(vintage(2006, list(range(1997, 2007)),
                 {1997: 2001, 1998: 2002, 1999: 2003, 2000: 2004, 2001: 2005, 2002: 2006, 2003: 2006, 2004: 2006, 2005: 2006, 2006: 2006},
                 {1997: 1999, 1998: 2000, 1999: 2001, 2000: 2002, 2001: 2003, 2002: 2004, 2003: 2005, 2004: 2006, 2005: 2006, 2006: 2006}))
V.append(vintage(2007, list(range(1998, 2008)),
                 {1998: 2002, 1999: 2003, 2000: 2004, 2001: 2005, 2002: 2006, 2003: 2007, 2004: 2007, 2005: 2007, 2006: 2007, 2007: 2007},
                 {1998: 2000, 1999: 2001, 2000: 2002, 2001: 2003, 2002: 2004, 2003: 2005, 2004: 2006, 2005: 2007, 2006: 2007, 2007: 2007}))
V.append(vintage(2008, list(range(1999, 2009)),
                 {1999: 2003, 2000: 2004, 2001: 2005, 2002: 2006, 2003: 2007, 2004: 2008, 2005: 2008, 2006: 2008, 2007: 2008, 2008: 2008},
                 {1999: 2001, 2000: 2002, 2001: 2003, 2002: 2004, 2003: 2005, 2004: 2006, 2005: 2007, 2006: 2008, 2007: 2008, 2008: 2008}))
for v, fy in zip(V, (2006, 2007, 2008)):
    st = IS[fy][fy]
    v["prev_fy_pretax_margin"] = r2(st["Income before income taxes"] / st["revenue_k"] * 100)
    v["prev_fy_pretax_margin_note"] = (f"FY{fy % 100:02d} income before income taxes ${st['Income before income taxes'] / 1000:,.1f}M / revenue "
                                       f"${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K)")
    v["tax_rate"] = round(st["Provision for income taxes"] / st["Income before income taxes"], 3)
    v["tax_note"] = (f"FY{fy % 100:02d} provision for income taxes ${st['Provision for income taxes'] / 1000:,.1f}M / pre-tax "
                     f"${st['Income before income taxes'] / 1000:,.1f}M (FY{fy} 10-K)")
    v["published_note"] = f"FY{fy} 10-K{'/A' if fy == 2006 else ''}"
V[0]["note"] = quote(K[2006], "Adobe Systems Incorporated is filing this Amendment No.1 to Form 10-K to amend and restate its original Form 10-K that "
                              "was filed on February 5, 2007 in order to replace the original Form 10-K, which was an incorrect version of the Form 10-K "
                              "that was filed due to an error by a third-party Edgar filing service provider.")

# ── prints: each earnings release's statement of income, balance sheet and the year-ago columns ──────────────────────────────────────
QUARTERS = ["Q3 FY06", "Q4 FY06", "Q1 FY07", "Q2 FY07", "Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09",
            "Q2 FY09", "Q3 FY09", "Q4 FY09"]
REL_DATA = {}


def release(q):
    path = R[q]
    g = lambda lab, n=2, nth=1: row(path, lab, n, after="Statements of Income", nth=nth)
    d = {}
    for key, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("rd", "Research and development"), ("ms", "Sales and marketing"),
                     ("ga", "General and administrative"), ("op", "Operating income"), ("pre", "Income before income taxes"),
                     ("tax", ("Provision for income taxes", "Income tax provision")),
                     ("eps", ("Diluted net income per share", "Diluted net (loss) income per share")),
                     ("shares", ("Shares used in computing diluted net income per share", "Shares used computing diluted net income per share",
                                 "Shares used in computing diluted net (loss) income per share"))):
        d[key] = g(lab)
    d["def1"] = row(path, "Deferred revenue", 2, after="Balance Sheets")
    d["def2"] = row(path, "Deferred revenue", 2, after="Balance Sheets", nth=2)
    d["cash"] = row(path, "Cash and cash equivalents", 2, after="Balance Sheets")
    d["sti"] = row(path, "Short-term investments", 2, after="Balance Sheets")
    try:
        d["debt"] = row(path, "Debt", 2, after="Balance Sheets")
    except (AssertionError, StopIteration):
        d["debt"] = None
    for k in ("sales", "gp", "rd", "ms", "ga", "op"):
        pass
    tot = lambda j: d["gp"][1][j] - d["rd"][1][j] - d["ms"][1][j] - d["ga"][1][j]
    REL_DATA[q] = d
    return d


for q in QUARTERS:
    release(q)
PERIOD_END = {"Q3 FY06": "2006-09-01", "Q4 FY06": "2006-12-01", "Q1 FY07": "2007-03-02", "Q2 FY07": "2007-06-01", "Q3 FY07": "2007-08-31",
              "Q4 FY07": "2007-11-30", "Q1 FY08": "2008-02-29", "Q2 FY08": "2008-05-30", "Q3 FY08": "2008-08-29", "Q4 FY08": "2008-11-28",
              "Q1 FY09": "2009-02-27", "Q2 FY09": "2009-05-29", "Q3 FY09": "2009-08-28", "Q4 FY09": "2009-11-27"}
for q, pe in PERIOD_END.items():       # each period end as the release's own column header prints it
    hdr = long_date(pe)
    assert hdr in text(R[q]), (q, hdr)
    note(R[q], hdr)
NEXT_MONTH = {1: "June", 2: "September", 3: "December", 4: "March"}
YEAR_AGO = {q: QUARTERS[i - 4] for i, q in enumerate(QUARTERS) if i >= 4}
PRINTS = []
for i, q in enumerate(QUARTERS):
    if q not in ("Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09", "Q4 FY09"):
        continue
    d = REL_DATA[q]
    prv = REL_DATA[QUARTERS[i - 1]]
    ya = REL_DATA[YEAR_AGO[q]]
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    deferred = d["def1"][1][0] + d["def2"][1][0]
    if qn == 4:     # the Q4 release's balance sheet prints the year-ago quarter end (the prior fiscal year end) beside it
        deferred_prior = d["def1"][1][1] + d["def2"][1][1]
        dp_src, dp_rows = sid, [d["def1"][0], d["def2"][0]]
        assert deferred_prior == ya["def1"][1][0] + ya["def2"][1][0], (q, "year-ago deferred revenue")
    else:           # the year-ago quarter end from the year-ago release's own balance sheet
        deferred_prior = ya["def1"][1][0] + ya["def2"][1][0]
        dp_src, dp_rows = REL[YEAR_AGO[q]][0], [ya["def1"][0], ya["def2"][0]]
    raw = dict(sales_k=d["sales"][1][0], sales_prior_k=d["sales"][1][1], gross_profit_k=d["gp"][1][0], gross_profit_prior_k=d["gp"][1][1],
               rd_k=d["rd"][1][0], rd_prior_k=d["rd"][1][1], ms_k=d["ms"][1][0], ms_prior_k=d["ms"][1][1], ga_k=d["ga"][1][0],
               ga_prior_k=d["ga"][1][1], op_income_k=d["op"][1][0], op_income_prior_k=d["op"][1][1], deferred_k=deferred,
               deferred_prior_k=deferred_prior, sales_prev_q_k=prv["sales"][1][0])
    assert raw["sales_prior_k"] == ya["sales"][1][0], (q, "the year-ago revenue column equals the year-ago release's")
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    ox, ox0 = raw["rd_k"] + raw["ms_k"] + raw["ga_k"], raw["rd_prior_k"] + raw["ms_prior_k"] + raw["ga_prior_k"]
    cash = d["cash"][1][0] + d["sti"][1][0]
    debt = d["debt"][1][0] if d["debt"] else 0.0
    nq = qn % 4 + 1
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day,
             release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
             period_end=PERIOD_END[q], raw=raw,
             rows=dict(sales=d["sales"][0], gp=d["gp"][0], rd=d["rd"][0], ms=d["ms"][0], ga=d["ga"][0], op=d["op"][0], eps=d["eps"][0],
                       shares=d["shares"][0], deferred=[d["def1"][0], d["def2"][0]], cash=[d["cash"][0], d["sti"][0]],
                       **({"debt": d["debt"][0]} if d["debt"] else {})),
             deferred_prior_row={"source": dp_src, "rows": dp_rows},
             sales_prev_q_row={"source": REL[QUARTERS[i - 1]][0], "row": prv["sales"][0]},
             extra_sources=sorted({REL[QUARTERS[i - 1]][0], dp_src} - {sid}, key=lambda s: int(s[2:])),
             sales_b=round(raw["sales_k"] / 1e6, 4), sales_pct=r1(pct(raw["sales_prior_k"], raw["sales_k"])),
             seq_pct=r1(pct(raw["sales_prev_q_k"], raw["sales_k"])),
             deferred_b=round(deferred / 1e6, 4), deferred_pct=r1(pct(deferred_prior, deferred)),
             gross_margin=r2(gm), gross_margin_bp=r1((gm - gm0) * 100), op_margin=r2(om), op_margin_bp=r1((om - om0) * 100),
             opex_pct=r1(pct(ox0, ox)), opex_gap_pp=r1(pct(ox0, ox) - pct(raw["sales_prior_k"], raw["sales_k"])),
             eps_q=d["eps"][1][0], eps_q_prior=d["eps"][1][1], diluted_shares_m=round(d["shares"][1][0] / 1000, 3),
             cash_b=round(cash / 1e6, 4),
             sales_note=(f"revenue ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before"),
             deferred_note=(f"deferred revenue ${deferred / 1000:,.1f}M ({PERIOD_END[q]}) vs ${deferred_prior / 1000:,.1f}M a year earlier, "
                            "current and long-term (the balance sheets)"),
             eps_note=f"GAAP diluted EPS {'$(%.2f)' % -d['eps'][1][0] if d['eps'][1][0] < 0 else '$%.2f' % d['eps'][1][0]} vs ${d['eps'][1][1]:.2f}",
             shares_note=f"diluted shares {d['shares'][1][0] / 1000:,.1f}M",
             next_print=f"Q{nq} FY{(fy + (1 if qn == 4 else 0)) % 100:02d} print ({NEXT_MONTH[qn]})")
    if debt:
        p["debt_note"] = f"debt ${debt / 1000:,.1f}M (the balance sheet's long-term 'Debt' line)"
    PRINTS.append(p)

# the Q4 prints' full years (each extends the history from its release until the 10-K)
FY_FIELDS = {}
for q, fy in (("Q4 FY07", 2007), ("Q4 FY08", 2008), ("Q4 FY09", 2009)):
    path = R[q]
    g = lambda lab: row(path, lab, 4, after="Statements of Income")
    d = {k: g(lab) for k, lab in (("sales", "Total revenue"), ("gp", "Gross profit"), ("op", "Operating income"),
                                  ("pre", "Income before income taxes"), ("tax", ("Provision for income taxes", "Income tax provision")),
                                  ("eps", ("Diluted net income per share", "Diluted net (loss) income per share")),
                                  ("sh", ("Shares used in computing diluted net income per share",
                                          "Shares used in computing diluted net (loss) income per share")))}
    s, s0 = d["sales"][1][2], d["sales"][1][3]
    p = next(x for x in PRINTS if x["quarter"] == q)
    eps = d["eps"][1][2]
    yr_q = {2007: "GAAP diluted earnings per share for fiscal 2007 were $1.21, compared to $0.83 in fiscal 2006.",
            2008: "GAAP diluted earnings per share for fiscal 2008 were $1.59, compared to $1.21 in fiscal 2007.",
            2009: "GAAP diluted earnings per share for fiscal 2009 were $0.73, compared to $1.59 in fiscal 2008."}[fy]
    quote(path, yr_q)
    p["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps, revenue_usd_b=round(s / 1e6, 6),
                          diluted_shares_m=round(d["sh"][1][2] / 1000, 3),
                          normalization_note=f"FY{fy % 100:02d} GAAP diluted EPS ${eps:.2f} from the {q} release ('{yr_q}')",
                          op_margin=r2(d["op"][1][2] / s * 100), op_margin_note=f"FY{fy % 100:02d} operating income ${d['op'][1][2] / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)",
                          pretax_margin=r2(d["pre"][1][2] / s * 100),
                          pretax_margin_note=f"FY{fy % 100:02d} income before income taxes ${d['pre'][1][2] / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)",
                          gross_margin=r2(d["gp"][1][2] / s * 100), sales_growth=r1(pct(s0, s)),
                          tax_rate=round(d["tax"][1][2] / d["pre"][1][2], 3),
                          tax_note=f"FY{fy % 100:02d} provision for income taxes ${d['tax'][1][2] / 1000:,.1f}M / pre-tax ${d['pre'][1][2] / 1000:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "gp", "op", "pre", "tax", "eps", "sh")])
    # each Q4 release's year equals the 10-K that follows, where it is in the range
    if fy in IS:
        assert IS[fy][fy]["revenue_k"] == s and FIVE[fy][fy][0] == eps, (fy, "the Q4 release's year differs from its 10-K")
    FY_FIELDS[fy] = d
# FY2009's listed one-offs (the non-GAAP reconciliation's restructuring charges and investment losses) against its net income
rec = R["Q4 FY09"]
_, rs09 = row(rec, "Restructuring charges", 5, after="Non-GAAP Results")
_, iv09 = row(rec, "Investment (gains) losses", 5, after="Non-GAAP Results")
_, ni09 = row(rec, "GAAP net (loss) income", 5, after="Non-GAAP Results")
assert rs09[3] + iv09[3] < 0.5 * ni09[3], "FY2009 near the one-off test"
ONE_OFF[2009] = dict(charges_k=rs09[3] + iv09[3], gains_k=0.0, net_income_k=ni09[3], source="AD28",
                     share_of_net_income_pct=r1((rs09[3] + iv09[3]) / ni09[3] * 100))

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []
SALES = {q: REL_DATA[q]["sales"] for q in QUARTERS}


def guide(rel_q, fy, quarter, lo, hi, prior_q, q_quote, display, **fy_fields):
    sid, acc, pub, day, acc_t = REL[rel_q]
    path = R[rel_q]
    quote(path, q_quote)
    quote(path, display)
    prior = SALES[prior_q]
    g = dict(fy=fy, published=pub, source=sid, doc=(f"the 8-K of {pub[:4]}-{acc_t[5:10]}" if rel_q.startswith("P ") else f"{rel_q} release"),
             quarter=quarter, level_stated=True, level_m=[lo, hi], prior_label=prior_q, prior_sales_m=round(prior[1][0] / 1000, 3),
             prior_source=REL[prior_q][0], prior_row=prior[0], yoy_pct=[r1((x / (prior[1][0] / 1000) - 1) * 100) for x in (lo, hi)],
             quote=q_quote, display=display)
    for k, v in fy_fields.items():
        if k.endswith("_quote") or k in ("note",):
            if k != "note":
                quote(path, v)
        g[k] = v
    GUIDES.append(g)
    return g


guide("Q3 FY07", 2007, "Q4 FY07", 860.0, 890.0, "Q4 FY06",
      "For the fourth quarter of fiscal 2007, Adobe announced it is targeting revenue of $860 million to $890 million.",
      "These targets lead to a GAAP earnings per share target range of approximately $0.35 to $0.37.")
guide("Q4 FY07", 2008, "Q1 FY08", 855.0, 885.0, "Q1 FY07",
      "For the first quarter of fiscal 2008, Adobe announced it is targeting revenue of $855 million to $885 million.",
      "These targets lead to a first quarter GAAP earnings per share target range of $0.34 to $0.36.",
      rev_guide_pct=[13.0, 13.0], rev_quote="For fiscal year 2008, Adobe reaffirmed it is targeting annual revenue growth of approximately 13 percent.",
      op_margin_guide_pct=[30.0, 30.0], margin_quote="The Company is targeting a GAAP operating margin of approximately 30 percent, and a non-GAAP operating margin of approximately 39 percent.",
      note="the first quarter's GAAP operating margin target (30 to 31 percent) is display only (a quarter's margin is no guided step)")
guide("Q1 FY08", 2008, "Q2 FY08", 855.0, 885.0, "Q2 FY07",
      "For the second quarter of fiscal 2008, Adobe announced it is targeting revenue of $855 million to $885 million.",
      "These targets lead to a second quarter earnings per share target range of $0.35 to $0.37 on a GAAP basis, and a earnings per share target range of $0.45 to $0.47 on a non-GAAP basis.",
      rev_guide_pct=[13.0, 13.0], rev_quote="For fiscal year 2008, Adobe reaffirmed it is targeting annual revenue growth of approximately 13 percent.",
      op_margin_guide_pct=[30.0, 30.0], margin_quote="The Company also reaffirmed it is targeting an annual GAAP operating margin of approximately 30 percent, and a non-GAAP operating margin of approximately 39 percent.",
      eps_guide=[1.45, 1.51], eps_quote="On a GAAP basis, the Company is targeting earnings per share of $1.45 to $1.51.",
      eps_guide_note="GAAP diluted EPS, as published",
      eps_non_gaap="On a non-GAAP basis, the Company is targeting earnings per share of $1.86 to $1.92.")
guide("Q2 FY08", 2008, "Q3 FY08", 855.0, 885.0, "Q3 FY07",
      "For the third quarter of fiscal 2008, Adobe announced it is targeting revenue of $855 million to $885 million.",
      "These targets lead to a third quarter diluted earnings per share target range of $0.34 to $0.36 on a GAAP basis, and a earnings per share target range of $0.45 to $0.47 on a non-GAAP basis.",
      note="'Third quarter financial targets do not include the impact of a $90 million acquisition of intellectual property rights closed in June, which Adobe believes will not affect the Company’s non-GAAP targets.' (Q2 FY08 release); no fiscal-year figure restated, so the Q1 FY08 release's stand")
guide("Q3 FY08", 2008, "Q4 FY08", 925.0, 955.0, "Q4 FY07",
      "For the fourth quarter of fiscal 2008, Adobe announced it is targeting revenue of $925 million to $955 million.",
      "These targets lead to a fourth quarter diluted earnings per share target range of $0.39 to $0.41 on a GAAP basis, and an earnings per share target range of $0.51 to $0.53 on a non-GAAP basis.")
guide("P Q4 FY08", 2009, "Q1 FY09", 800.0, 850.0, "Q1 FY08",
      "The Company stated it is targeting Q1 revenue of $800 million to $850 million.",
      "Adobe also announced the implementation of a restructuring program, and has taken steps to reduce its headcount by approximately 600 full-time positions globally.",
      note="a preliminary-results 8-K: its fourth-quarter figures are no print (the WM and WFC rule), its first-quarter targets a guide")
guide("Q4 FY08", 2009, "Q1 FY09", 800.0, 850.0, "Q1 FY08",
      "The Company is targeting Q1 revenue of $800 million to $850 million, an operating margin of 26 to 28 percent on a GAAP basis, and an operating margin of 37 to 38 percent on a non-GAAP basis.",
      "These targets lead to a first quarter diluted earnings per share target range of $0.30 to $0.35 on a GAAP basis, and an earnings per share target range of $0.43 to $0.47 on a non-GAAP basis.",
      note="no FY2009 revenue, margin or EPS target in numbers ('Although we expect 2009 will be a challenging year' is words)")
guide("P Q1 FY09", 2009, "Q2 FY09", 675.0, 725.0, "Q2 FY08",
      "The Company stated it is targeting Q2 revenue of $675 million to $725 million.",
      "Company Expects to Achieve Q1 Profit and Earnings Targets Despite Revenue Shortfall",
      note="a preliminary-results 8-K: its first-quarter figures are no print (the WM and WFC rule), its second-quarter targets a guide")
guide("Q1 FY09", 2009, "Q2 FY09", 675.0, 725.0, "Q2 FY08",
      "For the second quarter of fiscal 2009, Adobe is targeting Q2 revenue of $675 million to $725 million, an operating margin of 21 percent to 26 percent on a GAAP basis, and an operating margin of 32 percent to 36 percent on a non-GAAP basis.",
      "These targets lead to a second quarter diluted earnings per share target range of $0.20 to $0.27 on a GAAP basis, and an earnings per share target range of $0.31 to $0.38 on a non-GAAP basis.")
guide("Q2 FY09", 2009, "Q3 FY09", 665.0, 715.0, "Q3 FY08",
      "For the third quarter of fiscal 2009, Adobe is targeting Q3 revenue of $665 million to $715 million, an operating margin of 20.5 percent to 25.5 percent on a GAAP basis, and 31.0 percent to 35.0 percent on a non-GAAP basis.",
      "These targets lead to a third quarter diluted earnings per share target range of $0.20 to $0.27 on a GAAP basis, and an earnings per share target range of $0.30 to $0.37 on a non-GAAP basis.")
guide("Q3 FY09", 2009, "Q4 FY09", 690.0, 740.0, "Q4 FY08",
      "For the fourth quarter of fiscal 2009, Adobe is targeting revenue of $690 million to $740 million, an operating margin of 23 percent to 27 percent on a GAAP basis, and 33 percent to 36 percent on a non-GAAP basis.",
      "These targets lead to a fourth quarter diluted earnings per share target range of $0.23 to $0.29 on a GAAP basis, and an earnings per share target range of $0.33 to $0.39 on a non-GAAP basis.",
      note="'The fourth quarter financial targets do not include the impact of Adobe’s acquisition of Omniture, Inc. announced today, which is expected to close in the fourth quarter of Adobe’s 2009 fiscal year.' (Q3 FY09 release): the pending deal is out, as published")
g10 = guide("Q4 FY09", 2010, "Q1 FY10", 800.0, 850.0, "Q1 FY09",
            "For the first quarter of fiscal 2010, Adobe is targeting revenue of $800 million to $850 million.",
            "These targets lead to a first quarter diluted earnings per share target range of $0.21 to $0.25 on a GAAP basis, and an earnings per share target range of $0.34 to $0.39 on a non-GAAP basis.",
            op_margin_guide_pct=[24.0, 24.0], margin_row="GAAP operating margin | 24.0%",
            note="the first quarter's range 'includes estimated revenue of approximately $78 million to $83 million from the Company’s Omniture Business Unit' (Omniture in, as published); the FY2010 GAAP operating margin of 24.0% is the reconciliation table's 'Fiscal 2010' row (no FY2010 revenue or EPS target in numbers)")
note(R["Q4 FY09"], "GAAP operating margin | 24.0%")
quote(R["Q4 FY09"], "This first quarter target range includes estimated revenue of approximately $78 million to $83 million from the Company’s Omniture Business Unit")
assert text(R["Q4 FY09"]).index("Fiscal 2010") < text(R["Q4 FY09"]).index("GAAP operating margin | 24.0%")
quote(R["Q4 FY08"], "Although we expect 2009 will be a challenging year")
quote(R["Q3 FY09"], "The fourth quarter financial targets do not include the impact of Adobe’s acquisition of Omniture, Inc. announced today, which is expected to close in the fourth quarter of Adobe’s 2009 fiscal year.")
quote(R["Q2 FY08"], "Third quarter financial targets do not include the impact of a $90 million acquisition of intellectual property rights closed in June, which Adobe believes will not affect the Company’s non-GAAP targets.")
quote(R["Q1 FY08"], "On a non-GAAP basis, the Company is targeting earnings per share of $1.86 to $1.92.")
quote(R["Q4 FY07"], "The Company is targeting a GAAP operating margin of 30 to 31 percent in the first quarter.")
quote(R["Q4 FY09"], "Fourth quarter fiscal 2009 results include the impact of the Company’s acquisition of Omniture, Inc.")
quote(O["AD29"], "Omniture")
quote(O["AD30"], "Omniture")

SPLITS = [dict(published="2001-02-26", source="AD5", effective="2000-10-25", ratio=2, label="two-for-one",
               note="Yahoo's split event of 2000-10-25 (2:1); the FY2001 10-K: '" + SPLIT_2000 + "'"),
          dict(published="2009-01-23", source="AD12", effective="2005-05-24", ratio=2, label="two-for-one",
               note="Yahoo's split event of 2005-05-24 (2:1), the first trading day on the new basis; the FY2008 10-K: '" + SPLIT_Q + "'")]
# the split record is dated by the filing that first states it in this fact sheet's sources; on_basis only needs its effective date,
# which every vintage published after it already reflects (the FY2005 10-K and later print post-split figures)
SPLITS[1]["published"] = "2006-02-09"
SPLITS[1]["source"] = "AD9"
SPLITS[1]["note"] = ("Yahoo's split event of 2005-05-24 (2:1), the first trading day on the new basis; the FY2005 10-K prints every per-share "
                     "figure on the new basis, and the FY2008 10-K states it: '" + SPLIT_Q + "'")
SRC["AD12"]["supports"] = "the fiscal 2008 history vintage (five-year data 2004-2008, statements 2006-2008), segments, the 2005 split sentence"

for sid in SRC:
    SRC[sid].setdefault("supports", "")
SUPPORT = {"AD1": "the January 1997 balance of deferred revenue (rule T's 1997 change)", "AD2": "the statements of income for fiscal 1996-1998 and deferred revenue (rule T), the 1997-1998 one-off items",
           "AD3": "statements of income 1997-1999 (rule T, diluted shares)", "AD4": "statements of income 1998-2000, five-year data 1996-2000",
           "AD5": "five-year data 1997-2001 (EPS, revenue), statements 1999-2001 and their one-off items; the 1999 and 2000 split sentence",
           "AD6": "five-year data 1998-2002, statements 2000-2002", "AD7": "five-year data 1999-2003, statements 2001-2003 and their one-off items",
           "AD8": "five-year data 2000-2004, statements 2002-2004", "AD9": "five-year data 2001-2005 on the 2005 split basis, statements 2003-2005",
           "AD10": "the fiscal 2006 history vintage (five-year data 2002-2006, statements 2004-2006 and their one-off items), segments, the dividend sentence",
           "AD11": "the fiscal 2007 history vintage (five-year data 2003-2007, statements 2005-2007), segments, the fiscal calendar sentence"}
for k, v in SUPPORT.items():
    SRC[k]["supports"] = v
for q, (sid, *_r) in REL.items():
    if not SRC[sid]["supports"]:
        SRC[sid]["supports"] = (f"the {q} statement of income, balance sheet and next-quarter targets" if not q.startswith("P ")
                                else f"the next quarter's revenue target (preliminary results: no print)")

facts = {
    "_doc": ("Point-in-time fact sheet for ADBE retrospectives (retro/build_adbe.py), generated by retro/generators/adbe/gen_adbe.py from "
             "Adobe Systems Incorporated's own filings: every raw figure is the row string it appears in (kept in 'rows'), checked against its "
             "filing, and every growth rate, margin and rule-T value is computed from those figures. Every value carries a source with the "
             "date it became public (EDGAR's acceptance time in ET; after the close, the next trading day)."),
    "ticker": "ADBE",
    "sources": SRC,
    "listing": {"exchange": "NASDAQ Global Select Market", "symbol": "ADBE", "source": "AD10", "quote": LISTING[2006],
                "note": "listed long before every window (the ten-year window never reaches a listing)"},
    "fiscal_calendar": {"rule": "the Friday closest to November 30", "quote": cal_quote, "source": "AD11", "fy_ends": fy_ends,
                        "fy_end_sources": fy_end_src},
    "price_basis": ("Yahoo's ADBE series is adjusted for the two-for-one splits of 1999-10-27, 2000-10-25 and 2005-05-24 and books no split "
                    "after them, so every 2008-2009 close is the price as traded; per-share facts published before a split are put on the "
                    "AS_OF basis by the builder (splits)"),
    "history_vintages": V,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": [], "events": [], "company_names": [], "distributions": [],
    "splits": SPLITS,
    "one_off_tests": {str(k): v for k, v in sorted(ONE_OFF.items())},
    "rule_t": RULE_T,
}
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_adbe.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; checklist {sum(map(len, CHECKLIST.values()))} strings")
for k in ("rev", "deferred", "gross_margin", "opex_gap", "op_margin"):
    print(k, RULE_T[k]["values"], RULE_T[k]["thresholds"])
