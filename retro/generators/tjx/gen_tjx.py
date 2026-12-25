#!/usr/bin/env python3
"""Generate retro/facts/TJX.json (2008-2009) from The TJX Companies' own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual reports and releases: from the printed row, dot
leaders, rules and '$' flattened); every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted
present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings public by 2009-12-31
are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 109198 <dir>
    python3 retro/tools/edgar.py fetch 109198 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 109198 <dir> --from 2006-06-01 --to 2009-12-31 --forms 10-Q 8-K

    python3 -I retro/generators/tjx/gen_tjx.py --filings <dir> [--out retro/facts/TJX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tjx.json

The company labels a fiscal year by the calendar year it ends in: fiscal 2008 ended 2008-01-26. Later ranges append in their own generator,
which loads the sheet this one writes.
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "TJX.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 109198
NAME = "The TJX Companies, Inc."
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("TJX")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, lo) for t, h, lo in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
CHECK, TEXT, SOURCES = {}, {}, {}


# ── reading: a filing's lines, a labelled row's figures, a quotation ─────────────────────────────────────────────────────────
def path(acc, *pats):
    """the one document of a filing that matches the first pattern with a match (converted rows first, else the plain text)"""
    for pat in pats:
        hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if pat.endswith("rows.txt") or not h.endswith(".rows.txt")]
        if hits:
            assert len(hits) == 1, (acc, pat, hits)
            return hits[0]
    raise AssertionError((acc, pats))


def text(p):
    """(whitespace collapsed, raw lines); a plain-text document's own rows are what the verbatim check reads too"""
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def note(p, s):
    s = re.sub(r"\s+", " ", s).strip()
    assert s in text(p)[0], (os.path.basename(p), s[:140])
    if s not in CHECK.setdefault(p, []):
        CHECK[p].append(s)
    return s


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    note(p, s)
    return s


NUM = re.compile(r"\(?\d[\d,]*\.?\d*\)?|\(?\.\d+\)?|--|[-—–]")


def num(t):
    t = t.replace(",", "")
    if re.fullmatch(r"--|[-—–]", t):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


def cells(rest):
    """the figures of a row after its label: '$', '|' and footnote marks such as (1) out; a dash is zero"""
    rest = re.sub(r"\((\d)\)(?=\s|$|\|)", " ", rest.replace("$", " ").replace("|", " "))
    toks = rest.split()
    return [num(t) for t in toks if NUM.fullmatch(t)] if all(NUM.fullmatch(t) for t in toks) else None


LAST = []


def row(p, label, n, after=None, nth=0, join=False):
    """The n figures of the nth row whose label is `label` (a regular expression), after the line matching `after`. With join=True the label
    may run over two or three lines of a plain-text table (the figures stand on the last one)."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    k = 0
    for i in range(i0, len(lines)):
        for span in ((1, 2, 3) if join else (1,)):
            x = re.sub(r"\s+", " ", " ".join(lines[i:i + span])).strip()
            m = re.match(rf"(?:{label})(?=[\s|$(]|$)", x)
            v = cells(x[m.end():]) if m else None
            if v is not None and len(v) == n:
                if k == nth:
                    note(p, x)
                    LAST.append(x)
                    return v
                k += 1
                break
    raise AssertionError((os.path.basename(p), label, n, after))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT, acc
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
r2 = lambda x: round(x + 1e-12, 2) + 0.0
usdm = lambda k: f"${k / 1000:,.1f}M" if k >= 0 else f"-${-k / 1000:,.1f}M"          # from thousands

# ── the annual reports: fiscal 1998 (filed 1998) to fiscal 2009 ──────────────────────────────────────────────────────────────
ACC = {1999: "0000950135-99-002215", 2000: "0000950135-00-002394", 2001: "0000950135-01-500764", 2002: "0000950135-02-002121", 2003: "0000950135-03-002594", 2004: "0000950135-04-001661",
       2005: "0000950135-05-001752", 2006: "0000950135-06-001903", 2007: "0000950135-07-001906", 2008: "0000950135-08-001961", 2009: "0000950135-09-002399"}
SUP = {1999: "rule T: fiscal 1998 against 1997 (sales on 52 weeks); year-end 1998 and 1999 inventories",
       2000: "rule T: 1999 against 1998 (sales on 52 weeks)", 2001: "rule T: 2000 against 1999", 2002: "fiscal 1998 net sales, diluted EPS and shares; rule T: 2001 against 2000",
       2003: "fiscal 1999 net sales, diluted EPS and shares; the two-for-one split of May 2002; rule T: 2002 against 2001", 2004: "fiscal 2000 net sales, diluted EPS and shares; rule T: 2003 against 2002",
       2005: "fiscal 2001 net sales, diluted EPS and shares; rule T: 2004 against 2003; the sales of fiscal 2004's 53rd week",
       2006: "fiscal 2002 net sales, diluted EPS and shares; rule T: 2005 against 2004",
       2007: "history vintage fiscal 2007 (2003-2007); diluted EPS as adjusted, 2005 and 2006; rule T: 2006 and 2007; the 'why'; the dividend",
       2008: "history vintage fiscal 2008 (2004-2008); the 'why'; the dividend", 2009: "history vintage fiscal 2009 (2005-2009, without Bob's Stores); the 'why'; the dividend"}
K, P = {}, {}
for j, (y, acc) in enumerate(ACC.items()):
    K[y] = src(f"TJX{j + 1}", acc, f"{NAME} FY{y} 10-K" + (", Exhibit 13 (annual report)" if y <= 2003 else ""), SUP[y])
    P[y] = path(acc, "EX-13__*.txt", "EX-13__*") if y <= 2003 else path(acc, "10-K__*.rows.txt")
YEARS = lambda last, n: [str(last - k) for k in range(n)]

# the statements of income and the balance sheets, in thousands of dollars
ST, INV = {}, {}


def near(p, i0, label, join=False):
    """the first three-figure row with this label in the statement that starts on line i0"""
    lines = text(p)[1]
    for i in range(i0, i0 + 32):
        for span in ((1, 2, 3, 4, 5) if join else (1,)):
            x = re.sub(r"\s+", " ", " ".join(lines[i:i + span])).strip()
            m = re.match(rf"(?:{label})(?=[\s|$(]|$)", x)
            v = cells(x[m.end():]) if m else None
            if v is not None and len(v) == 3:
                note(p, x)
                return v
    raise AssertionError((os.path.basename(p), label))


for y, p in P.items():
    # the statement of income: the first "Net sales" row with three figures in thousands
    a0 = next(i for i, x in enumerate(text(p)[1]) if (c := re.match(r"\s*Net sales[\s|]", x)) and (v := cells(x[c.end():])) and len(v) == 3 and min(v) > 1e6)
    q = {"rev": near(p, a0, "Net sales"), "cogs": near(p, a0, "Cost of sales, including buying and occupancy costs"), "sga": near(p, a0, "Selling, general and administrative expenses"),
         "int": near(p, a0, r"Interest (\(income\) )?expense, net"), "prov": near(p, a0, r"Provision (\(credit\) )?for Computer Intrusion related costs") if y >= 2008 else [0.0] * 3,
         "ebt": near(p, a0, r"Income (from continuing operations )?before (provision for income taxes|income taxes( and extraordinary item|, extraordinary item and cumulative effect of accounting change"
                            r"| and cumulative effect of accounting change))", True), "tax": near(p, a0, "Provision for income taxes")}
    for k in range(3):                            # the statement adds up
        assert abs(q["rev"][k] - q["cogs"][k] - q["sga"][k] - q["int"][k] - q["prov"][k] - q["ebt"][k]) < 1.5, (y, k)
    ST[y] = {k: dict(zip(YEARS(y, 3), v)) for k, v in q.items()}
    INV[y] = dict(zip(YEARS(y, 2), row(p, "Merchandise inventories", 2)))

# the five-year selected data: net sales, diluted EPS and diluted shares, in thousands
SEL = {}
EPSL = (r"Diluted earnings per share from continuing operations( before extraordinary item and cumulative effect of accounting change| before cumulative effect of accounting change)?(\(1\)| \(1\))?")
SHL = r"Weighted average common shares for diluted earnings per share calculation(\(1\)| \(1\))?"
for y in range(2002, 2010):
    p = P[y]
    j = y <= 2003
    sh = row(p, SHL, 5, join=True) if not j else None
    if j:                                         # the label runs over four lines and more in the plain-text reports
        lines = text(p)[1]

        def multi(first, last):
            for i, x in enumerate(lines):
                if re.match(first, x.strip()):
                    for s in range(1, 7):
                        z = re.sub(r"\s+", " ", " ".join(lines[i:i + s])).strip()
                        m = re.match(last, z)
                        v = cells(z[m.end():]) if m else None
                        if v and len(v) == 5:
                            note(p, z)
                            return v
            raise AssertionError((y, first))

        sh = multi("Weighted average common", r"Weighted average common shares for diluted earnings per share calculation")
        ep = multi("Diluted earnings per share", r"Diluted earnings per share from continuing operations before (extraordinary item and )?cumulative effect of accounting change")
        sh = [round(v / 1000, 3) for v in sh] if sh[0] > 1e7 else sh
    else:
        ep = row(p, EPSL, 5)
    SEL[y] = {"rev": dict(zip(YEARS(y, 5), row(p, "Net sales", 5))), "eps": dict(zip(YEARS(y, 5), ep)), "sh": dict(zip(YEARS(y, 5), sh))}
    for k in YEARS(y, 3):
        assert SEL[y]["rev"][k] == ST[y]["rev"][k], (y, k)

# the two-for-one split of May 2002: the FY2002 10-K was filed before it, so fiscal 1998, which only that filing reports among the later ones, is halved
quote(P[2003], "All earnings per share calculations and per share data have been adjusted to give effect for the two-for-one stock split distributed on May 8, 2002.")
assert SEL[2002]["eps"]["1999"] == 1.29 and SEL[2003]["eps"]["1999"] == 0.65
SEL[2002]["eps"] = {k: v / 2 for k, v in SEL[2002]["eps"].items()}
SEL[2002]["sh"] = {k: v * 2 for k, v in SEL[2002]["sh"].items()}

# ── rule T over fiscal 1998-2007 (the decade of the vintage public on 2008-01-04): each change from the latest 10-K published by then that
# reports both years ──
COMPQ = {1998: (1999, 6, "increased 5% in fiscal 1999 and increased 6% in fiscal 1998"), 1999: (2000, 5, "Consolidated same store sales on a 52-week basis increased 5% in fiscal 2000 and fiscal 1999."),
         2000: (2001, 5, "Consolidated same store sales increased 2% in fiscal 2001 and 5% in fiscal 2000."), 2001: (2002, 2, "Consolidated same store sales increased 3% in fiscal 2002 and 2% in fiscal 2001."),
         2002: (2003, 3, "consolidated same store sales, which increased 3% in fiscal 2003 and 3% in fiscal 2002"), 2003: (2003, 3, "consolidated same store sales, which increased 3% in fiscal 2003 and 3% in fiscal 2002"),
         2004: (2005, 1, "Consolidated same store sales growth of 1% in fiscal 2004"), 2005: (2005, 5, "consolidated same store sales increased 5% in fiscal 2005 over the prior year on a comparable 52-to 52-week basis"),
         2006: (2006, 2, "Consolidated same store sales increased 2% in fiscal 2006 over the prior year"), 2007: (2007, 4, "Consolidated same store sales increased 4% in fiscal 2007 over the prior year")}
W52 = {1998: (1999, 8.9, "On a comparable 52-week basis net sales for fiscal 1999 increased 9.0%, and for fiscal 1998, net sales increased 8.9%."),
       1999: (2000, 9.0, "The increase in net sales for fiscal 1999 over a comparable 52-week period in fiscal 1998 was 9.0%.")}
X53 = 200000.0                                    # thousands
note(P[2005], "The 53rd week in fiscal 2004 added incremental")
note(P[2005], "sales of approximately $200 million, as compared to fiscal 2005 and fiscal 2003")
LEASE = 30700.0
note(P[2005], "$30.7 million non-cash charge ($19.3 million after-tax) to conform our lease accounting practices")
RT = {"_doc": "Rule T values behind the engine's signal thresholds (retro/README.md, 'TJX'): fiscal 1998-2007, the decade of the FY2007 10-K, the vintage public on 2008-01-04. Each year-on-year change comes "
              "from the latest 10-K published by then that reports both years. Company-published figures without an item replace the reported ones: sales growth of 1998 and 1999 and their inventory gaps are "
              "the company's 52-week growth, those of 2004 and 2005 leave out the approximately $200 million of fiscal 2004's 53rd week, and the margins of 2005 and 2006 leave out the $30.7 million "
              "cumulative lease accounting charge in fiscal 2005's cost of sales. The operating margin is income from continuing operations before income taxes and net interest expense, on net sales.",
      **{k: {"unit": u, "lower_is_better": low, "values": {}, "raw": {}} for k, u, low in (("comps", 1, False), ("gross_margin", 10, False), ("revenue", 1, False), ("inventory_gap", 1, True),
                                                                                          ("op_margin", 10, False))}}
for y in range(1998, 2008):
    a, b = str(y - 1), str(y)
    cy, c, cq = COMPQ[y]
    quote(P[cy], cq)
    RT["comps"]["values"][b], RT["comps"]["raw"][b] = c, {"source": K[cy]}
    s = max(k for k in ST if k <= 2007 and a in ST[k]["rev"] and b in ST[k]["rev"] and k <= y + 1)         # the filing of the year after, on one basis; the FY2007 10-K for 2006 and 2007
    s = {2006: 2007, 2005: 2006}.get(y, s)
    q = ST[s]
    rv = [q["rev"][a], q["rev"][b]]
    wk = {}
    if y in W52:
        wy, wp, wq = W52[y]
        quote(P[wy], wq)
        wk = {"company_52_week_pct": wp, "company_52_week_source": K[wy]}
        g = wp
    else:
        g0, g1 = rv[0] - (X53 if y == 2005 else 0), rv[1] - (X53 if y == 2004 else 0)
        wk = {"extra_week_k": X53, "extra_week_source": K[2005]} if y in (2004, 2005) else {}
        g = (g1 / g0 - 1) * 100
    RT["revenue"]["raw"][b], RT["revenue"]["values"][b] = {"source": K[s], "net_sales_k": rv, **wk}, r2(g)
    cg = [q["cogs"][a], q["cogs"][b]]
    op = [q["ebt"][k] + q["int"][k] for k in (a, b)]
    ch = {}
    if y in (2005, 2006):
        i = 1 if y == 2005 else 0
        cg[i] -= LEASE
        op[i] += LEASE
        ch = {"lease_charge_removed_k": LEASE, "lease_charge_source": K[2005]}
    RT["gross_margin"]["raw"][b] = {"source": K[s], "net_sales_k": rv, "cost_of_sales_k": cg, **ch}
    RT["gross_margin"]["values"][b] = r2((cg[0] / rv[0] - cg[1] / rv[1]) * 1e4)
    RT["op_margin"]["raw"][b] = {"source": K[s], "net_sales_k": rv, "operating_income_k": op, **ch}
    RT["op_margin"]["values"][b] = r2((op[1] / rv[1] - op[0] / rv[0]) * 1e4)
    if y == 1998:                                 # year-end 1997: the FY1998 10-K's balance sheet
        K98 = src("TJX0", "0000950135-98-002799", f"{NAME} FY1998 10-K, Exhibit 13 (annual report)", "rule T: year-end 1997 and 1998 inventories")
        iv = row(path("0000950135-98-002799", "EX-13__*"), "Merchandise inventories", 2)[::-1]
        si = K98
    else:
        si = K[y]
        iv = [INV[y][a], INV[y][b]]
    RT["inventory_gap"]["raw"][b] = {"source": si, "inventory_k": iv, "net_sales_k": rv, **wk}
    RT["inventory_gap"]["values"][b] = r2((iv[1] / iv[0] - 1) * 100 - g)
for k, r in RT.items():
    if k == "_doc":
        continue
    v = sorted(r["values"].values())
    n = len(v)
    assert n == 10, k
    med = (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if r["lower_is_better"] else (v[0], v[-1])
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(worst + (worst - med)), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (mid-August)", 2: "Q3 FY{f} print (mid-November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (mid-May)"}
MON = "January February March April May June July August September October November December".split()


def lead(p, label, join=False):
    """the figures of the first row with this label (this quarter, the year-ago quarter, the year or the year to date, ...)"""
    for n in (4, 2):
        try:
            v = row(p, label, n, join=join)
        except AssertionError:
            continue
        return v
    raise AssertionError((os.path.basename(p), label))


def prt(sid, acc, q, fy, end, comps, capital, eps=None, impairment=0.0, inv_note=None, stores=None, restates=None):
    """comps: (figure, the release's words, a note). eps: (this quarter's, the year-ago quarter's company EPS without the one-offs, note, quotes).
    impairment: a charge inside selling, general and administrative expenses that the release's adjusted margin leaves out, in thousands."""
    p = path(acc, "EX-99.1__*.rows.txt", "EX-99.1__*")
    f2, quarter = f"{fy % 100:02d}", f"Q{q} FY{fy % 100:02d}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, cost of sales, pre-tax income, comparable store sales, divisional sales, inventories, diluted EPS, the outlook" + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST)
    G = {"rev": lead(p, "Net sales"), "cogs": lead(p, "Cost of sales, including buying and occupancy costs", join=True), "sga": lead(p, "Selling, general and administrative expenses"),
         "int": lead(p, r"Interest (\(income\) expense|expense \(income\)|expense), net"),
         "ebt": lead(p, r"Income (from continuing operations )?before provision for income taxes", join=True), "tax": lead(p, "Provision for income taxes")}
    try:
        G["prov"] = lead(p, r"Provision (\(credit\) )?for [Cc]omputer [Ii]ntrusion related costs")
    except AssertionError:
        assert fy == 2010 and q < 3, quarter      # no such line in these two statements
        G["prov"] = [0.0] * len(G["rev"])
    # the diluted EPS row: from continuing operations where the release separates them
    lines = text(p)[1]
    i = next(k for k, x in enumerate(lines) if re.match(r"\s*Diluted earnings per share", x) and (":" in x or cells(re.sub(r"\s*Diluted earnings per share", "", x))))
    x = lines[i] if ":" not in lines[i] else next(z for z in lines[i + 1:i + 4] if "continuing operations" in z)
    LAST.append(note(p, x))
    G["eps"] = cells(re.sub(r"^\s*(Diluted earnings per share|Income from continuing operations)", "", x))
    G["sh"] = lead(p, r"Weighted average (shares for diluted earnings per share computation \(in (thousands|millions)\)|common shares . diluted \(in thousands\))", join=True)
    for k in range(len(G["rev"])):
        assert abs(G["rev"][k] - G["cogs"][k] - G["sga"][k] - G["int"][k] - G["prov"][k] - G["ebt"][k]) < 1.5, (quarter, k)
    iv, ca, dv = lead(p, "Merchandise inventories"), lead(p, "Cash and cash equivalents"), lead(p, "Cash dividends declared per share")
    op = [G["ebt"][k] + G["int"][k] + G["prov"][k] for k in (0, 1)]
    op[0] += impairment
    raw = {"rev_k": G["rev"][0], "rev_prior_k": G["rev"][1], "cogs_k": G["cogs"][0], "cogs_prior_k": G["cogs"][1], "pretax_k": G["ebt"][:2], "interest_k": G["int"][:2], "intrusion_k": G["prov"][:2],
           "impairment_k": [impairment, 0.0], "op_k": op[0], "op_prior_k": op[1], "inv_m": iv[0], "inv_prior_m": None if inv_note else iv[1], "diluted_shares_m": round(G["sh"][0] / 1000, 3)}
    # the divisions' net sales, to the total line
    i = next(k for k, x in enumerate(lines) if re.match(r"\s*Net sales:", x))
    div = []
    for x in lines[i + 1:i + 12]:
        if x.startswith("Segment profit"):
            break
        m = re.match(r"\s*(Marmaxx|Winners and HomeSense|Winners|Canada|T\.K\. Maxx|Europe|HomeGoods|A\.J\. Wright|Bob.s Stores)[\s|]", x)
        if m:
            v = cells(x[m.end():])
            LAST.append(note(p, x))
            div.append((m.group(1).replace("’", "'"), v[0], v[1]))
    assert abs(sum(d[1] for d in div) - G["rev"][0]) < 1.5 and abs(sum(d[2] for d in div) - G["rev"][1]) < 1.5, (quarter, div)
    m, m0 = ((raw[a] - raw[b]) / raw[a] * 100 for a, b in (("rev_k", "cogs_k"), ("rev_prior_k", "cogs_prior_k")))
    o, o0 = op[0] / raw["rev_k"] * 100, op[1] / raw["rev_prior_k"] * 100
    g, ip = pct1(raw["rev_prior_k"], raw["rev_k"]), None if inv_note else pct1(iv[1], iv[0])
    quote(p, comps[1])
    e = eps or (G["eps"][0], G["eps"][1], None, [])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end, "raw": raw,
         "sales_b": round(raw["rev_k"] / 1e6, 3), "sales_pct": g, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0, "op_margin": round(o, 2),
         "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": None if ip is None else round(ip - g, 1) + 0.0, "comps_pct": comps[0],
         "comps_note": f"comparable store sales {comps[0]:+d}%" + (f" ({comps[2]})" if comps[2] else ""),
         "volumes": ", ".join(f"{n} ${a / 1e6:.2f}B {pct1(b, a):+.1f}%" for n, a, b in div), "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": G["eps"][:2], "diluted_shares_m": raw["diluted_shares_m"],
         "cash_b": round(ca[0] / 1000, 3), "dividend_q": dv[0], "cash_return_text": capital[0], "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}")}
    if any(G["prov"][:2]) or impairment:
        d["margin_note"] = "the operating margin leaves out the computer intrusion provision, a line of its own" + (" and the $16 million Bob's Stores impairment charge, as the release's adjusted margin does" if impairment else "")
    if e[2]:
        d["eps_note"] = e[2]
    if inv_note:
        d["inventory_note"] = inv_note.format(f"${iv[1] / 1000:.2f}B")
    d["rows"], d["quotes"] = LAST[k0:], [quote(p, s) for s in [*capital[1:], *e[3]]]
    if q == 4:
        Y, Y0 = ({k: v[j] for k, v in G.items()} for j in (2, 3))
        fl = f"FY{f2}"
        oy = Y["ebt"] + Y["int"] + Y["prov"]
        quote(p, stores["quote"])
        for s in stores["eps_quotes"]:
            quote(p, s)
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_reported": Y["eps"], "eps_normalized": stores["eps"], "revenue_usd_b": round(Y["rev"] / 1e6, 3), "diluted_shares_m": round(Y["sh"] / 1000, 3),
                          "normalization_note": f"{fl} is the company's ${stores['eps']:.2f} excluding {stores['what']} (${Y['eps']:.2f} reported), from the {quarter} release", "op_margin": round(oy / Y["rev"] * 100, 2),
                          "op_margin_note": f"{fl} pre-tax income plus net interest and the computer intrusion provision {usdm(oy)} / net sales {usdm(Y['rev'])} ({quarter} release)",
                          "gross_margin": round((Y["rev"] - Y["cogs"]) / Y["rev"] * 100, 2), "sales_growth": pct1(Y0["rev"], Y["rev"]), "comps_pct": stores["comps"], "stores": f"{stores['n']} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(Y['tax'])} / pre-tax income {usdm(Y['ebt'])}", "net_interest_b": round(Y["int"] / 1e6, 3)}
        if restates:
            d["restates"] = {str(fy - 1): {"eps_normalized": restates[0], "eps_reported": Y0["eps"], "revenue_usd_b": round(Y0["rev"] / 1e6, 3)}}
            d["restates_note"] = restates[1]
    PR.append(d)


prt("TJX12", "0001157523-07-008353", 2, 2008, "2007-07-28", (5, "consolidated comparable store sales increased 5% over last year", None),
    ("$345 million of shares repurchased in the quarter", "the Company spent a total of $345 million to repurchase TJX stock"),
    eps=(0.38, 0.29, "excluding the computer intrusion charge; $0.13 reported", ["Excluding this charge, adjusted diluted earnings per share from continuing operations for the second quarter were $.38 versus $.29 for the prior year"]))
prt("TJX13", "0001157523-07-011169", 3, 2008, "2007-10-27", (3, "consolidated comparable store sales increased 3% over last year", None),
    ("$300 million of shares repurchased in the quarter, $900 million expected in fiscal 2008", "to repurchase $900 million of TJX stock during fiscal 2008"))
prt("TJX14", "0001157523-08-001560", 4, 2008, "2008-01-26", (4, "consolidated comparable store sales increased 4% over last year", None),
    ("$950 million of shares repurchased in fiscal 2008, a new $1 billion program approved", "In Fiscal 2008, the Company spent a total of $950 million to repurchase TJX stock",
     "approved a new stock repurchase program that authorizes the repurchase of up to $1 billion of TJX common stock"),
    eps=(0.64, 0.52, "the company's adjusted figures, without the computer intrusion costs; $0.66 against $0.51 reported", ["Adjusted EPS from continuing operations | $0.64 | $0.52 | $1.91 | $1.63"]),
    stores={"n": "2,563", "quote": "to end the year with 2,563 stores", "comps": 4, "eps": 1.91, "what": "the $0.25 computer intrusion charge",
            "eps_quotes": ["Excluding these charges, adjusted diluted earnings per share from continuing operations for Fiscal 2008 were $1.91, a 17% increase over $1.63 for the prior year.",
                           "consolidated comparable store sales increased 4%."]})
prt("TJX15", "0001157523-08-004221", 1, 2009, "2008-04-26", (3, "consolidated comparable store sales increased 3% over last year", None),
    ("$225 million of shares repurchased in the quarter, at least $900 million planned in fiscal 2009", "to repurchase at least $900 million of TJX stock in Fiscal 2009"),
    eps=(0.41, 0.37, "excluding tax-related adjustments this year and the computer intrusion charge last year; $0.43 against $0.34 reported",
         ["Excluding these items, first quarter Fiscal 2009 adjusted diluted earnings per share of $.41 increased 11% over the adjusted $.37 for the prior year."]))
prt("TJX16", "0001157523-08-006745", 2, 2009, "2008-07-26", (4, "consolidated comparable store sales increased 4% over last year", None),
    ("$225 million of shares repurchased in the quarter, at least $900 million planned in fiscal 2009", "to repurchase at least $900 million of TJX stock in Fiscal 2009"), impairment=16000.0,
    eps=(0.47, 0.38, "excluding the Bob's Stores impairment this year and the computer intrusion charge last year; $0.45 against $0.13 reported",
         ["second quarter Fiscal 2009 adjusted diluted earnings per share were $.47, a 24% increase over the adjusted $.38 for the prior year", "the Company recorded an impairment charge of $16 million pre-tax",
          "Excluding these charges, this year’s adjusted second quarter consolidated pretax profit margin was 7.2%"]))
BOB = "the year-ago {} includes Bob's Stores, sold on August 19, 2008, so no growth rate"
prt("TJX17", "0001157523-08-009200", 3, 2009, "2008-10-25", (-1, "consolidated comparable store sales decreased 1% versus last year", "+1% without foreign currency"),
    ("$226 million of shares repurchased in the quarter, $900 million planned in fiscal 2009", "to repurchase $900 million of TJX stock in Fiscal 2009", "from the sale of Bob’s Stores on August 19, 2008",
     "Excluding the impact of foreign currency exchange rates, consolidated comparable store sales increased 1% for the third quarter."), inv_note=BOB)
prt("TJX18", "0001157523-09-001572", 4, 2009, "2009-01-31", (-2, "Consolidated comparable store sales on a constant currency and 13-week basis decreased 2% in the fourth quarter", "constant currency, 13 weeks"),
    ("$741 million of shares repurchased in fiscal 2009, up to approximately $250 million anticipated in fiscal 2010", "In Fiscal 2009, the Company spent a total of $741 million to repurchase TJX stock",
     "currently anticipates spending up to approximately $250 million to repurchase its stock"), inv_note=BOB,
    eps=(0.55, 0.65, "the company's adjusted figures, without the computer intrusion provision; $0.58 against $0.67 reported; 14 weeks against 13", ["Adjusted EPS from continuing operations | $.55 | $.65"]),
    stores={"n": "2,652", "quote": "to end the year with 2,652 stores", "comps": 1, "eps": 2.01, "what": "the computer intrusion provision's reduction and tax-related adjustments",
            "eps_quotes": ["Adjusted EPS from continuing operations | $2.01 | $1.93", "Computer Intrusion Provision | (.04) | .25", "Tax-Related Adjustments | (.03) | -",
                           "Consolidated comparable store sales on a constant currency and 52-week basis increased 1% versus a 2% increase last year."]},
    restates=(1.93, "FY08 restated by the Q4 FY09 release to continuing operations without Bob's Stores: the company's $1.93 excluding the computer intrusion charge ($1.68 reported)"))
BUY10 = "approximately $625 million of share repurchases expected in fiscal 2010"
prt("TJX19", "0001157523-09-003999", 1, 2010, "2009-05-02", (2, "consolidated comparable store sales increased 2% over last year", "constant currency"),
    (f"$43 million of shares repurchased in the quarter, {BUY10}", "to repurchase approximately $625 million of TJX stock in Fiscal 2010"), inv_note=BOB,
    eps=(0.49, 0.42, "the year-ago quarter without a tax benefit; $0.44 reported", ["Fiscal 2010 first quarter diluted earnings per share of $.49 increased 17% over the adjusted $.42 for the prior year’s first quarter."]))
prt("TJX20", "0001157523-09-006054", 2, 2010, "2009-08-01", (4, "consolidated comparable store sales increased 4% over last year’s strong gains", "constant currency"),
    (f"$194 million of shares repurchased in the quarter, {BUY10}", "to repurchase approximately $625 million of TJX stock in Fiscal 2010"), inv_note=BOB)
prt("TJX21", "0001157523-09-008107", 3, 2010, "2009-10-31", (7, "consolidated comparable store sales increased 7% over last year", "constant currency"),
    (f"$304 million of shares repurchased in the quarter, {BUY10}", "to repurchase approximately $625 million of TJX stock in Fiscal 2010"),
    eps=(0.81, 0.57, "the year-ago quarter without a reduction of the computer intrusion reserve; $0.58 reported",
         ["Excluding this non-operating item, third quarter Fiscal 2010 diluted earnings per share of $.81 increased 42% over the adjusted $.57 last year."]))
PRS = {p["source"]: p for p in PR}

# ── history vintages: each year from the latest 10-K public at the vintage that reports it ───────────────────────────────────
adj = P[2007]
x7 = note(adj, "Income from continuing operations, as adjusted | 777 | 1.63 | 633 | 1.29 | 629 | 1.25")
note(adj, "Income from continuing operations, as reported | 777 | 1.63 | 690 | 1.41 | 610 | 1.21")
ONE = {"2005": "a cumulative lease accounting charge", "2006": "two tax benefits and the third quarter events (executive resignations, e-commerce exit, hurricanes)"}


def vint(last, whyq, capital, repo, stores, comps, ends):
    p, sid = P[last], K[last]
    y, y0, fl, k10 = str(last), str(last - 1), f"FY{last % 100:02d}", f"FY{last} 10-K"
    ys = [str(k) for k in range(last - 9, last + 1)]
    of = {k: max(s for s in SEL if s <= last and k in SEL[s]["eps"]) for k in ys}
    gaap = {k: SEL[of[k]]["eps"][k] for k in ys}
    norm, extra = dict(gaap), []
    if last <= 2008:                              # the FY2007 10-K's "as adjusted" figures, on the same basis as the vintage's reported ones
        assert gaap["2005"] == 1.21 and gaap["2006"] == 1.41
        norm.update({"2005": 1.25, "2006": 1.29})
        extra.append(f"2005 and 2006 are the FY2007 10-K's $1.25 and $1.29 as adjusted, without {ONE['2005']} (2005) and {ONE['2006']} (2006) ($1.21 and $1.41 reported)")
    if last == 2008:
        norm["2008"] = PRS["TJX14"]["fy_actual"]["eps_normalized"]
        extra.append("2008 is the company's $1.91 excluding the $0.25 computer intrusion charge ($1.66 reported)")
    if last == 2009:                              # the recast without Bob's Stores: 2005 and 2006 as reported, their adjusted figures are on the basis before it
        norm["2008"], norm["2009"] = PRS["TJX18"]["restates"]["2008"]["eps_normalized"], PRS["TJX18"]["fy_actual"]["eps_normalized"]
        extra.append("2008 and 2009 are the company's $1.93 and $2.01 excluding the computer intrusion provision and, in 2009, tax-related adjustments ($1.68 and $2.08 reported); 2005 and 2006 as reported "
                     "without Bob's Stores, because the company's adjusted figures for them include it")
    q = ST[last]
    v = {k: x[y] for k, x in q.items()}
    op = v["ebt"] + v["int"] + v["prov"]
    note(p, "fiscal year ends on the last Saturday in January.")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    cf, cx = row(p, "Net cash provided by operating activities", 3)[0], -row(p, "Property additions", 3)[0]
    lines = text(p)[1]
    i = [k for k, x in enumerate(lines) if re.match(r"Net sales:", x)][-1]
    grp = []
    for x in lines[i + 1:i + 9]:
        if x.startswith("Segment profit"):
            break
        m = re.match(r"(Marmaxx|Winners and HomeSense|Canada|T\.K\. Maxx|Europe|HomeGoods|A\.J\. Wright|Bob.s Stores)[\s|(]", x)
        if m:
            c = cells(re.sub(r"^\(1\)", "", x[m.end() - 1:]))
            note(p, x)
            grp.append((m.group(1).replace("’", "'"), c[0], c[1]))
    assert abs(sum(g[1] for g in grp) - v["rev"]) < 1.5 and abs(sum(g[2] for g in grp) - q["rev"][y0]) < 1.5, (sid, grp)
    quote(p, stores[1])
    quote(p, comps[1])
    dv = row(p, "Cash dividends declared per share", 5)[0]
    dq = f"We declared four quarterly dividends of ${dv / 4:.2f} per share for fiscal {last}"
    note(p, dq)
    older = sorted({s for s in of.values() if s != last}, reverse=True)
    srcs = [sid] + [K[s] for s in older] + ([K[2007]] if last == 2008 and 2007 not in older else []) + ([K[2003]] if last == 2007 and 2003 not in older else [])
    base = ("diluted EPS from continuing operations, each year from the latest 10-K that reports it" + ("; 1998 halved for the two-for-one split of May 2002" if last == 2007 else "")
            + "; from 2002 the figures include stock option expense, 2001 and earlier do not" + "".join(f"; {e}" for e in extra) + "; 2004" + (" and 2009" if last == 2009 else "") + (" and 1998" if last == 2007 else "")
            + " had 53 weeks")
    return {"published": SOURCES[sid]["published"], "sources": list(dict.fromkeys(srcs)), "company": NAME, "exchange": "NYSE", "fy_label": fl,
            "why": "TJX: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): an off-price retailer of apparel and home fashions whose demand follows consumer spending by its own account; "
                   "no disruption theme is live for it",
            "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": norm, "eps_sources": {k: K[of[k]] for k in ys}, "revenue_usd_b": {k: round(SEL[of[k]]["rev"][k] / 1e6, 3) for k in ys},
            "diluted_shares_m": {k: round(SEL[of[k]]["sh"][k] / 1000, 3) for k in ys}, "normalization": base, "pe_window_start": None, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round(op / v["rev"] * 100, 2), "prev_fy_op_margin_note": f"{fl} pre-tax income plus net interest" + (" and the computer intrusion provision" if last >= 2008 else "") + f" {usdm(op)} / net sales {usdm(v['rev'])} ({k10})",
            "prev_fy_gross_margin": round((v["rev"] - v["cogs"]) / v["rev"] * 100, 2), "prev_fy_sales_growth": pct1(q["rev"][y0], v["rev"]), "prev_fy_comps": comps[0], "prev_fy_stores": f"{stores[0]} stores",
            "tax_rate": round(v["tax"] / v["ebt"], 4), "tax_note": f"{fl} effective rate: provision {usdm(v['tax'])} / pre-tax income {usdm(v['ebt'])} ({k10})",
            "net_interest_b": round(v["int"] / 1e6, 3), "net_interest_note": f"{fl} net interest ({k10})", "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl,
            "fcf_note": f"net cash provided by operating activities {usdm(cf)} less property additions {usdm(cx)}", "cash_return_text": capital, "capital_quote": quote(p, repo),
            "business_line": "off-price apparel and home fashions stores", "groups": [[n, round(a / 1e6, 3), pct1(b, a)] for n, a, b in grp], "groups_basis": f"{fl} divisions ({k10})",
            "dividend_annual": round(dv, 2), "dividend_note": f"${dv:.2f} a year: ${dv / 4:.2f} declared each quarter of {fl} ({k10})"}


W1 = "The retail apparel and home fashion business is highly competitive."
W2 = "Consumer spending is adversely affected by general economic and other factors, which are beyond our control, and could adversely affect our sales and operating results."
V = [vint(2007, ["We are the leading off-price retailer of apparel and home fashions in the United States and worldwide.", W1, W2], "$557 million of shares repurchased in fiscal 2007",
          "During fiscal 2007 we repurchased 22.0 million shares of our stock at a cost of $557 million", ("2,466", "ending the fiscal year with 2,466 stores in operation"),
          (4, "Consolidated same store sales increased 4% in fiscal 2007 over the prior year"), {"2005": "2005-01-29", "2006": "2006-01-28", "2007": "2007-01-27"}),
     vint(2008, ["We are the leading off-price retailer of apparel and home fashions in the United States and worldwide.", W1, W2], "$950 million of shares repurchased in fiscal 2008",
          "During fiscal 2008, we repurchased 33.3 million shares of our stock at a cost of $950 million.", ("2,563", "We ended the fiscal year with 2,563 stores in operation."),
          (4, "Consolidated same store sales increased 4% in fiscal 2008 over the prior year."), {"2006": "2006-01-28", "2007": "2007-01-27", "2008": "2008-01-26"}),
     vint(2009, ["(TJX) is the leading off-price apparel and home fashions retailer in the United States and worldwide.", W1,
                 "General economic and other factors adversely affect consumer spending, which could adversely affect our sales and operating results."], "$741 million of shares repurchased in fiscal 2009",
          "During fiscal 2009, we repurchased 24.0 million shares of our common stock at a cost of $741 million.", ("2,652", "Total | 2,652 | 2,529 | 2,430 | 2,346 | 2,192"),
          (1, "Same store sales on a 52-week basis for fiscal 2009 increased 1% over the prior year."), {"2007": "2007-01-27", "2008": "2008-01-26", "2009": "2009-01-31"})]

# ── guides: one per release. The year's EPS from continuing operations as a range; the comparable store sales it rests on are words here (no
# release or 10-K guides total sales); the next quarter's EPS range is text ──
GUIDES = []


def guide(sid, fy, doc, quotes, acc=None, **kw):
    a = acc or next(a for a in ROWS if SOURCES[sid]["url"].split("/")[-1][:-4] == a)
    p = path(a, "EX-99.1__*.rows.txt", "EX-99.1__*") if not acc else path(a, "10-K__*.rows.txt")
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


CS = "consolidated comparable store sales growth"
guide("TJX12", 2008, "Q2 FY08 release", ["the Company expects fiscal 2008 earnings per share from continuing operations in the range of $1.84 to $1.88", f"This outlook is based upon estimated {CS} of 3% to 4% for the full year",
      "the Company expects earnings per share from continuing operations in the range of $.53 to $.55"], eps_guide=[1.84, 1.88], eps_guide_note="excluding the computer intrusion charges; $1.57-1.61 with them",
      rev_words="comparable store sales growth of 3% to 4%", q_eps_guide={"quarter": "Q3 FY08", "range": [0.53, 0.55]})
guide("TJX13", 2008, "Q3 FY08 release", ["the Company expects fiscal 2008 earnings per share from continuing operations in the range of $1.86 to $1.88", f"This outlook is based upon estimated {CS} of 4% for the full year.",
      "The Company has raised its expectation for fourth quarter fiscal 2008 earnings per share from continuing operations to $.58 to $.60"], eps_guide=[1.86, 1.88],
      eps_guide_note="excluding the computer intrusion charges; $1.58-1.60 with them", rev_words="comparable store sales growth of 4%", q_eps_guide={"quarter": "Q4 FY08", "range": [0.58, 0.60]})
WK = "including about $0.09 from the 53rd week"
guide("TJX14", 2009, "Q4 FY08 release", ["For the fiscal year ending January 31, 2009, the Company expects earnings per share from continuing operations in the range of $2.20 to $2.25",
      "This guidance includes an expected $.09 per share benefit from the 53rd week", f"This range is based upon estimated {CS} of 2% to 3%",
      "For the first quarter of Fiscal 2009, the Company expects earnings per share from continuing operations in the range of $.40 to $.41"], eps_guide=[2.20, 2.25], eps_guide_note=f"from continuing operations, {WK}",
      rev_words="comparable store sales growth of 2% to 3%", q_eps_guide={"quarter": "Q1 FY09", "range": [0.40, 0.41]})
guide("TJX15", 2009, "Q1 FY09 release", ["the Company is maintaining its guidance of earnings per share in the range of $2.20 to $2.25", f"This range is based upon estimated {CS} of 2% to 3%",
      "For the second quarter of Fiscal 2009, the Company expects earnings per share in the range of $.40 to $.42"], eps_guide=[2.20, 2.25], eps_guide_note=f"maintained, {WK}",
      rev_words="comparable store sales growth of 2% to 3%", q_eps_guide={"quarter": "Q2 FY09", "range": [0.40, 0.42]})
guide("TJX16", 2009, "Q2 FY09 release", ["the Company is raising its guidance of diluted earnings per share to the range of $2.26 to $2.31", f"This range is based upon estimated {CS} of approximately 3% for the full year.",
      "For the third quarter of Fiscal 2009, the Company expects diluted earnings per share in the range of $.59 to $.62"], eps_guide=[2.26, 2.31], eps_guide_note=f"raised, {WK}",
      rev_words="comparable store sales growth of approximately 3%", q_eps_guide={"quarter": "Q3 FY09", "range": [0.59, 0.62]})
guide("TJX17", 2009, "Q3 FY09 release", ["the Company now expects reported diluted earnings per share from continuing operations to be in the range of $2.07 to $2.11",
      "the Company expects adjusted diluted earnings per share from continuing operations in the range of $2.11 to $2.15", "Translation(a) | 0.06 | - | 0.06 | -",
      "an estimated consolidated comparable store sales increase of approximately 1%, excluding the estimated one percentage point negative impact of foreign exchange rates",
      "the Company now expects reported diluted earnings per share from continuing operations to be in the range of $.58 to $.62"], eps_guide=[2.07, 2.11],
      eps_guide_note=f"reported, from continuing operations, {WK}; the company's adjusted $2.11-2.15 also takes out currency effects, which are no one-off", rev_words="comparable store sales growth of approximately 1% without foreign currency",
      q_eps_guide={"quarter": "Q4 FY09", "range": [0.58, 0.62]})
guide("TJX18", 2010, "Q4 FY09 release", ["given the uncertain economic environment, the Company will not provide specific sales and earnings guidance",
      "the Company expects earnings per share from continuing operations in the range of $.32 to $.38 on a reported basis"], fy_words="'the Company will not provide specific sales and earnings guidance'",
      q_eps_guide={"quarter": "Q1 FY10", "range": [0.32, 0.38]})
guide(K[2009], 2010, "FY2009 10-K", ["setting our inventory and expense plans around negative low single digit comparable store sales"], acc=ACC[2009],
      rev_words="plans set 'around negative low single digit comparable store sales'")
guide("TJX19", 2010, "Q1 FY10 release", ["For the second quarter of Fiscal 2010, the Company expects earnings per share in the range of $.43 to $.49"], q_eps_guide={"quarter": "Q2 FY10", "range": [0.43, 0.49]})
guide("TJX20", 2010, "Q2 FY10 release", ["For Fiscal 2010, the Company expects earnings per share from continuing operations in the range of $2.26 to $2.38", f"This outlook is based upon estimated {CS} of approximately 2% to 3% for the full year.",
      "For the third quarter of Fiscal 2010, the Company expects earnings per share from continuing operations in the range of $.62 to $.68"], eps_guide=[2.26, 2.38], eps_guide_note="from continuing operations",
      rev_words="comparable store sales growth of approximately 2% to 3%", q_eps_guide={"quarter": "Q3 FY10", "range": [0.62, 0.68]})
guide("TJX21", 2010, "Q3 FY10 release", ["For full year Fiscal 2010, the Company now expects earnings per share from continuing operations in the range of $2.55 to $2.61", f"This outlook is based upon estimated {CS} of approximately 5% for the full year.",
      "the Company now expects earnings per share from continuing operations in the range of $.65 to $.71"], eps_guide=[2.55, 2.61], eps_guide_note="from continuing operations",
      rev_words="comparable store sales growth of approximately 5%", q_eps_guide={"quarter": "Q4 FY10", "range": [0.65, 0.71]})
GUIDES.sort(key=lambda g: g["published"])

# ── dividends: the first release of the range's reach that states the rate ──
DIV = []
for p in PR:
    if not DIV or DIV[-1]["quarterly"] != p["dividend_q"]:
        DIV.append({"published": p["published"], "source": p["source"], "quarterly": p["dividend_q"], "note": f"${p['dividend_q'] * 4:.2f} a year: ${p['dividend_q']:.2f} declared in the quarter ({p['quarter']} release)"})

# ── Yahoo against the 10-Ks' tables of quarterly high and low prices, fiscal 1997-2009, each table on its own share basis ──
lastsat = lambda y: max(dt.date(y, 1, 31) - dt.timedelta(days=k) for k in range(7) if (dt.date(y, 1, 31) - dt.timedelta(days=k)).weekday() == 5)
CHK, SPL = {}, sorted((dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(), v["numerator"] / v["denominator"]) for v in chart["events"]["splits"].values())
for y in [1998] + list(ACC):
    p = P[y] if y in P else path("0000950135-98-002799", "EX-13__*")
    filed = pub(ACC.get(y, "0000950135-98-002799"))[0]
    f = math.prod(r for d, r in SPL if d > filed)                                  # the shares of the filing's day
    lines = text(p)[1]
    i = [k for k, x in enumerate(lines) if re.search(r"(?i)price range of common stock", x)][-1]
    w = []
    for k, qn in enumerate(("First", "Second", "Third", "Fourth")):
        x = next(z for z in lines[i:i + 40] if re.match(rf"\s*{qn}[\s|]", z))
        note(p, x)
        z = re.sub(r"(\d+)\s+(\d+)/(\d+)", lambda m: f"{int(m[1]) + int(m[2]) / int(m[3]):.6f}", x.replace("$", " ").replace("|", " "))
        hl = [float(t) for t in z.split()[1:]]
        for j, fy in enumerate((y, y - 1)):
            a = lastsat(fy - 1)
            lo, hi = (a + dt.timedelta(weeks=13 * k)).isoformat(), (a + dt.timedelta(weeks=13 * (k + 1)) if k < 3 else lastsat(fy)).isoformat()
            d = [PX[t] for t in PX if lo < t <= hi]
            w.append((round(max(v[0] for v in d) * f - hl[2 * j], 2) + 0.0, round(min(v[1] for v in d) * f - hl[2 * j + 1], 2) + 0.0, fy, k + 1))
    CHK[f"FY{y} 10-K"] = [f"FY{fy} Q{k}: high {h:+.2f}, low {lo:+.2f}" for h, lo, fy, k in w if max(abs(h), abs(lo)) > 0.02]
    CHK[f"FY{y} 10-K, quarters within 2 cents"] = sum(max(abs(h), abs(lo)) <= 0.02 for h, lo, _, _ in w)
print("Yahoo's quarterly highs and lows against the 10-Ks':", CHK)
assert sum(v for k, v in CHK.items() if k.endswith("cents")) >= 88, CHK

OUT = {"_doc": "Dated facts for the TJX retrospectives (retro/README.md, 'TJX'). Generated by retro/generators/tjx/gen_tjx.py from the company's filings; do not edit by hand.",
       "ticker": "TJX", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][3:]))), "rule_t": RT, "history_vintages": V, "prints": PR,
       "guides": GUIDES, "dividends": DIV, "events": [], "company_names": []}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_tjx.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for k, r in RT.items():
    if k != "_doc":
        print(k, list(r["values"].values()), r["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["release_time"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_reported"], p["diluted_shares_m"], p["cash_b"], p["dividend_q"], p["volumes"])
    if "fy_actual" in p:
        print("   ", p["fy_actual"], p.get("restates"))
for g in GUIDES:
    print(g["fy"], g["published"], g["doc"], {k: x for k, x in g.items() if k.endswith("guide") or k.endswith("words")})
for v in V:
    print({k: x for k, x in v.items() if k not in ("why", "eps_sources")})
print(DIV)
