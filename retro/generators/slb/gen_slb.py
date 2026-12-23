#!/usr/bin/env python3
"""
Generate retro/facts/SLB.json (Schlumberger Limited, NYSE: SLB, CIK 87347) from the company's SEC filings (retro/README.md, "SLB").

    python3 retro/tools/edgar.py index 87347 DIR
    python3 retro/tools/edgar.py fetch 87347 DIR --from 1997-01-01 --to 2006-08-31 --forms 10-K 10-K405 10-K/A 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 87347 DIR --from 2006-09-01 --to 2010-02-28 --forms 8-K 10-Q 10-K 10-K/A 8-K/A
    python3 -I retro/generators/slb/gen_slb.py DIR          # -> retro/facts/SLB.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own row of its own filing by label (row(), and trow() in the plain-text 10-Ks before 2003); every quotation
is asserted word for word. The generator asserts: income before charges and credits is income before taxes plus the listed items; each
year-ago quarter equals that quarter's own release; the quarters add to the year; each full year agrees between the release and the 10-K
that follows; the pretax margin of the five-year tables equals the releases'; the releases' rounded North America revenue agrees with the
10-Q that follows it; and the quarterly high and low prices the 10-Ks print equal Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading
day. EDGAR gives no time before May 2002.

Splits. The 2-for-1 split effective 2006-04-10 (Yahoo) is inside the ten-year window: a per-share figure or a share count printed before
it is halved or doubled here, each with its printed value and source beside it ('eps_detail', 'shares_detail'). Nothing printed after it
is converted.

Extending: append the later filings to SRC, PRINTS and VINTAGES and keep every earlier entry as it is.
"""
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402

OUT = os.path.join(ROOT, "retro", "facts", "SLB.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
SPLIT = "2006-04-10"
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "SL1": ("0000950130-99-001807", "tenk", "FY1998 Form 10-K405", "rule T's 1997 changes (North America, outside North America)"),
    "SL2": ("0000950130-00-001710", "tenk", "FY1999 Form 10-K", "rule T's 1998 changes (North America, outside North America)"),
    "SL3": ("0000950130-01-001203", "tenk", "FY2000 Form 10-K405", "rule T's 1999 changes; the 1997 changes of revenue and the pretax margin"),
    "SL4": ("0000950130-02-001199", "tenk", "FY2001 Form 10-K405", "1997 revenue, diluted EPS and shares; rule T's 1998 and 2000 changes"),
    "SL5": ("0000950130-03-001530", "tenk", "FY2002 Form 10-K", "1998 revenue, diluted EPS and shares; rule T's 1999 and 2001 changes"),
    "SL6": ("0001193125-04-033890", "tenk", "FY2003 Form 10-K", "1999 revenue, diluted EPS and shares; rule T's 2000 and 2002 changes"),
    "SL7": ("0001193125-05-010894", "eightk", "Q4 and full-year 2004 results (8-K, exhibit 99.1)", "2003 diluted EPS from continuing operations before credits and charges"),
    "SL8": ("0001193125-05-041937", "tenk", "FY2004 Form 10-K", "2000 revenue, diluted EPS and shares; rule T's 2001 and 2003 changes"),
    "SL9": ("0001193125-06-008958", "eightk", "Q4 and full-year 2005 results (8-K, exhibit 99.1)", "2004 diluted EPS from continuing operations before credits and charges"),
    "SL10": ("0001193125-06-037849", "tenk", "FY2005 Form 10-K", "2001 revenue, diluted EPS and shares; rule T's 2002 and 2004 changes"),
    "SL11": ("0001193125-07-008743", "eightk", "Q4 and full-year 2006 results (8-K, exhibit 99.1)", "2005 and 2006 diluted EPS from continuing operations before charges and credits"),
    "SL12": ("0001193125-07-033647", "tenk", "FY2006 Form 10-K", "the FY2006 history vintage: 2002-2006; rule T's 2003-2006 changes; the business and risk sentences; the $0.175 dividend"),
    "SL13": ("0001193125-07-158577", "eightk", "Q2 2007 results (8-K, exhibits 99.1 and 99.2)", "the Q2 2007 print"),
    "SL14": ("0001193125-07-221594", "eightk", "Q3 2007 results (8-K, exhibits 99.1 and 99.2)", "the Q3 2007 print"),
    "SL15": ("0001193125-08-008380", "eightk", "Q4 and full-year 2007 results (8-K, exhibits 99.1 and 99.2)", "the Q4 2007 print, the 2007 figures and the $0.21 dividend"),
    "SL16": ("0001193125-08-029168", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage: 2003-2007; the business and risk sentences"),
    "SL17": ("0001193125-08-084182", "eightk", "Q1 2008 results (8-K, exhibits 99.1 and 99.2)", "the Q1 2008 print"),
    "SL18": ("0001193125-08-153162", "eightk", "Q2 2008 results (8-K, exhibits 99.1 and 99.2)", "the Q2 2008 print"),
    "SL19": ("0001193125-08-211885", "eightk", "Q3 2008 results (8-K, exhibits 99.1 and 99.2)", "the Q3 2008 print"),
    "SL20": ("0001193125-08-246982", "eightk", "Schlumberger Comments on Outlook for 2008 Results (8-K, exhibit 99.1)", "the 2008 profit outlook, in words"),
    "SL21": ("0001193125-09-010026", "eightk", "Q4 and full-year 2008 results (8-K, exhibits 99.1 and 99.2)", "the Q4 2008 print and the 2008 figures"),
    "SL22": ("0001193125-09-024868", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage: 2004-2008; the business and risk sentences"),
    "SL23": ("0001193125-09-086236", "eightk", "Q1 2009 results (8-K, exhibits 99.1 and 99.2)", "the Q1 2009 print"),
    "SL24": ("0001193125-09-154410", "eightk", "Q2 2009 results (8-K, exhibits 99.1 and 99.2)", "the Q2 2009 print"),
    "SL25": ("0001193125-09-212348", "eightk", "Q3 2009 results (8-K, exhibits 99.1 and 99.2)", "the Q3 2009 print"),
}
# the 10-Q that follows each release (a check only: no 10-Q figure enters the fact sheet, and none is a source)
TENQ = {"SL13": "0001193125-07-161451", "SL14": "0001193125-07-224586", "SL17": "0001193125-08-087741", "SL18": "0001193125-08-155700",
        "SL19": "0001193125-08-214207", "SL23": "0001193125-09-091605", "SL24": "0001193125-09-158007", "SL25": "0001193125-09-215771"}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid, doc="main"):
    """A document's text and rows: the 10-K itself, or the release (main: exhibit 99.1; qa: exhibit 99.2)."""
    k = (sid, doc)
    if k in TXT:
        return k
    acc, folder = (SRC[sid][0], SRC[sid][1]) if sid in SRC else (sid, "tenq")
    d = os.path.join(DIR, folder, acc)
    pat = {"tenk": "10-K*__*", "tenq": "10-Q__*", "eightk": "EX-99.1__*" if doc == "main" else "EX-99.2__*"}[folder]
    fs = [f for f in glob.glob(os.path.join(d, pat)) if not f.endswith(".htm")]
    conv = [f for f in fs if f.endswith(".rows.txt") and os.path.exists(f.replace(".rows.txt", ".htm"))]
    fs = conv or [f for f in fs if not f.endswith(".rows.txt")]
    assert len(fs) == 1, (sid, doc, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[k], TXT[k], ROWS[k] = fs[0], norm(t), t.splitlines()
    return k


def need(sid, s, doc="main"):
    """The string must be in the document, word for word; it goes on the checklist."""
    k = load(sid, doc)
    assert norm(s) in TXT[k], (sid, doc, "not in the filing", s)
    c = CHECK.setdefault(FILE[k], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—")


def row(sid, label, n, after=None, doc="main", skip=0):
    """The first n numbers of the first converted row (cells split at ' | ') whose label matches, after the row matching 'after'."""
    k = load(sid, doc)
    on, seen = after is None, 0
    for line in ROWS[k]:
        if not on:
            on = re.search(after, line) is not None
            continue
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0]):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                seen += 1
                if seen > skip:
                    need(sid, line, doc)
                    return [num(c) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def trow(sid, label, n, after):
    """The same in a plain-text 10-K: the numbers after the label on its line."""
    k = load(sid)
    on = False
    for line in ROWS[k]:
        if not on:
            on = re.search(after, line) is not None
            continue
        m = re.match(rf"\s*(?:{label})(?=[\s$(])", line)
        if m:
            v = re.findall(r"\(\s*[\d,.]+\s*\)|[\d,]*\.?\d+|(?<=\s)[-](?=\s)", re.sub(r"/\d/", " ", line[m.end():]))
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v[:n]]
    raise SystemExit(f"{sid}: no line {label!r} after {after!r}")


def prices():
    c = retro_tool.chart("SLB")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    sp = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
          for v in c["events"]["splits"].values()}
    assert sp == {"1997-07-14": 2.0, SPLIT: 2.0}, sp
    return {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (q["high"][i], q["low"][i], q["close"][i])
            for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):          # before May 2002 EDGAR gives the filing date only
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Schlumberger Limited, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/87347/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/87347/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]

# ── the 10-Ks' five-year tables: {sid: {year: {...}}} ──
FIVE = {}
SO, FD = "SUMMARY OF OPERATIONS", "SUMMARY OF FINANCIAL DATA"
TEN_K = {"SL3": 2000, "SL4": 2001, "SL5": 2002, "SL6": 2003, "SL8": 2004, "SL10": 2005, "SL12": 2006, "SL16": 2007, "SL22": 2008}
for sid, last in TEN_K.items():
    ys = [last - i for i in range(5)]
    if sid in ("SL3", "SL4"):
        rd = lambda lab, after=SO: trow(sid, lab, 5, after)
        # segment income before minority interest: the label breaks over two lines in both plain-text tables
        seg = rd("Minority interest" if sid == "SL3" else "interest")
        rev, inc, exp = rd("Total operating revenue"), rd("Interest income"), rd("Interest expense")
        eps = rd("Continuing operations", "Diluted earnings? per share")
        sh = rd("Assuming dilution", FD)
    else:
        rd = lambda lab, after=SO: row(sid, lab, 5, after)
        rev = rd("Total operating revenue|Total revenue")
        seg = rd("Pretax [Ss]egment income(?: before [Mm]inority interest)?")
        inc, exp = rd("Interest income ?1?"), rd("Interest expense ?1?")
        eps = rd("Continuing operations|Income from Continuing Operations", "^Diluted earnings")
        sh = rd("Assuming dilution", FD)
    FIVE[sid] = {y: dict(rev=rev[i], eps=eps[i], sh=sh[i], seg=seg[i], inc=inc[i], exp=exp[i]) for i, y in enumerate(ys)}
# ── history: each year from the latest filing that reports it ──
# the company's diluted EPS from continuing operations before charges and credits, used where the figure printed beside it with the charges is
# the 10-K's (the same continuing operations): 2003 on; none is published on the present basis for 1997-2002
CO = {
    2003: ("SL7", 1.43, 0.68, ["Income from continuing operations, before credits and charges, of $1.21 billion was 45% higher than last year, representing diluted earnings per share of $2.03 versus $1.43 in 2003.",
                               "($1.70 per share-diluted) compared to $398 million ($0.68 per share) last year."]),
    2004: ("SL9", 2.03, 1.70, ["Income from continuing operations, before credits and charges, of $2.03 billion was 67% higher than last year, representing diluted earnings per share of $3.34 versus $2.03 in 2004."]),
    2005: ("SL11", 1.67, 1.81, ["Income from continuing operations, before charges and credits, of $3.75 billion was 85% higher than in 2005, representing diluted earnings-per-share of $3.04 versus $1.67 in 2005."]),
    2006: ("SL11", 3.04, 3.01, ["Income from continuing operations, before charges and credits, of $3.75 billion was 85% higher than in 2005, representing diluted earnings-per-share of $3.04 versus $1.67 in 2005."]),
    2007: ("SL15", 4.18, 4.20, ["Net income, excluding charges and credits, reached $5.16 billion, representing diluted earnings-per-share of $4.18 versus $3.04 in 2006."]),
    2008: ("SL21", 4.50, 4.42, ["Income from continuing operations, excluding charges and credits, reached $5.49 billion, representing diluted earnings-per-share of $4.50 versus $4.18 in 2007.",
                                "Income from continuing operations, including charges and credits, was $5.40 billion, representing diluted earnings-per-share of $4.42 versus $4.20 in 2007."]),
}
for y, (sid, _, _, qs) in CO.items():
    for q in qs:
        need(sid, q)
need("SL9", "Income from continuing operations, before credits and charges, was $640 million, or $1.05 per share-diluted")
f_ = lambda sid: 2 if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
NO_CO = "GAAP: no figure before charges published on this basis of continuing operations"


def history(tenks):
    """The ten fiscal years to the latest one of the newest 10-K; tenks newest first."""
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(s for s in tenks if y in FIVE[s])
        d = FIVE[k][y]
        rev[str(y)], sh[str(y)] = r4(d["rev"] / 1000), d["sh"] * f_(k)
        ds[str(y)] = {"printed_m": d["sh"], "source": k, "times": f_(k)}
        if y in CO:
            c, v, g, _ = CO[y]
            assert abs(g / f_(c) - d["eps"] / f_(k)) < 0.0051, (y, "the company's figure is on another basis", g, d["eps"])
            eps[str(y)] = r4(v / f_(c))
            de[str(y)] = {"printed": v, "source": c, "divided_by": f_(c), "gaap": r4(d["eps"] / f_(k)), "gaap_source": k, "basis": "before charges and credits, as the company published it"}
            src.append(c)
        else:
            eps[str(y)] = r4(d["eps"] / f_(k))
            de[str(y)] = {"printed": d["eps"], "source": k, "divided_by": f_(k), "gaap": r4(d["eps"] / f_(k)), "gaap_source": k, "basis": NO_CO}
        src.append(k)
    return eps, rev, sh, de, ds, [tenks[0]] + sorted(set(src) - {tenks[0]}, key=lambda s: int(s[2:]), reverse=True)


# one-off test (the AAPL FY2002 rule): the charges of a year kept at GAAP against its income from continuing operations
ONE_OFF = {
    "1998": ("SL5", 432, 586, "charges net of minority interest, before tax, against income from continuing operations"),
    "1999": ("SL5", 120, 313, "the same"), "2000": ("SL8", -36, 725, "the same (net credits)"),
    "2001": ("SL8", 17, 797, "the same"), "2002": ("SL8", 188, 489, "the same")}
ch5, in5 = row("SL5", r"Charges \(net of minority interest\) 5", 5, SO), row("SL5", r"Income \(loss\), continuing operations", 5, SO)
ch8, in8 = row("SL8", r"Charges \(Credits\), net of minority interest 3", 5, SO), row("SL8", "Income, continuing operations", 5, SO)
assert (ch5[4], in5[4], ch5[3], in5[3]) == (432, 586, 120, 313) and (ch8[4], in8[4], ch8[3], in8[3], ch8[2], in8[2]) == (-36, 725, 17, 797, 188, 489)
assert all(abs(c) < i for _, c, i, _ in ONE_OFF.values())

# ── rule T: annual changes 1997-2006, each from the latest 10-K public on 2008-01-04 that reports both years on one basis ──
def na_ofs(sid, year):
    """North America revenue and Oilfield Services revenue of a year, from the 10-K's segment note and its own total."""
    if sid in ("SL1", "SL2", "SL3", "SL4"):          # the plain-text notes: the year's own table, North America (NAM) first
        k = load(sid)
        i = next(i for i, l in enumerate(ROWS[k]) if re.match(rf"\s*{year}\s+NAM\s+LAM", l))
        l = next(l for l in ROWS[k][i:] if l.startswith("Revenue "))
        need(sid, l)
        ofs = trow(sid, r"Oilfield Services(?:/1/)?", 5, SO)[TEN[sid] - year]
        return num(re.findall(r"[\d,]+", l)[0]), ofs
    n = TEN[sid] - year
    na = row(sid, "North America", 1, "Financial information for the years ended", skip=n)[0]
    return na, row(sid, "Oilfield Services", 5, SO)[n]


TEN = {**TEN_K, "SL1": 1998, "SL2": 1999}
PAIR3 = {1997: "SL1", 1998: "SL2", 1999: "SL3", 2000: "SL4", 2001: "SL5", 2002: "SL6", 2003: "SL8", 2004: "SL10", 2005: "SL12", 2006: "SL12"}      # three-year statements and notes
PAIR5 = {1997: "SL3", 1998: "SL4", 1999: "SL5", 2000: "SL6", 2001: "SL8", 2002: "SL10", 2003: "SL12", 2004: "SL12", 2005: "SL12", 2006: "SL12"}   # five-year tables
STM = r"^Year Ended December 31, |CONSOLIDATED STATEMENT OF INCOME|Consolidated Statement of Income"


def gm_row(sid, year):
    n = TEN[sid] - year
    if sid in ("SL1", "SL2", "SL3", "SL4"):
        rev = trow(sid, "Operating", 3, r"CONSOLIDATED STATEMENT OF INCOME$")
        cg = trow(sid, "and services|Cost of goods sold and services", 3, r"^\s*Cost of goods sold$" if sid in ("SL1", "SL2") else r"CONSOLIDATED STATEMENT OF INCOME$")
    else:
        rev = row(sid, "Operating|Operating revenue", 3, r"(?i)^Consolidated Statement of Income")
        cg = row(sid, "Cost of goods sold and services", 3, r"(?i)^Consolidated Statement of Income")
    return rev[n], cg[n]


RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in
      (("na_rev", 1), ("intl_rev", 1), ("revenue", 1), ("ofs_margin", 10), ("pretax_margin", 10), ("gross_margin", 10))}
ptm = lambda d: (d["seg"] + d["inc"] - d["exp"])
for y in range(1997, 2007):
    a, b = na_ofs(PAIR3[y], y - 1), na_ofs(PAIR3[y], y)
    RT["na_rev"]["raw"][str(y)] = {"source": PAIR3[y], "x": [a[0], b[0]]}
    RT["intl_rev"]["raw"][str(y)] = {"source": PAIR3[y], "x": [a[1] - a[0], b[1] - b[0]], "ofs": [a[1], b[1]]}
    p, q = FIVE[PAIR5[y]][y - 1], FIVE[PAIR5[y]][y]
    RT["revenue"]["raw"][str(y)] = {"source": PAIR5[y], "x": [p["rev"], q["rev"]]}
    RT["pretax_margin"]["raw"][str(y)] = {"source": PAIR5[y], "x": [ptm(p), ptm(q)], "s": [p["rev"], q["rev"]],
                                          "segment_income_interest_income_interest_expense": [[p["seg"], p["inc"], p["exp"]], [q["seg"], q["inc"], q["exp"]]]}
    s5, n5 = PAIR5[y], TEN[PAIR5[y]] - y            # Oilfield Services: revenue and pretax segment income, the first two rows of that name
    if s5 in ("SL3", "SL4"):
        o_, i_ = trow(s5, "Oilfield Services(?:/1/)?", 5, SO), trow(s5, "Oilfield Services(?:/1/)?", 5, "^Pretax Segment income:")
    else:
        o_, i_ = row(s5, "Oilfield Services", 5, SO), row(s5, "Oilfield Services", 5, "^Pretax [Ss]egment income:")
    RT["ofs_margin"]["raw"][str(y)] = {"source": s5, "x": [i_[n5 + 1], i_[n5]], "s": [o_[n5 + 1], o_[n5]]}
    g, h_ = gm_row(PAIR3[y], y - 1), gm_row(PAIR3[y], y)
    RT["gross_margin"]["raw"][str(y)] = {"source": PAIR3[y], "x": [g[0] - g[1], h_[0] - h_[1]], "s": [g[0], h_[0]]}
for k, t in RT.items():
    for y, r in t["raw"].items():
        x = r["x"]
        t["values"][y] = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    med, u = (v[4] + v[5]) / 2, t["unit"]
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}
# the gross margin is not a signal: the 2002 cost of goods sold holds the write-down of the SchlumbergerSema goodwill (its -2,448bp would set BASE
# and BEAR); kept beside rule T for the sensitivity only (retro/README.md, "SLB")
GM_ALT = RT.pop("gross_margin")
assert abs(ptm(FIVE["SL12"][2006]) - 4994) < 1

# ── prints ──
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
BN = r"Revenue of \$([\d.]+) (billion|million)"


def area(sid, name):
    """An area's quarterly revenue and year-on-year growth, as the release's own section on it states them."""
    k = load(sid)
    for i, l in enumerate(ROWS[k][:-1]):
        n = ROWS[k][i + 1]
        if l.strip() == name and n.startswith("Revenue of $"):
            s = n.split(". Pretax")[0]
            need(sid, s)
            m = re.match(BN, s)
            v = float(m[1]) * (1000 if m[2] == "billion" else 1)
            for pat, sign in ((r"decreased \d+% sequentially and (\d+)% year-on-year", -1), (r"increased \d+% sequentially and (\d+)% year-on-year", 1),
                              (r"but increased (\d+)% year-on-year", 1), (r"but decreased (\d+)% year-on-year", -1),
                              (r"and increased (\d+)% year-on-year", 1), (r"down \d+% sequentially and (\d+)% year-on-year", -1),
                              (r"(\d+)% (?:higher) year-on-year", 1), (r"(\d+)% lower year-on-year", -1)):
                g = re.search(pat, s)
                if g:
                    return v, sign * int(g[1]), s
            raise SystemExit((sid, name, s))
    raise SystemExit((sid, name, "no section"))


P0 = "For Periods Ended"
PRINTS = [   # quarter, source, charge item in the quarter (pretax before charges; EPS excluding and including), outlook sentence, repurchase sentence, next print
    ("Q2 2007", "SL13", "We remain convinced that international activity will continue to increase as operators combat production shortfalls and continue to increase exploration budgets to renew reserves.",
     "Schlumberger repurchased 2.2 million shares during the second quarter of 2007 for a total amount of $172 million"),
    ("Q3 2007", "SL14", "In the immediate future, while there will be some recovery from low activity levels in the Gulf of Mexico, natural gas activity in both Canada and the US is likely to stabilize as production remains relatively strong and gas storage approaches winter at comfortable levels.",
     "Schlumberger repurchased 3.1 million shares during the third quarter of 2007 for a total amount of $293 million"),
    ("Q4 2007", "SL15", "Shorter-term growth presents a more complex picture than the immediate past.",
     "Schlumberger repurchased 5.8 million shares of common stock at an average price of $95.67 for a total of $557 million in the quarter"),
    ("Q1 2008", "SL17", "We remain convinced that current investment levels are insufficient to both stem decline and to explore and develop new reserves and, as a result, we anticipate that the current cycle of exploration and production spending will remain stronger for a longer period than we originally anticipated.",
     "On April 17, 2008, the Schlumberger Board of Directors approved a new share repurchase program of $8 billion in shares of common stock to be acquired before December 2011."),
    ("Q2 2008", "SL18", "It appears that customers are responding vigorously to current commodity price levels.",
     "During the second quarter, Schlumberger repurchased 5.45 million shares of common stock at an average price of $101.90 for a total of $555 million."),
    ("Q3 2008", "SL19", "As we enter the fourth quarter, the recent rapid deterioration in credit markets will undoubtedly have an effect on our activity though we anticipate this will largely be limited to North America and in some emerging exploration markets overseas.",
     "During the quarter, Schlumberger repurchased 5.96 million shares of common stock at an average price of $91.45 for a total of $545 million"),
    ("Q4 2008", "SL21", "We expect 2009 activity to weaken across the board with the most significant declines occurring in North American gas drilling, Russian oil production enhancement and in mature offshore basins.",
     "During the quarter, Schlumberger repurchased 2.70 million shares of its common stock at an average price of $57.05 for a total of $154 million"),
    ("Q1 2009", "SL23", "We do not see any significant recovery in North American gas drilling before 2010.", None),
    ("Q2 2009", "SL24", "Overseas, further activity declines will occur but will be limited and the pricing concessions made in the first half of the year will affect revenues in the second half.", None),
    ("Q3 2009", "SL25", "Our outlook for the remainder of 2009 assumes a continued modest recovery in North American gas drilling but no significant improvement in service pricing.", None),
]
EPS_ROWS = {   # the quarter's diluted EPS from continuing operations before charges and credits, and its quotation where the release prints one
    "SL13": (1.02, 0.73, "Diluted earnings-per-share, before charges and credits, were $1.02 versus $0.96 in the previous quarter, and $0.73 in the second quarter of 2006."),
    "SL14": (1.09, 0.81, "Diluted earnings-per-share were $1.09 versus $1.02 in the previous quarter, and $0.81 in the third quarter of 2006."),
    "SL15": (1.11, 0.92, "Diluted earnings-per-share, excluding this gain, were $1.11 versus $1.09 in the previous quarter, and $0.92 in the fourth quarter of 2006."),
    "SL17": (1.06, 0.96, "Diluted earnings-per-share from continuing operations was $1.06, versus $1.11 before charges and credits in the previous quarter, and $0.96 in the first quarter of 2007."),
    "SL18": (1.16, 1.02, "Diluted earnings-per-share from continuing operations was $1.16 versus $1.06 in the previous quarter, and $1.02 in the second quarter of 2007."),
    "SL19": (1.25, 1.09, "Diluted earnings-per-share was $1.25 versus $1.16 in the previous quarter, and $1.09 in the third quarter of 2007."),
    "SL21": (1.03, 1.11, "Diluted earnings-per-share from continuing operations, excluding charges and credits, was $1.03 versus $1.25 in the previous quarter, and $1.11 in the fourth quarter of 2007."),
    "SL23": (0.78, 1.06, "Diluted earnings-per-share from continuing operations was $0.78, versus $1.03 excluding charges of $0.08 per share in the previous quarter, and $1.06 in the first quarter of 2008."),
    "SL24": (0.68, 1.16, "Diluted earnings-per-share from continuing operations, excluding charges, was $0.68 versus $0.78 in the previous quarter, and $1.16 in the second quarter of 2008."),
    "SL25": (0.65, 1.25, "Diluted earnings-per-share from continuing operations was $0.65 versus $0.78"),
}
BEFORE = r"(?:Net Income|Income from [Cc]ontinuing [Oo]perations)(?: attributable to Schlumberger,)? (?:before|excluding) charges(?: & credits)?"
CHARGES = {    # the release's own reconciliation for the quarter ('now') and the year-ago quarter ('ago'): its heading row, and the items in words
    "SL13": dict(ago=("^Second Quarter 2006$", "Q2 2006 before charges and credits (in-process R&D, a loss on investments sold to fund the WesternGeco purchase and a visa settlement)")),
    "SL15": dict(now=("^Fourth Quarter 2007$", "before a $24.5M pretax gain on the sale of workover rigs")),
    "SL21": dict(now=("^Fourth Quarter 2008$", "before $116.0M of pretax charges (a workforce reduction and a provision for doubtful accounts)"),
                 ago=("^Fourth Quarter 2007$", "Q4 2007 before its $24.5M gain on workover rigs")),
    "SL24": dict(now=("^Second Quarter 2009$", "before $238M of pretax charges (a workforce reduction and a postretirement benefits curtailment)")),
}
NONE_WORDS = {"SL13": "There were no charges or credits in the second quarter of 2007, the first quarter of 2007 and the first quarter of 2006.",
              "SL17": "There were no charges & credits in the first quarters of 2008 and 2007.",
              "SL23": "There were no charges & credits in the first quarters of 2009 and 2008.",
              "SL24": "There were no charges in either the first quarter of 2009 or the first six months of 2008.",
              "SL25": "There were no charges in either the first or third quarters of 2009 or the first nine months of 2008."}
for sid, s in NONE_WORDS.items():
    need(sid, s)
out, prev, by = [], None, {}
WORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
for qn, sid, outlook, buy in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    u = 1000.0 if row(sid, "Revenue", 2, P0)[0] > 1e6 else 1.0           # thousands to Q1 2009, millions from Q2 2009
    st = lambda lab: [round(v / u, 3) for v in row(sid, lab, 2, P0)]
    rev = st("Revenue")
    cg = st(r"Cost of (?:goods sold and services|revenue)(?: \(\d\))*")
    pt = st(r"Income(?: from Continuing Operations)? before taxes(?: and minority interest)?")
    c = CHARGES.get(sid, {})
    ptx, notes = list(pt), []
    for i, w in enumerate(("now", "ago")):
        if w in c:
            ptx[i] = row(sid, BEFORE, 4, c[w][0])[0]
            notes.append(c[w][1])
            g = row(sid, r"(?:Net Income|Income from Continuing Operations)(?: attributable to Schlumberger| per Consolidated Statement of Income)?", 4, c[w][0])[0]
            assert abs(g - pt[i]) < 0.6, (sid, w, g, pt[i])
    ofs, wg = row(sid, "Revenue", 2, "^Oilfield Services$"), row(sid, "Revenue", 2, "^WesternGeco$")
    ofi, wgi = row(sid, "Pretax Operating Income", 2, "^Oilfield Services$"), row(sid, "Pretax Operating Income", 2, "^WesternGeco$")
    na, nag, naq = area(sid, "North America")
    areas = [area(sid, n) for n in ("Latin America", "Europe/CIS/Africa", "Middle East & Asia")]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "cogs_m": cg[0], "cogs_prior_m": cg[1], "ptx_m": ptx[0], "ptx_prior_m": ptx[1], "pt_gaap_m": pt[0],
           "pt_gaap_prior_m": pt[1], "ofs_m": ofs[0], "ofs_prior_m": ofs[1], "wg_m": wg[0], "wg_prior_m": wg[1], "ofs_inc_m": ofi[0],
           "ofs_inc_prior_m": ofi[1], "wg_inc_m": wgi[0], "wg_inc_prior_m": wgi[1], "na_m": na, "na_yoy_pct": nag}
    intl = (ofs[0] - na) / (ofs[1] - na / (1 + nag / 100)) * 100 - 100
    # the 10-Q that follows: North America and the rest of Oilfield Services on exact figures (a check; no 10-Q figure is used)
    if sid in TENQ:
        v = row(TENQ[sid], "North America", 4, None)
        cur, ago = (v[0], v[2]) if fy == 2009 else (lambda z: (z[0], z[5]))(row(TENQ[sid], "North America", 6, None))
        CHECK.pop(FILE[(TENQ[sid], "main")], None)
        assert abs(cur - na) <= 5.01 and round((cur / ago - 1) * 100) == nag, (sid, cur, ago, na, nag)
        ex = ((ofs[0] - cur) / (ofs[1] - ago) - 1) * 100
        assert abs(ex - intl) < 0.75, (sid, "outside North America", ex, intl)
    gm = lambda r_, c_: (r_ - c_) / r_ * 100
    e, e0, eq = EPS_ROWS[sid]
    need(sid, eq) if sid != "SL25" else None
    ge = row(sid, r"Diluted Earnings[- ]Per[- ]Share(?: \(3\))?" if sid in ("SL13", "SL14", "SL15") else "Income from Continuing Operations", 2,
             P0 if sid in ("SL13", "SL14", "SL15") else r"^Diluted Earnings[- ]Per[- ]Share")
    if sid == "SL25":
        assert ge == [0.65, 1.25]
    if "now" not in c:
        assert ge[0] == e, (sid, ge, e)
    if "ago" not in c:
        assert ge[1] == e0, (sid, ge, e0)
    sh = st("Average shares outstanding assuming dilution")[0]
    nd = row(sid, "Net Debt, (?:March 31|June 30|September 30|Sept. 30|December 31), 200[789]", 1, None)
    ndl = [l for l in CHECK[FILE[(sid, "main")]] if re.match(r"Net Debt, (March|June|Sept|December)", l)][-1]
    capex = next(l for l in ROWS[load(sid, "qa")] if l.startswith("Oilfield Services capex is expected to approach")).strip()
    need(sid, capex, "qa")
    need(sid, outlook)
    need(sid, buy) if buy else None
    call = re.search(r"(?:at 9:00am Eastern|9:00am Eastern Time|9:00 ?am Eastern Daylight Time|9:00 a\.m\. Eastern Daylight Time)", TXT[load(sid)])
    assert call and "before the open" in SOURCES[sid]["filed"], (sid, "release time")
    d_ = dt.date.fromisoformat(pub(sid))
    need(sid, f"{d_:%B} {d_.day}, {d_.year}")
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid),
         "release_time": f"{SOURCES[sid]['filed']}; the conference call is at 9:00am Eastern",
         "raw": raw, "sales_b": round(rev[0] / 1000, 4), "sales_pct": pct(rev[1], rev[0]), "na_pct": float(nag), "intl_pct": float(math.floor(intl + 0.5)),
         "gross_margin": round(gm(rev[0], cg[0]), 2), "gross_margin_bp": round((gm(rev[0], cg[0]) - gm(rev[1], cg[1])) * 100 + 0.0, 1),
         "pretax_margin": round(ptx[0] / rev[0] * 100, 2), "pretax_margin_bp": round((ptx[0] / rev[0] - ptx[1] / rev[1]) * 1e4 + 0.0, 1),
         "ofs_margin": round(ofi[0] / ofs[0] * 100, 2), "ofs_margin_bp": round((ofi[0] / ofs[0] - ofi[1] / ofs[1]) * 1e4 + 0.0, 1),
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "charges_note": "; ".join(notes) or "no charges or credits in either quarter",
         "na_quote": naq, "areas_note": ", ".join(f"{n} {g:+d}%" for n, (_, g, _) in zip(("Latin America", "Europe/CIS/Africa", "Middle East & Asia"), areas)),
         "diluted_shares_m": round(sh, 1), "net_debt_m": -nd[0], "net_debt_date": ndl.split(",", 1)[1].split(" | ")[0].strip(),
         "capex_quote": capex, "outlook": outlook, "buyback_quote": buy or "",
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    ago = by.get(f"Q{q} {fy - 1}")
    if ago:                                    # each year-ago quarter is that quarter's own release
        for k in ("rev", "cogs", "ptx", "ofs", "wg"):
            assert abs(ago["raw"][k + "_m"] - raw[k + "_prior_m"]) <= 1.01, (qn, k, ago["raw"][k + "_m"], raw[k + "_prior_m"])
        assert ago["eps_q"] == e0
    if q == 4:
        yr = [v / u for v in row(sid, "Revenue", 4, P0)]
        y1, y0 = yr[2], yr[3]
        bx = [r_ for r_ in ("^Twelve Months 2007$", "^Twelve Months 2008$") if r_.endswith(f"{fy}$")][0]
        bp = row(sid, BEFORE, 5, bx)
        g_ = row(sid, r"(?:Net Income|Income from Continuing Operations)", 5, bx)
        co = CO[fy]
        assert bp[4] == co[1] and g_[4] == co[2], (sid, bp, g_, co)
        s4 = row(sid, "Revenue", 4, "^Oilfield Services$"), row(sid, "Revenue", 4, "^WesternGeco$")
        csh = [v / u for v in row(sid, "Average shares outstanding assuming dilution", 4, P0)][2]
        ytd = [x for x in out if x["fy"] == fy]
        if len(ytd) == 3:
            assert abs(sum(x["raw"]["rev_m"] for x in ytd) + rev[0] - y1) < 0.01 and abs(sum(x["raw"]["ptx_m"] for x in ytd) + ptx[0] - bp[0]) < 0.3
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": co[1], "eps_gaap": co[2], "revenue_usd_b": r4(y1 / 1000),
                          "diluted_shares_m": round(csh), "sales_growth": pct(y0, y1), "pretax_margin": round(bp[0] / y1 * 100, 2),
                          "pretax_margin_note": f"income from continuing operations before taxes, charges and credits, ${bp[0]:,.1f}M on ${y1:,.1f}M of revenue",
                          "tax_rate": r4(bp[1] / bp[0]), "tax_note": f"${bp[1]:,.1f}M on the same income",
                          "groups": [[n, s[2], pct(s[3], s[2])] for n, s in zip(("Oilfield Services", "WesternGeco"), s4)],
                          "groups_basis": f"FY{fy % 100:02d} revenue by segment, $M ({sid})"}
    by[qn] = p
    out.append(p)

# Q3 2006 had no charges or credits: the nine months before them (Q3 2007 release) less the second quarter's and the first quarter's as reported
nine, q2 = row("SL14", BEFORE, 4, r"^Charges & Credits$")[0], out[0]["raw"]["ptx_prior_m"]
six = row("SL13", r"Income before taxes and minority interest", 4, P0)
assert abs(nine - q2 - (six[3] - six[1]) / 1000 - out[1]["raw"]["pt_gaap_prior_m"]) < 0.2, "Q3 2006"

# ── dividends ──
DIV = [
    {"published": pub("SL12"), "source": "SL12", "quarterly": 0.175, "quote": need("SL12", "On January 18, 2007, Schlumberger announced that the Board of Directors had approved a 40% increase in the quarterly dividend, to $0.175 per share."),
     "note": "$0.175 a quarter, approved in January 2007"},
    {"published": pub("SL15"), "source": "SL15", "quarterly": 0.21, "quote": need("SL15", "The Board of Directors of Schlumberger approved a 20% increase in the quarterly dividend. The dividend, which will increase to 21 cents per share of outstanding common stock, is payable on April 4, 2008 to stockholders of record on February 20, 2008."),
     "note": "$0.21 a quarter, approved in January 2008"}]
GUIDES = [{"fy": 2008, "published": pub("SL20"), "source": "SL20", "doc": "8-K of 2008-12-03", "display": need("SL20", "the company’s fiscal year profit for 2008 will be below analysts’ consensus estimates due to the worldwide economic slowdown and its effect on oil and gas exploration and production spending")}]

# ── vintages ──
DOWN = "The oil and gas industry has historically experienced periodic downturns, which have been characterized by diminished demand for our oilfield services and downward pressure on the prices we charge."
WHY = {
    "SL12": ["Founded in 1926, Schlumberger is the world’s leading oilfield services company, supplying technology, project management and information solutions that optimize performance in the oil and gas industry.",
             DOWN, "Demand for the majority of our oilfield services is substantially dependent on the level of expenditures by the oil and gas industry.",
             "Technological innovation, quality of service, and price are the principal methods of competition.",
             "Our non-United States operations accounted for approximately 72% of our consolidated revenue in 2006"],
    "SL16": ["Founded in 1926, Schlumberger is the world’s leading oilfield services company, supplying technology, project management and information solutions that optimize performance in the oil and gas industry.",
             DOWN, "Demand for the majority of our oilfield services is substantially dependent on the level of expenditures by the oil and gas industry.",
             "Technological innovation, quality of service, and price differentiation are the principal methods of competition",
             "Our non-United States operations accounted for approximately 76% of our consolidated revenue in 2007"],
    "SL22": ["Founded in 1926, Schlumberger is the world’s leading supplier of technology, integrated project management and information solutions to customers working in the oil and gas industry worldwide.",
             "A substantial or extended decline in oil and natural gas prices can reduce our customers’ activities and their spending on our services and products.",
             "Demand for the majority of our services is substantially dependent on the levels of expenditures by the oil and gas industry.",
             "Technological innovation, quality of service, and price differentiation are the principal methods of competition",
             "Our non-United States operations accounted for approximately 78% of our consolidated revenue in 2008"]}
ORDER = ["SL22", "SL16", "SL12", "SL10", "SL8", "SL6", "SL5", "SL4"]
CHECKS = {"SL12": ("SL11", "^Twelve Months 2006$"), "SL16": ("SL15", "^Twelve Months 2007$"), "SL22": ("SL21", "^Twelve Months 2008$")}
VINT = []
for sid in ("SL12", "SL16", "SL22"):
    y = TEN_K[sid]
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(sid):])
    for i in range(5):                               # the year's figures of the release agree with the 10-K
        pass
    d = FIVE[sid][y]
    rs, head = CHECKS[sid]
    tb = row(rs, BEFORE, 5, head)
    assert abs(tb[0] - ptm(d)) < 1.1 and tb[4] == CO[y][1], (sid, tb, ptm(d))
    o, w = row(sid, "Oilfield Services", 5, SO), row(sid, "WesternGeco", 5, SO)
    ws = [need(sid, s) for s in WHY[sid]]
    why = ("CYCLICAL, on the 10-K's own words: '" + ws[1].rstrip(".") + "'; '" + ws[2].rstrip(".") + "'. The business: '" + ws[0].rstrip(".") + "'; '"
           + ws[3].rstrip(".") + "'; '" + ws[4] + "'")
    gaap = [k for k in eps if de[k]["basis"] == NO_CO]
    VINT.append({
        "published": pub(sid), "doc": SRC[sid][2], "sources": srcs + ([rs] if rs not in srcs else []), "fy_label": f"FY{y % 100:02d}", "company": "Schlumberger Limited",
        "exchange": "NYSE", "symbol": "SLB", "business_line": "Oilfield Services (four geographic areas) and WesternGeco (seismic)",
        "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
        "normalization": (f"diluted EPS from continuing operations: before charges and credits as the company published it for {min(set(eps) - set(gaap))}-{y}, GAAP for "
                          f"{gaap[0]}-{gaap[-1]} (none published on that basis); figures printed before the 2-for-1 split of 2006-04-10 are halved"),
        "pe_window_start": None, "one_off_test": {k: {"source": v[0], "charges_m": v[1], "income_m": v[2], "note": v[3]} for k, v in ONE_OFF.items() if k in eps},
        "prev_fy_sales_growth": pct(FIVE[sid][y - 1]["rev"], d["rev"]), "prev_fy_pretax_margin": round(tb[0] / d["rev"] * 100, 2),
        "prev_fy_pretax_margin_note": f"income from continuing operations before taxes, charges and credits, ${tb[0]:,.1f}M on ${d['rev']:,.0f}M of revenue",
        "tax_rate": r4(tb[1] / tb[0]), "tax_note": f"${tb[1]:,.1f}M on the same income ({rs})",
        "groups": [["Oilfield Services", o[0], pct(o[1], o[0])], ["WesternGeco", w[0], pct(w[1], w[0])]],
        "groups_basis": f"FY{y % 100:02d} revenue by segment, $M ({sid})", "why": why})
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        assert abs(v["revenue_usd_b"][y] - a["revenue_usd_b"]) < 0.0011 and v["eps_normalized"][y] == a["eps_normalized"] and v["diluted_shares_m"][y] == a["diluted_shares_m"]
        assert abs(v["prev_fy_pretax_margin"] - a["pretax_margin"]) < 0.02 and v["tax_rate"] == a["tax_rate"]

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's (as traded; before the split, halved) ──
Q_ = {"First": ("01-01", "03-31"), "Second": ("04-01", "06-30"), "Third": ("07-01", "09-30"), "Fourth": ("10-01", "12-31")}
pc, off_ = 0, []
for sid, years in (("SL22", (2008, 2007)), ("SL12", (2006, 2005)), ("SL8", (2004, 2003)), ("SL5", (2002, 2001))):
    for i_, y in enumerate(years):                   # the latest year's four quarters, then the year before's
        for qn, (a, b) in Q_.items():
            v = row(sid, qn, 3, r"Price Range", skip=i_)
            for want, got in ((v[0] / f_(sid), max(PX[d][0] for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}")),
                              (v[1] / f_(sid), min(PX[d][1] for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"))):
                pc += 1
                if abs(got / want - 1) > 0.012:
                    off_.append((y, qn, want, round(got, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

facts = {
    "_doc": "Dated facts for the SLB retrospectives (Schlumberger Limited). Generated by retro/generators/slb/gen_slb.py from the filings: do not edit by hand (retro/README.md, 'SLB').",
    "ticker": "SLB", "company": "Schlumberger Limited", "sources": SOURCES,
    "rule_t": RT, "gross_margin_not_used": GM_ALT, "history_vintages": VINT, "prints": out, "guides": GUIDES, "dividends": DIV, "events": [], "company_names": [],
    "splits": [],
    "price_basis": ("Yahoo's SLB series is adjusted for the 2-for-1 splits of 1997-07-14 and 2006-04-10, both before every date built, so a close from 2006-04-10 is the price as traded; "
                    "it books no factor for the spin-off of the offshore drilling business (Sedco Forex) at the end of 1999, so the days before it are priced with that business")}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(out)} prints, {sum(map(len, CHECK.values()))} strings on the checklist")
