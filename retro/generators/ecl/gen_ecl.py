#!/usr/bin/env python3
"""Generate retro/facts/ECL.json (2008-2009) from Ecolab Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the converted HTML filings from its labelled row of a named table (the row text is
kept in the fact and written to the verbatim checklist); in the plain-text annual reports (FY1998, FY1999) it is typed once with the
snippet that holds it, asserted present. The unlabelled second half of the eleven-year summary (the converter splits the two-page table)
is read by position and checked by identities (United States plus International is the total, each year's EPS is its income over its
shares). Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted word for word in its
own filing and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The
downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 31462 <dir>
    python3 retro/tools/edgar.py fetch 31462 <dir> --from 1996-01-01 --to 2006-09-30 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 31462 <dir> --from 2006-10-01 --to 2010-02-28 --forms 8-K 8-K/A 10-Q 10-K

    python3 -I retro/generators/ecl/gen_ecl.py --filings <dir> [--out retro/facts/ECL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_ecl.json

(The fetch reaches 2010-02-28 only so the listing is complete; nothing accepted after 2009-12-31 is read.) A later range adds its own
generator that extends the sheet (the MMM pattern: gen_ecl_1013.py and so on).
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
CIK = 31462
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ECL")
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


def typed(p, line, *toks):
    """One converted row, word for word in its filing, whose cells hold the typed tokens in order (for rows with '$' cells); returns
    the numbers."""
    quote(p, line)
    cs = cells(line)[1:]
    assert cs[:len(toks)] == list(toks), (line, toks)
    return [num(t) for t in toks]


# ── sources ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────
AR = {  # the 10-Ks: id, accession, the annual report exhibit (exhibit 13), what it supports
    1998: ("EC1", "0001047469-99-012518", "EX-13__15", "rule T: 1997's fixed-currency sales"),
    1999: ("EC2", "0000912057-00-011227", "EX-13__5", "rule T: 1998's fixed-currency sales"),
    2000: ("EC3", "0000912057-01-007478", "EX-13__*.rows.txt", "rule T: 1999's fixed-currency sales"),
    2001: ("EC4", "0001104659-02-000656", "EX-13__*.rows.txt", "rule T: 2000's fixed-currency sales"),
    2002: ("EC5", "0001104659-03-003796", "EX-13__*.rows.txt", "rule T: 2001's fixed-currency sales"),
    2003: ("EC6", "0001104659-04-006565", "EX-13__*.rows.txt", "rule T: 2002's sales growth excluding Europe; the 2003 split"),
    2004: ("EC7", "0001104659-05-009384", "EX-13__*.rows.txt", "rule T: 2003's fixed-currency sales"),
    2005: ("EC8", "0001104659-06-012710", "EX-13__*.rows.txt", "rule T: 2004's fixed-currency sales"),
    2006: ("EC9", "0001104659-07-015053", "EX-13__*.rows.txt", "history vintage FY2006 (1997-2006, restated for SFAS No. 123R); rule T"),
    2007: ("EC10", "0001104659-08-012647", "EX-13__*.rows.txt", "history vintage FY2007"),
    2008: ("EC11", "0001104659-09-013091", "EX-13__*.rows.txt", "history vintage FY2008"),
}
D, SID = {}, {}
for y, (sid, acc, pat, sup) in AR.items():
    D[y] = path(acc, pat)
    SID[y] = src(sid, acc, f"Ecolab Inc. FY{y} {ROWS[acc][2]} (exhibit 13, the annual report)", sup)
TK = {y: path(AR[y][1], "10-K__*.rows.txt") for y in (2006, 2007, 2008)}
REL = {  # the earnings releases (8-K Item 2.02, exhibit 99)
    "Q1 2007": ("EC12", "0001104659-07-030666"), "Q2 2007": ("EC13", "0001104659-07-055543"), "Q3 2007": ("EC14", "0001104659-07-076005"),
    "Q4 2007": ("EC15", "0001104659-08-009191"), "Q1 2008": ("EC16", "0001104659-08-026331"), "Q2 2008": ("EC17", "0001104659-08-047330"),
    "Q3 2008": ("EC18", "0001104659-08-065363"), "Q4 2008": ("EC19", "0001104659-09-008592"), "Q1 2009": ("EC20", "0001104659-09-026564"),
    "Q2 2009": ("EC21", "0001104659-09-045109"), "Q3 2009": ("EC22", "0001104659-09-060478")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Ecolab {q} earnings release (8-K Item 2.02, exhibit 99)",
        f"the {q} print: the statement of income, the operating segment information, the diluted EPS table, the business outlook")
OUT = path("0001104659-09-002946", "EX-99*.rows.txt")
src("EC23", "0001104659-09-002946", "Ecolab 8-K of 2009-01-20 (Items 2.02 and 2.05, exhibit 99: the restructuring and the outlook)",
    "EPS ranges in numbers for 2008 and 2009")

# ── the eleven-year summary (each 10-K): the labelled half holds the latest four years, the second half the seven before ──
LAB = ["us", "intl", "total", "cogs", "sga", "special", "oi"]


def summary(y):
    """A vintage's ten fiscal years to y from its Summary Operating and Financial Data: sales, cost of sales, SG&A, special charges,
    operating income, income from continuing operations, diluted EPS from continuing operations (as reported) and diluted shares."""
    p = D[y]
    lines = text(p)[2]
    i0 = next(k for k, ln in enumerate(lines) if ln.startswith("SUMMARY OPERATING AND FINANCIAL DATA"))
    out = {k: {} for k in ("us", "intl", "total", "cogs", "sga", "special", "oi", "ni", "eps", "sh")}

    def lab(rx, nth=1, k0=i0):
        seen = 0
        for k in range(k0, k0 + 75):
            if re.match(rx, lines[k]):
                seen += 1
                if seen == nth:
                    CHECK.setdefault(p, []).append(lines[k])
                    return [num(c) for c in cells(lines[k])[1:] if c]
        raise AssertionError((y, rx))

    first = {"us": lab(r"United States \|"), "intl": lab(r"International \("), "total": lab(r"Total \|"), "cogs": lab(r"Cost of sales \("),
             "sga": lab(r"Selling, general and administrative expenses \|"), "oi": lab(r"Operating income \|"),
             "ni": lab(r"Income from continuing operations \|"), "eps": lab(r"Diluted - continuing operations \|"),
             "sh": lab(r"Weighted-average common shares outstanding . diluted \|")}
    sp = lab(r"Special (charges|gains and charges|\(gains\) and charges)")
    first["special"] = {2006: [0, 0] + sp, 2007: [sp[0], 0, 0, sp[1]], 2008: [sp[0], sp[1], 0, 0]}[y]
    for k, v in first.items():
        assert len(v) == 4, (y, k, v)
        for j in range(4):
            out[k][y - j] = v[j]
    # the second half: unlabelled rows in the table's order (rows with no figure in either half's years are absent from it)
    j0 = next(k for k in range(i0 + 60, len(lines)) if re.match(rf"\$? ?{y - 4} \| {y - 5} \| {y - 6} \| {y - 7}", lines[k]))
    pos = {"us": 1, "intl": 2, "total": 3, "cogs": 4, "sga": 5, "special": 6, "oi": 7}
    get = lambda n: [num(c.replace("$", "")) for c in cells(lines[j0 + n]) if c]
    ys = [y - 4 - j for j in range(7)]
    for k, n in pos.items():
        v = get(n)
        CHECK.setdefault(p, []).append(lines[j0 + n])
        if k == "special":                       # figures for the years the cost-of-sales label and the notes name; blanks dropped
            byy = {2006: {2002: 0, 2001: 1, 2000: 2}, 2007: {2003: 0, 2002: 1, 2001: 2, 2000: 3},
                   2008: {2004: 0, 2003: 1, 2002: 2, 2001: 3, 2000: 4}}[y]
            assert len(v) == len(byy), (y, lines[j0 + n])
            for yy in ys:
                out[k][yy] = v[byy[yy]] if yy in byy else 0.0
        else:
            assert len(v) == 7, (y, k, lines[j0 + n])
            for yy, x in zip(ys, v):
                out[k][yy] = x
    # income from continuing operations, diluted EPS and shares: the rows whose arithmetic holds, in the table's order
    cand = [(n, get(n)) for n in range(8, 36) if all(NUMCELL.match(c.replace("$ ", "").replace("$", "")) for c in cells(lines[j0 + n]) if c)]
    # the summary's later rows are full (seven years) rows: income before taxes less taxes plus Henkel-Ecolab's equity earnings
    full = [(n, v) for n, v in cand if len(v) == 7]
    # (interest expense is full[0]; pre-tax income full[1]; taxes full[2]; income full[3])
    ni = full[3]
    eps_rows = [(n, v) for n, v in full if max(v) < 3]
    eps = eps_rows[2]                            # basic continuing, basic net, diluted continuing, diluted net (as reported), adjusted
    shr = [(n, v) for n, v in full if n > eps[0] + 4 and min(v) > 200 and max(v) / min(v) < 1.1][1]   # basic, then diluted
    for k, (n, v) in (("ni", ni), ("eps", eps), ("sh", shr)):
        CHECK.setdefault(p, []).append(lines[j0 + n])
        for yy, x in zip(ys, v):
            out[k][yy] = x
    unit = 1000.0 if y == 2006 else 1.0          # the FY2006 report is in thousands
    for k in out:
        if k != "eps":
            out[k] = {yy: x / unit for yy, x in out[k].items()}
    for yy in range(y - 10, y + 1):              # identities
        assert abs(out["us"][yy] + out["intl"][yy] - out["total"][yy]) < 0.21, (y, yy, "sales")
        assert abs(out["total"][yy] - out["cogs"][yy] - out["sga"][yy] - out["special"][yy] - out["oi"][yy]) < 0.31, (y, yy, "income")
        assert abs(out["ni"][yy] / out["sh"][yy] - out["eps"][yy]) < 0.0062, (y, yy, "EPS", out["ni"][yy] / out["sh"][yy], out["eps"][yy])
    return out


SUM = {y: summary(y) for y in (2006, 2007, 2008)}
quote(D[2006], "Results for 2004 through 1996 have been restated to reflect the effect of retroactive application of SFAS No. 123R")
quote(D[2006], "All per share, shares outstanding and market price data reflect the two-for-one stock splits declared in 2003 and 1997.")
quote(D[2006], "The former Henkel-Ecolab joint venture is included as a consolidated subsidiary effective November 30, 2001.")
# special charges inside cost of sales, as the summary's own label gives them (thousands)
quote(D[2006], "Cost of sales (including special charges (income) of $(106) in 2004, $(76) in 2003 and $8,977 in 2002, $(566) in 2001 and "
      "$1,948 in 2000)")
CS = {2004: -0.106, 2003: -0.076, 2002: 8.977, 2001: -0.566, 2000: 1.948}
assert [SUM[2006]["eps"][y] for y in range(1996, 2007)] == [0.42, 0.49, 0.56, 0.63, 0.76, 0.68, 0.76, 0.99, 1.09, 1.23, 1.43]
for y in range(1998, 2007):                      # the later summaries repeat every year's EPS: one basis, no seam between vintages
    for w in (2007, 2008):
        if y >= w - 10:
            assert SUM[w]["eps"][y] == SUM[2006]["eps"][y], (w, y)

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04) ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("fc", 1), ("eps", 1), ("sales", 1), ("op_margin", 10), ("gross_margin", 10))}


def rt(k, y, f, value, raw):
    RT[k]["values"][str(y)] = value
    RT[k]["raw"][str(y)] = {"source": SID[f], **raw}


# fixed-currency sales: the segment table's total at management's fixed rates, before the 'Effect of foreign currency translation' row,
# each pair of years from the latest annual report public on 2008-01-04 that tabulates both; 2002 is left out: the FY2003 report says
# Europe's first consolidation makes the 2002 comparison 'not meaningful' and prints no fixed-currency change without it
FC = {}
_v = S(D[1998], "Total 1,897,528 1,611,165 1,454,716", "1,897,528", "1,611,165", "1,454,716")
FC[1997] = (1998, _v[2], _v[1], "Net sales, Total before the effect of foreign currency translation, 1998 1997 1996: 1,897,528 1,611,165 1,454,716")
_v = S(D[1999], "Total 2,073,612 1,876,758 1,592,717", "2,073,612", "1,876,758", "1,592,717")
FC[1998] = (1999, _v[2], _v[1], "Net sales, Total before the effect of foreign currency translation, 1999 1998 1997: 2,073,612 1,876,758 1,592,717")
for y, f, hdr in ((1999, 2000, r"^Operating Segment Performance"), (2000, 2001, r"^Operating Segment Performance"),
                  (2001, 2002, r"^Operating Segment Performance"), (2003, 2004, r"^Sales by Operating Segment"),
                  (2004, 2005, r"^(?i:Sales by (Operating|Reportable) Segment)")):
    c, ct = row(D[f], r"Consolidated", hdr, n=3)
    e, et = row(D[f], r"Effect of foreign currency translation", hdr, n=3)
    t = [r_ for r_ in (row(D[f], r"Total", hdr, n=3, nth=k) for k in (1, 2, 3)) if abs(r_[0][0] + e[0] - c[0]) < 2][0]
    assert all(abs(t[0][j] + e[j] - c[j]) < 2 for j in range(3)), (y, f)
    i_ = f - y                                    # the column of year y (the report's columns are f, f-1, f-2)
    FC[y] = (f, t[0][i_ + 1], t[0][i_], t[1])
for y in (2005, 2006):                            # the FY2006 report's table, in millions
    c, ct = row(D[2006], r"Consolidated", r"^SALES BY REPORTABLE SEGMENT", n=3)
    e, et = row(D[2006], r"Effect of foreign currency translation", r"^SALES BY REPORTABLE SEGMENT", n=3)
    t, tt = row(D[2006], r"Total", r"^SALES BY REPORTABLE SEGMENT", n=3)
    assert all(abs(t[j] + e[j] - c[j]) < 1.01 for j in range(3))
    FC[y] = (2006, t[2006 - y + 1], t[2006 - y], tt)
for y, (f, a_, b_, rows_) in sorted(FC.items()):
    rt("fc", y, f, pct2(a_, b_), {"sales_fixed": [a_, b_], "rows": rows_})
quote(D[2003], "European operations have been excluded in the percent change for 2002 since they were consolidated for the first time in 2002, "
      "making the percentage comparison not meaningful.")
s6 = SUM[2006]
gp = lambda y: s6["total"][y] - s6["cogs"][y] + CS.get(y, 0.0)          # special charges in cost of sales left out
ox = lambda y: s6["oi"][y] + s6["special"][y] + CS.get(y, 0.0)          # operating income before every special charge the summary lists
_r2, _r2t = row(D[2003], r"Consolidated \(excluding Europe in 2002\)", r"^Sales Growth Information")
for y in range(1997, 2007):
    rt("eps", y, 2006, pct2(s6["eps"][y - 1], s6["eps"][y]), {"eps": [s6["eps"][y - 1], s6["eps"][y]],
                                                             "rows": "the eleven-year summary, diluted, continuing operations, as reported"})
    if y == 2002:                                 # the company's own comparable figure (Europe left out)
        rt("sales", y, 2003, _r2[1], {"published_pct": _r2[1], "rows": _r2t})
    else:
        rt("sales", y, 2006, pct2(s6["total"][y - 1], s6["total"][y]), {"net_sales_m": [s6["total"][y - 1], s6["total"][y]],
                                                                       "rows": "the eleven-year summary, net sales, total"})
    for k, fn in (("op_margin", ox), ("gross_margin", gp)):
        m0, m1 = round(fn(y - 1) / s6["total"][y - 1] * 100, 2), round(fn(y) / s6["total"][y] * 100, 2)
        rt(k, y, 2006, round((m1 - m0) * 100 + 0.0, 1), {"margin_pct": [m0, m1], "rows": "the eleven-year summary, before the special "
                                                                                         "charges it lists"})
for k, r_ in RT.items():
    vals = sorted(r_["values"].values())
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    worst, best = vals[0], vals[-1]
    rr = lambda x, u=r_["unit"]: math.floor(x / u + 0.5) * u
    r_["thresholds"] = {"BEAR": rr(worst + (worst - med)), "BASE": rr(worst), "BULL": rr(med), "XBULL": rr(best)}

# ── the prints ──
SI = r"^CONSOLIDATED STATEMENT OF INCOME"
SEG = r"^OPERATING SEGMENT INFORMATION"
# special gains and charges by quarter, this year and a year ago: the statement's line, and the part of cost of sales the 2009 releases
# list (restructuring); a blank or a dash is nil. Checked: net sales less cost of sales, SG&A and the line is operating income
SPECIAL = {"Q1 2007": ((0, 0), (0, 0)), "Q2 2007": ((0, 0), (0, 0)), "Q3 2007": ((27.8, 0), (0, 0)), "Q4 2007": ((-8.1, 0), (0, 0)),
           "Q1 2008": ((1.9, 0), (0, 0)), "Q2 2008": ((-19.3, 0), (0, 0)), "Q3 2008": ((11.8, 27.8), (0, 0)),
           "Q4 2008": ((31.5, -8.1), (0, 0)), "Q1 2009": ((26.5, 1.9), (8.0, 0)), "Q2 2009": ((25.0, -19.3), (0.1, 0)),
           "Q3 2009": ((5.4, 11.8), (1.3, 0))}
SPECIAL_ROWS = {"Q3 2007": ["Special Charges | 27.8 | 27.8"], "Q4 2007": ["Special charges (gains) | (8.1) | – | 19.7 | –"],
                "Q1 2008": ["Special gains and charges | 1.9 | -"], "Q2 2008": ["Special (gains) and charges | (19.3) | — | (17.4) | —"],
                "Q3 2008": ["Special (gains) and charges | 11.8 | 27.8 | (5.6) | 27.8"],
                "Q4 2008": ["Special (gains) and charges | 31.5 | (8.1) | 25.9 | 19.7"],
                "Q1 2009": ["Special charges (1) | 26.5 | 1.9", "Restructuring | 8.0 | —", "Total special charges | 34.5 | 1.9"],
                "Q2 2009": ["Special (gains) and charges (1) | 25.0 | (19.3) | 51.5 | (17.4)", "Restructuring | 0.1 | — | 8.1 | —",
                            "Total | 25.1 | (19.3) | 59.6 | (17.4)"],
                "Q3 2009": ["Special (gains) and charges (1) | 5.4 | 11.8 | 56.9 | (5.6)", "Restructuring | 1.3 | — | 9.4 | —",
                            "Total | 6.7 | 11.8 | 66.3 | (5.6)"]}
# what each release says of fixed-currency sales, in its own words
WORDS = {"Q1 2007": "measured in fixed currencies, sales rose 9%", "Q2 2007": "measured in fixed currencies, sales rose 8%",
         "Q3 2007": "measured in fixed currencies, sales rose 7%",
         "Q4 2007": "When measured in fixed currencies, sales rose 8%; excluding the effects of acquisitions and divestitures, fixed currency "
                    "sales rose 7%.",
         "Q1 2008": "measured in fixed currencies, sales rose 11%. Fixed currency sales increased 6% when adjusted for acquisitions.",
         "Q2 2008": "measured in fixed currencies, sales rose 8%. Fixed currency sales increased 5% excluding acquisitions.",
         "Q3 2008": "measured in fixed currencies, sales rose 10%. Fixed currency sales increased 7% excluding acquisitions and divestitures.",
         "Q4 2008": "measured in fixed currencies, sales rose 7%. Excluding acquisitions and divestitures, fixed currency sales increased 5%.",
         "Q1 2009": "excluding the impact of a change in distributor incentive programs, fixed currency sales were flat to the prior year",
         "Q2 2009": "fixed currency sales were level with the prior year", "Q3 2009": "fixed currency sales were level with the prior year"}
STATED = {"Q1 2007": 9, "Q2 2007": 8, "Q3 2007": 7, "Q4 2007": 8, "Q1 2008": 11, "Q2 2008": 8, "Q3 2008": 10, "Q4 2008": 7, "Q1 2009": None,
          "Q2 2009": 0, "Q3 2009": 0}
OFF_ONE = {"Q2 2008"}                             # the table gives +8.6%, the sentence says 8% (noted on the print)
PF = r"(Pro forma diluted net income per share from |share from )?ongoing operations"
PRINTS = []
for q in REL:
    p, sid = RP[q], REL[q][0]
    qn, fy = int(q[1]), int(q[3:])
    ns_, t1 = row(p, r"Net [Ss]ales", SI)
    cs_, t2 = row(p, r"Cost of [Ss]ales( \(1\))?", SI)
    sg_, t3 = row(p, r"Selling, [Gg]eneral and [Aa]dministrative [Ee]xpenses", SI)
    oi_, t4 = row(p, r"Operating [Ii]ncome", SI)
    ep_, t5 = row(p, r"Diluted( [Nn]et [Ii]ncome per [Cc]ommon [Ss]hare)?", SI)
    sh_, t6 = row(p, r"Diluted", SI, after=r"(?i)^Weighted-average common shares outstanding")
    (sp, sp0), (sc, sc0) = SPECIAL[q]
    rows_ = [t1, t2, t3] + [quote(p, s) for s in SPECIAL_ROWS.get(q, [])] + [t4, t5, t6]
    for j, s_ in ((0, sp), (1, sp0)):
        assert abs(ns_[j] - cs_[j] - sg_[j] - s_ - oi_[j]) < 0.21, (q, j, ns_[j] - cs_[j] - sg_[j] - s_, oi_[j])
    off = 2 if q == "Q2 2007" else 0              # the Q2 2007 segment table leads with the first quarter's two columns
    us_, t7 = row(p, r"Total", SEG)
    in_, t8 = row(p, r"International", SEG)
    ef_, t9 = row(p, r"Effect of [Ff]oreign [Cc]urrency [Tt]ranslation", SEG)
    fc, fc0 = round(us_[off] + in_[off], 1), round(us_[off + 1] + in_[off + 1], 1)
    assert abs(fc + ef_[off] - ns_[0]) < 0.21 and abs(fc0 + ef_[off + 1] - ns_[1]) < 0.21, (q, "the segments add to net sales")
    rows_ += [t7, t8, t9]
    fcp = pct1(fc0, fc)
    if STATED[q] is not None:
        r_ = math.floor(abs(fcp) + 0.5) * (1 if fcp >= 0 else -1)
        assert (r_ == STATED[q]) != (q in OFF_ONE), (q, fcp, STATED[q])
        assert abs(fcp - STATED[q]) < 1
    words = quote(p, WORDS[q])
    # EPS excluding special gains and charges and discrete tax items: the release's own table (none in Q1 2007; the text in Q2 2007)
    col = {1: 0, 2: 1, 3: 3, 4: 5}[qn]
    if q == "Q1 2007":
        eps, eps0 = ep_[0], ep_[1]
    elif q == "Q2 2007":
        quote(p, "Excluding a benefit from tax audit settlements, earnings per share rose 17% to $0.42.")
        eps, eps0 = 0.42, ep_[1]
    elif fy == 2007:
        v, t = row(p, PF, r"^SUPPLEMENTAL DILUTED")
        eps, eps0 = v[col], ep_[1]
        rows_.append(t)
    else:
        v0, t0 = row(p, PF, r"^SUPPLEMENTAL DILUTED")
        v, t = row(p, PF, r"^SUPPLEMENTAL DILUTED", nth=2)
        eps, eps0 = v[col], v0[col]
        rows_ += [t0, t]
    raw = {"rev_m": ns_[0], "rev_prior_m": ns_[1], "cogs_m": cs_[0], "cogs_prior_m": cs_[1], "oi_m": oi_[0], "oi_prior_m": oi_[1],
           "special_m": sp, "special_prior_m": sp0, "special_cogs_m": sc, "special_cogs_prior_m": sc0, "eps_q": eps, "eps_q_prior": eps0,
           "eps_gaap": ep_[0], "eps_gaap_prior": ep_[1], "dil_sh_m": sh_[0], "fc_m": fc, "fc_prior_m": fc0}
    oix, oix0 = oi_[0] + sp + sc, oi_[1] + sp0 + sc0
    m, m0 = round(oix / ns_[0] * 100, 2), round(oix0 / ns_[1] * 100, 2)
    g, g0 = round((ns_[0] - cs_[0] + sc) / ns_[0] * 100, 2), round((ns_[1] - cs_[1] + sc0) / ns_[1] * 100, 2)
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"], "release_time": SOURCES[sid]["filed"],
          "release": SOURCES[sid]["published"], "raw": raw, "sales_b": round(ns_[0] / 1000, 4), "sales_pct": pct1(ns_[1], ns_[0]),
          "fc_pct": fcp, "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1), "gross_margin": g,
          "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": eps, "eps_q_prior": eps0, "eps_pct": pct1(eps0, eps),
          "diluted_shares_m": sh_[0], "rows": rows_, "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"}
    tot, tot0 = sp + sc, sp0 + sc0
    sgn = lambda x: f"a ${abs(x):.1f}M net {'charge' if x > 0 else 'gain'}" if x else "none"
    pr["note"] = (f"special gains and charges {sgn(tot)} (a year ago {sgn(tot0)}); diluted EPS ${ep_[0]:.2f} as reported (${ep_[1]:.2f} a year "
                  f"ago); the release: '{words}'" + ("; its segment table gives +8.6%" if q == "Q2 2008" else ""))
    PRINTS.append(pr)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["eps_q"] for q in REL] == [0.35, 0.42, 0.49, 0.40, 0.39, 0.47, 0.55, 0.45, 0.33, 0.50, 0.61]
assert [P[q]["eps_q_prior"] for q in REL] == [0.30, 0.36, 0.43, 0.34, 0.35, 0.42, 0.49, 0.40, 0.39, 0.47, 0.55]
quote(RP["Q3 2007"], "EPS excluding discrete tax benefit and special arbitration charge +14% to $0.49")
quote(RP["Q4 2007"], "excluding discrete tax benefits and special gains and charges, +18% to $0.40")
quote(RP["Q4 2008"], "Pro forma EPS $0.45, +13%, excluding discrete tax items and special gains and charges")
quote(RP["Q3 2009"], "Record pro forma EPS +11% to $0.61, excluding special gains and charges and discrete tax items")

# a Q4 print's full-year actuals: they extend the history from the release until the 10-K (the rollover rule)
for q, y, e_, sp in (("Q4 2007", 2007, 1.66, 19.7), ("Q4 2008", 2008, 1.86, 25.9)):
    p = RP[q]
    ns_, _ = row(p, r"Net sales", SI)
    oi_, _ = row(p, r"Operating income", SI)
    pt_, _ = row(p, r"Income before income taxes", SI)
    tx_, _ = row(p, r"Provision for income taxes", SI)
    sh_, _ = row(p, r"Diluted", SI, after=r"(?i)^Weighted-average common shares outstanding")
    ep_, _ = row(p, r"Diluted( net income per common share)?", SI)
    us_, _ = row(p, r"Total", SEG)
    in_, _ = row(p, r"International", SEG)
    v, t = row(p, PF, r"^SUPPLEMENTAL DILUTED", nth=1 if y == 2007 else 2)
    assert v[6] == e_ and len(v) == 7, (q, v)
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": e_, "revenue_usd_b": round(ns_[2] / 1000, 4),
        "diluted_shares_m": sh_[2], "op_margin": round((oi_[2] + sp) / ns_[2] * 100, 2),
        "pretax_margin": round(pt_[2] / ns_[2] * 100, 2),
        "pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported ({P[q]['source']})",
        "tax_rate": round(tx_[2] / pt_[2], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(ns_[3], ns_[2]), "fc_growth": pct1(us_[3] + in_[3], us_[2] + in_[2]),
        "normalization_note": f"FY{y % 100:02d} ${e_:.2f}, the {q} release's figure excluding special gains and charges and discrete tax "
                              f"items (GAAP ${ep_[2]:.2f})",
        "rows": [t]}

# ── the history vintages ──
COMPANY = {2007: (1.66, "EC15", "the Q4 2007 release's $1.66 excluding special gains and charges and discrete tax items (GAAP $1.70)"),
           2008: (1.86, "EC19", "the Q4 2008 release's $1.86 excluding special gains and charges and discrete tax items (GAAP $1.80)")}
assert SUM[2008]["eps"][2007] == 1.70 and SUM[2008]["eps"][2008] == 1.80
GEN = "Ecolab develops and markets premium products and services for the hospitality, foodservice, {} and industrial markets."
RISK = "Our results depend upon the continued vitality of the markets we serve:"
for y in TK:
    assert "cyclical" not in (text(TK[y])[0] + text(D[y])[0]).lower(), y       # no 10-K of the range calls the business cyclical
DIVQ = {2006: ("2006 | 0.1000 | 0.1000 | 0.1000 | 0.1150 | 0.4150", 0.115), 2007: ("2007 | $0.1150 | $0.1150 | $0.1150 | $0.1300 | $0.4750", 0.13),
        2008: ("2008 | $0.1300 | $0.1300 | $0.1300 | $0.1400 | $0.5300", 0.14)}
DIVW = {2006: "In 2006, we increased our indicated annual dividend rate for the fifteenth consecutive year.",
        2007: "In 2007, we increased our indicated annual dividend rate for the 16th consecutive year.",
        2008: "In 2008, we increased our indicated annual dividend rate for the 17th consecutive year."}
BUY = {2006: "As of December 31, 2006, approximately 12.9 million shares remained to be purchased under these authorizations.",
       2007: "As of December 31, 2007, approximately 4.7 million shares remained to be purchased under this authorization.",
       2008: "As of December 31, 2008, approximately 3.9 million shares remain to be purchased under this authorization."}
GR = {2006: [("Cleaning & Sanitizing | 2,152 | 1,952 | 1,797", "2,152", "1,952"), ("Other Services | 411 | 375 | 339", "411", "375"),
             ("International | 2,261 | 2,137 | 2,038", "2,261", "2,137")],
      2007: [("Cleaning & Sanitizing | $2,351 | $2,152 | $1,952 | 9% | 10%", "$2,351", "$2,152"), ("Other Services | 450 | 411 | 375 | 10 | 9", "450", "411"),
             ("International | 2,522 | 2,372 | 2,245 | 6 | 6", "2,522", "2,372")],
      2008: [("Cleaning & Sanitizing | $ 2,661 | $ 2,351 | $ 2,152 | 13% | 9%", "$ 2,661", "$ 2,351"), ("Other Services | 469 | 450 | 411 | 4 | 10", "469", "450"),
             ("International | 2,975 | 2,794 | 2,630 | 6 | 6", "2,975", "2,794")]}
SEGN = ["U.S. Cleaning & Sanitizing", "U.S. Other Services", "International"]
VINT = []
for y in (2006, 2007, 2008):
    p, sid = D[y], SID[y]
    s_ = SUM[y]
    yrs = range(y - 9, y + 1)
    pub_ = SOURCES[sid]["published"]
    eps = {k: s_["eps"][k] for k in yrs}
    srcs = {k: sid for k in yrs}
    for k, (e_, es, _) in COMPANY.items():
        if k in eps:
            eps[k], srcs[k] = e_, es
    pt_, _ = row(p, r"Income before income taxes", r"(?i)^CONSOLIDATED STATEMENT OF INCOME", n=3)
    tx_, _ = row(p, r"Provision for income taxes", r"(?i)^CONSOLIDATED STATEMENT OF INCOME", n=3)
    ocf, _ = row(p, r"Cash provided by operating activities", n=3)
    cap, _ = row(p, r"Capital expenditures", n=3)
    k_ = 1000.0 if y == 2006 else 1.0
    pt, tx, oc, cp = pt_[0] / k_, tx_[0] / k_, ocf[0] / k_, -cap[0] / k_
    fa = P[f"Q4 {y}"]["fy_actual"] if y > 2006 else None
    opm = round((s_["oi"][y] + s_["special"][y] + (CS.get(y, 0.0))) / s_["total"][y] * 100, 2)
    if fa:
        assert opm == fa["op_margin"], (y, opm, fa["op_margin"])
    gr = []
    for name, (line, a_, b_) in zip(SEGN, GR[y]):
        x1, x0 = typed(p, line, a_, b_)
        gr.append([name, round(x1 / 1000, 3), pct1(x0, x1)])
    fcg = fa["fc_growth"] if fa else pct1(row(D[2006], r"Total", r"^SALES BY REPORTABLE SEGMENT", n=3)[0][1],
                                         row(D[2006], r"Total", r"^SALES BY REPORTABLE SEGMENT", n=3)[0][0])
    general = quote(TK[y], GEN.format("health care" if y == 2008 else "healthcare"))
    risk = quote(TK[y], RISK).rstrip(":")
    comp = quote(TK[y], "Our competitive market is made up of numerous national, regional and local competitors.")
    norm = "diluted EPS from continuing operations as reported, 1997-2004 restated for SFAS No. 123R" if y == 2006 else \
        "diluted EPS from continuing operations as reported, the years to 2004 restated for SFAS No. 123R; the company's figure excluding " \
        "special gains and charges and discrete tax items where a release prints one: " + "; ".join(
            f"FY{k % 100:02d} {COMPANY[k][2]}" for k in sorted(COMPANY) if k <= y)
    VINT.append({
        "published": pub_, "sources": [sid] + sorted({x for x in srcs.values() if x != sid}, key=lambda s: int(s[2:])),
        "company": "Ecolab Inc.", "exchange": "NYSE",
        "business_line": "Cleaning, sanitizing, pest elimination, maintenance and repair products and services for hospitality, foodservice, "
                         "health care and industrial markets",
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
        "eps_normalized": {str(k): eps[k] for k in yrs}, "eps_published": {str(k): SOURCES[srcs[k]]["published"] for k in yrs},
        "eps_sources": {str(k): srcs[k] for k in yrs}, "normalization": norm,
        "revenue_usd_b": {str(k): round(s_["total"][k] / 1000, 4) for k in yrs},
        "diluted_shares_m": {str(k): round(s_["sh"][k], 1) for k in yrs}, "shares_published": {str(k): pub_ for k in yrs},
        "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": opm,
        "prev_fy_op_margin_note": f"FY{y % 100:02d} operating income before special gains and charges on net sales ({sid})",
        "prev_fy_pretax_margin": round(pt / s_["total"][y] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
        "tax_rate": round(tx / pt, 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "prev_fy_sales_growth": pct1(s_["total"][y - 1], s_["total"][y]), "prev_fy_fc_growth": fcg,
        "dividend_annual": round(DIVQ[y][1] * 4, 2),
        "dividend_note": f"${DIVQ[y][1]:.4g} a quarter, the rate declared for the fourth quarter of {y}: '{quote(p, DIVW[y])}' ({sid})",
        "dividend_row": quote(p, DIVQ[y][0]),
        "groups": gr, "groups_basis": f"{y} net sales by reportable segment at management's fixed currency rates",
        "why": f"'{general}' A risk factor: '{risk}'; another: '{comp}' No Ecolab 10-K of FY2006-FY2008 calls the business cyclical",
        "ocf_b": round(oc / 1000, 4), "capex_b": round(cp / 1000, 4), "fcf_b": round((oc - cp) / 1000, 4), "fcf_label": f"FY{y % 100:02d}",
        "cash_return_text": quote(p, BUY[y])[:-1], "pe_window_start": None})
assert abs(VINT[0]["dividend_annual"] - 0.46) < 1e-9 and VINT[1]["dividend_annual"] == 0.52 and VINT[2]["dividend_annual"] == 0.56

# ── guides: the fiscal-year EPS range excluding special gains and charges and discrete tax items (the company's basis for every range
# from the Q2 2007 release); sales are guided in words and the next quarter's gross margin and SG&A ratio as components: text only ──
G = []


def guide(fy, doc, sid, p, quotes, lo, hi, note, sales=None, comp=None):
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quote": " ".join(quote(p, s) for s in quotes),
         "eps_guide": [lo, hi], "eps_guide_note": note}
    hay = g["quote"].replace("–", "-").replace("—", "-")
    assert f"{lo:.2f}" in hay and f"{hi:.2f}" in hay, (doc, fy)
    if sales:
        g["rev_words"] = quote(p, sales)
    if comp:                                      # (quarter, gross margin, SG&A ratio) as the release prints them
        for s in comp[1:]:
            quote(p, s)
        g["q_components"] = f"{comp[0]} gross margin and SG&A ratio: '{comp[1]}', '{comp[2]}'"
    G.append(g)


XS = "excluding special gains and charges and discrete tax items"
guide(2007, "Q1 2007 release", "EC12", RP["Q1 2007"], ["For the full year ending December 31, 2007, Ecolab now expects diluted earnings per share in "
      "the $1.63-$1.66 range."], 1.63, 1.66, "as published, no special item announced")
guide(2007, "Q2 2007 release", "EC13", RP["Q2 2007"], ["For the full year ending December 31, 2007, Ecolab now expects diluted earnings per share in "
      "the $1.64-$1.66 range, excluding the $0.02 per share impact of the second quarter tax benefit."], 1.64, 1.66,
      "excluding the second quarter's tax benefit")
guide(2007, "Q3 2007 release", "EC14", RP["Q3 2007"], ["For the full year ending December 31, 2007, Ecolab expects diluted earnings per share in the "
      "$1.65-$1.66 range; this forecast excludes special gains and charges."], 1.65, 1.66, "excluding special gains and charges",
      "Ecolab expects sales for both domestic and international operations (in fixed currencies) to increase in the fourth quarter 2007 over the "
      "fourth quarter 2006.",
      ("Q4 2007", "Gross margins are expected to be 50%-51%.", "Selling, general and administrative expenses as a ratio to sales are expected in the "
       "39% range."))
guide(2008, "Q4 2007 release", "EC15", RP["Q4 2007"], ["For the full year ending December 31, 2008, Ecolab expects pro forma diluted earnings per "
      "share, which exclude Special Gains and Charges and discrete tax benefits, in the $1.84-$1.88 range."], 1.84, 1.88, XS,
      "Ecolab expects sales for both domestic and international operations (in fixed currencies) to increase in the first quarter 2008 over the "
      "first quarter 2007.",
      ("Q1 2008", "Gross margins are expected to be 49% to 50%, reflecting the impact of acquisitions.", "Selling, general and administrative "
       "expenses as a ratio to sales are expected in the 39% range."))
guide(2008, "Q1 2008 release", "EC16", RP["Q1 2008"], ["For the full year ending December 31, 2008, Ecolab continues to expect pro forma diluted "
      "earnings per share, which exclude Special Gains and Charges and discrete tax benefits, in the $1.84-$1.88 range."], 1.84, 1.88, XS,
      "Ecolab expects sales for both domestic and international operations (in fixed currencies) to increase in the second quarter 2008 over the "
      "second quarter 2007.",
      ("Q2 2008", "Gross margins are expected to be in a 49% to 50% range.", "Selling, general and administrative expenses as a ratio to sales are "
       "forecast to decline to the 37% to 38% range."))
guide(2008, "Q2 2008 release", "EC17", RP["Q2 2008"], ["Our pro forma earnings per share outlook, which excludes Special Gains and Charges and "
      "discrete tax benefits, is as follows:", "Pro forma EPS | $1.85 - $1.88"], 1.85, 1.88, XS,
      "Ecolab expects sales for both domestic and international operations (in fixed currencies) to increase in the third quarter 2008 over the "
      "third quarter 2007.",
      ("Q3 2008", "Gross Margins | 48% - 49%", "SG&A % of Sales | 36% - 37%"))
guide(2008, "Q3 2008 release", "EC18", RP["Q3 2008"], ["expect pro forma diluted earnings per share, which exclude Special Gains and Charges and "
      "discrete tax items, in the $1.85-$1.87 range."], 1.85, 1.87, XS,
      "Ecolab expects sales for both domestic and international operations (in fixed currencies) to increase in the fourth quarter 2008 over the "
      "fourth quarter 2007.",
      ("Q4 2008", "Gross Margins | 48 - 49%", "SG&A % of Sales | 37 - 38%"))
guide(2008, "8-K of 2009-01-20", "EC23", OUT, ["Ecolab continues to expect pro forma diluted earnings per share, which exclude Special Gains and "
      "Charges and discrete tax items for the year ended December 31, 2008, to be in the $1.85 - $1.87 range"], 1.85, 1.87, XS)
guide(2009, "8-K of 2009-01-20", "EC23", OUT, ["The company also continues to expect pro forma diluted earnings per share, excluding Special Gains "
      "and Charges and discrete tax items, for the year ending December 31, 2009 to rise to the $1.95 - $2.05 per diluted share range."], 1.95,
      2.05, XS)
guide(2009, "Q4 2008 release", "EC19", RP["Q4 2008"], ["Ecolab continues to expect pro forma earnings per share, which exclude Special Gains and "
      "Charges and discrete tax items, for the full year ending December 31, 2009 to be in the $1.95 to $2.05 range."], 1.95, 2.05, XS,
      "Ecolab expects modest sales growth in fixed currencies in the first quarter 2009 over the first quarter 2008; currency translation is "
      "expected to have an unfavorable effect on reported sales.",
      ("Q1 2009", "Gross Margins | 48% - 49%", "SG&A % of Sales | 38% - 39%"))
guide(2009, "Q1 2009 release", "EC20", RP["Q1 2009"], ["Ecolab continues to expect pro forma earnings per share, which exclude special gains and "
      "charges and discrete tax items, for the full year ending December 31, 2009 to be in the $1.95 to $2.05 range."], 1.95, 2.05, XS,
      "Ecolab expects modest sales growth in fixed currencies in the second quarter 2009 over the second quarter 2008; currency translation is "
      "expected to have an unfavorable effect on reported sales.",
      ("Q2 2009", "Gross Margins | 48% - 49%", "SG&A % of Sales | 36% - 37%"))
guide(2009, "Q2 2009 release", "EC21", RP["Q2 2009"], ["Ecolab has tightened its expected pro forma earnings per share forecast, which excludes "
      "special gains and charges and discrete tax items, for the full year ending December 31, 2009 to $1.96 to $2.02 from the previous "
      "forecast of $1.95 to $2.05."], 1.96, 2.02, XS,
      "Ecolab expects third quarter 2009 fixed currency sales to be similar to the third quarter 2008.",
      ("Q3 2009", "Gross Margins | 50% - 51%", "SG&A % of Sales | 35% - 36%"))
guide(2009, "Q3 2009 release", "EC22", RP["Q3 2009"], ["Ecolab has narrowed the range for its pro forma earnings per share forecast, which excludes "
      "special gains and charges and discrete tax items, for the full year ending December 31, 2009 to $1.98 to $2.01 from the previous "
      "forecast of $1.96 to $2.02."], 1.98, 2.01, XS,
      "Ecolab expects fourth quarter 2009 fixed currency sales to show a modest gain over the fourth quarter 2008.",
      ("Q4 2009", "Gross Margins | 50% - 51%", "SG&A % of Sales | approx. 37%"))

# the splits inside the ten-year P/E window: every per-share figure used was published after both (the vintages restate them)
quote(D[2003], "on June 6, 2003, we paid a two-for-one stock split in the form of a 100 percent stock dividend to shareholders of record on May 23, "
      "2003.")
SPLITS = [{"effective": "1998-01-16", "ratio": 2, "source": "EC9",
           "quote": quote(D[2006], "the two-for-one stock splits declared in 2003 and 1997")},
          {"effective": "2003-06-09", "ratio": 2, "source": "EC6", "quote": quote(D[2003], "we paid a two-for-one stock split in the form of a "
                                                                                 "100 percent stock dividend")}]
LISTINGS = [{"exchange": "NYSE", "symbol": "ECL", "source": "EC14", "published": SOURCES["EC14"]["published"],
             "quote": quote(RP["Q3 2007"], "Ecolab Inc. (NYSE: ECL)")}]
# Yahoo's series (on today's share basis) against the summaries' annual price ranges: the highs and lows of the range's own years
PXR = {2007: (52.78, 37.01), 2006: (46.40, 33.64), 2005: (37.15, 30.68), 2004: (35.59, 26.12), 2008: (52.35, 29.56)}
quote(D[2008], "Annual common stock price range | 52.35-29.56 | 52.78-37.01 | 46.40-33.64 | 37.15-30.68")
q_ = chart["indicators"]["quote"][0]
for y, (hi, lo) in PXR.items():
    ix = [i for i, t in enumerate(chart["timestamp"]) if dt.datetime.fromtimestamp(t + off, dt.timezone.utc).year == y
          and q_["high"][i] is not None]
    yh, yl = max(q_["high"][i] for i in ix), min(q_["low"][i] for i in ix)
    assert abs(yh / hi - 1) < 0.015 and abs(yl / lo - 1) < 0.015, (y, yh, hi, yl, lo)

facts = {
    "_doc": "Ecolab Inc. (NYSE: ECL, CIK 31462): dated facts for the 2008-2009 retrospective, generated by retro/generators/ecl/gen_ecl.py "
            "from the company's own filings; every value carries its source and the source's publication date (EDGAR acceptance time, "
            "retro/README.md 'ECL'). Read by retro/build_ecl.py.",
    "ticker": "ECL",
    "sources": {k: SOURCES[k] for k in sorted(SOURCES, key=lambda s: int(s[2:]))},
    "splits": SPLITS, "listings": LISTINGS, "company_names": [], "history_vintages": VINT, "prints": PRINTS, "guides": G, "dividends": [],
    "events": [], "rule_t": RT,
}
for s in SOURCES.values():
    assert s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "ECL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_ecl.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(G)} guides; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}")
for k, r_ in RT.items():
    print(f"  rule T {k}: {r_['values']} -> {r_['thresholds']}")
