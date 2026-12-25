#!/usr/bin/env python3
"""
Generate retro/facts/GD.json (General Dynamics Corporation, NYSE: GD, CIK 40533) from the company's SEC filings (retro/README.md, "GD").

    python3 retro/tools/edgar.py index 40533 DIR
    python3 retro/tools/edgar.py fetch 40533 DIR --from 1997-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 40533 DIR --from 2001-01-01 --to 2009-12-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 40533 DIR --from 2006-04-01 --to 2009-12-31 --forms 10-Q
    python3 -I retro/generators/gd/gen_gd.py DIR          # -> retro/facts/GD.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing, and every quotation is asserted word for word. The generator asserts: the four
groups add to revenue and to backlog; each year-ago quarter equals that quarter's own release; the quarters add to the year; each full year agrees
between the Q4 release and the 10-K that follows; and the quarterly high and low prices of the 10-Ks agree with Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002.

Splits. The 2-for-1 splits of 1998-04-03 and 2006-03-27 (Yahoo): a per-share figure printed before the second is halved here and a share count
doubled, each with its printed value and source beside it ('eps_detail', 'shares_detail'). No figure used was printed on the basis before the first.

Extending: append the later filings to SRC, PRINTS, GUIDES, GROUPS_WORDS and the vintages and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "GD.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
SPLIT = "2006-03-27"
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "GD1": ("0000950133-98-000793", "tenk", "FY1997 Form 10-K (exhibit 13)", "price check only: the quarterly high and low prices of 1996 and 1997"),
    "GD2": ("0000950133-00-001131", "tenk", "FY1999 Form 10-K (exhibit 13)", "price check only: the quarterly high and low prices of 1998 and 1999"),
    "GD3": ("0000950133-01-001070", "tenk", "FY2000 Form 10-K (exhibit 13)", "rule T's 1997 changes"),
    "GD4": ("0000950133-02-001284", "tenk", "FY2001 Form 10-K405 (exhibit 13)", "1997 revenue, diluted EPS and shares; 1999, 2000 and 2001 diluted EPS before favorable tax benefits; rule T's 1998 changes"),
    "GD5": ("0000950133-03-000908", "tenk", "FY2002 Form 10-K/A (exhibit 13)", "1998 revenue, diluted EPS and shares; rule T's 1999 changes"),
    "GD6": ("0000950133-04-000738", "tenk", "FY2003 Form 10-K", "1999 revenue and shares, and diluted EPS as reported; rule T's 2000 changes"),
    "GD7": ("0001193125-05-042255", "tenk", "FY2004 Form 10-K", "2000 revenue and shares, and diluted EPS as reported; rule T's 2001 changes"),
    "GD8": ("0001193125-06-044567", "tenk", "FY2005 Form 10-K", "2001 revenue and shares, and diluted EPS as reported; rule T's 2002 changes"),
    "GD9": ("0001193125-06-148916", "eightk", "Q2 2006 results (8-K)", "check only: total backlog on the definition before the Q4 2006 release"),
    "GD10": ("0001193125-06-209817", "eightk", "Q3 2006 results (8-K)", "check only: total backlog on the definition before the Q4 2006 release"),
    "GD11": ("0001193125-07-011453", "eightk", "Q4 and full-year 2006 results (8-K)", "check only: the year-ago quarter as first reported"),
    "GD12": ("0001193125-07-011912", "eightk", "2007 outlook given to analysts (8-K, Item 7.01)", "the first 2007 guide: revenues and diluted EPS"),
    "GD13": ("0001193125-07-037776", "tenk", "FY2006 Form 10-K", "the FY2006 history vintage: 2002-2006; rule T's 2003-2006 changes; the $0.23 quarterly dividend; the business and demand sentences"),
    "GD14": ("0001193125-07-089627", "eightk", "Q1 2007 results (8-K)", "check only: the year-ago quarter as first reported"),
    "GD15": ("0001193125-07-099496", "tenq", "Q1 2007 Form 10-Q", "the $0.29 quarterly dividend"),
    "GD16": ("0001193125-07-161313", "eightk", "Q2 2007 results (8-K)", "the Q2 2007 print and EPS guide"),
    "GD17": ("0001193125-07-224322", "eightk", "Q3 2007 results (8-K)", "the Q3 2007 print, EPS guide and revenue level for 2007"),
    "GD18": ("0001193125-07-230927", "tenq", "Q3 2007 Form 10-Q", "sales growth by group expected for 2007 (display only)"),
    "GD19": ("0001193125-08-010177", "eightk", "Q4 and full-year 2007 results (8-K)", "the Q4 2007 print, the 2007 figures and the 2008 EPS guide"),
    "GD20": ("0001193125-08-035841", "tenk", "FY2007 Form 10-K", "the FY2007 history vintage: 2003-2007; sales growth by group expected for 2008 (display only); the business and demand sentences"),
    "GD21": ("0001193125-08-087498", "eightk", "Q1 2008 results (8-K)", "the Q1 2008 print"),
    "GD22": ("0001193125-08-104222", "tenq", "Q1 2008 Form 10-Q", "the $0.35 quarterly dividend; sales growth by group (display only)"),
    "GD23": ("0001193125-08-155892", "eightk", "Q2 2008 results (8-K)", "the Q2 2008 print and EPS guide"),
    "GD24": ("0001193125-08-166642", "tenq", "Q2 2008 Form 10-Q", "sales growth by group expected for 2008 (display only)"),
    "GD25": ("0001193125-08-214096", "eightk", "Q3 2008 results (8-K)", "the Q3 2008 print"),
    "GD26": ("0001193125-08-224299", "tenq", "Q3 2008 Form 10-Q", "sales growth by group expected for 2008 (display only)"),
    "GD27": ("0001193125-09-012680", "eightk", "Q4 and full-year 2008 results (8-K)", "the Q4 2008 print, the 2008 figures and the 2009 EPS guide"),
    "GD28": ("0001193125-09-033556", "tenk", "FY2008 Form 10-K", "the FY2008 history vintage: 2004-2008; sales growth by group expected for 2009 (display only); the business and demand sentences"),
    "GD29": ("0001193125-09-045441", "eightk", "Gulfstream production cut (8-K)", "the lower 2009 EPS guide"),
    "GD30": ("0001193125-09-091200", "eightk", "Q1 2009 results (8-K)", "the Q1 2009 print"),
    "GD31": ("0001193125-09-100091", "tenq", "Q1 2009 Form 10-Q", "the $0.38 quarterly dividend; sales growth by group (display only)"),
    "GD32": ("0001193125-09-157708", "eightk", "Q2 2009 results (8-K)", "the Q2 2009 print and EPS guide"),
    "GD33": ("0001193125-09-163762", "tenq", "Q2 2009 Form 10-Q", "sales growth by group expected for 2009 (display only)"),
    "GD34": ("0001193125-09-215691", "eightk", "Q3 2009 results (8-K)", "the Q3 2009 print and EPS guide"),
    "GD35": ("0001193125-09-222060", "tenq", "Q3 2009 Form 10-Q", "sales growth by group expected for 2009 (display only)"),
}
CHECK_ONLY = {k for k, v in SRC.items() if v[3].startswith(("check only", "price check only"))}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder = SRC[sid][:2]
    pats = {"tenk": ("EX-13*", "10-K*__*"), "tenq": ("10-Q__*",), "eightk": ("EX-99.1__*", "8-K__*")}[folder]
    for p in pats:
        fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, p)) if not f.endswith(".htm")]
        fs = [f for f in fs if not (f.endswith(".rows.txt") and f[:-9] in fs)]          # a plain-text exhibit: the file itself, line by line
        if fs:
            break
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
    c = c.replace("$", "").replace(",", "").strip()
    if c in ("-", "–", "—"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c.rstrip("%"))


is_num = lambda c: re.fullmatch(r"\$?\s*\(?\s*[\d,]*\.?\d+\s*\)?%?", c) is not None or c in ("-", "–", "—")


def row(sid, label, n, after=None, nth=0):
    """The first n numbers of the first row whose first cell matches the label, after the nth row matching 'after' (-1: the last)."""
    load(sid)
    a = 0
    if after:
        hits = [i for i, l in enumerate(ROWS[sid]) if re.search(after, norm(l), re.I)]
        assert hits, (sid, "no row matches", after)
        a = hits[nth] + 1
    for line in ROWS[sid][a:]:
        r = [norm(c) for c in line.split(" | ")]
        if re.fullmatch(label, r[0], re.I):
            v = [c for c in r[1:] if is_num(c)]
            if len(v) >= n:
                need(sid, line)
                return [num(c) for c in v[:n]]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers after {after!r}")


# ── prices: Yahoo's series is on today's basis; no split is recorded after 2006-03-27 ──
def prices():
    c = retro_tool.chart("GD")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): v["numerator"] / v["denominator"] for v in c["events"]["splits"].values()}
    assert sp == {"1994-04-11": 2.0, "1998-04-03": 2.0, SPLIT: 2.0}, sp
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}


PX = prices()
DAYS = sorted(PX)


def published(sid):
    r = ACC[SRC[sid][0]]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    assert r[0] <= "2009-12-31", (sid, "outside the range")
    if (t.hour, t.minute) == (0, 0):
        return r[0], f"{r[0]} (EDGAR gives the filing date only)", None
    d = t.date().isoformat()
    if t.hour >= 16:
        return next(x for x in DAYS if x > d), f"accepted {d} {t:%H:%M} ET, after the close: dated the next trading day", t
    assert d in PX, (sid, d, "not a trading day")
    return d, f"accepted {d} {t:%H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session"), t


SOURCES = {}
for sid, (acc, folder, title, supports) in SRC.items():
    d, how, _ = published(sid)
    SOURCES[sid] = {"published": d, "filed": how, "title": f"General Dynamics Corporation, {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/40533/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
f_ = lambda sid: 2 if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
pct = lambda a, b, n=1: round((b / a - 1) * 100 + 0.0, n)

# ── price check: the quarterly high and low prices the annual reports print ──
QE = {1: ("01-01", "03-31"), 2: ("04-01", "06-30"), 3: ("07-01", "09-30"), 4: ("10-01", "12-31")}
FQ = {2006: ("04-02", "07-02", "10-01"), 2007: ("04-01", "07-01", "09-30"), 2008: ("03-30", "06-29", "09-28")}      # the quarters' ends (the 10-Qs' cover pages); calendar quarters before
checked, worst = 0, (0, None)


def compare(y, q, hi, lo, div, sid):
    global checked, worst
    a, b = (f"{y}-{x}" for x in QE[q])
    if y in FQ:
        e = (f"{y - 1}-12-31",) + tuple(f"{y}-{x}" for x in FQ[y]) + (f"{y}-12-31",)
        ds = [d for d in DAYS if e[q - 1] < d <= e[q]]
    else:
        ds = [d for d in DAYS if a <= d <= b]
    for printed, got in ((hi / div, max(PX[d][0] for d in ds)), (lo / div, min(PX[d][1] for d in ds))):
        e = abs(got / printed - 1)
        checked += 1
        if e > worst[0]:
            worst = (e, f"{y} Q{q} {sid}: {printed:.3f} printed (on today's basis), {got:.3f} at Yahoo")
        if e > 0.015:
            print(f"  price check: {y} Q{q} {sid}: {printed:.3f} printed, {got:.3f} at Yahoo ({e * 100:.1f}%)")


frac = lambda s: sum(float(x) if "/" not in x else int(x.split("/")[0]) / int(x.split("/")[1]) for x in s.split())
for sid, years in (("GD1", (1997, 1996)), ("GD2", (1999, 1998))):
    load(sid)
    i = max(i for i, l in enumerate(ROWS[sid]) if "QUARTERLY DATA" in l)
    y, seen = None, 0
    for l in ROWS[sid][i:i + 60]:
        if re.fullmatch(r"\s*(19\d\d)\s*", l):
            y = int(l)
        m = re.match(r"\s*([1-4])(?:st|nd|rd|th) Quarter\s+(.*)", l)
        if m and seen < 8:
            cells = re.split(r"\s{2,}", re.sub(r"\$\s*", "  ", m[2]).strip())
            compare(y, int(m[1]), frac(cells[-3]), frac(cells[-2]), 2, sid)
            need(sid, l)
            seen += 1
    assert seen == 8, (sid, seen)
for sid, last in (("GD5", 2002), ("GD6", 2003), ("GD7", 2004), ("GD8", 2005), ("GD13", 2006), ("GD20", 2007), ("GD28", 2008)):
    hi, lo = row(sid, "High", 8, r"^Market price range", -1), row(sid, "Low", 8, r"^Market price range", -1)
    for i in range(8):
        compare(last - i // 4, 4 - i % 4, hi[i], lo[i], f_(sid), sid)
load("GD4")
i, y, seen = max(i for i, l in enumerate(ROWS["GD4"]) if "QUARTERLY DATA" in l), None, 0
for l in ROWS["GD4"][i:i + 20]:         # this table has one quarter to a row
    y = int(l) if re.fullmatch(r"\s*20\d\d\s*", l) else y
    m = re.match(r"([1-4])(?:st|nd|rd|th) Quarter \|", l)
    if m:
        c = l.split(" | ")
        compare(y, int(m[1]), num(c[-3]), num(c[-2]), 2, "GD4")
        need("GD4", l)
        seen += 1
assert seen == 8, ("GD4", seen)
print(f"price check: {checked} figures, largest difference {worst[0] * 100:.2f}% ({worst[1]})")

# ── the 10-Ks' five-year tables ──
FIVE = {}
TEN_K = {"GD3": 2000, "GD4": 2001, "GD5": 2002, "GD6": 2003, "GD7": 2004, "GD8": 2005, "GD13": 2006, "GD20": 2007, "GD28": 2008}
AFT = r"^(?:ITEM 6\. )?SELECTED FINANCIAL DATA(?: \(UNAUDITED\))?$|^Selected Financial Data \(Unaudited\)$"
for sid, last in TEN_K.items():
    g = lambda lab, sub=None: row(sid, lab, 5, AFT if sub is None else sub, -1)
    d = {"rev": g("Net sales"), "bl": g("Total backlog"), "tx": g(r"Provision for income taxes(?:, net)?")}
    if sid == "GD3":                  # this table prints operating costs, not operating earnings
        c = g("Operating costs and expenses")
        d["op"] = [a - b for a, b in zip(d["rev"], c)]
    else:
        d["op"] = g("Operating earnings")
    load(sid)
    k = max(i for i, l in enumerate(ROWS[sid]) if re.search(AFT, norm(l)))
    lab = {"GD3": "Diluted", "GD4": "Diluted"}.get(sid)
    diluted = [i for i in range(k, min(k + 60, len(ROWS[sid]))) if re.match(r"Diluted(?: earnings per share)?:?(?: \||$)", ROWS[sid][i])]
    if lab:
        rr = [[num(c) for c in ROWS[sid][i].split(" | ")[1:6]] for i in diluted]
        d["eps"], d["sh"] = rr[0], rr[1]
        need(sid, ROWS[sid][diluted[0]]), need(sid, ROWS[sid][diluted[1]])
    else:
        j = next(i for i in range(diluted[0], min(k + 60, len(ROWS[sid]))) if ROWS[sid][i].startswith("Continuing operations |"))
        assert j == diluted[0] + 1
        d["eps"] = [num(c) for c in ROWS[sid][j].split(" | ")[1:6]]
        s = diluted[-1]
        d["sh"] = [num(c) for c in ROWS[sid][s].split(" | ")[1:6]]
        need(sid, ROWS[sid][j]), need(sid, ROWS[sid][s])
        d["ni"] = g("Earnings from continuing operations")
        d["int"] = g(r"Interest(?: expense)?, net")
        for i in range(5):            # the printed EPS is the printed earnings over the printed shares
            assert abs(d["ni"][i] / d["sh"][i] - d["eps"][i]) < 0.02, (sid, last - i)
    FIVE[sid] = {last - i: {k_: v[i] for k_, v in d.items()} for i in range(5)}

# 1999-2001: the FY2001 annual report compares the three years 'before favorable tax benefits' (settlements with the tax authority)
need("GD4", "Net earnings for 2001 grew 13 percent to $915, before favorable tax benefits, resulting in a per diluted share increase to $4.51 from $4.03 in 2000.")
need("GD4", "Net earnings per diluted share before tax benefits increased 14 percent to $4.03 in 2000 from $3.54 in 1999.")
CO = {1999: 3.54, 2000: 4.03, 2001: 4.51}
for y, b in ((1999, 165), (2000, 90), (2001, 28)):
    d = FIVE["GD4"][y]
    assert abs((d["eps"] - b / d["sh"]) - CO[y]) < 0.011, (y, "the benefit explains the difference")
need("GD4", "The company recognized a non-cash benefit of $28, or $.14 per share, as a result of this adjustment.")
VIEW = ("before favorable tax benefits, as the company published it, on net earnings before the later reclassification of discontinued operations")


def history(tenks):
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, rs = {}, {}, {}, {}, {}, {}
    for y in range(last - 9, last + 1):
        k = next(s for s in tenks if y in FIVE[s])
        d, Y = FIVE[k][y], str(y)
        rev[Y], sh[Y], rs[Y] = r4(d["rev"] / 1000), r4(d["sh"] * f_(k)), k
        ds[Y] = {"printed_m": d["sh"], "source": k, "times": f_(k)}
        gaap = r4(d["eps"] / f_(k))
        if y in CO:
            eps[Y] = r4(CO[y] / f_("GD4"))
            de[Y] = {"figure": eps[Y], "printed": CO[y], "source": "GD4", "divided_by": f_("GD4"), "basis": VIEW, "reported": gaap, "reported_printed": d["eps"], "reported_source": k}
        else:
            eps[Y] = gaap
            de[Y] = {"figure": gaap, "printed": d["eps"], "source": k, "divided_by": f_(k), "basis": "GAAP"}
    src = [tenks[0]] + [s for s in SRC if s != tenks[0] and s in set(rs.values()) | {x["source"] for x in de.values()}]
    return dict(eps_normalized=eps, revenue_usd_b=rev, diluted_shares_m=sh, eps_detail=de, shares_detail=ds, revenue_sources=rs), src


# ── rule T: annual changes 1997-2006, each from the latest 10-K public on 2008-01-04 that tabulates both years ──
PAIR = {1997: "GD3", 1998: "GD4", 1999: "GD5", 2000: "GD6", 2001: "GD7", 2002: "GD8", 2003: "GD13", 2004: "GD13", 2005: "GD13", 2006: "GD13"}
VINT = [["GD13", "GD8", "GD7", "GD6", "GD5", "GD4"], ["GD20", "GD13", "GD8", "GD7", "GD6", "GD5", "GD4"], ["GD28", "GD20", "GD13", "GD8", "GD7", "GD6", "GD5", "GD4"]]
h06 = history(VINT[0])[0]
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("backlog", 1), ("sales", 1), ("op_earnings", 1), ("eps", 1), ("op_margin", 10))}
for y, sid in PAIR.items():
    a, b, Y = FIVE[sid][y - 1], FIVE[sid][y], str(y)
    RT["backlog"]["raw"][Y] = {"source": sid, "backlog_m": [a["bl"], b["bl"]]}
    RT["sales"]["raw"][Y] = {"source": sid, "sales_m": [a["rev"], b["rev"]]}
    RT["op_earnings"]["raw"][Y] = {"source": sid, "op_m": [a["op"], b["op"]]}
    RT["op_margin"]["raw"][Y] = {"source": sid, "op_m": [a["op"], b["op"]], "sales_m": [a["rev"], b["rev"]]}
for y in range(1998, 2007):
    RT["eps"]["raw"][str(y)] = {"source": "the FY2006 history", "eps": [h06["eps_normalized"][str(y - 1)], h06["eps_normalized"][str(y)]]}
RAWK = {"backlog": "backlog_m", "sales": "sales_m", "op_earnings": "op_m", "eps": "eps"}
for k, t in RT.items():
    for y, r in t["raw"].items():
        t["values"][y] = (round((r["op_m"][1] / r["sales_m"][1] - r["op_m"][0] / r["sales_m"][0]) * 1e4 + 0.0, 1) if k == "op_margin" else pct(*r[RAWK[k]], 2))
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints ──
ORD = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}
CUM = {2: "Six Months", 3: "Nine Months", 4: "Twelve Months"}
GR = {"Aerospace": "aero", "Combat Systems": "combat", "Marine Systems": "marine", "Information Systems and Technology": "ist"}
REV, OPE, NI = r"(?:Net sales|Revenues)", "Operating earnings", "Earnings from continuing operations"


def rel(sid, q):
    """The quarter and the year to date of one release, each beside its year-ago figure."""
    qh, ch = rf"^{ORD[q]} Quarter \| Variance$", rf"^{CUM.get(q)} \| Variance$"
    o = {}
    for key, hd in (("q", qh), ("ytd", ch if q > 1 else qh)):
        g = lambda lab, after=hd, nth=0: row(sid, lab, 2, after, nth)
        o[key] = {"rev": g(REV), "op": g(OPE), "ni": g(NI), "pt": g("Earnings from continuing operations before income taxes"), "tx": g("Provision for income taxes")}
        load(sid)
        i = next(i for i, l in enumerate(ROWS[sid]) if re.search(hd, norm(l)))
        j = next(k for k in range(i, i + 40) if re.match(r"(?i)earnings per share\s*[-—–]\s*diluted", ROWS[sid][k]))
        c = ROWS[sid][j + 1].split(" | ")
        assert re.fullmatch("(?i)continuing operations", c[0]), (sid, c)
        need(sid, ROWS[sid][j + 1])
        o[key]["eps"] = [num(x) for x in c[1:3]]
        o[key]["sh"] = row(sid, r"Diluted weighted average shares outstanding \(in millions\)", 2, hd)
        k2 = [i for i, l in enumerate(ROWS[sid]) if re.search(hd, norm(l))][1]              # the segment table under the second such heading
        a = k2 + next(k for k, l in enumerate(ROWS[sid][k2:]) if re.fullmatch(rf"(?i){REV}:", norm(l)))
        b = k2 + next(k for k, l in enumerate(ROWS[sid][k2:]) if re.fullmatch(r"(?i)Operating earnings:", norm(l)))
        for name, at in (("grev", a), ("gop", b)):
            o[key][name] = {}
            for G in list(GR) + (["Corporate"] if name == "gop" else []):
                line = next((l for l in ROWS[sid][at:at + 8] if norm(l.split(" | ")[0]).rstrip("* ").lower() == G.lower()), None)
                assert line, (sid, key, name, G, ROWS[sid][at:at + 8])
                need(sid, line)
                o[key][name][G] = [num(norm(x)) for x in line.split(" | ")[1:3]]
        for t in (0, 1):
            assert sum(v[t] for v in o[key]["grev"].values()) == o[key]["rev"][t] and sum(v[t] for v in o[key]["gop"].values()) == o[key]["op"][t], (sid, key, t)
            assert o[key]["pt"][t] - o[key]["tx"][t] == o[key]["ni"][t], (sid, key, t)
            assert abs(o[key]["ni"][t] / o[key]["sh"][t] - o[key]["eps"][t]) < 0.02, (sid, key, t)
    return o


def backlog(sid, q, y):
    """Total backlog (funded and unfunded) by group at the end of a quarter, from the release's own table."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(rf"{ORD[q]} Quarter {y}(?: \||$)", l) and any(re.match("(?i)aerospace", x) for x in ROWS[sid][i + 1:i + 8]))
    r = {}
    for line in [l for l in ROWS[sid][i + 1:i + 9] if l.count(" | ") == 5 and is_num(norm(l.split(" | ")[1]))][:5]:
        c = [norm(x) for x in line.split(" | ")]
        need(sid, line)
        r[c[0].lower()] = num(c[3])
        assert num(c[1]) + num(c[2]) == num(c[3]), (sid, line)
    assert sum(r[G.lower()] for G in GR) == r["total"], (sid, r)
    return {**{G: r[G.lower()] for G in GR}, "total": r["total"]}


def deliveries(sid, q):
    """New aircraft delivered from production ('green' deliveries), units."""
    load(sid)
    i = next(i for i, l in enumerate(ROWS[sid]) if re.match(r"(?i)green(?: \(units\))?:?", l))
    line = next(l for l in ROWS[sid][i:i + 5] if re.match(r"(?i)total \|", l))
    need(sid, line)
    return [int(num(x)) for x in line.split(" | ")[1:3]]


def cash(sid):
    b = row(sid, "Purchases of common stock", 2)
    d = row(sid, "Dividends paid", 2)
    return -b[0], -d[0]


PRINTS = [("GD16", 2, 2007), ("GD17", 3, 2007), ("GD19", 4, 2007), ("GD21", 1, 2008), ("GD23", 2, 2008), ("GD25", 3, 2008), ("GD27", 4, 2008), ("GD30", 1, 2009),
          ("GD32", 2, 2009), ("GD34", 3, 2009)]
OLD = {(2006, 4): "GD11", (2007, 1): "GD14"}
# until the Q3 2006 release total backlog held aircraft options and other amounts that the Q4 2006 release moves to 'potential contract value'; each
# print's year-ago backlog is the one its own release prints, on the same definition
need("GD9", "Funded backlog at the end of the second quarter was $30.5 billion, and total backlog was $42.4 billion")
need("GD10", "Funded backlog at the end of the third quarter was $31.7 billion, and total backlog was $44.4 billion")
Q, BL = {}, {}
for (y, q), sid in OLD.items():
    BL[(y, q)] = backlog(sid, q, y)
Q[(2007, 1)] = rel("GD14", 1)
# what each release says beyond the tables: one sentence, quoted
NOTE = {
    "GD16": "Marine Systems generated a particularly strong performance this quarter, with margins growing 150 basis points, to 8.8 percent, over the year-ago period",
    "GD17": None, "GD19": "total backlog in the Information Systems and Technology segment grew $300 million on the strength of $3 billion in orders",
    "GD21": None, "GD23": "extremely strong demand for the new Gulfstream G650", "GD25": None,
    "GD27": None, "GD30": "the Aerospace group was a user of cash", "GD32": None, "GD34": None}
MONTH = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
NEXT = {1: "Q2 {y} print (late July)", 2: "Q3 {y} print (late October)", 3: "Q4 {y} print (late January)", 4: "Q1 {n} print (late April)"}
prints = []
for sid, q, y in PRINTS:
    o = rel(sid, q)
    Q[(y, q)] = o
    b, b0 = backlog(sid, q, y), backlog(sid, q, y - 1)
    BL[(y, q)] = b
    if (y - 1, q) in BL:
        assert BL[(y - 1, q)]["total"] == b0["total"], (sid, "the year-ago backlog differs from that quarter's own release")
    if (y - 1, q) in Q:
        p = Q[(y - 1, q)]["q"]
        for k in ("rev", "op", "ni", "eps", "sh"):
            if p[k][0] != o["q"][k][1]:
                print(f"  {y} Q{q}: the year-ago {k} is {o['q'][k][1]}, {p[k][0]} in that quarter's own release")
    d, how, t = published(sid)
    m = o["q"]
    dl = deliveries(sid, q)
    bb, dv = cash(sid)
    when = {1: "in the first quarter", 2: "in the first half", 3: "in the first nine months", 4: "in the year"}[q]
    r = {"rev_m": m["rev"][0], "rev_prior_m": m["rev"][1], "op_m": m["op"][0], "op_prior_m": m["op"][1], "backlog_m": b["total"], "backlog_prior_m": b0["total"],
         "diluted_shares_m": m["sh"][0], "deliveries": dl[0], "deliveries_prior": dl[1], "aero_backlog_m": b["Aerospace"], "aero_backlog_prior_m": b0["Aerospace"]}
    mg, mg0 = r["op_m"] / r["rev_m"] * 100, r["op_prior_m"] / r["rev_prior_m"] * 100
    e = {"quarter": f"Q{q} {y}", "fy": y, "q": q, "published": d, "source": sid, "release": f"{MONTH[t.month][:3]} {t.day}",
         "release_time": f"{'before the open' if (t.hour, t.minute) < (9, 30) else 'during the session'} on {MONTH[t.month][:3]} {t.day}: 8-K accepted {t:%H:%M} ET",
         "raw": r, "sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "backlog_pct": pct(r["backlog_prior_m"], r["backlog_m"]),
         "op_pct": pct(r["op_prior_m"], r["op_m"]), "op_margin": round(mg, 2), "op_margin_bp": round((mg - mg0) * 100, 1),
         "eps_q": m["eps"][0], "eps_q_prior": m["eps"][1], "eps_pct": pct(m["eps"][1], m["eps"][0]), "diluted_shares_m": m["sh"][0],
         "next_print": NEXT[q].format(y=y, n=y + 1),
         "cash_return_text": f"common stock purchased ${bb:,.0f}M and dividends ${dv:,.0f}M {when} (Q{q} {y} release)"}
    if NOTE[sid]:
        e["note"] = f"the release: '{need(sid, NOTE[sid])}'"
    if q == 4:
        a, pr = o["ytd"], BL[(y - 1, 4)]
        e["fy_actual"] = {
            "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": a["eps"][0], "eps_reported": a["eps"][0], "revenue_usd_b": round(a["rev"][0] / 1000, 3),
            "diluted_shares_m": a["sh"][0], "normalization_note": f"{y} ${a['eps'][0]:.2f} (Q4 {y} release)", "op_margin": round(a["op"][0] / a["rev"][0] * 100, 2),
            "pretax_margin": round(a["pt"][0] / a["rev"][0] * 100, 2),
            "pretax_margin_note": f"earnings from continuing operations before income taxes ${a['pt'][0]:,.0f}M / net sales ${a['rev'][0]:,.0f}M (Q4 {y} release)",
            "sales_growth": pct(a["rev"][1], a["rev"][0]), "backlog_pct": pct(pr["total"], b["total"]), "op_growth": pct(a["op"][1], a["op"][0]),
            "tax_rate": round(a["tx"][0] / a["pt"][0], 4), "tax_note": f"provision for income taxes ${a['tx'][0]:,.0f}M / earnings before income taxes ${a['pt'][0]:,.0f}M",
            "groups": [[G, round(v[0] / 1000, 3), pct(v[1], v[0])] for G, v in a["grev"].items()], "groups_basis": f"FY{y % 100:02d} net sales by group (Q4 {y} release)"}
    prints.append(e)
for y in (2007, 2008):                # the four quarters add to the year
    for k in ("rev", "op", "ni"):
        s = sum(Q[(y, q)]["q"][k][0] for q in (1, 2, 3, 4))
        if s != Q[(y, 4)]["ytd"][k][0]:
            print(f"  {y} {k}: the quarters' own releases add to {s}, the year is {Q[(y, 4)]['ytd'][k][0]}")
    sid = {2007: "GD20", 2008: "GD28"}[y]
    d, a = FIVE[sid][y], Q[(y, 4)]["ytd"]
    assert (d["rev"], d["op"], d["ni"], d["eps"], d["sh"], d["tx"], d["bl"]) == (a["rev"][0], a["op"][0], a["ni"][0], a["eps"][0], a["sh"][0], a["tx"][0], BL[(y, 4)]["total"]), (y, "the release and the 10-K differ")

# ── guides: company-wide figures, each quoted ──
eps_ = lambda s: [float(x) for x in re.findall(r"\$(\d+\.\d\d)", s)]
GUIDES = [
    ("GD12", 2007, "8-K of January 24, 2007", "fully diluted earnings per share of approximately $4.60", "the company expects 2007 revenues of approximately $26.3 billion", [26.3, 26.3], None),
    ("GD16", 2007, "Q2 2007 release", "we now expect full-year 2007 earnings from continuing operations to be in the range of $4.85 to $4.90 per share, fully diluted", None, None, None),
    ("GD17", 2007, "Q3 2007 release", "we now expect full-year 2007 earnings from continuing operations to be in the range of $5.00 to $5.05 per share, fully diluted",
     "expects 2007 revenues of approximately $27 billion", [27.0, 27.0], None),
    ("GD19", 2008, "Q4 2007 release", "we expect 2008 earnings to be in the range of $5.55 to $5.65 per share, fully diluted", None, None, None),
    ("GD23", 2008, "Q2 2008 release", "we expect full-year 2008 earnings from continuing operations to be in the range of $6.00 to $6.05 per share, fully diluted", None, None, None),
    ("GD27", 2009, "Q4 2008 release", "we expect 2009 earnings to be in the range of $6.70 to $6.75 per share, fully diluted", None, None, None),
    ("GD29", 2009, "8-K of March 5, 2009", "We are lowering that guidance from the previously stated range of $6.70-$6.75 to a range of $6.00-$6.10", None, None,
     "cut large-cabin aircraft production and green-aircraft deliveries from a projected rate of 94 to 73 in 2009"),
    ("GD32", 2009, "Q2 2009 release", "we are raising our earlier guidance for full-year 2009 earnings from continuing operations, to $6.05 to $6.15 per share, fully diluted", None, None, None),
    ("GD34", 2009, "Q3 2009 release", "we are increasing our guidance for full-year 2009 earnings from continuing operations to $6.15 to $6.20 per share, fully diluted", None, None, None)]
guides = []
for sid, fy, doc, words, rwords, rv, note in GUIDES:
    v = eps_(need(sid, words))[-2:]
    g = {"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "eps_guide": [v[0], v[-1]], "eps_words": words}
    if rwords:
        need(sid, rwords)
        assert float(re.search(r"\$([\d.]+) billion", rwords)[1]) == rv[0]
        g["rev_guide_usd_b"], g["rev_words"] = rv, rwords
    if note:
        g["note"] = f"the release says that Gulfstream has to '{need(sid, note)}'"
    guides.append(g)

# ── sales growth by group, as the 10-Ks and 10-Qs expect it: display only (the company gives no total, and none is derived) ──
A, C, M, I = GR
GROUPS_WORDS = [
    ("GD18", 2007, "Q3 2007 10-Q", {A: ("sales growth in the Aerospace group to approach 20 percent", "approaching 20%"), C: ("sales growth approaching 30 percent", "approaching 30%"),
                                   M: ("full-year 2007 sales to increase slightly over 2006", "up slightly"), I: ("mid- to high-single-digit sales growth", "mid to high single digits")}),
    ("GD20", 2008, "FY2007 10-K", {A: ("sales will grow between 13 and 15 percent in 2008", "13-15%"), C: ("sales growth in the Combat Systems group in the 9 to 10 percent range", "9-10%"),
                                  M: ("increase between 3 and 4 percent in 2008", "3-4%"), I: ("in 2008 in the 5 to 6 percent range", "5-6%")}),
    ("GD22", 2008, "Q1 2008 10-Q", {A: ("sales growth in the Aerospace group of between 13 and 15 percent", "13-15%"), M: ("full-year 2008 sales to increase by between 2 and 3 percent", "2-3%"),
                                   I: ("modest sales growth in the Information Systems and Technology group", "modest growth")}),
    ("GD24", 2008, "Q2 2008 10-Q", {A: ("sales growth in the Aerospace group of between 13 and 14 percent", "13-14%"), C: ("top-line growth for Combat Systems in the 9 to 10 percent range", "9-10%"),
                                   M: ("full-year 2008 sales to increase by 7 to 8 percent", "7-8%"), I: ("sales growth for the group in the mid-single-digit range", "mid single digits")}),
    ("GD26", 2008, "Q3 2008 10-Q", {A: ("sales growth in the Aerospace group of between 12 and 13 percent", "12-13%"), C: ("sales growth of about 6 percent", "about 6%"),
                                   M: ("full-year 2008 sales growth to approach 8 percent", "approaching 8%"), I: ("sales growth between 4 and 5 percent", "4-5%")}),
    ("GD28", 2009, "FY2008 10-K", {A: ("2009 sales to increase between 20 and 25 percent over 2008", "20-25%"), C: ("sales growth of approximately 20 to 25 percent in 2009", "about 20-25%"),
                                  M: ("approximately 5 to 6 percent in 2009", "about 5-6%"), I: ("8 percent sales growth in the Information Systems and Technology group in 2009", "8%")}),
    ("GD31", 2009, "Q1 2009 10-Q", {A: ("to approximate the revenues generated by the group in 2008", "about flat"), C: ("revenue growth of approximately 20 to 25 percent", "about 20-25%"),
                                   M: ("revenue growth in Marine Systems of approximately 5 to 6 percent", "about 5-6%"), I: ("revenue growth in the Information Systems and Technology group of approximately 8 percent", "about 8%")}),
    ("GD33", 2009, "Q2 2009 10-Q", {A: ("to be down approximately 5 percent compared with 2008", "down about 5%"), C: ("revenue growth in Combat Systems of about 22 percent", "about 22%"),
                                   M: ("Marine Systems group of approximately 16 percent", "about 16%"), I: ("revenue growth of approximately 8 percent for the full year 2009", "about 8%")}),
    ("GD35", 2009, "Q3 2009 10-Q", {A: ("to be down approximately 4 percent compared with the group’s 2008 results", "down about 4%"), C: ("in Combat Systems of approximately 21 percent", "about 21%"),
                                   M: ("revenue growth of approximately 15 percent for the full-year 2009", "about 15%"), I: ("of approximately 8 to 9 percent", "about 8-9%")})]
group_guides = []
for sid, fy, doc, w in GROUPS_WORDS:
    for q, _ in w.values():
        need(sid, q)
    group_guides.append({"fy": fy, "published": pub(sid), "source": sid, "doc": doc, "words": {k: v[1] for k, v in w.items()}, "quotes": {k: v[0] for k, v in w.items()}})

# ── dividends: each rate from the first filing read that states it ──
DIV = [("GD13", 0.23, "The company’s board of directors declared an increased quarterly dividend of $0.23 per share in March 2006", "raised in March 2006", "FY2006 10-K"),
       ("GD15", 0.29, "On March 7, 2007, the company’s board of directors declared an increased regular quarterly dividend of $0.29 per share", "declared on March 7, 2007", "Q1 2007 10-Q"),
       ("GD22", 0.35, "On March 5, 2008, the company’s board of directors declared an increase in the company’s regular quarterly dividend to $0.35 per share", "declared on March 5, 2008", "Q1 2008 10-Q"),
       ("GD31", 0.38, "On March 4, 2009, our board of directors declared an increased quarterly dividend of $0.38 per share", "declared on March 4, 2009", "Q1 2009 10-Q")]
dividends = []
for sid, v, qt, w, doc in DIV:
    need(sid, qt)
    dividends.append({"published": pub(sid), "source": sid, "quarterly": v, "note": f"${v:.2f} quarterly, {w} ({doc})", "quote": qt})

# ── history vintages ──
WHY = {
    "GD13": ("U.S. defense spending has historically been cyclical", "In each of the past three years, approximately 68 percent of the company’s net sales were to the U.S. government.",
             "The company’s after-tax cash obligation would be approximately $665."),
    "GD20": ("U.S. defense spending historically has been cyclical.", "In each of the past three years, approximately two-thirds of the company’s net sales were to the U.S. government.",
             "The company’s after-tax cash obligation would be approximately $670."),
    "GD28": ("U.S. defense spending historically has been cyclical.", "In each of the past three years, over two-thirds of our sales were to the U.S. government.",
             "Our after-tax cash obligation would be approximately $690.")}
vintages = []
for tenks in VINT:
    sid = tenks[0]
    y = TEN_K[sid]
    h, src = history(tenks)
    doc = f"FY{y} 10-K"
    d, p = FIVE[sid][y], FIVE[sid][y - 1]
    pt = d["ni"] + d["tx"]
    pre = row(sid, r"Earnings from continuing operations before income taxes", 1)[0]
    assert pt == pre, (sid, pt, pre)
    c = row(sid, "Cash and equivalents", 1, AFT, -1)[0]
    ocf = row(sid, "Net cash provided by operating activities", 1)[0]
    bb = -row(sid, "Purchases of common stock", 1)[0]
    k1, k2, k3 = (need(sid, s) for s in WHY[sid])
    loadrows = ROWS[load(sid)]
    groups = []
    for G in GR:                      # the segment note: net sales of three years beside operating earnings
        line = next(l for l in loadrows if norm(l.split(" | ")[0]) == G and l.count(" | ") == 9)
        need(sid, line)
        v = [num(norm(x)) for x in line.split(" | ")[1:4]]
        groups.append([G, round(v[0] / 1000, 3), pct(v[1], v[0])])
    assert round(sum(g[1] for g in groups), 3) == round(d["rev"] / 1000, 3), (sid, groups, d["rev"])
    co = [yy for yy in CO if str(yy) in h["eps_normalized"]]
    ey = h["eps_detail"]
    norm_text = ("diluted EPS from continuing operations, each year from the latest 10-K that reports it; " + ", ".join(
        f"{yy} ${CO[yy] / 2:.3f}".rstrip("0") for yy in co) + f" before favorable tax benefits, as the FY2001 10-K compares {'the three years' if len(co) == 3 else 'them'} ("
        + ", ".join(f"${ey[str(yy)]['reported']:.3f}".rstrip("0") for yy in co) + " as reported); figures printed before the 2-for-1 split of 2006-03-27 are halved")
    vintages.append({
        "published": pub(sid), "doc": doc, "sources": src, "company": "General Dynamics Corporation", "exchange": "NYSE", "fy_label": f"FY{y % 100:02d}",
        "why": f"'{k1.rstrip('.')}' ({doc}, Item 1A): the 10-K's own word for its main market, so CYCLICAL (the BA, CB, NEM and HON precedent); '{k2}' (Item 1A)",
        **h, "normalization": norm_text, "pe_window_start": None,
        "prev_fy_op_margin": round(d["op"] / d["rev"] * 100, 2), "prev_fy_op_margin_note": f"operating earnings ${d['op']:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_pretax_margin": round(pt / d["rev"] * 100, 2), "prev_fy_pretax_margin_note": f"earnings from continuing operations before income taxes ${pt:,.0f}M / net sales ${d['rev']:,.0f}M ({doc})",
        "prev_fy_sales_growth": pct(p["rev"], d["rev"]), "prev_fy_backlog_pct": pct(p["bl"], d["bl"]), "prev_fy_op_growth": pct(p["op"], d["op"]),
        "tax_rate": round(d["tx"] / pt, 4), "tax_note": f"provision for income taxes ${d['tx']:,.0f}M / earnings before income taxes ${pt:,.0f}M ({doc})",
        "cash_b": round(c / 1000, 3), "cash_label": f"FY{y % 100:02d}", "cash_words": "cash and equivalents", "ocf_b": round(ocf / 1000, 3),
        "cash_return_text": f"common stock purchased ${bb:,.0f}M in {y} ({doc})",
        "litigation": f"should it finally lose the A-12\n  contract litigation, the {doc} puts its after-tax cash obligation at about ${re.search(r'approximately .(\d+)', k3)[1]}M.",
        "business_line": "business aviation, combat vehicles and munitions, shipbuilding, information systems and technology",
        "groups": groups, "groups_basis": f"FY{y % 100:02d} net sales by group ({doc})"})

for s in SOURCES.values():
    assert s["published"] <= "2009-12-31"
facts = {
    "_doc": "Point-in-time fact sheet for GD retrospectives (retro/build_gd.py), generated by retro/generators/gd/gen_gd.py from General Dynamics Corporation's SEC filings: every figure is read "
            "from its own labelled row of its own filing, every quotation asserted word for word. A value becomes visible on its source's 'published' date: EDGAR's acceptance time in US Eastern, "
            "the next trading day after a 16:00 ET close (EDGAR gives only the filing date before May 2002). Method: retro/README.md, \"GD\".",
    "ticker": "GD", "sources": SOURCES, "history_vintages": vintages, "prints": prints, "guides": guides, "group_guides": group_guides, "dividends": dividends,
    "events": [], "company_names": [], "splits": [], "rule_t": RT,
    "price_basis": f"Yahoo's GD series is on the share basis after the 2-for-1 split of 2006-03-27, its last by 2009-12-31, so on every date built the close is the price as traded; the per-share figures printed "
                   f"before it are halved. The quarterly high and low prices of the 10-Ks for 1996-2008 ({checked} comparisons) agree with it within {math.ceil(worst[0] * 1000) / 10:.1f}%"}
new = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
if "--check" in sys.argv:
    same = open(OUT, encoding="utf-8").read() == new
    print("identical" if same else "DIFFERENT")
    sys.exit(not same)
open(OUT, "w", encoding="utf-8").write(new)
json.dump(CHECK, open(os.path.join(DIR, "checklist.json"), "w"), ensure_ascii=False)
print(f"{len(SOURCES)} sources, {len(prints)} prints, {len(guides)} guides, {len(vintages)} vintages, {sum(map(len, CHECK.values()))} strings")
for k, t in RT.items():
    print(k, list(t["values"].values()), t["thresholds"])
for v in vintages:
    print(v["published"], v["eps_normalized"], v["groups"])
for p in prints:
    print(p["quarter"], p["published"], p["release_time"], p["sales_pct"], p["backlog_pct"], p["op_pct"], p["eps_pct"], p["op_margin_bp"], p["eps_q"])
