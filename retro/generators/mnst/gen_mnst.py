#!/usr/bin/env python3
"""Generate retro/facts/MNST.json (2008-2009) from Hansen Natural Corporation's own filings (edgar.py's converted documents).

MNST is the series key and Yahoo's symbol; on these dates the company is Hansen Natural Corporation (Nasdaq: HANS, CIK 865752), the
name and symbol its own filings print. Every raw figure is read from its labelled row of a named table in its own filing (the row or
line text is kept in the fact and written to the verbatim checklist); the 10-Ks of FY1998-FY2005 are plain text, read line by line
under their own year header (asserted); the later 10-Ks and every release are converted HTML rows, each column read by the position
its own header gives (asserted). Every rate, margin, change and rule-T value is computed, never typed. Every quoted sentence is
asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings
accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 865752 <dir>
    python3 retro/tools/edgar.py fetch 865752 <dir> --from 2006-01-01 --to 2009-12-31 --forms 8-K 10-K 10-Q 10-K/A 8-K/A 10-Q/A
    python3 retro/tools/edgar.py fetch 865752 <dir> --from 1997-01-01 --to 2006-01-01 --forms 10-K 10-K405 10-K/A

    python3 -I retro/generators/mnst/gen_mnst.py --filings <dir> [--out retro/facts/MNST.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_mnst.json

A later batch appends to this sheet with its own generator and asserts every fact here unchanged. Left ready for it: the 2012
name change (Monster Beverage Corporation, the 8-K of 2012-01-06) and the 8-K12B of 2015-06-18 under this CIK (a successor issuer
or a new holding company: check in its own filings, the XOM 2024-2026 and BKR precedents), and Yahoo's later split factors
(2012-02-16, 2016-11-10, 2023-03-28, 2026-08-11), each to be encoded as a `splits` record when a model's date reaches it.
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
_ap.add_argument("--check", action="store_true", help="compare with the committed fact sheet instead of writing it")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 865752
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MNST")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = [h for h in glob.glob(os.path.join(SP, "*", acc, pat)) if not h.endswith(".htm")]
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-", ""):
        return 0.0
    neg = t.startswith("(") and t.endswith(")")
    return -float(t.strip("()")) if neg else float(t)


NUMCELL = re.compile(r"^\$?\s*\(?-?\$?\s*[\d,]*\.?\d+%?\)?%?$|^[—–-]+$")


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose first cell matches `label` (a regex), at or after the first line matching
    `anchor` (and then `after`), whose other cells are numbers (n of them, if given); returns (numbers, the row's text). The row goes
    to the checklist."""
    lines = text(p)[1]
    i = 0
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = [c.strip() for c in lines[k].split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1 and all(NUMCELL.match(c) for c in cells[1:] if c):
            vals = [num(c) for c in cells[1:] if c]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k]
    raise AssertionError((os.path.basename(p), label, anchor, after))


TNUM = re.compile(r"\(?-?[\d,]*\.?\d+\)?")


def trow(p, label, header, anchor, n, after=None, last_anchor=True):
    """A plain-text filing's table line: the first line at or after the year header (`header`, a regex, searched from the last line
    matching `anchor`, else the first) whose start matches `label`, with n numbers after the label ('$' signs dropped); returns
    (numbers, the line). The header line and the line go to the checklist."""
    lines = text(p)[1]
    hits = [k for k in range(len(lines)) if re.search(anchor, lines[k])]
    i = hits[-1] if last_anchor else hits[0]
    h = next(k for k in range(i, len(lines)) if re.search(header, lines[k]))
    CHECK.setdefault(p, []).append(lines[h].strip())
    j = h
    if after:
        j = next(k for k in range(h, len(lines)) if re.search(after, lines[k]))
    for k in range(j, len(lines)):
        m = re.match(r"\s*" + label, lines[k])
        if m:
            rest = lines[k][m.end():].replace("$", " ")
            vals = [num(x) for x in TNUM.findall(rest)]
            if len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k].strip())
                return vals, lines[k].strip()
    raise AssertionError((os.path.basename(p), label, header))


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) == (0, 0) or t.year < 2002:
        when = f"filed {r[0]} (EDGAR gives the filing date only)"
        day = r[0]
    elif (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    elif (t.hour, t.minute) < (9, 30):
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, before the open"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, during the session"
    assert day <= CUT
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
mbp = lambda x0, s0, x1, s1: round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)

# ── the 10-Ks ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
TENK = {"F1998": ("0000865752-99-000003", "10-K__1"), "F1999": ("0000865752-00-000003", "10-K__1"),
        "F2000": ("0000865752-01-000004", "10-K__0001.txt"), "F2001": ("0000865752-02-000006", "10-K__fs123101a.txt"),
        "F2002": ("0000865752-03-000004", "10-K__k10.txt"), "F2003": ("0000865752-04-000022", "10-K__k123103.txt"),
        "F2004": ("0000865752-05-000008", "10-K__k123104.txt"), "F2005": ("0000865752-06-000099", "10-K__k123005b.txt"),
        "F2006": ("0001104659-07-045794", "10-K__*.rows.txt"), "F2007": ("0000865752-08-000013", "10-K__*.rows.txt"),
        "F2008": ("0001104659-09-013530", "10-K__*.rows.txt")}
SUPPORT = {
    "F1998": "rule T: 1997 against 1996 (statements of income: net sales, gross profit, operating income)",
    "F1999": "rule T: 1998 against 1997 (statements of income); 1997's diluted shares",
    "F2000": "rule T: 1997 net sales growth (Item 6) and 1999 against 1998 (statements of income); 1998's diluted shares",
    "F2001": "rule T: 1998 net sales growth (Item 6) and 2000 against 1999 (statements of income); 1997's EPS and net sales (Item 6); "
             "1999's diluted shares",
    "F2002": "rule T: 1999 net sales and promotional allowance changes (Item 6) and 2001 against 2000 (statements of income, revised "
             "for EITF No. 01-9); 1998's EPS and net sales; 2000's diluted shares",
    "F2003": "rule T: 2000 net sales and promotional allowance changes (Item 6); 1999's EPS and net sales; 2001's diluted shares",
    "F2004": "rule T: 2001 net sales and promotional allowance changes (Item 6); 2000's EPS and net sales; 2002's diluted shares",
    "F2005": "rule T: 2002 against 2001 (Item 6); 2001's EPS and net sales; 2003's diluted shares; the two-for-one split of 2005",
    "F2006": "history vintage FY2006; rule T: 2003-2006 (Item 6); the stock option restatement; the four-for-one split of 2006; the "
             "listing and the 'why'",
    "F2007": "history vintage FY2007; the Nasdaq Global Select Market from 2007-07-05; the 'why'",
    "F2008": "history vintage FY2008; the $200 million repurchase program; the 'why'"}
SID, D = {}, {}
for i, (f, (acc, pat)) in enumerate(TENK.items(), start=1):
    SID[f] = src(f"MN{i}", acc, f"Hansen Natural Corporation FY{f[1:]} 10-K", SUPPORT[f])
    D[f] = path(acc, pat)
ITEM6 = r"^ *ITEM 6\.? *\|? *SELECTED (CONSOLIDATED )?FINANCIAL DATA"
STMT_T = r"CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)$"
yh = lambda ys: r"\b" + r"\s+".join(str(y) for y in ys) + r"\s*$"

# Item 6 of the plain-text 10-Ks: net sales, gross sales (from the FY2002 10-K), diluted EPS, as tabulated
I6 = {}
I6_YEARS = {"F2000": [2000, 1999, 1998, 1997, 1996], "F2001": [2001, 2000, 1999, 1998, 1997], "F2002": [2002, 2001, 2000, 1999, 1998],
            "F2003": [2003, 2002, 2001, 2000, 1999], "F2004": [2004, 2003, 2002, 2001, 2000], "F2005": [2005, 2004, 2003, 2002, 2001]}
NS_LABEL = {"F2000": r"Net sales\s", "F2001": r"Net\s", "F2002": r"Net sales\s", "F2003": r"Net sales\s", "F2004": r"Net sales\s",
            "F2005": r"Net sales\s"}
for f, ys in I6_YEARS.items():
    p, h = D[f], yh(ys)
    d = {"years": ys}
    d["ns"], d["ns_row"] = trow(p, NS_LABEL[f], h, ITEM6, 5)
    d["eps"], d["eps_row"] = trow(p, r"Diluted\s", h, ITEM6, 5)
    if f >= "F2002":
        d["gross"], d["gross_row"] = trow(p, r"Gross Sales\*?\s", h, ITEM6, 5)
    if f == "F2005":
        d["gp"], d["gp_row"] = trow(p, r"Gross Profit\s", h, ITEM6, 5)
        d["oi"], d["oi_row"] = trow(p, r"Operating Income\s", h, ITEM6, 5)
    I6[f] = d
# Item 6 of the FY2006-FY2008 10-Ks (converted rows)
for f, ys in {"F2006": [2006, 2005, 2004, 2003, 2002], "F2007": [2007, 2006, 2005, 2004, 2003],
              "F2008": [2008, 2007, 2006, 2005, 2004]}.items():
    p = D[f]
    lines = text(p)[1]
    i6 = [j for j in range(len(lines)) if re.search(r"^ITEM 6\. \| SELECTED FINANCIAL DATA$|^ITEM 6\. SELECTED FINANCIAL DATA$", lines[j])][-1]
    an = re.escape(lines[i6])
    hdr = next(lines[j] for j in range(i6, i6 + 6) if lines[j].startswith("(in thousands, except per share information)"))
    assert [int(x) for x in re.findall(r"\b(?:19|20)\d\d\b", hdr)] == ys, (f, hdr)
    CHECK.setdefault(p, []).append(hdr)
    d = {"years": ys}
    d["gross"], d["gross_row"] = row(p, r"Gross sales\*¹?", anchor=an, n=5)
    d["ns"], d["ns_row"] = row(p, r"Net sales¹?", anchor=an, n=5)
    d["gp"], d["gp_row"] = row(p, r"Gross profit¹?", anchor=an, n=5)
    d["oi"], d["oi_row"] = row(p, r"Operating income[¹²³ ]*", anchor=an, n=5)
    d["eps"], d["eps_row"] = row(p, "Diluted", anchor=an, n=5)
    I6[f] = d

# statements of income of the plain-text 10-Ks (three years each): net sales, gross profit, operating income, diluted shares
ST = {}
ST_YEARS = {"F1998": [1998, 1997, 1996], "F1999": [1999, 1998, 1997], "F2000": [2000, 1999, 1998], "F2001": [2001, 2000, 1999],
            "F2002": [2002, 2001, 2000], "F2003": [2003, 2002, 2001], "F2004": [2004, 2003, 2002], "F2005": [2005, 2004, 2003]}
SHARES_AFTER = r"NUMBER OF COMMON SHARES USED|WEIGHTED AVERAGE SHARES"
for f, ys in ST_YEARS.items():
    p, h = D[f], yh(ys)
    d = {"years": ys}
    if f <= "F2002":
        d["ns"], d["ns_row"] = trow(p, r"NET SALES\s", h, STMT_T, 3)
        d["gp"], d["gp_row"] = trow(p, r"GROSS PROFIT\s", h, STMT_T, 3)
        d["oi"], d["oi_row"] = trow(p, r"OPERATING INCOME\s", h, STMT_T, 3)
    d["sh"], d["sh_row"] = trow(p, r"Diluted( \(Note 7\))?\s", h, STMT_T, 3, after=SHARES_AFTER)
    ST[f] = d
for f, ys in {"F2006": [2006, 2005, 2004], "F2007": [2007, 2006, 2005], "F2008": [2008, 2007, 2006]}.items():
    p = D[f]
    st = r"^CONSOLIDATED STATEMENTS OF INCOME$"
    d = {"years": ys}
    d["ns"], d["ns_row"] = row(p, "NET SALES", anchor=st, n=3)
    d["gp"], d["gp_row"] = row(p, "GROSS PROFIT", anchor=st, n=3)
    d["oi"], d["oi_row"] = row(p, "OPERATING INCOME", anchor=st, n=3)
    d["pti"], d["pti_row"] = row(p, "INCOME BEFORE PROVISION FOR INCOME TAXES", anchor=st, n=3)
    d["tax"], d["tax_row"] = row(p, "PROVISION FOR INCOME TAXES", anchor=st, n=3)
    d["eps"], d["eps_row"] = row(p, "Diluted", anchor=st, n=3)
    d["sh"], d["sh_row"] = row(p, "Diluted", anchor=st, after=r"^WEIGHTED AVERAGE NUMBER OF SHARES", n=3)
    assert d["ns"][0] == I6[f]["ns"][0] and d["eps"][0] == I6[f]["eps"][0], f
    ST[f] = d

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04, the FY2006 10-K): each signal's change in year y from
# the latest 10-K published by then that reports both years of every figure the signal needs (its statements of income or Item 6),
# as published (the EITF No. 00-25/01-9 reclassification of promotional allowances out of SG&A and the FY2006 10-K's stock option
# restatement in, each pair on its own filing's basis) ──
RT = {k: {"unit": u, "lower_is_better": lo, "values": {}, "raw": {}}
      for k, u, lo in (("sales", 1, False), ("promo", 10, True), ("gross_margin", 10, False), ("opex_gap", 1, True),
                       ("op_margin", 10, False))}


def pair(tab, f, y, k):
    ys = tab[f]["years"]
    return [tab[f][k][ys.index(y - 1)], tab[f][k][ys.index(y)]]


NS_FROM = {1997: (I6, "F2000"), 1998: (I6, "F2001"), 1999: (I6, "F2002"), 2000: (I6, "F2003"), 2001: (I6, "F2004"),
           2002: (I6, "F2005"), 2003: (I6, "F2006"), 2004: (I6, "F2006"), 2005: (I6, "F2006"), 2006: (I6, "F2006")}
PROMO_FROM = {y: v for y, v in NS_FROM.items() if y >= 1999}
MARGIN_FROM = {1997: (ST, "F1998"), 1998: (ST, "F1999"), 1999: (ST, "F2000"), 2000: (ST, "F2001"), 2001: (ST, "F2002"),
               2002: (I6, "F2005"), 2003: (I6, "F2006"), 2004: (I6, "F2006"), 2005: (I6, "F2006"), 2006: (I6, "F2006")}
for y, (tab, f) in NS_FROM.items():
    ns = pair(tab, f, y, "ns")
    RT["sales"]["raw"][str(y)] = {"source": SID[f], "net_sales_k": ns, "rows": [tab[f]["ns_row"]]}
    RT["sales"]["values"][str(y)] = pct(*ns)
for y, (tab, f) in PROMO_FROM.items():
    ns, gs = pair(tab, f, y, "ns"), pair(tab, f, y, "gross")
    RT["promo"]["raw"][str(y)] = {"source": SID[f], "gross_sales_k": gs, "net_sales_k": ns,
                                  "rows": [tab[f]["gross_row"], tab[f]["ns_row"]]}
    RT["promo"]["values"][str(y)] = mbp(gs[0] - ns[0], gs[0], gs[1] - ns[1], gs[1])
for y, (tab, f) in MARGIN_FROM.items():
    ns, gp, oi = pair(tab, f, y, "ns"), pair(tab, f, y, "gp"), pair(tab, f, y, "oi")
    rows = [tab[f]["ns_row"], tab[f]["gp_row"], tab[f]["oi_row"]]
    RT["gross_margin"]["raw"][str(y)] = {"source": SID[f], "gross_profit_k": gp, "net_sales_k": ns, "rows": rows}
    RT["gross_margin"]["values"][str(y)] = mbp(gp[0], ns[0], gp[1], ns[1])
    RT["op_margin"]["raw"][str(y)] = {"source": SID[f], "op_income_k": oi, "net_sales_k": ns, "rows": rows}
    RT["op_margin"]["values"][str(y)] = mbp(oi[0], ns[0], oi[1], ns[1])
    ox = [gp[0] - oi[0], gp[1] - oi[1]]
    RT["opex_gap"]["raw"][str(y)] = {"source": SID[f], "gross_profit_k": gp, "op_income_k": oi, "net_sales_k": ns, "rows": rows}
    RT["opex_gap"]["values"][str(y)] = round(pct(*ox) - pct(*ns) + 0.0, 2)


def thresholds(k):
    unit, lower = RT[k]["unit"], RT[k]["lower_is_better"]
    v = sorted(RT[k]["values"].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}


for k in RT:
    RT[k]["thresholds"] = thresholds(k)
RT["_doc"] = ("Rule T over 1997-2006, the decade of the FY2006 10-K (the vintage public on 2008-01-04): each signal's change in a year "
              "from the latest 10-K published by 2008-01-04 that reports both years of every figure the signal needs, in its statements of "
              "income or its Item 6 (selected financial data), as published: net sales growth 1997-2006; the promotional allowances' share "
              "of gross sales (gross sales less net sales, as the 10-Ks tabulate gross sales from the FY2002 10-K) 1999-2006; the gross "
              "margin, the operating expense gap (operating expenses, gross profit less operating income, growth less net sales growth) and "
              "the operating margin 1997-2006. Each change sits on its own filing's basis: the EITF No. 00-25 and 01-9 reclassification "
              "of promotional allowances out of selling, general and administrative expenses (the FY2002 10-K revises 2000-2001), the "
              "freight reclassification and the FY2006 10-K's stock option restatement of 2002-2005 are in as published. XBULL the best "
              "year, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst (mirrored where lower is better), "
              "rounded half up to whole percent and to 10 bp.")

# ── the prints: each release's three-month columns by the position its own header gives (asserted) ───────────────────────────────
REL = {"Q2 2007": ("0000865752-07-000074", "MN21"), "Q3 2007": ("0000865752-07-000133", "MN22"),
       "Q4 2007": ("0000865752-08-000009", "MN23"), "Q1 2008": ("0001104659-08-030777", "MN24"),
       "Q2 2008": ("0000865752-08-000024", "MN25"), "Q3 2008": ("0000865752-08-000035", "MN26"),
       "Q4 2008": ("0000865752-09-000005", "MN27"), "Q1 2009": ("0000865752-09-000031", "MN28"),
       "Q2 2009": ("0000865752-09-000046", "MN29"), "Q3 2009": ("0000865752-09-000052", "MN30")}
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"Hansen Natural Corporation {qq} earnings release (8-K, exhibit 99.1)",
        f"{qq} print: condensed consolidated statements of income and balance sheets; the identified items")
R = {qq: path(acc, "EX-99*.rows.txt") for qq, (acc, _) in REL.items()}
PR = {  # quarter: (fy, q, period end, the statement header's year line, number of columns, next print)
    "Q2 2007": (2007, 2, "2007-06-30", "2007 | 2006 | 2007 | 2006", 4, "Q3 2007 print (November)"),
    "Q3 2007": (2007, 3, "2007-09-30", "2007 | 2006 | 2007 | 2006", 4, "Q4 2007 print (February)"),
    "Q4 2007": (2007, 4, "2007-12-31", "2007 | 2006 | 2007 | 2006", 4, "Q1 2008 print (May)"),
    "Q1 2008": (2008, 1, "2008-03-31", "2008 | 2007", 2, "Q2 2008 print (August)"),
    "Q2 2008": (2008, 2, "2008-06-30", "2008 | 2007 | 2008 | 2007", 4, "Q3 2008 print (November)"),
    "Q3 2008": (2008, 3, "2008-09-30", "2008 | 2007 | 2008 | 2007", 4, "Q4 2008 print (February)"),
    "Q4 2008": (2008, 4, "2008-12-31", "2008 | 2007 | 2008 | 2007", 4, "Q1 2009 print (May)"),
    "Q1 2009": (2009, 1, "2009-03-31", "2009 | 2008", 2, "Q2 2009 print (August)"),
    "Q2 2009": (2009, 2, "2009-06-30", "2009 | 2008 | 2009 | 2008", 4, "Q3 2009 print (November)"),
    "Q3 2009": (2009, 3, "2009-09-30", "2009 | 2008 | 2009 | 2008", 4, "Q4 2009 print (February)"),
}
STMT = r"(?i)STATEMENTS OF INCOME"
BAL = r"(?i)BALANCE SHEETS"


def statement(qq):
    p = R[qq]
    lines = text(p)[1]
    i = next(k for k in range(len(lines)) if re.search(STMT, lines[k]))
    hdr = next(lines[k] for k in range(i, i + 8) if re.fullmatch(r"(?:(?:19|20)\d\d \| )*(?:19|20)\d\d", lines[k]))
    assert hdr == PR[qq][3], (qq, hdr)
    CHECK.setdefault(p, []).append(hdr)
    n = PR[qq][4]
    get = lambda lab, **kw: row(p, lab, anchor=STMT, n=n, **kw)
    out = {"gross": get(r"(?i)gross sales.*"), "promo": get(r"(?i)less: promotional and other allowances.*"),
           "ns": get(r"(?i)net sales ?1?"), "gp": get(r"(?i)gross profit ?1?"), "opex": get(r"(?i)operating expenses ?([\d,]+)?"),
           "oi": get(r"(?i)operating (\(loss\) )?income ?([\d,]+)?"),
           "pti": get(r"(?i)(\(loss\) )?income before provision for income taxes ?([\d,]+)?"),
           "tax": get(r"(?i)(\(benefit\) )?provision for income taxes"), "ni": get(r"(?i)net (\(loss\) )?income"),
           "eps": get("Diluted", after=r"(?i)per common share")}
    try:
        out["shares"] = get("Diluted", after=r"(?i)^weighted average")
    except (AssertionError, StopIteration):      # the Q2 2008 and Q2 2009 releases print no share count
        out["shares"] = None
    try:
        out["cases"] = get(r"(?i)case sales.*")
    except AssertionError:
        out["cases"] = None
    out["cash"] = row(p, r"(?i)cash and cash equivalents", anchor=BAL, n=2)
    out["sti"] = row(p, r"(?i)short-term investments", anchor=BAL, n=2)
    try:
        out["inv"] = row(p, r"(?i)investments", anchor=BAL, n=2)
    except (AssertionError, StopIteration):
        out["inv"] = None
    assert out["ns"][0][0] == out["gross"][0][0] - out["promo"][0][0] and out["ns"][0][1] == out["gross"][0][1] - out["promo"][0][1], qq
    assert out["gp"][0][0] - out["opex"][0][0] == out["oi"][0][0], qq
    return out


# the identified items: where a release states the quarter's operating income excluding them (the company's own figure), the print's
# operating income and operating expenses exclude them (the ACN rule for a one-off with a company-published figure without it), the
# year-ago quarter on the same definition from the release's own table; elsewhere as reported
EXCL = {
    "Q2 2007": dict(stated="Operating income for the second quarter, excluding certain non-recurring expense items described below, "
                           "increased 61.7 percent to $74.0 million from $45.8 million a year ago.",
                    row=(r"Operating income, excluding certain non-recurring expense items", 0),
                    opex_items=[(r"Termination payments to prior distributors", 0),
                                (r"Professional fees associated with review of stock option grants.*", 0)],
                    prior_items=[], stated_m=(74.0, 45.8)),
    "Q3 2007": dict(stated="Operating income for the third quarter, excluding the identified expense items described below, increased "
                           "42.4 percent to $73.8 million from $51.8 million a year ago.",
                    opex_items=[(r"Termination payments to prior distributors", 0),
                                (r"Professional fees associated with the review of stock option grants.*", 0)],
                    prior_items=[(r"Termination payments to prior distributors", 1)], stated_m=(73.8, 51.8)),
    "Q4 2007": dict(stated="Operating income for the fourth quarter, excluding the identified items described below, increased 49.7 "
                           "percent to $63.1 million from $42.1 million a year ago.",
                    opex_items=[(r"Termination payments to prior distributors", 0),
                                (r"Professional fees associated with the review of stock option grants.*", 0)],
                    prior_items=[(r"Termination payments to prior distributors", 1),
                                 (r"Professional fees associated with the review of stock option grants.*", 1)],
                    revenue_items=[(r"Recognized Revenue", 0)], prior_revenue_items=[(r"Recognized Revenue", 1)],
                    stated_m=(63.1, 42.1)),
    "Q4 2008": dict(stated="Excluding the termination obligations, operating profit for the 2008 fourth quarter would have been $79.0 "
                           "million.",
                    opex_items=[(r"Termination costs to prior distributors 1", 0)],
                    prior_items=[(r"Termination costs to prior distributors 1", 1)], stated_m=(79.0, None)),
}


def items_row(p, label):
    """A row of a release's identified-items table (its cells may carry footnote marks, which are dropped)."""
    lines = text(p)[1]
    for ln in lines:
        cells = [c.strip() for c in ln.split("|")]
        if re.fullmatch(label, cells[0]) and len(cells) > 1:
            # a cell's footnote mark follows its number ('$ 9,760¹', '$ (1,240)2', '$ 9,7602'): the number is read by its comma groups
            cl = [c.replace("$", "").strip() for c in cells[1:] if c and c not in ("¹", "1")]
            vals = [0.0 if re.fullmatch(r"[—–-]+", c) else
                    num(re.match(r"\$?\s*(\(?\d{1,3}(?:,\d{3})*(?:\.\d+)?\)?)", c).group(1)) for c in cl]
            CHECK.setdefault(p, []).append(ln)
            return vals, ln
    raise AssertionError((p, label))


PRINTS = []
for qq, (fy, q, pe, hdr, ncol, nxt) in PR.items():
    acc, sid = REL[qq]
    pubd, when = pub(acc)
    s = statement(qq)
    v = lambda k, i: s[k][0][i]
    raw = {"gross_sales_k": v("gross", 0), "gross_sales_prior_k": v("gross", 1), "sales_k": v("ns", 0), "sales_prior_k": v("ns", 1),
           "gross_profit_k": v("gp", 0), "gross_profit_prior_k": v("gp", 1), "opex_k": v("opex", 0), "opex_prior_k": v("opex", 1),
           "op_income_k": v("oi", 0), "op_income_prior_k": v("oi", 1), "pretax_k": v("pti", 0),
           "cash_k": s["cash"][0][0], "sti_k": s["sti"][0][0], "investments_k": s["inv"][0][0] if s["inv"] else 0.0}
    if PRINTS:
        raw["sales_prev_q_k"], prev_src = PRINTS[-1]["raw"]["sales_k"], PRINTS[-1]["source"]
    else:      # Q2 2007: the six months less the three months of its own release
        raw["sales_prev_q_k"], prev_src = v("ns", 2) - v("ns", 0), sid
    notes = []
    rows_used = {k: s[k][1] for k in ("gross", "promo", "ns", "gp", "opex", "oi", "pti", "eps", "cash", "sti")}
    if s["shares"]:
        rows_used["shares"] = s["shares"][1]
        shares_m, shares_note = round(v("shares", 0) / 1000, 3), f"diluted shares {v('shares', 0) / 1000:,.1f}M"
    else:      # carried from the print before (the UPS 2022-2026 `shares_note` reading): the release prints no share count
        shares_m = PRINTS[-1]["diluted_shares_m"]
        shares_note = (f"diluted shares {shares_m:,.1f}M carried from the {PRINTS[-1]['quarter']} release: the release prints no "
                       "share count (display and the EPS check only)")
    e = EXCL.get(qq)
    if e:
        p = R[qq]
        quote(p, e["stated"])
        if "row" in e:
            cur = items_row(p, e["row"][0])[0][e["row"][1]]
            opx = sum(items_row(p, lab)[0][i] for lab, i in e["opex_items"])
            assert cur == raw["op_income_k"] + opx, qq
        else:
            opx = sum(items_row(p, lab)[0][i] for lab, i in e["opex_items"])
            rev = sum(items_row(p, lab)[0][i] for lab, i in e.get("revenue_items", []))
            cur = raw["op_income_k"] + opx - rev
        popx = sum(items_row(p, lab)[0][i] for lab, i in e["prior_items"])
        prev_rev = sum(items_row(p, lab)[0][i] for lab, i in e.get("prior_revenue_items", []))
        prior = raw["op_income_prior_k"] + popx - prev_rev
        hu = lambda x: math.floor(x / 100 + 0.5) / 10          # $ thousands to $ millions, rounded half up as the release does
        assert hu(cur) == e["stated_m"][0], (qq, cur)
        if e["stated_m"][1] is not None:
            assert hu(prior) == e["stated_m"][1], (qq, prior)
        raw.update(op_income_excl_k=cur, op_income_prior_excl_k=prior, opex_excl_k=raw["opex_k"] - opx,
                   opex_prior_excl_k=raw["opex_prior_k"] - popx)
        notes.append(f"operating income excluding the identified items ${cur / 1000:,.1f}M vs ${prior / 1000:,.1f}M a year earlier "
                     f"('{e['stated']}'; GAAP ${raw['op_income_k'] / 1000:,.1f}M vs ${raw['op_income_prior_k'] / 1000:,.1f}M), operating "
                     f"expenses likewise ${raw['opex_excl_k'] / 1000:,.1f}M vs ${raw['opex_prior_excl_k'] / 1000:,.1f}M: the company's "
                     "figure excluding one-offs (the ACN rule), the year-ago quarter on the same definition from the release's own table"
                     + ("; net sales as reported, with the deferred revenue recognized ($" + f"{rev / 1000:.1f}M" + ")"
                        if e.get("revenue_items") else ""))
    oi, oi0 = raw.get("op_income_excl_k", raw["op_income_k"]), raw.get("op_income_prior_excl_k", raw["op_income_prior_k"])
    ox, ox0 = raw.get("opex_excl_k", raw["opex_k"]), raw.get("opex_prior_excl_k", raw["opex_prior_k"])
    gs, gs0, ns, ns0 = raw["gross_sales_k"], raw["gross_sales_prior_k"], raw["sales_k"], raw["sales_prior_k"]
    cases = s["cases"]
    if cases:
        rows_used["cases"] = cases[1]
        notes.append(f"case sales {v('cases', 0) / 1000:.2f}M 192-ounce case equivalents vs {v('cases', 1) / 1000:.2f}M a year earlier "
                     f"({pct1(v('cases', 1), v('cases', 0)):+.1f}%; the release's table, display only: the releases before Q2 2008 give none)")
    call = next(ln for ln in text(R[qq])[1] if "will host an investor conference call" in ln)
    call = quote(R[qq], call[:call.index("Eastern Time).") + len("Eastern Time).")])
    assert ("(5:00 p.m. Eastern Time)" in call) == ("after the close" in when), (qq, call, when)
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid, "release": f"{dt.date.fromisoformat(ROWS[acc][0]):%b %d}",
          "release_time": (f"after the close on {dt.date.fromisoformat(ROWS[acc][0]):%b %d}: 8-K {when.split(',')[0]}; '{call}'; public "
                           f"before the open of the next trading day {pubd}" if "after the close" in when
                           else f"during the session: 8-K {when.split(',')[0]}; '{call}'"),
          "period_end": pe, "raw": raw, "rows": rows_used, "header": hdr, "prev_q_source": prev_src,
          "sales_b": round(ns / 1e6, 4), "sales_pct": pct1(ns0, ns), "seq_pct": pct1(raw["sales_prev_q_k"], ns),
          "gross_sales_pct": pct1(gs0, gs), "promo_share": round((gs - ns) / gs * 100 + 0.0, 2),
          "promo_bp": mbp(gs0 - ns0, gs0, gs - ns, gs),
          "gross_margin": round(raw["gross_profit_k"] / ns * 100 + 0.0, 2),
          "gross_margin_bp": mbp(raw["gross_profit_prior_k"], ns0, raw["gross_profit_k"], ns),
          "opex_pct": pct1(ox0, ox), "opex_gap_pp": round(pct(ox0, ox) - pct(ns0, ns) + 0.0, 1),
          "op_margin": round(oi / ns * 100 + 0.0, 2), "op_margin_bp": mbp(oi0, ns0, oi, ns),
          "eps_q": v("eps", 0), "eps_q_prior": v("eps", 1), "diluted_shares_m": shares_m,
          "cash_b": round((raw["cash_k"] + raw["sti_k"]) / 1e6, 4), "investments_b": round(raw["investments_k"] / 1e6, 4),
          "sales_note": (f"net sales ${ns / 1000:,.1f}M vs ${ns0 / 1000:,.1f}M a year earlier, ${raw['sales_prev_q_k'] / 1000:,.1f}M the "
                         f"quarter before; gross sales ${gs / 1000:,.1f}M vs ${gs0 / 1000:,.1f}M, promotional and other allowances "
                         f"{(gs - ns) / gs * 100:.1f}% of gross sales vs {(gs0 - ns0) / gs0 * 100:.1f}% (the release's statement of income)"),
          "eps_note": (f"GAAP diluted EPS {'$' if v('eps', 0) >= 0 else '$('}{abs(v('eps', 0)):.2f}{'' if v('eps', 0) >= 0 else ')'} vs "
                       f"${v('eps', 1):.2f}"),
          "shares_note": shares_note,
          "next_print": nxt}
    if notes:
        pr["note"] = "; ".join(notes)
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        a = lambda k: s[k][0][2]
        a0 = lambda k: s[k][0][3]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a("eps"), "revenue_usd_b": round(a("ns") / 1e6, 6),
            "diluted_shares_m": round(a("shares") / 1000, 3),
            "normalization_note": f"FY{fy % 100:02d} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("ns") * 100 + 0.0, 2),
            "op_margin_note": f"FY{fy % 100:02d} operating income ${a('oi') / 1000:,.1f}M / net sales ${a('ns') / 1000:,.1f}M ({qq} release, as reported)",
            "pretax_margin": round(a("pti") / a("ns") * 100 + 0.0, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes ${a('pti') / 1000:,.1f}M / net sales ${a('ns') / 1000:,.1f}M ({qq} release)",
            "gross_margin": round(a("gp") / a("ns") * 100 + 0.0, 2), "sales_growth": pct1(a0("ns"), a("ns")),
            "gross_sales_growth": pct1(a0("gross"), a("gross")), "tax_rate": round(a("tax") / a("pti"), 3),
            "tax_note": f"FY{fy % 100:02d} provision for income taxes ${a('tax') / 1000:,.1f}M / pre-tax ${a('pti') / 1000:,.1f}M"}
    PRINTS.append(pr)

# the FY2007 and FY2008 operating income excluding the identified items (display: the company's figures, the Q4 releases)
FY_EXCL = {
    "Q4 2007": quote(R["Q4 2007"], "Operating income for the year ended December 31, 2007, excluding the identified items described below, "
                                   "increased 45.5 percent to $254.1 million from $174.6 million a year ago."),
    "Q4 2008": quote(R["Q4 2008"], "Excluding the termination obligations, operating income for the year ended December 31, 2008 would "
                                   "have been $281.7 million.")}
for pr in PRINTS:
    if pr["quarter"] in FY_EXCL:
        pr["fy_actual"]["op_margin_note"] += f"; excluding the identified items: '{FY_EXCL[pr['quarter']]}' (display)"

# ── the one-off test (the AAPL FY2002 test and its mirror) on the items the Q4 releases list for 2006-2008 ────────────────────────
# termination payments to prior distributors and the stock option review's professional fees (charges), the deferred revenue
# recognized from new distributors' contributions (a benefit), each against the year's pre-tax income without them
ONE_OFF = {}
for qq, yr_cols in (("Q4 2007", ((2, 2007), (3, 2006))), ("Q4 2008", ((2, 2008), (3, 2007)))):
    p = R[qq]
    s = statement(qq)
    term = items_row(p, r"Termination (payments|costs) to prior distributors( 1)?")[0]
    fees = items_row(p, r"Professional (service )?fees.*")[0]
    recog = items_row(p, r"Recognized Revenue|Deferred revenue related to termination of prior distributors")[0]
    for col, y in yr_cols:
        if str(y) in ONE_OFF:
            continue
        charges, benefit = term[col] + fees[col], recog[col]
        pti = s["pti"][0][col]
        without = pti + charges - benefit
        ONE_OFF[str(y)] = {"source": REL[qq][1], "charges_k": charges, "benefit_k": benefit, "pretax_k": pti,
                           "pretax_without_k": without, "share_of_pretax_without_pct": round((charges - benefit) / without * 100, 1)}
        assert charges < without / 2 and benefit < without / 2, (y, "a distorted year: decide its encoding first")

# ── history vintages ──────────────────────────────────────────────────────────────────────────────────────────────────────────
F06, F07, F08 = D["F2006"], D["F2007"], D["F2008"]


def tab_val(tab, f, k, y):
    return tab[f][k][tab[f]["years"].index(y)]


def vintage(f, years, why, business, fy_label, published_note):
    sid = SID[f]
    pubd = SOURCES[sid]["published"]
    i6, st = I6[f], ST[f]
    eps, eps_src, rev, rev_src, sh, sh_src = {}, {}, {}, {}, {}, {}
    used = set()
    for y in years:
        # the vintage's own Item 6, else the latest earlier 10-K's Item 6 that reports the year
        g = f if y in i6["years"] else max(k for k in I6 if k < f and y in I6[k]["years"])
        used.add(g)
        eps[str(y)], eps_src[str(y)] = tab_val(I6, g, "eps", y), SID[g]
        rev[str(y)], rev_src[str(y)] = round(tab_val(I6, g, "ns", y) / 1e6, 6), SID[g]
        h = f if y in st["years"] else max(k for k in ST if k < f and y in ST[k]["years"])
        sh[str(y)], sh_src[str(y)] = round(tab_val(ST, h, "sh", y) / (1000 if h >= "F2006" else 1e6), 3), SID[h]
    last, prev = years[-1], years[-1] - 1
    j = 0
    ocf, c1 = row(D[f], "Net cash provided by operating activities", anchor=r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", n=3)
    capex, c2 = row(D[f], "Purchases of property and equipment", anchor=r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", n=3)
    cash, b1 = row(D[f], "Cash and cash equivalents", anchor=r"^CONSOLIDATED BALANCE SHEETS$", n=2)
    sti, b2 = row(D[f], "Short-term investments", anchor=r"^CONSOLIDATED BALANCE SHEETS$", n=2)
    seg = {}
    lines = text(D[f])[1]
    segs = [k for k in range(len(lines)) if lines[k].startswith("DSD | Warehouse |")]
    for k, y in zip(segs[:2], (last, prev)):
        cells = [c.strip() for c in lines[k + 1].split("|")]
        assert cells[0] == "Net sales", lines[k + 1]
        CHECK.setdefault(D[f], []).append(lines[k + 1])
        vals = [num(c) for c in cells[1:]]
        assert vals[0] + vals[1] == vals[3] and vals[3] == tab_val(I6, f, "ns", y), (f, y)
        seg[y] = vals
    v = {"published": pubd, "sources": [sid], "fy_label": fy_label, "company": "Hansen Natural Corporation", "exchange": "Nasdaq",
         "symbol": "HANS", "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
         "eps_normalized": eps, "eps_sources": eps_src, "eps_excluded": {},
         "eps_rows": [I6[g]["eps_row"] for g in sorted(used)], "revenue_rows": [I6[g]["ns_row"] for g in sorted(used)],
         "revenue_usd_b": rev, "revenue_sources": rev_src,
         "diluted_shares_m": sh, "shares_sources": sh_src,
         "pe_window_start": None,
         "normalization": ("GAAP diluted EPS, each year from the latest filing that reports it (Item 6, selected financial data; the "
                           f"{published_note} for {min(int(k) for k, x in eps_src.items() if x == sid)}-{last}); no filing publishes a full "
                           "year's EPS excluding one-offs (the releases' figures excluding the identified items are operating income and "
                           "quarters' net income), and no year meets the one-off test (FY2006-FY2008's distributor termination payments and "
                           "stock option review fees, net of the deferred revenue recognized, are at most "
                           f"{max(x['share_of_pretax_without_pct'] for x in ONE_OFF.values()):.1f}% of a year's pre-tax income without them)"),
         "margin_signal_name": "Operating margin change",
         "prev_fy_op_margin": round(st["oi"][0] / st["ns"][0] * 100 + 0.0, 2),
         "prev_fy_op_margin_note": f"FY{last % 100:02d} operating income ${st['oi'][0] / 1000:,.1f}M / net sales ${st['ns'][0] / 1000:,.1f}M ({published_note}, as reported)",
         "prev_fy_pretax_margin": round(st["pti"][0] / st["ns"][0] * 100 + 0.0, 2),
         "prev_fy_pretax_margin_note": f"FY{last % 100:02d} income before provision for income taxes ${st['pti'][0] / 1000:,.1f}M / net sales ${st['ns'][0] / 1000:,.1f}M ({published_note})",
         "prev_fy_gross_margin": round(st["gp"][0] / st["ns"][0] * 100 + 0.0, 2),
         "prev_fy_sales_growth": pct1(st["ns"][1], st["ns"][0]),
         "prev_fy_gross_sales_growth": pct1(i6["gross"][1], i6["gross"][0]),
         "tax_rate": round(st["tax"][0] / st["pti"][0], 3),
         "tax_note": f"FY{last % 100:02d} provision for income taxes ${st['tax'][0] / 1000:,.1f}M / pre-tax ${st['pti'][0] / 1000:,.1f}M ({published_note})",
         "fcf_b": round((ocf[j] + capex[j]) / 1e6, 4), "fcf_label": f"FY{last % 100:02d}",
         "fcf_note": (f"net cash provided by operating activities ${ocf[j] / 1000:,.1f}M less purchases of property and equipment "
                      f"${-capex[j] / 1000:,.1f}M (derived; the 10-K defines no free cash flow)"),
         "cash_b": round((cash[0] + sti[0]) / 1e6, 4),
         "dividend_annual": 0.0,
         "dividend_note": "none: '" + quote(D[f], "We have not paid cash dividends to our stockholders since our inception and do not "
                                                  "anticipate paying cash dividends in the foreseeable future.") + f"' ({published_note})",
         "business_line": business,
         "groups": [[lab, round(seg[last][i] / 1e6, 4), pct1(seg[prev][i], seg[last][i])] for i, lab in
                    sorted(enumerate(("DSD (energy drinks)", "Warehouse (juices and sodas)")), key=lambda t: -seg[last][t[0]])],
         "groups_basis": f"FY{last % 100:02d} net sales by segment ({published_note}'s segment note), growth on the year before",
         "published_note": published_note,
         "rows": [c1, c2, b1, b2] + [st[k + "_row"] for k in ("ns", "gp", "oi", "pti", "tax", "eps", "sh")] + [i6["gross_row"]]}
    return v


WHY = {}
for f, doc in (("F2006", "FY2006 10-K"), ("F2007", "FY2007 10-K"), ("F2008", "FY2008 10-K")):
    p = D[f]
    lines = text(p)[1]
    first = next(ln for ln in lines if ln.startswith("We develop, market, sell and distribute “alternative” beverage category"))
    s1 = first.split(". ")[0] + "."
    comp = ("The beverage industry is highly competitive. The principal areas of competition are pricing, packaging, development of new "
            "products and flavors and marketing campaigns.")
    dsd = next(ln for ln in lines if ln.startswith("A substantial portion of our sales are derived from our energy drinks"))
    s3 = ". ".join(dsd.split(". ")[:2]) + "."
    WHY[f] = "'" + quote(p, s1) + "' '" + quote(p, comp) + "' '" + quote(p, s3) + f"' ({doc}); no 10-K of the range calls the business cyclical"
for f in ("F2006", "F2007", "F2008"):
    assert "cyclical" not in text(D[f])[0].lower(), f      # no 10-K calls the business cyclical: DURABLE (the MU rule)
BUS = "alternative beverages: Monster Energy® and other energy drinks (DSD), Hansen's® natural sodas, juices and smoothies (Warehouse)"
V = [vintage("F2006", list(range(1997, 2007)), WHY["F2006"], BUS, "FY06", "FY2006 10-K"),
     vintage("F2007", list(range(1998, 2008)), WHY["F2007"], BUS, "FY07", "FY2007 10-K"),
     vintage("F2008", list(range(1999, 2009)), WHY["F2008"], BUS, "FY08", "FY2008 10-K")]
RESTATE = quote(F06, "Review of Historic Stock Option Granting Practices")
V[0]["normalization"] += ("; the FY2006 10-K restates 2002-2005 for the stock option review (its 'Review of Historic Stock Option "
                          "Granting Practices'), 1997-2001 as first published (a seam)")
V[0]["cash_return_text"] = ("the repurchase program authorized in November 2005 (the FY2006 10-K's treasury purchases); no dividend")
V[1]["cash_return_text"] = ("the repurchase program authorized in November 2005; no dividend")
V[2]["cash_return_text"] = ("'" + quote(F08, "On April 25, 2008, our Board of Directors authorized the repurchase of up to $200.0 million "
                                             "of the Company’s common stock.") + "' (FY2008 10-K); no dividend")
quote(F06, "quoted on the Nasdaq Capital Market under the symbol “HANS”")
NASDAQ_GS = quote(F07, "On July 5, 2007 the Company’s common stock began trading on the Nasdaq Global Select Market under the same symbol, HANS.")
for v in V:
    assert v["eps_normalized"]["2006"] == 0.99

# ── splits: the 2005 two-for-one and 2006 four-for-one splits precede every date, and a filing published before each reports
# per-share figures on the earlier basis (Yahoo's dates; the shared on_basis helper restates them) ───────────────────────────────
F05 = D["F2005"]
SPLITS = [
    {"published": SOURCES[SID["F2005"]]["published"], "source": SID["F2005"], "effective": "2005-08-09", "ratio": 2, "label": "two-for-one",
     "note": ("the 2005 two-for-one split (the FY2005 10-K's per-share figures are on the post-split basis: 2001 $0.14, against the "
              "FY2004 10-K's $0.29); effective on Yahoo's split date, 2005-08-09; per-share facts published before it are divided by 2")},
    {"published": SOURCES[SID["F2006"]]["published"], "source": SID["F2006"], "effective": "2006-07-10", "ratio": 4, "label": "four-for-one",
     "note": ("the 2006 four-for-one split (the FY2006 10-K's per-share figures are on the post-split basis: 2005 $0.65, against the "
              "FY2005 10-K's $2.59); effective on Yahoo's split date, 2006-07-10; per-share facts published before it are divided by 4")}]
assert I6["F2005"]["eps"][I6["F2005"]["years"].index(2001)] == 0.14 and I6["F2004"]["eps"][I6["F2004"]["years"].index(2001)] == 0.29
assert I6["F2006"]["eps"][I6["F2006"]["years"].index(2005)] == 0.65 and I6["F2005"]["eps"][0] == 2.59

# ── the listing, the $200 million repurchase program (display), the TCCC distribution agreements (text) ─────────────────────────
LISTING = {"first_trading_day": TDAYS[0], "source": SID["F2006"], "exchange": "Nasdaq",
           "quote": quote(F06, "The Company’s common stock began trading in the over-the-counter market on November 8, 1990 and is "
                               "quoted on the Nasdaq Capital Market under the symbol “HANS”."),
           "note": ("listed long before every ten-year window (Yahoo's series starts on its own first day, " + TDAYS[0] + "), so the "
                    "listing rule never binds; the Nasdaq Global Select Market from 2007-07-05 ('" + NASDAQ_GS + "', FY2007 10-K)")}
BB = []
acc = "0001104659-08-026790"
src("MN31", acc, "Hansen Natural Corporation 8-K of 2008-04-25 (Item 8.01): the $200 million share repurchase program",
    "the repurchase program (display only)")
p8 = path(acc, "8-K__*.rows.txt")
BB.append({"published": SOURCES["MN31"]["published"], "source": "MN31",
           "quote": quote(p8, "On April 25, 2008, Hansen Natural Corporation (the “Company”) issued a press release announcing that the "
                              "Company’s Board of Directors authorized a new repurchase program for the repurchase of up to $200 million "
                              "of the Company’s outstanding common stock."),
           "note": "a $200 million repurchase program (authorized 2008-04-25; the November 2005 program, $27.7 million used, terminated)"})
quote(p8, "The Company’s Board of Directors terminated the common stock repurchase program authorized in November 2005, under which the "
          "Company had purchased $27.7 million of common stock.")
TCCC = "0000865752-08-000032"
src("MN32", TCCC, "Hansen Natural Corporation 8-K of 2008-10-09 (Items 1.01, 8.01): the distribution coordination agreements with "
                  "The Coca-Cola Company", "text only: the new distributors (no guide, no print)")
p9 = path(TCCC, "8-K__*.rows.txt")
DISTRIB = {"published": SOURCES["MN32"]["published"], "source": "MN32",
           "quote": quote(p9, "On October 3, 2008, Hansen Beverage Company (“HBC”), a direct wholly owned subsidiary of Hansen Natural "
                              "Corporation (the “Company”), and its wholly owned subsidiary Monster Energy Limited (“MEL”), an Irish "
                              "company (formerly, Tauranga Ltd.), each entered into a distribution coordination agreement with The "
                              "Coca-Cola Company (“TCCC”) and two distribution agreements, as described below."),
           "note": "text only (the PEP rule for an 8-K that changes no guided number)"}

# ── no guide: the releases give no revenue, EPS or margin outlook; the 8-Ks of 2008-12-16, 2009-08-07 and 2009-12-15 (Item 7.01) give
# results to date and, once, a month's gross sales, no outlook (the MMM monthly sales rule: no print, no field) ──────────────────
NOGUIDE = []
for acc, sid, title, q in (
        ("0000865752-08-000040", "MN33", "Hansen Natural Corporation 8-K of 2008-12-16 (Item 7.01): the Mid-Quarter Update presentation",
         "On December 16, 2008 the Chairman and Chief Executive Officer and Vice Chairman and Chief Financial Officer of the Company will "
         "deliver a Mid-Quarter Update presentation at the NASDAQ Market Site, New York."),
        ("0000865752-09-000048", "MN34", "Hansen Natural Corporation 8-K of 2009-08-07 (Item 7.01): July 2009 gross sales",
         "As discussed on the call, unaudited unadjusted gross sales in July 2009 were approximately $127.1 million, an increase of "
         "approximately 13.6% over July 2008."),
        ("0001104659-09-070081", "MN35", "Hansen Natural Corporation 8-K of 2009-12-15 (Item 7.01): investor presentation",
         None)):
    src(sid, acc, title, "no guide in numbers (display only)")
    p7 = path(acc, "8-K__*.rows.txt")
    NOGUIDE.append({"published": SOURCES[sid]["published"], "source": sid, "doc": title.split(" (")[0].replace("Hansen Natural Corporation ", ""),
                    "quote": quote(p7, q) if q else quote(p7, "Item 7.01 Regulation FD Disclosure"),
                    "reading": ("a month's gross sales, not a quarter's guide: no field (the MMM monthly sales rule)" if sid == "MN34" else
                                "results to date and no outlook: no field")})

FACTS = {
    "_doc": ("Hansen Natural Corporation (NASDAQ: HANS, CIK 865752; Monster Beverage Corporation, NASDAQ: MNST, from 2012), the "
             "sixty-first ticker: the dated fact sheet for the retrospective series (retro/README.md, 'MNST'). MNST is the series key "
             "and Yahoo's symbol; the models print the name and symbol each date had (Hansen Natural Corporation, HANS). Generated by "
             "retro/generators/mnst/gen_mnst.py from the filings themselves (a full-data batch: www.sec.gov and data.sec.gov served a "
             "generic client name on 2026-12-03); every source's date is EDGAR's acceptance time by the acceptance-time rule. Prices: "
             "Yahoo's split-adjusted series times the splits after AS_OF (x24 on every 2008-2009 date: 2012-02-16 2:1, 2016-11-10 3:1, "
             "2023-03-28 2:1, 2026-08-11 2:1), the price as traded."),
    "ticker": "MNST",
    "listed_symbol": "HANS",
    "sources": SOURCES,
    "listing": LISTING,
    "fiscal_calendar": "calendar year (fiscal year ends December 31)",
    "price_basis": "as traded: Yahoo's split-adjusted close times the splits after AS_OF",
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "no_guide": NOGUIDE,
    "dividends": [], "events": [], "company_names": [], "distributions": [],
    "splits": SPLITS,
    "buyback_programs": BB,
    "distribution_agreements": [DISTRIB],
    "one_off_test": ONE_OFF,
    "rule_t": RT,
    "later_ranges": ("left for later sessions: the 8-K of 2012-01-06 (Items 5.03, 5.07: the name Monster Beverage Corporation), the "
                     "8-K12B of 2015-06-18 under CIK 865752 (a holding company reorganization with The Coca-Cola Company's transaction: "
                     "check in its own filings whether the issuer changed, the XOM 2024-2026 and BKR precedents), and Yahoo's split factors "
                     "of 2012-02-16, 2016-11-10, 2023-03-28 and 2026-08-11, each a `splits` record when a model's date reaches it"),
}
out = A.out or os.path.join(REPO, "retro", "facts", "MNST.json")
blob = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
if A.check:
    with open(out, encoding="utf-8") as fh:
        assert fh.read() == blob, "the committed fact sheet differs from the filings' regeneration"
    print(f"{out}: identical to the regeneration")
else:
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(blob)
ck = A.checklist or os.path.join(SP, "checklist_mnst.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PRINTS)} prints, {len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} checklist strings -> {ck}")
for k in ("sales", "promo", "gross_margin", "opex_gap", "op_margin"):
    print(k, RT[k]["values"], RT[k]["thresholds"])
print("one-off test", ONE_OFF)
