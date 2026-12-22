#!/usr/bin/env python3
"""
Extend retro/facts/MRK.json (Merck & Co., Inc., NYSE: MRK; from the 2009-11-03 merger the successor registrant CIK 310158, formerly
Schering-Plough Corporation) with 2010-2013: the facts public from 2010-01-01 to 2013-12-31, from Merck's own filings.

    python3 -I retro/generators/mrk/gen_mrk.py MRK_DIR SGP_DIR              # the 2008-2009 sheet, the base (byte for byte)
    python3 -I retro/generators/mrk/gen_mrk_1013.py MRK_DIR SGP_DIR [--check]
    python3 -I retro/tools/verbatim.py SGP_DIR/checklist_mrk_1013.json

MRK_DIR and SGP_DIR are the edgar.py download directories of gen_mrk.py (session scratchpad, never committed); SGP_DIR (CIK 310158,
the registrant of every filing read here) also needs
    python3 retro/tools/edgar.py fetch 310158 SGP_DIR --from 2009-10-01 --to 2014-03-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q
The base is retro/facts/MRK.json as gen_mrk.py writes it (the 2008-2009 sheet): every earlier source, vintage, print, guide and
record is asserted unchanged, and this script only appends. As in gen_mrk.py every raw figure is read from its own labelled row (a
release's consolidated statement of operations, its sales table by geography, its GAAP to non-GAAP reconciliations; a 10-K's selected
financial data, geographic and segment notes, cash flow and balance sheet rows), every rate is computed, every quoted sentence is
asserted word for word in its own filing, and SGP_DIR/checklist_mrk_1013.json is written for retro/tools/verbatim.py. Each source's
date comes from EDGAR's acceptance time (UTC, converted to ET): at or after 16:00 ET, the next trading day; before 09:30 ET, that
day, public before the open; during the session, that day. Only filings accepted on or before 2013-12-31 are read.
--check compares the output with the committed fact sheet (which must then hold the 2010-2013 facts: the base is cut back first).
Later ranges append to this sheet (gen_mrk_1417.py and on), so keep it byte-stable.
"""
import copy
import datetime as dt
import glob
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "retro", "facts", "MRK.json")
ET = ZoneInfo("America/New_York")
CUT = "2013-12-31"
D1, D = sys.argv[1], sys.argv[2]          # the base's MRK_DIR (unused here but for the base's 10-Ks), SGP_DIR (CIK 310158)
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MRK")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {r[3]: r for r in json.load(open(os.path.join(D, "allrows.json"), encoding="utf-8"))}

with open(OUT, encoding="utf-8") as fh:
    BASE = json.load(fh)
if CHECK:      # the committed sheet holds the 2010-2013 facts: cut it back to the 2008-2009 base
    BASE = {**BASE, "sources": {k: v for k, v in BASE["sources"].items() if int(k[2:]) <= 21},
            **{k: [x for x in BASE[k] if x["published"] < "2010-01-01"] for k in ("history_vintages", "prints", "guides", "dividends")}}
    BASE.pop("_doc_2010_2013", None)
    BASE.pop("theme_readings", None)
assert all(x["published"] < "2010-01-01" for k in ("history_vintages", "prints", "guides", "dividends") for x in BASE[k])
assert max(int(k[2:]) for k in BASE["sources"]) == 21
BASE0 = copy.deepcopy(BASE)


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    assert day <= CUT, (acc, day)
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    ps = sorted(glob.glob(os.path.join(D, sub, acc, pat)))
    assert len(ps) == 1, (acc, pat, ps)
    return ps[0]


_TXT = {}


def text(p):
    if p not in _TXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            _TXT[p] = fh.read()
    return _TXT[p]


norm = lambda s: re.sub(r"\s+", " ", s)


def quote(p, s):
    """Assert s (whitespace collapsed) is in file p; record it for verbatim.py."""
    assert norm(s) in norm(text(p)), (p, s[:120])
    CHECKLIST.setdefault(p, []).append(s)
    return s


def num(tok):
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "").replace("−", "-").replace("–", "-").rstrip("%")
    if t in ("—", "-", "–", ""):
        return 0.0
    neg = t.startswith("(") or t.startswith("-")
    t = t.strip("()-")
    v = float(t)
    return -v if neg else v


NUMCELL = r"\$?\s*[(\-−–]?\s*\$?\s*[\d,]+(\.\d+)?\s*\)?%?|—|-"


def cells(r):
    """The cells of a converted row after its label, as tokens: numbers parsed, '*' and percent cells kept as markers."""
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if c in ("*", "—"):
            out.append(c)
        elif c.endswith("%") and re.fullmatch(NUMCELL, c):
            out.append(("%", num(c)))
        elif re.fullmatch(NUMCELL, c):
            out.append(num(c))
    return out


def nums(r):
    return [0.0 if c == "—" else c for c in cells(r) if isinstance(c, float) or c == "—"]


def find_row(p, regex, lo=0, hi=None, nth=0):
    lines = text(p).split("\n")
    hits = [(i, l) for i, l in enumerate(lines[lo:hi if hi is not None else len(lines)], lo)
            if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]
    assert len(hits) > nth, (p, regex, lo, nth)
    i, l = hits[nth]
    quote(p, l)
    return l, i


def line_index(p, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(p).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (p, regex, nth)
    return hits[nth]


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


def url_for(acc, docfile):
    return f"https://www.sec.gov/Archives/edgar/data/310158/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)
BASE_PRINTS = {pr["quarter"]: pr for pr in BASE["prints"]}

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 1. The 10-Ks of the successor registrant, FY2009-FY2012 (the selected financial data: five years each, Old Merck's years as the
#    accounting acquirer's, Schering-Plough from 2009-11-03; diluted EPS on the two-class method from the FY2009 10-K)
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
TENK = {2009: "0000950123-10-018679", 2010: "0000950123-11-019286", 2011: "0001193125-12-084319", 2012: "0001193125-13-084618"}
TENK_ID = {2009: "MK22", 2010: "MK23", 2011: "MK24", 2012: "MK25"}
P10K = {fy: source(TENK_ID[fy], acc, "tenk", "10-K__*.rows.txt", f"Merck & Co., Inc. FY{fy} 10-K",
                   "selected financial data (sales, materials and production costs, income before taxes, taxes, diluted EPS, diluted "
                   "shares), geographic and segment sales, cash flow, balance sheet, Item 1 and risk factors, the dividend declared")
        for fy, acc in TENK.items()}


def selected(fy):
    """Item 6, selected financial data: {year: {field: value}} for the five years it prints."""
    p = P10K[fy]
    r0 = line_index(p, r"^Results for Year")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\(\d\)", text(p).split("\n")[r0 - 1])]
    assert years == list(range(fy, fy - 5, -1)), (fy, years)
    hi = r0 + 40
    get = lambda rx: nums(find_row(p, rx, r0, hi)[0])
    out = {"sales": get(r"Sales"), "cos": get(r"Materials and production( costs)?"), "pretax": get(r"Income before taxes"),
           "taxes": get(r"Taxes on income"), "shares": get(r"Average common shares outstanding assuming dilution \(millions\)"),
           "ni": get(r"Net income (attributable to Merck & Co\., Inc\.|available to common shareholders)")}
    if fy == 2010:   # the EPS label runs over two lines: 'Earnings per common share assuming dilution attributable to' / 'Merck & ...'
        i = line_index(p, r"^Earnings per common share assuming dilution attributable to$", 0, r0)
        out["eps"] = nums(find_row(p, r"Merck & Co\., Inc\. common shareholders", i, i + 2)[0])
    else:
        out["eps"] = get(r"Earnings per common share assuming dilution (available|attributable) to.*")
    for k, v in out.items():
        assert len(v) == 5, (fy, k, v)
    s = {y: {k: out[k][j] for k in out} for j, y in enumerate(years)}
    for y in years:     # the statement adds up: income before taxes less taxes is net income (before noncontrolling interests)
        assert s[y]["pretax"] > s[y]["taxes"], (fy, y)
    return s


SEL = {fy: selected(fy) for fy in TENK}
# the base's 10-Ks' selected data (for the years the new 10-Ks no longer print), as the base sheet stored them
BASE_V = {v["fy_label"]: v for v in BASE["history_vintages"]}
V08 = BASE_V["FY08"]
for fy in (2010, 2011, 2012):         # each later 10-K repeats the earlier years as the one before printed them (asserted)
    for y in SEL[fy]:
        if y in SEL[fy - 1]:
            for k in ("sales", "pretax", "eps", "shares"):
                a, b = SEL[fy][y][k], SEL[fy - 1][y][k]
                assert abs(a - b) <= max(1.0, abs(b) * 0.0005) or (k == "eps" and a == b), (fy, y, k, a, b)
# the two-class method (FSP EITF 03-6-1, adopted 2009-01-01) restates 2006-2008 diluted EPS in the FY2009 10-K
assert (SEL[2009][2008]["eps"], SEL[2009][2007]["eps"], SEL[2009][2006]["eps"], SEL[2009][2005]["eps"]) == (3.63, 1.49, 2.02, 2.10)
assert (V08["eps_gaap"]["2008"], V08["eps_gaap"]["2006"]) == (3.64, 2.03)


def geo(fy):
    """The geographic note: {year: (United States, total)} ($ millions)."""
    p = P10K[fy]
    i = line_index(p, r"Consolidated revenues by geographic area where derived")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", text(p).split("\n")[i + 1])]
    us = nums(find_row(p, r"United States", i, i + 3)[0])
    tl = text(p).split("\n")[i + 6]
    tot = [num(c) for c in tl.split("|")]
    quote(p, tl)
    assert len(us) == len(tot) == len(years) == 3, (fy, us, tot)
    for y, t in zip(years, tot):
        assert abs(t - SEL[fy][y]["sales"]) <= 0.5, (fy, y, t)
    return {y: (u, t) for y, u, t in zip(years, us, tot)}


GEO = {fy: geo(fy) for fy in TENK}


def segments(fy):
    """Display groups: the Pharmaceutical segment (total segment revenues less the other segments), the other segments (Animal
    Health, Consumer Care, Alliances) and other revenues, from the 10-K's sales table (Item 1 and the segment note)."""
    p = P10K[fy]
    oth = nums(find_row(p, r"Other segment (revenues|sales) ?\(\d\)")[0])
    tot = nums(find_row(p, r"Total segment (revenues|sales)")[0])
    assert len(oth) == len(tot) == 3, (fy, oth, tot)
    sales = [SEL[fy][fy]["sales"], SEL[fy][fy - 1]["sales"]]
    ph = [tot[0] - oth[0], tot[1] - oth[1]]
    rest = [sales[0] - tot[0], sales[1] - tot[1]]
    out = []
    for n, (a, b) in (("Pharmaceutical segment", ph), ("Other segments (as the 10-K's segment note names them)", (oth[0], oth[1])),
                      ("Other revenues", rest)):
        out.append([n, round(a / 1000, 3), round((a / b - 1) * 100, 1) if b > 0 else None])
    return out


OPENING_RX = {2009: r"The Company is a global health care company that delivers innovative health solutions through its medicines, "
                    r"vaccines, biologic therapies, and consumer and animal products, which it markets directly and through its joint "
                    r"ventures\.",
              2010: r"The Company is a global health care company that delivers innovative health solutions through its prescription "
                    r"medicines, vaccines, biologic therapies, animal health, and consumer care products, which it markets directly and "
                    r"through its joint ventures\."}
OPENING_RX[2011] = OPENING_RX[2012] = (r"Merck & Co\., Inc\. \(“Merck” or the “Company”\) is a global health care company that delivers "
                                       r"innovative health solutions through its prescription medicines, vaccines, biologic therapies, "
                                       r"animal health, and consumer care products, which it markets directly and through its joint "
                                       r"ventures\.")
PATENT_RX = {2009: r"Certain of the Company’s major products are going to lose patent protection in the near future and, when that "
                   r"occurs, the Company expects a significant decline in sales of those products\.",
             2011: r"Certain of the Company’s major products are going to lose patent protection in the near future, including Singulair "
                   r"in 2012, and, when that occurs, the Company expects a significant decline in sales of those products\.",
             2012: r"Singulair and Maxalt lost market exclusivity in the United States in 2012, and the Company is experiencing a "
                   r"significant decline in sales of those products\."}
PATENT_RX[2010] = PATENT_RX[2009]
GENERIC_RX = r"In general, the Company faces increasing competition from lower-cost generic products\."
DIV_RX = {2009: (r"In November 2009 and February 2010, the Board of Directors declared a quarterly dividend of \$0\.38 per share on the "
                 r"Company’s common stock for the first and second quarter of 2010, respectively", 0.38),
          2010: (r"In November 2010 and February 2011, the Board of Directors declared a quarterly dividend of \$0\.38 per share on the "
                 r"Company’s common stock for the first and second quarters of 2011, respectively", 0.38),
          2011: (r"In November 2011, the Board of Directors declared a quarterly dividend of \$0\.42 per share on the Company’s common "
                 r"stock for the first quarter of 2012\.", 0.42),
          2012: (r"In November 2012, the Board of Directors declared a quarterly dividend of \$0\.43 per share on the Company’s common "
                 r"stock payable in January 2013\.", 0.43)}
for fy in TENK:                  # no 10-K of the range calls the business cyclical or names cloud computing
    assert "cyclical" not in text(P10K[fy]).lower() and "cloud" not in text(P10K[fy]).lower(), fy

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 2. The earnings releases Q4 2009 - Q3 2013 (8-K Item 2.02, exhibit 99.1 the release; exhibit 99.2 the sales tables and
#    reconciliations), the 8-K of 2013-02-19 revising the 2012 results, and the 8-K of 2013-10-01 (Item 2.05) revising the 2013
#    GAAP EPS range
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
REL = [  # quarter, accession, source id, next print
    ("Q4 2009", "0001193125-10-031545", "MK26", "Q1 2010 print (early May)"),
    ("Q1 2010", "0001193125-10-105443", "MK27", "Q2 2010 print (late July)"),
    ("Q2 2010", "0001193125-10-171475", "MK28", "Q3 2010 print (late October)"),
    ("Q3 2010", "0001193125-10-240544", "MK29", "Q4 2010 print (early February)"),
    ("Q4 2010", "0001193125-11-022546", "MK30", "Q1 2011 print (late April)"),
    ("Q1 2011", "0001193125-11-116837", "MK31", "Q2 2011 print (late July)"),
    ("Q2 2011", "0001193125-11-201698", "MK32", "Q3 2011 print (late October)"),
    ("Q3 2011", "0001193125-11-285120", "MK33", "Q4 2011 print (early February)"),
    ("Q4 2011", "0001193125-12-035462", "MK34", "Q1 2012 print (late April)"),
    ("Q1 2012", "0001104659-12-029351", "MK35", "Q2 2012 print (late July)"),
    ("Q2 2012", "0001104659-12-051605", "MK36", "Q3 2012 print (late October)"),
    ("Q3 2012", "0001104659-12-071364", "MK37", "Q4 2012 print (early February)"),
    ("Q4 2012", "0001104659-13-006661", "MK38", "Q1 2013 print (early May)"),
    ("Q1 2013", "0001104659-13-035571", "MK40", "Q2 2013 print (late July)"),
    ("Q2 2013", "0001104659-13-057547", "MK41", "Q3 2013 print (late October)"),
    ("Q3 2013", "0001104659-13-078137", "MK42", "Q4 2013 print (early February)"),
]
PREL = {q: source(sid, acc, "eightk", "EX-99.1__*.rows.txt", f"Merck & Co., Inc. {q} earnings release (8-K Item 2.02, exhibit 99.1; "
                  "exhibit 99.2, the sales tables and reconciliations)",
                  "the consolidated statement of operations for the quarter (and year), sales by geography, the GAAP to non-GAAP "
                  "reconciliations, the GAAP and non-GAAP EPS ranges and the revenue outlook")
        for q, acc, sid, _ in REL}
PEX2 = {q: path("eightk", acc, "EX-99.2__*.rows.txt") for q, acc, _, _ in REL}
SID = {q: sid for q, _, sid, _ in REL}
ACC = {q: acc for q, acc, _, _ in REL}
REV_ACC = "0001104659-13-011817"
PREV1 = source("MK39", REV_ACC, "eightk", "EX-99.1__*.rows.txt", "Merck & Co., Inc. 8-K of 2013-02-19 (Item 2.02: the ENHANCE "
               "securities litigation settlement; exhibit 99.2, the revised 2012 statements)",
               "the $493 million net charge recorded in the fourth quarter of 2012; the revised fourth-quarter and full-year 2012 "
               "statement of operations (GAAP EPS $0.30 and $2.00)")
PREV2 = path("eightk", REV_ACC, "EX-99.2__*.rows.txt")
OCT_ACC = "0000310158-13-000006"
POCT = source("MK43", OCT_ACC, "eightk", "EX-99.1__*.rows.txt", "Merck & Co., Inc. 8-K of 2013-10-01 (Item 2.05: the 2013 "
              "Restructuring Program; exhibit 99.1)", "the revised 2013 GAAP EPS range and its reconciliation")
QEND = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}


def statement(p, as_q=True):
    """The first consolidated statement of operations of a release (its header row names the quarters, e.g. '1Q10 | 1Q09'):
    (quarter now, quarter prior) and, where it prints them, (year to date now, prior) for sales, materials and production, income
    before taxes, taxes, diluted EPS and diluted shares."""
    lines = text(p).split("\n")
    h = next(i for i, l in enumerate(lines) if re.match(r"[1-4]Q\d\d \| [1-4]Q\d\d\b", l))
    lo, hi = h, h + 30
    out = {}
    for k, rx in (("sales", r"Sales"), ("cos", r"Materials and production ?(\(\d\))?"),
                  ("pretax", r"(\(Loss\) )?Income( \(Loss\))? (B|b)efore Taxes"),
                  ("taxes", r"(Taxes on Income|Income Tax (\(Benefit\) )?Provision( \(Benefit\))?)"),
                  ("eps", r"(\(Loss\) )?Earnings( \(Loss\))? per Common Share Assuming Dilution ?(\(\d\))?"),
                  ("shares", r"Average Shares Outstanding Assuming Dilution ?(\(\d\))?")):
        l, _ = find_row(p, rx, lo, hi)
        c = cells(l)
        # by position: (now, prior[, % change][, year now, year prior[, % change]]); a '%', '*' or '—' cell, or in a few EPS
        # rows a bare integer, is a percent-change column
        f = lambda x: 0.0 if x == "—" else x
        if len(c) in (2, 4):
            vals = [f(x) for x in c]
        elif len(c) == 3:
            vals = [f(c[0]), f(c[1])]
        elif len(c) == 6:
            vals = [f(c[0]), f(c[1]), f(c[3]), f(c[4])]
        else:
            vals = []
        assert all(isinstance(x, float) for x in vals), (p, k, l)
        assert len(vals) in (2, 4), (p, k, l)
        out[k] = vals
    return out


def worldwide(q):
    """The release's worldwide sales sentence: (stated growth %, stated exchange points or None, stated growth excluding exchange or
    None, the quoted words)."""
    T = norm(text(PREL[q]))
    if q == "Q4 2009":
        s = sentence(PREL[q], r"Foreign exchange for the quarter favorably affected global sales performance by 1 percent, while the "
                               r"full year of 2009 was negatively affected by 2 percent\.")
        return None, 1.0, None, s
    if q == "Q1 2010":
        s = sentence(PREL[q], r"Foreign exchange for the quarter favorably affected global sales performance by 4 percent\.")
        return None, 4.0, None, s
    if q in ("Q2 2010", "Q3 2010", "Q4 2010"):
        n = {"Q2 2010": "second", "Q3 2010": "third", "Q4 2010": "fourth"}[q]
        s = sentence(PREL[q], rf"Worldwide sales for the {n} quarter of 2010 were \$\d+\.\d billion[^.]*\.")
        assert "exchange" not in s
        return None, None, None, s
    m = re.search(r"Worldwide sales were \$\d+\.\d billion for the (first|second|third|fourth) quarter of 20\d\d,? (?:the highest "
                  r"quarterly sales total for the combined company and )?an? (increase|decrease) of (\d+) percent(?: compared with the "
                  r"(?:first|second|third|fourth) quarter of 20\d\d)?(, or (\d+) percent excluding foreign exchange)?(, including a (\d+) "
                  r"percent (negative|favorable) effect from foreign exchange)?[^.]*\.", T)
    if q == "Q4 2012":
        m = re.search(r"Worldwide sales were \$11\.7 billion for the fourth quarter of 2012, a decrease of 5 percent, which includes a "
                      r"2 percent negative impact from foreign exchange", T)
        quote(PREL[q], m.group(0))
        return -5.0, -2.0, None, m.group(0)
    assert m, q
    s = quote(PREL[q], m.group(0))
    g = float(m.group(3)) * (1 if m.group(2) == "increase" else -1)
    xfx = float(m.group(5)) if m.group(4) else None
    fx = (float(m.group(7)) * (1 if m.group(8) == "favorable" else -1)) if m.group(6) else None
    if q in ("Q2 2011", "Q3 2011"):
        f = sentence(PREL[q], r"Foreign exchange for the quarter favorably affected global sales performance by (approximately )?\d percent\.")
        fx = float(re.search(r"by (?:approximately )?(\d) percent", f).group(1))
        s = s + " " + f
    if q == "Q3 2012":
        f = sentence(PREL[q], r"Excluding the unfavorable impact of foreign exchange, sales were comparable with the third quarter of 2011\.")
        xfx = 0.0
        s = s + " " + f
    return g, fx, xfx, s


def table3(q):
    """The release's 'TOTAL SALES' row by geography (first such table: the quarter): Global, U.S. and International, each
    (now, prior, stated % change); from Q1 2011 the prior column is the GAAP year-ago quarter, in 2010 the 'Supplemental
    Combined Non-GAAP' quarter (pro forma, unused)."""
    for p in (PEX2[q], PREL[q]):
        i = [j for j, l in enumerate(text(p).split("\n")) if re.match(r"TOTAL SALES \(1\) \|", l)]
        if i:
            l = text(p).split("\n")[i[0]]
            hdr = text(p).split("\n")[i[0] - 1]
            c = nums(l)
            quote(p, l)
            return c, hdr, p
    raise AssertionError(q)


# the year-ago quarters of 2009 in Old Merck's own releases (the base sheet): U.S. and foreign sales by exhibit 99.2's table
OLD = {q: BASE_PRINTS[q]["raw"] for q in ("Q1 2009", "Q2 2009", "Q3 2009", "Q4 2008")}
US09_9M = sum(OLD[q]["us_m"] for q in ("Q1 2009", "Q2 2009", "Q3 2009"))
INTL09_9M = sum(OLD[q]["intl_m"] for q in ("Q1 2009", "Q2 2009", "Q3 2009"))
US09_Q4 = round(GEO[2009][2009][0] - US09_9M, 1)                     # FY2009 10-K's U.S. revenues less Old Merck's nine months
INTL09_Q4 = round(GEO[2009][2009][1] - GEO[2009][2009][0] - INTL09_9M, 1)
assert abs(US09_Q4 + INTL09_Q4 - 10093.5) < 1.5, (US09_Q4, INTL09_Q4)

PRINTS = []
for q, acc, sid, nxt in REL:
    fy, qn = int(q[3:]), int(q[1])
    pub, filed = dated(acc)
    st = statement(PREL[q])
    sales, sales0 = st["sales"][:2]
    g_stated, fx, xfx, ww = worldwide(q)
    g = pct(sales, sales0)
    if g_stated is not None:
        assert abs(g - g_stated) <= 0.55, (q, g, g_stated)
    whole = round(g) if g_stated is None else g_stated                  # the growth in whole percent, as the releases state it
    lc = xfx if xfx is not None else whole - (fx or 0.0)
    tc, hdr, tp = table3(q)
    raw = {"rev_m": sales, "rev_prior_m": sales0, "cos_m": st["cos"][0], "cos_prior_m": st["cos"][1],
           "pretax_m": st["pretax"][0], "pretax_prior_m": st["pretax"][1], "diluted_shares_m": st["shares"][0],
           "total_stated_pct": whole, "fx_points": fx, "lc_stated_pct": xfx}
    geo_later = None
    if q == "Q4 2009":     # the release prints no GAAP sales by geography (its tables are Supplemental Combined Non-GAAP)
        assert len(tc) == 6 and "Global4Q" in hdr.replace(" ", ""), (q, tc)
        us_pct = intl_pct = None
        geo_note = ("U.S. and international sales n/r: the release's sales tables are Supplemental Combined Non-GAAP (pro forma, "
                    "unused) and print no GAAP split; the FY2009 10-K's revenues by area less Old Merck's first nine months give it")
        lu, li = OLD["Q4 2008"]["us_m"], OLD["Q4 2008"]["intl_m"]
        geo_later = {"published": SOURCES["MK22"]["published"], "source": "MK22", "us_m": US09_Q4, "intl_m": INTL09_Q4,
                     "us_prior_m": lu, "intl_prior_m": li, "us_pct": pct(US09_Q4, lu), "intl_pct": pct(INTL09_Q4, li),
                     "note": (f"U.S. sales ${US09_Q4:,.1f}M {pct(US09_Q4, lu):+.1f}%, international ${INTL09_Q4:,.1f}M "
                              f"{pct(INTL09_Q4, li):+.1f}% (the FY2009 10-K's revenues by area where derived, U.S. $14,401.2M of "
                              f"$27,428.3M, less Old Merck's Q1-Q3 2009 U.S. ${US09_9M:,.0f}M and foreign ${INTL09_9M:,.0f}M; the "
                              "year-ago quarter from Old Merck's Q4 2008 release; Schering-Plough in from 2009-11-03, as published)")}
    elif fy == 2010:       # the table's year-ago column is Supplemental Combined Non-GAAP: the GAAP year-ago quarter is Old Merck's
        assert "Supp. Comb." in hdr.replace("\n", " "), (q, hdr)
        us, intl = tc[3], tc[6]
        assert abs(tc[0] - sales) <= 1 and abs(us + intl - tc[0]) <= 1, (q, tc)
        if q == "Q4 2010":
            lu, li, ysrc = US09_Q4, INTL09_Q4, ("the GAAP Q4 2009 from the FY2009 10-K's revenues by area less Old Merck's first nine "
                                                 "months")
        else:
            prior = OLD[f"{q[:2]} 2009"]
            lu, li, ysrc = prior["us_m"], prior["intl_m"], f"Old Merck's {q[:2]} 2009 release"
        us_pct, intl_pct = pct(us, lu), pct(intl, li)
        raw.update(us_m=us, intl_m=intl, us_prior_m=lu, intl_prior_m=li)
        geo_note = (f"U.S. sales ${us:,.0f}M {us_pct:+.1f}%, international ${intl:,.0f}M {intl_pct:+.1f}% (the release's sales table "
                    f"by geography; the GAAP year-ago quarter is {ysrc}, as the table's own year-ago column is Supplemental Combined "
                    "Non-GAAP, unused; Schering-Plough in the quarter and not in its year-ago quarter, as published)")
    else:                  # from Q1 2011 the table compares GAAP quarters and states the change in whole percent
        assert len(tc) == 9 and "Supp" not in hdr, (q, tc, hdr)
        assert abs(tc[0] - sales) <= 1 and abs(tc[1] - sales0) <= 1 and abs(tc[3] + tc[6] - tc[0]) <= 1, (q, tc)
        us_pct, intl_pct = tc[5], tc[8]
        raw.update(us_m=tc[3], intl_m=tc[6], us_stated_pct=tc[5], intl_stated_pct=tc[8])
        geo_note = (f"U.S. sales ${tc[3]:,.0f}M {tc[5]:+.0f}%, international ${tc[6]:,.0f}M {tc[8]:+.0f}% (the release's sales table "
                    "by geography, as stated)")
    gm, gm0 = (sales - st["cos"][0]) / sales * 100, (sales0 - st["cos"][1]) / sales0 * 100
    tm, tm0 = st["pretax"][0] / sales * 100, st["pretax"][1] / sales0 * 100
    eq, eq0 = st["eps"][:2]
    m = re.search(r"[^·•|;:]*Non-GAAP EPS[^·•|;]*; [^·•|;]*?GAAP EPS of \$\(?\d\.\d\d\)?", norm(text(PREL[q])))
    assert m, q
    head = quote(PREL[q], m.group(0).strip())
    lc_note = (f"sales {g:+.1f}% as the statement of operations reports them (Schering-Plough in the quarter"
               + (" and not in its year-ago quarter" if fy == 2010 or q == "Q4 2009" else "") + "); "
               + (f"the release states growth excluding exchange as {xfx:+.0f}%" if xfx is not None else
                  f"foreign exchange {fx:+.0f} points as the release states it" + (" (against the Supplemental Combined Non-GAAP "
                                                                                     "quarter)" if fy <= 2010 else "")
                  + f", so {lc:+.0f}% excluding exchange" if fx is not None else
                  f"the release states no exchange effect for total sales, so {lc:+.0f}% excluding exchange")
               + f" ('{ww}')")
    p = {"quarter": q, "fy": fy, "q": qn, "published": pub, "source": sid, "release": f"{dt.date.fromisoformat(pub):%b %-d}",
         "release_time": f"8-K accepted {filed}; public " + ("before the open of " + pub if "before the open" in filed else "from " + pub),
         "period_end": f"{fy}-{QEND[qn]}", "raw": raw,
         "sales_b": round(sales / 1000, 3), "sales_pct": g, "us_pct": us_pct, "intl_pct": intl_pct, "geo_note": geo_note,
         "gross_margin": round(gm, 2), "gross_margin_bp": round((gm - gm0) * 100, 1), "pretax_margin": round(tm, 2),
         "pretax_margin_bp": round((tm - tm0) * 100, 1), "eps_q": eq, "eps_q_prior": eq0, "diluted_shares_m": st["shares"][0],
         "lc_pct": lc, "lc_note": lc_note,
         "cash_return_text": "dividends as the latest 10-K states them; the release states no new dividend rate",
         "next_print": nxt,
         "eps_note": ((f"GAAP diluted EPS ${eq:.2f} against ${eq0:.2f}" if eq >= 0 else f"GAAP diluted EPS $({-eq:.2f}) against ${eq0:.2f}")
                      + f"; the release's headline: '{head}' (the non-GAAP figure is shown only: it removes the amortization of "
                        "acquired intangibles and the restructuring costs, which recur)")}
    if geo_later:
        p["geo_later"] = geo_later
    if qn == 4:
        y1, y0 = st["sales"][2], st["sales"][3]
        assert abs(y1 - SEL[min(fy, 2012)][fy]["sales"]) <= 1, (q, "the year's sales equal the 10-K's")
        p["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_gaap": st["eps"][2], "revenue_usd_b": round(y1 / 1000, 4),
                          "revenue_label": "sales", "diluted_shares_m": st["shares"][2],
                          "pretax_margin": round(st["pretax"][2] / y1 * 100, 2),
                          "pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${st['pretax'][2]:,.1f}M / sales ${y1:,.1f}M ({q} release)",
                          "gross_margin": round((y1 - st["cos"][2]) / y1 * 100, 2), "sales_growth": pct(y1, y0),
                          "tax_rate": round(st["taxes"][2] / st["pretax"][2], 4),
                          "tax_note": f"FY{fy % 100:02d} taxes on income ${st['taxes'][2]:,.1f}M / pre-tax ${st['pretax'][2]:,.1f}M"}
    PRINTS.append(p)
PQ = {p["quarter"]: p for p in PRINTS}

# the full-year U.S. and international growth for the Q4 prints' years, GAAP against GAAP: the release's full-year table where its
# year-ago column is GAAP (2011, 2012); 2009 and 2010 from the 10-Ks' revenues by area (each public by the Q4 print? no: so from the
# release's own full-year table for 2010's current year against the FY2009 10-K's GAAP 2009)
def fy_geo(q):
    p = PEX2[q] if q != "Q4 2009" else PREL[q]
    i = [j for j, l in enumerate(text(p).split("\n")) if re.match(r"TOTAL SALES \(1\) \|", l)]
    return nums(text(p).split("\n")[i[1]]), text(p).split("\n")[i[1]], p


for q in ("Q4 2010", "Q4 2011", "Q4 2012"):
    c, l, fp = fy_geo(q)
    quote(fp, l)
    a = PQ[q]["fy_actual"]
    assert abs(c[0] - a["revenue_usd_b"] * 1000) <= 1, (q, c)
    if q == "Q4 2010":
        u0, t0 = GEO[2009][2009]
        a["us_pct"], a["intl_pct"] = pct(c[3], u0), pct(c[6], t0 - u0)
    else:
        a["us_pct"], a["intl_pct"] = c[5], c[8]
a = PQ["Q4 2009"]["fy_actual"]
a["us_pct"], a["intl_pct"] = None, None          # no GAAP split in the Q4 2009 release (the FY2009 10-K's comes with its vintage)

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 3. The one-off tests (the AAPL FY2002 test and its mirror), per share and after tax, on the items each reconciliation lists other
#    than 'Purchase accounting adjustments' / 'Acquisition-related costs' (the amortization of acquired intangibles and inventory
#    step-up, with intangible impairments: recurring, the PFE 2010-2013 reading); restructuring costs, merger-related costs, legal
#    charges and gains are listed one-offs, as decided in 2008. The reconciliation's estimated income tax on its items is apportioned
#    to the one-off items by their share of the pre-tax items (an after-tax item the table lists on its own line is added in full).
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
RECURRING_RX = r"(Purchase accounting adjustments|Acquisition-related costs)"


def recon_items(p, lo, hi, col):
    """The reconciliation's item rows between lines lo and hi, column col: ({label: pre-tax}, total pre-tax, tax, after-tax
    items {label: amount}, decrease in net income)."""
    lines = text(p).split("\n")
    items, after = {}, {}
    total = tax = dni = None
    for i in range(lo, hi):
        l = lines[i]
        if "|" not in l:
            continue
        lab = l.split("|")[0].strip()
        v = nums(l)
        if not v:
            continue
        x = v[col] if len(v) > col else None
        if re.match(r"Net decrease \(increase\) in income before taxes", lab):
            total = x
            quote(p, l)
        elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
            tax = x
            quote(p, l)
        elif re.match(r"Decrease \(increase\) in net income", lab):
            dni = x
            quote(p, l)
        elif total is None and re.match(r"[A-Z]", lab) and not re.match(r"(GAAP|Non-GAAP|EPS|Difference|\$ in|Fourth|First|Second|Third|"
                                                                           r"Year|Quarter|Full|Net Income|GAAP net)", lab):
            items[re.sub(r"\s*\d$", "", lab)] = x
            quote(p, l)
        elif total is not None and tax is not None and dni is None and re.match(r"Tax charge related to health care reform", lab):
            after[lab] = x
            quote(p, l)
    assert total is not None and tax is not None and dni is not None, (p, lo)
    assert abs(sum(items.values()) - total) <= 1.5, (p, items, total)
    assert abs(total + tax + sum(after.values()) - dni) <= 1.5, (p, total, tax, after, dni)
    return items, total, tax, after, dni


def one_off(items, total, tax, after):
    """(one-off items after tax, the recurring purchase accounting before tax, the one-off items before tax)"""
    rec = sum(v for k, v in items.items() if re.match(RECURRING_RX, k))
    one = total - rec
    return round(one * (1 + tax / total) + sum(after.values()), 1), rec, one


def verdict(ni, one_at):
    """the AAPL FY2002 test (charges) or its mirror (benefits) on net income ni and the one-off items after tax one_at (a charge
    positive): None if neither is met"""
    e0 = ni + one_at
    if one_at > 0 and ni < e0 / 2:
        return "AAPL"
    if one_at < 0 and ni > 2 * e0:
        return "mirror"
    return None


# the annual reconciliations of the Q4 releases (and the 8-K of 2013-02-19 for the revised 2012)
def annual_recon(q):
    p = PREL[q]
    lo = line_index(p, r"^(Gain associated with Merck/Schering-Plough partnership|Purchase accounting adjustments|Acquisition-related costs)")
    hi = line_index(p, r"^Decrease \(increase\) in net income", 0, lo) + 1
    hdr = text(p).split("\n")[lo]
    col = 2 if q in ("Q4 2009",) else 2
    return recon_items(p, lo, hi, col), hdr


TESTS = {}
for q, y in (("Q4 2009", 2009), ("Q4 2010", 2010), ("Q4 2011", 2011), ("Q4 2012", 2012)):
    (items, total, tax, after, dni), hdr = annual_recon(q)
    ni = SEL[2012 if y == 2012 else max(f for f in TENK if y in SEL[f])][y]["ni"] if y != 2012 else None
    if y == 2012:
        ni = 6661.0          # the Q4 2012 release's GAAP net income (before the 8-K of 2013-02-19 revises it)
        quote(PREL[q], "GAAP net income2 | $1,401 | $1,512 | $6,661 | $6,272")
    one_at, rec, one = one_off(items, total, tax, after)
    sh = PQ[q]["fy_actual"]["diluted_shares_m"]
    TESTS[y] = {"items": items, "total": total, "tax": tax, "ni": ni, "one_at": one_at, "rec": rec, "one": one,
                "verdict": verdict(ni, one_at), "eps": PQ[q]["fy_actual"]["eps_gaap"], "shares": sh, "q": q}
assert [TESTS[y]["verdict"] for y in (2009, 2010, 2011, 2012)] == ["mirror", "AAPL", None, None], {y: t["verdict"] for y, t in TESTS.items()}


def items_text(t):
    return ", ".join(f"{k} ${v:,.0f}M" for k, v in t["items"].items() if v)


def excl_text(y):
    t = TESTS[y]
    e0 = (t["ni"] + t["one_at"]) / t["shares"]
    if t["verdict"] == "mirror":
        how = (f"its listed one-off benefits after tax, ${-t['one_at']:,.0f}M (about ${-t['one_at'] / t['shares']:.2f} a share), exceed "
               f"its net income without them, ${t['ni'] + t['one_at']:,.0f}M: reported EPS ${t['eps']:.2f} is more than double the "
               f"${e0:.2f} without them (the mirror of the AAPL FY2002 test)")
    else:
        how = (f"its listed one-off charges after tax, ${t['one_at']:,.0f}M (about ${t['one_at'] / t['shares']:.2f} a share), exceed its "
               f"net income of ${t['ni']:,.0f}M: reported EPS ${t['eps']:.2f} is under half the ${e0:.2f} without them (the AAPL FY2002 "
               "test)")
    return (f"a distorted year: GAAP diluted EPS ${t['eps']:.2f} ({t['q']} release); the items its reconciliation lists ({items_text(t)}; "
            f"${t['total']:,.0f}M before tax, an estimated ${-t['tax']:,.0f}M of tax) less the recurring purchase accounting "
            f"(${t['rec']:,.0f}M: the amortization of acquired intangibles and inventory step-up, with impairments) leave "
            f"${t['one']:,.0f}M before tax, ${t['one_at']:,.0f}M after the table's tax apportioned by amount: {how}, and no figure "
            "excluding only one-offs is published (the company's non-GAAP EPS also removes the recurring purchase accounting)")


def kept_text(y):
    t = TESTS[y]
    e0 = (t["ni"] + t["one_at"]) / t["shares"]
    return (f"${t['eps']:.2f} kept: its reconciliation's one-off items ({items_text(t)} less the recurring ${t['rec']:,.0f}M) come to "
            f"${t['one_at']:,.0f}M after tax, about ${t['one_at'] / t['shares']:.2f} a share against ${e0:.2f} without them (neither test "
            "is met)")


# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 4. Guides: the fiscal-year GAAP EPS range (its midpoint the current year's EPS unless the one-off test on its own reconciliation is
#    met), the non-GAAP range beside it (shown only), and the revenue outlook (FY2010 in dollars, read as growth on the last full
#    year; FY2011 in words, no field; FY2012-FY2013 'at or near'/'near' the last year's level at constant currency, read as 0%; the
#    2013 updates as a reported decline with its stated exchange points, converted)
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
GUIDE_SPEC = [  # (doc, source id, accession / path key, fy, GAAP regex, non-GAAP regex)
    ("Q1 2010 release", "Q1 2010", 2010, r"2010 GAAP EPS Range of \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"Full-Year 2010 Non-GAAP EPS Range of \$(\d\.\d\d) to \$(\d\.\d\d), Excluding Certain Items"),
    ("Q2 2010 release", "Q2 2010", 2010, r"2010 GAAP EPS Range of \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"Full-Year 2010 Non-GAAP EPS Range of \$(\d\.\d\d) to \$(\d\.\d\d), Excluding Certain Items"),
    ("Q3 2010 release", "Q3 2010", 2010, r"a 2010 GAAP EPS range of \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"now targeting a range of \$(\d\.\d\d) to \$(\d\.\d\d), excluding certain items"),
    ("Q4 2010 release", "Q4 2010", 2011, r"a 2011 GAAP EPS range of \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"targeting full year non-GAAP EPS in the range of \$(\d\.\d\d) to \$(\d\.\d\d), excluding certain items"),
    ("Q1 2011 release", "Q1 2011", 2011, r"The 2011 GAAP EPS target range is \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"updated its 2011 non-GAAP EPS target range to \$(\d\.\d\d) to \$(\d\.\d\d)"),
    ("Q2 2011 release", "Q2 2011", 2011, r"a 2011 GAAP EPS target range of \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"is now targeting a range of \$(\d\.\d\d) to \$(\d\.\d\d)"),
    ("Q3 2011 release", "Q3 2011", 2011, r"updated the 2011 GAAP EPS range to \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"is now targeting a range of \$(\d\.\d\d) to \$(\d\.\d\d)"),
    ("Q4 2011 release", "Q4 2011", 2012, r"the 2012 GAAP EPS range to be \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"full-year 2012 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
    ("Q1 2012 release", "Q1 2012", 2012, r"the 2012 GAAP EPS range to be \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"full-year 2012 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
    ("Q2 2012 release", "Q2 2012", 2012, r"the 2012 GAAP EPS range to be \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"full-year 2012 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
    ("Q3 2012 release", "Q3 2012", 2012, r"the 2012 GAAP EPS range to be \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"full-year 2012 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
    ("Q4 2012 release", "Q4 2012", 2013, r"the 2013 GAAP EPS range to be \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"full-year 2013 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
    ("Q1 2013 release", "Q1 2013", 2013, r"2013 GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)",
     r"full-year 2013 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
    ("Q2 2013 release", "Q2 2013", 2013, r"revised 2013 GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)",
     r"full-year 2013 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
    ("8-K of 2013-10-01", "OCT", 2013, r"revised GAAP EPS range to \$(\d\.\d\d) to \$(\d\.\d\d)",
     r"earnings per share \(EPS\) target range of \$(\d\.\d\d) to \$(\d\.\d\d)"),
    ("Q3 2013 release", "Q3 2013", 2013, r"the 2013 GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)",
     r"full-year 2013 non-GAAP EPS to be between \$(\d\.\d\d) and \$(\d\.\d\d)"),
]
REV_SPEC = {   # the revenue outlook of each guide's filing: (kind, regex)
    "Q1 2010": ("usd", r"Merck said it expects full-year 2010 revenue to be between \$(\d\d\.\d) billion and \$(\d\d\.\d) billion, "
                       r"including the impact of the recently passed health care reform legislation\."),
    "Q2 2010": ("usd", r"Merck said it now expects full-year 2010 revenue to be between \$(\d\d\.\d) billion and \$(\d\d\.\d) billion, "
                       r"including the impact of the recently passed health care reform legislation\."),
    "Q3 2010": ("usd", r"Merck said it expects full-year 2010 revenue to be between \$(\d\d\.\d) billion and \$(\d\d\.\d) billion, "
                       r"including the impact of U\.S\. health care reform legislation\."),
    "Q4 2010": ("words", r"The company expects full year 2011 revenue to grow in the low to mid-single digit percent range from the base "
                         r"of \$46\.0 billion in the full year 2010\."),
    "Q1 2011": ("words", r"Merck continues to expect full year 2011 revenue to grow in the low- to mid-single digit percent range from a "
                         r"base of \$46\.0 billion in 2010\."),
    "Q2 2011": ("words", r"Merck continues to expect full year 2011 revenue to grow in the low- to mid-single digit percent range from a "
                         r"base of \$46\.0 billion in 2010\."),
    "Q3 2011": ("words", r"Merck now expects full year 2011 revenue to grow in the mid-single digit percent range from a base of \$46\.0 "
                         r"billion in 2010\."),
    "Q4 2011": ("flat", r"Merck expects full-year 2012 revenues to be at or near 2011 levels on a constant currency basis\."),
    "Q1 2012": ("flat", r"Merck continues to expect full-year 2012 revenues to be at or near 2011 levels on a constant currency basis\."),
    "Q2 2012": ("flat", r"Merck continues to expect full-year 2012 revenues to be at or near 2011 levels on a constant currency basis\."),
    "Q3 2012": ("flat", r"Merck continues to expect full-year 2012 revenues to be at or near 2011 levels on a constant currency basis\."),
    "Q4 2012": ("flat", r"Merck expects full-year 2013 revenues to be near 2012 levels on a constant currency basis\."),
    "Q1 2013": ("nominal", r"At current exchange rates, Merck now expects full-year 2013 sales to be approximately (\d) to (\d) percent below "
                           r"prior year levels with foreign exchange accounting for more than (\d) percentage points of the decline\."),
    "Q2 2013": ("nominal", r"At current exchange rates, Merck now expects full-year 2013 sales to be approximately (\d) to (\d) percent below "
                           r"prior year levels with foreign exchange accounting for approximately (\d) percentage points of the decline\."),
    "Q3 2013": ("nominal", r"At current exchange rates, Merck continues to anticipate full-year 2013 sales to be approximately (\d) to (\d) "
                           r"percent below prior year levels with foreign exchange accounting for approximately (\d\.\d) percentage points "
                           r"of the decline\."),
}
GUIDES = []
for doc, key, fy, grx, arx in GUIDE_SPEC:
    p = POCT if key == "OCT" else PREL[key]
    sid = "MK43" if key == "OCT" else SID[key]
    acc = OCT_ACC if key == "OCT" else ACC[key]
    mg = re.search(grx, norm(text(p)))
    ma = re.search(arx, norm(text(p)))
    assert mg and ma, (doc, bool(mg), bool(ma))
    quote(p, mg.group(0))
    quote(p, ma.group(0))
    lo, hi = float(mg.group(1)), float(mg.group(2))
    alo, ahi = float(ma.group(1)), float(ma.group(2))
    # the guide's own reconciliation: the GAAP EPS row, the items, the tax and the decrease in net income (both ends of the range)
    L = text(p).split("\n")
    r0 = next(i for i, l in enumerate(L) if re.match(rf"GAAP EPS \| \$?{lo:.2f} to \${hi:.2f}$", l))
    quote(p, L[r0])
    r1 = line_index(p, r"^Decrease \(increase\) in net income", 0, r0) + 1
    ends = []
    for col in (0, 1):
        def colv(l, col=col):
            m2 = re.findall(r"\(?\$?[\d,]+(?:\.\d+)?\)?", l.split("|", 1)[1])
            return num(m2[col] if len(m2) > col else m2[0])
        items, after = {}, {}
        total = tax = dni = None
        for i in range(r0, r1):
            l = L[i]
            if "|" not in l:
                continue
            lab = l.split("|")[0].strip()
            if re.match(r"(GAAP EPS|Difference|EPS difference|EPS impact|Non-GAAP|\$ in millions|\* Amount|Full)", lab):
                continue
            quote(p, l)
            v = colv(l)
            if lab.startswith("Net decrease (increase) in income before taxes"):
                total = v
            elif re.match(r"(Estimated )?[Ii]ncome tax \(benefit\) expense", lab):
                tax = v
            elif lab.startswith("Decrease (increase) in net income"):
                dni = v
            elif total is None:
                items[re.sub(r"\s*\d$", "", lab)] = v
            elif tax is not None and dni is None:
                after[lab] = v
        assert abs(sum(items.values()) - total) <= 1.5 and abs(total + tax + sum(after.values()) - dni) <= 1.5, (doc, items, total, tax, dni)
        dif_row = next(l for l in L[r0:r1] if re.match(r"(Difference|EPS difference|EPS impact of items)", l.split("|")[0].strip()))
        eps_dif = colv(dif_row)
        one_at, rec, one = one_off(items, total, tax, after)
        shares = dni / eps_dif
        g = (lo, hi)[col]
        ends.append({"gaap": g, "one_at_ps": round(one_at / shares, 3), "rec": rec, "one": one, "items": items, "verdict":
                     verdict(g * shares, one_at)})
    g = {"fy": fy, "published": dated(acc)[0], "source": sid, "doc": doc, "eps_guide": [lo, hi], "eps_quote": mg.group(0),
         "eps_adj": [alo, ahi], "eps_adj_quote": ma.group(0),
         "one_off_test": (f"its reconciliation's one-off items (" + ", ".join(f"{k} {v:,.0f}" for k, v in ends[0]["items"].items()
                                                                            if not re.match(RECURRING_RX, k))
                          + f" to " + ", ".join(f"{v:,.0f}" for k, v in ends[1]["items"].items() if not re.match(RECURRING_RX, k))
                          + f" before tax, the recurring purchase accounting left out) come to about ${ends[0]['one_at_ps']:.2f} to "
                          f"${ends[1]['one_at_ps']:.2f} a share after tax against the GAAP range")}
    # the test at the range's midpoint (the field is the midpoint; the 2008 rule compared midpoints), against the mean of the two
    # ends' one-off items a share
    mid, one_mid = (lo + hi) / 2, (ends[0]["one_at_ps"] + ends[1]["one_at_ps"]) / 2
    g["one_off_test"] += f" (midpoint ${mid:.3f} against about ${one_mid:.2f} of one-offs a share)"
    if verdict(mid, one_mid):
        g["distorted"] = (f"its own reconciliation's one-off items (about ${ends[0]['one_at_ps']:.2f} to ${ends[1]['one_at_ps']:.2f} a share "
                          "after tax, the recurring purchase accounting left out) exceed the range's earnings (the AAPL FY2002 test), "
                          "so it gives no field and the last full year's EPS stands")
    if key in REV_SPEC:
        kind, rx = REV_SPEC[key]
        m = re.search(rx, norm(text(p)))
        assert m, (doc, rx[:60])
        quote(p, m.group(0))
        g["rev_quote"] = m.group(0)
        if kind == "usd":
            g["rev_guide_usd_b"] = [float(m.group(1)), float(m.group(2))]
        elif kind == "flat":
            g["rev_growth_lc"] = [0.0, 0.0]
            g["rev_note"] = ("'at or near' and 'near' the last year's level on a constant currency basis read as flat, 0% excluding "
                             "exchange (the 'flat is 0' rule of SPGI, MMM, AMD and LLY)")
        elif kind == "nominal":
            a1, a2, fxp = float(m.group(1)), float(m.group(2)), float(m.group(3))
            g["rev_growth_nominal"] = [-a2, -a1]
            g["rev_fx_points"] = -fxp
            g["rev_growth_lc"] = [round(-a2 + fxp, 2), round(-a1 + fxp, 2)]
            g["rev_note"] = (f"sales {-a2:.0f}% to {-a1:.0f}% at current exchange rates with foreign exchange "
                             f"{'more than ' if 'more than' in m.group(0) else 'approximately '}{fxp:g} points of the decline, so "
                             f"{-a2 + fxp:+.1f}% to {-a1 + fxp:+.1f}% excluding exchange (the V revenue_nominal rule: converted by the "
                             "stated currency effect" + ("; 'more than' taken at the figure stated" if "more than" in m.group(0) else "")
                             + ")")
        else:
            g["rev_words"] = m.group(0)
    GUIDES.append(g)
GUIDES.sort(key=lambda g: (g["published"], g["source"]))
assert [g.get("distorted") is not None for g in GUIDES].count(True) == 0, [g["doc"] for g in GUIDES if g.get("distorted")]

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 5. The Q4 prints' years and their tests; the Q4 2009 release's restated 2008 (the two-class method); the revision of 2012
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
R08 = find_row(PREL["Q4 2009"], r"GAAP EPS", 0, 40)[0]
assert nums(R08)[:4] == [2.35, 0.78, 5.65, 3.63], R08
for q in ("Q4 2009", "Q4 2010", "Q4 2011", "Q4 2012"):
    a = PQ[q]["fy_actual"]
    y = a["fy"]
    if TESTS[y]["verdict"]:
        a["excluded"] = excl_text(y)
        a["normalization_note"] = f"FY{y % 100:02d} GAAP diluted EPS ${a['eps_gaap']:.2f} from the {q} release, excluded as a distorted year (below)"
    else:
        a["normalization_note"] = (f"FY{y % 100:02d} ${a['eps_gaap']:.2f} GAAP diluted EPS from the {q} release ({kept_text(y)}; the company's "
                                   "non-GAAP figure also removes the recurring purchase accounting: shown only)")
    a["eps_normalized"] = a["eps_gaap"]
PQ["Q4 2009"]["fy_actual"]["restates"] = {"2008": {"eps": 3.63, "note": (
    "FY08 GAAP diluted EPS $3.63, as the Q4 2009 release restates it ('GAAP EPS | 2.35 | 0.78 | 5.65 | 3.63': the two-class method "
    "adopted on 2009-01-01, which allocates earnings to participating securities), from its date")}}

# the 8-K of 2013-02-19 (after the close, so public 2013-02-20): the ENHANCE settlement's $493 million net charge revises the fourth
# quarter and the year of 2012; the Q4 2012 print and its year take the revised statement from that date (restated, the JPM, SCHW and
# NFLX encoding)
RS = {}
for k, rx in (("sales", r"Sales"), ("cos", r"Materials and production \(1\)"), ("pretax", r"Income Before Taxes"),
              ("taxes", r"Income Tax Provision"), ("eps", r"Earnings per Common Share Assuming Dilution \(5\)"),
              ("shares", r"Average Shares Outstanding Assuming Dilution"), ("ni", r"Net Income Attributable to Merck & Co\., Inc\.")):
    RS[k] = [x for x in cells(find_row(PREV2, rx, 0, 25)[0]) if isinstance(x, float)]
# the EPS and net income rows print their percent changes without a % sign: keep the four figures
RS["eps"] = [RS["eps"][0], RS["eps"][1], RS["eps"][3], RS["eps"][4]]
RS["ni"] = [RS["ni"][0], RS["ni"][1], RS["ni"][3], RS["ni"][4]]
RS["sales"] = [RS["sales"][0], RS["sales"][1], RS["sales"][3], RS["sales"][4]] if len(RS["sales"]) == 6 else RS["sales"]
for k in ("cos", "pretax"):
    if len(RS[k]) == 6:
        RS[k] = [RS[k][0], RS[k][1], RS[k][3], RS[k][4]]
assert RS["eps"] == [0.30, 0.49, 2.00, 2.02] and RS["pretax"] == [1335.0, 1580.0, 8739.0, 7334.0], RS
assert RS["ni"][2] == SEL[2012][2012]["ni"] == 6168.0 and RS["eps"][2] == SEL[2012][2012]["eps"]
CH493 = sentence(PREV1, r"The Company Records \$493 Million Charge Reducing 2012 GAAP Results")
t12 = dict(TESTS[2012])
t12["ni"] = RS["ni"][2]
t12["one_at"] = round(t12["one_at"] + (RS["ni"][2] - 6661.0) * -1, 1)      # the net charge (after tax, as the 8-K states it) is a listed one-off
assert verdict(t12["ni"], t12["one_at"]) is None
q412 = PQ["Q4 2012"]
s1 = RS["sales"][0]
q412["restated"] = [{
    "published": SOURCES["MK39"]["published"], "source": "MK39",
    "note": (f"revised by the 8-K of 2013-02-19 ('{CH493}'): Q4 2012 income before taxes ${RS['pretax'][0]:,.0f}M and GAAP diluted EPS "
             f"${RS['eps'][0]:.2f} (the release's $1,828M and $0.46)"),
    "raw": {"pretax_m": RS["pretax"][0]}, "pretax_margin": round(RS["pretax"][0] / s1 * 100, 2),
    "pretax_margin_bp": round((RS["pretax"][0] / s1 - RS["pretax"][1] / RS["sales"][1]) * 10000, 1),
    "eps_q": RS["eps"][0],
    "fy_actual": {"eps_gaap": RS["eps"][2], "eps_normalized": RS["eps"][2],
                  "pretax_margin": round(RS["pretax"][2] / RS["sales"][2] * 100, 2),
                  "pretax_margin_note": f"FY12 income before taxes ${RS['pretax'][2]:,.1f}M / sales ${RS['sales'][2]:,.1f}M (the 8-K of 2013-02-19)",
                  "tax_rate": round(RS["taxes"][2] / RS["pretax"][2], 4),
                  "tax_note": f"FY12 taxes on income ${RS['taxes'][2]:,.1f}M / pre-tax ${RS['pretax'][2]:,.1f}M",
                  "normalization_note": (f"FY12 ${RS['eps'][2]:.2f} GAAP diluted EPS as the 8-K of 2013-02-19 revises it (the $493 million "
                                         f"net charge in; with it the year's one-off items come to about ${t12['one_at'] / t12['shares']:.2f} "
                                         "a share, neither test met: kept)")}}]

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 6. The history vintages (FY2009-FY2012 10-Ks): the ten fiscal years to the latest one, each year from the latest filing that
#    reports it; 2007 still takes the years before it (the history and the window start with 2008); 2009 (the mirror test) and 2010
#    (the AAPL test) are distorted: each is excluded as the latest year, then a gap while no kept year follows it (the NKE 'would
#    leave neither' note, the MU encoding), and once 2011 is kept the later distorted year takes the years before it (MRK's rule)
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
EXCL07 = V08["eps_first_excluded"]["2007"]


def vintage(fy):
    p = P10K[fy]
    eps, rev, sh, es = {}, {}, {}, {}
    for y in range(fy - 9, fy + 1):
        f = max((f for f in SEL if f <= fy and y in SEL[f]), default=None)
        if f is not None:
            s = SEL[f][y]
            eps[str(y)], rev[str(y)], sh[str(y)], es[str(y)] = s["eps"], round(s["sales"] / 1000, 4), s["shares"], TENK_ID[f]
        else:   # years the new 10-Ks no longer print: the FY2008 vintage's (the base), on their own sources
            eps[str(y)], rev[str(y)], sh[str(y)] = V08["eps_gaap"][str(y)], V08["revenue_usd_b"].get(str(y)), V08["diluted_shares_m"].get(str(y))
            es[str(y)] = V08["eps_sources"][str(y)]
    s, s0 = SEL[fy][fy], SEL[fy][fy - 1]
    g = GEO[fy]
    us, us0 = g[fy][0], g[fy - 1][0]
    ocf = nums(find_row(p, r"Net Cash Provided by Operating Activities")[0])[0]
    capex = nums(find_row(p, r"Capital expenditures", line_index(p, r"^Net Cash Provided by Operating Activities"))[0])[0]
    cash = nums(find_row(p, r"Cash and cash equivalents")[0])[0]
    sti = nums(find_row(p, r"Short-term investments")[0])[0]
    buy = nums(find_row(p, r"Purchases of treasury stock")[0])
    buy = buy[0] if buy else 0.0
    opening, patent, generic = (sentence(p, OPENING_RX[fy]), sentence(p, PATENT_RX[fy]), sentence(p, GENERIC_RX))
    divs, rate = DIV_RX[fy]
    dsent = sentence(p, divs)
    keep = lambda d: {k: x for k, x in d.items() if int(k) >= 2008}
    excluded = {str(y): excl_text(y) for y in (2009, 2010) if y <= fy}
    v = {"published": SOURCES[TENK_ID[fy]]["published"], "sources": sorted(set(es.values()) | {TENK_ID[fy]}, key=lambda x: int(x[2:])),
         "company": "Merck & Co., Inc.", "exchange": "NYSE", "fy_label": f"FY{fy % 100:02d}",
         "business_line": ("prescription medicines, vaccines, biologic therapies, animal health and consumer care products (Schering-Plough "
                           "from 2009-11-03)"),
         "eps_gaap": dict(eps), "eps_normalized": {k: x for k, x in keep(eps).items() if k not in excluded}, "eps_sources": es,
         "revenue_usd_b": keep(rev), "revenue_sources": {k: es[k] for k in keep(rev)}, "revenue_label": "sales",
         "diluted_shares_m": keep(sh), "shares_sources": {k: es[k] for k in keep(sh)},
         "shares_note": "average common shares outstanding assuming dilution, millions (selected financial data)",
         "margin_signal_name": "Pre-tax margin change",
         "prev_fy_pretax_margin": round(s["pretax"] / s["sales"] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${s['pretax']:,.1f}M / sales ${s['sales']:,.1f}M (FY{fy} 10-K)",
         "prev_fy_gross_margin": round((s["sales"] - s["cos"]) / s["sales"] * 100, 2),
         "prev_fy_sales_growth": pct(s["sales"], s0["sales"]),
         "prev_fy_us_pct": pct(us, us0), "prev_fy_intl_pct": pct(g[fy][1] - us, g[fy - 1][1] - us0),
         "tax_rate": round(s["taxes"] / s["pretax"], 4),
         "tax_note": f"FY{fy % 100:02d} taxes on income ${s['taxes']:,.1f}M / pre-tax ${s['pretax']:,.1f}M (FY{fy} 10-K)",
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf - capex) / 1000, 2),
         "fcf_note": f"net cash provided by operating activities ${ocf:,.1f}M less capital expenditures ${capex:,.1f}M",
         "cash_b": round((cash + sti) / 1000, 2),
         "cash_note": f"cash and cash equivalents ${cash:,.1f}M and short-term investments ${sti:,.1f}M at December 31",
         "dividend_annual": round(rate * 4, 2), "dividend_note": f"${rate:.2f} quarterly: '{dsent}' (FY{fy} 10-K)",
         "cash_return_text": (f"dividends ${rate:.2f} a quarter; purchases of treasury stock ${-buy:,.1f}M in {fy} (FY{fy} 10-K, statement of "
                              "cash flows)"),
         "groups": segments(fy), "groups_basis": f"FY{fy % 100:02d} sales by segment, the rest as other revenues (FY{fy} 10-K)",
         "why": (f"'{opening}' (FY{fy} 10-K, Item 1); its risk factors: '{patent}' and '{generic}'; "
                 + ("the FY2009 10-K does not call the business cyclical" if fy == 2009 else
                    f"no 10-K of FY2009 to FY{fy} calls the business cyclical")),
         "pe_window_start": "2008-01-01", "eps_first_excluded": {"2007": EXCL07},
         "note_sources": sorted({SID[TESTS[y]["q"]] for y in (2009, 2010) if y <= fy}, key=lambda x: int(x[2:])),
         "normalization": NORM_HEAD.format(later=", 'acquisition-related costs' from the Q2 2011 release" if fy >= 2011 else "")
                          + "; ".join(
             [f"2008: kept ($3.63 as the FY2009 10-K restates it for the two-class method; 2008's listed items a net $0.22 of benefits)"]
             + [f"{y}: {kept_text(y)}" for y in (2011, 2012) if y <= fy])}
    if excluded:
        v["eps_excluded"] = excluded
    if fy >= 2011:   # 2010 is no longer the latest year and 2011 is kept: the distorted 2009 and 2010 take the years before them
        cut = lambda d: {k: x for k, x in d.items() if int(k) >= 2011}
        v.update(eps_normalized=cut(v["eps_normalized"]), revenue_usd_b=cut(v["revenue_usd_b"]),
                 revenue_sources=cut(v["revenue_sources"]), diluted_shares_m=cut(v["diluted_shares_m"]),
                 shares_sources=cut(v["shares_sources"]), pe_window_start="2011-01-01",
                 eps_first_excluded={"2007": EXCL07, "2009": excl_text(2009), "2010": excl_text(2010) + "; not the latest year once "
                                     "2011 is in the history and kept, it takes the years before it, so the history and the P/E window "
                                     "start with 2011 (the ACN FY02 and PFE 2003 rule, as for 2007)"})
        v.pop("eps_excluded")
    if fy == 2012:     # the 8-K of 2013-02-19's revised year, as the 10-K reports it
        assert SEL[2012][2012]["eps"] == 2.00
    return v


NORM_HEAD = ("diluted EPS attributable to Merck & Co., Inc. common shareholders, GAAP, each year from the latest filing that reports it "
             "(Item 6; the FY2009 10-K restates 2005-2008 for the two-class method); the company's non-GAAP EPS also removes the "
             "amortization of acquired intangibles and inventory step-up ('purchase accounting adjustments'{later}) and the "
             "restructuring costs, which recur, so it is shown only; one-off tests: ")
VINTAGES = [vintage(fy) for fy in TENK]

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 7. The live theme readings (CLOUD, live 2012-10-30, scoped to on-premise IT: no Merck 10-K of FY2009-FY2012 contains the word
#    cloud, asserted above)
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
THEME_READINGS = {"CLOUD": ("read as out of scope: its registered scope names no pharmaceutical business, and no Merck 10-K of "
                            "FY2009-FY2012 contains the word cloud")}

# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# 8. Write: the base, unchanged, then the 2010-2013 facts appended
# ══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FACTS = copy.deepcopy(BASE)
for k, x in BASE0.items():
    assert FACTS[k] == x, k
FACTS["_doc_2010_2013"] = ("Merck & Co., Inc. (NYSE: MRK) 2010-2013, appended by retro/generators/mrk/gen_mrk_1013.py from the filings of "
                           "the successor registrant CIK 310158 (retro/README.md, 'MRK 2010-2013'). Method r2.")
FACTS["sources"] = dict(sorted({**BASE["sources"], **SOURCES}.items(), key=lambda kv: int(kv[0][2:])))
FACTS["history_vintages"] = BASE["history_vintages"] + VINTAGES
FACTS["prints"] = BASE["prints"] + PRINTS
FACTS["guides"] = BASE["guides"] + GUIDES
FACTS["theme_readings"] = THEME_READINGS
order = ["_doc_2008_2009", "_doc_2010_2013", "ticker", "sources", "history_vintages", "prints", "guides", "dividends", "events",
         "company_names", "successor_issuers", "pending_deals", "splits", "distributions", "theme_readings", "rule_t", "price_basis"]
assert set(order) == set(FACTS), set(FACTS) ^ set(order)
FACTS = {k: FACTS[k] for k in order}
out = json.dumps(FACTS, indent=1, ensure_ascii=False) + "\n"
if CHECK:
    with open(OUT, encoding="utf-8") as fh:
        assert fh.read() == out, "the generated fact sheet differs from the committed one"
    print("MRK.json matches")
else:
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(out)
    print(f"wrote {OUT}: {len(PRINTS)} prints, {len(GUIDES)} guides, {len(VINTAGES)} vintages, {len(SOURCES)} sources added")
for y, t in sorted(TESTS.items()):
    print(f"  FY{y}: NI {t['ni']:,.0f}, one-offs {t['one']:,.0f} pre-tax, {t['one_at']:,.0f} after tax, recurring {t['rec']:,.0f}: {t['verdict']}")
for g in GUIDES:
    print(f"  {g['doc']:<18} FY{g['fy']} GAAP {g['eps_guide']} non-GAAP {g['eps_adj']} {'DISTORTED' if g.get('distorted') else ''} "
          f"{g.get('rev_guide_usd_b') or g.get('rev_growth_lc') or ('words' if g.get('rev_words') else '')}")
ck = {p: sorted(set(v)) for p, v in CHECKLIST.items() if v}
with open(os.path.join(D, "checklist_mrk_1013.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, indent=1, ensure_ascii=False)
print(f"checklist: {sum(len(v) for v in ck.values())} strings in {len(ck)} files")
