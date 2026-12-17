#!/usr/bin/env python3
"""Extend retro/facts/DTE.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2013 sheet (gen_dte.py, gen_dte_1013.py; retro/README.md, "DTE", "DTE 2010-2013", "DTE 2014-2017"): every raw
figure from its own row by label (or, where a segment row carries adjustment letters, typed once and asserted present in its row in order),
every growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and a verbatim checklist
written. The downloads (CIK 936340; only the 2014-2017 filings: each vintage's years before its own five-year data are carried from the
latest earlier vintage of the input sheet, which already holds each from the latest filing that reports it):

    python3 retro/tools/edgar.py index 936340 <dir>
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2013-12-01 --to 2018-01-31 --forms 8-K 8-K/A 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2015-07-01 --to 2017-12-31 --forms 10-Q
    python3 -I retro/generators/dte/gen_dte_1417.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/DTE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dte_1417.json

--facts-in is the 2008-2013 sheet (default retro/facts/DTE.json, which must then hold no fact published in 2014 or later). What it
appends (sources DT51 on): four history vintages (the FY2013-FY2016 10-Ks, each the ten fiscal years to the latest one); the sixteen
earnings releases of Q4 2013 to Q3 2017 (each a print; the Q4 2013 and Q4 2014 ones with their full year until the 10-K; from Q3 2015,
when the releases stop printing the sales analysis, the electric utility's sales from the same-day 10-Q, a Q4 from the 10-K's year less
the Q3 10-Q's nine months, dated by the 10-K); every operating EPS range of the releases and the three 8-Ks that change one; a basis
statement for each of 2014-2017 (the year's first reconciliation, its Q1 release, lists the recurring mark-to-market adjustment, so its
operating range leaves a recurring item out from then); the dividend rates; and each vintage's reading of every live theme on the 10-K's
own words. Extending it (2018 on): a gen_dte_1821.py that reads this sheet, asserts every fact to 2017 unchanged and appends.
"""
import argparse
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT = "2014-01-01", "2017-12-31"
CIK = 936340
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("DTE")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
FACTS_IN = A.facts_in or os.path.join(REPO, "retro", "facts", "DTE.json")
old = json.load(open(FACTS_IN, encoding="utf-8"))


def _dates(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "published":
                yield v
            else:
                yield from _dates(v)
    elif isinstance(o, list):
        for v in o:
            yield from _dates(v)


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2014 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT = [max(int(k[2:]) for k in SOURCES) + 1]          # DT51 on
assert NEXT[0] == 51, NEXT


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def sent(p, start):
    """The sentence of the filing that begins with `start` (a decimal point does not end it), quoted."""
    m = re.search(re.escape(start) + r"(?:[^.]|\.(?=\d))*\.", text(p)[0])
    assert m, (os.path.basename(p), start)
    return quote(p, m.group(0))


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")


def row(p, label, start=0, n=None, first=None):
    """The first row at or after line `start` whose first cell matches `label` (a regex) and whose other cells are all numbers
    (`n` of them if given; the first equal to `first` if given); returns (numbers, the row's text, its line index)."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        rest = [c for c in cells[1:] if c]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if (n is None or len(vals) == n) and (first is None or vals[0] == first):
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, start, n, first))


def lead_row(p, label, start, n):
    """A row whose first `n` cells after the label are numbers (a side-by-side table: the electric and gas sales analyses of 2012 on);
    returns those numbers and the row's text."""
    lines = text(p)[1]
    for k in range(start, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > n and all(NUMCELL.match(c) for c in cells[1:n + 1]):
            CHECK.setdefault(p, []).append(lines[k])
            return [num(c) for c in cells[1:n + 1]], lines[k]
    raise AssertionError((os.path.basename(p), label, start))


def eps_cells(line):
    """The figures of a segment EPS row (a dash is zero; a negative split across cells, '(0.08 | )', is negative)."""
    toks = re.findall(r"\(?\d*\.\d+\)?|—", line.split("|", 1)[1])
    return [0.0 if t == "—" else (-float(t.strip("()")) if t.startswith("(") else float(t)) for t in toks]


def line_at(p, pat, start=0):
    lines = text(p)[1]
    return next(k for k in range(start, len(lines)) if re.search(pat, lines[k]))


def typed_row(p, label, start, *vals):
    """A row whose cells carry adjustment letters: its label and the typed figures, in order, are asserted present; returns them."""
    lines = text(p)[1]
    k = next(k for k in range(start, len(lines)) if re.fullmatch(label, lines[k].split("|")[0].strip()))
    toks = re.findall(r"[\d,]*\.?\d+", lines[k].split("|", 1)[1])
    got = [float(t.replace(",", "")) for t in toks]
    j = 0
    for v in vals:
        while j < len(got) and got[j] != v:
            j += 1
        assert j < len(got), (os.path.basename(p), label, vals, lines[k])
        j += 1
    assert got[0] == vals[0], (label, vals, lines[k])
    CHECK.setdefault(p, []).append(lines[k])
    return list(vals), lines[k]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    before 2003 EDGAR records the filing date only (counted as before the open)."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1].endswith("T05:00:00.000Z"):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    return day, when


def src(acc, title, supports, check=True):
    sid = f"DT{NEXT[0]}"
    NEXT[0] += 1
    day, when = pub(acc)
    if check:
        assert START <= day <= CUT, (acc, day)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round(round((b / a - 1) * 100, 2), 1) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)   # CAT rule
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round(round((b / a - 1) * 100, 2), 1) if a > 0 else round(round((b - a) / abs(a) * 100, 2), 1)   # CAT rule
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"


def rev_row(p, start=0, n=None):
    """The consolidated operating revenues: the labelled row, or (from the Q4 2015 release and the FY2015 10-K) the unlabelled total under
    'Operating Revenues' after its utility and non-utility rows, asserted to be their sum."""
    lines = text(p)[1]
    k = line_at(p, r"^Operating Revenues( \||$)", start)
    if lines[k].strip() != "Operating Revenues":
        return row(p, r"Operating Revenues", start=k, n=n)
    u, ru, ku = row(p, r"Utility operations", start=k, n=n)
    nu, rnu, kn = row(p, r"Non-utility operations", start=ku, n=n)
    cells = [c.strip() for c in lines[kn + 1].split("|")]
    assert all(NUMCELL.match(c) for c in cells), lines[kn + 1]
    tot = [num(c) for c in cells]
    assert [a + b for a, b in zip(u, nu)] == tot, (os.path.basename(p), u, nu, tot)
    CHECK[p].append(lines[kn + 1])
    return tot, " / ".join([ru, rnu, lines[kn + 1]]), kn + 1


# ── the 10-Ks of FY2013-FY2016 ─────────────────────────────────────────────────────────────────────────────────────────────────────
NEWK = {2013: "0000936340-14-000014", 2014: "0000936340-15-000014", 2015: "0000936340-16-000243", 2016: "0000936340-17-000064"}
K, KSID = {}, {}
for fy, acc in NEWK.items():
    K[fy] = path(acc, "10-K__*.rows.txt")
    KSID[fy] = src(acc, f"DTE Energy FY{fy} 10-K", f"history vintage FY{fy}; the 'why' and the reading of every live theme")


def selected(fy):
    """The five-year selected data: revenue, diluted EPS from continuing operations, dividends declared."""
    p = K[fy]
    rev, rrev, kr = row(p, r"Operating Revenues", n=5)
    eps, reps, _ = row(p, r"Income from continuing operations", start=line_at(p, r"^Diluted Earnings Per Common Share$", kr), n=5)
    dv, rdv, _ = row(p, r"Dividends declared per share of common stock", start=kr, n=5)
    return rev, eps, dv, [rrev, reps, rdv]


def statement(fy):
    """The consolidated statement of operations (three years): revenue, operating income, pre-tax income, tax, diluted shares."""
    p = K[fy]
    k8 = line_at(p, r"^Consolidated Statements of Operations$", line_at(p, r"^Item 8\. ?(\||Financial Statements and Supplementary Data)", 100))
    rv, rrv, k = rev_row(p, k8, n=3)
    oi, roi, _ = row(p, r"Operating Income", start=k, n=3)
    pt, rpt, _ = row(p, r"Income Before Income Taxes", start=k, n=3)
    tx, rtx, _ = row(p, r"Income Tax Expense", start=k, n=3)
    sh, rsh, _ = row(p, r"Diluted", start=line_at(p, r"^Weighted Average Common Shares Outstanding$", k), n=3)
    return {"rev": rv, "oi": oi, "pt": pt, "tx": tx, "sh": sh, "rows": [rrv, roi, rpt, rtx, rsh]}


def mdna_electric(fy):
    """The Electric segment's net income and revenue and the electric utility's total sales and deliveries (three years), from the MD&A."""
    p = K[fy]
    gw, rgw, _ = row(p, r"Total (DTE )?Electric Sales and Deliveries", n=3)
    kf = line_at(p, r"^Fuel and (P|p)urchased (P|p)ower( — utility)? \|")
    lines = text(p)[1]
    ke = max(k for k in range(kf) if lines[k].startswith("Operating Revenues"))
    rv, rrv, _ = row(p, r"Operating Revenues( — Utility operations)?", start=ke, n=3)
    ni, rni, _ = row(p, r"(Segment )?Net Income Attributable to DTE Energy Company", start=kf, n=3)
    return {"gwh": gw, "rev": rv, "ni": ni, "rows": [rgw, rrv, rni]}


SEL = {fy: selected(fy) for fy in NEWK}
STM = {fy: statement(fy) for fy in NEWK}
MDA = {fy: mdna_electric(fy) for fy in NEWK}
for fy in range(2014, 2017):                          # each 10-K's two earlier years equal the previous 10-K's (one segment, one definition)
    assert MDA[fy]["ni"][1:] == MDA[fy - 1]["ni"][:2] and MDA[fy]["gwh"][1:] == MDA[fy - 1]["gwh"][:2], (fy, MDA[fy], MDA[fy - 1])
for fy in range(2014, 2017):                          # each 10-K's earlier years' revenue and EPS equal the previous 10-K's (no restatement)
    assert SEL[fy][0][1:] == SEL[fy - 1][0][:4] and SEL[fy][1][1:] == SEL[fy - 1][1][:4], fy
_v12 = old["history_vintages"][-1]                   # the FY2013 10-K's 2009-2012 equal the FY2012 vintage's (no restatement)
assert [round(x / 1000, 3) for x in SEL[2013][0][1:]] == [_v12["revenue_usd_b"][str(y)] for y in (2012, 2011, 2010, 2009)], SEL[2013][0]
assert SEL[2013][1][1:] == [_v12["eps_gaap"][str(y)] for y in (2012, 2011, 2010, 2009)], SEL[2013][1]


def gaap_years(upto):
    """{year: (eps, revenue $M, source, row)} from the FY2013-FY`upto` 10-Ks' five-year data (the latest that reports each)."""
    out = {}
    for fy in range(2013, upto + 1):
        rev, eps, _, rows = SEL[fy]
        for i, y in enumerate(range(fy, fy - 5, -1)):
            out[y] = (eps[i], rev[i], KSID[fy], rows)
    return out


def shares_years(upto, prev):
    """Diluted shares: the earlier vintage's figures, each year replaced by the latest statement of operations that prints it."""
    out = {int(y): (v, prev["shares_sources"][y]) for y, v in prev["diluted_shares_m"].items()}
    for fy in range(2013, upto + 1):
        s = STM[fy]
        for i, y in enumerate(range(fy, fy - 3, -1)):
            out[y] = (s["sh"][i], KSID[fy])
    return out


# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
# (release acc, quarter, fy, q, release label, next print, the Electric segment's reported earnings (cur, prior) $M, typed once and
# asserted in the row; the same-day 10-Q from which the electric sales come once the release stops printing its sales analysis)
REL = [("0000936340-14-000012", "Q4 2013", 2013, 4, "Feb 14", "Q1 print (late April)", (101, 66), None),
       ("0000936340-14-000042", "Q1 2014", 2014, 1, "Apr 25", "Q2 print (late July)", (136, 115), None),
       ("0000936340-14-000080", "Q2 2014", 2014, 2, "Jul 25", "Q3 print (late October)", (129, 89), None),
       ("0000936340-14-000104", "Q3 2014", 2014, 3, "Oct 24", "Q4 print (February)", (135, 179), None),
       ("0000936340-15-000011", "Q4 2014", 2014, 4, "Feb 13", "Q1 print (late April)", (128, 101), None),
       ("0000936340-15-000073", "Q1 2015", 2015, 1, "Apr 24", "Q2 print (late July)", (136, 136), None),
       ("0000936340-15-000120", "Q2 2015", 2015, 2, "Jul 24", "Q3 print (late October)", (99, 129), None),
       ("0000936340-15-000168", "Q3 2015", 2015, 3, "Oct 23", "Q4 print (February)", (214, 135), "0000936340-15-000171"),
       ("0000936340-16-000240", "Q4 2015", 2015, 4, "Feb 10", "Q1 print (late April)", (93, 128), "K"),
       ("0000936340-16-000310", "Q1 2016", 2016, 1, "Apr 26", "Q2 print (late July)", (127, 136), "0000936340-16-000312"),
       ("0000936340-16-000366", "Q2 2016", 2016, 2, "Jul 26", "Q3 print (late October)", (135, 99), "0000936340-16-000370"),
       ("0000936340-16-000414", "Q3 2016", 2016, 3, "Oct 26", "Q4 print (February)", (285, 214), "0000936340-16-000415"),
       ("0000936340-17-000061", "Q4 2016", 2016, 4, "Feb 9", "Q1 print (late April)", (75, 93), "K"),
       ("0000936340-17-000132", "Q1 2017", 2017, 1, "Apr 26", "Q2 print (late July)", (106, 127), "0000936340-17-000134"),
       ("0000936340-17-000197", "Q2 2017", 2017, 2, "Jul 26", "Q3 print (late October)", (138, 135), "0000936340-17-000199"),
       ("0000936340-17-000240", "Q3 2017", 2017, 3, "Oct 25", "Q4 print (February)", (219, 285), "0000936340-17-000242")]
# the Q4 releases' twelve-month Electric segment reported earnings (cur, prior) $M, typed once and asserted in the row
FY_ELEC = {2013: (484, 483), 2014: (528, 484), 2015: (542, 528), 2016: (622, 542)}
# the Q4 releases' full-year operating EPS (display only from 2013: the operating measure also removes the recurring mark-to-market
# adjustments), GAAP EPS and the twelve-month adjustments: the total, the mark-to-market part (recurring) and the one-offs, $M, typed once
# and asserted in the segment net income table (the one-off tests on the rest)
FY_OP = {2013: 4.09, 2014: 4.60, 2015: 4.82, 2016: 5.28}
FY_ADJ = {2013: (59, 55), 2014: (-89, -102), 2015: (136, 47), 2016: (80, 70)}
FY_ONEOFF = {2013: "the $4M asset impairment", 2014: "the New York state tax law change ($8M) and an asset impairment ($5M)",
             2015: ("the 2011/2012 PSCR disallowance ($12M), the tree trimming disallowance ($8M), a contract termination ($10M), the "
                    "Shenango plant closure ($69M) and the natural gas pipeline refund ($(10)M)"),
             2016: "the AGS and SGG transaction-related costs ($8M and $2M)"}
OP_START = {y: f"{y} operating earnings were" for y in FY_OP}
QTDATE = {"K": None}
RSID, QSID = {}, {}
for acc, qtr, fy, qn, rel, nxt, el, tq in REL:
    RSID[qtr] = src(acc, f"DTE Energy {qtr} earnings release (8-K Item 2.02, exhibit 99.1; " +
                    ("the sales analysis, exhibit 99.2)" if tq is None else "the earnings presentation, exhibit 99.2)"),
                    f"the {qtr} print and its operating EPS guidance")
for acc, qtr, fy, qn, rel, nxt, el, tq in REL:
    if tq and tq != "K":
        QSID[qtr] = src(tq, f"DTE Energy {qtr} 10-Q", f"the {qtr} print's electric sales and deliveries (the MD&A's DTE Electric table)")


def tenq_sales(acc, qn):
    """The 10-Q's 'Total DTE Electric Sales and Deliveries' for the quarter and the year-ago quarter, and the nine months (Q3)."""
    p = path(acc, "10-Q__*.rows.txt")
    v, rv, _ = row(p, r"Total DTE Electric Sales and Deliveries")
    assert len(v) == (2 if qn == 1 else 4), (acc, v)
    return v, rv, p


PRINTS, DIV, KEYS, Q3NINE = [], [], {}, {}
for acc, qtr, fy, qn, rel, nxt, el, tq in REL:
    sid = RSID[qtr]
    p = path(acc, "EX-99*1__*.rows.txt")
    kst = line_at(p, r"^Consolidated Statements of Operations")
    rv, rrv, ka = rev_row(p, kst)
    oi, roi, _ = row(p, r"Operating Income( \(Loss\))?", start=ka)
    kd = line_at(p, r"^Diluted Earnings per Common Share$", ka)
    ep, rep, _ = row(p, r"(Income from continuing operations|Net Income Attributable to DTE Energy Company)", start=kd)
    sh, rsh, _ = row(p, r"Diluted", start=kd)
    dv, rdv, _ = row(p, r"Dividends Declared per Common Share", start=kd)
    kseg = line_at(p, r"^Segment Net Income", ka)
    elv, rel_row = typed_row(p, "DTE Electric", kseg, *el)
    kse = line_at(p, r"^Segment Diluted Earnings Per Share", kseg)
    kni = line_at(p, r"^(Income from Continuing Operations|Net Income Attributable to DTE Energy Company) \|", kse)
    ni_line = text(p)[1][kni]
    opn = eps_cells(ni_line)
    assert len(opn) == 6 and (opn[0], opn[3]) == (ep[0], ep[1]), (qtr, opn, ep)
    CHECK.setdefault(p, []).append(ni_line)
    KEYS[qtr] = [k for k in text(p)[1] if re.match(r"^[A-Z]\) ", k)]
    # the recurring mark-to-market adjustment, listed in every release of the range (the operating measure's basis: display only)
    assert any(re.search(r"mark(-| )to(-| )market|marked-to-market", k, re.I) for k in KEYS[qtr]), (qtr, KEYS[qtr])
    rows = {"revenue": rrv, "op_income": roi, "eps": rep, "shares": rsh, "dividend": rdv, "elec": rel_row, "eps_operating": ni_line}
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "elec_m": elv[0], "elec_prior_m": elv[1],
           "eps_gaap": ep[0], "eps_gaap_prior": ep[1], "eps_op": opn[2], "eps_op_prior": opn[5], "dil_sh_m": sh[0]}
    day, when = pub(acc)
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": day, "source": sid, "release": rel, "release_time": when, "raw": raw,
          "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": g1(rv[1], rv[0]), "elec_pct": g1(elv[1], elv[0]),
          "margin": round(oi[0] / rv[0] * 100, 2), "margin_prior": round(oi[1] / rv[1] * 100, 2),
          "margin_bp": round((oi[0] / rv[0] - oi[1] / rv[1]) * 10000, 1),
          "eps_q": ep[0], "eps_q_prior": ep[1], "eps_pct": g1(ep[1], ep[0]), "eps_basis": "as reported",
          "eps_note": (f"diluted EPS {'from continuing operations ' if 'continuing' in rep else ''}{usd(ep[0])} vs {usd(ep[1])} (operating "
                       f"{usd(opn[2])} vs {usd(opn[5])}, which also excludes 'certain mark-to-market adjustments')"),
          "diluted_shares_m": sh[0], "next_print": nxt, "source_title": SOURCES[sid]["title"], "supplement": sid,
          "segment_label": "DTE Electric", "utility_name": "DTE Electric"}
    if tq is None:                                  # the release's sales analysis (exhibit 99.2), as in 2008-2013
        ps = path(acc, "EX-99.2__*.rows.txt")
        kq = line_at(ps, r"^Sales Analysis (—|–|-) (%s|%dQ %d)$" % (qtr, qn, fy))
        (gw0, gw1), rgw = lead_row(ps, r"TOTAL SALES", kq, 2)
        raw.update(gwh=gw0, gwh_prior=gw1)
        rows["gwh"] = rgw
        pr.update(gwh_pct=g1(gw1, gw0), gwh_note="the year-ago total as this release's sales analysis shows it")
    elif tq != "K":                                 # the same-day 10-Q (accepted during the session, after the release before the open)
        v, rv_, pq = tenq_sales(tq, qn)
        qday, qwhen = pub(tq)
        assert qday == day and "during the session" in qwhen, (qtr, qday, qwhen)
        raw.update(gwh=v[0], gwh_prior=v[1])
        rows["gwh"] = rv_
        pr.update(gwh_pct=g1(v[1], v[0]), gwh_source=QSID[qtr],
                  gwh_note=(f"the release prints no sales analysis: the {qtr} 10-Q's 'Total DTE Electric Sales and Deliveries' (accepted "
                            f"the same day, during the session), the line the sales analysis's TOTAL SALES was"))
        if qn == 3:
            Q3NINE[fy] = (v[2], v[3], rv_)
    else:                                           # a Q4: the 10-K's year less the Q3 10-Q's nine months (the 10-K the same day)
        k = MDA[fy]
        n9, n9p, rq3 = Q3NINE[fy]
        g0, gp = k["gwh"][0] - n9, k["gwh"][1] - n9p
        kday, kwhen = pub(NEWK[fy])
        assert kday == day and "during the session" in kwhen, (qtr, kday, kwhen)
        raw.update(gwh=g0, gwh_prior=gp)
        rows["gwh"] = k["rows"][0] + " / " + rq3
        pr.update(gwh_pct=g1(gp, g0), gwh_source=KSID[fy],
                  gwh_note=(f"the release prints no sales analysis: the FY{fy} 10-K's 'Total DTE Electric Sales and Deliveries' "
                            f"({k['gwh'][0]:,.0f} and {k['gwh'][1]:,.0f} GWh; accepted the same day, during the session) less the Q3 {fy} "
                            f"10-Q's nine months ({n9:,.0f} and {n9p:,.0f} GWh)"))
    if qn == 4:
        k12 = line_at(p, r"^(Twelve Months|Year) Ended December 31,?$", kseg)
        ey12, rey12 = typed_row(p, "DTE Electric", k12, *FY_ELEC[fy])
        rows["fy_elec"] = rey12
        knt = line_at(p, r"^Net Income Attributable to DTE Energy Company \|", k12)
        tot = [num(c) for c in [c.strip() for c in text(p)[1][knt].split("|")][1:] if c]
        assert len(tot) == 6 and tot[1] == FY_ADJ[fy][0] and tot[2] == tot[0] + tot[1], (qtr, tot)
        CHECK[p].append(text(p)[1][knt])
        # the mark-to-market part: the Energy Trading row's figure whose letter the twelve-month key gives to the mark-to-market adjustment
        ket = line_at(p, r"^Energy Trading \|", k12)
        kk = line_at(p, r"^Adjustments key$", k12)
        letter = next(re.match(r"^([A-Z])\) ", k).group(1) for k in text(p)[1][kk + 1:kk + 12]
                      if re.match(r"^[A-Z]\) ", k) and re.search(r"mark(-| )to(-| )market|marked-to-market", k, re.I))
        mt = FY_ADJ[fy][1]
        mtxt = f"({-mt})" if mt < 0 else f"{mt}"
        assert re.search(r"\| %s \| %s \|" % (re.escape(mtxt), letter), text(p)[1][ket] + " |"), (qtr, text(p)[1][ket], mtxt, letter)
        CHECK[p].append(text(p)[1][ket])
        k12e = line_at(p, r"^Segment Diluted Earnings Per Share", k12)
        l12 = text(p)[1][line_at(p, r"^(Income from Continuing Operations|Net Income Attributable to DTE Energy Company) \|", k12e)]
        op12 = eps_cells(l12)
        assert len(op12) == 6 and op12[2] == FY_OP[fy] and op12[0] == ep[2], (qtr, l12)
        CHECK[p].append(l12)
        rows["fy_eps_operating"] = l12
        opq = sent(p, OP_START[fy])
        assert f"{FY_OP[fy]:.2f} per diluted share" in opq, (fy, opq)
        income, adj_tot, mtm = tot[0], FY_ADJ[fy][0], FY_ADJ[fy][1]
        oneoff = adj_tot - mtm                      # the non-mark items' net effect (a charge if positive), $M after tax
        test = (f"FY{fy % 100:02d} GAAP; its listed one-off items ({FY_ONEOFF[fy]}: ${oneoff:,.0f}M net after tax) are under half of the "
                f"year's ${income + oneoff:,.0f}M without them and its listed benefits under its income (the AAPL FY2002 test and its mirror "
                f"not met); the release's operating figure ${FY_OP[fy]:.2f} also removes ${mtm:,.0f}M of 'certain mark-to-market "
                "adjustments', a recurring mark, so it is unused")
        assert abs(oneoff) < (income + oneoff) / 2, (fy, oneoff, income)
        pr["fy_test"] = test
        pr["_prior"] = (ep[3], rv[3], fy - 1)
    PRINTS.append(pr)
    DIV.append({"published": day, "quarterly": dv[0], "source": sid,
                "note": f"${dv[0]:.3f} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's dividends declared per common share"
                .replace("0 a quarter", " a quarter")})

# ── history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
BUSINESS = ("the holding company of DTE Electric (an electric utility in southeastern Michigan) and DTE Gas (a gas utility in Michigan) "
            "with non-utility businesses: gas storage and pipelines, power and industrial projects, energy trading")
BUS16 = BUSINESS.replace("gas storage and pipelines", "gas storage and pipelines (with the Appalachia gathering assets acquired in October 2016)")
V = f["history_vintages"]
THEME_WORDS = {"CLOUD": "cloud", "ECOMMERCE": "e-commerce", "STREAMING": "streaming"}


def theme_reads(fy, p):
    """The vintage's reading of every theme live in the range, on its 10-K's own words (the D and ETR 2014-2017 encoding)."""
    low = text(p)[0].lower()
    for w in ("cloud", "e-commerce", "ecommerce", "online retail", "streaming", "cord-cutting"):
        assert w not in low, (fy, w)
    for w in ("proved reserves", "coal reserves", "oil reserves", "coal mine", "lignite", "refiner"):
        assert w not in low, (fy, w)
    ghg = sent(p, "If increased regulation" if fy <= 2014 else "If increased regulations of GHG emissions are implemented")
    r = {"CLOUD": f"no DTE Energy 10-K of FY{fy} contains the word 'cloud' (the 10-K's own reading: no cloud product or exposure is named)",
         "ECOMMERCE": f"no DTE Energy 10-K of FY{fy} contains 'e-commerce' or online retail (an electric and gas utility, no retail goods)",
         "STREAMING": f"no DTE Energy 10-K of FY{fy} contains 'streaming' or cord-cutting (no television or media business)"}
    et = (f"DTE Energy holds no oil, gas or coal reserves of its own and no refinery (its unconventional gas production business was sold in "
          f"2012; no FY{fy} 10-K names proved reserves, coal reserves or a mine of its own), so decarbonisation strands no reserve of the "
          f"company's: out of scope (the ETR, EIX and TRGP reading); the 10-K's greenhouse gas words, on its fossil-fuelled generation, are "
          f"quoted here: '{ghg}'")
    if fy >= 2015:                                  # the pipeline's shippers' reserves, not the company's own (the KMI, OKE and TRGP reading)
        m = re.search(r"[^.]*natural gas reserves[^.]*\.", text(p)[0])
        if m:
            et += f"; the reserves the 10-K names are its shippers': '{quote(p, m.group(0).strip())}'"
    r["ENERGY_TRANSITION"] = et
    return r


def vintage(fy):
    p = K[fy]
    sid = KSID[fy]
    prev = V[-1]
    gy = gaap_years(fy)
    sy = shares_years(fy, prev)
    years = list(range(fy - 9, fy + 1))
    eps, esrc, gaap, rev, rsrc = {}, {}, {}, {}, {}
    for y in years:
        k = str(y)
        if y >= 2013:                               # GAAP: the operating measure removes the recurring mark-to-market adjustments
            eps[k], esrc[k] = gy[y][0], gy[y][2]
        else:                                       # as the earlier vintage holds it (the company's operating EPS 2006-2012)
            eps[k], esrc[k] = prev["eps_normalized"][k], prev["eps_sources"][k]
        if y in gy:
            gaap[k], rev[k], rsrc[k] = gy[y][0], round(gy[y][1] / 1000, 3), gy[y][2]
        else:
            gaap[k], rev[k], rsrc[k] = prev["eps_gaap"][k], prev["revenue_usd_b"][k], prev["revenue_sources"][k]
    shs = {str(y): sy[y][0] for y in years}
    ssrc = {str(y): sy[y][1] for y in years}
    s = STM[fy]
    k0 = line_at(p, r"Consolidated Statements of Cash Flows$", line_at(p, r"^Consolidated Statements of Operations$", 900))
    ocf, rocf, _ = row(p, r"Net cash from operating activities", start=k0, n=3)
    cu, rcu, _ = row(p, r"Plant and equipment expenditures (–|—) utility", start=k0, n=3)
    cn, rcn, _ = row(p, r"Plant and equipment expenditures (–|—) non-utility", start=k0, n=3)
    rp, rrp, _ = row(p, r"Repurchase of common stock", start=k0, n=3)
    dvp, rdvp, _ = row(p, r"Dividends on common stock( and other)?", start=k0, n=3)
    cash, rcash, _ = row(p, r"Cash and Cash Equivalents at End of (the )?(Period|Year)", start=k0, n=3)
    m = MDA[fy]
    dv = SEL[fy][2]
    why_div = sent(p, "DTE Energy is a diversified energy company with")
    why_wx = sent(p, "Given the seasonal nature of")
    assert "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    other_now, other_prev = s["rev"][0] - m["rev"][0], s["rev"][1] - m["rev"][1]
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({x for x in list(esrc.values()) + list(rsrc.values()) + list(ssrc.values()) if x != sid},
                                   key=lambda x: (x[:2], int(re.sub(r"\D", "", x)))),
         "company": "DTE Energy Company", "exchange": "NYSE", "symbol": "DTE", "business_line": BUS16 if fy >= 2016 else BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years},
         "eps_normalized": eps, "eps_gaap": gaap, "eps_sources": esrc,
         "revenue_usd_b": rev, "revenue_sources": rsrc, "diluted_shares_m": shs, "shares_sources": ssrc,
         "shares_note": "weighted average diluted shares, millions, from each 10-K's consolidated statement of operations",
         "prev_fy_margin": mg(s["oi"][0], s["rev"][0]),
         "prev_fy_margin_note": f"FY{fy % 100:02d} operating income ${s['oi'][0]:,.0f}M / operating revenues ${s['rev'][0]:,.0f}M",
         "check_pretax_margin": mg(s["pt"][0], s["rev"][0]),
         "check_pretax_note": f"FY{fy % 100:02d} income before income taxes ${s['pt'][0]:,.0f}M / operating revenues ${s['rev'][0]:,.0f}M",
         "tax_rate": round(s["tx"][0] / s["pt"][0], 4),
         "tax_note": f"FY{fy % 100:02d} income tax ${s['tx'][0]:,.0f}M / pre-tax income ${s['pt'][0]:,.0f}M",
         "prev_fy_sales_growth": round((s["rev"][0] / s["rev"][1] - 1) * 100, 1),
         "prev_fy_elec_pct": g1(m["ni"][1], m["ni"][0]), "prev_fy_elec_m": m["ni"][0],
         "prev_fy_gwh_pct": g1(m["gwh"][1], m["gwh"][0]), "prev_fy_gwh": m["gwh"][0],
         "cash_b": round(cash[0] / 1000, 3),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + cu[0] + cn[0]) / 1000, 2),
         "fcf_note": (f"net cash from operating activities ${ocf[0]:,.0f}M less plant and equipment expenditures ${-cu[0]:,.0f}M utility "
                      f"and ${-cn[0]:,.0f}M non-utility"),
         "cash_return_text": (f"dividends on common stock ${-dvp[0]:,.0f}M and repurchases of common stock ${-rp[0]:,.0f}M in {fy} "
                              "(the statement of cash flows)"),
         "dividend_annual": dv[0],
         "dividend_note": f"${dv[0]:.3f} a share declared in {fy} (the FY{fy % 100:02d} 10-K's selected data)".replace("0 a share", " a share"),
         "groups": [["Electric Utility (DTE Electric)", round(m["rev"][0] / 1000, 3), round((m["rev"][0] / m["rev"][1] - 1) * 100, 1)],
                    ["Gas Utility, non-utility and other (the rest of the total)", round(other_now / 1000, 3),
                     round((other_now / other_prev - 1) * 100, 1)]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues: the Electric segment (MD&A) and the rest of the consolidated total",
         "margin_signal_name": "Operating margin change",
         "why": (f"'{why_div}' '{why_wx}' (the FY{fy} 10-K's own words; no DTE 10-K of FY2006-FY{fy} uses the word cyclical, so "
                 "DURABLE, the MU rule)"),
         "rows": [rocf, rcu, rcn, rrp, rdvp, rcash] + s["rows"] + m["rows"] + SEL[fy][3],
         "utility_name": "DTE Electric",
         "theme_note": f"no DTE Energy 10-K of FY{fy} contains the word 'cloud' (the 10-K's own reading: no cloud product or exposure is named)",
         "theme_reads": theme_reads(fy, p)}
    ops = ", ".join(f"{y} ${eps[str(y)]:.2f}" for y in years if 2006 <= y <= 2012)
    gps = ", ".join(f"{y} ${eps[str(y)]:.2f}" for y in years if y >= 2013)
    span = f"{years[0]}-2005" if years[0] < 2005 else "2005"
    early = (f"{span} without synthetic fuel, as the FY2007 and later 10-Ks restate it; and " if years[0] <= 2005 else "")
    v["normalization"] = (
        f"GAAP diluted EPS from continuing operations, each year from the latest 10-K that reports it ({early}2013 on: {gps}), except "
        f"2006-2012 at the company's operating EPS as the earlier "
        f"vintages hold them ({ops}; every item excluded a one-off); from 2013 the company's operating earnings also exclude 'certain "
        "mark-to-market adjustments' (the Energy Trading accounting timing of mark to market, a recurring mark: the D, AEP and PEG reading), "
        "so 2013 on are GAAP, a seam with 2012's operating figure, as published")
    return v


q4p = [p for p in PRINTS if p["q"] == 4]
for p in q4p:                                       # the Q4 releases' prior-year figures equal the history in force (asserted)
    eprior, rev_prior, y = p.pop("_prior")
    hist = max((v for v in V if v["published"] <= p["published"]), key=lambda v: v["published"])
    assert hist["eps_normalized"][str(y)] == eprior or y == 2012, (p["quarter"], eprior, hist["eps_normalized"][str(y)])
    assert round(rev_prior / 1000, 3) == hist["revenue_usd_b"][str(y)], (p["quarter"], rev_prior)
    V.append(vintage(p["fy"])) if p["fy"] in NEWK else None
assert [v["fy_label"] for v in V[-4:]] == ["FY13", "FY14", "FY15", "FY16"]
for v in V[-4:]:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"])
# no Q4 print carries its year: each 10-K was accepted during the session of its Q4 release's day (the builder asserts the vintage)
for p in q4p:
    kday, kwhen = pub(NEWK[p["fy"]])
    assert kday == p["published"] and "during the session" in kwhen, (p["quarter"], kday, kwhen)
    p["fy_note"] = (f"no full year in the print: the FY{p['fy']} 10-K was {kwhen} (the release's own day), so the vintage holds the year "
                    "on every weekly date")

# ── EPS guides: every operating EPS range of the releases, and the 8-Ks that change one ─────────────────────────────────────────────
GUIDE_REL = {"Q4 2013": (2014, [4.20, 4.40], "DTE Energy increased its previously communicated 2014 operating earnings guidance of $4.15 - $4.39 "
                                            "per diluted share to $4.20 to $4.40 per diluted share."),
             "Q1 2014": (2014, [4.20, 4.40], "DTE Energy reiterated its 2014 operating earnings guidance of $4.20 to $4.40 per diluted share."),
             "Q2 2014": (2014, [4.20, 4.40], "DTE Energy reiterated its 2014 operating earnings guidance of $4.20 to $4.40 per diluted share."),
             "Q3 2014": (2014, [4.28, 4.42], "DTE Energy narrowed and increased its 2014 operating earnings guidance to $4.28 to $4.42 from "
                                            "$4.20 to $4.40 per diluted share."),
             "Q4 2014": (2015, [4.48, 4.72], "DTE Energy increased 2015 operating EPS guidance to $4.48 to $4.72 from the $4.43 to $4.67 early "
                                            "outlook provided in November."),
             "Q1 2015": (2015, [4.48, 4.72], "DTE Energy reiterated its 2015 operating earnings per share guidance of $4.48 to $4.72."),
             "Q2 2015": (2015, [4.54, 4.90], "DTE Energy raised its 2015 operating earnings per share guidance to $4.54 to $4.90 from $4.48 to "
                                            "$4.72."),
             "Q3 2015": (2015, [4.65, 4.91], "DTE Energy recently raised its 2015 operating earnings per share guidance range to $4.65 to "
                                            "$4.91 from $4.48 to $4.72."),
             "Q4 2015": (2016, [4.80, 5.05], "DTE Energy reaffirmed 2016 operating EPS guidance of $4.80 to $5.05, which was provided in the "
                                            "September early outlook."),
             "Q1 2016": (2016, [4.80, 5.05], "DTE reiterated its 2016 operating earnings per share guidance of $4.80 to $5.05."),
             "Q2 2016": (2016, [4.91, 5.19], "DTE Energy raised its 2016 operating earnings per share guidance to $4.91 to $5.19 from $4.80 to "
                                            "$5.05."),
             "Q3 2016": (2016, [5.09, 5.35], "DTE Energy recently raised its 2016 operating earnings per share guidance to $5.09 to $5.35 from "
                                            "$4.91 to $5.19."),
             "Q4 2016": (2017, [5.15, 5.46], "DTE Energy reaffirmed 2017 operating EPS guidance of $5.15 to $5.46, which was provided last "
                                            "November."),
             "Q1 2017": (2017, [5.15, 5.46], "DTE reiterated its 2017 operating earnings per share guidance of $5.15 - $5.46."),
             "Q2 2017": (2017, [5.26, 5.57], "DTE Energy increased its 2017 operating earnings per share guidance to $5.26 - $5.57 from $5.15 - "
                                            "$5.46."),
             "Q3 2017": (2017, [5.38, 5.69], "DTE Energy increased its 2017 operating earnings per share guidance to $5.38 - $5.69 from $5.26 - "
                                            "$5.57.")}
G = f["guides"]
for acc, qtr, *_ in REL:
    gfy, rng, q_ = GUIDE_REL[qtr]
    G.append({"fy": gfy, "published": SOURCES[RSID[qtr]]["published"], "source": RSID[qtr], "doc": f"{qtr} release", "eps_lo": rng[0],
              "eps_hi": rng[1], "display": quote(path(acc, "EX-99*1__*.rows.txt"), q_), "basis": "operating EPS"})
    assert f"{rng[0]:.2f}" in q_ and f"{rng[1]:.2f}" in q_, (qtr, q_)
# the 8-Ks between releases that change the current year's range (Item 7.01, the investor-meeting 8-Ks; every other one reaffirms the
# range in force or gives the next year's early outlook: read, not encoded)
GUIDE_8K = [("0000936340-14-000124", "8-K of 2014-12-09 (Item 7.01)", 2014, [4.42, 4.62],
             "In the meetings and the presentation, DTE Energy increased its 2014 operating earnings guidance range from $4.28-$4.42 to "
             "$4.42-$4.62 per share and provides an early outlook for its 2015 operating earnings per share guidance of $4.43-$4.67 per share."),
            ("0000936340-15-000156", "8-K of 2015-09-28 (Item 7.01)", 2015, [4.65, 4.91],
             "In the meetings and the presentation, DTE Energy increased its 2015 operating earnings per share guidance to $4.65-$4.91 per share "
             "from $4.54-$4.90 per share."),
            ("0000936340-16-000397", "8-K of 2016-09-26 (Items 7.01, 8.01)", 2016, [5.09, 5.35],
             "In the slide presentation, DTE Energy increased its 2016 operating earnings guidance range from $4.91 - $5.19 to $5.09 - $5.35 "
             "per share.")]
for gacc, doc, gfy, rng, q_ in GUIDE_8K:
    gsid = src(gacc, f"DTE Energy {doc}", f"FY{gfy} operating EPS guidance ${rng[0]:.2f}-{rng[1]:.2f}")
    G.append({"fy": gfy, "published": SOURCES[gsid]["published"], "source": gsid, "doc": doc, "eps_lo": rng[0], "eps_hi": rng[1],
              "display": quote(path(gacc, "8-K__*.rows.txt"), q_), "basis": "operating EPS"})
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
# the early outlooks for the following year (the November and September investor 8-Ks) are never the current year before that year's
# Q4 release (or a later 8-K) gives its own range: read, quoted here, not encoded
EARLY = [("0000936340-13-000154", "its 2014 early outlook operating earnings guidance range of $4.15-$4.39 per share"),
         ("0000936340-14-000116", "provides an early outlook for its 2015 operating earnings per share guidance of $4.43-$4.67 per share"),
         ("0000936340-15-000156", "DTE Energy also announced its early outlook for 2016 operating earnings per share guidance of $4.80-$5.05 per share."),
         ("0000936340-16-000421", "DTE Energy also announced its early outlook for 2017 operating earnings guidance range of $5.15-$5.46 per share."),
         ("0000936340-17-000251", "DTE Energy also announced its early outlook for 2018 operating earnings guidance range of $5.48- $5.88 per share.")]
for eacc, q_ in EARLY:
    quote(path(eacc, "8-K__*.rows.txt"), q_)

# ── basis statements: each year's operating range is usable until the year's first reconciliation lists the recurring mark-to-market
# adjustment (its Q1 release; the D 2014-2017 computed rule), then display only and the last full year's EPS stands ────────────────────
BS = f["basis_statements"]
for acc, qtr, fy, qn, *_ in REL:
    if qn != 1:
        continue
    mk = next(k for k in KEYS[qtr] if re.search(r"mark(-| )to(-| )market|marked-to-market", k, re.I))
    BS.append({"fy": fy, "published": SOURCES[RSID[qtr]]["published"], "source": RSID[qtr], "what": "a recurring mark-to-market adjustment",
               "note": (f"the {qtr} release, the first to reconcile {fy}'s results, lists '{mk.split(' — ')[0][3:].strip()}' among the items "
                        f"its operating earnings exclude (a recurring mark: the Energy Trading accounting timing of mark to market, listed in "
                        f"every release since the Q4 2013 one), so the {fy} operating range leaves a recurring item out and is not the "
                        "company's figure excluding only one-offs (the D, AEP and PEG reading); no reported (GAAP) range is published "
                        "('Reconciliations to the comparable reported earnings guidance are not provided')")})
NOGAAP = quote(path(REL[0][0], "EX-99.1__*.rows.txt"),
               "Reconciliations to the comparable 2013 reported earnings guidance are not provided because it is not possible to provide a "
               "reliable forecast of specific line items.")
OPDEF = quote(path(REL[0][0], "EX-99.1__*.rows.txt"),
              "Operating earnings for 2013 and 2012 exclude non-recurring items, certain mark-to-market adjustments and discontinued operations.")
for qtr, ks in KEYS.items():                             # every adjustment the releases list (the README lists them)
    for k in ks:
        CHECK.setdefault(path(next(r[0] for r in REL if r[1] == qtr), "EX-99*1__*.rows.txt"), []).append(k)

f["prints"] += PRINTS
f["dividends"] += DIV
assert max(_dates(f)) <= CUT
# every earlier fact unchanged (the earlier lists are prefixes of the new ones)
for k in ("prints", "dividends", "history_vintages", "basis_statements"):
    assert f[k][:len(old[k])] == old[k], k
assert [g for g in f["guides"] if g["published"] < START] == old["guides"]
for k in old:
    if k not in ("prints", "guides", "dividends", "history_vintages", "basis_statements", "sources", "_doc"):
        assert f[k] == old[k], k
assert all(SOURCES[k] == old["sources"][k] for k in old["sources"])
f["_doc"] = old["_doc"].replace("and gen_dte_1013.py (2010-2013)", "gen_dte_1013.py (2010-2013) and gen_dte_1417.py (2014-2017)")
assert "gen_dte_1417.py" in f["_doc"]
out = A.out or os.path.join(REPO, "retro", "facts", "DTE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_dte_1417.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides, "
      f"{len(f['dividends'])} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
