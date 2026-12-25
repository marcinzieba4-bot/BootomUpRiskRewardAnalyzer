#!/usr/bin/env python3
"""
Generate retro/facts/GE.json from SEC filings (retro/README.md, "GE"): General Electric Company, NYSE: GE, CIK 40545.

    python3 retro/tools/edgar.py index 40545 DIR
    python3 retro/tools/edgar.py fetch 40545 DIR --from 1998-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 40545 DIR --from 2007-01-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-Q/A 10-K 10-K/A
    python3 -I retro/generators/ge/gen_ge.py DIR            # -> retro/facts/GE.json, DIR/checklist.json (--check compares only)
    python3 -I retro/tools/verbatim.py DIR/checklist.json

Every figure is read from its own labelled row of its own filing, and every quotation is asserted word for word. The generator asserts:
each Q4 release's full year equals the 10-K's that follows; the four quarters add to the year's revenues where one basis covers them; the
growth the releases state for industrial sales, financial services revenues and total revenues agrees with the figures; a year-ago quarter
stays within 3% of that quarter's own release (adjustments, and businesses moved to discontinued operations); and every daily close lies
inside the price ranges the annual reports print.

Two sides. The statements print three blocks of columns: consolidated, GE (the industrial side, with GECS on the equity basis) and GECS
(General Electric Capital Services). The two growth signals are GE's sales of goods and services and GECS's total revenues.

Dates. A filing counts from its EDGAR acceptance (UTC, converted to ET): before the 16:00 close, that day; after it, the next trading day.
EDGAR gives no time before May 2002: the filing date.

Splits. Only the share count printed for 1997 precedes the 3-for-1 split of 2000 (Yahoo's 2000-05-08): stored as printed, with its source,
and multiplied by the split ('shares_detail'; the builder re-derives it).

Extending: append the later filings to SRC, PRINTS, GUIDES and the vintages and keep every earlier entry as it is.
"""
import datetime as dt
import glob
import html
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

OUT = os.path.join(ROOT, "retro", "facts", "GE.json")
DIR = sys.argv[1]
ET = ZoneInfo("America/New_York")
COMPANY = "General Electric Company"
ACC = {r[3]: r for r in json.load(open(os.path.join(DIR, "allrows.json")))}
norm = lambda s: re.sub(r"\s+", " ", s.replace("\xad", "").replace("\xa0", " ")).strip()

# ── sources: accession, folder, document type, title, what it supports ──
SRC = {
    "GE1": ("0000040545-99-000007", "tenk", "10-K405", "FY1998 Form 10-K405", "rule T's 1997 changes (statement of earnings)"),
    "GE2": ("0000040545-00-000023", "tenk", "10-K405", "FY1999 Form 10-K405", "1997 diluted shares; rule T's 1998 changes (statement of earnings)"),
    "GE3": ("0000040545-01-500023", "tenk", "10-K", "FY2000 Form 10-K", "1998 diluted shares; rule T's 1999 changes (statement of earnings) and 1997 change (segments)"),
    "GE4": ("0000040545-02-000012", "tenk", "10-K405", "FY2001 Form 10-K405", "1997 revenues and diluted EPS; 1999 diluted shares; rule T's 2000 changes (statement of earnings) and 1998 change (segments)"),
    "GE5": ("0000040545-03-000016", "tenk", "10-K", "FY2002 Form 10-K", "1998 revenues and diluted EPS; 2000 diluted shares; rule T's 2001 changes (statement of earnings) and 1999 change (segments)"),
    "GE6": ("0000040545-04-000013", "tenk", "EX-13", "FY2003 Form 10-K (annual report, exhibit 13)", "1999 revenues and diluted EPS; 2001 diluted shares; rule T's 2002 changes (statement of earnings) and 2000 change (segments)"),
    "GE7": ("0000040545-05-000032", "tenk", "10-K/A", "FY2004 Form 10-K/A", "2000 revenues and diluted EPS; 2002 diluted shares; rule T's 2003 changes (statement of earnings) and 2001 change (segments)"),
    "GE8": ("0000040545-07-000007", "tenk", "10-K/A", "FY2005 Form 10-K/A", "2001 revenues and diluted EPS; 2003 diluted shares; rule T's 2004 changes (statement of earnings) and 2002 change (segments)"),
    "GE9": ("0000040545-07-000017", "tenk", "EX-13", "FY2006 Form 10-K (annual report, exhibit 13)", "2002 revenues and diluted EPS; 2004-2006 diluted shares; the 2006 segments; rule T's 2005-2006 changes (statement of earnings) and 2003-2006 changes (segments)"),
    "GE9K": ("0000040545-07-000017", "tenk", "10-K", "FY2006 Form 10-K", "the business and risk-factor sentences"),
    "GE10": ("0000040545-07-000037", "eightk", "EX-99", "Q2 2007 results (8-K exhibit 99)", "the Q2 2007 print"),
    "GE11": ("0000040545-07-000047", "eightk", "8-K", "adjusted statements of earnings for 2003-2006 (8-K, item 8.01)", "2003-2006 revenues and diluted EPS as adjusted, with the businesses sold or held for sale as discontinued operations"),
    "GE12": ("0000040545-07-000048", "eightk", "EX-99", "Q3 2007 results (8-K exhibit 99)", "the Q3 2007 print, the 2007 EPS guide and the $.28 quarterly dividend; the NYSE symbol GE"),
    "GE13": ("0000040545-08-000003", "eightk", "8-K", "adjusted statements of earnings for 2002-2006 (8-K, item 8.01)", "2002-2006 revenues and diluted EPS as adjusted"),
    "GE14": ("0000040545-08-000004", "eightk", "EX-99", "Q4 and full-year 2007 results (8-K exhibit 99)", "the Q4 2007 print, the 2007 figures, the 2008 EPS bound and the $.31 quarterly dividend"),
    "GE15": ("0000040545-08-000011", "tenk", "EX-13", "FY2007 Form 10-K (annual report, exhibit 13)", "the FY2007 history vintage: 2003-2007"),
    "GE15K": ("0000040545-08-000011", "tenk", "10-K", "FY2007 Form 10-K", "the business and risk-factor sentences"),
    "GE16": ("0000040545-08-000014", "eightk", "EX-99", "Q1 2008 results (8-K exhibit 99)", "the Q1 2008 print and the lowered 2008 EPS guide"),
    "GE17": ("0000040545-08-000027", "eightk", "EX-99", "Q2 2008 results (8-K exhibit 99)", "the Q2 2008 print and the 2008 EPS guide"),
    "GE18": ("0000040545-08-000041", "eightk", "EX-99", "revised 2008 guidance (8-K exhibit 99)", "the lowered 2008 EPS guide and the plan for the dividend"),
    "GE19": ("0000909518-08-000745", "eightk", "EX-99", "common stock offering and preferred stock sale (8-K exhibit 99.1)", "the 2008 guide's words on October 1, 2008"),
    "GE20": ("0000040545-08-000051", "eightk", "EX-99.C", "2007 annual report recast for the July 2008 reorganization and discontinued operations (8-K exhibit 99)", "the recast FY2007 history vintage: 2003-2007; the five new segments"),
    "GE21": ("0000040545-08-000052", "eightk", "EX-99", "Q3 2008 results (8-K exhibit 99)", "the Q3 2008 print and the 2008 guide's words"),
    "GE22": ("0000040545-09-000002", "eightk", "EX-99", "Q4 and full-year 2008 results (8-K exhibit 99)", "the Q4 2008 print, the 2008 figures and the 2009 framework"),
    "GE23": ("0000040545-09-000012", "tenk", "10-K", "FY2008 Form 10-K", "the FY2008 history vintage: 2004-2008; the business and risk-factor sentences"),
    "GE24": ("0000797463-09-000010", "eightk", "EX-99", "reduction of the quarterly dividend (8-K exhibit 99)", "the $.10 quarterly dividend for the second half of 2009"),
    "GE25": ("0000040545-09-000023", "eightk", "EX-99", "Q1 2009 results (8-K exhibit 99)", "the Q1 2009 print"),
    "GE26": ("0000040545-09-000035", "eightk", "EX-99", "Q2 2009 results (8-K exhibit 99)", "the Q2 2009 print"),
    "GE27": ("0000040545-09-000056", "eightk", "EX-99.1", "Q3 2009 results (8-K exhibit 99.1)", "the Q3 2009 print"),
}
RAW_HTML = {"GE3", "GE5"}            # HTML with the tables as preformatted text: read as text, line by line
FILE, TXT, ROWS, CHECK = {}, {}, {}, {}


def load(sid):
    if sid in TXT:
        return sid
    acc, folder, typ = SRC[sid][:3]
    typ = typ.replace("/", "_")
    fs = [f for f in glob.glob(os.path.join(DIR, folder, acc, typ + "__*"))]
    rows = [f for f in fs if f.endswith(".rows.txt")]
    plain = [f for f in fs if not f.endswith(".rows.txt")]
    use = plain if sid in RAW_HTML or not plain[0].endswith(".htm") else rows      # the plain-text filings (before 2002) are read as filed
    assert len(use) == 1, (sid, fs)
    t = open(use[0], encoding="utf-8", errors="replace").read()
    if not use[0].endswith(".rows.txt"):
        t = re.sub(r"<br\s*/?>|</p>|</tr>|</div>", "\n", t, flags=re.I)
        t = html.unescape(re.sub(r"<[A-Za-z/!][^>]*>", "", t)).replace("\xa0", " ")
        use[0] = os.path.join(DIR, "text_" + sid + ".txt")
        with open(use[0], "w", encoding="utf-8") as fh:
            fh.write(t)
    ls = t.splitlines()
    if sid in ("GE2", "GE5"):            # their rows wrap: a line of figures alone continues the line above
        out = []
        for l in ls:
            if out and re.search(r"\d|--", l) and re.fullmatch(r"[\s\d$,.()-]+", l) and not re.fullmatch(r"[\s-]*-{4,}[\s-]*", l):
                out[-1] += " " + l
            else:
                out.append(l)
        ls = out
    FILE[sid], TXT[sid], ROWS[sid] = use[0], norm(t), ls
    return sid


def need(sid, s):
    """The string must be in the document, word for word; it goes on the checklist."""
    load(sid)
    assert norm(s) in TXT[sid], (sid, "not in the filing", s)
    c = CHECK.setdefault(FILE[sid], [])
    if norm(s) not in c:
        c.append(norm(s))
    return s


def cells(line):
    """The numbers of a table row in order: percentages, footnote marks and split brackets are left out; a dash is 0."""
    if "|" in line:
        cs = [c.strip() for c in line.split("|")[1:]]
    else:
        cs = re.split(r"\s+", re.sub(r"\(\s+", "(", line.replace("$", " ")).strip())
    out = []
    for c in cs:
        c = c.replace("$", "").replace(",", "").strip()
        if c in ("-", "–", "—", "--"):
            out.append(0.0)
        elif re.fullmatch(r"\(\d*\.?\d+\)", c):
            out.append(-float(c[1:-1]))
        elif re.fullmatch(r"\d*\.?\d+", c):
            out.append(float(c))
    return out


def find(sid, label, n, a=0, b=None):
    """(line number, first n numbers) of the first line from a on whose label matches and that holds at least n numbers."""
    load(sid)
    for i in range(a, b or len(ROWS[sid])):
        l = ROWS[sid][i].replace("\xa0", " ")
        m = re.match(rf"\s*(?:{label})(?=[\s$(|]|$)", l)
        if m:
            v = cells(l[m.end():] if "|" not in l else l)
            if len(v) >= n:
                need(sid, l)
                return i, v[:n]
    raise SystemExit(f"{sid}: no row {label!r} with {n} numbers from line {a}")


def at(sid, pat, a=0):
    load(sid)
    return next(i for i in range(a, len(ROWS[sid])) if re.search(pat, norm(ROWS[sid][i])))


def yahoo():
    c = retro_tool.chart("GE")
    q, off = c["indicators"]["quote"][0], c["meta"]["gmtoffset"]
    day = lambda t: dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
    sp = {day(v["date"]): v["numerator"] / v["denominator"] for v in c["events"]["splits"].values()}
    return {day(t): (q["high"][i], q["low"][i], q["close"][i]) for i, t in enumerate(c["timestamp"]) if q["close"][i] is not None}, sp


PX, YSPLIT = yahoo()
DAYS = sorted(PX)
SPLITS = [{"effective": "2000-05-08", "ratio": 3, "published": None, "source": "GE3", "note": need("GE3", "3-for-1 stock split effective on April 27, 2000")}]
assert {d: r for d, r in YSPLIT.items() if "1997-12-31" < d < "2010-01-01"} == {s["effective"]: s["ratio"] for s in SPLITS}
LATER = math.prod(r for d, r in YSPLIT.items() if d > "2010-01-01")      # what Yahoo booked after the range: undone, never named in a fact

SOURCES = {}
for sid, (acc, folder, typ, title, supports) in SRC.items():
    r = ACC[acc]
    if re.search(r"T0[45]:00:00", r[1]):
        assert r[0] < "2002-05-01", (sid, "no acceptance time")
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
    SOURCES[sid] = {"published": day, "filed": how, "title": f"{COMPANY}, {title} (accession {acc})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/40545/{acc.replace('-', '')}/{r[4]}" if r[4] else
                           f"https://www.sec.gov/Archives/edgar/data/40545/{acc}.txt", "supports": supports}
pub = lambda sid: SOURCES[sid]["published"]
for s in SPLITS:
    s["published"] = pub(s["source"])     # the annual report that describes it; 'effective' is the date the builder uses
f_ = lambda sid: math.prod(s["ratio"] for s in SPLITS if pub(sid) < s["effective"])
r4 = lambda v: round(v, 4)
pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mg = lambda x, s: round(x / s * 100 + 0.0, 2)

# ── five-year selected data (revenues, diluted EPS from continuing operations before accounting changes), diluted shares, statements, segments ──
EPS_CO = r"(?:Earnings from continuing operations before )?(?:Earnings before )?accounting changes ?(?:-+|—|–) ?diluted|changes - diluted|Earnings from continuing operations – diluted"
FIVE = {}


def five(sid, last, a, rev_label="Revenues"):
    i, rev = find(sid, rev_label, 5, a)
    j, eps = find(sid, EPS_CO, 5, i)
    FIVE[sid] = {last - k: {"rev": rev[k], "eps": eps[k]} for k in range(5)}


for sid, last, anchor in (("GE4", 2001, r"^GENERAL ELECTRIC COMPANY AND CONSOLIDATED AFFILIATES$"), ("GE5", 2002, r"^GENERAL ELECTRIC COMPANY AND CONSOLIDATED AFFILIATES$"),
                          ("GE6", 2003, r"^SELECTED FINANCIAL DATA$"), ("GE7", 2004, r"^The selected financial data set forth in this Item 6"),
                          ("GE8", 2005, r"^GENERAL ELECTRIC COMPANY AND CONSOLIDATED AFFILIATES - AS RESTATED$"), ("GE9", 2006, r"per-share amounts in dollars\) \| 2006 \| 2005 \| 2004 \| 2003 \| 2002"),
                          ("GE15", 2007, r"per-share amounts in dollars\) \| 2007 \| 2006 \| 2005 \| 2004 \| 2003"), ("GE20", 2007, r"per-share amounts in dollars\) \| 2007 \| 2006 \| 2005 \| 2004 \| 2003"),
                          ("GE23", 2008, r"per-share amounts in dollars\) \| 2008 \| 2007 \| 2006 \| 2005 \| 2004")):
    five(sid, last, at(sid, anchor))
assert [FIVE["GE8"][y]["eps"] for y in (2005, 2001)] == [1.76, 1.26]
SHARES = {}
for sid, last in (("GE2", 1999), ("GE3", 2000), ("GE4", 2001), ("GE5", 2002), ("GE6", 2003), ("GE7", 2004), ("GE8", 2005), ("GE9", 2006), ("GE15", 2007), ("GE20", 2007), ("GE23", 2008)):
    v = find(sid, "Total average equivalent shares", 6)[1]            # diluted, basic, a pair a year
    SHARES[sid] = {last - k: v[2 * k] for k in range(3)}


PRETAX = r"(?i:(?:earnings from continuing operations )?(?:earnings )?before income taxes(?: and accounting changes)?|operations before income taxes|income taxes and accounting changes)"


def statement(sid, last, a=0):
    """The statement of earnings, three years: consolidated revenues and earnings before income taxes, GE's sales of goods and services, GECS's revenues."""
    i, g0 = find(sid, "Sales of goods", 3, a)
    i1, rev = find(sid, "Total revenues", 3, i)
    i2, pti = find(sid, PRETAX, 3, i1)
    j, g = find(sid, "Sales of goods", 6, i2)
    _, s = find(sid, "Sales of services", 6, j)
    _, t = find(sid, "Total revenues", 6, j)
    assert all(abs(t[3 + k] + t[k] - rev[k]) < rev[k] * 0.12 for k in range(3)), (sid, rev, t)
    return {last - k: {"rev": rev[k], "pti": pti[k], "ind": g[k] + s[k], "fs": t[3 + k]} for k in range(3)}


ST = {sid: statement(sid, y) for sid, y in (("GE1", 1998), ("GE2", 1999), ("GE3", 2000), ("GE4", 2001), ("GE5", 2002), ("GE6", 2003), ("GE7", 2004), ("GE8", 2005), ("GE9", 2006),
                                            ("GE15", 2007), ("GE20", 2007), ("GE23", 2008))}


def seg_totals(sid, last):
    """The summary of operating segments, five years: total segment profit and consolidated revenues."""
    i, sp = find(sid, "Total segment profit", 5)
    k = [j for j in range(i) if re.match(r"\s*CONSOLIDATED REVENUES", ROWS[sid][j], re.I) and len(cells(ROWS[sid][j])) >= 5][-1]
    need(sid, ROWS[sid][k])
    rv = cells(ROWS[sid][k])[:5]
    return {last - n: {"sp": sp[n], "rev": rv[n]} for n in range(5)}


SG = {sid: seg_totals(sid, y) for sid, y in (("GE3", 2000), ("GE4", 2001), ("GE5", 2002), ("GE6", 2003), ("GE7", 2004), ("GE8", 2005), ("GE9", 2006), ("GE15", 2007), ("GE20", 2007), ("GE23", 2008))}
OLD = ["Infrastructure", "Commercial Finance", "GE Money", "Healthcare", "NBC Universal", "Industrial"]
NEW = ["Energy Infrastructure", "Technology Infrastructure", "NBC Universal", "Capital Finance", "Consumer & Industrial"]


def groups(sid, names):
    a = at(sid, r"^Summary of Operating Segments$")
    a = at(sid, r"(?i)^revenues$", a)
    v = {n: find(sid, re.escape(n) + r"(?: \(a\))?", 5, a, a + 14)[1] for n in names}
    t = find(sid, "Total segment revenues", 5, a, a + 14)[1]
    for k in range(5):
        assert abs(sum(x[k] for x in v.values()) - t[k]) <= 1, (sid, "segments do not add", k)
    return [[n, round(x[0] / 1000, 3), pct(x[1], x[0])] for n, x in v.items()]


# ── the 8-Ks that adjust earlier years ──
def adjusted(sid, years, rows_):
    """Each block 'As reported ... Adjusted': the figure after the block's heading."""
    out, a = {}, at(sid, r"^GE Consolidated \(a\) \| 2006 \| 2005 \| 2004 \| 2003")
    for key, head, lab in rows_:
        i = at(sid, head, a)
        out[key] = find(sid, lab, len(years), i)[1]
        a = i if key != "eps" else a
    return {y: {k: v[n] for k, v in out.items()} for n, y in enumerate(years)}


ADJ1 = adjusted("GE11", [2006, 2005, 2004, 2003], [("rev", "^Revenues$", "Adjusted"), ("pti", "^Earnings from continuing operations before income taxes$", "Adjusted"),
                                                    ("inc", "^Earnings from continuing operations$", "Adjusted"), ("eps", "^Per-share amounts - earnings from continuing operations$", "Diluted, as adjusted")])
ADJ2 = adjusted("GE13", [2006, 2005, 2004, 2003, 2002], [("rev", "^Revenues$", "Adjusted"), ("pti", "^Earnings from continuing operations before income taxes$", "Adjusted"),
                                                          ("inc", "^Earnings from continuing operations before accounting changes$", "Adjusted"),
                                                          ("eps", "^Per-share amounts – earnings from continuing operations$", "Diluted, as adjusted")])
# the October 8-K's $1.26 for 2003 is after the $0.06 cumulative effect of accounting changes: with the $.28 of discontinued operations it makes the $1.54 of net earnings.
# Its earnings from continuing operations over that year's diluted shares give the figure before accounting changes, the measure of every other year.
assert ADJ1[2003]["eps"] == 1.26 and round(ADJ1[2003]["inc"] / SHARES["GE8"][2003], 2) == 1.32
need("GE11", "Diluted, as adjusted | 0.13 | (0.06) | 0.15 | 0.28"), need("GE11", "Diluted, as adjusted | 1.99 | 1.57 | 1.64 | 1.54")
for y in (2006, 2005, 2004):
    assert abs(ADJ1[y]["inc"] / SHARES["GE9"][y] - ADJ1[y]["eps"]) < 0.0051, y
ADJ1[2003]["eps"] = 1.32
FIVE["GE11"], FIVE["GE13"] = ADJ1, ADJ2

# ── history: each year from the latest filing that reports it ──
E_ORDER = ["GE23", "GE20", "GE15", "GE13", "GE11", "GE9", "GE8", "GE7", "GE6", "GE5", "GE4"]
S_ORDER = ["GE23", "GE20", "GE15", "GE9", "GE8", "GE7", "GE6", "GE5", "GE4", "GE3", "GE2"]


def history(first, last):
    eps, rev, sh, de, ds, src = {}, {}, {}, {}, {}, [first]
    day = pub(first)
    for y in range(last - 9, last + 1):
        k = next(s for s in E_ORDER if pub(s) <= day and y in FIVE[s])
        n = next(s for s in S_ORDER if pub(s) <= day and y in SHARES[s])
        d, f = FIVE[k][y], f_(n)
        assert f_(k) == 1
        eps[str(y)], rev[str(y)], sh[str(y)] = d["eps"], r4(d["rev"] / 1000), round(SHARES[n][y] * f, 1)
        de[str(y)] = {"printed": d["eps"], "source": k, "divided_by": 1}
        ds[str(y)] = {"printed_m": SHARES[n][y], "source": n, "times": f}
        src += [k, n]
    v = [rev[y] for y in sorted(rev)]
    assert all(-0.2 < y / x - 1 < 0.2 for x, y in zip(v, v[1:])), (first, rev)
    if de.get("2003", {}).get("source") == "GE11":
        de["2003"]["derived"] = "earnings from continuing operations $13,302M / 10,075M diluted shares (FY2005 10-K/A); the 8-K prints $1.26, after the $0.06 cumulative effect of accounting changes"
    return eps, rev, sh, de, ds, sorted(dict.fromkeys(src), key=lambda s: (s != first, -int(s[2:])))


# ── rule T: annual changes 1997-2006, each from the latest 10-K public on 2008-01-04 whose table shows both years ──
PAIR = {1997: "GE1", 1998: "GE2", 1999: "GE3", 2000: "GE4", 2001: "GE5", 2002: "GE6", 2003: "GE7", 2004: "GE8", 2005: "GE9", 2006: "GE9"}
PSEG = {1997: "GE3", 1998: "GE4", 1999: "GE5", 2000: "GE6", 2001: "GE7", 2002: "GE8", 2003: "GE9", 2004: "GE9", 2005: "GE9", 2006: "GE9"}
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in (("industrial", 1), ("financial", 1), ("revenue", 1), ("seg_margin", 10), ("pretax_margin", 10))}
for y, sid in PAIR.items():
    s, g, two = ST[sid], SG[PSEG[y]], lambda d, k: [d[y - 1][k], d[y][k]]
    RT["industrial"]["raw"][str(y)] = {"source": sid, "x": two(s, "ind")}
    RT["financial"]["raw"][str(y)] = {"source": sid, "x": two(s, "fs")}
    RT["revenue"]["raw"][str(y)] = {"source": sid, "x": two(s, "rev")}
    RT["seg_margin"]["raw"][str(y)] = {"source": PSEG[y], "x": two(g, "sp"), "s": two(g, "rev")}
    RT["pretax_margin"]["raw"][str(y)] = {"source": sid, "x": two(s, "pti"), "s": two(s, "rev")}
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
PRINTS = [("Q2 2007", "GE10"), ("Q3 2007", "GE12"), ("Q4 2007", "GE14"), ("Q1 2008", "GE16"), ("Q2 2008", "GE17"), ("Q3 2008", "GE21"), ("Q4 2008", "GE22"), ("Q1 2009", "GE25"),
          ("Q2 2009", "GE26"), ("Q3 2009", "GE27")]
REVW = {      # the release's own line on revenues
    "GE10": "Revenues of $42.3 billion, up 12%; Organic revenue growth of 8%",
    "GE12": "Revenues of $42.5 billion, up 12%; organic revenue growth of 8%; global revenue growth of 15%",
    "GE14": "4Q revenues of $48.6 billion, up 18%; organic revenue growth of 10%; global revenue growth of 27%",
    "GE16": "Revenues of $42.2 billion, up 8%; Global revenue growth of 22%",
    "GE17": "Revenues of $46.9 billion, up 11%; organic revenue growth of 5%",
    "GE21": "Third quarter revenues from continuing operations were $47.2 billion, up 11%.",
    "GE22": "4Q revenues of $46.2 billion, impacted by stronger U.S. dollar and business exits",
    "GE25": "Revenues of $38.4 billion, down 9%; Industrial sales down 1%; financial services revenues down 20%; Industrial organic revenue was flat year-over-year",
    "GE26": "Company revenues of $39.1 billion, down 17% (down 12% FX-adjusted); Industrial sales down 7%; financial services revenues down 29%, reflecting shrinkage at GE Capital",
    "GE27": "Company revenues of $37.8 billion, down 20%, primarily due to GE Capital reduction, Industrial organic sales decline, no counterpart to 3Q ’08 Olympics and effects of currency exchange rates"}
ORDERS = {    # the release's first line on orders below its title: the highlights' line, or in Q2 2009, which has none, the first sentence
    "GE10": "Total orders of $25 billion, up 32%; major equipment orders of $13.1 billion, up 54%; services orders of $8.1 billion, up 11%",
    "GE12": "Total orders of $24 billion, up 20%; major equipment orders of $12 billion, up 39%; services orders of $8.2 billion, up 4%",
    "GE14": "4Q total orders of $27 billion, up 18%; major equipment orders of $14.1 billion, up 33%;",
    "GE16": "Total orders of $24 billion, up 8%; major equipment orders of $12 billion, up 11%;",
    "GE17": "Services orders of $9.5 billion, up 19%; major equipment orders of $13.7 billion, up 4%, outpacing shipments 1.3x; total orders of $26.9 billion, up 8%",
    "GE21": "Total orders backlog of $170 billion; equipment backlog up 19%; service backlog up 22%",
    "GE22": "Infrastructure 4Q orders declined 6%; Total equipment and services backlog grew to $172 billion, up 9%",
    "GE25": "Total equipment and services backlog steady at $171 billion; 1Q Infrastructure orders totaled $19 billion, down 10%",
    "GE26": "Highlights for the quarter included sustained strength in high-margin services where orders grew 2% and contractual services backlog reached an all-time high of $122 billion.",
    "GE27": "Total company orders of $18.4 billion, down 18%; equipment orders up $0.7 billion from 2Q ’09; total backlog of $174 billion, a record high"}
STATED = {    # growth the release states in words, against the figures: (field, phrase, value)
    "GE10": [], "GE12": [],
    "GE14": [], "GE16": [("fin_pct", "Financial services revenues grew 3% over last year to $18.1 billion.", 3), ("ind_pct", "Industrial sales were $24.2 billion, an increase of 12% from first quarter of 2007.", 12)],
    "GE17": [], "GE21": [("fin_pct", "GE Capital Services’ (GECS) revenues grew 2% over last year to $18.4 billion.", 2), ("ind_pct", "Industrial sales were $28.9 billion, an increase of 17% from the third quarter of 2007.", 17)],
    "GE22": [("fin_pct", "GECS revenues fell 18% from the fourth quarter of 2007.", -18), ("ind_pct", "Industrial sales were $31.1 billion, a 7% increase from fourth quarter 2007.", 7)],
    "GE25": [("fin_pct", "GE Capital Services’ (GECS) revenues fell 20% over last year to $14.4 billion.", -20), ("ind_pct", "Industrial sales were $24.0 billion, down 1% from the first quarter of 2008.", -1)],
    "GE26": [("fin_pct", REVW["GE26"], -29), ("ind_pct", REVW["GE26"], -7)],
    "GE27": [("fin_pct", "GE Capital Services (GECS) revenues declined 31%", -31), ("ind_pct", "Industrial sales were down 13%.", -13)]}
QHEAD = r"^(?:Three months ended|(?:Third|Fourth) quarter ended) (?:March|June|September|December) \d+ \|"
NEXT = {1: "Q2 print (mid-July)", 2: "Q3 print (mid-October)", 3: "Q4 print (January)", 4: "Q1 print (mid-April)"}
QEND = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
prints, by = [], {}
for qn, sid in PRINTS:
    q, fy = int(qn[1]), int(qn[-4:])
    rows = {}

    def g(label, n, a, key, b=None):
        i, v = find(sid, label, n, a, b)
        rows[key] = norm(ROWS[sid][i])
        return i, v

    def block(a, tag=""):
        i, rev = g("Total revenues", 6, a, tag + "total revenues")
        _, ind = g("Sales of goods and services", 6, a, tag + "sales of goods and services")
        j, pti = g(r"(?:Earnings (?:\(loss\) )?from continuing operations )?(?:before )?income taxes", 6, i, tag + "earnings before income taxes")
        _, tax = find(sid, r"(?:Provision|Benefit \(provision\)) for income taxes", 6, j)
        k, eps = g("Diluted earnings per share", 2, j, tag + "diluted eps from continuing operations")
        head = next(l for l in reversed(ROWS[sid][j:k]) if re.match(r"(?i)per-share amounts|continuing|operations", l))
        assert "net earnings" not in head.lower(), (sid, head)
        _, sh = g("Diluted shares", 2, k, tag + "diluted shares")
        _, fe = g("(?:GECS earnings from continuing )?operations", 4, a, tag + "GECS earnings from continuing operations", i) if re.search(
            "(?m)^GECS earnings from continuing$", "\n".join(ROWS[sid][a:i])) else g("GECS earnings from continuing operations", 4, a, tag + "GECS earnings from continuing operations", i)
        return dict(rev=rev, ind=ind, pti=pti, tax=tax, eps=eps, sh=sh, fe=fe, i=i)

    a = at(sid, QHEAD)
    assert QEND[q] in ROWS[sid][a], (sid, ROWS[sid][a])
    B = block(a)
    _, prov = g("(?:Provision for losses on financing )?receivables", 2, B["i"], "provision for losses on financing receivables")
    sm = at(sid, r"^Summary of Operating Segments")
    _, sp = g("Total segment profit", 2, sm, "total segment profit")
    cash = g("Cash & marketable securities", 1, 0, "cash and marketable securities")[1][0]
    rev, ind, fin, pti, eps = B["rev"], B["ind"][2:4], B["rev"][4:6], B["pti"], B["eps"]
    raw = {"rev_m": rev[0], "rev_prior_m": rev[1], "ind_m": ind[0], "ind_prior_m": ind[1], "fin_m": fin[0], "fin_prior_m": fin[1], "sp_m": sp[0], "sp_prior_m": sp[1],
           "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1], "dil_sh_m": B["sh"][0]}
    segm, ptm = mg(sp[0], rev[0]), mg(pti[0], rev[0])
    for t in (REVW[sid], ORDERS[sid]):
        need(sid, t)
    d = dt.date.fromisoformat(pub(sid))
    P = {"quarter": qn, "fy": fy, "q": q, "published": pub(sid), "source": sid, "release": f"{MON[d.month - 1]} {d.day}", "release_time": SOURCES[sid]["filed"], "raw": raw, "rows": rows,
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct(rev[1], rev[0]), "ind_pct": pct(ind[1], ind[0]), "fin_pct": pct(fin[1], fin[0]),
         "segm": segm, "segm_bp": round((segm - mg(sp[1], rev[1])) * 100 + 0.0, 1), "ptm": ptm, "ptm_bp": round((ptm - mg(pti[1], rev[1])) * 100 + 0.0, 1),
         "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": B["sh"][0],
         "sales_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier ('{REVW[sid].rstrip('.;')}')",
         "seg_note": f"industrial sales ${ind[0]:,.0f}M vs ${ind[1]:,.0f}M, GECS revenues ${fin[0]:,.0f}M vs ${fin[1]:,.0f}M; GECS earnings from continuing operations "
                     f"${B['fe'][2]:,.0f}M vs ${B['fe'][3]:,.0f}M, its provision for losses on financing receivables ${prov[0]:,.0f}M vs ${prov[1]:,.0f}M",
         "margin_note": f"total segment profit ${sp[0]:,.0f}M vs ${sp[1]:,.0f}M, earnings from continuing operations before income taxes ${pti[0]:,.0f}M vs ${pti[1]:,.0f}M"
                        + (", before the share of noncontrolling interests in both years" if fy == 2009 else ""),
         "eps_note": f"diluted, continuing operations, ${eps[0]:.2f} vs ${eps[1]:.2f}", "orders_note": f"'{ORDERS[sid].rstrip('.,;')}'",
         "cash_note": f"cash and marketable securities ${cash:g}B at {QEND[q]}, {fy}", "next_print": NEXT[q], "source_title": SRC[sid][3]}
    for key, phrase, v in STATED[sid]:
        need(sid, phrase)
        assert abs(P[key] - v) <= 0.6, (sid, key, P[key], v)
    m = re.search(r"(up|down) (\d+)%", REVW[sid])
    if m:
        assert abs(P["sales_pct"] - int(m[2]) * (1 if m[1] == "up" else -1)) <= 0.6, (sid, P["sales_pct"])
    ago = by.get(f"Q{q} {fy - 1}")
    if ago:
        moved = {k: round(raw[k[:-2] + "_prior_m"] / ago["raw"][k] - 1, 4) for k in ("rev_m", "ind_m", "fin_m", "sp_m")}
        assert all(abs(x) < (0.025 if k == "fin_m" else 0.03) for k, x in moved.items()), (qn, moved)
        print(qn, "year-ago quarter against its own release:", moved, "EPS", raw["eps_q_prior"], ago["raw"]["eps_q"])
    if q == 4:
        Y = block(at(sid, r"^Years ended December 31 \|"), "year: ")
        spy = cells(ROWS[sid][find(sid, "Total segment profit", 5, sm)[0]])[3:5]
        nm = OLD if fy == 2007 else NEW
        seg = {x: cells(ROWS[sid][find(sid, re.escape(x) + r"(?: \(a\))?", 5, sm)[0]])[3:5] for x in nm}
        tot = cells(ROWS[sid][find(sid, "Total segment revenues", 5, sm)[0]])[3]
        assert abs(sum(v[0] for v in seg.values()) - tot) <= 1, (sid, seg, tot)
        k = f"FY{fy % 100:02d}"
        P["fy_actual"] = {"fy": fy, "fy_label": k, "eps_normalized": Y["eps"][0], "revenue_usd_b": r4(Y["rev"][0] / 1000), "diluted_shares_m": Y["sh"][0],
                          "op_margin": mg(spy[0], Y["rev"][0]), "op_margin_note": f"{k} total segment profit ${spy[0]:,.0f}M / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "pretax_margin": mg(Y["pti"][0], Y["rev"][0]),
                          "pretax_margin_note": f"{k} earnings from continuing operations before income taxes ${Y['pti'][0]:,.0f}M / revenues ${Y['rev'][0]:,.0f}M ({qn} release)",
                          "tax_rate": r4(-Y["tax"][0] / Y["pti"][0]), "tax_note": f"{k} provision for income taxes ${-Y['tax'][0]:,.0f}M / earnings before income taxes ${Y['pti'][0]:,.0f}M",
                          "sales_growth": pct(Y["rev"][1], Y["rev"][0]), "groups": [[x, round(v[0] / 1000, 3), pct(v[1], v[0])] for x, v in seg.items()],
                          "groups_basis": f"{k} segment revenues ({qn} release)", "normalization_note": f"{k} ${Y['eps'][0]:.2f} from the {qn} release's full year, as reported, until the 10-K"}
    by[qn] = P
    prints.append(P)
assert sum(by[f"Q{q} 2008"]["raw"]["rev_m"] for q in (1, 2, 3, 4)) - 182515 < 100

# ── guides: the fiscal year's EPS range, as the filings state it; no filing guides a year's total revenues in numbers ──
ON_TRACK = "the company’s performance remains on track with the earnings guidance we provided last week for 2008"
GUIDES = [
    dict(fy=2007, sid="GE12", doc="Q3 2007 release", eps=[2.19, 2.22], quote="We are reaffirming guidance of $2.19 – 2.22, up 18-19% for the full year"),
    dict(fy=2008, sid="GE14", doc="Q4 2007 release", eps=None, bound="at least $2.42", quote="We see full-year 2008 continuing EPS of at least $2.42, an increase of 10%+ over comparable 2007 earnings.",
         note="a one-sided bound, not a figure"),
    dict(fy=2008, sid="GE16", doc="Q1 2008 release", eps=[2.20, 2.30], quote="We are lowering our full-year EPS guidance to $2.20-2.30 from continuing operations for growth of 0-5%.",
         more=["As a part of this guidance, we expect our industrial earnings to grow 10-15% and financial services earnings to decline 5-10%."]),
    dict(fy=2008, sid="GE17", doc="Q2 2008 release", eps=[2.20, 2.30], quote="reaffirming guidance of $2.20-2.30, up 0-5% for the full year"),
    dict(fy=2008, sid="GE18", doc="8-K of September 25, 2008", eps=[1.95, 2.10], quote="is revising its earnings guidance for the full year to $19.5 to $21 billion ($1.95 to $2.10 per share) from $22 to $23 billion ($2.20 to $2.30 per share)."),
    dict(fy=2008, sid="GE19", doc="8-K of October 1, 2008", eps=None, quote=ON_TRACK, note="words with the share offering: the last range stands"),
    dict(fy=2008, sid="GE21", doc="Q3 2008 release", eps=None, quote="We are on track to meet our September 25 revised guidance for the full year, adjusted for dilution",
         note="no new range in the release, and the effect of the new shares not given: the last range stands"),
    dict(fy=2009, sid="GE22", doc="Q4 2008 release", eps=None, quote="we presented a 2009 financial framework of Infrastructure and Media earnings growth of 0-5%. In addition, we have a differentiated financial "
         "services model and should earn approximately $5 billion in Capital Finance earnings.",
         note="segment earnings alone, before corporate items, interest and taxes: no figure for the company"),
    dict(fy=2009, sid="GE25", doc="Q1 2009 release", eps=None, quote="which included a smaller but still-profitable GE Capital and 0-5% earnings growth in our Industrial segments", note="segment earnings in words: no figure for the company"),
    dict(fy=2009, sid="GE26", doc="Q2 2009 release", eps=None, quote="We see a 2009 that is consistent with our original framework.", note="words: no figure for the company"),
]
guides = []
for x in GUIDES:
    for t in [x["quote"]] + x.get("more", []):
        need(x["sid"], t)
    guides.append({"fy": x["fy"], "published": pub(x["sid"]), "source": x["sid"], "doc": x["doc"], "quote": x["quote"], "more_quotes": x.get("more", []), "eps_guide": x["eps"],
                   "eps_guide_note": "diluted EPS range, continuing operations" if x["eps"] else None, "eps_bound": x.get("bound"), "rev_guide_usd_b": None, "note": x.get("note")})
assert [round(pct(1.86, v)) for v in (2.19, 2.22)] == [18, 19] and [math.floor(pct(2.20, v) + 0.5) for v in (2.20, 2.30)] == [0, 5]     # the growth the releases attach to each range

# ── dividends: each rate from the first filing found that states it in numbers ──
D28, D31 = "Dividends declared per share | 0.28 | 0.25 | 12%", "Dividends declared per share | 0.31 | 0.28 | 11%"
need("GE12", D28), need("GE14", D31)
D10 = need("GE24", "today authorized a plan to reduce the Company’s quarterly dividend to $.10 from $0.31 per outstanding share of the Company's common stock, effective for the second half of 2009.")
DIV = [{"published": pub("GE12"), "source": "GE12", "quarterly": 0.28, "note": f"$0.28 a quarter: '{D28}' (the Q3 2007 release)"},
       {"published": pub("GE14"), "source": "GE14", "quarterly": 0.31, "note": f"$0.31 a quarter: '{D31}' (the Q4 2007 release)"},
       {"published": pub("GE24"), "source": "GE24", "quarterly": 0.10, "note": f"$0.10 a quarter: the Board '{D10.rstrip('.')}' (8-K of February 27, 2009)"}]

# ── vintages ──
word = lambda sid, w: len(re.findall(rf"(?i)\b{w}\b", TXT[load(sid)]))
assert word("GE9K", "cyclical") == 1 and need("GE9K", "Our business is cyclical and is sensitive to variations in price and to the effects of supply/demand factors on the cost of utilities and raw materials such as "
                                              "benzene, cumene and phenol.") and not any(word(s, "cyclical") for s in ("GE9", "GE15", "GE15K", "GE20", "GE23"))
need("GE12", "the company realized a $1.8 billion after-tax benefit from the sale of its Plastics business")
BIZ06 = need("GE9K", "GE is one of the largest and most diversified industrial corporations in the world.")
BIZ07 = "We are one of the largest and most diversified technology, media, and financial services corporations in the world."
ECON = "Our global business is affected by local economic environments, including inflation, recession and currency volatility."
FIN08 = "Difficult conditions in the financial services markets have materially and adversely affected the business and results of operations of GE Capital and we do not expect these conditions to improve in the near future."
LINE = "power generation, aircraft engines, medical imaging, NBC Universal, appliances, commercial and consumer finance"
NORM = "diluted EPS from continuing operations before accounting changes, as reported, each year from the latest filing that reports it"


def vintage(sid, y, doc, kid, kdoc, why, nm, dq, dq_note, own, extra=""):
    eps, rev, sh, de, ds, srcs = history(sid, y)
    k = f"FY{y % 100:02d}"
    return {
        "published": pub(sid), "doc": doc, "sources": list(dict.fromkeys(srcs + own.get("sources", []) + [kid])), "company": COMPANY, "exchange": "NYSE", "symbol": "GE", "business_line": LINE, "fy_label": k,
        "fiscal_year_ends": {yy: f"{yy}-12-31" for yy in eps}, "eps_normalized": eps, "revenue_usd_b": rev, "diluted_shares_m": sh, "eps_detail": de, "shares_detail": ds, "eps_excluded": {},
        "shares_note": "average diluted shares, millions" + (", on the share basis after the 3-for-1 split of 2000" if "1997" in sh else ""), "normalization": NORM + extra,
        "pe_window_start": f"{y - 9}-01-01", "prev_fy_op_margin": mg(*own["sp"][:2]), "prev_fy_op_margin_note": f"{k} total segment profit ${own['sp'][0]:,.0f}M / revenues ${own['sp'][1]:,.0f}M ({own['sp'][2]})",
        "check_pretax_margin": mg(own["pti"], own["rev"]), "check_pretax_note": f"{k} earnings from continuing operations before income taxes ${own['pti']:,.0f}M / revenues ${own['rev']:,.0f}M ({doc})",
        "tax_rate": r4(own["tax"] / own["pti"]), "tax_note": f"{k} income taxes ${own['tax']:,.0f}M / earnings before income taxes ${own['pti']:,.0f}M ({doc}{own.get('tax_how', '')})", "prev_fy_sales_growth": pct(rev[str(y - 1)], rev[str(y)]),
        "dividend_annual": round(dq * 4, 4), "dividend_note": dq_note, "cash_label": k, "cash_flow_b": own["cfo"], "cash_note": own["cfo_note"], "cash_return_text": own["ret"], "groups": nm[0], "groups_basis": nm[1],
        "margin_signal_name": "Pre-tax margin change", "kind": "DURABLE", "kind_text": "A diversified industrial and financial company",
        "why": why + f" The {kdoc} " + ("calls only its Plastics business cyclical, and that business had been sold" if y == 2006 else "does not call the business cyclical") + ", so DURABLE (the kind changes the class label only)"}


def cash(sid, y):
    c = {"GE9": "Cash from GE’s operating activities as reported", "GE15": "Cash from GE’s operating activities as reported", "GE20": "Cash from GE’s operating activities as reported",
         "GE23": r"GE cash from operating activities \(GE CFOA\)"}[sid]
    v = find(sid, c, 2)[1][0]
    v = v / 1000 if v > 1000 else v
    p = -find(sid, r"Net (?:purchases|dispositions \(purchases\)) of GE shares(?: for| from)? treasury(?: shares)?", 3)[1][0]
    src = {"GE9": "FY2006 10-K", "GE15": "FY2007 10-K", "GE20": "8-K of October 8, 2008", "GE23": "FY2008 10-K"}[sid]
    return dict(cfo=round(v, 1), cfo_note=f"cash from GE's operating activities, dividends from GECS included ({src})", ret=f"net purchases of GE shares ${p:,.0f}M in {y}")


tax = lambda sid: -find(sid, "Provision for income taxes(?: \\(note \\d+\\))?", 3, at(sid, r"^Total costs and expenses \|"))[1][0]
W06 = f"'{BIZ06}' '{need('GE9K', ECON)}' (FY2006 10-K)."
W07 = f"'{need('GE15K', BIZ07)}' '{need('GE15K', ECON)}' (FY2007 10-K)."
W08 = f"'{need('GE23', BIZ07)}' '{need('GE23', FIN08)}' (FY2008 10-K)."
TAX_HOW = "; the taxes are the difference between its earnings before and after them"
g06 = (groups("GE9", OLD), "FY06 segment revenues (FY2006 10-K)")
s06 = (SG["GE9"][2006]["sp"], SG["GE9"][2006]["rev"], "FY2006 10-K")
VINT = [
    vintage("GE11", 2006, "8-K of October 12, 2007", "GE9K", "FY2006 10-K", W06, g06, 0.28, DIV[0]["note"],
            dict(sp=s06, pti=ADJ1[2006]["pti"], rev=ADJ1[2006]["rev"], tax=ADJ1[2006]["pti"] - ADJ1[2006]["inc"], tax_how=TAX_HOW, sources=["GE9"], **cash("GE9", 2006)),
            " (2003: that year's earnings over its diluted shares, because the 8-K prints $1.26 after the $0.06 cumulative effect of accounting changes)"),
    vintage("GE13", 2006, "8-K of January 18, 2008", "GE9K", "FY2006 10-K", W06, g06, 0.31, DIV[1]["note"],
            dict(sp=s06, pti=ADJ2[2006]["pti"], rev=ADJ2[2006]["rev"], tax=ADJ2[2006]["pti"] - ADJ2[2006]["inc"], tax_how=TAX_HOW, sources=["GE9"], **cash("GE9", 2006))),
]
for sid, y, doc, kid, kdoc, why, nm, dq in (("GE15", 2007, "FY2007 10-K", "GE15K", "FY2007 10-K", W07, OLD, 0.31), ("GE20", 2007, "8-K of October 8, 2008", "GE15K", "FY2007 10-K", W07, NEW, 0.31),
                                            ("GE23", 2008, "FY2008 10-K", "GE23", "FY2008 10-K", W08, NEW, 0.31)):
    line = need(sid, "In December 2007, our Board of Directors raised our quarterly dividend 11% to $0.31 per share.") if y == 2007 else \
        need(sid, "On February 6, 2009, our Board of Directors approved a regular quarterly dividend of $0.31 per share of common stock")
    VINT.append(vintage(sid, y, doc, kid, kdoc, why, (groups(sid, nm), f"FY{y % 100:02d} segment revenues ({doc})"), dq, f"$0.31 a quarter: '{line.rstrip('.')}' ({doc})",
                        dict(sp=(SG[sid][y]["sp"], SG[sid][y]["rev"], doc), pti=ST[sid][y]["pti"], rev=ST[sid][y]["rev"], tax=tax(sid), **cash(sid, y))))
for p in prints:                                # the full year of a Q4 release is the 10-K's that follows
    x = p.get("fy_actual")
    if x:
        v, y = next(v for v in VINT if v["doc"] == f"FY{x['fy']} 10-K"), str(x["fy"])
        for k in ("eps_normalized", "revenue_usd_b", "diluted_shares_m"):
            assert v[k][y] == x[k], (p["quarter"], k, v[k][y], x[k])
        assert v["prev_fy_op_margin"] == x["op_margin"] and v["check_pretax_margin"] == x["pretax_margin"] and v["tax_rate"] == x["tax_rate"] and sorted(v["groups"]) == sorted(x["groups"]), p["quarter"]
        x["groups"] = v["groups"]
need("GE12", "GE (NYSE: GE)")

# ── prices: every daily close inside the ranges the annual reports print, each on the share basis of its own day ──
cl, outside, stretches = 0, [], []


def inside(a, b, hi, lo, tag):
    global cl
    for d_ in [d for d in DAYS if a <= d <= b]:
        cl += 1
        c_ = PX[d_][2] * LATER
        if not lo * 0.999 <= c_ <= hi * 1.001:
            outside.append((tag, d_, round(c_, 2), lo, hi))


pr = [x for x in find("GE4", "Stock price range", 5, at("GE4", r"^GENERAL ELECTRIC COMPANY AND CONSOLIDATED AFFILIATES$"))[1]]     # two lines in the text filing: the highs, then the lows
i = find("GE4", "Stock price range", 5)[0]
need("GE4", ROWS["GE4"][i + 1])
for y, hi, lo in zip(range(2001, 1996, -1), pr, cells(ROWS["GE4"][i + 1])):
    inside(f"{y}-01-01", f"{y}-12-31", hi, lo, "FY2001 10-K")
Q_ = {"First": ("01-01", "03-31"), "Second": ("04-01", "06-30"), "Third": ("07-01", "09-30"), "Fourth": ("10-01", "12-31")}
hl, off_ = 0, []
SRC_Q = {"GE6K": 2003, "GE7": 2004, "GE8": 2005, "GE9K": 2006, "GE15K": 2007, "GE23": 2008}
SRC["GE6K"] = ("0000040545-04-000013", "tenk", "10-K", "FY2003 Form 10-K", "")
for sid, y1 in SRC_Q.items():
    a = at(sid, r"^Common stock market price")
    y = y1
    for l in ROWS[sid][a:a + 16]:
        m = re.match(r"(First|Second|Third|Fourth) quarter \|", l)
        if re.fullmatch(r"\s*(20\d\d)\s*", l):
            y = int(l)
        if m:
            need(sid, l)
            hi, lo = cells(l)[:2]
            s, e = (f"{y}-{x}" for x in Q_[m[1]])
            inside(s, e, hi, lo, sid)
            ds_ = [d for d in DAYS if s <= d <= e]
            for x, w in ((hi, max(PX[d][0] for d in ds_) * LATER), (lo, min(PX[d][1] for d in ds_) * LATER)):
                hl += 1
                if abs(x / w - 1) > 0.012:
                    off_.append((sid, y, m[1], x, round(w, 2)))
del SRC["GE6K"]
print("prices:", cl, "comparisons of a close with a printed range, outside:", outside, "|", hl, "quarterly highs and lows, off by more than 1.2%:", off_)

facts = {
    "_doc": "Dated facts for the GE retrospectives (General Electric Company). Generated by retro/generators/ge/gen_ge.py from the filings: do not edit by hand (retro/README.md, 'GE').",
    "ticker": "GE", "company": COMPANY, "sources": SOURCES, "history_vintages": VINT, "prints": prints, "guides": guides, "dividends": DIV, "events": [], "company_names": [],
    "listings": [{"symbol": "GE", "exchange": "NYSE", "published": pub("GE12"), "effective": pub("GE12"), "source": "GE12", "note": "GE (NYSE: GE)"}],
    "rule_t": RT, "splits": SPLITS, "distributions": [],
    "price_basis": "closes as traded: the daily series is adjusted for the 3-for-1 split of 2000-05-08, before every date built; the one share count printed before it is multiplied by it"}
if "--check" in sys.argv:
    same = json.load(open(OUT, encoding="utf-8")) == json.loads(json.dumps(facts))
    print("fact sheet", "unchanged" if same else "DIFFERS")
    sys.exit(not same)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
with open(os.path.join(DIR, "checklist.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{len(SOURCES)} sources, {len(VINT)} vintages, {len(prints)} prints, {len(guides)} guides, {sum(map(len, CHECK.values()))} strings on the checklist")
for k, t in RT.items():
    print(k, t["values"], t["thresholds"])
for v in VINT:
    print(v["published"], v["doc"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"], v["check_pretax_margin"], v["tax_rate"], v["cash_flow_b"], v["cash_return_text"])
for p in prints:
    print(p["published"], p["quarter"], {k: p[k] for k in ("sales_b", "sales_pct", "ind_pct", "fin_pct", "segm", "segm_bp", "ptm", "ptm_bp", "eps_q", "eps_q_prior", "diluted_shares_m")})
