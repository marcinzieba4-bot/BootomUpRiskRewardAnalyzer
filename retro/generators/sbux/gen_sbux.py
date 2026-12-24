#!/usr/bin/env python3
"""
Generate retro/facts/SBUX.json (the 2008-2009 sheet) from Starbucks Corporation's own filings (CIK 829224).

    python3 retro/tools/edgar.py index 829224 DIR
    python3 retro/tools/edgar.py fetch 829224 DIR --from 2007-04-01 --to 2010-01-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A
    python3 retro/tools/edgar.py fetch 829224 DIR --from 1996-01-01 --to 2007-06-30 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/sbux/gen_sbux.py DIR            # writes retro/facts/SBUX.json and DIR/checklist_sbux.json
    python3 -I retro/generators/sbux/gen_sbux.py DIR --check    # compares with the committed sheet instead of writing it
    python3 -I retro/tools/verbatim.py DIR/checklist_sbux.json

Every raw figure is read from its own row by label (the row string is kept in the fact sheet and checked word for word against its
filing by verbatim.py), every growth rate, margin and rule-T value is computed here, never typed, and the identities a filing carries
are asserted (each year two filings report on one basis, each release's year-ago column against the year-ago release, each Q4
release's year against the 10-K that follows, each non-GAAP reconciliation's arithmetic). Quoted sentences are asserted present in their
own filing. Run with python3 -I: the filings are untrusted input and are only read as text.

Fiscal 2000-2003 10-Ks file their annual report as exhibit 13 in plain text (no table cells): those figures are read by a pattern
that keeps the matched text for the verbatim check (trow). The later ranges (2010-2013 and on) extend this sheet with their own
generator, appending to what this script writes.
"""
import glob
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "SBUX.json")
DIR = sys.argv[1]
CHECK = "--check" in sys.argv
CHECKLIST = {}
EDGAR = "https://www.sec.gov/Archives/edgar/data/829224/"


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
    c = cell.strip().replace("$", "").replace(",", "").replace("%", "").strip()
    if c in ("—", "-", "--", "---", ""):
        return 0.0
    neg = c.startswith("(")
    c = c.strip("()").strip()
    return -float(c) if neg else float(c)


def cells(ln):
    """The numeric cells of a row, rejoining a negative split across cells ('(0.5 | )%')."""
    out = []
    for c in ln.split(" | ")[1:]:
        c = c.strip()
        if c in (")%", ")", ") %"):
            continue
        if c.startswith("(") and not c.endswith(")"):
            c = c + ")"
        try:
            out.append(num(c))
        except ValueError:
            pass
    return out


def row(path, label, n, after=None, nth=1, before=None, after_nth=1):
    """The nth row whose label cell is one of `label` with at least n numeric cells, between the first line containing `after` and
    the next one containing `before`. Returns (row string, [n numbers])."""
    ls = lines(path)
    start = 0
    if after:
        start = [i for i, ln in enumerate(ls) if after in ln][after_nth - 1]
    end = len(ls)
    if before:
        end = next((i for i in range(start + 1, len(ls)) if before in ls[i]), len(ls))
    k = 0
    labels = (label,) if isinstance(label, str) else label
    for ln in ls[start:end]:
        if ln.split(" | ")[0].rstrip(". ").strip() not in labels:
            continue
        vals = cells(ln)
        if len(vals) < n:
            continue
        k += 1
        if k == nth:
            note(path, ln)
            return ln, vals[:n]
    raise AssertionError((path, label, after, nth))


NUMRE = r"\$?\s*(?:\(?[\d,]+(?:\.\d+)?\)?%?|--)"


def trow(path, label, n, after=None, nth=1):
    """The same for the plain-text exhibits of fiscal 2000-2003: the label followed by n figures."""
    t = text(path)
    if after:
        t = t[t.index(after):]
    ms = list(re.finditer(re.escape(label) + r"\s+((?:" + NUMRE + r"\s+){%d})" % n, t + " "))
    assert len(ms) >= nth, (path, label, after)
    m = ms[nth - 1]
    s = m.group(0).rstrip()
    note(path, s)
    return s, [num(x) for x in re.findall(r"\(?[\d,]+(?:\.\d+)?\)?|--", m.group(1))][:n]


def quote(path, s):
    assert re.sub(r"\s+", " ", s) in text(path), (path, s[:80])
    return note(path, s)


r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)
pct = lambda a, b: (b / a - 1) * 100


def et_filed(acc_t, pub, pre_open=False):
    if acc_t is None:
        return f"filed {pub} (EDGAR gives the date only; before the open)"
    if acc_t[11:] >= "16:00":
        return f"accepted {acc_t} ET (after the close); public before the open of {pub}"
    if acc_t[11:] < "09:30":
        return f"accepted {acc_t} ET (before the open)"
    return f"accepted {acc_t} ET (during the session)"


# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {  # fiscal year: (id, accession, kind dir, file pattern, published, acceptance ET or None, form)
    2000: ("SB1", "0000891020-00-002203", "EX-13__*.rows.txt", "2000-12-22", None, "10-K"),
    2001: ("SB2", "0000891020-01-500442", "EX-13__*.rows.txt", "2001-12-20", None, "10-K"),
    2002: ("SB3", "0000891020-02-002061", "EX-13__*.rows.txt", "2002-12-23", "2002-12-20 16:06", "10-K"),
    2003: ("SB4", "0000891020-03-002898", "EX-13__*.rows.txt", "2003-12-24", "2003-12-23 16:31", "10-K"),
    2004: ("SB5", "0000891020-05-000050", "10-K_A__*.rows.txt", "2005-02-22", "2005-02-18 17:29", "10-K/A"),
    2005: ("SB6", "0000891020-05-000350", "10-K__*.rows.txt", "2005-12-19", "2005-12-16 17:27", "10-K"),
    2006: ("SB7", "0000891020-06-000406", "10-K__*.rows.txt", "2006-12-15", "2006-12-14 17:22", "10-K"),
    2007: ("SB8", "0000950134-07-024667", "10-K__*.rows.txt", "2007-11-30", "2007-11-29 16:26", "10-K"),
    2008: ("SB9", "0000950134-08-021134", "10-K__*.rows.txt", "2008-11-25", "2008-11-24 16:01", "10-K"),
    2009: ("SB10", "0000950123-09-064772", "10-K__*.rows.txt", "2009-11-23", "2009-11-20 16:44", "10-K"),
}
REL = {  # quarter: (id, accession, published, release day, acceptance ET)
    "Q2 FY07": ("SB11", "0000891020-07-000125", "2007-05-04", "May 2, 2007", "2007-05-03 16:16"),
    "Q3 FY07": ("SB12", "0000891020-07-000214", "2007-08-02", "August 1, 2007", "2007-08-01 16:18"),
    "Q4 FY07": ("SB13", "0000891020-07-000348", "2007-11-16", "November 15, 2007", "2007-11-15 16:09"),
    "Q1 FY08": ("SB14", "0000891020-08-000019", "2008-01-31", "January 30, 2008", "2008-01-30 16:10"),
    "P Q2 FY08": ("SB15", "0000950134-08-007317", "2008-04-25", "April 23, 2008", "2008-04-24 16:47"),
    "Q2 FY08": ("SB16", "0000950134-08-007933", "2008-05-01", "April 30, 2008", "2008-04-30 16:18"),
    "Q3 FY08": ("SB17", "0000950134-08-013685", "2008-07-31", "July 30, 2008", "2008-07-30 16:16"),
    "Q4 FY08": ("SB18", "0000950134-08-020062", "2008-11-11", "November 10, 2008", "2008-11-10 16:20"),
    "Q1 FY09": ("SB19", "0000950134-09-001273", "2009-01-29", "January 28, 2009", "2009-01-28 16:15"),
    "Q2 FY09": ("SB20", "0000950134-09-009132", "2009-05-04", "April 29, 2009", "2009-05-01 16:40"),
    "Q3 FY09": ("SB21", "0000950123-09-023899", "2009-07-22", "July 21, 2009", "2009-07-21 16:10"),
    "Q4 FY09": ("SB22", "0000950123-09-058425", "2009-11-06", "November 5, 2009", "2009-11-05 16:24"),
}
OTHER = {  # 8-Ks read that add no number the models use (text only): id: (accession, published, acceptance ET, title, supports)
    "SB23": ("0000891020-08-000009", "2008-01-08", "2008-01-07 21:52",
             "Starbucks 8-K (Items 5.02, 9.01), 2008-01-07: Howard Schultz returns as chief executive officer",
             "the January 2008 strategic initiatives (slower U.S. store openings, closures of underperforming U.S. stores); no number "
             "the models use"),
    "SB24": ("0000950134-08-012236", "2008-07-02", "2008-07-01 16:14",
             "Starbucks 8-K (Items 2.05, 2.06, 9.01), 2008-07-01: closure of approximately 600 U.S. company-operated stores",
             "the store closure plan and its estimated $328-348 million of pre-tax charges (in the figures as each later release "
             "publishes them); 'fewer than 200 new U.S. Company-operated stores in fiscal 2009' (a store target, display only)"),
}
TENQ = {  # 10-Qs read for the quarter's consolidated comparable store sales the release states in words only
    "SB25": ("0000950134-08-008777", "2008-05-08", "2008-05-07 21:40", "Starbucks 10-Q for the quarter ended March 30, 2008"),
    "SB26": ("0000950134-08-014290", "2008-08-06", "2008-08-06 15:52", "Starbucks 10-Q for the quarter ended June 29, 2008"),
}
SRC = {}
for fy, (sid, acc, pat, pub, acc_t, form) in TENK.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=f"Starbucks {form} for fiscal {fy}",
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for q, (sid, acc, pub, day, acc_t) in REL.items():
    pre = q.startswith("P ")
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub),
                    title=(f"Starbucks 8-K (Items 2.02, 9.01), preliminary {q[2:]} results and the revised fiscal 2008 outlook, exhibit 99.1"
                           if pre else f"Starbucks {q} earnings release (8-K exhibit 99.1)"),
                    url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
for sid, (acc, pub, acc_t, title, sup) in OTHER.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt",
                    supports=sup)
for sid, (acc, pub, acc_t, title) in TENQ.items():
    SRC[sid] = dict(published=pub, filed=et_filed(acc_t, pub), title=title, url=f"{EDGAR}{acc.replace('-', '')}/{acc}.txt")
K = {fy: doc(acc, "tenk", pat) for fy, (sid, acc, pat, *_r) in TENK.items()}
R = {q: doc(acc, "eightk", "EX-99.1*.rows.txt") for q, (sid, acc, *_r) in REL.items()}
O = {sid: doc(acc, "eightk", "8-K__*.rows.txt") for sid, (acc, *_r) in OTHER.items()}
Q10 = {sid: doc(acc, "tenq", "10-Q__*.rows.txt") for sid, (acc, *_r) in TENQ.items()}
KID = {fy: TENK[fy][0] for fy in TENK}
KPUB = {fy: TENK[fy][3] for fy in TENK}
TEXT10K = {2000, 2001, 2002, 2003}

# ── fiscal calendar: the year ends on the Sunday closest to September 30 ─────────────────────────────────────────────────────────────
cal_quote = quote(K[2007], "Starbucks Corporation’s fiscal year ends on the Sunday closest to September 30.")
FY_ENDS = {  # each fiscal year's end as a 10-K prints it (the plain-text selected data headers, then the MD&A's own sentences)
    1997: (2001, "Sept 28, 1997", "1997-09-28"), 1998: (2001, "Sept 27, 1998", "1998-09-27"), 1999: (2001, "Oct 3, 1999", "1999-10-03"),
    2000: (2001, "Oct 1, 2000", "2000-10-01"), 2001: (2001, "Sept 30, 2001", "2001-09-30"), 2002: (2003, "Sept 29, 2002", "2002-09-29"),
    2003: (2003, "Sept 28, 2003", "2003-09-28"),
    2004: (2004, "The fiscal year ended on October 3, 2004, included 53 weeks", "2004-10-03"),
    2005: (2007, "The fiscal years ended on September 30, 2007, October 1, 2006 and October 2, 2005, all included 52 weeks.", "2005-10-02"),
    2006: (2007, "The fiscal years ended on September 30, 2007, October 1, 2006 and October 2, 2005, all included 52 weeks.", "2006-10-01"),
    2007: (2007, "The fiscal years ended on September 30, 2007, October 1, 2006 and October 2, 2005, all included 52 weeks.", "2007-09-30"),
    2008: ("Q4 FY08", "for its fourth quarter ended September 28, 2008", "2008-09-28"),
    2009: ("Q4 FY09", "fourth quarter and fiscal year ended September 27, 2009", "2009-09-27"),
}
# each year's end from the earliest filing in this sheet that states it: the Q4 release for fiscal 2008 and 2009 (the 10-K that
# repeats it comes later; a firewall run caught a first draft that dated both from the FY2009 10-K)
fy_ends, fy_end_src = {}, {}
for fy, (kfy, words, iso) in FY_ENDS.items():
    path, sid = (R[kfy], REL[kfy][0]) if kfy in REL else (K[kfy], KID[kfy])
    assert words in text(path), (fy, words)
    note(path, words)
    fy_ends[str(fy)] = iso
    fy_end_src[str(fy)] = sid

# ── five-year selected data: revenue, operating income, diluted EPS, consolidated comparable store sales, stores open at year end ──
FIVE = {}   # 10-K fiscal year -> {year: dict(revenue_k, op_k, eps, comps, stores, rows)}


def five_year(fy):
    path = K[fy]
    years = list(range(fy, fy - 5, -1))
    if fy in TEXT10K:
        after = "SELECTED FINANCIAL DATA"
        rev = trow(path, "Total net revenues", 5, after=after)
        op = trow(path, "Operating income" + (" (2)" if fy == 2003 else ""), 5, after=after)
        eps = trow(path, {2000: "Net earnings per common share - diluted(4)", 2001: "Net earnings per common share - diluted(4)",
                          2002: "Net earnings per common share - diluted (5)", 2003: "Net earnings per common share - diluted (2)(4)"}[fy],
                   5, after=after)
        if fy in (2000, 2001):
            comps = trow(path, "Percentage change in comparable store sales(5)", 5, after=after)
            stores = trow(path, "Total stores", 5, after=after)
        else:
            comps = trow(path, "Consolidated", 5, after="Percentage change in comparable store sales")
            stores = trow(path, "Total", 5, after="Systemwide stores open at year end" if fy == 2002 else "Stores open at year end")
        unit = 1.0
    else:
        after = {2004: "Item 6. Selected Financial Data", 2005: "Item 6. | Selected Financial Data", 2006: "Item 6. Selected Financial Data",
                 2007: "Item 6. | Selected Financial Data", 2008: "Item 6. Selected Financial Data", 2009: "Item 6. | Selected Financial Data"}[fy]
        if fy == 2009:      # the five-year table prints fiscal 2009 revenue as '9.774.6' (a misprint): read the four other years
            s = next(ln for ln in lines(path) if ln.startswith("Total net revenues | 9.774.6 |"))
            note(path, s)
            v = cells(s.replace("9.774.6", "0"))
            rev = (s, [None] + v[1:5])
        else:
            rev = row(path, "Total net revenues", 5, after=after)
        op = row(path, ("Operating income", "Operating income(2)"), 5, after=after)
        eps = row(path, ("Earnings per common share before cumulative effect of change in accounting principle — diluted",
                         "Earnings per common share before cumulative effect of change in accounting principle — diluted (“EPS”)",
                         "Net earnings per common share — diluted (4)", "Net earnings per common share — diluted(4)"), 5, after=after)
        comps = row(path, "Consolidated", 5, after=after)
        stores = row(path, "Total", 5, after="Stores open at year end")
        unit = 1000.0 if fy >= 2007 else 1.0
    out = {}
    for i, y in enumerate(years):
        out[y] = dict(revenue_k=None if rev[1][i] is None else rev[1][i] * unit, op_k=op[1][i] * unit, eps=eps[1][i],
                      comps=comps[1][i], stores=stores[1][i], rows=[rev[0], op[0], eps[0], comps[0], stores[0]])
    FIVE[fy] = out
    return out


for fy in range(2001, 2010):
    five_year(fy)
assert FIVE[2009][2009]["revenue_k"] is None
# the statement of earnings of the FY2009 10-K prints fiscal 2009 revenue (asserted below with the statements)

# ── statements of earnings: diluted shares, revenue, pre-tax income, income taxes (three years each) ─────────────────────────────────
IS = {}


def statement(fy):
    path = K[fy]
    years = [fy, fy - 1, fy - 2]
    if fy in TEXT10K:
        after = "CONSOLIDATED STATEMENTS OF EARNINGS In thousands"
        rev = trow(path, "Total net revenues", 3, after=after)
        pre = trow(path, "Earnings before income taxes", 3, after=after)
        tax = trow(path, "Income taxes", 3, after=after)
        sh = trow(path, "Diluted", 3, after=after + ", except earnings per share")
        unit = 1.0
    else:
        hdr = "Weighted average shares outstanding"
        ls = lines(path)
        i_sh = next(i for i, ln in enumerate(ls) if ln.startswith(hdr) and i > 600)
        sh_ln = next(ln for ln in ls[i_sh:i_sh + 4] if ln.startswith("Diluted | "))
        note(path, sh_ln)
        sh = (sh_ln, cells(sh_ln)[:3])
        blk = ls[i_sh - 40:i_sh]

        def g(labs):
            for ln in blk:
                if ln.split(" | ")[0].rstrip(". ").strip() in labs and len(cells(ln)) >= 3:
                    note(path, ln)
                    return ln, cells(ln)[:3]
            raise AssertionError((fy, labs))
        rev = g(("Total net revenues",))
        pre = g(("Earnings before income taxes",))
        tax = g(("Income taxes",))
        unit = 1000.0 if fy >= 2008 else 1.0
    out = {}
    for i, y in enumerate(years):
        shares_k = sh[1][i] * (1000.0 if fy >= 2008 else 1.0)
        out[y] = dict(revenue_k=rev[1][i] * unit, pretax_k=pre[1][i] * unit, tax_k=tax[1][i] * unit, diluted_shares_k=shares_k)
    out["rows"] = [rev[0], pre[0], tax[0], sh[0]]
    IS[fy] = out
    return out


for fy in range(2000, 2010):
    statement(fy)
FIVE[2009][2009]["revenue_k"] = IS[2009][2009]["revenue_k"]
assert IS[2009][2009]["revenue_k"] == 9774600.0
# each statement's revenue equals its own five-year data (the same filing, rounding of the millions tables aside)
for fy in range(2001, 2010):
    for y in (fy, fy - 1, fy - 2):
        a, b = IS[fy][y]["revenue_k"], FIVE[fy][y]["revenue_k"]
        assert abs(a - b) <= (600.0 if fy == 2007 else 60.0 if fy >= 2008 else 0.5), (fy, y, a, b)
# the five-year data agree across filings on one share basis and one presentation, where both report a year (asserted on the comps
# and the stores, which no restatement touched)
for a in range(2001, 2009):
    for b in range(a + 1, 2010):
        for y in set(FIVE[a]) & set(FIVE[b]):
            assert FIVE[a][y]["comps"] == FIVE[b][y]["comps"], (a, b, y, "comparable store sales differ")
            assert FIVE[a][y]["stores"] == FIVE[b][y]["stores"], (a, b, y, "stores differ")

# ── one-off tests (the AAPL FY2002 test and its mirror) on the items each year's latest statement of earnings lists ─────────────────
# fiscal 1998 merger expenses (Seattle Coffee Company), fiscal 2000-2001 Internet-related investment losses, fiscal 2002 gain on sale
# of investment, fiscal 2008-2009 restructuring and other transformation charges (the company's figures excluding them are used: below)
ONE_OFF = {}
_, mx = trow(K[2001], "Merger expenses(2)", 5, after="SELECTED FINANCIAL DATA")
_, ne01 = trow(K[2001], "Net earnings", 5, after="SELECTED FINANCIAL DATA")
ONE_OFF[1998] = dict(charges_k=mx[3], gains_k=0.0, pretax_k=None, net_income_k=ne01[3], source=KID[2001],
                     item="merger expenses (the Seattle Coffee Company combination)")
_, il = row(K[2004], "Internet-related investment losses (2)", 5)
_, gs = row(K[2004], "Gain on sale of investment (3)", 5)
_, ne04 = row(K[2004], "Net earnings", 5, after="Item 6. Selected Financial Data")
for i, y in ((4, 2000), (3, 2001), (2, 2002)):
    ONE_OFF[y] = dict(charges_k=il[i], gains_k=gs[i], pretax_k=None, net_income_k=ne04[i], source=KID[2004],
                      item="Internet-related investment losses" if y < 2002 else "gain on sale of investment (Starbucks Coffee Japan shares)")
for y, d in sorted(ONE_OFF.items()):
    net = d["charges_k"] - d["gains_k"]
    # the AAPL FY2002 test: listed one-off charges (pre-tax, so before their tax benefit) larger than the year's net income; its mirror:
    # listed gains larger than the year's income without them. Fiscal 2000 is the near case: $58.8M of pre-tax losses against $93.3M of
    # net income (the FY2000 10-K's own figures, $0.49 reported and $0.71 without them on its basis, put reported EPS at 69%)
    assert net < d["net_income_k"] and -net < 0.5 * d["net_income_k"], (y, d, "a year near the one-off tests: decide it before building")
    d["share_of_net_income_pct"] = r1(net / d["net_income_k"] * 100)

# the company's FY2000 figure excluding the Internet-related losses, on the earlier basis (shown only: the latest filing that reports
# fiscal 2000, the FY2004 10-K/A, restates it for the lease accounting correction and prints no figure without the losses)
FY00_EX = quote(K[2000], "The Internet-related investment losses of $58.8 million during fiscal 2000 negatively impacted the diluted earnings "
                         "per share calculation by $0.22. Excluding these losses, diluted net earnings per common and common equivalent "
                         "share was $0.71.")
RESTATE_Q = quote(K[2004], "The following selected financial data are derived from the consolidated financial statements of Starbucks "
                           "Corporation (the “Company”) and have been restated to reflect adjustments to the original Form 10-K that are "
                           "further discussed in “Explanatory Note” in the forepart of this Form 10-K/A and in Note 2: “Restatement of "
                           "Financial Statements” under Notes to Consolidated Financial Statements included in Item 8")

# ── the Q4 releases' figures excluding restructuring and other transformation charges (the ACN rule) ─────────────────────────────────
REC = {}


def reconciliation(q, ncol):
    path = R[q]
    after = "RECONCILIATION OF SELECTED GAAP MEASURES TO NON-GAAP MEASURES"
    d = {}
    d["oi"] = row(path, ("Operating income, as reported (GAAP)", "Operating income (loss), as reported (GAAP)"), ncol, after=after)
    d["oi_adj"] = row(path, "Non-GAAP operating income", ncol, after=after)
    d["eps"] = row(path, ("EPS, as reported (GAAP)", "Diluted EPS, as reported (GAAP)"), ncol, after=after)
    d["eps_adj"] = row(path, ("Non-GAAP EPS", "Non-GAAP Diluted EPS"), ncol, after=after)
    REC[q] = d
    return d


for q, n in (("Q4 FY08", 4), ("Q1 FY09", 2), ("Q2 FY09", 4), ("Q3 FY09", 4), ("Q4 FY09", 4)):
    reconciliation(q, n)

# ── rule T: fiscal 1998-2007, the decade of the FY2007 10-K (the vintage public on 2008-01-04) ───────────────────────────────────────
# each annual value from the latest 10-K published by 2008-01-04 that reports both years (or the year, for comparable store sales)
LATEST_BY = lambda y0, y1: max(fy for fy in range(2001, 2008) if y0 in FIVE[fy] and y1 in FIVE[fy])
RULE_T = {k: {"values": {}, "raw": {}} for k in ("rev", "comps", "stores", "eps", "op_margin")}
for y in range(1998, 2008):
    f = LATEST_BY(y - 1, y)
    a, b = FIVE[f][y - 1], FIVE[f][y]
    src = KID[f]
    RULE_T["rev"]["raw"][str(y)] = dict(source=src, revenue_k=[a["revenue_k"], b["revenue_k"]], rows=[b["rows"][0]])
    RULE_T["rev"]["values"][str(y)] = r2(pct(a["revenue_k"], b["revenue_k"]))
    RULE_T["stores"]["raw"][str(y)] = dict(source=src, stores=[a["stores"], b["stores"]], rows=[b["rows"][4]])
    RULE_T["stores"]["values"][str(y)] = r2(pct(a["stores"], b["stores"]))
    RULE_T["eps"]["raw"][str(y)] = dict(source=src, eps=[a["eps"], b["eps"]], rows=[b["rows"][2]])
    RULE_T["eps"]["values"][str(y)] = r2(pct(a["eps"], b["eps"]))
    RULE_T["op_margin"]["raw"][str(y)] = dict(source=src, op_k=[a["op_k"], b["op_k"]], revenue_k=[a["revenue_k"], b["revenue_k"]],
                                              rows=[b["rows"][0], b["rows"][1]])
    RULE_T["op_margin"]["values"][str(y)] = r1((b["op_k"] / b["revenue_k"] - a["op_k"] / a["revenue_k"]) * 10000)
    fc = max(fy for fy in range(2001, 2008) if y in FIVE[fy])
    RULE_T["comps"]["raw"][str(y)] = dict(source=KID[fc], comps=FIVE[fc][y]["comps"], rows=[FIVE[fc][y]["rows"][3]])
    RULE_T["comps"]["values"][str(y)] = FIVE[fc][y]["comps"]
UNITS = {"rev": (1, False), "comps": (1, False), "stores": (1, False), "eps": (1, False), "op_margin": (10, False)}
MEASURE = {"rev": "total net revenue growth, %", "comps": "consolidated comparable store sales growth (company-operated stores open 13 "
           "months or longer), %", "stores": "growth of the stores open at year end (company-operated and licensed), %",
           "eps": "diluted EPS growth, %", "op_margin": "operating margin change, bp"}
for k, (unit, lower) in UNITS.items():
    v = sorted(RULE_T[k]["values"].values())
    n = len(v)
    med = (v[n // 2 - 1] + v[n // 2]) / 2 if n % 2 == 0 else v[n // 2]
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    RULE_T[k].update(measure=MEASURE[k], unit=unit, lower_is_better=lower,
                     thresholds=dict(BEAR=rr(worst + (worst - med)), BASE=rr(worst), BULL=rr(med), XBULL=rr(best)))
RULE_T["_doc"] = ("Rule T (the LOW, NKE and MU rule): each signal's thresholds from its annual values over fiscal 1998-2007, the decade of the "
                  "FY2007 10-K, the latest annual history public on 2008-01-04: XBULL the best year, BULL the median, BASE the worst, BEAR one "
                  "median-to-worst step beyond the worst, rounded half up to whole percent and to 10 bp. Each change comes from the five-year "
                  "selected data of the latest 10-K published by then that reports both years (comparable store sales: the year), as "
                  "published: the 53-week fiscal 1999 and 2004, the 2001 and 2005 stock splits (each change within one filing's share basis), "
                  "the lease accounting restatement of the FY2004 10-K/A, the equity-investee reclassification into operating income and the "
                  "millions of the FY2007 10-K's table stay in. The signals are the four the FY2007 10-K's risk factors name, 'comparable store "
                  "sales ..., (ii) net revenues, (iii) earnings per share or (iv) net new store openings', and the operating margin")
RISK_Q = quote(K[2007], "Any failure to meet those expectations, particularly for the growth rates for (i) comparable store sales attributable "
                        "to number of transactions, average value per transaction, or both, (ii) net revenues, (iii) earnings per share or (iv) "
                        "net new store openings could cause the market price of Starbucks stock to drop rapidly and sharply.")
RULE_T["_quote"] = RISK_Q

# ── vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
OPEN = {2007: "Starbucks Corporation (together with its subsidiaries, “Starbucks” or the “Company”) was formed in 1985.",
        2008: "Starbucks Corporation was formed in 1985 and today is the world’s leading roaster and retailer of specialty coffee.",
        2009: "Starbucks is the premier roaster and retailer of specialty coffee in the world."}
COMP = {2007: "The Company’s primary competitors for coffee beverage sales are quick-service restaurants and specialty coffee shops.",
        2008: "The Company’s primary competitors for coffee beverage sales are quick-service restaurants and specialty coffee shops.",
        2009: "The Company’s primary competitors for coffee beverage sales are quick-service restaurants and specialty coffee shops."}
QSR = {2007: "Starbucks has recently experienced significantly greater direct competition from large competitors in the United States "
             "quick-service restaurant sector",
       2008: "Starbucks has been experiencing significantly greater direct competition from large competitors in the United States "
             "quick-service restaurant sector",
       2009: "Starbucks has been experiencing greater direct competition from large competitors in the US quick-service restaurant sector"}
LISTING = {2007: "The Company’s common stock is traded on the NASDAQ Global Select Market (“NASDAQ”), under the symbol “SBUX.”",
           2008: "The Company’s common stock is traded on the NASDAQ Global Select Market (“NASDAQ”), under the symbol “SBUX.”",
           2009: "Starbucks Corporation was formed in 1985 and its common stock trades on the NASDAQ Global Select Market (“NASDAQ”) under the symbol “SBUX.”"}
DIV = {2007: "Starbucks has never paid any dividends on its common stock.",
       2008: "Starbucks has never paid any dividends on its common stock and does not currently anticipate paying a cash dividend in the near future.",
       2009: "Starbucks has never paid any dividends on its common stock."}
for fy in (2007, 2008, 2009):
    for s in (OPEN[fy], COMP[fy], QSR[fy], LISTING[fy], DIV[fy]):
        quote(K[fy], s)
    assert "cyclical" not in text(K[fy]).lower(), fy      # no 10-K of the range calls the business cyclical
SPLIT_05 = quote(K[2005], "Earnings per share data for fiscal years presented above have been restated to reflect the two-for-one stock "
                          "splits in fiscal 2006 and 2001.")
SPLIT_01 = quote(K[2004], "Earnings per share data for fiscal years presented above have been restated to reflect the two-for-one stock "
                          "split in fiscal 2001.")

SEG_HDR = {2007: ("United States | International | Global CPG | Corporate | Total", "Fiscal 2007:", "Fiscal 2006:"),
           2008: ("United States | International | Global CPG | Corporate | Total", "Fiscal 2008:", "Fiscal 2007:"),
           2009: ("United States | International | CPG | Corporate | Total", "Fiscal 2009:", "Fiscal 2008:")}


def segments(fy):
    path = K[fy]
    hdr, cur_h, prv_h = SEG_HDR[fy]
    ls = lines(path)
    i0 = max(i for i, ln in enumerate(ls) if ln == hdr)
    note(path, hdr)
    names = ["United States", "International", "Global Consumer Products"]
    i1 = next(i for i in range(i0, len(ls)) if ls[i] == cur_h)
    i2 = next(i for i in range(i1 + 1, len(ls)) if ls[i] == prv_h)
    cur = next(ln for ln in ls[i1:i2] if ln.startswith("Total net revenues | "))
    prv = next(ln for ln in ls[i2:i2 + 12] if ln.startswith("Total net revenues | "))
    note(path, cur), note(path, prv)
    cv, pv = cells(cur), cells(prv)
    assert abs(sum(cv[:3]) - cv[-1]) < 0.2 + (0 if fy == 2007 else 0) and abs(sum(pv[:3]) - pv[-1]) < 0.2
    unit = 1e6 if fy == 2007 else 1e3
    groups = [[names[i], round(cv[i] / unit, 4), r1(pct(pv[i], cv[i]))] for i in range(3)]
    return sorted(groups, key=lambda g: -g[1]), [cur, prv]


def cash_flow(fy):
    path = K[fy]
    cfo = row(path, "Net cash provided by operating activities", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    cap = row(path, ("Net additions to property, plant and equipment", "Additions to property, plant and equipment"), 3,
              after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    rep = row(path, "Repurchase of common stock", 3, after="CONSOLIDATED STATEMENTS OF CASH FLOWS")
    return cfo, cap, rep


VINTAGE_SRC = {   # vintage fiscal year: {year: 10-K the year's EPS, revenue, comps and stores come from (the latest reporting it)}
    2007: {1998: 2002, 1999: 2003, 2000: 2004, 2001: 2005, 2002: 2006, 2003: 2007, 2004: 2007, 2005: 2007, 2006: 2007, 2007: 2007},
    2008: {1999: 2003, 2000: 2004, 2001: 2005, 2002: 2006, 2003: 2007, 2004: 2008, 2005: 2008, 2006: 2008, 2007: 2008, 2008: 2008},
    2009: {2000: 2004, 2001: 2005, 2002: 2006, 2003: 2007, 2004: 2008, 2005: 2009, 2006: 2009, 2007: 2009, 2008: 2009, 2009: 2009},
}
FIVE[2002][1998]  # FY2002 10-K reports 1998 (asserted by the lookup)
SHARES_SRC = {   # the statement of earnings that last reports each year's diluted shares
    2007: {1998: 2000, 1999: 2001, 2000: 2002, 2001: 2003, 2002: 2004, 2003: 2005, 2004: 2006, 2005: 2007, 2006: 2007, 2007: 2007},
    2008: {1999: 2001, 2000: 2002, 2001: 2003, 2002: 2004, 2003: 2005, 2004: 2006, 2005: 2007, 2006: 2008, 2007: 2008, 2008: 2008},
    2009: {2000: 2002, 2001: 2003, 2002: 2004, 2003: 2005, 2004: 2006, 2005: 2007, 2006: 2008, 2007: 2009, 2008: 2009, 2009: 2009},
}
for vfy, m in VINTAGE_SRC.items():   # each year from the latest 10-K published by the vintage that reports it
    for y, f in m.items():
        assert y in FIVE[f] and not any(y in FIVE[g] for g in range(f + 1, vfy + 1)), (vfy, y, f)
for vfy, m in SHARES_SRC.items():
    for y, f in m.items():
        assert y in IS[f] and not any(y in IS[g] for g in range(f + 1, vfy + 1)), (vfy, y, f)

# the company's FY2008 and FY2009 EPS excluding restructuring and other transformation charges (the Q4 releases; the ACN rule)
FY_ADJ = {2008: dict(eps=REC["Q4 FY08"]["eps_adj"][1][2], gaap=REC["Q4 FY08"]["eps"][1][2], q="Q4 FY08",
                     oi_adj_m=REC["Q4 FY08"]["oi_adj"][1][2], rows=[REC["Q4 FY08"]["eps"][0], REC["Q4 FY08"]["eps_adj"][0],
                                                                       REC["Q4 FY08"]["oi_adj"][0]]),
          2009: dict(eps=REC["Q4 FY09"]["eps_adj"][1][2], gaap=REC["Q4 FY09"]["eps"][1][2], q="Q4 FY09",
                     oi_adj_m=REC["Q4 FY09"]["oi_adj"][1][2], rows=[REC["Q4 FY09"]["eps"][0], REC["Q4 FY09"]["eps_adj"][0],
                                                                       REC["Q4 FY09"]["oi_adj"][0]])}
assert FY_ADJ[2008]["eps"] == 0.71 and FY_ADJ[2008]["gaap"] == 0.43 and FY_ADJ[2009]["eps"] == 0.80 and FY_ADJ[2009]["gaap"] == 0.52
assert REC["Q4 FY09"]["eps_adj"][1][3] == 0.71 and REC["Q4 FY09"]["oi_adj"][1][3] == FY_ADJ[2008]["oi_adj_m"]
for y in (2008, 2009):
    assert FIVE[y][y]["eps"] == FY_ADJ[y]["gaap"], (y, "the 10-K's GAAP EPS equals the release's")
FY_ADJ_Q = {2008: quote(R["Q4 FY08"], "Excluding these charges, non-GAAP EPS for fiscal year 2008 was $0.71 per share."),
            2009: quote(R["Q4 FY09"], "EPS increased 21% to $0.52 from $0.43 in the prior year; Non-GAAP EPS increased 13% to $0.80 from "
                                      "$0.71 in the prior year.")}
NONGAAP_WHY = quote(R["Q4 FY08"], "More specifically, management excludes each of those items mentioned above because it believes that these "
                                  "costs do not reflect expected future operating expenses and do not contribute to a meaningful evaluation "
                                  "of the company’s current or future operating performance or comparisons to the company’s past operating "
                                  "performance.")


def vintage(fy):
    sid = KID[fy]
    pub = KPUB[fy]
    m, ms = VINTAGE_SRC[fy], SHARES_SRC[fy]
    eps, eps_src, eps_pub, rev, rev_src, sh, sh_src, eps_notes = {}, {}, {}, {}, {}, {}, {}, {}
    for y in sorted(m):
        f5 = m[y]
        e = FIVE[f5][y]["eps"]
        eps_src[str(y)], eps_pub[str(y)] = KID[f5], KPUB[f5]
        if y in FY_ADJ:       # the company's figure excluding restructuring and other transformation charges, from its Q4 release
            assert e == FY_ADJ[y]["gaap"]
            e = FY_ADJ[y]["eps"]
            eps_src[str(y)] = REL[FY_ADJ[y]["q"]][0]
            eps_pub[str(y)] = REL[FY_ADJ[y]["q"]][2]
            eps_notes[str(y)] = (f"FY{y % 100:02d} ${e:.2f}, the company's figure excluding restructuring charges and other transformation "
                                 f"charges ({FY_ADJ[y]['q']} release: '{FY_ADJ_Q[y]}'); GAAP ${FY_ADJ[y]['gaap']:.2f}")
        eps[str(y)] = e
        # revenue from the same 10-K's statement of earnings where it prints the year (thousands, or tenths of a million), else its
        # five-year data (the FY2007 10-K's table is in whole millions)
        rev[str(y)] = round((IS[f5][y]["revenue_k"] if y in IS.get(f5, {}) else FIVE[f5][y]["revenue_k"]) / 1e6, 6)
        rev_src[str(y)] = KID[f5]
        fs = ms[y]
        sh[str(y)] = round(IS[fs][y]["diluted_shares_k"] / 1000, 3)
        sh_src[str(y)] = KID[fs]
    st = IS[fy][fy]
    five = FIVE[fy][fy]
    if fy in FY_ADJ:
        oi = FY_ADJ[fy]["oi_adj_m"] * 1000
        om_note = (f"FY{fy % 100:02d} operating income excluding restructuring and other transformation charges ${oi / 1000:,.1f}M / revenue "
                   f"${st['revenue_k'] / 1000:,.1f}M ({FY_ADJ[fy]['q']} release's reconciliation; GAAP "
                   f"{five['op_k'] / st['revenue_k'] * 100:.2f}%)")
    else:
        oi = IS[fy][fy].get("op_k") or five["op_k"]
        om_note = f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K)"
    groups, seg_rows = segments(fy)
    cfo, cap, rep = cash_flow(fy)
    u = 1.0 if fy == 2007 else 1000.0
    prev_rev = FIVE[fy][fy - 1]["revenue_k"]
    v = dict(published=pub, sources=[sid] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {sid},
                                                   key=lambda s: int(s[2:])),
             fy_label=f"FY{fy % 100:02d}", company="Starbucks Corporation", exchange="Nasdaq",
             fiscal_year="ends on the Sunday closest to September 30", kind="DURABLE",
             why=(f"'{OPEN[fy]}' '{COMP[fy]}' '{QSR[fy]} ...' (FY{fy} 10-K); DURABLE: the 10-K does not call the business cyclical "
                  "(the word does not appear in it)"),
             business_line="specialty coffee: company-operated and licensed stores, packaged coffee and tea, ready-to-drink beverages",
             eps_normalized=eps, eps_sources=eps_src, eps_published=eps_pub, eps_notes=eps_notes, revenue_usd_b=rev,
             revenue_sources=rev_src, diluted_shares_m=sh, shares_sources=sh_src,
             normalization=("diluted EPS before the cumulative effect of the FIN 47 accounting change (fiscal 2006), each year from the "
                            "latest filing that reports it (the five-year selected data), on the AS_OF share basis; "
                            + (" and ".join(f"FY{y % 100:02d}" for y in sorted(FY_ADJ) if y <= fy) + " at the company's figure"
                               + ("s" if fy > 2008 else "") + " excluding restructuring and other transformation charges (the ACN rule), "
                               "GAAP otherwise " if fy >= 2008 else "GAAP ")
                            + "(no other year is near the AAPL FY2002 test or its mirror on the items its statements list: at most "
                            f"{max(abs(d['share_of_net_income_pct']) for d in ONE_OFF.values()):.1f}% of a year's net income, fiscal 2000's "
                            "Internet-related investment losses; the FY2000 10-K's $0.71 without them is on the basis before the FY2004 "
                            "10-K/A restatement and the 2001 split, so the restated GAAP year stands)"),
             margin_signal_name="Operating margin change",
             prev_fy_op_margin=r2(oi / st["revenue_k"] * 100), prev_fy_op_margin_note=om_note,
             prev_fy_sales_growth=r1(pct(prev_rev, five["revenue_k"])), prev_fy_comps=five["comps"],
             prev_fy_stores=five["stores"], prev_fy_stores_growth=r1(pct(FIVE[fy][fy - 1]["stores"], five["stores"])),
             prev_fy_pretax_margin=r2(st["pretax_k"] / st["revenue_k"] * 100),
             prev_fy_pretax_margin_note=(f"FY{fy % 100:02d} earnings before income taxes ${st['pretax_k'] / 1000:,.1f}M / revenue "
                                         f"${st['revenue_k'] / 1000:,.1f}M (FY{fy} 10-K; GAAP)"),
             tax_rate=round(st["tax_k"] / st["pretax_k"], 3),
             tax_note=(f"FY{fy % 100:02d} income taxes ${st['tax_k'] / 1000:,.1f}M / earnings before income taxes ${st['pretax_k'] / 1000:,.1f}M "
                       f"(FY{fy} 10-K)"),
             fcf_b=round((cfo[1][0] + cap[1][0]) * u / 1e6, 3), fcf_label=f"FY{fy % 100:02d}",
             fcf_note=(f"net cash provided by operating activities ${cfo[1][0] * u / 1000:,.1f}M less additions to property, plant and "
                       f"equipment ${-cap[1][0] * u / 1000:,.1f}M"),
             dividend_annual=0.0, dividend_note=f"none: '{DIV[fy]}' (FY{fy} 10-K)",
             groups=groups, groups_basis=f"FY{fy % 100:02d} segment revenue (FY{fy} 10-K)",
             cash_return_text=((f"repurchases ${-rep[1][0] * u / 1e6:.2f}B in FY{fy % 100:02d} (the cash flow statement's repurchase of common "
                                "stock); no dividend ever paid") if rep[1][0] else
                               f"no repurchases in FY{fy % 100:02d} (the cash flow statement's repurchase of common stock is nil); no dividend ever paid"),
             rows=dict(five_year=five["rows"], statement=IS[fy]["rows"], segments=seg_rows, cfo=cfo[0], capex=cap[0], repurchase=rep[0]),
             listing_quote=LISTING[fy], published_note=f"FY{fy} 10-K")
    return v


V = [vintage(2007), vintage(2008), vintage(2009)]

# ── prints: each earnings release's statement of earnings, store data and balance sheet ─────────────────────────────────────────────
QUARTERS = ["Q2 FY07", "Q3 FY07", "Q4 FY07", "Q1 FY08", "Q2 FY08", "Q3 FY08", "Q4 FY08", "Q1 FY09", "Q2 FY09", "Q3 FY09", "Q4 FY09"]
REL_DATA = {}
STMT_AFTER = "CONSOLIDATED STATEMENTS OF EARNINGS"


def release(q):
    path = R[q]
    g = lambda lab, n=2: row(path, lab, n, after=STMT_AFTER)
    d = dict(sales=g("Total net revenues"),
             op=g(("Operating income", "Operating income/(loss)", "Operating income (loss)")),
             eps=g(("Earnings before cumulative effect of change in accounting principle — diluted", "Net earnings per common share — diluted",
                    "Net earnings per common share - diluted")),
             shares=g(("Weighted avg. shares outstanding — diluted", "Weighted avg. shares outstanding - diluted")))
    unit = 1.0 if q in ("Q2 FY07", "Q3 FY07", "Q4 FY07") else 1000.0      # thousands to Q4 FY07, millions from Q1 FY08
    d["unit"] = unit
    if q != "Q2 FY07":
        ls = lines(path)
        i = next(i for i, ln in enumerate(ls) if "Stores open as of" in ln)
        tot = next(ln for ln in ls[i:i + 20] if ln.startswith("Total | "))
        note(path, tot)
        v = cells(tot)
        d["stores"] = (tot, v[-2:])
        if q == "Q3 FY09":     # the Q3 FY09 release prints no balance sheet
            d["cash"] = d["stb"] = d["ltd"] = None
            d["sti"] = []
        else:
            d["cash"] = row(path, "Cash and cash equivalents", 2)
            d["sti"] = [row(path, lab, 2) for lab in ("Short-term investments — available-for-sale securities",
                                                     "Short-term investments - available-for-sale securities",
                                                     "Short-term investments — trading securities",
                                                     "Short-term investments - trading securities")
                        if any(ln.split(" | ")[0] == lab for ln in lines(path))]
            assert len(d["sti"]) == 2, q
            d["stb"] = row(path, "Commercial paper and short-term borrowings", 2)
            d["ltd"] = row(path, "Long-term debt", 2)
    REL_DATA[q] = d
    return d


for q in QUARTERS:
    release(q)
PERIOD_END = {"Q2 FY07": "2007-04-01", "Q3 FY07": "2007-07-01", "Q4 FY07": "2007-09-30", "Q1 FY08": "2007-12-30", "Q2 FY08": "2008-03-30",
              "Q3 FY08": "2008-06-29", "Q4 FY08": "2008-09-28", "Q1 FY09": "2008-12-28", "Q2 FY09": "2009-03-29", "Q3 FY09": "2009-06-28",
              "Q4 FY09": "2009-09-27"}
PE_WORDS = {"Q3 FY07": "July 1, 2007", "Q4 FY07": "September 30, 2007", "Q1 FY08": "December 30, 2007", "Q2 FY08": "March 30, 2008",
            "Q3 FY08": "June 29, 2008", "Q4 FY08": "September 28, 2008", "Q1 FY09": "December 28, 2008", "Q2 FY09": "March 29, 2009",
            "Q3 FY09": "June 28, 2009", "Q4 FY09": "September 27, 2009"}
for q, w in PE_WORDS.items():
    quote(R[q], w)
# consolidated comparable store sales for the quarter, as each release states it (in words: 'four percent'); none in numbers in the
# Q2-Q4 FY08 releases ('a mid-single-digit decline in U.S. comparable store sales'), nor in the 10-Qs that follow them, so n/r
COMPS = {
    "Q3 FY07": (4, "Comparable store sales growth of four percent"),
    "Q4 FY07": (4, "Comparable store sales growth of four percent"),
    "Q1 FY08": (1, "Consolidated comparable store sales grew one percent in the first quarter"),
    "Q2 FY08": (None, "Lower than expected revenue was driven by a mid-single-digit decline in U.S. comparable store sales, driven by decreased traffic."),
    "Q3 FY08": (None, "which resulted in a mid-single-digit decline in U.S. comparable store sales, and was a slight deterioration from the second quarter"),
    "Q4 FY08": (None, "The company’s lower than expected revenue growth was driven by an 8 percent decrease in U.S. comparable store sales for the quarter"),
    "Q1 FY09": (-9, "driven by consolidated comparable store sales of negative nine percent"),
    "Q2 FY09": (-8, "Comparable store sales of negative eight percent; compared to negative nine percent in Q1 2009"),
    "Q3 FY09": (-5, "Comparable store sales decline of 5%, a sequential improvement from a decline of 8% in Q209"),
    "Q4 FY09": (-1, "Consolidated same store sales improved to negative 1% from negative 5% in the previous quarter."),
}
for q, (v, s) in COMPS.items():
    quote(R[q], s)
COMPS_10Q = {"Q2 FY08": ("SB25", "offset by a mid-single-digit decline in U.S. comparable store sales for the second quarter of fiscal 2008"),
             "Q3 FY08": ("SB26", "offset by a mid-single-digit decline in comparable store sales for the third quarter of fiscal 2008")}
for q, (sid, s) in COMPS_10Q.items():
    quote(Q10[sid], s)
for sid in Q10:     # neither 10-Q states the quarter's consolidated comparable store sales in numbers
    assert not re.search(r"[Cc]onsolidated comparable store sales (?:declined|decreased|grew|increased) (?:by )?\d", text(Q10[sid])), sid
quote(K[2008], "For fiscal year 2008 comparable store sales declined 5% in the US, with a declining trend over the course of the year, "
               "ending with a decline of 8% in the fourth quarter.")
Q309_BS = quote(R["Q3 FY09"], "Starbucks used its strong ongoing operating cash flow to reduce its short-term borrowings to a zero balance at "
                              "the end of Q309, and expects the balance to remain below $50 million for the remainder of the fiscal year.")
NEXT_MONTH = {1: "April", 2: "July", 3: "November", 4: "January"}
YEAR_AGO_TOL = {"Q4 FY09": 0.15}       # the Q4 FY09 release prints Q4 FY08 revenue as $2,515.5M (the Q4 FY08 release: $2,515.4M)
ADJ_Q = {"Q4 FY08": (0, 1), "Q1 FY09": (0, 1), "Q2 FY09": (0, 1), "Q3 FY09": (0, 1), "Q4 FY09": (0, 1)}
PRINTS = []
for i, q in enumerate(QUARTERS):
    if q in ("Q2 FY07",):
        continue
    d = REL_DATA[q]
    prv = REL_DATA[QUARTERS[i - 1]]
    u = d["unit"]
    qn, fy = int(q[1]), 2000 + int(q[-2:])
    sid, acc, pub, day, acc_t = REL[q]
    sales, sales0 = d["sales"][1][0] * u, d["sales"][1][1] * u
    prev_q = prv["sales"][1][0] * prv["unit"]
    if i >= 5:
        ya = REL_DATA[QUARTERS[i - 4]]
        tol = YEAR_AGO_TOL.get(q, 0.0) * 1000 + (100.0 if ya["unit"] != u else 0.0)    # millions against thousands: Q3 FY08 prints $2,359.3M (Q3 FY07: $2,359,245K)
        assert abs(ya["sales"][1][0] * ya["unit"] - sales0) <= tol, (q, "year-ago revenue")
    oi, oi0 = d["op"][1][0] * u, d["op"][1][1] * u
    eps, eps0 = d["eps"][1][0], d["eps"][1][1]
    basis = "GAAP"
    if q in ADJ_Q:       # the release's reconciliation prints the quarter and the year-ago quarter excluding the charges (the ACN rule)
        rc = REC[q]
        assert rc["oi"][1][0] * 1000 == oi and rc["eps"][1][0] == eps, (q, "reconciliation against the statement")
        oi_a, oi0_a = rc["oi_adj"][1][0] * 1000, rc["oi_adj"][1][1] * 1000
        eps_a, eps0_a = rc["eps_adj"][1][0], rc["eps_adj"][1][1]
        basis = "company's figures excluding restructuring and other transformation charges"
    else:
        oi_a, oi0_a, eps_a, eps0_a = oi, oi0, eps, eps0
    stores, stores0 = d["stores"][1]
    cash = d["cash"][1][0] + sum(x[1][0] for x in d["sti"]) if d["cash"] else None
    debt = d["stb"][1][0] + d["ltd"][1][0] if d["stb"] else None
    comps, comps_s = COMPS[q]
    om, om0 = oi_a / sales * 100, oi0_a / sales0 * 100
    nq = qn % 4 + 1
    eps_pct = r1((eps_a - eps0_a) / abs(eps0_a) * 100)
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    raw = dict(sales_k=sales, sales_prior_k=sales0, sales_prev_q_k=prev_q, op_income_k=oi_a, op_income_prior_k=oi0_a,
               op_income_gaap_k=oi, op_income_gaap_prior_k=oi0, stores=stores, stores_prior=stores0, eps=eps_a, eps_prior=eps0_a,
               eps_gaap=eps, eps_gaap_prior=eps0)
    p = dict(quarter=q, fy=fy, q=qn, published=pub, source=sid, release=day,
             release_time=f"after the close on {day}: 8-K accepted {acc_t} ET; public before the open of the next trading day {pub}",
             period_end=PERIOD_END[q], raw=raw,
             rows=dict(sales=d["sales"][0], op=d["op"][0], eps=d["eps"][0], shares=d["shares"][0], stores=d["stores"][0],
                       **({"cash": [d["cash"][0]] + [x[0] for x in d["sti"]], "debt": [d["stb"][0], d["ltd"][0]]} if d["cash"] else {}),
                       **({"reconciliation": [REC[q][k][0] for k in ("oi", "oi_adj", "eps", "eps_adj")]} if q in ADJ_Q else {})),
             sales_prev_q_row={"source": REL[QUARTERS[i - 1]][0], "row": prv["sales"][0]},
             extra_sources=[REL[QUARTERS[i - 1]][0]],
             sales_b=round(sales / 1e6, 4), sales_pct=r1(pct(sales0, sales)), seq_pct=r1(pct(prev_q, sales)),
             comps_pct=comps, comps_quote=comps_s,
             stores=int(stores), stores_pct=r1(pct(stores0, stores)),
             op_margin=r2(om), op_margin_prior=r2(om0), op_margin_bp=r1((om - om0) * 100), basis=basis,
             eps_q=eps_a, eps_q_prior=eps0_a, eps_pct=eps_pct, diluted_shares_m=round(d["shares"][1][0] * (u / 1000.0), 3),
             cash_b=round(cash * u / 1e6, 4) if cash is not None else None, debt_b=round(debt * u / 1e6, 4) if debt is not None else None,
             sales_note=(f"total net revenues ${sales / 1000:,.1f}M vs ${sales0 / 1000:,.1f}M a year earlier, ${prev_q / 1000:,.1f}M the "
                         "quarter before"),
             comps_note=(f"consolidated comparable store sales {comps:+d}% ('{comps_s}')" if comps is not None else
                         f"consolidated comparable store sales not reported in numbers ('{comps_s}'): n/r, scored at BASE"),
             stores_note=f"stores open {int(stores):,} vs {int(stores0):,} a year earlier (the release's store data)",
             eps_note=(f"diluted EPS {usd(eps_a)} vs {usd(eps0_a)}" + (f" excluding restructuring and other transformation charges (GAAP "
                                                                     f"{usd(eps)} vs {usd(eps0)})" if q in ADJ_Q else
                                                                     " (GAAP" + (", before the cumulative effect of the FIN 47 change a year "
                                                                                 "earlier)" if q == "Q4 FY07" else ")"))),
             margin_note=(f"operating margin {om:.2f}% vs {om0:.2f}%" + (f" excluding the charges (GAAP {oi / sales * 100:.2f}% vs "
                                                                         f"{oi0 / sales0 * 100:.2f}%)" if q in ADJ_Q else " (GAAP)")),
             shares_note=f"diluted shares {d['shares'][1][0] * u / 1000:,.1f}M",
             debt_note=(f"commercial paper and short-term borrowings plus long-term debt ${debt * u / 1e6:.3f}B" if debt is not None else
                        f"no balance sheet in the release ('{Q309_BS}')"),
             next_print=f"Q{nq} FY{(fy + (1 if qn == 4 else 0)) % 100:02d} print ({NEXT_MONTH[qn]})")
    PRINTS.append(p)
assert [p["quarter"] for p in PRINTS] == QUARTERS[1:]
NOTES = {
    "Q2 FY08": quote(R["Q2 FY08"], "The company estimates that costs associated with the implementation of its transformation agenda and charges "
                                    "related to the rationalization of its store portfolio negatively impacted EPS by approximately $0.03 per share."),
    "Q3 FY08": quote(R["Q3 FY08"], "The company estimates that costs associated with the ongoing implementation of its transformation agenda "
                                    "impacted third quarter 2008 EPS by approximately $0.17 per share, primarily for restructuring charges "
                                    "associated with the U.S. company-operated store closures announced on July 1, 2008 totaling $167.7 million "
                                    "pre-tax or $0.14 per share after tax."),
}
for p in PRINTS:
    if p["quarter"] in NOTES:
        p["note"] = (f"'{NOTES[p['quarter']]}' (an effect, not a figure excluding the items: the quarter stays GAAP)")

# the Q4 prints' full years (each extends the history from its release until the 10-K)
FY_Q = {2007: quote(R["Q4 FY07"], "Earnings per share for the period increased to $0.87 compared to $0.71 a year ago."),
        2008: FY_ADJ_Q[2008], 2009: FY_ADJ_Q[2009]}
for q, fy in (("Q4 FY07", 2007), ("Q4 FY08", 2008), ("Q4 FY09", 2009)):
    path = R[q]
    g = lambda lab: row(path, lab, 2, after=STMT_AFTER, after_nth=2)     # the second statement of earnings: the 52 weeks
    d = {k: g(lab) for k, lab in (("sales", "Total net revenues"), ("op", ("Operating income",)),
                                  ("pre", ("Earnings before income taxes",)), ("tax", ("Income taxes (c)", "Income taxes")),
                                  ("eps", ("Earnings before cumulative effect of accounting change — diluted", "Net earnings per common share — diluted")),
                                  ("sh", ("Weighted avg. shares outstanding — diluted",)))}
    u = 1.0 if fy == 2007 else 1000.0
    s, s0 = d["sales"][1][0] * u, d["sales"][1][1] * u
    p = next(x for x in PRINTS if x["quarter"] == q)
    if fy in FY_ADJ:
        eps, oi = FY_ADJ[fy]["eps"], FY_ADJ[fy]["oi_adj_m"] * 1000
        nn = (f"FY{fy % 100:02d} ${eps:.2f} from the {q} release, the company's figure excluding restructuring and other transformation "
              f"charges ('{FY_Q[fy]}'; GAAP ${d['eps'][1][0]:.2f})")
        omn = f"FY{fy % 100:02d} operating income excluding the charges ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)"
        assert d["eps"][1][0] == FY_ADJ[fy]["gaap"]
    else:
        eps, oi = d["eps"][1][0], d["op"][1][0] * u
        nn = f"FY{fy % 100:02d} diluted EPS ${eps:.2f} from the {q} release ('{FY_Q[fy]}')"
        omn = f"FY{fy % 100:02d} operating income ${oi / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release)"
    comps_fy = {2007: 5, 2008: -3, 2009: -6}[fy]
    stores_fy = p["raw"]["stores"]
    p["fy_actual"] = dict(fy=fy, fy_label=f"FY{fy % 100:02d}", eps_normalized=eps, revenue_usd_b=round(s / 1e6, 6),
                          diluted_shares_m=round(d["sh"][1][0] * u / 1000, 3), normalization_note=nn,
                          op_margin=r2(oi / s * 100), op_margin_note=omn,
                          pretax_margin=r2(d["pre"][1][0] * u / s * 100),
                          pretax_margin_note=f"FY{fy % 100:02d} earnings before income taxes ${d['pre'][1][0] * u / 1000:,.1f}M / revenue ${s / 1000:,.1f}M ({q} release; GAAP)",
                          sales_growth=r1(pct(s0, s)), comps=comps_fy, stores=stores_fy,
                          stores_growth=r1(pct(p["raw"]["stores_prior"], stores_fy)),
                          tax_rate=round(d["tax"][1][0] / d["pre"][1][0], 3),
                          tax_note=f"FY{fy % 100:02d} income taxes ${d['tax'][1][0] * u / 1000:,.1f}M / pre-tax ${d['pre'][1][0] * u / 1000:,.1f}M",
                          rows=[d[k][0] for k in ("sales", "op", "pre", "tax", "eps", "sh")])
    # each Q4 release's year equals the 10-K that follows
    assert abs(IS[fy][fy]["revenue_k"] - s) <= (0.5 if fy == 2007 else 60.0), (fy, "revenue")
    assert FIVE[fy][fy]["eps"] == d["eps"][1][0] and FIVE[fy][fy]["comps"] == comps_fy and FIVE[fy][fy]["stores"] == stores_fy, (fy, "Q4 vs 10-K")
COMPS_FY_Q = {2007: quote(R["Q4 FY07"], "Comparable store sales growth of five percent"),
              2008: quote(R["Q4 FY08"], "offset by a 3 percent decline in comparable store sales for the 12-month period"),
              2009: quote(R["Q4 FY09"], "primarily due to a 6% decline in comparable store sales")}

# ── guides ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
GUIDES = []


def guide(src_key, fy, **fields):
    if src_key in REL:
        sid, acc, pub, day, acc_t = REL[src_key]
        path = R[src_key]
        docname = (f"the 8-K of {acc_t[:10]}" if src_key.startswith("P ") else f"{src_key} release")
    else:
        sid, pub, path = KID[src_key], KPUB[src_key], K[src_key]
        docname = f"FY{src_key} 10-K"
    g = dict(fy=fy, published=pub, source=sid, doc=docname)
    for k, v in fields.items():
        if k.endswith("_quote"):
            if isinstance(v, list):
                for x in v:
                    quote(path, x)
            else:
                quote(path, v)
        g[k] = v
    GUIDES.append(g)
    return g


Q4_07_REV = "Total net revenue growth of approximately 17 to 18 percent;"
guide("Q4 FY07", 2008, eps_guide=[1.02, 1.05], eps_basis="GAAP diluted EPS (no figure excluding items is given)",
      eps_quote="Diluted earnings per share in the range of $1.02 to $1.05 representing 17 percent to 21 percent growth, with earnings per "
                "share expansion expected to be greater in the second half of fiscal 2008;",
      rev_guide_pct=[17.0, 18.0], rev_quote=Q4_07_REV,
      margin_words="Total company operating margin to expand slightly year-over-year, with improvement expected to be in the second half of fiscal 2008;",
      margin_words_quote="Total company operating margin to expand slightly year-over-year, with improvement expected to be in the second half of fiscal 2008;",
      display="Comparable store sales growth in the range of three to five percent; First quarter fiscal 2008 earnings per share of $0.28 (a quarter: display only)",
      display_quote=["Comparable store sales growth in the range of three to five percent;", "First quarter fiscal 2008 earnings per share of $0.28;"])
guide(2007, 2008, eps_guide=[1.02, 1.05], eps_basis="GAAP diluted EPS",
      eps_quote="Earnings per share in the range of $1.02 to $1.05, representing 17% to 21% growth, with earnings per share expansion "
                "expected to be greater in the second half of fiscal 2008.",
      rev_guide_pct=[17.0, 18.0], rev_quote="Total net revenue growth in the range of approximately 17% to 18%, to over $11 billion; and",
      display="Comparable store sales growth in the range of 3% to 5% (display only)",
      display_quote="Comparable store sales growth in the range of 3% to 5%;")
guide("Q1 FY08", 2008, eps_words="it expects low double digit EPS expansion for this fiscal year",
      eps_words_quote="The company said that in light of the ongoing implementation of its transformation agenda, and the continued "
                      "macroeconomic weakness, it expects low double digit EPS expansion for this fiscal year.",
      note=("'low double digit EPS expansion' is words: the last numeric range stands (the ACN words rule; the GOOG and HON 'double digit' "
            "reading)"))
guide("P Q2 FY08", 2008, quarter="Q2 FY08", q_rev_growth=[12.0, 12.0],
      q_rev_quote="For the second fiscal quarter ended March 30, 2008, the company now expects revenue to increase 12 percent and earnings "
                  "per share (EPS) to be $0.15, compared with $0.19 per share for the same period a year ago.",
      withdrawn=["eps_guide"],
      withdrawn_quote=("the company now expects full-year fiscal 2008 EPS to be somewhat lower than the $0.87 reported in fiscal 2007. At this "
                       "time, the company is not providing a more precise expectation due to lack of visibility into near-term economic conditions"),
      note=("a preliminary-results 8-K: its second-quarter figures are no print (the WM and WFC rule); its revenue estimate for the quarter "
            "just ended is that quarter's guide (the TMO and AMD rule); 'somewhat lower than the $0.87' is a one-sided bound (no field) and "
            "the range of $1.02 to $1.05 is withdrawn"))
guide("Q2 FY08", 2008, rev_guide_pct=[13.0, 14.0],
      rev_quote="In line with this revised view, Starbucks anticipates total net revenue growth of 13 percent to 14 percent in fiscal year 2008.",
      eps_bound="Starbucks expects full-year fiscal 2008 EPS to be somewhat lower than the $0.87 reported in fiscal 2007",
      eps_bound_quote="Starbucks expects full-year fiscal 2008 EPS to be somewhat lower than the $0.87 reported in fiscal 2007",
      display=("the three-year targets: fiscal 2009 EPS $0.90 to $1.00, fiscal 2010 $1.10 to $1.20, fiscal 2011 $1.35 to $1.50 (each a later "
               "year's guide: the FY2009 range is recorded as its own guide below)"),
      display_quote="For fiscal 2011, EPS is expected to be in the range of $1.35 to $1.50. For fiscal 2010, Starbucks anticipates EPS in the range of $1.10 to $1.20.")
guide("Q2 FY08", 2009, eps_guide=[0.90, 1.00], eps_basis="EPS as published (no basis stated)",
      eps_quote="In 2009, the company is targeting an EPS range of $0.90 to $1.00, as it will continue to invest in its transformation agenda, "
                "with the benefits still in the early stages.",
      note="a later year's target, read only once fiscal 2009 is the current year")
guide("Q3 FY08", 2008, rev_guide_pct=[11.0, 11.0],
      rev_quote="In line with this revised view, Starbucks anticipates total net revenue growth of approximately 11 percent in fiscal year 2008.",
      eps_words="non-GAAP EPS to be in the mid-seventy-cent range",
      eps_words_quote="As a result, Starbucks now expects full-year fiscal 2008 non-GAAP EPS to be in the mid-seventy-cent range",
      note="'in the mid-seventy-cent range' is words (no field: the SCHW 'mid-$.70s' reading), so after the withdrawal FY07's EPS stands")
guide("Q3 FY08", 2009, eps_guide=[0.90, 1.00],
      eps_basis="non-GAAP EPS excluding the carry-over of the fiscal 2008 store closures' lease termination and severance costs (the ACN rule)",
      eps_quote="For fiscal year 2009, the company expects its non-GAAP EPS target, which excludes carry over of lease termination and "
                "severance costs from the fiscal 2008 U.S. and Australia store closures, to remain in the range of $0.90 to $1.00.")
Q4_08_SC = ("Starbucks believes that if it were to report a two percent decline in consolidated comparable store sales in fiscal 2009, the "
            "company would deliver GAAP EPS of about $0.78 per share, or non-GAAP EPS of approximately $0.90 per share. If the current "
            "environment worsens, the company believes even a five percent decrease in consolidated comparable store sales would result in "
            "GAAP EPS of approximately $0.68 per share, or non-GAAP EPS of around $0.80 per share. In the event of further deterioration in "
            "consumer spending and its associated impact on traffic, Starbucks believes a seven percent decline in consolidated same store "
            "sales would lead to GAAP EPS of approximately $0.59 per share, or non-GAAP EPS relatively flat year-over-year.")
guide("Q4 FY08", 2009, eps_guide=[FY_ADJ[2008]["eps"], 0.90],
      eps_basis=("non-GAAP EPS excluding up to $0.12 of lease exit costs (the ACN rule), read as a conditional range in numbers (the SPGI "
                 "2008 rule): the three scenarios' non-GAAP EPS, 'relatively flat year-over-year' on the $0.71 baseline (the 'flat is 0' "
                 "rule), $0.80 and $0.90"),
      eps_quote=Q4_08_SC,
      eps_gaap="the scenarios' GAAP EPS $0.59, $0.68 and $0.78 (display only)",
      display="no revenue figure (the scenarios are comparable store sales of -2%, -5% and -7%: components, display only)",
      display_quote="The company is not providing specific quarterly EPS targets for fiscal 2009")
guide(2008, 2009, rev_guide_pct=[0.0, 0.0],
      rev_quote="For fiscal 2009, the Company expects total revenues to be relatively flat compared to fiscal 2008, with variations driven by "
                "the level of comparable store sales.",
      note="'relatively flat' total revenues read as 0% (the 'flat is 0' rule of SPGI and MMM)")
guide("Q1 FY09", 2009, withdrawn=["eps_guide", "rev_guide_pct"],
      withdrawn_quote="Given the uncertainty in the global consumer retail environment, Starbucks is not providing revenue and earnings guidance at this time.")
guide("Q3 FY09", 2009, eps_guide=[0.74, 0.75],
      eps_basis="non-GAAP EPS (excluding restructuring charges), the figure without the announced items (the ACN rule)",
      eps_quote="Based on year-to-date performance, along with its current outlook for the fourth quarter, Starbucks expects to achieve "
                "full year EPS within a range of $0.44 to $0.45 per share on a GAAP basis, and $0.74 to $0.75 per share on a non-GAAP basis.",
      eps_gaap="GAAP $0.44 to $0.45 (display only)")
guide("Q3 FY09", 2010, eps_growth=[13.0, 18.0],
      eps_quote="The company expects non-GAAP EPS growth in the range of 13 percent to 18 percent, excluding $0.02 to $0.03 of expected "
                "restructuring charges in the first half of fiscal 2010, and including approximately $0.02 of additional EPS from the extra "
                "week in the fiscal fourth quarter, as fiscal 2010 is a 53-week year for Starbucks.",
      note="a later year's target stated as growth on a base not yet published: no field")
guide("Q4 FY09", 2010, eps_growth=[15.0, 20.0], eps_growth_base=FY_ADJ[2009]["eps"],
      eps_guide=[round(FY_ADJ[2009]["eps"] * 1.15, 4), round(FY_ADJ[2009]["eps"] * 1.20, 4)],
      eps_basis="non-GAAP EPS growth on FY09's non-GAAP $0.80, converted on it (the UPS eps_growth rule)",
      eps_quote="The company now expects non-GAAP EPS growth in the range of 15% to 20% from FY09 non-GAAP EPS of $0.80, excluding $0.02 to "
                "$0.03 of expected restructuring charges, and including approximately $0.02 to $0.03 of additional EPS from the extra week "
                "in the fiscal fourth quarter, as fiscal 2010 is a 53-week year for Starbucks.",
      rev_words="revenue growth in the low-to-mid single digits",
      rev_words_quote="The company is targeting revenue growth in the low-to-mid single digits, driven by modestly positive comparable store "
                      "sales, a 53rd fiscal week, and approximately 300 planned net new stores.",
      note="'low-to-mid single digits' is words (no field), so the latest quarter's revenue growth stands in")
guide(2009, 2010, rev_words="revenues to grow in the low-to-mid single digits",
      rev_words_quote="For fiscal 2010, the Company expects revenues to grow in the low-to-mid single digits compared to fiscal 2009",
      note="words (no field)")
quote(R["Q4 FY09"], "Starbucks outlook on the U.S. operating margin has further improved; the company is now targeting full-year operating "
                    "margin improvements for both the U.S. segment and the International segment (excluding restructuring charges) of 200 to "
                    "250 basis points.")
MARGIN_SEG = ("segment operating margin targets (U.S. and International 200 to 250 basis points, excluding restructuring charges) are "
              "components (the MSFT segment rule) and 'a consolidated non-GAAP operating margin that is anticipated to reach double digits' "
              "a one-sided bound: no guided step")
quote(R["Q4 FY09"], "The cumulative result of these expected margins is a consolidated non-GAAP operating margin that is anticipated to reach double digits.")
GUIDES[-2]["margin_words"] = MARGIN_SEG
GUIDES.sort(key=lambda g: (g["published"], g["fy"]))

SPLITS = [dict(published="2001-12-20", source="SB2", effective="2001-04-30", ratio=2, label="two-for-one",
               note=("Yahoo's split event of 2001-04-30 (2:1); the FY2004 10-K/A: '" + SPLIT_01 + "' (the FY2001 10-K is the first filing "
                     "in this sheet on the new basis)")),
          dict(published="2005-12-19", source="SB6", effective="2005-10-24", ratio=2, label="two-for-one",
               note=("Yahoo's split event of 2005-10-24 (2:1), the first trading day on the new basis; the FY2005 10-K: '" + SPLIT_05 + "'"))]

SUPPORT = {"SB1": "statement of earnings 1998-2000 (diluted shares on the pre-2001 basis); the fiscal 2000 figure excluding the Internet-related losses (shown only)",
           "SB2": "five-year data 1997-2001 (rule T's 1998 change, the 1998 merger expenses); statement 1999-2001",
           "SB3": "five-year data 1998-2002; statement 2000-2002",
           "SB4": "five-year data 1999-2003; statement 2001-2003",
           "SB5": "the lease accounting restatement: five-year data 2000-2004 and its one-off items; statement 2002-2004",
           "SB6": "five-year data 2001-2005 on the 2005 split basis; statement 2003-2005",
           "SB7": "five-year data 2002-2006; statement 2004-2006",
           "SB8": "the fiscal 2007 history vintage (five-year data 2003-2007, statement 2005-2007), segments, the risk factors' key metrics, the fiscal 2008 targets",
           "SB9": "the fiscal 2008 history vintage (five-year data 2004-2008, statement 2006-2008), segments, the fiscal 2009 revenue outlook",
           "SB10": "the fiscal 2009 history vintage (five-year data 2005-2009, statement 2007-2009), segments, the fiscal 2010 revenue outlook",
           "SB25": "the second quarter's comparable store sales in words only (no consolidated figure)",
           "SB26": "the third quarter's comparable store sales in words only (no consolidated figure)"}
for k, v in SUPPORT.items():
    SRC[k]["supports"] = v
for q, (sid, *_r) in REL.items():
    SRC[sid].setdefault("supports", (f"the {q} statement of earnings, store data, balance sheet and outlook" if not q.startswith("P ")
                                     else "the second quarter's revenue estimate and the withdrawn fiscal 2008 EPS range (preliminary results: no print)"))
for sid in SRC:
    SRC[sid].setdefault("supports", "")

facts = {
    "_doc": ("Point-in-time fact sheet for SBUX retrospectives (retro/build_sbux.py), generated by retro/generators/sbux/gen_sbux.py from "
             "Starbucks Corporation's own filings: every raw figure is the row string it appears in (kept in 'rows'), checked against its "
             "filing, and every growth rate, margin and rule-T value is computed from those figures. Every value carries a source with the "
             "date it became public (EDGAR's acceptance time in ET; after the close, the next trading day)."),
    "ticker": "SBUX",
    "sources": SRC,
    "listing": {"exchange": "NASDAQ Global Select Market", "symbol": "SBUX", "source": "SB8", "quote": LISTING[2007],
                "note": "listed in 1992, long before every ten-year window (the listing rule never binds)"},
    "fiscal_calendar": {"rule": "the Sunday closest to September 30", "quote": cal_quote, "source": "SB8", "fy_ends": fy_ends,
                        "fy_end_sources": fy_end_src},
    "price_basis": ("Yahoo's SBUX series is adjusted for the two-for-one splits of 1993, 1995, 1999-03-22, 2001-04-30, 2005-10-24 and "
                    "2015-04-09, so every 2008-2009 close is Yahoo's times 2 (the 2015 split, after every date) and is the price as traded; "
                    "per-share facts published before the 2001 and 2005 splits are put on the AS_OF basis by the builder (splits)"),
    "history_vintages": V,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": [], "events": [], "company_names": [], "distributions": [],
    "splits": SPLITS,
    "one_off_tests": {str(k): v for k, v in sorted(ONE_OFF.items())},
    "fy2000_excluding_losses": {"source": "SB1", "quote": FY00_EX, "restatement_quote": RESTATE_Q,
                                "note": "shown only: a figure on the basis before the FY2004 10-K/A restatement"},
    "non_gaap_why": {"source": "SB18", "quote": NONGAAP_WHY},
    "comps_fy_quotes": {str(k): v for k, v in COMPS_FY_Q.items()},
    "comps_10q_words": [{"quarter": q, "published": SRC[sid]["published"], "source": sid, "quote": w,
                         "note": "the 10-Q states the quarter's comparable store sales in words only: the print stays n/r (no model reads this)"}
                        for q, (sid, w) in COMPS_10Q.items()],
    "rule_t": RULE_T,
}
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
with open(os.path.join(DIR, "checklist_sbux.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECKLIST, fh, ensure_ascii=False, indent=1)
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        same = fh.read() == out
    print("fact sheet matches" if same else "fact sheet DIFFERS")
    sys.exit(0 if same else 1)
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(out)
print(f"wrote {OUT}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides; checklist {sum(map(len, CHECKLIST.values()))} strings")
for k in ("rev", "comps", "stores", "eps", "op_margin"):
    print(k, RULE_T[k]["values"], RULE_T[k]["thresholds"])
