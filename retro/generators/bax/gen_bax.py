#!/usr/bin/env python3
"""Generate retro/facts/BAX.json (2008-2009) from Baxter International Inc.'s own filings (edgar.py's downloads).

Every raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own filing; the row or sentence goes to
the verbatim checklist. Every rate, margin, change and rule-T value is computed. Only filings accepted on or before 2009-12-31 are
downloaded and read. The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 10456 <dir>
    python3 retro/tools/edgar.py fetch 10456 <dir> --from 1997-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 10456 <dir> --from 2002-01-01 --to 2009-12-31 --forms 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 10456 <dir> --from 2006-10-01 --to 2009-12-31 --forms 10-Q 10-Q/A

    python3 -I retro/generators/bax/gen_bax.py <dir> [--check]       # -> retro/facts/BAX.json, <dir>/checklist_bax.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_bax.json

--check compares with the sheet on disk instead of writing it. A later range extends the sheet from a sibling generator that loads this
one's JSON and asserts every earlier fact unchanged. Baxter's fiscal year is the calendar year.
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
_ap.add_argument("filings")
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT, CIK = "2009-12-31", 10456
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("BAX")
TDAYS = sorted({dt.datetime.fromtimestamp(t + chart["meta"]["gmtoffset"], dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT, SOURCES = {}, {}, {}


def path(acc, pat):
    """The converted rows of an HTML exhibit, or the plain text of an exhibit filed as text."""
    hits = glob.glob(os.path.join(SP, "*", acc, pat + "*.rows.txt")) or glob.glob(os.path.join(SP, "*", acc, pat + "*"))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:160])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = re.sub(r"[,$%\s)]", "", t)
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    return -float(t[1:]) if t.startswith("(") else float(t)


NUM = re.compile(r"\(?\$?\s*\(?-?\d[\d,]*\.?\d*\s*\)?%?|\(?\$?\s*\(?\.\d+\)?%?|—|–|--")


def cells(line, plain):
    """[label, number text, ...] of a table row: '|' cells of a converted row (footnote marks dropped), or the columns of a text table."""
    if plain:
        m = re.match(r"^\s*(.*?)(?:\.{2,}|\s{2,}|\s(?=\$))\s*(.*)$", line)
        if not m:
            return [line.strip()]
        return [m.group(1).strip()] + [x.group(0) for x in NUM.finditer(m.group(2).replace("*", ""))]
    out = [c.strip() for c in line.split("|")]
    out = [out[0]] + [c for c in out[1:] if c and not re.fullmatch(r"\)?\s*(\([a-z0-9]\))?\s*", c)]
    return out


def row(p, label, anchor=None, after=None, n=None, pct=True):
    """The first row at or after the line matching `anchor` (then `after`) whose label matches and whose other cells are numbers."""
    plain = not p.endswith(".rows.txt")
    lines, i = text(p)[1], 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cs = cells(lines[k], plain)
        if len(cs) > 1 and re.fullmatch(label, cs[0]) and all(re.fullmatch(r"[\s$(),.\d%—–-]+", c) for c in cs[1:]) and (not n or len(cs) - 1 >= n) and \
                (pct or "%" not in lines[k]):
            CHECK.setdefault(p, []).append(lines[k].strip())
            return [num(c) for c in cs[1:]], re.sub(r"\s+", " ", lines[k].strip())
    raise AssertionError((p, label, anchor, after))


def pub(acc):
    """The date a filing counts from: EDGAR's acceptance time in ET; at or after 16:00, the next trading day; a filing for which EDGAR
    gives a date only counts from that day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0):
        return r[0], f"filed {r[0]} (EDGAR gives the filing date only)"
    if t.hour >= 16:
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET (after the close), so dated the next trading day"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during market hours"
    assert day <= CUT
    return day, when


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Baxter International Inc. {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"
pub_of = lambda sid: SOURCES[sid]["published"]


def prow(p, label, anchor=None, n=2, skip=0):
    """The numbers of a plain-text table row, read after `label` (a regex) wherever it stands in the line; the first such row at or
    after the line matching `anchor` (after `skip` earlier ones)."""
    lines, i = text(p)[1], 0
    if anchor:
        i = next(k for k in range(len(lines)) if re.search(anchor, lines[k]))
    for k in range(i, len(lines)):
        m = re.match(r"^\s*(?:Operations|OPERATIONS|OPERATING RESULTS|Results)?\s*(?:" + label + r")\s*(?=[\s$(]*[\d.(—-])", lines[k])
        if m:
            v = [num(x.group(0)) for x in NUM.finditer(lines[k][m.end():]) if not x.group(0).strip().endswith("%")]
            if len(v) >= n:
                if skip:
                    skip -= 1
                    continue
                CHECK.setdefault(p, []).append(lines[k].strip())
                return v, re.sub(r"\s+", " ", lines[k].strip())
    raise AssertionError((p, label, anchor))


def rrow(p, label, k=0):
    """The k-th row of a converted table whose first cell matches `label`: its amounts (footnote marks and percentages dropped)
    and its percentages (in whole percent, as printed), and the row's text."""
    seen = 0
    for l in text(p)[1]:
        cs = [c.strip() for c in l.split("|")]
        if len(cs) > 2 and re.fullmatch(label, cs[0]):
            l2 = [c for c in cs[1:] if c and not re.fullmatch(r"[1-9A-Z]|\)|%\)|%|pts?\)?", c)]
            if not l2 or not re.match(r"[$(\d.—-]", l2[0]):
                continue
            if seen < k:
                seen += 1
                continue
            CHECK.setdefault(p, []).append(l.strip())
            amt = [num(re.match(r"\(?\$?[\d,.]+\)?|—", c).group(0)) for c in l2 if "%" not in c and re.match(r"\(?\$?[\d,.]+\)?|—", c)]
            pc = [num(c) for c in l2 if "%" in c]
            return amt, pc, re.sub(r"\s+", " ", l.strip())
    raise AssertionError((p, label, k))


# ── the 10-Ks: the annual report is exhibit 13 (fiscal 2003 from its second amendment, the last one) ─────────────────────────
TK = {1997: "0000950131-98-001860", 1998: "0000950131-99-001586", 1999: "0000950131-00-001927", 2000: "0000950131-01-500106",
      2001: "0000950131-02-000882", 2002: "0000950131-03-001306", 2003: "0001193125-05-049548", 2004: "0001193125-05-052405",
      2005: "0000950137-06-002686", 2006: "0000950137-07-002905", 2007: "0000950137-08-002771", 2008: "0000950137-09-001173"}
SUP = {1997: "rule T: fiscal 1997 EPS growth without the charges",
       1998: "rule T: fiscal 1997 net sales, cost and international growth excluding currency",
       1999: "fiscal 1997 EPS without charges and diluted shares; rule T: fiscal 1998 net sales, cost, BioScience (then Blood Therapies) and currency effects",
       2000: "fiscal 1998 EPS without charges and diluted shares; rule T: fiscal 1999 net sales, cost and BioScience",
       2001: "fiscal 1997 net sales; fiscal 1999 diluted shares; rule T: fiscal 2000; the 2001 split",
       2002: "fiscal 2000-2002 EPS without charges; fiscal 1998 net sales; fiscal 2000 diluted shares; rule T: fiscal 2001",
       2003: "fiscal 1999 EPS and net sales; fiscal 2001 diluted shares; rule T: fiscal 2002",
       2004: "fiscal 2000 net sales; fiscal 2002 diluted shares; rule T: fiscal 2003",
       2005: "fiscal 2001 net sales; fiscal 2003 diluted shares; rule T: fiscal 2004",
       2006: "history vintage fiscal 2006 (net sales, cost, shares, segments, cash flows); rule T: fiscal 2005-2006",
       2007: "history vintage fiscal 2007", 2008: "history vintage fiscal 2008"}
D, K10, SID = {}, {}, {}
for i, (y, acc) in enumerate(TK.items(), 1):
    D[y] = path(acc, "EX-13__") if y >= 2003 else glob.glob(os.path.join(SP, "tenk", acc, "EX-13__dex13.txt" if y >= 2000 else "EX-13__[0-9]"))[0]
    SID[y] = src(f"BX{i}", acc, f"FY{y} 10-K{'/A (amendment no. 2)' if y == 2003 else ''}, exhibit 13 (annual report)", SUP[y])
for y in (2006, 2007, 2008):
    K10[y] = path(TK[y], "10-K__")

# ── the Q4 releases that publish a year's EPS without charges, and the quarters' releases ────────────────────────────────────
REL = {"Q4 FY04": ("BX13", "0001193125-05-012719"), "Q4 FY05": ("BX14", "0001275287-06-000388"), "Q4 FY06": ("BX15", "0001275287-07-000290"),
       "Q1 FY07": ("BX16", "0001275287-07-001857"), "Q2 FY07": ("BX17", "0001144204-07-037255"), "Q3 FY07": ("BX18", "0001144204-07-054843"),
       "Q4 FY07": ("BX19", "0000950134-08-001012"), "Q1 FY08": ("BX20", "0000950134-08-006775"), "Q2 FY08": ("BX21", "0000950134-08-012863"),
       "Q3 FY08": ("BX22", "0000950123-08-012896"), "Q4 FY08": ("BX23", "0000950152-09-000459"), "Q1 FY09": ("BX24", "0000950152-09-003788"),
       "Q2 FY09": ("BX25", "0000950123-09-022608"), "Q3 FY09": ("BX26", "0000950123-09-050488")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99")
    src(sid, acc, f"8-K (Item 2.02): {q} earnings release, exhibit 99",
        "the year's diluted EPS from continuing operations without the special charges it lists" if int(sid[2:]) <= 15 else
        f"{q} print: net sales, cost, growth at constant currency, BioScience sales, diluted EPS as reported and without special items; "
        "the guides for the next quarter and the year")
QP = path("0000950137-07-006736", "10-Q__")
src("BX27", "0000950137-07-006736", "10-Q of the quarter ended March 31, 2007", "the first quarterly dividend")

# ── the split inside the window ──────────────────────────────────────────────────────────────────────────────────────────────
splits = [{"effective": "2001-05-31", "ratio": 2, "source": SID[2001],
           "quote": quote(D[2001], "On May 30, 2001, shareholders of record on May 9, 2001 received one additional share of Baxter common stock for each share held on May 9, 2001."), "note": "Yahoo's split date, the first trading day on the new share basis"}]
listings = [{"published": pub_of(SID[2006]), "exchange": "NYSE", "symbol": "BAX", "source": SID[2006],
             "quote": quote(K10[2006], "Common stock, $1.00 par value | New York Stock Exchange Chicago Stock Exchange")}]

# ── five-year tables (net sales, reported diluted EPS) and the statements of income (three years) ───────────────────────────
five, IS = {}, {}
for y in range(2001, 2009):
    if y <= 2002:
        lines = text(D[y])[1]
        k0 = max(k for k, l in enumerate(lines) if re.search(r"(?i)five-year summary of selected", l) and "Consolidated" not in l and k > 1000)
        def five_plain(lab, k0=k0, y=y):
            for l in text(D[y])[1][k0:]:
                m = re.match(r"^\s*" + lab + r"\s+(?=[\s$(]*[\d.])", l)
                if m:
                    v = [num(x.group(0)) for x in NUM.finditer(l[m.end():])]
                    if len(v) == 5:
                        CHECK.setdefault(D[y], []).append(l.strip())
                        return v
            raise AssertionError((y, lab))
        s, e = five_plain("Net sales"), five_plain("Diluted")
    else:
        k0 = max(k for k, l in enumerate(text(D[y])[1]) if re.match(r"(?i)^(Operating Results \(in millions\)|Operating Results \|)", l))
        def five_rows(lab, k0=k0, y=y):
            for l in text(D[y])[1][k0:]:
                cs = [c.strip() for c in l.split("|")]
                if lab in cs[:2]:
                    v = [num(c) for c in cs[cs.index(lab) + 1:] if re.fullmatch(r"\(?\$?[\d,.]+\)?", c)]
                    if len(v) == 5:
                        CHECK.setdefault(D[y], []).append(l.strip())
                        return v
            raise AssertionError((y, lab))
        s, e = five_rows("Net sales"), five_rows("Diluted")
    five[y] = {y - k: {"sales": a_, "eps": b_} for k, (a_, b_) in enumerate(zip(s, e))}
for y in range(1998, 2009):
    if y <= 2002:
        an = r"(?i)^\s*operations\s+net sales\s"
        s, _ = prow(D[y], "Net sales", an, 3)
        c, _ = prow(D[y], "Cost of goods sold", an, 3)
        d, _ = prow(D[y], "Diluted", an, 3)
        if not 250 < d[0] < 700:                     # the per-share row of that name comes first
            for sk in range(1, 6):
                d, _ = prow(D[y], "Diluted", an, 3, sk)
                if 250 < d[0] < 700:
                    break
        pt = tx = [None] * 3
    else:
        s = [five[y][y - k]["sales"] for k in range(3)]
        c, _, _ = rrow(D[y], "Cost of goods sold")
        pt, _, _ = rrow(D[y], r"Income from continuing operations before income taxes.*")
        tx, _, _ = rrow(D[y], "Income tax expense")
        d = next(v for v in (rrow(D[y], "Diluted", k)[0] for k in range(8)) if v[0] > 250)
    assert 250 < d[0] < 700 and len(s[:3]) == len(c[:3]) == len(d[:3]) == 3, (y, s, c, d)
    IS[y] = {y - k: {"sales": s[k], "cost": c[k], "sh": d[k], "pretax": pt[k], "tax": tx[k]} for k in range(3)}
latest5 = lambda y, fy: max(k for k in five if k <= fy and y in five[k])
latestsh = lambda y, fy: max(k for k in IS if k <= fy and y in IS[k])

# ── the company's diluted EPS from continuing operations without the charges each filing lists ──────────────────────────────
quote(D[1999], "Excluding the divestiture gains and the charges for IPR&D, net litigation, and exit and other reorganization costs, as applicable in 1998 and 1997, "
               "earnings per diluted share in 1998 and 1997 would have been $2.34 and $1.99, respectively")
quote(D[2000], "Excluding the cumulative effect of an accounting change in 1999 and the special charges in 2000 and 1998, earnings per diluted share in 2000, 1999 and "
               "1998 were $3.06, $2.64 and $2.38, respectively")
quote(D[2002], "Excluding special charges, net earnings per diluted share from continuing operations, before the cumulative effect of an accounting change, was "
               "$2.00, $1.77 and $1.56 in 2002, 2001 and 2000, respectively")
a04, _, r04 = rrow(RP["Q4 FY04"], "DILUTED EPS FROM CONTINUING OPERATIONS", 1)
assert 1.83 in a04 and 1.69 in a04, a04
quote(RP["Q4 FY05"], "$1.92 per diluted share, an increase of 14 percent over last year")
quote(RP["Q4 FY05"], "OPERATIONS (excluding certain items) $ 1.92(1) $ 1.69(1)")
_, r06 = prow(RP["Q4 FY06"], r"Excluding specified items", None, 4, 1)
_, r05 = prow(RP["Q4 FY06"], r"Excluding specified items", None, 4, 2)
assert r06.endswith("$ 2.23") and r05.endswith("$ 1.92"), (r06, r05)
E = {1997: (1.99, SID[1999]), 1998: (2.38, SID[2000]), 1999: (five[2003][1999]["eps"], SID[2003]), 2000: (1.56, SID[2002]), 2001: (1.77, SID[2002]),
     2002: (2.00, SID[2002]), 2003: (1.83, "BX13"), 2004: (1.69, "BX14"), 2005: (1.92, "BX15"), 2006: (2.23, "BX15")}
assert E[1999][0] == 1.35, E
AD = r"ADJUSTED DILUTED EPS.*"
y07, y08 = rrow(RP["Q4 FY07"], AD, 1)[0][:2], rrow(RP["Q4 FY08"], AD, 1)[0][:2]
assert (y07, y08) == ([2.79, 2.23], [3.38, 2.79]), (y07, y08)
E7 = {**E, 2006: (2.23, "BX19"), 2007: (2.79, "BX19")}
E8 = {**E7, 2007: (2.79, "BX23"), 2008: (3.38, "BX23")}

# ── the three history vintages ───────────────────────────────────────────────────────────────────────────────────────────────
WHY = {2006: "Baxter is a global diversified medical products and services company with expertise in medical devices, pharmaceuticals and biotechnology",
       2007: "As a global diversified healthcare company, Baxter applies a unique combination of expertise in medical devices, pharmaceuticals and biotechnology to create "
             "products that advance patient care worldwide."}
WHY[2008] = WHY[2007].replace("As a global diversified", "As a global, diversified")
RISK = {2006: "If reimbursement for our current or future products is reduced or modified, our business would suffer.",
        2007: "If reimbursement for our current or future products is reduced or modified, our business could suffer."}
RISK[2008] = RISK[2007]
SEGS = {2006: ["BioScience", "Medication Delivery", "Renal"], 2007: ["BioScience", "Medication Delivery", "Renal", "Transition services to Fenwal Inc."]}
SEGS[2008] = SEGS[2007]
BUY = {2006: ("During 2006, the company repurchased 18 million shares for $737 million.", "18 million shares repurchased for $737 million in 2006"),
       2007: ("The company purchased 34 million shares for $1.86 billion in 2007", "34 million shares repurchased for $1.86 billion in 2007"),
       2008: ("The company purchased 32 million shares for $2.0 billion in 2008", "32 million shares repurchased for $2.0 billion in 2008")}
FXV = {2006: ("Foreign exchange did not have a material impact on sales growth in 2006.", 0),
       2007: ("In 2007, foreign exchange benefited sales growth by 5 percentage points", 5),
       2008: ("The impact of foreign currency benefited sales growth by 4 and 5 percentage points in 2008 and 2007, respectively", 4)}
DIVV = {2006: (0.582, None, None),
        2007: (0.87, 0.2175, "In November 2007, the board of directors declared a quarterly dividend of $0.2175 per share ($0.87 per share on an annualized basis)"),
        2008: (1.04, 0.26, "In November 2008, the board of directors declared a quarterly dividend of $0.26 per share ($1.04 per share on an annualized basis)")}
NOTES = {
    1997: "FY97 $1.99 before the 2001 split, the FY1999 10-K's figure without the in-process research and development charge and divestiture gains",
    1998: "FY98 $2.38 before the split, the FY2000 10-K's figure without special charges",
    1999: "FY99 $1.35 as reported in the FY2003 10-K/A, which lists no charge in that year",
    2000: "FY00 $1.56, FY01 $1.77 and FY02 $2.00 the FY2002 10-K's figures without special charges",
    2003: "FY03 $1.83 the Q4 FY04 release's figure without the 2003 restructuring charge", 2004: "FY04 $1.69 the Q4 FY05 release's adjusted diluted EPS",
    2005: "FY05 $1.92 the Q4 FY06 release's adjusted diluted EPS"}
quote(D[2008], "The company increased the quarterly dividend rate by 30% in late 2007 and by an additional 20% in late 2008.")
VINT = []
for fy in (2006, 2007, 2008):
    yrs = range(fy - 9, fy + 1)
    eps = {y: {2006: E, 2007: E7, 2008: E8}[fy][y] for y in yrs}
    f5, fs = {y: latest5(y, fy) for y in yrs}, {y: latestsh(y, fy) for y in yrs}
    cur, prev = IS[fy][fy], IS[fy][fy - 1]
    groups = []
    for s in SEGS[fy]:
        v, _, _ = rrow(D[fy], re.escape(s))
        groups.append([s.replace("Transition services to Fenwal Inc.", "Transition services"), round(v[0] / 1000, 4), pct1(v[1], v[0]) if v[1] else None])
    assert abs(sum(g[1] for g in groups) - cur["sales"] / 1000) < 0.0015, (fy, groups)
    quote(K10[fy], WHY[fy]), quote(K10[fy], RISK[fy]), quote(D[fy], BUY[fy][0]), quote(D[fy], FXV[fy][0])
    for t in (text(K10[fy])[0], text(D[fy])[0]):
        assert "cyclical" not in t.lower(), fy
    ann, qd, dq = DIVV[fy]
    if dq:
        quote(D[fy], dq)
        assert round(qd * 4, 4) == ann
        dnote = f"four times the quarterly rate: '{dq}' ({SID[fy]})"
    else:
        v = rrow(D[fy], "Cash dividends declared per common share")
        assert v[0][0] == 0.582, v
        dnote = f"the annual dividend of fiscal {fy}: '{v[2]}' ({SID[fy]})"
    ocf = rrow(D[fy], "Cash flows from operations")[0][0]
    cl = next(l for l in text(D[fy])[1] if "Capital expenditures (including additions" in l)
    CHECK.setdefault(D[fy], []).append(cl.strip())
    cap = -num([c.strip() for c in cl.split("|") if re.fullmatch(r"\s*\([\d,]+\)\s*", c)][0])
    late = {2006: "FY06 $2.23 the Q4 FY06 release's adjusted diluted EPS",
            2007: "FY06 $2.23 and FY07 $2.79 the Q4 FY07 release's adjusted diluted EPS",
            2008: "FY06 $2.23 the Q4 FY07 release's and FY07 $2.79 and FY08 $3.38 the Q4 FY08 release's adjusted diluted EPS"}[fy]
    own = {SID[fy]} | {e[1] for e in eps.values()} | {SID[k] for k in f5.values()} | {SID[k] for k in fs.values()}
    rep = {y: five[latest5(y, fy)][y]["eps"] for y in yrs}
    VINT.append({
        "fy_label": F(fy), "published": pub_of(SID[fy]), "source": SID[fy], "sources": sorted(own, key=lambda s: int(s[2:])),
        "company": "Baxter International Inc.", "exchange": "NYSE",
        "business_line": "Plasma-based and recombinant proteins, vaccines, intravenous solutions, infusion pumps, anesthesia and dialysis products",
        "eps_normalized": {str(y): eps[y][0] for y in yrs}, "eps_reported": {str(y): rep[y] for y in yrs},
        "eps_published": {str(y): pub_of(eps[y][1]) for y in yrs}, "eps_sources": {str(y): eps[y][1] for y in yrs},
        "revenue_usd_b": {str(y): round(five[f5[y]][y]["sales"] / 1000, 4) for y in yrs},
        "diluted_shares_m": {str(y): IS[fs[y]][y]["sh"] for y in yrs}, "shares_published": {str(y): pub_of(SID[fs[y]]) for y in yrs},
        "normalization": "diluted EPS from continuing operations at the company's figure without the one-off items each filing lists: " +
                         "; ".join([NOTES[y] for y in NOTES if y in yrs] + [late]) + "; as reported " +
                         ", ".join(f"{F(y)} ${rep[y]:.2f}" for y in yrs) + " (the latest 10-K's five-year tables, on the share basis after the split)",
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of goods sold, on net sales, as reported ({SID[fy]})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} income from continuing operations before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} income tax expense on income before income taxes ({SID[fy]})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]), "prev_fy_cc_growth": round(pct1(prev["sales"], cur["sales"]) - FXV[fy][1], 1),
        "prev_fy_cc_note": f"{F(fy)} net sales growth less the points of currency the 10-K states: '{FXV[fy][0]}'",
        "dividend_annual": ann, "dividend_note": dnote,
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": BUY[fy][1], "groups": groups, "groups_basis": f"FY{fy} net sales by segment",
        "why": f"'{WHY[fy].rstrip('.')}' ({SID[fy]}); the risk factors name pricing: '{RISK[fy]}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "pe_window_start": None})

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
REP = "diluted EPS as reported ({})"
ADJ = "adjusted diluted EPS, without {} ({} as reported)"
NOTE = {
    "Q1 FY07": REP.format("the release lists no special item in either quarter"),
    "Q2 FY07": ADJ.format("a restructuring charge", "$0.65"),
    "Q3 FY07": ADJ.format("litigation and in-process research and development charges", "$0.61"),
    "Q4 FY07": ADJ.format("in-process research and development charges", "$0.74"),
    "Q1 FY08": ADJ.format("a charge on infusion pumps", "$0.67") + "; the $0.02 charge for the heparin recall and a $0.02 gain stay in",
    "Q2 FY08": REP.format("no special item in the quarter; the year-ago quarter without its restructuring charge"),
    "Q3 FY08": ADJ.format("charges on infusion pumps, an impairment and in-process research and development", "$0.74"),
    "Q4 FY08": REP.format("no special item in the quarter; the year-ago quarter without its in-process research and development charges"),
    "Q1 FY09": REP.format("no special item in the quarter; the year-ago quarter without its infusion pump charge"),
    "Q2 FY09": REP.format("the release lists no special item in either quarter"),
    "Q3 FY09": ADJ.format("an impairment and an infusion pump charge", "$0.87"),
}
quote(RP["Q1 FY08"], "$19 million ($11 million, or $0.02 per diluted share, on an after-tax basis) related to the company’s recall of heparin sodium injection vial products in the United States.")
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
PRINTS = []
for q in NOTE:
    sid, acc = REL[q]
    p = RP[q]
    qn, fy = int(q[1]), 2000 + int(q[5:])
    if q == "Q1 FY07":                                      # filed as plain text
        s, rs = prow(p, "NET SALES")
        c, rc = prow(p, "COST OF GOODS SOLD")
        rep, rrep = prow(p, "DILUTED EPS")
        e, reps = rep, rrep
        sh, rsh = prow(p, "Diluted")
        tl = next(l for l in text(p)[1] if l.startswith("TOTAL BAXTER"))
        bl = next(l for l in text(p)[1] if l.startswith("Total Bioscience (6)"))
        CHECK.setdefault(p, []).extend([tl.strip(), bl.strip()])
        pcs = lambda l: [num(x) for x in re.findall(r"\(?\d+\)?%", l)]
        tot, tpc, bio, bpc = prow(p, "TOTAL BAXTER")[0], pcs(tl), prow(p, r"Total Bioscience \(6\)")[0], pcs(bl)
        rtot, rbio = (re.sub(r"\s+", " ", x.strip()) for x in (tl, bl))
    else:
        s, _, rs = rrow(p, r"NET SALES")
        c, _, rc = rrow(p, r"COST OF (GOODS SOLD|SALES)( \d)?")
        rep, _, rrep = rrow(p, r"DILUTED EPS( FROM CONTINUING OPERATIONS)?")
        sh, _, rsh = rrow(p, "Diluted")
        try:                                                # the quarter's table comes before the year to date's
            lab = AD
            k = next(i for i, l in enumerate(text(p)[1]) if re.match(AD, l))
            k2 = [i for i, l in enumerate(text(p)[1]) if re.match(r"NET SALES \|", l)]
            assert len(k2) < 2 or k < k2[1]
            e, _, reps = rrow(p, lab)
        except (StopIteration, AssertionError):
            e, reps = rep, rrep
        tot, tpc, rtot = rrow(p, r"(?i)TOTAL BAXTER")
        bio, bpc, rbio = rrow(p, r"Total BioScience ?\d?")
    assert (tot[0], tot[1]) == (s[0], s[1]) and tpc[0] == round(pct1(s[1], s[0])) or abs(tpc[0] - pct1(s[1], s[0])) <= 0.55, (q, tot, s, tpc)
    assert abs(bpc[0] - pct1(bio[1], bio[0])) <= 0.55 and all(x > 500 for x in sh[:2]), (q, bio, bpc, sh)
    assert f"${rep[0]:.2f} as reported" in NOTE[q] or e[0] == rep[0], (q, rep, e, NOTE[q])
    day, when = pub(acc)
    assert "before the open" in when, (q, when)
    released = re.search(r"DEERFIELD, Ill\., ([A-Z][a-z]+\.? \d{1,2})(?:, \d{4})?", text(p)[0]).group(1)
    call = re.search(r"beginning at (\d:\d\d [ap]\.m\.) (C[SD]T)", text(p)[0])
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {released}, {day[:4]} before the open (webcast {call.group(1)} {call.group(2)})",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "cc_pct": tpc[1], "bio_m": bio[0], "bio_prior_m": bio[1],
                  "bio_cc_pct": bpc[1], "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": rep[0], "eps_reported_prior": rep[1], "dil_sh_m": sh[0]},
          "rows": [rs, rc, rtot, rbio, reps, rsh], "next_print": f"{nxt(q)} print", "note": NOTE[q]}
    if qn == 4:
        s2, _, r2 = rrow(p, "NET SALES", 1)
        c2, _, r3 = rrow(p, "COST OF GOODS SOLD", 1)
        pt, _, rpt = rrow(p, "PRE-TAX INCOME", 1)
        tx, _, rtx = rrow(p, "INCOME TAX EXPENSE", 1)
        d2, _, rd2 = rrow(p, "Diluted", 1)
        e2, _, re2 = rrow(p, AD, 1)
        g2, _, rg2 = rrow(p, r"DILUTED EPS( FROM CONTINUING OPERATIONS)?", 1)
        groups = []
        for nm, lab in (("BioScience", r"Total BioScience ?\d?"), ("Medication Delivery", r"Total ?Medication ?Delivery ?\d*"), ("Renal", r"Total Renal ?\d*"),
                        ("Transfusion Therapies", r"Transfusion Therapies ?\d*")):
            v, vp, rv = rrow(p, lab)
            v = v[-2:]
            groups.append([nm, round(v[0] / 1000, 4), pct1(v[1], v[0])])
        assert abs(sum(g[1] for g in groups) - s2[0] / 1000) < 0.0015, (q, groups, s2)
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": e2[0], "revenue_usd_b": round(s2[0] / 1000, 4), "diluted_shares_m": d2[0],
            "gross_margin": margin(c2[0], s2[0]), "pretax_margin": round(pt[0] / s2[0] * 100, 2),
            "pretax_margin_note": f"{F(fy)} pre-tax income on net sales, as reported (charges in)",
            "tax_rate": round(tx[0] / pt[0], 4), "tax_note": f"{F(fy)} income tax expense on pre-tax income",
            "sales_growth": pct1(s2[1], s2[0]), "cc_growth": tpc[3], "groups": groups, "groups_basis": f"FY{fy} net sales by business",
            "normalization_note": f"{F(fy)} the {q} release's adjusted diluted EPS ${e2[0]:.2f}, without the special items it lists (${g2[0]:.2f} as reported)",
            "rows": [r2, r3, rpt, rtx, rd2, re2, rg2]}
        assert s2[0] == IS[fy][fy]["sales"] and d2[0] == IS[fy][fy]["sh"] and c2[0] == IS[fy][fy]["cost"], (q, "the release and the 10-K differ")
    PRINTS.append(pr)
for i, p in enumerate(PRINTS):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=r["cc_pct"], bio_pct=pct1(r["bio_prior_m"], r["bio_m"]),
             bio_cc_pct=r["bio_cc_pct"], gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"], eps_q_prior=r["eps_q_prior"],
             eps_pct=pct1(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
    if i >= 4:                                             # each year-ago column is that quarter's own release
        o = PRINTS[i - 4]["raw"]
        for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("bio_prior_m", "bio_m"), ("eps_q_prior", "eps_q"), ("eps_reported_prior", "eps_reported")):
            assert r[a] == o[b], (p["quarter"], a, r[a], o[b])

# ── the guides: every release guides the next quarter and the fiscal year ────────────────────────────────────────────────────
SP_ = "without special items"
G = [  # release, fiscal year guided, EPS range, its sentence, year's sales range, its sentence, next quarter's sales range, its sentence(s)
    ("Q1 FY07", 2007, (2.60, 2.65), "The company now expects to achieve sales growth of 4 to 5 percent, excluding the impact of foreign exchange, and earnings per diluted share of $2.60 to $2.65, before any special items.",
     (4, 5), None, (3, 4), "For the second quarter of 2007, Baxter expects sales growth of 3 to 4 percent, excluding the impact of foreign exchange"),
    ("Q2 FY07", 2007, (2.65, 2.70), "The company now expects to achieve earnings per diluted share of $2.65 to $2.70, compared to its previous range of $2.60 to $2.65, both excluding special items.",
     (4, 5), "Baxter continues to expect sales growth of 4 to 5 percent for the year, excluding the impact of foreign exchange.",
     (3, 4), "For the third quarter of 2007, Baxter expects sales growth of 3 to 4 percent, excluding the impact of foreign exchange"),
    ("Q3 FY07", 2007, (2.75, 2.77), "The company now expects to achieve earnings per diluted share of $2.75 to $2.77, compared to its previous range of $2.65 to $2.70, both excluding special items.",
     (4, 5), "Baxter continues to expect sales growth, excluding the impact of foreign exchange, of 4 to 5 percent for the year.",
     (2, 3), "For the fourth quarter of 2007, Baxter expects sales growth, excluding the impact of foreign exchange, of 2 to 3 percent"),
    ("Q4 FY07", 2008, (3.10, 3.18), "excluding special items, for full-year 2008 to be $3.10 to $3.18 per diluted share",
     (5, 6), "Looking ahead to full-year 2008, Baxter expects to achieve sales growth, excluding foreign exchange, of 5 to 6 percent.",
     (3, 3), "For the first quarter 2008, the company expects sales, excluding foreign exchange, to grow approximately 3 percent"),
    ("Q1 FY08", 2008, (3.18, 3.24), "Baxter now expects to achieve earnings per diluted share of $3.18 to $3.24, before any special items",
     (5, 6), "The company continues to expect sales growth, excluding the impact of foreign exchange, of 5 to 6 percent.",
     (4, 5), "For the second quarter of 2008, Baxter expects sales growth of 4 to 5 percent, excluding the impact of foreign exchange"),
    ("Q2 FY08", 2008, (3.28, 3.32), "The company expects sales growth for the year, excluding the impact of foreign exchange, of 5 to 6 percent, with earnings per diluted share of $3.28 to $3.32, before any special items.",
     (5, 6), None, (6, 8), "For the third quarter of 2008, Baxter expects sales growth of 6 to 8 percent, excluding the impact of foreign exchange"),
    ("Q3 FY08", 2008, (3.35, 3.37), "For the full year, the company continues to expect sales growth, excluding the impact of foreign exchange, of 5 to 6 percent, and now expects earnings per diluted share of $3.35 to $3.37, before any special items.",
     (5, 6), None, (7, 7), "For the fourth quarter of 2008, Baxter expects sales growth of approximately 7 percent, excluding the impact of foreign exchange"),
    ("Q4 FY08", 2009, (3.70, 3.78), "The company also expects earnings per diluted share of $3.70 to $3.78, before any special items",
     (7, 7), "For the full year, Baxter expects sales, excluding the impact of foreign exchange, to grow approximately 7 percent.",
     (7, 7), "For the first quarter of 2009, Baxter expects sales growth, excluding the impact of foreign exchange, of approximately 7 percent."),
    ("Q1 FY09", 2009, (3.72, 3.78), "the company now expects earnings per diluted share of $3.72 to $3.78, before any special items",
     (7, 7), "For the full year, Baxter expects sales growth, excluding the impact of foreign currency, of approximately 7 percent.",
     (7, 7), "For the second quarter of 2009, Baxter expects sales growth, excluding the impact of foreign currency, of approximately 7 percent."),
    ("Q2 FY09", 2009, (3.76, 3.80), "the company now expects earnings per diluted share of $3.76 to $3.80, before any special items",
     (7, 8), "For the full year, Baxter continues to expect sales growth, excluding the impact of foreign currency, to be approximately 7 to 8 percent.",
     (7, 8), "For the third quarter of 2009, Baxter expects sales growth, excluding the impact of foreign currency, of approximately 7 to 8 percent."),
    ("Q3 FY09", 2009, (3.79, 3.81), "the company expects earnings per diluted share of $3.79 to $3.81, before any special items",
     (7, 8), "For the full year, Baxter expects sales growth, excluding the impact of foreign currency, to increase 7 to 8 percent.",
     (6, 8), "For the fourth quarter of 2009, Baxter expects sales growth, excluding the impact of foreign currency, of 6 to 8 percent."),
]
SIDE = {   # the same guide without the divested Transfusion Therapies business, words only
    "Q3 FY07": "Excluding the Transfusion Therapies business from both the 2006 and 2007 fourth quarters, sales growth (excluding foreign exchange) is expected to approximate 7 percent.",
    "Q4 FY07": "Excluding Transfusion Therapies from both the first quarter of 2007 and 2008, Baxter’s sales growth is expected to approximate 5 percent."}
guides = []
for q, fy, er, eq, yr, yq, qr, qq in G:
    p = RP[q]
    g = {"fy": fy, "published": pub_of(REL[q][0]), "source": REL[q][0], "doc": f"{q} release", "eps_guide": list(er), "eps_guide_note": f"diluted EPS {SP_}",
         "eps_quote": quote(p, eq), "rev_guide_cc": list(yr), "rev_quote": quote(p, yq or eq), "q_guide_cc": list(qr), "q_period": nxt(q), "q_quote": quote(p, qq)}
    assert all(f"${x:.2f}" in eq for x in er) and all(str(x) in (yq or eq) for x in yr) and all(str(x) in qq for x in qr), q
    if q in SIDE:
        g["q_side_quote"] = quote(p, SIDE[q])
    guides.append(g)
assert [g["doc"][:7] for g in guides] == [p["quarter"] for p in PRINTS]

# ── dividends: the first quarterly rate (the later rates enter with the 10-Ks that first state them) ─────────────────────────
dividends = [{"published": pub_of("BX27"), "source": "BX27", "quarterly": 0.1675,
              "quote": quote(QP, "The first quarterly dividend of $0.1675 per share was payable on April 2, 2007 to shareholders of record as of March 10, 2007."),
              "note": "the quarter's dividend, as declared"}]

# ── rule T: the annual changes of fiscal 1997-2006 (the decade of the vintage public on 2008-01-04) ──────────────────────────
Y10 = range(1997, 2007)
QT = {1997: (1998, "Excluding the effect of a stronger U.S. dollar, which impacted sales growth for all segments, international sales growth would have been 12% and 24% in 1998 and 1997, respectively."),
      1998: (1999, "Excluding the effect of changes in currency exchange rates, international sales growth would have been 12 percent in 1998."),
      2000: (2001, "Excluding fluctuations in currency exchange rates,"), 2001: (2002, "Such fluctuations unfavorably impacted sales growth in 2001 by approximately 4 points"),
      2002: (2003, None), 2003: (2004, "Foreign exchange benefited sales growth by 4 percentage points in 2004 and by 5 percentage points in 2003"),
      2004: (2005, "Foreign exchange benefited sales growth by 2 percentage points in 2005 and by 4 percentage points in 2004"),
      2005: (2006, "In 2005, foreign exchange benefited sales growth by 2 percentage points"), 2006: (2006, FXV[2006][0])}
PTS = {1999: 0, 2001: -4, 2002: 0, 2003: 5, 2004: 4, 2005: 2, 2006: 0}
T = {k: {"raw": {}, "values": {}} for k in ("cc", "eps", "sales", "gross_margin", "bio_cc")}


def put(k, y, raw, val):
    T[k]["raw"][str(y)], T[k]["values"][str(y)] = raw, val


quote(D[2000], "Excluding fluctuations in currency exchange rates, which impacted sales growth unfavorably for all three segments, total net sales growth was 12 percent in 2000.")
quote(D[2002], "Fluctuations in currency exchange rates did not have a material impact on consolidated sales growth in 2002.")
BIO = {1998: (1999, "Blood Therapies"), 1999: (2000, "BioScience"), 2000: (2001, "BioScience"), 2001: (2002, "BioScience"), 2002: (2003, "BioScience"),
       2003: (2004, "BioScience"), 2004: (2005, "BioScience"), 2005: (2006, "BioScience"), 2006: (2006, "BioScience")}
BQ = {1998: "Fluctuations in currency exchange rates unfavorably impacted the segment's sales growth in 1998, reducing the percentage growth by approximately two points.",
      1999: "Sales in the BioScience segment increased eight percent and 17 percent in 2000 and 1999, respectively.",
      2000: "Excluding the impact of fluctuations in currency exchange rates, sales growth was 22 percent in 2001 and 14 percent in 2000",
      2001: "Excluding the impact of fluctuations in currency exchange rates, sales growth was 22 percent in 2001 and 14 percent in 2000",
      2002: "BioScience Sales in the BioScience segment increased 11% and 18% in 2002 and 2001, respectively.",
      2003: "Sales in the BioScience segment increased 7% in 2004 and 6% in 2003 (including 4 percentage points in 2004 and 7 percentage points in 2003 relating to the favorable impact of foreign exchange).",
      2004: "Sales in the BioScience segment increased 10% in 2005 and 7% in 2004 (including 1 percentage point in 2005 and 4 percentage points in 2004 relating to the favorable impact of foreign currency fluctuations).",
      2005: "Net sales in the BioScience segment increased 14% in 2006 and 10% in 2005 (with no impact from foreign currency fluctuations in 2006 and a 1 percentage point favorable impact in 2005).",
      2006: "Net sales in the BioScience segment increased 14% in 2006 and 10% in 2005 (with no impact from foreign currency fluctuations in 2006 and a 1 percentage point favorable impact in 2005)."}
BP = {1998: -2, 1999: 0, 2002: 0, 2003: 7, 2004: 4, 2005: 1, 2006: 0}
q97 = quote(D[1997], "Excluding the in-process R&D charges and divestiture gains recorded in 1997, diluted earnings per share from continuing operations (EPS) in 1997 "
                     "would have been $2.21, and the 1997 growth in diluted EPS would have been 7%.")
for y in Y10:
    f = max(k for k in IS if k <= 2006 and y in IS[k] and y - 1 in IS[k])
    a0, a1 = IS[f][y - 1], IS[f][y]
    ns = [a0["sales"], a1["sales"]]
    put("sales", y, {"net_sales_m": ns, "source": SID[f]}, pct2(*ns))
    m = [margin(x["cost"], x["sales"]) for x in (a0, a1)]
    put("gross_margin", y, {"margin_pct": m, "cost_m": [a0["cost"], a1["cost"]], "net_sales_m": ns, "source": SID[f]}, round((m[1] - m[0]) * 100 + 0.0, 1))
    if y in (1997, 1998):                                   # stated for international sales; United States sales carry no currency effect
        us, _ = prow(D[f], "United States", r"(?i)net sales trends", 3)
        intl, _ = prow(D[f], "International", r"(?i)net sales trends", 3)
        k = f - y
        assert us[k + 1] + intl[k + 1] == ns[0] and us[k] + intl[k] == ns[1], (y, us, intl, ns)
        cc = {1997: 24, 1998: 12}[y]
        raw = {"net_sales_m": ns, "us_m": us[k], "intl_prior_m": intl[k + 1], "intl_cc_pct": cc, "source": SID[f], "quote": quote(D[f], QT[y][1])}
        val = round(((intl[k + 1] * (1 + cc / 100) + us[k]) / ns[0] - 1) * 100, 2)
    elif y == 2000:                                         # stated whole
        raw = {"net_sales_m": ns, "stated_pct": 12, "source": SID[2000], "quote": "total net sales growth was 12 percent in 2000"}
        val = 12.0
        quote(D[2000], raw["quote"])
    else:
        fk = {1999: 2000, 2001: 2002, 2002: 2002, 2003: 2004, 2004: 2005, 2005: 2006, 2006: 2006}[y]
        qt = {1999: "no currency effect on total sales named", 2002: "Fluctuations in currency exchange rates did not have a material impact on consolidated sales growth in 2002."}.get(y) or quote(D[fk], QT[y][1])
        raw = {"net_sales_m": ns, "fx_points": PTS[y], "sources": [SID[f], SID[fk]], "quote": qt}
        val = round(pct2(*ns) - PTS[y], 2)
    put("cc", y, raw, val)
    if y in BIO:
        bk, lab = BIO[y]
        bk = f
        if bk <= 2002:
            v, _ = prow(D[bk], lab, r"(?i)^\s*net sales( trends)?\s*$", 3)
        else:
            v, _, _ = rrow(D[bk], lab)
        k = bk - y
        bs = [v[k + 1], v[k]]
        bd = {1999: 2000, 2000: 2001, 2001: 2001, 2002: 2002, 2003: 2004, 2004: 2005, 2005: 2006, 2006: 2006}.get(y, bk)
        quote(D[bd], BQ[y])
        if y in (2000, 2001):
            put("bio_cc", y, {"net_sales_m": bs, "stated_pct": {2000: 14, 2001: 22}[y], "sources": [SID[bk], SID[bd]], "quote": BQ[y]}, {2000: 14.0, 2001: 22.0}[y])
        else:
            put("bio_cc", y, {"net_sales_m": bs, "fx_points": BP[y], "sources": [SID[bk], SID[bd]], "quote": BQ[y]}, round(pct2(*bs) - BP[y], 2))
    if y == 1997:
        quote(D[1997], "Diluted $ 1.06 2.07 1.32 1.44 (0.70)")
        put("eps", y, {"eps": [2.07, 2.21], "sources": [SID[1997], SID[1997]], "quote": q97}, pct2(2.07, 2.21))
    else:
        half = lambda z: E[z][0] / 2 if pub_of(E[z][1]) < "2001-05-31" else E[z][0]
        put("eps", y, {"eps": [half(y - 1), half(y)], "sources": [E[y - 1][1], E[y][1]]}, pct2(half(y - 1), half(y)))


def thresholds(vals, unit):
    v = sorted(vals.values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(v[0] - (med - v[0])), r(v[0]), r(med), r(v[-1]))))


TN = {"cc": "net sales growth less the points of currency the filing states; fiscal 1997-1998 from the stated international growth and United States sales, fiscal 2000 as "
            "stated; no effect where the filing names none (fiscal 1999); acquisitions in, as published",
      "eps": "between consecutive years of the FY2006 vintage (the company's figures without special items), on the share basis after the 2001 split; fiscal 1997 from the "
             "FY1997 10-K, both years on its own basis",
      "sales": "net sales, each change from the latest 10-K that reports both years in its statements of income",
      "gross_margin": "net sales less cost of goods sold, on net sales, as reported (charges in), each change from the latest 10-K that reports both years",
      "bio_cc": "BioScience (to fiscal 1998 Blood Therapies) net sales growth less the points of currency the filing states, fiscal 2000-2001 as stated; none named for "
                "fiscal 1999 and 2002; fiscal 1997 is not reported on this basis, so nine values; Transfusion Therapies inside"}
for k in T:
    unit = 10 if k == "gross_margin" else 1
    T[k] = {"unit": unit, "lower_is_better": False, **T[k], "thresholds": thresholds(T[k]["values"], unit), "note": TN[k]}
rule_t = {"_doc": "Rule T over the annual changes of fiscal 1997-2006 (the decade of the FY2006 vintage, public on 2008-01-04): XBULL the best "
                  "year, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst; whole percent and 10 bp. "
                  "retro/build_bax.py re-derives every value.", **T}

facts = {"_doc": "Baxter International Inc. (NYSE: BAX, CIK 10456): dated facts for the 2008-2009 retrospective, generated by retro/generators/bax/gen_bax.py from the "
                 "company's own filings; every value carries its source and the source's publication date (EDGAR acceptance time). Read by "
                 "retro/build_bax.py.",
         "ticker": "BAX", "sources": SOURCES, "splits": splits, "listings": listings, "company_names": [], "history_vintages": VINT,
         "prints": PRINTS, "guides": guides, "dividends": dividends, "events": [], "rule_t": rule_t}
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
out = os.path.join(REPO, "retro", "facts", "BAX.json")
if A.check:
    same = open(out, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(out, "w", encoding="utf-8") as fh:
    fh.write(new)
with open(os.path.join(SP, "checklist_bax.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints; checklist {sum(map(len, CHECK.values()))} strings")
for k in T:
    print(k, T[k]["values"], T[k]["thresholds"])
for v in VINT:
    print({k: v[k] for k in ("fy_label", "published", "eps_normalized", "eps_reported", "revenue_usd_b", "diluted_shares_m", "groups", "prev_fy_gross_margin", "tax_rate", "fcf_b")})
for p in PRINTS:
    print({k: p[k] for k in ("quarter", "published", "sales_pct", "cc_pct", "bio_pct", "bio_cc_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_q_prior", "eps_pct", "release")})
    if "fy_actual" in p:
        print("   ", {k: v for k, v in p["fy_actual"].items() if k != "rows"})
