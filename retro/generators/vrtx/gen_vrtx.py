#!/usr/bin/env python3
"""Generate retro/facts/VRTX.json (the 2008-2013 set-up) from Vertex Pharmaceuticals Incorporated's own filings (edgar.py's downloads).

Every raw figure is read from its own row by label (the row is kept and checked), every quoted sentence is asserted present in its own
filing, and a verbatim checklist is written for retro/tools/verbatim.py. Only filings accepted on or before 2013-12-31 are read. The fact
sheet holds what decides whether a date can be built under method r2 (the MRNA, CHTR and FANG set-up): the annual history of each 10-K
vintage (the ten fiscal years to its latest, each year from the latest 10-K that reports it), each Q4 release's year until its 10-K, the
one-off test of 2011, the interim periods of the Q1-Q3 releases, 1993's profit (before every ten-year history), the listing, no-dividend
and split records and the price basis; and, for the dates the owner's keeping of 2011 lets through (from 2012-02-03), the prints of Q3 2011 to
Q3 2013, the revenue guides, rule T's annual figures and the vintages' model fields (retro/README.md, "VRTX 2008-2013"). Run (the downloads, CIK 875320):

    edgar.py index 875320 <dir>
    edgar.py fetch 875320 <dir> --from 1997-01-01 --to 2013-12-31 --forms 10-K 10-K/A 10-K405
    edgar.py fetch 875320 <dir> --from 2007-10-01 --to 2013-12-31 --forms 8-K 8-K/A 10-Q 10-Q/A
    python3 -I retro/generators/vrtx/gen_vrtx.py --filings <dir> [--out retro/facts/VRTX.json] [--checklist <dir>/checklist_vrtx.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vrtx.json

Extending it (2014 on): append the later 10-K vintages, Q4 releases, one-off tests and interims (or, once a date passes the gate, the
prints, guides and signals) in a gen_vrtx_1421.py that reads this sheet and asserts every earlier fact unchanged (the FANG and MRNA
pattern).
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
_ap.add_argument("--out", help="fact sheet to write (default retro/facts/VRTX.json)")
_ap.add_argument("--checklist", help="verbatim checklist to write (default <filings>/checklist_vrtx.json)")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402  (the repo's own tool: trading days from the Yahoo cache)

ET = ZoneInfo("America/New_York")
CUT = "2013-12-31"
CIK = 875320
ISSUER = "Vertex Pharmaceuticals Incorporated"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern="*.rows.txt"):
    """A converted document of the filing (its 10-K or exhibit 99.1), or, before 2002, the plain-text submission."""
    if pattern == "txt":
        hits = glob.glob(os.path.join(SP, "tenk", acc + ".txt"))
    else:
        hits = [p for sub in ("tenk", "eightk") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    """Assert a sentence is in its own filing and add it to the checklist."""
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "").strip()
    if c in ("--", "—", "-"):
        return 0.0
    neg = c.startswith("(")
    v = float(c.strip("()"))
    return -v if neg else v


def find(p, text, start=0):
    return next(i for i, x in enumerate(lines(p)) if i >= start and x == text)


def row(p, labels, start, cols):
    """The first row from line `start` whose first cell is one of `labels`, as numbers; the row goes on the checklist."""
    for x in lines(p)[start:]:
        cells = [c.strip() for c in x.split("|")]
        if cells[0] in labels:
            vals = [num(c) for c in cells[1:] if c.strip()]
            if len(vals) != cols:
                continue
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels))


def text_row(p, label, start, cols):
    """A dotted-leader row of a plain-text filing, from its first line starting with `label` (at or after line `start`)."""
    for x in lines(p)[start:]:
        if x.startswith(label):
            vals = [num(c) for c in re.findall(r"\(\s?[\d,.]+\)|--|[\d,]*\.?\d+", re.split(r"\.{3,}", x)[-1])]
            assert len(vals) == cols, (p, x)
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, label))


def published(acc):
    """The acceptance-time rule (edgar.py 'when'): accepted at or after 16:00 ET, the next trading day; otherwise that day. A time of
    exactly 00:00 ET means EDGAR gives the filing date only (before 2003)."""
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert r[0] <= CUT, acc
    if (t.hour, t.minute) == (0, 0):
        return day, f"{t:%Y-%m-%d} (EDGAR gives the filing date only)"
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


def source(sid, acc, p, title, supports):
    day, filed = published(acc)
    base = os.path.basename(p)
    url = (f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{base.split('__', 1)[1].replace('.rows.txt', '')}"
           if "__" in base else f"https://www.sec.gov/Archives/edgar/data/{CIK}/{base}")
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": url, "supports": supports}
    return day


def period(y, rev, ni, eps, sh, src):
    return {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": round(rev / 1e3, 3),
            "net_income_m": round(ni / 1e3, 3), "eps_diluted": eps, "diluted_shares_m": round(sh / 1e3, 3), "source": src}


# ── the 10-Ks' five-year selected data (Item 6) ────────────────────────────────────────────────────────────────────────────────
REV = ("Total revenue", "Total revenues")
NI = ("Net loss", "Net loss(2)", "Net loss(3)", "Net income (loss) attributable to Vertex")
EPS = ("Basic and diluted net loss per common share", "Net loss per share, basic and diluted(2)", "Net loss per share, basic and diluted(3)",
       "Net income (loss) per diluted share attributable to Vertex common shareholders")
SH = ("Basic and diluted weighted average number of common shares outstanding", "Basic and diluted weighted-average number of common shares "
      "outstanding", "Weighted-average shares, basic and diluted", "Shares used in per diluted share calculations")
TENK = [("VRT4", "0001047469-03-011252", 2002, "2002 | 2001(1) | 2000(2) | 1999 | 1998", [-1.43, -0.89, -0.51, -0.66, -0.83]),
        ("VRT5", "0001047469-04-007993", 2003, None, [-2.56, -1.43, -0.89, -0.51, -0.66]),
        ("VRT6", "0001047469-05-006705", 2004, None, [-2.12, -2.56, -1.43, -0.89, -0.51]),
        ("VRT7", "0001047469-06-003585", 2005, None, [-2.28, -2.12, -2.56, -1.43, -0.89]),
        ("VRT8", "0001104659-07-015545", 2006, None, [-1.83, -2.28, -2.12, -2.56, -1.43]),
        ("VRT10", "0001047469-08-001101", 2007, None, [-3.03, -1.83, -2.28, -2.12, -2.56]),
        ("VRT12", "0001047469-09-001305", 2008, None, [-3.27, -3.03, -1.83, -2.28, -2.12]),
        ("VRT14", "0001047469-10-001033", 2009, None, [-3.71, -3.27, -3.03, -1.83, -2.28]),
        ("VRT16", "0001047469-11-001025", 2010, None, [-3.77, -3.71, -3.27, -3.03, -1.83]),
        ("VRT18", "0001047469-12-001298", 2011, None, [0.14, -3.77, -3.71, -3.27, -3.03]),
        ("VRT20", "0000875320-13-000009", 2012, None, [-0.50, 0.14, -3.77, -3.71, -3.27])]
item6 = {}                                      # fiscal year of the 10-K -> (source, its five periods)
SUPPORTS = "Item 6, the five-year selected financial data: total revenues, net loss or income, its per-share figure and the diluted shares"
# FY2001's 10-K is plain text: Item 6's own table (the figures before "Pro forma" amounts for the 2001 accounting changes)
p01 = path("0000912057-02-012962", "txt")
s0 = find(p01, "ITEM 6. SELECTED CONSOLIDATED FINANCIAL DATA (UNAUDITED)")
CHECK.setdefault(p01, []).append(lines(p01)[next(i for i in range(s0, s0 + 20) if lines(p01)[i].startswith("2001(1)"))])
rev, ni = text_row(p01, "Total revenue", s0, 5), text_row(p01, "Net loss....", s0, 5)
eps = text_row(p01, "Basic and diluted net loss per common share....", s0, 5)
i = next(i for i, x in enumerate(lines(p01)) if i > s0 and x.startswith("Basic and diluted weighted average number of"))
sh = text_row(p01, "common shares outstanding", i, 5)
assert eps == [-0.89, -0.51, -0.66, -0.83, -0.35], eps
source("VRT3", "0000912057-02-012962", p01, "Vertex FY2001 10-K", SUPPORTS)
item6[2001] = ("VRT3", {2001 - k: period(2001 - k, rev[k], ni[k], eps[k], sh[k], "VRT3") for k in range(5)})
for sid, acc, fy, hdr, want in TENK:
    p = path(acc, "10-K__*.rows.txt")
    hdr = hdr or " | ".join(str(fy - k) for k in range(5))
    s0 = next(i for i, x in enumerate(lines(p)) if re.sub(r"(\d{4}) ?\(\d\)", r"\1", x) == re.sub(r"\(\d\)", "", hdr))
    CHECK.setdefault(p, []).append(lines(p)[s0])
    rev, ni = row(p, REV, s0, 5), row(p, NI, s0, 5)
    if fy == 2011:                              # its table gives basic and diluted lines under one heading
        s1 = find(p, "Net income (loss) per share attributable to Vertex common shareholders:", s0)
        eps = row(p, ("Diluted",), s1, 5)
        sh = row(p, ("Diluted",), find(p, "Shares used in per share calculations:", s1), 5)
    else:
        eps, sh = row(p, EPS, s0, 5), row(p, SH, s0, 5)
    assert eps == want, (sid, eps)
    source(sid, acc, p, f"Vertex FY{fy} 10-K", SUPPORTS + ("; Item 5 (the listing and the dividend policy)" if fy >= 2006 else ""))
    item6[fy] = (sid, {fy - k: period(fy - k, rev[k], ni[k], eps[k], sh[k], sid) for k in range(5)})

vintages = []
for fy in range(2006, 2013):
    sid = item6[fy][0]
    periods = {}
    for y in range(fy - 9, fy + 1):             # the ten fiscal years to the latest one, each from the latest 10-K that reports it
        src_fy = max(k for k in item6 if k <= fy and y in item6[k][1])
        periods[str(y)] = dict(item6[src_fy][1][y])
    v = {"published": SOURCES[sid]["published"], "source": sid, "kind": "10-K", "fy_label": f"FY{fy}", "periods": periods,
         "carried_from": {y: q["source"] for y, q in periods.items() if q["source"] != sid},
         "eps_basis": "GAAP net loss or income per diluted share attributable to Vertex's common shareholders, as each 10-K prints it"}
    vintages.append(v)

# ── the Q4 releases: each year from the release until its 10-K (the CHTR q4_actuals encoding) ────────────────────────────────────
Q4 = [("VRT9", "0001104659-08-008969", 2007, [-0.66, -0.22, -3.03, -1.83]), ("VRT11", "0001104659-09-007673", 2008, [-0.96, -0.66, -3.27, -3.03]),
      ("VRT13", "0001104659-10-004957", 2009, [-0.85, -0.96, -3.70, -3.27]), ("VRT15", "0001104659-11-004832", 2010, [-0.90, -0.86, -3.77, -3.71]),
      ("VRT17", "0001104659-12-006229", 2011, [0.74, -0.90, 0.14, -3.77]), ("VRT19", "0001104659-13-005550", 2012, [-0.35, 0.74, -0.50, 0.14])]
PS = ("Net income (loss) per share attributable to Vertex common shareholders:", "Net loss per share attributable to Vertex common shareholders:")
R_EPS = ("Basic and diluted net loss per common share", "Basic and diluted net loss per common share attributable to Vertex common shareholders")
R_NI = ("Net loss", "Net loss attributable to Vertex", "Net income (loss) attributable to Vertex")


def release(acc, cols, want, sid):
    """A release's statement of operations: revenue, net loss or income, diluted EPS and shares, in its own columns."""
    p = path(acc, "EX-99.1__*.rows.txt")
    s0 = next(i for i, x in enumerate(lines(p)) if x.split("|")[0].strip() in REV and x.count("|") == cols)
    rev, ni = row(p, REV, s0, cols), row(p, R_NI, s0, cols)
    ps = [i for i, x in enumerate(lines(p)) if i > s0 and x in PS]
    if ps:
        eps = row(p, ("Diluted",), ps[0], cols)
        sh = row(p, ("Diluted",), find(p, "Shares used in per share calculations:", ps[0]), cols)
    else:
        eps, sh = row(p, R_EPS, s0, cols), row(p, SH, s0, cols)
    assert eps == want, (sid, eps)
    return p, rev, ni, eps, sh


q4_actuals = []
for sid, acc, fy, want in Q4:
    p, rev, ni, eps, sh = release(acc, 4, want, sid)
    day = source(sid, acc, p, f"Vertex Q4 {fy} release (8-K, exhibit 99.1)", f"the consolidated statement of operations for the fourth "
                 f"quarter and the year {fy}" + ("; the reconciliation of GAAP to non-GAAP for the year; the impairment note" if fy == 2011 else ""))
    q4_actuals.append({"published": day, "source": sid, "fy": fy, "period": period(fy, rev[2], ni[2], eps[2], sh[2], sid),
                       "quarter_eps_diluted": eps[0], "prior_quarter_eps_diluted": eps[1]})
    if fy == 2009:
        q4_actuals[-1]["note"] = "the release prints $(3.70) for the year; the 10-K's figure replaces it"

# ── the one-off test of 2011, on the lines the Q4 2011 release lists (every listed line summed, recurring lines left out: AMD 2010-2013) ─
p = path("0001104659-12-006229", "EX-99.1__*.rows.txt")
s0 = find(p, "Reconciliation of GAAP to Non-GAAP Financial Information-Twelve Months")
CHECK.setdefault(p, []).append(lines(p)[s0])
hdr = lines(p)[find(p, "Twelve Months Ended December 31, 2011", s0) + 2]
assert hdr == ("GAAP | Alios Transaction | Stock-based Compensation Expense | September 2009 Financial Transactions | Mitsubishi Tanabe "
               "Milestone | Intangible Asset Impairment Charge, Net of Tax | Restructuring Expense | Non-GAAP"), hdr
CHECK[p].append(hdr)
c = row(p, ("Net income attributable to Vertex",), s0, 8)
shares = item6[2011][1][2011]["diluted_shares_m"]
e = row(p, ("Diluted",), s0, 2)
assert round(sum(c[:7]), 3) == c[7] and e == [0.14, 0.08]
LINES = [("alios", "Alios Transaction", c[1], True), ("stock_compensation", "Stock-based Compensation Expense", c[2], True),
         ("september_2009", "September 2009 Financial Transactions", c[3], False), ("mitsubishi", "Mitsubishi Tanabe Milestone", c[4], False),
         ("impairment", "Intangible Asset Impairment Charge, Net of Tax", c[5], False), ("restructuring", "Restructuring Expense", c[6], False)]
one = round(sum(v for _, _, v, rec in LINES if not rec) / 1e3, 3)
income = round(c[0] / 1e3, 3)
without = round(income + one, 3)
test = {"published": SOURCES["VRT17"]["published"], "source": "VRT17", "fy": 2011, "income_m": income, "eps_diluted": e[0],
        "lines": [{"key": k, "label": lab, "adjustment_m": round(v / 1e3, 3), "recurring": rec} for k, lab, v, rec in LINES],
        "one_off_adjustment_m": one, "income_without_m": without, "eps_without": round(without / shares, 2), "diluted_shares_m": shares,
        "distorted": one < 0 and -one > without, "company_non_gaap_eps": e[1], "figure_without_published": None,
        "quotes": [quote(p, "including $250.0 million in collaborative milestone payments from Janssen and a $65.0 million milestone payment from "
                            "Mitsubishi Tanabe related to approval and commercialization of TELAVIC in Japan"),
                   quote(p, "resulting in a $105.8 million impairment charge. In connection with this impairment charge, the company recorded a "
                            "credit of $32.7 million in its provision for income taxes.")],
        "note": ("adjustment_m is what the company adds to GAAP net income attributable to Vertex, after tax (a benefit is negative). Recurring "
                 "lines are left out of the test: stock-based compensation (every period) and the consolidation of Alios (every period from June "
                 "2011). The company's $0.08 also removes both, so it is not a figure excluding only one-offs.")}
assert test["distorted"] and without == -171.756, test
k11 = path("0001047469-12-001298", "10-K__*.rows.txt")
test["10k_quote"] = {"published": SOURCES["VRT18"]["published"], "source": "VRT18",
                     "quote": quote(k11, "was related to $250.0 million in milestone payments that we recognized in 2011 for which there were no "
                                         "comparable revenues in 2010")}

# ── the interim periods: each Q1-Q3 release's year to date; never a year (the CTVA 2017 rule) ────────────────────────────────────
INT = [("0001104659-07-077730", 2007, 3, [-0.82, -0.46, -2.38, -1.64]), ("0001104659-08-025638", 2008, 1, [-0.72, -0.64]),
       ("0001104659-08-048953", 2008, 2, [-0.66, -0.91, -1.37, -1.56]), ("0001104659-08-065970", 2008, 3, [-0.93, -0.82, -2.30, -2.38]),
       ("0001104659-09-024599", 2009, 1, [-1.04, -0.72]), ("0001104659-09-047401", 2009, 2, [-0.99, -0.66, -2.03, -1.37]),
       ("0001104659-09-060365", 2009, 3, [-0.84, -0.93, -2.86, -2.30]), ("0001104659-10-021007", 2010, 1, [-0.83, -1.04]),
       ("0001104659-10-040183", 2010, 2, [-1.00, -0.99, -1.83, -2.03]), ("0001104659-10-053530", 2010, 3, [-1.04, -0.84, -2.87, -2.86]),
       ("0001104659-11-025328", 2011, 1, [-0.87, -0.83]), ("0001104659-11-041536", 2011, 2, [-0.85, -1.00, -1.72, -1.83]),
       ("0001104659-11-058469", 2011, 3, [1.02, -1.04, -0.63, -2.87]), ("0001104659-12-029068", 2012, 1, [0.43, -0.87]),
       ("0001104659-12-052252", 2012, 2, [-0.31, -0.85, 0.12, -1.72]), ("0001104659-12-073222", 2012, 3, [-0.27, 1.02, -0.15, -0.63]),
       ("0000875320-13-000019", 2013, 1, [-1.43, 0.43]), ("0000875320-13-000036", 2013, 2, [-0.26, -0.31, -1.67, 0.12]),
       ("0000875320-13-000042", 2013, 3, [-0.54, -0.27, -2.20, -0.15])]
interims = []
for n, (acc, fy, q, want) in enumerate(INT):
    sid = f"VRT{21 + n}"
    p, rev, ni, eps, sh = release(acc, 2 if q == 1 else 4, want, sid)
    k = 0 if q == 1 else 2
    day = source(sid, acc, p, f"Vertex Q{q} {fy} release (8-K, exhibit 99.1)", "the consolidated statement of operations: diluted loss or "
                 "earnings per share for the quarter and the year to date and their year-ago columns")
    interims.append({"published": day, "source": sid, "fy": fy, "q": q, "months": 3 * q, "quarter_eps_diluted": eps[0],
                     "ytd_eps_diluted": eps[k], "prior_ytd_eps_diluted": eps[k + 1], "ytd_net_income_m": round(ni[k] / 1e3, 3)})
assert [x["published"] for x in interims] == sorted(x["published"] for x in interims)

# ── 1993: the one earlier profit any filing on EDGAR prints, before every ten-year history of the range (1997 at the earliest) ─────
p96, p97 = path("0000950135-97-001385", "txt"), path("0001047469-98-011760", "txt")
s0 = find(p96, "ITEM 6. SELECTED CONSOLIDATED FINANCIAL DATA")
e96 = text_row(p96, "Net (loss) profit per common share", s0, 6)
n96 = text_row(p96, "Net (loss) profit ....", s0, 6)
assert e96 == [-2.13, -2.13, -1.25, -1.11, 0.16, -0.70], e96
source("VRT1", "0000950135-97-001385", p96, "Vertex FY1996 10-K405", "Item 6, 1992-1996: net loss or profit and its per-share figure")
s0 = find(p97, "ITEM 6. SELECTED CONSOLIDATED FINANCIAL DATA")
i = next(i for i, x in enumerate(lines(p97)) if i > s0 and x.startswith("Basic and diluted net (loss) earnings per common"))
e97 = text_row(p97, "share....", i, 5)
assert e97 == [-0.82, -2.13, -1.25, -1.11, 0.16], e97
source("VRT2", "0001047469-98-011760", p97, "Vertex FY1997 10-K405", "Item 6, 1993-1997: net loss or earnings per share")
early = {"published": SOURCES["VRT1"]["published"], "source": "VRT1", "fy": 1993, "eps_as_printed": e96[4], "net_income_m": round(n96[4] / 1e3, 3),
         "other_years": {"1992": e96[5], "1994": e96[3], "1995": e96[2], "1996": e96[1]}, "repeated_in": "VRT2",
         "note": ("as first printed (no later stock split or restatement applied); more than ten fiscal years before the latest year of the "
                  "first vintage below, so it enters no history")}

# ── the listing, the dividend policy, the split ──────────────────────────────────────────────────────────────────────────────
listings, no_dividend = [], []
for fy in range(2006, 2013):
    sid = item6[fy][0]
    p = path(SOURCES[sid]["accession"], "10-K__*.rows.txt")
    q = next(x for x in lines(p) if x.startswith("Our common stock is traded on The "))
    listings.append({"published": SOURCES[sid]["published"], "source": sid, "quote": quote(p, q.split(" The following table")[0])})
    q = next(x for x in lines(p) if x.startswith("We have never declared or paid any cash dividends on our common stock"))
    no_dividend.append({"published": SOURCES[sid]["published"], "source": sid, "quote": quote(p, q.split(". ")[0].rstrip(".") + ".")})
p = path("0000912057-02-012962", "txt")
splits = [{"published": SOURCES["VRT3"]["published"], "source": "VRT3", "effective": "2000-08-24", "ratio": 2.0,
           "quote": quote(p, "In August 2000, the Company effected a two-for-one stock split of all common"),
           "note": "Yahoo's one split factor (2:1 on its effective date); every per-share figure of the vintages is after it"}]

# ── the model's facts (retro/README.md, "VRTX 2008-2013": the owner keeps 2011 as the anchor) ─────────────────────────────────────
T_REV, T_PROD = ("Total revenues",), ("Product revenues, net",)
T_RD = ("Research and development", "Research and development expenses", "Research and development expenses (R&D)")
T_SGA = ("Sales, general and administrative", "Sales, general and administrative expenses", "Sales, general & administrative expenses (SG&A)",
         "Sales, general and administrative expenses (SG&A)")
T_TAX = ("Provision for income taxes", "Provision for income taxes (Note 3)", "Provision for (benefit from) income taxes",
         "Provision for (benefit from) income taxes (Note 3)", "Provision for (benefit from) income taxes (Note 4)",
         "Provision for (benefit from) income taxes (Note 1)", "Provision for (benefit from) income taxes (Note 2)")
g2 = lambda a, b: round((b / a - 1) * 100, 2)


def pretax_labels(p, s0):
    """Income before income taxes: its own row, or (2001-2010: no tax in any year) the loss from continuing operations before accounting
    changes, or the net loss where a filing prints no other line."""
    firsts = [x.split("|")[0].strip() for x in lines(p)[s0:s0 + 40]]
    for pre in ("Income (loss) before provision for", "Loss from continuing operations before cumulative effect", "Loss before cumulative effect", "Net loss"):
        hit = [x for x in firsts if x.startswith(pre) and "per" not in x]
        if hit:
            return (hit[0],)
    raise AssertionError(p)


def table_start(p, fy):
    hdr = " | ".join(str(fy - k) for k in range(5))
    return next(i for i, x in enumerate(lines(p)) if re.sub(r"\(\d\)", "", x) == hdr)


# rule T: the ten annual changes 2001-2010 of the vintage public on the first built date (the FY2010 10-K's decade), each change from the
# latest 10-K, public by then, whose five-year data report both years (the AMD encoding)
rule_t_pairs, by_10k = {}, {}
for fy in range(2004, 2011):
    sid = item6[fy][0]
    p = path(SOURCES[sid]["accession"], "10-K__*.rows.txt")
    s0 = table_start(p, fy)
    cols = [row(p, lab, s0, 5) for lab in (T_REV, T_RD, T_SGA, pretax_labels(p, s0))]
    assert not any(x.startswith("Product") and x.count("|") == 5 for x in lines(p)[s0:s0 + 12]), (fy, "a product line: other revenue differs from total")
    by_10k[fy] = {fy - k: {"revenue_m": round(cols[0][k] / 1e3, 3), "product_m": 0.0, "rd_m": round(cols[1][k] / 1e3, 3),
                           "sga_m": round(cols[2][k] / 1e3, 3), "pretax_m": round(cols[3][k] / 1e3, 3)} for k in range(5)}
for y in range(2001, 2011):
    fy = max(k for k in by_10k if y in by_10k[k] and y - 1 in by_10k[k])
    rule_t_pairs[str(y)] = {"source": item6[fy][0], "prior": by_10k[fy][y - 1], "year": by_10k[fy][y]}
UNITS = {"revenue": (1, False, "total revenue growth, %"), "other_revenue": (1, False, "royalty and collaborative revenue growth (total less "
         "product), %; no product revenue in 2000-2010, so it equals total revenue there"), "rd": (1, True, "research and development expense growth, %"),
         "opex_gap": (1, True, "growth of R&D plus SG&A less revenue growth, points"), "pretax_margin": (10, False, "pre-tax margin change, bp")}
vals = {k: {} for k in UNITS}
for y, q in rule_t_pairs.items():
    a, b = q["prior"], q["year"]
    vals["revenue"][y] = g2(a["revenue_m"], b["revenue_m"])
    vals["other_revenue"][y] = g2(a["revenue_m"] - a["product_m"], b["revenue_m"] - b["product_m"])
    vals["rd"][y] = g2(a["rd_m"], b["rd_m"])
    vals["opex_gap"][y] = round(g2(a["rd_m"] + a["sga_m"], b["rd_m"] + b["sga_m"]) - vals["revenue"][y], 2)
    vals["pretax_margin"][y] = round((b["pretax_m"] / b["revenue_m"] - a["pretax_m"] / a["revenue_m"]) * 1e4, 1)
rule_t = {}
for k, (unit, lower, what) in UNITS.items():
    v = sorted(vals[k].values())
    med, worst, best = (v[4] + v[5]) / 2, (v[-1] if lower else v[0]), (v[0] if lower else v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[k] = {"unit": unit, "lower_is_better": lower, "what": what, "values": vals[k],
                 "thresholds": {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}}

# the quarterly prints (Q3 2011 as the print before the first; Q4 2011 to Q3 2013), each from its release's own statement of operations
NEXT = {1: 2, 2: 3, 3: 4, 4: 1}
prints = []
for acc, fy, q in [(a, y, n) for a, y, n, _ in INT if (y, n) >= (2011, 3)] + [(a, y, 4) for _, a, y, _ in Q4 if y >= 2011]:
    sid = next(k for k, x in SOURCES.items() if x["accession"] == acc)
    p = path(acc, "EX-99.1__*.rows.txt")
    cols = 2 if q == 1 else 4
    st = next(i for i, x in enumerate(lines(p)) if re.match(r"(\d+ )?(Condensed )?Consolidated Statements? of Operations", x, re.I)
              and any(y.startswith("Product revenues, net |") for y in lines(p)[i:i + 14]))
    f = lambda labs: row(p, labs, st, cols)
    pt = next(x.split("|")[0].strip() for x in lines(p)[st:] if x.startswith(("Income (loss) before", "Loss before")) and x.count("|") == cols)
    rev, prod, rd, sga, pti, tax = f(T_REV), f(T_PROD), f(T_RD), f(T_SGA), f((pt,)), f(T_TAX)
    _, _, _, eps, sh = release(acc, cols, next(w for a, y, n, w in INT if a == acc) if q != 4 else next(w for _, a, y, w in Q4 if a == acc), sid)
    cash = next(num(x.split("|")[1]) for x in lines(p) if x.startswith("Cash, cash equivalents and marketable securities |"))
    cl = next(x for x in lines(p) if x.startswith("Cash, cash equivalents and marketable securities |"))
    nl = next(x for x in lines(p) if x.startswith("Convertible notes (due 2015)"))
    CHECK[p] += [cl, nl]
    m = lambda v: round(v / 1e3, 3)
    raw = {"rev_m": m(rev[0]), "rev_prior_m": m(rev[1]), "ps_m": m(prod[0]), "ps_prior_m": m(prod[1]), "rd_m": m(rd[0]), "rd_prior_m": m(rd[1]),
           "sga_m": m(sga[0]), "sga_prior_m": m(sga[1]), "pti_m": m(pti[0]), "pti_prior_m": m(pti[1]), "eps_q": eps[0], "eps_q_prior": eps[1],
           "dil_sh_m": m(sh[0]), "cash_m": m(cash), "notes_m": m(num(nl.split("|")[1]))}
    r = raw
    r1 = lambda x: round(round(x, 2), 1)
    mg = lambda a, b: a / b * 100
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": SOURCES[sid]["published"], "source": sid, "release": SOURCES[sid]["filed"][:10],
          "release_time": SOURCES[sid]["filed"], "raw": raw, "sales_b": round(r["rev_m"] / 1e3, 4), "sales_pct": r1((r["rev_m"] / r["rev_prior_m"] - 1) * 100),
          "other_pct": r1(((r["rev_m"] - r["ps_m"]) / (r["rev_prior_m"] - r["ps_prior_m"]) - 1) * 100), "rd_pct": r1((r["rd_m"] / r["rd_prior_m"] - 1) * 100),
          "opex_gap_pp": r1(((r["rd_m"] + r["sga_m"]) / (r["rd_prior_m"] + r["sga_prior_m"]) - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100),
          "pretax_margin": round(mg(r["pti_m"], r["rev_m"]), 2),
          "pretax_margin_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
          "next_print": f"the Q{NEXT[q]} {fy + (q == 4)} release"}
    if q == 4:
        a = {"fy": fy, "eps_gaap": eps[2], "revenue_m": m(rev[2]), "revenue_prior_m": m(rev[3]), "product_m": m(prod[2]), "product_prior_m": m(prod[3]),
             "pretax_m": m(pti[2]), "tax_m": m(tax[2]), "diluted_shares_m": m(sh[2])}
        pr["fy_actual"] = a
    prints.append(pr)
prints.sort(key=lambda x: x["published"])
assert [x["quarter"] for x in prints] == ["Q3 2011", "Q4 2011", "Q1 2012", "Q2 2012", "Q3 2012", "Q4 2012", "Q1 2013", "Q2 2013", "Q3 2013"]

# the revenue guides in numbers, each on the line it names (the MRNA encoding); Vertex guides no EPS and no margin
GUIDES = [("VRT17", 2012, "incivek", [1.5, 1.7], "Vertex expects that full-year 2012 INCIVEK net revenues will be in the range of $1.5 billion to $1.7 billion."),
          ("VRT34", 2012, None, "a reaffirmation in words: the range of the Q4 2011 release stands", "Vertex today reiterated its financial guidance, as provided on February 2, 2012."),
          ("VRT35", 2012, "incivek", [1.1, 1.25], "The company expects full-year 2012 INCIVEK net revenues to be in the range of $1.1 billion to $1.25 billion."),
          ("VRT36", 2012, "incivek", [1.1, 1.25], "Vertex is today reiterating its guidance for full-year 2012 INCIVEK net revenues to be in the range of $1.1 billion to $1.25 billion."),
          ("VRT19", 2013, "revenue", [1.1, 1.25], "Vertex expects full-year 2013 total revenues to be in the range of $1.10 billion to $1.25 billion, including full-year 2013 KALYDECO net revenues of $280 million to $320 million."),
          ("VRT37", 2013, "revenue", [1.1, 1.25], "The company today reiterated its financial guidance for total 2013 revenues to be in the range of $1.10 billion to $1.25 billion."),
          ("VRT38", 2013, "revenue", [1.1, 1.2], "The company now expects total 2013 revenues to be in the range of $1.10 billion to $1.2 billion."),
          ("VRT39", 2013, "revenue", [1.0, 1.05], "The company now expects lower 2013 total net revenues in the range of $1.0 billion to $1.05 billion.")]
guides = []
for sid, fy, basis, x, q in GUIDES:
    p = path(SOURCES[sid]["accession"], "EX-99.1__*.rows.txt")
    g = {"published": SOURCES[sid]["published"], "source": sid, "fy": fy, "quote": quote(p, q), "field": basis is not None}
    g.update({"kind": "fy", "basis": basis, "usd_b": x} if basis else {"why": x})
    guides.append(g)
quote(path("0001104659-12-006229", "EX-99.1__*.rows.txt"), "2011 INCIVEK net revenues of $950.9 million")   # all of 2011's product revenue

# the vintages' model fields: the history from FY2011 (1997-2010 are losses: the MU, NEM and MRNA cut), a loss year excluded with its own days
WORDS = {2011: "We believe that sales of INCIVEK will be subject to some seasonal fluctuations as, for example, historically fewer patients have started treatment "
               "for HCV infection during late November and December than during other periods of the year.",
         2012: "may be affected by, among other factors, seasonality and the timing of orders from our significant customers."}
for v in vintages[-3:]:
    fy = int(v["fy_label"][2:])
    p = path(SOURCES[v["source"]]["accession"], "10-K__*.rows.txt")
    ys = [y for y in range(2011, fy + 1)]
    v["last_reported"] = fy
    v["eps_normalized"] = {str(y): v["periods"][str(y)]["eps_diluted"] for y in ys if v["periods"][str(y)]["eps_diluted"] > 0}
    v["eps_excluded"] = {str(y): f"a GAAP loss, $({-v['periods'][str(y)]['eps_diluted']:.2f}) a diluted share, in the {v['fy_label']} 10-K" for y in ys
                         if v["periods"][str(y)]["eps_diluted"] < 0}
    v["revenue_usd_b"] = {str(y): round(v["periods"][str(y)]["revenue_m"] / 1e3, 4) for y in ys}
    v["diluted_shares_m"] = {str(y): v["periods"][str(y)]["diluted_shares_m"] for y in ys}
    v["competition_quote"] = quote(p, "Our competitors may develop or commercialize more effective, safer or more affordable products than we are able to "
                                      "develop or commercialize or obtain more effective patent protection")
    v["no_dividend_quote"] = next(x["quote"] for x in no_dividend if x["source"] == v["source"])
    if fy in WORDS:
        v["season_quote"] = quote(p, WORDS[fy])
    prod = {}
    if ys:
        s0 = table_start(p, fy)
        pv = row(p, T_PROD, s0, 5)
        prod = {fy - k: m(pv[k]) for k in range(5)}
        # the last year's pre-tax income and tax: the income statement's own rows (the FY2012 10-K's Item 6 omits them)
        s1 = next(i for i, x in enumerate(lines(p)) if x.startswith("Income (loss) before provision for") and x.count("|") >= 3)
        pre = [num(c) for c in lines(p)[s1].split("|")[1:]]
        k0 = pre.index(next(x for x in pre if m(x) == next(a["fy_actual"] for a in prints if a["fy"] == fy and a["q"] == 4)["pretax_m"]))
        CHECK[p].append(lines(p)[s1])
        rv, rv0 = v["periods"][str(fy)]["revenue_m"], v["periods"][str(fy - 1)]["revenue_m"]
        v["prev_fy_pretax_margin"] = round(m(pre[k0]) / rv * 100, 2)
        v["prev_fy_sales_growth"] = round((rv / rv0 - 1) * 100, 1)
        o, o0 = rv - prod[fy], rv0 - prod[fy - 1]
        v["groups"] = [["Net product revenues", round(prod[fy] / 1e3, 4), round((prod[fy] / prod[fy - 1] - 1) * 100, 1) if prod[fy - 1] else None],
                       ["Royalty and collaborative", round(o / 1e3, 4), round((o / o0 - 1) * 100, 1)]]
        v["groups_basis"] = f"FY{fy} revenues (net product revenues; royalty and collaborative revenues)"
        a11 = next(a["fy_actual"] for a in prints if a["quarter"] == "Q4 2011")
        v.update(check_year=2011, check_pretax_margin=round(a11["pretax_m"] / a11["revenue_m"] * 100, 2), tax_rate=round(a11["tax_m"] / a11["pretax_m"], 4))
    v["product_usd_b"] = {str(y): round(prod[y] / 1e3, 4) for y in ys}

facts = {
    "_doc": ("Point-in-time fact sheet for VRTX (Vertex Pharmaceuticals Incorporated, CIK 875320), generated by retro/generators/vrtx/gen_vrtx.py "
             "from the filings; every value is tied to a source and becomes visible only on or after its 'published' date (EDGAR's acceptance "
             "time in ET: accepted at or after 16:00, the next trading day). Every fiscal year of every ten-year history public to 2013-12-31 is a "
             "loss except 2011 ($0.14 diluted), which the one-off test excludes. The owner keeps 2011 as the anchor (build_vrtx.py, OWNER_KEEPS; "
             "retro/README.md, \"VRTX 2008-2013\") for the dates to 2013-12-31, so of 2008-2013 the dates before the Q4 2011 release are refused and "
             "those after it are built. Keys ending in _2012, and the prints and guides to 2013, are read by build_vrtx_2012.py only."),
    "ticker": "VRTX", "company": ISSUER,
    "price_basis": ("Yahoo's VRTX series is Vertex's Nasdaq common stock from 1991-07-24, with one split factor (2:1 on 2000-08-24) and no "
                    "dividend; the closes of 2008-2013 are as traded."),
    "series_start": "1991-07-24",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][3:]))),
    "history_vintages": vintages, "q4_actuals": q4_actuals, "one_off_tests": [test], "interims": interims, "before_the_history": [early],
    "listings": listings, "no_dividend": no_dividend, "splits": splits, "company_names": [],
    "prints": prints, "guides": guides, "dividends": [], "events": [], "history_start_2012": 2011,
    "rule_t_2012": rule_t, "rule_t_2012_pairs": rule_t_pairs,
}
out = A.out or os.path.join(REPO, "retro", "facts", "VRTX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_vrtx.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(vintages)} vintages, {len(q4_actuals)} Q4 releases, {len(interims)} interims; "
      f"checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
