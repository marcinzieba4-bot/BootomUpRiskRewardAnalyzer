#!/usr/bin/env python3
"""Generate retro/facts/NFLX.json (2008-2009) from Netflix, Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its labelled row of a named table in its own filing (the row text is kept in the fact and written to the
verbatim checklist); every column of a release's statements is read by the position its own header gives, and the header is asserted.
Every rate, margin, change and rule-T value is computed, never typed, except churn, which the company publishes as a percentage (each
asserted in its own row or sentence) and subscriber acquisition cost, which it publishes in dollars per gross addition. Every quoted
sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only
filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1065280 <dir>
    python3 retro/tools/edgar.py fetch 1065280 <dir> --from 2002-01-01 --to 2010-02-28 --forms 8-K 10-K 424B4

    python3 -I retro/generators/nflx/gen_nflx.py --filings <dir> [--out retro/facts/NFLX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_nflx.json

(The 2010 filings of the fetch are listed only; nothing after 2009-12-31 is read. A later batch appends to this sheet with its own
generator and asserts every fact here unchanged.)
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
CIK = 1065280
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("NFLX")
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
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\(?-?\$?[\d,]*\.?\d+%?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (n of them, if given); returns (numbers, the row's text). The row goes
    to the checklist."""
    lines = text(p)[1]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def line_after(p, anchor, k=1):
    """The k-th line after the first line matching `anchor` (a header row), asserted into the checklist."""
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if re.search(anchor, lines[j]))
    CHECK.setdefault(p, []).append(lines[i + k])
    return lines[i + k]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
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
ACC = {"F2002": "0000950168-03-001155", "F2003": "0001193125-04-031416", "F2004": "0001193125-05-051159",
       "F2005": "0001193125-06-056663", "F2006": "0001193125-07-042689", "F2007": "0001193125-08-040378",
       "F2008": "0001193125-09-037430"}
SID = {"F2002": src("NF1", ACC["F2002"], "Netflix FY2002 10-K", "rule T: 1999 against 1998 (Item 6, selected financial data)"),
       "F2003": src("NF2", ACC["F2003"], "Netflix FY2003 10-K", "rule T: 2000 against 1999 (Item 6: statement of operations and "
                    "other data); the two-for-one stock split distributed February 11, 2004"),
       "F2004": src("NF3", ACC["F2004"], "Netflix FY2004 10-K", "rule T: 2001 against 2000 (Item 6); fourth-quarter churn for 2002 "
                    "and 2003 (MD&A)"),
       "F2005": src("NF4", ACC["F2005"], "Netflix FY2005 10-K", "rule T: 2002 against 2001 (Item 6); fourth-quarter churn for 2004 "
                    "(MD&A)"),
       "F2006": src("NF5", ACC["F2006"], "Netflix FY2006 10-K", "history vintage FY2006; rule T: 2003-2006 (Item 6), fourth-quarter "
                    "churn for 2005 and 2006 (MD&A); FY2005's deferred tax benefit; the listing; the 'why'"),
       "F2007": src("NF11", ACC["F2007"], "Netflix FY2007 10-K", "history vintage FY2007; the 'why'"),
       "F2008": src("NF17", ACC["F2008"], "Netflix FY2008 10-K", "history vintage FY2008; the 'why'")}
D = {k: path(a, "10-K__*.rows.txt") for k, a in ACC.items()}

REL = {"Q4 2005": ("0001193125-06-010801", "NF21"), "Q4 2006": ("0001193125-07-011841", "NF6"),
       "Q1 2007": ("0001193125-07-083453", "NF7"), "Q2 2007": ("0001193125-07-159829", "NF8"),
       "Q3 2007": ("0001193125-07-222873", "NF9"), "Q4 2007": ("0001193125-08-010549", "NF10"),
       "Q1 2008": ("0001193125-08-085671", "NF12"), "Q2 2008": ("0001193125-08-157670", "NF13"),
       "Q3 2008": ("0001193125-08-212908", "NF15"), "Q4 2008": ("0001193125-09-011121", "NF16"),
       "Q1 2009": ("0001193125-09-085773", "NF18"), "Q2 2009": ("0001193125-09-154019", "NF19"),
       "Q3 2009": ("0001193125-09-211976", "NF20")}
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"Netflix {qq} earnings release (8-K, exhibit 99.1)",
        "FY2005's figures excluding the realized deferred tax assets (non-GAAP, display only)" if qq == "Q4 2005" else
        f"{qq} revenues (the year-ago quarter of a next-quarter revenue guide)" if qq in ("Q4 2006", "Q1 2007") else
        f"{qq} print: statements of operations, balance sheet, other data (subscribers, churn, SAC), business outlook")
GUP = ("0001193125-08-206283", "NF14")
src(GUP[1], GUP[0], "Netflix 8-K of 2008-10-06 (Item 2.02): 'Netflix Updates Third- and Fourth-Quarter Guidance'",
    "the fourth-quarter 2008 guide revised; the third quarter in words")
R = {qq: path(acc, "EX-99*.rows.txt") for qq, (acc, _) in REL.items()}
R["GUP"] = path(GUP[0], "EX-99*.rows.txt")

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04, the FY2006 10-K): each change from the latest filing
# published by then whose Item 6 (selected financial data) tabulates both years, as tabulated (the reclassifications of each 10-K
# in, as published: fulfillment moved into cost of revenues from the FY2005 10-K, stock-based compensation into the expense lines
# from the FY2006 10-K); 1997 has no revenue (inception August 1997; the FY2002 10-K starts with 1998), so the changes run from 1999;
# subscribers and subscriber acquisition cost from each 10-K's 'Other Data' (from 1999), churn from the MD&A's fourth-quarter
# sentences (the 10-Ks of the decade give no full-year churn) ──
RT = {k: {"unit": u, "lower_is_better": lo, "values": {}, "raw": {}}
      for k, u, lo in (("subs", 1, False), ("churn", 10, True), ("gross_margin", 10, False), ("sac", 1, True), ("op_margin", 10, False))}
YEARS = {"F2002": [1998, 1999, 2000, 2001, 2002], "F2003": [1999, 2000, 2001, 2002, 2003], "F2004": [2000, 2001, 2002, 2003, 2004],
         "F2005": [2001, 2002, 2003, 2004, 2005], "F2006": [2002, 2003, 2004, 2005, 2006]}
HDR = {"F2002": r"^1998 \| 1999 \| 2000 \| 2001 \| 2002$", "F2003": r"^1999 \| 2000 \| 2001 \| 2002 \| 2003$",
       "F2004": r"^2000 \| 2001 \| 2002 \| 2003 \| 2004$", "F2005": r"^2001\(1\) \| 2002\(1\) \| 2003\(1\) \| 2004\(1\) \| 2005\(2\)$",
       "F2006": r"^2002 \(1\) \| 2003 \(1\) \| 2004 \(1\) \| 2005 \(1\)\(2\) \| 2006$"}
REV_LABEL = {"F2002": "Total revenues", "F2003": "Total revenues", "F2004": "Total revenues", "F2005": "Revenues", "F2006": "Revenues"}
OI_LABEL = {"F2002": "Operating loss", "F2003": r"Operating income \(loss\)", "F2004": r"Operating income \(loss\)",
            "F2005": r"Operating income \(loss\)\.", "F2006": r"Operating income \(loss\)"}
SUBS_LABEL = {"F2003": "Total subscribers at end of period", "F2004": "Total subscribers at end of period",
              "F2005": "Total subscribers at end of period", "F2006": "Total subscribers at end of period"}
SAC_LABEL = {"F2003": r"Subscriber acquisition cost \(1\)", "F2004": r"Subscriber acquisition cost \(2\)",
             "F2005": r"Subscriber acquisition cost \(1\)", "F2006": r"Subscriber acquisition cost \(1\)"}
SEL = {}
for f in YEARS:
    p = D[f]
    anchor = r"^Item 6\.? *\|? *Selected Financial Data$"
    lines = text(p)[1]
    i6 = [j for j in range(len(lines)) if re.search(anchor, lines[j])][-1]      # the section itself, after the table of contents
    hdr = next(lines[j] for j in range(i6, i6 + 8) if re.fullmatch(HDR[f], lines[j]))
    CHECK.setdefault(p, []).append(hdr)
    a = re.escape(lines[i6])
    rev, rr = row(p, REV_LABEL[f], anchor=a, n=5)
    gp, gr = row(p, "Gross profit", anchor=a, n=5)
    oi, orr = row(p, OI_LABEL[f], anchor=a, n=5)
    SEL[f] = dict(rev=rev, gp=gp, oi=oi, rows=[hdr, rr, gr, orr])
    if f in SUBS_LABEL:
        SEL[f]["subs"], sr = row(p, SUBS_LABEL[f], anchor=a, n=5)
        SEL[f]["sac"], ar = row(p, SAC_LABEL[f], anchor=a, n=5)
        SEL[f]["orows"] = [sr, ar]
LATEST_FOR = {1999: "F2002", 2000: "F2003", 2001: "F2004", 2002: "F2005", 2003: "F2006", 2004: "F2006", 2005: "F2006", 2006: "F2006"}
for y, f in LATEST_FOR.items():
    i1, i0 = YEARS[f].index(y), YEARS[f].index(y - 1)
    s = SEL[f]
    RT["gross_margin"]["raw"][str(y)] = {"source": SID[f], "gross_profit_k": [s["gp"][i0], s["gp"][i1]],
                                         "revenue_k": [s["rev"][i0], s["rev"][i1]], "rows": s["rows"]}
    RT["gross_margin"]["values"][str(y)] = mbp(s["gp"][i0], s["rev"][i0], s["gp"][i1], s["rev"][i1])
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "op_income_k": [s["oi"][i0], s["oi"][i1]],
                                      "revenue_k": [s["rev"][i0], s["rev"][i1]], "rows": s["rows"]}
    RT["op_margin"]["values"][str(y)] = mbp(s["oi"][i0], s["rev"][i0], s["oi"][i1], s["rev"][i1])
# subscribers and SAC: the FY2002 10-K marks 1998 'NA', so the first change is 2000 against 1999 (the FY2003 10-K)
for y, f in {2000: "F2003", 2001: "F2004", 2002: "F2005", 2003: "F2006", 2004: "F2006", 2005: "F2006", 2006: "F2006"}.items():
    i1, i0 = YEARS[f].index(y), YEARS[f].index(y - 1)
    s = SEL[f]
    RT["subs"]["raw"][str(y)] = {"source": SID[f], "subs_k": [s["subs"][i0], s["subs"][i1]], "rows": [s["rows"][0], s["orows"][0]]}
    RT["subs"]["values"][str(y)] = pct(s["subs"][i0], s["subs"][i1])
    RT["sac"]["raw"][str(y)] = {"source": SID[f], "sac_usd": [s["sac"][i0], s["sac"][i1]], "rows": [s["rows"][0], s["orows"][1]]}
    RT["sac"]["values"][str(y)] = pct(s["sac"][i0], s["sac"][i1])
CHURN_TXT = {
    "F2004": ("Churn declined to 4.4 percent in the fourth quarter of 2004 from 4.8 percent in the same period of 2003 and from 6.3% in "
              "the same period of 2002.", {2004: 4.4, 2003: 4.8, 2002: 6.3}),
    "F2005": ("Churn declined to 4.0 percent in the fourth quarter of 2005 from 4.4 percent in the same period of 2004 and from 4.8 "
              "percent in the same period of 2003.", {2005: 4.0, 2004: 4.4, 2003: 4.8}),
    "F2006": ("Churn declined to 3.9 percent in the fourth quarter of 2006 from 4.0 percent in the same period of 2005 and from 4.4 "
              "percent in the same period of 2004.", {2006: 3.9, 2005: 4.0, 2004: 4.4})}
for y, f in {2003: "F2004", 2004: "F2005", 2005: "F2006", 2006: "F2006"}.items():
    s, v = CHURN_TXT[f]
    quote(D[f], s)
    RT["churn"]["raw"][str(y)] = {"source": SID[f], "churn_q4_pct": [v[y - 1], v[y]], "quote": s}
    RT["churn"]["values"][str(y)] = round((v[y] - v[y - 1]) * 100 + 0.0, 1)


def thresholds(k):
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    import math
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


for k in RT:
    RT[k]["thresholds"] = thresholds(k)
RT["_doc"] = ("Rule T over 1997-2006, the decade of the FY2006 10-K (the vintage public on 2008-01-04): each annual change from the latest "
              "filing published by 2008-01-04 that tabulates both years (Item 6, selected financial data), as tabulated, reclassifications "
              "and start-up years in. 1997 has no revenue, so the margin changes run 1999-2006; subscribers and subscriber acquisition cost "
              "2000-2006 (the FY2002 10-K marks 1998 'NA'); churn 2003-2006 from the fourth-quarter churn each 10-K's MD&A states (no 10-K of "
              "the decade gives a full-year churn; the 2001 prospectus figure, 'approximately 8%' of total subscribers cancelling each month, "
              "is a different measure and is not used). XBULL the best year, BULL the median, BASE the worst, BEAR one median-to-worst step "
              "beyond the worst (mirrored where lower is better), rounded half up to whole percent and to 10 bp.")

# ── the prints: each release's three-month columns by the position its header gives (asserted) ──────────────────────────────────
PR = {  # quarter: (fy, q, period_end, header after 'Three Months Ended' (one or two lines), column of (current, prior quarter, year-ago),
        #           balance sheet column of the quarter end, next print)
    "Q2 2007": (2007, 2, "2007-06-30", ["June 30, | March 31, | June 30, | June 30, | June 30,", "2006 | 2007 | 2007 | 2006 | 2007"],
                (2, 1, 0), 1, "Q3 2007 print (October)"),
    "Q3 2007": (2007, 3, "2007-09-30", ["September 30,2006 | June 30,2007 | September 30,2007 | September 30,2006 | September 30,2007"],
                (2, 1, 0), 1, "Q4 2007 print (January)"),
    "Q4 2007": (2007, 4, "2007-12-31", ["December 31,2007 | September 30,2007 | December 31,2006 | December 31,2007 | December 31,2006"],
                (0, 1, 2), 0, "Q1 2008 print (April)"),
    "Q1 2008": (2008, 1, "2008-03-31", ["March 31,2008 | December 31,2007 | March 31,2007"], (0, 1, 2), 0, "Q2 2008 print (July)"),
    "Q2 2008": (2008, 2, "2008-06-30", ["June 30,2008 | March 31,2008 | June 30,2007 | June 30,2008 | June 30,2007"], (0, 1, 2), 0,
                "Q3 2008 print (October)"),
    "Q3 2008": (2008, 3, "2008-09-30", ["September 30,2008 | June 30,2008 | September 30,2007** | September 30,2008 | September 30,2007**"],
                (0, 1, 2), 0, "Q4 2008 print (January)"),
    "Q4 2008": (2008, 4, "2008-12-31", ["December 31,2008 | September 30,2008 | December 31,2007 | December 31,2008 | December 31,2007"],
                (0, 1, 2), 0, "Q1 2009 print (April)"),
    "Q1 2009": (2009, 1, "2009-03-31", ["March 31,2009 | December 31,2008 | March 31,2008"], (0, 1, 2), 0, "Q2 2009 print (July)"),
    "Q2 2009": (2009, 2, "2009-06-30", ["June 30,2009 | March 31,2009 | June 30,2008 | June 30,2009 | June 30,2008"], (0, 1, 2), 0,
                "Q3 2009 print (October)"),
    "Q3 2009": (2009, 3, "2009-09-30", ["September 30,2009 | June 30,2009** | September 30,2008 | September 30,2009** | September 30,2008"],
                (0, 1, 2), 0, "Q4 2009 print (January)"),
}
SUB_ROW, CHURN_ROW, SAC_ROW = r"Subscribers: end of period", r"Churn", r"Subscriber acquisition cost"
STMT = r"Consolidated Statements of Operations"
OTHER = r"^Consolidated Other [Dd]ata$"


def statement(qq):
    """The three-month (and, for a Q4, twelve-month) columns of a release's statements, by its own header."""
    p = R[qq]
    hdr = PR[qq][3]
    for k, h in enumerate(hdr, start=1):
        got = line_after(p, r"^Three Months Ended", k)
        assert got == h, (qq, got, h)
    get = lambda lab, **kw: row(p, lab, anchor=STMT, **kw)
    out = {}
    for key, lab in (("rev", "Revenues"), ("gp", "Gross profit"), ("oi", "Operating income"), ("pti", "Income before income taxes"),
                     ("ni", "Net income")):
        out[key] = get(lab)
    out["tax"] = get(r"Income taxes|Provision for income taxes")
    out["eps"] = row(p, "Diluted", anchor=STMT, after=r"^Net income per share")
    out["shares"] = row(p, "Diluted", anchor=STMT, after=r"^Weighted average common shares outstanding")
    out["cash"] = row(p, "Cash and cash equivalents", anchor=r"Consolidated Balance Sheets")
    out["sti"] = row(p, "Short-term investments", anchor=r"Consolidated Balance Sheets")
    out["subs"] = row(p, SUB_ROW, anchor=OTHER)
    out["churn"] = row(p, CHURN_ROW, anchor=OTHER)
    out["sac"] = row(p, SAC_ROW, anchor=OTHER)
    out["repo"] = row(p, "Repurchases of common stock", anchor=r"Consolidated Statements of Cash Flows")
    return out


PRINTS = []
for qq, (fy, q, pe, hdr, (c, pq, ya), bs, nxt) in PR.items():
    acc, sid = REL[qq]
    pubd, when = pub(acc)
    s = statement(qq)
    v = lambda k, i: s[k][0][i]
    raw = {"sales_k": v("rev", c), "sales_prior_k": v("rev", ya), "sales_prev_q_k": v("rev", pq),
           "gross_profit_k": v("gp", c), "gross_profit_prior_k": v("gp", ya), "op_income_k": v("oi", c), "op_income_prior_k": v("oi", ya),
           "pretax_k": v("pti", c), "subs_k": v("subs", c), "subs_prior_k": v("subs", ya), "churn_pct": v("churn", c),
           "churn_prior_pct": v("churn", ya), "sac_usd": v("sac", c), "sac_prior_usd": v("sac", ya),
           "cash_k": s["cash"][0][bs], "sti_k": s["sti"][0][bs]}
    gm, gm0 = raw["gross_profit_k"] / raw["sales_k"] * 100, raw["gross_profit_prior_k"] / raw["sales_prior_k"] * 100
    om, om0 = raw["op_income_k"] / raw["sales_k"] * 100, raw["op_income_prior_k"] / raw["sales_prior_k"] * 100
    repo = -v("repo", c)
    if "before the open" in when:
        quote(R[qq], "The Netflix earnings call will be webcast today at 8:30 a.m. Eastern Time")
    release_time = (f"before the open: 8-K {when.split(',')[0]}; the call 'today at 8:30 a.m. Eastern Time'" if "before the open" in when
                    else f"after the close on {dt.date.fromisoformat(pubd) - dt.timedelta(days=1 if dt.date.fromisoformat(pubd).weekday() else 3):%b %d}: 8-K {when.split(',')[0]}; public before the open of the next trading day {pubd}")
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{dt.date.fromisoformat(acc and ROWS[acc][0]):%b %d}",
          "release_time": release_time, "period_end": pe, "raw": raw,
          "rows": {k: s[k][1] for k in ("rev", "gp", "oi", "pti", "eps", "shares", "subs", "churn", "sac", "cash", "sti", "repo")},
          "header": hdr,
          "sales_b": round(raw["sales_k"] / 1e6, 4), "sales_pct": pct1(raw["sales_prior_k"], raw["sales_k"]),
          "seq_pct": pct1(raw["sales_prev_q_k"], raw["sales_k"]), "subs_m": round(raw["subs_k"] / 1000, 3),
          "subs_pct": pct1(raw["subs_prior_k"], raw["subs_k"]), "churn_pct": raw["churn_pct"],
          "churn_bp": round((raw["churn_pct"] - raw["churn_prior_pct"]) * 100 + 0.0, 1), "sac_usd": raw["sac_usd"],
          "sac_pct": pct1(raw["sac_prior_usd"], raw["sac_usd"]), "gross_margin": round(gm + 0.0, 2),
          "gross_margin_bp": round((gm - gm0) * 100 + 0.0, 1), "op_margin": round(om + 0.0, 2), "op_margin_bp": round((om - om0) * 100 + 0.0, 1),
          "eps_q": v("eps", c), "eps_q_prior": v("eps", ya), "diluted_shares_m": round(v("shares", c) / 1000, 3),
          "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4),
          "sales_note": (f"revenues ${raw['sales_k'] / 1000:,.1f}M vs ${raw['sales_prior_k'] / 1000:,.1f}M a year earlier, "
                         f"${raw['sales_prev_q_k'] / 1000:,.1f}M the quarter before (the release's statement of operations)"),
          "subs_note": (f"subscribers {raw['subs_k'] / 1000:.3f}M at the quarter end vs {raw['subs_prior_k'] / 1000:.3f}M a year earlier; "
                        f"churn {raw['churn_pct']:.1f}% vs {raw['churn_prior_pct']:.1f}%; subscriber acquisition cost ${raw['sac_usd']:.2f} "
                        f"vs ${raw['sac_prior_usd']:.2f} (the release's other data)"),
          "eps_note": (f"GAAP diluted EPS ${v('eps', c):.2f} vs ${v('eps', ya):.2f}; the release's non-GAAP net income excludes "
                       "stock-based compensation, which recurs, so GAAP is used"),
          "shares_note": f"diluted shares {v('shares', c) / 1000:,.1f}M",
          "next_print": nxt}
    if repo:
        pr["note"] = f"repurchases of common stock ${repo / 1000:,.1f}M in the quarter (the release's cash flow statement)"
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a = lambda k: s[k][0][3]
        a0 = lambda k: s[k][0][4]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"FY{fy % 100:02d} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"FY{fy % 100:02d} operating income ${a('oi') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${a('pti') / 1000:,.1f}M / revenues ${a('rev') / 1000:,.1f}M ({qq} release)",
            "gross_margin": round(a("gp") / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "sub_growth": pr["subs_pct"], "tax_rate": round(a("tax") / a("pti"), 3),
            "tax_note": f"FY{fy % 100:02d} income taxes ${a('tax') / 1000:,.1f}M / pre-tax ${a('pti') / 1000:,.1f}M",
            "rows": [s[k][1] for k in ("rev", "gp", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)
# Q4 2007's year-ago column is the Q4 2006 release's own figures; the Q3 2008 and Q4 2008 releases revise the year-ago quarters
# (the lease financing obligations) and are read as they print them (the CRM 'same release' reading)

# ── guides: each release's Business Outlook, by its headings; the 8-K of 2008-10-06 ──────────────────────────────────────────────
PRIOR = {"Q4 2006": "Q4 2006", "Q1 2007": "Q1 2007"}      # year-ago revenues read from those releases
def prior_rev(qq):
    """The year-ago quarter's revenues from that quarter's own release (the CRM and NVDA level rule)."""
    if qq in ("Q4 2006", "Q1 2007"):
        p = R[qq]
        line_after(p, r"^Three Months Ended", 1)
        vals, rw = row(p, "Revenues", anchor=STMT)
        return vals[2], rw, REL[qq][1]
    pr = next(x for x in PRINTS if x["quarter"] == qq)
    return pr["raw"]["sales_k"], pr["rows"]["rev"], pr["source"]


def money_range(s, unit):
    m = re.search(r"\$([\d.]+) (million|billion) to \$([\d.]+) (million|billion)", s)
    k = {"million": 1, "billion": 1000}
    lo, hi = float(m.group(1)) * k[m.group(2)], float(m.group(3)) * k[m.group(4)]
    return [lo, hi]


def outlook(p, heading):
    """The four bullets under a Business Outlook heading (ending subscribers, revenue, GAAP net income, GAAP EPS)."""
    lines = text(p)[1]
    i = next(j for j in range(len(lines)) if lines[j] == heading)
    out = {}
    for ln in lines[i + 1:i + 5]:
        assert ln.startswith("• | "), (heading, ln)
        body = ln[4:]
        quote(p, body)
        key = ("subs" if body.startswith("Ending subscribers") else "rev" if body.startswith("Revenue") else
               "ni" if body.startswith("GAAP net income") else "eps" if body.startswith("GAAP EPS") else None)
        assert key, body
        out[key] = body
    return out


def eps_range(s):
    m = re.search(r"GAAP EPS of \$([\d.]+) to \$([\d.]+)", s)
    return [float(m.group(1)), float(m.group(2))]


GUIDES = []
QWORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
GSPEC = [  # release, quarters guided, the full-year heading
    ("Q3 2007", ["Q4 2007"], "Full-Year 2007"), ("Q4 2007", ["Q1 2008"], "Full-Year 2008"), ("Q1 2008", ["Q2 2008"], "Full-Year 2008"),
    ("Q2 2008", ["Q3 2008", "Q4 2008"], "Full-Year 2008"), ("GUP", ["Q4 2008"], None), ("Q3 2008", ["Q4 2008"], "Updated Full-Year 2008"),
    ("Q4 2008", ["Q1 2009"], "Full-Year 2009"), ("Q1 2009", ["Q2 2009"], "Full-Year 2009"),
    ("Q2 2009", ["Q3 2009", "Q4 2009"], "Full-Year 2009"), ("Q3 2009", ["Q4 2009"], "Full-Year 2009")]
YA = {"Q4 2007": "Q4 2006", "Q1 2008": "Q1 2007", "Q2 2008": "Q2 2007", "Q3 2008": "Q3 2007", "Q4 2008": "Q4 2007",
      "Q1 2009": "Q1 2008", "Q2 2009": "Q2 2008", "Q3 2009": "Q3 2008", "Q4 2009": "Q4 2008"}
for rel, qs, fyh in GSPEC:
    p = R[rel]
    if rel == "GUP":
        sid, (pubd, _) = GUP[1], pub(GUP[0])
        doc = "8-K of 2008-10-06"
    else:
        sid, pubd = REL[rel][1], pub(REL[rel][0])[0]
        doc = f"{rel} release"
    for gq in qs:
        if rel == "GUP":
            lines = text(p)[1]
            i = next(j for j in range(len(lines)) if lines[j] == "Fourth-Quarter 2008")
            b = {}
            for ln in lines[i + 2:i + 6]:
                body = ln[4:]
                quote(p, body)
                b["subs" if body.startswith("Ending") else "rev" if body.startswith("Revenue") else "ni" if body.startswith("GAAP net") else "eps"] = body
            quote(p, "The company revised guidance for the fourth quarter as follows:")
        else:
            b = outlook(p, f"{QWORD[int(gq[1])]}-Quarter {gq[3:]}")
        lv = money_range(b["rev"], 1)
        prior_k, prior_row, prior_src = prior_rev(YA[gq])
        prior_m = prior_k / 1000
        g = {"fy": int(gq[3:]), "published": pubd, "source": sid, "doc": doc, "quarter": gq, "level_stated": True, "level_m": lv,
             "prior_label": YA[gq], "prior_sales_m": round(prior_m, 3), "prior_source": prior_src, "prior_row": prior_row,
             "yoy_pct": [round((x / round(prior_m, 3) - 1) * 100 + 0.0, 1) for x in lv], "quote": b["rev"],
             "display": f"{b['subs']}; {b['eps']} (the quarter's EPS, display only)"}
        if rel == "GUP":
            g["note"] = quote(p, "Excluding the one-time $6.5 million credit given to subscribers related to the August service "
                                 "interruption, third-quarter revenue is also expected to be within the company’s previous guidance "
                                 "of $343 million to $348 million.")
        GUIDES.append(g)
    if fyh:
        b = outlook(p, fyh)
        rv = money_range(b["rev"], 1)
        GUIDES.append({"fy": int(fyh[-4:]), "published": pubd, "source": sid, "doc": doc,
                       "rev_guide_usd_b": [round(x / 1000, 4) for x in rv], "rev_quote": b["rev"],
                       "eps_guide": eps_range(b["eps"]), "eps_quote": b["eps"], "eps_guide_note": "GAAP diluted EPS",
                       "display": f"{b['subs']}; {b['ni']}"})
quote(R["Q1 2008"], "GAAP EPS of $1.16 to $1.29 per diluted share, down from $1.18 to $1.30 per diluted share")
UNFILED = ("the Q1 2008 release's FY2008 ranges are stated against earlier ranges ('down from $1.18 to $1.30 per diluted share', revenue "
           "'up from $1.345 billion to $1.385 billion') that no filing published between the Q4 2007 release and it: that update was not "
           "filed (no 8-K between 2008-01-23 and 2008-04-21), so it is unused and the Q4 2007 range stands until the Q1 2008 release")
next(g for g in GUIDES if g["doc"] == "Q1 2008 release" and g.get("eps_guide"))["note"] = UNFILED
for g in GUIDES:
    if g.get("level_stated"):
        g["yoy_pct"] = [round((x / g["prior_sales_m"] - 1) * 100 + 0.0, 1) for x in g["level_m"]]

# ── history vintages: each 10-K's selected data and statements ────────────────────────────────────────────────────────────────
F06, F07, F08 = D["F2006"], D["F2007"], D["F2008"]
mirror = {
    "benefit_k": 34905.0, "net_income_k": 42027.0, "settlement_accrual_k": 8100.0,
    "quote": quote(F06, "Net income for the year includes a benefit of realized deferred tax assets of $34,905 or approximately $0.53 per "
                        "diluted share, related to the recognition of the Company’s deferred tax assets"),
    "settlement_quote": quote(F06, "In addition, general and administrative expenses includes an accrual of $8.1 million (net of expected "
                                   "insurance proceeds for reimbursement of legal defense costs of $0.9 million) related to the proposed "
                                   "settlement costs of the Chavez vs. Netflix, Inc. lawsuit"),
    "nongaap_quote": quote(R["Q4 2005"], "Excluding the benefit of the realized deferred tax assets, non-GAAP net income for fiscal 2005 "
                                         "was $26.1 million, or $0.40 per diluted share."),
}
mirror["net_income_row"] = row(F06, r"Net income \(loss\)", anchor=r"^Item 6\.", after=r"^2002 \(1\) \| 2003", n=5)[1]
assert mirror["net_income_row"].endswith("| 42,027 | 49,082")
FIRST_EXCL = {"2005": (
    "excluded, a year distorted by a one-off benefit (method r2's mirror of the AAPL FY2002 test): 'Net income for the year includes "
    "a benefit of realized deferred tax assets of $34,905 or approximately $0.53 per diluted share' (the 10-K's selected data, $ thousands), "
    "larger than the year's $7,122K of net income without it (derived: $42,027K less $34,905K), so the reported $0.64 is more than double the "
    "year's EPS without it; the Chavez settlement accrual ($8.1 million, a one-off charge) added back still leaves $15.2M, under the "
    "benefit; no filing publishes a GAAP figure excluding only them (the Q4 2005 release's $0.40 is non-GAAP, also excluding stock-based "
    "compensation, which recurs). FY2005 is not the latest year of any vintage, so it takes the years before it (the ACN FY02, PFE 2003 "
    "and CRM FY2004 rule): FY2003 ($0.10) and FY2004 ($0.33) leave with it, and 1998-2002 are losses; the history and the P/E window "
    "start with FY2006 (2006-01-01)")}


def vintage(f, sid, pubd, cols, years, why, business, note, fy_label, published_note):
    """A 10-K vintage: EPS, revenues and diluted shares from Item 6 (the columns given), the last year's margins, tax and cash
    flow from the statements."""
    p = D[f]
    a = r"^Item 6\.? *\|? *Selected Financial Data$"
    lines = text(p)[1]
    i6 = [j for j in range(len(lines)) if re.search(a, lines[j])][-1]
    an = re.escape(lines[i6])
    rev, rr = row(p, "Revenues", anchor=an, n=5)
    eps, er = row(p, "Diluted", anchor=an, after=r"^Net income \(loss\) per share:$|^Net income per share:$", n=5)
    sh, shr = row(p, "Diluted", anchor=an, after=r"^Weighted-average", n=5)
    subs, sr = row(p, "Total subscribers at end of period", anchor=an, n=5)
    ix = {y: cols.index(y) for y in years}
    last, prev = years[-1], years[-1] - 1
    st = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$|^Consolidated Statements of Operations$"
    srev, s1 = row(p, "Revenues", anchor=st, n=3)
    sgp, s2 = row(p, "Gross profit", anchor=st, n=3)
    soi, s3 = row(p, r"Operating income", anchor=st, n=3)
    spt, s4 = row(p, "Income before income taxes", anchor=st, n=3)
    stx, s5 = row(p, r"Provision for income taxes|Provision for \(benefit from\) income taxes", anchor=st, n=3)
    j = 2 if f == "F2006" else 0              # the FY2006 10-K's statements run 2004-2006, the later ones current year first
    assert srev[j] == rev[ix[last]]
    cf = r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$|^Consolidated Statements of Cash Flows$"
    ocf, c1 = row(p, "Net cash provided by operating activities", anchor=cf, n=3)
    icf, c2 = row(p, "Net cash used in investing activities", anchor=cf, n=3)
    pst, c3 = row(p, "Purchases of short-term investments", anchor=cf, n=3)
    sst, c4 = row(p, "Proceeds from sale of short-term investments", anchor=cf, n=3)
    fcf = ocf[j] + icf[j] - pst[j] - sst[j]
    bs = r"^CONSOLIDATED BALANCE SHEETS$|^Consolidated Balance Sheets$"
    cash, b1 = row(p, "Cash and cash equivalents", anchor=bs, n=2)
    bj = 1 if f == "F2006" else 0
    try:
        sti, b2 = row(p, "Short-term investments", anchor=bs, n=2)
        sti_v = sti[bj]
    except (AssertionError, StopIteration):
        sti_v, b2 = 0.0, None
    eps_years = [y for y in years if y >= 2006]
    v = {"published": pubd, "sources": [sid], "fy_label": fy_label, "company": "Netflix, Inc.", "exchange": "Nasdaq",
         "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": {str(y): eps[ix[y]] for y in eps_years}, "eps_sources": {str(y): sid for y in eps_years},
         "eps_excluded": {}, "eps_first_excluded": FIRST_EXCL,
         "eps_rows": [er], "revenue_usd_b": {str(y): round(rev[ix[y]] / 1e6, 6) for y in eps_years},
         "revenue_sources": {str(y): sid for y in eps_years}, "revenue_rows": [rr],
         "diluted_shares_m": {str(y): round(sh[ix[y]] / 1000, 3) for y in eps_years},
         "shares_sources": {str(y): sid for y in eps_years}, "shares_rows": [shr],
         "pe_window_start": "2006-01-01",
         "normalization": note,
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(soi[j] / srev[j] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"FY{last % 100:02d} operating income ${soi[j] / 1000:,.1f}M / revenues ${srev[j] / 1000:,.1f}M ({published_note})",
         "prev_fy_pretax_margin": round(spt[j] / srev[j] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"FY{last % 100:02d} income before income taxes ${spt[j] / 1000:,.1f}M / revenues ${srev[j] / 1000:,.1f}M ({published_note})",
         "prev_fy_gross_margin": round(sgp[j] / srev[j] * 100 + 0.0, 2),
         "prev_fy_sales_growth": pct1(rev[ix[prev]], rev[ix[last]]),
         "prev_fy_sub_growth": pct1(subs[ix[prev]], subs[ix[last]]),
         "tax_rate": round(stx[j] / spt[j], 3),
         "tax_note": f"FY{last % 100:02d} provision for income taxes ${stx[j] / 1000:,.1f}M / pre-tax ${spt[j] / 1000:,.1f}M ({published_note})",
         "fcf_b": round(fcf / 1e6, 4), "fcf_label": f"FY{last % 100:02d}",
         "fcf_note": (f"net cash provided by operating activities ${ocf[j] / 1000:,.1f}M less net cash used in investing activities "
                      f"${-icf[j] / 1000:,.1f}M excluding purchases and sales of short-term investments (the company's definition)"),
         "cash_b": round((cash[bj] + sti_v) / 1e6, 4),
         "dividend_annual": 0.0,
         "dividend_note": "none: '" + quote(p, "We have not declared or paid any cash dividends, and we have no present intention of paying "
                                               "any cash dividends in the foreseeable future.") + f"' ({published_note})",
         "business_line": business,
         "groups": [["Subscription revenues", round(rev[ix[last]] / 1e6, 4), pct1(rev[ix[prev]], rev[ix[last]])]],
         "groups_basis": f"FY{last % 100:02d} revenues ({published_note}: one line, subscription), growth on the year before",
         "published_note": published_note,
         "rows": [rr, er, shr, sr, s1, s2, s3, s4, s5, c1, c2, c3, c4, b1] + ([b2] if b2 else [])}
    return v


NORM = ("GAAP diluted EPS, each year from the latest filing that reports it ({}): the releases' non-GAAP net income excludes "
        "stock-based compensation, which recurs, so GAAP stands (the NKE FY2007 and AVGO rule); FY2007's $7.0 million Blockbuster "
        "settlement gain is under a tenth of its $111.5M pre-tax income and stays in (the ACN rule for a one-off with no figure without it)")
WHY06 = ("'" + quote(F06, "We are the largest online movie rental subscription service providing more than 6,300,000 subscribers access to a "
                          "comprehensive library of more than 70,000 movie, television and other filmed entertainment titles on DVD.")
         + "' '" + quote(F06, "The market for in-home filmed entertainment is intensely competitive and subject to rapid change.")
         + "' '" + quote(F06, "New technologies for delivery of in-home filmed entertainment, such as VOD and digital delivery of content "
                              "over the Internet, continue to receive considerable media and investor attention.") + "' (FY2006 10-K)")
WHY07 = ("'" + quote(F07, "We are the largest online movie rental subscription service in the United States, providing approximately 7.5 "
                          "million subscribers access to approximately 90,000 DVD titles plus a growing library of more than 6,000 choices "
                          "that can be watched instantly on their personal computers, or PCs.")
         + "' '" + quote(F07, "The market for in-home filmed entertainment is intensely competitive and subject to rapid change.")
         + "' '" + quote(F07, "New technologies for delivery of in-home filmed entertainment, such as VOD and Internet delivery of content, "
                              "continue to receive considerable media and investor attention.") + "' (FY2007 10-K)")
WHY08 = ("'" + quote(F08, "With more than 10 million subscribers, we are the largest online movie rental subscription service in the United "
                          "States.")
         + "' '" + quote(F08, "The market for in-home entertainment video is intensely competitive and subject to rapid change.")
         + "' '" + quote(F08, "New technologies for delivery of in-home entertainment video, such as VOD and Internet delivery of content, "
                              "continue to receive considerable media and investor attention.") + "' (FY2008 10-K)")
for f in ("F2006", "F2007", "F2008"):
    assert "cyclical" not in text(D[f])[0].lower(), f      # no 10-K calls the business cyclical: DURABLE (the MU rule)
V = [vintage("F2006", SID["F2006"], SOURCES[SID["F2006"]]["published"], [2002, 2003, 2004, 2005, 2006], [2002, 2003, 2004, 2005, 2006],
             WHY06, "online movie rental subscription service: DVDs by mail", NORM.format("FY2006 10-K for 2006"), "FY06", "FY2006 10-K"),
     vintage("F2007", SID["F2007"], SOURCES[SID["F2007"]]["published"], [2007, 2006, 2005, 2004, 2003], [2003, 2004, 2005, 2006, 2007],
             WHY07, "online movie rental subscription service: DVDs by mail and movies watched instantly on PCs",
             NORM.format("FY2007 10-K for 2006-2007"), "FY07", "FY2007 10-K"),
     vintage("F2008", SID["F2008"], SOURCES[SID["F2008"]]["published"], [2008, 2007, 2006, 2005, 2004], [2004, 2005, 2006, 2007, 2008],
             WHY08, "online movie rental subscription service: DVDs by mail and streaming to PCs, Macs and TVs",
             NORM.format("FY2008 10-K for 2006-2008"), "FY08", "FY2008 10-K")]
V[0]["cash_return_text"] = "no share repurchase in the FY2006 10-K; no dividend"
V[1]["cash_return_text"] = ("'" + quote(F07, "On January 31, 2008, the Company’s Board of Directors authorized a stock repurchase program "
                                             "allowing the Company to repurchase up to $100.0 million of its common stock through the end of "
                                             "2008.") + "' (FY2007 10-K); no dividend")
V[2]["cash_return_text"] = ("'" + quote(F08, "On January 26, 2009, the Company announced that its Board of Directors authorized a stock "
                                             "repurchase program for 2009.") + "' 'up to $175 million in 2009' (FY2008 10-K); no dividend")
quote(F08, "the Company anticipates a repurchase program of up to $175 million in 2009")
for v in V:
    assert v["eps_normalized"]["2006"] == 0.71

LISTING = {"first_trading_day": "2002-05-23", "source": SID["F2006"], "exchange": "Nasdaq",
           "quote": quote(F06, "Our common stock has traded on the NASDAQ Global Select Market and its predecessor, the NASDAQ National "
                               "Market, under the symbol “NFLX” since our initial public offering on May 23, 2002.")}
assert TDAYS[0] == "2002-05-23"
SPLITS = [{"published": SOURCES[SID["F2003"]]["published"], "source": SID["F2003"], "effective": "2004-02-12", "ratio": 2,
           "label": "two-for-one",
           "note": ("'" + quote(D["F2003"], "On January 16, 2004, our Board of Directors declared a two-for-one stock split in the form of a "
                                            "stock dividend on our outstanding common stock. The additional shares of common stock were "
                                            "distributed on February 11, 2004.") + "' (FY2003 10-K); effective on Yahoo's split date, "
                    "2004-02-12, the first trading day on the new basis; every 10-K from the FY2003 10-K restates the earlier years, "
                    "and no per-share fact a model reads was published before it")}]

# ── debt: the 8-Ks that change the balance text (no print or guide field; display only) ───────────────────────────────────────
DEBT = []
for acc, sid, title, q in (
        ("0001193125-09-194962", "NF22", "Netflix 8-K of 2009-09-21 (Items 1.01, 2.03): the Credit Agreement",
         "The Credit Agreement provides for a $100 million revolving line of credit, with a $10 million letter of credit subfacility, "
         "terminating September 16, 2012 (the “Maturity Date”)."),
        ("0001193125-09-229334", "NF23", "Netflix 8-K of 2009-11-09 (Items 1.01, 1.02, 2.03): the 8.50% Senior Notes due 2017",
         "On November 6, 2009, Netflix, Inc. (the “Company”) issued $200 million aggregate principal amount of its 8.50% Senior Notes "
         "due 2017 (the “Notes”) to J.P. Morgan Securities Inc. and Morgan Stanley & Co. Incorporated (the “Initial Purchasers”).")):
    src(sid, acc, title, "the balance text (display only)")
    p8 = path(acc, "8-K__*.rows.txt")
    DEBT.append({"published": SOURCES[sid]["published"], "source": sid, "quote": quote(p8, q),
                 "note": ("a $100 million revolving line of credit (the Credit Agreement of 2009-09-16; the 8-K gives no amount drawn)"
                          if sid == "NF22" else "$200 million of 8.50% Senior Notes due 2017 issued 2009-11-06; the Credit Agreement repaid "
                          "and terminated ('" + quote(p8, "In connection with the Notes Offering (as defined below), the Company repaid all "
                          "outstanding amounts under and terminated its Credit Agreement") + "')")})

FACTS = {
    "_doc": ("Netflix, Inc. (NASDAQ: NFLX, CIK 1065280), the fiftieth ticker: the dated fact sheet for the retrospective series "
             "(retro/README.md, 'NFLX'). Generated by retro/generators/nflx/gen_nflx.py from the filings themselves (a full-data batch: "
             "www.sec.gov and data.sec.gov served a generic client name on 2026-11-30); every source's date is EDGAR's acceptance time "
             "by the acceptance-time rule. Prices: Yahoo's split-adjusted series times the splits after AS_OF (x7 for 2015-07-15, x10 "
             "for 2025-11-17), the price as traded."),
    "ticker": "NFLX",
    "sources": SOURCES,
    "listing": LISTING,
    "fiscal_calendar": "calendar year (fiscal year ends December 31)",
    "price_basis": "as traded: Yahoo's split-adjusted close times the splits after AS_OF",
    "history_vintages": V,
    "prints": PRINTS,
    "guides": GUIDES,
    "dividends": [], "events": [], "company_names": [], "distributions": [],
    "splits": SPLITS,
    "debt": DEBT,
    "fy2005_mirror_test": mirror,
    "rule_t": RT,
}
out = A.out or os.path.join(REPO, "retro", "facts", "NFLX.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(FACTS, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_nflx.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}")
for k in ("subs", "churn", "gross_margin", "sac", "op_margin"):
    print(k, RT[k]["values"], RT[k]["thresholds"])
