#!/usr/bin/env python3
"""
Generate retro/facts/PH.json (Parker-Hannifin Corporation, NYSE: PH, CIK 76334) from the company's SEC filings (retro/README.md, "PH").

    python3 retro/tools/edgar.py index 76334 DIR
    python3 retro/tools/edgar.py fetch 76334 DIR --from 1996-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 76334 DIR --from 2007-04-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q
    python3 -I retro/generators/ph/gen_ph.py DIR            # -> retro/facts/PH.json, DIR/checklist_ph.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist_ph.json

Every figure is read from its own labelled row of its own filing (the releases' exhibit 99.1, the slides' exhibit 99.2, the 10-Ks' exhibit 13;
the plain-text exhibits of FY1999, FY2000 and FY2002 by line), and every quotation is asserted word for word. The generator asserts: the segments
add to sales and to segment operating income; each year-ago quarter equals that quarter's own release (Q1 FY09's income before taxes, shown again
in the Q1 FY10 release under the noncontrolling-interest standard, is the one exception, recorded); the quarters add to the year; each full year
agrees between the Q4 release and the 10-K; the EPS range is the same in the release and on the slides; and the 10-Ks' quarterly high and low
prices equal Yahoo's.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day. EDGAR
gives no time before May 2002.

Fiscal year: ends on June 30 and is named after the year it ends in (FY2008 = July 2007 to June 2008), as the company names it.

Split. The 3-for-2 split of October 2007 (Yahoo's date 2007-10-02) lies inside the ten-year window and before every date built: a per-share figure
printed before it is divided by 1.5 here and a share count multiplied by 1.5, each with its printed value and source beside it ('eps_detail',
'shares_detail'). The FY2007 10-K's note 16 prints FY2005-FY2007 EPS after the split itself, and those are used as printed.

Extending: append the later filings to SRC, PRINTS, TEN_K and VINTAGES and keep every earlier entry as it is.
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

OUT = os.path.join(ROOT, "retro", "facts", "PH.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
SPLIT, RATIO = "2007-10-02", 1.5
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json"), encoding="utf-8"))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "")).strip()

# ── sources: accession, folder, title, what it supports ──
SRC = {
    "PN1": ("0000950152-99-007811", "tenk", "FY1999 Form 10-K405, exhibit 13", "rule T's fiscal 1998 changes"),
    "PN2": ("0000950152-00-007053", "tenk", "FY2000 Form 10-K405, exhibit 13", "rule T's fiscal 1999 changes"),
    "PN3": ("0001021408-01-507392", "tenk", "FY2001 Form 10-K, exhibit 13", "rule T's fiscal 2000 changes; the quarterly prices of fiscal 1999-2001"),
    "PN4": ("0001021408-02-010776", "tenk", "FY2002 Form 10-K, exhibit 13", "fiscal 1998 as last reported; the fiscal 2002 one-off items; rule T's fiscal 2001 changes"),
    "PN5": ("0001193125-03-043642", "tenk", "FY2003 Form 10-K, exhibit 13", "fiscal 1999 as last reported; rule T's fiscal 2002 changes"),
    "PN6": ("0001193125-04-151808", "tenk", "FY2004 Form 10-K, exhibit 13", "fiscal 2000 as last reported; rule T's fiscal 2003 changes"),
    "PN7": ("0001193125-05-179715", "tenk", "FY2005 Form 10-K, exhibit 13", "fiscal 2001 as last reported; rule T's fiscal 2004 changes"),
    "PN8": ("0001193125-06-185778", "tenk", "FY2006 Form 10-K, exhibit 13", "fiscal 2002 as last reported; rule T's fiscal 2005 changes"),
    "PN9": ("0001193125-07-167519", "eightk", "Q4 and full-year FY2007 results (8-K, exhibits 99.1 and 99.2)", "the Q4 FY07 print and the first FY2008 EPS range"),
    "PN10": ("0001193125-07-191627", "tenk", "FY2007 Form 10-K, exhibit 13", "the FY2007 history vintage: fiscal 2003-2007; EPS after the 3-for-2 split for fiscal 2005-2007; rule T's fiscal 2006 and 2007 changes"),
    "PN11": ("0001193125-07-220854", "eightk", "Q1 FY2008 results (8-K, exhibits 99.1 and 99.2)", "the Q1 FY08 print, the FY2008 EPS range after the split, the dividend of $0.21 a quarter"),
    "PN12": ("0001193125-08-007758", "eightk", "Q2 FY2008 results (8-K, exhibits 99.1 and 99.2)", "the Q2 FY08 print and the raised FY2008 EPS range"),
    "PN13": ("0001193125-08-086336", "eightk", "Q3 FY2008 results (8-K, exhibits 99.1 and 99.2)", "the Q3 FY08 print and the raised FY2008 EPS range"),
    "PN14": ("0001193125-08-162083", "eightk", "Q4 and full-year FY2008 results (8-K, exhibits 99.1 and 99.2)", "the Q4 FY08 print, the FY2008 figures (EPS with and without the litigation reserve) and the first FY2009 EPS range"),
    "PN15": ("0001193125-08-186353", "tenk", "FY2008 Form 10-K, exhibit 13", "the FY2008 history vintage: fiscal 2004-2008; the dividend rate of $1.00 a year"),
    "PN16": ("0001193125-08-211370", "eightk", "Q1 FY2009 results (8-K, exhibits 99.1 and 99.2)", "the Q1 FY09 print and the lowered FY2009 EPS range"),
    "PN17": ("0001193125-09-008000", "eightk", "Q2 FY2009 results (8-K, exhibits 99.1 and 99.2)", "the Q2 FY09 print and the lowered FY2009 EPS range"),
    "PN18": ("0001193125-09-080306", "eightk", "Q3 FY2009 results (8-K, exhibits 99.1 and 99.2)", "the Q3 FY09 print and the lowered FY2009 EPS range"),
    "PN19": ("0001193125-09-159005", "eightk", "Q4 and full-year FY2009 results (8-K, exhibits 99.1 and 99.2)", "the Q4 FY09 print, the FY2009 figures and the first FY2010 EPS range"),
    "PN20": ("0001193125-09-182706", "tenk", "FY2009 Form 10-K, exhibit 13", "the FY2009 history vintage: fiscal 2005-2009"),
    "PN21": ("0001193125-09-210017", "eightk", "Q1 FY2010 results (8-K, exhibits 99.1 and 99.2)", "the Q1 FY10 print and the raised FY2010 EPS range"),
}
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}
PATTERN = {"main": "EX-13*", "body": "10-K__*", "release": "EX-99.1__*", "slides": "EX-99.2__*"}


def load(key):
    """key: a source id (the 10-K's exhibit 13, the 8-K's release) or 'id:slides' / 'id:body'."""
    if key in TXT:
        return key
    sid, _, part = key.partition(":")
    acc, folder = SRC[sid][:2]
    pat = PATTERN[part or ("main" if folder == "tenk" else "release")]
    fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, pat)) if not re.search(r"\.html?$", f)]
    assert len(fs) == 1, (key, fs)
    t = open(fs[0], encoding="utf-8", errors="replace").read()
    FILE[key], TXT[key], ROWS[key] = fs[0], norm(t), t.splitlines()
    return key


def need(key, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(key)
    assert norm(s) in TXT[key], (key, "not in the filing", s)
    c = CHECK.setdefault(FILE[key], [])
    if s not in c:
        c.append(s)
    return s


def num(c):
    c = c.replace("$", "").replace("%", "").replace(",", "").strip()
    if c in ("-", "–", "—", "−", "--"):
        return 0.0
    m = re.fullmatch(r"\(\s*([\d.]+)\s*\)?", c)
    return -float(m[1]) if m else float(c)


NUM = r"\$?\s*\(?\s*\$?\s*[\d,]*\.?\d+\s*\)?%?"
is_num = lambda c: re.fullmatch(NUM, c) is not None or c in ("-", "–", "—", "−")


def cells(key, i):
    """The first cell and the numbers of line i (rows files: ' | ' between cells; plain text: the label, then its numbers)."""
    line = ROWS[key][i]
    if FILE[key].endswith(".rows.txt"):
        r = [norm(c) for c in line.split(" | ")]
        return r[0], [num(c) for c in r[1:] if is_num(c)]
    m = re.match(r"\s*(.*?)\s{2,}(?=[$(]?\s*[\d(.])", line)
    if not m:
        return norm(line), []
    return norm(m[1]), [num(x) for x in re.findall(r"\(\s*[\d,.]+\s*\)|[\d,]*\.?\d+", line[m.end():])]


def row(key, label, n, start=0, nth=0, stop=None):
    """(line number, first n numbers) of the nth row from 'start' whose label matches and that holds at least n numbers."""
    load(key)
    for i in range(start, stop or len(ROWS[key])):
        lab, v = cells(key, i)
        if re.fullmatch(label, lab) and len(v) >= n:
            if nth:
                nth -= 1
                continue
            need(key, ROWS[key][i])
            return i, v[:n]
    raise SystemExit(f"{key}: no row {label!r} with {n} numbers from line {start}")


def prices():
    c = retro_tool.chart("PH")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    sp = {dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat(): v["numerator"] / v["denominator"]
          for v in c["events"]["splits"].values()}
    assert {d: r for d, r in sp.items() if d > "1997-01-01"} == {"1997-09-08": 1.5, SPLIT: RATIO}, sp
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
    SOURCES[sid] = {"published": day, "filed": how, "title": f"Parker-Hannifin Corporation, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/76334/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/76334/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
f_ = lambda sid: RATIO if pub(sid) < SPLIT else 1
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)
fm = lambda v: f"${v:,.1f}M" if v >= 0 else f"$({-v:,.1f})M"

# ── the 10-Ks' five-year tables: sales, income taxes, EPS from continuing operations, diluted shares (thousands of dollars and shares) ──
TEN_K = {"PN4": 2002, "PN5": 2003, "PN6": 2004, "PN7": 2005, "PN8": 2006, "PN10": 2007, "PN15": 2008, "PN20": 2009}
FIVE = {}
for sid, last in TEN_K.items():
    load(sid)
    a, sales = row(sid, "Net sales", 5, max(i for i in range(len(ROWS[sid])) if cells(sid, i)[0] == "Cost of sales" and len(cells(sid, i)[1]) >= 5) - 1)
    _, tax = row(sid, "Income taxes", 5, a)
    # where no operation is discontinued, the table prints one diluted EPS line only
    lab = r"Diluted earnings per share ?[-–—] ?continuing operations"
    split_ops = any(re.fullmatch(lab, cells(sid, i)[0]) for i in range(a, len(ROWS[sid])))
    _, eps = row(sid, lab if split_ops else "Diluted earnings per share", 5, a)
    _, net = row(sid, "Diluted earnings per share", 5, a)
    _, sh = row(sid, r"Average number of shares outstanding ?[-–—] ?Diluted", 5, a)
    _, inc = row(sid, r"Income ?[-–—] ?continuing operations" if split_ops else "Net income", 5, a)
    FIVE[sid] = {last - i: dict(sales=sales[i], tax=tax[i], eps=eps[i], net=net[i], sh=sh[i], inc=inc[i]) for i in range(5)}

# the FY2007 10-K's note 16: EPS from continuing operations after the 3-for-2 split
need("PN10", "The share numbers and per share amounts disclosed in the Consolidated Financial Statements and Notes to the Consolidated Financial Statements have not been retroactively adjusted")
i16 = next(i for i, l in enumerate(ROWS["PN10"]) if norm(l) == "Pro forma diluted earnings per share")
need("PN10", ROWS["PN10"][i16])
_, pf = row("PN10", "Income from continuing operations", 3, i16)
PRO_FORMA = {2007 - i: v for i, v in enumerate(pf)}
for y, v in PRO_FORMA.items():
    assert abs(FIVE["PN10"][y]["eps"] / RATIO - v) < 0.0068, (y, v)          # the printed figures round twice

# FY2008: the company's figure without the litigation reserve
CO08 = need("PN14", "Excluding a non-operating charge of 8 cents per diluted share, as a result of establishing a contingency reserve with respect to previously disclosed litigation, fiscal 2008 earnings per diluted share were $5.61")
CO = {2008: ("PN14", 5.61, 5.53)}
assert FIVE["PN15"][2008]["eps"] == 5.53 and round(5.61 - 5.53, 2) == 0.08


def history(tenks):
    """The ten fiscal years to the latest one of the newest 10-K; tenks newest first; each year from the latest 10-K that reports it."""
    last = TEN_K[tenks[0]]
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, []
    for y in range(last - 9, last + 1):
        k = next(s for s in tenks if y in FIVE[s])
        d, ys = FIVE[k][y], str(y)
        rev[ys], sh[ys] = round(d["sales"] / 1e6, 6), round(d["sh"] / 1000 * f_(k), 3)
        ds[ys] = {"printed_m": d["sh"] / 1000, "source": k, "times": f_(k)}
        if y in CO:
            c, v, g = CO[y]
            eps[ys] = v
            de[ys] = {"printed": v, "source": c, "divided_by": 1, "gaap": g, "basis": "without the 8-cent litigation reserve, as the company published it"}
            src.append(c)
        elif k == "PN10" and y in PRO_FORMA:
            eps[ys] = PRO_FORMA[y]
            de[ys] = {"printed": PRO_FORMA[y], "source": k, "divided_by": 1, "gaap": PRO_FORMA[y], "basis": f"GAAP, after the split as note 16 prints it (${d['eps']:.2f} before it)"}
        else:
            eps[ys] = r4(d["eps"] / f_(k))
            de[ys] = {"printed": d["eps"], "source": k, "divided_by": f_(k), "gaap": r4(d["eps"] / f_(k)), "basis": "GAAP"}
        src.append(k)
    return eps, rev, sh, de, ds, [tenks[0]] + sorted(set(src) - {tenks[0]}, key=lambda s: int(s[2:]), reverse=True)


# one-off tests (the AAPL FY2002 rule and its mirror): the items the 10-Ks list, after tax, against income from continuing operations, $K
need("PN4", "In 2002 the Company recorded a $37,352 charge ($24,466 after-tax or $.21 per share) related to costs of appropriately structuring its businesses")
need("PN4", "impairment charge of $39,516 million ($37,137 after-tax or $0.32 per share)")
need("PN4", "$.04 per share) related to an equity investment adjustment.")
need("PN4", "In 2001 the Company recorded a $55,548 gain ($34,662 after-tax or $.30 per share) realized on the sale of real property")
need("PN15", "The divestiture resulted in a loss of $11,018 ($9,770 after-tax or $.05 per share) in 2006")
need("PN20", "In 2009, the Company recorded a $52.1 million charge for the costs to structure its businesses")
ONE_OFF = {"2001": ("PN4", 34662, "a gain on the sale of real property, after tax"),
           "2002": ("PN4", -(24466 + 37137 + 4973), "business realignment, goodwill impairment and an equity investment adjustment, after tax"),
           "2006": ("PN15", -9770, "a loss on a divestiture, after tax"),
           "2009": ("PN20", -52100, "business realignment, before tax")}
need("PN5", "$4,973 charge ($.04 per share)")
INC = {y: next(FIVE[s][int(y)]["inc"] for s in ("PN20", "PN15", "PN10", "PN8", "PN7") if int(y) in FIVE[s]) for y in ONE_OFF}
for y, (_, item, _) in ONE_OFF.items():
    assert 0.5 < INC[y] / (INC[y] - item) < 2, (y, INC[y], item)

# ── segments: the 10-Ks' segment tables (thousands of dollars), three years each ──
SEG_K = {"PN1": 1999, "PN2": 2000, "PN3": 2001, "PN4": 2002, "PN5": 2003, "PN6": 2004, "PN7": 2005, "PN8": 2006, "PN10": 2007, "PN15": 2008, "PN20": 2009}
SEG = {}
CIC = "Climate & Industrial Controls"
PTI = r"Income (?:from continuing operations )?before income taxes"
for sid, last in SEG_K.items():
    load(sid)
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Industrial:"]
    tot_i, tot = row(sid, "Total segment operating income", 3)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    pick = lambda a, b: {k: row(sid, re.escape(k), 3, a, stop=b)[1] for k in ("North America", "International", "Aerospace")}
    s_, o_ = pick(s0, o0), pick(o0, tot_i)
    extra = lambda a, b: {k: row(sid, re.escape(k), n, a, stop=b)[1] for k in (CIC, "Other") for n in (3, 1) if any(
        cells(sid, i)[0] == k and (len(cells(sid, i)[1]) >= 3 if n == 3 else 1 <= len(cells(sid, i)[1]) < 3) for i in range(a, b))}
    xs, xo = extra(s0, o0), extra(o0, tot_i)
    _, corp = row(sid, "Corporate administration", 3, tot_i)
    _, pti = row(sid, PTI, 3, tot_i)
    # the table prints its sales total without a label: the line of three numbers that equals the segments' sum
    sums = [sum(v[j] for v in [*s_.values(), *[x for x in xs.values() if len(x) == 3]]) for j in range(3)]
    if "Other" in xs and len(xs["Other"]) == 1:   # a segment with figures in the oldest year only (FY2006 10-K)
        sums[2] += xs["Other"][0]
    inc3 = next(v for v in (row(sid, "(?i)Net sales", 3, nth=j)[1] for j in range(4)) if v[0] > 1e6)      # the statement of income (MD&A's table is in millions)
    assert inc3 == sums, (sid, inc3, sums)
    oo = [sum(v[j] for v in [*o_.values(), *[x for x in xo.values() if len(x) == 3]]) for j in range(3)]
    if "Other" in xo and len(xo["Other"]) == 1:
        oo[2] += xo["Other"][0]
    if sid == "PN1" or sid == "PN2":
        assert oo == tot, (sid, oo, tot)
    assert all(abs(a - b) <= 1 for a, b in zip(oo, tot)), (sid, oo, tot)
    SEG[sid] = {last - j: dict(sales=sums[j], na=s_["North America"][j], intl=s_["International"][j], aero=s_["Aerospace"][j],
                               cic=(xs.get(CIC) or [None] * 3)[j] if len(xs.get(CIC, [0] * 3)) == 3 else None,
                               segop=tot[j], corp=corp[j], pti=pti[j],
                               ops={k: v[j] for k, v in o_.items()}) for j in range(3)}

# ── rule T: annual changes of fiscal 1998-2007 (the decade of the vintage public on 2008-01-04), each from the latest 10-K public by then that tabulates both years ──
PAIR = {1998: "PN1", 1999: "PN2", 2000: "PN3", 2001: "PN4", 2002: "PN5", 2003: "PN6", 2004: "PN7", 2005: "PN8", 2006: "PN10", 2007: "PN10"}
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in
      (("na", 1), ("intl", 1), ("revenue", 1), ("seg_margin", 10), ("pretax_margin", 10))}
M = lambda v: round(v / 1000, 3)                                     # millions of dollars
for y, sid in PAIR.items():
    p, q, ys = SEG[sid][y - 1], SEG[sid][y], str(y)
    s = [M(p["sales"]), M(q["sales"])]
    RT["na"]["raw"][ys] = {"source": sid, "x": [M(p["na"]), M(q["na"])]}
    RT["intl"]["raw"][ys] = {"source": sid, "x": [M(p["intl"]), M(q["intl"])]}
    RT["revenue"]["raw"][ys] = {"source": sid, "x": s}
    RT["seg_margin"]["raw"][ys] = {"source": sid, "x": [M(p["segop"]), M(q["segop"])], "s": s}
    RT["pretax_margin"]["raw"][ys] = {"source": sid, "x": [M(p["pti"]), M(q["pti"])], "s": s}
for k, t in RT.items():
    for y, r in t["raw"].items():
        x = r["x"]
        t["values"][y] = round((x[1] / r["s"][1] - x[0] / r["s"][0]) * 1e4 + 0.0, 1) if "s" in r else round((x[1] / x[0] - 1) * 100 + 0.0, 2)
    v = sorted(t["values"].values())
    n, u = len(v), t["unit"]
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    f = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = {"BEAR": f(2 * v[0] - med), "BASE": f(v[0]), "BULL": f(med), "XBULL": f(v[-1])}

# ── prints and guides ──
PRINTS = [("Q4 FY07", "PN9"), ("Q1 FY08", "PN11"), ("Q2 FY08", "PN12"), ("Q3 FY08", "PN13"), ("Q4 FY08", "PN14"), ("Q1 FY09", "PN16"), ("Q2 FY09", "PN17"),
          ("Q3 FY09", "PN18"), ("Q4 FY09", "PN19"), ("Q1 FY10", "PN21")]
EPS_WORDS = {   # the release's sentence that states the fiscal-year EPS range
    "PN9": "the company issued guidance for earnings from continuing operations in the range of $7.20 to $7.60 per diluted share.",
    "PN11": "the company increased its guidance for earnings, on a post stock split basis, to the range of $5.05 to $5.35 per diluted share.",
    "PN12": "the company increased its guidance for earnings to the range of $5.15 to $5.40 per diluted share.",
    "PN13": "the company increased its guidance for earnings to the range of $5.40 to $5.60 per diluted share.",
    "PN14": "the company issued guidance for earnings from continuing operations in the range of $5.65 to $6.05 per diluted share.",
    "PN16": "the company revised guidance for earnings from continuing operations to the range of $5.35 to $5.75 per diluted share.",
    "PN17": "the company revised guidance for earnings from continuing operations to the range of $3.85 to $4.25 per diluted share.",
    "PN18": "the company revised guidance for earnings from continuing operations to the range of $2.95 to $3.15 per diluted share.",
    "PN19": "the company has issued guidance for earnings from continuing operations in the range of $1.25 to $1.75 per diluted share.",
    "PN21": "the company has increased its guidance for earnings from continuing operations to the range of $1.55 to $2.05 per diluted share."}
NEXT = {1: "Q2 FY{0} print (January)", 2: "Q3 FY{0} print (April)", 3: "Q4 FY{0} print (July or August)", 4: "Q1 FY{1} print (October)"}
QEND = {1: "September 30", 2: "December 31", 3: "March 31", 4: "June 30"}
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
SEGS = [("na", "Industrial North America"), ("intl", "Industrial International"), ("aero", "Aerospace"), ("cic", CIC)]
out, guides, by = [], [], {}


def order(sid, words):
    """The change in orders the release states in words ('increased 7 percent', 'remained flat'), in percent."""
    m = re.search(words + r"[^.•]*\.", TXT[load(sid)])
    assert m, (sid, words)
    need(sid, m[0])
    if "flat" in m[0]:
        return 0.0
    g = re.search(r"(increase|decline|decrease)\w* (?:of )?(\d+) percent", m[0])
    return float(g[2]) * (1 if g[1] == "increase" else -1)


for qn, sid in PRINTS:
    q, fy = int(qn[1]), 2000 + int(qn[-2:])
    n = 2 if q == 1 else 4                                 # Q2-Q4 releases print the year to date (Q4: the full year) beside the quarter
    load(sid)
    i_s, rev = row(sid, "Net sales", n)
    i_p, pti = row(sid, PTI, n)
    _, tax = row(sid, "Income taxes", n, i_p)
    _, ni = row(sid, "(?:Net income|Income from continuing operations)(?: attributable to common shareholders)?", n, i_p + 1)
    lab = "Diluted earnings per share from continuing operations" if sid == "PN9" else "Diluted earnings per share"
    _, eps = row(sid, lab, n)
    _, sh = row(sid, r"Average shares outstanding during period - Diluted", n)
    _, div = row(sid, "Cash dividends per common share", n)
    ind = [i for i, l in enumerate(ROWS[sid]) if norm(l) == "Industrial:"]
    tot_i, sop = row(sid, "Total segment operating income", n)
    s0, o0 = [i for i in ind if i < tot_i][-2:]
    S = {k: row(sid, re.escape(lbl), n, s0, stop=o0)[1] for k, lbl in (("na", "North America"), ("intl", "International"), ("aero", "Aerospace"), ("cic", CIC))}
    O = {k: row(sid, re.escape(lbl), n, o0, stop=tot_i)[1] for k, lbl in (("na", "North America"), ("intl", "International"), ("aero", "Aerospace"), ("cic", CIC))}
    for j in range(n):
        assert abs(sum(v[j] for v in S.values()) - rev[j]) <= 1 and abs(sum(v[j] for v in O.values()) - sop[j]) <= 1, (sid, j, "segments")
    _, cash = row(sid, "Cash and cash equivalents", 2)
    _, notes = row(sid, "Notes payable", 2)
    _, ltd = row(sid, "Long-term debt", 2)
    f = f_(sid)
    raw = {"rev_m": M(rev[0]), "rev_prior_m": M(rev[1]), "na_m": M(S["na"][0]), "na_prior_m": M(S["na"][1]), "intl_m": M(S["intl"][0]), "intl_prior_m": M(S["intl"][1]),
           "sp_m": M(sop[0]), "sp_prior_m": M(sop[1]), "pti_m": M(pti[0]), "pti_prior_m": M(pti[1]),
           "eps_printed": eps[0], "eps_prior_printed": eps[1], "dil_sh_printed_m": round(sh[0] / 1e6, 3), "split_factor": f}
    gaap, prior = r4(eps[0] / f), r4(eps[1] / f)
    eq, enote = gaap, f"diluted ${gaap:.2f} vs ${prior:.2f}"
    if sid == "PN9":
        enote += f" after the 3-for-2 split (${eps[0]:.2f} vs ${eps[1]:.2f} as printed)"
    if sid == "PN14":
        need(sid, "Excluding the non-operating charge of 8 cents per diluted share, fiscal 2008 fourth quarter earnings per diluted share were $1.55")
        eq, enote = 1.55, f"diluted $1.55 vs ${prior:.2f}, the company's figure without the 8-cent litigation reserve ($1.47 with it)"
        raw["eps_company"] = 1.55
    o_tot = order(sid, r"an? (?:increase|decline) of \d+ percent in total orders")
    o_seg = {k: order(sid, w) for k, w in (("na", r"Orders [^.•]*? the Industrial North America segment"), ("intl", r"Orders [^.•]*? the Industrial International segment"),
                                         ("aero", r"Orders [^.•]*? the Aerospace segment"), ("cic", r"Orders [^.•]*? the Climate and Industrial Controls segment"))}
    seg_chg = lambda k: f"{pct(S[k][1], S[k][0]):+.1f}%"
    p = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid,
         "release": f"{MON[int(pub(sid)[5:7]) - 1]} {int(pub(sid)[8:])}", "release_time": f"8-K {SOURCES[sid]['filed']}", "raw": raw,
         "sales_b": round(raw["rev_m"] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "na_pct": pct(S["na"][1], S["na"][0]), "intl_pct": pct(S["intl"][1], S["intl"][0]),
         "segm": mg(sop[0], rev[0]), "segm_bp": round((mg(sop[0], rev[0]) - mg(sop[1], rev[1])) * 100, 1),
         "ptm": mg(pti[0], rev[0]), "ptm_bp": round((mg(pti[0], rev[0]) - mg(pti[1], rev[1])) * 100, 1),
         "orders_pct": o_tot, "eps_q": eq, "eps_q_prior": prior, "diluted_shares_m": round(sh[0] / 1e6 * f, 3),
         "sales_note": f"net sales {fm(M(rev[0]))} vs {fm(M(rev[1]))} a year earlier; Aerospace {seg_chg('aero')}, {CIC} {seg_chg('cic')}",
         "seg_note": (f"total orders {o_tot:+.0f}% (Industrial North America {o_seg['na']:+.0f}%, Industrial International {o_seg['intl']:+.0f}%, "
                      f"Aerospace {o_seg['aero']:+.0f}% on a rolling 12 months, Climate and Industrial Controls {o_seg['cic']:+.0f}%), "
                      "at constant currency and without acquisitions, as the release states them"),
         "margin_note": f"total segment operating income {fm(M(sop[0]))} vs {fm(M(sop[1]))}, income before taxes {fm(M(pti[0]))} vs {fm(M(pti[1]))}",
         "eps_note": enote, "cash_note": f"cash {fm(M(cash[0]))}, notes payable and long-term debt {fm(M(notes[0] + ltd[0]))} on {QEND[q]}",
         "next_print": NEXT[q].format(f"{fy % 100:02d}", f"{fy % 100 + 1:02d}")}
    need(sid, "constant currency exchange rates, with the prior year restated to the current-year rates.")
    need(sid, "All exclude acquisitions until they can be reflected in both the numerator and denominator.")
    ago = by.get(f"Q{q} FY{fy % 100 - 1:02d}")
    if ago:                                                # the year-ago quarter is that quarter's own release
        a = ago["raw"]
        same = {k: abs(raw[k.replace("_m", "_prior_m")] - a[k]) < 0.0015 for k in ("rev_m", "na_m", "intl_m", "sp_m", "pti_m")}
        if sid == "PN21":                                  # the noncontrolling-interest standard adopted on July 1, 2009 moves a line below income before taxes
            assert not same.pop("pti_m") and round(raw["pti_prior_m"] - a["pti_m"], 3) == 1.659, (sid, raw["pti_prior_m"], a["pti_m"])
            p["margin_note"] += f" (the year-ago quarter as this release shows it; {fm(a['pti_m'])} in its own release)"
        assert all(same.values()), (qn, same)
        assert abs(eps[1] - r4(a["eps_printed"] / a["split_factor"])) < 0.0051, (qn, "year-ago EPS")
    if q == 4:
        gy = eps[2]
        ytd = [x for x in out if x["fy"] == fy]
        if len(ytd) == 3:
            assert abs(sum(x["raw"]["rev_m"] for x in ytd) + raw["rev_m"] - M(rev[2])) < 0.002, (qn, "quarters")
            assert abs(sum(x["raw"]["pti_m"] for x in ytd) + raw["pti_m"] - M(pti[2])) < 0.002, (qn, "quarters")
        c = CO.get(fy)
        ly = f"FY{fy % 100:02d}"
        p["fy_actual"] = {"fy": fy, "fy_label": ly, "eps_normalized": c[1] if c else r4(gy / f), "gaap_eps": r4(gy / f), "revenue_usd_b": round(rev[2] / 1e6, 6),
                          "diluted_shares_m": round(sh[2] / 1e6 * f, 3), "sales_growth": pct(rev[3], rev[2]),
                          "op_margin": mg(sop[2], rev[2]), "op_margin_note": f"{ly} total segment operating income {fm(M(sop[2]))} / net sales {fm(M(rev[2]))} ({qn} release)",
                          "pretax_margin": mg(pti[2], rev[2]), "pretax_margin_note": f"{ly} income before taxes {fm(M(pti[2]))} / net sales {fm(M(rev[2]))} ({qn} release)",
                          "tax_rate": r4(tax[2] / pti[2]), "tax_note": f"{ly} income taxes {fm(M(tax[2]))} on the same income",
                          "normalization_note": (f"{ly} ${c[1]:.2f} is the company's figure without the 8-cent litigation reserve (${gy:.2f} with it; {qn} release)" if c else
                                                 f"{ly} ${r4(gy / f):.2f} GAAP ({qn} release)")}
    by[qn] = p
    out.append(p)

    # the guide: the EPS range of the release (the same on the slides), and the slides' ranges by segment
    gfy = fy + 1 if q == 4 else fy
    w = need(sid, EPS_WORDS[sid])
    lo, hi = (float(x) for x in re.search(r"range of \$([\d.]+) to \$([\d.]+) per diluted share", w).groups())
    sl = load(f"{sid}:slides")
    t = TXT[sl]
    m = re.search(rf"Earnings Outlook – FY{gfy % 100:02d} Low High (?:Diluted earnings per share|EPS from continuing operations) \$? ?([\d.]+) (?:\$ )?\$? ?([\d.]+)(?: \$)?", t)
    assert m and (float(m[1]), float(m[2])) == (lo, hi), (sid, m and m[0], lo, hi)
    need(sl, m[0])
    R1 = r"\(?-?[\d.]*\d\)?"
    part = {}
    for key, head in (("sales", rf"FY {gfy} Sales change versus FY {gfy - 1}"), ("margin", rf"FY {gfy} Operating margin percentages")):
        rng = rf"\s*({R1}) ?% ?-- ?({R1}) ?%"
        g = re.search(re.escape(head) + "".join(" " + re.escape(lbl) + rng for _, lbl in SEGS), t)
        assert g, (sid, key)
        need(sl, g[0])
        v = [num(x) for x in g.groups()]
        part[key] = {SEGS[i][0]: sorted(v[2 * i:2 * i + 2]) for i in range(4)}
    base = {k: S[k][2] for k in S} if q == 4 else {k: SEG["PN10" if gfy == 2008 else "PN15" if gfy == 2009 else "PN20"][gfy - 1][k] for k in S}
    doc = f"{qn} release"
    g = {"fy": gfy, "published": pub(sid), "source": sid, "doc": doc, "quote": w, "eps_guide": [r4(lo / f), r4(hi / f)],
         "eps_guide_note": "earnings from continuing operations per diluted share, as published" if "continuing" in w else "earnings per diluted share, as published",
         "seg_sales_guide": part["sales"], "seg_margin_guide": part["margin"], "seg_base_m": {k: M(v) for k, v in base.items()},
         "seg_guide_doc": f"the slides filed with the {doc} (exhibit 99.2)"}
    if f != 1:
        g["eps_guide_note"] = f"${lo:.2f}-{hi:.2f} as published, before the 3-for-2 split"
    guides.append(g)

# ── dividends: each quarterly rate from the first filing that states it in numbers after the split ──
assert by["Q1 FY08"]["source"] == "PN11"
DIV = [{"published": pub("PN11"), "source": "PN11", "quarterly": 0.21, "quote": ROWS["PN11"][row("PN11", "Cash dividends per common share", 2)[0]],
        "note": "$0.21 a quarter after the split (Q1 FY08 release)"},
       {"published": pub("PN15"), "source": "PN15", "quarterly": 0.25, "quote": need("PN15", "The current annual dividend rate is $1.00 per share."),
        "note": "$1.00 a year, the current annual rate the FY2008 10-K states"}]
assert row("PN11", "Cash dividends per common share", 2)[1][0] == 0.21
for sid in ("PN16", "PN17", "PN18", "PN19", "PN21"):
    assert row(sid, "Cash dividends per common share", 2)[1][0] == 0.25, sid
need("PN20", "The current annual dividend rate is $1.00 per share.")

# ── vintages ──
VINTAGES = {
    "PN10": ("Parker-Hannifin Corporation is a leading worldwide full-line diversified manufacturer of motion control products, including fluid power systems, electromechanical controls and related components.",
             "Demand for and supply of the Company’s products may be adversely affected by numerous factors, some of which the Company cannot predict or control, which could adversely affect its results of operations."),
    "PN15": ("Parker-Hannifin Corporation is a leading worldwide full-line diversified manufacturer of motion and control technologies and systems, including fluid power systems, electromechanical controls and related components.",
             "Demand for and supply of the Company’s products may be adversely affected by numerous factors, some of which the Company cannot predict or control, which would adversely affect its results of operations."),
    "PN20": ("Parker-Hannifin Corporation is a leading worldwide full-line diversified manufacturer of motion and control technologies and systems, including fluid power systems, electromechanical controls and related components.",
             "The Company is subject to adverse changes in worldwide economic conditions and volatility in and tightening of the capital and credit markets.")}
ORDER = ["PN20", "PN15", "PN10", "PN8", "PN7", "PN6", "PN5", "PN4"]
DIVS = {"PN10": (0.84, "$1.26 a year before the 3-for-2 split, $0.84 after it (FY2007 10-K)", "The current expected annual dividend rate, before giving effect to the stock split authorized in August 2007, is $1.26 per share."),
        "PN15": (1.00, "$1.00 a year, the current annual rate (FY2008 10-K)", "The current annual dividend rate is $1.00 per share."),
        "PN20": (1.00, "$1.00 a year, the current annual rate (FY2009 10-K)", "The current annual dividend rate is $1.00 per share.")}
VINT = []
for sid in ("PN10", "PN15", "PN20"):
    y = TEN_K[sid]
    for k in (sid, f"{sid}:body"):
        assert not re.search(r"\bcyclical", TXT[load(k)], re.I), (k, "the word cyclical")
    eps, rev, sh, de, ds, srcs = history(ORDER[ORDER.index(sid):])
    d, d0 = FIVE[sid][y], FIVE[sid][y - 1]
    s, s0 = SEG[sid][y], SEG[sid][y - 1]
    ws = [need(f"{sid}:body", x) for x in VINTAGES[sid]]
    _, cfo = row(sid, "Net cash provided by operating activities", 3)
    _, cx = row(sid, "Capital expenditures", 3)
    _, rp = row(sid, r"\(Payments for\) (?:proceeds from common share activity, net|common shares)", 3)
    need(sid, DIVS[sid][2])
    ly, y0 = f"FY{y % 100:02d}", min(int(k) for k in eps)
    items = []
    if y0 <= 1998:
        items.append("FY98 before an extraordinary item")
    conv = [k for k in sorted(de) if de[k]["divided_by"] != 1]
    if conv:
        items.append(f"FY{conv[0][2:]}-FY{conv[-1][2:]} divided by 1.5 for the 3-for-2 split of October 2007, as printed before it")
    if "2008" in eps:
        items.append("FY08 the company's $5.61 without the 8-cent litigation reserve ($5.53 with it)")
    v = {"published": pub(sid), "doc": SRC[sid][2], "sources": srcs, "fy_label": ly, "company": "Parker-Hannifin Corporation",
         "business_line": "motion and control products (Industrial; Aerospace; Climate & Industrial Controls)",
         "fiscal_year_ends": {str(k): f"{k}-06-30" for k in range(y - 9, y + 1)},
         "eps_normalized": eps, "eps_excluded": {}, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds,
         "normalization": "diluted EPS from continuing operations, GAAP, each year from the latest 10-K that reports it: " + "; ".join(items),
         "shares_note": "average diluted shares, millions, on the basis after the 3-for-2 split of October 2007 (the 10-Ks' five-year summaries)",
         "pe_window_start": "1998-01-01",
         "one_off_test": {k: {"source": x[0], "item_k": x[1], "income_k": INC[k], "note": x[2]} for k, x in ONE_OFF.items() if k in eps and int(k) <= y},
         "prev_fy_sales_growth": pct(d0["sales"], d["sales"]), "prev_fy_op_margin": mg(s["segop"], s["sales"]),
         "prev_fy_op_margin_note": f"{ly} total segment operating income {fm(M(s['segop']))} / net sales {fm(M(s['sales']))} (FY{y} 10-K), the segment margin",
         "check_pretax_margin": mg(s["pti"], s["sales"]), "check_pretax_note": f"{ly} income before taxes {fm(M(s['pti']))} / net sales {fm(M(s['sales']))} (FY{y} 10-K)",
         "tax_rate": r4(d["tax"] / s["pti"]), "tax_note": f"{ly} income taxes {fm(M(d['tax']))} on the same income (FY{y} 10-K)",
         "fcf_label": ly, "fcf_b": round((cfo[0] + cx[0]) / 1e6, 3), "fcf_note": f"net cash provided by operating activities {fm(M(cfo[0]))} less capital expenditures {fm(M(-cx[0]))}",
         "cash_return_text": f"{fm(M(-rp[0]))} net paid for common shares in {ly}",
         "groups": [[lbl, M(s[k]), pct(s0[k], s[k])] for k, lbl in SEGS], "groups_basis": f"{ly} segment net sales, $M (FY{y} 10-K segment table)",
         "dividend_annual": DIVS[sid][0], "dividend_note": DIVS[sid][1], "margin_signal_name": "Pre-tax margin change",
         "kind": "DURABLE", "kind_text": "A diversified industrial manufacturer",
         "why": "DURABLE: a diversified manufacturer that no 10-K to date calls cyclical. The FY" + str(y) + " 10-K: '" + ws[0].rstrip(".") + "'; its risk factors: '" + ws[1].rstrip(".") + "'"}
    assert s["sales"] == d["sales"], (sid, "sales: segment table against five-year table")
    VINT.append(v)
for p in out:                                        # the full year of a Q4 release is the 10-K's that follows
    if "fy_actual" in p:
        a = p["fy_actual"]
        v = next(v for v in VINT if v["fy_label"] == a["fy_label"])
        y = str(a["fy"])
        assert abs(v["eps_normalized"][y] - a["eps_normalized"]) < 0.0068 and v["revenue_usd_b"][y] == a["revenue_usd_b"] and abs(v["diluted_shares_m"][y] - a["diluted_shares_m"]) < 0.002, (p["quarter"], a)
        assert (v["check_pretax_margin"], v["tax_rate"], v["prev_fy_op_margin"], v["prev_fy_sales_growth"]) == (a["pretax_margin"], a["tax_rate"], a["op_margin"], a["sales_growth"]), p["quarter"]

# ── prices: the quarterly highs and lows the 10-Ks print, against Yahoo's (which is on today's share basis) ──
FQ = [("07-01", "09-30", -1), ("10-01", "12-31", -1), ("01-01", "03-31", 0), ("04-01", "06-30", 0)]
pc, off_ = 0, []
for sid, years in (("PN20", (2009, 2008, 2007)), ("PN10", (2007, 2006, 2005)), ("PN6", (2004, 2003, 2002)), ("PN3", (2001, 2000, 1999))):
    for y in years:
        i = next(i for i, l in enumerate(ROWS[load(sid)]) if re.match(rf"{y} \| High \| ", norm(l)))
        for hl, line, agg in ((0, i, max), (1, i + 1, min)):
            need(sid, ROWS[sid][line])
            v = cells(sid, line)[1][:4]
            for k, (a, b, off) in enumerate(FQ):
                ds_ = [d for d in DAYS if f"{y + off}-{a}" <= d <= f"{y + off}-{b}"]
                x, w = v[k] / f_(sid), agg(PX[d][hl] for d in ds_)
                pc += 1
                if abs(x / w - 1) > 0.012:
                    off_.append((y, k + 1, "HL"[hl], round(x, 2), round(w, 2)))
print("price checks:", pc, "off by more than 1.2%:", off_)

facts = {
    "_doc": "Dated facts for the PH retrospectives (Parker-Hannifin Corporation). Generated by retro/generators/ph/gen_ph.py from the filings: do not edit by hand (retro/README.md, 'PH').",
    "ticker": "PH", "company": "Parker-Hannifin Corporation", "sources": SOURCES,
    "rule_t": RT, "history_vintages": VINT, "prints": out, "guides": guides, "dividends": DIV, "events": [], "company_names": [],
    "listings": [{"published": pub("PN10"), "effective": "1998-01-01", "source": "PN10", "exchange": "NYSE", "symbol": "PH",
                  "note": need("PN10", "Common Stock Listing: New York Stock Exchange, Stock Symbol PH")}],
    "splits": [{"effective": SPLIT, "ratio": RATIO, "published": "2007-08-29", "source": "PN10", "applied_in_generator": True,
                "note": need("PN10", "the Company’s Board of Directors authorized a 3-shares-for-2 split of the Company’s common shares, payable on October 1, 2007 to shareholders of record as of September 17, 2007")}],
    "price_basis": ("Yahoo's PH series is adjusted for the 3-for-2 splits of 1997-09-08 and 2007-10-02, both before every date built, so a close from 2007-10-02 is the price as traded; "
                    "every per-share figure here is on the same basis")}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist_ph.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(out)} prints, {len(guides)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
