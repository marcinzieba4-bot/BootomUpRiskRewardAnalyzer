#!/usr/bin/env python3
"""
Generate retro/facts/MRK.json (Merck & Co., Inc., NYSE: MRK; CIK 64978, from the 2009-11-03 merger the successor registrant
CIK 310158, formerly Schering-Plough Corporation) for 2008-2009 from the filings' converted rows.

    python3 -I retro/generators/mrk/gen_mrk.py MRK_DIR SGP_DIR [--check]

MRK_DIR and SGP_DIR are edgar.py download directories (session scratchpad, never committed):
    python3 retro/tools/edgar.py index 64978 MRK_DIR
    python3 retro/tools/edgar.py fetch 64978 MRK_DIR --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 64978 MRK_DIR --from 1997-01-01 --to 2006-09-30 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py index 310158 SGP_DIR
    python3 retro/tools/edgar.py fetch 310158 SGP_DIR --from 2009-10-01 --to 2010-03-31 --forms 8-K 8-K/A 10-K
Every figure is read from its own labelled row (a release's consolidated results and its exhibit 99.2 table of sales by
volume, price and exchange, a 10-K's selected financial data, statements and notes), every rate is computed, every quoted
sentence is asserted present in its own filing, and MRK_DIR/checklist_mrk.json is written for retro/tools/verbatim.py.
Each source's date comes from EDGAR's acceptance time (UTC, converted to ET): accepted at or after 16:00 ET, the next trading
day. --check compares the output with the committed fact sheet. The later ranges append to this sheet, so keep it byte-stable.
"""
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
D, D2 = sys.argv[1], sys.argv[2]
CHECK = "--check" in sys.argv
CHECKLIST = {}

sys.path.insert(0, os.path.join(ROOT, "retro"))
import retro_tool  # noqa: E402
_c = retro_tool.chart("MRK")
DAYS = sorted({dt.datetime.fromtimestamp(t + _c["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
               for t, c in zip(_c["timestamp"], _c["indicators"]["quote"][0]["close"]) if c is not None})
ALLROWS = {}
for _d, _cik in ((D, "64978"), (D2, "310158")):
    for r in json.load(open(os.path.join(_d, "allrows.json"), encoding="utf-8")):
        ALLROWS[r[3]] = (r, _cik, _d)


def dated(acc):
    """(published, filed text) by the acceptance-time rule."""
    r = ALLROWS[acc][0]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if r[1][11:19] in ("05:00:00", "04:00:00"):          # EDGAR gives the date only
        return day, f"filed {day} (EDGAR gives the filing date only)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        nxt = next(d for d in DAYS if d > day)
        return nxt, f"{t.strftime('%Y-%m-%d %H:%M')} ET, after the close"
    if hm < "09:30":
        return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, before the open"
    return day, f"{t.strftime('%Y-%m-%d %H:%M')} ET, during the session"


def path(sub, acc, pat):
    base = ALLROWS[acc][2]
    ps = sorted(glob.glob(os.path.join(base, sub, acc, pat)))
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
    t = tok.strip().replace("$", "").replace(",", "").replace(" ", "").replace("−", "-").rstrip("%")
    if t in ("—", "-", "–"):
        return 0.0
    neg = t.startswith("(") or t.startswith("-")
    t = t.strip("()-")
    v = float(t)
    return -v if neg else v


def cells(r):
    """The numeric cells of a converted row after its label ('(3 | )%' rejoined, footnote and '*' cells dropped)."""
    r = re.sub(r"\(([\d.,]+) \| \)%", r"(\1)%", r)
    out = []
    for c in r.split("|")[1:]:
        c = c.strip()
        if re.fullmatch(r"\$?\s*[(\-−]?\s*[\d,]+(\.\d+)?\s*\)?%?|—|-", c):
            out.append(num(c))
    return out


def rows_in(p, lo, hi, regex):
    """rows between lines lo and hi whose label matches regex (fullmatch)"""
    lines = text(p).split("\n")
    return [(i, l) for i, l in enumerate(lines[lo:hi], lo) if "|" in l and re.fullmatch(regex, l.split("|")[0].strip())]


def row(p, regex, nth=0, lo=0, hi=None):
    hits = rows_in(p, lo, hi if hi is not None else 10 ** 9, regex)
    assert len(hits) > nth, (p, regex, nth)
    i, l = hits[nth]
    quote(p, l)
    return cells(l), i


def line_index(p, regex, nth=0, lo=0):
    hits = [i for i, l in enumerate(text(p).split("\n")) if i >= lo and re.search(regex, l)]
    assert len(hits) > nth, (p, regex, nth)
    return hits[nth]


def sentence(p, regex):
    m = re.search(regex, norm(text(p)))
    assert m, (p, regex)
    return quote(p, m.group(0))


def url_for(acc, docfile):
    cik = ALLROWS[acc][1]
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{docfile}"


SOURCES = {}


def source(sid, acc, sub, pat, title, supports):
    p = path(sub, acc, pat)
    doc = os.path.basename(p).split("__", 1)[1].replace(".rows.txt", ".htm")
    pub, filed = dated(acc)
    SOURCES[sid] = {"published": pub, "filed": filed, "title": title, "url": url_for(acc, doc), "supports": supports}
    return p


pct = lambda a, b: round((a / b - 1) * 100, 1)

# ══════════════════════════════════════════════════════════════════
# 1. The 10-Ks read: FY2003-FY2008 (the selected financial data on continuing operations, Medco Health discontinued from the
#    FY2003 annual report; rule T for 1998-2006; the history vintages FY2006-FY2008)
# ══════════════════════════════════════════════════════════════════
TENK = {2003: ("0000950123-04-003093", "EX-13__*.rows.txt"), 2004: ("0000950123-05-003003", "EX-13__*.rows.txt"),
        2005: ("0000950123-06-003031", "EX-13__*.rows.txt"), 2006: ("0000950123-07-002918", "10-K__*.rows.txt"),
        2007: ("0000950123-08-002272", "10-K__*.rows.txt"), 2008: ("0000950123-09-003688", "10-K__*.rows.txt")}
TENK_ID = {fy: f"MK{i + 1}" for i, fy in enumerate(sorted(TENK))}          # MK1 (FY2003) .. MK6 (FY2008)
P10K = {}
for fy, (acc, pat) in TENK.items():
    doc = "annual report (Exhibit 13)" if pat.startswith("EX-13") else "10-K"
    P10K[fy] = source(TENK_ID[fy], acc, "tenk", pat, f"Merck & Co., Inc. FY{fy} {doc}",
                      "selected financial data (sales, materials and production costs, income before taxes, diluted EPS from "
                      "continuing operations, diluted shares), geographic sales" + (", statements and notes" if fy >= 2006 else ""))


def selected(fy):
    """The selected financial data table of the FY10-K: {year: {field: value}} for the years it prints."""
    p = P10K[fy]
    r0 = line_index(p, r"^Results for Year")
    years = [int(y) for y in re.findall(r"\b((?:19|20)\d\d)\b", text(p).split("\n")[r0 - 1])]
    assert years == list(range(fy, fy - len(years), -1)), (fy, years)
    hi = r0 + 60
    get = lambda rx, nth=0: dict(zip(years, row(p, rx, nth, r0, hi)[0]))
    out = {"sales": get(r"Sales"), "cos": get(r"Materials and production costs"),
           "pretax": get(r"Income (from continuing operations )?before taxes"), "taxes": get(r"Taxes on income"),
           "shares": get(r"Average common shares outstanding assuming dilution \(millions\)")}
    h = line_index(p, r"^Earnings per common share assuming dilution", 0, r0)
    if "|" not in text(p).split("\n")[h]:   # a heading whose 'Continuing operations' row is EPS (to the FY2007 10-K)
        out["eps"] = dict(zip(years, row(p, r"Continuing operations", 0, h, h + 2)[0]))
    else:
        out["eps"] = get(r"Earnings per common share assuming dilution")
    for k, v in out.items():
        assert len(v) == len(years), (fy, k, v)
    return {y: {k: out[k][y] for k in out} for y in years}


SEL = {fy: selected(fy) for fy in TENK}


def latest_with(years_needed, as_of_fy):
    """the latest 10-K (FY <= as_of_fy) whose selected data report every year in years_needed"""
    return max(fy for fy in SEL if fy <= as_of_fy and all(y in SEL[fy] for y in years_needed))


def geo(fy):
    """The geographic note: {year: (United States, total)} ($ millions)."""
    p = P10K[fy]
    i = line_index(p, r"Consolidated revenues by geographic area where derived")
    years = [int(y) for y in re.findall(r"\b(20\d\d)\b", text(p).split("\n")[i + 1])]
    us = row(p, r"United States", 0, i, i + 3)[0]
    tot_line = text(p).split("\n")[i + 6]
    tot = [num(c) for c in tot_line.split("|")]
    quote(p, tot_line)
    assert len(us) == len(tot) == len(years) == 3, (fy, us, tot)
    for y, t in zip(years, tot):
        assert abs(t - SEL[fy][y]["sales"]) < 0.05, (fy, y, t)
    return {y: (u, t) for y, u, t in zip(years, us, tot)}


GEO = {fy: geo(fy) for fy in (2003, 2004, 2005, 2006, 2007, 2008)}
