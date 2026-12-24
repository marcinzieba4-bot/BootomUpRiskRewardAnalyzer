#!/usr/bin/env python3
"""Extend retro/facts/DTE.json with 2018-2021 (filings accepted 2018-01-01 to 2021-12-31), asserting that every earlier fact is unchanged.

The discipline of the 2008-2017 sheet (gen_dte.py, gen_dte_1013.py, gen_dte_1417.py; retro/README.md, "DTE" to "DTE 2018-2021"): every raw
figure from its own row by label (or, where a segment row carries adjustment letters, typed once and asserted present in its row in order),
every growth rate, margin and margin change computed, every quoted sentence asserted present in its own filing, and a verbatim checklist
written. The downloads (CIK 936340; only the 2017-2021 filings: each vintage's years before its own five-year data are carried from the
latest earlier vintage of the input sheet):

    python3 retro/tools/edgar.py index 936340 <dir>
    python3 retro/tools/edgar.py fetch 936340 <dir> --from 2017-12-01 --to 2022-01-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/dte/gen_dte_1821.py --filings <dir> [--facts-in <2008-2017 sheet>] [--out retro/facts/DTE.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_dte_1821.json

--facts-in is the 2008-2017 sheet (default retro/facts/DTE.json, which must then hold no fact published in 2018 or later). What it
appends (sources DT81 on): four history vintages (the FY2017-FY2020 10-Ks, each the ten fiscal years to the latest one); the sixteen
earnings releases of Q4 2017 to Q3 2021 (each a print: from the Q4 2017 release the releases print no consolidated statements, so a
print's reported EPS and Electric segment earnings come from the release and its revenue, operating income and diluted shares from the
10-Q accepted the same day during the session, a Q4 from the 10-K accepted the same day, its year less the Q3 10-Q's nine months); every
operating EPS range of the releases (no 8-K of the range changes one); a basis statement for each of 2018-2021 (the year's first
reconciliation, its Q1 release, lists the recurring mark-to-market adjustment); the dividend rates each filing first states; the DT
Midstream spin-off as a 'distributions' record (one DT Midstream share for every two DTE shares, effective 2021-07-01, Yahoo's 1175:1000
factor); and each vintage's reading of every live theme on the 10-K's own words (EV and CRYPTO added). Extending it (2022 on): a
gen_dte_2226.py that reads this sheet, asserts every fact to 2021 unchanged and appends.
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
START, CUT = "2018-01-01", "2021-12-31"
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


assert max(_dates(old)) < START, "the input sheet already holds a fact published in 2018 or later"
f = copy.deepcopy(old)
SOURCES = f["sources"]
NEXT = [max(int(k[2:]) for k in SOURCES) + 1]          # DT81 on
assert NEXT[0] == 81, NEXT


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
usd_m = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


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




# ── the 10-Ks of FY2017-FY2020 ─────────────────────────────────────────────────────────────────────────────────────────────────────
NEWK = {2017: "0000936340-18-000082", 2018: "0000936340-19-000086", 2019: "0000936340-20-000127", 2020: "0000936340-21-000112"}
K, KSID = {}, {}
for fy, acc in NEWK.items():
    K[fy] = path(acc, "10-K__*.rows.txt")
    KSID[fy] = src(acc, f"DTE Energy FY{fy} 10-K", f"history vintage FY{fy}; the 'why' and the reading of every live theme")


def selected(fy):
    """The five-year selected data (Item 6): revenue, diluted EPS (one row from the FY2017 10-K: no discontinued operation), dividends."""
    p = K[fy]
    k6 = line_at(p, r"^Item 6\. Selected Financial Data$")
    rev, rrev, kr = row(p, r"Operating Revenues", start=k6, n=5)
    eps, reps, _ = row(p, r"Diluted Earnings Per Common Share", start=kr, n=5)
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
for fy in range(2018, 2021):                          # each 10-K's two earlier years equal the previous 10-K's (one segment, one definition)
    assert MDA[fy]["ni"][1:] == MDA[fy - 1]["ni"][:2] and MDA[fy]["gwh"][1:] == MDA[fy - 1]["gwh"][:2], (fy, MDA[fy], MDA[fy - 1])
for fy in range(2018, 2021):                          # each 10-K's earlier years' revenue and EPS equal the previous 10-K's (no restatement)
    assert SEL[fy][0][1:] == SEL[fy - 1][0][:4] and SEL[fy][1][1:] == SEL[fy - 1][1][:4], fy
_v16 = old["history_vintages"][-1]                   # the FY2017 10-K's 2013-2016 equal the FY2016 vintage's (no restatement)
assert _v16["fy_label"] == "FY16"
assert [round(x / 1000, 3) for x in SEL[2017][0][1:]] == [_v16["revenue_usd_b"][str(y)] for y in (2016, 2015, 2014, 2013)], SEL[2017][0]
assert SEL[2017][1][1:] == [_v16["eps_gaap"][str(y)] for y in (2016, 2015, 2014, 2013)], SEL[2017][1]


def gaap_years(upto):
    """{year: (eps, revenue $M, source, row)} from the FY2017-FY`upto` 10-Ks' five-year data (the latest that reports each)."""
    out = {}
    for fy in range(2017, upto + 1):
        rev, eps, _, rows = SEL[fy]
        for i, y in enumerate(range(fy, fy - 5, -1)):
            out[y] = (eps[i], rev[i], KSID[fy], rows)
    return out


def shares_years(upto, prev):
    """Diluted shares: the earlier vintage's figures, each year replaced by the latest statement of operations that prints it."""
    out = {int(y): (v, prev["shares_sources"][y]) for y, v in prev["diluted_shares_m"].items()}
    for fy in range(2017, upto + 1):
        s = STM[fy]
        for i, y in enumerate(range(fy, fy - 3, -1)):
            out[y] = (s["sh"][i], KSID[fy])
    return out


# ── the earnings releases (the prints) ─────────────────────────────────────────────────────────────────────────────────────────────
# (release acc, quarter, fy, q, release label, next print, the Electric segment's reported earnings (cur, prior) $M, typed once and
# asserted in the row; the 10-Q accepted the same day ("K": a Q4, the 10-K accepted the same day), from which the statement figures and
# the electric sales come: from the Q4 2017 release the releases print no consolidated statements)
REL = [("0000936340-18-000080", "Q4 2017", 2017, 4, "Feb 16", "Q1 print (late April)", (143, 75), "K"),
       ("0000936340-18-000124", "Q1 2018", 2018, 1, "Apr 25", "Q2 print (late July)", (140, 106), "0000936340-18-000127"),
       ("0000936340-18-000184", "Q2 2018", 2018, 2, "Jul 25", "Q3 print (late October)", (163, 138), "0000936340-18-000187"),
       ("0000936340-18-000231", "Q3 2018", 2018, 3, "Oct 24", "Q4 print (February)", (305, 219), "0000936340-18-000233"),
       ("0000936340-19-000084", "Q4 2018", 2018, 4, "Feb 7", "Q1 print (late April)", (56, 143), "K"),
       ("0000936340-19-000132", "Q1 2019", 2019, 1, "Apr 24", "Q2 print (late July)", (147, 140), "0000936340-19-000134"),
       ("0000936340-19-000212", "Q2 2019", 2019, 2, "Jul 24", "Q3 print (late October)", (133, 163), "0000936340-19-000214"),
       ("0000936340-19-000254", "Q3 2019", 2019, 3, "Oct 28", "Q4 print (February)", (307, 305), "0000936340-19-000256"),
       ("0000936340-20-000122", "Q4 2019", 2019, 4, "Feb 5", "Q1 print (late April)", (127, 56), "K"),
       ("0000936340-20-000169", "Q1 2020", 2020, 1, "Apr 28", "Q2 print (late July)", (94, 147), "0000936340-20-000171"),
       ("0000936340-20-000217", "Q2 2020", 2020, 2, "Jul 28", "Q3 print (late October)", (183, 133), "0000936340-20-000219"),
       ("0000936340-20-000252", "Q3 2020", 2020, 3, "Oct 27", "Q4 print (February)", (398, 307), "0000936340-20-000256"),
       ("0000936340-21-000109", "Q4 2020", 2020, 4, "Feb 19", "Q1 print (late April)", (102, 127), "K"),
       ("0000936340-21-000151", "Q1 2021", 2021, 1, "Apr 27", "Q2 print (late July)", (208, 94), "0000936340-21-000154"),
       ("0000936340-21-000208", "Q2 2021", 2021, 2, "Jul 27", "Q3 print (late October)", (238, 183), "0000936340-21-000211"),
       ("0000936340-21-000233", "Q3 2021", 2021, 3, "Oct 27", "Q4 print (February)", (342, 398), "0000936340-21-000235")]
# the Q4 releases' twelve-month Electric segment reported earnings (cur, prior) $M, typed once and asserted in the row
FY_ELEC = {2017: (606, 622), 2018: (664, 606), 2019: (714, 664), 2020: (777, 714)}
# the Q4 releases' full-year operating EPS (display only: the operating measure also removes the recurring mark-to-market adjustments),
# and the twelve-month adjustments after tax: the total and the mark-to-market part (recurring), $M, with the Energy Trading row's
# mark-to-market cells as each release prints them (pre-tax and income taxes from 2018); the one-off tests on the rest
FY_OP = {2017: 5.59, 2018: 6.30, 2019: 6.30, 2020: 7.19}
FY_ADJ = {2017: (-133, -54), 2018: (22, 1), 2019: (-3, -19), 2020: (22, 3)}
FY_MTM_CELLS = {2017: r" \(54\) \| E$", 2018: r"\| 1 \| E \| — \|", 2019: r"\| \(25\) \| D \| 6 \|", 2020: r"\| 4 \| F \| \(1\) \|"}
FY_ONEOFF = {2017: ("the remeasurement of deferred taxes on the enactment of the Tax Cuts and Jobs Act, the MPSC power supply recovery "
                    "disallowance, the customer billing system implementation costs and the reduced emission fuel facility impairment"),
             2018: ("the TCJA deferred tax remeasurement true-up, the customer billing system implementation costs, the one-time benefits "
                    "expense reimbursement and a renewable power generating facility impairment"),
             2019: ("the MPSC deferral of the billing system post-implementation expenses, the power plant capital disallowance, the Blue "
                    "Union and LEAP transaction costs, and an equity method investment impairment"),
             2020: ("the MPSC incentive compensation capital disallowance, the COVID-19 sequestration costs, a post-acquisition settlement, "
                    "the DT Midstream spin-off transaction costs, a pension settlement charge and the CARES Act loss carryback")}
OP_START = {2017: "2017 operating earnings were", 2018: "2018 operating earnings were", 2019: "2019 operating earnings were",
            2020: "2020 operating earnings were"}
RSID, QSID = {}, {}
for acc, qtr, fy, qn, rel, nxt, el, tq in REL:
    RSID[qtr] = src(acc, f"DTE Energy {qtr} earnings release (8-K Item 2.02, exhibit 99.1; the earnings presentation, exhibit 99.2)",
                    f"the {qtr} print's reported EPS, Electric segment earnings and operating EPS guidance")
for acc, qtr, fy, qn, rel, nxt, el, tq in REL:
    if tq != "K":
        QSID[qtr] = src(tq, f"DTE Energy {qtr} 10-Q", f"the {qtr} print's operating revenues, operating income, diluted shares and electric "
                                                    "sales and deliveries (the consolidated statement of operations; the MD&A's DTE Electric table)")
FLAT = {"Q3 2020"}                                   # the release whose tables the HTML converter writes on one line each


def rel_eps(p, qtr):
    """The three-month segment diluted EPS table's total row: reported, operating and the year-ago pair (6 cells to Q2 2018, 8 from Q3
    2018 with pre-tax adjustments and income taxes; 'Continuing Operations' in the Q3 2021 release, after the DT Midstream spin-off)."""
    if qtr in FLAT:
        t = text(p)[0]
        m = re.search(r"Segment Diluted Earnings Per Share .*?Net Income Attributable to DTE Energy Company \$ ([\d.]+) \$ ([\d.()—]+) \$ "
                      r"([\d.()—]+) \$ ([\d.]+) \$ ([\d.]+) \$ ([\d.()—]+) \$ ([\d.()—]+) \$ ([\d.]+)", t)
        assert m, qtr
        line = quote(p, m.group(0)[m.group(0).index("Net Income Attributable"):])
        v = [0.0 if x == "—" else num(x) for x in m.groups()]
        return v[0], v[3], v[4], v[7], line
    kse = line_at(p, r"^Segment Diluted Earnings Per Share")
    lab = r"^Continuing Operations \|" if qtr == "Q3 2021" else r"^Net Income Attributable to DTE Energy Company \|"
    line = text(p)[1][line_at(p, lab, kse)]
    v = eps_cells(line)
    assert len(v) in (6, 8), (qtr, line)
    h = len(v) // 2
    assert abs(sum(v[:h - 1]) - v[h - 1]) < 0.015 and abs(sum(v[h:-1]) - v[-1]) < 0.015, (qtr, line)
    CHECK.setdefault(p, []).append(line)
    return v[0], v[h - 1], v[h], v[-1], line


def rel_elec(p, qtr, el):
    if qtr in FLAT:
        s = f"DTE Electric $ {el[0]} $ — $ — $ {el[0]} $ {el[1]} $ — $ — $ {el[1]}"
        quote(p, s)
        return list(el), s
    return typed_row(p, "DTE Electric", line_at(p, r"^Segment Net Income"), *el)


def tenq(acc, qtr, qn):
    """The 10-Q's consolidated statement of operations (the quarter and the year-ago quarter; Q2 and Q3 also year to date) and the MD&A's
    'Total DTE Electric Sales and Deliveries'."""
    p = path(acc, "10-Q__*.rows.txt")
    kst = line_at(p, r"^Consolidated Statements of Operations( \(Unaudited\))?$")
    rv, rrv, k = rev_row(p, kst)
    oi, roi, _ = row(p, r"Operating Income", start=k)
    kd = line_at(p, r"^Diluted Earnings per Common Share$", k)
    ep, rep, _ = row(p, r"(Net Income Attributable to DTE Energy Company|Continuing operations)", start=kd)
    sh, rsh, _ = row(p, r"Diluted", start=line_at(p, r"^Weighted Average Common Shares Outstanding$", kd))
    gw, rgw, _ = row(p, r"Total DTE Electric Sales and Deliveries")
    n = 2 if qn == 1 else 4
    assert len(rv) == len(oi) == len(ep) == len(sh) == len(gw) == n, (qtr, rv, oi, ep, sh, gw)
    return {"rev": rv, "oi": oi, "eps": ep, "sh": sh, "gwh": gw, "rows": {"revenue": rrv, "op_income": roi, "eps_10q": rep,
                                                                              "shares": rsh, "gwh": rgw}, "p": p}


PRINTS, KEYS, Q3 = [], {}, {}
for acc, qtr, fy, qn, rel, nxt, el, tq in REL:
    sid = RSID[qtr]
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    assert "before the open" in when, (qtr, when)
    elv, rel_row = rel_elec(p, qtr, el)
    ep0, op0, ep1, op1, eline = rel_eps(p, qtr)
    if qtr in FLAT:
        KEYS[qtr] = re.findall(r"[A-Z]\) [^)]*?(?= [A-Z]\) |$)", text(p)[0].split("Adjustments key", 1)[1].split("DTE Energy Company", 1)[0])
    else:
        KEYS[qtr] = [k for k in text(p)[1] if re.match(r"^[A-Z]\) ", k)]
    # the recurring mark-to-market adjustment, listed in every release of the range (the operating measure's basis: display only)
    assert any(re.search(r"mark(-| )to(-| )market|marked-to-market", k, re.I) for k in KEYS[qtr]), (qtr, KEYS[qtr])
    rows = {"elec": rel_row, "eps": eline}
    if tq != "K":                                   # the 10-Q accepted the same day, during the session (after the release before the open)
        q = tenq(tq, qtr, qn)
        qday, qwhen = pub(tq)
        assert qday == day and "during the session" in qwhen, (qtr, qday, qwhen)
        assert q["eps"][0] == ep0 and q["eps"][1] == ep1, (qtr, "the release's reported EPS equals the 10-Q's", q["eps"], ep0, ep1)
        rv, oi, gw, shq = q["rev"][:2], q["oi"][:2], q["gwh"][:2], q["sh"][0]
        rows.update(q["rows"])
        fsrc = QSID[qtr]
        fnote = (f"operating revenues, operating income and diluted shares from the {qtr} 10-Q (accepted the same day, during the session; "
                 "the release prints no consolidated statements)")
        gnote = (f"the {qtr} 10-Q's 'Total DTE Electric Sales and Deliveries' (accepted the same day, during the session), the line the "
                 "releases' sales analysis's TOTAL SALES was")
        if qn == 3:
            Q3[fy] = q
    else:                                           # a Q4: the 10-K's year less the Q3 10-Q's nine months (the 10-K the same day)
        kday, kwhen = pub(NEWK[fy])
        assert kday == day and "during the session" in kwhen, (qtr, kday, kwhen)
        s, m, q3 = STM[fy], MDA[fy], Q3.get(fy)
        if q3 is None:                              # Q4 2017: the Q3 2017 10-Q (DT77 of the 2014-2017 batch), downloaded with this batch
            q3 = tenq("0000936340-17-000242", "Q3 2017", 3)
        rv = [s["rev"][0] - q3["rev"][2], s["rev"][1] - q3["rev"][3]]
        oi = [s["oi"][0] - q3["oi"][2], s["oi"][1] - q3["oi"][3]]
        gw = [m["gwh"][0] - q3["gwh"][2], m["gwh"][1] - q3["gwh"][3]]
        shq = s["sh"][0]
        rows.update(revenue=s["rows"][0] + " / " + q3["rows"]["revenue"], op_income=s["rows"][1] + " / " + q3["rows"]["op_income"],
                    shares=s["rows"][4], gwh=m["rows"][0] + " / " + q3["rows"]["gwh"])
        fsrc = KSID[fy]
        fnote = (f"operating revenues and operating income from the FY{fy} 10-K (accepted the same day, during the session; the release "
                 f"prints no consolidated statements) less the Q3 {fy} 10-Q's nine months (${s['rev'][0]:,.0f}M less ${q3['rev'][2]:,.0f}M, "
                 f"${s['oi'][0]:,.0f}M less ${q3['oi'][2]:,.0f}M); diluted shares the year's (the statement prints no quarter; display only)")
        gnote = (f"the FY{fy} 10-K's 'Total DTE Electric Sales and Deliveries' ({m['gwh'][0]:,.0f} and {m['gwh'][1]:,.0f} GWh; accepted the "
                 f"same day, during the session) less the Q3 {fy} 10-Q's nine months ({q3['gwh'][2]:,.0f} and {q3['gwh'][3]:,.0f} GWh)")
    cont = qtr == "Q3 2021"
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "elec_m": elv[0], "elec_prior_m": elv[1],
           "eps_gaap": ep0, "eps_gaap_prior": ep1, "eps_op": op0, "eps_op_prior": op1, "dil_sh_m": shq, "gwh": gw[0], "gwh_prior": gw[1]}
    pr = {"quarter": qtr, "fy": fy, "q": qn, "published": day, "source": sid, "release": rel, "release_time": when, "raw": raw,
          "rows": rows, "sales_b": round(rv[0] / 1000, 3), "sales_pct": g1(rv[1], rv[0]), "elec_pct": g1(elv[1], elv[0]),
          "margin": round(oi[0] / rv[0] * 100, 2), "margin_prior": round(oi[1] / rv[1] * 100, 2),
          "margin_bp": round((oi[0] / rv[0] - oi[1] / rv[1]) * 10000, 1),
          "eps_q": ep0, "eps_q_prior": ep1, "eps_pct": g1(ep1, ep0), "eps_basis": "as reported",
          "eps_note": (f"diluted EPS {'from continuing operations ' if cont else ''}{usd(ep0)} vs {usd(ep1)} (operating {usd(op0)} vs "
                       f"{usd(op1)}, which also excludes 'certain mark-to-market adjustments')"
                       + ("; the year-ago quarter as this release restates it without DT Midstream, discontinued from the 2021-07-01 spin-off"
                          if cont else "")
                       + ("; DT Midstream still in continuing operations (the spin-off of 2021-07-01 follows the quarter)" if qtr == "Q2 2021" else "")),
          "diluted_shares_m": shq, "next_print": nxt, "source_title": SOURCES[sid]["title"], "supplement": sid,
          "segment_label": "DTE Electric", "utility_name": "DTE Electric",
          "gwh_pct": g1(gw[1], gw[0]), "gwh_source": fsrc, "gwh_note": "the release prints no sales analysis: " + gnote,
          "figures_source": fsrc, "figures_note": fnote}
    if qn == 4:
        k12 = line_at(p, r"^(Twelve Months|Year) Ended December 31,?$", line_at(p, r"^Segment Net Income"))
        ey12, rey12 = typed_row(p, "DTE Electric", k12, *FY_ELEC[fy])
        assert list(MDA[fy]["ni"][:2]) == list(FY_ELEC[fy]), (qtr, MDA[fy]["ni"], FY_ELEC[fy])
        rows["fy_elec"] = rey12
        knt = line_at(p, r"^Net Income Attributable to DTE Energy Company \|", k12)
        tot = [num(c) for c in [c.strip() for c in text(p)[1][knt].split("|")][1:] if c]
        assert len(tot) in (6, 8), (qtr, tot)
        h = len(tot) // 2
        adj = sum(tot[1:h - 1])
        assert adj == FY_ADJ[fy][0] and tot[h - 1] == tot[0] + adj, (qtr, tot)
        CHECK[p].append(text(p)[1][knt])
        # the mark-to-market part: the Energy Trading row's cells (with its continuation lines) under the letter the twelve-month key
        # gives to the mark-to-market adjustment
        ket = line_at(p, r"^Energy Trading \|", k12)
        kk = line_at(p, r"^Adjustments key$", k12)
        letter = next(re.match(r"^([A-Z])\) ", k).group(1) for k in text(p)[1][kk + 1:kk + 14]
                      if re.match(r"^[A-Z]\) ", k) and re.search(r"mark(-| )to(-| )market|marked-to-market", k, re.I))
        etl = " ".join(text(p)[1][ket:ket + 2])
        assert re.search(FY_MTM_CELLS[fy], etl) and f"| {letter}" in re.search(FY_MTM_CELLS[fy], etl).group(0) + " ", (qtr, etl, letter)
        CHECK[p] += text(p)[1][ket:ket + 2]
        k12e = line_at(p, r"^Segment Diluted Earnings Per Share", k12)
        l12 = text(p)[1][line_at(p, r"^Net Income Attributable to DTE Energy Company \|", k12e)]
        op12 = eps_cells(l12)
        h12 = len(op12) // 2
        assert len(op12) in (6, 8) and op12[h12 - 1] == FY_OP[fy] and op12[0] == SEL[fy][1][0] and op12[h12] == SEL[fy][1][1], (qtr, l12)
        CHECK[p].append(l12)
        rows["fy_eps_operating"] = l12
        opq = sent(p, OP_START[fy])
        assert f"{FY_OP[fy]:.2f} per diluted share" in opq, (fy, opq)
        income, mtm = tot[0], FY_ADJ[fy][1]
        oneoff = adj - mtm                          # the non-mark items' net effect (a charge if positive), $M after tax
        sign = "net charges" if oneoff >= 0 else "net benefits"
        test = (f"FY{fy % 100:02d} GAAP; its listed one-off items ({FY_ONEOFF[fy]}: ${abs(oneoff):,.0f}M of {sign} after tax) are under half "
                f"of the year's ${income + oneoff:,.0f}M without them (the AAPL FY2002 test and its mirror not met); the release's operating "
                f"figure ${FY_OP[fy]:.2f} also removes {usd_m(mtm)} of 'certain mark-to-market adjustments', a recurring mark, so it is unused")
        assert abs(oneoff) < (income + oneoff) / 2, (fy, oneoff, income)
        pr["fy_test"] = test
        pr["_prior"] = (op12[h12], STM[fy]["rev"][1], fy - 1)
    PRINTS.append(pr)

# ── dividends: the regular quarterly rate each filing first states (the releases print none from the Q4 2017 one) ─────────────────────
# the Q1 10-Qs' quarter (one declaration a quarter; the Q1 2018 statement's row, the 2019-2021 statements of changes in equity), and the
# Q3 releases' stated new rates; the vintage's annual figure on each 10-K's day (the builder's rule)
DIV = []
Q1DIV = {"Q1 2018": (r"Dividends Declared per Common Share", 0.88), "Q1 2019": (None, 0.945), "Q1 2020": (None, 1.01), "Q1 2021": (None, 1.09)}
for acc, qtr, fy, qn, rel, nxt, el, tq in REL:
    if qtr in Q1DIV:
        pq = path(tq, "10-Q__*.rows.txt")
        lab, rate = Q1DIV[qtr]
        if lab:
            v, rr, _ = row(pq, lab, n=2)
            assert v[0] == rate, (qtr, v)
            what = f"the {qtr} 10-Q's dividends declared per common share for the quarter ('{rr}')"
        else:
            s = quote(pq, f"Dividends declared on common stock (${rate:g} per Common Share)")
            what = f"the {qtr} 10-Q's statement of changes in equity for the quarter ('{s}'; one declaration in the quarter)"
        DIV.append({"published": SOURCES[QSID[qtr]]["published"], "quarterly": rate, "source": QSID[qtr],
                    "note": f"${rate:g} a quarter, ${rate * 4:.2f} a year: {what}"})
    if qn == 3 and fy >= 2019:
        p = path(acc, "EX-99.1__*.rows.txt")
        m = re.search(r"This is a (seven percent|7%) increase from the previous quarterly dividend of \$([\d.]+) per share\.", text(p)[0])
        assert m, qtr
        s1 = quote(p, m.group(0))
        m2 = re.search(r"declared a quarterly dividend of \$([\d.]+) per share|\$([\d.]+) per share dividend on its common stock", text(p)[0])
        assert m2, qtr
        rate = float(m2.group(1) or m2.group(2))
        s2 = sent(p, "The new annualized dividend per share is")
        assert f"{rate * 4:.2f}" in s2, (qtr, rate, s2)
        DIV.append({"published": SOURCES[RSID[qtr]]["published"], "quarterly": rate, "source": RSID[qtr],
                    "note": f"${rate:g} a quarter, ${rate * 4:.2f} a year: the {qtr} release ('{s1}' '{s2}')"})

# ── history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
BUS16 = _v16["business_line"]
BUS19 = BUS16.replace("(with the Appalachia gathering assets acquired in October 2016)",
                      "(with the Appalachia gathering assets acquired in October 2016 and the gathering assets in the Haynesville of "
                      "Blue Union and LEAP, acquired in December 2019)")
assert BUS19 != BUS16
V = f["history_vintages"]


def theme_reads(fy, p):
    """The vintage's reading of every theme live in the range, on its 10-K's own words (the D and ETR 2014-2017 encoding; EV and CRYPTO
    from their 2020 live dates, read on every vintage)."""
    low = text(p)[0].lower()
    for w in ("e-commerce", "ecommerce", "online retail", "streaming", "cord-cutting", "electric vehicle", "crypto", "bitcoin",
              "blockchain", "digital currenc"):
        assert w not in low, (fy, w)
    for w in ("proved reserves", "coal reserves", "oil reserves", "coal mine", "lignite", "refiner"):
        assert w not in low, (fy, w)
    ghg = sent(p, "If increased regulations of GHG emissions are implemented")
    clouds = re.findall(r"[^.]*cloud[^.]*", text(p)[0], re.I)
    if clouds:                                      # the FY2018-FY2020 10-Ks: the title of an accounting standard
        assert len(clouds) == 1 and "Cloud Computing Arrangement" in clouds[0] and "ASU No. 2018-15, Intangibles" in text(p)[0], (fy, clouds)
        cq = quote(p, re.search(r"Customer's Accounting for Implementation Costs Incurred in a Cloud Computing Arrangement That (is|Is) a "
                                r"Service Contract", text(p)[0]).group(0))
        cloud = (f"the FY{fy} 10-K's one 'cloud' is the title of an accounting standard (ASU No. 2018-15, '{cq}'): no cloud product or "
                 "exposure is named")
    else:
        cloud = f"no DTE Energy 10-K of FY{fy} contains the word 'cloud' (the 10-K's own reading: no cloud product or exposure is named)"
    r = {"CLOUD": cloud,
         "ECOMMERCE": f"no DTE Energy 10-K of FY{fy} contains 'e-commerce' or online retail (an electric and gas utility, no retail goods)",
         "STREAMING": f"no DTE Energy 10-K of FY{fy} contains 'streaming' or cord-cutting (no television or media business)",
         "EV": (f"no DTE Energy 10-K of FY{fy} contains 'electric vehicle' (an electric utility, which would serve battery-electric vehicles "
                "as load; no ICE powertrain, auto parts or fuel retail business of its own): out of scope (the AEP, D and EIX reading)"),
         "CRYPTO": (f"no DTE Energy 10-K of FY{fy} contains 'crypto', 'bitcoin' or 'blockchain' (no payments network, bank, exchange or "
                    "remittance business): out of scope")}
    et = (f"DTE Energy holds no oil, gas or coal reserves of its own and no refinery (its unconventional gas production business was sold in "
          f"2012; no FY{fy} 10-K names proved reserves, coal reserves or a mine of its own), so decarbonisation strands no reserve of the "
          f"company's: out of scope (the ETR, EIX and TRGP reading); the 10-K's greenhouse gas words, on its fossil-fuelled generation, are "
          f"quoted here: '{ghg}'")
    m = re.search(r"[^.]*natural gas reserves[^.]*\.", text(p)[0])
    assert m, fy
    et += f"; the reserves the 10-K names are its gathering systems' producers': '{quote(p, m.group(0).strip())}'"
    r["ENERGY_TRANSITION"] = et
    return r


def cash_row(p, pat, k0):
    """A cash-flow row, or 0 where the statement prints none (no repurchases in 2020)."""
    try:
        return row(p, pat, start=k0, n=3)
    except AssertionError:
        return [0.0, 0.0, 0.0], f"(no '{pat}' row)", None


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
        if y >= 2013 and y in gy:                   # GAAP: the operating measure removes the recurring mark-to-market adjustments
            eps[k], esrc[k] = gy[y][0], gy[y][2]
        else:                                       # as the earlier vintage holds it (2008-2012 the company's operating EPS; 2013 GAAP)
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
    try:
        cu, rcu, _ = row(p, r"Plant and equipment expenditures (–|—) utility", start=k0, n=3)
        cn, rcn, _ = row(p, r"Plant and equipment expenditures (–|—) non-utility", start=k0, n=3)
    except AssertionError:                          # FY2020: one row
        cu, rcu, _ = row(p, r"Plant and equipment expenditures", start=k0, n=3)
        cn, rcn = [0.0, 0.0, 0.0], "(one plant and equipment row)"
    rp, rrp, _ = cash_row(p, r"Repurchase of common stock", k0)
    dvp, rdvp, _ = row(p, r"Dividends (paid )?on common stock( and other)?", start=k0, n=3)
    cash, rcash, _ = row(p, r"Cash and Cash Equivalents at End of (the )?(Period|Year)", start=k0, n=3)
    m = MDA[fy]
    dv = SEL[fy][2]
    why_div = sent(p, "DTE Energy is a diversified energy company with")
    why_wx = sent(p, "Given the seasonal nature of")
    assert "cyclical" not in text(p)[0].lower(), (fy, "a 10-K that says cyclical")
    other_now, other_prev = s["rev"][0] - m["rev"][0], s["rev"][1] - m["rev"][1]
    capex = (f"plant and equipment expenditures ${-cu[0]:,.0f}M utility and ${-cn[0]:,.0f}M non-utility" if cn[0] else
             f"plant and equipment expenditures ${-cu[0]:,.0f}M")
    v = {"published": SOURCES[sid]["published"],
         "sources": [sid] + sorted({x for x in list(esrc.values()) + list(rsrc.values()) + list(ssrc.values()) if x != sid},
                                   key=lambda x: (x[:2], int(re.sub(r"\D", "", x)))),
         "company": "DTE Energy Company", "exchange": "NYSE", "symbol": "DTE", "business_line": BUS19 if fy >= 2019 else BUS16,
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
         "fcf_note": f"net cash from operating activities ${ocf[0]:,.0f}M less {capex}",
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
         "theme_reads": theme_reads(fy, p)}
    v["theme_note"] = v["theme_reads"]["CLOUD"]
    ops = ", ".join(f"{y} ${eps[str(y)]:.2f}" for y in years if 2006 <= y <= 2012)
    gps = ", ".join(f"{y} ${eps[str(y)]:.2f}" for y in years if y >= 2013)
    v["normalization"] = (
        f"GAAP diluted EPS, each year from the latest 10-K that reports it (2013 on: {gps}), except "
        f"{years[0]}-2012 at the company's operating EPS as the earlier vintages hold them ({ops}; every item excluded a one-off); from 2013 "
        "the company's operating earnings also exclude 'certain mark-to-market adjustments' (the Energy Trading accounting timing of mark to "
        "market, a recurring mark: the D, AEP and PEG reading), so 2013 on are GAAP, a seam with 2012's operating figure, as published")
    return v


q4p = [p for p in PRINTS if p["q"] == 4]
for p in q4p:                                       # the Q4 releases' prior-year figures equal the history in force (asserted)
    eprior, rev_prior, y = p.pop("_prior")
    hist = max((v for v in V if v["published"] <= p["published"]), key=lambda v: v["published"])
    assert hist["eps_normalized"][str(y)] == eprior, (p["quarter"], eprior, hist["eps_normalized"][str(y)])
    assert round(rev_prior / 1000, 3) == hist["revenue_usd_b"][str(y)], (p["quarter"], rev_prior)
    V.append(vintage(p["fy"]))
assert [v["fy_label"] for v in V[-4:]] == ["FY17", "FY18", "FY19", "FY20"]
for v in V[-4:]:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"])
# no Q4 print carries its year: each 10-K was accepted during the session of its Q4 release's day (the builder asserts the vintage)
for p in q4p:
    kday, kwhen = pub(NEWK[p["fy"]])
    assert kday == p["published"] and "during the session" in kwhen, (p["quarter"], kday, kwhen)
    p["fy_note"] = (f"no full year in the print: the FY{p['fy']} 10-K was {kwhen} (the release's own day), so the vintage holds the year "
                    "on every weekly date")

# ── EPS guides: every operating EPS range of the releases (no 8-K of the range changes one) ────────────────────────────────────────────
GUIDE_REL = {"Q4 2017": (2018, [5.57, 5.99], "DTE Energy raises 2018 operating EPS guidance from $5.48 - $5.88 to $5.57 - $5.99 as a result "
                                            "of the impacts of the passage of the Federal Tax Cuts and Jobs Act."),
             "Q1 2018": (2018, [5.57, 5.99], "DTE Energy reaffirms 2018 operating EPS guidance of $5.57 - $5.99."),
             "Q2 2018": (2018, [5.94, 6.32], "DTE Energy increases 2018 operating EPS guidance from $5.57 - $5.99 to $5.94 - $6.32."),
             "Q3 2018": (2018, [6.12, 6.48], "DTE Energy increased 2018 operating EPS guidance from $5.94 - $6.32 to $6.12 - $6.48."),
             "Q4 2018": (2019, [5.97, 6.33], "DTE reaffirms 2019 operating EPS guidance of $5.97 - $6.33."),
             "Q1 2019": (2019, [5.97, 6.33], "DTE Energy reaffirms 2019 operating EPS guidance of $5.97 - $6.33."),
             "Q2 2019": (2019, [6.02, 6.38], "DTE Energy increases 2019 operating EPS guidance from $5.97 - $6.33 to $6.02 - $6.38."),
             "Q3 2019": (2019, [6.06, 6.40], "DTE Energy increased its 2019 operating EPS guidance range from $6.02 - $6.38 to $6.06 - $6.40."),
             "Q4 2019": (2020, [6.47, 6.75], "DTE reaffirms 2020 operating EPS guidance of $6.47 - $6.75."),
             "Q1 2020": (2020, [6.47, 6.75], "DTE Energy reaffirms 2020 operating EPS guidance of $6.47 - $6.75."),
             "Q3 2020": (2020, [6.90, 7.10], "DTE Energy increased its 2020 operating EPS guidance range from $6.47 - $6.75 to $6.90 - $7.10."),
             "Q4 2020": (2021, [6.88, 7.26], "DTE reaffirms 2021 operating EPS guidance of $6.88 - $7.26."),
             "Q1 2021": (2021, [6.88, 7.26], "DTE Energy reaffirms 2021 operating EPS guidance of $6.88 - $7.26."),
             "Q2 2021": (2021, [5.62, 5.92], "DTE Energy increases 2021 EPS guidance from $5.36 - $5.66 to $5.62 - $5.92."),
             "Q3 2021": (2021, [5.70, 5.98], "DTE revised its 2021 operating EPS guidance range from $5.62 - $5.92 to $5.70 - $5.98, "
                                            "increasing the guidance midpoint from $5.77 per share to $5.84 per share.")}
# the Q2 2020 release restates the range in words only ('confidence in achieving our 2020 earnings guidance'): the last numeric range stands
Q220_WORDS = sent(path(REL[10][0], "EX-99.1__*.rows.txt"), "“The solid financial results achieved during the first half of the year give us")
G = f["guides"]
for acc, qtr, *_ in REL:
    if qtr not in GUIDE_REL:
        continue
    gfy, rng, q_ = GUIDE_REL[qtr]
    g = {"fy": gfy, "published": SOURCES[RSID[qtr]]["published"], "source": RSID[qtr], "doc": f"{qtr} release", "eps_lo": rng[0],
         "eps_hi": rng[1], "display": quote(path(acc, "EX-99.1__*.rows.txt"), q_), "basis": "operating EPS"}
    if qtr in ("Q2 2021", "Q3 2021"):
        g["words"] = ("a range for DTE Energy without DT Midstream, spun off on 2021-07-01 (the 8-K of 2021-06-08's slides first give the "
                      "$5.36 - $5.66 it raises)")
    G.append(g)
    assert f"{rng[0]:.2f}" in q_ and f"{rng[1]:.2f}" in q_, (qtr, q_)
G.sort(key=lambda g: (g["published"], int(g["source"][2:])))
# every Item 7.01 8-K of the range reaffirms the range in force (read by its guidance sentence; the 2021 ones state it only in their slides);
# the early outlooks for the following year (the Q3 releases, the November investor 8-Ks) are never the current year before that year's Q4
# release gives its own range: read, quoted here, not encoded; so are the 8-K of 2020-03-24's reaffirmation and the 8-K of 2021-01-14's,
# which states the 2021 range before the 2020 year is in any vintage
EARLY = [(REL[3][0], "DTE Energy also provided 2019 operating EPS early outlook guidance range of $5.97 - $6.33.", "EX-99.1"),
         (REL[7][0], "DTE Energy also provided 2020 operating EPS early outlook guidance range of $6.47 - $6.75.", "EX-99.1"),
         (REL[11][0], "DTE Energy also provided a 2021 operating EPS early outlook guidance range of $6.88 - $7.26 which is 7% higher than "
                      "2020 original operating EPS guidance.", "EX-99.1"),
         (REL[15][0], "DTE Energy also provided a 2022 operating EPS early outlook guidance range of $5.70 - $5.97 which is 6% higher than "
                      "2021 original operating EPS guidance.", "EX-99.1"),
         ("0000936340-20-000148", "In connection with today’s announcement, DTE also reaffirmed its 2020 operating EPS guidance of $6.47 - "
                                  "$6.75.", "EX-99.1"),
         ("0000936340-21-000037", "In the meetings, DTE Energy reaffirms its 2021 operating earnings guidance range of $6.88-$7.26 per share.",
          "8-K")]
for eacc, q_, doc in EARLY:
    quote(path(eacc, f"{doc}__*.rows.txt"), q_)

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
               "Reconciliations to the comparable 2018 reported earnings guidance are not provided because it is not possible to provide a "
               "reliable forecast of specific line items (i.e. future non-recurring items, certain mark-to-market adjustments and "
               "discontinued operations).")
for qtr, ks in KEYS.items():                         # every adjustment the releases list (the README lists them)
    pp = path(next(r[0] for r in REL if r[1] == qtr), "EX-99.1__*.rows.txt")
    for k in ks:
        quote(pp, k) if qtr in FLAT else CHECK.setdefault(pp, []).append(k)

# ── the DT Midstream spin-off: a distribution, not a split (the SO, OKE, HON, WMB and IBM 'distributions' rule) ─────────────────────────
DACC, CACC = "0001193125-21-182676", "0001193125-21-205726"
dsid = src(DACC, "DTE Energy 8-K of 2021-06-04 (Items 7.01, 8.01; the DT Midstream information statement, exhibit 99.1)",
           "the DT Midstream distribution's terms: one DT Midstream share for every two DTE shares, record date 2021-06-18, distribution "
           "date 2021-07-01")
csid = src(CACC, "DTE Energy 8-K of 2021-07-01 (Items 1.01, 2.01, 7.01: the spin-off completed)", "the DT Midstream distribution completed")
d1 = quote(path(DACC, "8-K__*.rows.txt"), "On the Distribution Date, each DTE Energy shareholder of record as of the Record Date will receive "
                                          "a distribution of one share of DT Midstream Common Stock for every two shares of common stock, "
                                          "without par value, of DTE Energy, that it holds on the Record Date.")
d0 = quote(path(DACC, "8-K__*.rows.txt"), "The DTE Energy board of directors has declared a pro rata dividend of DT Midstream Common Stock to "
                                          "be made effective at 12:01 a.m., Eastern Time, on July 1, 2021 (the “Distribution Date”), to DTE "
                                          "Energy’s shareholders of record as of 5:00 p.m., Eastern Time, on June 18, 2021 (the “Record Date”).")
d2 = quote(path(CACC, "8-K__*.rows.txt"), "The distribution was made in the amount of one share of DT Midstream’s common stock for every two "
                                          "shares of the Company’s common stock (the “Distribution”) owned by the Company’s shareholders as of "
                                          "5:00 p.m. Eastern Time on June 18, 2021, the record date of the Distribution.")
yahoo = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
         for v in chart.get("events", {}).get("splits", {}).values()}
assert {d: round(x, 4) for d, x in yahoo.items()} == {"2021-07-01": 1.175}, yahoo
f["distributions"].append({
    "effective": "2021-07-01", "yahoo_factor": 1.175, "source": dsid, "kind": "spin-off", "completed_source": csid,
    "note": (f"the spin-off of DT Midstream, Inc.: '{d0}' '{d1}' (8-K accepted {SOURCES[dsid]['filed'][9:]}, {dsid}); Yahoo books it as a 1175:1000 split on its distribution date, the first day DTE "
             "trades without DT Midstream; it is not a split, so from that date its factor is undone for the days before it and prices stay "
             "as traded (the window's days before it with DT Midstream, the SO Mirant, OKE ONE Gas, HON, WMB and IBM reading); per-share "
             "facts are not restated, and the history keeps DT Midstream until a filing restates it"),
    "completed_note": f"completed: '{d2}' (8-K of 2021-07-01, {csid})"})
assert SOURCES[dsid]["published"] <= "2021-07-01"

f["prints"] += PRINTS
f["dividends"] += DIV
assert max(_dates(f)) <= CUT
# every earlier fact unchanged (the earlier lists are prefixes of the new ones)
for k in ("prints", "dividends", "history_vintages", "basis_statements", "distributions"):
    assert f[k][:len(old[k])] == old[k], k
assert [g for g in f["guides"] if g["published"] < START] == old["guides"]
for k in old:
    if k not in ("prints", "guides", "dividends", "history_vintages", "basis_statements", "distributions", "sources", "_doc"):
        assert f[k] == old[k], k
assert all(SOURCES[k] == old["sources"][k] for k in old["sources"])
f["_doc"] = old["_doc"].replace("gen_dte_1013.py (2010-2013) and gen_dte_1417.py (2014-2017)",
                                "gen_dte_1013.py (2010-2013), gen_dte_1417.py (2014-2017) and gen_dte_1821.py (2018-2021)")
assert "gen_dte_1821.py" in f["_doc"]
out = A.out or os.path.join(REPO, "retro", "facts", "DTE.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(f, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_dte_1821.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(f['history_vintages'])} vintages, {len(f['prints'])} prints, {len(f['guides'])} guides, "
      f"{len(f['dividends'])} dividends; checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
