#!/usr/bin/env python3
"""Generate retro/facts/CL.json (2008-2009) from Colgate-Palmolive Company's own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the converted HTML filings from its labelled row of a named table (the row text is
kept in the fact and written to the verbatim checklist); in the plain-text 10-Ks (FY1997-FY2001) it is typed once with the snippet that
holds it, asserted present. Every rate, margin, change and rule-T value is computed, never typed; every quoted sentence is asserted word
for word in its own filing and written to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31
are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 21665 <dir>
    python3 retro/tools/edgar.py fetch 21665 <dir> --from 1998-01-01 --to 2006-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 21665 <dir> --from 2006-10-01 --to 2009-12-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 21665 <dir> --acc 0001193125-06-011241

    python3 -I retro/generators/cl/gen_cl.py --filings <dir> [--out retro/facts/CL.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cl.json

A later range adds its own generator that extends the sheet (gen_cl_2010.py and so on).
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
CIK = 21665
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("CL")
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
    line = re.sub(r"\(([\d.,]+) \| (?:\)%?|%\))", r"(\1)", line)
    return [c.strip() for c in line.split("|")]


NUMCELL = re.compile(r"^\(?-?[\d,]+(\.\d+)?%?\)?%?$|^[—–-]%?$")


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
TK_ = {  # the 10-Ks: id, accession, what it supports
    1997: ("CL1", "0000940180-98-000317", "rule T: 1997's sales growth without currency and volume growth"),
    1998: ("CL2", "0000950130-99-001795", "rule T: 1997's margins, 1998's sales growth without currency and volume growth"),
    1999: ("CL3", "0000950130-00-001590", "rule T: 1998's margins, 1999's growth; 1997's diluted shares; the 1999 split"),
    2000: ("CL4", "0000950130-01-500364", "rule T: 1999's margins, 2000's growth; 1998's diluted shares"),
    2001: ("CL5", "0000950130-02-001698", "rule T: 2000's margins, 2001's growth; 1999's diluted shares"),
    2002: ("CL6", "0000950130-03-002310", "rule T: 2001's margins, 2002's growth; 2000's diluted shares"),
    2003: ("CL7", "0001193125-04-040431", "rule T: 2002's margins, 2003's volume and price; 2001's diluted shares"),
    2004: ("CL8", "0001193125-05-037145", "rule T: 2003's margins, 2004's volume and price; 2002's diluted shares"),
    2005: ("CL9", "0001193125-06-038891", "rule T: 2005's volume and price, 1996's net sales; 2003's diluted shares"),
    2006: ("CL10", "0001193125-07-038190", "history vintage FY2006 (1997-2006); rule T"),
    2007: ("CL11", "0001193125-08-041526", "history vintage FY2007 (1998-2007)"),
    2008: ("CL12", "0001193125-09-041029", "history vintage FY2008 (1999-2008)"),
}
D, SID = {}, {}
for y, (sid, acc, sup) in TK_.items():
    # the main document: converted rows for the HTML filings, the plain text itself for FY1997-FY2001
    D[y] = path(acc, "10-K__*.rows.txt") if y >= 2002 else path(acc, {1997: "10-K405__1", 1998: "10-K405__1", 1999: "10-K405__1",
                                                                      2000: "10-K405__d10k405.txt", 2001: "10-K__d10k.txt"}[y])
    SID[y] = src(sid, acc, f"Colgate-Palmolive Company FY{y} {ROWS[acc][2]}", sup)
REL = {  # the earnings releases (8-K Item 2.02, exhibit 99)
    "Q4 2005": ("CL13", "0001193125-06-011241"), "Q4 2006": ("CL14", "0001193125-07-015853"),
    "Q1 2007": ("CL15", "0001193125-07-089519"), "Q2 2007": ("CL16", "0001193125-07-161177"), "Q3 2007": ("CL17", "0001193125-07-228938"),
    "Q4 2007": ("CL18", "0001193125-08-016125"), "Q1 2008": ("CL19", "0001193125-08-096385"), "Q2 2008": ("CL20", "0001157523-08-005958"),
    "Q3 2008": ("CL21", "0001157523-08-008594"), "Q4 2008": ("CL22", "0001157523-09-000626"), "Q1 2009": ("CL23", "0001157523-09-003203"),
    "Q2 2009": ("CL24", "0001157523-09-005351"), "Q3 2009": ("CL25", "0001157523-09-007405")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99*.rows.txt")
    src(sid, acc, f"Colgate-Palmolive {q} earnings release (8-K Item 2.02, exhibit 99)",
        {"Q4 2005": "2004's and 2005's results excluding restructuring and other items", "Q4 2006": "2006's results excluding restructuring, "
         "a gain and the adoption of SFAS 123R"}.get(q, f"the {q} print: the income statement as reported and excluding restructuring and other "
                                                       "items, the components of the sales change, the outlook in words"))
TQ = {"Q1 2007": ("CL26", "0001193125-07-091705"), "Q1 2008": ("CL27", "0001193125-08-097148"), "Q1 2009": ("CL28", "0001193125-09-094469")}
QP = {}
for q, (sid, acc) in TQ.items():
    QP[q] = path(acc, "10-Q__*.rows.txt")
    src(sid, acc, f"Colgate-Palmolive {q} 10-Q", "the annualized common stock dividend")


# ── the Historical Financial Summary (each 10-K: ten years) ──
def summary(y):
    """A vintage's ten fiscal years to y: net sales, net income and diluted EPS as reported; the footnote cells '(3)' are dropped."""
    p = D[y]
    lines = text(p)[2]
    i0 = [k for k, ln in enumerate(lines) if ln.startswith("Historical Financial Summary")][-1]
    assert " | ".join(str(k) for k in range(y, y - 10, -1)) in lines[i0:i0 + 5], (y, lines[i0:i0 + 5])
    out = {}
    for k, rx in (("total", r"Net sales(\(\d\))? \|"), ("ni", r"Net income \|"), ("eps", r"Per share, diluted \|")):
        ln = next(x for x in lines[i0:i0 + 12] if re.match(rx, x))
        CHECK.setdefault(p, []).append(ln)
        v = [num(c) for c in cells(ln)[1:] if c and not re.fullmatch(r"\(\d\)", c)]
        assert len(v) == 10, (y, k, v)
        out[k] = {y - j: v[j] for j in range(10)}
        out[k + "_row"] = ln
    return out


SUM = {y: summary(y) for y in (2005, 2006, 2007, 2008)}
for w in (2007, 2008):                           # the later summaries repeat every year's figures: one basis, no seam between vintages
    for k in ("total", "ni", "eps"):
        assert all(SUM[w][k][y] == SUM[2006][k][y] for y in range(w - 9, 2007)), (w, k)
quote(D[2006], "All share and per share amounts have been restated to reflect the 1999 and 1997 two-for-one stock splits.")
quote(D[2006], "Net sales amounts for 2001 and prior have been revised to reflect the reclassification of certain sales incentives and "
      "promotional expenses from selling, general and administrative expenses to a reduction of net sales and cost of sales in accordance with "
      "new accounting standards.")

# diluted shares: each year from the EPS note of the latest 10-K read that reports it
SH, SHSRC = {}, {}
for y, snip in ((1999, "Diluted EPS............. $936.0  638.8  $1.47 $846.1  648.4  $1.30 $737.2  650.3  $1.13"),
                (2000, "Diluted EPS............. $1,063.4  627.3    $1.70   $936.0  638.8    $1.47   $846.1  648.4    $1.30"),
                (2001, "Diluted EPS........ $1,146.2    607.7      $1.89   $1,063.4    627.3      $1.70   $936.0    638.8      $1.47")):
    w = [t.replace("$", "") for t in re.sub(r"\.{3,}", " ", snip).split()[2:]]
    v = S(D[y], snip, *w)
    for j in range(3):
        SH[y - j], SHSRC[y - j] = v[3 * j + 1], y
        assert abs(v[3 * j] / v[3 * j + 1] - v[3 * j + 2]) < 0.0051
for y in range(2002, 2009):
    v, _ = row(D[y], r"Diluted EPS", n=9)
    for j in range(3):
        assert abs(v[3 * j] / v[3 * j + 1] - v[3 * j + 2]) < 0.0051, (y, j)
        assert (y - j) not in SH or SH[y - j] == v[3 * j + 1], (y, j)
        SH[y - j], SHSRC[y - j] = v[3 * j + 1], y
        assert v[3 * j + 2] == SUM[max(y, 2005)]["eps"][y - j]


# ── the income statement as reported and excluding restructuring and other items (table 1: the quarter; table 2: the year) ──
# (columns, this year's excluding, last year's as reported, last year's excluding)
T1 = {"Q1 2007": (7, 3, 4, 6), "Q2 2007": (6, 2, 3, 5), "Q3 2007": (7, 3, 4, 6), "Q4 2007": (7, 2, 3, 6), "Q1 2008": (7, 2, 3, 6),
      "Q2 2008": (6, 2, 3, 5), "Q3 2008": (7, 2, 3, 6), "Q4 2008": (6, 2, 3, 5), "Q1 2009": (4, 0, 1, 3), "Q2 2009": (4, 0, 1, 3),
      "Q3 2009": (4, 0, 1, 3)}
T2 = {"Q4 2006": (8, 4, 5, 7), "Q4 2007": (8, 3, 4, 7), "Q4 2008": (7, 2, 3, 6)}


def statement(p, table, cols):
    n, ce, pr, pe = cols
    out, rows_ = {}, []
    tab = rf"^Table {table}$"
    for k, rx in (("rev", r"Net sales"), ("cogs", r"Cost of sales"), ("gp", r"Gross profit"), ("oi", r"Operating profit"),
                  ("pt", r"Income before income taxes"), ("tx", r"Provision for income taxes"), ("ni", r"Net income")):
        v, t = row(p, rx, tab, n=n)
        out[k], rows_ = (v[0], v[ce], v[pr], v[pe]), rows_ + [t]
    v, t = row(p, r"Diluted", tab, n=n)
    out["eps"], rows_ = (v[0], v[ce], v[pr], v[pe]), rows_ + [t]
    v, t = row(p, r"Diluted", tab, after=r"^Average common shares outstanding", n=n)
    out["sh"], rows_ = (v[0], v[ce], v[pr], v[pe]), rows_ + [t]
    gm, t = row(p, r"Gross profit margin", tab)
    om, t_ = row(p, r"Operating profit margin", tab)
    want = [0, 1, 2, 3] if len(gm) == 4 else [0, 2, 3]
    for j in range(4):
        assert abs(out["rev"][j] - out["cogs"][j] - out["gp"][j]) < 0.11 + (out["rev"][0] == int(out["rev"][0])), (p, j)
        assert abs(out["ni"][j] / out["sh"][j] - out["eps"][j]) < 0.0125, (p, j, out["ni"][j] / out["sh"][j], out["eps"][j])
    for m, j in zip(gm, want):                    # the printed margins, to their tenth
        assert abs(out["gp"][j] / out["rev"][j] * 100 - m) < 0.0751, (p, j, m)
    for m, j in zip(om, want):
        assert abs(out["oi"][j] / out["rev"][j] * 100 - m) < 0.0751, (p, j, m)
    return out, rows_


def components(p, organic_col, months=False):
    """The Total Company row of the Geographic Sales Analysis: as reported, excluding divestments, (organic,) volume, pricing, exchange."""
    v, t = row(p, r"Total Company", r"^Geographic Sales Analysis")
    k = 6 if organic_col else 5
    v = v[k:2 * k] if months else v[:k]
    if not organic_col:
        v = v[:2] + [None] + v[2:]
    rep, exd, org, vol, price, fx = v
    if org is not None:                          # the company's own organic figure is volume plus pricing in every table that prints it
        assert abs(vol + price - org) < 0.01, (p, v)
    assert abs(vol + price + fx - exd) < 1.01, (p, v)
    return {"reported": rep, "ex_divest": exd, "organic_stated": org, "volume": vol, "price": price, "fx": fx}, t


# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04) ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("organic", 1), ("volume", 1), ("sales", 1), ("op_margin", 10), ("gross_margin", 10))}


def rt(k, y, sid, value, raw):
    RT[k]["values"][str(y)] = value
    RT[k]["raw"][str(y)] = {"source": sid, **raw}


# sales growth without currency and divestments: the 10-K's own percentage to 2002; from 2003 its volume plus its price percentages
GROW = {  # year: (sentence, growth without currency as stated, volume) or (sentence, None, volume, price)
    1997: ("Worldwide net sales increased 4% to $9,056.7 in 1997 on volume growth of 7%, reflecting volume increases in every geographic region. "
           "Sales would have grown 8%, excluding the negative effect of foreign exchange declines.", 8, 7),
    1998: ("Worldwide net sales decreased 1% to $8,971.6 in 1998 on volume growth of 3.5%. Sales would have grown 6%, excluding the effect of "
           "foreign exchange declines and divestments.", 6, 3.5),
    1999: ("Worldwide net sales increased 2% to $9,118.2 in 1999 on volume growth of 5%. Net sales would have grown 7% excluding foreign currency "
           "translation.", 7, 5),
    2000: ("Worldwide net sales increased 3% to $9,357.9 in 2000 on volume growth of 6%. Net sales would have grown 7% excluding foreign currency "
           "translation.", 7, 6),
    2001: ("Worldwide net sales increased 1.5%, excluding divestments, to $9,427.8 in 2001 on volume growth of 5.0%. Net sales would have grown "
           "5.5% excluding foreign currency translation.", 5.5, 5),
    2002: ("Worldwide net sales increased 2.5% to $9,294.3 in 2002 on volume growth of 4.5%. Net sales would have grown 5.0% excluding foreign "
           "currency translation.", 5, 4.5),
    2003: ("Worldwide net sales increased 6.5% to $9,903.4 in 2003 on volume growth of 3.5%, increases in net selling prices of 0.5% and a positive "
           "foreign exchange impact of 2.5%.", None, 3.5, 0.5),
    2004: ("a decrease in net selling prices of 1.5% and a positive foreign exchange impact of 3.0%.", None, 6.5, -1.5,
           "Excluding the 2003 divestments of certain European detergent and soap brands and the 2004 divestment of certain detergents in Latin "
           "America, sales increased 8.0% on volume growth of 6.5%."),
    2005: ("an increase in net selling prices of 0.5% and a positive foreign exchange impact of 1.5%.", None, 6.5, 0.5,
           "Excluding the divestment of non-core product lines, sales increased 8.5% on volume growth of 6.5%."),
    2006: ("net selling price increases of 1.5% and a positive foreign exchange impact of 0.5%.", None, 7, 1.5, "sales increased 9.0% in 2006 on "
           "volume growth of 7.0%."),
}
for y, t in GROW.items():
    s_ = " ".join(quote(D[y], x) for x in [t[0]] + list(t[4:]))
    hay = lambda x: any(f"{a}%" in s_ for a in (f"{abs(x):.1f}", f"{abs(x):g}"))
    assert all(hay(x) for x in t[1:4] if x is not None), (y, t)
    raw = {"stated": t[1]} if t[1] is not None else {"volume_pct": t[2], "price_pct": t[3]}
    rt("organic", y, SID[y], round(float(t[1] if t[1] is not None else t[2] + t[3]), 2), {**raw, "rows": s_})
    rt("volume", y, SID[y], round(float(t[2]), 2), {"stated": t[2], "rows": s_})
s5, s6 = SUM[2005], SUM[2006]
assert all(s5["total"][y] == s6["total"][y] for y in range(1997, 2006))
for y in range(1997, 2007):
    t = s5["total"] if y == 1997 else s6["total"]
    rt("sales", y, SID[2005 if y == 1997 else 2006], pct2(t[y - 1], t[y]), {"net_sales_m": [t[y - 1], t[y]],
                                                                           "rows": "the Historical Financial Summary, net sales"})
# the margins: each pair of years from the latest statement (published by 2008-01-04) with both; as reported to 2003, then excluding the 2004
# Restructuring Program and the other items the releases list
MR = {}                                           # 10-K year -> {year: (net sales, cost of sales, operating profit)}
PLAIN = {1998: (("8,971.6", "9,056.7", "8,749.0"), ("4,290.3", "4,461.5", "4,451.1"), ("3,197.1", "3,237.0", "3,052.1"), ("61.2", "72.4", "93.8")),
         1999: (("9,118.2", "8,971.6", "9,056.7"), ("4,224.0", "4,290.3", "4,461.5"), ("3,254.4", "3,197.1", "3,237.0"), ("73.6", "61.2", "72.4")),
         2000: (("9,357.9", "9,118.2", "8,971.6"), ("4,265.5", "4,224.0", "4,290.3"), ("3,299.6", "3,254.4", "3,197.1"), ("52.3", "73.6", "61.2")),
         2001: (("9,427.8", "9,357.9", "9,118.2"), ("4,236.9", "4,265.5", "4,224.0"), ("3,261.6", "3,299.6", "3,254.4"), ("94.5", "52.3", "73.6"))}
for w, (ns, cs, sg, ot) in PLAIN.items():
    a = [S(D[w], f"{lab} {' '.join(v)}", *v) for lab, v in (("Net sales", ns), ("Cost of sales", cs),
                                                          ("Selling, general and administrative expenses", sg), ("Other expense, net", ot))]
    MR[w] = {w - j: (a[0][j], a[1][j], round(a[0][j] - a[1][j] - a[2][j] - a[3][j], 1)) for j in range(3)}
for w in (2002, 2003, 2004):
    n_, c_, o_ = (row(D[w], rx, r"^Consolidated Statements of Income", n=3)[0] for rx in (r"Net sales", r"Cost of sales", r"Operating profit"))
    MR[w] = {w - j: (n_[j], c_[j], o_[j]) for j in range(3)}
# 1997: the operating profit the later 10-Ks call EBIT
assert MR[1998][1997][2] == 1285.8 and MR[1999][1999][2] == 1566.2 and MR[2000][2000][2] == 1740.5 and MR[2001][2001][2] == 1834.8
r5 = {k: row(RP["Q4 2005"], rx, r"^For the (Twelve Months|Year)s? Ended December 31, 2005", n=6) for k, rx in
      (("rev", r"Net sales"), ("cogs", r"Cost of sales"), ("oi", r"Operating profit"), ("eps", r"Diluted"))}
EX5 = {2005: tuple(r5[k][0][2] for k in ("rev", "cogs", "oi")), 2004: tuple(r5[k][0][5] for k in ("rev", "cogs", "oi"))}
assert [r5["eps"][0][j] for j in (0, 2, 3, 5)] == [2.43, 2.64, 2.33, 2.42]
A6, A6R = statement(RP["Q4 2006"], 2, T2["Q4 2006"])
assert A6["eps"] == (2.46, 3.00, 2.43, 2.64)
EX6 = {2006: (A6["rev"][1], A6["cogs"][1], A6["oi"][1]), 2005: (A6["rev"][3], A6["cogs"][3], A6["oi"][3])}
assert EX6[2005] == EX5[2005]
PAIR = {1997: (MR[1998], "CL2"), 1998: (MR[1999], "CL3"), 1999: (MR[2000], "CL4"), 2000: (MR[2001], "CL5"), 2001: (MR[2002], "CL6"),
        2002: (MR[2003], "CL7"), 2003: (MR[2004], "CL8"), 2004: ({2003: MR[2004][2003], 2004: EX5[2004]}, "CL13"), 2005: (EX5, "CL13"),
        2006: (EX6, "CL14")}
for y, (t, sid) in PAIR.items():
    basis = "as reported" if y < 2004 else "excluding the 2004 Restructuring Program and the other items the release lists" + \
        (" (2003 as reported, FY2004 10-K)" if y == 2004 else " and the adoption of SFAS 123R" if y == 2006 else "")
    for k, f in (("gross_margin", lambda x: x[0] - x[1]), ("op_margin", lambda x: x[2])):
        m0, m1 = (round(f(t[z]) / t[z][0] * 100, 2) for z in (y - 1, y))
        rt(k, y, sid, round((m1 - m0) * 100 + 0.0, 1), {"margin_pct": [m0, m1], "rows": f"net sales, cost of sales and operating profit {basis}"})
for k, r_ in RT.items():
    vals = sorted(r_["values"].values())
    n = len(vals)
    assert n == 10
    med = (vals[n // 2 - 1] + vals[n // 2]) / 2
    worst, best = vals[0], vals[-1]
    rr = lambda x, u=r_["unit"]: math.floor(x / u + 0.5) * u
    r_["thresholds"] = {"BEAR": rr(worst + (worst - med)), "BASE": rr(worst), "BULL": rr(med), "XBULL": rr(best)}

# ── the prints ──
WORDS = {  # what each release says of the quarter's sales, in its own words
    "Q1 2007": "Excluding divestments, worldwide sales and unit volume grew 12.5% and 8.5%, respectively.",
    "Q2 2007": "Excluding divestments, worldwide sales and unit volume grew 13.5% and 8.5%, respectively.",
    "Q3 2007": "Excluding divestments, worldwide sales and unit volume grew 13.0% and 6.5%, respectively.",
    "Q4 2007": "Excluding divestments, worldwide sales and unit volume grew 14.0% and 5.5%, respectively.",
    "Q1 2008": "Excluding divestments, worldwide sales and unit volume grew 16.0% and 5.5%, respectively.",
    "Q2 2008": "Global pricing increased 4.5% and foreign exchange added 7.0%.",
    "Q3 2008": "organic sales (excluding foreign exchange, acquisitions and divestments) grew 9.5% worldwide",
    "Q4 2008": "organic sales (excluding foreign exchange, acquisitions and divestments) grew 9.0%",
    "Q1 2009": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 8.0%.",
    "Q2 2009": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 6.0%.",
    "Q3 2009": "Organic sales (excluding foreign exchange, acquisitions and divestments) grew 7.0%."}
ORG_COL = {"Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"}      # the tables with an Organic Sales Change column
EXW = {"Q1 2007": "restructuring charges and other items", "Q2 2007": "restructuring charges", "Q3 2007": "restructuring and SFAS 88 pension charges",
       "Q4 2007": "restructuring charges", "Q1 2008": "restructuring charges", "Q2 2008": "restructuring charges", "Q3 2008": "restructuring charges",
       "Q4 2008": "restructuring charges"}
PRINTS = []
for q in T1:
    p, sid = RP[q], REL[q][0]
    qn, fy = int(q[1]), int(q[3:])
    s_, rows_ = statement(p, 1, T1[q])
    c, ct = components(p, q in ORG_COL)
    words = quote(p, WORDS[q])
    raw = {"rev_m": s_["rev"][0], "rev_prior_m": s_["rev"][2], "ex_rev_m": s_["rev"][1], "ex_rev_prior_m": s_["rev"][3],
           "ex_cogs_m": s_["cogs"][1], "ex_cogs_prior_m": s_["cogs"][3], "ex_oi_m": s_["oi"][1], "ex_oi_prior_m": s_["oi"][3],
           "eps_q": s_["eps"][1], "eps_q_prior": s_["eps"][3], "eps_gaap": s_["eps"][0], "eps_gaap_prior": s_["eps"][2],
           "dil_sh_m": s_["sh"][0], "volume_pct": c["volume"], "price_pct": c["price"], "fx_pct": c["fx"], "ex_divest_pct": c["ex_divest"],
           "organic_stated": c["organic_stated"]}
    mg = lambda a_, b_: round(a_ / b_ * 100, 2)
    g, g0 = mg(raw["ex_rev_m"] - raw["ex_cogs_m"], raw["ex_rev_m"]), mg(raw["ex_rev_prior_m"] - raw["ex_cogs_prior_m"], raw["ex_rev_prior_m"])
    m, m0 = mg(raw["ex_oi_m"], raw["ex_rev_m"]), mg(raw["ex_oi_prior_m"], raw["ex_rev_prior_m"])
    assert abs(pct1(raw["rev_prior_m"], raw["rev_m"]) - c["reported"]) < 0.51, (q, c)          # the table rounds to half points
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": SOURCES[sid]["published"], "release_time": SOURCES[sid]["filed"],
          "release": SOURCES[sid]["published"], "raw": raw, "sales_b": round(raw["rev_m"] / 1000, 4),
          "sales_pct": pct1(raw["rev_prior_m"], raw["rev_m"]), "organic_pct": round(c["volume"] + c["price"], 1), "volume_pct": c["volume"],
          "price_pct": c["price"], "fx_pct": c["fx"], "op_margin": m, "op_margin_bp": round((m - m0) * 100 + 0.0, 1), "gross_margin": g,
          "gross_margin_bp": round((g - g0) * 100 + 0.0, 1), "eps_q": raw["eps_q"], "eps_q_prior": raw["eps_q_prior"],
          "eps_pct": pct1(raw["eps_q_prior"], raw["eps_q"]), "diluted_shares_m": raw["dil_sh_m"], "rows": rows_ + [ct],
          "next_print": f"Q{qn % 4 + 1} {fy + (1 if qn == 4 else 0)} print"}
    src_org = "the release's own organic figure" if c["organic_stated"] is not None else "the release's volume and pricing percentages added"
    eps_note = (f"diluted EPS ${raw['eps_gaap']:.2f} as reported, no restructuring charge this year (${raw['eps_gaap_prior']:.2f} a year ago as reported)"
                if fy == 2009 else f"diluted EPS ${raw['eps_gaap']:.2f} as reported (${raw['eps_gaap_prior']:.2f} a year ago)")
    pr["note"] = f"organic sales growth is {src_org}; {eps_note}; the release: '{words}'"
    PRINTS.append(pr)
P = {p["quarter"]: p for p in PRINTS}
assert [P[q]["eps_q"] for q in T1] == [0.77, 0.84, 0.86, 0.91, 0.90, 0.98, 0.99, 1.00, 0.97, 1.07, 1.12]
assert [P[q]["eps_q_prior"] for q in T1] == [0.68, 0.72, 0.73, 0.78, 0.77, 0.84, 0.86, 0.91, 0.90, 0.98, 0.99]
quote(RP["Q3 2007"], "diluted earnings per share increased 18% to $.86, also a record")
quote(RP["Q1 2009"], "The Company adopted FASB Statement No. 160")

# a Q4 print's full-year actuals: they extend the history from the release until the 10-K (the rollover rule)
ITEMS = {2007: "restructuring charges and other items (the Latin American bleach business gain, tax adjustments, a product recall, an SFAS 88 pension charge)",
         2008: "restructuring charges"}
FYA = {}
for q, y in (("Q4 2007", 2007), ("Q4 2008", 2008)):
    p, sid = RP[q], REL[q][0]
    s_, rows_ = statement(p, 2, T2[q])
    c, ct = components(p, q in ORG_COL, months=True)
    FYA[y] = s_
    P[q]["fy_actual"] = {
        "fy": y, "fy_label": f"FY{y % 100:02d}", "eps_normalized": s_["eps"][1], "revenue_usd_b": round(s_["rev"][0] / 1000, 4),
        "diluted_shares_m": s_["sh"][0], "op_margin": round(s_["oi"][1] / s_["rev"][1] * 100, 2),
        "pretax_margin": round(s_["pt"][0] / s_["rev"][0] * 100, 2),
        "pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported ({sid})",
        "tax_rate": round(s_["tx"][0] / s_["pt"][0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "sales_growth": pct1(s_["rev"][2], s_["rev"][0]), "organic_growth": round(c["volume"] + c["price"], 1),
        "normalization_note": f"FY{y % 100:02d} ${s_['eps'][1]:.2f}, the {q} release's figure excluding {ITEMS[y]} (GAAP ${s_['eps'][0]:.2f})",
        "rows": rows_ + [ct]}
assert FYA[2007]["eps"] == (3.20, 3.38, 2.46, 2.91) and FYA[2008]["eps"] == (3.66, 3.87, 3.20, 3.38)
# the Q4 2007 release prints 2006 anew, without its one-offs only (the stock option expense stays in): it replaces the $3.00 from its date
P["Q4 2007"]["fy_actual"]["prior_eps"] = {
    "fy": 2006, "eps": 2.91, "was": 3.00,
    "note": "FY06 restated to $2.91 by the Q4 2007 release, which excludes restructuring charges and the Canadian bleach business gain only"}

# ── the history vintages ──
COMPANY = {2004: (2.42, "CL13", "the Q4 2005 release's $2.42 excluding restructuring charges (GAAP $2.33)"),
           2005: (2.64, "CL13", "the Q4 2005 release's $2.64 excluding restructuring charges, gains on brand sales, a pension remeasurement charge and "
                                "the tax on repatriated earnings (GAAP $2.43)"),
           2006: (3.00, "CL14", "the Q4 2006 release's $3.00 excluding restructuring charges, the Canadian bleach business gain and the adoption of "
                                "SFAS 123R (GAAP $2.46)"),
           2007: (3.38, "CL18", f"the Q4 2007 release's $3.38 excluding {ITEMS[2007]} (GAAP $3.20)"),
           2008: (3.87, "CL22", "the Q4 2008 release's $3.87 excluding restructuring charges (GAAP $3.66)")}
LATER06 = (2.91, "CL18", "the Q4 2007 release's $2.91 excluding restructuring charges and the Canadian bleach business gain (GAAP $2.46)")
for y, (e_, *_x) in COMPANY.items():              # the AAPL FY2002 test and its mirror: no year's reported EPS is under half, or over double, its figure
    assert 0.5 < SUM[max(y, 2006)]["eps"][y] / e_ < 2, y
for y in (2006, 2007, 2008):
    assert "cyclical" not in text(D[y])[0].lower() and "commodity business" not in text(D[y])[0].lower(), y
GEN = "is a leading consumer products company whose products are marketed in over 200 countries and territories throughout the world."
WHO = {2006: GEN, 2007: GEN, 2008: GEN}
RISK = "We face vigorous competition around the world, including from other large, multinational consumer product companies, some of which have greater resources than we do."
COMP = {2006: "The Company’s products are sold in a highly competitive global marketplace which is experiencing increased trade concentration",
        2007: "The Company’s products are sold in a highly competitive global marketplace, which is experiencing increased trade concentration",
        2008: "The Company’s products are sold in a highly competitive global marketplace, which is experiencing increased trade concentration"}
RAWM = "Raw and packaging material commodities such as resins, tallow, corn and soybeans are subject to wide price variations."
BUY = {2006: "Under the 2006 Program, the Company is authorized to purchase up to 30 million shares of the Company’s common stock.",
       2007: "The 2008 Program authorizes the repurchase of up to 30 million shares of the Company’s common stock.",
       2008: "The 2008 Program authorizes the repurchase of up to 30 million shares of the Company’s common stock."}
DIVQ = {2006: 0.32, 2007: 0.36, 2008: 0.40}
SEG = ["North America", "Latin America", "Europe/South Pacific", "Greater Asia/Africa", "Pet Nutrition"]
VINT = []
for y in (2006, 2007, 2008):
    p, sid, s_ = D[y], SID[y], SUM[y]
    yrs = range(y - 9, y + 1)
    pub_ = SOURCES[sid]["published"]
    eps, srcs, notes = {k: s_["eps"][k] for k in yrs}, {k: sid for k in yrs}, []
    for k, c_ in COMPANY.items():
        if k in eps:
            c_ = LATER06 if k == 2006 and y > 2006 else c_
            eps[k], srcs[k] = c_[0], c_[1]
            notes.append(f"FY{k % 100:02d} {c_[2]}")
    three = lambda rx, a_=r"^Consolidated Statements of Income": row(p, rx, a_, n=3)[0]
    pt, tx = three(r"Income before income taxes"), three(r"Provision for income taxes")
    oc, cp = three(r"Net cash provided by operations", r"^Consolidated Statements of Cash Flows"), three(r"Capital expenditures", r"^Consolidated Statements of Cash Flows")
    dv, dvt = row(p, r"December 31", r"^Dividends Paid Per Common Share", n=2)
    assert dv[0] == DIVQ[y]
    gr = []
    for name in SEG:
        v, _ = row(p, name + r"(\(\d\))?", r"^Worldwide Net Sales by Business Segment and Geographic Region$", n=3)
        gr.append([name, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(x[1] for x in gr) - s_["total"][y] / 1000) < 0.0004, (y, gr)
    fa = P[f"Q4 {y}"]["fy_actual"] if y > 2006 else None
    opm = fa["op_margin"] if fa else round(A6["oi"][1] / A6["rev"][1] * 100, 2)
    orgg = fa["organic_growth"] if fa else RT["organic"]["values"]["2006"]
    who, risk, comp, rawm = quote(p, WHO[y]), quote(p, RISK), quote(p, COMP[y]), quote(p, RAWM)
    shp = {k: SID[max(w for w in range(2002 if k > 1999 else 1999, y + 1) if w - 2 <= k <= w)] if k > 1999 else SID[k + 2] for k in yrs}
    VINT.append({
        "published": pub_, "sources": [sid] + sorted({x for x in list(srcs.values()) + list(shp.values()) if x != sid}, key=lambda s: int(s[2:])),
        "company": "Colgate-Palmolive Company", "exchange": "NYSE",
        "business_line": "Oral care, personal care and home care products, and pet nutrition (Hill's)",
        "fiscal_year_ends": {str(k): f"{k}-12-31" for k in yrs},
        "eps_normalized": {str(k): eps[k] for k in yrs}, "eps_published": {str(k): SOURCES[srcs[k]]["published"] for k in yrs},
        "eps_sources": {str(k): srcs[k] for k in yrs},
        "normalization": "diluted EPS as reported, at the company's figure excluding one-off items where a release prints one: " + "; ".join(notes),
        "revenue_usd_b": {str(k): round(s_["total"][k] / 1000, 4) for k in yrs},
        "diluted_shares_m": {str(k): SH[k] for k in yrs}, "shares_published": {str(k): SOURCES[shp[k]]["published"] for k in yrs},
        "fy_label": f"FY{y % 100:02d}", "prev_fy_op_margin": opm,
        "prev_fy_op_margin_note": f"FY{y % 100:02d} operating profit excluding the items above on net sales ({REL[f'Q4 {y}'][0]})",
        "prev_fy_pretax_margin": round(pt[0] / s_["total"][y] * 100, 2),
        "prev_fy_pretax_margin_note": f"FY{y % 100:02d} income before income taxes on net sales, as reported",
        "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"FY{y % 100:02d} provision for income taxes on income before income taxes",
        "prev_fy_sales_growth": pct1(s_["total"][y - 1], s_["total"][y]), "prev_fy_organic_growth": orgg,
        "dividend_annual": round(DIVQ[y] * 4, 2),
        "dividend_note": f"${DIVQ[y]:.2f} a quarter, the rate paid in the fourth quarter of {y} ({sid})", "dividend_row": dvt,
        "groups": gr, "groups_basis": f"{y} net sales by operating segment, as reported",
        "why": f"a leading consumer products company: Colgate '{who.rstrip('.')}'; a risk factor: '{risk}'; and '{comp}'. Material costs move margins: "
               f"'{rawm}' The FY{y} 10-K does not contain the word cyclical",
        "ocf_b": round(oc[0] / 1000, 4), "capex_b": round(-cp[0] / 1000, 4), "fcf_b": round((oc[0] + cp[0]) / 1000, 4), "fcf_label": f"FY{y % 100:02d}",
        "cash_return_text": quote(p, BUY[y])[:-1], "pe_window_start": None})
assert [v["dividend_annual"] for v in VINT] == [1.28, 1.44, 1.60]

# ── dividends: the annualized rate from the first filing that states it (no 8-K declares one) ──
DIV = []
for q, s, a_ in (("Q1 2007", "In the first quarter of 2007, the Company increased the annualized common stock dividend by 13% to $1.44 per share", 1.44),
                 ("Q1 2008", "In the first quarter of 2008, the Company increased the annualized common stock dividend by 11% to $1.60 per share", 1.60),
                 ("Q1 2009", "In the first quarter of 2009, the Company increased the annualized common stock dividend by 10% to $1.76 per share", 1.76)):
    sid = TQ[q][0]
    DIV.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": round(a_ / 4, 4), "quote": quote(QP[q], s), "note": f"the {q} 10-Q"})

# ── guides: words, and a range for the gross margin (a component): text only ──
G = []


def guide(fy, q, eps=None, gm=None):
    sid = REL[q][0]
    g = {"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": f"{q} release"}
    if eps:
        g["eps_words"] = quote(RP[q], eps)
    if gm:
        g["gm_words"] = quote(RP[q], gm)
    G.append(g)


guide(2007, "Q4 2006", None, "for the full year 2006 gross profit margin grew 110 basis points, and is expected to increase that amount or more in 2007")
guide(2007, "Q1 2007", "we will deliver double-digit earnings per share growth for the year, excluding restructuring charges and other items",
      "we expect gross profit margin excluding restructuring charges to be up in the high end of our targeted range of 75 to 125 basis points for the year")
guide(2007, "Q2 2007", "we will deliver double-digit earnings per share growth for 2007",
      "We expect gross profit margin, excluding restructuring charges, to be up within our targeted range of 75 to 125 basis points for this year and next year as well")
for y in (2007, 2008):
    guide(y, "Q3 2007", "we will deliver double-digit earnings per share growth for the balance of 2007 and full year 2008",
          "We expect gross profit margin, excluding restructuring charges, to be up within our targeted range of 75 to 125 basis points for this year and next year as well")
guide(2008, "Q4 2007", "we will again deliver our planned double-digit earnings per share growth in 2008",
      "We expect gross profit margin, excluding restructuring charges, to be up within our targeted range of 75 to 125 basis points for the year")
guide(2008, "Q1 2008", "achieve our expectations of double-digit earnings per share growth in 2008",
      "we expect gross profit margin for 2008, excluding restructuring charges, to be flat to slightly up versus a record 2007")
guide(2008, "Q2 2008", "solid, good quality, mid-teens earnings per share growth in 2008",
      "We are now forecasting gross profit margin to be down by approximately the same amount for the remainder of the year.")
guide(2009, "Q2 2008", "we anticipate another year of solid double-digit earnings per share growth in 2009 with gross profit margin up versus 2008")
guide(2008, "Q3 2008", "we are comfortable with external profit expectations for the fourth quarter and full year 2008",
      "we are forecasting less of a decline in the fourth quarter")
guide(2009, "Q3 2008", "we anticipate another year of double-digit earnings per share growth in 2009",
      "we are optimistic that gross profit margin for full year 2009 will be up solidly versus 2008")
guide(2009, "Q4 2008", "we are comfortable with external profit expectations for the first quarter and full year 2009",
      "gross profit margin for full year 2009 should be up nicely versus 2008")
guide(2009, "Q1 2009", "we are comfortable with external profit expectations for both the second quarter and the year",
      "gross profit margin should increase as the year progresses and be up at least at the high end of our targeted range of 75 to 125 basis points for the "
      "full year 2009")
guide(2009, "Q2 2009", "we are comfortable with external profit expectations for both the third quarter and the year",
      "We expect gross profit margin should be up at or above the high end of our targeted range of 75 to 125 basis points for the full year 2009.")
guide(2009, "Q3 2009", "we are comfortable with external profit expectations for both the fourth quarter and the year",
      "We expect gross profit margin should be at around the same level in the fourth quarter as it was this quarter.")
guide(2010, "Q3 2009", "we anticipate another year of double-digit earnings per share growth in 2010")

# the split inside the ten-year P/E windows: every per-share figure used was published after it
SPLITS = [{"effective": "1999-07-01", "ratio": 2, "source": "CL3",
           "quote": quote(D[1999], "On May 5, 1999, the Company's Board of Directors approved a two-for-one common stock split effected in the form of a "
                                   "100% stock dividend.")}]
quote(D[1999], "which was distributed June 30, 1999")
LISTINGS = [{"exchange": "NYSE", "symbol": "CL", "source": "CL17", "published": SOURCES["CL17"]["published"],
             "quote": quote(RP["Q3 2007"], "Colgate-Palmolive Company (NYSE:CL)")}]
# the price series on the share basis of the range (Yahoo's times its later factors) against the 10-Ks' quarterly highs and lows (closing
# prices) and year-end closes
q_ = chart["indicators"]["quote"][0]
days_ = [(dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(), i) for i, t in enumerate(chart["timestamp"]) if q_["close"][i] is not None]
fx_ = retro_tool.split_factor(chart, CUT)
worst_px = 0.0
for w in (2006, 2007, 2008):
    for qn, lab in ((1, "March 31"), (2, "June 30"), (3, "September 30"), (4, "December 31")):
        v, _ = row(D[w], lab, r"^Market Price of Common Stock", n=4)
        for y, hi, lo in ((w, v[0], v[1]), (w - 1, v[2], v[3])):
            ix = [i for d_, i in days_ if d_[:4] == str(y) and (int(d_[5:7]) + 2) // 3 == qn]
            e_ = max(abs(max(q_["close"][i] for i in ix) * fx_ / hi - 1), abs(min(q_["close"][i] for i in ix) * fx_ / lo - 1))
            worst_px = max(worst_px, e_)
            assert e_ < 0.0005, (y, qn, max(q_["close"][i] for i in ix) * fx_, hi, min(q_["close"][i] for i in ix) * fx_, lo)
for y, c_ in zip(range(2008, 1998, -1), [num(x) for x in cells(next(x for x in text(D[2008])[2] if x.startswith("Closing price |")))[1:]]):
    i = max((d_, i) for d_, i in days_ if d_[:4] == str(y))[1]
    assert abs(q_["close"][i] * fx_ / c_ - 1) < 0.002, (y, q_["close"][i] * fx_, c_)

facts = {
    "_doc": "Colgate-Palmolive Company (NYSE: CL, CIK 21665): dated facts for the 2008-2009 retrospective, generated by "
            "retro/generators/cl/gen_cl.py from the company's own filings; every value carries its source and the source's publication date "
            "(EDGAR acceptance time, retro/README.md 'CL'). Read by retro/build_cl.py.",
    "ticker": "CL",
    "sources": {k: SOURCES[k] for k in sorted(SOURCES, key=lambda s: int(s[2:]))},
    "splits": SPLITS, "listings": LISTINGS, "company_names": [], "history_vintages": VINT, "prints": PRINTS, "guides": G, "dividends": DIV,
    "events": [], "rule_t": RT,
}
for s in SOURCES.values():
    assert s["published"] <= CUT
out = A.out or os.path.join(REPO, "retro", "facts", "CL.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_cl.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints, {len(G)} guides; checklist "
      f"{sum(map(len, CHECK.values()))} strings -> {ck}; worst quarterly high/low gap {worst_px * 100:.2f}%")
for k, r_ in RT.items():
    print(f"  rule T {k}: {r_['values']} -> {r_['thresholds']}")
