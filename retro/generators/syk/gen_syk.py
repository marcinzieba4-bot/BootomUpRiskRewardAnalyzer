#!/usr/bin/env python3
"""Generate retro/facts/SYK.json (2008-2009) from Stryker Corporation's own filings (edgar.py's converted documents).

Every raw figure is read from its labelled row of a named table of its own filing (the converted '.rows.txt' of each HTML or text
document; the row text is kept in the fact and written to the verbatim checklist). Every rate, margin, change and rule-T value is
computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim
checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the
repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 310764 <dir>
    python3 retro/tools/edgar.py fetch 310764 <dir> --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 310764 <dir> --from 2006-10-01 --to 2010-01-27 --forms 8-K 10-Q 10-K 10-K/A

    python3 -I retro/generators/syk/gen_syk.py --filings <dir> [--out retro/facts/SYK.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_syk.json

(The fetch reaches 2010-01-27 only so the listing is complete; nothing accepted after 2009-12-31 is read.)

Later ranges extend this sheet: append their facts in a sibling generator that loads the JSON this one writes and asserts every earlier
fact unchanged (the gen_*_1013.py pattern of the other tickers).
"""
import argparse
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 310764
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("SYK")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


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


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def cells(line):
    """A converted row's cells, footnote markers ('(b)', '$1.34 (c)') dropped and '$ .10' joined."""
    out = []
    for c in line.split("|"):
        c = re.sub(r"\s*\([a-c]\)$", "", c.strip())
        c = re.sub(r"^\$\s+(?=[.\d(])", "$", c)
        if c or not out:
            out.append(c)
    return out


NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*[\d,]*\.?\d+\)?%?$|^[—–-]+%?$|^\$\s*-$")


def row(p, label, anchor=None, after=None, nth=1):
    """The nth row of a converted filing whose first cell matches `label` (a regex), at or after the first line matching `anchor`
    (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[1]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            seen += 1
            if seen == nth:
                CHECK.setdefault(p, []).append(lines[k])
                return [num(c) for c in cs[1:] if c], lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET or EDGAR's date-only 05:00 UTC counts as filed that day, before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1].endswith("T05:00:00.000Z") or (t.hour, t.minute) == (0, 0):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
margin = lambda gp, s: round(gp / s * 100, 2)

# ── sources: the 10-Ks ────────────────────────────────────────────────────────────────────────────────────────────────────────
TK = {  # fiscal year: id, accession, converted file pattern
    1997: ("SK1", "0000310764-98-000008", "EX-13__3.rows.txt"), 1998: ("SK2", "0000310764-99-000008", "EX-13__2.rows.txt"),
    1999: ("SK3", "0000310764-00-000019", "10-K405__1.rows.txt"), 2000: ("SK4", "0000310764-01-500006", "10-K405__syk10kuseme.rows.txt"),
    2001: ("SK5", "0000310764-02-000013", "10-K__syk10k01.rows.txt"), 2002: ("SK6", "0000310764-03-000008", "10-K__syk10k02.rows.txt"),
    2003: ("SK7", "0001239338-04-000002", "10-K__syk10k03.rows.txt"), 2004: ("SK8", "0000310764-05-000008", "10-K__syk10k04.rows.txt"),
    2005: ("SK9", "0000310764-06-000040", "10-K__syk10k05.rows.txt"), 2006: ("SK10", "0000310764-07-000062", "10-K__syk10k06.rows.txt"),
    2007: ("SK11", "0000310764-08-000047", "10-K__syk10k07.rows.txt"), 2008: ("SK12", "0000310764-09-000035", "10-K__syk10k08.rows.txt"),
}
TK_SUPPORTS = {
    1997: "rule T: 1996-1997 net sales change components (the FX effect)",
    1998: "rule T: 1997 and 1998 net sales change components (the FX effect)",
    1999: "the series' early history (read only: its 1999 discussion is truncated as filed)",
    2000: "rule T: 1999 net sales change components; 1996-2000 net sales, gross profit (before the inventory step-up) and 1996 diluted "
          "EPS; 1998-2000 diluted EPS excluding nonrecurring items; 2000 Orthopaedic Implants growth excluding foreign currency; the "
          "two-for-one split effective May 12, 2000",
    2001: "1997 diluted EPS, net sales and shares; 1999 EPS excluding nonrecurring charges; rule T: 2000 components, 2001 Orthopaedic "
          "Implants growth excluding foreign currency, 1997-1998 gross margin",
    2002: "1998 net sales and diluted shares; rule T: 2001 components and Orthopaedic Implants growth, 1998-1999 gross margin",
    2003: "1999 net sales and diluted shares; rule T: 2002 components and Orthopaedic Implants growth, 1999-2000 gross margin",
    2004: "2000 diluted EPS, net sales and shares (after the 2004 split); rule T: 2003 components and Orthopaedic Implants growth, "
          "2000-2001 gross margin; the two-for-one split effective May 14, 2004",
    2005: "2001 diluted EPS, net sales and shares; rule T: 2004 components and 2005 Orthopaedic Implants growth, 2001-2002 gross margin",
    2006: "history vintage FY2006 (2002-2006 restated for FASB Statement No. 123 (revised), adjusted EPS 2004-2006); rule T: 2005 and 2006 components, "
          "2006 Orthopaedic Implants growth, 2002-2006 gross margin; the listing",
    2007: "history vintage FY2007 (2003-2007 from continuing operations; adjusted EPS 2005-2007)",
    2008: "history vintage FY2008 (2004-2008 from continuing operations; adjusted EPS 2006-2008)",
}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"Stryker Corporation FY{y} {ROWS[acc][2]}", TK_SUPPORTS[y])

REL = {  # the earnings releases (8-K Item 2.02, exhibit 99)
    "Q4 2006": ("SK13", "0000310764-07-000005"), "Q1 2007": ("SK14", "0000310764-07-000071"), "Q2 2007": ("SK15", "0000310764-07-000084"),
    "Q3 2007": ("SK16", "0000310764-07-000107"), "Q4 2007": ("SK17", "0000310764-08-000007"), "Q1 2008": ("SK18", "0000310764-08-000054"),
    "Q2 2008": ("SK19", "0000310764-08-000066"), "Q3 2008": ("SK20", "0000310764-08-000092"), "Q4 2008": ("SK21", "0000310764-09-000014"),
    "Q1 2009": ("SK22", "0000310764-09-000043"), "Q2 2009": ("SK23", "0000310764-09-000064"), "Q3 2009": ("SK24", "0000310764-09-000089"),
}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Stryker Corporation 8-K (Item 2.02): {q} operating results, exhibit 99.1",
        f"{q} print: net sales, gross profit, constant-currency growth (total and Orthopaedic Implants), diluted EPS (adjusted where "
        f"reconciled), diluted shares, the outlook")
OTHER = {
    "SK25": ("0000310764-08-000112", "EX-99*.rows.txt", "8-K (Item 2.02) of December 19, 2008: 'Stryker Reduces 2008 Guidance', exhibit 99.1",
             "FY2008 guide: constant-currency net sales growth 9-10%, adjusted diluted EPS $2.82-2.84 (reported $2.77-2.79)"),
    "SK26": ("0000310764-09-000012", "EX-99*.rows.txt", "8-K (Item 2.02) of January 9, 2009: 'Stryker Updates Expected 2008 Results and "
             "Provides 2009 Outlook', exhibit 99.1", "FY2008 adjusted EPS range reconfirmed; FY2009 guide"),
    "SK27": ("0000310764-09-000094", "EX-99__sykex99ii.rows.txt", "8-K (Item 8.01) of December 3, 2009: share repurchase authorization and "
             "first quarterly dividend, exhibit 99.2", "the first quarterly dividend, $0.15 a share, declared"),
}
OP = {}
for sid, (acc, pat, title, sup) in OTHER.items():
    OP[sid] = path(acc, pat)
    src(sid, acc, f"Stryker Corporation {title}", sup)

# ── the splits (Yahoo's effective dates; the filings' own footnotes) ───────────────────────────────────────────────────────────
splits = [
    {"effective": "2000-05-15", "ratio": 2, "source": SID[2000],
     "quote": quote(D[2000], "(a) Adjusted for the two-for-one stock splits effective June 10, 1996 and May 12, 2000."),
     "note": "the filing's 'effective May 12, 2000'; Yahoo's split date 2000-05-15 is the first trading day on the new basis"},
    {"effective": "2004-05-17", "ratio": 2, "source": SID[2004],
     "quote": quote(D[2004], "(a) Adjusted for the two-for-one stock splits effective May 12, 2000 and May 14, 2004."),
     "note": "the filing's 'effective May 14, 2004'; Yahoo's split date 2004-05-17 is the first trading day on the new basis"},
]
listings = [{"published": SOURCES[SID[2006]]["published"], "exchange": "NYSE", "symbol": "SYK", "source": SID[2006],
             "quote": quote(D[2006], "The Company's Common Stock is traded on the New York Stock Exchange under the symbol SYK.")}]

# ── annual figures, each from the filing that reports it ─────────────────────────────────────────────────────────────────────
def item6(y, anchor="SELECTED FINANCIAL DATA"):
    """Item 6's summary of operations of the FY y 10-K: {year: {sales, cogs_before_stepup, gp, pretax, tax, eps_dil, eps_cont, sh}}."""
    p = D[y]
    hdr_line = next(l for l in text(p)[1][next(k for k, l in enumerate(text(p)[1]) if re.search(anchor, l)):]
                    if re.fullmatch(r"(\d{4}( \(a\))? \| ){4}\d{4}", l.strip()))
    yrs = [int(c[:4]) for c in cells(hdr_line)]
    out = {yy: {} for yy in yrs}
    put = lambda k, vals: [out[yy].__setitem__(k, v) for yy, v in zip(yrs, vals)]
    v, _ = row(p, r"Net sales", anchor)
    put("sales", v)
    v, _ = row(p, r"Gross profit", anchor)
    put("gp", v)
    v, _ = row(p, r"Income taxes", anchor)
    put("tax", v)
    v, _ = row(p, r"Diluted", anchor, r"[Pp]er share")
    put("eps_first_diluted", v)
    v, _ = row(p, r"Diluted", anchor, r"Average number of shares")
    put("sh", v)
    v, _ = row(p, r"Capital expenditures", anchor) if y >= 2006 else (None, None)
    if v:
        put("capex", v)
        v, _ = row(p, r"Net cash provided by operating activities", anchor)
        put("ocf", v)
        v, _ = row(p, r"Dividend per share of common stock", anchor)
        put("div", v)
    return out


I6 = {y: item6(y) for y in (2000, 2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008)}
# the step-up separated from cost of sales (FY2000-FY2003 10-Ks): gross profit before the inventory step-up
STEPUP = {}
for y in (2000, 2001, 2002, 2003):
    v, _ = row(D[y], r"Inventory step-up", "SELECTED FINANCIAL DATA")
    hdr = [int(c[:4]) for c in cells(next(l for l in text(D[y])[1] if re.fullmatch(r"(\d{4}( \(a\))? \| ){4}\d{4}", l.strip())))]
    STEPUP[y] = dict(zip(hdr, v + [0.0] * (5 - len(v))))
# pre-tax: the row label changes by vintage
for y, lab in ((2006, r"Earnings before income taxes and extraordinary item"), (2007, r"income taxes"),
               (2008, r"Earnings from continuing operations before income taxes")):
    v, _ = row(D[y], lab, "SELECTED FINANCIAL DATA")
    hdr = sorted(I6[y], reverse=True)
    for yy, x in zip(hdr, v):
        I6[y][yy]["pretax"] = x
# the continuing-operations EPS of the FY2007 and FY2008 10-Ks: the first 'Diluted' row under 'from continuing operations'
for y in (2007, 2008):
    v, _ = row(D[y], r"Diluted", "SELECTED FINANCIAL DATA", r"Net earnings from continuing operations per share")
    for yy, x in zip(sorted(I6[y], reverse=True), v):
        I6[y][yy]["eps_cont"] = x

# the company's diluted EPS excluding one-offs, each from the filing that prints it
ADJ_2000 = quote(D[2000], "Excluding nonrecurring items in both years, net earnings in 2000 increased 37% to $220.3 million from $160.5 "
                          "million in 1999; basic net earnings per share increased 36% to $1.13 in 2000 from $.83 in 1999; and diluted "
                          "net earnings per share increased 36% to $1.10 in 2000 from $.81 in 1999.")
ADJ_1999 = quote(D[2000], "Excluding nonrecurring charges in both years, net earnings in 1999 increased 13% to $160.5 million from $141.9 "
                          "million in 1998; basic net earnings per share increased 12% to $.83 in 1999 from $.74 in 1998; and diluted "
                          "net earnings per share increased 13% to $.81 in 1999 from $.72 in 1998.")
quote(D[2001], ADJ_2000)
v06, r06 = row(D[2006], r"Adjusted diluted net earnings per share", "Results of Operations")       # 2006, 2005
v05, r05 = row(D[2006], r"Adjusted diluted net earnings per share", "Results of Operations", nth=2)  # 2005, 2004
assert v06[:2] == [2.02, 1.67] and v05[:2] == [1.67, 1.37], (v06, v05)
v07, r07 = row(D[2007], r"Adjusted diluted net earnings per share of common stock from continuing operations", "Results of Operations")
v0605, r0605 = row(D[2007], r"common stock from continuing operations", r"^Adjusted diluted net earnings per share of$")
assert v07[:2] == [2.40, 2.00] and v0605[:2] == [2.00, 1.65], (v07, v0605)
v08, r08 = row(D[2008], r"Adjusted diluted net earnings per share from continuing operations", "Results of Operations")
v0706, r0706 = row(D[2008], r"Adjusted diluted net earnings per share from continuing operations", "Results of Operations", nth=2)
assert v08[:2] == [2.83, 2.40] and v0706[:2] == [2.40, 2.00], (v08, v0706)

# 1997-2001: the latest filing that reports each year (per-share figures on the basis of its own date; on_basis restates them)
E = {}   # year: (eps, published, source, basis note)
E[1997] = (I6[2001][1997]["eps_first_diluted"], SID[2001], "GAAP (no listed item)")
E[1998] = (0.72, SID[2000], "the FY2000 10-K's $.72 excluding the nonrecurring Howmedica acquisition charges (GAAP $.31)")
E[1999] = (0.81, SID[2001], "the FY2001 10-K's $.81 excluding the nonrecurring charges (GAAP $.10: the $198.2 million inventory "
                            "step-up and the acquisition-related charges)")
E[2000] = (I6[2004][2000]["eps_first_diluted"], SID[2004], "GAAP, equal to the company's figure excluding nonrecurring items")
E[2001] = (I6[2005][2001]["eps_first_diluted"], SID[2005], "GAAP before the extraordinary loss")
assert (E[1997][0], E[2000][0], E[2001][0]) == (0.64, 0.55, 0.67), E
assert I6[2001][1998]["eps_first_diluted"] == 0.31 and I6[2001][1999]["eps_first_diluted"] == 0.10
quote(D[2001], ADJ_2000.split("; basic")[0])
SALES_SRC = {1997: 2001, 1998: 2002, 1999: 2003, 2000: 2004, 2001: 2005}
SH_SRC = SALES_SRC


def vintage(fy, years, eps, rev_src, sh_src, extra):
    """One history vintage: the ten fiscal years to fy, each from the latest filing that reports it."""
    pubd = lambda sid: SOURCES[sid]["published"]
    return {"eps_normalized": {str(y): eps[y][0] for y in years},
            "eps_published": {str(y): pubd(eps[y][1]) for y in years},
            "eps_sources": {str(y): eps[y][1] for y in years},
            "revenue_usd_b": {str(y): round(rev_src[y][0] / 1000, 4) for y in years},
            "diluted_shares_m": {str(y): sh_src[y][0] for y in years},
            "shares_published": {str(y): pubd(sh_src[y][1]) for y in years},
            "fiscal_year_ends": {str(y): f"{y}-12-31" for y in years}, **extra}


def early(eps_years):
    eps = {y: (E[y][0], E[y][1]) for y in eps_years if y in E}
    rev = {y: (I6[SALES_SRC[y]][y]["sales"], SID[SALES_SRC[y]]) for y in eps_years if y in SALES_SRC}
    sh = {y: (I6[SH_SRC[y]][y]["sh"], SID[SH_SRC[y]]) for y in eps_years if y in SH_SRC}
    return eps, rev, sh


# ── the history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_DESC = {2006: "Stryker is one of the world's leading medical technology companies with the most broadly based range of products in "
                  "orthopaedics and a significant presence in other medical specialties.",
            2007: "Stryker is one of the world's leading medical technology companies with the most broadly based range of products in "
                  "orthopaedics and a significant presence in other medical specialties.",
            2008: "Stryker Corporation (the Company or Stryker) is one of the world's leading medical technology companies with the most "
                  "broadly based range of products in orthopaedics and a significant presence in other medical specialties."}
RISK = "Stricter pricing guidelines for the Orthopaedic Implants industry could have a negative impact on the Company's future operating results."
for y in (2006, 2007, 2008):
    quote(D[y], WHY_DESC[y])
    quote(D[y], RISK)
    assert "cyclical" not in text(D[y])[0].lower(), y          # no 10-K of FY2006-FY2008 calls the business cyclical
DIV_Q = {2006: "Dividend per share of common stock (a) | $.22 | $.11 | $.09 | $.07 | $.06",
         2007: "Dividend per share of common stock (b) | $.33 | $.22 | $.11 | $.09 | $.07",
         2008: "Dividend per share of common stock (b) | $0.40 | $0.33 | $0.22 | $0.11 | $0.09"}
SEG = {}
for y in (2006, 2007, 2008):
    seg = lambda lab: next(r for r in (row(D[y], lab, "Results of Operations", nth=k) for k in (1, 2, 3)) if r[0][1] > 100)
    o, ro = seg(r"Orthopaedic Implants")
    m, rm = seg(r"MedSurg Equipment")
    SEG[y] = [("Orthopaedic Implants", o[0], o[1]), ("MedSurg Equipment", m[0], m[1])]
    if y == 2006:
        t, rt = row(D[y], r"Physical Therapy Services", "Results of Operations")
        SEG[y].append(("Physical Therapy Services", t[0], t[1]))
REPURCHASE_2008 = quote(D[2008], "In October 2008 the Company completed the previously announced $750 million share repurchase program and "
                                 "announced that its Board of Directors had authorized the Company to repurchase up to an additional $250 "
                                 "million of its common stock from time to time in the open market, in privately negotiated transactions "
                                 "or otherwise.")
VINT = []
for fy, (years) in ((2006, range(1997, 2007)), (2007, range(1998, 2008)), (2008, range(1999, 2009))):
    i6 = I6[fy]
    eps, rev, sh = early(years)
    if fy == 2006:
        own = {2002: i6[2002]["eps_first_diluted"], 2003: i6[2003]["eps_first_diluted"], 2004: 1.37, 2005: 1.67, 2006: 2.02}
        for y, e in own.items():
            eps[y] = (e, SID[2006])
        notes = ("FY02 $0.81 and FY03 $1.07 as the FY2006 10-K restates them for FASB Statement No. 123 (revised) (FY02 with its $17.2 million restructuring "
                 "charges: no filing prints it without them on that basis); FY04 $1.37, FY05 $1.67 and FY06 $2.02 the FY2006 10-K's "
                 "adjusted diluted EPS excluding the purchased in-process research and development charges (SpineCore, eTrauma and PlasmaSol, Sightline) and "
                 "the 2005 repatriation tax (GAAP $1.08, $1.57, $1.89)")
    elif fy == 2007:
        for y in (2003, 2004):
            eps[y] = (i6[y]["eps_cont"], SID[2007])
        eps[2002] = (I6[2006][2002]["eps_first_diluted"], SID[2006])
        eps[2005], eps[2006], eps[2007] = (1.65, SID[2007]), (2.00, SID[2007]), (2.40, SID[2007])
        notes = ("FY02 $0.81 from the FY2006 10-K (with Physical Therapy Services); FY03 $1.03 and FY04 $1.07 from continuing operations "
                 "as the FY2007 10-K reports them (FY04 with the $120.8 million SpineCore purchased in-process research and development charge: no filing prints FY04 "
                 "from continuing operations without it); FY05 $1.65, FY06 $2.00 and FY07 $2.40 the FY2007 10-K's adjusted diluted EPS "
                 "from continuing operations (GAAP $1.54, $1.87, $2.37)")
    else:
        eps[2002] = (I6[2006][2002]["eps_first_diluted"], SID[2006])
        eps[2003] = (I6[2007][2003]["eps_cont"], SID[2007])
        eps[2004] = (i6[2004]["eps_cont"], SID[2008])
        eps[2005] = (1.65, SID[2007])
        eps[2006], eps[2007], eps[2008] = (2.00, SID[2008]), (2.40, SID[2008]), (2.83, SID[2008])
        notes = ("FY02 $0.81 from the FY2006 10-K; FY03 $1.03 from the FY2007 10-K and FY04 $1.07 from the FY2008 10-K, from continuing "
                 "operations as reported; FY05 $1.65 the FY2007 10-K's adjusted figure from continuing operations; FY06 $2.00, FY07 $2.40 "
                 "and FY08 $2.83 the FY2008 10-K's adjusted diluted EPS from continuing operations (GAAP $1.87, $2.37, $2.78; FY08 "
                 "without the $0.05 restructuring charges)")
    for y in years:
        if y not in rev:
            src_fy = fy if y >= fy - 4 else max(k for k in I6 if y in I6[k] and k <= fy)
            rev[y] = (i6[y]["sales"] if y >= fy - 4 else I6[src_fy][y]["sales"], SID[src_fy])
            sh[y] = (i6[y]["sh"] if y >= fy - 4 else I6[src_fy][y]["sh"], SID[src_fy])
    assert set(eps) == set(years), (fy, sorted(eps))
    cur, prev = i6[fy], i6[fy - 1]
    div = cur["div"]
    quote(D[fy], DIV_Q[fy])
    gm = margin(cur["gp"], cur["sales"])
    v = vintage(fy, years, eps, rev, sh, {
        "published": SOURCES[SID[fy]]["published"], "source": SID[fy],
        "sources": sorted({SID[fy]} | {e[1] for e in eps.values()} | {r[1] for r in rev.values()} | {SID[2000]},
                          key=lambda s: int(s[2:])),
        "company": "Stryker Corporation", "exchange": "NYSE",
        "business_line": "Medical technology: Orthopaedic Implants (reconstructive, trauma, spinal and craniomaxillofacial implants, "
                         "bone cement, OP-1) and MedSurg Equipment (surgical, endoscopic and navigation systems, patient handling and "
                         "emergency medical equipment)",
        "normalization": ("diluted EPS before the extraordinary item, from continuing operations where the filing reports them, at the "
                          "company's figure excluding one-offs where a filing on the same basis prints it: FY97 $0.64 GAAP (the FY2001 "
                          "10-K); FY98 the FY2000 10-K's $.72 excluding the nonrecurring Howmedica acquisition charges (GAAP $.31); FY99 "
                          "the FY2001 10-K's $.81 excluding the nonrecurring charges, the inventory step-up among them (GAAP $.10); FY00 "
                          "$.55 (the FY2004 10-K) and FY01 $.67 before the extraordinary loss (the FY2005 10-K), GAAP; " + notes),
        "fy_label": f"FY{fy % 100:02d}",
        "prev_fy_gross_margin": gm,
        "prev_fy_gross_margin_note": f"FY{fy % 100:02d} gross profit on net sales, as reported ({SID[fy]})",
        "prev_fy_pretax_margin": margin(cur["pretax"], cur["sales"]),
        "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} earnings{' from continuing operations' if fy > 2006 else ''} before income taxes "
                                      f"on net sales, as reported",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4),
        "tax_note": f"FY{fy % 100:02d} income taxes on earnings before income taxes ({SID[fy]})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]),
        "dividend_annual": div,
        "dividend_note": f"the annual dividend the FY{fy} 10-K states for {fy}, ${div:.2f} a share (declared once a year in December; "
                         f"'{DIV_Q[fy]}')",
        "ocf_b": round(cur["ocf"] / 1000, 4), "capex_b": round(cur["capex"] / 1000, 4),
        "fcf_b": round((cur["ocf"] - cur["capex"]) / 1000, 4), "fcf_label": f"FY{fy % 100:02d}",
        "cash_return_text": (f"an annual dividend of ${div:.2f} declared in December" +
                             ("; 'In October 2008 the Company completed the previously announced $750 million share repurchase "
                              "program and announced that its Board of Directors had authorized the Company to repurchase up to an "
                              "additional $250 million of its common stock'" if fy == 2008 else "; no share repurchase in the year")),
        "groups": [[n, round(a / 1000, 4), pct1(b, a)] for n, a, b in SEG[fy]],
        "groups_basis": f"{fy} net sales by segment{' (Physical Therapy Services sold in 2007)' if fy == 2006 else ''}",
        "why": (f"'{WHY_DESC[fy]}' ({SID[fy]}); the risk factors name pricing, not the economy's cycle: '{RISK}' The business is called "
                f"cyclical in no 10-K of FY2006{'' if fy == 2006 else f'-FY{fy}'}."),
        "pe_window_start": None,
    })
    if fy == 2008:
        assert "repurchase" in REPURCHASE_2008
    VINT.append(v)

# FY2006's sales growth in constant currency (the vintage's own year), from the Q4 2006 release, and FY2007/FY2008's from their 10-Ks
CCY = {}
v, r = row(RP["Q4 2006"], r"NET SALES", "CONDENSED SALES ANALYSIS")
CCY[2006] = v[7]
v, r = row(D[2007], r"Total net sales", "Results of Operations") if False else (None, None)
v, r = row(RP["Q4 2007"], r"NET SALES", "CONDENSED SALES ANALYSIS")
CCY[2007] = v[7]
v, r = row(RP["Q4 2008"], r"NET SALES", "CONDENSED SALES ANALYSIS")
CCY[2008] = v[7]
for vv, fy in zip(VINT, (2006, 2007, 2008)):
    vv["prev_fy_cc_growth"] = CCY[fy]
    vv["prev_fy_cc_note"] = f"FY{fy % 100:02d} constant-currency net sales growth as the Q4 {fy} release states it ({REL['Q4 ' + str(fy)][0]})"

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
NEXT = {"Q4 2006": "Q1 2007 print", "Q1 2007": "Q2 2007 print", "Q2 2007": "Q3 2007 print", "Q3 2007": "Q4 2007 print",
        "Q4 2007": "Q1 2008 print", "Q1 2008": "Q2 2008 print", "Q2 2008": "Q3 2008 print", "Q3 2008": "Q4 2008 print",
        "Q4 2008": "Q1 2009 print", "Q1 2009": "Q2 2009 print", "Q2 2009": "Q3 2009 print", "Q3 2009": "Q4 2009 print"}
# the quarter's diluted EPS: (label, anchor, after, basis note); adjusted where the release reconciles the quarter (the ACN rule)
EPS_SPEC = {
    "Q4 2006": (r"Adjusted diluted net earnings per share", r"DILUTED NET EARNINGS PER SHARE", None,
                "adjusted diluted EPS, the year-ago quarter without the PlasmaSol purchased in-process research and development charge and the repatriation tax item "
                "(GAAP $0.43); the release's basis includes Physical Therapy Services"),
    "Q1 2007": (r"Adjusted diluted net earnings per share", r"DILUTED NET EARNINGS PER SHARE", None,
                "adjusted diluted EPS, the year-ago quarter without the Sightline purchased in-process research and development charge (GAAP $0.36)"),
    "Q2 2007": (r"continuing operations", r"^Adjusted diluted net earnings per share from$", None,
                "adjusted diluted EPS from continuing operations, without the $0.03 intangible asset impairment (GAAP $0.58); "
                "Physiotherapy Associates discontinued from this release"),
    "Q3 2007": (r"Net earnings from continuing operations", r"^Diluted net earnings per share$", None,
                "diluted EPS from continuing operations (no item in either quarter)"),
    "Q4 2007": (r"Net earnings from continuing operations", r"^Diluted net earnings per share$", None,
                "diluted EPS from continuing operations (no item in either quarter)"),
    "Q1 2008": (r"Net earnings from continuing operations", r"^Diluted net earnings per share$", None,
                "diluted EPS from continuing operations (no item in either quarter)"),
    "Q2 2008": (r"Adjusted diluted net earnings per share from continuing operations", r"DILUTED NET EARNINGS PER SHARE FROM", None,
                "adjusted diluted EPS from continuing operations, the year-ago quarter without the 2007 intangible asset impairment"),
    "Q3 2008": (r"Net earnings from continuing operations", r"^Diluted net earnings per share$", None,
                "diluted EPS from continuing operations (no item in either quarter)"),
    "Q4 2008": (r"from continuing operations", r"^Adjusted diluted net earnings per share$", None,
                "adjusted diluted EPS from continuing operations, without the $0.05 restructuring charges (GAAP $0.69)"),
    "Q1 2009": (r"Diluted", r"^Net Earnings Per Share:$", None, "diluted EPS (no item in either quarter)"),
    "Q2 2009": (r"Diluted net earnings per share", r"^Net earnings per share$", None, "diluted EPS (no item in either quarter)"),
    "Q3 2009": (r"Adjusted diluted net earnings per share", r"RECONCILIATION", None,
                "adjusted diluted EPS, without the $0.12 restructuring charges (GAAP $0.57)"),
}
PRINTS = []
for q, (sid, acc) in REL.items():
    p = RP[q]
    yr, qn = int(q[3:]), int(q[1])
    s, rs = row(p, r"Net sales", r"STATEMENTS OF EARNINGS")
    g, rg = row(p, r"GROSS PROFIT", r"STATEMENTS OF EARNINGS")
    n, rn = row(p, r"NET SALES", r"CONDENSED SALES ANALYSIS")
    o, ro = row(p, r"Orthopaedic Implants", r"CONDENSED SALES ANALYSIS")
    assert n[0] == s[0] and n[1] == s[1], (q, n, s)
    lab, anc, aft, note = EPS_SPEC[q]
    e, re_ = row(p, lab, anc, aft)
    sh, rsh = row(p, r"Diluted", r"Average Shares Outstanding")
    day, when = pub(acc)
    call = re.search(r"conference call for financial analysts at (\d:\d\d p\.m\.), Eastern Time, today", text(p)[0]).group(1)
    quote(p, f"conference call for financial analysts at {call}, Eastern Time, today")
    assert "after the close" in when, (q, when)
    head = text(p)[1][:8]
    rel_line = next(l for l in head if re.search(r"(Kalamazoo|KALAMAZOO), Michigan", l))
    rel_date = re.search(r"Michigan\s*-*\s*-*\s*([A-Z][a-z]+ \d{1,2}, \d{4})", rel_line).group(1)
    pr = {"quarter": q, "fy": yr, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {rel_date} after the close (conference call {call} ET)",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "gp_m": g[0], "gp_prior_m": g[1], "cc_pct": n[3], "ortho_cc_pct": o[3],
                  "eps_q": e[0], "eps_q_prior": e[1], "dil_sh_m": sh[0]},
          "rows": [rs, rg, rn, ro, re_, rsh], "next_print": NEXT[q], "note": note}
    if qn == 4:
        y = str(yr)
        pt_lab = r"EARNINGS BEFORE INCOME TAXES" if yr < 2008 else r"BEFORE INCOME TAXES"
        pt, rpt = row(p, pt_lab, r"STATEMENTS OF EARNINGS")
        tx, rtx = row(p, r"Income taxes", r"STATEMENTS OF EARNINGS")
        assert len(sh) == 4, (q, sh)
        sh_fy = sh[2]                       # columns: the quarter, its year-ago quarter, the year, the year before
        fy_eps = {2006: 2.02, 2007: 2.40, 2008: 2.83}[yr]
        ae, rae = row(p, r"Adjusted diluted net earnings per share" if yr == 2006 else
                      (r"Adjusted diluted net earnings per share from continuing operations" if yr == 2007 else r"from continuing operations"),
                      r"RECONCILIATION", r"DILUTED NET EARNINGS PER SHARE" if yr == 2006 else None, nth=1 if yr < 2008 else 2)
        assert ae[-3] == fy_eps or ae[3] == fy_eps, (q, ae)
        pr["fy_actual"] = {
            "fy": yr, "fy_label": f"FY{yr % 100:02d}", "eps_normalized": fy_eps, "revenue_usd_b": round(s[3] / 1000, 4),
            "diluted_shares_m": sh_fy, "gross_margin": margin(g[3], s[3]), "pretax_margin": margin(pt[3], s[3]),
            "pretax_margin_note": f"FY{yr % 100:02d} earnings{' from continuing operations' if yr > 2006 else ''} before income taxes on "
                                  f"net sales, as reported", "tax_rate": round(tx[3] / pt[3], 4),
            "tax_note": f"FY{yr % 100:02d} income taxes on earnings before income taxes", "sales_growth": pct1(s[4], s[3]),
            "cc_growth": n[7],
            "normalization_note": {2006: "FY06 the Q4 2006 release's adjusted diluted EPS $2.02, excluding the Sightline purchased "
                                         "in-process research and development charge (GAAP $1.89)",
                                   2007: "FY07 the Q4 2007 release's adjusted diluted EPS from continuing operations $2.40, excluding "
                                         "the intangible asset impairment (GAAP $2.37)",
                                   2008: "FY08 the Q4 2008 release's adjusted diluted EPS from continuing operations $2.83, excluding "
                                         "the restructuring charges (GAAP $2.78)"}[yr],
            "rows": [rpt, rtx, rae]}
    PRINTS.append(pr)

for p in PRINTS:     # every derived field
    r = p["raw"]
    m, m0 = margin(r["gp_m"], r["rev_m"]), margin(r["gp_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"],
             ortho_cc_pct=r["ortho_cc_pct"], gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=pct1(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])

# ── the guides: each release's 'Outlook', the 10-Ks' and the two guidance 8-Ks ───────────────────────────────────────────────
G = []


def guide(fy, sid, p, doc, q_eps, eps, eps_note, q_cc, cc, q_fx, fx):
    quote(p, q_eps)
    quote(p, q_cc)
    if q_fx:
        quote(p, q_fx)
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "eps_guide": eps, "eps_guide_note": eps_note,
         "eps_quote": q_eps, "rev_guide_cc": cc, "rev_quote": q_cc}
    if fx is not None:
        g.update(fx_guide=fx, fx_quote=q_fx)
    G.append(g)


A07 = "The Company projects that diluted net earnings per share for 2007 will approximate $2.42"
guide(2007, "SK13", RP["Q4 2006"], "Q4 2006 release", A07, [2.42, 2.42], "diluted EPS, a point ('approximate')",
      "The financial forecast for 2007 includes a constant currency net sales increase in the range of 11% to 13%", [11, 13],
      "a favorable impact on net sales of approximately 0% to 1% for the full year of 2007", [0, 1])
guide(2007, "SK10", D[2006], "FY2006 10-K", A07, [2.42, 2.42], "diluted EPS, a point ('approximate')",
      "The financial forecast for 2007 includes a constant currency net sales increase in the range of 11% to 13%", [11, 13],
      "a favorable impact on net sales of approximately 0% to 1% for the full year of 2007", [0, 1])
guide(2007, "SK14", RP["Q1 2007"], "Q1 2007 release", A07, [2.42, 2.42], "diluted EPS, a point ('approximate')",
      "The financial forecast for 2007 includes a constant currency net sales increase in the range of 11% to 13%", [11, 13],
      "a favorable impact on net sales of approximately 0.5% to 1.5% for the full year of 2007", [0.5, 1.5])
A07b = ("The Company projects that adjusted diluted net earnings per share from continuing operations for 2007 will approximate $2.40")
guide(2007, "SK15", RP["Q2 2007"], "Q2 2007 release", A07b, [2.40, 2.40],
      "adjusted diluted EPS from continuing operations, a point ('approximate')",
      "The latest financial forecast for 2007 includes a constant currency net sales increase in the range of 12% to 13%", [12, 13],
      "a favorable impact on net sales of approximately 1.0% to 2.0% for the full year of 2007", [1.0, 2.0])
guide(2007, "SK16", RP["Q3 2007"], "Q3 2007 release", A07b, [2.40, 2.40],
      "adjusted diluted EPS from continuing operations, a point ('approximate')",
      "The latest financial forecast for 2007 includes a constant currency net sales increase in the range of 13.0% to 13.5%", [13.0, 13.5],
      "a favorable impact on net sales of approximately 2.1% to 2.3% for the full year of 2007", [2.1, 2.3])
A08 = "The Company projects that diluted net earnings per share from continuing operations for 2008 will approximate $2.88"
guide(2008, "SK17", RP["Q4 2007"], "Q4 2007 release", A08, [2.88, 2.88], "diluted EPS from continuing operations, a point ('approximate')",
      "The financial forecast for 2008 includes a constant currency net sales increase in the range of 11% to 13%", [11, 13],
      "a favorable impact on net sales of approximately 1% to 1.5% for the full year of 2008", [1, 1.5])
A08b = "The Company projects that diluted net earnings per share for 2008 will approximate $2.88"
guide(2008, "SK11", D[2007], "FY2007 10-K", A08b, [2.88, 2.88], "diluted EPS, a point ('approximate')",
      "The financial forecast for 2008 includes a constant currency net sales increase in the range of 11% to 13%", [11, 13],
      "a favorable impact on net sales of approximately 1% to 1.5% for the full year of 2008", [1, 1.5])
guide(2008, "SK18", RP["Q1 2008"], "Q1 2008 release", A08b, [2.88, 2.88], "diluted EPS, a point ('approximate')",
      "The financial forecast for 2008 includes a constant currency net sales increase in the range of 11% to 13%", [11, 13],
      "a favorable impact on net sales of approximately 2.5% to 3.5% for the full year of 2008", [2.5, 3.5])
guide(2008, "SK19", RP["Q2 2008"], "Q2 2008 release", A08b, [2.88, 2.88], "diluted EPS, a point ('approximate')",
      "The financial forecast for 2008 remains unchanged, with a constant currency net sales increase in the range of 11% to 13%",
      [11, 13], "a favorable impact on net sales of approximately 3% to 3.5% for the full year of 2008", [3, 3.5])
guide(2008, "SK20", RP["Q3 2008"], "Q3 2008 release", A08b, [2.88, 2.88], "diluted EPS, a point ('approximate')",
      "The earnings forecast for 2008 remains unchanged and anticipates a constant currency net sales increase in the range of 11% to "
      "12%", [11, 12], "a favorable impact on net sales of approximately 1.6% to 2.0% for the full year of 2008", [1.6, 2.0])
guide(2008, "SK25", OP["SK25"], "8-K of 2008-12-19", "adjusted diluted net earnings per share for 2008 are expected to be in the range of "
      "$2.82 to $2.84", [2.82, 2.84],
      "adjusted diluted EPS excluding the fourth quarter restructuring charge (the ACN rule: 'Stryker now expects 2008 diluted net earnings "
      "per share to be in the range of $2.77 to $2.79')",
      "full year 2008 constant currency revenue growth is now projected to be 9% to 10%", [9, 10],
      "a favorable impact on net sales of approximately 1% for the full year of 2008", [1, 1])
quote(OP["SK25"], "Stryker now expects 2008 diluted net earnings per share to be in the range of $2.77 to $2.79")
guide(2008, "SK26", OP["SK26"], "8-K of 2009-01-09", "adjusted diluted net earnings per share for 2008 are expected to be in the range of "
      "$2.82 to $2.84", [2.82, 2.84],
      "adjusted diluted EPS excluding the fourth quarter restructuring charges, reconfirmed (reported $2.77-2.79)",
      "full year 2008 constant currency revenue growth is now projected to be 9% to 10%" if False else
      "On a constant currency basis, net sales increased 7.7% for the fourth quarter and 10.5% for the year.", None, None, None)
G[-1].pop("rev_guide_cc")          # preliminary results are no guide (the WM rule): the 8-K's sales figures give no field
G[-1]["prelim_quote"] = G[-1].pop("rev_quote")
G[-1]["rev_note"] = "the 8-K reports preliminary 2008 sales (no print, the WM rule): no sales guide field"
A09 = "The Company projects that diluted net earnings per share for 2009 will be in the range of $3.12 to $3.22"
guide(2009, "SK26", OP["SK26"], "8-K of 2009-01-09", A09, [3.12, 3.22], "diluted EPS",
      "The financial forecast for 2009 includes a constant currency net sales increase of 6% to 9%", [6, 9],
      "by approximately 3% to 4% for the full year of 2009", [-4, -3])
guide(2009, "SK21", RP["Q4 2008"], "Q4 2008 release", A09, [3.12, 3.22], "diluted EPS",
      "The financial forecast for 2009 anticipates a constant currency net sales increase in the range of 6% to 9%", [6, 9],
      "an unfavorable impact on net sales of approximately 3.5% to 4.5% for the full year of 2009", [-4.5, -3.5])
guide(2009, "SK12", D[2008], "FY2008 10-K", A09, [3.12, 3.22], "diluted EPS",
      "The financial forecast for 2009 anticipates a constant currency net sales increase in the range of 6% to 9%", [6, 9],
      "an unfavorable impact on net sales of approximately 3.5% to 4.5% for the full year of 2009", [-4.5, -3.5])
A09b = "The Company now projects that diluted net earnings per share for 2009 will be in the range of $2.90 to $3.10"
guide(2009, "SK22", RP["Q1 2009"], "Q1 2009 release", A09b, [2.90, 3.10], "diluted EPS",
      "The financial forecast for 2009 anticipates a constant currency net sales increase in the range of 2% to 5%", [2, 5],
      "an unfavorable impact on net sales of approximately 3.5% to 4.5% for the full year of 2009", [-4.5, -3.5])
guide(2009, "SK23", RP["Q2 2009"], "Q2 2009 release",
      "The Company projects that diluted net earnings per share for 2009 will be in the range of $2.90 to $3.10", [2.90, 3.10], "diluted EPS",
      "The financial forecast for 2009 anticipates a constant currency net sales increase in the range of 1% to 3%", [1, 3],
      "an unfavorable impact on net sales of approximately 2% to 3% for the full year of 2009", [-3, -2])
guide(2009, "SK24", RP["Q3 2009"], "Q3 2009 release",
      "The Company projects that adjusted diluted net earnings per share for 2009 will be in the range of $2.90 to $3.00", [2.90, 3.00],
      "adjusted diluted EPS (the release gives no reported range)",
      "The financial forecast for 2009 anticipates a constant currency net sales increase in the range of 1.0% to 2.0%", [1.0, 2.0],
      "an unfavorable impact on net sales of approximately 1.6% to 2.0% for the full year of 2009", [-2.0, -1.6])
G.sort(key=lambda g: (g["published"], g["source"]))

# ── dividends: a declared quarterly rate in its own 8-K ──────────────────────────────────────────────────────────────────────
DQ = quote(OP["SK27"], "the Company announced that its Board of Directors has declared its first quarterly dividend of $0.15 per share")
# (the quote stops before the payment and record dates: the payment date is a later year, which the point-in-time lint flags)
dividends = [{"published": SOURCES["SK27"]["published"], "source": "SK27", "quarterly": 0.15, "quote": DQ,
              "note": "the first quarterly dividend under the policy adopted in October 2009 (the 8-K of 2009-10-30's $0.10 transition "
                      "dividend is not a rate, and its 'targeted quarterly rate of $0.15' an intention)"}]

# ── rule T: the annual changes of 1997-2006 (the decade of the vintage public on 2008-01-04) ─────────────────────────────────────
COMP = {  # year: (filing year, sentence, total %, FX effect %)
    1997: (1998, "Stryker Corporation's net sales increased 8% in 1997 to $980.1 million from $910.1 million in 1996.", 8,
           "a 3% decrease arising from changes in foreign currency exchange rates", -3),
    1998: (1998, "Stryker Corporation's net sales increased 13% in 1998 to $1,103.2 million from $980.1 million in 1997.", 13,
           "a 2% decrease arising from changes in foreign currency exchange rates", -2),
    1999: (2000, "Stryker Corporation's net sales increased 91% in 1999 to $2,103.7 million from $1,103.2 million in 1998.", 91,
           "and 1% due to changes in foreign currency exchange rates", 1),
    2000: (2001, "Stryker Corporation's net sales increased 9% in 2000 to $2,289.4 million from $2,103.7 million in 1999.", 9,
           "These increases were partially offset by a 2% decline due to changes in foreign currency exchange rates.", -2),
    2001: (2002, "Stryker Corporation's net sales increased 14% in 2001 to $2,602.3 million from $2,289.4 million in 2000.", 14,
           "These increases were partially offset by a 3% decline due to changes in foreign currency exchange rates.", -3),
    2002: (2003, "Stryker Corporation's net sales increased 16% in 2002 to $3,011.6 million from $2,602.3 million in 2001. Net sales grew "
                 "by 11% as a result of increased unit volume and changes in product mix; 3% related to higher selling prices; and 2% as a "
                 "result of acquired businesses.", 16, None, 0),
    2003: (2004, "Stryker Corporation's net sales increased 20% in 2003 to $3,625.3 million from $3,011.6 million in 2002.", 20,
           "5% due to changes in foreign currency exchange rates", 5),
    2004: (2005, "Stryker Corporation's net sales increased 18% in 2004 to $4,262.3 million from $3,625.3 million in 2003.", 18,
           "3% due to changes in foreign currency exchange rates", 3),
    2005: (2006, "Stryker Corporation's net sales increased 14% in 2005 to $4,871.5 million from $4,262.3 million in 2004. Net sales grew "
                 "by 12% as a result of increased unit volume and changes in product mix, 1% related to higher selling prices and 1% due "
                 "to acquisitions.", 14, None, 0),
    2006: (2006, "Stryker Corporation's net sales increased 11% in 2006 to $5,405.6 million from $4,871.5 million in 2005. Net sales grew "
                 "by 10% as a result of increased unit volume and changes in product mix and 1% as a result of higher selling prices.",
           11, None, 0),
}
D_COMP = {1998: D[1998], 2000: D[2000], 2001: D[2001], 2003: D[2003], 2004: D[2004], 2005: D[2005], 2006: D[2006], 2002: D[2002]}
D_COMP[1998] = D[1998]
cc_raw, cc_vals = {}, {}
for y, (fy, sent, tot, fxs, fx) in COMP.items():
    p = {1998: D[1998], 2000: D[2000], 2001: D[2001], 2002: D[2002], 2003: D[2003], 2004: D[2004], 2005: D[2005], 2006: D[2006]}[
        {1997: 1998, 1998: 1998, 1999: 2000, 2000: 2001, 2001: 2002, 2002: 2003, 2003: 2004, 2004: 2005, 2005: 2006, 2006: 2006}[y]]
    quote(p, sent)
    if fxs:
        quote(p, fxs)
    cc_raw[str(y)] = {"total_pct": tot, "fx_pct": fx, "source": {1997: SID[1998], 1998: SID[1998], 1999: SID[2000], 2000: SID[2001],
                      2001: SID[2002], 2002: SID[2003], 2003: SID[2004], 2004: SID[2005], 2005: SID[2006], 2006: SID[2006]}[y],
                      "quote": sent if not fxs else f"{sent} ... {fxs}"}
    cc_vals[str(y)] = round(tot - fx + 0.0, 2)
ORTHO = {2000: (2001, "Excluding the impact of foreign currency, sales of Orthopaedic Implants increased 8% in 2000.", 8),
         2001: (2002, "Excluding the impact of foreign currency, sales of Orthopaedic Implants increased 13% in 2001.", 13),
         2002: (2003, "Excluding the impact of foreign currency, sales of Orthopaedic Implants increased 17% for the year.", 17),
         2003: (2004, "Excluding the impact of foreign currency, sales of Orthopaedic Implants increased 16% for the year.", 16),
         2004: (2005, "Excluding the impact of foreign currency, sales of Orthopaedic Implants increased 13% for the year.", 13),
         2005: (2005, "Excluding the impact of foreign currency, sales of Orthopaedic Implants increased 11% for the year.", 11),
         2006: (2006, "Sales of Orthopaedic Implants also increased 11% for the year on a constant currency basis.", 11)}
o_raw, o_vals = {}, {}
for y, (fy, sent, v) in ORTHO.items():
    filing_fy = {2000: 2001, 2001: 2002, 2002: 2003, 2003: 2004, 2004: 2005, 2005: 2006, 2006: 2006}[y]
    pth = {2001: D[2001], 2002: D[2002], 2003: D[2003], 2004: D[2004], 2005: D[2005], 2006: D[2006]}
    # the 2005 sentence is in the FY2005 10-K (the FY2006 10-K states 2005's segment growth only as reported)
    pth_y = D[2005] if y == 2005 else pth[filing_fy]
    quote(pth_y, sent)
    o_raw[str(y)] = {"pct": v, "source": SOURCES and (SID[2005] if y == 2005 else SID[filing_fy]), "quote": sent}
    o_vals[str(y)] = float(v)
assert next(s for s in re.findall(r"Excluding the impact of foreign currency, sales of Orthopaedic Implants increased \d+% for the year\.",
                                 text(D[2005])[0])) == ORTHO[2005][1]          # the FY2005 10-K's first such sentence is 2005's
# EPS and net sales growth between consecutive years of the FY2006 vintage (1996 from the FY2000 10-K)
v6 = VINT[0]
e_series = {1996: (I6[2000][1996]["eps_first_diluted"], SID[2000])}
e_series.update({int(y): (e, v6["eps_sources"][y]) for y, e in v6["eps_normalized"].items()})
pub_of = lambda sid: SOURCES[sid]["published"]
ratio = lambda sid: 4 if pub_of(sid) < "2000-05-15" else 2 if pub_of(sid) < "2004-05-17" else 1
eps_raw, eps_vals, s_raw, s_vals = {}, {}, {}, {}
s_series = {1996: I6[2000][1996]["sales"]}
s_series.update({int(y): round(b * 1000, 1) for y, b in v6["revenue_usd_b"].items()})
for y in range(1997, 2007):
    a0, s0 = e_series[y - 1]
    a1, s1 = e_series[y]
    eps_raw[str(y)] = {"eps": [round(a0 / ratio(s0), 4), round(a1 / ratio(s1), 4)], "published_basis": [a0, a1], "sources": [s0, s1]}
    eps_vals[str(y)] = round((eps_raw[str(y)]["eps"][1] / eps_raw[str(y)]["eps"][0] - 1) * 100 + 0.0, 2)
    s_raw[str(y)] = {"net_sales_m": [s_series[y - 1], s_series[y]]}
    s_vals[str(y)] = pct2(s_series[y - 1], s_series[y])
# gross margin change: from the latest filing that tabulates both years (gross profit before the inventory step-up where separated)
GM_SRC = {1997: 2000, 1998: 2001, 1999: 2002, 2000: 2003, 2001: 2004, 2002: 2005, 2003: 2006, 2004: 2006, 2005: 2006, 2006: 2006}
g_raw, g_vals = {}, {}
for y, fy in GM_SRC.items():
    def gm_of(yy):
        r = I6[fy][yy]
        su = STEPUP.get(fy, {}).get(yy, 0.0)
        return round((r["gp"] + su) / r["sales"] * 100, 2), r["gp"], su, r["sales"]
    m0, gp0, su0, s0 = gm_of(y - 1)
    m1, gp1, su1, s1 = gm_of(y)
    g_raw[str(y)] = {"margin_pct": [m0, m1], "gross_profit_m": [gp0, gp1], "step_up_m": [su0, su1], "net_sales_m": [s0, s1],
                     "source": SID[fy]}
    g_vals[str(y)] = round((m1 - m0) * 100 + 0.0, 1)


def thresholds(vals, unit):
    import math
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = v[0], v[-1]
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))


rule_t = {
    "_doc": "Rule T over the annual changes of 1997-2006 (the decade of the FY2006 vintage, public on 2008-01-04): XBULL the best year, "
            "BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst; whole percent and 10 bp. Each value is "
            "re-derived by retro/build_syk.py from the raw figures here.",
    "cc": {"unit": 1, "lower_is_better": False, "raw": cc_raw, "values": cc_vals, "thresholds": thresholds(cc_vals, 1),
           "note": "net sales growth less the foreign currency effect the 10-K's components sentence states (no FX named: none); "
                   "acquisitions in, as published (1999: Howmedica's 77 points)"},
    "eps": {"unit": 1, "lower_is_better": False, "raw": eps_raw, "values": eps_vals, "thresholds": thresholds(eps_vals, 1),
            "note": "between consecutive years of the FY2006 vintage, per share on the 2004 basis (1996 from the FY2000 10-K, GAAP)"},
    "sales": {"unit": 1, "lower_is_better": False, "raw": s_raw, "values": s_vals, "thresholds": thresholds(s_vals, 1),
              "note": "net sales of the FY2006 vintage (1996 from the FY2000 10-K)"},
    "gross_margin": {"unit": 10, "lower_is_better": False, "raw": g_raw, "values": g_vals, "thresholds": thresholds(g_vals, 10),
                     "note": "gross profit (before the inventory step-up where the 10-K separates it) on net sales, each change from "
                             "the latest 10-K that tabulates both years; the 2001 freight revenue reclassification and the restatement "
                             "for FASB Statement No. 123 (revised) are seams as published"},
    "ortho_cc": {"unit": 1, "lower_is_better": False, "raw": o_raw, "values": o_vals, "thresholds": thresholds(o_vals, 1),
                 "note": "Orthopaedic Implants sales growth excluding foreign currency, as each 10-K states it (from 2000: the FY1997-"
                         "FY1999 10-Ks give the segment's growth as reported only)"},
}

facts = {
    "_doc": "Stryker Corporation (NYSE: SYK, CIK 310764): dated facts for the 2008-2009 retrospective, generated by "
            "retro/generators/syk/gen_syk.py from the company's own filings; every value carries its source and the source's "
            "publication date (EDGAR acceptance time, retro/README.md 'SYK'). Read by retro/build_syk.py.",
    "ticker": "SYK", "sources": SOURCES, "splits": splits, "listings": listings, "company_names": [],
    "history_vintages": VINT, "prints": PRINTS, "guides": G, "dividends": dividends, "events": [], "rule_t": rule_t,
}
out = A.out or os.path.join(REPO, "retro", "facts", "SYK.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_syk.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: s for p, s in CHECK.items()}, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(VINT)} vintages, {len(PRINTS)} prints, {len(G)} guides; checklist {sum(len(v) for v in CHECK.values())} strings")
for k, r in rule_t.items():
    if k != "_doc":
        print(k, r["values"], r["thresholds"])
