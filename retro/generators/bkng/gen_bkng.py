#!/usr/bin/env python3
"""Generate retro/facts/BKNG.json (2008-2009) from priceline.com Incorporated's own filings (edgar.py's converted documents).

Every raw figure is read from its labelled row of a named table in its own filing (the row text is kept in the fact and written to the
verbatim checklist); a release's statements print the current quarter first and the year-ago quarter second (the header is asserted),
and its statistical data are read by the quarter each column names. Every rate, margin, change and rule-T value is computed, except
where the 10-K publishes a growth rate beside rounded levels (each quoted). Every quoted sentence is asserted present in its own filing
word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read.
The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1075531 <dir>
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-K 10-Q 10-Q/A
    python3 retro/tools/edgar.py fetch 1075531 <dir> --from 1999-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A 424B4

    python3 -I retro/generators/bkng/gen_bkng.py --filings <dir> [--out retro/facts/BKNG.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_bkng.json

(The 2010 filings of the fetch are listed only; nothing after 2009-12-31 is read. A later batch appends to this sheet with its own
generator and asserts every fact here unchanged.)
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
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1075531
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("BKNG")
off = chart["meta"]["gmtoffset"]
CLOSE = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c
         for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None}
TDAYS = sorted(CLOSE)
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
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:160])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$? ?[\d,]*\.?\d+%?\)?%?$|^[—–-]$")


def rows(p, label, anchor=None, stop=None, n=None):
    """Every row of a converted filing whose first cell matches `label` (a regex) and whose other cells are numbers (n of them, if
    given), after the last line matching `anchor` that is followed by such a row, up to a line matching `stop`."""
    lines = text(p)[1]
    i = 0
    if anchor:
        i = next((k for k in range(len(lines)) if re.search(anchor, lines[k])), None)
        assert i is not None, (p, anchor)
    out = []
    for k in range(i, len(lines)):
        if stop and k > i and re.search(stop, lines[k]):
            break
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                out.append((vals, lines[k]))
    return out


def row(p, label, **kw):
    got = rows(p, label, **kw)
    assert got, (os.path.basename(p), label, kw)
    CHECK.setdefault(p, []).append(got[0][1])
    return got[0]


def trow(p, label, n, nth=0):
    """A row of a plain-text filing (dot leaders, columns by spaces): the nth line starting with `label` that ends in n numbers."""
    hits = []
    for ln in text(p)[1]:
        m = re.match(r"\s*" + label + r"[ .]*((?:\s+\$?\s*\(?[\d,]+\)?(?![\d.%]))+)\s*(?:\(?[\d.]+%\)?)?\s*$", ln)
        if m:
            v = [num(x) for x in re.findall(r"\(?[\d,]+\)?", m.group(1))]
            if len(v) == n:
                hits.append((v, ln.strip()))
    assert len(hits) > nth, (p, label, n)
    s = re.sub(r"\s+", " ", hits[nth][1])
    CHECK.setdefault(p, []).append(s)
    return hits[nth][0], s


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day.
    (Before May 2002 EDGAR gives the date only, stored as midnight ET.)"""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {day} (EDGAR gives the date only)"
    elif (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mbp = lambda x0, s0, x1, s1: round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)

# ── sources ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
ACC = {"F2001": "0001005477-02-001441", "F2002": "0001047469-03-011145", "F2003": "0001104659-04-007430",
       "F2004": "0001104659-05-011153", "F2005": "0001104659-06-014649", "F2006": "0001104659-07-015407",
       "F2007": "0001104659-08-014464", "F2008": "0001104659-09-011154"}
SID = {k: src(s, ACC[k], f"priceline.com FY{k[1:]} 10-K", t) for k, s, t in (
    ("F2001", "PC1", "rule T: 2000 against 1999 (room nights, advertising)"),
    ("F2002", "PC2", "rule T: 1999 against 1998 (Item 6), 2001 against 2000 (room nights, advertising), 2002 room nights"),
    ("F2003", "PC3", "rule T: 2000 against 1999 (Item 6), 2002 against 2001 (advertising); the listing; the one-for-six reverse split"),
    ("F2004", "PC4", "rule T: 2001 against 2000 (Item 6), 2003 against 2002 (gross bookings, room nights, advertising)"),
    ("F2005", "PC5", "rule T: 2002 against 2001 (Item 6), 2004 against 2003 (gross bookings, room nights, advertising)"),
    ("F2006", "PC6", "history vintage FY2006; rule T: 2003-2006 (Item 6), 2005 and 2006 (gross bookings, room nights, advertising); the "
                     "tax benefits of 2005 and 2006; the 'why'"),
    ("F2007", "PC10", "history vintage FY2007; the 'why'"), ("F2008", "PC15", "history vintage FY2008; the 'why'"))}
D = {k: path(a, "10-K__*.txt" if k in ("F2001", "F2002") else "10-K__*.rows.txt") for k, a in ACC.items()}

REL = {"Q2 2007": ("0001104659-07-059980", "PC7"), "Q3 2007": ("0001104659-07-081499", "PC8"),
       "Q4 2007": ("0001104659-08-010994", "PC9"), "Q1 2008": ("0001104659-08-031553", "PC11"),
       "Q2 2008": ("0001104659-08-050350", "PC12"), "Q3 2008": ("0001104659-08-069020", "PC13"),
       "Q4 2008": ("0001104659-09-010611", "PC14"), "Q1 2009": ("0001104659-09-031509", "PC16"),
       "Q2 2009": ("0001104659-09-048437", "PC17"), "Q3 2009": ("0001104659-09-064036", "PC18")}
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"priceline.com {qq} earnings release (8-K, exhibit 99.1)",
        f"{qq} print: statements of operations, balance sheet, statistical data (gross bookings, room nights), guidance")
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
B8 = {qq: path(acc, "8-K__*.rows.txt") for qq, (acc, _) in REL.items()}

# ── prices as traded: every closing price an 8-K of the range states, against the price series on that day's share basis ──
PRICE_CHECKS = {}
fx = retro_tool.split_factor(chart, "2007-11-07")
assert all(retro_tool.split_factor(chart, d) == fx for d in ("2003-06-16", "2009-12-31"))
for qq in REL:
    m = re.search(r"([A-Z][a-z]+ \d+, 200\d) closing stock price of \$([\d.]+\d)", text(B8[qq])[0])
    if m:
        d = dt.datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
        quote(B8[qq], m.group(0))
        assert abs(round(CLOSE[d] * fx, 2) - float(m.group(2))) < 0.011, (qq, d, CLOSE[d] * fx, m.group(2))
        PRICE_CHECKS[d] = float(m.group(2))
assert len(PRICE_CHECKS) == 9, PRICE_CHECKS

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04, the FY2006 10-K): each change from the latest filing
# published by then that reports both years, as published; the company began in July 1997 and has no revenue that year ──
RT = {k: {"unit": u, "lower_is_better": lo, "values": {}, "raw": {}}
      for k, u, lo in (("bookings", 1, False), ("nights", 1, False), ("gross_margin", 10, False), ("adv_gap", 1, True),
                       ("op_margin", 10, False))}
SEL_YEARS = {"F2002": [2002, 2001, 2000, 1999, 1998], "F2003": [2003, 2002, 2001, 2000, 1999], "F2004": [2004, 2003, 2002, 2001, 2000],
             "F2005": [2005, 2004, 2003, 2002, 2001], "F2006": [2006, 2005, 2004, 2003, 2002]}
SEL = {}
for f in SEL_YEARS:
    p = D[f]
    if f == "F2002":
        got = [trow(p, lab, 5) for lab in ("Total revenues", "Gross profit", "Operating loss")]
    else:
        assert any(ln.strip().startswith(" | ".join(map(str, SEL_YEARS[f]))) for ln in text(p)[1]), f
        got = [row(p, lab, n=5) for lab in ("Total revenues", "Gross profit", r"Operating income \(loss\)")]
    SEL[f] = dict(zip(("rev", "gp", "oi"), [g[0] for g in got]), rows=[g[1] for g in got])
for y, f in {1999: "F2002", 2000: "F2003", 2001: "F2004", 2002: "F2005", 2003: "F2006", 2004: "F2006", 2005: "F2006",
             2006: "F2006"}.items():
    i1, i0, s = SEL_YEARS[f].index(y), SEL_YEARS[f].index(y - 1), SEL[f]
    for k, key, r in (("gross_margin", "gp", 1), ("op_margin", "oi", 2)):
        RT[k]["raw"][str(y)] = {"source": SID[f], ("gross_profit_k" if key == "gp" else "op_income_k"): [s[key][i0], s[key][i1]],
                                "revenue_k": [s["rev"][i0], s["rev"][i1]], "rows": [s["rows"][0], s["rows"][r]]}
        RT[k]["values"][str(y)] = mbp(s[key][i0], s["rev"][i0], s[key][i1], s["rev"][i1])

# gross bookings: no 10-K of the decade reports a year before 2002; from 2004 each 10-K states the growth rate beside rounded levels
for y, f, q, v in (
        (2003, "F2004", "Gross Bookings declined 5.5% for the twelve months ended December 31, 2003, as compared to the same period in 2002", -5.5),
        (2004, "F2005", "Gross Bookings increased by 51.9% for the twelve months ended December 31, 2004, as compared to the same period in 2003", 51.9),
        (2005, "F2006", "Gross bookings increased by 32.0% for the year ended December 31, 2005, compared to the same period in 2004", 32.0),
        (2006, "F2006", "Gross bookings increased by 49.1% for the year ended December 31, 2006, compared to the same period in 2005", 49.1)):
    RT["bookings"]["raw"][str(y)] = {"source": SID[f], "stated_pct": v, "quote": quote(D[f], q)}
    RT["bookings"]["values"][str(y)] = v
# hotel room nights: millions as rounded in the sentences and table to 2003, then the stated growth rates
for y, f, qs, v in (
        (2000, "F2001", ["During the twelve months ended December 31, 2000, we sold approximately 4.6 million, 1.7 million and 1.8 million "
                         "airline tickets, hotel room nights and rental car days, respectively. During the twelve months ended December 31, "
                         "1999, we sold approximately 2.0 million and 500,000 airline tickets and hotel room nights, respectively."], [0.5, 1.7]),
        (2001, "F2002", ["During the twelve months ended December 31, 2001, we sold approximately 4.5 million, 2.8 million and 3.1 million "
                         "airline tickets, hotel room nights and rental car days, respectively. During the twelve months ended December 31, "
                         "2000, we sold approximately 4.6 million, 1.7 million and 1.8 million airline tickets, hotel room nights and rental "
                         "car days, respectively."], [1.7, 2.8]),
        (2002, "F2002", ["During the twelve months ended December 31, 2002, we sold approximately 2.9 million, 4.1 million and 2.8 million "
                         "airline tickets, hotel room nights and rental car days, respectively. During the twelve months ended December 31, "
                         "2001, we sold approximately 4.5 million, 2.8 million and 3.1 million airline tickets, hotel room nights and rental "
                         "car days, respectively."], [2.8, 4.1]),
        (2003, "F2004", ["December 31, 2003 | 1.8 million | 5.7 million | 3.7 million | 1,101.3 million",
                         "December 31, 2002 | 2.9 million | 4.1 million | 2.9 million | 1,165.2 million"], [4.1, 5.7])):
    RT["nights"]["raw"][str(y)] = {"source": SID[f], "nights_m": v, "quote": " / ".join(quote(D[f], q) for q in qs)}
    RT["nights"]["values"][str(y)] = pct(*v)
for y, f, q, v in (
        (2004, "F2005", "Hotel room nights sold increased by 36.8% for the twelve months ended December 31, 2004, as compared to the same period in 2003.", 36.8),
        (2005, "F2006", "Hotel room nights sold increased by 51.3% for the year ended December 31, 2005, over the same period in 2004.", 51.3),
        (2006, "F2006", "Hotel room nights sold increased by 58.6% for the year ended December 31, 2006, over the same period in 2005.", 58.6)):
    RT["nights"]["raw"][str(y)] = {"source": SID[f], "stated_pct": v, "quote": quote(D[f], q)}
    RT["nights"]["values"][str(y)] = v


def adv_years(f, years):
    """Advertising (offline and online summed where the 10-K splits it) and gross profit by year from a 10-K's own statements."""
    p = D[f]
    if f in ("F2001", "F2002"):
        a, r1 = trow(p, "ADVERTISING", 2, nth=1)          # the second comparison of the MD&A: the prior year against the one before
        g, r2 = trow(p, "Gross profit" if f == "F2001" else "Gross profit", 3)
        # the statements of operations run three years, latest first: the comparison is their second and third columns
        return dict(zip(years, a)), dict(zip(years, g[1:])), [r1, r2]
    if f == "F2003":
        a, r1 = row(p, "Advertising", n=3)
        rr = [r1]
    else:
        off_, r1 = row(p, r"Advertising [–—-] Offline", n=3)
        on_, r2 = row(p, r"Advertising [–—-] Online", n=3)
        a, rr = [x + y for x, y in zip(off_, on_)], [r1, r2]
    g, r3 = row(p, "Gross profit", n=3)
    return dict(zip(years, a)), dict(zip(years, g)), rr + [r3]


for y, f, ys in ((2000, "F2001", [2000, 1999]), (2001, "F2002", [2001, 2000]), (2002, "F2003", [2003, 2002, 2001]),
                 (2003, "F2004", [2004, 2003, 2002]), (2004, "F2005", [2005, 2004, 2003]), (2005, "F2006", [2006, 2005, 2004]),
                 (2006, "F2006", [2006, 2005, 2004])):
    a, g, rr = adv_years(f, ys)
    RT["adv_gap"]["raw"][str(y)] = {"source": SID[f], "advertising_k": [a[y - 1], a[y]], "gross_profit_k": [g[y - 1], g[y]], "rows": rr}
    RT["adv_gap"]["values"][str(y)] = round((a[y] / a[y - 1] - g[y] / g[y - 1]) * 100 + 0.0, 2)


def thresholds(k):
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


for k in RT:
    RT[k]["thresholds"] = thresholds(k)
RT["_doc"] = ("Rule T over 1997-2006, the decade of the FY2006 10-K (the vintage public on 2008-01-04): each annual change from the latest "
              "filing published by 2008-01-04 that reports both years, as published, start-up years in. The company began in July 1997 and "
              "has no revenue that year, so the margin changes run 1999-2006 (the five-year selected data); hotel room nights 2000-2006 "
              "(rounded millions to 2003, then the growth rate each 10-K states); advertising growth less gross profit growth 2000-2006; "
              "gross bookings 2003-2006 (no 10-K of the decade reports a year before 2002). XBULL the best year, BULL the median, BASE the "
              "worst, BEAR one median-to-worst step beyond the worst (mirrored where lower is better), rounded half up to whole percent "
              "or points and to 10 bp.")

# ── the prints ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
ENDS = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
MONTH = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
NEXT = {1: "Q2 {} print (August)", 2: "Q3 {} print (November)", 3: "Q4 {} print (February)", 4: "Q1 {} print (May)"}
STMT = r"^(UNAUDITED )?CONSOLIDATED STATEMENTS OF OPERATIONS"
BAL = r"^(UNAUDITED )?CONSOLIDATED BALANCE SHEETS"
EPS_L = r"Net income( \(loss\))? applicable to common stockholders( of priceline\.com Incorporated)? per diluted common share"


def stats(p):
    """The statistical data by quarter label ('3Q07'): gross bookings, room nights, revenue and the international growth rates."""
    lines = text(p)[1]
    i = next(k for k in range(len(lines)) if re.match(r"^Gross Bookings\*? \| [1-4]Q\d\d", lines[k]))
    cols = [c.strip() for c in lines[i].split("|")][1:]
    CHECK.setdefault(p, []).append(lines[i])
    out = {"cols": cols, "rows": []}

    def take(key, label, start=i, growth=False):
        for k in range(start, len(lines)):
            cells = [c.strip() for c in lines[k].split("|")]
            if re.fullmatch(label, cells[0]) and len(cells) == len(cols) + 1:
                CHECK.setdefault(p, []).append(lines[k])
                out[key] = dict(zip(cols, [num(c) for c in cells[1:]]))
                out["rows"].append(lines[k])
                return k
        raise AssertionError((p, label))
    k = take("bookings", "Total")
    take("intl", r"International\*{0,2}")
    y = next(j for j in range(k, len(lines)) if lines[j].startswith("Year/Year Growth"))
    if "2Q07" == cols[-1]:            # the Q2 2007 release's converted table joins the two international rows: 'dollar constant'
        ln = next(x for x in lines[y:] if x.startswith("International excluding F/X impact"))
        CHECK.setdefault(p, []).append(ln)
        pair = [c.strip() for c in ln.split("|") if re.fullmatch(r"\s*[\d.]+ [\d.]+\s*", c)][-1].split()
        out["intl_pct"], out["intl_lc"] = {"2Q07": float(pair[0])}, {"2Q07": float(pair[1])}
        out["rows"].append(ln)
    else:
        take("intl_pct", "International", start=y)
        take("intl_lc", r"excluding (estimated )?F/X impact", start=y)
    take("total_pct", "Total", start=y)
    k = take("nights", "Hotel Room-Nights", start=y)
    take("nights_pct", "Year/Year Growth", start=k)
    take("revenue", "Revenue", start=k)
    return out


def bullets(p):
    """The bulleted targets under the release's 'said it was targeting the following for ...' sentence, and that sentence."""
    lines = text(p)[1]
    i = next(k for k in range(len(lines)) if "said it was targeting the following for" in lines[k])
    head, out = quote(p, lines[i]), []
    for ln in lines[i + 1:]:
        if not re.match(r"^[·•]", ln):
            break
        out.append(quote(p, re.sub(r"^[·•]( \|)?\s*", "", ln).strip()))
    return head, out


def rng(s):
    v = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s.split("approximately", 1)[1])]
    assert len(v) in (1, 2), s
    return [v[0], v[-1]]


def sentence(p, start):
    """The whole sentence that begins with `start` (to the first full stop followed by a space or the end of its line)."""
    ln = next(x for x in text(p)[1] if start in x)
    s = ln[ln.index(start):]
    m = re.search(r"\.(?=\s+[A-Z“]|\s*$)", s)
    return quote(p, s[:m.end()])


NOTES = {
    "Q3 2007": lambda p: sentence(p, "GAAP net income for the 3rd quarter 2007 was positively affected"),
    "Q1 2008": lambda p: sentence(p, "In the 1st quarter 2007, priceline.com had a GAAP net loss"),
    "Q3 2008": lambda p: None, "Q4 2008": lambda p: None,
    "Q3 2009": lambda p: sentence(p, "GAAP net income for the 3rd quarter 2009 was positively affected")}
ADOPT = {"Q1 2009": "The adoption of FSP APB 14-1 increased non-cash interest expense for the years ended December 31, 2008, 2007 and 2006",
         "Q2 2009": "The adoption of FSP APB 14-1 increased non-cash interest expense for the years ended December 31, 2008, 2007 and 2006",
         "Q3 2009": "The adoption of FSP APB 14-1 increased non-cash interest expense for the years ended December 31, 2008, 2007 and 2006"}
PRINTS = []
for qq, (acc, sid) in REL.items():
    q, fy = int(qq[1]), int(qq[3:])
    p = R[qq]
    pubd, when = pub(acc)
    st = stats(p)
    c, ya, pq = f"{q}Q{fy % 100:02d}", f"{q}Q{fy % 100 - 1:02d}", (f"{q - 1}Q{fy % 100:02d}" if q > 1 else f"4Q{fy % 100 - 1:02d}")
    assert st["cols"][-1] == c, (qq, st["cols"])
    lines = text(p)[1]
    i = next(k for k in range(len(lines)) if re.search(STMT, lines[k]))
    hdr = [ln for ln in lines[i + 1:i + 9] if re.search(r"Months Ended|Adjusted|^\d{4}|^" + MONTH[q], ln)]
    joined = " ".join(hdr)
    # the current quarter is the first column: '2009 | 2008', or '2009 | As Adjusted' under a lone '2008' (the year-ago column's own line)
    assert "Three Months Ended" in joined and any(re.match(rf"^{fy} \| ({fy - 1}|As Adjusted)", h) for h in hdr), (qq, hdr)
    CHECK.setdefault(p, []).extend(hdr)
    g = lambda lab: row(p, lab, anchor=STMT)
    s = {"rev": g("Total revenues"), "cost": g(r"(Total costs of revenues|Cost of revenues ?(\(1\))?)"), "gp": g("Gross profit"),
         "adv_off": g("Advertising [–—-] Offline"), "adv_on": g("Advertising [–—-] Online"), "oi": g(r"Operating income( \(loss\))?"),
         "pti": g(r"Earnings( \(loss\))? before income taxes.*|\(?Loss\)? ?[Ee]arnings before income taxes.*"),
         "tax": g(r"Income tax .*"), "eps": g(EPS_L), "shares": g("Weighted average number of diluted common shares outstanding"),
         "cash": row(p, "Cash and cash equivalents", anchor=BAL), "sti": row(p, "Short-term investments", anchor=BAL)}
    debt = rows(p, "Convertible debt", anchor=BAL, stop=STMT)
    for _, ln in debt:
        CHECK.setdefault(p, []).append(ln)
    v = lambda k, j=0: s[k][0][j]
    assert v("rev") == st["revenue"][c] and v("rev", 1) == st["revenue"][ya], qq
    raw = {"sales_k": v("rev"), "sales_prior_k": v("rev", 1), "sales_prev_q_k": st["revenue"][pq], "gross_profit_k": v("gp"),
           "gross_profit_prior_k": v("gp", 1), "op_income_k": v("oi"), "op_income_prior_k": v("oi", 1), "pretax_k": v("pti"),
           "advertising_k": v("adv_off") + v("adv_on"), "advertising_prior_k": v("adv_off", 1) + v("adv_on", 1),
           "bookings_k": st["bookings"][c], "bookings_prior_k": st["bookings"][ya], "nights_k": st["nights"][c],
           "nights_prior_k": st["nights"][ya], "intl_bookings_k": st["intl"][c], "cash_k": v("cash"), "sti_k": v("sti"),
           "convertible_debt_k": sum(x[0][0] for x in debt)}
    # the computed growth rates against the ones the release publishes
    assert abs(pct1(raw["bookings_prior_k"], raw["bookings_k"]) - st["total_pct"][c]) < 0.11, qq
    assert abs(pct1(raw["nights_prior_k"], raw["nights_k"]) - st["nights_pct"][c]) < 0.11, qq
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    adv, gpg = pct(raw["advertising_prior_k"], raw["advertising_k"]), pct(raw["gross_profit_prior_k"], raw["gross_profit_k"])
    rel_day = re.search(r"NORWALK, Conn\., ([A-Z][a-z]+ \d+, \d{4})", text(p)[0]).group(1)
    quote(p, f"NORWALK, Conn., {rel_day}")
    rd = dt.datetime.strptime(rel_day, "%B %d, %Y").date()
    last_of_week = not any(d for d in TDAYS if d > pubd and dt.date.fromisoformat(d).isocalendar()[:2] == dt.date.fromisoformat(pubd).isocalendar()[:2])
    part = when.split(", ", 1)[1]
    release_time = f"{'before the open' if 'before the open' in part else 'during the session' if 'session' in part else 'after the close'}: 8-K {when.split(',')[0]}, the release dated {rel_day}"
    if "after the close" in part:
        release_time += f"; public before the open of the next trading day {pubd}"
    adj = fy == 2009
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{rd:%b %d}", "release_time": release_time,
          "last_day_of_week": last_of_week, "period_end": f"{fy}-{ENDS[q]}", "raw": raw,
          "rows": {**{k: x[1] for k, x in s.items()}, "convertible_debt": [x[1] for x in debt], "statistics": st["rows"]}, "header": hdr,
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]), "bookings_b": round(raw["bookings_k"] / 1e6, 4),
          "bookings_pct": pct1(raw["bookings_prior_k"], raw["bookings_k"]), "intl_pct": st["intl_pct"][c], "intl_lc_pct": st["intl_lc"][c],
          "nights_m": round(raw["nights_k"] / 1000, 3), "nights_pct": pct1(raw["nights_prior_k"], raw["nights_k"]),
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1),
          "adv_pct": round(adv, 1), "gp_pct": round(gpg, 1),
          "adv_gap": round((raw["advertising_k"] / raw["advertising_prior_k"] - raw["gross_profit_k"] / raw["gross_profit_prior_k"]) * 100 + 0.0, 1),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": round(v("shares") / 1000, 3), "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "debt_b": round(raw["convertible_debt_k"] / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before; gross profit ${raw['gross_profit_k'] / 1000:,.1f}M vs "
                         f"${raw['gross_profit_prior_k'] / 1000:,.1f}M"),
          "volume_note": (f"gross bookings ${raw['bookings_k'] / 1000:,.1f}M vs ${raw['bookings_prior_k'] / 1000:,.1f}M (international "
                          f"{st['intl_pct'][c]:+.1f}%, {st['intl_lc'][c]:+.1f}% excluding the currency impact, as the release states them); hotel "
                          f"room-nights {raw['nights_k'] / 1000:,.3f}M vs {raw['nights_prior_k'] / 1000:,.3f}M"),
          "adv_note": (f"advertising (offline and online) ${raw['advertising_k'] / 1000:,.1f}M vs ${raw['advertising_prior_k'] / 1000:,.1f}M"),
          "eps_note": (f"GAAP diluted EPS {'(' if v('eps') < 0 else ''}${abs(v('eps')):.2f}{')' if v('eps') < 0 else ''} vs "
                       f"{'(' if v('eps', 1) < 0 else ''}${abs(v('eps', 1)):.2f}{')' if v('eps', 1) < 0 else ''}"
                       + (" (the year-ago quarter as adjusted for FSP APB 14-1, the release's own column)" if adj else "")
                       + "; the release's pro forma net income excludes stock-based compensation and amortization, which recur, so GAAP is used"),
          "shares_note": f"diluted shares {v('shares') / 1000:,.1f}M", "next_print": NEXT[q].format(fy + (q == 4))}
    notes = []
    if NOTES.get(qq) and NOTES[qq](p):
        notes.append(f"'{NOTES[qq](p)}' (the release)")
    if qq in ADOPT:
        ln = next(x for x in text(p)[1] if ADOPT[qq] in x)
        full = ln[ln.index(ADOPT[qq]):]
        cut = full[:full.index(", respectively") + len(", respectively")]
        notes.append(f"'{quote(p, cut)}' (the release); no filing to date restates a full year's EPS for it, so the history keeps the EPS the 10-K reports")
    if notes:
        pr["note"] = "; ".join(notes)
    if q == 3:      # the nine months' GAAP EPS, beside a fiscal-year range the Q3 release no longer states (display only)
        pr["ytd_eps"] = v("eps", 2)
        assert len(s["eps"][0]) == 4
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a, a0 = (lambda k: s[k][0][2]), (lambda k: s[k][0][3])
        m = re.search(rf"[Ff]or full-year {fy}, priceline\.com’s gross travel bookings were (?:approximately )?\$[\d.]+ billion, a ([\d.]+)% increase over {fy - 1}\.", text(p)[0])
        quote(p, m.group(0))
        y2 = f"FY{fy % 100:02d}"
        pr["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"{y2} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"{y2} operating income ${a('oi') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"{y2} earnings before income taxes ${a('pti') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "gross_margin": round(a("gp") / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "bookings_growth": float(m.group(1)), "tax_rate": round(-a("tax") / a("pti") + 0.0, 3),
            "tax_note": f"{y2} income tax {'benefit' if a('tax') > 0 else 'expense'} ${abs(a('tax')) / 1000:,.1f}M / pre-tax ${a('pti') / 1000:,.1f}M",
            "rows": [s[k][1] for k in ("rev", "gp", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)

# ── guides: the next quarter's revenue growth (stated as a year-over-year percentage) and the fiscal year's GAAP EPS range ──────
GUIDES, POLICY = [], []
for qq, (acc, sid) in REL.items():
    p, pubd, doc = R[qq], pub(acc)[0], f"{qq} release"
    q, fy = int(qq[1]), int(qq[3:])
    gq = f"Q{q % 4 + 1} {fy + (q == 4)}"
    head, bs = bullets(p)
    assert f"{gq[1]}{ {'1': 'st', '2': 'nd', '3': 'rd', '4': 'th'}[gq[1]]} quarter {gq[3:]}" in head, (qq, head)
    rev = [b for b in bs if re.match(r"Year-over-year increase in (pro forma )?revenue of|Year over year increase in revenue of", b)]
    assert len(rev) == 1, (qq, bs)
    gaap = sentence(p, "On a per share basis, the Company estimates GAAP net income of")
    others = [b.rstrip(".") for b in bs if b != rev[0]]
    GUIDES.append({"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": doc, "quarter": gq, "growth_stated": True,
                   "yoy_pct": rng(rev[0]), "quote": rev[0].rstrip("."), "display": "; ".join(others) + f"; '{gaap}'"})
    if "pro forma revenue" in rev[0]:
        GUIDES[-1]["note"] = ("pro forma revenue excludes the airline excise tax refunds only, and the year-ago quarter's pro forma "
                              "revenue is its GAAP revenue" if qq == "Q3 2007" else
                              "pro forma revenue excludes the airline excise tax refunds only")
    pairs = re.findall(r"\$([\d.]+\d) to \$([\d.]+\d)", gaap)
    if "full" in gaap:
        assert len(pairs) == 2, gaap
        yr = re.search(r"full[- ]year (\d{4})", gaap).group(1)
        fys = [x for x in text(p)[1] if re.match(r"^For full[- ]year " + yr, x)]
        if qq == "Q2 2007":        # the year's figures are bullets under their own sentence
            L = text(p)[1]
            j = next(k for k in range(len(L)) if "revised its full year guidance as follows:" in L[k])
            yb = [quote(p, re.sub(r"^· ", "", x).rstrip()) for x in L[j + 1:j + 4]]
            assert all(x.startswith("· ") for x in L[j + 1:j + 4])
            quote(p, L[j])
            fy_words = "; ".join(yb)
        else:
            assert len(fys) == 1, (qq, fys)
            fy_words = f"'{quote(p, fys[0])}'"
        GUIDES.append({"fy": int(yr), "published": pubd, "source": sid, "doc": doc, "eps_guide": [float(x) for x in pairs[1]],
                       "eps_quote": gaap, "eps_guide_note": "GAAP diluted EPS", "display": fy_words})
    if any("would not provide earnings guidance beyond" in x for x in text(p)[1]):
        POLICY.append({"published": pubd, "source": sid, "doc": doc, "quote": sentence(p, "Given the current macro-economic conditions")})
assert [g["fy"] for g in GUIDES if "eps_guide" in g] == [2007, 2008, 2008, 2008] and len(POLICY) == 2
# the Q3 2007 note: Q4 2006's pro forma revenue is its GAAP revenue
quote(R["Q4 2007"], "Pro Forma Revenue | 334,853 | 260,071 | 1,390,817 | 1,121,503")
quote(R["Q4 2007"], "GAAP Revenue | 334,853 | 260,071 | 1,409,409 | 1,123,103")

# ── history vintages: each 10-K's selected data and statements ────────────────────────────────────────────────────────────────
F06, F07, F08 = D["F2006"], D["F2007"], D["F2008"]
EPS_SEL = r"Net income \(?(loss\) )?applicable to common stockholders per diluted share ?(\([12]\))*"
MIRROR = {
    "FY2005": {"benefit_k": 170500.0, "net_income_k": 192729.0,
               "quote": quote(F06, "The Company recorded income tax benefits in the years ended December 31, 2006 and 2005 amounting to $28.1 "
                                   "million and $170.5 million, respectively, resulting from a reversal of a portion of the valuation "
                                   "allowance on its deferred tax assets.")},
    "FY2006": {"benefits_k": {"valuation allowance reversal": 28100.0, "Netherlands tax rate": 3000.0, "excise tax refund (pre-tax)": 1600.0,
                              "state franchise tax determination (pre-tax)": 1671.0}, "net_income_k": 74466.0},
    "FY2007": {"benefits_k": {"valuation allowance reversal": 47900.0, "foreign capital allowances": 3600.0, "U.K. tax rate": 1300.0,
                              "excise tax refund (pre-tax)": 18592.0, "interest on it (pre-tax)": 3346.0,
                              "credit card fee settlement (pre-tax)": 1190.0},
               "charges_k": {"securities litigation settlement (pre-tax)": 55350.0}, "net_income_k": 157082.0}}
MIRROR["FY2005"]["net_income_row"] = row(F06, r"Net income \(loss\) \(1\)", n=5)[1]
assert "| 192,729 |" in MIRROR["FY2005"]["net_income_row"]
for y, lab in (("FY2006", "2006"), ("FY2007", "2007")):
    b, ni = sum(MIRROR[y]["benefits_k"].values()), MIRROR[y]["net_income_k"]
    MIRROR[y]["net_income_without_k"] = round(ni - b, 1)
    assert b < ni - b, (y, "the mirror test would exclude it")          # kept at GAAP: the benefits are under the income without them
assert MIRROR["FY2005"]["benefit_k"] > MIRROR["FY2005"]["net_income_k"] - MIRROR["FY2005"]["benefit_k"]
quote(F07, "a tax benefit of approximately $3.6 million resulting from the recognition of foreign capital allowance carryforwards in 2007")
quote(F07, "We recognized benefits of $1.3 million and $3.0 million in the years ended December 31, 2007 and 2006, respectively, resulting from "
           "the impact on deferred taxes of these enacted statutory tax rate reductions.")
for lab, vals in (("Airline excise tax refund", (18592, 1600)), ("Accrued interest income on excise tax refund", (3346, 0)),
                  ("Favorable litigation settlement related to credit card processing fees", (1190, 0)),
                  ("Impact from favorable state franchise tax determination", (0, 1671)),
                  ("Securities litigation settlement, net of insurance contribution", (55350, 0))):
    ln = next(x for x in text(R["Q4 2007"])[1] if f"| {lab} |" in x and "GAAP" not in x and any(f"{z:,}" in x for z in vals if z))
    got = [abs(num(c)) for c in ln.split("|")[-2:]]
    assert got == list(vals), (lab, ln)               # the release's twelve-month columns, 2007 and 2006
    CHECK.setdefault(R["Q4 2007"], []).append(ln)
EXCL05 = ("excluded, a year distorted by a one-off benefit (method r2's mirror of the AAPL FY2002 test): 'income tax benefits in the years "
          "ended December 31, 2006 and 2005 amounting to $28.1 million and $170.5 million, respectively, resulting from a reversal of a "
          "portion of the valuation allowance on its deferred tax assets' (FY2006 10-K, selected data): 2005's is larger than the year's "
          "$22.2M of net income without it (derived: $192.7M less $170.5M), so the reported $4.21 is more than double the year's EPS without "
          "it, and no filing publishes a GAAP figure excluding only it. FY2005 is not the latest year of the history, so it takes the years "
          "before it: FY2003 ($0.27) and FY2004 ($0.76) leave with it, and 1997-2002 are losses; the history and the P/E window start with "
          "FY2006 (2006-01-01)")


def vintage(f, years, sel_cols, why, business, note, cash_return):
    """A 10-K vintage: EPS and revenues from Item 6, diluted shares, lines, margins, tax and cash flow from the statements."""
    p, sid = D[f], SID[f]
    fyl = f"FY{f[3:]}"
    doc = f"FY{f[1:]} 10-K"
    rev, r1 = row(p, "Total revenues", n=5)
    eps, r2 = row(p, EPS_SEL, n=5)
    st = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
    g = lambda lab: row(p, lab, anchor=st, n=3)
    srev, s1 = g("Total revenues")
    sgp, s2 = g("Gross profit")
    soi, s3 = g("Operating income")
    spt, s4 = g("Earnings before income taxes.*")
    stx, s5 = g("Income tax .*")
    ssh, s6 = g("Weighted average number of diluted common shares outstanding")
    mer, m1 = g("Merchant revenues.*")
    age, m2 = g("Agency revenues")
    oth, m3 = g("Other revenues")
    cfo, c1 = row(p, "Net cash provided by operating activities", n=3)
    cap, c2 = row(p, "Additions to property and equipment", n=3)
    assert srev[:3] == rev[:3] and sel_cols[0] == int(f[1:])
    gb = {"F2006": 49.1, "F2007": 45.5, "F2008": 53.2}[f]
    quote(p, f"Gross bookings increased by {gb}% for the year ended December 31, {f[1:]}")
    ix = {y: sel_cols.index(y) for y in years}
    return {
        "published": SOURCES[sid]["published"], "vintage": doc, "sources": [sid], "fiscal_year": "ends December 31",
        "company": "priceline.com Incorporated", "exchange": "NASDAQ Global Select Market", "symbol": "PCLN",
        "listing_quote": quote(p, "Our common stock is quoted on the NASDAQ Global Select Market under the symbol “PCLN.”"),
        "fy_label": fyl, "eps_normalized": {str(y): eps[ix[y]] for y in years}, "eps_sources": {str(y): sid for y in years},
        "eps_first_excluded": {"2005": EXCL05}, "pe_window_start": "2006-01-01", "normalization": note,
        "revenue_usd_b": {str(y): round(rev[ix[y]] / 1e6, 6) for y in years},
        "diluted_shares_m": {str(y): round(ssh[ix[y]] / 1000, 3) for y in years}, "shares_sources": {str(y): sid for y in years},
        "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_op_margin_note": f"{fyl} operating income ${soi[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({doc})",
        "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
        "prev_fy_pretax_margin_note": f"{fyl} earnings before income taxes ${spt[0] / 1000:,.1f}M / revenues ${srev[0] / 1000:,.1f}M ({doc})",
        "prev_fy_gross_margin": round(sgp[0] / srev[0] * 100 + 0.0, 2), "prev_fy_sales_growth": pct1(srev[1], srev[0]),
        "prev_fy_bookings_growth": gb, "tax_rate": round(-stx[0] / spt[0] + 0.0, 3),
        "tax_note": f"{fyl} income tax {'benefit' if stx[0] > 0 else 'expense'} ${abs(stx[0]) / 1000:,.1f}M / pre-tax ${spt[0] / 1000:,.1f}M ({doc})",
        "margin_signal_name": "Operating margin change", "kind": "DURABLE", "why": why, "business_line": business,
        "fcf_b": round((cfo[0] + cap[0]) / 1e6, 4), "fcf_label": fyl,
        "fcf_note": f"operating cash ${cfo[0] / 1000:,.1f}M less additions to property and equipment ${-cap[0] / 1000:,.1f}M, {doc}",
        "dividend_annual": 0.0,
        "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends on our capital stock since our inception and do "
                                              "not expect to pay any cash dividends for the foreseeable future.") + f"' ({doc})",
        "groups": [["Merchant revenues", round(mer[0] / 1e6, 4), pct1(mer[1], mer[0])],
                   ["Agency revenues", round(age[0] / 1e6, 4), pct1(age[1], age[0])],
                   ["Other revenues", round(oth[0] / 1e6, 4), pct1(oth[1], oth[0])]],
        "groups_basis": f"{fyl} revenues ({doc}: merchant, agency and other), growth on the year before",
        "cash_return_text": cash_return, "rows": [r1, r2, s1, s2, s3, s4, s5, s6, m1, m2, m3, c1, c2]}


NORM = ("GAAP diluted EPS applicable to common stockholders, each year from the latest filing that reports it ({}): the releases' pro forma "
        "net income excludes stock-based compensation and the amortization of acquired intangibles, which recur, so GAAP stands; {}")
N06 = ("FY2006's listed one-off benefits (tax $28.1M and $3.0M, an excise tax refund and a state tax determination) are under the year's "
       "income without them and stay in")
N07 = N06 + ("; FY2007's (tax $47.9M, $3.6M and $1.3M, the excise tax refund with its interest and a fee settlement) are too, before its "
             "$55.4M litigation settlement charge")
COMP = "The market for the services we offer is intensely competitive, and current and new competitors can launch new sites at a relatively low cost."
LEIS = "As a result, sales of leisure travel services tend to decline during general economic downturns and recessions."


def why(f, first, leisure, extra=None):
    p = D[f]
    bits = [quote(p, first), quote(p, COMP), quote(p, leisure)] + ([quote(p, extra)] if extra else [])
    return "'" + "' '".join(bits) + f"' (FY{f[1:]} 10-K)"


WHY = {"F2006": why("F2006", "We are a leading online travel company that offers our customers a broad range of travel services, including "
                             "airline tickets, hotel rooms, car rentals, vacation packages, cruises and destination services.",
                    "As a result, sales of leisure airline tickets and other leisure travel services tend to decline during general economic "
                    "downturns and recessions."),
       "F2007": why("F2007", "We are a leading online travel company that offers our customers a broad range of travel services, including "
                             "airline tickets, hotel rooms, car rentals, vacation packages, cruises and destination services.", LEIS),
       "F2008": why("F2008", "We are a leading global online travel company that offers our customers a broad range of travel services, "
                             "including hotel rooms, car rentals, airline tickets, vacation packages, cruises and destination services.", LEIS,
                    "Accordingly, the current worldwide recession has led to a weakening in the fundamental demand for our services and an "
                    "increase in the number of customers who cancel existing travel reservations with us.")}
for f in ("F2006", "F2007", "F2008"):
    assert "cyclical" not in text(D[f])[0].lower(), f      # no 10-K calls the business cyclical: DURABLE
AUTH = {"F2006": "Pursuant to a stock repurchase program announced on September 21, 2006, whereby the Company was authorized to repurchase up "
                 "to $150,000,000 of its common stock."}
AUTH["F2007"] = AUTH["F2008"] = AUTH["F2006"]
CR = {f: f"'{quote(D[f], AUTH[f])}' (FY{f[1:]} 10-K); no dividend" for f in AUTH}
V = [vintage("F2006", [2006], [2006, 2005, 2004, 2003, 2002], WHY["F2006"],
             "online travel: airline tickets, hotel rooms, rental cars, vacation packages", NORM.format("FY2006 10-K for 2006", N06), CR["F2006"]),
     vintage("F2007", [2006, 2007], [2007, 2006, 2005, 2004, 2003], WHY["F2007"],
             "online travel: airline tickets, hotel rooms, rental cars, vacation packages",
             NORM.format("FY2007 10-K for 2006-2007", N07), CR["F2007"]),
     vintage("F2008", [2006, 2007, 2008], [2008, 2007, 2006, 2005, 2004], WHY["F2008"],
             "online travel: hotel rooms, rental cars, airline tickets, vacation packages",
             NORM.format("FY2008 10-K for 2006-2008", N07), CR["F2008"])]
for v in V:
    assert v["eps_normalized"]["2006"] == 1.68 and v["diluted_shares_m"]["2006"] == 44.722

LISTING = {"first_trading_day": TDAYS[0], "source": SID["F2003"], "exchange": "Nasdaq",
           "quote": quote(D["F2003"], "Our common stock has been quoted on the Nasdaq National Market under the symbol “PCLN” since our "
                                      "initial public offering on March 29, 1999."),
           "note": "the price data start on 1999-03-31, before the P/E window of any date built"}
assert TDAYS[0] == "1999-03-31"
SPLITS = [{"published": SOURCES[SID["F2003"]]["published"], "source": SID["F2003"], "effective": "2003-06-16", "ratio": round(1 / 6, 10),
           "label": "one-for-six reverse",
           "note": ("'" + quote(D["F2003"], "The reverse stock split was effected at 12:01 a.m. on June 16, 2003, and, as a result, our issued "
                                            "and outstanding common stock was reduced from approximately 227.6 million to approximately 37.9 "
                                            "million shares.") + "' (FY2003 10-K); every filing whose per-share figures a model reads was "
                    "published after it, and it precedes the P/E window")}]

FACTS = {
    "_doc": ("priceline.com Incorporated (Nasdaq: PCLN, CIK 1075531), series key BKNG: the dated fact sheet for the retrospective series "
             "(retro/README.md, 'BKNG'). Generated by retro/generators/bkng/gen_bkng.py from the filings themselves (a full-data batch: "
             "www.sec.gov and data.sec.gov served a generic client name on 2026-12-23); every source's date is EDGAR's acceptance time by the "
             "acceptance-time rule. Prices are as traded on each date."),
    "ticker": "BKNG",
    "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))),
    "listing": LISTING,
    "fiscal_calendar": "calendar year (fiscal year ends December 31)",
    "price_basis": "as traded on each date",
    "history_vintages": V,
    "prints": PRINTS,
    "guides": GUIDES,
    "guidance_policy": POLICY,
    "dividends": [], "events": [], "company_names": [], "distributions": [],
    "splits": SPLITS,
    "one_off_tests": MIRROR,
    "rule_t": RT,
}
out = A.out or os.path.join(REPO, "retro", "facts", "BKNG.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(FACTS, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_bkng.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}; closes matched: {PRICE_CHECKS}")
for k in ("bookings", "nights", "gross_margin", "adv_gap", "op_margin"):
    print(k, RT[k]["values"], RT[k]["thresholds"])
