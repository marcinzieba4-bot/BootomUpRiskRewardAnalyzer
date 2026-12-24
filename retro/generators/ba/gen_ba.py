#!/usr/bin/env python3
"""
Generate retro/facts/BA.json (The Boeing Company, NYSE: BA, CIK 12927) from the company's SEC filings (retro/README.md, "BA").

    python3 retro/tools/edgar.py index 12927 DIR
    python3 retro/tools/edgar.py fetch 12927 DIR --from 1998-01-01 --to 2010-02-10 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 12927 DIR --from 1998-01-01 --to 2010-02-10 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 12927 DIR --from 2006-02-01 --to 2010-02-10 --forms 10-Q
    python3 -I retro/generators/ba/gen_ba.py DIR          # -> retro/facts/BA.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing, and every quotation is asserted word for word. The generator asserts:
each year-ago quarter equals that quarter's own release (where the sheet holds it); the quarters add to the year; each full year in the Q4
release agrees with the 10-K that follows, or the difference is stated; and the quarterly high and low prices of the 10-Ks equal Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002.

Extending: gen_ba_2010.py and gen_ba_2014.py add the later ranges. A run of this file puts their facts back unchanged.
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

OUT = os.path.join(ROOT, "retro", "facts", "BA.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "BO1": ("0000012927-99-000010", "tenk", "FY1998 Form 10-K", "rule T's 1997 changes (deliveries, operating margin)"),
    "BO2": ("0000012927-00-000002", "tenk", "FY1999 Form 10-K", "rule T's 1998 changes (deliveries, operating margin)"),
    "BO3": ("0000012927-01-000004", "tenk", "FY2000 Form 10-K", "1998 diluted shares; rule T's 1997 changes (backlog, revenue) and 1999's (deliveries, operating margin)"),
    "BO4": ("0000012927-02-000005", "tenk", "FY2001 Form 10-K", "1997 diluted EPS and 1999 diluted shares; rule T's 1998 changes (backlog, revenue) and 2000's (deliveries, operating margin)"),
    "BO5": ("0000012927-03-000005", "tenk", "FY2002 Form 10-K", "1998 revenue and diluted EPS, 2000 diluted shares; rule T's 1999 changes (backlog, revenue) and 2001's (deliveries, operating margin)"),
    "BO6": ("0001193125-04-034751", "tenk", "FY2003 Form 10-K", "1999 revenue and diluted EPS, 2001 diluted shares; rule T's 2000 changes (backlog, revenue) and 2002's (deliveries, operating margin)"),
    "BO7": ("0001193125-05-016729", "eightk", "Q4 and full-year 2004 results (8-K)", "2003 adjusted EPS, before the goodwill impairment charges"),
    "BO8": ("0001193125-05-038602", "tenk", "FY2004 Form 10-K", "2000 revenue and diluted EPS, 2002 diluted shares; rule T's 2001 changes (backlog, revenue) and 2003's (deliveries, operating margin)"),
    "BO9": ("0001193125-06-040952", "tenk", "FY2005 Form 10-K", "2001 revenue and diluted EPS, 2003 diluted shares; rule T's 2002 changes (backlog, revenue) and 2004's (deliveries, operating margin)"),
    "BO10": ("0001193125-06-153284", "eightk", "Q2 2006 results (8-K)", "contractual backlog at June 30, 2006"),
    "BO11": ("0001193125-06-214277", "eightk", "Q3 2006 results (8-K)", "contractual backlog at September 30, 2006"),
    "BO12": ("0001193125-07-016878", "eightk", "Q4 and full-year 2006 results (8-K)", "2005 and 2006 adjusted EPS; contractual backlog at December 31, 2006; the $0.35 quarterly dividend"),
    "BO13": ("0001193125-07-033902", "tenk", "FY2006 Form 10-K", "the FY2006 history vintage; rule T's 2003-2006 changes; the business and demand sentences"),
    "BO14": ("0001193125-07-089597", "eightk", "Q1 2007 results (8-K)", "contractual backlog at March 31, 2007"),
    "BO15": ("0001193125-07-161247", "eightk", "Q2 2007 results (8-K)", "the Q2 2007 print and guide"),
    "BO16": ("0001193125-07-224344", "eightk", "Q3 2007 results (8-K)", "the Q3 2007 print and guide"),
    "BO17": ("0001193125-08-015035", "eightk", "Q4 and full-year 2007 results (8-K)", "the Q4 2007 print and guide, the 2007 figures, and 2006 adjusted EPS as the company now defines it"),
    "BO18": ("0001193125-08-032328", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage; the business and demand sentences"),
    "BO19": ("0001193125-08-087499", "eightk", "Q1 2008 results (8-K)", "the Q1 2008 print and guide; the $0.40 quarterly dividend"),
    "BO20": ("0001193125-08-155831", "eightk", "Q2 2008 results (8-K)", "the Q2 2008 print and guide"),
    "BO21": ("0001193125-08-214077", "eightk", "Q3 2008 results (8-K)", "the Q3 2008 print; no guide table during the machinists' strike"),
    "BO22": ("0001193125-09-012567", "eightk", "Q4 and full-year 2008 results (8-K)", "the Q4 2008 print and guide, and the 2008 figures"),
    "BO23": ("0001193125-09-022654", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage; the business and demand sentences"),
    "BO24": ("0001193125-09-076544", "eightk", "Production rate changes and first-quarter charge (8-K)", "words only: the 2009 guide to be updated on April 22"),
    "BO25": ("0001193125-09-084108", "eightk", "Q1 2009 results (8-K)", "the Q1 2009 print and guide; the $0.42 quarterly dividend"),
    "BO26": ("0001193125-09-135627", "eightk", "787 first flight postponed (8-K)", "words only: the guide to be updated in July"),
    "BO27": ("0001193125-09-152715", "eightk", "Q2 2009 results (8-K)", "the Q2 2009 print and guide"),
    "BO28": ("0001193125-09-182582", "eightk", "787 schedule and third-quarter charge (8-K)", "words only: a charge of $2.21 per share, the guide to be updated in October"),
    "BO29": ("0001193125-09-204033", "eightk", "747-8 charge (8-K)", "words only: a pre-tax charge of about $1.0 billion, the guide to be updated on October 21"),
    "BO30": ("0001193125-09-210777", "eightk", "Q3 2009 results (8-K)", "the Q3 2009 print and guide"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    pat = {"tenk": "10-K__*", "eightk": "EX-99*"}[folder]
    fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, pat)) if not f.endswith(".htm")]
    assert len(fs) == 1, (sid, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[sid], TXT[sid], ROWS[sid] = fs[0], norm(t), t.splitlines()
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if s not in c:
        c.append(s)
    return s


NUM = r"\(\s*[\d,]*\.?\d+\s*\)?|[\d,]*\.?\d+"


def num(c):
    m = re.fullmatch(r"\(\s*([\d,]*\.?\d+)\s*\)?", c.strip())
    return -float(m[1].replace(",", "")) if m else float(c.replace(",", ""))


def row(sid, label, n, after=None, nth=0, pick=None):
    """The first n numbers of the first line whose label matches, from the nth line matching 'after' on ('nth' -1: the last)."""
    load(sid)
    a = 0
    if after:
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l))]
        assert hits, (sid, "no line matches", after)
        a = hits[nth] + 1
    for line in ROWS[sid][a:]:
        m = re.match(rf"\s*(?:{label})\s*(?=[\s|$(]|$)", line)
        if m:
            rest = re.sub(r"\([a-z]\)|\*|\$", " ", line[m.end():])
            if not re.match(r"\s*(?:,\s*)?(?:[|\d.(]|$)", rest):              # the label goes on: another line
                continue
            v = re.findall(NUM, rest)
            if len(v) >= n:
                need(sid, line)
                v = [num(x) for x in v]
                return v[-n:] if pick == "last" else v[:n]
    raise SystemExit(f"{sid}: no line {label!r} with {n} numbers after {after!r}")


def published(sid):
    r = ACC[SRC[sid][0]]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    if (t.hour, t.minute) == (0, 0):
        return r[0], f"{r[0]} (EDGAR gives the filing date only)", None
    d = t.date().isoformat()
    if t.hour >= 16:
        pub = next(x for x in DAYS if x > d)
        return pub, f"accepted {d} {t:%H:%M} ET, after the close: dated the next trading day", t
    return d, f"accepted {d} {t:%H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session"), t


def prices():
    c = retro_tool.chart("BA")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    out = {}
    for i, t in enumerate(c["timestamp"]):
        if q["close"][i] is not None:
            out[dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()] = (q["high"][i], q["low"][i], q["close"][i])
    return out


PX = prices()
DAYS = sorted(PX)
PUB = {k: published(k) for k in SRC}
g = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
gt = lambda a, b: round((b / a - 1) * 100, 2) + 0.0

# ── prices: the 10-Ks' quarterly high and low against Yahoo's ──
nprice, off = 0, []
for sid, y1 in (("BO1", 1998), ("BO3", 2000), ("BO5", 2002), ("BO8", 2004), ("BO13", 2006), ("BO23", 2008)):
    hi, lo = row(sid, "High", 8, r"^Market price:"), row(sid, "Low", 8, r"^Market price:")
    for i in range(8):
        y, q = y1 - i // 4, 4 - i % 4
        ds = [PX[d] for d in DAYS if d[:4] == str(y) and (int(d[5:7]) + 2) // 3 == q]
        for printed, yahoo in ((hi[i], max(x[0] for x in ds)), (lo[i], min(x[1] for x in ds))):
            if abs(printed / yahoo - 1) > 0.005:
                off.append((y, q, printed, round(yahoo, 2)))
            nprice += 1
assert nprice == 96 and off == [(1998, 3, 30.38, 29.0)], off          # one quarterly low of 1998 differs

# ── rule T: the annual changes of 1997-2006, each from the latest 10-K public on 2008-01-04 that tabulates both years ──
FIVE = {"BO3": 2000, "BO4": 2001, "BO5": 2002, "BO6": 2003, "BO8": 2004, "BO9": 2005, "BO13": 2006}
BACK = r"^Contractual [Bb]acklog$"
REV5 = r"^(FIVE-YEAR SUMMARY|Five-Year Summary)(?! \(C)"
five = {}
for sid, y1 in FIVE.items():
    b = row(sid, "Total", 5, BACK, -1)
    r = row(sid, "Total(?: revenues)?", 5, REV5, -1)
    five[sid] = {y1 - i: (b[i], r[i]) for i in range(5)}
LATEST5 = {1997: "BO3", 1998: "BO4", 1999: "BO5", 2000: "BO6", 2001: "BO8", 2002: "BO9", 2003: "BO13", 2004: "BO13", 2005: "BO13", 2006: "BO13"}
ST = {"BO1": 1998, "BO2": 1999, "BO3": 2000, "BO4": 2001, "BO5": 2002, "BO6": 2003, "BO8": 2004, "BO9": 2005, "BO13": 2006}
LAST3 = {1997: "BO1", 1998: "BO2", 1999: "BO3", 2000: "BO4", 2001: "BO5", 2002: "BO6", 2003: "BO8", 2004: "BO9", 2005: "BO13", 2006: "BO13"}
stm = {}
for sid, y1 in ST.items():
    op_label = r"(?:Earnings(?: \(loss\))? )?from (?:continuing )?operations"
    after = r"^(?:Item 8\. )?CONSOLIDATED STATEMENTS OF OPERATIONS|^(?:Item 8\. )?Consolidated Statements of Operations"
    rv = row(sid, "Sales and other operating revenues|Total [Rr]evenues", 3, after, 0)
    op = row(sid, op_label, 3, after, 0)
    if sid == "BO13":
        dl = [row(sid, "Deliveries", 1, r"^Commercial jet aircraft deliveries as of", 0, "last")]
        lines = [l for l in ROWS[sid] if l.startswith("Deliveries |")][:3]
        dl = [num(re.findall(NUM, need(sid, l))[-1]) for l in lines]
    else:
        dl = row(sid, r"\s*Total", 3, r"^(?:Total c|C)ommercial jet aircraft deliveries (?:by model|as of|were \d)", 0)
    stm[sid] = {y1 - i: (rv[i], op[i], dl[i]) for i in range(3)}


def thresholds(values, unit):
    v = sorted(values)
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(BEAR=f(2 * v[0] - med), BASE=f(v[0]), BULL=f(med), XBULL=f(v[-1]))


def rt(unit, raw, value):
    vals = {str(y): value(r) for y, r in raw.items()}
    return {"unit": unit, "lower_is_better": False, "values": vals, "raw": {str(y): r for y, r in raw.items()}, "thresholds": thresholds(vals.values(), unit)}


Y = range(1997, 2007)
five_raw = lambda i, k: {y: {"source": LATEST5[y], k: [five[LATEST5[y]][y - 1][i], five[LATEST5[y]][y][i]]} for y in Y}
rule = {
    "backlog": rt(1, five_raw(0, "backlog_m"), lambda r: gt(*r["backlog_m"])),
    "sales": rt(1, five_raw(1, "sales_m"), lambda r: gt(*r["sales_m"])),
    "deliveries": rt(1, {y: {"source": LAST3[y], "units": [stm[LAST3[y]][y - 1][2], stm[LAST3[y]][y][2]]} for y in Y}, lambda r: gt(*r["units"])),
    "op_margin": rt(10, {y: {"source": LAST3[y], "op_m": [stm[LAST3[y]][y - 1][1], stm[LAST3[y]][y][1]], "sales_m": [stm[LAST3[y]][y - 1][0], stm[LAST3[y]][y][0]]} for y in Y},
                    lambda r: round((r["op_m"][1] / r["sales_m"][1] - r["op_m"][0] / r["sales_m"][0]) * 1e4 + 0.0, 1)),
}

# ── annual history: each year from the latest filing public on the vintage's date that reports it ──
CONT = r"Diluted earnings per share from continuing operations"
BEFORE = r"Diluted earnings per share before cumulative effect of accounting change|Diluted earnings per share"
e01 = row("BO4", r"\s*\(loss\) per share", 5, r"^Diluted earnings$", -1)           # 2001-1997
e02 = row("BO5", "Diluted earnings per share", 5, REV5, -1)                          # 2002-1998, before the accounting change
e03 = row("BO6", BEFORE, 5, r"^FIVE-YEAR SUMMARY", -1)
e04, e05, e06 = (row(s, CONT, 5, REV5, -1) for s in ("BO8", "BO9", "BO13"))
e07, e08 = (row(s, CONT, 5, REV5, -1) for s in ("BO18", "BO23"))
assert e01[4] == -0.18 and [e02[4], e03[4], e04[4], e05[4]] == [1.15, 2.49, 2.37, 3.40]
load("BO7")                                                                             # Q4 2004, Q4 2003, change | 2004, 2003, change
adj03 = re.findall(NUM, next(need("BO7", l) for l in ROWS["BO7"] if l.startswith("Adjusted Earnings (Loss) per Share")).split("%) |")[-1])
adj03 = [num(x) for x in adj03][:2]
assert adj03 == [2.30, 1.90]
good03 = row("BO7", "Goodwill Impairment Charges", 1, r"^Diluted EPS Impact of Non-Cash SFAS 142")[0]
need("BO7", "The Company defines adjusted earnings per share as GAAP earnings per share less SFAS 142 goodwill charges.")
adj06 = row("BO12", r"Adjusted earnings per share \* “Core Earnings” per share", 2, r"^Dollars in millions except per share data \| Twelve months ended")     # 2006, 2005
adj07 = row("BO17", r"Adjusted earnings per share \* “Core Earnings” per share", 2, r"^Dollars in millions except per share data \| Twelve months ended")     # 2007, 2006
assert adj06 == [3.62, 2.39] and adj07 == [5.26, 3.83]
for s in ("Global settlement with U.S. Department of Justice", "Business Shutdown/Asset Dispositions/Divestitures", "Income tax adjustments", "Interest associated with income tax benefits"):
    row("BO12", re.escape(s), 1)
for s in ("Global settlement with U.S. Department of Justice", "Business Shutdown/Divestitures"):
    row("BO17", re.escape(s), 1)

SHARES = r"(?:Diluted (?:weighted[- ]average )?shares(?: outstanding)?)"
sh = {}
for sid, ys in (("BO3", (2000, 1999, 1998)), ("BO4", (2001, 2000, 1999)), ("BO5", (2002, 2001, 2000)), ("BO6", (2003, 2002, 2001)), ("BO8", (2004, 2003, 2002)),
                ("BO9", (2005, 2004, 2003)), ("BO13", (2006, 2005, 2004)), ("BO18", (2007, 2006, 2005)), ("BO23", (2008, 2007, 2006))):
    for y, v in zip(ys, row(sid, SHARES, 3)):
        sh[y, sid] = v
rev7 = dict(zip(range(2007, 2002, -1), row("BO18", "Total revenues", 5, REV5, -1)))
rev8 = dict(zip(range(2008, 2003, -1), row("BO23", "Total revenues", 5, REV5, -1)))
gaap = lambda v, s: {"figure": v, "source": s, "basis": "GAAP"}
comp = lambda v, s, r, rs: {"figure": v, "source": s, "basis": "the company's, before the items it lists", "reported": r, "reported_source": rs}
E = {1998: gaap(e02[4], "BO5"), 1999: gaap(e03[4], "BO6"), 2000: gaap(e04[4], "BO8"), 2001: gaap(e05[4], "BO9"), 2002: gaap(e06[4], "BO13"),
     2003: comp(adj03[1], "BO7", e06[3], "BO13"), 2004: gaap(e06[2], "BO13"), 2005: comp(adj06[1], "BO12", e06[1], "BO13"), 2006: comp(adj06[0], "BO12", e06[0], "BO13")}
assert (E[2003]["reported"], E[2005]["reported"], E[2006]["reported"]) == (0.85, 3.19, 2.84)
E7 = {**E, 2002: gaap(e06[4], "BO13"), 2003: comp(adj03[1], "BO7", e07[4], "BO18"), 2004: gaap(e07[3], "BO18"), 2005: comp(adj06[1], "BO12", e07[2], "BO18"),
      2006: comp(adj07[1], "BO17", e07[1], "BO18"), 2007: comp(adj07[0], "BO17", e07[0], "BO18")}
E8 = {**{y: d for y, d in E7.items() if y > 1998}, 2004: gaap(e08[4], "BO23"), 2005: comp(adj06[1], "BO12", e08[3], "BO23"), 2006: comp(adj07[1], "BO17", e08[2], "BO23"),
      2007: comp(adj07[0], "BO17", e08[1], "BO23"), 2008: gaap(e08[0], "BO23")}
R6 = {1998: (five["BO5"][1998][1], "BO5"), 1999: (five["BO6"][1999][1], "BO6"), 2000: (five["BO8"][2000][1], "BO8"), 2001: (five["BO9"][2001][1], "BO9"),
      **{y: (five["BO13"][y][1], "BO13") for y in range(2002, 2007)}}
R7 = {**R6, **{y: (v, "BO18") for y, v in rev7.items()}}
R8 = {**{y: d for y, d in R7.items() if y > 1998}, **{y: (v, "BO23") for y, v in rev8.items()}}
S6 = {1998: "BO3", 1999: "BO4", 2000: "BO5", 2001: "BO6", 2002: "BO8", 2003: "BO9", 2004: "BO13", 2005: "BO13", 2006: "BO13"}
S7 = {**S6, 2005: "BO18", 2006: "BO18", 2007: "BO18"}
S8 = {**{y: s for y, s in S7.items() if y > 1998}, 2006: "BO23", 2007: "BO23", 2008: "BO23"}
rule["eps"] = rt(1, {y: {"source": E[y]["source"], "eps": [E[y - 1]["figure"], E[y]["figure"]]} for y in range(1999, 2007)}, lambda r: gt(*r["eps"]))

WHY = {
    "BO13": ("In 2006, 46% of our revenues were derived from U.S. Government contracts.",
             "The worldwide market for commercial jet aircraft is predominately driven by long-term trends in airline passenger traffic.", "FY2006"),
    "BO18": ("In 2007, 42% of our revenues were derived from U.S. government contracts.",
             "The worldwide market for commercial jet aircraft is predominantly driven by long-term trends in airline passenger traffic.", "FY2007"),
    "BO23": ("In 2008, 46% of our revenues were derived from U.S. government contracts.",
             "The worldwide market for commercial jet aircraft is predominantly driven by long-term trends in airline passenger traffic.", "FY2008"),
}
CYCLE = "Our strategy also benefits as commercial and defense markets often offset each others’ cyclicality."
CANCEL = "Our commercial aircraft customers may request to cancel, modify or reschedule orders."


def vintage(sid, y, EE, RR, SS, prior_op, dl):
    lab, year = f"FY{y % 100:02d}", WHY[sid][2]
    q1, q2 = need(sid, WHY[sid][0]), need(sid, WHY[sid][1])
    need(sid, CANCEL)
    n = 3
    st = r"^(?:Item 8\. )?Consolidated Statements of Operations"
    rv, op = row(sid, "Total revenues", 3, st), row(sid, "Earnings from operations", 3, st)
    pt, tx = row(sid, "Earnings before income taxes", n, st), row(sid, "Income tax expense", n, st)
    cash, sti = row(sid, "Cash and cash equivalents", 2, r"Consolidated Statements of Financial Position"), row(sid, "Short-term investments", 2, r"Consolidated Statements of Financial Position")
    ocf, bb = row(sid, r"Net cash (?:\(used\)/)?provided(?:/\(used\))? by operating activities", 3), row(sid, "Common shares repurchased", 3)
    bk = row(sid, "Total", 2, BACK, -1)
    seg = lambda label: row(sid, label, 2, REV5, -1)
    ca, ids, bcc = seg("Commercial Airplanes"), seg("Total Integrated Defense Systems"), seg("Boeing Capital Corporation")
    assert rv[0] == RR[y][0] and rv[1] == RR[y - 1][0], (sid, rv[:2])
    v = {"published": PUB[sid][0], "sources": list(dict.fromkeys([sid] + [d["source"] for d in EE.values()] + [d["reported_source"] for d in EE.values() if "reported_source" in d]
                                                                   + [s for _, s in RR.values()] + list(SS.values()) + (["BO4"] if y == 2006 else []))),
         "company": "The Boeing Company", "exchange": "NYSE", "fy_label": lab,
         "why": f"'{need(sid, CYCLE).rstrip('.')}' ({year} 10-K, Item 7): the 10-K calls both of its markets cyclical, so CYCLICAL, although it says that they often offset each other "
                f"(the CB, NEM and HON precedent); '{q1}' (Item 1A); '{q2}' (Item 1A)",
         "fiscal_year_ends": {str(k): f"{k}-12-31" for k in EE},
         "eps_normalized": {str(k): d["figure"] for k, d in EE.items()}, "eps_detail": {str(k): d for k, d in EE.items()},
         "normalization": NORMALIZATION[sid],
         "revenue_usd_b": {str(k): round(d[0] / 1000, 3) for k, d in RR.items()}, "revenue_sources": {str(k): d[1] for k, d in RR.items()},
         "diluted_shares_m": {str(k): sh[k, s] for k, s in SS.items()}, "shares_sources": {str(k): s for k, s in SS.items()},
         "pe_window_start": "1998-01-01",
         "prev_fy_op_margin": round(op[0] / rv[0] * 100, 2), "prev_fy_op_margin_note": f"earnings from operations ${op[0]:,.0f}M / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_pretax_margin": round(pt[0] / rv[0] * 100, 2), "prev_fy_pretax_margin_note": f"earnings before income taxes ${pt[0]:,.0f}M / revenues ${rv[0]:,.0f}M ({year} 10-K)",
         "prev_fy_sales_growth": g(rv[1], rv[0]), "prev_fy_backlog_pct": g(bk[1], bk[0]), "prev_fy_deliv_pct": g(dl[1], dl[0]),
         "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": f"income tax expense ${-tx[0]:,.0f}M / earnings before income taxes ${pt[0]:,.0f}M ({year} 10-K)",
         "cash_b": round((cash[0] + sti[0]) / 1000, 3), "cash_label": lab, "cash_words": "cash, cash equivalents and short-term investments",
         "cash_note": f"cash and cash equivalents ${cash[0]:,.0f}M and short-term investments ${sti[0]:,.0f}M at December 31, {y} ({year} 10-K)",
         "ocf_b": round(ocf[0] / 1000, 3), "ocf_note": f"net cash from operating activities ${ocf[0]:,.0f}M in {y} ({year} 10-K)".replace("$-", "-$"),
         "cash_return_text": f"common shares repurchased ${-bb[0]:,.0f}M in {y} ({year} 10-K)",
         "business_line": "commercial jet aircraft, defense, space and security systems, and customer financing",
         "groups": [[n_, round(x[0] / 1000, 3), g(x[1], x[0])] for n_, x in (("Commercial Airplanes", ca), ("Integrated Defense Systems", ids), ("Boeing Capital Corporation", bcc))],
         "groups_basis": f"{lab} revenues by segment ({year} 10-K, five-year summary; other revenues and eliminations left out)"}
    return v


BASE_NOTE = "diluted EPS from continuing operations (before the cumulative effect of accounting changes), each year from the latest filing that reports it; a year for which the company publishes an EPS before the one-off items it lists uses that figure: "
N03 = "2003 $1.90 before goodwill impairment charges of $1.01 a share ($0.85 as reported from continuing operations; Q4 2004 release)"
N05 = "2005 $2.39 before tax settlements and business sales ($3.19 as reported; Q4 2006 release)"
N97 = "; 1997 is excluded: a loss of $(0.18) (FY2001 10-K), and the one figure without its special charges also leaves out the cost of share-based plans, which recurs"
NORMALIZATION = {
    "BO13": BASE_NOTE + f"{N03}, {N05}, 2006 $3.62 before the settlement with the Department of Justice, the Connexion exit and tax items ($2.84; Q4 2006 release)" + N97,
    "BO18": BASE_NOTE + f"{N03}, {N05}, 2006 $3.83 before the settlement with the Department of Justice and the Connexion exit ($2.84; Q4 2007 release, whose definition keeps tax items in), 2007 $5.26 (as reported from continuing operations)",
    "BO23": BASE_NOTE + f"{N03}, {N05}, 2006 $3.83 before the settlement with the Department of Justice and the Connexion exit ($2.84; Q4 2007 release, whose definition keeps tax items in), 2007 $5.26 (as reported from continuing operations); "
            "2008 as reported, $3.65, with the strike and the 747 charge in it: no EPS without them is published, only estimates of each effect",
}
need("BO1", "Net earnings excluding share-based")
dl = lambda sid: [num(re.findall(NUM, need(sid, l))[-1]) for l in ROWS[load(sid)] if l.startswith("Deliveries |")][:2]
vint = [vintage("BO13", 2006, E, R6, S6, None, dl("BO13")), vintage("BO18", 2007, E7, R7, S7, None, dl("BO18")), vintage("BO23", 2008, E8, R8, S8, None, dl("BO23"))]
assert dl("BO13") == [398, 290] and dl("BO18") == [441, 398] and dl("BO23") == [375, 441]

# ── the quarterly releases ──
#   source, quarter, fy, q, period end, year-ago backlog (source, label), next print, capital-return quote, note (text, quote)
PRINTS = [
    ("BO15", "Q2 2007", 2007, 2, "2007-06-30", "BO10", "June 30, 2006 (Q2 2006 release)", "Q3 2007 print (late October)",
     "The company increased its share repurchases, spending $620 million for 6.5 million shares during the quarter", None),
    ("BO16", "Q3 2007", 2007, 3, "2007-09-30", "BO11", "September 30, 2006 (Q3 2006 release)", "Q4 2007 print (late January)",
     "The company increased its share repurchases, spending $905 million for 9.1 million shares during the quarter",
     ("the release on the 787", "The guidance also reflects the recently announced rescheduling of initial 787 deliveries, the impact of which is expected to shift associated deliveries, revenue and cash flow from 2008 to 2009.")),
    ("BO17", "Q4 2007", 2007, 4, "2007-12-31", "BO12", "December 31, 2006 (Q4 2006 release)", "Q1 2008 print (late April)",
     "Share repurchases for the year totaled $2.8 billion for 29.0 million shares.",
     ("the release on the 787", "Progress on the new 787 Dreamliner continues on the revised schedule announced earlier this month.")),
    ("BO19", "Q1 2008", 2008, 1, "2008-03-31", "BO14", "March 31, 2007 (Q1 2007 release)", "Q2 2008 print (late July)",
     "The company spent $1.2 billion to acquire 15.6 million of its shares in the quarter, enabled by the recent $7 billion share repurchase authorization.", None),
    ("BO20", "Q2 2008", 2008, 2, "2008-06-30", "BO15", "June 30, 2007 (Q2 2007 release)", "Q3 2008 print (late October)",
     "During the quarter, the company returned $1.2 billion to shareholders by repurchasing 11.0 million shares for $859 million and paying $300 million in dividends.",
     ("the release on a one-off", "Net income was $0.9 billion with EPS of $1.16 per share, including a previously disclosed charge of $0.22 per share")),
    ("BO21", "Q3 2008", 2008, 3, "2008-09-30", "BO16", "September 30, 2007 (Q3 2007 release)", "Q4 2008 print (late January)",
     "During the quarter, the company returned $0.8 billion to shareholders by repurchasing 7.9 million shares for $519 million and paying $295 million in dividends.",
     ("the release on the strike", "Those items reduced third-quarter commercial airplane deliveries by approximately 35 units and net earnings by an estimated $0.60 per share.")),
    ("BO22", "Q4 2008", 2008, 4, "2008-12-31", "BO17", "December 31, 2007 (Q4 2007 release)", "Q1 2009 print (late April)",
     "Share repurchase activity totaled 7.6 million shares for $335 million during the quarter and 42.1 million shares for $2.9 billion during the year.",
     ("the release on one-offs", "Fourth-quarter EPS declined to loss of $0.08 per share, reduced by an estimated total of $1.79 due to strike, 747 charge and litigation-related reserve")),
    ("BO25", "Q1 2009", 2009, 1, "2009-03-31", "BO19", "March 31, 2008 (Q1 2008 release)", "Q2 2009 print (late July)",
     "The company spent $50 million to acquire 1.2 million of its shares in the quarter.",
     ("the release on its guide", "Boeing lowered its 2009 earnings per share guidance to between $4.70 and $5.00 primarily due to the lower price escalation forecasts.")),
    ("BO27", "Q2 2009", 2009, 2, "2009-06-30", "BO20", "June 30, 2008 (Q2 2008 release)", "Q3 2009 print (late October)",
     "The company did not acquire any of its shares in the second quarter.",
     ("the release on the 787", "The company expects to issue a new 787 schedule during the third quarter, at which time earnings guidance will be reevaluated.")),
    ("BO30", "Q3 2009", 2009, 3, "2009-09-30", "BO21", "September 30, 2008 (Q3 2008 release)", "Q4 2009 print (late January)", None,
     ("the release on its guide", "Earnings guidance for 2009 has been adjusted to between $1.35 and $1.55 per share, from $4.70 to $5.00, to reflect the 787 and 747 impacts.")),
]
DELIV = r"^Deliveries \| "                                     # the last such line: the operating data, after the outlook table
STMT = r"^(?:Condensed )?Consolidated Statements? of Operations$"
PREV_BACKLOG = {}


def quarter(sid, label, n=None, signed=True):
    """(quarter, year-ago quarter) and, where the statement shows them, (year to date, year-ago) from the release's statement of operations."""
    load(sid)
    q1 = SRC[sid][2].startswith("Q1")
    v = row(sid, label, 2 if q1 else 4, STMT, 0)
    return (v[:2], v[:2]) if q1 else (v[2:4], v[:2])


def month(sid):
    t = PUB[sid][2]
    return f"{t:%b} {t.day}"


prints, guides = [], []
actual = {}
for sid, name, fy, q, end, bsid, blabel, nxt, bb, note in PRINTS:
    load(sid)
    rv, ytd_rv = quarter(sid, "Total revenues")
    op, ytd_op = quarter(sid, r"Earnings(?:/\(loss\))? from operations")
    ce, ytd_ce = quarter(sid, r"Diluted earnings(?:/\(loss\))? per share from continuing operations")
    pt, ytd_pt = quarter(sid, r"Earnings(?:/\(loss\))? before income taxes")
    ds, ytd_ds = quarter(sid, r"Weighted average diluted shares \(millions\)")
    bk, bk0 = (row(s, "Total contractual backlog", 1)[0] for s in (sid, bsid))
    dq = row(sid, "Total", 2 if q == 1 else 4, DELIV, -1)[-2:]
    head = [l for l in ROWS[sid] if re.match(r"Adjusted Earnings per Share \*", l)]
    eps, basis = ce, "diluted EPS from continuing operations"
    if head:                                                   # Q2-Q4 2007: the release's own adjusted EPS for both quarters
        c = [x.strip().lstrip("$ ") for x in need(sid, head[0]).split(" | ")][1:3]
        eps, basis = [float(x) for x in c], "the release's adjusted EPS"
    actual[name] = dict(rev=rv[0], op=op[0], ce=ce[0], deliv=dq[0], ytd=(ytd_rv[0], ytd_op[0]))
    ago = f"Q{q} {fy - 1}"
    if ago in actual:
        assert (actual[ago]["rev"], actual[ago]["op"], actual[ago]["ce"], actual[ago]["deliv"]) == (rv[1], op[1], ce[1], dq[1]), (name, "the year-ago quarter differs from its own release", actual[ago], rv, op, ce, dq)
    m, m0 = op[0] / rv[0] * 100, op[1] / rv[1] * 100
    t = PUB[sid]
    assert t[0] == t[2].date().isoformat()
    when = "before the open" if (t[2].hour, t[2].minute) < (9, 30) else "during the session"
    p = {"quarter": name, "fy": fy, "q": q, "published": t[0], "source": sid, "release": month(sid),
         "release_time": f"{when} on {month(sid)}: 8-K accepted {t[2]:%H:%M} ET", "period_end": end,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "op_m": op[0], "op_prior_m": op[1], "backlog_b": bk, "backlog_prior_b": bk0,
                 "deliveries": int(dq[0]), "deliveries_prior": int(dq[1]), "diluted_shares_m": ds[0]},
         "backlog_prior_source": bsid, "backlog_prior_label": blabel,
         "sales_b": round(rv[0] / 1000, 3), "sales_pct": g(rv[1], rv[0]), "backlog_pct": g(bk0, bk), "deliv_pct": g(dq[1], dq[0]),
         "op_margin": round(m, 2), "op_margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "eps_basis": basis, "eps_pct": g(eps[1], eps[0]) if eps[1] > 0 else round((eps[0] - eps[1]) / abs(eps[1]) * 100, 1),
         "diluted_shares_m": ds[0], "next_print": nxt,
         "cash_return_text": f"'{need(sid, bb).rstrip('.')}'" if bb else "the release names no share repurchase in the quarter"}
    if note:
        p["note"] = f"{note[0]}: '{need(sid, note[1]).rstrip('.')}'"
    if q == 4:
        tx = quarter(sid, r"Income tax (?:expense|\(expense\)/benefit)")[1]
        prior = "Q4 2006" if fy == 2007 else "Q4 2007"
        b4 = row(bsid, "Total contractual backlog", 1)[0]
        dy = row(sid, "Total", 4, DELIV, -1)[:2]
        grp = []
        for n_, table in (("Commercial Airplanes", r"^Table 4\."), ("Integrated Defense Systems", r"^Table 5\."), ("Boeing Capital Corporation", r"^Table 6\.")):
            line = next(l for l in ROWS[sid][next(i for i, x in enumerate(ROWS[sid]) if re.search(table, x)):] if re.match(r"(Total IDS )?Revenues \| [\d,]", l))
            need(sid, line)
            c = [x for x in re.sub(r"\| \)%", "", line).split(" | ")[1:] if re.fullmatch(r"[\d,]+", x.strip())]
            assert len(c) == 4, (sid, n_, line)
            a, b = float(c[2].replace(",", "")), float(c[3].replace(",", ""))
            grp.append([n_, round(a / 1000, 3), g(b, a)])
        y = f"FY{fy % 100:02d}"
        full = adj07[0] if fy == 2007 else ytd_ce[0]
        p["fy_actual"] = {
            "fy": fy, "fy_label": y, "eps_normalized": full, "eps_reported": ytd_ce[0], "revenue_usd_b": round(ytd_rv[0] / 1000, 3), "diluted_shares_m": ytd_ds[0],
            "normalization_note": (f"{fy} ${full:.2f}, the company's adjusted figure and the reported one from continuing operations alike" if fy == 2007 else
                                   f"{fy} as reported from continuing operations, ${full:.2f}, with the strike and the 747 charge in it: no EPS without them is published, only estimates of each effect") + f" ({name} release)",
            "op_margin": round(ytd_op[0] / ytd_rv[0] * 100, 2), "pretax_margin": round(ytd_pt[0] / ytd_rv[0] * 100, 2),
            "pretax_margin_note": f"earnings before income taxes ${ytd_pt[0]:,.0f}M / revenues ${ytd_rv[0]:,.0f}M ({name} release)",
            "sales_growth": g(ytd_rv[1], ytd_rv[0]), "backlog_pct": g(b4, bk), "deliv_pct": g(dy[1], dy[0]),
            "tax_rate": round(-tx[0] / ytd_pt[0], 4), "tax_note": f"income tax expense ${-tx[0]:,.0f}M / earnings before income taxes ${ytd_pt[0]:,.0f}M",
            "groups": grp, "groups_basis": f"{y} revenues by segment ({name} release; other revenues and eliminations left out)"}
        if fy == 2007:
            p["restates"] = {"2006": {"eps": adj07[1], "note": "2006 $3.83 before the settlement with the Department of Justice and the Connexion exit (Q4 2007 release, whose definition keeps tax items in)"}}
    prints.append(p)

    # the outlook table (Table 7): one column a year
    i = next((i for i, l in enumerate(ROWS[sid]) if re.match(r"Table 7\. Financial Outlook", l)), None)
    if i is None:
        assert name == "Q3 2008"
        q_ = need(sid, "Due to the uncertain length of the labor strike, Boeing will update its financial guidance after conclusion of the strike upon completing an assessment of future results.")
        guides.append({"fy": fy, "published": t[0], "source": sid, "doc": f"{name} release", "note": f"no outlook table in the {name} release, which withdraws no figure: '{q_.rstrip('.')}'"})
        continue
    hdr = next((l for l in ROWS[sid][i:i + 4] if l.startswith("(Billions, except per share data)")), "")
    need(sid, ROWS[sid][i])
    years = [int(x) for x in re.findall(r"20\d\d", hdr)] or [fy + (q == 4)]
    cells = {}
    for key, lab in (("rev", r"Revenues \|"), ("eps", r"Earnings [Pp]er [Ss]hare \(GAAP\d?\) \|"), ("cfo", r"Operating Cash Flow ?\d? \|"), ("deliv", r"Deliveries \|")):
        line = next(l for l in ROWS[sid][i:] if re.match(lab, l))
        need(sid, line)
        cells[key] = [c.strip() for c in line.split(" | ")[1:]]
        assert len(cells[key]) == len(years), (sid, line, years)
    for k, gy in enumerate(years):
        rng = lambda s: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
        r_, e_ = rng(cells["rev"][k]), rng(cells["eps"][k])
        guides.append({"fy": gy, "published": t[0], "source": sid, "doc": f"{name} release", "rev_guide_usd_b": [r_[0], r_[-1]], "eps_guide": [e_[0], e_[-1]],
                       "eps_words": cells["eps"][k], "rev_words": cells["rev"][k],
                       "cfo_words": cells["cfo"][k].replace("> $", "more than $") + " billion", "deliv_words": re.sub(r"\s*[-–]\s*", "-", cells["deliv"][k]).replace("~ ", "about ")})

# announcements between the releases: words, no figure of the guide changes
for sid, text, quote in (
    ("BO24", "8-K of April 9, 2009", "The company will update its 2009 guidance when it reports first-quarter results on April 22."),
    ("BO26", "8-K of June 23, 2009", "Boeing’s financial guidance will be updated to reflect any impact of these changes when the company issues its second quarter 2009 earnings report in July."),
    ("BO28", "8-K of August 27, 2009", "resulting in an estimated non-cash charge of $2.5 billion pre-tax, or $2.21 per share, against third-quarter results."),
    ("BO29", "8-K of October 6, 2009", "Boeing will update its 2009 financial guidance on October 21 when it reports third-quarter results."),
):
    extra = f"; '{need(sid, 'The company will update its 2009 financial guidance in October when it reports third-quarter results.').rstrip('.')}'" if sid == "BO28" else ""
    guides.append({"fy": 2009, "published": PUB[sid][0], "source": sid, "doc": text, "note": f"{text}, no figure of the guide changed: '{need(sid, quote).rstrip('.')}'{extra}"})
guides.sort(key=lambda x: (x["published"], x["fy"]))

A = actual
assert A["Q2 2007"]["rev"] + A["Q3 2007"]["rev"] + A["Q4 2007"]["rev"] + 15365 == 66387
row("BO14", "Total revenues", 2, STMT)
assert sum(A[f"Q{i} 2008"]["rev"] for i in (1, 2, 3, 4)) == 60925 and sum(A[f"Q{i} 2008"]["deliv"] for i in (1, 2, 3, 4)) == 375
assert (prints[2]["fy_actual"]["revenue_usd_b"], prints[6]["fy_actual"]["revenue_usd_b"]) == (66.387, 60.925) and vint[2]["revenue_usd_b"]["2008"] == 60.909
assert prints[6]["fy_actual"]["eps_normalized"] == 3.69 and vint[2]["eps_normalized"]["2008"] == 3.65

need("BO12", "In December, Boeing’s board of directors increased the quarterly dividend by 17 percent to $0.35 per share, or $1.40 annually")
d1, d2 = row("BO19", "Cash dividends paid per share", 2, STMT), row("BO25", "Cash dividends paid per share", 2, STMT)
assert d1 == [0.40, 0.35] and d2 == [0.42, 0.40]
dividends = [{"published": PUB[s][0], "source": s, "quarterly": v, "note": n} for s, v, n in (
    ("BO12", 0.35, "$0.35 quarterly ('increased the quarterly dividend by 17 percent to $0.35 per share', Q4 2006 release)"),
    ("BO19", d1[0], "$0.40 quarterly (paid in the first quarter of 2008, Q1 2008 release)"),
    ("BO25", d2[0], "$0.42 quarterly (paid in the first quarter of 2009, Q1 2009 release)"))]

sources = {}
for sid, (acc, folder, title, sup) in SRC.items():
    load(sid)
    sources[sid] = {"published": PUB[sid][0], "filed": PUB[sid][1], "title": f"The Boeing Company, {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/12927/{acc.replace('-', '')}/{acc}.txt", "supports": sup}
facts = {
    "_doc": "Point-in-time fact sheet for BA retrospectives (retro/build_ba.py), generated by retro/generators/ba/gen_ba.py from The Boeing Company's SEC filings: every figure is "
            "read from its own labelled row of its own filing, every quotation asserted word for word. A value becomes visible on its source's 'published' date: EDGAR's acceptance "
            "time in US Eastern, the next trading day after a 16:00 ET close (EDGAR gives only the filing date before May 2002). Method: retro/README.md, \"BA\".",
    "ticker": "BA", "sources": sources, "history_vintages": vint, "prints": prints, "guides": guides, "dividends": dividends, "events": [], "company_names": [], "splits": [],
    "rule_t": rule,
    "price_basis": "Yahoo's BA series is adjusted for splits up to the 2-for-1 of 1997-06-09, before every P/E window (the first starts in January 1998) and every per-share fact used, so Yahoo's close is the "
                   f"price as traded; the quarterly high and low prices of the 10-Ks for 1997-2008 ({nprice} figures) agree with it within 0.5%, except one low of 1998 ($30.38 printed, $29.00 at Yahoo)",
}
if os.path.exists(OUT):                                    # the facts of the later ranges (gen_ba_2010.py on), as they stand in the sheet
    sheet = json.load(open(OUT, encoding="utf-8"))
    for k, v in sheet.items():
        if k == "sources":
            facts[k] = {**facts[k], **{s: x for s, x in v.items() if x["published"] > "2009-12-31"}}
        elif isinstance(v, list):
            facts[k] = facts[k] + [x for x in v if x["published"] > "2009-12-31"]
        elif k not in facts:
            facts[k] = v
text = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
json.dump({k: v for k, v in CHECK.items()}, open(os.path.join(DIR, "checklist.json"), "w"), ensure_ascii=False, indent=1)
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == text
    print("the fact sheet is reproduced byte for byte" if same else "the fact sheet differs")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(text)
print(OUT, f"{len(prints)} prints, {len(guides)} guides, {len(vint)} vintages; {sum(map(len, CHECK.values()))} strings on the checklist; {nprice} prices")
for k, r in rule.items():
    print(k, r["thresholds"], list(r["values"].values()))
for v in vint:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["tax_rate"], v["cash_b"], v["ocf_b"])
