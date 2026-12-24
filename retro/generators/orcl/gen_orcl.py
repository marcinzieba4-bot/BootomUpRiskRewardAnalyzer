#!/usr/bin/env python3
"""
Generate retro/facts/ORCL.json (Oracle Corporation, CIK 1341439; before January 2006 CIK 777676) from the company's SEC filings (retro/README.md, "ORCL").

    python3 retro/tools/edgar.py index 1341439 DIR/f; python3 retro/tools/edgar.py index 777676 DIR/p
    python3 retro/tools/edgar.py fetch 1341439 DIR/f --from 2006-06-01 --to 2010-01-31 --forms 8-K 8-K/A 10-K 10-Q
    python3 retro/tools/edgar.py fetch 777676 DIR/p --from 1996-07-01 --to 2006-08-30 --forms 10-K 10-K405 10-K/A
    python3 -I retro/generators/orcl/gen_orcl.py DIR        # -> retro/facts/ORCL.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing (row() in a named section; trow() in the plain-text filings before 2002), and
every quotation is asserted word for word. The generator asserts: licenses, support and services add to total revenues in every quarter and year;
each year-ago quarter equals that quarter's own release; the quarters add to the year; each full year agrees between the release and the 10-K that
follows; the releases' growth rates in US dollars agree with their own figures; the one-off tests; and that the quarterly high and low
sale prices the 10-Ks print equal Yahoo's (split-adjusted, FY1998 to FY2009; two lows differ).

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002. Every release was accepted after the close.

Splits. 3-for-2 (1999-03-01), 2-for-1 (2000-01-19) and 2-for-1 (2000-10-13), Yahoo's dates. No per-share figure or share count used by a model was
printed before the last of them (the history starts with fiscal 2001), so nothing is converted; the splits enter only the price check.

Extending: append the later filings to SRC, PRINTS and the vintages (TEN_K, WHY) and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "ORCL.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
ACC = {}
for sub, cik in (("p", 777676), ("f", 1341439)):
    ACC.update({r[3]: (r, sub, cik) for r in json.load(open(os.path.join(DIR, sub, "allrows.json")))})
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "").replace("\xa0", " ")).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "OC1": ("0001012870-98-001870", "tenk", "FY1998 Form 10-K405", "rule T's fiscal 1998 change in unearned revenues"),
    "OC2": ("0001012870-99-003029", "tenk", "FY1999 Form 10-K", "rule T's fiscal 1998 changes, and 1999's in unearned revenues"),
    "OC3": ("0001012870-00-004594", "tenk", "FY2000 Form 10-K", "rule T's fiscal 1999 changes, and 2000's in unearned revenues; the fiscal 2000 investment gains"),
    "OC4": ("0000898430-01-501708", "tenk", "FY2001 Form 10-K", "rule T's fiscal 2000 changes, and 2001's in unearned revenues"),
    "OC5": ("0001012870-02-003153", "tenk", "FY2002 Form 10-K", "rule T's fiscal 2001 changes, and 2002's in unearned revenues"),
    "OC6": ("0001193125-03-012457", "tenk", "FY2003 Form 10-K", "rule T's fiscal 2002 changes, and 2003's in deferred revenues"),
    "OC7": ("0000950134-04-009282", "tenk", "FY2004 Form 10-K", "rule T's fiscal 2003 changes, and 2004's in deferred revenues; the after-tax gain in fiscal 2000's net income"),
    "OC8": ("0001193125-05-136288", "tenk", "FY2005 Form 10-K", "fiscal 2001 revenue, diluted EPS and shares; rule T's fiscal 2004 changes, and 2005's in deferred revenues"),
    "OC9": ("0001193125-06-151154", "tenk", "FY2006 Form 10-K", "fiscal 2002 revenue, diluted EPS and shares; rule T's fiscal 2005 changes, and 2006's in deferred revenues"),
    "OC10": ("0001193125-06-193314", "eightk", "Q1 FY2007 results (8-K)", "deferred revenues at August 31, 2006"),
    "OC11": ("0001193125-06-255311", "eightk", "Q2 FY2007 results (8-K)", "deferred revenues at November 30, 2006"),
    "OC12": ("0001193125-07-059351", "eightk", "Q3 FY2007 results (8-K)", "deferred revenues at February 28, 2007"),
    "OC13": ("0000950134-07-014478", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage: fiscal 2003-2007; rule T's fiscal 2006 and 2007 changes; the business and competition sentences; no cash dividends"),
    "OC14": ("0000891618-07-000562", "eightk", "Q1 FY2008 results (8-K)", "the Q1 FY08 print"),
    "OC15": ("0000950134-07-025751", "eightk", "Q2 FY2008 results (8-K)", "the Q2 FY08 print"),
    "OC16": ("0001193125-08-008568", "eightk", "8-K on the BEA Systems merger agreement", "the agreed purchase of BEA Systems"),
    "OC17": ("0000891618-08-000179", "eightk", "Q3 FY2008 results (8-K)", "the Q3 FY08 print"),
    "OC18": ("0001193125-08-094248", "eightk", "8-K on the completed purchase of BEA Systems", "the purchase of BEA Systems completed"),
    "OC19": ("0000950134-08-011797", "eightk", "Q4 and full-year FY2008 results (8-K)", "the Q4 FY08 print and the fiscal 2008 figures"),
    "OC20": ("0000950134-08-012257", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage: fiscal 2004-2008; the business and competition sentences"),
    "OC21": ("0000950134-08-016828", "eightk", "Q1 FY2009 results (8-K)", "the Q1 FY09 print"),
    "OC22": ("0000891618-08-000508", "eightk", "Q2 FY2009 results (8-K)", "the Q2 FY09 print"),
    "OC23": ("0000950134-09-005620", "eightk", "Q3 FY2009 results (8-K)", "the Q3 FY09 print; the first quarterly cash dividend, $0.05"),
    "OC24": ("0001193125-09-083550", "eightk", "8-K on the Sun Microsystems merger agreement", "the agreed purchase of Sun Microsystems"),
    "OC25": ("0000950123-09-016332", "eightk", "Q4 and full-year FY2009 results (8-K)", "the Q4 FY09 print and the fiscal 2009 figures"),
    "OC26": ("0000950123-09-018689", "tenk", "FY2009 Form 10-K", "the FY2009 history vintage: fiscal 2005-2009; the business and competition sentences"),
    "OC27": ("0001193125-09-186804", "eightk", "8-K on the European Commission's Phase Two inquiry", "the state of the agreed purchase of Sun Microsystems"),
    "OC28": ("0001193125-09-192836", "eightk", "Q1 FY2010 results (8-K)", "the Q1 FY10 print"),
    "OC29": ("0001193125-09-229755", "eightk", "8-K on the European Commission's Statement of Objections", "the state of the agreed purchase of Sun Microsystems"),
    "OC30": ("0001193125-09-254883", "eightk", "Q2 FY2010 results (8-K)", "the Q2 FY10 print"),
}
EXHIBIT = {"OC10", "OC11", "OC12", "OC14", "OC15", "OC17", "OC18", "OC19", "OC21", "OC22", "OC23", "OC24", "OC25", "OC27", "OC28", "OC30"}      # read in exhibit 99.1
TXT, ROWS, FILE, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    d = os.path.join(DIR, ACC[acc][1], folder, acc)
    if sid in EXHIBIT:
        fs = glob.glob(os.path.join(d, "EX-99.1__*.rows.txt"))
    else:
        fs = [f for f in glob.glob(os.path.join(d, "10-K*__*" if folder == "tenk" else "8-K__*")) if not f.endswith(".htm")]
        if len(fs) > 1:                        # a plain-text filing is read as filed, an HTML one by its rows
            htm = any(f.endswith(".htm") for f in glob.glob(os.path.join(d, "*")) if "10-K" in os.path.basename(f))
            fs = [f for f in fs if f.endswith(".rows.txt") == htm]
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


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").strip()
    if c in ("-", "–", "—", "−"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*%?\s*\)?%?", c) is not None or c in ("-", "–", "—", "−")
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)


def sec(sid, start, nth=0, end=None):
    """The rows from the nth one matching 'start' (to the first later one matching 'end')."""
    load(sid)
    hits = [i for i, l in enumerate(ROWS[sid]) if re.search(start, norm(l))]
    assert len(hits) > nth or nth < 0, (sid, start, len(hits))
    a = hits[nth]
    b = next((i for i in range(a + 1, len(ROWS[sid])) if end and re.search(end, norm(ROWS[sid][i]))), len(ROWS[sid]))
    return sid, a, b


def row(s, label, n, after=None):
    """The first n numbers of the first row in the section whose first cell matches, after the row matching 'after'."""
    sid, a, b = s
    on = after is None
    for line in ROWS[sid][a:b]:
        if not on:
            on = re.search(after, norm(line)) is not None
            continue
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0]):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                need(sid, line)
                return [num(c) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def trow(s, label, n):
    """The same in a plain-text filing: the numbers after the label's dots, on its line."""
    sid, a, b = s
    for line in ROWS[sid][a:b]:
        m = re.match(rf"\s*(?:{label})(?:\.{{2,}}|\s|$)[.\s]*", line)
        if m:
            v = re.findall(r"\([\d,.]+\)|[\d,]*\.?\d+", line[m.end():])
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v[:n]]
    raise SystemExit(f"{sid}: no line {label!r}")


# ── prices ──
def prices():
    c = retro_tool.chart("ORCL")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): v["numerator"] / v["denominator"] for v in c["events"]["splits"].values()}
    assert {d: r for d, r in sp.items() if d >= "1998-01-01"} == {"1999-03-01": 1.5, "2000-01-19": 2.0, "2000-10-13": 2.0}, sp
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r, _, cik = ACC[acc]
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
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Oracle Corporation, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]

# ── the 10-Ks' five-year tables ──
FIVE = {}
TEN_K = {"OC8": 2005, "OC9": 2006, "OC13": 2007, "OC20": 2008, "OC26": 2009}
for sid, last in TEN_K.items():
    s = sec(sid, r"^Item 6\. \| Selected Financial Data", -1, r"^Item 7\.")
    rev, eps = row(s, "Total revenues", 5), row(s, r"Earnings per share ?[-—] ?diluted", 5)
    sh = row(s, "Diluted weighted average common shares outstanding", 5)
    FIVE[sid] = {last - i: dict(rev=rev[i], eps=eps[i], sh=sh[i]) for i in range(5)}
for a in FIVE:                                 # no fiscal year is restated between these 10-Ks
    for b in FIVE:
        assert all(FIVE[a][y] == FIVE[b][y] for y in set(FIVE[a]) & set(FIVE[b])), (a, b)

# ── one-off tests on pretax items the statements list (the AAPL FY2002 rule and its mirror) ──
ST = r"^CONSOLIDATED STATEMENTS OF OPERATIONS"
END = r"^See (?:accompanying )?notes to consolidated financial statements"
s00 = sec("OC4", ST, -1)
gain, pt00, ni00 = trow(s00, r"equity securities", 3)[1], trow(s00, r"Income before provision for income taxes:", 3)[1], trow(s00, "Net income", 3)[1]
eps00 = trow(sec("OC4", r"^Earnings per share:$", -1), "Diluted", 3)[1]
assert (gain, pt00, ni00, eps00) == (6936955, 10123434, 6296803, 1.05)
NOTE00 = need("OC7", "Net income for fiscal 2000 includes a $4.0 billion gain, net of tax, resulting from the sale of shares in Oracle Japan, a majority owned subsidiary.")
assert pt00 / (pt00 - gain) > 2 and ni00 / (ni00 - 4.0e6) > 2      # the mirror test: more than double what the year earned without the gains, before and after tax
ex00 = {"source": "OC4", "note_source": "OC7", "eps_printed": eps00, "net_income_m": round(ni00 / 1000), "gain_pretax_m": round(gain / 1000), "gain_after_tax_m": 4000,
        "note": "net investment gains of $6,937M before tax ($4.0 billion after tax on Oracle Japan shares alone) are more than half of the year's income; no filing prints a diluted EPS without them"}
ONE = {}
for y, sid, i, n in ((2001, "OC6", 2, 3), (2002, "OC6", 1, 3), (2003, "OC7", 1, 3), (2004, "OC8", 1, 3), (2005, "OC13", 2, 3), (2006, "OC13", 1, 3), (2007, "OC20", 1, 3), (2008, "OC26", 1, 3), (2009, "OC26", 0, 3)):
    s = sec(sid, ST, -1, r"^See notes")
    items = {}
    for lab, sign in ((r"Acquisition related(?: and other)?", -1), ("Restructuring", -1), (r"Net investment (?:gains|losses|gains \(losses\))(?: related to equity securities)?", 1)):
        try:
            items[lab.split("(")[0].strip()] = sign * row(s, lab, n)[i]
        except SystemExit:
            continue
    pt = row(s, "Income before provision for income taxes", n)[i]
    net = sum(items.values())
    assert 0.5 < pt / (pt - net) < 2, (y, pt, items)
    assert pt / (pt - sum(v for v in items.values() if v < 0)) > 0.9, (y, "the listed charges take more than a tenth")
    ONE[str(y)] = {"source": sid, "listed_items_m": net, "pretax_income_m": pt}

# ── rule T: annual changes, fiscal 1998-2007, each from the latest 10-K public on 2008-01-04 whose statement of operations reports both years ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("licenses", 1), ("support", 1), ("revenue", 1), ("deferred", 1), ("op_margin", 10))}


def seg98(sid, year):                          # the line-of-business note: revenues of license, support, education, consulting
    _, a, _ = sec(sid, r"^The following table presents a summary of operating segments", -1)
    b = next(i for i in range(a, len(ROWS[sid])) if norm(ROWS[sid][i]) == str(year))
    return trow((sid, b, b + 12), r"\s*\(1\)", 4)[1]


STMT = {}                                      # columns: newest first; the pair is (y, y - 1), the statement's older two years
for y, sid in ((1998, "OC2"), (1999, "OC3"), (2000, "OC4")):
    s = sec(sid, ST, -1)
    lic, rev = trow(s, "Licenses and other", 3), trow(s, "Total revenues", 3)
    op = trow(s, r"(?:OPERATING INCOME|Operating income)", 3)
    if sid == "OC4":
        s_, a, _ = sec(sid, r"^Support\(/4/\):$")
        sup = trow((s_, a, a + 4), r"customers\(/2/\)", 3)[1:]
    else:
        sup = [seg98(sid, y), seg98(sid, y - 1)]
    STMT[y] = (sid, [[v[2] / 1000, v[1] / 1000] for v in (lic, rev, op)], [sup[1] / 1000, sup[0] / 1000])
s = sec("OC5", ST, -1)
v = [row(s, "Licenses and other", 3), row(s, "Total revenues", 3), row(s, "Operating income", 3)]
sup = row(sec("OC5", r"^Product Support and License Updates Revenues:$", -1), "Total product support and updates", 7)
assert sup[0] == 3861 and sup[-1] == 2980, sup
STMT[2001] = ("OC5", [[x[2], x[1]] for x in v], [sup[-1], sup[3]])
for y, sid, i in ((2002, "OC6", 1), (2003, "OC7", 1), (2004, "OC8", 1), (2005, "OC9", 1), (2006, "OC13", 1), (2007, "OC13", 0)):
    s = sec(sid, ST, -1, r"^See notes")
    lic = row(s, "New software licenses(?: and other)?", 3)
    sup, svc, rev, op = row(s, "Software license updates and product support", 3), row(s, "Services", 3), row(s, "Total revenues", 3), row(s, "Operating income", 3)
    assert all(lic[j] + sup[j] + svc[j] == rev[j] for j in range(3)), (sid, "revenues")
    STMT[y] = (sid, [[x[i + 1], x[i]] for x in (lic, rev, op)], [sup[i + 1], sup[i]])
DEF = {}
for y, sid in ((1998, "OC1"), (1999, "OC2"), (2000, "OC3"), (2001, "OC4")):
    v = trow(sec(sid, r"^CONSOLIDATED BALANCE SHEETS", -1), "Customer advances and unearned revenues", 2)
    DEF[y] = (sid, [v[1] / 1000, v[0] / 1000])
for y, sid in ((2002, "OC5"), (2003, "OC6"), (2004, "OC7"), (2005, "OC8"), (2006, "OC9"), (2007, "OC13")):
    v = row(sec(sid, r"^CONSOLIDATED BALANCE SHEETS", -1), "(?:Deferred|Customer advances and unearned) revenues", 2)      # the first such row: current
    DEF[y] = (sid, [v[1], v[0]])
for y in range(1998, 2008):
    sid, (lic, rev, op), sup = STMT[y]
    k = str(y)
    RT["licenses"]["raw"][k] = {"source": sid, "x": lic}
    RT["support"]["raw"][k] = {"source": sid, "x": sup}
    RT["revenue"]["raw"][k] = {"source": sid, "x": rev}
    RT["deferred"]["raw"][k] = {"source": DEF[y][0], "x": DEF[y][1]}
    RT["op_margin"]["raw"][k] = {"source": sid, "x": op, "s": rev}
for k, t in RT.items():
    for y, r in t["raw"].items():
        x = r["x"]
        t["values"][y] = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints ──
STM = r"^CONDENSED CONSOLIDATED STATEMENTS OF OPERATIONS"
BSH = r"^CONDENSED CONSOLIDATED BALANCE SHEETS"
CFS = r"^CONDENSED CONSOLIDATED STATEMENTS OF CASH FLOWS"
QEND = {1: "August 31", 2: "November 30", 3: "February 28", 4: "May 31"}
RELEASED = {"OC14": "Sept. 20, 2007", "OC15": "December 19, 2007", "OC17": "March 26, 2008", "OC19": "June 25, 2008", "OC21": "Sept. 18, 2008", "OC22": "December 18, 2008",
            "OC23": "March 18, 2009", "OC25": "June 23, 2009", "OC28": "September 16, 2009", "OC30": "December 17, 2009"}
PRINTS = [("Q1 FY08", "OC14"), ("Q2 FY08", "OC15"), ("Q3 FY08", "OC17"), ("Q4 FY08", "OC19"), ("Q1 FY09", "OC21"), ("Q2 FY09", "OC22"), ("Q3 FY09", "OC23"), ("Q4 FY09", "OC25"), ("Q1 FY10", "OC28"), ("Q2 FY10", "OC30")]
PLAN = {     # the company's five-year plan for non-GAAP EPS where a release names it: display only
    "OC14": "We’ve now completed thirteen quarters of our five year EPS growth plan of 20% per year, and we are delivering earnings growth well ahead of that target.",
    "OC17": "In Q3, we once again exceeded our non-GAAP EPS growth target of 20%",
    "OC19": "“Four years ago we publicly announced a five year plan to deliver non-GAAP earnings per share at a compound annual growth rate of 20%"}
DEFQ = {}
for q, sid in (("Q1 FY07", "OC10"), ("Q2 FY07", "OC11"), ("Q3 FY07", "OC12")):
    DEFQ[q] = row(sec(sid, BSH, 0, CFS), "Deferred revenues", 2)[0]
OWN07 = {}
for q, sid in (("Q1 FY07", "OC10"), ("Q2 FY07", "OC11"), ("Q3 FY07", "OC12")):
    s = sec(sid, STM, 0, r"RECONCILIATION")
    OWN07[q] = (row(s, "New software licenses", 1)[0], row(s, "Software license updates and product support", 1)[0], row(s, "Total Revenues", 1)[0], row(s, "OPERATING INCOME", 1)[0])
DEFQ["Q4 FY07"] = row(sec("OC19", BSH, 0, CFS), "Deferred revenues", 2)[1]
assert DEFQ["Q4 FY07"] == DEF[2007][1][1]
out, by = [], {}


def first_quote(sid):
    """The first sentence the release quotes from an officer (a fixed rule: no choice of words)."""
    t = TXT[load(sid)]
    t = t[t.index("REDWOOD SHORES"):]
    m = re.search(r"“([^”]+)”", t)
    return need(sid, re.split(r"(?<=[a-z%\d])\.(?=\s|$)", m[1])[0].rstrip(","))


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    s = sec(sid, STM, 0, r"RECONCILIATION")
    t = {k: row(s, lab, 6) for k, lab in (("lic", "New software licenses"), ("sup", "Software license updates and product support"), ("svc", "Services"), ("rev", "Total Revenues"), ("op", "OPERATING INCOME"))}
    assert all(t["lic"][i] + t["sup"][i] + t["svc"][i] == t["rev"][i] for i in (0, 2)), (sid, "revenues")
    assert all(abs(pct(v[2], v[0]) - v[4]) <= 1.0 for v in t.values()), (sid, "growth in US dollars", t)
    eps = row(s, "Diluted", 2, "^EARNINGS PER SHARE")
    sh = row(s, "Diluted", 2, "^WEIGHTED AVERAGE")[0]
    am, rs = row(s, "Amortization of intangible assets", 1)[0], row(s, "Restructuring", 1)[0]
    aq = row(s, r"Acquisition related(?: and other)?(?: \(\d\))?", 1)[0]
    ng = row(sec(sid, STM), r"DILUTED EARNINGS PER SHARE(?: \(\d+\))?", 4)
    b = sec(sid, BSH, 0, CFS)
    cash = row(b, "Cash and cash equivalents", 1)[0] + row(b, "Marketable securities", 1)[0]
    debt = row(b, r"(?:Short-term borrowings and current portion of long-term debt|Commercial paper and other (?:short-term|current) borrowings|Notes payable, current and other current borrowings)", 1)[0]
    debt += row(b, r"(?:Long-term debt|Notes payable, non-current(?: and other non-current borrowings)?|Notes payable and other non-current borrowings)", 1)[0]
    dfr = row(b, "Deferred revenues", 1)[0]
    c = sec(sid, CFS)
    rep = -row(c, "Payments for repurchases of common stock", 1)[0]
    per = {1: "the first quarter of ", 2: "the first six months of ", 3: "the first nine months of ", 4: ""}[q] + f"FY{fy % 100:02d}"
    need(sid, f"Calif., {RELEASED[sid]}")
    ago = f"Q{q} FY{fy % 100 - 1:02d}"
    if ago in by:
        o = by[ago]["raw"]
        own = (o["lic_m"], o["sup_m"], o["rev_m"], o["op_m"])
    elif ago in OWN07:
        own = OWN07[ago]
    else:
        own = None
    if own:                                    # each year-ago quarter is that quarter's own release
        assert own == (t["lic"][2], t["sup"][2], t["rev"][2], t["op"][2]), (qn, own, t)
    raw = {}
    for k in ("lic", "sup", "rev", "op"):
        raw[f"{k}_m"], raw[f"{k}_prior_m"] = t[k][0], t[k][2]
    raw["def_m"], raw["def_prior_m"] = dfr, DEFQ[ago]
    DEFQ[qn] = dfr
    m = lambda i: t["op"][i] / t["rev"][i] * 100
    qend = QEND[q] if (q, fy) != (3, 2008) else "February 29"
    yr_end = fy if q > 2 else fy - 1
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": dt.datetime.strptime(RELEASED[sid].replace("Sept.", "September"), "%B %d, %Y").date().isoformat(),
         "release_time": f"8-K {SOURCES[sid]['filed']}, so public before the open of {pub(sid)}", "raw": raw,
         "sales_b": round(t["rev"][0] / 1000, 4), "sales_pct": pct(t["rev"][2], t["rev"][0]), "sales_cc_pct": t["rev"][5], "lic_pct": pct(t["lic"][2], t["lic"][0]), "lic_cc_pct": t["lic"][5],
         "sup_pct": pct(t["sup"][2], t["sup"][0]), "sup_cc_pct": t["sup"][5], "svc_pct": pct(t["svc"][2], t["svc"][0]), "def_pct": pct(DEFQ[ago], dfr),
         "op_margin": round(m(0), 2), "op_margin_bp": round((m(0) - m(2)) * 100 + 0.0, 1), "eps_q": eps[0], "eps_q_prior": eps[1],
         "eps_non_gaap": ng[1], "eps_non_gaap_prior": ng[3],
         "items_note": f"operating expenses include ${am:,.0f}M of amortization of intangible assets, ${aq:,.0f}M acquisition related and ${rs:,.0f}M of restructuring",
         "diluted_shares_m": sh, "net_debt_m": debt - cash, "net_debt_date": f"{qend}, {yr_end}", "buyback_note": f"${rep:,.0f}M of common stock repurchased in {per}",
         "outlook": first_quote(sid), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    # the two EPS columns of the reconciliation are GAAP, then without the items the release removes
    assert ng[0] == eps[0] and ng[2] == eps[1], (sid, ng, eps)
    if sid in PLAN:
        p["plan_quote"] = need(sid, PLAN[sid])
    if q == 4:
        y = sec(sid, STM, 1, r"RECONCILIATION")
        T = {k: row(y, lab, 6) for k, lab in (("lic", "New software licenses"), ("sup", "Software license updates and product support"), ("svc", "Services"), ("rev", "Total Revenues"), ("op", "OPERATING INCOME"),
                                              ("pt", "INCOME BEFORE PROVISION FOR INCOME TAXES"), ("tx", "Provision for income taxes"))}
        ye, ys = row(y, "Diluted", 2, "^EARNINGS PER SHARE"), row(y, "Diluted", 2, "^WEIGHTED AVERAGE")
        ytd = [x for x in out if x["fy"] == fy]
        assert len(ytd) == 3
        for k in ("lic", "sup", "rev", "op"):
            assert abs(sum(x["raw"][k + "_m"] for x in ytd) + t[k][0] - T[k][0]) <= 1, (qn, k, "the quarters add to the year")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(T["rev"][0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(T["rev"][2], T["rev"][0]),
                          "pretax_margin": round(T["pt"][0] / T["rev"][0] * 100, 2), "pretax_margin_note": f"income before provision for income taxes, ${T['pt'][0]:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
                          "tax_rate": r4(T["tx"][0] / T["pt"][0]), "tax_note": f"${T['tx'][0]:,.0f}M on the same income",
                          "groups": [[n, T[k][0], pct(T[k][2], T[k][0])] for n, k in (("New licenses", "lic"), ("Updates and support", "sup"), ("Services", "svc"))],
                          "groups_basis": f"FY{fy % 100:02d} revenue by line, $M ({sid})"}
    by[qn] = p
    out.append(p)

# ── dividends ──
D05 = need("OC23", "Oracle also announced today that its Board of Directors intends to pay a quarterly cash dividend of $0.05 per share, or $0.20 per share annually, on its common stock.")
DIV = [{"published": pub("OC13"), "source": "OC13", "quarterly": 0.0, "quote": need("OC13", "Accordingly, we have not paid cash dividends and do not anticipate declaring cash dividends"),
        "note": "none: the FY2007 10-K says 'we have not paid cash dividends'"},
       {"published": pub("OC20"), "source": "OC20", "quarterly": 0.0, "quote": need("OC20", "Accordingly, we have not paid cash dividends and do not anticipate declaring cash dividends"),
        "note": "none: the FY2008 10-K says 'we have not paid cash dividends'"},
       {"published": pub("OC23"), "source": "OC23", "quarterly": 0.05, "quote": D05, "note": "$0.05 a quarter, the first cash dividend, announced with the Q3 FY09 results"}]
for sid in ("OC25", "OC28", "OC30"):           # the same rate in every later release of the range
    need(sid, "declared a cash dividend of $0.05 per share of outstanding common stock")

# ── the purchases, display only ──
NOTES = [{"published": pub(s), "source": s, "topic": "deal", "text": x, "quote": need(s, w), **({"ends": True} if e else {})} for s, x, w, e in (
    ("OC16", "the agreed purchase of BEA Systems", "each share of BEA common stock will be converted into the right to receive $19.375 in cash, without interest", 0),
    ("OC18", "the purchase of BEA Systems is complete", "it had received approval of the European Commission and subsequently completed its acquisition of BEA Systems", 1),
    ("OC24", "the agreed purchase of Sun Microsystems", "Oracle will acquire Sun common stock for $9.50 per share in cash. The transaction is valued at approximately $7.4 billion, or $5.6 billion net of Sun’s cash and debt.", 0),
    ("OC27", "the agreed purchase of Sun Microsystems", "the European Commission has decided to seek more information regarding Oracle’s acquisition of Sun Microsystems by conducting a Phase Two inquiry", 0),
    ("OC29", "the agreed purchase of Sun Microsystems", "Oracle Corporation received a Statement of Objections from the European Commission relating to its proposed acquisition of Sun Microsystems", 0))]

# ── vintages ──
BUSINESS = "We are the world’s largest enterprise software company."
WHY = {   # the 10-K's cyclicality words, its sentence on weak economies, and its words on competing ways to deliver software
    "OC13": ("the cyclicality and seasonality of our revenues and expenses",
             "The markets in which we sell our products and services have, at times, experienced weak economic conditions that have negatively affected revenues.",
             "The sale of applications software, in particular, is changing rapidly due to the development and deployment of service oriented architectures and web services, application integration middleware as well as “software as a service” offerings"),
    "OC20": ("the seasonality and cyclicality of our revenues and expenses",
             "The markets in which we sell our products and services have, at times, experienced weak economic conditions that have negatively affected our revenues.",
             "Finally, software-as-a-service (SaaS) offerings continue to alter the competitive landscape."),
    "OC26": ("the seasonality and cyclicality of our revenues, expenses and margins",
             "The markets in which we sell our products and services have, at times, experienced weak economic conditions that have negatively affected our revenues.",
             "Software-as-a-Service (SaaS) offerings, which also continue to alter the competitive landscape")}
VINT = []
for sid in ("OC13", "OC20", "OC26"):
    y = TEN_K[sid]
    tenks = [k for k in sorted(TEN_K, key=TEN_K.get, reverse=True) if TEN_K[k] <= y]
    eps, rev, sh, src = {}, {}, {}, {}
    for yy in range(max(2001, y - 9), y + 1):      # fiscal 2000 is excluded, so the history starts after it
        k = next(s for s in tenks if yy in FIVE[s])
        d = FIVE[k][yy]
        eps[str(yy)], rev[str(yy)], sh[str(yy)], src[str(yy)] = d["eps"], r4(d["rev"] / 1000), d["sh"], k
    cyc, weak, saas = (need(sid, x) for x in WHY[sid])
    need(sid, BUSINESS)
    exch = need(sid, "Our common stock is traded on the NASDAQ Global Select Market under the symbol “ORCL”")
    s = sec(sid, ST, -1, r"^See notes")
    T = {k: row(s, lab, 3) for k, lab in (("lic", "New software licenses"), ("sup", "Software license updates and product support"), ("svc", "Services"), ("rev", "Total revenues"),
                                          ("pt", "Income before provision for income taxes"), ("tx", "Provision for income taxes"))}
    assert T["rev"][0] == FIVE[sid][y]["rev"]
    # the consulting business: its own total in Item 7 (revenue, then the changes), the one line the OFFSHORE theme's scope touches
    con = None
    hits = [i for i, l in enumerate(ROWS[sid]) if re.match(r"^Consulting Revenues:?$|^Consulting:?$", norm(l))]
    for h in hits:
        try:
            con = row((sid, h, h + 14), "Total revenues", 5)[0]
            break
        except SystemExit:
            continue
    assert con and con < T["svc"][0], (sid, "consulting revenues", con)
    fl = f"FY{y % 100:02d}"
    VINT.append({
        "published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + sorted(set(src.values()) - {sid}, key=lambda s: int(s[2:]), reverse=True), "fy_label": fl, "company": "Oracle Corporation",
        "exchange": "NASDAQ", "symbol": "ORCL", "listing_quote": exch, "business_line": "enterprise software (database, middleware, applications) and related services",
        "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "year_sources": src,
        "normalization": "GAAP diluted EPS, fiscal years to May 31; fiscal 2000 ($1.05), more than half of it gains on the sale of shares, is excluded and the history starts after it",
        "pe_window_start": "2000-06-01", "excluded": {"2000": ex00}, "one_off_test": {k: v for k, v in ONE.items() if int(k) <= y and (int(v["source"][2:]) <= int(sid[2:]))},
        "prev_fy_sales_growth": pct(T["rev"][1], T["rev"][0]), "prev_fy_pretax_margin": round(T["pt"][0] / T["rev"][0] * 100, 2),
        "prev_fy_pretax_margin_note": f"income before provision for income taxes, ${T['pt'][0]:,.0f}M on ${T['rev'][0]:,.0f}M of revenue",
        "tax_rate": r4(T["tx"][0] / T["pt"][0]), "tax_note": f"${T['tx'][0]:,.0f}M on the same income ({sid})",
        "groups": [[n, T[k][0], pct(T[k][1], T[k][0])] for n, k in (("New licenses", "lic"), ("Updates and support", "sup"), ("Services", "svc"))],
        "groups_basis": f"{fl} revenue by line, $M ({sid})", "consulting_m": con, "consulting_share_pct": round(con / T["rev"][0] * 100, 1),
        "why": f"CYCLICAL, on the {SRC[sid][2].replace('Form ', '')}'s own words: it speaks of '{cyc}' and says '{weak.rstrip('.')}'. The business: '{BUSINESS.rstrip('.')}'; on competing ways to deliver software: '{saas.rstrip('.')}'"})
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][y] == a[k], (p["quarter"], k, v[k][y], a[k])
        assert v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], p["quarter"]

# ── prices: the quarterly high and low sale prices the 10-Ks print, against Yahoo's highest and lowest closes ──
pc, off_ = 0, []
TXTPX = {"OC2": (1999, 4.0), "OC3": (2000, 2.0), "OC4": (2001, 1.0)}      # the splits after each filing (1998's 10-K: also 3-for-2)
for sid, (y, f) in TXTPX.items():
    for fy in (y, y - 1):
        _, a, _ = sec(sid, rf"^Fiscal {fy}:$")
        for i, lab in enumerate(("Fourth", "Third", "Second", "First")):
            lo, hi = trow((sid, a, a + 6), f"{lab} Quarter", 2)
            qs = [(f"{fy}-03-01", f"{fy}-05-31"), (f"{fy - 1}-12-01", f"{fy}-02-29"), (f"{fy - 1}-09-01", f"{fy - 1}-11-30"), (f"{fy - 1}-06-01", f"{fy - 1}-08-31")][i]
            hl = (0, 1) if sid == "OC2" else (2, 2)          # the FY1999 10-K prints the range of the sessions, the later ones of the closes
            c = [PX[d] for d in DAYS if qs[0] <= d <= qs[1]]
            for w, z in ((lo, min(x[hl[1]] for x in c)), (hi, max(x[hl[0]] for x in c))):
                pc += 1
                if abs(z * f / w - 1) > 0.002:
                    off_.append((f"FY{fy} {lab} quarter", w, round(z * f, 2)))
for sid in ("OC5", "OC6", "OC7", "OC8", "OC9", "OC13", "OC20", "OC26"):
    y = {"OC5": 2002, "OC6": 2003, "OC7": 2004, **TEN_K}[sid]
    two = sid in ("OC9", "OC13", "OC20", "OC26")
    s = sec(sid, r"^Item 5\.", -1, r"^Item 6\.")
    for i, lab in enumerate(("Fourth", "Third", "Second", "First")):
        lo, hi = row(s, f"{lab} Quarter", 2)
        qs = [(f"{y}-03-01", f"{y}-05-31"), (f"{y - 1}-12-01", f"{y}-02-29"), (f"{y - 1}-09-01", f"{y - 1}-11-30"), (f"{y - 1}-06-01", f"{y - 1}-08-31")][i]
        c = [PX[d][2] for d in DAYS if qs[0] <= d <= qs[1]]
        for w, z in ((lo, min(c)), (hi, max(c))):
            pc += 1
            if abs(z / w - 1) > 0.002:
                off_.append((f"FY{y} {lab} quarter", w, round(z, 2)))
print("price checks:", pc, "off by more than 0.2%:", off_)
assert pc == 112 and len(off_) <= 2

facts = {
    "_doc": "Dated facts for the ORCL retrospectives (Oracle Corporation). Generated by retro/generators/orcl/gen_orcl.py from the filings: do not edit by hand (retro/README.md, 'ORCL').",
    "ticker": "ORCL", "company": "Oracle Corporation", "sources": SOURCES,
    "rule_t": RT, "history_vintages": VINT, "prints": out, "guides": [], "dividends": DIV, "notes": NOTES, "events": [], "company_names": [], "splits": [],
    "price_basis": ("Yahoo's ORCL series is adjusted for the splits of 1999-03-01 (3-for-2), 2000-01-19 and 2000-10-13 (2-for-1 each), all before every date built and before every per-share figure used, "
                    "so a close is the price as traded; it books no later factor")}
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
for k, t in RT.items():
    print(k, t["values"], t["thresholds"])
print(ONE)
