#!/usr/bin/env python3
"""
Generate retro/facts/DE.json (Deere & Company, NYSE: DE, CIK 315189) from the company's SEC filings (retro/README.md, "DE").

    python3 retro/tools/edgar.py index 315189 DIR
    python3 retro/tools/edgar.py fetch 315189 DIR --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 315189 DIR --from 2006-11-01 --to 2010-01-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 315189 DIR --from 2006-11-01 --to 2009-12-31 --forms 10-Q
    python3 -I retro/generators/de/gen_de.py DIR            # -> retro/facts/DE.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing (row() in a named section; trow() in the plain-text filings of 2001), and every
quotation is asserted word for word. The generator asserts: the divisions add to equipment net sales and, with credit and other revenues, to net
sales and revenues; each year-ago quarter equals that quarter's own release (the two divisions combined in 2009: their sum); the quarters add to
the year; each full year agrees between the release and the 10-K that follows; and the quarterly high and low prices of the 10-Ks equal Yahoo's.

Fiscal year: ends October 31, with quarters to January 31, April 30, July 31 and October 31 (calendar months, no 53-week year in these reports).
Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002. Every results release of the range was accepted between 09:00 and 09:15 ET on its own day, a Wednesday.

Split. The 2-for-1 split (Yahoo: 2007-12-04) falls after the Q4 FY2007 release and before the FY2007 10-K: a per-share figure or a share count
printed before it is halved or doubled here once, with its printed value and source beside it. The 10-K's ten-year table is on the new basis.

Extending: append the later filings to SRC, RELEASES, GUIDES and TEN_K and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "DE.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
SPLIT = "2007-12-04"
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, title, what it supports; True: the release is Exhibit 99.1 of the 8-K ──
SRC = {
    "DR1": ("0000912057-00-002143", "tenk", "FY1999 Form 10-K405", "rule T's 1998 changes"),
    "DR2": ("0000950131-01-000198", "tenk", "FY2000 Form 10-K405", "rule T's 1999 changes"),
    "DR3": ("0000950131-01-504637", "tenk", "FY2001 Form 10-K405", "rule T's 2000 changes; 2001 EPS without special items as first published"),
    "DR4": ("0000940180-02-001741", "tenk", "FY2002 Form 10-K", "2001 and 2002 EPS without special items; rule T's 2001 changes"),
    "DR5": ("0001193125-03-098064", "tenk", "FY2003 Form 10-K", "rule T's 2002 changes"),
    "DR6": ("0001104659-04-040625", "tenk", "FY2004 Form 10-K", "rule T's 2003 changes"),
    "DR7": ("0001104659-05-061732", "tenk", "FY2005 Form 10-K", "rule T's 2004 changes"),
    "DR8": ("0001104659-06-082456", "tenk", "FY2006 Form 10-K", "rule T's 2005 changes"),
    "DR9": ("0001104659-07-062717", "eightk", "Q3 FY2007 results (8-K, Exhibit 99.1)", "the Q3 FY2007 print", True),
    "DR10": ("0001104659-07-065913", "eightk", "dividend and stock split announcement (8-K)", "the quarterly dividend of 50 cents before the split, 25 cents after it"),
    "DR11": ("0001104659-07-082902", "eightk", "stockholders approve the stock split (8-K)", "the two-for-one split"),
    "DR12": ("0001104659-07-084529", "eightk", "Q4 and full-year FY2007 results (8-K, Exhibit 99.1)", "the Q4 FY2007 print and the FY2008 outlook", True),
    "DR13": ("0001104659-07-090067", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage: 1998-2007; rule T's 2006 and 2007 changes; the business and demand sentences"),
    "DR14": ("0001104659-08-009635", "eightk", "Q1 FY2008 results (8-K, Exhibit 99.1)", "the Q1 FY2008 print and the outlook", True),
    "DR15": ("0001104659-08-032987", "eightk", "Q2 FY2008 results (8-K, Exhibit 99.1)", "the Q2 FY2008 print and the outlook", True),
    "DR16": ("0001104659-08-036146", "eightk", "dividend increase (8-K)", "the quarterly dividend of 28 cents"),
    "DR17": ("0001104659-08-052437", "eightk", "Q3 FY2008 results (8-K, Exhibit 99.1)", "the Q3 FY2008 print and the outlook", True),
    "DR18": ("0001104659-08-056381", "tenq", "Q3 FY2008 Form 10-Q", "the closing of the Welland factory"),
    "DR19": ("0001104659-08-073272", "eightk", "Q4 and full-year FY2008 results (8-K, Exhibit 99.1)", "the Q4 FY2008 print, the FY2008 figures and the FY2009 outlook", True),
    "DR20": ("0001104659-08-077324", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage: 1999-2008; the business and demand sentences"),
    "DR21": ("0001104659-09-010322", "eightk", "Q1 FY2009 results (8-K, Exhibit 99.1)", "the Q1 FY2009 print and the outlook", True),
    "DR22": ("0001104659-09-023926", "eightk", "agriculture and turf divisions combined (8-K)", "the expected cost of combining two divisions"),
    "DR23": ("0001104659-09-033761", "eightk", "Q2 FY2009 results (8-K, Exhibit 99.1)", "the Q2 FY2009 print and the outlook", True),
    "DR24": ("0001104659-09-040879", "eightk", "voluntary separation expenses (8-K)", "the revised cost of combining two divisions"),
    "DR25": ("0001104659-09-050466", "eightk", "Q3 FY2009 results (8-K, Exhibit 99.1)", "the Q3 FY2009 print and the outlook", True),
    "DR26": ("0001104659-09-056843", "eightk", "goodwill impairment (8-K, Item 2.06)", "a goodwill charge outside the company's net income outlook"),
    "DR27": ("0001104659-09-066992", "eightk", "Q4 and full-year FY2009 results (8-K, Exhibit 99.1)", "the Q4 FY2009 print, the FY2009 figures and the FY2010 outlook", True),
    "DR28": ("0001104659-09-070344", "tenk", "FY2009 Form 10-K", "the FY2009 history vintage: 2000-2009; the business and demand sentences"),
    "DR29": ("0001104659-06-076798", "eightk", "Q4 and full-year FY2006 results slides (8-K, Exhibit 99.3)", "2006 EPS without special items", "EX-99.3"),
    "DR30": ("0001104659-09-066992", "eightk", "Q4 and full-year FY2009 results slides (8-K, Exhibit 99.3)", "2009 EPS without the goodwill impairment and voluntary separations", "EX-99.3"),
}
ROWS_FILE = {"0000912057-00-002143"}      # tagged HTML inside a text submission: read its rows
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    pat = (SRC[sid][4] if isinstance(SRC[sid][4], str) else "EX-99.1") + "__*" if SRC[sid][4:] else {"tenk": "10-K*__*", "tenq": "10-Q__*", "eightk": "8-K__*"}[folder]
    fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, pat)) if not f.endswith(".htm")]
    if len(fs) == 2:                           # a plain-text or an old tagged filing: the document itself, or its rows where they are complete
        fs = [f for f in fs if f.endswith(".rows.txt") == (acc in ROWS_FILE)]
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
        if re.fullmatch(label, r[0], re.I):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                need(sid, line)
                return [num(c) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


def trow(sid, label, n, after, nth=0):
    """The same in a plain-text filing: the numbers after the label on its line, in the nth block that 'after' opens."""
    s, a, b = sec(sid, after, nth)
    for line in ROWS[sid][a:b]:
        m = re.match(rf"\s*(?:{label})(?=[\s$(:])", line)
        if m:
            v = re.findall(r"\(\s*[\d,.]+\s*\)|[\d,]*\.?\d+|(?<=\s)[-](?=\s)", re.sub(r"^\s*\((?:\d|\w)\)", " ", line[m.end():]))
            if len(v) >= n:
                need(sid, line)
                return [num(x) for x in v[:n]]
    raise SystemExit(f"{sid}: no line {label!r} after {after!r}")


def prices():
    c = retro_tool.chart("DE")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): v["numerator"] / v["denominator"] for v in c["events"]["splits"].values()}
    assert {k: v for k, v in sp.items() if k > "1997-11-01"} == {SPLIT: 2.0}, sp      # one split from the first fiscal year of the history on
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)
SOURCES = {}
for sid, (acc, folder, title, supports, *_) in SRC.items():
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
    doc = os.path.basename(FILE[load(sid)]).split("__")[1].replace(".rows.txt", ".htm") if _ and isinstance(_[0], str) else r[4]      # the slides by their own document
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Deere & Company, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/315189/{acc.replace('-', '')}/{doc}" if doc else
                           f"https://www.sec.gov/Archives/edgar/data/315189/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
f_ = lambda sid: 2 if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── the 10-Ks' ten-year tables, all on the basis after the split ──
TEN_K = {"DR13": 2007, "DR20": 2008, "DR28": 2009}
TEN = {}
CONT = r"Income (?:\(loss\) )?per share from continuing operations ?[–-] ?basic\*?"
for sid, last in TEN_K.items():
    s = sec(sid, r"^SELECTED FINANCIAL DATA$", -1)
    rev, ns = row(s, "Net sales and revenues", 10), row(s, "Net sales", 10)
    eps, net = row(s, r"[–-] ?diluted\*?", 10, CONT), row(s, r"[–-] ?diluted\*?", 10, r"^Net income (?:\(loss\) )?per share ?[–-] ?basic")
    sh = row(s, r"[–-] ?diluted\*?", 10, r"^Average number of common shares outstanding")
    need(sid, "Adjusted for two-for-one stock split")
    TEN[sid] = {last - i: dict(rev=rev[i], ns=ns[i], eps=eps[i], net=net[i], sh=sh[i]) for i in range(10)}

# ── the company's own per-share figures without special items: 2001 and 2002 (FY2002 10-K) and 2006 (slides of the Q4 FY2006 release), printed before the
#    split, and 2009 (slides of the Q4 FY2009 release). Corrected on 2026-12-23: 2006 and 2009 stood at GAAP, the slides' reconciliations not having been read ──
need("DR3", "Excluding these special items, income for the year was $153 million, or $.64 per")
need("DR4", "Excluding these special items, income for 2001 was $153 million, or $.64 per share diluted")
need("DR4", "Special charges of $46 million, or $.18 per share diluted, in 2002 and $217 million, or $.91 per share diluted, in 2001, had a negative impact on the results for both years.")
need("DR4", "Excluding these costs, income in 2002 more than doubled to $365 million, or $1.51 per share diluted, compared with income of $153 million, or $.64 per share diluted, in 2001.")
need("DR29", "Income from continuing operations 1,453.2 6.16 Other special items: Expenses related to tender offer for debt securities 44.2 0.19 Expenses related to Woodstock factory closing 27.6 0.12 "
             "Income from continuing operations, excluding special items $1,525.0 $6.47")
need("DR30", "Net income / (loss), as reported $ (222.8) $ (0.53) $ 873.5 $ 2.06 Expenses related to: Goodwill impairment 274.2 0.65 274.2 0.65 Voluntary employee-separation program 47.6 0.11 57.6 0.13 "
             "Net income, as adjusted $ 99.0 $ 0.23 $ 1,205.3 $ 2.84")
CO = {2001: ("DR4", 0.64, -0.27), 2002: ("DR4", 1.51, 1.33), 2006: ("DR29", 6.47, 6.16), 2009: ("DR30", 2.84, 2.06)}
CO_BASIS = {2006: "income from continuing operations without special items, as the company published it",
            2009: "net income without the goodwill impairment and voluntary separations, as the company published it"}
CO_TXT = {"2001": "2001 ($0.32; $(0.18) with them)", "2002": "2002 ($0.755; $0.61)", "2006": "2006 ($3.235; $3.08)", "2009": "2009 ($2.84; $2.06)"}


def normalization(years):
    c = [CO_TXT[y] for y in CO_TXT if y in years]
    return ("GAAP diluted EPS from continuing operations, but " + ", ".join(c[:-1]) + " and " + c[-1] + " are the company's own figures without special items, "
            "those printed before the 2-for-1 split of December 2007 halved")


co_sources = lambda de: sorted({de[y]["source"] for y in CO_TXT if y in de}, key=lambda s: int(s[2:]))

# the years kept at GAAP: the largest one-off items their filings list ($M after tax), against income from continuing operations
need("DR13", "In 2006, the Company also had special charges of $44 million after-tax")
need("DR20", "In 2008, the Company had special charges of $31 million after-tax, or $.07 per share, related to closing a facility in Welland, Ontario, Canada.")
need("DR28", "In 2009, the Company had a goodwill impairment charge of $274 million after-tax, or $.65 per share, voluntary employee separation expenses of $58 million after tax, or $.13 per share")
need("DR27", "Included in the year’s net income are the items cited above, which totaled $380.6 million pretax and $331.8 million after-tax, or $0.78 per share, on an annual basis.")
need("DR3", "$68 million of early-retirement costs.")
ONE_OFF = {"1999": ("DR3", -44, 239, "early-retirement costs, $68M before tax (after 35% tax here)"), "2006": ("DR13", -72, 1453, "a tender offer for notes and the closing of facilities"),
           "2008": ("DR20", -31, 2053, "the closing of the Welland factory"), "2009": ("DR28", -332, 873, "a goodwill impairment and voluntary separations")}
for y, (_, c, i, _) in ONE_OFF.items():           # reported EPS neither under half nor over double the year's EPS without the items
    assert 0.5 < i / (i - c) < 2, (y, i / (i - c))
for sid in ("DR27", "DR28"):                      # the release and the 10-K do not print 2009 per share without them; the slides do (CO)
    assert not re.search(r"\$ ?2\.8[345] per|[Ee]xcluding these (?:items|charges|expenses)[^.]{0,60}(?:year|2009)", TXT[load(sid)]), sid


def history(sid):
    """The ten fiscal years of the 10-K's own table; 2001, 2002, 2006 and 2009 at the company's figures without special items."""
    eps, de, ds = {}, {}, {}
    for y in sorted(TEN[sid]):
        d = TEN[sid][y]
        ds[str(y)] = {"printed_m": d["sh"], "source": sid, "times": 1}
        if y in CO:
            c, v, g = CO[y]
            eps[str(y)] = r4(v / f_(c))
            de[str(y)] = {"printed": v, "source": c, "divided_by": f_(c), "gaap": d["eps"], "gaap_net": d["net"], "gaap_source": sid, "gaap_in_that_filing": g,
                          "basis": CO_BASIS.get(y, "net income without special items, as the company published it")}
        else:
            eps[str(y)] = d["eps"]
            de[str(y)] = {"printed": d["eps"], "source": sid, "divided_by": 1, "gaap": d["eps"], "gaap_net": d["net"], "gaap_source": sid, "basis": "GAAP"}
    return eps, {str(y): r4(TEN[sid][y]["rev"] / 1000) for y in sorted(TEN[sid])}, {str(y): TEN[sid][y]["sh"] for y in sorted(TEN[sid])}, de, ds


# ── rule T: annual changes 1998-2007, the decade of the FY2007 10-K, each from the latest 10-K public on 2008-01-04 that reports both years ──
SEG = {}                                           # 10-K -> year -> (agricultural, construction, equipment net sales, equipment operating profit, revenues, pretax)
PT = r"Income (?:\([Ll]oss\) )?of Consolidated Group before Income Taxes"
for sid, last in (("DR1", 1999), ("DR4", 2002), ("DR5", 2003), ("DR6", 2004), ("DR7", 2005), ("DR8", 2006), ("DR13", 2007), ("DR20", 2008), ("DR28", 2009)):
    s = sec(sid, r"^Unaffiliated customers:" if sid not in ("DR1",) else r"^Agricultural equipment net sales \|", 0)
    s = (sid, s[1] - 1, s[2])
    AG = "Agricultural equipment" if sid != "DR28" else r"Agriculture and turf"
    ag, cf, tot = row(s, AG + r" net sales\*{0,3}", 3), row(s, r"Construction (?:equipment|and forestry) net sales\*{0,3}", 3), row(s, "Total net sales", 3)
    aft = r"^Operating profit"
    ops = [row(s, AG + r"\*{0,3}", 3, aft), row(s, r"Construction (?:equipment|and forestry)\*{0,3}", 3, aft)] + ([row(s, r"Commercial and consumer equipment\*{0,3}", 3, aft)] if sid != "DR28" else [])
    i = sec(sid, r"^STATEMENT OF CONSOLIDATED INCOME", 0)
    pt, rv = row(i, PT, 3), row(i, "Total", 3)
    SEG[sid] = {last - k: (ag[k], cf[k], tot[k], sum(o[k] for o in ops), rv[k], pt[k]) for k in range(3)}
for sid, last in (("DR2", 2000), ("DR3", 2001)):    # plain text
    B = r"^OPERATING SEGMENTS"
    ag, tot = trow(sid, r"Agricultural equipment net sales[ .]*", 3, B), trow(sid, r"Total net sales[ .]*", 3, B)
    cf = trow(sid, r"Construction equipment net sales[ .]*", 3, B) if sid == "DR2" else trow(sid, r"net sales[ .]*", 3, r"^Construction and forestry$")
    P = r"^Operating profit \(loss\)$"
    ops = [trow(sid, n + r"\**[ .]*", 3, P) for n in ("Agricultural equipment", "Commercial and consumer equipment", r"Construction (?:equipment|and forestry)")]
    pt, rv = trow(sid, PT + r"[ .]*", 3, r"STATEMENT OF CONSOLIDATED INCOME"), trow(sid, r"Total\.*", 3, r"^Net Sales and Revenues$")
    SEG[sid] = {last - k: (ag[k], cf[k], tot[k], sum(o[k] for o in ops), rv[k], pt[k]) for k in range(3)}
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("ag_sales", 1), ("cf_sales", 1), ("sales", 1), ("eop_margin", 10), ("pt_margin", 10))}
PAIR = {1998: "DR1", 1999: "DR2", 2000: "DR3", 2001: "DR4", 2002: "DR5", 2003: "DR6", 2004: "DR7", 2005: "DR8", 2006: "DR13", 2007: "DR13"}
for y, sid in PAIR.items():
    p, q = SEG[sid][y - 1], SEG[sid][y]
    for k, i in (("ag_sales", 0), ("cf_sales", 1), ("sales", 2)):
        RT[k]["raw"][str(y)] = {"source": sid, "x": [p[i], q[i]]}
    RT["eop_margin"]["raw"][str(y)] = {"source": sid, "x": [p[3], q[3]], "s": [p[2], q[2]]}
    RT["pt_margin"]["raw"][str(y)] = {"source": sid, "x": [p[5], q[5]], "s": [p[4], q[4]]}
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
RELEASES = [("Q3 FY07", "DR9"), ("Q4 FY07", "DR12"), ("Q1 FY08", "DR14"), ("Q2 FY08", "DR15"), ("Q3 FY08", "DR17"), ("Q4 FY08", "DR19"), ("Q1 FY09", "DR21"), ("Q2 FY09", "DR23"),
            ("Q3 FY09", "DR25"), ("Q4 FY09", "DR27")]
OUTLOOK = {   # one sentence of the release on its markets
    "DR9": "We remain quite optimistic about these developments and believe they hold considerable promise for the company, its investors and others with a stake in our continued success.",
    "DR12": "In 2007, Deere benefited from an improving global farm economy yet saw weakening in the construction, forestry, commercial and consumer sectors, chiefly as a result of the U.S. housing downturn.",
    "DR14": "At the same time, the company remains in a prime position to benefit from powerful trends sweeping the world, such as growing affluence, increasing demand for food and infrastructure, and the rising use of biofuels.",
    "DR15": "Escalating raw-material costs and the availability of various parts and components are expected to have an impact on operations for the balance of the year.",
    "DR17": "Escalating raw material costs are expected to have an impact on margins for the quarter.",
    "DR19": "the outlook for the year ahead is highly uncertain and its impact on John Deere’s operations is difficult to assess",
    "DR21": "The outlook for the coming year remains unusually uncertain, especially with respect to foreign exchange, and the outlook’s impact on the company’s sales and earnings difficult to assess.",
    "DR23": "The outlook for market conditions over the remainder of the year remains highly uncertain and the impact on the company’s sales and earnings is difficult to assess.",
    "DR25": "Affecting fourth quarter results will be significant production cutbacks that are being made in line with retail demand.",
    "DR27": "Sales are expected to be helped by aggressive inventory reductions in the previous year that position the company to align production with retail demand."}
ITEMS = {
    "DR9": "none listed", "DR12": "none listed", "DR14": "none listed", "DR15": "none listed", "DR17": "none listed", "DR21": "none listed",
    "DR19": "about $50M pretax to close a facility in Canada is in the quarter",
    "DR23": "none listed for the quarter; about $50M pretax of voluntary separations is expected in the second half of 2009", "DR25": "$16M pretax of voluntary separations is in the quarter, and about $85M is expected in the fourth",
    "DR27": "$364.8M pretax ($321.8M after tax, $0.76 a share) for the goodwill impairment and voluntary separations is in the quarter; without it the company states $0.23 a share"}
need("DR27", "Without the items, earnings for the quarter would have been $99.0 million, or $0.23 per share.")
need("DR27", "Affecting fourth-quarter 2009 results were charges of $364.8 million pretax and $321.8 million after-tax, or $0.76 per share")
need("DR19", "The quarter’s results included pretax expenses of approximately $50 million to close a facility in Canada")
need("DR23", "Voluntary employee separations related to the new organizational structure are currently expected to result in pretax charges of approximately $50 million in the second half of 2009.")
need("DR25", "Voluntary employee separations related to the new organizational structure resulted in pretax charges of $16 million in the third quarter and will be approximately $85 million in the fourth quarter.")
QEND = {1: "January 31", 2: "April 30", 3: "July 31", 4: "October 31"}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
out, by, FYT, fy_gaap = [], {}, {}, {}
for qn, sid in RELEASES:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    s = sec(sid, rf"^(?:{QN[q]} Quarter(?: and)? {fy} Press Release|{QN[q]} Quarter (?:and )?.*Press Release)", 0, r"^STATEMENT OF CONSOLIDATED INCOME")
    turf = any(norm(l).startswith("Agriculture and turf net sales") for l in ROWS[sid][s[1]:s[2]])
    n = 2 if q == 1 else 4                         # the quarter and the year-ago one, then the year to date
    AG = r"Agriculture and turf" if turf else "Agricultural equipment"
    P = r"^Operating profit"
    ag, cf, ns = row(s, AG + r" net sales ?\*{0,3}", n), row(s, r"Construction and forestry net sales ?\*{0,3}", n), row(s, r"Total net sales ?\*{0,3}", n)
    cc = [0.0] * n if turf else row(s, r"Commercial and consumer equipment net sales ?\*{0,3}", n)
    cr, ot, rv = row(s, "Credit revenues", n), row(s, "Other revenues", n), row(s, r"Total net sales and revenues ?\*{0,3}", n)
    assert all(abs(ag[i] + cc[i] + cf[i] - ns[i]) <= 1 and abs(ns[i] + cr[i] + ot[i] - rv[i]) <= 1 for i in range(n)), (qn, "divisions")
    lab = [AG + r" ?\*{0,3}", r"Construction and forestry ?\*{0,3}"] + ([] if turf else [r"Commercial and consumer equipment ?\*{0,3}"])
    eo = [row(s, x, 2, P) for x in lab]
    eop = [sum(o[i] for o in eo) for i in (0, 1)]
    st = sec(sid, r"^STATEMENT OF CONSOLIDATED INCOME", 0, r"^STATEMENT OF CONSOLIDATED INCOME|^(?:CONDENSED )?CONSOLIDATED|^CONDENSED CONSOLIDATED")
    tot, pt = row(st, "Total", 2), row(st, PT, 2)
    assert all(abs(tot[i] - rv[i]) <= 1 for i in (0, 1)), (qn, tot, rv)
    if any(norm(l).startswith("Continuing operations |") for l in ROWS[sid][st[1]:st[2]]):
        ep = row(st, "Continuing operations", 2, r"^Diluted:?$")
    else:
        ep = row(st, r"(?:Net income(?: \(loss\))? ?[-–—] ?diluted|Diluted)", 2, "^Per Share Data")
    sh = row(st, r"Diluted", 1, r"^Average Shares Outstanding")[0]
    b = sec(sid, r"^CONDENSED CONSOLIDATED BALANCE SHEET", 0, r"^STATEMENT OF CONSOLIDATED CASH FLOWS")
    e = sec(sid, r"^CONDENSED BALANCE SHEET", 0)
    k_ = 2 if q == 4 else 3                        # columns a side: the quarter-end first
    def equip(lab):                                 # equipment operations = consolidated less financial services (a blank cell leaves no column in the row)
        sid_, a_, z_ = e
        l = next(l for l in ROWS[sid_][a_:z_] if re.match(lab, norm(l)))
        v = [num(norm(c)) for c in l.split(" | ")[1:] if is_num(norm(c))]
        need(sid_, l)
        return round(row(b, lab, 1)[0] - v[-k_], 1)
    debt, cash = equip("Short-term borrowings") + equip("Long-term borrowings"), equip("Cash and cash equivalents") + equip("Marketable securities")
    fs = row(b, "Short-term borrowings", 1)[0] + row(b, "Long-term borrowings", 1)[0] - debt
    c = sec(sid, r"^STATEMENT OF CONSOLIDATED CASH FLOWS", 0)
    cx, bb = row(c, "Purchases of property and equipment", 2), row(c, "Repurchases of common stock", 1)[0] if any(norm(l).startswith("Repurchases of common stock |") for l in ROWS[sid][c[1]:c[1] + 60]) else 0.0
    per = {1: qn, 2: f"the first six months of FY{fy % 100:02d}", 3: f"the first nine months of FY{fy % 100:02d}", 4: f"FY{fy % 100:02d}"}[q]
    m = lambda x, r: x / r * 100
    raw = {"ag_m": ag[0], "ag_prior_m": ag[1], "cf_m": cf[0], "cf_prior_m": cf[1], "ns_m": ns[0], "ns_prior_m": ns[1], "eop_m": eop[0], "eop_prior_m": eop[1],
           "rev_m": tot[0], "rev_prior_m": tot[1], "pt_m": pt[0], "pt_prior_m": pt[1]}
    f = f_(sid)
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": pub(sid), "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "ag_label": "Agriculture and turf" if turf else "Agricultural equipment",
         "sales_b": r4(ns[0] / 1000), "sales_pct": pct(ns[1], ns[0]), "ag_pct": pct(ag[1], ag[0]), "cf_pct": pct(cf[1], cf[0]),
         "eop_margin": round(m(eop[0], ns[0]), 2), "eop_margin_bp": round((m(eop[0], ns[0]) - m(eop[1], ns[1])) * 100 + 0.0, 1),
         "pt_margin": round(m(pt[0], tot[0]), 2), "pt_margin_bp": round((m(pt[0], tot[0]) - m(pt[1], tot[1])) * 100 + 0.0, 1),
         "rev_b": r4(rv[0] / 1000), "rev_pct": pct(rv[1], rv[0]),
         "eps_q": r4(ep[0] / f), "eps_q_prior": r4(ep[1] / f), "eps_printed": ep, "per_share_divided_by": f, "diluted_shares_m": round(sh * f, 1), "diluted_shares_printed_m": sh,
         "items_note": ITEMS[sid], "net_debt_m": round(debt - cash, 1), "fs_debt_m": round(fs, 1), "net_debt_date": f"{QEND[q]}, {fy}",
         "capex_note": f"purchases of property and equipment ${abs(cx[0]):,.0f}M in {per} against ${abs(cx[1]):,.0f}M a year earlier", "buyback_note": f"${abs(bb):,.0f}M of common stock repurchased in {per}" if bb else f"no repurchase of common stock in {per}",
         "outlook": need(sid, OUTLOOK[sid]), "next_print": f"Q{q % 4 + 1} FY{(fy + (q == 4)) % 100:02d} results (the next quarterly release)"}
    ago = by.get(f"Q{q} FY{fy % 100 - 1:02d}")
    if ago:                                        # each year-ago quarter is that quarter's own release
        a = ago["raw"]
        assert a["ns_m"] == ns[1] and a["cf_m"] == cf[1] and abs(a["rev_m"] - tot[1]) < 0.06 and abs(a["pt_m"] - pt[1]) < 0.06 and abs(a["eop_m"] - eop[1]) <= 1, (qn, a, raw)
        assert abs(ago["eps_q"] - ep[1] / f) < 0.0051 and (turf or a["ag_m"] == ag[1]), (qn, ago["eps_q"], ep)
        if turf and not ago["ag_label"].startswith("Agriculture and"):
            assert abs(a["ag_m"] + ago["cc_m"] - ag[1]) <= 1, (qn, "the two divisions combined")
    p["cc_m"] = cc[0]
    if q == 4:
        y = sec(sid, r"^STATEMENT OF CONSOLIDATED INCOME", 1)
        yt, yp, yx = row(y, "Total", 2), row(y, PT, 2), row(y, r"Provision for income taxes", 2)
        ye = row(y, "Continuing operations", 2, r"^Diluted:?$")[0] if sid == "DR12" else row(y, r"(?:Net income(?: \(loss\))? ?[-–—] ?diluted|Diluted)", 2, "^Per Share Data")[0]
        ys = row(y, "Diluted", 2, r"^Average Shares Outstanding")
        fy_gaap[str(fy)] = r4(ye / f)
        ytd = [x for x in out if x["fy"] == fy]
        if len(ytd) == 3:
            assert abs(sum(x["raw"]["ns_m"] for x in ytd) + ns[0] - ns[2]) <= 1.5 and abs(sum(x["raw"]["rev_m"] for x in ytd) + tot[0] - yt[0]) < 0.3, (qn, "quarters")
        gr = [[AG_N, v[2], pct(v[3], v[2])] for AG_N, v in ((p["ag_label"], ag), ("Commercial and consumer", cc), ("Construction and forestry", cf), ("Credit", cr), ("Other", ot)) if v[2]]
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": CO[fy][1] if fy in CO else r4(ye / f), "revenue_usd_b": r4(rv[2] / 1000), "diluted_shares_m": round(ys[0] * f, 1), "sales_growth": pct(rv[3], rv[2]),
                          "equipment_sales_b": r4(ns[2] / 1000), "pretax_margin": round(yp[0] / yt[0] * 100, 2), "pretax_margin_note": f"income of the consolidated group before income taxes, ${yp[0]:,.0f}M on ${yt[0]:,.0f}M of net sales and revenues",
                          **({"eps_source": CO[fy][0], "eps_note": f"without the goodwill impairment and voluntary separations (${ye:.2f} with them)"} if fy in CO else {}), "tax_rate": r4(yx[0] / yp[0]), "tax_note": f"${yx[0]:,.0f}M on the same income", "groups": gr, "groups_basis": f"FY{fy % 100:02d} net sales and revenues by line, $M ({sid})"}
    by[qn] = p
    out.append(p)

# ── outlooks: next quarter and full year equipment sales in percent, with the currency effect they include, and the year's net income in dollars ──
G = {   # source: fiscal year, (next quarter, growth, currency points or None), (full-year growth, currency points or None), net income $M or None, the sentences
    "DR9": (2007, ("Q4 FY07", 16, 3), (7, None), 1700, ["Company equipment sales are projected to increase by about 16 percent for the fourth quarter and 7 percent for the full year.",
            "Included in the fourth-quarter forecast is about 5 percentage points due to sales made by LESCO, Inc., and 3 points of positive currency translation.", "For the full year, Deere’s net income is forecast to be about $1.700 billion."]),
    "DR12": (2008, ("Q1 FY08", 25, None), (12, None), 2100, ["Company equipment sales are projected to increase by about 12 percent for the full year and to be up approximately 25 percent for the first quarter of 2008.",
             "Deere’s net income is forecast to be about $2.1 billion for 2008 and about $325 million for the first quarter."]),
    "DR14": (2008, ("Q2 FY08", 23, 3), (17, 3), 2200, ["Company equipment sales are projected to increase by about 17 percent for full-year 2008 and to be up approximately 23 percent for the second quarter.",
             "Currency accounts for approximately 3 percent of the sales increase for both periods.", "Deere’s net income is forecast to be about $2.2 billion for the year and in a range of $700 million to $725 million for the second quarter."]),
    "DR15": (2008, ("Q3 FY08", 20, 4), (20, 5), 2200, ["Company equipment sales are projected to increase by about 20 percent for both the full year and the third quarter of 2008.",
             "Included in the forecast is about 5 percent of currency translation impact for the year and about 4 percent for the quarter.", "Deere’s net income is forecast to be about $2.2 billion for full-year 2008 and in a range of $550 million to $575 million for the third quarter."]),
    "DR17": (2008, ("Q4 FY08", 29, 3), (21, 5), None, ["Company equipment sales are projected to increase by about 21 percent for the full year and 29 percent for the fourth quarter of 2008.",
             "Included in the forecast is about 5 percent of currency translation impact for the year and about 3 percent for the quarter.", "Deere’s net income is forecast to be about $425 million for the fourth quarter."]),
    "DR19": (2009, ("Q1 FY09", 7, -6), (0, -6), 1900, ["company equipment sales are projected to be about flat for the full year of 2009 and up about 7 percent for the first quarter.",
             "Included in the forecast is a negative currency-translation impact of about 6 percent for both the full year and first quarter.", "Deere’s net income is forecast to be about $1.9 billion for 2009 and about $275 million for the first quarter."]),
    "DR21": (2009, ("Q2 FY09", -9, -6), (-8, -6), 1500, ["Company equipment sales are projected to be down about 8 percent for the full year and down about 9 percent for the second quarter.",
             "Included is a negative currency-translation impact of about 6 percent for both the year and second quarter.", "Deere’s net income is expected to be about $1.5 billion for 2009, with more risk on the downside at this time."]),
    "DR23": (2009, ("Q3 FY09", -26, -6), (-19, -5), 1100, ["Company equipment sales are projected to be down about 19 percent for the full year and down about 26 percent for the third quarter",
             "translation impact of about 5 percent for the year and about 6 percent for the quarter.", "Deere’s net income is expected to be about $1.1 billion for 2009, with more risk on the downside."]),
    "DR25": (2009, ("Q4 FY09", -34, -1), (-21, -4), 1100, ["Company equipment sales are projected to be down about 21 percent for the full year and down about 34 percent for the fourth quarter, including a negative currency-translation impact of about 4 percent for the year and about 1 percent for the quarter.",
             "Deere’s net income is anticipated to be approximately $1.1 billion for 2009, despite the largest expected single-year sales decline in at least 50 years."]),
    "DR27": (2010, ("Q1 FY10", -10, 3), (-1, 1), 900, ["Company equipment sales are projected to be down about 1 percent for fiscal 2010 and be down about 10 percent for the first quarter compared with the same periods a year ago.",
             "This includes a favorable currency-translation impact of about 1 percent for the year and about 3 percent for the quarter.", "Deere’s net income is anticipated to be approximately $900 million for 2010."])}
GUIDES = []
for qn, sid in RELEASES:
    fy, (nq, g, x), (yg, yx), ni, words = G[sid]
    p = by[qn]
    GUIDES.append({"published": pub(sid), "source": sid, "doc": f"{qn} release", "fy": fy, "next_q": nq, "q_sales_pct": g, "q_currency_pp": x, "q_sales_lc": g - (x or 0),
                   "fy_sales_pct": yg, "fy_currency_pp": yx, "ni_m": ni, "shares_m": p["diluted_shares_m"], "eps": None if ni is None else round(ni / p["diluted_shares_m"], 3),
                   "quotes": [need(sid, w).strip("“”") for w in words]})

# ── dividends, the split, notes shown until the next release ──
DIV = [{"published": pub("DR10"), "source": "DR10", "quarterly": 0.25, "printed": 0.50, "divided_by": 2,
        "quote": need("DR10", "The increase in the quarterly dividend rate, from 44 cents to 50 cents per pre-split share"), "note": "$0.25 a quarter ($0.50 before the split)"},
       {"published": pub("DR16"), "source": "DR16", "quarterly": 0.28, "printed": 0.28, "divided_by": 1,
        "quote": need("DR16", "In another action, the Deere board declared a dividend payment of 28 cents a share"), "note": "$0.28 a quarter"}]
need("DR28", "Dividends declared per share | .28 | .28 | .28 | .28")
SPLITS = [{"published": pub("DR11"), "effective": SPLIT, "ratio": 2, "source": "DR11", "quote": need("DR11", "The stock dividend will be distributed on Monday, December 3, 2007, to stockholders of record as of the close of business on Monday, November 26, 2007.")}]
NOTES = [{"published": pub(s), "source": s, "topic": "quarter", "text": t, "quote": need(s, w)} for s, t, w in (
    ("DR18", "after the outlook, the closing of the Welland factory", "the Company expects that closure of this plant will result in a fourth quarter charge, which is not reflected in the above forecast."),
    ("DR22", "after the outlook, the cost of combining two divisions", "Implementation of these changes is expected to result in pre-tax charges of approximately $25 million to be recorded primarily in the company’s fourth quarter of 2009."),
    ("DR24", "after the outlook, the cost of combining two divisions, revised", "are currently expected to result in pretax expenses of approximately $100 million primarily in the fourth quarter of 2009."),
    ("DR26", "after the outlook, a goodwill impairment of about $300 million after tax", "This goodwill charge was not included in the Company’s net income outlook of approximately $1.1 billion disclosed in the third quarter Quarterly Report on Form 10-Q"))]

# ── vintages ──
AGQ = "Sales are also influenced by general economic conditions, farm land prices, farmers’ debt levels"
WHY = {"DR13": ["Deere & Company (Company) and its subsidiaries (collectively called John Deere) have operations which are categorized into four major business segments.",
                "Sales of agricultural equipment, particularly in the United States and Canada, are affected by total farm cash receipts, which reflect levels of farm commodity prices, acreage planted, crop yields and the amount and timing of government payments.",
                "General economic conditions can affect the demand for the Company’s equipment as well."],
       "DR20": ["", "Sales of agricultural equipment are affected by total farm cash receipts, which reflect levels of farm commodity prices, acreage planted, crop yields and governmental policies, including the amount and timing of government payments.",
                "Conditions in the global financial markets and general economy materially affect the Company’s results of operations."],
       "DR28": ["", "Sales of agricultural equipment are affected by total farm cash receipts, which reflect levels of farm commodity prices, acreage planted, crop yields and governmental policies, including the amount and timing of government payments.",
                "Conditions in the global financial markets and general economy materially affect the Company’s results of operations."]}
VINT = []
for sid in SRC:                                     # no 10-K read calls the business cyclical (the FY1998 one is not a source)
    assert SRC[sid][1] != "tenk" or not re.search(r"\bcyclical", TXT[load(sid)], re.I), (sid, "the word cyclical")
for sid, y in TEN_K.items():
    eps, rev, sh, de, ds = history(sid)
    i = sec(sid, r"^STATEMENT OF CONSOLIDATED INCOME", 0)
    pt, tx, rv = row(i, PT, 3), row(i, "Provision for income taxes", 3), row(i, "Total", 3)
    s = sec(sid, r"^Unaffiliated customers:", 0)
    ns = row(s, "Total net sales", 3)
    names = [("Agricultural equipment", r"Agricultural equipment net sales"), ("Commercial and consumer", r"Commercial and consumer equipment net sales")] if y < 2009 else [("Agriculture and turf", r"Agriculture and turf net sales\*{0,3}")]
    gr = [(n, row(s, lab, 3)) for n, lab in names + [("Construction and forestry", r"Construction and forestry net sales"), ("Credit", "Credit revenues"), ("Other", r"Other revenues\*?")]]
    assert abs(sum(v[0] for _, v in gr) - TEN[sid][y]["rev"]) <= 1 and abs(ns[0] - TEN[sid][y]["ns"]) <= 1, (sid, gr)
    ws = [need(sid, w) for w in WHY[sid][1:]]
    why = "DURABLE: no 10-K read to date calls the business cyclical; the FY%d Form 10-K says '%s' and '%s'" % (y, ws[0].rstrip("."), ws[1].rstrip("."))
    VINT.append({"published": pub(sid), "doc": SRC[sid][2], "sources": [sid] + co_sources(de), "fy_label": f"FY{y % 100:02d}", "company": "Deere & Company", "exchange": "NYSE", "symbol": "DE",
                 "business_line": "agricultural, turf and construction equipment, with a finance arm" if y == 2009 else "agricultural, lawn and construction equipment, with a finance arm",
                 "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds, "equipment_sales_b": r4(ns[0] / 1000),
                 "normalization": normalization(eps),
                 "one_off_test": {k: {"source": x[0], "item_m": x[1], "income_m": x[2], "note": x[3]} for k, x in ONE_OFF.items() if k in eps and int(k) <= y and int(k) not in CO},
                 "prev_fy_sales_growth": pct(TEN[sid][y - 1]["rev"], TEN[sid][y]["rev"]), "prev_fy_pretax_margin": round(pt[0] / rv[0] * 100, 2),
                 "prev_fy_pretax_margin_note": f"income of the consolidated group before income taxes, ${pt[0]:,.0f}M on ${rv[0]:,.0f}M of net sales and revenues",
                 "tax_rate": r4(tx[0] / pt[0]), "tax_note": f"${tx[0]:,.0f}M on the same income ({sid})", "why": why,
                 "groups": [[n, v[0], pct(v[1], v[0])] for n, v in gr], "groups_basis": f"FY{y % 100:02d} net sales and revenues by line, $M ({sid})"})
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        assert abs(fy_gaap[y] - v["eps_detail"][y]["gaap"]) < 0.0051 and v["revenue_usd_b"][y] == a["revenue_usd_b"] and abs(v["eps_normalized"][y] - a["eps_normalized"]) < 0.0051 and v["diluted_shares_m"][y] == a["diluted_shares_m"], (y, a)
        assert v["prev_fy_pretax_margin"] == a["pretax_margin"] and v["tax_rate"] == a["tax_rate"] and v["groups"] == a["groups"] and v["equipment_sales_b"] == a["equipment_sales_b"], (y, v["groups"], a["groups"])

# ── prices: the quarterly highs and lows the 10-Ks print (fiscal quarters), against Yahoo's; before the split, halved ──
pc, off_ = 0, []
def qdays(y, i):
    a, z = [(f"{y-1}-11-01", f"{y}-01-31"), (f"{y}-02-01", f"{y}-04-30"), (f"{y}-05-01", f"{y}-07-31"), (f"{y}-08-01", f"{y}-10-31")][i]
    return [d for d in DAYS if a <= d <= z]
def compare(sid, y, hi, lo):
    global pc
    for i in range(4):
        ds_ = qdays(y, i)
        for v, w, x in ((hi[i] / f_(sid), max(PX[d][0] for d in ds_), max(PX[d][2] for d in ds_)), (lo[i] / f_(sid), min(PX[d][1] for d in ds_), min(PX[d][2] for d in ds_))):
            pc += 1                                # the FY2008 and FY2009 10-Ks print the high and low of closing prices
            if abs(v / w - 1) > 0.012 and abs(v / x - 1) > 0.012:
                off_.append((y, i + 1, round(v, 2), round(w, 2)))
for sid, y in (("DR5", 2003), ("DR7", 2005), ("DR13", 2007), ("DR28", 2009)):
    sx = sec(sid, r"^Common stock per share sales prices from New York Stock Exchange", 0)
    for k, yy in enumerate((y, y - 1)):
        a = None if k == 0 else rf"^{yy}\*? "
        seen, rows_ = 0, {}
        for l in ROWS[sid][sx[1]:sx[1] + 14]:
            r = [norm(c) for c in l.split(" | ")]
            if r[0] in ("High", "Low") and len(r) >= 5:
                rows_.setdefault(r[0], []).append([num(c) for c in r[1:5]]); need(sid, l)
        compare(sid, yy, rows_["High"][k], rows_["Low"][k])
for y in (2001, 2000):
    compare("DR3", y, trow("DR3", r"High[ .]*", 4, rf"^{y} Market price$"), trow("DR3", r"Low[ .]*", 4, rf"^{y} Market price$"))
need("DR20", "October 31, 2008 closing common stock price of $38.56 per share"), need("DR28", "October 31, 2009 closing common stock price of $45.55 per share")
assert round(PX["2008-10-31"][2], 2) == 38.56 and round(PX["2009-10-30"][2], 2) == 45.55
print("price checks:", pc, "off by more than 1.2%:", off_)

for p in out:
    p.pop("cc_m")
facts = {
    "_doc": "Dated facts for the DE retrospectives (Deere & Company). Generated by retro/generators/de/gen_de.py from the filings: do not edit by hand (retro/README.md, 'DE').",
    "ticker": "DE", "company": "Deere & Company", "sources": SOURCES,
    "rule_t": RT, "history_vintages": VINT, "prints": out, "guides": GUIDES, "dividends": DIV, "events": [], "company_names": [], "splits": SPLITS, "notes": NOTES,
    "price_basis": "Yahoo's DE series is adjusted for the 2-for-1 split of 2007-12-04, before every date built, so a close from that day is the price as traded; no distribution falls in the window"}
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
