#!/usr/bin/env python3
"""Generate retro/facts/DUK.json (2008-2009) from Duke Energy Corporation's own filings (edgar.py's converted rows).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its own
filing, every growth rate, margin, tax rate and rule-T value is computed here, and a verbatim checklist is written for
retro/tools/verbatim.py. Only filings accepted on or before 2009-12-31 are read (the last one is the 8-K of 2009-12-11). Run (the
downloads, CIK 1326160, the registrant formerly named Duke Energy Holding Corp.):

    edgar.py index 1326160 <dir>
    edgar.py fetch 1326160 <dir> --from 2006-01-01 --to 2010-03-31 --forms 10-K 10-Q 10-K/A
    edgar.py fetch 1326160 <dir> --from 2006-01-01 --to 2010-03-31 --forms 8-K 8-K/A --acc <every 8-K with Item 2.02, 7.01 or 8.01>
    edgar.py fetch 1326160 <dir> --from 2006-01-01 --to 2007-02-01 --forms 8-K --acc 0001104659-07-001326 0001193125-06-254489
    python3 -I retro/generators/duk/gen_duk.py --filings <dir> [--out retro/facts/DUK.json] [--checklist <dir>/checklist_duk.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_duk.json

What the sheet holds (retro/README.md, "DUK"): three history vintages (the 8-K of 2007-10-01 recasting the FY2006 10-K for the Spectra
Energy spin-off, a vintage of its own; the FY2007 and FY2008 10-Ks), each year's EPS from the latest filing that reports it (the
company's ongoing EPS where every item it excludes is a one-off: 2006 and 2007; GAAP diluted EPS from continuing operations otherwise:
2004-2005, which no filing prints an ongoing figure for on the Spectra-free basis, and 2008, whose adjusted figure also removes the
mark-to-market of Commercial Power's economic hedges, a recurring mark), FY2003 a loss that takes the years before it; the ten earnings
releases from Q2 2007 to Q3 2009 (each a print, the Q4 ones with their full year until the 10-K; the 8-K of 2008-02-22 revising Q4
2007); the employee incentive EPS targets (each a point, with the date from which a filing states that its basis removes the marks); the
dividends; the Spectra Energy distribution; the listing; the successor-issuer text; and rule T on the recast 8-K's Spectra-free years.
Extending it (2010 on): a gen_duk_1013.py that reads this sheet, asserts every earlier fact unchanged and appends the later vintages and
prints (the FANG, TRGP, PYPL, MRNA and ETR pattern).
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
_ap.add_argument("--filings", required=True, help="folder edgar.py wrote (allrows.json, tenk/, tenq/, eightk/); keep it outside the repo")
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/DUK.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_duk.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1326160
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}
COMPANY = "Duke Energy Corporation"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "tenq", "eightk", "other") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").replace("%", "").strip()
    if c in ("--", "—", "-", "", "- -", "---"):
        return 0.0
    neg = c.startswith("(") and c.endswith(")")
    v = float(c.strip("()").strip())
    return -v if neg else v


FOOT = re.compile(r"\s*\([a-z]\)(\s*\([a-z]\))*$")      # a footnote mark after a label: 'Other EBIT (a)', 'Commercial Power(e)'


def label_of(cell):
    return FOOT.sub("", cell.strip()).strip()


def row(p, labels, start=0, cols=None, stop=None):
    """The first row from line `start` whose first cell (footnote marks dropped) is one of `labels`, as numbers; on the checklist."""
    labels = [labels] if isinstance(labels, str) else labels
    for x in lines(p)[start:stop]:
        cells = [c.strip() for c in x.split("|")]
        if label_of(cells[0]) in labels and len(cells) > 1:
            vals = [num(c) for c in cells[1:] if c.strip()]
            assert cols is None or len(vals) == cols, (p, labels, vals)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels, start))


def find(p, exact, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x == exact][nth]


def findp(p, prefix, start=0, nth=0):
    return [i for i, x in enumerate(lines(p)) if i >= start and x.startswith(prefix)][nth]


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})", when


def url(acc, p):
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", "")
    return f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{doc}"


def source(sid, acc, p, title, supports):
    day, filed, _ = published(acc)
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url(acc, p), "supports": supports}
    return day


pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
pct2 = lambda a, b: round((b / a - 1) * 100, 2)


# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
RECAST = ("0001193125-07-210960", "EX-99.1__dex991.rows.txt")
TENK = {2007: ("0001193125-08-043884", "10-K__d10k.rows.txt"), 2008: ("0001193125-09-041096", "10-K__d10k.rows.txt")}
TENK06 = ("0001193125-07-044568", "10-K__d10k.rows.txt")
P_RC = path(*RECAST)
P_RC8 = path(RECAST[0], "8-K__d8k.rows.txt")
P_K = {fy: path(*v) for fy, v in TENK.items()}
P_K06 = path(*TENK06)
source("DK1", RECAST[0], P_RC, "Duke Energy Corporation 8-K of 2007-10-01 (Item 8.01, exhibit 99.1): the FY2006 10-K's Items 6, 7, 7A and 8 "
       "recast for the Spectra Energy spin-off and the Bolivia disposition",
       "five-year selected data 2002-2006 and the 2004-2006 statements on the Spectra-free basis, the segment tables, Item 7's business words")
source("DK2", TENK[2007][0], P_K[2007], "Duke Energy Corporation FY2007 Form 10-K",
       "five-year selected data 2003-2007, the statements of operations and cash flows, the segment tables, Item 1 and Item 1A")
source("DK3", TENK[2008][0], P_K[2008], "Duke Energy Corporation FY2008 Form 10-K",
       "five-year selected data 2004-2008, the statements of operations and cash flows, the segment tables, Item 1 and Item 1A")
source("DK4", TENK06[0], P_K06, "Duke Energy Corporation FY2006 Form 10-K",
       "the April 2006 merger structure (Duke Energy Holding Corp. as the parent, one share for each Old Duke Energy share), the listing")

# the earnings releases (8-K Item 2.02, exhibit 99.1): (fy, q) -> accession
RELEASES = [((2007, 2), "0001193125-07-172937"), ((2007, 3), "0001193125-07-233238"), ((2007, 4), "0001193125-08-019832"),
            ((2008, 1), "0001193125-08-099972"), ((2008, 2), "0001193125-08-165789"), ((2008, 3), "0001193125-08-225076"),
            ((2008, 4), "0001193125-09-019402"), ((2009, 1), "0001193125-09-098761"), ((2009, 2), "0001193125-09-162949"),
            ((2009, 3), "0001193125-09-218154")]
REL_ID = {k: f"DK{5 + i}" for i, (k, _) in enumerate(RELEASES)}          # DK5 (Q2 2007) .. DK14 (Q3 2009)
REL_P = {}
for (fy, q), acc in RELEASES:
    p = path(acc, "EX-99.1__dex991.rows.txt")
    REL_P[(fy, q)] = p
    source(REL_ID[(fy, q)], acc, p, f"Duke Energy Q{q} {fy} earnings release (8-K Item 2.02, exhibit 99.1)",
           f"Q{q} {fy} quarterly highlights (revenue, segment EBIT, GWh sales, EPS, shares, dividends) and the reconciliation of reported "
           f"to {'ongoing' if fy == 2007 else 'adjusted'} earnings" + (", the full year" if q == 4 else ""))
REV8K = "0001104659-08-012424"
P_REV = path(REV8K, "EX-99.1__a08-6427_1ex99d1.rows.txt")
P_REV8 = path(REV8K, "8-K__a08-6427_18k.rows.txt")
P_REV2 = path(REV8K, "EX-99.2__a08-6427_1ex99d2.rows.txt")
source("DK15", REV8K, P_REV8, "Duke Energy 8-K of 2008-02-22 (Item 2.02, exhibits 99.1 and 99.2): the fourth quarter and full year 2007 "
       "results revised", "the revised Q4 2007 and FY2007 reported and ongoing diluted EPS and their reconciliations")
DIST8K = "0001104659-06-080687"
P_DIST = path(DIST8K, "8-K__a06-25402_18k.rows.txt")
source("DK16", DIST8K, P_DIST, "Duke Energy 8-K of 2006-12-11 (Item 8.01): the Spectra Energy distribution approved",
       "the distribution of one-half share of Spectra Energy common stock for each Duke Energy share, record date 2006-12-18")
Q406 = "0001193125-07-020827"
P_Q406 = path(Q406, "EX-99.1__dex991.rows.txt")
source("DK17", Q406, P_Q406, "Duke Energy Q4 2006 earnings release (8-K Item 2.02, exhibit 99.1)",
       "the 2007 employee incentive target of $1.15 per share on an ongoing diluted basis")
INC8K = "0001104659-08-007651"
P_INC = path(INC8K, "8-K__a08-4872_18k.rows.txt")
Q_INC = quote(P_INC, "The company’s 2008 employee ongoing EPS incentive target is $1.27.")      # adds nothing: no source in the sheet


# ── the history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def selected(p, fy):
    """Item 6's five-year selected data: {year: {rev_m, pt_m, tax_m, inc_m, eps, shares}} (diluted EPS from continuing operations)."""
    s = [i for i, x in enumerate(lines(p)) if x == "Item 6. Selected Financial Data.(a)"][-1]
    yrs_line = lines(p)[s + 1]
    yrs = [int(y) for y in re.findall(r"\b(\d{4})(?:\(c\))?", yrs_line)][:5]
    assert yrs == list(range(fy, fy - 5, -1)), (fy, yrs_line)
    CHECK.setdefault(p, []).append(yrs_line)
    rev = row(p, ["Operating revenues", "Total operating revenues"], s, 5, s + 12)
    pt = row(p, ["Earnings (loss) from continuing operations before income taxes", "Income (loss) from continuing operations before income taxes",
                 "Income from continuing operations before income taxes"], s, 5, s + 14)
    tax = row(p, ["Income tax expense (benefit) from continuing operations", "Income tax expense from continuing operations"], s, 5, s + 15)
    inc = row(p, ["Income (loss) from continuing operations", "Income from continuing operations"], s, 5, s + 16)
    sh = row(p, "Weighted average—diluted", s, 5, s + 30)
    k = findp(p, "Earnings (loss) per share (from continuing operations)", s) if any(
        x.startswith("Earnings (loss) per share (from continuing operations)") for x in lines(p)[s:s + 34]) else \
        findp(p, "Earnings per share (from continuing operations)", s)
    assert k < s + 34, (fy, k)
    eps = row(p, "Diluted", k, 5, k + 3)
    div = row(p, "Dividends per share", s, 5, s + 50)
    return {y: {"rev_m": rev[j], "pt_m": pt[j], "tax_m": tax[j], "inc_m": inc[j], "eps": eps[j], "shares": sh[j], "div": div[j]}
            for j, y in enumerate(yrs)}


SEL = {2006: selected(P_RC, 2006), 2007: selected(P_K[2007], 2007), 2008: selected(P_K[2008], 2008)}
assert SEL[2006][2003]["eps"] == -0.46 and SEL[2007][2003]["eps"] == -0.44 and SEL[2006][2006]["eps"] == 0.91
assert [SEL[2008][y]["eps"] for y in (2004, 2005, 2006, 2007, 2008)] == [0.64, 0.92, 0.91, 1.20, 1.01]


def segblock(p, year, nth=0):
    """The segment note's block for one year: {segment: (unaffiliated revenues, segment EBIT)} and the consolidated total."""
    s = [i for i, x in enumerate(lines(p)) if x.replace(" ", "") == f"YearEndedDecember31,{year}"
         and lines(p)[i + 1].startswith("U.S. Franchised Electric and Gas | ") and lines(p)[i + 1].count("|") == 7][nth]
    out = {}
    for x in lines(p)[s + 1:s + 16]:
        c = [y.strip() for y in x.split("|")]
        if x.startswith("Year Ended") or x.startswith("Table of Contents"):
            break
        if len(c) >= 5:
            out[label_of(c[0])] = (num(c[1]), num(c[4]))
            CHECK.setdefault(p, []).append(x)
    assert "U.S. Franchised Electric and Gas" in out and "Total consolidated" in out, (p, year, out)
    return out


SEG = {2006: {y: segblock(P_RC, y) for y in (2006, 2005)}, 2007: {y: segblock(P_K[2007], y) for y in (2007, 2006)},
       2008: {y: segblock(P_K[2008], y) for y in (2008, 2007)}}
SEG04 = segblock(P_RC, 2004)
for fy in SEG:
    for y, b in SEG[fy].items():
        assert b["Total consolidated"] == (SEL[fy][y]["rev_m"], SEL[fy][y]["pt_m"]), (fy, y, b["Total consolidated"])


def usfeg_table(p, fy):
    """Item 7's U.S. Franchised Electric and Gas table: EBIT and Duke Energy Carolinas GWh sales for fy, fy-1 (and fy-2)."""
    s = findp(p, "Duke Energy Carolinas GWh sales") if any(x.startswith("Duke Energy Carolinas GWh sales") for x in lines(p)) else \
        findp(p, "Duke Energy Carolinas’ GWh sales")
    e = row(p, "EBIT", s - 1, 5, s)
    g = row(p, [label_of(lines(p)[s].split("|")[0]), "Duke Energy Carolinas GWh sales(a)", "Duke Energy Carolinas’ GWh sales(a)"], s, 5, s + 1)
    return {"ebit": {fy: e[0], fy - 1: e[1], fy - 2: e[3]}, "gwh": {fy: g[0], fy - 1: g[1], fy - 2: g[3]}}


UT = {2006: usfeg_table(P_RC, 2006), 2007: usfeg_table(P_K[2007], 2007), 2008: usfeg_table(P_K[2008], 2008)}
assert UT[2006]["ebit"] == {2006: 1811, 2005: 1495, 2004: 1467} and UT[2006]["gwh"][2004] == 82708


def cashflow(p, fy):
    v = {"ocf": row(p, "Net cash provided by operating activities", 0, 3)[0], "capex": -row(p, "Capital expenditures", 0, 3)[0],
         "div": -row(p, "Dividends paid", 0, 3)[0], "cash": row(p, "Cash and cash equivalents at end of period", 0, 3)[0],
         "rep": -row(p, "Repurchase of common shares", 0, 3)[0]}
    return v


CF = {fy: cashflow(p, fy) for fy, p in ((2006, P_RC), (2007, P_K[2007]), (2008, P_K[2008]))}

Q_BIZ = {2006: quote(P_RC, "Duke Energy Corporation (collectively with its subsidiaries, Duke Energy), is an energy company located in the Americas."),
         2007: quote(P_K[2007], "Duke Energy Corporation (collectively with its subsidiaries, Duke Energy) is an energy company located in the Americas that provides its services through the business units described below."),
         2008: quote(P_K[2008], "Duke Energy Corporation (collectively with its subsidiaries, Duke Energy) is an energy company located primarily in the Americas that provides its services through the business units described below.")}
Q_CYC = "Duke Energy’s business model provides diversification between stable, less cyclical businesses like U.S. Franchised Electric and Gas, and the traditionally higher-growth and more cyclical energy businesses like Commercial Power and International Energy."
for p in (P_RC, P_K[2007]):
    quote(p, Q_CYC)
assert "less cyclical businesses" not in " ".join(lines(P_K[2008])), "the FY2008 10-K drops the sentence"
Q_SEAS = "U.S. Franchised Electric and Gas’ costs and revenues are influenced by seasonal patterns."
for p in (P_K[2007], P_K[2008]):
    quote(p, Q_SEAS)
Q_CYC08 = [norm(m) for m in re.findall(r"[^.]*cyclical[^.]*\.", " ".join(lines(P_K[2008])))]
Q_GHG = {2006: quote(P_RC, "Congress recently discussed various proposals to reduce or cap carbon dioxide and other greenhouse gas emissions."),
         2007: quote(P_K[2007], "There is growing consensus that some form of regulation will be forthcoming at the federal level with respect to greenhouse gas emissions (including carbon dioxide (CO2)) and such regulation could result in the creation of substantial additional costs in the form of taxes or emission allowances."),
         2008: quote(P_K[2008], "There is growing consensus that some form of regulation will be forthcoming at the federal level with respect to greenhouse gas emissions (including carbon dioxide (CO2)) and such regulation could result in the creation of substantial additional costs in the form of taxes or emission allowances.")}
Q_SUCC = quote(P_K06, "Additionally, each share of common stock of Old Duke Energy was converted into one share of Duke Energy common stock. Old Duke Energy is the predecessor of Duke Energy for purposes of U.S. securities regulations governing financial statement filing.")
Q_HC = quote(P_K06, "On April 3, 2006, in accordance with their previously announced merger agreement, Old Duke Energy and Cinergy merged into wholly-owned subsidiaries of Duke Energy HC, resulting in Duke Energy HC becoming the parent entity.")
Q_RECAST = quote(P_RC8, "This Current Report on Form 8-K is being filed to recast Duke Energy Corporation’s (Duke Energy) previously issued consolidated financial statements as presented in Duke Energy’s Form 10-K for the year ended December 31, 2006 as a result of the following:")
Q_RECAST2 = quote(P_RC8, "As a result of the spin-off, results of operations of the natural gas businesses have been reflected as a component of discontinued operations for all periods presented.")
Q_LIST = quote(P_K[2007], "Duke Energy’s common stock is listed for trading on the New York Stock Exchange (ticker symbol DUK).")
Q_2004 = quote(P_RC, "The loss in 2004 was due primarily to pre-tax losses on the sale of the Southeast Plants (approximately $360 million) at Commercial Power and the termination and sale of Duke Energy Trading and Marketing, LLC (DETM) contracts ($65 million) in Other.")
Q_2006G = quote(P_RC, "The gain in 2006 was due primarily to the pre-tax gains resulting from the sale of an effective 50% interest in Crescent, creating a joint venture between Duke Energy and MSREF (approximately $250 million), partially offset by Commercial Power’s losses on sales of emission allowances (approximately $29 million).")
Q_DIST = quote(P_DIST, "Duke Energy will distribute one-half share of Spectra Energy common stock for each share of Duke Energy common stock held by Duke Energy shareholders of record as of the close of business on December 18, 2006, the record date of the Distribution.")
BUSINESS = ("U.S. Franchised Electric and Gas (regulated electric utilities in the Carolinas, Indiana, Ohio and Kentucky; gas distribution in "
            "Ohio and Kentucky), Commercial Power (Midwest non-regulated generation), International Energy (Latin American generation) and a "
            "50% interest in the Crescent real estate joint venture")
FY_ENDS = lambda y0, y1: {str(y): f"{y}-12-31" for y in range(y0, y1 + 1)}

# ── the releases: quarterly highlights and the reconciliations ──────────────────────────────────────────────────────────────────
MONTH = {1: "March", 2: "June", 3: "September", 4: "December"}


def recon(p, fy, q, kind):
    """The reconciliation table '<Month> <fy> Quarter-to-date' (kind 'qtd'; for Q1 the Year-to-date table is the quarter) or the
    Year-to-date table (kind 'ytd'): its diluted EPS (the company's measure), whether its columns name the mark-to-market of economic
    hedges, and its special items' names."""
    titles = ([f"{MONTH[q]} {fy} Quarter-to-date", f"{MONTH[q]} {fy} Quarter-to-Date"] if kind == "qtd" and q != 1 else
              [f"{MONTH[q]} {fy} Year-to-date", f"{MONTH[q]} {fy} Year-to-Date"])
    s = next(i for i, x in enumerate(lines(p)) if x in titles)
    CHECK.setdefault(p, []).append(lines(p)[s])
    e = findp(p, "SEGMENT EARNINGS BEFORE INTEREST AND TAXES", s)
    hdr = " ".join(lines(p)[s + 1:e])
    eps = row(p, ["EARNINGS PER SHARE, DILUTED", "EARNINGS PER SHARE ATTRIBUTABLE TO DUKE ENERGY CORPORATION, DILUTED", "EPS ATTRIBUTABLE TO DUKE ENERGY CORPORATION, DILUTED"], s, None, s + 40)[0]
    mtm = "Mark-to-Market" in hdr
    return eps, mtm, hdr


def hl(p, fy, q):
    """Quarterly highlights: the quarter and its year-ago quarter (and the year to date)."""
    s = find(p, "QUARTERLY HIGHLIGHTS")
    n = 2 if q == 1 else 4
    k = findp(p, "COMMON STOCK DATA", s)
    eps = row(p, "Diluted", k, n, k + 4)
    sh = row(p, "Diluted", findp(p, "Weighted-Average Shares Outstanding", s), n)
    dv = row(p, "Dividends Per Share", s, n)
    i = find(p, "INCOME", s)
    rev = row(p, "Operating Revenues", i, n, i + 2)
    seg = row(p, "Total Reportable Segment EBIT", i, n, i + 3)
    oth = row(p, ["Other EBIT"], i, n, i + 4)
    ie = row(p, "Interest Expense", i, n, i + 5)
    ii = row(p, "Interest Income and Other", i, n, i + 6)
    ni = row(p, ["Net Income Attributable to Duke Energy Corporation", "Net Income"], i, n, i + 12) if fy == 2009 else row(p, "Net Income", i, n, i + 10)
    u = find(p, "U.S. FRANCHISED ELECTRIC AND GAS (a)" if fy == 2007 else "U.S. FRANCHISED ELECTRIC AND GAS", s)
    ue = row(p, "EBIT", u, n, u + 8)
    gw = row(p, "Duke Energy Carolinas GWh sales", u, n, u + 9)
    pt = [seg[j] + oth[j] + ie[j] + ii[j] for j in range(n)]
    return {"eps": eps, "sh": sh, "div": dv, "rev": rev, "pt": pt, "ni": ni, "ue": ue, "gw": gw}


NEXT = {(2007, 2): "Q3 2007 print (early November)", (2007, 3): "Q4 2007 print (early February)", (2007, 4): "Q1 2008 print (early May)",
        (2008, 1): "Q2 2008 print (early August)", (2008, 2): "Q3 2008 print (early November)", (2008, 3): "Q4 2008 print (early February)",
        (2008, 4): "Q1 2009 print (early May)", (2009, 1): "Q2 2009 print (early August)", (2009, 2): "Q3 2009 print (late October or early November)",
        (2009, 3): "Q4 2009 print (February)"}
Q_W07_EARLY = quote(REL_P[(2007, 3)], "Company expects year-end EPS to be well above the 2007 employee ongoing diluted incentive target of $1.15.")
Q_W08_EARLY = quote(REL_P[(2008, 3)], "Although we don’t believe we will be able to achieve our 2008 employee incentive target of $1.27 of adjusted diluted earnings per share by year’")
PRINTS, HL = [], {}
for (fy, q), acc in RELEASES:
    p = REL_P[(fy, q)]
    sid = REL_ID[(fy, q)]
    day, filed, when = published(acc)
    assert when == "before the open", (fy, q, filed)
    h = hl(p, fy, q)
    HL[(fy, q)] = h
    e_now, m_now, hdr_now = recon(p, fy, q, "qtd")
    e_pri, m_pri, hdr_pri = recon(p, fy - 1, q, "qtd")
    measure = "adjusted" if fy >= 2008 else "ongoing"
    assert (m_now and m_pri) == (fy >= 2008) and (m_now or m_pri) == (fy >= 2008), (fy, q, "the measure's mark-to-market column")
    basis = "as-reported" if measure == "adjusted" else "ongoing"
    eq, eqp = (h["eps"][0], h["eps"][1]) if basis == "as-reported" else (e_now, e_pri)
    rev, revp = h["rev"][0], h["rev"][1]
    m, m0 = h["pt"][0] / rev * 100, h["pt"][1] / revp * 100
    if basis == "as-reported":
        note = (f"reported diluted EPS from continuing operations ${eq:.2f} vs ${eqp:.2f} (the release's highlights); the release's "
                f"adjusted ${e_now:.2f} vs ${e_pri:.2f} also removes the mark-to-market of Commercial Power's economic hedges, a recurring "
                f"mark, so the reported figure stands")
    else:
        note = (f"ongoing diluted EPS ${eq:.2f} vs ${eqp:.2f} (the release's reconciliation: special items and discontinued operations "
                f"excluded, each a one-off); reported from continuing operations ${h['eps'][0]:.2f} vs ${h['eps'][1]:.2f}")
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": day, "filed": filed, "release_time": when, "release": day, "source": sid,
          "raw": {"rev_m": rev, "rev_prior_m": revp, "usfeg_m": h["ue"][0], "usfeg_prior_m": h["ue"][1], "gwh": h["gw"][0],
                  "gwh_prior": h["gw"][1], "pt_m": h["pt"][0], "pt_prior_m": h["pt"][1], "ni_m": h["ni"][0], "ni_prior_m": h["ni"][1]},
          "sales_b": round(rev / 1000, 3), "sales_pct": pct(revp, rev), "usfeg_pct": pct(h["ue"][1], h["ue"][0]),
          "gwh_pct": pct(h["gw"][1], h["gw"][0]), "margin": round(m, 2), "margin_prior": round(m0, 2), "margin_bp": round((m - m0) * 100, 1),
          "eps_q": eq, "eps_q_prior": eqp, "eps_pct": pct(eqp, eq), "eps_basis": basis, "eps_gaap": h["eps"][0], "eps_gaap_prior": h["eps"][1],
          "eps_op": e_now, "eps_op_prior": e_pri, "op_measure": measure,
          "diluted_shares_m": h["sh"][0], "next_print": NEXT[(fy, q)], "eps_note": note}
    if (fy, q) == (2007, 3):
        pr["eps_note"] += f"; the release's words on the 2007 target (the last numeric figure stands): '{Q_W07_EARLY}'"
    if (fy, q) == (2008, 3):
        pr["eps_note"] += f"; the release's words on the 2008 target: '{Q_W08_EARLY}...'"
    PRINTS.append(pr)

# ── the Q4 prints' full years, the restatement of FY2006 and the 8-K revision of Q4 2007 ────────────────────────────────────────
e07, _, hdr07 = recon(REL_P[(2007, 4)], 2007, 4, "ytd")
e06, _, hdr06 = recon(REL_P[(2007, 4)], 2006, 4, "ytd")
assert (e07, e06) == (1.25, 0.99), (e07, e06)
ITEMS06 = quote(REL_P[(2007, 4)], "OngoingEarnings | SettlementReserves | Gain onSale ofInterest inCrescent | Impairmentof CampecheInvestment | Costs toAchieve,CinergyMerger | TaxAdjustments | DiscontinuedOperations | TotalAdjustments | ReportedEarnings")
ITEMS07 = quote(REL_P[(2007, 4)], "OngoingEarnings | ConvertibleDebtCosts, GasSpin-off | Costs toAchieve,CinergyMerger | ITSeveranceCosts | SettlementReserveAdjustment | DiscontinuedOperations | TotalAdjustments | ReportedEarnings")
e08, m08, hdr08 = recon(REL_P[(2008, 4)], 2008, 4, "ytd")
assert e08 == 1.21 and m08
ITEMS08 = quote(REL_P[(2008, 4)], "AdjustedEarnings | Costs toAchieve,CinergyMerger | CrescentProjectImpairments | EmissionAllowancesImpairment | Economic Hedges(Mark-to-Market) * | DiscontinuedOperations/ExtraordinaryItems | TotalAdjustments | ReportedEarnings")
NI08 = row(REL_P[(2008, 4)], "Net Income", find(REL_P[(2008, 4)], "December 2008 Year-to-Date"), 8)
assert NI08[1:4] == [-27, -131, -52], NI08
Q_MTM = quote(REL_P[(2008, 1)], "Starting in the first quarter 2008, Duke Energy has begun presenting adjusted earnings, which excludes the impacts of special items and discontinued operations, as well as the mark-to-market impacts of economic hedges in the Commercial Power segment.")
Q_MTM_Q4 = quote(REL_P[(2008, 4)], "Starting in the first-quarter 2008, Duke Energy began presenting adjusted earnings, which excludes the impacts of special items, extraordinary items, discontinued operations, as well as the mark-to-market impacts of economic hedges in the Commercial Power segment.")
Q_MTM_DEF = quote(REL_P[(2008, 4)], "Represents the mark-to-market impact of derivative contracts in the non-native portfolio, which is recognized in earnings immediately as such derivative contracts do not qualify for hedge accounting, used in Duke Energy’s hedging of a portion of the economic value of its generation assets in the Commercial Power segment.")

for pr in PRINTS:
    fy, q = pr["fy"], pr["q"]
    if q != 4:
        continue
    h = HL[(fy, q)]
    rev, revp = h["rev"][2], h["rev"][3]
    m = h["pt"][2] / rev * 100
    if fy == 2007:
        a = {"fy": 2007, "fy_label": "FY07", "eps_normalized": e07, "eps_basis": "ongoing",
             "normalization_note": (f"FY07 ongoing diluted EPS $1.25 from the Q4 2007 release ({pr['source']}; reported from continuing "
                                    f"operations ${h['eps'][2]:.2f}): its special items, the convertible debt costs of the gas spin-off, the "
                                    "costs to achieve the Cinergy merger, IT severance and a settlement reserve adjustment, and discontinued "
                                    "operations are one-offs; FY06 restated to the release's ongoing $0.99 (reported from continuing operations "
                                    "$0.91: the settlement reserves, the gain on the sale of an interest in Crescent, the Campeche impairment, the "
                                    "merger's costs to achieve and tax adjustments, each a one-off); the 10-K replaces them"),
             "restates": {"eps": {"2006": e06}}}
    else:
        a = {"fy": 2008, "fy_label": "FY08", "eps_normalized": h["eps"][2], "eps_basis": "as-reported",
             "normalization_note": (f"FY08 reported diluted EPS from continuing operations ${h['eps'][2]:.2f} from the Q4 2008 release "
                                    f"({pr['source']}): the release's adjusted $1.21 also removes the mark-to-market of Commercial Power's "
                                    "economic hedges ($48M after tax for the year), a recurring mark (the NEE, WMB and AEP reading of such marks), so the "
                                    "reported figure stands; its special items (the Cinergy merger's costs to achieve $27M, the Crescent project "
                                    "impairments $131M, an emission allowances impairment $52M) are far from the AAPL FY2002 test against $1,279M "
                                    "of income from continuing operations; the extraordinary item ($0.05) is outside it; the 10-K replaces it"),
             "restates": {}}
    a.update({"revenue_usd_b": round(rev / 1000, 3), "diluted_shares_m": h["sh"][2], "margin": round(m, 2),
              "margin_note": f"FY{fy % 100:02d} pre-tax margin {m:.2f}%: pre-tax income from continuing operations ${h['pt'][2]:,.0f}M "
                             f"(segment and Other EBIT less net interest, the release's highlights) on operating revenues ${rev:,.0f}M ({pr['source']})",
              "sales_growth": pct(revp, rev), "usfeg_pct": pct(h["ue"][3], h["ue"][2]), "usfeg_m": h["ue"][2], "gwh_pct": pct(h["gw"][3], h["gw"][2]),
              "carried_note": "the tax rate for the EPS check stays the vintage's: the release prints no tax note",
              "raw": {"rev_m": [revp, rev], "pt_m": h["pt"][2], "usfeg_m": [h["ue"][3], h["ue"][2]], "gwh": [h["gw"][3], h["gw"][2]]}})
    pr["fy_actual"] = a

# the 8-K of 2008-02-22: Q4 2007 and FY2007 revised (the Crescent deferral and a litigation settlement)
Q_REV = quote(P_REV8, "Duke Energy now anticipates reported diluted earnings per share (“EPS”) for the fourth quarter and full year 2007 to be $0.19 and $1.18, respectively, and ongoing diluted EPS for the fourth quarter and full year 2007 to be $0.25 and $1.24, respectively.")
rq = row(P_REV, "EARNINGS PER SHARE, DILUTED", find(P_REV, "December 2007 Quarter-to-Date"), 6)
ry = row(P_REV2, "EARNINGS PER SHARE, DILUTED", 0, None)
assert rq[0] == 0.25 and rq[-1] == 0.19 and ry[0] == 1.24 and ry[-1] == 1.18, (rq, ry)
rs = find(P_REV, "December 2007 Quarter-to-Date")
r_tot = row(P_REV, "Total reportable segment and Other EBIT", rs, None)[-1]
r_ie = row(P_REV, "Interest Expense", rs, None)[-1]
r_ii = row(P_REV, "Interest Income and Other", rs, None)[-1]
q407 = next(pr for pr in PRINTS if pr["quarter"] == "Q4 2007")
pt_rev = r_tot + r_ie + r_ii
m_rev = pt_rev / q407["raw"]["rev_m"] * 100
q407["revisions"] = [{"published": SOURCES["DK15"]["published"], "source": "DK15", "eps_q": rq[0], "eps_pct": pct(q407["eps_q_prior"], rq[0]),
                      "fy_eps": ry[0], "pt_m": pt_rev, "margin": round(m_rev, 2), "margin_bp": round((m_rev - q407["margin_prior"]) * 100, 1),
                      "note": "the settlement of an outstanding litigation proceeding and Crescent's deferral of gains on real estate sales to 2008: "
                              f"Q4 ongoing ${rq[0]:.2f}, reported ${rq[-1]:.2f}, FY2007 ongoing ${ry[0]:.2f}, reported ${ry[-1]:.2f}; Q4 pre-tax "
                              f"income ${pt_rev:,.0f}M (the exhibit's reported segment and Other EBIT less net interest)"}]

# ── the vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def groups(fy):
    b, b0 = SEG[fy][fy], SEG[fy][fy - 1]
    names = ["U.S. Franchised Electric and Gas", "Commercial Power", "International Energy", "Crescent"]
    out, tot, tot0 = [], b["Total consolidated"][0], b0["Total consolidated"][0]
    rest, rest0 = tot, tot0
    for n in names:
        a, a0 = b.get(n, (0, 0))[0], b0.get(n, (0, 0))[0]
        rest, rest0 = rest - a, rest0 - a0
        if a:
            out.append([n, round(a / 1000, 3), pct(a0, a) if a0 else None])
    out.append(["Other and eliminations", round(rest / 1000, 3), pct(rest0, rest) if rest0 > 0 and rest > 0 else None])
    return out


def vintage(fy, pub_src, eps, eps_src, excluded, norm_note, srcs):
    S_ = SEL[fy]
    yrs = sorted(S_)
    last = yrs[-1]
    rev = {str(y): round(S_[y]["rev_m"] / 1000, 3) for y in yrs}
    sh = {str(y): S_[y]["shares"] for y in yrs}
    m = S_[last]["pt_m"] / S_[last]["rev_m"] * 100
    cf = CF[fy]
    ue = UT[fy]
    why = (f"'{Q_BIZ[fy]}' ({pub_src}); "
           + (f"'{Q_CYC}' ({pub_src}), read as the franchise being the less cyclical business it names"
              if fy < 2008 else f"'{Q_SEAS}' ({pub_src}); no sentence of the FY2008 10-K calls a business of Duke's cyclical")
           + f"; the greenhouse gas words: '{Q_GHG[fy]}' ({pub_src})")
    return {"published": SOURCES[pub_src]["published"], "sources": srcs, "company": COMPANY, "exchange": "NYSE",
            "business_line": BUSINESS, "fy_label": f"FY{last % 100:02d}", "fiscal_year_ends": FY_ENDS(yrs[0], last),
            "eps_normalized": {str(y): v for y, v in eps.items()}, "eps_sources": {str(y): s for y, s in eps_src.items()},
            "eps_excluded": {str(y): t for y, t in excluded.items()}, "normalization": norm_note,
            "revenue_usd_b": rev, "revenue_sources": {k: pub_src for k in rev}, "diluted_shares_m": sh,
            "shares_note": f"weighted average diluted shares, Item 6 of {pub_src}",
            "prev_fy_margin": round(m, 2),
            "prev_fy_margin_note": f"FY{last % 100:02d} pre-tax margin {m:.2f}%: income from continuing operations before income taxes "
                                   f"${S_[last]['pt_m']:,.0f}M on operating revenues ${S_[last]['rev_m']:,.0f}M ({pub_src})",
            "check_pretax_margin": round(m, 2),
            "check_pretax_note": f"FY{last % 100:02d} income from continuing operations before income taxes ${S_[last]['pt_m']:,.0f}M on "
                                 f"${S_[last]['rev_m']:,.0f}M ({pub_src})",
            "tax_rate": round(S_[last]["tax_m"] / S_[last]["pt_m"], 3),
            "tax_note": f"FY{last % 100:02d} income tax expense ${S_[last]['tax_m']:,.0f}M on pre-tax ${S_[last]['pt_m']:,.0f}M ({pub_src})",
            "prev_fy_sales_growth": pct(S_[last - 1]["rev_m"], S_[last]["rev_m"]),
            "prev_fy_usfeg_m": ue["ebit"][last], "prev_fy_usfeg_pct": pct(ue["ebit"][last - 1], ue["ebit"][last]),
            "prev_fy_gwh_pct": pct(ue["gwh"][last - 1], ue["gwh"][last]),
            "dividend_annual": S_[last]["div"],
            "dividend_note": f"FY{last % 100:02d} dividends per share ${S_[last]['div']:.2f} (Item 6 of {pub_src})"
                             + (" — with Spectra Energy, before the spin-off" if fy == 2006 else ""),
            "cash_b": round(cf["cash"] / 1000, 3), "fcf_b": round((cf["ocf"] - cf["capex"]) / 1000, 3), "fcf_label": f"FY{last % 100:02d}",
            "fcf_note": f"net cash provided by operating activities ${cf['ocf']:,.0f}M less capital expenditures ${cf['capex']:,.0f}M ({pub_src})",
            "cash_return_text": f"repurchases of common shares ${cf['rep']:,.0f}M and dividends paid ${cf['div']:,.0f}M in {last} ({pub_src} cash flows)",
            "groups": groups(fy),
            "groups_basis": f"FY{last % 100:02d} unaffiliated revenues by segment ({pub_src}'s segment note; Other and eliminations the rest of the total)",
            "margin_signal_name": "Pre-tax margin", "why": why}


EXC03 = lambda src, e: (f"FY2003 excluded: diluted EPS from continuing operations ${e:.2f}, a loss on the Spectra-free basis ({src}; no filing "
                        "prints a figure excluding its one-offs on that basis), so it takes the years before it and the history and the "
                        "P/E window start with FY2004 (the MU and NEM rule; 2002's $0.87 goes with it)")
NORM0 = (f"EPS: GAAP diluted EPS from continuing operations on the Spectra-free basis of the recast (2004-2006; no filing yet prints an "
         f"ongoing figure for these years without the natural gas businesses): '{Q_RECAST2}' (DK1)")
V0 = vintage(2006, "DK1", {y: SEL[2006][y]["eps"] for y in (2004, 2005, 2006)}, {y: "DK1" for y in (2004, 2005, 2006)},
             {2003: EXC03("DK1", SEL[2006][2003]["eps"])}, NORM0, ["DK1"])
NORM1 = ("EPS: the company's ongoing diluted EPS where every item it excludes is a one-off (2006 $0.99 from the Q4 2007 release, DK7; 2007 "
         "$1.24 as the 8-K of 2008-02-22 revises it, DK15), GAAP diluted EPS from continuing operations otherwise (2004-2005, Spectra-free, "
         "no ongoing figure on that basis)")
V1 = vintage(2007, "DK2", {2004: SEL[2007][2004]["eps"], 2005: SEL[2007][2005]["eps"], 2006: e06, 2007: ry[0]},
             {2004: "DK2", 2005: "DK2", 2006: "DK7", 2007: "DK15"}, {2003: EXC03("DK2", SEL[2007][2003]["eps"])}, NORM1, ["DK2", "DK7", "DK15"])
NORM2 = (NORM1 + "; 2008 reported $1.01 from continuing operations (the adjusted $1.21 also removes the mark-to-market of Commercial "
         "Power's economic hedges, a recurring mark; DK3)")
V2 = vintage(2008, "DK3", {2004: SEL[2008][2004]["eps"], 2005: SEL[2008][2005]["eps"], 2006: e06, 2007: ry[0], 2008: SEL[2008][2008]["eps"]},
             {2004: "DK3", 2005: "DK3", 2006: "DK7", 2007: "DK15", 2008: "DK3"}, {2003: EXC03("DK2", SEL[2007][2003]["eps"])}, NORM2,
             ["DK3", "DK2", "DK7", "DK15"])
for v, fy in ((V0, 2006), (V1, 2007), (V2, 2008)):
    v["revenue_usd_b"] = {k: x for k, x in v["revenue_usd_b"].items() if int(k) >= 2004 or k == "2003"}
VINTAGES = [V0, V1, V2]

# the one-off tests on the years kept at GAAP (each listed item against the year's income from continuing operations)
TESTS = {"2004": {"items_pre_tax_m": 425, "income_continuing_m": SEL[2007][2004]["inc_m"], "quote": Q_2004, "source": "DK1",
                  "note": "the Southeast Plants loss (~$360M) and the DETM contracts ($65M), pre-tax, $425M against $618M of income from "
                          "continuing operations: under the AAPL FY2002 test even before tax, so FY2004 is kept at GAAP $0.64"},
         "2006": {"items_pre_tax_m": 250, "income_continuing_m": SEL[2006][2006]["inc_m"], "quote": Q_2006G, "source": "DK1",
                  "note": "the Crescent gain (~$250M pre-tax) against $1,083M of income: far from the mirror test (FY2006 is the ongoing $0.99 "
                          "from the Q4 2007 release, which removes it)"},
         "2008": {"items_after_tax_m": -sum(NI08[1:4]), "income_continuing_m": SEL[2008][2008]["inc_m"], "quote": ITEMS08, "source": "DK11",
                  "note": "the Q4 2008 release's special items for 2008 after tax ($27M, $131M, $52M = $210M) against $1,279M: FY2008 kept at GAAP"}}

# ── guides: the employee incentive EPS targets (points), and the date from which a filing states that the measure removes the marks ──
Q_T07 = quote(P_Q406, "Our overriding focus in 2007 is on achieving our employee incentive target of $1.15 per share on an ongoing diluted basis, which reflects the spinoff of Spectra Energy.")
Q_T08 = quote(REL_P[(2007, 4)], "Company sets 2008 employee incentive target at $1.27, based on ongoing diluted earnings per share")
Q_T09 = quote(REL_P[(2008, 4)], "Company sets 2009 employee incentive target of $1.20, based on adjusted diluted EPS")
GUIDES = [
    {"fy": 2007, "published": SOURCES["DK17"]["published"], "source": "DK17", "doc": "the Q4 2006 release", "eps_lo": 1.15, "eps_hi": 1.15,
     "display": f"'{Q_T07}'", "basis": "ongoing diluted EPS (special items and discontinued operations excluded)"},
    {"fy": 2008, "published": SOURCES["DK7"]["published"], "source": "DK7", "doc": "the Q4 2007 release", "eps_lo": 1.27, "eps_hi": 1.27,
     "display": f"'{Q_T08}'", "basis": "ongoing diluted EPS as the release defines it"},
    {"fy": 2009, "published": SOURCES["DK11"]["published"], "source": "DK11", "doc": "the Q4 2008 release", "eps_lo": 1.20, "eps_hi": 1.20,
     "display": f"'{Q_T09}'", "basis": "adjusted diluted EPS (the mark-to-market of Commercial Power's economic hedges excluded)"},
]
BASIS_STATEMENTS = [
    {"fy": 2008, "published": SOURCES["DK8"]["published"], "source": "DK8", "quote": Q_MTM,
     "note": "the Q1 2008 release states that the adjusted measure, the basis of the 2008 target from then on, also excludes the "
             "mark-to-market of Commercial Power's economic hedges, a recurring mark (the NEE, WMB and AEP reading of such marks), so the target is "
             "not the company's figure excluding only one-offs and no GAAP target is published; the last full year's EPS stands (the rollover "
             "rule, the D 2008 encoding)"},
    {"fy": 2009, "published": SOURCES["DK11"]["published"], "source": "DK11", "quote": Q_MTM_Q4,
     "note": "the 2009 target is set on adjusted diluted EPS, which also excludes the mark-to-market of Commercial Power's economic hedges "
             f"('{Q_MTM_DEF}'), a recurring mark; no GAAP target is published, so the last full year's EPS stands"},
]

# ── dividends: the release's quarterly 'Dividends Per Share', a single declaration in Q1 and Q4; a Q2 release's two declarations less
#    the Q1 rate (the June declaration of the higher rate); a Q3 release prints none ──
DIVIDENDS = []
prev_rate = None
q107 = 0.21          # the Q2 2007 release's year-to-date $0.64 less its quarter's $0.43 (the Q1 2007 declaration)
for pr in PRINTS:
    h = HL[(pr["fy"], pr["q"])]
    if pr["q"] == 3:
        continue
    if pr["q"] == 2:
        base = h["div"][2] - h["div"][0] if pr["fy"] == 2007 else prev_rate
        assert pr["fy"] != 2007 or round(base, 2) == q107
        rate = round(h["div"][0] - base, 4)
        note = (f"the {pr['quarter']} release's ${h['div'][0]:.2f} for the quarter is two declarations, the ${base:.2f} rate and the raised "
                f"${rate:.2f} ({pr['source']}): ${rate * 4:.2f} a year")
    else:
        rate = h["div"][0]
        note = f"the {pr['quarter']} release's dividends per share for the quarter ${rate:.2f} ({pr['source']}): ${rate * 4:.2f} a year"
    prev_rate = rate
    DIVIDENDS.append({"published": pr["published"], "source": pr["source"], "quarterly": rate, "note": note})

LISTINGS = [{"symbol": "DUK", "exchange": "NYSE", "published": SOURCES["DK4"]["published"], "effective": "1990-01-01", "source": "DK4",
             "note": f"'{Q_LIST}' (DK2); 'traded on the New York Stock Exchange under the symbol DUK' (each release)"}]
quote(REL_P[(2007, 4)], "Headquartered in Charlotte, N.C., Duke Energy is a Fortune 500 company traded on the New York Stock Exchange under the symbol DUK.")
DISTRIBUTIONS = [{"effective": "2007-01-03", "yahoo_factor": 1.7209, "published": SOURCES["DK16"]["published"], "source": "DK16",
                  "kind": "spin-off",
                  "note": (f"the spin-off of Spectra Energy Corp: '{Q_DIST}' (DK16); Yahoo's price series books it as a 10000:5811 split on "
                           "its effective date, the first day Duke traded without Spectra; it is not a split, so its factor is undone for the "
                           "days before it and prices stay as traded (the window's earlier days with Spectra, the SO Mirant, OKE ONE Gas and "
                           "WMB WPX reading); per-share facts are not restated")}]
SUCCESSOR = [{"published": SOURCES["DK4"]["published"], "source": "DK4", "effective": "2006-04-03",
              "note": (f"'{Q_HC}' '{Q_SUCC}' (DK4): the registrant (CIK 1326160, formerly Duke Energy Holding Corp.) is the successor "
                       "issuer of the old Duke Energy Corporation (CIK 30371, now Duke Energy Carolinas, LLC), one share for one, NYSE: DUK "
                       "unchanged, so the price series carries on and the old company's years in the recast and the 10-Ks count as Duke's own "
                       "(the VMC and MNST reading; text only)")}]

# ── rule T on the recast 8-K's Spectra-free years (the only filing on that basis published by 2008-01-04) ─────────────────────────
def rt_entry(unit, lower, raw, src, kind):
    if kind == "margin":
        vals = {y: round((b[0] / b[1] - a[0] / a[1]) * 10000, 1) for y, (a, b) in raw.items()}
    else:
        vals = {y: round((b / a - 1) * 100, 2) for y, (a, b) in raw.items()}
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    th = (r(worst + (worst - med)), r(worst), r(med), r(best))
    return {"unit": unit, "lower_is_better": lower, "values": {str(k): x for k, x in vals.items()},
            "value_sources": {str(k): src for k in vals}, "raw": {str(k): list(x) for k, x in raw.items()},
            "thresholds": dict(zip(("BEAR", "BASE", "BULL", "XBULL"), th))}


S6 = SEL[2006]
RULE_T = {
    "usfeg": rt_entry(1, False, {y: (UT[2006]["ebit"][y - 1], UT[2006]["ebit"][y]) for y in (2005, 2006)}, "DK1", "pct"),
    "gwh": rt_entry(1, False, {y: (UT[2006]["gwh"][y - 1], UT[2006]["gwh"][y]) for y in (2005, 2006)}, "DK1", "pct"),
    "revenue": rt_entry(1, False, {y: (S6[y - 1]["rev_m"], S6[y]["rev_m"]) for y in (2005, 2006)}, "DK1", "pct"),
    "eps": rt_entry(1, False, {y: (S6[y - 1]["eps"], S6[y]["eps"]) for y in (2005, 2006)}, "DK1", "pct"),
    "margin": rt_entry(10, False, {y: ((S6[y - 1]["pt_m"], S6[y - 1]["rev_m"]), (S6[y]["pt_m"], S6[y]["rev_m"])) for y in (2005, 2006)},
                       "DK1", "margin"),
}
for k, v in RULE_T.items():
    v["note"] = {"usfeg": "U.S. Franchised Electric and Gas EBIT, the recast's segment table (2004-2006; the segment exists from Q2 2006, its "
                          "earlier years recast; Cinergy from 2006-04-03, a seam as published)",
                 "gwh": "Duke Energy Carolinas GWh sales, the recast's segment table (2004-2006)",
                 "revenue": "operating revenues, the recast's five-year selected data (2004-2006, the first vintage's history)",
                 "eps": "diluted EPS from continuing operations on the first vintage's history (2004-2006; 2003 a loss, excluded)",
                 "margin": "pre-tax margin (income from continuing operations before income taxes on operating revenues), the recast's "
                           "five-year selected data (2004-2006, the first vintage's history)"}[k]

facts = {
    "_doc": ("Duke Energy Corporation (NYSE: DUK, CIK 1326160) dated fact sheet for the 2008-2009 retrospectives, generated by "
             "retro/generators/duk/gen_duk.py from Duke's own filings: every figure carries its source and that source's publication date "
             "(EDGAR's acceptance time, converted to ET: after 16:00 the next trading day). Its 10-K is a combined filing with subsidiary "
             "registrants (Duke Energy Carolinas, Duke Energy Ohio, Duke Energy Indiana): only the parent's consolidated figures and per-share "
             "data are used (retro/README.md, 'DUK')."),
    "ticker": "DUK", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "history_vintages": VINTAGES, "prints": PRINTS, "guides": GUIDES, "basis_statements": BASIS_STATEMENTS, "dividends": DIVIDENDS,
    "events": [], "company_names": [], "splits": [], "listings": LISTINGS, "distributions": DISTRIBUTIONS, "successor_issuers": SUCCESSOR,
    "rule_t": RULE_T, "one_off_tests": TESTS,
    "special_items": {"2006": ITEMS06, "2007": ITEMS07, "2008": ITEMS08},
    "price_basis": ("Yahoo DUK, split-adjusted: Yahoo's 1-for-3 reverse split of 2012-07-03 follows every built date and is undone (x1/3), "
                    "and its 10000:5811 factor of 2007-01-03 is the Spectra Energy distribution, undone for the days before it (prices as "
                    "traded); the 2001 two-for-one split precedes every fact"),
}
out = A.out or os.path.join(REPO, "retro", "facts", "DUK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_duk.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(VINTAGES)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"checklist {ck}: {sum(len(set(v)) for v in CHECK.values())} strings")
for k, v in RULE_T.items():
    print(k, v["values"], v["thresholds"])
