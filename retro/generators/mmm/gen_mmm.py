#!/usr/bin/env python3
"""Generate retro/facts/MMM.json (2008-2009) from 3M Company's own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (the FY2003 10-K on, and every release) from its labelled row of a
named table (the row text is kept in the fact and written to the verbatim checklist); in the plain-text filings (the FY1997-FY2002
10-Ks) it is typed once with the snippet of the filing that holds it, and the script asserts the snippet is there (whitespace, table
rules, '|' and '$' flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate, margin, change and
rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the
verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside
the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 66740 <dir>
    python3 retro/tools/edgar.py fetch 66740 <dir> --from 1998-01-01 --to 2010-02-28 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 66740 <dir> --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q

    python3 -I retro/generators/mmm/gen_mmm.py --filings <dir> [--out retro/facts/MMM.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mmm.json

(The fetch reaches 2010-02-28 only so the listing is complete; nothing accepted after 2009-12-31 is read.)
"""
import argparse
import datetime as dt
import glob
import json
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
CIK = 66740
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MMM")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    s = re.sub(r"</?(S|C|TABLE|CAPTION|PAGE|FN|F\d)>", " ", s)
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
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").rstrip("*").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


def S(p, snippet, *toks):
    """The snippet is in the plain-text filing p (flattened), and the typed figures are consecutive numbers in it; returns them."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    words = f.split()
    n = len(toks)
    assert any(words[i:i + n] == list(toks) for i in range(len(words) - n + 1)), (snippet[:100], toks)
    return [num(t) for t in toks]


def cells(line):
    """A converted row's cells, with the converter's split negative cells ('(6.0 | )%') joined back."""
    line = re.sub(r"\(([\d.,]+) \| \)%?", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)?\)?%?$|^[—–-]%?$")


def row(p, label, anchor=None, after=None, n=None, nth=1):
    """The nth row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the checklist."""
    lines = text(p)[2]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    seen = 0
    for k in range(i, len(lines)):
        cs = cells(lines[k])
        if re.fullmatch(label, cs[0]) and len(cs) > 1 and all(NUMCELL.match(c) for c in cs[1:] if c):
            vals = [num(c) for c in cs[1:] if c]
            if n is None or len(vals) == n:
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after, nth))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day;
    a time of exactly 00:00 ET (EDGAR gives the date only) counts as before the open."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
    if (t.hour, t.minute) == (0, 0) or r[1].endswith("T05:00:00.000Z"):
        when = f"filed {r[0]} (EDGAR gives the filing date only; counted as before the open)"
        day = r[0]
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    elif (t.hour, t.minute) < (16, 0):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)

# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TK = {  # the 10-Ks: id, accession, converted file pattern
    1997: ("MM1", "0000066740-98-000002", "10-K__1"), 1998: ("MM2", "0000066740-99-000002", "10-K__1"),
    1999: ("MM3", "0000066740-00-000005", "10-K__1"), 2000: ("MM4", "0000066740-01-000003", "10-K405__0001.txt"),
    2001: ("MM5", "0000066740-02-000006", "10-K405__q40110kprimary6.txt"), 2002: ("MM6", "0000066740-03-000005", "10-K__q410kbodyv1.txt"),
    2003: ("MM7", "0000897101-04-000425", "10-K__mmm041053s1_10k.rows.txt"), 2004: ("MM8", "0001104659-05-008057", "10-K__a05-3853_110k.rows.txt"),
    2005: ("MM9", "0001104659-06-010894", "10-K__a06-1861_110k.rows.txt"), 2006: ("MM10", "0001104659-07-013613", "10-K__a07-5153_110k.rows.txt"),
    2007: ("MM11", "0001104659-08-011226", "10-K__a08-2453_110k.rows.txt"), 2008: ("MM12", "0001104659-09-009669", "10-K__a09-1282_110k.rows.txt"),
}
TK_SUPPORTS = {
    1997: "rule T: 1997's sales change components (volume, price, translation)",
    1998: "rule T: 1998's sales change components; the operating margin of 1996-1998 (1998 excluding the restructuring charge)",
    1999: "rule T: 1999's components and the operating margin of 1997-1999 excluding non-recurring items; 1997 and 1998 EPS excluding "
          "the 1997 gain and the 1998 restructuring charge; 1997 diluted shares",
    2000: "rule T: 1996-2000 net sales, 1999's components and the operating margin of 1998-2000 excluding non-recurring items; 1996 "
          "diluted EPS; 1998 diluted shares",
    2001: "rule T: 1997-2001 net sales, 2000's components and the operating margin excluding non-recurring items; 1999-2001 EPS "
          "excluding non-recurring items; 1999 diluted shares",
    2002: "rule T: 1998-2002 net sales, 2001's components and the operating margin of 2000-2002 excluding non-recurring items; 2000 "
          "diluted shares",
    2003: "rule T: 1999-2003 net sales, 2002's components; 2001 diluted shares",
    2004: "rule T: 2000-2004 net sales, 2003's components and the operating margin of 2002-2004; 2002 diluted shares; the 2003 "
          "two-for-one split",
    2005: "rule T: 2001-2005 net sales, 2004's components and the operating margin of 2003-2005; 2003 diluted shares",
    2006: "history vintage FY2006; rule T: 2002-2006 net sales, 2005's and 2006's components and the 2004-2006 operating margin",
    2007: "history vintage FY2007",
    2008: "history vintage FY2008",
}
D, SID = {}, {}
for y, (sid, acc, pat) in TK.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"3M Company FY{y} {ROWS[acc][2]}", TK_SUPPORTS[y])
REL = {  # the earnings releases (8-K Item 2.02, exhibit 99)
    "Q4 2006": ("MM13", "0001104659-07-005584"), "Q1 2007": ("MM14", "0001104659-07-031630"), "Q2 2007": ("MM15", "0001104659-07-056324"),
    "Q3 2007": ("MM16", "0001104659-07-075759"), "Q4 2007": ("MM17", "0001104659-08-005272"), "Q1 2008": ("MM18", "0001104659-08-026306"),
    "Q2 2008": ("MM19", "0001104659-08-047313"), "Q3 2008": ("MM20", "0001104659-08-064923"), "Q4 2008": ("MM21", "0001104659-09-004822"),
    "Q1 2009": ("MM22", "0001104659-09-025943"), "Q2 2009": ("MM23", "0001104659-09-044380"), "Q3 2009": ("MM24", "0001104659-09-059869"),
}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"3M {q} earnings release (8-K Item 2.02, exhibit 99)",
        f"the {q} print: the statement of income, the reconciliation of the company's figures excluding special items, the sales "
        "change analysis, the outlook")
RECAST = {  # 8-Ks that update a 10-K (Item 8.01, exhibit 99): each a vintage of its own (the MSFT recast rule)
    2006: ("MM25", "0001104659-07-042950"), 2007: ("MM26", "0001104659-08-034260"), 2008: ("MM27", "0001104659-09-031954")}
RC = {}
for y, (sid, acc) in RECAST.items():
    RC[y] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"3M 8-K updating the FY{y} 10-K (Item 8.01, exhibit 99: the annual report recast)",
        {2006: "history vintage FY2006 recast: the 2007 segment realignment (segment sales only change)",
         2007: "history vintage FY2007 recast: the 2008 segment realignment (segment sales only change)",
         2008: "history vintage FY2008 recast: SFAS No. 160 and FSP No. APB 14-1 (2004-2005 EPS restated), the 2009 segments with dual "
               "credit"}[y])
OUT8K = {"2008-12-08": ("MM28", "0001104659-08-075244"), "2009-12-08": ("MM29", "0001104659-09-068936")}
OP = {}
for d, (sid, acc) in OUT8K.items():
    OP[d] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"3M 8-K of {d} (Item 2.02, exhibit 99: the outlook announced for the institutional investor meeting)",
        "an EPS guide in numbers and words")

# the 8-Ks that add nothing (read by their items and exhibits; none states a guided number): the XBRL voluntary-program exhibits
# (2007-05-16, 2007-07-02, 2007-09-19, 2007-11-20, 2008-09-05, 2008-09-15, 2008-09-16, 2008-12-22), the segment reclassification
# supplements (2007-04-20, 2008-03-04, 2009-04-09: prior periods recast for the realigned segments, no guide), the Q3 2008 release's
# typographical correction (8-K/A of 2008-10-21) and its re-filing without non-GAAP measures for a debt offering (8-K of 2008-10-28),
# the Q3 2009 re-filing of 2009-10-26 (the same), the derivative settlement (2009-07-07), the registration rights agreement
# (2009-08-04), the officers, plans, by-laws and credit agreement 8-Ks
quote(path("0001104659-08-064981", "8-K_A*.rows.txt"), "The sole purpose of this Current Report is to correct a typographical error")
quote(path("0001104659-08-066179", "8-K__*.rows.txt"), "based upon our earnings press release dated October 21, 2008 but excluding "
      "non-GAAP measures contained therein")

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04): each annual change from the latest filing published by
# then that tabulates both years, as tabulated; the company's operating margin excluding non-recurring or special items where a
# filing prints both years so (the ACN rule, as for the history's EPS), as reported otherwise; seams in, as published ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("lc", 1), ("eps", 1), ("sales", 1), ("op_margin", 10), ("price", 1))}


def rt(k, y, f, value, raw):
    RT[k]["values"][str(y)] = value
    RT[k]["raw"][str(y)] = {"source": SID[f], **raw}


# local-currency sales growth (the sales change less translation, i.e. volume and price, acquisitions and divestitures in where the
# table does not separate them) and the price contribution, worldwide, from each year's latest components table
comp = {}
_v = S(D[1998], "Volume 0% 4% 2% 9% 13% 11%", "9%", "13%", "11%")
_p = S(D[1998], "Price 0 2 1 0 (1) 0", "0", "(1)", "0")
_t = S(D[1998], "Translation - (6) (3) - (9) (5)", "-", "(9)", "(5)")
_s = S(D[1998], "Total 0% 0% 0% 9% 3% 6%", "9%", "3%", "6%")
comp[1997] = (1998, _s[2], _t[2], _p[2], "Components of Sales Change 1998 1997 (worldwide): Volume 11%, Price 0, Translation (5), Total 6%")
_p = S(D[1999], "Price (1) 1 0 0 2 1", "0", "2", "1")
_t = S(D[1999], "Translation - (3) (1) - (6) (3)", "-", "(6)", "(3)")
_s = S(D[1999], "Total 3% 5% 4% 0% 0% 0%", "0%", "0%", "0%")
comp[1998] = (1999, _s[2], _t[2], _p[2], "Components of Sales Change 1999 1998 (worldwide): Price 1, Translation (3), Total 0%")
_p = S(D[2000], "Price (1) (2) (1.5) (1) 1 0", "(1)", "1", "0")
_t = S(D[2000], "Translation - (5) (2.5) - (3) (1)", "-", "(3)", "(1)")
_s = S(D[2000], "Total 4% 8% 6% 3% 5% 4%", "3%", "5%", "4%")
comp[1999] = (2000, _s[2], _t[2], _p[2], "Components of Sales Change 2000 1999 (worldwide): Price 0, Translation (1), Total 4%")
_p = S(D[2001], "Price .7 .1 .3 (1.0) (2.0) (1.5)", "(1.0)", "(2.0)", "(1.5)")
_t = S(D[2001], "Translation - (6.2) (3.3) - (5.0) (2.5)", "-", "(5.0)", "(2.5)")
_s = S(D[2001], "Total (4.0)% (3.8)% (3.9)% 4.0% 8.0% 6.0%", "4.0%", "8.0%", "6.0%")
comp[2000] = (2001, _s[2], _t[2], _p[2], "Components of Sales Change 2001 2000 (worldwide): Price (1.5), Translation (2.5), Total 6.0%")
_p = S(D[2002], "Price 0.2 (0.1) 0.5 0.3 0.7 0.1", "0.3", "0.7", "0.1")
_t = S(D[2002], "Translation 0.1 -- 0.3 (3.3) -- (6.2)", "(3.3)", "--", "(6.2)")
_s = S(D[2002], "Total 1.7% (1.3)% 4.4% (3.9) (4.0) (3.8)%", "(3.9)", "(4.0)", "(3.8)%")
comp[2001] = (2002, _s[0], _t[0], _p[0], "Components of Net Sales Change 2002 2001 (worldwide): Price 0.3, Translation (3.3), Total (3.9)")
for y, f in ((2002, 2003), (2003, 2004), (2004, 2005), (2005, 2006), (2006, 2006)):
    anchor = r"^Components of net sales change"
    col = 3 if y == f - 1 else 0                   # the table's worldwide column of the earlier year, else of the year itself
    pr, tp = row(D[f], r"Price", anchor)
    tr, tt = row(D[f], r"Translation", anchor)
    to, ts = row(D[f], r"Total", anchor)
    if f == 2003:                                  # the FY2003 table: 2003 W.W., U.S., Intl., 2002 W.W., U.S., Intl.
        col = 3
    comp[y] = (f, to[col], tr[col], pr[col], "; ".join([tp, tt, ts]))
for y, (f, tot, tra, pri, rows_) in sorted(comp.items()):
    rt("lc", y, f, round(tot - tra + 0.0, 2), {"total_pct": tot, "translation_pct": tra, "rows": rows_})
    rt("price", y, f, pri, {"price_pct": pri, "rows": rows_})
assert [RT["lc"]["values"][str(y)] for y in range(1997, 2007)] == [11.0, 3.0, 5.0, 8.5, -0.6, 1.6, 6.4, 6.0, 5.1, 7.7], RT["lc"]
# net sales: each pair from the latest Selected Financial Data that tabulates both years
ns = {}
ns[(1996, 1997)] = (2000, S(D[2000], "Net sales........................ $16,724 $15,748 $15,094 $15,133 $14,295", "16,724", "15,748",
                                 "15,094", "15,133", "14,295"), (4, 3))
ns[(1997, 1998)] = (2001, S(D[2001], "Net sales........................... $16,079 $16,724 $15,748 $15,094 $15,133", "16,079",
                                 "16,724", "15,748", "15,094", "15,133"), (4, 3))
ns[(1998, 1999)] = (2002, S(D[2002], "Net sales........................... $16,332 $16,054 $16,699 $15,723 $15,094", "16,332",
                                 "16,054", "16,699", "15,723", "15,094"), (4, 3))
for (a, b), f in (((1999, 2000), 2003), ((2000, 2001), 2004), ((2001, 2002), 2005), ((2002, 2003), 2006), ((2003, 2004), 2006),
                  ((2004, 2005), 2006), ((2005, 2006), 2006)):
    v, t = row(D[f], r"Net sales", r"Selected Financial Data\.")
    ns[(a, b)] = (f, v, (f - a, f - b), t)
for (a, b), x in sorted(ns.items()):
    f, v, (ia, ib) = x[0], x[1], x[2]
    rows_ = x[3] if len(x) > 3 else "Item 6. Selected Financial Data: Net sales " + " ".join(f"{z:,.0f}" for z in v)
    rt("sales", b, f, pct2(v[ia], v[ib]), {"net_sales_m": [v[ia], v[ib]], "rows": rows_})
# the operating margin (percent of sales), the company's figures excluding non-recurring or special items where a filing prints
# both years so: 1996-1998 (FY1998 10-K, 1998 excluding the restructuring charge), 1997-1999 (FY1999 10-K), 1998-2000 (FY2000 10-K),
# 1999-2001 (FY2001 10-K), 2000-2002 (FY2002 10-K's table excluding non-recurring items); 2002-2005 as reported (no filing prints
# 2003 without the LePage's charge); 2006 from the Q4 2006 release's operating income excluding special items
om = {}
_m = S(D[1998], "Operating income 16.9* 17.7 17.5", "16.9*", "17.7", "17.5")
om[1997] = (1998, 17.5, 17.7, "(Percent of sales) 1998 1997 1996: Operating income 16.9* 17.7 17.5 (* Excludes restructuring charge)")
_m = S(D[1999], "Operating income 18.2 16.9 17.7", "18.2", "16.9", "17.7")
om[1998] = (1999, 17.7, 16.9, "(Percent of sales) 1999 1998 1997, excluding non-recurring items: Operating income 18.2 16.9 17.7")
_m = S(D[2000], "Operating income 18.4 18.1 16.8", "18.4", "18.1", "16.8")
om[1999] = (2000, 16.8, 18.1, "(Percent of sales) 2000 1999 1998: Operating income 18.4 18.1 16.8")
quote(D[2000], "The  following  discussion excludes the impact of non-recurring items")
_m = S(D[2001], "Operating income 17.3 18.4 18.1", "17.3", "18.4", "18.1")
om[2000] = (2001, 18.1, 18.4, "(Percent of sales) 2001 2000 1999, excluding non-recurring items: Operating income 17.3 18.4 18.1")
_m = S(D[2002], "Excluding non-recurring items (#) (Percent of Sales) 2002 2001 2000 - Cost of sales 51.3 52.8 51.4 Selling, general "
       "and administrative expenses 22.3 23.3 23.6 Research, development and related expenses 6.5 6.6 6.6 Operating income 19.9 17.3 "
       "18.4", "19.9", "17.3", "18.4")
om[2001] = (2002, 18.4, 17.3, "Excluding non-recurring items (Percent of Sales) 2002 2001 2000: Operating income 19.9 17.3 18.4")
om[2002] = (2002, 17.3, 19.9, "Excluding non-recurring items (Percent of Sales) 2002 2001 2000: Operating income 19.9 17.3 18.4")
v, t = row(D[2004], r"Operating income", r"^Operating Expenses:")
om[2003] = (2004, v[2], v[1], t)
v, t = row(D[2005], r"Operating income", r"^Operating Expenses:")
om[2004] = (2005, v[2], v[1], t)
v, t = row(D[2006], r"Operating income", r"^Operating Expenses:")
om[2005] = (2006, v[2], v[1], t)
for y, (f, m0, m1, rows_) in sorted(om.items()):
    rt("op_margin", y, f, round((m1 - m0) * 100 + 0.0, 1), {"margin_pct": [m0, m1], "rows": rows_})
# 2006 against 2005: the Q4 2006 release's operating income excluding special items (2005 had none in operating income)
_a, _at = row(RP["Q4 2006"], r"Adjusted Non-GAAP measure", r"twelve months ended December 31, 2006")
_b, _bt = row(RP["Q4 2006"], r"Adjusted Non-GAAP measure", r"twelve months ended December 31, 2005")
_n, _nt = row(RP["Q4 2006"], r"Net sales", r"CONSOLIDATED STATEMENT OF INCOME")
m06, m05 = round(_a[3] / _n[2] * 100, 2), round(_b[3] / _n[3] * 100, 2)
RT["op_margin"]["values"]["2006"] = round((m06 - m05) * 100 + 0.0, 1)
RT["op_margin"]["raw"]["2006"] = {"source": "MM13", "margin_pct": [m05, m06], "oi_m": [_b[3], _a[3]], "net_sales_m": [_n[3], _n[2]],
                                  "rows": "; ".join([_at, _bt, _nt])}
assert [RT["op_margin"]["values"][str(y)] for y in range(1997, 2007)] == [20, -80, 130, 30, -110, 260, 170, 250, 130, -36], RT["op_margin"]

# ── EPS: diluted EPS from continuing operations, before the extraordinary item and the cumulative effects of accounting changes,
# each year from the latest filing that reports it, at the company's figure excluding only one-offs where a filing on the same
# basis prints it (the ACN rule): the 1997 gain on the sale of National Advertising and the 1998 restructuring charge (FY1999 10-K),
# 1999-2001's non-recurring items (FY2001 10-K), 2005's and 2006's special items (the Q4 2006 release, on the SFAS 123R basis of
# the FY2006 10-K), 2007's and 2008's (their Q4 releases). 2002 and 2003 stay as the FY2006 10-K restates them for SFAS 123R (modified
# retrospective): no filing prints them without the 2002 restructuring charges or the 2003 LePage's charge on that basis. 2004 has no
# listed item. Per-share figures published before the 2003-09-30 two-for-one split are halved by the builder (on_basis). ──
_e = S(D[1999], "Per share - diluted .13 (.86) 1.18 4.21 3.74 3.88", ".13", "(.86)", "1.18", "4.21", "3.74", "3.88")
EPS_COMPANY = {1997: (_e[5], "MM3", "the FY1999 10-K's $3.88 excluding the $1.18 gain on the sale of National Advertising Company (GAAP "
                      "$5.06)"),
               1998: (_e[4], "MM3", "the FY1999 10-K's $3.74 excluding the restructuring charge and the extraordinary loss (GAAP $2.97 "
                      "before the extraordinary loss)")}
_e = S(D[2001], "Per share - diluted (.78) (.23) .13 4.36 4.68 4.21", "(.78)", "(.23)", ".13", "4.36", "4.68", "4.21")
EPS_COMPANY.update({1999: (_e[5], "MM5", "the FY2001 10-K's $4.21 excluding the non-recurring net gain (GAAP $4.34)"),
                    2000: (_e[4], "MM5", "the FY2001 10-K's $4.68 excluding the non-recurring items, before the cumulative effect (GAAP "
                           "$4.64)"),
                    2001: (_e[3], "MM5", "the FY2001 10-K's $4.36 excluding the non-recurring items (GAAP $3.58)")})
_g96 = S(D[2000], "Continuing operations - diluted......4.64* 4.34* 2.97* 5.06** 3.59", "4.64*", "4.34*", "2.97*", "5.06**", "3.59")
eps96 = _g96[4]                                    # 1996 (no listed item), for rule T's 1997 change
_q, _qt = row(RP["Q4 2006"], r"EPS with SFAS123R impact", r"2005 – Excluding Special Items")
assert _q[-1] == 4.12
EPS_COMPANY[2005] = (4.12, "MM13", "the Q4 2006 release's $4.12 excluding special items, on the SFAS 123R basis (GAAP $4.03 before the "
                     "cumulative effect)")
_q6, _q6t = row(RP["Q4 2006"], r"Diluted EPS", r"2006 – Excluding Special Items")
assert _q6[-1] == 4.49
EPS_COMPANY[2006] = (4.49, "MM13", "the Q4 2006 release's $4.49 excluding special items (GAAP $5.06)")
for p_, s_ in ((RP["Q4 2006"], "Calendar year 2006 sales totaled $22.9 billion"),):
    quote(p_, s_)


def item6(f, anchor=r"Selected Financial Data\."):
    """A 10-K's five years of net sales and diluted EPS before the cumulative effect (HTML filings)."""
    ns_, t1 = row(D[f], r"Net sales", anchor)
    ep, t2 = row(D[f], r"(Income before cumulative effect of accounting change|accounting change) — diluted|Continuing operations "
                       r"– diluted", anchor)
    return {f - i: ns_[i] for i in range(5)}, {f - i: ep[i] for i in range(5)}, [t1, t2]


def shares(f, anchor=r"(?i)CONSOLIDATED STATEMENT OF INCOME"):
    v, t = row(D[f], r"Weighted average common shares outstanding (—|–) diluted", anchor)
    return {f - i: v[i] for i in range(3)}, t


# diluted shares from the plain-text statements (the latest that reports each year; before the split)
_s99 = S(D[1999], "Weighted average common shares outstanding - diluted 406.5 408.0 418.7", "406.5", "408.0", "418.7")
_s00 = S(D[2000], "Weighted average common shares outstanding - diluted 399.9 406.5 408.0", "399.9", "406.5", "408.0")
_s01 = S(D[2001], "Weighted average common shares outstanding - diluted 399.9 399.9 406.5", "399.9", "399.9", "406.5")
_s02 = S(D[2002], "Weighted average common shares outstanding - diluted 395.5 399.9 399.9", "395.5", "399.9", "399.9")
SH_OLD = {1997: (_s99[2], "MM3"), 1998: (_s00[2], "MM4"), 1999: (_s01[2], "MM5"), 2000: (_s02[2], "MM6")}
_ns98 = S(D[2002], "Net sales........................... $16,332 $16,054 $16,699 $15,723 $15,094", "15,094")
_ns97 = S(D[2001], "Net sales........................... $16,079 $16,724 $15,748 $15,094 $15,133", "15,133")
REV_OLD = {1997: (_ns97[0], "MM5"), 1998: (_ns98[0], "MM6")}
ns03, ep03, t03 = item6(2003)
ns04, ep04, t04 = item6(2004)
ns05, ep05, t05 = item6(2005)
sh03, _ = shares(2003)
sh04, _ = shares(2004)
sh05, _ = shares(2005)

# rule T's EPS changes: consecutive years of the FY2006 vintage's EPS (below) with 1996 from the FY2000 10-K, so each change is between
# the history's own figures (the company's figures where published, the SFAS 123R seam at 2002 as published)
SPLIT = 2.0                                        # the 2003-09-30 two-for-one split: a per-share figure published before it, halved


def vintage(f, acc_sid, published_sid, eps_vals, eps_pub, eps_why, rev_vals, rev_src, sh_vals, sh_pub, fy_label, note_extra=""):
    return {"eps": eps_vals, "eps_published": eps_pub, "eps_why": eps_why, "rev": rev_vals, "rev_src": rev_src, "sh": sh_vals,
            "sh_pub": sh_pub, "fy_label": fy_label}


ns06, ep06, t06 = item6(2006)
sh06, sh06t = shares(2006)
ns07, ep07, t07 = item6(2007)
sh07, sh07t = shares(2007)
ns08, ep08, t08 = item6(2008)
sh08, sh08t = shares(2008)


def item6_p(p, f):
    ns_, t1 = row(p, r"Net sales", r"Selected Financial Data\.")
    ep, t2 = row(p, r"(Net income before cumulative effect of accounting change attributable to 3M|Income before cumulative effect of "
                    r"accounting change) — diluted", r"Selected Financial Data\.")
    return {f - i: ns_[i] for i in range(5)}, {f - i: ep[i] for i in range(5)}, [t1, t2]


ns08r, ep08r, t08r = item6_p(RC[2008], 2008)
assert ep08r[2005] == 4.02 and ep08r[2004] == 3.55 and ep08r[2008] == 4.89, ep08r     # FSP APB 14-1 restates 2004-2005 only
assert ns08r == ns08
for y in (2006, 2007):                             # the segment recasts (Items 1, 7 and 8; no Item 6) change no consolidated figure
    for lab in (r"Net sales", r"Weighted average common shares outstanding (—|–) diluted", r"Earnings per share (—|–) diluted"):
        a_, _ = row(RC[y], lab, r"(?i)CONSOLIDATED STATEMENT OF INCOME")
        b_, _ = row(D[y], lab, r"(?i)CONSOLIDATED STATEMENT OF INCOME")
        assert a_ == b_, (y, lab, a_, b_)
PUB = {sid: SOURCES[sid]["published"] for sid in SOURCES}
SH_SRC = {}


def hist(last, eps_over):
    """The ten fiscal years to `last`: EPS, revenue and diluted shares, each year from the latest filing that reports it, EPS at the
    company's figure excluding only one-offs where a filing prints it (eps_over: the later years' company figures)."""
    tables = {2003: (ns03, ep03, sh03, "MM7"), 2004: (ns04, ep04, sh04, "MM8"), 2005: (ns05, ep05, sh05, "MM9"),
              2006: (ns06, ep06, sh06, "MM10"), 2007: (ns07, ep07, sh07, "MM11"), 2008: (ns08, ep08, sh08, "MM12")}
    eps, eps_pub, eps_src, rev, rev_src, sh, sh_pub = {}, {}, {}, {}, {}, {}, {}
    for y in range(last - 9, last + 1):
        # revenue and EPS (GAAP) from the latest 10-K up to `last` whose Item 6 covers y; shares from the latest statement (3 years)
        fs = [f for f in sorted(tables) if f <= last and y in tables[f][0]]
        if fs:
            f = fs[-1]
            rev[y], rev_src[y] = tables[f][0][y], tables[f][3]
            eps[y], eps_src[y] = tables[f][1][y], tables[f][3]
        else:
            rev[y], rev_src[y] = REV_OLD[y]
        fs = [f for f in sorted(tables) if f <= last and y in tables[f][2]]
        if fs:
            sh[y], sh_pub[y] = tables[fs[-1]][2][y], PUB[tables[fs[-1]][3]]
            SH_SRC[(last, y)] = tables[fs[-1]][3]
        else:
            sh[y], sh_pub[y] = SH_OLD[y][0], PUB[SH_OLD[y][1]]
            SH_SRC[(last, y)] = SH_OLD[y][1]
        if y in EPS_COMPANY or y in eps_over:
            v, s_, why = eps_over.get(y, EPS_COMPANY.get(y))
            eps[y], eps_src[y] = v, s_
        eps_pub[y] = PUB[eps_src[y]]
    return eps, eps_pub, eps_src, rev, rev_src, sh, sh_pub


# ── the prints: every figure from the release's statement of income, its reconciliation of the company's figures excluding special
# items (the prior year's quarter from the release's own reconciliation for it, or the statement where the release shows no special
# item for that quarter) and its sales change analysis (worldwide) ──
PR = [(f"Q{q} {y}", y, q, f"Q{q % 4 + 1} {y + (1 if q == 4 else 0)} print")
      for y, q in ((2006, 4), (2007, 1), (2007, 2), (2007, 3), (2007, 4), (2008, 1), (2008, 2), (2008, 3), (2008, 4), (2009, 1),
                   (2009, 2), (2009, 3))]
SI = r"(?i)^CONSOLIDATED STATEMENT OF INCOME"
MONTH = {1: "Mar(ch|\\.)? 31", 2: "June 30", 3: "Sept(ember|\\.)? 30", 4: "Dec(ember|\\.)? 31"}


def recon(p, year, q, which):
    """The release's reconciliation row ('Reported GAAP measure' or 'Adjusted Non-GAAP measure') for the quarter of `year`: (operating
    income, net income, diluted EPS) of its three-month columns, or None if the release has no reconciliation for that quarter."""
    lines = text(p)[2]
    pat = re.compile(rf"(?i)three[- ]months.{{0,60}}?ended {MONTH[q]},? {year}")
    starts = [k for k, ln in enumerate(lines) if pat.search(ln) and "non-gaap financial measures with the most directly comparable"
              in ln.lower()]
    if not starts:
        return None, None
    lab = r"Reported GAAP measure" if which == "gaap" else r"Adjusted Non-GAAP measure"
    v, t = row(p, lab, "^" + re.escape(lines[starts[0]]) + "$")
    return v[:3], t


def sales_change(p, q, year):
    """Worldwide local-currency sales growth (including acquisitions) and the price contribution of the quarter (the first sales
    change analysis table of the release, its last column)."""
    lines = text(p)[2]
    k0 = next(k for k, ln in enumerate(lines) if re.search(r"SALES CHANGE ANALYSIS", ln))
    lc = pr = None
    rows_ = []
    for k in range(k0, len(lines)):
        cs = cells(lines[k])
        if pr is None and re.fullmatch(r"Price", cs[0]):
            pr = num(cs[-1]); rows_.append(lines[k])
        if lc is None and re.fullmatch(r"(Total local-currency sales|Local-currency sales \(including acquisitions\)|"
                                       r"Local-currency sales|\(including acquisitions\))", cs[0]) and len(cs) > 2:
            lc = num(cs[-1]); rows_.append(lines[k])
        if lc is not None and pr is not None:
            break
    for r_ in rows_:
        CHECK.setdefault(p, []).append(r_)
    return lc, pr, rows_


PRINTS = []
for q, fy, qn, nxt in PR:
    p = RP[q]
    sid = REL[q][0]
    st_ns, t_ns = row(p, r"Net sales", SI)
    st_oi, t_oi = row(p, r"Operating income", SI)
    try:
        st_ep, t_ep = row(p, r"(Earnings per share|Earnings per share attributable to 3M common shareholders) (—|–) diluted( \(a\))?", SI)
    except AssertionError:                          # the Q4 2006 statement: per-share lines under a heading (net income per share)
        st_ep, t_ep = row(p, r"Net income", SI, after=r"^Earnings per share (—|–) diluted")
    st_sh, t_sh = row(p, r"(Weighted average (3M )?common shares outstanding (—|–) diluted|outstanding (—|–) diluted)", SI)
    cur_g, cur_gt = recon(p, fy, qn, "gaap")
    cur_a, cur_at = recon(p, fy, qn, "adj")
    pri_a, pri_at = recon(p, fy - 1, qn, "adj")
    rows_ = [t_ns, t_oi, t_ep, t_sh] + [x for x in (cur_gt, cur_at, pri_at) if x]
    if cur_a:                                       # the company's figures excluding special items
        assert cur_g[0] == st_oi[0] and abs(cur_g[2] - st_ep[0]) < 1e-9, (q, "the reconciliation starts from the statement")
        oi, eps = cur_a[0], cur_a[2]
    else:                                           # no special item in the quarter: as reported
        oi, eps = st_oi[0], st_ep[0]
    if pri_a:
        oi0, eps0 = pri_a[0], pri_a[2]
    else:
        oi0, eps0 = st_oi[1], st_ep[1]
    lc, price, srows = sales_change(p, qn, fy)
    rows_ += srows
    rev, rev0 = st_ns[0], st_ns[1]
    m, m0 = round(oi / rev * 100, 2), round(oi0 / rev0 * 100, 2)
    pr_ = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"],
           "release_time": SOURCES[sid]["filed"], "release": SOURCES[sid]["published"],
           "raw": {"rev_m": rev, "rev_prior_m": rev0, "oi_m": oi, "oi_prior_m": oi0, "eps_q": eps, "eps_q_prior": eps0,
                   "oi_gaap_m": st_oi[0], "eps_gaap": st_ep[0], "dil_sh_m": st_sh[0], "lc_pct": lc, "price_pct": price},
           "sales_b": round(rev / 1000, 3), "sales_pct": pct1(rev0, rev), "lc_pct": lc, "price_pct": price,
           "op_margin": m, "op_margin_bp": round((m - m0) * 100, 1), "eps_q": eps, "eps_q_prior": eps0,
           "eps_pct": pct1(eps0, eps), "diluted_shares_m": st_sh[0], "rows": rows_, "next_print": nxt}
    notes = []
    if cur_a:
        notes.append(f"the company's figures excluding special items: operating income ${oi:,.0f}M (GAAP ${st_oi[0]:,.0f}M), diluted "
                     f"EPS ${eps:.2f} (GAAP ${st_ep[0]:.2f})")
    else:
        notes.append(f"no special item in the quarter: operating income ${oi:,.0f}M and diluted EPS ${eps:.2f} as reported")
    notes.append(f"the year-ago quarter ${oi0:,.0f}M and ${eps0:.2f}" + (" excluding special items, as the release reconciles it"
                                                                         if pri_a else " as reported (no special item in it)"))
    pr_["note"] = "; ".join(notes)
    PRINTS.append(pr_)
P = {p["quarter"]: p for p in PRINTS}
# spot checks against the releases' own statements of the company's figures
assert (P["Q3 2007"]["eps_q"], P["Q3 2007"]["eps_q_prior"]) == (1.29, 1.17)
assert (P["Q4 2007"]["eps_q"], P["Q4 2007"]["eps_q_prior"], P["Q4 2007"]["lc_pct"], P["Q4 2007"]["price_pct"]) == (1.19, 1.10, 6.3, 0.3)
assert (P["Q1 2008"]["eps_q"], P["Q1 2008"]["eps_q_prior"], P["Q1 2008"]["lc_pct"]) == (1.38, 1.28, 3.0)
assert (P["Q4 2008"]["eps_q"], P["Q4 2008"]["eps_q_prior"], P["Q4 2008"]["lc_pct"]) == (0.97, 1.19, -6.0)
assert (P["Q1 2009"]["eps_q"], P["Q1 2009"]["eps_q_prior"], P["Q1 2009"]["lc_pct"], P["Q1 2009"]["price_pct"]) == (0.81, 1.38, -13.9, 2.2)
assert (P["Q3 2009"]["eps_q"], P["Q3 2009"]["eps_q_prior"], P["Q3 2009"]["lc_pct"]) == (1.37, 1.42, -3.3)
assert (P["Q4 2006"]["lc_pct"], P["Q4 2006"]["price_pct"], P["Q4 2006"]["eps_q"], P["Q4 2006"]["eps_q_prior"]) == (5.8, -1.0, 1.10, 1.01)
assert P["Q1 2007"]["oi_m" if False else "raw"]["oi_prior_m"] == 1369 and P["Q1 2007"]["eps_q_prior"] == 1.17
# Q1 2007's year-ago quarter: the release's EPS table shows Q1 2006 at $1.17 both reported and excluding special items
quote(RP["Q1 2007"], "Excluding Special Items (i) | 1.17 | 1.05 | 1.17 | 1.10 | 4.49")

# a Q4 print's full-year actuals (the release's twelve-month columns): they extend the history until the 10-K (the rollover rule)
for q, fy in (("Q4 2006", 2006), ("Q4 2007", 2007), ("Q4 2008", 2008)):
    p = RP[q]
    ns_, _ = row(p, r"Net sales", SI)
    oi_, _ = row(p, r"Operating income", SI)
    pt_, _ = row(p, r"Income before income taxes(, minority interest and cumulative effect of accounting change| and minority interest)",
                 SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    sh_, _ = row(p, r"(Weighted average common shares outstanding (—|–) diluted|outstanding (—|–) diluted)", SI)
    ad_, adt = row(p, r"Adjusted Non-GAAP measure", rf"(?i)twelve[- ]months ended (December|Dec\.) 31, {fy}")
    lcy = sales_change_y = None
    lines = text(p)[2]
    k0 = next(k for k, ln in enumerate(lines) if re.search(rf"(?i)Twelve-Months Ended Dec(ember|\.)? 31, {fy}", ln)
              and k > next(j for j, l2 in enumerate(lines) if "SALES CHANGE ANALYSIS" in l2))
    for k in range(k0, k0 + 14):
        cs = cells(lines[k])
        if re.fullmatch(r"(Total local-currency sales|Local-currency sales \(including acquisitions\)|\(including acquisitions\))",
                        cs[0]) and len(cs) > 2:
            lcy = num(cs[-1]); CHECK.setdefault(p, []).append(lines[k]); break
    if lcy is None:                                # the Q4 2006 release: volume total plus price (the text states it)
        vt, vtt = row(p, r"Volume (—|–) total", rf"(?i)Twelve-Months Ended Dec(ember|\.)? 31, {fy}")
        pp_, ppt = row(p, r"Price", rf"(?i)Twelve-Months Ended Dec(ember|\.)? 31, {fy}")
        lcy = round(vt[-1] + pp_[-1], 1)
        assert lcy == 7.7
    P[q]["fy_actual"] = {
        "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ad_[5], "revenue_usd_b": round(ns_[2] / 1000, 3),
        "diluted_shares_m": sh_[2], "op_margin": round(ad_[3] / ns_[2] * 100, 2), "pretax_margin": round(pt_[2] / ns_[2] * 100, 2),
        "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[2] / pt_[2], 4), "tax_note": f"FY{fy % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[3], ns_[2]), "lc_growth": lcy,
        "normalization_note": f"FY{fy % 100:02d} ${ad_[5]:.2f}, the {q} release's figure excluding special items",
        "rows": [adt]}
assert [P[q]["fy_actual"]["eps_normalized"] for q in ("Q4 2006", "Q4 2007", "Q4 2008")] == [4.49, 4.98, 5.17]
assert [P[q]["fy_actual"]["lc_growth"] for q in ("Q4 2006", "Q4 2007", "Q4 2008")] == [7.7, 7.3, 1.4]

# ── the history vintages ──
EPS06 = {2005: EPS_COMPANY[2005], 2006: EPS_COMPANY[2006]}
EPS07 = {**EPS06, 2007: (P["Q4 2007"]["fy_actual"]["eps_normalized"], "MM17", "the Q4 2007 release's $4.98 excluding special items "
                         "(GAAP $5.60)")}
EPS08 = {**EPS07, 2008: (P["Q4 2008"]["fy_actual"]["eps_normalized"], "MM21", "the Q4 2008 release's $5.17 excluding special items "
                         "(GAAP $4.89)")}


def groups(p, anchor):
    """Each segment's net sales of the vintage's last year and their growth, from its Business Segments table."""
    lines = text(p)[2]
    k0 = next(k for k, ln in enumerate(lines) if re.fullmatch(r"Business Segments", ln.strip())
              and lines[k + 1].startswith("Industrial and Transportation |"))
    out, rows_ = [], []
    k = k0 + 1
    buf = ""
    while not lines[k].startswith("Total Company"):
        ln = (buf + " " + lines[k]).strip() if buf else lines[k]
        cs = cells(ln)
        if len(cs) < 3:                            # a segment name split over two lines
            buf = ln
            k += 1
            continue
        buf = ""
        if not re.match(r"(Corporate|Elimination)", cs[0]):
            out.append([cs[0], round(num(cs[1]) / 1000, 3), round(num(cs[-2]), 1)])
        rows_.append(lines[k])
        k += 1
    for r_ in rows_:
        CHECK.setdefault(p, []).append(r_)
    return out


WHY = {}
for y in (2006, 2007, 2008):
    WHY[y] = quote(D[y], "3M is a diversified global manufacturer, technology innovator and marketer of a wide variety of products.")
RF = {2006: quote(D[2006], "Results are impacted by the effects of, and changes in, worldwide economic conditions."),
      2007: quote(D[2007], "Results are impacted by the effects of, and changes in, worldwide economic conditions."),
      2008: quote(D[2008], "Results are impacted by the effects of, and changes in, worldwide economic and capital markets conditions.")}
for y in (2006, 2007, 2008):                       # no 10-K of the period calls the business cyclical (the MU and CAT rule: DURABLE)
    assert "cyclic" not in text(D[y])[0].lower(), y
DIV = {2006: quote(D[2006], "In February 2007, the Board of Directors increased the quarterly dividend on 3M common stock by 4.3% to 48 "
                   "cents per share, equivalent to an annual dividend of $1.92 per share."),
       2007: quote(D[2007], "In February 2008, the Board of Directors increased the quarterly dividend on 3M common stock by 4.2% to 50 "
                   "cents per share, equivalent to an annual dividend of $2.00 per share."),
       2008: quote(D[2008], "In February 2009, the Board of Directors increased the quarterly dividend on 3M common stock by 2.0 percent "
                   "to 51 cents per share, equivalent to an annual dividend of $2.04 per share.")}
DIV_RATE = {2006: 0.48, 2007: 0.50, 2008: 0.51}
BUY = {2006: quote(D[2006], "also approved a $7 billion two-year share repurchase authorization"),
       2007: "; ".join([quote(D[2007], "In February 2007, 3M’s Board of Directors authorized a two-year share repurchase of up to $7.0 "
                              "billion"), quote(D[2007], "As of December 31, 2007, approximately $4.1 billion remained")]),
       2008: quote(D[2008], "In February 2009, 3M’s Board of Directors extended this share repurchase authorization until the remaining "
                   "$2.6 billion is fully utilized.")}
VINT = []
for y, rec in ((2006, False), (2006, True), (2007, False), (2007, True), (2008, False), (2008, True)):
    sid = RECAST[y][0] if rec else SID[y]
    p = RC[y] if rec else D[y]
    eps_over = {2006: EPS06, 2007: EPS07, 2008: EPS08}[y]
    eps, eps_pub, eps_src, rev, rev_src, sh, sh_pub = hist(y, eps_over)
    if rec and y == 2008:                          # the recast restates 2004 for FSP APB 14-1 (2005 stays the company's figure)
        eps[2004], eps_src[2004], eps_pub[2004] = ep08r[2004], sid, SOURCES[sid]["published"]
    ocf, _ = row(D[y], r"Net cash provided by operating activities", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    cap, _ = row(D[y], r"Purchases of property, plant and equipment \(PP&E\)", r"(?i)CONSOLIDATED STATEMENT OF CASH FLOWS")
    ns_, _ = row(D[y], r"Net sales", r"(?i)CONSOLIDATED STATEMENT OF INCOME")
    pt_, _ = row(D[y], r"Income before income taxes(, minority interest and cumulative effect of accounting change| and minority "
                       r"interest)", r"(?i)CONSOLIDATED STATEMENT OF INCOME")
    tx_, _ = row(D[y], r"Provision for income taxes", r"(?i)CONSOLIDATED STATEMENT OF INCOME")
    fa = P[f"Q4 {y}"]["fy_actual"]
    v = {"published": SOURCES[sid]["published"], "sources": [sid] + sorted({s for s in list(eps_src.values()) + list(rev_src.values()) + [SH_SRC[(y, k)] for k in sh]
                                                                           if s != sid and SOURCES[s]["published"] <= SOURCES[sid]["published"]},
                                                                          key=lambda s: int(s[2:])),
         "company": "3M Company", "exchange": "NYSE",
         "business_line": "Diversified technology and manufacturing: industrial and transportation, health care, display and graphics, "
                          "consumer and office, safety and security, electro and communications",
         "fiscal_year_ends": {str(k): f"{k}-12-31" for k in eps},
         "eps_normalized": {str(k): v_ for k, v_ in eps.items()}, "eps_published": {str(k): v_ for k, v_ in eps_pub.items()},
         "eps_sources": {str(k): v_ for k, v_ in eps_src.items()},
         "normalization": "diluted EPS before the extraordinary item and cumulative effects, the company's figure excluding special "
                          "(non-recurring) items where a filing prints it: " + "; ".join(
                              f"FY{k % 100:02d} {eps_over.get(k, EPS_COMPANY.get(k))[2]}" for k in sorted(eps)
                              if k in EPS_COMPANY or k in eps_over) + "; the other years as reported",
         "revenue_usd_b": {str(k): round(v_ / 1000, 3) for k, v_ in rev.items()},
         "diluted_shares_m": {str(k): v_ for k, v_ in sh.items()}, "shares_published": {str(k): v_ for k, v_ in sh_pub.items()},
         "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": fa["op_margin"],
         "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income excluding special items on net sales ({P[f'Q4 {y}']['source']})",
         "prev_fy_pretax_margin": round(pt_[0] / ns_[0] * 100, 2),
         "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
         "tax_rate": round(tx_[0] / pt_[0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
         "prev_fy_sales_growth": pct1(ns_[1], ns_[0]), "prev_fy_lc_growth": fa["lc_growth"],
         "dividend_annual": round(DIV_RATE[y] * 4, 2), "dividend_note": f"${DIV_RATE[y]:.2f} a quarter: '{DIV[y]}' ({SID[y]})",
         "groups": groups(p, None), "groups_basis": f"{y} net sales by business segment" + (" as recast" if rec else ""),
         "why": f"'{WHY[y]}' The first risk factor: '{RF[y]}' No 3M 10-K of FY2006{'' if y == 2006 else f'-FY{y}'} calls the business cyclical",
         "ocf_b": round(ocf[0] / 1000, 3), "capex_b": round(-cap[0] / 1000, 3), "fcf_b": round((ocf[0] + cap[0]) / 1000, 3),
         "fcf_label": f"FY{y % 100:02d}", "cash_return_text": BUY[y].replace("’", "'"),
         "pe_window_start": None, "recast": rec}
    if rec:
        v["recast_note"] = {2006: "the 2007 segment realignment: segment net sales recast, every consolidated figure unchanged",
                            2007: "the 2008 segment realignment: segment net sales recast, every consolidated figure unchanged",
                            2008: "SFAS No. 160 and FSP No. APB 14-1 adopted 2009-01-01: FY2004 EPS restated to $3.55 (FY2005's $4.02 GAAP is "
                                  "restated too, but the history keeps the company's $4.12 excluding special items, as published); the "
                                  "2009 segments with dual credit (the elimination row left out of the groups)"}[y]
    VINT.append(v)
assert VINT[0]["eps_normalized"] == {"1997": 3.88, "1998": 3.74, "1999": 4.21, "2000": 4.68, "2001": 4.36, "2002": 2.32, "2003": 2.88,
                                     "2004": 3.56, "2005": 4.12, "2006": 4.49}, VINT[0]["eps_normalized"]

# rule T: EPS changes between consecutive years of the FY2006 vintage (halved before the split), 1996 from the FY2000 10-K
_e = {1996: eps96 / SPLIT}
for k, v_ in VINT[0]["eps_normalized"].items():
    _e[int(k)] = v_ / SPLIT if VINT[0]["eps_published"][k] < "2003-09-30" else v_
for y in range(1997, 2007):
    RT["eps"]["values"][str(y)] = pct2(_e[y - 1], _e[y])
    RT["eps"]["raw"][str(y)] = {"source": VINT[0]["eps_sources"].get(str(y), "MM4"), "eps": [_e[y - 1], _e[y]],
                                "rows": f"the FY2006 vintage's EPS (1996 from the FY2000 10-K's $3.59), per share after the 2003 split"}
RT["eps"]["raw"]["1997"]["source"] = "MM3"

# rule T thresholds (the builder re-derives them): XBULL best, BULL median, BASE worst, BEAR one median-to-worst step beyond
import math  # noqa: E402
for k, r_ in RT.items():
    vals = sorted(r_["values"].values())
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    worst, best = vals[0], vals[-1]
    u = r_["unit"]
    rr = lambda x: math.floor(x / u + 0.5) * u
    r_["thresholds"] = {"BEAR": rr(worst + (worst - med)), "BASE": rr(worst), "BULL": rr(med), "XBULL": rr(best)}

# ── guides (current fiscal year): EPS ranges (the company's figure excluding special items where the release gives both, the ACN
# rule; as published where it gives one), one-sided bounds and words (no field), the fiscal-year local-currency sales growth range
# (the only revenue guide in numbers, 2007), operating margin ranges (2008), and organic volume and currency guides (display only) ──
G = []


def guide(fy, q_or_doc, sid, p, quotes, **kw):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": q_or_doc,
         "quote": " ".join(quote(p, s) for s in quotes)}
    g.update(kw)
    G.append(g)


guide(2007, "Q4 2006 release", "MM13", RP["Q4 2006"],
      ["The company expects 2007 per share earnings to be in the range of $5.20 to $5.45, which includes a net gain, after costs for "
       "known restructuring actions, of approximately $0.60 to $0.70 per diluted share due to the sale in the first quarter of the "
       "company’s branded pharmaceuticals business in Europe.",
       "3M also expects full-year local-currency sales growth, adjusted for the divestiture of its global branded pharmaceuticals "
       "business, to be between 6 and 10 percent"],
      eps_guide=[4.60, 4.75], eps_guide_note="excluding special items, the release's table; $5.20-5.45 reported, with the gain",
      rev_guide_lc=[6, 10], rev_note="adjusted for the pharmaceuticals divestiture; 2-6% including the 2006 pharmaceuticals sales")
quote(RP["Q4 2006"], "2007 – Excluding Special Items – Estimated (q) | Q1 | Q2 | Q3 | Q4 | Total")
quote(RP["Q4 2006"], "Diluted EPS Guidance | 4.60-$4.75")
guide(2007, "Q1 2007 release", "MM14", RP["Q1 2007"],
      ["The company continues to expect 2007 earnings per share to be in the range of $5.20 to $5.45.",
       "3M also expects full-year, local-currency sales growth, adjusted for the divestiture of its branded pharmaceuticals business, "
       "to be between 6 and 10 percent"],
      eps_guide=[4.60, 4.75], eps_guide_note="excluding special items, the release's table; $5.20-5.45 reported, with the gain",
      rev_guide_lc=[6, 10], rev_note="adjusted for the pharmaceuticals divestiture; 2-6% including the 2006 pharmaceuticals sales")
quote(RP["Q1 2007"], "Excluding Special Items (i) | 1.28 | 4.60-$4.75")
guide(2007, "Q2 2007 release", "MM15", RP["Q2 2007"],
      ["The company now expects reported earnings to be in the range of $5.40 to $5.60 per share versus a prior estimate of $5.20 to "
       "$5.45.",
       "The new guidance includes an estimated full year 2007 gain, net of costs from special items, of approximately $0.60 to $0.70 per "
       "share",
       "3M also expects full-year, local-currency sales growth, adjusted for the divestiture of its branded pharmaceuticals business, to "
       "be within a range of 7 to 10 percent"],
      eps_guide=[5.40, 5.60], eps_guide_note="reported, with the special items' estimated net gain of about $0.60-0.70 (no range "
      "excluding special items is published)", rev_guide_lc=[7, 10], rev_note="adjusted for the pharmaceuticals divestiture")
guide(2007, "Q3 2007 release", "MM16", RP["Q3 2007"],
      ["The company now expects reported earnings to be in the range of $5.54 to $5.62 per share versus a prior estimate of $5.40 to "
       "$5.60.",
       "The new guidance includes an estimated full year 2007 net gain of approximately $0.60 to $0.65 per share, due to special "
       "items",
       "3M also expects full-year, local-currency sales growth, adjusted for the divestiture of its branded pharmaceuticals business, to "
       "be within a range of 7 to 8 percent."],
      eps_guide=[5.54, 5.62], eps_guide_note="reported, with the special items' estimated net gain of about $0.60-0.65 (no range "
      "excluding special items is published)", rev_guide_lc=[7, 8], rev_note="adjusted for the pharmaceuticals divestiture")
guide(2008, "Q4 2007 release", "MM17", RP["Q4 2007"],
      ["The company expects 2008 earnings to be a minimum 10 percent increase over its 2007 earnings-per-share of $4.98, which "
       "excludes special items."],
      eps_bound="a minimum 10 percent increase over FY07's $4.98")
guide(2008, "Q1 2008 release", "MM18", RP["Q1 2008"], ["- Company Reaffirms 2008 EPS Growth of Greater Than 10 Percent -"],
      eps_bound="greater than 10 percent growth")
guide(2008, "Q2 2008 release", "MM19", RP["Q2 2008"],
      ["The company continues to expect full-year 2008 earnings to increase a minimum of 10 percent over 2007 earnings per share of "
       "$4.98, which excludes special items.", "3M also expects operating margins of 22.5 to 23.5 percent"],
      eps_bound="a minimum of 10 percent over FY07's $4.98", op_margin_guide=[22.5, 23.5])
guide(2008, "Q3 2008 release", "MM20", RP["Q3 2008"],
      ["Full-year 2008 earnings are expected to be in the range of $5.40 to $5.48 per share, an increase of 8.4 percent to 10 percent, "
       "and operating margins are expected to be between 22.5 and 23 percent.”", "All estimates quoted exclude special items."],
      eps_guide=[5.40, 5.48], eps_guide_note="excluding special items", op_margin_guide=[22.5, 23.0])
guide(2008, "8-K of 2008-12-08", "MM28", OP["2008-12-08"],
      ["the company adjusted its full-year 2008 guidance from an earlier estimate of $5.40 - $5.48 per share to a revised estimate of "
       "$5.10 - - $5.15 per share, excluding special items."],
      eps_guide=[5.10, 5.15], eps_guide_note="excluding special items")
guide(2009, "8-K of 2008-12-08", "MM28", OP["2008-12-08"],
      ["the company estimates full-year 2009 organic volumes to decline in the range of -3% to -7%.",
       "foreign exchange impacts are expected to reduce sales in the range of -6% to -7%.",
       "2009 earnings are estimated to be in the range of $4.50 to $4.95 per share and margins are expected to be consistent with 2008 "
       "levels, excluding special items."],
      eps_guide=[4.50, 4.95], eps_guide_note="excluding special items", volume_guide=[-7, -3], fx_guide=[-7, -6],
      margin_words="margins are expected to be consistent with 2008 levels")
guide(2009, "Q4 2008 release", "MM21", RP["Q4 2008"],
      ["The company is now planning for organic sales volumes to decline between 5 percent and 9 percent in 2009, versus a previous "
       "planning assumption of negative 3 percent to negative 7 percent.",
       "the company is now planning for 2009 earnings to be in the range of $4.30 to $4.70 per share, down from a previous range of "
       "$4.50 to $4.95. These estimates exclude any potential special items."],
      eps_guide=[4.30, 4.70], eps_guide_note="excluding special items", volume_guide=[-9, -5])
guide(2009, "Q1 2009 release", "MM22", RP["Q1 2009"],
      ["3M now expects 2009 organic sales volume to decline between 11 percent and 15 percent, versus a previous planning assumption "
       "of negative 5 percent to negative 9 percent.",
       "The company also expects 2009 full-year earnings to be in the range of $3.90 to $4.30 per share, down from a previous range of "
       "$4.30 to $4.70. All estimates quoted exclude special items."],
      eps_guide=[3.90, 4.30], eps_guide_note="excluding special items", volume_guide=[-15, -11])
guide(2009, "Q2 2009 release", "MM23", RP["Q2 2009"],
      ["3M now expects 2009 organic sales volume to decline between 10 percent and 13 percent, versus a previous planning assumption "
       "of negative 11 percent to negative 15 percent.",
       "The company also expects 2009 full-year earnings to be in the range of $4.10 to $4.30 per share, versus a previous range of "
       "$3.90 to $4.30. All estimates quoted exclude special items."],
      eps_guide=[4.10, 4.30], eps_guide_note="excluding special items", volume_guide=[-13, -10])
guide(2009, "Q3 2009 release", "MM24", RP["Q3 2009"],
      ["3M now expects 2009 full-year earnings to be in the range of $4.50 to $4.55 per share, versus a prior range of $4.10 to $4.30.",
       "The company also updated its 2009 organic sales volume expectations to a decline of 9.5 percent to 10.5 percent from a previous "
       "range of down 10 percent to down 13 percent. All estimates quoted exclude special items."],
      eps_guide=[4.50, 4.55], eps_guide_note="excluding special items", volume_guide=[-10.5, -9.5])
guide(2009, "8-K of 2009-12-08", "MM29", OP["2009-12-08"],
      ["2009 earnings per share are expected to be between $4.30 to $4.35 per share, or $4.50 to $4.55 per share excluding special "
       "items."],
      eps_guide=[4.50, 4.55], eps_guide_note="excluding special items; $4.30-4.35 reported")

# ── the split and the listing ──
SPLITS = [{"effective": "2003-09-30", "ratio": 2, "source": "MM8",
           "quote": quote(D[2004], "in connection with the two-for-one split of the Company’s common stock")}]
assert any(dt.datetime.fromtimestamp(v["date"] + off, dt.timezone.utc).date().isoformat() == "2003-09-30" and
           v["numerator"] / v["denominator"] == 2 for v in chart["events"]["splits"].values()), "Yahoo's split date"
LISTINGS = [{"exchange": "NYSE", "symbol": "MMM", "source": "MM10", "published": SOURCES["MM10"]["published"],
             "quote": quote(RP["Q3 2007"], "3M (NYSE: MMM)")}]

facts = {
    "_doc": "3M Company (NYSE: MMM, CIK 66740): dated facts for the 2008-2009 retrospective, generated by "
            "retro/generators/mmm/gen_mmm.py from the company's own filings; every value carries its source and the source's "
            "publication date (EDGAR acceptance time, retro/README.md 'MMM'). Read by retro/build_mmm.py.",
    "ticker": "MMM",
    "sources": SOURCES,
    "splits": SPLITS,
    "listings": LISTINGS,
    "company_names": [],
    "history_vintages": VINT,
    "prints": PRINTS,
    "guides": G,
    "dividends": [],
    "events": [],
    "rule_t": RT,
}
for s in SOURCES.values():
    assert s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "MMM.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_mmm.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(G)} guides; checklist {sum(map(len, CHECK.values()))} "
      f"strings -> {ck}")
for k, r_ in RT.items():
    print(f"  rule T {k}: {[r_['values'][str(y)] for y in range(1997, 2007)]} -> {r_['thresholds']}")
