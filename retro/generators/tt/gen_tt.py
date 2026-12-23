#!/usr/bin/env python3
"""
Generate retro/facts/TT.json (Ingersoll-Rand, NYSE: IR; TT is the series key) from the company's SEC filings (retro/README.md, "TT").

    E="python3 retro/tools/edgar.py"            # its default client name; three registrants, one folder each
    $E index 1160497 DIR/ir02; $E index 50485 DIR/irnj; $E index 1466258 DIR/irplc
    $E fetch 1160497 DIR/ir02 --from 2002-01-01 --to 2009-06-30 --forms 10-K
    $E fetch 1160497 DIR/ir02 --from 2007-01-01 --to 2009-06-30 --forms 8-K 8-K/A 10-Q
    $E fetch 1160497 DIR/ir02 --from 2007-12-15 --to 2008-05-10 --forms 425
    $E fetch 50485 DIR/irnj --from 1997-01-01 --to 2001-12-31 --forms 10-K 8-K
    $E fetch 1466258 DIR/irplc --from 2009-07-01 --to 2010-03-01 --forms 8-K 8-K12B 10-Q 10-K
    python3 -I retro/generators/tt/gen_tt.py DIR          # -> retro/facts/TT.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing (row() in a named section; trow() in the plain-text filings before
2003), and every quotation is asserted word for word. The generator asserts: the segments add to net revenues; each year-ago quarter equals
that quarter's own release; the quarters add to the year; the Q4 release and the 10-K that follows agree; the pro forma statements' reported
column equals the 10-K; and the quarterly high and low prices of the 10-Ks equal Yahoo's with its later factors undone.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002.

Splits. The 2-for-1 split of 2005 (Yahoo: 2005-09-02) is inside the ten-year window: a per-share figure or a share count printed before
it is halved or doubled here once, with its printed value and source beside it ('eps_detail', 'shares_detail').

Extending: append the later filings to SRC, PRINTS, GUIDES and the vintages, and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "TT.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
SPLIT = "2005-09-02"
REG = {"ir02": (1160497, "Ingersoll-Rand Company Limited"), "irnj": (50485, "Ingersoll-Rand Company"), "irplc": (1466258, "Ingersoll-Rand plc")}
ACC = {(d, r[3]): r for d in REG for r in json.load(open(os.path.join(DIR, d, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: registrant folder, accession, sub-folder, document, title, what it supports ──
SRC = {
    "IR1": ("irnj", "0000050485-99-000002", "tenk", "EX-13__16", "FY1998 Form 10-K (exhibit 13)", "rule T's 1997 operating margin change"),
    "IR2": ("irnj", "0000050485-00-000001", "tenk", "EX-13__7", "FY1999 Form 10-K (exhibit 13)", "rule T's 1998 operating margin change"),
    "IR3": ("irnj", "0000050485-01-500002", "eightk", "EX-13__annual.txt", "audited FY2000 statements (8-K, exhibit 13)", "rule T's 1999 segment and operating margin changes"),
    "IR4": ("irnj", "0000050485-01-500006", "tenk", "10-K__tenk-00.txt", "FY2000 Form 10-K", "rule T's 1997 net revenue change"),
    "IR5": ("irnj", "0000050485-01-500006", "tenk", "EX-11__ex-11.txt", "FY2000 Form 10-K (exhibit 11)", "1997 and 1998 diluted shares"),
    "IR6": ("ir02", "0001160497-02-000005", "tenk", "10-K__tenk01.txt", "FY2001 Form 10-K", "1997 net revenues and diluted EPS; rule T's 1998 net revenue change"),
    "IR7": ("ir02", "0001160497-02-000005", "tenk", "EX-13__exh-13.txt", "FY2001 Form 10-K (exhibit 13)", "1999 diluted shares; rule T's 2000 segment and operating margin changes"),
    "IR8": ("ir02", "0001160497-03-000002", "eightk", "EX-99.1 CHARTER__q4tables2002.rows.txt", "Q4 and full-year 2002 results (8-K)", "2001's charges and tax benefits, for the one-off test"),
    "IR9": ("ir02", "0001160497-03-000014", "tenk", "10-K__tenk-2002.rows.txt", "FY2002 Form 10-K", "1998 net revenues and diluted EPS; rule T's 1999 net revenue change"),
    "IR10": ("ir02", "0001160497-03-000014", "tenk", "EX-13__exhibit-13.rows.txt", "FY2002 Form 10-K (exhibit 13)", "2000 diluted shares; rule T's 2001 segment and operating margin changes"),
    "IR11": ("ir02", "0001160497-04-000054", "tenk", "10-K__final10k_2003.rows.txt", "FY2003 Form 10-K", "1999 net revenues and diluted EPS; rule T's 2000 net revenue change"),
    "IR12": ("ir02", "0001160497-04-000054", "tenk", "EX-13__finalexhibit_13.rows.txt", "FY2003 Form 10-K (exhibit 13)", "2001 diluted shares; rule T's 2002 segment and operating margin changes"),
    "IR13": ("ir02", "0001160497-05-000081", "tenk", "10-K__tenk_2004.rows.txt", "FY2004 Form 10-K", "2000 net revenues and diluted EPS; rule T's 2001 net revenue change"),
    "IR14": ("ir02", "0001160497-05-000081", "tenk", "EX-13__exhibit13annualreport_2004.rows.txt", "FY2004 Form 10-K (exhibit 13)", "2002 diluted shares; rule T's 2003 segment and operating margin changes"),
    "IR15": ("ir02", "0001144204-06-008315", "tenk", "10-K__v036517_10k.rows.txt", "FY2005 Form 10-K", "2001 net revenues and diluted EPS, 2003 diluted shares, the split; rule T's 2002 net revenue change and 2004 changes"),
    "IR16": ("ir02", "0001144204-07-010750", "tenk", "10-K__v066721_10k.rows.txt", "FY2006 Form 10-K", "2002 and 2003; rule T's 2003-2006 changes; the business sentences"),
    "IR17": ("ir02", "0001144204-07-038599", "eightk", "EX-99.1__v082116_ex99-1.rows.txt", "Q2 2007 results (8-K)", "the Q2 2007 print"),
    "IR18": ("ir02", "0001144204-07-056432", "eightk", "EX-99.1__v091441_ex99-1.rows.txt", "Q3 2007 results (8-K)", "the Q3 2007 print, the FY2007 EPS and Q4 2007 revenue guides, FY2006 by segment without the businesses sold"),
    "IR19": ("ir02", "0001144204-07-057774", "tenq", "10-Q__v092086_10q.rows.txt", "Q3 2007 Form 10-Q", "the $0.18 quarterly dividend"),
    "IR20": ("ir02", "0001144204-07-065646", "eightk", "EX-99.2*.rows.txt", "sale of the compact equipment business, pro forma statements (8-K)", "2004-2006 without the businesses sold in 2007"),
    "IR21": ("ir02", "0001144204-08-008861", "eightk", "EX-99.1__v103647_ex99-1.rows.txt", "Q4 and full-year 2007 results (8-K)", "the Q4 2007 print, the 2007 figures, 2006 restated, the FY2008 and Q1 2008 guides"),
    "IR22": ("ir02", "0001144204-08-012559", "tenk", "10-K__v105013_10k.rows.txt", "FY2007 Form 10-K", "the FY2007 history vintage: 2003-2007; the business sentences"),
    "IR23": ("ir02", "0001144204-08-024987", "eightk", "EX-99.1__v112213_ex99-1.rows.txt", "Q1 2008 results (8-K)", "the Q1 2008 print and its guides"),
    "IR24": ("ir02", "0001193125-08-099023", "other", "425__d425.rows.txt", "Q1 2008 call transcript and slides (form 425)", "the FY2008 forecast for the company with Trane: net revenues and operating margin"),
    "IR25": ("ir02", "0001193125-08-128895", "eightk", "8-K__d8k.rows.txt", "completion of the Trane purchase (8-K)", "the closing on June 5, 2008"),
    "IR26": ("ir02", "0001144204-08-043277", "eightk", "EX-99.1__v121593_ex99-1.rows.txt", "Q2 2008 results (8-K)", "the Q2 2008 print and its guides"),
    "IR27": ("ir02", "0001144204-08-057376", "eightk", "EX-99.1__v128754_ex99-1.rows.txt", "revised 2008 outlook (8-K)", "the lower FY2008 EPS guide"),
    "IR28": ("ir02", "0001144204-08-059129", "eightk", "EX-99.1__v129611_ex99-1.rows.txt", "Q3 2008 results (8-K)", "the Q3 2008 print and its guides"),
    "IR29": ("ir02", "0001193125-08-255852", "eightk", "EX-99.1__dex991.rows.txt", "revised Q4 2008 outlook (8-K)", "the second cut to the FY2008 EPS guide and the Q4 2008 revenue forecast"),
    "IR30": ("ir02", "0001144204-09-006734", "eightk", "EX-99.1__v139527_ex99-1.rows.txt", "Q4 and full-year 2008 results (8-K)", "the Q4 2008 print, the 2008 figures as reported and as adjusted, the FY2009 and Q1 2009 guides"),
    "IR31": ("ir02", "0001193125-09-042566", "tenk", "10-K__d10k.rows.txt", "FY2008 Form 10-K", "the FY2008 history vintage: 2004-2008; the business sentences"),
    "IR32": ("ir02", "0001193125-09-068192", "eightk", "*.rows.txt", "financing actions, dividend and outlook (8-K)", "the cut to a $0.07 quarterly dividend and the lower 2009 outlook"),
    "IR33": ("ir02", "0001193125-09-084185", "eightk", "EX-99.1__dex991.rows.txt", "Q1 2009 results (8-K)", "the Q1 2009 print and its guides"),
    "IR34": ("irplc", "0001193125-09-142260", "eightk", "8-K12B__*.rows.txt", "reorganization in Ireland (8-K12B)", "Ingersoll-Rand plc succeeds Ingersoll-Rand Company Limited, NYSE: IR unchanged"),
    "IR35": ("irplc", "0001193125-09-154572", "eightk", "EX-99.1__dex991.rows.txt", "Q2 2009 results (8-K)", "the Q2 2009 print and its guides"),
    "IR36": ("irplc", "0001193125-09-212490", "eightk", "EX-99.1__dex991.rows.txt", "Q3 2009 results (8-K)", "the Q3 2009 print and its guides"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    d, acc, folder, pat = SRC[sid][:4]
    fs = []
    for sub in ("eightk", "other", folder):
        fs = fs or [f for f in glob.glob(os.path.join(DIR, d, sub, acc, pat)) if not f.endswith(".htm")]
    if sid == "IR32":
        fs = [f for f in fs if "dividend" in open(f, encoding="utf-8", errors="replace").read()][:1]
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


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—", "−")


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


def trow(sid, label, n, after, nth=0, sub=None):
    """The same in a plain-text filing: the numbers after the label on its line, in the nth block that 'after' opens (after 'sub' in it)."""
    s, a, b = sec(sid, after, nth)
    on = sub is None
    for line in ROWS[sid][a:b]:
        if not on:
            on = re.search(sub, norm(line)) is not None
            continue
        m = re.match(rf"\s*(?:{label})(?=[\s$(:])", line)
        if m:
            v = re.findall(r"\(\s*[\d,.]+\s*\)|\d[\d,]*\.?\d*|\.\d+|(?<=\s)[-](?=\s)", line[m.end():])
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v[:n]]
    raise SystemExit(f"{sid}: no line {label!r} after {after!r}")


FACTORS = {"1992-06-02": 2.0, "1997-09-03": 1.5, SPLIT: 2.0, "2013-12-02": 1.252, "2020-03-02": 1.289}


def prices():
    """Highs, lows and closes on the share basis after the 2005 split, as traded from then on: Yahoo's later factors undone."""
    c = retro_tool.chart("TT")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): v["numerator"] / v["denominator"] for v in c["events"]["splits"].values()}
    assert sp == FACTORS, sp
    later = lambda d: math.prod(f for x, f in sp.items() if x > "2010" and x > d)
    return {day(t): tuple(q[k][i] * later(day(t)) for k in ("high", "low", "close")) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (d, acc, _, _, title, supports) in SRC.items():
    r = ACC[(d, acc)]
    if re.search(r"T0[45]:00:00", r[1]):          # before May 2002 EDGAR gives the filing date only
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(x for x in DAYS if x > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", during the session, before the close"
            assert day in PX, (sid, day, "not a trading day")
    cik, who = REG[d]
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{who}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
f_ = lambda sid: 2 if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── the 10-Ks' five-year tables (Item 6) ──
TEN_K = {"IR9": 2002, "IR11": 2003, "IR13": 2004, "IR15": 2005, "IR16": 2006, "IR22": 2007, "IR31": 2008}
FIVE = {}
for sid, last in TEN_K.items():
    s = sec(sid, r"^Item 6\. SELECTED FINANCIAL DATA", -1, r"^Item 7\.")
    rev, eps = row(s, r"Net (?:sales|revenues)(?: \*)?", 5), row(s, "Continuing operations", 5, r"^Diluted earnings (?:\(loss\) )?per common share")
    FIVE[sid] = {last - i: {"rev": rev[i], "eps": eps[i]} for i in range(5)}
I6 = r"^Item 6\. SELECTED FINANCIAL DATA"
for sid, last in (("IR6", 2001), ("IR4", 2000)):
    rev, eps = trow(sid, "Net sales", 5, I6), trow(sid, "  Continuing operations|Continuing operations", 5, I6, sub=r"^Diluted earnings per share")
    FIVE[sid] = {last - i: {"rev": rev[i], "eps": eps[i]} for i in range(5)}

# ── diluted shares, millions, as printed ──
SH = {}
m = re.search(r"Average number of outstanding shares for diluted earnings per share calculations ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+)", TXT[load("IR5")])
need("IR5", "162,410,849  165,752,797   165,481,812  164,824,735")
SH[1998], SH[1997] = ((round(int(m[k].replace(",", "")) / 1e6, 1), "IR5") for k in (3, 4))
WORDS = {   # basic shares and the dilution the notes add to them, in words: (source, year, basic, added)
    1999: ("IR7", "were 165.1 million, 161.2 million and 163.6 million for 2001, 2000 and 1999, respectively", "1.2 million, 1.2 million and 2.1 million shares for 2001, 2000 and 1999, respectively", 163.6, 2.1),
    2000: ("IR10", "were 168.9 million, 165.1 million and 161.2 million for 2002, 2001 and 2000, respectively", "1.3 million, 1.2 million and 1.2 million shares for 2002, 2001 and 2000, respectively", 161.2, 1.2),
    2001: ("IR12", "were 171.1 million, 168.9 million and 165.1 million for 2003, 2002 and 2001, respectively", "1.3 million, 1.3 million and 1.2 million shares for 2003, 2002 and 2001, respectively", 165.1, 1.2),
    2002: ("IR14", "were 173.3 million, 171.1 million and 168.9 million for 2004, 2003 and 2002, respectively", "2.1 million, 1.3 million and 1.3 million shares for 2004, 2003 and 2002, respectively", 168.9, 1.3),
    2003: ("IR15", "was 337.6 million, 346.5 million and 342.2 million for 2005, 2004 and 2003, respectively", "3.7 million, 4.4 million and 2.6 million shares for 2005, 2004 and 2003, respectively", 342.2, 2.6)}
for y, (k, a, b, x, z) in WORDS.items():
    need(k, a), need(k, b)
    assert f"{x} million" in a and f"{z} million" in b
    SH[y] = (round(x + z, 1), k)
sh16 = row(sec("IR16", "^Basic earnings per share is computed"), "Weighted-average number of diluted shares", 3)
sh22 = row(sec("IR22", "^Basic earnings per share"), "Weighted-average number of diluted shares", 3)
sh31 = row(sec("IR31", "^Basic EPS is calculated"), "Weighted-average number of diluted shares", 3)
assert sh16 == [323.1, 341.3, 350.9] and sh22 == [295.3, 323.1, 341.3] and sh31 == [303.7, 295.3, 323.1]

# ── 2004-2006 without the businesses sold in 2007, as the 8-K of December 2007 publishes them ──
PF = {}
for y, k in ((2006, 0), (2005, 1), (2004, 2)):
    s = sec("IR20", rf"^For the Year Ended December 31, {y}$", 0, r"^Diluted \| ")
    rv, oi, pt, tx = (row(s, n, 4) for n in ("Net revenues", "Operating income", "Earnings before income taxes", "Provision for income taxes"))
    e, d_ = row(s, "Continuing operations - Diluted", 2), row((s[0], s[1], s[2] + 1), "Diluted", 2)
    assert rv[0] == FIVE["IR16"][y]["rev"] and e[0] == FIVE["IR16"][y]["eps"] and d_[0] == sh16[2006 - y], (y, "the reported column against the 10-K")
    PF[y] = {"rev": rv[3], "eps": e[1], "sh": d_[1], "oi": oi[3], "pt": pt[3], "tx": tx[3], "removed": [round(-rv[1], 1), round(-rv[2], 1)]}
need("IR20", "derived primarily from the historical audited consolidated financial statements of the Company")

# ── 2008: the company's figure without its one-off items (Q4 2008 release) ──
s = sec("IR30", r"^For the year ended December 31, 2008$", 0, r"^Detail of Adjustments")
a08, w08 = row(s, "Continuing operations", 3), row(s, "Diluted", 3)
assert a08 == [-8.54, 11.88, 3.34] and w08 == [300.6, 3.1, 303.7] and FIVE["IR31"][2008]["eps"] == a08[0] and sh31[0] == w08[2]
oi08 = row(s, r"Operating income \(loss\)", 2)
assert oi08 == [-2573.8, 3981.8]
need("IR30", "Excluding these items, full-year EPS was $3.34.")
need("IR31", "2008 Earnings (loss) from continuing operations include an after-tax, non-cash asset impairment charge of $3.4 billion")

# ── the one-off test of 2001 (the AAPL FY2002 rule) on the release that prints its charges: continuing operations of that date ──
t01 = row(sec("IR8", r"^Full Year$", 0), "Earnings from continuing operations", 7)
assert t01[3] == 182.0 and t01[4:] == [-126.0, 53.2, 254.8]
e01 = row(sec("IR8", r"^Full Year$", 0), "- Continuing operations", 4, "^Diluted earnings per share")
assert e01 == [2.16, 2.45, 1.09, 1.53]
ONE_OFF = {"2001": {"source": "IR8", "income_m": 182.0, "charges_after_tax_m": -126.0, "tax_benefit_m": 53.2, "without_m": 254.8, "eps_reported": 1.09, "eps_without": 1.53,
                    "ratio": round(182.0 / 254.8, 2), "note": "over half of the figure without the items: not distorted, so GAAP stands. The company's $1.53 (and $2.45 for 2002) is on continuing "
                    "operations with whole businesses that later 10-Ks take out (net revenues of $8,604.2M against $7,388.7M), so it is not on the history's basis"}}
assert ONE_OFF["2001"]["ratio"] > 0.5 and FIVE["IR9"][2001]["rev"] == 8604.2 and FIVE["IR15"][2001]["rev"] == 7388.7


def history(last, chain, over):
    """The ten fiscal years to 'last', each from the first filing of 'chain' (newest first) that reports it; 'over' holds years another
    document prints on a newer basis or without one-offs: {year: (source, eps, rev, shares, basis)}."""
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(c for c in chain if y in FIVE[c])
        if y in over:
            k, e, r, n, basis = over[y]
            ks = k
        else:
            e, r, basis = FIVE[k][y]["eps"], FIVE[k][y]["rev"], "GAAP"
            n, ks = SHARES[y] if y not in SHARES or not isinstance(SHARES[y], dict) else SHARES[y][chain[0]]
        eps[str(y)], rev[str(y)], sh[str(y)] = r4(e / f_(k)), r4(r / 1000), round(n * f_(ks), 1)
        de[str(y)] = {"printed": e, "source": k, "divided_by": f_(k), "basis": basis}
        ds[str(y)] = {"printed_m": n, "source": ks, "times": f_(ks)}
        src += [k, ks]
    return eps, rev, sh, de, ds, sorted(set(src), key=lambda s: int(s[2:]), reverse=True)


SHARES = {**SH, 2004: (350.9, "IR16"), 2005: {"IR22": (341.3, "IR22"), "IR31": (341.3, "IR22")}, 2006: {"IR22": (323.1, "IR22"), "IR31": (323.1, "IR31")},
          2007: {"IR22": (295.3, "IR22"), "IR31": (295.3, "IR31")}}
CHAIN = ["IR31", "IR22", "IR16", "IR15", "IR13", "IR11", "IR9", "IR6"]

# ── rule T: annual changes 1997-2006, each from the latest filing public on 2008-01-04 that reports both years on one basis ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("clim", 1), ("ind", 1), ("sec", 1), ("revenue", 1), ("op_margin", 10))}
for y, sid in ((1997, "IR4"), (1998, "IR6"), (1999, "IR9"), (2000, "IR11"), (2001, "IR13"), (2002, "IR15"), (2003, "IR16"), (2004, "IR16"), (2005, "IR20"), (2006, "IR20")):
    x = [PF[y - 1]["rev"], PF[y]["rev"]] if sid == "IR20" else [FIVE[sid][y - 1]["rev"], FIVE[sid][y]["rev"]]
    RT["revenue"]["raw"][str(y)] = {"source": sid, "x": x}
SEGH = r"summary of operations by reportable segments"
S_ = r"(?:Sales|Revenues)"
SEGN = {"clim": r"^Climate Control(?: Technologies)?$", "ind": r"^(?:Air (?:and|&) Productivity Solutions|Industrial Solutions|Industrial Technologies)$", "sec": r"^Security (?:and|&) Safety$|^Security Technologies$"}
for y, sid, i in ((2001, "IR10", 1), (2002, "IR12", 1), (2003, "IR14", 1), (2004, "IR15", 1), (2005, "IR16", 1), (2006, "IR16", 0)):
    s = sec(sid, SEGH, -1)                       # three years, the newest first; i is the column of year y
    seg = {k: row(s, S_, 3, p if not (k == "ind" and sid in ("IR10", "IR12")) else r"^Air (?:and|&) Productivity Solutions$") for k, p in SEGN.items()}
    tot, oi = row(s, "Total (?:sales|revenues)", 3), row(s, "Total operating income", 3)
    for k in seg:
        RT[k]["raw"][str(y)] = {"source": sid, "x": [seg[k][i + 1], seg[k][i]]}
    if y < 2005:
        RT["op_margin"]["raw"][str(y)] = {"source": sid, "x": [oi[i + 1], oi[i]], "s": [tot[i + 1], tot[i]]}
for y in (2005, 2006):
    RT["op_margin"]["raw"][str(y)] = {"source": "IR20", "x": [PF[y - 1]["oi"], PF[y]["oi"]], "s": [PF[y - 1]["rev"], PF[y]["rev"]]}
for y, sid, i, names in ((2000, "IR7", 1, SEGN), (1999, "IR3", 1, {"clim": SEGN["clim"], "sec": SEGN["sec"]})):
    aft = r"^Dollar amounts in millions"
    seg = {k: trow(sid, "Sales", 3, aft, -1, sub=p) for k, p in names.items()}
    tot = trow(sid, "Total sales" if sid == "IR7" else "Sales", 3, aft, -1, sub=None if sid == "IR7" else "^Total$")
    oi = trow(sid, "Total operating income", 3, aft, -1)
    for k in seg:
        RT[k]["raw"][str(y)] = {"source": sid, "x": [seg[k][i + 1], seg[k][i]]}
    RT["op_margin"]["raw"][str(y)] = {"source": sid, "x": [oi[i + 1], oi[i]], "s": [tot[i + 1], tot[i]]}
for y, sid in ((1998, "IR2"), (1997, "IR1")):
    aft = r"^Dollar amounts in millions"
    tot, oi = trow(sid, "Sales", 3, aft, -1, sub="^Total$"), trow(sid, "Total operating income", 3, aft, -1)
    RT["op_margin"]["raw"][str(y)] = {"source": sid, "x": [oi[2], oi[1]], "s": [tot[2], tot[1]]}
for k, t in RT.items():
    t["raw"] = dict(sorted(t["raw"].items()))
    for y, r in t["raw"].items():
        x = r["x"]
        t["values"][y] = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}
assert [len(t["values"]) for t in RT.values()] == [8, 7, 8, 10, 10], [len(t["values"]) for t in RT.values()]

# ── prints: (quarter, source, operating margin without the items the company names, the year-ago one, the sentence or row for it, note) ──
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PRINTS = [("Q2 2007", "IR17"), ("Q3 2007", "IR18"), ("Q4 2007", "IR21"), ("Q1 2008", "IR23"), ("Q2 2008", "IR26"), ("Q3 2008", "IR28"), ("Q4 2008", "IR30"),
          ("Q1 2009", "IR33"), ("Q2 2009", "IR35"), ("Q3 2009", "IR36")]
MARGIN = {   # the company's operating margin without its one-off items, in percent to one decimal, where it states one
    "IR18": (13.0, "Excluding $14.3 million of restructuring costs, operating margin would have been 13.0%."),
    "IR21": (13.4, "Excluding restructuring costs, fourth-quarter 2007 operating margin was 13.4%."),
    "IR26": (13.2, "Excluding the one-time acquisition-related costs, second-quarter 2008 operating margins would have improved to 13.2%."),
    "IR28": (10.9, "Excluding the one-time acquisition-related costs, third-quarter 2008 operating margins would have been 10.9%."),
    "IR30": (7.5, "Fourth-quarter operating margin was 7.5%, excluding impairment, restructuring and the one-time items."),
    "IR35": (8.4, "Second-quarter reported operating margin was 7.2% or 8.4% excluding restructuring."),
    "IR36": (9.4, "Third-quarter reported operating margin was 9.1%, or 9.4% excluding restructuring")}
COEPS = {    # EPS from continuing operations without the items the company names
    "IR26": (1.03, "Excluding these one-time costs, second-quarter earnings from continuing operations would have been $1.03 per share."),
    "IR28": (0.99, "Excluding these one-time costs, third-quarter earnings from continuing operations were $0.99 per share."),
    "IR30": (0.53, "Fourth-quarter adjusted earnings per share from continuing operations of $0.53* exceeded revised guidance."),
    "IR33": (-0.04, "Excluding these restructuring costs, first-quarter EPS loss from continuing operations was $(0.04) per share."),
    "IR35": (0.50, "Excluding these restructuring costs, second-quarter EPS from continuing operations was $0.50 per share."),
    "IR36": (0.70, "Third-quarter 2009 EPS from continuing operations, excluding approximately $10 million of pre-tax restructuring costs, was $0.70.")}
ITEMS = {"IR17": "no one-off item named", "IR18": "$14.3M of restructuring costs left out of the margin; the release gives no continuing EPS without them",
         "IR21": "restructuring costs left out of the margin; EPS includes a tax charge of about $0.18 and about $0.03 of work force reductions",
         "IR23": "no one-off item named", "IR26": "about $46M of one-time costs of the Trane purchase left out",
         "IR28": "about $129M of one-time costs of the Trane purchase left out",
         "IR30": "a $3,710M impairment of goodwill and intangible assets, acquisition costs and restructuring left out",
         "IR33": "about $11M of restructuring costs left out", "IR35": "about $41M of restructuring costs left out", "IR36": "about $10M of restructuring costs left out"}
IQ = {"IR21": ["negatively impacted by 18 cents per share", "included EPS of approximately -$0.03 related to work force reductions"], "IR26": ["approximately $46 million of one-time costs"],
      "IR28": ["approximately $129 million of one-time pre-tax costs"], "IR30": ["asset impairment charge of $3,710 million"], "IR33": ["approximately $11 million of pre-tax costs for restructuring"],
      "IR35": ["approximately $41 million of pre-tax costs for restructuring"]}
DEBT = {"IR17": (1.6, "Total debt at the end of the second quarter was $1.6 billion."), "IR18": (2.4, "Total debt at the end of the third quarter was $2.4 billion"),
        "IR21": (1.5, "Total debt at the end of the fourth quarter of 2007 was $1.5 billion."), "IR23": (1.5, "Total debt at the end of the first quarter was $1.5 billion."),
        "IR26": (6.0, "Total debt at the end of the second quarter was approximately $6.0 billion."), "IR28": (5.5, "Total debt at the end of the third quarter was approximately $5.5 billion"),
        "IR30": (5.1, "Total debt at the end of the fourth quarter was approximately $5.1 billion"), "IR33": (5.2, "Total debt at the end of the first quarter was approximately $5.2 billion"),
        "IR35": (4.7, "Total debt at the end of the second quarter was approximately $4.7 billion"), "IR36": (4.1, "Total debt at the end of the third quarter was approximately $4.1 billion.")}
BUY = {"IR18": "During the third quarter the company purchased approximately 21.0 million shares of stock for $1.1 billion."}
OUTLOOK = {
    "IR17": "The company’s revenues increased by 9% to $2,224.6 million",
    "IR18": "“Based on our recent order pattern, we expect fourth-quarter revenue growth in the range of 5% to 7%.",
    "IR21": "We expect slow growth in North America and Western Europe and continued brisk growth in the developing economies of Eastern Europe, Asia and Latin America.",
    "IR23": "Going forward we expect flat performance in North America, moderating growth in Western Europe and continued brisk growth in the developing economies of Eastern Europe, Asia and Latin America.",
    "IR26": "We also expect higher commodity costs as metal and energy markets remain volatile in the second half of 2008.",
    "IR28": "We expect declining performance in North America and Western Europe and continued moderate growth in the developing economies of Eastern Europe, Asia and Latin America.",
    "IR30": "“For 2009, we expect declining activity in most of our major end-markets.",
    "IR33": "We expect the most pronounced reductions to be in North America and Western Europe, especially in the first half of the year.",
    "IR35": "However, U.S. non-residential construction and European markets continue to be especially difficult.",
    "IR36": "It appears that we are bouncing along the bottom in most of our businesses,”"}
out, by = [], {}


def groups4(s, sid, n, label="Net revenues|Revenues"):
    g = {k: row(s, label, n, p) for k, p in (("clim", "^Climate Control Technologies$"), ("ind", "^Industrial Technologies$"), ("sec", "^Security Technologies$"))}
    g["trane"] = row(s, label, n, "^Air Conditioning Systems (?:&|and) Services$") if any(re.match("Air Conditioning Systems (?:&|and) Services$", norm(l)) for l in ROWS[sid][s[1]:s[2]]) else [0.0] * n
    return g


for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    s = sec(sid, r"^(?:Condensed )?Consolidated Income Statement", 0, "^Business Review")
    rev, op = row(s, "Net revenues|Revenues", 2), row(s, r"Operating income(?: \(loss\))?", 2)
    ge = row(s, "Continuing operations", 2, r"^Diluted earnings (?:\(loss\) )?per")
    sh = row(s, "Diluted", 1, "^Weighted-average|^Average number|^shares outstanding|^outstanding")[0]
    b = sec(sid, "^Business Review", 0)
    g = groups4(b, sid, 2)
    tot = row(b, "Net revenues|Revenues", 2, "^Total$")
    assert tot == rev and all(abs(sum(v[i] for v in g.values()) - rev[i]) < 0.35 for i in (0, 1)), (sid, rev, g)
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], **{f"{k}{x}_m": g[k][i] for k in ("clim", "ind", "sec") for i, x in ((0, ""), (1, "_prior"))}, "trane_m": g["trane"][0], "trane_prior_m": g["trane"][1],
           "op_m": op[0], "op_prior_m": op[1]}
    r1 = lambda x, r_: round(x / r_ * 100 + 0.0, 1)
    if sid in MARGIN:
        om = MARGIN[sid][0]
        mq = need(sid, MARGIN[sid][1])
    elif sid == "IR33":                         # the release's table: operating income as adjusted
        adj = row(sec(sid, r"^AsReported \| Adjustments \| AsAdjusted$", 0), "Operating income", 3)
        assert adj[0] == op[0] and abs(adj[2] - op[0] - 10.9) < 0.06, adj
        om, mq = r1(adj[2], rev[0]), f"operating income as adjusted ${adj[2]:.1f}M on net revenues"
    else:
        om, mq = r1(op[0], rev[0]), "as reported"
    ago = by.get(f"Q{q} {fy - 1}")
    op0 = ago["op_margin"] if ago else r1(op[1], rev[1])      # the year-ago quarter on the company's measure in that quarter's own release
    if ago:
        assert abs(ago["raw"]["rev_m"] - rev[1]) < 0.06 and abs(ago["raw"]["op_m"] - op[1]) < 0.06 and abs(ago["raw"]["clim_m"] - g["clim"][1]) < 0.06, (qn, "year-ago")
        assert ago["eps_gaap"] == ge[1], (qn, ago["eps_gaap"], ge)
    e = COEPS[sid][0] if sid in COEPS else ge[0]
    e0 = ago["eps_q"] if ago else ge[1]
    if sid in COEPS:
        need(sid, COEPS[sid][1])
    for k in IQ.get(sid, []) + [DEBT[sid][1], OUTLOOK[sid]] + ([BUY[sid]] if sid in BUY else []):
        need(sid, k)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(rev[0] / 1000), "sales_pct": pct(rev[1], rev[0]), **{f"{k}_pct": pct(g[k][1], g[k][0]) for k in ("clim", "ind", "sec")},
         "op_margin": om, "op_margin_prior": op0, "op_margin_bp": round((om - op0) * 100 + 0.0, 1), "margin_quote": mq,
         "eps_q": e, "eps_q_prior": e0, "eps_gaap": ge[0], "eps_gaap_prior": ge[1], "items_note": ITEMS[sid], "diluted_shares_m": sh,
         "debt_b": DEBT[sid][0], "debt_date": f"{QEND[q]}, {fy}", "outlook": OUTLOOK[sid], "buyback_quote": BUY.get(sid, ""),
         "next_print": f"Q{q % 4 + 1} {fy + (q == 4)} results (the next quarterly release)"}
    if sid == "IR17":
        p["outlook"] = "Revenues increased by 9%"
    if q == 4:                                   # the full year, from the same tables' second pair of columns
        yv = lambda lab, aft=None, sx=s: row(sx, lab, 4, aft)[2:]
        yr, yo = yv("Net revenues"), yv(r"Operating income(?: \(loss\))?")
        yp, yt, ye = yv(r"Earnings (?:\(loss\) )?before income taxes"), yv(r"Provision for income taxes|Benefit \(provision\) for income taxes|Provision for taxes"), yv("Continuing operations", r"^Diluted earnings (?:\(loss\) )?per")
        ys = yv("Diluted", "^Weighted-average|^Average number|^shares outstanding|^outstanding")
        yg = {k: v[2:] for k, v in groups4(b, sid, 4).items()}
        assert all(abs(sum(v[i] for v in yg.values()) - yr[i]) < 0.35 for i in (0, 1))
        ytd = [x for x in out if x["fy"] == fy]
        if len(ytd) == 3:
            assert abs(sum(x["raw"]["rev_m"] for x in ytd) + rev[0] - yr[0]) < 0.2, (qn, "quarters against the year")
        names = (("Air Conditioning Systems and Services", "trane"), ("Climate Control Technologies", "clim"), ("Industrial Technologies", "ind"), ("Security Technologies", "sec"))
        a = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ye[0], "revenue_usd_b": r4(yr[0] / 1000), "diluted_shares_m": ys[0], "sales_growth": pct(yr[1], yr[0]),
             "op_margin": round(yo[0] / yr[0] * 100, 2), "op_margin_note": f"operating income ${yo[0]:,.1f}M on net revenues of ${yr[0]:,.1f}M",
             "pretax_margin": round(yp[0] / yr[0] * 100, 2), "pretax_margin_note": f"earnings before income taxes ${yp[0]:,.1f}M on the same net revenues",
             "tax_rate": r4(abs(yt[0]) / yp[0]), "tax_note": f"${abs(yt[0]):,.1f}M on earnings before income taxes",
             "groups": [[n, yg[k][0], pct(yg[k][1], yg[k][0]) if yg[k][1] else None] for n, k in names if yg[k][0]], "groups_basis": f"FY{fy % 100:02d} net revenues by segment, $M ({sid})",
             "eps_note": f"{fy} ${ye[0]:.2f}, GAAP, from the Q4 {fy} release"}
        if sid == "IR30":                        # 2008 at the company's figures without the impairment and the other listed items
            need(sid, "Operating income for 2008, excluding adjustments for impairment, restructuring and one-time costs, totaled $1,408.0 million")
            assert abs(oi08[0] + oi08[1] - 1408.0) < 0.05
            need(sid, "adjust the full-year tax rate down to 16.4%")
            ptx = row(sec("IR30", r"^For the year ended December 31, 2008$", 0), "Total pretax adjustments", 1)[0]
            apt = round(yp[0] + ptx, 1)
            a.update(eps_normalized=a08[2], diluted_shares_m=w08[2], op_margin=round(1408.0 / yr[0] * 100, 2),
                     op_margin_note=f"operating income of $1,408.0M without the impairment, restructuring and one-time costs, on net revenues of ${yr[0]:,.1f}M",
                     pretax_margin=round(apt / yr[0] * 100, 2), pretax_margin_note=f"a loss of ${-yp[0]:,.1f}M before income taxes plus the ${ptx:,.1f}M of items the release lists",
                     tax_rate=0.164, tax_note="the full-year rate the release states without the items",
                     eps_note="2008 $3.34, the company's figure without the impairment of goodwill and intangible assets, the costs of the Trane purchase and restructuring ($(8.54) with them), from the Q4 2008 release")
        p["fy_actual"] = a
        if sid == "IR21":
            p["restates"] = {"2006": {"eps_normalized": ye[1], "revenue_usd_b": r4(yr[1] / 1000), "diluted_shares_m": ys[1]}}
            p["restates_note"] = f"2006 ${ye[1]:.2f} as the Q4 2007 release restates it for the businesses sold in 2007"
    by[qn] = p
    out.append(p)

# ── guides: each field from its own sentence; every EPS guide is for continuing operations without the items it names ──
G = [
    dict(fy=2007, source="IR18", doc="Q3 2007 release", eps_guide=[2.66, 2.69], eps_note="continuing operations; the total with the businesses then being sold, $3.55-3.60, is display only",
         q=dict(quarter="Q4 2007", growth=[5, 7], basis="as stated"),
         quotes=["For full-year 2007, earnings from continuing operations are expected to be $2.66 to $2.69 per share", "we expect fourth-quarter revenue growth in the range of 5% to 7%"]),
    dict(fy=2008, source="IR21", doc="Q4 2007 release", eps_guide=[3.80, 3.90], eps_note="continuing operations with Trane from an assumed closing on May 31, 2008, without one-time charges",
         q=dict(quarter="Q1 2008", growth=[6, 7], basis="as stated, before Trane"), fy_growth=[6, 7], fy_growth_note="before Trane", op_margin_step_bp=[100, 150], op_margin_scope="the company before Trane",
         quotes=["full year 2008 earnings from continuing operations are forecast to be $3.80 to $3.90 per share", "we expect Ingersoll Rand’s first-quarter 2008 revenue growth of 6% to 7% compared with 2007",
                 "we anticipate revenue growth of approximately 6% to 7% for 2008, with 2% related to currency", "Operating margins are expected to increase by 1.0 to 1.5 percentage points in 2008"]),
    dict(fy=2008, source="IR23", doc="Q1 2008 release", eps_guide=[3.80, 3.90], eps_note="continuing operations with Trane from an assumed closing on May 31, 2008, without one-time charges",
         q=dict(quarter="Q2 2008", growth=[5, 6], basis="as stated, before Trane"), fy_growth=[5, 6], fy_growth_note="before Trane", op_margin_step_bp=[100, 150], op_margin_scope="the company before Trane",
         quotes=["Ingersoll Rand’s full year 2008 earnings from continuing operations are forecast to be $3.80 to $3.90 per share", "Ingersoll Rand’s stand alone second-quarter 2008 revenue growth of 5% to 6% compared with 2007",
                 "we anticipate revenue growth of approximately 5% to 6% for full year 2008, including 2% related to currency", "Operating margins are expected to increase in the range of 1.0 to 1.5 percentage points in 2008"]),
    dict(fy=2008, source="IR25", doc="Q1 2008 slides, from the closing of the Trane purchase", also=["IR24"], fy_revenue_b=[14.0, 14.0], trane_revenue_b=4.7, op_margin_guide=[12.5, 13.0], op_margin_scope="the company with Trane, without one-time items",
         quotes=["Effective June 5, 2008, Indian Merger Sub, Inc."]),
    dict(fy=2008, source="IR26", doc="Q2 2008 release", eps_guide=[3.80, 3.90], eps_note="continuing operations, without the one-time charges of the Trane purchase",
         fy_growth=[4, 5], fy_growth_note="stated for the company without Trane, and pro forma for Trane",
         quotes=["Ingersoll Rand’s full year 2008 earnings from continuing operations are forecast to be $3.80 to $3.90 per share", "We anticipate revenue growth of approximately 4% to 5% for full year 2008, excluding ACSS.",
                 "Air Conditioning Systems and Services revenues are projected to increase on a pro forma basis by 4% to 5% for 2008", "we expect total revenues in the third quarter of 2008 to be in the range of $4.4 to $4.5 billion"]),
    dict(fy=2008, source="IR27", doc="8-K of October 14, 2008", eps_guide=[3.35, 3.55], eps_note="continuing operations, without the costs of the Trane purchase and restructuring",
         quotes=["Full-year adjusted EPS from continuing operations are preliminarily projected to be in the range of $3.35 to $3.55 per share, before restructuring"]),
    dict(fy=2008, source="IR28", doc="Q3 2008 release", eps_guide=[3.35, 3.55], eps_note="continuing operations, without the costs of the Trane purchase and restructuring",
         q=dict(quarter="Q4 2008", growth=[0, 0], basis="pro forma for Trane"),
         quotes=["Ingersoll Rand’s full-year 2008 earnings from continuing operations are forecast to be $3.35 to $3.55 per share.", "we expect flat year-over-year proforma revenues for the fourth quarter of 2008 resulting in sales of approximately $4.1 billion"]),
    dict(fy=2008, source="IR29", doc="8-K of December 18, 2008", eps_guide=[3.00, 3.10], eps_note="continuing operations, without the costs of the Trane purchase and restructuring",
         q=dict(quarter="Q4 2008", growth=[-11, -11], basis="pro forma for Trane"),
         quotes=["Full-year adjusted EPS from continuing operations are preliminarily projected to be in the range of $3.00 to $3.10 per share", "Projected fourth-quarter proforma revenues are expected to decrease by 11% compared with 2007, to $3.7 billion"]),
    dict(fy=2009, source="IR30", doc="Q4 2008 release", eps_guide=[1.85, 2.25], eps_note="continuing operations, without restructuring",
         q=dict(quarter="Q1 2009", growth=[-17, -17], basis="pro forma for Trane"), fy_growth=[-9, -8], fy_growth_note="pro forma for Trane",
         quotes=["Full-year 2009 EPS from continuing operations is expected to be in the range of $1.85 to $2.25", "down approximately 17% on a proforma basis compared with the first quarter of 2008",
                 "we expect proforma revenues for the full-year 2009 to decline by 6% to 7% in real terms and down 8% to 9% including the impact of currency"]),
    dict(fy=2009, source="IR32", doc="8-K of March 30, 2009", eps_guide=[1.40, 1.40], eps_note="continuing operations: approximately $0.45 below the bottom end of the previous $1.85-2.25, if business conditions continue",
         q=dict(quarter="Q1 2009", growth=[-27, -25], basis="pro forma for Trane"), fy_growth=[-17, -17], fy_growth_note="pro forma for Trane", fy_revenue_b=[13.6, 13.6],
         quotes=["Earnings per share from continuing operations would be approximately $0.45 below the bottom end of the previous guidance range of $1.85 to $2.25 per share.",
                 "a decrease of approximately 25% to 27% compared with proforma 2008 results of $3.9 billion", "Revenues would be in the range of $13.6 billion, down approximately 17% from 2008 on a proforma basis"]),
    dict(fy=2009, source="IR33", doc="Q1 2009 release", eps_guide=[1.40, 1.90], eps_note="continuing operations, without restructuring",
         q=dict(quarter="Q2 2009", growth=[-23, -18], basis="pro forma for Trane"), fy_growth=[-19, -14], fy_growth_note="pro forma for Trane",
         quotes=["Full-year 2009 EPS from continuing operations is expected to be in the range of $1.40 to $1.90", "which is down by approximately 18% to 23% on a pro forma basis compared with the second quarter of 2008",
                 "we expect pro forma revenues for full-year 2009 to decline by 14% to 19% including 3 to 4 points of negative currency impact"]),
    dict(fy=2009, source="IR35", doc="Q2 2009 release", eps_guide=[1.50, 1.80], eps_note="continuing operations, without restructuring",
         q=dict(quarter="Q3 2009", growth=[-19, -14], basis="as stated"), fy_growth=[-19, -16], fy_growth_note="pro forma for Trane", fy_revenue_b=[13.3, 13.7],
         quotes=["“Full-year 2009 EPS from continuing operations is expected to be in the range of $1.50 to $1.80", "which is down by approximately 14% to 19% compared with the third quarter of 2008",
                 "pro forma revenues for full-year 2009 in the range of $13.3 to $13.7 billion, or a year-over-year decline of 16% to 19% including 2 to 3 points of negative currency impact"]),
    dict(fy=2009, source="IR36", doc="Q3 2009 release", eps_guide=[1.60, 1.70], eps_note="continuing operations, without restructuring",
         q=dict(quarter="Q4 2009", growth=[-13, -7], basis="as stated"), fy_growth=[-20, -19], fy_growth_note="against pro forma 2008", fy_revenue_b=[13.1, 13.3],
         quotes=["“Full-year 2009 EPS from continuing operations is expected to be in the range of $1.60 to $1.70", "is down by approximately 7% to 13% compared with the fourth quarter of 2008",
                 "revenues for full-year 2009 in the range of $13.1 to $13.3 billion, or a decline of 19% to 20%"]),
]
slide = TXT[load("IR24")]                         # the slide's text runs on in one row: one string holds the forecast table
SL0 = "FY 2008 Trane Revenue $700 $4,700 Segment Margin, excluding one-time items 13.5%-14.0% 11%-12%"
need("IR24", SL0)
SL = '"New" Ingersoll Rand Total Revenue $3,100 $14,000 Segment Margin 13.5%-14.0% 13%-14% Unallocated Corporate Expense (45)-(50) (150) Operating Margin, excl. one-time items 12.0%-12.5% 12.5%-13.0%'
need("IR24", SL)
GUIDES = []
for g in G:
    if g["source"] == "IR25":
        g["also_quotes"] = {"IR24": [SL0, SL]}
    qs = [need(g["source"], x) for x in g["quotes"]]
    GUIDES.append({"fy": g["fy"], "published": pub(g["source"]), "source": g["source"], "also_sources": g.get("also", []), "doc": g["doc"], "quotes": qs, "also_quotes": g.get("also_quotes", {}),
                   "eps_guide": g.get("eps_guide"), "eps_note": g.get("eps_note"), "q_guide": g.get("q"), "fy_growth": g.get("fy_growth"), "fy_growth_note": g.get("fy_growth_note"),
                   "fy_revenue_b": g.get("fy_revenue_b"), "trane_revenue_b": g.get("trane_revenue_b"), "op_margin_step_bp": g.get("op_margin_step_bp"), "op_margin_guide": g.get("op_margin_guide"), "op_margin_scope": g.get("op_margin_scope")})
assert all(pub(a) <= g["published"] for g in GUIDES for a in g["also_sources"])

# ── dividends ──
row(sec("IR19", "."), "Dividends per common share", 4)
DIV = [{"published": pub("IR19"), "source": "IR19", "quarterly": 0.18, "note": "$0.18 a quarter (the Q3 2007 10-Q's statement of income)"},
       {"published": pub("IR32"), "source": "IR32", "quarterly": 0.07, "quote": need("IR32", "a reduction in the quarterly common stock dividend to $0.07 per share from $0.18 per share, effective with the September 2009 dividend payment"),
        "note": "$0.07 a quarter, cut from $0.18, effective with the September 2009 payment"}]

# ── names ──
NAMES = [{"published": "1990-01-01", "source": None, "company": "Ingersoll-Rand Company Limited", "symbol": "IR", "exchange": "NYSE"},
         {"published": pub("IR34"), "source": "IR34", "company": "Ingersoll-Rand plc", "symbol": "IR", "exchange": "NYSE",
          "quote": need("IR34", "will begin trading under the symbol “IR,”")}]

# ── vintages ──
CYC = {"IR16": "we have transformed our product portfolio by divesting cyclical, low-growth, and asset-intensive businesses over the last few years",
       "IR22": "we transformed our enterprise portfolio by divesting cyclical, low-growth and asset-intensive businesses",
       "IR31": "we transformed our enterprise portfolio by divesting cyclical, low-growth and asset-intensive businesses"}
BIZ = {"IR16": "is a leading innovation and solutions provider with strong brands and leading positions within its markets.",
       "IR22": "is a leading innovation and solutions provider with strong brands and leading positions within our markets.",
       "IR31": "is a diversified, global company that provides products, services and solutions to enhance the quality and comfort of air in homes and buildings"}
ECO = "our operations are affected by worldwide, regional and industry-specific economic factors, as well as political factors, wherever we operate or do business"
VINT = []


def vintage(sid, last, chain, over, extra):
    eps, rev, sh, de, ds, srcs = history(last, chain, over)
    doc = {"IR20": "FY2006 Form 10-K, with 2004-2006 as the 8-K of December 4, 2007 publishes them"}.get(sid, SRC[sid][4])
    k = "IR16" if sid == "IR20" else sid
    why = (f"DURABLE: the {SRC[k][4]} says '{need(k, CYC[k])}', of the businesses the company has sold, and calls none of those it keeps cyclical; the business '{need(k, BIZ[k]).rstrip('.')}'; "
           f"and '{need(k, ECO)}'")
    VINT.append({"published": pub(sid), "doc": doc, "sources": sorted({sid, k, *srcs}, key=lambda s: int(s[2:]), reverse=True), "fy_label": f"FY{last % 100:02d}", "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh,
                 "eps_detail": de, "shares_detail": ds, "why": why, "one_off_test": ONE_OFF, **extra})


SPL = "figures printed before the 2-for-1 split of 2005 are halved"
s6 = sec("IR18", r"^Climate Control Technologies$", 1)           # the release's table of 2006 by quarter and for the year, without the businesses sold
q6 = {k: row(s6, "Net revenues", 5, None if k == "clim" else p) for k, p in (("clim", None), ("ind", "^Industrial Technologies$"), ("sec", "^Security Technologies$"))}
assert abs(sum(v[4] for v in q6.values()) - PF[2006]["rev"]) < 0.05
sg = sec("IR16", SEGH, -1)
c5, s5 = row(sg, "Revenues", 3, SEGN["clim"]), row(sg, "Revenues", 3, SEGN["sec"])
assert c5[0] == q6["clim"][4] and s5[0] == q6["sec"][4]
i5 = round(PF[2005]["rev"] - c5[1] - s5[1], 1)                    # Industrial Technologies in 2005 with the golf car business: the rest of the total
need("IR15", "two-for-one stock split")
PFB = "without the businesses sold in 2007, from the 8-K of December 4, 2007"
p6, p5 = PF[2006], PF[2005]
vintage("IR20", 2006, ["IR16", "IR15", "IR13", "IR11", "IR9", "IR6"], {y: ("IR20", PF[y]["eps"], PF[y]["rev"], PF[y]["sh"], PFB) for y in PF}, dict(
    normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: 2004-2006 without the businesses sold in 2007 (the 8-K of December 4, 2007), "
                   f"2003 and before with them; {SPL}"),
    prev_fy_sales_growth=pct(p5["rev"], p6["rev"]), prev_fy_op_margin=round(p6["oi"] / p6["rev"] * 100, 2), prev_fy_op_margin_note=f"operating income ${p6['oi']:,.1f}M on net revenues of ${p6['rev']:,.1f}M, {PFB}",
    prev_fy_pretax_margin=round(p6["pt"] / p6["rev"] * 100, 2), prev_fy_pretax_margin_note=f"earnings before income taxes ${p6['pt']:,.1f}M on the same net revenues",
    tax_rate=r4(p6["tx"] / p6["pt"]), tax_note=f"${p6['tx']:,.1f}M on earnings before income taxes (IR20)",
    groups=[["Climate Control Technologies", c5[0], pct(c5[1], c5[0])], ["Industrial Technologies", q6["ind"][4], pct(i5, q6["ind"][4])], ["Security Technologies", s5[0], pct(s5[1], s5[0])]],
    groups_basis="FY06 net revenues by segment, $M, without the businesses sold (IR18; 2005 from IR16 and IR20)", business_line="climate control, industrial and security technologies"))


def tenk_extra(sid, last, line):
    s = sec(sid, r"^Net (?:revenues|sales) \| ", 0)
    a = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"Basic earnings \(?.*per common share", norm(l)) and i > s[1] + 200)
    st = (sid, a - 40, a + 5)
    r_, o_, p_, t_ = row(st, "Net revenues", 3), row(st, r"Operating income(?: \(loss\))?", 3), row(st, r"Earnings (?:\(loss\) )?before income taxes", 3), row(st, r"(?:Provision|Benefit \(provision\)|\(?Provision\)? benefit|Provision \(benefit\)|Benefit) (?:\(provision\) )?for income taxes", 3)
    assert r_[0] == FIVE[sid][last]["rev"]
    seg = {}
    ss = sec(sid, SEGH, -1)
    names = (["Air Conditioning Systems and Services"] if last == 2008 else []) + ["Climate Control Technologies", "Industrial Technologies", "Security Technologies"]
    for n in names:
        v = row(ss, "Net revenues|Revenues", 2 if n != names[0] or last != 2008 else 1, f"^{n}$")
        seg[n] = v if len(v) == 2 else v + [0.0]
    if last == 2008:
        seg[names[0]][1] = 0.0
    assert abs(sum(v[0] for v in seg.values()) - r_[0]) < 0.2 and abs(sum(v[1] for v in seg.values()) - r_[1]) < 0.2, seg
    return dict(prev_fy_sales_growth=pct(r_[1], r_[0]), prev_fy_op_margin=round(o_[0] / r_[0] * 100, 2), prev_fy_op_margin_note=f"operating income ${o_[0]:,.1f}M on net revenues of ${r_[0]:,.1f}M",
                prev_fy_pretax_margin=round(p_[0] / r_[0] * 100, 2), prev_fy_pretax_margin_note=f"earnings before income taxes ${p_[0]:,.1f}M on the same net revenues",
                tax_rate=r4(abs(t_[0] / p_[0])), tax_note=f"${abs(t_[0]):,.1f}M on earnings before income taxes ({sid})",
                groups=[[n, v[0], pct(v[1], v[0]) if v[1] else None] for n, v in seg.items()], groups_basis=f"FY{last % 100:02d} net revenues by segment, $M ({sid})", business_line=line)


vintage("IR22", 2007, CHAIN[1:], {}, dict(
    normalization=f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: 2003-2007 without the businesses sold in 2007, 2002 and before with them; {SPL}",
    **tenk_extra("IR22", 2007, "climate control, industrial and security technologies")))
q8 = next(p for p in out if p["quarter"] == "Q4 2008")["fy_actual"]
x8 = tenk_extra("IR31", 2008, "air conditioning, climate control, industrial and security technologies")
x8.update({"prev_fy_" + k: q8[k] for k in ("op_margin", "op_margin_note", "pretax_margin", "pretax_margin_note")}, tax_rate=q8["tax_rate"], tax_note=q8["tax_note"] + " (IR30)")
vintage("IR31", 2008, CHAIN, {2008: ("IR30", 3.34, FIVE["IR31"][2008]["rev"], 303.7, "the company's figure without the impairment, the costs of the Trane purchase and restructuring")}, dict(
    normalization=("GAAP diluted EPS from continuing operations, each year from the latest filing that reports it, but 2008 is the company's own $3.34 without the impairment, the costs of the Trane purchase and "
                   f"restructuring ($(8.54) with them); 2003-2008 without the businesses sold in 2007, 2002 and before with them; {SPL}"), **x8))
for p in out:                                     # a Q4 release's year is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        assert v["revenue_usd_b"][y] == a["revenue_usd_b"] and v["eps_normalized"][y] == a["eps_normalized"] and v["diluted_shares_m"][y] == a["diluted_shares_m"], (y, v["diluted_shares_m"][y], a)
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], (y, v["groups"], a["groups"], v["tax_rate"], a["tax_rate"])
r06 = by["Q4 2007"]["restates"]["2006"]
assert all(VINT[1][k]["2006"] == r06[k] for k in r06), "2006 restated: release against 10-K"

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's on the basis after the 2005 split ──
Q_ = [("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31")]
NQ = ["First quarter", "Second quarter", "Third quarter", "Fourth quarter"]
pc, off_ = 0, []
for sid, y, nth in (("IR31", 2008, 0), ("IR31", 2007, 1), ("IR22", 2006, 1), ("IR16", 2005, 1), ("IR13", 2004, 0), ("IR13", 2003, 1), ("IR9", 2002, 0), ("IR9", 2001, 1)):
    hl = (2, 2) if y in (2005, 2006) else (0, 1)   # the FY2006 and FY2007 10-Ks print the highs and lows of closing prices for these years
    load(sid)
    ls = [l for l in ROWS[sid] if re.match(r"(?:First|Second|Third|Fourth) quarter \| \$? ?\d\d\.\d\d \| \$? ?\d\d\.\d\d \|", norm(l))]
    for i, (a, b) in enumerate(Q_):
        l = [x for x in ls if norm(x).startswith(NQ[i])][nth]
        need(sid, l)
        hi, lo = [num(norm(c)) for c in l.split(" | ")[1:3]]
        ds_ = [d for d in DAYS if f"{y}-{a}" <= d <= f"{y}-{b}"]
        for v, w in ((hi / f_(sid), max(PX[d][hl[0]] for d in ds_)), (lo / f_(sid), min(PX[d][hl[1]] for d in ds_))):
            pc += 1
            if abs(v / w - 1) > 0.012:
                off_.append((y, i + 1, round(v, 2), round(w, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

facts = {
    "_doc": "Dated facts for the TT retrospectives (Ingersoll-Rand, NYSE: IR). Generated by retro/generators/tt/gen_tt.py from the filings: do not edit by hand (retro/README.md, 'TT').",
    "ticker": "TT", "company": "Ingersoll-Rand Company Limited", "sources": SOURCES, "rule_t": RT, "history_vintages": VINT, "prints": out, "guides": GUIDES, "dividends": DIV,
    "company_names": NAMES, "events": [], "splits": [{"effective": SPLIT, "ratio": 2, "source": "IR15", "published": pub("IR15"), "note": "applied in the generator to every figure printed before it"}],
    "price_basis": ("Yahoo's series is adjusted for the 2-for-1 split of 2005-09-02, before every date built, and for two factors after every date built; the builder undoes the later two, so a close from 2005-09-02 "
                    "is the price as traded")}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
