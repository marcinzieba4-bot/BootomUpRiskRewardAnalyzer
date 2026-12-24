#!/usr/bin/env python3
"""Generate retro/facts/UPS.json (2008-2009) from United Parcel Service, Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (the FY2000 10-K on) from its labelled row of a named table (the row
text is kept in the fact and written to the verbatim checklist); in the plain-text FY1999 10-K it is typed once with the snippet of the
filing that holds it, and the script asserts the snippet is there (whitespace, dot leaders, '|' and '$' flattened on both sides) and
that the typed figures are consecutive numbers in it. Every rate, margin, change and rule-T value is computed, never typed; every quoted
sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only
filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1090727 <dir>
    python3 retro/tools/edgar.py fetch 1090727 <dir> --from 1999-01-01 --to 2006-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 1090727 <dir> --from 2007-01-01 --to 2009-12-31 --forms 8-K 10-K
    python3 retro/tools/edgar.py fetch 1090727 <dir> --from 2007-11-01 --to 2009-12-31 --forms 10-Q

    python3 -I retro/generators/ups/gen_ups.py --filings <dir> [--out retro/facts/UPS.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ups.json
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
CIK = 1090727
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("UPS")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
LISTING = TDAYS[0]
assert LISTING == "1999-11-10", LISTING          # the class B common stock's first trading day (Yahoo's series starts there)
CHECK = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


TEXT = {}


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|CAPTION|PAGE)>", " ", s)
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
    t = t.replace(",", "").replace("$", "").strip()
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


# Item 6 (Selected Financial Data) of each HTML 10-K: five years, newest first
I6 = r"^Item 6\.( \|)? Selected Financial Data$"
I6_END = r"^Item 7\."
NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]$")


def row(p, label, anchor=None, after=None, n=None, until=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell, case-insensitive), at or after
    the first line matching `anchor` (and then `after`) and before the next line matching `until`, whose other cells are numbers;
    returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        if a == I6:     # Item 6's heading: the last match (the table of contents names it first)
            i = max(k for k in range(i, len(lines)) if re.search(a, lines[k]))
            continue
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    end = next((k for k in range(i + 1, len(lines)) if until and re.search(until, lines[k])), len(lines))
    for k in range(i, end):
        cells = [c.strip() for c in lines[k].split("|")]
        cells = cells[:1] + [c for c in cells[1:] if c != "N/A"]     # a change column the release prints as N/A
        if re.fullmatch(label, cells[0], re.I) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c.rstrip("%")) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


def has(p, pat, anchor, until):
    lines = text(p)[2]
    i = (max if anchor == I6 else min)(k for k in range(len(lines)) if re.search(anchor, lines[k]))
    end = next((k for k in range(i + 1, len(lines)) if re.search(until, lines[k])), len(lines))
    return any(re.search(pat, lines[k]) for k in range(i, end))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0):
        when = f"filed {r[0]} (EDGAR gives the date only; counted as before the open)"
    elif (t.hour, t.minute) < (9, 30):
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
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
g2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 2)

# ── sources: the decade's 10-Ks (rule T and the history), the releases and the 10-Q that carried Q3 2007 ─────────────────────────
F1999 = src("UP1", "0000931763-00-000749", "UPS FY1999 10-K", "rule T: U.S. domestic average daily package volume, 1998 against 1997 "
            "(MD&A)", True)
F2000 = src("UP2", "0000950144-01-004629", "UPS FY2000 10-K", "rule T: 1997 against 1996 (Item 6: revenue, operating profit, "
            "International package operating profit, income before income taxes); U.S. domestic average daily package volume, 1999 "
            "against 1998 (MD&A)", True)
F2001 = src("UP3", "0000950144-02-003133", "UPS FY2001 10-K405", "rule T: 1998 against 1997 (Item 6); U.S. domestic average daily "
            "package volume, 2000 against 1999 (MD&A); FY1997 EPS (Item 6)", True)
F2002 = src("UP4", "0000950144-03-002770", "UPS FY2002 10-K", "rule T: 1999 against 1998 (Item 6); U.S. domestic average daily "
            "package volume, 2001 against 2000 (MD&A); FY1998 EPS, revenue and diluted shares (Item 6)")
F2003 = src("UP5", "0000950144-04-002063", "UPS FY2003 10-K", "rule T: 2000 against 1999 (Item 6); U.S. domestic average daily "
            "package volume, 2002 against 2001 (MD&A); the company's EPS excluding non-recurring items for 1999-2003 ('As Adjusted "
            "Net Income Data', Item 6); FY1999 revenue and diluted shares")
F2004 = src("UP6", "0001193125-05-049642", "UPS FY2004 10-K", "rule T: 2001 against 2000 (Item 6); U.S. domestic average daily "
            "package volume, 2003 against 2002 (MD&A); FY2000 revenue and diluted shares")
F2005 = src("UP7", "0001193125-06-053695", "UPS FY2005 10-K", "rule T: 2002 against 2001 (Item 6); U.S. domestic average daily "
            "package volume, 2004 against 2003 (MD&A); FY2001 revenue and diluted shares")
F2006 = src("UP8", "0001193125-07-044043", "UPS FY2006 10-K", "history vintage FY2006; rule T: 2003-2006 (Item 6) and U.S. domestic "
            "average daily package volume, 2005 and 2006 (MD&A); the 'why'")
F2007 = src("UP9", "0001193125-08-043891", "UPS FY2007 10-K", "history vintage FY2007; the 'why'")
F2008 = src("UP10", "0001193125-09-040973", "UPS FY2008 10-K", "history vintage FY2008; the 'why'")
D = {k: path(a, p) for k, a, p in [
    ("F1999", "0000931763-00-000749", "10-K__1"), ("F2000", "0000950144-01-004629", "10-K__*.rows.txt"),
    ("F2001", "0000950144-02-003133", "10-K405__*.rows.txt"), ("F2002", "0000950144-03-002770", "10-K__*.rows.txt"),
    ("F2003", "0000950144-04-002063", "10-K__*.rows.txt"), ("F2004", "0001193125-05-049642", "10-K__*.rows.txt"),
    ("F2005", "0001193125-06-053695", "10-K__*.rows.txt"), ("F2006", "0001193125-07-044043", "10-K__*.rows.txt"),
    ("F2007", "0001193125-08-043891", "10-K__*.rows.txt"), ("F2008", "0001193125-09-040973", "10-K__*.rows.txt")]}
SID = {"F1999": F1999, "F2000": F2000, "F2001": F2001, "F2002": F2002, "F2003": F2003, "F2004": F2004, "F2005": F2005,
       "F2006": F2006, "F2007": F2007, "F2008": F2008}



def item6(f):
    """The five-year Item 6 rows of a 10-K: total revenue, total operating profit, International package operating profit, income
    before income taxes, diluted EPS, the company's diluted EPS excluding non-recurring items (where printed) and diluted shares."""
    p = D[f]
    out = {}
    out["rev"], t1 = row(p, r"Total revenue", I6, until=I6_END, n=5)
    out["oi"], t2 = row(p, r"Total operating profit", I6, until=I6_END, n=5)
    out["intl"], t3 = row(p, r"International package", I6, r"^Operating profit", until=I6_END, n=5)
    out["pti"], t4 = row(p, r"Income before income taxes", I6, until=I6_END, n=5)
    out["eps"], t5 = row(p, r"Diluted earnings per share", I6, until=I6_END, n=5)
    out["sh"], t6 = row(p, r"Diluted", I6, r"(?i)^Weighted average shares outstanding", until=I6_END, n=5)
    out["rows"] = [t1, t2, t3, t4, t5, t6]
    if has(p, r"(?i)^As Adjusted Net Income Data", I6, I6_END):
        out["eps_adj"], t7 = row(p, r"Diluted earnings per share", I6, r"(?i)^As Adjusted Net Income Data", until=I6_END, n=5)
        out["rows"].append(t7)
    return out


Y6 = {"F2000": 2000, "F2001": 2001, "F2002": 2002, "F2003": 2003, "F2004": 2004, "F2005": 2005, "F2006": 2006, "F2007": 2007,
      "F2008": 2008}
IT = {f: item6(f) for f in Y6}
col = lambda f, y: Y6[f] - y            # Item 6's column of year y (newest first)

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# whose table tabulates both years, as tabulated (seams in, as published: the 1999 tax assessment charge and its 2002 reversal sit in
# income before income taxes; segment reclassifications as each filing states them) ──
RT = {"adv": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "intl": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "pretax_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}
LATEST_ITEM6 = {1997: "F2000", 1998: "F2001", 1999: "F2002", 2000: "F2003", 2001: "F2004", 2002: "F2005", 2003: "F2006",
                2004: "F2006", 2005: "F2006", 2006: "F2006"}
for y, f in LATEST_ITEM6.items():
    it, a, b = IT[f], col(f, y - 1), col(f, y)
    rev, oi, intl, pti = ([it[k][a], it[k][b]] for k in ("rev", "oi", "intl", "pti"))
    rows = it["rows"][:4]
    RT["revenue"]["raw"][str(y)] = {"source": SID[f], "revenue_m": rev, "rows": rows}
    RT["revenue"]["values"][str(y)] = pct(*rev)
    RT["intl"]["raw"][str(y)] = {"source": SID[f], "intl_oi_m": intl, "rows": rows}
    RT["intl"]["values"][str(y)] = g2(*intl)
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "oi_m": oi, "revenue_m": rev, "rows": rows}
    RT["op_margin"]["values"][str(y)] = round((oi[1] / rev[1] - oi[0] / rev[0]) * 10000 + 0.0, 1)
    RT["pretax_margin"]["raw"][str(y)] = {"source": SID[f], "pti_m": pti, "revenue_m": rev, "rows": rows}
    RT["pretax_margin"]["values"][str(y)] = round((pti[1] / rev[1] - pti[0] / rev[0]) * 10000 + 0.0, 1)

# U.S. domestic average daily package volume (thousands), from each 10-K's MD&A tables (the year and the one before, then the year
# before and the one before it): 1998 from the FY1999 10-K (plain text); 1997 against 1996 is in no filing of this company (the FY1999
# 10-K is its first; the predecessor's filings were not read), so this signal's rule T starts with 1998 (the bounds rule)
ADV = r"(?i)^Average Daily Package Volume"


def adv_table(f, nth):
    lines = text(D[f])[2]
    hits = [k for k, l in enumerate(lines) if re.search(ADV, l)]
    k0 = hits[nth]
    for k in range(k0, k0 + 12):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(r"Total U\.S\. domestic package", cells[0], re.I):
            vals = [num(c) for c in cells[1:] if c]
            CHECK.setdefault(D[f], []).append(lines[k])
            return vals[:2], lines[k]
    raise AssertionError((f, nth))


_a98 = S(D["F1999"], "U.S. domestic package: Next Day Air 938 822 116 14.1% Deferred 783 771 12 1.6 Ground 9,645 9,521 124 1.3 "
         "11,366 11,114 252 2.3", "11,366", "11,114", "252", "2.3")
RT["adv"]["raw"]["1998"] = {"source": F1999, "adv_k": [_a98[1], _a98[0]],
                            "rows": ["Average Daily Package Volume (in thousands): U.S. domestic package: ... 11,366 11,114 252 2.3"]}
RT["adv"]["values"]["1998"] = pct(_a98[1], _a98[0])
for y, f, nth in ((1999, "F2000", 1), (2000, "F2001", 1), (2001, "F2002", 1), (2002, "F2003", 1), (2003, "F2004", 1),
                  (2004, "F2005", 1), (2005, "F2006", 1), (2006, "F2006", 0)):
    (cur, pri), t = adv_table(f, nth)
    RT["adv"]["raw"][str(y)] = {"source": SID[f], "adv_k": [pri, cur], "rows": [t]}
    RT["adv"]["values"][str(y)] = pct(pri, cur)
# each table's year is the one asserted: the FY2000 10-K's second table is 1999 against 1998 (11,907 against 11,366), and so on
assert RT["adv"]["raw"]["1999"]["adv_k"] == [11366, 11907] and RT["adv"]["raw"]["2000"]["adv_k"] == [11907, 12470]
assert RT["adv"]["raw"]["2006"]["adv_k"] == [13218, 13797] and RT["adv"]["raw"]["2005"]["adv_k"] == [12780, 13218]
for y in range(1999, 2006):
    assert RT["adv"]["raw"][str(y)]["adv_k"][0] == RT["adv"]["raw"][str(y - 1)]["adv_k"][1], (y, "a seam in the volume chain")

# ── history: EPS each year from the latest filing that reports it, at the company's figure excluding non-recurring items where a
# filing prints it (the ACN rule) ───────────────────────────────────────────────────────────────────────────────────────────────
adj03 = IT["F2003"]["eps_adj"]
assert adj03 == [2.44, 2.14, 2.12, 2.38, 2.04], adj03
assert IT["F2003"]["eps"] == [2.55, 2.81, 2.10, 2.50, 0.77]
X99 = quote(D["F2003"], "Excludes a $1.442 billion tax assessment charge.")
X00 = quote(D["F2003"], "Excludes (on an after-tax basis) $145 million in investment gains, a $29 million gain on the sale of our UPS "
            "Truck Leasing subsidiary, and a $35 million charge related to an arbitration ruling under our 1997 contract with the "
            "Teamsters.")
X01 = quote(D["F2003"], "Excludes $26 million after-tax charge related to the adoption of FAS 133.")
X02 = quote(D["F2003"], "Excludes (on an after-tax basis) $121 million gain related to change in vacation policy, $65 million "
            "restructuring charge and related expenses, $72 million charge related to the adoption of FAS 142, and $776 million gain "
            "related to the settlement of a previously established tax assessment liability.")
X03 = quote(D["F2003"], "Excludes (on an after-tax basis) the gain on sale of Mail Technologies ($14 million) and Aviation Technologies "
            "($15 million), the gain on redemption of long-term debt ($18 million), the loss on impairment of investments ($37 million), "
            "a reduction of income tax expense due to a lower effective tax rate from improvements in state income taxes ($39 million), "
            "a reduction of income tax expense due to the resolution of various tax contingency matters ($55 million), and a reduction "
            "of income tax expense from a favorable ruling on the tax treatment for jet engine maintenance costs ($22 million).")
# 1997 and 1998: no non-recurring item (the FY2001 and FY2002 10-Ks print the adjusted figure equal to GAAP)
assert IT["F2001"]["eps"][3:] == [1.57, 0.81] and IT["F2001"]["eps_adj"][3:] == [1.57, 0.81]
assert IT["F2002"]["eps"][4] == 1.57 and IT["F2002"]["eps_adj"][4] == 1.57
# the AAPL FY2002 test on 1999 (the only year whose listed items exceed half its income): reported $0.77 is under half the year's
# EPS without the charge, so without a company figure it would be excluded; the company publishes $2.04 (net income $2,325M)
assert IT["F2003"]["eps"][4] * 2 < adj03[4]

# the FY2007 and FY2008 figures excluding the charges, from the releases (the 10-Ks print GAAP only)
REV8K = "0001193125-08-043855"
src("UP11", REV8K, "UPS 8-K: revised 2007 results (Item 2.02; press release of February 29, 2008)",
    "FY2007 adjusted diluted EPS reduced to $4.11 and Q4 2007 to $1.07 (a $65M state income tax benefit removed); the FY2008 guides "
    "unchanged")
_rv = path(REV8K, "EX-99.1__*.rows.txt")
X07 = quote(_rv, "Correcting this error has reduced adjusted diluted earnings per share to $4.11 for the full year, a 6.5% increase over "
            "the prior year.")
X07Q = quote(_rv, "For the 4th quarter, UPS originally reported adjusted diluted earnings per share of $1.13. The revised adjusted diluted "
             "earnings per share are $1.07.")
X07G = quote(_rv, "UPS’s previous estimates for 2008 earnings per share remain unchanged at $0.94-to-$0.98 for the first quarter and "
             "$4.30-to-$4.50 for the full year")
_e07, _ = row(_rv, r"Diluted earnings per share( \(2\))?", r"Year Ended|Twelve Months|Year to Date", r"^As adjusted income data")
assert _e07[:2] == [4.11, 3.86], _e07
_ni07, _ = row(_rv, r"Net income( \(2\))?", r"Year Ended|Twelve Months|Year to Date", r"^As adjusted income data")
_eq07, _ = row(_rv, r"Diluted earnings per share( \(2\))?", None, r"^As adjusted income data")
assert _eq07[:2] == [1.07, 1.04], _eq07

FIRST_EXCL = {}
NORM = ("diluted EPS, each year from the latest filing that reports it, at the company's diluted EPS excluding non-recurring items "
        "where a filing prints it (the ACN rule): 1999 $2.04 without the $1.442 billion tax assessment charge (GAAP $0.77; '" + X99 +
        "'), 2000 $2.38 without the investment gains, the UPS Truck Leasing gain and the arbitration charge (GAAP $2.50), 2001 $2.12 "
        "before the FAS 133 cumulative effect (GAAP $2.10), 2002 $2.14 without the vacation policy gain, the restructuring charge, the "
        "FAS 142 cumulative effect and the tax assessment settlement gain (GAAP $2.81), 2003 $2.44 without the gains on sale, the debt "
        "redemption gain, the investment impairment and three income tax reductions (GAAP $2.55), each from the FY2003 10-K's 'As "
        "Adjusted Net Income Data'; 1997, 1998 and 2004-2006 GAAP (no item listed)")
NORM07 = ("; 2007 $4.11 without the Central States pension withdrawal charge ($6.100 billion), the aircraft impairment, the voluntary "
          "separation charge and the France restructuring charge (GAAP $0.36), from the 8-K of 2008-02-29 ('" + X07 + "')")


def why(f, lead):
    """The 10-K's own words: its overview sentence and the risk factor on cyclical fluctuations (CYCLICAL, the CB rule)."""
    cyc = quote(D[f], "Cyclical and seasonal fluctuations in our operating results due to decreased demand for our services.")
    q = [quote(D[f], lead), cyc]
    return " ".join(f"'{x}'" for x in q) + (f" (the FY{Y6[f]} 10-K's own words: it names cyclical fluctuations in its operating results "
                                            "among the factors that could make results differ, so CYCLICAL, the CB rule)")


def stmt(f, label, anchor, n=3, after=None):
    return row(D[f], label, anchor, after, n=n)


CF = r"^STATEMENTS OF CONSOLIDATED CASH FLOWS$"
SEG = r"^Revenue:$"


def vintage(f, fy, eps, eps_src, rev, rev_src, sh, sh_src, lead, div_q, div_quote, adj=None):
    """A 10-K vintage: the ten fiscal years to the latest one. `adj` gives the latest year's figures excluding the charges (operating
    profit, income before income taxes, net income) and its source, where the company publishes them."""
    it = IT[f]
    rv, op, pt = it["rev"][0], it["oi"][0], it["pti"][0]
    tax, _ = row(D[f], r"Income tax(es| expense)", I6, until=I6_END, n=5)
    cfo, _ = stmt(f, r"Net cash from operating activities", CF)
    cx, _ = stmt(f, r"Capital expenditures", CF)
    rp, _ = stmt(f, r"Purchases of common stock", CF)
    segs = [(n, *row(D[f], lab, I6, until=I6_END, n=5)[0][:2]) for n, lab in (("U.S. Domestic Package", r"U\.S\. Domestic Package"),
                                                                               ("International Package", r"International Package"),
                                                                               ("Supply Chain & Freight", r"Supply Chain & Freight"))]
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    lab = f"FY{fy % 100:02d}"
    if adj:
        aop, apt, ani, asrc = adj
        opm, opm_note = m(aop, rv), (f"{lab} operating profit ${aop:,.0f}M excluding the charges / revenue ${rv:,.0f}M ({asrc}; GAAP "
                                     f"${op:,.0f}M, {m(op, rv):.2f}%)")
        ptm, ptm_note = m(apt, rv), (f"{lab} income before income taxes ${apt:,.0f}M excluding the charges / revenue ${rv:,.0f}M "
                                     f"({asrc}; GAAP ${pt:,.0f}M)")
        trate, tnote = round(1 - ani / apt, 4), (f"{lab} 1 - net income ${ani:,.0f}M / income before income taxes ${apt:,.0f}M, both "
                                                  f"excluding the charges ({asrc})")
    else:
        opm, opm_note = m(op, rv), f"{lab} operating profit ${op:,.0f}M / revenue ${rv:,.0f}M (FY{fy} 10-K, Item 6)"
        ptm, ptm_note = m(pt, rv), f"{lab} income before income taxes ${pt:,.0f}M / revenue ${rv:,.0f}M (FY{fy} 10-K, Item 6)"
        trate, tnote = round(abs(tax[0]) / pt, 4), (f"{lab} income taxes ${abs(tax[0]):,.0f}M / income before income taxes ${pt:,.0f}M "
                                                    f"(FY{fy} 10-K, Item 6)")
    keep = lambda d: {str(y): v for y, v in sorted(d.items()) if fy - 10 < y <= fy}
    return {
        "published": SOURCES[SID[f]]["published"],
        "sources": list(dict.fromkeys([SID[f]] + sorted({*eps_src.values(), *rev_src.values(), *sh_src.values()} - {SID[f]},
                                                        key=lambda s: -int(s[2:])))),
        "company": "United Parcel Service, Inc.", "exchange": "NYSE", "symbol": "UPS",
        "business_line": "U.S. and international package delivery; supply chain and freight (forwarding, logistics and UPS Freight less-than-truckload)",
        "fy_label": lab, "fiscal_year_ends": {str(y): f"{y}-12-31" for y in eps if fy - 10 < y <= fy},
        "eps_normalized": keep(eps), "eps_sources": keep(eps_src), "eps_excluded": {}, "eps_first_excluded": FIRST_EXCL,
        "revenue_usd_b": {k: round(v / 1000, 3) for k, v in keep(rev).items()}, "revenue_sources": keep(rev_src),
        "diluted_shares_m": {k: float(v) for k, v in keep(sh).items()}, "shares_sources": keep(sh_src),
        "shares_note": "diluted weighted-average shares outstanding, class A and class B together, millions (each 10-K's Item 6)",
        "normalization": NORM + (NORM07 if fy >= 2007 else "") + (NORM08 if fy >= 2008 else ""),
        "pe_window_start": LISTING,
        "prev_fy_op_margin": opm, "prev_fy_op_margin_note": opm_note,
        "check_pretax_margin": ptm, "check_pretax_note": ptm_note,
        "tax_rate": trate, "tax_note": tnote,
        "prev_fy_sales_growth": pct1(it["rev"][1], rv),
        "dividend_annual": round(div_q * 4, 2),
        "dividend_note": f"${div_q:.2f} a quarter, ${div_q * 4:.2f} a year: '{div_quote}' (FY{fy} 10-K)",
        "fcf_label": lab, "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": f"net cash from operating activities ${cfo[0]:,.0f}M less capital expenditures ${-cx[0]:,.0f}M (FY{fy} 10-K)",
        "cash_return_text": f"purchases of common stock ${-rp[0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": [[n, round(c / 1000, 3), pct1(p, c)] for n, c, p in segs],
        "groups_basis": f"{lab} segment revenue (FY{fy} 10-K, Item 6)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "CYCLICAL", "kind_text": "A package delivery network whose volumes follow the economy",
        "why": why(f, lead),
    }


# the latest filing that reports each year: Item 6 of the FY(y+4) 10-K at most (five years), the FY2003 10-K's adjusted EPS for
# 1999-2003 (no later filing prints a figure excluding non-recurring items for them)
def latest(y, vfy):
    f = f"F{min(y + 4, vfy)}"
    return f


EPS, EPS_SRC, REV, REV_SRC, SH, SH_SRC = {}, {}, {}, {}, {}, {}
for y in range(1997, 2007):
    f = latest(y, 2006)
    REV[y], REV_SRC[y] = IT[f]["rev"][col(f, y)], SID[f]
    SH[y], SH_SRC[y] = IT[f]["sh"][col(f, y)], SID[f]
    if 1999 <= y <= 2003:
        EPS[y], EPS_SRC[y] = adj03[col("F2003", y)], F2003
    else:
        EPS[y], EPS_SRC[y] = IT[f]["eps"][col(f, y)], SID[f]
assert EPS == {1997: 0.81, 1998: 1.57, 1999: 2.04, 2000: 2.38, 2001: 2.12, 2002: 2.14, 2003: 2.44, 2004: 2.93, 2005: 3.47,
               2006: 3.86}, EPS
NORM08 = ""
V = []
V.append(vintage("F2006", 2006, EPS, EPS_SRC, REV, REV_SRC, SH, SH_SRC,
                 "United Parcel Service, Inc. (“UPS”) is the world’s largest package delivery company and a global leader in supply "
                 "chain management.", 0.42,
                 quote(D["F2006"], "On February 8, 2007, our Board declared a dividend of $0.42 per share, which is payable on March 6, "
                       "2007 to shareowners of record on February 20, 2007.")))
# FY2007 10-K: 2003-2007 from its Item 6; 2007 at the company's $4.11 (the 8-K of 2008-02-29, accepted 12 minutes before the 10-K)
assert IT["F2007"]["eps"][0] == 0.36 and IT["F2007"]["oi"][0] == 578
for y in range(2003, 2008):
    REV[y], REV_SRC[y], SH[y], SH_SRC[y] = IT["F2007"]["rev"][col("F2007", y)], F2007, IT["F2007"]["sh"][col("F2007", y)], F2007
    if y >= 2004:
        EPS[y], EPS_SRC[y] = IT["F2007"]["eps"][col("F2007", y)], F2007
EPS[2007], EPS_SRC[2007] = _e07[0], "UP11"
# the Q4 2007 release's figures excluding the charges (the revision changed only net income and EPS): operating profit and income
# before income taxes for the year
Q407 = "0000950144-08-000579"
_q407 = path(Q407, "EX-99.1__*.rows.txt")
_aop07, _ = row(_q407, r"Total operating profit", r"Selected Financial Data — Year to Date", r"^As adjusted income data")
_apt07, _ = row(_q407, r"Income before income taxes( \(1\))?", r"Selected Financial Data — Year to Date", r"^As adjusted income data")
assert (_aop07[0], _apt07[0], _ni07[0]) == (7013, 6866, 4369)
V.append(vintage("F2007", 2007, EPS, EPS_SRC, REV, REV_SRC, SH, SH_SRC,
                 "United Parcel Service, Inc. (“UPS”) is the world’s largest package delivery company, a leader in the U.S. "
                 "less-than-truckload industry, and a global leader in supply chain management.", 0.45,
                 quote(D["F2007"], "On January 31, 2008, our Board declared a dividend of $0.45 per share, which is payable on March 4, "
                       "2008 to shareowners of record on February 11, 2008."),
                 adj=(_aop07[0], _apt07[0], _ni07[0], "the Q4 2007 release and the 8-K of 2008-02-29")))
# FY2008 10-K: 2004-2008 from its Item 6; 2008 at the company's $3.50 (the Q4 2008 release)
Q408 = "0000950144-09-000645"
_q408 = path(Q408, "EX-99.1__*.rows.txt")
X08 = quote(_q408, "For the full year, UPS posted adjusted operating profit of $6.0 billion and adjusted diluted earnings per share of "
            "$3.50, within the range the company provided mid-year.")
_e08, _ = row(_q408, r"Diluted earnings per share( \(2\))?", r"Selected Financial Data — Year to Date", r"^As adjusted income data")
_aop08, _ = row(_q408, r"Total operating profit", r"Selected Financial Data — Year to Date", r"^As adjusted income data")
_apt08, _ = row(_q408, r"Income before income taxes( \(1\))?", r"Selected Financial Data — Year to Date", r"^As adjusted income data")
_ani08, _ = row(_q408, r"Net income( \(2\))?", r"Selected Financial Data — Year to Date", r"^As adjusted income data")
assert (_e08[0], _aop08[0], _apt08[0], _ani08[0]) == (3.50, 5957, 5590, 3578)
assert IT["F2008"]["eps"][0] == 2.94
NORM08 = ("; 2008 $3.50 without the $548 million UPS Freight goodwill impairment and the $27 million intangible impairment (GAAP "
          "$2.94), from the Q4 2008 release ('" + X08 + "')")
for y in range(2004, 2009):
    REV[y], REV_SRC[y], SH[y], SH_SRC[y] = IT["F2008"]["rev"][col("F2008", y)], F2008, IT["F2008"]["sh"][col("F2008", y)], F2008
    if y <= 2006:
        EPS[y], EPS_SRC[y] = IT["F2008"]["eps"][col("F2008", y)], F2008
EPS[2008], EPS_SRC[2008] = _e08[0], "UP18"
V.append(vintage("F2008", 2008, EPS, EPS_SRC, REV, REV_SRC, SH, SH_SRC,
                 "United Parcel Service, Inc. (“UPS”) is the world’s largest package delivery company, a leader in the U.S. "
                 "less-than-truckload industry, and a global leader in supply chain management.", 0.45,
                 quote(D["F2008"], "On February 11, 2009, our Board declared a dividend of $0.45 per share, which is payable on March 10, "
                       "2009 to shareowners of record on February 23, 2009."),
                 adj=(_aop08[0], _apt08[0], _ani08[0], "the Q4 2008 release")))
for v in V:
    assert len(v["eps_normalized"]) == 10
    assert v["eps_normalized"]["1999"] == 2.04 or min(v["eps_normalized"]) > "1999"

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), the quarter's own table, each figure against the year-ago
# quarter as the release shows it; operating profit, International Package operating profit, income before income taxes and diluted
# EPS from the release's 'As adjusted income data' rows where the quarter's table prints them (the ACN rule), else as reported ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January or early February)",
        4: "Q1 print (late April)"}
QN = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def finish(d, t_cash=None):
    r = d["raw"]
    mg = lambda x, rv: round(x / rv * 100 + 0.0, 2)
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    adj = d.pop("_adj")
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": pct1(r["rev_prior_m"], r["rev_m"]),
              "adv_pct": pct1(r["adv_prior_k"], r["adv_k"]), "intl_pct": g1(r["intl_prior_m"], r["intl_m"]),
              "opm": mg(r["oi_m"], r["rev_m"]), "opm_bp": round((mg(r["oi_m"], r["rev_m"]) - mg(r["oi_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]),
              "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"revenue ${r['rev_m']:,.0f}M vs ${r['rev_prior_m']:,.0f}M a year earlier",
              "adv_note": f"U.S. Domestic Package average daily volume {r['adv_k']:,.0f}K vs {r['adv_prior_k']:,.0f}K",
              "intl_note": f"International Package operating profit ${r['intl_m']:,.0f}M vs ${r['intl_prior_m']:,.0f}M" + adj.get("intl", ""),
              "margin_note": (f"operating profit ${r['oi_m']:,.0f}M, income before income taxes ${r['pti_m']:,.0f}M" + adj.get("margin", "")),
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])}" + adj.get("eps", ""),
              "next_print": NEXT[d["q"]], "source_title": SOURCES[d["source"]]["title"]})
    PR.append(d)


def prt(sid, acc, quarter, fy, q, release):
    p = path(acc, "EX-99.1__*.rows.txt")
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"UPS {quarter} results (8-K exhibit 99.1, the press release of {release})",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": f"{quarter}: revenue, U.S. Domestic Package average daily volume, International Package operating profit, "
                                "operating profit, income before income taxes, diluted EPS and diluted shares"}
    qa, qz = rf"^Selected Financial Data — {QN[q]} Quarter", rf"^Selected Operating Data — {QN[q]} Quarter"
    oa, oz = qz, r"^Average Revenue Per Piece"
    rv, t_rv = row(p, r"Total revenue", qa, until=qz)
    intl, t_i = row(p, r"International Package", qa, r"^Operating profit", until=qz)
    oi, t_oi = row(p, r"Total operating profit( \(loss\))?", qa, until=qz)
    pti, t_pt = row(p, r"Income( \(loss\))? before income taxes", qa, until=qz)
    eps, t_e = row(p, r"Diluted earnings( \(loss\))? per share", qa, until=qz)
    sh, t_s = row(p, r"Diluted", qa, r"^Weighted-average shares outstanding", until=qz)
    adv, t_a = row(p, r"Total U\.S\. Domestic Package", oa, r"^Average Daily Package Volume", until=oz)
    rows = {"revenue": t_rv, "intl": t_i, "operating_profit": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "adv": t_a}
    adj = {}
    if has(p, r"^As adjusted income data", qa, qz):        # the company's figures excluding the listed charges, both years
        intl_a, t_ia = row(p, r"International Package( \(1\))?", qa, r"^As adjusted income data", until=qz)
        oi_a, t_oa = row(p, r"Total operating profit", qa, r"^As adjusted income data", until=qz)
        pti_a, t_pa = row(p, r"Income before income taxes( \(1\))?", qa, r"^As adjusted income data", until=qz)
        eps_a, t_ea = row(p, r"Diluted earnings per share( \(2\))?", qa, r"^As adjusted income data", until=qz)
        rows.update(intl_adjusted=t_ia, operating_profit_adjusted=t_oa, pretax_adjusted=t_pa, eps_adjusted=t_ea)
        fm = lambda x: f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"
        if intl_a[:2] != intl[:2]:
            adj["intl"] = f" as adjusted (reported {fm(intl[0])} vs {fm(intl[1])})"
        adj["margin"] = f" as adjusted (reported {fm(oi[0])} and {fm(pti[0])}; a year earlier {fm(oi[1])} and {fm(pti[1])})"
        adj["eps"] = f" as adjusted (reported ${eps[0]:.2f} vs ${eps[1]:.2f})".replace("$-", "$(").replace("$(", "$(")
        if eps[0] < 0 or eps[1] < 0:
            f2 = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
            adj["eps"] = f" as adjusted (reported {f2(eps[0])} vs {f2(eps[1])})"
        intl, oi, pti, eps = intl_a, oi_a, pti_a, eps_a
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "adv_k": adv[0], "adv_prior_k": adv[1], "intl_m": intl[0], "intl_prior_m": intl[1],
                 "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1],
                 "dil_sh_m": sh[0]},
         "rows": rows, "_adj": adj}
    return d, p


# Q3 2007: no earnings release was filed (the company's October 2007 release is not on EDGAR), so the print is the Q3 2007 10-Q, as
# reported (it prints no figure excluding the France restructuring charge)
def prt_10q(sid, acc, quarter, fy, q):
    p = path(acc, "10-Q__*.rows.txt")
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"UPS {quarter} 10-Q", "url":
                    f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": f"{quarter}: revenue, U.S. Domestic Package average daily volume, International Package operating profit, "
                                "operating profit, income before income taxes, diluted EPS and diluted shares (no earnings release for the "
                                "quarter was filed)"}
    sa = r"(?i)^Segment information for the three and nine months"
    rv, t_rv = row(p, r"Consolidated", sa, r"^Revenue:", n=4)
    intl, t_i = row(p, r"International Package", sa, r"^Operating Profit", n=4)
    oi, t_oi = row(p, r"Consolidated", sa, r"^Operating Profit", n=4)
    pti, t_pt = row(p, r"Income Before Income Taxes", None, n=4)
    eps, t_e = row(p, r"Diluted Earnings Per Share", None, n=4)
    sh, t_s = row(p, r"Denominator for diluted earnings per share", None, n=4)
    adv, t_a = row(p, r"Total U\.S\. Domestic Package", r"^Average Daily Package Volume", n=4)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": "the 10-Q", "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "adv_k": adv[0], "adv_prior_k": adv[1], "intl_m": intl[0], "intl_prior_m": intl[1],
                 "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": eps[0], "eps_q_prior": eps[1],
                 "dil_sh_m": sh[0]},
         "rows": {"revenue": t_rv, "intl": t_i, "operating_profit": t_oi, "pretax": t_pt, "eps": t_e, "shares": t_s, "adv": t_a},
         "_adj": {"margin": " (as reported: the 10-Q prints no figure excluding the $46 million France restructuring charge)"}}
    return d, p


def fy_actual(p, q4, fy, eps, note):
    """A Q4 release's full year, which extends the history from the release until the 10-K vintage (the NEM 2022-2026 encoding)."""
    ya = r"^Selected Financial Data — Year to Date"
    rv, _ = row(p, r"Total revenue", ya)
    sh, _ = row(p, r"Diluted", ya, r"(?i)^Weighted average shares outstanding")
    aop, _ = row(p, r"Total operating profit", ya, r"^As adjusted income data")
    apt, _ = row(p, r"Income before income taxes( \(1\))?", ya, r"^As adjusted income data")
    ani, _ = row(p, r"Net income( \(2\))?", ya, r"^As adjusted income data")
    aeps, _ = row(p, r"Diluted earnings per share( \(2\))?", ya, r"^As adjusted income data")
    assert aeps[0] == eps, (fy, aeps, eps)
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    q4["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps": eps, "revenue_usd_b": round(rv[0] / 1000, 3),
                       "diluted_shares_m": float(sh[0]), "sales_growth": pct1(rv[1], rv[0]),
                       "margin": m(aop[0], rv[0]),
                       "margin_note": (f"FY{fy % 100:02d} operating profit ${aop[0]:,.0f}M excluding the charges / revenue ${rv[0]:,.0f}M "
                                       f"({q4['source']}, the Q4 {fy} release)"),
                       "pretax_margin": m(apt[0], rv[0]),
                       "pretax_note": (f"FY{fy % 100:02d} income before income taxes ${apt[0]:,.0f}M excluding the charges / revenue "
                                       f"${rv[0]:,.0f}M ({q4['source']})"),
                       "tax_rate": round(1 - ani[0] / apt[0], 4),
                       "tax_note": (f"FY{fy % 100:02d} 1 - net income ${ani[0]:,.0f}M / income before income taxes ${apt[0]:,.0f}M, both "
                                    f"excluding the charges ({q4['source']})"),
                       "note": note}


d, p = prt("UP12", "0000950144-07-006888", "Q2 2007", 2007, 2, "July 24, 2007")
finish(d)
d, p = prt_10q("UP13", "0001193125-07-241822", "Q3 2007", 2007, 3)
finish(d)
d, p = prt("UP14", Q407, "Q4 2007", 2007, 4, "January 30, 2008")
fy_actual(p, d, 2007, 4.17, "the company's adjusted diluted EPS $4.17 excluding the Central States pension withdrawal charge, the "
          "aircraft impairment, the voluntary separation charge and the France restructuring charge (GAAP $0.42), until the 10-K")
# the 8-K of 2008-02-29 revises the quarter's adjusted EPS (the JPM and SCHW 'restated' encoding): from its date the print shows $1.07
d["restated"] = [{"published": SOURCES["UP11"]["published"], "source": "UP11", "eps_q": _eq07[0], "eps_q_prior": _eq07[1],
                  "note": X07Q, "fy_eps": _e07[0]}]
finish(d)
d, p = prt("UP15", "0000950144-08-003141", "Q1 2008", 2008, 1, "April 23, 2008")
finish(d)
d, p = prt("UP16", "0000950144-08-005682", "Q2 2008", 2008, 2, "July 22, 2008")
finish(d)
d, p = prt("UP17", "0000950144-08-007785", "Q3 2008", 2008, 3, "October 23, 2008")
finish(d)
d, p = prt("UP18", Q408, "Q4 2008", 2008, 4, "February 3, 2009")
fy_actual(p, d, 2008, 3.50, "the company's adjusted diluted EPS $3.50 excluding the $548 million UPS Freight goodwill impairment and the "
          "$27 million intangible impairment (GAAP $2.94), until the 10-K")
finish(d)
d, p = prt("UP19", "0000950144-09-003554", "Q1 2009", 2009, 1, "April 23, 2009")
finish(d)
d, p = prt("UP20", "0000950123-09-024734", "Q2 2009", 2009, 2, "July 23, 2009")
finish(d)
d, p = prt("UP21", "0000950123-09-052241", "Q3 2009", 2009, 3, "October 22, 2009")
finish(d)
# the Q4 2007 print's year-ago quarter and EPS as the release shows them
assert next(p for p in PR if p["quarter"] == "Q4 2007")["raw"]["eps_q"] == 1.13
# a weekly date falls between each Q4 print and its 10-K, so each Q4 print carries its full year (fy_actual)
for q, f in (("Q4 2007", "F2007"), ("Q4 2008", "F2008")):
    p = next(x for x in PR if x["quarter"] == q)
    assert p["published"] < SOURCES[SID[f]]["published"], q
    assert p.get("fy_actual"), q

# ── EPS guides: UPS's diluted EPS guidance for the fiscal year (the releases; the figures exclude the charges the company lists, as
# its adjusted EPS does); current-FY EPS is the latest range's midpoint; a reaffirmation in words keeps the last range ──
EG = []


def eguide(fy, sid, acc, doc, s, lo=None, hi=None, title=None, words=False):
    day, when = pub(acc)
    if sid not in SOURCES:
        SOURCES[sid] = {"published": day, "filed": when, "title": title,
                        "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                        "supports": f"the FY{fy} EPS guide"}
    cands = sorted(glob.glob(os.path.join(SP, "*", acc, "EX-99*.rows.txt")))
    hits = [c for c in cands if re.sub(r"\s+", " ", s) in text(c)[0]]
    assert hits, (doc, s[:80])
    qt = quote(hits[0], s)
    g = {"fy": fy, "published": day, "source": sid, "doc": doc, "quote": qt}
    if words:
        g["words"] = True
    else:
        assert f"{lo:.2f}" in qt and f"{hi:.2f}" in qt, (doc, lo, hi)
        g["eps_guide"] = [lo, hi]
    EG.append(g)


eguide(2007, "UP22", "0000950144-07-000786", "Q4 2006 release", "Davis said he anticipates diluted earnings per share for the full "
       "year 2007 to increase 6-to-10%, or within a range of $4.10 to $4.25, compared to the $3.86 reported in 2006.", 4.10, 4.25,
       title="UPS Q4 2006 results (8-K exhibit 99.1, the press release of January 30, 2007)")
eguide(2007, "UP23", "0000950144-07-003818", "Q1 2007 release", "He also reaffirmed the company's annual target of a 6-to-10 percent "
       "increase in adjusted diluted earnings per share.", title="UPS Q1 2007 results (8-K exhibit 99.1, the press release of April 25, "
       "2007)", words=True)
eguide(2007, "UP12", "0000950144-07-006888", "Q2 2007 release", "Davis also reaffirmed the company’s annual target of a 6-to-10 percent "
       "increase in adjusted diluted earnings per share.", words=True)
eguide(2008, "UP14", Q407, "Q4 2007 release", "For the full year, we expect earnings per share to be between $4.30 and $4.50.", 4.30, 4.50)
eguide(2008, "UP11", REV8K, "8-K of 2008-02-29", X07G, words=True)
eguide(2008, "UP15", "0000950144-08-003141", "Q1 2008 release", "Therefore, we are reducing our 2008 earnings expectations to a range "
       "of $3.90 to $4.20 per diluted share.", 3.90, 4.20)
eguide(2008, "UP16", "0000950144-08-005682", "Q2 2008 release", "Therefore, we are providing earnings-per-share guidance for 2008 within "
       "a range of $3.50 to $3.70.", 3.50, 3.70)
eguide(2008, "UP17", "0000950144-08-007785", "Q3 2008 release", "But we still expect 2008 earnings per share should be toward the lower "
       "end of the $3.50-to-$3.70 range that we provided mid-year.", words=True)
EG.sort(key=lambda g: (g["published"], g["fy"]))
# the Q4 2008 release guides the first quarter only, and each 2009 release only the next quarter: no fiscal-year EPS guide for 2009,
# so FY08's $3.50 stands (the rollover rule); the quarter guides and the two quarter-guide 8-Ks of 2008 are display only
Q_ONLY = [quote(_q408, "Therefore, UPS will provide guidance only for the first quarter, which is earnings per share within a range of "
                "$0.52 and $0.68."),
          quote(path("0000950144-08-002698", "EX-99.1__*.rows.txt"), "UPS (NYSE: UPS) today announced it had lowered its first quarter "
                "earnings expectations to $0.86 or $0.87 per diluted share from a previously anticipated range of $0.94-to-0.98."),
          quote(path("0000950144-08-005038", "EX-99.1__*.rows.txt"), "UPS (NYSE:UPS) today announced it expects earnings per diluted "
                "share for the second quarter within a range of $0.83-to-$0.88 compared to the $0.97-to $1.04 per share the company "
                "originally anticipated.")]
for acc in ("0000950144-09-003554", "0000950123-09-024734", "0000950123-09-052241"):
    lo = text(path(acc, "EX-99.1__*.rows.txt"))[0]
    assert "for the full year" not in lo.lower() and "2009 earnings" not in lo.lower(), acc

# ── the listing (display): the class B common stock, NYSE: UPS, on every date ──
LST = [{"symbol": "UPS", "exchange": "NYSE", "published": SOURCES["UP12"]["published"], "effective": LISTING, "source": "UP12",
        "note": quote(path("0000950144-07-006888", "EX-99.1__*.rows.txt"), "UPS (NYSE:UPS)") + " (the class B common stock; the class "
        "A shares are not listed)"}]


def rule_t_thresholds(k):
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst + (worst - med)), r(worst), r(med), r(best))))


for k in RT:
    RT[k]["thresholds"] = rule_t_thresholds(k)
facts = {
    "_doc": "Point-in-time fact sheet for UPS retrospectives (retro/build_ups.py): United Parcel Service, Inc. (NYSE: UPS, the class B "
            "common stock). Generated by retro/generators/ups/gen_ups.py from the filings; every value carries a source and its "
            "publication date (the acceptance-time rule). Read retro/README.md, 'UPS', before editing.",
    "ticker": "UPS", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))), "history_vintages": V, "prints": PR,
    "guides": [], "eps_guides": EG, "quarter_guides_display": Q_ONLY, "dividends": [], "events": [], "company_names": [],
    "listings": LST, "rule_t": RT,
    "price_basis": ("Yahoo UPS: the class B common stock from its 1999-11-10 listing; no split or distribution in the series, so Yahoo's "
                    "close is the close as traded"),
}
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "UPS.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ups.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PR)} prints, {len(EG)} EPS guides, {len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for k in RT:
    print(k, RT[k]["values"], RT[k]["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["adv_pct"], p["intl_pct"], p["opm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"])
for v in V:
    print(v["published"], v["eps_normalized"])
