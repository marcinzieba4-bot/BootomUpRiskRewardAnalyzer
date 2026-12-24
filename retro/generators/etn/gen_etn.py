#!/usr/bin/env python3
"""
Generate retro/facts/ETN.json (Eaton Corporation, NYSE: ETN, CIK 31277) from the company's SEC filings (retro/README.md, "ETN").

    python3 retro/tools/edgar.py index 31277 DIR
    python3 retro/tools/edgar.py fetch 31277 DIR --from 1999-05-01 --to 2006-12-31 --forms 10-K 10-K405 10-K405/A 10-K/A
    python3 retro/tools/edgar.py fetch 31277 DIR --from 2000-12-11 --to 2000-12-11 --forms 8-K
    python3 retro/tools/edgar.py fetch 31277 DIR --from 2007-01-01 --to 2009-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
    python3 -I retro/generators/etn/gen_etn.py DIR          # -> retro/facts/ETN.json, DIR/checklist_etn.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_etn.json

Every figure is read from its own labelled row of its own filing (row() in converted HTML, trow() in plain text), and every quotation is asserted
word for word. The generator asserts: each statement's lines add to pre-tax income; the segments add to net sales; each year-ago quarter equals
that quarter's own release; the quarters add to the year; the ten-year summary agrees with the statements of the same 10-K; each full year agrees
between the release and the 10-K that follows; and the quarterly high and low prices of the 10-Ks equal Yahoo's on the basis of the day.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002.

Extending: append the later filings to SRC, PRINTS, GUIDES and TEN_K and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "ETN.json")
DIR = sys.argv[1]
ET_ = ZoneInfo("America/New_York")
SPLIT, SPIN, SPIN_RATIO = "2004-02-24", "2001-01-02", (10000, 8677)     # the 2-for-1 split; the first day without Axcelis and the factor Yahoo books for it
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "ET1": ("0000031277-99-000013", "tenk", "FY1998 Form 10-K405/A", "rule T's FY1997 operating margin change"),
    "ET2": ("0000031277-00-000004", "tenk", "FY1999 Form 10-K", "rule T's FY1998 operating margin change"),
    "ET3": ("0000950128-00-001407", "eightk", "Axcelis spin-off (8-K)", "the Axcelis shares distributed in December 2000"),
    "ET4": ("0000950152-01-500132", "tenk", "FY2000 Form 10-K405", "rule T's FY1999 operating margin change"),
    "ET5": ("0001157523-02-000152", "tenk", "FY2001 Form 10-K", "the unusual items of 1997-2001; rule T's FY2000 operating margin change and FY2001 sales growth"),
    "ET6": ("0001157523-03-000720", "tenk", "FY2002 Form 10-K", "the unusual items of 2002; rule T's FY2001 operating margin change and FY2002 sales growth"),
    "ET7": ("0000950152-04-001889", "tenk", "FY2003 Form 10-K", "rule T's FY2002 operating margin change and FY2003 organic growth"),
    "ET8": ("0000950152-05-002013", "tenk", "FY2004 Form 10-K", "integration charges of 2003-2004; rule T's FY2003 operating margin change and FY2004 organic growth"),
    "ET9": ("0000950152-06-001969", "tenk", "FY2005 Form 10-K", "rule T's FY1997 sales, EPS and pre-tax margin changes, FY2004 operating margin change and FY2005 organic growth"),
    "ET10": ("0001157523-07-000450", "eightk", "Q4 and full-year 2006 results (8-K)", "the FY2007 guide and the $.43 dividend"),
    "ET11": ("0000950152-07-001629", "tenk", "FY2006 Form 10-K", "the FY2006 history vintage: 1997-2006; the business and risk sentences; the FY2007 outlook"),
    "ET12": ("0001157523-07-003572", "eightk", "Q1 2007 results (8-K)", "the FY2007 end-market outlook"),
    "ET13": ("0001157523-07-006854", "eightk", "Q2 2007 results (8-K)", "the Q2 FY2007 print"),
    "ET14": ("0001157523-07-009814", "eightk", "Q3 2007 results (8-K)", "the Q3 FY2007 print and the FY2007 guide"),
    "ET15": ("0000950152-07-009821", "eightk", "Moeller purchase agreement (8-K)", "the agreed purchase of The Moeller Group (display only)"),
    "ET16": ("0001157523-08-000410", "eightk", "Q4 and full-year 2007 results (8-K)", "the Q4 FY2007 print, the FY2007 figures, FY2006 on the same basis, the FY2008 guide and the $.50 dividend"),
    "ET17": ("0000950152-08-001530", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage: 1998-2007; the business and risk sentences; the FY2008 outlook"),
    "ET18": ("0000950152-08-002621", "eightk", "Moeller purchase completed (8-K)", "the completion of the Moeller purchase"),
    "ET19": ("0001157523-08-002873", "eightk", "Q1 2008 results (8-K)", "the Q1 FY2008 print and the FY2008 guide"),
    "ET20": ("0001157523-08-005506", "eightk", "Q2 2008 results (8-K)", "the Q2 FY2008 print and the FY2008 guide"),
    "ET21": ("0001157523-08-008104", "eightk", "Q3 2008 results (8-K)", "the Q3 FY2008 print, the FY2008 guide and the fourth-quarter end-market outlook"),
    "ET22": ("0000950152-08-010301", "eightk", "revised fourth-quarter guidance (8-K)", "the FY2008 guide and the fourth-quarter end-market outlook, both lowered"),
    "ET23": ("0001157523-09-000452", "eightk", "Q4 and full-year 2008 results (8-K)", "the Q4 FY2008 print, the FY2008 figures and the FY2009 guide"),
    "ET24": ("0000950152-09-001947", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage: 1999-2008; the business and risk sentences; the FY2009 outlook"),
    "ET25": ("0001157523-09-002746", "eightk", "Q1 2009 results (8-K)", "the Q1 FY2009 print and the FY2009 guide"),
    "ET26": ("0001157523-09-004927", "eightk", "Q2 2009 results (8-K)", "the Q2 FY2009 print and the FY2009 guide"),
    "ET27": ("0001157523-09-006962", "eightk", "Q3 2009 results (8-K)", "the Q3 FY2009 print and the FY2009 guide"),
}
MAIN = {"ET15", "ET18"}            # the 8-K's own document, not its exhibit
FILE, TXT, ROWS, CHECK, NATIVE = {}, {}, {}, {}, {}


def load(doc):
    """The filing's main document (an earnings 8-K's release): its own plain text where it has one, else the converted HTML."""
    if doc not in TXT:
        acc, folder = SRC[doc][:2]
        pats = ["10-K*__*"] if folder == "tenk" else ["8-K__*"] if doc in MAIN else ["EX-99*__*"]
        fs = [f for p in pats for f in glob.glob(os.path.join(DIR, folder, acc, p)) if not f.endswith(".htm")]
        nat = [f for f in fs if not f.endswith(".rows.txt")]
        fs = nat or fs
        assert len(fs) == 1, (doc, fs)
        t = open(fs[0], encoding="utf-8", errors="replace").read()
        FILE[doc], TXT[doc], ROWS[doc], NATIVE[doc] = fs[0], norm(t), t.splitlines(), bool(nat)
    return doc


def need(doc, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(doc)
    assert norm(s) in TXT[doc], (doc, "not in the filing", s)
    c = CHECK.setdefault(FILE[doc], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = re.sub(r"[$%,\s]", "", c)
    if c in ("-", "–", "—", "−"):
        return 0.0
    return -float(c.strip("()")) if c.startswith("(") else float(c)


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—", "−")
NUMS = re.compile(r"\(\s*[\d,]*\.?\d+\s*\)|(?<![\w.])[\d,]*\.\d+|(?<![\w.])\d[\d,]*")


def sec(doc, start, nth=0):
    """The rows from the nth one matching 'start' (ignoring case)."""
    load(doc)
    hits = [i for i, l in enumerate(ROWS[doc]) if re.search(start, norm(l), re.I)]
    assert len(hits) > nth or nth < 0, (doc, start, len(hits))
    return doc, hits[nth]


def get(s, label, n, after=None, span=150):
    """The first n numbers of the first line in the section whose label matches, after the line matching 'after'."""
    doc, a = s
    on = after is None
    for line in ROWS[doc][a:a + span]:
        if not on:
            on = re.search(after, norm(line), re.I) is not None
            continue
        if NATIVE[doc]:
            m_ = re.match(rf"\s*(?:{label})(?=[\s$.(])", line, re.I)
            v = NUMS.findall(line[m_.end():]) if m_ else []
        else:
            r = [norm(c) for c in line.split(" | ")]
            v = [c for c in r[1:] if is_num(c)] if re.fullmatch(label, r[0], re.I) else []
        if len(v) >= n:
            need(doc, line)
            return [num(x) for x in v[:n]]
    raise SystemExit(f"{doc}: no line {label!r} with {n} numbers after {after!r}")


def prices():
    c = retro_tool.chart("ETN")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): (v["numerator"], v["denominator"]) for v in c["events"]["splits"].values()}
    assert sp[SPLIT] == (2, 1) and sp[SPIN] == SPIN_RATIO and not [d for d in sp if SPLIT < d < "2010-01-01" or SPIN < d < SPLIT], sp
    f = {d: retro_tool.split_factor(c, d) for d in (day(t) for t in c["timestamp"])}          # to the price as traded on the day
    return {day(t): tuple(x * f[day(t)] for x in (q["high"][i], q["low"][i], q["close"][i])) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):          # before May 2002 EDGAR gives the filing date only
        day, how = r[0], "EDGAR filing date (no acceptance time before May 2002)"
    else:
        t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET_)
        day, how = t.date().isoformat(), f"accepted {t:%Y-%m-%d %H:%M} ET"
        if t.hour >= 16:
            day = min(d for d in DAYS if d > day)
            how += ", after the close: counted from the next trading day"
        else:
            how += ", before the open" if (t.hour, t.minute) < (9, 30) else ", before the close"
            assert day in PX, (sid, day, "not a trading day")
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Eaton Corporation, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/31277/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/31277/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
r4 = lambda v: round(v, 4)
money = lambda v: f"{v:.2f}"
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
m = lambda x, s: x / s * 100

# ── the ten-year summaries of the 10-Ks: net sales, pre-tax income, diluted EPS and shares, continuing operations ──
TEN = {}
TEN_K = {"ET9": 2005, "ET11": 2006, "ET17": 2007, "ET24": 2008}
for sid, last in TEN_K.items():
    s = sec(sid, r"TEN-YEAR CONSOLIDATED FINANCIAL SUMMARY$", -1)
    head = next(l for l in ROWS[sid][s[1]:s[1] + 8] if "Millions except" in l)
    ys = [last - i for i in range(10)]
    assert [int(x) for x in re.findall(r"\b(?:19|20)\d\d\b", head)] == ys, (sid, head)
    sales, pt, inc = get(s, "Net sales", 10), get(s, "Income before income taxes", 10), get(s, "Income after income taxes", 10)
    eps = get(s, "Continuing operations", 10, r"^(?:Net income per Common Share(?: assuming dilution| assuming)?|assuming dilution)$")
    sh = get(s, "outstanding assuming dilution", 10)
    TEN[sid] = {y: dict(sales=sales[i], pt=pt[i], inc=inc[i], eps=eps[i], sh=sh[i]) for i, y in enumerate(ys)}
ORDER = ["ET24", "ET17", "ET11", "ET9"]

# ── one-off test (the AAPL FY2002 rule and its mirror) ──
# the company's 'operating earnings' leave out charges to integrate acquired businesses, booked in every year read, so they are not a figure without
# one-offs only: every year stays at net income from continuing operations. The unusual items after tax, against that income:
s = sec("ET5", r"^A reconciliation of income from continuing operations to operating earnings of$", 1)
inc_, unu = get(s, "Income from continuing operations", 6), get(s, "Unusual charges", 6)
ope = get(s, "operations", 6, r"^Operating earnings from continuing$")
ONE_OFF = {str(2001 - i): {"source": "ET5", "item_m": round(inc_[i] - ope[i], 1), "income_m": inc_[i], "charges_m": -unu[i], "note": "unusual charges net of gains on sales of businesses and assets"} for i in range(5)}
assert ONE_OFF["1999"]["item_m"] == 178 and ONE_OFF["2001"]["item_m"] == -64
need("ET6", "Before unusual items in both years, operating earnings were $315 in 2002 ($4.40 per share), up 35% from $233 in 2001 ($3.30 per share).")
ONE_OFF["2002"] = {"source": "ET6", "item_m": 281.0 - 315, "income_m": 281.0, "note": "unusual charges net of gains on sales of businesses"}
CH = {}
for sid, last in (("ET8", 2004), ("ET11", 2006), ("ET17", 2007), ("ET24", 2008)):
    ch = get(sec(sid, r"^After-tax charges ", 0), "After-tax charges", 3)
    for i in range(3):
        if last - i > 2002:
            CH.setdefault(last - i, (sid, ch[i]))
for y, (sid, c) in CH.items():
    ONE_OFF[str(y)] = {"source": sid, "item_m": -c, "income_m": TEN[next(k for k in ORDER[::-1] if y in TEN[k] and TEN_K[k] >= 2006)][y]["inc"], "note": "acquisition integration and restructuring charges"}
for y, x in ONE_OFF.items():
    assert 0.5 < x["income_m"] / (x["income_m"] - x["item_m"]) < 2, (y, x)

# ── the statements of income: net sales less cost of products sold, selling and administrative, and research and development ──
STM = {}
for sid, last in (("ET1", 1998), ("ET2", 1999), ("ET4", 2000), ("ET5", 2001), ("ET6", 2002), ("ET7", 2003), ("ET8", 2004), ("ET9", 2005), ("ET11", 2006), ("ET17", 2007), ("ET24", 2008)):
    load(sid)
    i0 = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"\s*Costs? of products sold[\s.]+\$?\s*\d", l))
    s = (sid, i0 - 8)
    g = lambda lab, after=None: get(s, lab, 3, after, 30)
    s0, c0, g0, d0 = g("Net sales"), g("Costs? of products sold"), g(r"Selling & administrative(?: expense)?"), g(r"Research & development(?: expense)?")
    ip = [0.0, 85.0, 0.0] if sid == "ET1" else [0.0, 0.0, 85.0] if sid == "ET2" else [0.0] * 3        # 1997: purchased in-process research and development
    if any(ip):
        line = next(l for l in ROWS[sid][i0:i0 + 6] if "Purchased in-process" in l)
        assert num(NUMS.findall(line)[0]) == 85, line
        need(sid, line)
    if last <= 2002:                       # these statements print the total and income from operations
        op = g("Income from operations")
        assert all(abs(s0[i] - c0[i] - g0[i] - d0[i] - ip[i] - op[i]) <= 1 for i in range(3)), (sid, op)
    STM[sid] = {last - i: (s0[i], round(s0[i] - c0[i] - g0[i] - d0[i] - ip[i], 1)) for i in range(3)}
    if sid in TEN:
        assert all(STM[sid][y][0] == TEN[sid][y]["sales"] for y in STM[sid]), (sid, "the statement against the ten-year summary")

# ── rule T: annual changes FY1997-FY2006, each from the latest 10-K public on 2008-01-04 that reports both years ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("organic", 1), ("eps", 1), ("sales", 1), ("op_margin", 10), ("pt_margin", 10))}
ORG = {2001: ("ET5", "Worldwide net sales of continuing operations were $7,299 in 2001, which declined about 10% from 2000 excluding the impact on sales of the divestiture of the Vehicle Switch/Electronics Division in 2001.", -10),
       2002: ("ET7", "Despite the market conditions, sales increased by 1%, after excluding the impact of the divestitures of the Navy Controls business in third quarter 2002 and the Vehicle Switch/ Electronics Division (VS/ED) in first quarter 2001.", 1),
       2003: ("ET8", "Sales growth of 12% in 2003 consisted of 6% from recent business acquisitions, net of the effect of the sale of Navy Controls in July 2002, 3% from higher foreign exchange rates, and 3% from organic growth.", 3),
       2004: ("ET9", None, 12), 2005: ("ET11", None, 7),
       2006: ("ET11", "Sales growth of 12% in 2006 consisted of 6% from organic growth, 5% from acquisitions of businesses, and", 6)}
for y, sid0, q in ((2004, "ET8", "Sales growth of 22% in 2004 consisted of 12% from organic growth with 8% from end-market growth and 4% from outgrowing end markets; 7% from acquisitions of businesses; and 3% from foreign exchange rates."),
                   (2005, "ET9", "Sales growth of 13% in 2005 consisted of 7% from organic growth, 5% from acquisitions of businesses (primarily the full-year effect of the Powerware electrical power systems business acquired on June 9, 2004), and 1% from foreign exchange rates.")):
    ORG[y] = (sid0, q, ORG[y][2])
for y, (sid, q, v) in sorted(ORG.items()):
    need(sid, q)
    RT["organic"]["raw"][str(y)] = {"source": sid, "pct": v, "quote": norm(q)}
for y in range(1997, 2007):
    k = "ET9" if y == 1997 else "ET11"
    a, b = TEN[k][y - 1], TEN[k][y]
    RT["sales"]["raw"][str(y)] = {"source": k, "x": [a["sales"], b["sales"]]}
    RT["eps"]["raw"][str(y)] = {"source": k, "x": [a["eps"], b["eps"]]}
    RT["pt_margin"]["raw"][str(y)] = {"source": k, "x": [a["pt"], b["pt"]], "s": [a["sales"], b["sales"]]}
    k = next(x for x in ["ET11", "ET9", "ET8", "ET7", "ET6", "ET5", "ET4", "ET2", "ET1"] if y in STM[x] and y - 1 in STM[x])
    a, b = STM[k][y - 1], STM[k][y]
    RT["op_margin"]["raw"][str(y)] = {"source": k, "x": [a[1], b[1]], "s": [a[0], b[0]]}
for k, t in RT.items():
    for y, r in t["raw"].items():
        x = r.get("x")
        t["values"][y] = float(r["pct"]) if "pct" in r else round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints ──
UQ = {   # organic growth and end-market growth of the quarter, as the release states them
    "ET13": ("Sales growth in the quarter of 4 percent consisted of 3 percent from acquisitions and 2 percent from exchange rates, offset by a 1 percent decline in organic growth.", -1, "Our end markets declined by 4 percent", -4),
    "ET14": ("Sales growth of 7 percent in the quarter consisted of 1 percent from organic growth, 3 percent from acquisitions, and 3 percent from exchange rates.", 1, "a 4 percent reduction in our end markets", -4),
    "ET16": ("Sales growth in the fourth quarter of 10 percent consisted of 4 percent from acquisitions, 4 percent from higher exchange rates, and 2 percent from organic growth.", 2, "End markets in the fourth quarter declined by 1 1/2 percent.", -1.5),
    "ET19": ("Sales growth in the first quarter of 12 percent consisted of 2 percent from organic growth, 6 percent from acquisitions, and 4 percent from higher foreign exchange rates.", 2, "Our end markets grew 2 percent in the quarter.", 2),
    "ET20": ("Sales growth in the second quarter of 32 percent consisted of 19 percent from acquisitions, 8 percent from organic growth, and 5 percent from exchange rates", 8, "our end markets grew 6 percent in the quarter", 6),
    "ET21": ("Sales growth of 25 percent in the quarter consisted of 4 percent from organic growth, 19 percent from acquisitions, and 2 percent from exchange rates.", 4, "Our end markets grew by 2 percent this quarter", 2),
    "ET23": ("Sales growth in the fourth quarter of 3 percent consisted of 13 percent growth from acquisitions, offset by a 6 percent decline from lower exchange rates and a 4 percent decline in organic growth.", -4, "End markets in the fourth quarter declined by 6 percent.", -6),
    "ET25": ("The sales decline in the first quarter of 20 percent consisted of a 20 percent decline in organic growth, an 8 percent decline due to lower foreign exchange rates, and 8 percent growth from acquisitions.", -20, "Our end markets declined 21 percent in the quarter.", -21),
    "ET26": ("Sales in the second quarter declined 32 percent compared to the second quarter of 2008, with a decline of 6 percent from exchange rates and a decline of 26 percent in core sales", -26, "Our end markets declined 26 percent in the quarter.", -26),
    "ET27": ("The sales decline of 26 percent in the quarter consisted of a 23 percent decline in core sales and a 3 percent decline from exchange rates compared to the third quarter of 2008", -23, "Our end markets declined by 24 percent in the quarter.", -24)}
OUTLOOK = {   # the release's own sentence on its markets
    "ET13": "Our end markets declined by 4 percent, due principally to the anticipated sharp decline in the quarter in the NAFTA heavy-duty truck market.",
    "ET14": "In light of the conditions in our end markets, we anticipate that our sales in the fourth quarter will be about the same as in the third quarter.",
    "ET16": "“As we survey our end markets in 2008, we anticipate our markets will grow by approximately 4 percent.",
    "ET19": "We continue to anticipate growth of 4 percent in our end markets in 2008, with international markets modestly stronger than our expectations in January and U.S. markets slightly weaker",
    "ET20": "As we survey our end markets, the year is shaping up to be slightly weaker than our initial forecast due principally to the impact of higher oil prices in several of our end markets",
    "ET21": "While it is not possible to forecast with precision the prospective impact upon our end markets, prudence suggests anticipating a significant slowdown",
    "ET23": "“We anticipate that our markets will decline through at least the second, and possibly the third, quarter.",
    "ET25": "Given the uncertain end market demand, it is very difficult to provide guidance for the second quarter.",
    "ET26": "As we survey our end markets, the year is shaping up to be considerably weaker than we had forecast in April",
    "ET27": "“As we look at our end markets, we expect the economic recovery we are beginning to experience in our early cycle markets will continue"}
OUTLOOK["ET23"] = "We anticipate that our markets will decline through at least the second, and possibly the third, quarter."
OUTLOOK["ET16"] = OUTLOOK["ET16"].strip("“")
OUTLOOK["ET27"] = OUTLOOK["ET27"].strip("“")
S1, S2, S3 = ["Electrical", "Fluid Power", "Truck", "Automotive"], ["Electrical", "Hydraulics", "Aerospace", "Truck", "Automotive"], \
    ["Electrical Americas", "Electrical Rest of World", "Hydraulics", "Aerospace", "Truck", "Automotive"]
PRINTS = [("Q2 FY07", "ET13", S1), ("Q3 FY07", "ET14", S1), ("Q4 FY07", "ET16", S1), ("Q1 FY08", "ET19", None), ("Q2 FY08", "ET20", S2), ("Q3 FY08", "ET21", S2),
          ("Q4 FY08", "ET23", S2), ("Q1 FY09", "ET25", S3), ("Q2 FY09", "ET26", S3), ("Q3 FY09", "ET27", S3)]
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
PTL = r"(?:Income(?: \(loss\))? from continuing operations before income taxes|(?:operations )?before income taxes|(?-i:income taxes))"
SHL = r"(?:Average number of Common Shares outstanding(?: -)? ?)?(?:outstanding )?assuming dilution"


def statement(sid, j, n):
    """A release's statement of consolidated income, columns j (the period) and j + 1 (the year-ago one) of n."""
    s = sec(sid, r"^Statements of Consolidated Income$")
    g = lambda lab, after=None: get(s, lab, n, after, 45)[j:j + 2]
    d = dict(sales=g("Net sales"), cogs=g("Cost of products sold"), sga=g("Selling & administrative expense"), rd=g("Research & development expense"), int=g("Interest expense-net"),
             oth=g(r"Other (?:\(?income\)?|expense)(?: \(?(?:expense|income)\)?)?-net"), pt=g(PTL), tax=g(r"(?-i:Income taxes)(?: \(benefits\))?"), eps=g("Continuing operations"), sh=g(SHL))
    gift = [0, 0]                                  # 2007's $16M contribution to the Eaton Charitable Fund, on its own line in the 2008 release
    if (sid, j) == ("ET23", 2):
        assert need(sid, "Contribution to Eaton Charitable Fund | 16"), sid
        gift = [0, 16]
    for i in (0, 1):
        assert abs(d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i] - d["int"][i] - d["oth"][i] - gift[i] - d["pt"][i]) <= 1.01, (sid, j, i, d)
    d["op"] = [d["sales"][i] - d["cogs"][i] - d["sga"][i] - d["rd"][i] for i in (0, 1)]
    return d


def segments(sid, names, j, n):
    s = sec(sid, r"^Business Segment Information$")
    g = {x: get(s, re.escape(x), n, r"^Net sales$", 14)[j:j + 2] for x in names}
    return g


out, by = [], {}
for qn, sid, names in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    n = 2 if q == 1 else 4
    d = statement(sid, 0, n)
    if names is None:
        names = S2 if re.search(r"^Hydraulics", "\n".join(ROWS[sid]), re.M) else S1
    sg = segments(sid, names, 0, n)
    assert all(abs(sum(v[i] for v in sg.values()) - d["sales"][i]) <= 1 for i in (0, 1)), (sid, "segments", sg)
    oq, og, eq, eg = UQ[sid]
    need(sid, oq), need(sid, eq), need(sid, OUTLOOK[sid])
    rc = sec(sid, r"^Reconciliation of net income")
    ic = get(rc, r"(?:(?:Excluding acquisition )?integration )?charges \(after-tax\)", 2, None, 20)
    b = sec(sid, r"^(?:Condensed )?Consolidated Balance Sheets$")
    cash, sti, std, cpl, ltd = (get(b, x, 2)[0] for x in ("Cash", "Short-term investments", r"Short-term debt(?:, primarily commercial paper)?", "Current portion of long-term debt", "Long-term debt"))
    raw = {k + s_: d[k][i] for k in ("sales", "cogs", "sga", "rd", "pt", "eps") for i, s_ in ((0, ""), (1, "_prior"))}
    raw["organic_pct"] = og
    om, pm = [m(d["op"][i], d["sales"][i]) for i in (0, 1)], [m(d["pt"][i], d["sales"][i]) for i in (0, 1)]
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": r4(d["sales"][0] / 1000), "sales_pct": pct(d["sales"][1], d["sales"][0]), "organic_pct": og, "organic_quote": oq, "markets_pct": eg,
         "op_margin": round(om[0], 2), "op_margin_bp": round((om[0] - om[1]) * 100 + 0.0, 1), "pt_margin": round(pm[0], 2), "pt_margin_bp": round((pm[0] - pm[1]) * 100 + 0.0, 1),
         "eps_q": d["eps"][0], "eps_q_prior": d["eps"][1], "eps_pct": pct(d["eps"][1], d["eps"][0]),
         "segments_note": ", ".join(f"{x} {pct(v[1], v[0]):+.1f}%" for x, v in sg.items()),
         "items_note": f"end markets {eg:+g}%; acquisition integration charges ${ic[0]:.0f}M after tax vs ${ic[1]:.0f}M", "integration_m": ic,
         "diluted_shares_m": d["sh"][0], "net_debt_m": std + cpl + ltd - cash - sti, "net_debt_date": f"{QEND[q]}, {fy}",
         "outlook": OUTLOOK[sid], "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by.get(f"Q{q} FY{(fy - 1) % 100:02d}")
    if ago:             # from 2009 pre-tax income is before noncontrolling interests, so its year-ago figure is on the new basis
        assert abs(ago["raw"]["sales"] - d["sales"][1]) <= 0 and abs(ago["eps_q"] - d["eps"][1]) < 1e-9 and (fy == 2009 or ago["raw"]["pt"] == d["pt"][1]) and abs(ago["raw"]["pt"] - d["pt"][1]) <= 5, (qn, "year-ago")
    if q == 4:
        a = statement(sid, 2, 4)
        ag = segments(sid, names, 2, 4)
        assert all(abs(sum(v[i] for v in ag.values()) - a["sales"][i]) <= 1 for i in (0, 1)), (sid, "full-year segments")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a["eps"][0], "revenue_usd_b": r4(a["sales"][0] / 1000), "diluted_shares_m": a["sh"][0],
                          "sales_growth": pct(a["sales"][1], a["sales"][0]), "op_margin": round(m(a["op"][0], a["sales"][0]), 2),
                          "pretax_margin": round(m(a["pt"][0], a["sales"][0]), 2), "pretax_margin_note": f"income from continuing operations before income taxes, ${a['pt'][0]:,.0f}M on ${a['sales'][0]:,.0f}M of net sales",
                          "tax_rate": r4(a["tax"][0] / a["pt"][0]), "tax_note": f"${a['tax'][0]:,.0f}M on the same income",
                          "groups": [[x, v[0], pct(v[1], v[0])] for x, v in ag.items()], "groups_basis": f"FY{fy % 100:02d} segment net sales, $M ({sid})"}
        if fy == 2007:
            A07 = a
    by[qn] = p
    out.append(p)

# ── a recast between the 10-Ks: the Q4 2007 release reports 2006 without the businesses discontinued in 2007 ──
assert (A07["eps"][1], A07["sales"][1], A07["sh"][1]) == tuple(TEN["ET17"][2006][k] for k in ("eps", "sales", "sh")), "2006 recast against the FY2007 10-K"
RECASTS = [{"published": pub("ET16"), "source": "ET16", "fy": 2006, "eps_normalized": A07["eps"][1], "revenue_usd_b": r4(A07["sales"][1] / 1000), "diluted_shares_m": A07["sh"][1],
            "note": f"2006 ${money(A07['eps'][1])} without the businesses discontinued in 2007, from the Q4 FY2007 release"}]

# ── guides for the fiscal year ──
def guide(sid, fy, doc, quotes, **k):
    return {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "quote": " / ".join(norm(need(sid, q)) for q in quotes), **k}


NI = "net income per share"
GUIDES = [
    guide("ET11", 2007, "FY2006 10-K", ["it expected an overall decline of approximately 3.5% for full year 2007", "Eaton expects to outgrow end markets in 2007 by approximately $200, and to record approximately $300 of additional sales in 2007 from the full-year impact of the six acquisitions completed in 2006, and the two acquisitions announced in December 2006 and January 2007, but not yet completed.",
          "the Company anticipates sales in 2007 will be flat compared to 2006.", "Eaton's guidance for net income per Common Share for full year 2007 is $6.05 to $6.25, after charges to integrate recent acquisitions and joint ventures of $.25 per share."],
          eps_guide=[6.05, 6.25], eps_note=NI, markets=[-3.5, -3.5], outgrow_m=200, outgrow_base_m=TEN["ET11"][2006]["sales"], reported=[0, 0]),
    guide("ET12", 2007, "Q1 FY07 release", ["We continue to anticipate a decline of 3 to 4 percent in our end markets in 2007, primarily due to the decline in the NAFTA heavy-duty truck market"], markets=[-4, -3]),
    guide("ET13", 2007, "Q2 FY07 release", ["we are raising our guidance by $.30 for both\nnet income per share and operating earnings per share to $6.50 to\n$6.70 for net income per share, and $6.75 to $6.95 for operating\nearnings per share."],
          eps_guide=[6.50, 6.70], eps_note=NI, op_eps_guide=[6.75, 6.95]),
    guide("ET14", 2007, "Q3 FY07 release", ["for full year 2007 we are\nnarrowing our guidance for net income per share to between $6.50 and\n$6.60.", "with operating earnings\nper share for full year 2007 to be between $6.75 and $6.85."],
          eps_guide=[6.50, 6.60], eps_note=NI, op_eps_guide=[6.75, 6.85]),
    guide("ET16", 2008, "Q4 FY07 release", ["we anticipate our markets will grow by approximately 4 percent.", "We expect to outgrow our end markets in 2008 by approximately $275 million, and we also expect to record approximately $2.2 billion of growth from the full-year impact of the nine acquisitions we completed in 2007 and the two acquisitions we have announced but not yet completed",
          "As a result, we anticipate our revenues in 2008 will grow 25 percent compared to 2007.", "We anticipate net income per share for the first quarter of 2008 to be $1.50 to $1.60, and for the full year to be $7.25 to $7.75", "are anticipated to be $1.60 to $1.70 for the first quarter of 2008, and $7.75 to $8.25 for the full year."],
          eps_guide=[7.25, 7.75], eps_note=NI, op_eps_guide=[7.75, 8.25], markets=[4, 4], outgrow_m=275, outgrow_base_m=TEN["ET17"][2007]["sales"], reported=[25, 25]),
    guide("ET17", 2008, "FY2007 10-K", ["it anticipated an overall growth of approximately 4% for full year 2008.", "Eaton expects to outgrow end markets in 2008 by approximately $275", "revenues in 2008 are anticipated to grow by approximately 25% compared to 2007.",
          "Eaton's guidance for net income per Common Share for full year 2008 is $7.25 to $7.75, after charges to integrate recent acquisitions of $.50 per share."],
          eps_guide=[7.25, 7.75], eps_note=NI, markets=[4, 4], outgrow_m=275, outgrow_base_m=TEN["ET17"][2007]["sales"], reported=[25, 25]),
    guide("ET19", 2008, "Q1 FY08 release", ["We continue to anticipate growth of 4 percent in our end markets in 2008", "we are raising our full-year guidance by $.05 per share, to net income per share of $7.30 to $7.80 and operating earnings per share of $7.80 to $8.30."],
          eps_guide=[7.30, 7.80], eps_note=NI, op_eps_guide=[7.80, 8.30], markets=[4, 4]),
    guide("ET20", 2008, "Q2 FY08 release", ["We now anticipate our overall end markets to grow at 3 percent, 1 percentage point lower than our prior forecast.", "we now anticipate 2008 net income per share of between $7.20 and $7.50, and 2008 operating earnings per share of between $7.70 and $8.00"],
          eps_guide=[7.20, 7.50], eps_note=NI, op_eps_guide=[7.70, 8.00], markets=[3, 3]),
    guide("ET21", 2008, "Q3 FY08 release", ["we anticipate fourth quarter growth in our end markets to be flat with the prior year.", "we anticipate that net income per share will be between $7.10 and $7.20, and operating earnings per share will be between $7.45 and $7.55"],
          eps_guide=[7.10, 7.20], eps_note=NI, op_eps_guide=[7.45, 7.55], q_markets={"quarter": "Q4 FY08", "pct": [0, 0]}),
    guide("ET22", 2008, "8-K of 2008-12-16", ["Eaton now anticipates its end markets in the fourth quarter will decline by between 3 and 4 percent.", "For the full year, the new fourth quarter guidance would result in net income per share of between $6.44 and $6.54, and operating earnings per share of between $6.75 and $6.85"],
          eps_guide=[6.44, 6.54], eps_note=NI, op_eps_guide=[6.75, 6.85], q_markets={"quarter": "Q4 FY08", "pct": [-4, -3]}),
    guide("ET23", 2009, "Q4 FY08 release", ["We estimate our markets for all of 2009 will decline by between 7 and 8 percent.", "We expect to outgrow our end markets in 2009 by approximately $300 million, and we also expect to record approximately $400 million of growth from the full-year impact of the six acquisitions we completed in 2008.",
          "As a result, we anticipate our revenues in 2009 will likely decline by 8 percent compared to 2008.", "For the full year 2009, we estimate that operating earnings per share, which exclude an estimated $0.40 of charges to integrate our recent acquisitions, will be between $4.20 and $5.20."],
          eps_guide=[r4(4.20 - 0.40), r4(5.20 - 0.40)], eps_note="operating earnings of $4.20 to $5.20 less the $0.40 of integration charges the release states", op_eps_guide=[4.20, 5.20],
          markets=[-8, -7], outgrow_m=300, outgrow_base_m=TEN["ET24"][2008]["sales"], reported=[-8, -8]),
    guide("ET24", 2009, "FY2008 10-K", ["Eaton now expects its end markets to decline by between 10% and 11% compared to 2008.", "It expects to outgrow the end markets in 2009 by approximately $300 of sales", "sales in 2009 are now anticipated to decline by 11% compared to 2008."],
          markets=[-11, -10], outgrow_m=300, outgrow_base_m=TEN["ET24"][2008]["sales"], reported=[-11, -11]),
    guide("ET25", 2009, "Q1 FY09 release", ["We now anticipate our end markets for all of 2009 will decline between 15 and 16 percent", "we are lowering our full-year guidance to net income per share of between $2.10 and $2.60 and operating earnings per share of between $2.50 and $3.00."],
          eps_guide=[2.10, 2.60], eps_note=NI, op_eps_guide=[2.50, 3.00], markets=[-16, -15]),
    guide("ET26", 2009, "Q2 FY09 release", ["We now anticipate our overall end markets will decline by between 21 and 22 percent versus our earlier forecast of a decline between 15 and 16 percent.", "we now anticipate 2009 net income per share of between $1.65 and $1.85, and 2009 operating earnings per share of between $2.00 and $2.20"],
          eps_guide=[1.65, 1.85], eps_note=NI, op_eps_guide=[2.00, 2.20], markets=[-22, -21]),
    guide("ET27", 2009, "Q3 FY09 release", ["For the full year, we still believe our end markets will decline by 21 to 22 percent.", "we anticipate that net income per share will be between $2.05 and $2.15, and operating earnings per share will be between $2.40 and $2.50."],
          eps_guide=[2.05, 2.15], eps_note=NI, op_eps_guide=[2.40, 2.50], markets=[-22, -21]),
]

# ── the agreed purchase of Moeller: display only, until its completion is public ──
NOTES = [{"published": pub("ET15"), "source": "ET15", "topic": "deal", "text": "The agreed purchase of The Moeller Group",
          "quote": need("ET15", "On December 20, 2007, Eaton Corporation (the “Company”) entered into a definitive agreement (the “Agreement”) with Green Beta S.a.r.l. to purchase The Moeller Group, a leading supplier of components for commercial and residential building applications, and controls for industrial equipment applications based in Bonn, Germany, for a purchase price of €1.55 billion (U.S.$2.23 billion).")},
         {"published": pub("ET18"), "source": "ET18", "topic": "deal", "text": "Moeller acquired", "ends": True,
          "quote": need("ET18", "On April 4, 2008, Eaton Green Holding GmbH, an indirect wholly owned subsidiary of the registrant, acquired 100% of the share capital of Moeller Holding GmbH (“Moeller”), from Green Beta S.a.r.l.")}]

# ── the Axcelis spin-off: a distribution, not a split ──
DIST = [{"effective": SPIN, "source": "ET3", "name": "Axcelis Technologies", "yahoo_ratio": list(SPIN_RATIO),
         "quote": need("ET3", "The dividend will be paid at 5:00 p.m., Eastern time, on December 29, 2000, the distribution date, in the amount of 1.179023 shares of Axcelis common stock for each outstanding Eaton common share.")}]
assert pub("ET3") <= SPIN

# ── dividends ──
DIV = [{"published": pub(s), "source": s, "quarterly": q, "quote": norm(need(s, t)), "note": f"${money(q)} a quarter, {w}"} for s, q, t, w in (
    ("ET10", 0.43, "Increasing its quarterly dividend by 10 percent, from $.39\n        per share to $.43 per share", "raised in January 2007"),
    ("ET16", 0.50, "Eaton is increasing its quarterly dividend by 16 percent, from $.43 per share to $.50 per share.", "raised in January 2008"))]

# ── vintages ──
RISK = "Future downturns in any of the markets that Eaton serves could adversely affect the Company's revenues, operating results{} and profitability."
COMP = "Principal methods of competition in this segment are performance of products and systems, technology, customer service and support, and price."
WHY = {"ET11": ("Eaton Corporation (Eaton or Company) is a diversified industrial manufacturer having 2006 sales of $12.4 billion.", COMP, RISK.format(",")),
       "ET17": ("Eaton Corporation (Eaton or Company) is a diversified industrial manufacturer having 2007 sales of $13.0 billion.", COMP, RISK.format("")),
       "ET24": ("Eaton Corporation is a diversified power management company with 2008 sales of $15.4 billion.", COMP, RISK.format(""))}
LINE = {"ET11": "diversified industrial manufacturer (Electrical; Fluid Power; Truck; Automotive)", "ET17": "diversified industrial manufacturer (Electrical; Fluid Power; Truck; Automotive)",
        "ET24": "diversified power management company (Electrical; Hydraulics; Aerospace; Truck; Automotive)"}
VINT = []
for sid, names in (("ET11", S1), ("ET17", S1), ("ET24", S2)):
    y = TEN_K[sid]
    assert not re.search(r"\bcyclical", TXT[load(sid)], re.I), (sid, "the word cyclical")
    T = TEN[sid]
    need(sid, "After-tax charges")
    ws = [need(sid, x).rstrip(".") for x in WHY[sid]]
    s = next((sid, i) for i, l in enumerate(ROWS[sid]) if re.match(rf"\s*{names[0]}\s+\$\s*[\d,]+\s+\$?\s*[\d,]+\s+\$?\s*[\d,]+\s*$", l) and num(NUMS.findall(l)[0]) > 4000)      # net sales; profit and assets are smaller
    gr = {x: get(s, x, 3, None, 8) for x in names}
    assert all(sum(v[i] for v in gr.values()) == T[y - i]["sales"] for i in range(3)), (sid, "segments", gr)
    i0 = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"\s*Costs? of products sold[\s.]+\$?\s*\d", l))
    tax = get((sid, i0), "(?-i:Income taxes)", 3, None, 20)[0]
    bb = get((sid, i0), "Purchase of Common Shares", 3, None, 320)[0]
    s_, o_ = STM[sid][y]
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": [sid], "fy_label": f"FY{y % 100:02d}", "company": "Eaton Corporation", "exchange": "NYSE", "symbol": "ETN",
                 "business_line": LINE[sid], "eps_normalized": {str(x): T[x]["eps"] for x in range(y - 9, y + 1)}, "revenue_usd_b": {str(x): r4(T[x]["sales"] / 1000) for x in range(y - 9, y + 1)},
                 "diluted_shares_m": {str(x): T[x]["sh"] for x in range(y - 9, y + 1)},
                 "normalization": f"GAAP diluted EPS from continuing operations, the ten-year summary of the FY{y} 10-K; charges to integrate acquired businesses, booked in every year read, stay in",
                 "pe_window_start": None, "one_off_test": {k: v for k, v in sorted(ONE_OFF.items()) if y - 9 <= int(k) <= y and pub(v["source"]) <= pub(sid)},
                 "prev_fy_sales_growth": pct(T[y - 1]["sales"], T[y]["sales"]), "prev_fy_op_margin": round(m(o_, s_), 2), "prev_fy_pretax_margin": round(m(T[y]["pt"], s_), 2),
                 "prev_fy_pretax_margin_note": f"income from continuing operations before income taxes, ${T[y]['pt']:,.0f}M on ${s_:,.0f}M of net sales",
                 "tax_rate": r4(tax / T[y]["pt"]), "tax_note": f"${tax:,.0f}M on the same income ({sid})", "buyback_note": f"${abs(bb):,.0f}M of Common Shares bought in {y}",
                 "groups": [[x, v[0], pct(v[1], v[0])] for x, v in gr.items()], "groups_basis": f"FY{y % 100:02d} segment net sales, $M ({sid})",
                 "why": f"DURABLE: the FY{y} 10-K does not call its business cyclical. The business: '{ws[0]}'; '{ws[1]}' (Electrical); the risk: '{ws[2]}'"})
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        for k in ("revenue_usd_b", "eps_normalized", "diluted_shares_m"):
            assert v[k][str(a["fy"])] == a[k], (p["quarter"], k, v[k][str(a["fy"])], a[k])
        assert v["prev_fy_op_margin"] == a["op_margin"] and v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"], p["quarter"]
        if a["fy"] == 2008:
            ytd = [x for x in out if x["fy"] == 2008]
            assert abs(sum(x["raw"]["sales"] for x in ytd) - a["revenue_usd_b"] * 1000) <= 2 and abs(sum(x["raw"]["pt"] for x in ytd) - 1128) <= 2, "the quarters add to the year"

# ── prices: the calendar quarters' highs and lows the 10-Ks print, against Yahoo's, on the share basis of the 10-K ──
def frac(t):
    """'103-3/8', '$71-7/8' or '86.56'."""
    a, _, b = t.partition("-")
    return float(a) + (int(b.split("/")[0]) / int(b.split("/")[1]) if b else 0)


pc, off_ = 0, []
Q_ = [("10-01", "12-31"), ("07-01", "09-30"), ("04-01", "06-30"), ("01-01", "03-31")]
for sid, y in (("ET1", 1998), ("ET4", 2000), ("ET6", 2002), ("ET8", 2004), ("ET11", 2006), ("ET24", 2008)):
    ln = [i for i, l in enumerate(ROWS[load(sid)]) if re.search(r"Market price per Common Share", l)][0]
    v = {}
    for w in ("High", "Low"):
        line = next(l for l in ROWS[sid][ln:ln + 6] if re.match(rf"\s*{w}\s", l))
        need(sid, line)
        v[w] = [frac(x) for x in re.findall(r"\d+(?:-\d+/\d+|\.\d+)?", line)]
        assert len(v[w]) == 8, (sid, line)
    for i in range(8):
        yy, (a, b) = y - i // 4, Q_[i % 4]
        ds_ = [d for d in DAYS if f"{yy}-{a}" <= d <= f"{yy}-{b}"]
        k = 2 if pub(sid) >= SPLIT else 1            # printed after the split: earlier days are halved
        px = lambda d, j: PX[d][j] / (k if d < SPLIT else 1)
        for x, j, f in ((v["High"][i], 0, max), (v["Low"][i], 1, min)):
            pc += 1
            w = f(px(d, j if yy <= 2004 else 2) for d in ds_)         # trading highs and lows to 2004, closing prices from 2005
            if abs(x / w - 1) > 0.002:
                off_.append((yy, 4 - i % 4, round(x, 2), round(w, 2)))
print("price checks:", pc, "off by more than 0.2%:", off_)
assert pc == 96 and len(off_) == 7 and all(yy == 2002 or abs(x / w - 1) < 0.005 for yy, _, x, w in off_) and all(0.97 < x / w < 1.005 for _, _, x, w in off_)

facts = {
    "_doc": "Dated facts for the ETN retrospectives (Eaton Corporation). Generated by retro/generators/etn/gen_etn.py from the filings: do not edit by hand (retro/README.md, 'ETN').",
    "ticker": "ETN", "company": "Eaton Corporation", "sources": SOURCES,
    "rule_t": RT, "history_vintages": VINT, "recasts": RECASTS, "prints": out, "guides": GUIDES, "notes": NOTES, "dividends": DIV, "distributions": DIST,
    "events": [], "company_names": [], "splits": [],
    "price_basis": ("Prices are as traded on the share basis of the dates built: every per-share figure comes from a filing made after the 2-for-1 split of 2004-02-24, and the days before "
                    "2001-01-02 carry the Axcelis shares distributed on 2000-12-29")}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_etn.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(out)} prints, {len(GUIDES)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
