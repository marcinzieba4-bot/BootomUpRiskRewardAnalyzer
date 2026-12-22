#!/usr/bin/env python3
"""Generate retro/facts/INTC.json (2008-2009) from Intel Corporation's own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (the FY2000 10-K's exhibit 13 on, and the releases from Q4 2007)
from its labelled row of a named table (the row text is kept in the fact and written to the verbatim checklist); in the plain-text
filings (the FY1997-FY1999 10-Ks' exhibit 13 and the releases of 2006-2007) it is typed once with the snippet of the filing that holds
it, and the script asserts the snippet is there (whitespace, table rules, '|', '$' and dot leaders flattened on both sides) and that
the typed figures are consecutive numbers in it. Every rate, margin, change and rule-T value is computed, never typed; every quoted
sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only
filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 50863 <dir>
    python3 retro/tools/edgar.py fetch 50863 <dir> --from 1997-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 50863 <dir> --from 2006-07-01 --to 2010-02-28 --forms 8-K 8-K/A 10-K 10-Q

    python3 -I retro/generators/intc/gen_intc.py --filings <dir> [--out retro/facts/INTC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_intc.json

The sheet is built to be extended: a later range's generator (gen_intc_1013.py and on) reads this one's output with --facts-in, asserts
every earlier fact unchanged and appends its own (the WMB and AMGN pattern). Source ids IC1-IC32 are this range's.
"""
import argparse
import datetime as dt
import glob
import json
import math
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--out")
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 50863
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("INTC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"(?i)</?(S|C|TABLE|CAPTION|PAGE)>", " ", s)
    s = " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))
    return s


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    n = len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    CHECK.setdefault(p, [])
    return [num(t) for t in toks]


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?\*?$|^[—–-]$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the
    checklist."""
    lines = text(p)[2]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("*")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def inv_total(p, anchor="CONSOLIDATED SUMMARY BALANCE SHEET DATA"):
    """The unlabelled total row under 'Finished goods' in a release's balance sheet (asserted to equal the three lines above it)."""
    lines = text(p)[2]
    i = next(k for k in range(len(lines)) if re.search(anchor, lines[k]))
    k = next(k for k in range(i, len(lines)) if lines[k].startswith("Finished goods |"))
    parts = [[num(c) for c in cells_of(lines[j])[1:]] for j in (k - 2, k - 1, k)]
    assert [cells_of(lines[j])[0] for j in (k - 2, k - 1)] == ["Raw materials", "Work in process"], lines[k - 2:k]
    tot = [num(c) for c in cells_of(lines[k + 1])]
    assert tot == [sum(x) for x in zip(*parts)], (p, tot, parts)
    CHECK.setdefault(p, []).append(lines[k + 1])
    return tot, lines[k + 1]


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports, date_only=False):
    day, when = pub(acc)
    if date_only:                      # before 2002 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pctu = lambda a, b: (b / a - 1) * 100
r1 = lambda x: round(x + 0.0, 1)
r2 = lambda x: round(x + 0.0, 2)

# ── sources ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
K = {}   # 10-K key -> (sid, path of the document holding the statements)
for key, sid, acc, pat, title, sup, d_only in [
        ("F1997", "IC1", "0000050863-98-000031", "EX-13__4", "Intel FY1997 10-K (exhibit 13, the 1997 annual report)",
         "rule T: 1997 against 1996 (year-end inventories with net revenues, the statements)", True),
        ("F1998", "IC2", "0001047469-99-011450", "EX-13__4", "Intel FY1998 10-K (exhibit 13, the 1998 annual report)",
         "rule T: 1997 against 1996 (R&D and MG&A with net revenues) and 1998 against 1997 (year-end inventories)", True),
        ("F1999", "IC3", "0001012870-00-001562", "EX-13__3", "Intel FY1999 10-K (exhibit 13, the 1999 annual report)",
         "rule T: 1998 against 1997 (R&D and MG&A) and 1999 against 1998 (year-end inventories)", True),
        ("F2000", "IC4", "0000912057-01-503434", "EX-13__*.rows.txt", "Intel FY2000 10-K (exhibit 13, the 2000 annual report)",
         "rule T: 1999 against 1998 (R&D and MG&A) and 2000 against 1999 (year-end inventories)", True),
        ("F2001", "IC5", "0000912057-02-009698", "EX-13__*.rows.txt", "Intel FY2001 10-K (exhibit 13, the 2001 annual report)",
         "rule T: 2000 against 1999 (R&D and MG&A) and 2001 against 2000 (year-end inventories)", True),
        ("F2002", "IC6", "0001047469-03-008257", "10-K__*.rows.txt", "Intel FY2002 10-K",
         "rule T: 2001 against 2000 (R&D and MG&A) and 2002 against 2001 (year-end inventories)", False),
        ("F2003A", "IC7", "0001193125-04-028053", "10-K_A__*.rows.txt", "Intel FY2003 10-K/A (Amendment No. 1: Item 8 re-filed to "
         "correct two typographical errors)", "rule T: 2002 against 2001 (R&D and MG&A) and 2003 against 2002 (year-end inventories)",
         False),
        ("F2004", "IC8", "0001193125-05-033162", "10-K__*.rows.txt", "Intel FY2004 10-K",
         "rule T: 2003 against 2002 (R&D and MG&A) and 2004 against 2003 (year-end inventories)", False),
        ("F2005", "IC9", "0000891618-06-000089", "10-K__*.rows.txt", "Intel FY2005 10-K",
         "Item 6, ten years: the history's 1997-2001 EPS, revenue and diluted shares; rule T: 1997-2002 revenue, gross margin and "
         "operating income, 2004 R&D and MG&A, 2005 year-end inventories", False),
        ("F2006", "IC10", "0000891618-07-000111", "10-K__*.rows.txt", "Intel FY2006 10-K",
         "history vintage FY2006 (Item 6: 2002-2006); the 'why'; rule T: 2003-2006 revenue, gross margin and operating income, 2005 "
         "and 2006 R&D and MG&A, 2006 year-end inventories", False),
        ("F2007", "IC11", "0000891618-08-000106", "10-K__*.rows.txt", "Intel FY2007 10-K", "history vintage FY2007 (Item 6: "
         "2003-2007); the 'why'", False),
        ("F2008", "IC12", "0000891618-09-000047", "10-K__*.rows.txt", "Intel FY2008 10-K", "history vintage FY2008 (Item 6: "
         "2004-2008); the 'why'", False)]:
    src(sid, acc, title, sup, d_only)
    K[key] = (sid, path(acc, pat))
assert SOURCES["IC7"]["published"] == "2004-02-24" and SOURCES["IC9"]["published"] == "2006-02-27"

R = {}   # release key -> (sid, path, acc)
for key, sid, acc, title, sup in [
        ("Q206", "IC13", "0001157523-06-007032", "Intel second-quarter 2006 results (8-K exhibit 99.1)",
         "the year-ago inventories of the Q2 2007 print (July 1, 2006)"),
        ("Q306", "IC14", "0001157523-06-009975", "Intel third-quarter 2006 results (8-K exhibit 99.1)",
         "the year-ago inventories of the Q3 2007 print (Sept. 30, 2006)"),
        ("Q406", "IC15", "0001157523-07-000289", "Intel fourth-quarter 2006 results (8-K exhibit 99.1)",
         "Q4 2006 net revenue: the year-ago quarter of the Q4 2007 guide"),
        ("Q107", "IC16", "0001157523-07-003674", "Intel first-quarter 2007 results (8-K exhibit 99.1)",
         "Q1 2007 net revenue (the Q1 2008 guide's year-ago quarter; the quarter before Q2 2007) and inventories (Mar. 31, 2007)"),
        ("Q207", "IC17", "0001157523-07-006928", "Intel second-quarter 2007 results (8-K exhibit 99.1)", "the Q2 2007 print"),
        ("Q307", "IC18", "0001157523-07-009869", "Intel third-quarter 2007 results (8-K exhibit 99.1)",
         "the Q3 2007 print and the Q4 2007 outlook"),
        ("Q407", "IC20", "0001157523-08-000317", "Intel fourth-quarter 2007 results (8-K exhibit 99.1)",
         "the Q4 2007 print, FY2007 and the Q1 2008 outlook"),
        ("Q108", "IC22", "0001157523-08-002931", "Intel first-quarter 2008 results (8-K exhibit 99.1)",
         "the Q1 2008 print and the Q2 2008 outlook"),
        ("Q208", "IC23", "0001157523-08-005534", "Intel second-quarter 2008 results (8-K exhibit 99.1)",
         "the Q2 2008 print and the Q3 2008 outlook"),
        ("Q308", "IC24", "0001157523-08-008026", "Intel third-quarter 2008 results (8-K exhibit 99.1)",
         "the Q3 2008 print and the Q4 2008 outlook"),
        ("U1108", "IC25", "0000050863-08-000316", "Intel 8-K: 'Intel’s Fourth-Quarter Business Below Expectations' (Item 7.01, "
         "exhibit 99.1)", "the Q4 2008 revenue outlook, updated"),
        ("P0109", "IC26", "0000050863-09-000006", "Intel 8-K: preliminary fourth-quarter 2008 financial information (Items 2.02 and "
         "2.06, exhibit 99.1)", "the preliminary Q4 2008 revenue, a guide for the quarter just ended"),
        ("Q408", "IC27", "0001157523-09-000274", "Intel fourth-quarter 2008 results (8-K exhibit 99.1)",
         "the Q4 2008 print, FY2008 and the Q1 2009 outlook (no revenue outlook)"),
        ("Q109", "IC28", "0001157523-09-002678", "Intel first-quarter 2009 results (8-K exhibit 99.1)",
         "the Q1 2009 print and the Q2 2009 outlook (no revenue outlook)"),
        ("Q209", "IC29", "0001157523-09-004872", "Intel second-quarter 2009 results (8-K exhibit 99.1)",
         "the Q2 2009 print (with its figures excluding the EC fine) and the Q3 2009 outlook"),
        ("U0809", "IC30", "0000050863-09-000162", "Intel 8-K: 'Intel Raises Third-Quarter Revenue and Gross Margin Expectations' "
         "(Item 7.01, exhibit 99.1)", "the Q3 2009 revenue outlook, updated"),
        ("Q309", "IC31", "0001157523-09-006864", "Intel third-quarter 2009 results (8-K exhibit 99.1)",
         "the Q3 2009 print and the Q4 2009 outlook")]:
    src(sid, acc, title, sup)
    R[key] = (sid, None, acc)
# the documents: the 2006-2007 releases are plain text, the later ones HTML (converted rows)
for key in list(R):
    sid, _, acc = R[key]
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, "EX-99*")) if not h.endswith(".htm")]
    rows = [h for h in hits if h.endswith(".rows.txt")]
    R[key] = (sid, rows[0] if rows else hits[0], acc)
DIV = {}
for key, sid, acc, title in [
        ("D1107", "IC19", "0000050863-07-000402", "Intel 8-K: 'Intel Announces 13 Percent Increase in Cash Dividend' (Item 7.01)"),
        ("D0308", "IC21", "0000050863-08-000097", "Intel 8-K: 'Intel Increases Quarterly Cash Dividend by 10 Percent' (Item 7.01)"),
        ("D1109", "IC32", "0000050863-09-000226", "Intel 8-K: 'Intel Announces 12.5 Percent Increase in Cash Dividend' (Item 7.01)")]:
    src(sid, acc, title, "the quarterly dividend rate the board approved")
    DIV[key] = (sid, path(acc, "EX-99*.rows.txt"))

# ── the history: Item 6 of each 10-K, the latest filing that reports each year ───────────────────────────────────────────────────
H = {}       # year -> {eps, rev_m, shares_m, gm_m, oi_m, src, pub, rows}
F05 = K["F2005"][1]
for y in range(1996, 2006):
    a, ra = row(F05, str(y), r"Ten Years Ended December 31, 2005", n=5)
    b, rb = row(F05, str(y), r"Ten Years Ended December 31, 2005", r"Earnings \| Earnings", n=6)
    H[y] = dict(rev_m=a[0], gm_m=a[1], rd_m=a[2], oi_m=a[3], ni_m=a[4], eps=b[1], shares_m=b[2], src="IC9",
                pub=SOURCES["IC9"]["published"], doc="FY2005 10-K", rows=[ra, rb])
HV = {}      # the vintage key -> its own Item 6 years (they win over earlier filings for those years)
F06 = K["F2006"][1]
HV["F2006"] = {}
for y in range(2002, 2007):
    a, ra = row(F06, str(y), r"Five Years Ended December 30, 2006", n=5)
    b, rb = row(F06, str(y), r"Five Years Ended December 30, 2006", r"Basic \| Diluted", n=6)
    HV["F2006"][y] = dict(rev_m=a[0], gm_m=a[1], rd_m=a[2], oi_m=a[3], ni_m=a[4], eps=b[1], shares_m=b[2], src="IC10",
                          pub=SOURCES["IC10"]["published"], doc="FY2006 10-K", rows=[ra, rb])


def item6_cols(key, first, n_years=5):
    """Item 6 of the FY2007 and FY2008 10-Ks: the rows are lines, the columns years (latest first)."""
    sid, p = K[key]
    anchor = r"SELECTED FINANCIAL DATA"
    out = {}
    got = {}
    for k, lab in [("rev_m", r"Net revenue"), ("gm_m", r"Gross margin"), ("rd_m", r"Research and development"),
                   ("oi_m", r"Operating income"), ("ni_m", r"Net income"), ("eps", r"Diluted"),
                   ("shares_m", r"Weighted average diluted shares outstanding")]:
        got[k] = row(p, lab, anchor, n=n_years)
    years = list(range(first, first - n_years, -1))
    for i, y in enumerate(years):
        out[y] = {k: v[0][i] for k, v in got.items()}
        out[y].update(src=sid, pub=SOURCES[sid]["published"], doc=f"FY{first} 10-K", rows=[v[1] for v in got.values()])
    return out


HV["F2007"] = item6_cols("F2007", 2007)
HV["F2008"] = item6_cols("F2008", 2008)
# the filings agree where they overlap (no year is restated across the three vintages' Item 6; asserted)
for y in range(2002, 2006):
    for k in ("rev_m", "gm_m", "oi_m", "eps", "shares_m"):
        assert H[y][k] == HV["F2006"][y][k], (y, k)
for key in ("F2007", "F2008"):
    for y, d in HV[key].items():
        prev = HV["F2006"].get(y) or HV["F2007"].get(y) if key == "F2008" else HV["F2006"].get(y)
        if prev:
            for k in ("rev_m", "gm_m", "oi_m", "eps", "shares_m"):
                assert d[k] == prev[k], (key, y, k, d[k], prev[k])

# ── rule T: ten changes, 1997-2006, the decade of the vintage public on 2008-01-04 (the FY2006 10-K) ─────────────────────────────
RT = {"revenue": {"measure": "net revenue growth, % (Item 6 selected data)", "unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "gross_margin": {"measure": "gross-margin change, bp (Item 6 selected data)", "unit": 10, "lower_is_better": False,
                       "values": {}, "raw": {}},
      "opex_gap": {"measure": "growth of R&D plus MG&A less net revenue growth, pp (statements of income)", "unit": 1,
                   "lower_is_better": True, "values": {}, "raw": {}},
      "inventory_gap": {"measure": "year-end inventory growth less net revenue growth, pp (balance sheets and statements of income)",
                        "unit": 1, "lower_is_better": True, "values": {}, "raw": {}},
      "op_margin": {"measure": "operating-margin change, bp (Item 6 selected data)", "unit": 10, "lower_is_better": False,
                    "values": {}, "raw": {}}}
for y in range(1997, 2007):
    d0, d1 = (H[y - 1], H[y]) if y <= 2002 else (HV["F2006"][y - 1], HV["F2006"][y])   # the latest 10-K by 2008-01-04 with both
    rows = list(dict.fromkeys(d0["rows"][:1] + d1["rows"][:1]))
    RT["revenue"]["raw"][str(y)] = {"source": d1["src"], "revenue_m": [d0["rev_m"], d1["rev_m"]], "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(d0["rev_m"], d1["rev_m"])
    RT["gross_margin"]["raw"][str(y)] = {"source": d1["src"], "gross_margin_m": [d0["gm_m"], d1["gm_m"]],
                                         "revenue_m": [d0["rev_m"], d1["rev_m"]], "rows": rows}
    RT["gross_margin"]["values"][str(y)] = r1((d1["gm_m"] / d1["rev_m"] - d0["gm_m"] / d0["rev_m"]) * 10000)
    RT["op_margin"]["raw"][str(y)] = {"source": d1["src"], "op_income_m": [d0["oi_m"], d1["oi_m"]],
                                      "revenue_m": [d0["rev_m"], d1["rev_m"]], "rows": rows}
    RT["op_margin"]["values"][str(y)] = r1((d1["oi_m"] / d1["rev_m"] - d0["oi_m"] / d0["rev_m"]) * 10000)

# the financial statements follow their index line ('Consolidated Statements of Income | 45') or heading (the FY2000 and FY2001
# exhibits); MD&A tables before them repeat some labels
STMT = r"(?i)^consolidated statements of income( \| \d+)?$"
# R&D and MG&A with net revenue: the statements of income (three years) of the latest 10-K by 2008-01-04 that reports both years
OPEX_TXT = {   # the plain-text exhibits: (key, snippets for revenue, R&D, MG&A, with the figures, latest first)
    1997: ("F1998", ("NET REVENUES 26,273 25,070 20,847", "26,273", "25,070", "20,847"),
           ("Research and development 2,509 2,347 1,808", "2,509", "2,347", "1,808"),
           ("Marketing, general and administrative 3,076 2,891 2,322", "3,076", "2,891", "2,322")),
    1998: ("F1999", ("Net revenues 29,389 26,273 25,070", "29,389", "26,273", "25,070"),
           ("Research and development 3,111 2,509 2,347", "3,111", "2,509", "2,347"),
           ("Marketing, general and administrative 3,872 3,076 2,891", "3,872", "3,076", "2,891"))}
for y in range(1997, 2007):
    if y in OPEX_TXT:
        key, sr, sd, ss = OPEX_TXT[y]
        sid, p = K[key]
        rev, rd, sga = S(p, *sr), S(p, *sd), S(p, *ss)
        rows = [sr[0], sd[0], ss[0]]
        i0, i1 = 2, 1                 # the year before and the year (columns latest first: y+1, y, y-1)
    else:
        key = {1999: "F2000", 2000: "F2001", 2001: "F2002", 2002: "F2003A", 2003: "F2004", 2004: "F2005", 2005: "F2006",
               2006: "F2006"}[y]
        sid, p = K[key]
        anchor = STMT
        rlab = r"Net revenues?"
        rev, a = row(p, rlab, anchor, n=3)
        rd, b = row(p, r"Research and development", anchor, n=3)
        sga, c = row(p, r"Marketing, general and administrative", anchor, n=3)
        rows = [a, b, c]
        i0, i1 = (2, 1) if y < 2006 else (1, 0)
        if key == "F2006" and y == 2005:
            i0, i1 = 2, 1
    RT["opex_gap"]["raw"][str(y)] = {"source": sid, "rd_m": [rd[i0], rd[i1]], "sga_m": [sga[i0], sga[i1]],
                                     "revenue_m": [rev[i0], rev[i1]], "rows": rows}
    RT["opex_gap"]["values"][str(y)] = r2(pctu(rd[i0] + sga[i0], rd[i1] + sga[i1]) - pctu(rev[i0], rev[i1]))
    if y <= 2002:   # the statements' revenue equals Item 6's
        assert [rev[i0], rev[i1]] == [H[y - 1]["rev_m"], H[y]["rev_m"]], (y, rev)

# year-end inventories, each year's own 10-K (balance sheet: the year and the one before), with net revenue from its statement
INV_TXT = {
    1997: ("F1997", ("Inventories 1,697 1,293", "1,697", "1,293"), ("Net revenues 25,070 20,847 16,202", "25,070", "20,847", "16,202")),
    1998: ("F1998", ("Inventories 1,582 1,697", "1,582", "1,697"), ("NET REVENUES 26,273 25,070 20,847", "26,273", "25,070", "20,847")),
    1999: ("F1999", ("Inventories 1,478 1,582", "1,478", "1,582"), ("Net revenues 29,389 26,273 25,070", "29,389", "26,273", "25,070"))}
for y in range(1997, 2007):
    if y in INV_TXT:
        key, si, sr = INV_TXT[y]
        sid, p = K[key]
        inv, rev = S(p, *si), S(p, *sr)
        rows = [si[0], sr[0]]
    else:
        key = {2000: "F2000", 2001: "F2001", 2002: "F2002", 2003: "F2003A", 2004: "F2004", 2005: "F2005", 2006: "F2006"}[y]
        sid, p = K[key]
        anchor = STMT
        rev, a = row(p, r"Net revenues?", anchor, n=3)
        inv, b = row(p, r"Inventories", anchor, n=2)
        rows = [b, a]
    RT["inventory_gap"]["raw"][str(y)] = {"source": sid, "inventory_m": [inv[1], inv[0]], "revenue_m": [rev[1], rev[0]], "rows": rows}
    RT["inventory_gap"]["values"][str(y)] = r2(pctu(inv[1], inv[0]) - pctu(rev[1], rev[0]))
    assert [rev[1], rev[0]] == [(H if y <= 2005 else HV["F2006"])[y - 1]["rev_m"], (H if y <= 2005 else HV["F2006"])[y]["rev_m"]]


def rule_t_thresholds(k):
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    rr = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rr(worst + (worst - med)), rr(worst), rr(med), rr(best))))


for k in RT:
    RT[k]["thresholds"] = rule_t_thresholds(k)
    RT[k]["values"] = dict(sorted(RT[k]["values"].items()))
    RT[k]["raw"] = dict(sorted(RT[k]["raw"].items()))

# ── the 'why', business line and the other vintage fields ────────────────────────────────────────────────────────────────────────
WHY_LEAD = "We are the world’s largest semiconductor chip maker, based on revenue."
DOWN = ("At the same time, demand for our products is highly variable and there have been downturns, often in connection with "
        "maturing product cycles as well as downturns in general economic market conditions.")
DOWN08 = ("At the same time, demand for our products is highly variable and there have been downturns, often in connection with "
          "maturing product cycles as well as downturns in general economic market conditions, such as the current economic environment.")
COMP = {"F2006": "Many of our competitors, including Advanced Micro Devices, Inc. (AMD), our primary microprocessor competitor, market "
                 "software-compatible products that compete with our processors.",
        "F2007": "Some of our microprocessor competitors, such as Advanced Micro Devices, Inc. (AMD), market software-compatible products "
                 "that compete with our processors."}
LIFE = "The life cycle of our products is very short, sometimes less than a year."
EXCH = {"F2006": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market* and is quoted in the Wall Street Journal "
                 "and other newspapers.",
        "F2007": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market* and is quoted in the Wall Street Journal "
                 "and other newspapers.",
        "F2008": "Intel’s common stock (symbol INTC) trades on The NASDAQ Global Select Market* and is quoted in the Wall Street Journal "
                 "and other newspapers."}
CAL = {"F2006": "Intel Corporation has a 52- or 53-week fiscal year that ends on the last Saturday in December.",
       "F2007": "We have a 52- or 53-week fiscal year that ends on the last Saturday in December.",
       "F2008": "We have a 52- or 53-week fiscal year that ends on the last Saturday in December."}
DIVQ = {"F2006": ("In January 2007, our Board of Directors declared a cash dividend of $0.1125 per common share for the first quarter "
                  "of 2007.", 0.1125),
        "F2007": ("In January 2008, our Board of Directors declared a cash dividend of $0.1275 per common share for the first quarter "
                  "of 2008.", 0.1275),
        "F2008": ("In January 2009, our Board of Directors declared a cash dividend of $0.14 per common share for the first quarter "
                  "of 2009.", 0.14)}
BUYQ = {"F2006": "For 2006, we repurchased 226 million shares of common stock for $4.6 billion compared to 418 million shares for $10.6 "
                 "billion in 2005.",
        "F2007": "During 2007, we repurchased 111 million shares of common stock as part of our common stock repurchase program at a "
                 "cost of $2.75 billion (226 million shares at a cost of $4.6 billion during 2006).",
        "F2008": "During 2008, we repurchased 324 million shares of common stock at a cost of $7.1 billion (111 million shares at a cost of "
                 "$2.75 billion during 2007 and 226 million shares at a cost of $4.6 billion during 2006)."}
FYE = {"F2006": ({2006: "2006-12-30", 2005: "2005-12-31", 2004: "2004-12-25"}, "Three Years Ended December 30, 2006"),
       "F2007": ({2007: "2007-12-29", 2006: "2006-12-30", 2005: "2005-12-31", 2004: "2004-12-25", 2003: "2003-12-27"},
                 "Dec. 29, 2007 | Dec. 30, 2006 | Dec. 31, 2005 | Dec. 25, 2004 | Dec. 27, 2003"),
       "F2008": ({2008: "2008-12-27", 2007: "2007-12-29", 2006: "2006-12-30", 2005: "2005-12-31", 2004: "2004-12-25"},
                 "Dec. 27, 2008 | Dec. 29, 2007 | Dec. 30, 2006 | Dec. 31, 2005 | Dec. 25, 2004")}
SEGS = {"F2006": [("Digital Enterprise Group", 1), ("Mobility Group", 1), ("Flash Memory Group", 0), ("All other", 0)],
        "F2007": [("Digital Enterprise Group", 1), ("Mobility Group", 1), ("All other", 0)],
        "F2008": [("Digital Enterprise Group", 1), ("Mobility Group", 1), ("All other", 0)]}
NOCYC = {"F2006": [], "F2007": ["We believe that the market segments will recover within a reasonable period given past cyclical "
                                "patterns, and we have the intent and ability to hold our investment in Micron for a sufficient period "
                                "of time to allow for recovery."], "F2008": []}


def vintage(key, fy):
    sid, p = K[key]
    years = list(range(fy - 9, fy + 1))
    src_of = {}
    for y in years:      # the latest filing by this vintage's date that reports the year
        d = (HV[key].get(y) or (HV["F2007"].get(y) if key == "F2008" else None) or HV["F2006"].get(y) or H[y])
        src_of[y] = d
    q = quote(p, WHY_LEAD)
    down = quote(p, DOWN08 if key == "F2008" else DOWN)
    life = quote(p, LIFE)
    comp = quote(p, COMP[key]) if key in COMP else None
    quote(p, EXCH[key])
    quote(p, CAL[key])
    ends, ends_q = FYE[key]
    quote(p, ends_q)
    # no Intel 10-K of FY2006-FY2008 calls its own business cyclical: the only 'cyclical' is the FY2007 10-K's sentence on Micron's
    # market segments (asserted, so a new reading would fail here)
    cyc = [m.group(0) for m in re.finditer(r"[^.|]*\bcyclical\b[^.|]*\.", text(p)[0])]
    assert cyc == [re.sub(r"\s+", " ", s) for s in NOCYC[key]] or [c.strip() for c in cyc] == NOCYC[key], (key, cyc)
    for s in NOCYC[key]:
        quote(p, s)
    why = (f"'{q}' '{down}' '{life}'" + (f" '{comp}'" if comp else "") + f" (FY{fy} 10-K); DURABLE: no Intel 10-K of FY2006-FY{fy} "
           "calls its own business cyclical (the MU rule; " + ("the FY2007 10-K's one 'cyclical' is Micron's memory market segments, "
           "in its note on the Micron investment" if key == "F2007" else "the word appears in none") +
           "); no theme in taxonomy_eras.json is live for a microprocessor maker on these dates (OFFSHORE is scoped to IT services), "
           "so the watch list is empty and the downturn words stay here (the PEP obesity rule)")
    # the statements: operating, pre-tax and tax, the cash flow
    anchor = STMT
    rev3, ra = row(p, r"Net revenue", anchor, n=3)
    oi3, rb = row(p, r"Operating income", anchor, n=3)
    pti3, rc = row(p, r"Income before taxes", anchor, n=3)
    tax3, rd_ = row(p, r"Provision for taxes", anchor, n=3)
    gm3, re_ = row(p, r"Gross margin", anchor, n=3)
    ocf, rf = row(p, r"Net cash provided by operating activities", r"Cash flows provided by \(used for\) operating activities|"
                  r"CONSOLIDATED STATEMENTS OF CASH FLOWS", n=3)
    capex, rg = row(p, r"Additions to property, plant and equipment", r"Cash flows provided by \(used for\) investing activities|"
                    r"Investing activities", n=3)
    assert rev3[0] == src_of[fy]["rev_m"] and oi3[0] == src_of[fy]["oi_m"] and gm3[0] == src_of[fy]["gm_m"], key
    divq, rate = DIVQ[key]
    quote(p, divq)
    buy = quote(p, BUYQ[key])
    # segments (display): the segment note's revenue, the year and the one before
    # the segment note's table ends with 'Total net revenue' equal to the statement's three years; the groups are the lines above it
    lines = text(p)[2]
    want = "Total net revenue | " + " | ".join(f"{x:,.0f}" for x in rev3)
    k_tot = [k for k in range(len(lines)) if lines[k].strip() == want]
    assert k_tot, (key, want)
    k_tot = k_tot[0]                     # the segment note's (a later geographic table repeats the total)
    CHECK.setdefault(p, []).append(lines[k_tot])
    groups = []
    for name, sub in SEGS[key]:
        k = max(j for j in range(k_tot - 14, k_tot) if lines[j].strip() == name or lines[j].startswith(name + " |"))
        if sub:     # a group with two lines and an unlabelled subtotal
            v = [num(c) for c in cells_of(lines[k + 3])]
            a1 = [num(c) for c in cells_of(lines[k + 1])[1:]]
            a2 = [num(c) for c in cells_of(lines[k + 2])[1:]]
            assert v == [x + y for x, y in zip(a1, a2)], (key, name)
            CHECK.setdefault(p, []).extend([lines[k + 1], lines[k + 2], lines[k + 3]])
        else:
            v = [num(c) for c in cells_of(lines[k])[1:]]
            CHECK.setdefault(p, []).append(lines[k])
        groups.append([name, round(v[0] / 1000, 4), r1((v[0] / v[1] - 1) * 100) if v[1] else None])
    assert round(sum(g[1] for g in groups), 4) == round(rev3[0] / 1000, 4), key
    groups.sort(key=lambda g: -g[1])
    v = {"published": SOURCES[sid]["published"], "sources": sorted({src_of[y]["src"] for y in years} | {sid},
                                                                    key=lambda s: int(s[2:])),
         "fy_label": f"FY{fy % 100:02d}", "kind": "DURABLE", "why": why,
         "eps_normalized": {str(y): src_of[y]["eps"] for y in years},
         "eps_sources": {str(y): src_of[y]["src"] for y in years}, "eps_published": {str(y): src_of[y]["pub"] for y in years},
         "eps_excluded": {},
         "revenue_usd_b": {str(y): round(src_of[y]["rev_m"] / 1000, 6) for y in years},
         "revenue_sources": {str(y): src_of[y]["src"] for y in years},
         "diluted_shares_m": {str(y): src_of[y]["shares_m"] for y in years},
         "shares_sources": {str(y): src_of[y]["src"] for y in years}, "shares_published": {str(y): src_of[y]["pub"] for y in years},
         "eps_rows": {str(y): src_of[y]["rows"] for y in years},
         "fiscal_year_ends": {str(y): e for y, e in sorted(ends.items())},
         "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it: " +
                           ", ".join(f"FY{y % 100:02d} {src_of[y]['doc']}" for y in years) +
                           "; Intel publishes no EPS excluding one-offs for any of these years, and no year meets the AAPL FY2002 "
                           "test or its mirror on the items Item 6 lists (2001's goodwill and acquisition-related amortization and "
                           "purchased in-process R&D recur in 1998-2003; its $98M goodwill impairment is the one listed one-off, "
                           "against $1,291M of net income)"),
         "eps_first_excluded": {},
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": r2(oi3[0] / rev3[0] * 100),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi3[0]:,.0f}M / net revenue ${rev3[0]:,.0f}M (FY{fy} 10-K)",
         "prev_fy_pretax_margin": r2(pti3[0] / rev3[0] * 100),
         "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${pti3[0]:,.0f}M / net revenue ${rev3[0]:,.0f}M (FY{fy} 10-K)",
         "prev_fy_gross_margin": r2(gm3[0] / rev3[0] * 100), "prev_fy_sales_growth": r1(pct(rev3[1], rev3[0])),
         "tax_rate": round(tax3[0] / pti3[0], 4),
         "tax_note": f"FY{fy % 100:02d} provision for taxes ${tax3[0]:,.0f}M / income before taxes ${pti3[0]:,.0f}M (FY{fy} 10-K)",
         "fcf_b": round((ocf[0] - abs(capex[0])) / 1000, 3), "fcf_label": f"FY{fy % 100:02d}",
         "fcf_note": f"net cash provided by operating activities ${ocf[0]:,.0f}M less additions to property, plant and equipment "
                     f"${abs(capex[0]):,.0f}M",
         "dividend_annual": round(rate * 4, 4),
         "dividend_note": f"${rate:g} quarterly ('{divq}', FY{fy} 10-K)",
         "cash_return_text": f"'{buy}' (FY{fy} 10-K)",
         "business_line": ("semiconductor chip maker: microprocessors, chipsets and motherboards (Digital Enterprise Group, Mobility "
                           "Group), " + ("flash memory (Flash Memory Group)" if key == "F2006" else "NAND and NOR flash memory and other "
                           "products (all other)")),
         "groups": groups, "groups_basis": f"FY{fy % 100:02d} operating segment net revenue (FY{fy} 10-K)",
         "company": "Intel Corporation", "exchange": "NASDAQ Global Select Market", "pe_window_start": None,
         "rows": [ra, rb, rc, rd_, re_, rf, rg]}
    return v


V = [vintage("F2006", 2006), vintage("F2007", 2007), vintage("F2008", 2008)]

# ── prints: each release's quarter against the year-ago quarter in the same release ─────────────────────────────────────────────
PR = []
PREV_REV = {}     # quarter -> (net revenue, source, row text): the quarter before a print, from its own release


def money(x):
    return f"${x:,.0f}M"


def text_print(key, quarter, fy, q, period_end, release, sn, inv_prior, next_print, prev_q):
    """A 2007 plain-text release: sn maps each line to (snippet, figures...), current then year-ago."""
    sid, p, acc = R[key]
    g = {k: S(p, *v) for k, v in sn.items()}
    raw = dict(sales_m=g["rev"][0], sales_prior_m=g["rev"][1], gross_profit_m=g["gm"][0], gross_profit_prior_m=g["gm"][1],
               rd_m=g["rd"][0], rd_prior_m=g["rd"][1], sga_m=g["sga"][0], sga_prior_m=g["sga"][1], op_income_m=g["oi"][0],
               op_income_prior_m=g["oi"][1], inventory_m=g["inv"][0], inventory_prior_m=inv_prior[0], sales_prev_q_m=prev_q[0])
    rows = {k: v[0] for k, v in sn.items()}
    return finish(key, quarter, fy, q, period_end, release, raw, rows, g["eps"], g["sh"][0], g["cash"][0], g["std"][0] + g["ltd"][0],
                  g["ltd"][0], inv_prior, next_print, prev_q)


def finish(key, quarter, fy, q, period_end, release, raw, rows, eps, shares, cash, debt, ltd, inv_prior, next_print, prev_q,
           eps_note=None, note=None):
    sid, p, acc = R[key]
    day, when = pub(acc)
    pc = lambda a, b: (b / a - 1) * 100
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    ox, ox0 = raw["rd_m"] + raw["sga_m"], raw["rd_prior_m"] + raw["sga_prior_m"]
    pr = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release,
          "release_time": f"after the close: 8-K {when}; public before the open of the next trading day",
          "period_end": period_end, "raw": raw, "rows": rows,
          "inventory_prior_row": {"source": inv_prior[1], "row": inv_prior[2]},
          "sales_prev_q_row": {"source": prev_q[1], "row": prev_q[2]},
          "extra_sources": sorted({inv_prior[1], prev_q[1]} - {sid}, key=lambda s: int(s[2:])),
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1(pc(raw["sales_prior_m"], raw["sales_m"])),
          "seq_pct": r1(pc(raw["sales_prev_q_m"], raw["sales_m"])),
          "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
          "opex_pct": r1(pc(ox0, ox)), "opex_gap_pp": r1(pc(ox0, ox) - pc(raw["sales_prior_m"], raw["sales_m"])),
          "inventory_b": round(raw["inventory_m"] / 1000, 4), "inventory_pct": r1(pc(raw["inventory_prior_m"], raw["inventory_m"])),
          "inventory_gap_pp": r1(pc(raw["inventory_prior_m"], raw["inventory_m"]) - pc(raw["sales_prior_m"], raw["sales_m"])),
          "eps_q": eps[0], "eps_q_prior": eps[1], "diluted_shares_m": shares, "cash_b": round(cash / 1000, 3),
          "ltd_b": round(ltd / 1000, 3), "debt_note": f"short-term and long-term debt ${debt / 1000:.3f}B",
          "sales_note": f"net revenue {money(raw['sales_m'])} vs {money(raw['sales_prior_m'])} a year earlier, "
                        f"{money(raw['sales_prev_q_m'])} the quarter before",
          "inventory_note": f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year "
                            f"earlier (the year-ago quarter's release)" if inv_prior[1] != sid else
                            f"inventories {money(raw['inventory_m'])} ({period_end}) vs {money(raw['inventory_prior_m'])} a year earlier "
                            "(the release's prior year-end column)",
          "eps_note": eps_note or f"GAAP diluted EPS ${eps[0]:.2f} vs ${eps[1]:.2f}",
          "shares_note": f"diluted shares {shares:,.0f}M",
          "next_print": next_print, "cash_return_text": None}
    if note:
        pr["note"] = note
    PR.append(pr)
    return pr


def html_print(key, quarter, fy, q, period_end, release, inv_prior, next_print, prev_q, n_cols, ec=False):
    sid, p, acc = R[key]
    an = r"CONSOLIDATED SUMMARY (INCOME STATEMENT|STATEMENT OF OPERATIONS) DATA"
    rev, a = row(p, r"NET REVENUE", an, n=n_cols)
    gm, b = row(p, r"GROSS MARGIN", an, n=n_cols)
    rd, c = row(p, r"Research and development", an, n=n_cols)
    sga, d = row(p, r"Marketing, general and administrative", an, n=n_cols)
    oi, e = row(p, r"OPERATING INCOME( \(LOSS\))?", an, n=n_cols)
    eps, f = row(p, r"DILUTED EARNINGS( \(LOSS\))? PER COMMON SHARE", an, n=n_cols)
    sh, g = row(p, r"DILUTED", an, n=n_cols)
    inv, h = inv_total(p)
    std, i = row(p, r"Short-term debt", r"CONSOLIDATED SUMMARY BALANCE SHEET DATA")
    ltd, j = row(p, r"Long-term debt", r"CONSOLIDATED SUMMARY BALANCE SHEET DATA")
    cash, k = row(p, r"Cash and short-term investments", r"SUPPLEMENTAL FINANCIAL AND OTHER INFORMATION")
    raw = dict(sales_m=rev[0], sales_prior_m=rev[1], gross_profit_m=gm[0], gross_profit_prior_m=gm[1], rd_m=rd[0], rd_prior_m=rd[1],
               sga_m=sga[0], sga_prior_m=sga[1], op_income_m=oi[0], op_income_prior_m=oi[1], inventory_m=inv[0],
               inventory_prior_m=inv_prior[0], sales_prev_q_m=prev_q[0])
    rows = dict(sales=a, gp=b, rd=c, sga=d, op=e, eps=f, shares=g, inv=h, std=i, ltd=j, cash=k)
    eps_note = note = None
    epsv = [eps[0], eps[1]]
    if ec:      # the company's figures excluding only the EC fine (the ACN rule)
        oix, l1 = row(p, r"OPERATING INCOME EXCLUDING EC FINE", r"SUPPLEMENTAL RECONCILIATIONS")
        fine, l2 = row(p, r"European Commission fine", an, n=n_cols)
        lines = text(p)[2]
        l3 = next(x for x in lines if x.startswith("DILUTED EARNINGS PER COMMON SHARE EXCLUDING EC FINE |"))
        CHECK.setdefault(p, []).append(l3)
        epx = num(cells_of(l3)[1])
        assert oix[0] == oi[0] + fine[0] and oix[1] == oi[1], (oix, oi, fine)
        raw["op_income_m"] = oix[0]
        rows.update(op_ex=l1, fine=l2, eps_ex=l3)
        epsv = [epx, eps[1]]
        q1 = quote(p, "(note: Non-GAAP Figures Exclude Only the EC Fine)")
        eps_note = (f"EPS ${epx:.2f} excluding the EC fine, the company's figure (GAAP ${eps[0]:.2f}; the ACN rule: '{q1}') vs "
                    f"${eps[1]:.2f}")
        note = (f"operating income {money(oix[0])} excluding the {money(fine[0])} European Commission fine, the company's figure "
                f"(GAAP {'(' + money(-oi[0]) + ')' if oi[0] < 0 else money(oi[0])}); the fine is a separate operating-expense line, "
                "so the opex gap (R&D plus MG&A) leaves it out")
    return finish(key, quarter, fy, q, period_end, release, raw, rows, epsv, sh[0], cash[0], std[0] + ltd[0], ltd[0], inv_prior,
                  next_print, prev_q, eps_note=eps_note, note=note)


def prior_inv_txt(key, snippet, *toks, col=0):
    sid, p, _ = R[key]
    v = S(p, snippet, *toks)
    return (v[col], sid, snippet)


def prior_inv_html(key, col=0):
    sid, p, _ = R[key]
    v, line = inv_total(p)
    return (v[col], sid, line)


def rev_txt(key, snippet, *toks):
    sid, p, _ = R[key]
    v = S(p, snippet, *toks)
    return (v[0], sid, snippet)


def rev_html(key, n):
    sid, p, _ = R[key]
    v, line = row(p, r"NET REVENUE", r"CONSOLIDATED SUMMARY (INCOME STATEMENT|STATEMENT OF OPERATIONS) DATA", n=n)
    return (v[0], sid, line)


Q107REV = rev_txt("Q107", "NET REVENUE $ 8,852 $ 8,940", "8,852", "8,940")
Q207 = text_print("Q207", "Q2 2007", 2007, 2, "2007-06-30", "Jul 17", dict(
    rev=("NET REVENUE $ 8,680 $ 8,009 $ 17,532 $ 16,949", "8,680", "8,009"),
    gm=("GROSS MARGIN 4,075 4,171 8,507 9,114", "4,075", "4,171"),
    rd=("Research and development 1,353 1,496 2,753 3,058", "1,353", "1,496"),
    sga=("Marketing, general and administrative 1,284 1,593 2,561 3,237", "1,284", "1,593"),
    oi=("OPERATING INCOME 1,350 1,072 3,025 2,790", "1,350", "1,072"),
    eps=("DILUTED EARNINGS PER COMMON SHARE $ 0.22 $ 0.15 $ 0.49 $ 0.38", "0.22", "0.15"),
    sh=("DILUTED 5,917 5,868 5,895 5,911", "5,917"),
    inv=("Finished goods 1,481 1,509 1,662 4,127 4,366 4,314", "4,127"),
    cash=("Cash and short-term investments $8,926 $7,689 $6,421", "8,926"),
    std=("Short-term debt $ 221 $ 139 $ 180", "221"),
    ltd=("Long-term debt 1,848 1,848 1,848", "1,848")),
    prior_inv_txt("Q206", "Finished goods 1,505 1,207 1,055 4,332 3,567 3,126", "4,332"), "Q3 2007 print (October)", Q107REV)
Q207REV = (Q207["raw"]["sales_m"], "IC17", Q207["rows"]["rev"])
Q307 = text_print("Q307", "Q3 2007", 2007, 3, "2007-09-29", "Oct 16", dict(
    rev=("NET REVENUE $ 10,090 $ 8,739 $ 27,622 $ 25,688", "10,090", "8,739"),
    gm=("GROSS MARGIN 5,284 4,294 13,791 13,408", "5,284", "4,294"),
    rd=("Research and development 1,526 1,389 4,279 4,447", "1,526", "1,389"),
    sga=("Marketing, general and administrative 1,383 1,425 3,944 4,662", "1,383", "1,425"),
    oi=("OPERATING INCOME 2,247 1,374 5,272 4,164", "2,247", "1,374"),
    eps=("DILUTED EARNINGS PER COMMON SHARE $ 0.31 $ 0.22 $ 0.81 $ 0.60", "0.31", "0.22"),
    sh=("DILUTED 5,967 5,832 5,919 5,885", "5,967"),
    inv=("Finished goods 1,353 1,481 1,662 3,541 4,127 4,314", "3,541"),
    cash=("Cash and short-term investments $ 10,796 $ 8,926 $ 7,123", "10,796"),
    std=("Short-term debt $ 137 $ 221 $ 180", "137"),
    ltd=("Long-term debt 1,853 1,848 1,848", "1,853")),
    prior_inv_txt("Q306", "Finished goods 1,677 1,505 1,055 4,477 4,332 3,126", "4,477"), "Q4 2007 print (January)", Q207REV)
Q307REV = (Q307["raw"]["sales_m"], "IC18", Q307["rows"]["rev"])
Q407 = html_print("Q407", "Q4 2007", 2007, 4, "2007-12-29", "Jan 15", prior_inv_html("Q407", col=2), "Q1 2008 print (April)",
                  Q307REV, 4)
Q108 = html_print("Q108", "Q1 2008", 2008, 1, "2008-03-29", "Apr 15",
                  prior_inv_txt("Q107", "Finished goods 1,509 1,662 4,366 4,314", "4,366"), "Q2 2008 print (July)",
                  rev_html("Q407", 4), 2)
Q208 = html_print("Q208", "Q2 2008", 2008, 2, "2008-06-28", "Jul 15", (Q207["raw"]["inventory_m"], "IC17", Q207["rows"]["inv"]),
                  "Q3 2008 print (October)", rev_html("Q108", 2), 4)
Q308 = html_print("Q308", "Q3 2008", 2008, 3, "2008-09-27", "Oct 14", (Q307["raw"]["inventory_m"], "IC18", Q307["rows"]["inv"]),
                  "Q4 2008 print (January)", rev_html("Q208", 4), 4)
Q408 = html_print("Q408", "Q4 2008", 2008, 4, "2008-12-27", "Jan 15", prior_inv_html("Q408", col=2), "Q1 2009 print (April)",
                  rev_html("Q308", 4), 4)
Q109 = html_print("Q109", "Q1 2009", 2009, 1, "2009-03-28", "Apr 14", prior_inv_html("Q108", col=0), "Q2 2009 print (July)",
                  rev_html("Q408", 4), 2)
Q209 = html_print("Q209", "Q2 2009", 2009, 2, "2009-06-27", "Jul 14", prior_inv_html("Q208", col=0), "Q3 2009 print (October)",
                  rev_html("Q109", 2), 4, ec=True)
Q309 = html_print("Q309", "Q3 2009", 2009, 3, "2009-09-26", "Oct 13", prior_inv_html("Q308", col=0), "Q4 2009 print (January)",
                  rev_html("Q209", 4), 4)
# the year-ago inventories of the 2008 prints from the year-ago release are its own quarter-end column (asserted by position)
assert Q108["raw"]["inventory_prior_m"] == 4366 and Q407["raw"]["inventory_prior_m"] == 4314 and Q408["raw"]["inventory_prior_m"] == 3370
# the quarter-end dates: Intel's fiscal quarters end on Saturdays
for p_ in PR:
    assert dt.date.fromisoformat(p_["period_end"]).weekday() == 5, p_["quarter"]

# the Q4 prints' full years (the release's twelve-month columns) extend the history until the 10-K
for pr_, key, fy in ((Q407, "Q407", 2007), (Q408, "Q408", 2008)):
    sid, p, _ = R[key]
    an = r"CONSOLIDATED SUMMARY INCOME STATEMENT DATA"
    rev, _a = row(p, r"NET REVENUE", an, n=4)
    gm, _b = row(p, r"GROSS MARGIN", an, n=4)
    oi, _c = row(p, r"OPERATING INCOME", an, n=4)
    pti, _d = row(p, r"INCOME BEFORE TAXES", an, n=4)
    tax, _e = row(p, r"Provision for taxes", an, n=4)
    eps, _f = row(p, r"DILUTED EARNINGS PER COMMON SHARE", an, n=4)
    sh, _g = row(p, r"DILUTED", an, n=4)
    pr_["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": eps[2], "revenue_usd_b": round(rev[2] / 1000, 6),
                        "diluted_shares_m": sh[2], "normalization_note": f"FY{fy % 100:02d} from the Q4 {fy} release (GAAP)",
                        "op_margin": r2(oi[2] / rev[2] * 100),
                        "op_margin_note": f"FY{fy % 100:02d} operating income ${oi[2]:,.0f}M / net revenue ${rev[2]:,.0f}M (Q4 {fy} release)",
                        "pretax_margin": r2(pti[2] / rev[2] * 100),
                        "pretax_margin_note": f"FY{fy % 100:02d} income before taxes ${pti[2]:,.0f}M / net revenue ${rev[2]:,.0f}M (Q4 {fy} release)",
                        "gross_margin": r2(gm[2] / rev[2] * 100), "sales_growth": r1(pct(rev[3], rev[2])),
                        "tax_rate": round(tax[2] / pti[2], 4),
                        "tax_note": f"FY{fy % 100:02d} provision for taxes ${tax[2]:,.0f}M / income before taxes ${pti[2]:,.0f}M",
                        "rows": [_a, _b, _c, _d, _e, _f, _g]}
    # the 10-K that follows agrees with the release (asserted: the Q4 print's year is replaced by the same figures)
    vk = {2007: V[1], 2008: V[2]}[fy]
    assert vk["eps_normalized"][str(fy)] == eps[2] and vk["diluted_shares_m"][str(fy)] == sh[2], fy
    assert round(vk["revenue_usd_b"][str(fy)], 6) == round(rev[2] / 1000, 6), fy

# prints' notes (charges stay in, as published; the release's own words)
Q407["note"] = ("charges stay in, as published: '" + quote(R["Q407"][1], "Results for the fourth quarter of 2007 included the effects of "
                "restructuring and asset impairment charges that reduced operating income by $234 million and EPS by approximately "
                "2.5 cents.") + "' (Q4 2007 release)")
Q108["note"] = ("charges stay in, as published: '" + quote(R["Q108"][1], "Restructuring and asset impairment charges of $329 million "
                "included $275 million in impairment charges for the assets transferred to Numonyx.") + "' (Q1 2008 release)")
Q408["note"] = ("charges stay in, as published: the Q4 2008 release's restructuring and asset impairment charges ($251M) and its "
                "losses on equity investments, with the Clearwire impairment the 8-K of 2009-01-07 announced ('" +
                quote(path("0000050863-09-000006", "EX-99*.rows.txt"), "As a result of the year-end market price of Clearwire "
                "Corporation stock, Intel will impair the value of its investment, resulting in a non-cash charge to fourth-quarter "
                "earnings of approximately $950 million.") + "'); no figure excluding them is published")

# ── guides: the next quarter's revenue, a dollar level, read against the year-ago quarter from its own release (the NVDA level rule) ─
G = []


def guide(key, quarter, fy, qtext, lo=None, hi=None, center=None, pm=None, prior=None, prior_label=None, display=(), doc=None):
    sid, p, acc = R[key]
    day, _ = pub(acc)
    qq = quote(p, qtext)
    disp = "; ".join(f"'{quote(p, d)}'" for d in display)
    if center is not None and pm is not None:
        lv = [round(center - pm, 2), round(center + pm, 2)]
    else:
        lv = [lo, hi]
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "quarter": quarter, "level_stated": True, "level_m": lv}
    if center is not None:
        g.update(level_center_m=center, level_pm_m=pm)
    g.update(prior_label=prior_label, prior_sales_m=prior[0], prior_source=prior[1],
             yoy_pct=[r1((x / prior[0] - 1) * 100) for x in lv], quote=qq, display=disp or "none")
    G.append(g)
    return g


def words(key, quarter, fy, w, doc):
    sid, p, acc = R[key]
    day, _ = pub(acc)
    G.append({"fy": fy, "published": day, "source": sid, "doc": doc, "quarter": quarter, "words": quote(p, w)})


Q406REV = rev_txt("Q406", "NET REVENUE $9,694 $10,201 $35,382 $38,826", "9,694", "10,201")
guide("Q307", "Q4 2007", 2007, "Revenue: Between $10.5 billion and $11.1 billion.", 10500, 11100, prior=Q406REV,
      prior_label="Q4 2006", display=["Gross margin: 57 percent plus or minus a couple of points."], doc="Q3 2007 release")
guide("Q407", "Q1 2008", 2008, "Revenue: Between $9.4 billion and $10 billion.", 9400, 10000, prior=Q107REV, prior_label="Q1 2007",
      display=["Gross margin: 56 percent plus or minus a couple of points.", "Gross margin: 57 percent plus or minus a few points."],
      doc="Q4 2007 release")
guide("Q108", "Q2 2008", 2008, "Revenue: Between $9.0 billion and $9.6 billion.", 9000, 9600, prior=Q207REV, prior_label="Q2 2007",
      display=["Gross margin: 56 percent plus or minus a couple of points."], doc="Q1 2008 release")
guide("Q208", "Q3 2008", 2008, "Revenue: Between $10.0 billion and $10.6 billion.", 10000, 10600, prior=Q307REV,
      prior_label="Q3 2007", display=["Gross margin: 58 percent plus or minus a couple of points."], doc="Q2 2008 release")
Q407REV = rev_html("Q407", 4)
guide("Q308", "Q4 2008", 2008, "Revenue: Between $10.1 billion and $10.9 billion.", 10100, 10900, prior=Q407REV,
      prior_label="Q4 2007", display=["Gross margin: 59 percent plus or minus a couple of points."], doc="Q3 2008 release")
guide("U1108", "Q4 2008", 2008, "The company now expects fourth-quarter revenue to be $9 billion, plus or minus $300 million, lower "
      "than the previous expectation of between $10.1 billion and $10.9 billion.", center=9000, pm=300, prior=Q407REV,
      prior_label="Q4 2007", display=["The company’s expectation for fourth-quarter gross margin is now 55 percent plus or minus a "
                                      "couple of points, lower than the previous expectation of 59 percent plus or minus a couple of points, "
                                      "primarily due to lower revenue and other charges associated with the weaker-than-expected demand "
                                      "environment."], doc="8-K of 2008-11-12")
guide("P0109", "Q4 2008", 2008, "Intel Corporation today announced preliminary fourth-quarter financial information with revenue of "
      "approximately $8.2 billion, down 20 percent sequentially and down 23 percent year over year.", 8200, 8200, prior=Q407REV,
      prior_label="Q4 2007", display=["The preliminary estimate of gross margin for the fourth quarter is at the bottom of the previous "
                                      "expectation of 55 percent, plus or minus a couple of points."], doc="8-K of 2009-01-07")
words("Q408", "Q1 2009", 2009, "Due to economic uncertainty and limited visibility, Intel is not providing a revenue outlook at this time. "
      "For internal purposes, the company is currently planning for revenue in the vicinity of $7 billion.", "Q4 2008 release")
quote(R["Q408"][1], "The company’s revenue plan noted above under “Business Outlook” is a statement as of this date, is not a part of "
      "Outlook, and is not subject to updating by the company in the period prior to the Quiet Period.")
words("Q109", "Q2 2009", 2009, "Due to continued economic uncertainty and limited visibility, Intel is not providing a revenue outlook at "
      "this time. For internal purposes, the company is currently planning for revenue approximately flat to the first quarter.",
      "Q1 2009 release")
quote(R["Q109"][1], "The company’s revenue plan noted above under “Business Outlook” is a statement as of this date, is not a part of "
      "Outlook, and is not subject to updating by the company in the period prior to the Quiet Period.")
Q308REV = rev_html("Q308", 4)
guide("Q209", "Q3 2009", 2009, "Revenue: $8.5 billion, plus or minus $400 million.", center=8500, pm=400, prior=Q308REV,
      prior_label="Q3 2008", display=["Gross margin percentage: 53%, plus or minus 2 percentage points."], doc="Q2 2009 release")
guide("U0809", "Q3 2009", 2009, "As a result of stronger than expected demand for microprocessors and chipsets, Intel Corporation now "
      "expects revenue for the third quarter to be $9.0 billion, plus or minus $200 million, as compared to the previous range of $8.5 "
      "billion, plus or minus $400 million.", center=9000, pm=200, prior=Q308REV, prior_label="Q3 2008",
      display=["The gross margin percentage for the third quarter is expected to be in the upper half of the previous range of 53 "
               "percent, plus or minus two percentage points."], doc="8-K of 2009-08-28")
Q408REV = rev_html("Q408", 4)
guide("Q309", "Q4 2009", 2009, "Revenue: $10.1 billion, plus or minus $400 million.", center=10100, pm=400, prior=Q408REV,
      prior_label="Q4 2008", display=["Gross margin percentage: 62 percent, plus or minus 3 percentage points."], doc="Q3 2009 release")
G.sort(key=lambda g: g["published"])

# ── dividends: the quarterly rate the board approved, from the filing that first states it ──────────────────────────────────────
DV = []
for key, rate, s in [
        ("D1107", 0.1275, "Intel Corporation today announced that its board of directors has approved a 13 percent increase in the "
         "quarterly cash dividend to 12.75 cents per share beginning with the dividend that will be declared in the first quarter of 2008."),
        ("D0308", 0.14, "Intel Corporation’s board of directors has increased its quarterly dividend on the company’s common stock "
         "approximately 10 percent, to 14 cents per share."),
        ("D1109", 0.1575, "Intel Corporation today announced that its board of directors has approved a 12.5 percent increase in the "
         "quarterly cash dividend to 15.75 cents per share (63 cents per share on an annual basis), beginning with the dividend that "
         "will be declared in the first quarter of 2010.")]:
    sid, p = DIV[key]
    DV.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": rate,
               "note": f"${rate:g} quarterly ('{quote(p, s)}', {SOURCES[sid]['title'].split(':')[0]} of {SOURCES[sid]['published']})"})

facts = {
    "_doc": "Point-in-time fact sheet for INTC retrospectives (retro/build_intc.py): Intel Corporation (Nasdaq: INTC). Generated by "
            "retro/generators/intc/gen_intc.py from the filings; every value carries a source and its publication date (the acceptance-"
            "time rule). Read retro/README.md, 'INTC', before editing.",
    "ticker": "INTC", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))), "history_vintages": V, "prints": PR,
    "guides": G, "dividends": DV, "events": [], "company_names": [], "listings": [], "splits": [], "rule_t": RT,
    "fiscal_calendar": {"rule": "the last Saturday in December", "quote": CAL["F2007"], "source": "IC11"},
    "price_basis": ("Yahoo's INTC series is adjusted for the two-for-one splits of 1993-06-07, 1995-06-19, 1997-07-14, 1999-04-12 and "
                    "2000-07-31 and records no factor after them, so every close from 2000-07-31 on is the close as traded ($22.67 on "
                    "2008-01-04), and the P/E window's days before it are on the basis of the per-share figures the 10-Ks of FY2002 on "
                    "report (each restated for the 1999 and 2000 splits); the builder asserts the five factors and refuses any other"),
}
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "INTC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_intc.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PR)} prints, {len(G)} guides, {len(DV)} dividends, {len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for k in RT:
    print(k, RT[k]["values"], RT[k]["thresholds"])
for p_ in PR:
    print(p_["quarter"], p_["published"], p_["sales_pct"], p_["seq_pct"], p_["gross_margin_bp"], p_["opex_gap_pp"], p_["inventory_gap_pp"],
          p_["op_margin_bp"], p_["eps_q"], p_["eps_q_prior"])
for g in G:
    print(g["quarter"], g["published"], g.get("level_m"), g.get("yoy_pct"), g.get("words", "")[:40])
for v in V:
    print(v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"])
