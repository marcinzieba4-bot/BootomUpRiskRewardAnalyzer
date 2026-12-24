#!/usr/bin/env python3
"""Generate retro/facts/AMZN.json (2008-2009) from Amazon.com, Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its labelled row of a named table in its own filing (the row text is kept in the fact and written to the
verbatim checklist); every column is read by the position its own header gives, and the header is asserted. Every rate, margin, gap,
change and rule-T value is computed, never typed. Every quoted sentence is asserted present in its own filing word for word and written
to the verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them
outside the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 1018724 <dir>
    python3 retro/tools/edgar.py fetch 1018724 <dir> --from 1997-01-01 --to 2009-12-31 --forms 8-K 8-K/A 10-K 10-K405 10-K/A 10-Q

    python3 -I retro/generators/amzn/gen_amzn.py --filings <dir> [--out retro/facts/AMZN.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_amzn.json

--check writes nothing and exits non-zero unless the sheet on disk is byte for byte what the filings give. A later batch appends to this
sheet with its own generator and asserts every fact here unchanged.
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
_ap.add_argument("--check", action="store_true")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 1018724
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("AMZN")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK = {}
TEXT = {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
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


NUMCELL = re.compile(r"^\(?-?\$?[\d,]*\.?\d+%?\)?%?$|^[—–-]$")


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


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): EDGAR's UTC time in ET; at or after 16:00, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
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

r1 = lambda x: round(x + 0.0, 1)


# ── sources ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────
ACC = {"F1997": "0000891020-98-000448", "F1998": "0000891020-99-000375", "F1999A": "0000891020-00-001638", "F2000": "0001032210-01-500087",
       "F2001": "0001032210-02-000059", "F2002": "0000950149-03-000355", "F2003": "0001193125-04-029488", "F2004": "0001193125-05-047032",
       "F2005": "0001193125-06-034166", "F2006": "0001193125-07-034081", "F2007": "0001193125-08-024707", "F2008": "0001193125-09-014406"}
RTS = "rule T: annual figures of 1997-2006"
SID = {"F1997": src("AMZ1", ACC["F1997"], "Amazon.com FY1997 10-K405", RTS),
       "F1998": src("AMZ2", ACC["F1998"], "Amazon.com FY1998 10-K", RTS),
       "F1999A": src("AMZ3", ACC["F1999A"], "Amazon.com FY1999 10-K/A", RTS),
       "F2000": src("AMZ4", ACC["F2000"], "Amazon.com FY2000 10-K405", RTS + "; the three stock splits of 1998-1999"),
       "F2001": src("AMZ5", ACC["F2001"], "Amazon.com FY2001 10-K405", RTS),
       "F2002": src("AMZ6", ACC["F2002"], "Amazon.com FY2002 10-K", RTS),
       "F2003": src("AMZ7", ACC["F2003"], "Amazon.com FY2003 10-K", RTS + "; FY2003's currency gain on intercompany balances"),
       "F2004": src("AMZ8", ACC["F2004"], "Amazon.com FY2004 10-K", RTS + "; FY2004's income tax benefit"),
       "F2005": src("AMZ9", ACC["F2005"], "Amazon.com FY2005 10-K", RTS),
       "F2006": src("AMZ10", ACC["F2006"], "Amazon.com FY2006 10-K", "history vintage FY2006; " + RTS + "; the 'why'"),
       "F2007": src("AMZ11", ACC["F2007"], "Amazon.com FY2007 10-K", "history vintage FY2007; the 'why'"),
       "F2008": src("AMZ12", ACC["F2008"], "Amazon.com FY2008 10-K", "history vintage FY2008; the 'why'")}
RAWTXT = {"F1997": "10-K405__1", "F1998": "10-K__1", "F1999A": "10-K_A__v65477e10-ka.txt", "F2000": "10-K405__d10k405.txt"}
D = {k: path(a, RAWTXT.get(k, "10-K*__*.rows.txt")) for k, a in ACC.items()}

REL = {"Q3 2006": ("0001193125-06-213773", "AMZ20"), "Q4 2006": ("0001193125-07-018250", "AMZ21"),
       "Q1 2007": ("0001193125-07-088806", "AMZ22"), "Q2 2007": ("0001193125-07-160753", "AMZ23"),
       "Q3 2007": ("0001193125-07-223857", "AMZ24"), "Q4 2007": ("0001193125-08-015472", "AMZ25"),
       "Q1 2008": ("0001193125-08-087961", "AMZ26"), "Q2 2008": ("0001193125-08-156257", "AMZ27"),
       "Q3 2008": ("0001193125-08-214425", "AMZ28"), "Q4 2008": ("0001193125-09-014223", "AMZ29"),
       "Q1 2009": ("0001193125-09-085786", "AMZ30"), "Q2 2009": ("0001193125-09-154037", "AMZ31"),
       "Q3 2009": ("0001193125-09-211972", "AMZ32")}
for qq, (acc, sid) in REL.items():
    src(sid, acc, f"Amazon.com {qq} earnings release (8-K, exhibit 99.1)",
        f"{qq} net sales (the year-ago quarter of a next-quarter net sales guide)" if qq in ("Q3 2006", "Q4 2006", "Q1 2007") else
        f"{qq} print: statements of operations, balance sheet, supplemental business metrics, financial guidance")
FIX = ("0001193125-08-156567", "AMZ33")
src(FIX[1], FIX[0], "Amazon.com 8-K/A of 2008-07-23 (Item 7.01)", "the full year 2008 operating income expectation excludes a $53 million gain")
R = {qq: path(acc, "EX-99.1*.rows.txt") for qq, (acc, _) in REL.items()}
R["FIX"] = path(FIX[0], "8-K_A__*.rows.txt")
TENQ = {"Q2 2007": "0001193125-07-162415", "Q3 2007": "0001193125-07-225370", "Q1 2008": "0001193125-08-089548",
        "Q2 2008": "0001193125-08-157451", "Q3 2008": "0001193125-08-214483", "Q1 2009": "0001193125-09-085983",
        "Q2 2009": "0001193125-09-154174", "Q3 2009": "0001193125-09-212134"}

# ── rule T over 1997-2006, the decade of the vintage public on 2008-01-04 (the FY2006 10-K): each change from the latest filing
# published by then that reports both years of the figures it needs, as that filing prints them (reclassifications, poolings and start-up
# years in). Net sales, gross profit and operating income from the selected data (gross profit from the statements where the selected data
# drops it); the four operating expense lines from the statements; year-end inventories only from the year's own 10-K, which alone
# reports both year ends beside that year's sales growth ──
RT = {k: {"unit": u, "lower_is_better": lo, "values": {}, "raw": {}}
      for k, u, lo in (("sales", 1, False), ("gross_margin", 10, False), ("opex_gap", 1, True), ("inventory_gap", 1, True),
                       ("op_margin", 10, False))}
ITEM6 = r"^\s*Item\s+6\.? *\|? *(Selected|SELECTED) (Consolidated |CONSOLIDATED )?(Financial Data|FINANCIAL DATA)\s*$"
STMT10K = r"^\s*(CONSOLIDATED )?STATEMENTS OF OPERATIONS\s*$"
BS10K = r"^\s*(CONSOLIDATED )?BALANCE SHEETS\s*$"
SPAN = {"F1997": 1997, "F1998": 1998, "F1999A": 1999, "F2000": 2000, "F2001": 2001, "F2002": 2002, "F2003": 2003, "F2004": 2004,
        "F2005": 2005, "F2006": 2006, "F2007": 2007, "F2008": 2008}


def table(f, labels, kind, y):
    """The sum of the labelled lines of filing f for years y-1 and y: kind 'sel' (selected data, five years), 'stmt' (statements of
    operations, three years) or 'bs' (balance sheets, two year ends), the latest year first; the column header is asserted."""
    p, last = D[f], SPAN[f]
    n = {"sel": 5, "stmt": 3, "bs": 2}[kind]
    a = {"sel": ITEM6, "stmt": STMT10K, "bs": BS10K}[kind]
    ls = text(p)[1]
    k0 = [k for k in range(len(ls)) if re.search(a, ls[k], 0 if kind != "sel" else re.I)][-1]
    years = [last - i for i in range(n)]
    hd = next((ln for ln in ls[k0:k0 + 18] if re.findall(r"\b(?:19|20)\d\d\b", ln) == [str(x) for x in years]), None)
    assert hd, (f, kind, years, ls[k0:k0 + 18])
    CHECK.setdefault(p, []).append(hd.strip())
    i1, i0 = years.index(y), years.index(y - 1)
    tot, rows = [0.0, 0.0], [re.sub(r"\s{2,}", "  ", hd.strip())]
    for lab in labels:
        got = None
        for ln in ls[k0:k0 + 130]:
            if f in RAWTXT:
                m = re.match(rf"\s*(?:{lab})(?: ?\.[. ]*)\s*(?=[$(\d])", ln)
                vals = [num(x) for x in re.findall(r"\(?[\d,]+\)?", ln[m.end():].replace("$", " "))] if m else []
            else:
                cells = [c.strip() for c in ln.split("|")]
                vals = [num(c) for c in cells[1:]] if re.fullmatch(lab, cells[0]) and all(NUMCELL.match(c) for c in cells[1:]) else []
            if len(vals) == n:
                got = (vals, ln)
                break
        assert got, (f, kind, lab)
        tot[0] += got[0][i0]
        tot[1] += got[0][i1]
        CHECK[p].append(got[1].strip())
        rows.append(re.sub(r"\s{2,}", "  ", got[1].strip()))
    return tot, rows


NS, GP, OI = ["Net sales"], ["Gross profit"], [r"(?:Loss|Income|Income \(loss\)) from operations"]
OLD, MID, NEW = ([r"Marketing and sales", r"Technology and content", r"General and administrative"],
                 [r"Marketing and fulfillment", r"Technology and content", r"General and administrative"],
                 ["Fulfillment", "Marketing", "Technology and content", "General and administrative"])
FROM = {  # year: net sales; gross profit; operating income (each with its own net sales, kind); the expense lines (labels, filing, kind)
    1997: (("F2000", "sel"), ("F2000", "sel"), ("F2000", "sel"), (OLD, "F1999A", "sel")),
    1998: (("F2001", "sel"), ("F2001", "sel"), ("F2001", "sel"), (OLD, "F1999A", "sel")),
    1999: (("F2002", "sel"), ("F2002", "sel"), ("F2002", "sel"), (MID, "F2000", "stmt")),
    2000: (("F2003", "sel"), ("F2003", "sel"), ("F2003", "sel"), (NEW, "F2001", "stmt")),
    2001: (("F2004", "sel"), ("F2003", "sel"), ("F2003", "sel"), (NEW, "F2002", "stmt")),
    2002: (("F2005", "sel"), ("F2003", "sel"), ("F2003", "sel"), (NEW, "F2003", "stmt")),
    2003: (("F2006", "sel"), ("F2004", "stmt"), ("F2006", "sel"), (NEW, "F2004", "stmt")),
    2004: (("F2006", "sel"), ("F2005", "stmt"), ("F2006", "sel"), (NEW, "F2005", "stmt")),
    2005: (("F2006", "sel"), ("F2006", "stmt"), ("F2006", "sel"), (NEW, "F2006", "stmt")),
    2006: (("F2006", "sel"), ("F2006", "stmt"), ("F2006", "sel"), (NEW, "F2006", "stmt"))}
FINV = {1997: "F1997", 1998: "F1998", 1999: "F1999A", 2000: "F2000", 2001: "F2001", 2002: "F2002", 2003: "F2003", 2004: "F2004",
        2005: "F2005", 2006: "F2006"}
for y, ((fs, ks), (fg, kg), (fo, ko), (lab, fx, kx)) in FROM.items():
    k = str(y)
    s, r0 = table(fs, NS, ks, y)
    RT["sales"]["raw"][k] = {"source": SID[fs], "sales": s, "rows": r0}
    RT["sales"]["values"][k] = pct(*s)
    s, r0 = table(fg, NS, kg, y)
    g, r2 = table(fg, GP, kg, y)
    RT["gross_margin"]["raw"][k] = {"source": SID[fg], "gross_profit": g, "sales": s, "rows": r0 + r2[1:]}
    RT["gross_margin"]["values"][k] = mbp(g[0], s[0], g[1], s[1])
    s, r0 = table(fo, NS, ko, y)
    o, r2 = table(fo, OI, ko, y)
    RT["op_margin"]["raw"][k] = {"source": SID[fo], "op_income": o, "sales": s, "rows": r0 + r2[1:]}
    RT["op_margin"]["values"][k] = mbp(o[0], s[0], o[1], s[1])
    s, r0 = table(fx, NS, kx, y)
    e, r2 = table(fx, lab, kx, y)
    RT["opex_gap"]["raw"][k] = {"source": SID[fx], "opex": e, "sales": s, "rows": r0 + r2[1:]}
    RT["opex_gap"]["values"][k] = round((e[1] / e[0] - s[1] / s[0]) * 100 + 0.0, 2)
    fi = FINV[y]
    s, r0 = table(fi, NS, "stmt", y)
    v, r2 = table(fi, [r"Inventories"], "bs", y)
    RT["inventory_gap"]["raw"][k] = {"source": SID[fi], "inventories": v, "sales": s, "rows": r0 + r2}
    RT["inventory_gap"]["values"][k] = round((v[1] / v[0] - s[1] / s[0]) * 100 + 0.0, 2)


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
RT["_doc"] = ("Rule T over 1997-2006, the decade of the FY2006 10-K (the vintage public on 2008-01-04): each annual change from the latest "
              "filing published by 2008-01-04 that reports both years of the figures it needs, as that filing prints them (reclassifications, "
              "poolings and start-up years in; $ thousands to the FY2004 10-K, $ millions after). Operating expenses are the lines fulfillment, "
              "marketing, technology and content, and general and administrative (marketing and sales, product development and general and "
              "administrative in the first filings); stock-based compensation is a line of its own outside them to 2003-2004 and inside them "
              "from the FY2005 10-K. Inventories are the two year ends each year's own 10-K prints, against that 10-K's sales growth. XBULL the "
              "best year, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst (mirrored where lower is better), "
              "rounded half up to whole points and to 10 bp.")

# ── the prints: each release's three-month columns (current, year-ago), its supplemental metrics table (five quarters) ───────────
PR = {"Q2 2007": (2007, 2, "June 30", "Q3 2007 print (October)"), "Q3 2007": (2007, 3, "September 30", "Q4 2007 print (January)"),
      "Q4 2007": (2007, 4, "December 31", "Q1 2008 print (April)"), "Q1 2008": (2008, 1, "March 31", "Q2 2008 print (July)"),
      "Q2 2008": (2008, 2, "June 30", "Q3 2008 print (October)"), "Q3 2008": (2008, 3, "September 30", "Q4 2008 print (January)"),
      "Q4 2008": (2008, 4, "December 31", "Q1 2009 print (April)"), "Q1 2009": (2009, 1, "March 31", "Q2 2009 print (July)"),
      "Q2 2009": (2009, 2, "June 30", "Q3 2009 print (October)"), "Q3 2009": (2009, 3, "September 30", "Q4 2009 print (January)")}
STMT = r"^Consolidated Statements of Operations$"
BS = r"^Consolidated Balance Sheets$"
SUP = r"^Supplemental Financial Information and Business Metrics$"


def five_quarters(q, fy):
    out = []
    for i in range(4, -1, -1):
        n = (fy * 4 + q - 1) - i
        out.append(f"Q{n % 4 + 1} {n // 4}")
    return out


def block(p, anchor, size=70):
    ls = text(p)[1]
    i = next(k for k in range(len(ls)) if re.search(anchor, ls[k]))
    return i, ls[i:i + size]


def statement(qq):
    p, (fy, q, end, _) = R[qq], PR[qq]
    i, b = block(p, STMT)
    hd = next(ln for ln in b if re.match(r"^(20\d\d)( \| 20\d\d)+$", ln))
    per = next(ln for ln in b if ln.startswith("Three Months Ended"))
    assert end in per and hd.split(" | ")[:2] == [str(fy), str(fy - 1)], (qq, per, hd)
    CHECK.setdefault(p, []).extend([per, hd])
    n = len(hd.split(" | "))
    get = lambda lab, **kw: row(p, lab, anchor=STMT, n=n, **kw)
    out = {"hdr": [per, hd], "n": n}
    for key, lab in (("rev", "Net sales"), ("gp", "Gross profit"), ("oi", "Income from operations"), ("pti", "Income before income taxes"),
                     ("tax", "Provision for income taxes"), ("ni", "Net income"), ("ful", "Fulfillment"), ("mkt", "Marketing"),
                     ("tec", "Technology and content"), ("gna", "General and administrative"), ("eps", "Diluted earnings per share")):
        out[key] = get(lab)
    out["shares"] = get("Diluted", after=r"^Weighted average shares")
    _, b2 = block(p, BS, 40)          # the quarter end is the first column (two or three columns), asserted from the header
    bh = next(ln for ln in b2 if re.match(rf"^{end}, ?20\d\d \|", ln))
    assert bh.replace(" ", "").startswith(f"{end},{fy}|".replace(" ", "")), (qq, bh)
    CHECK[p].append(bh)
    out["cash"] = row(p, "Cash and cash equivalents", anchor=BS)
    out["sti"] = row(p, "Marketable securities", anchor=BS)
    out["inv"] = row(p, "Inventories", anchor=BS)
    out["ltd"] = row(p, "Long-term debt", anchor=BS)
    h5 = " | ".join(five_quarters(q, fy))
    ls = text(p)[1]
    assert any(ln.startswith(h5) for ln in ls), (qq, h5)
    CHECK[p].append(h5)
    five = lambda lab: next((ln for ln in ls if re.match(rf"^{lab} \|", ln)), None)
    for key, lab in (("rev5", r"Worldwide \(WW\) net sales"), ("inv5", "Inventory, net — ending"),
                     ("lc5", "WW net sales — Y/Y growth, excluding F/X")):
        ln = five(lab)
        assert ln, (qq, lab)
        cells = [c.strip() for c in ln.split("|")][1:]
        cells = [c for c in cells if not re.fullmatch(r"\)%?|%", c)]
        CHECK[p].append(ln)
        out[key] = ([num(c) for c in cells[:5]], ln)
    return out


def usd_m(x):
    return f"${x:,.0f}M" if x >= 0 else f"$({-x:,.0f})M"


PRINTS = []
for qq, (fy, q, end, nxt) in PR.items():
    acc, sid = REL[qq]
    pubd, when = pub(acc)
    s = statement(qq)
    v = lambda k, i=0: s[k][0][i]
    assert s["rev5"][0][4] == v("rev") and s["rev5"][0][0] == v("rev", 1), qq
    assert s["inv5"][0][4] == v("inv"), qq
    ox = lambda i: v("ful", i) + v("mkt", i) + v("tec", i) + v("gna", i)
    raw = {"sales_m": v("rev"), "sales_prior_m": v("rev", 1), "sales_prev_q_m": s["rev5"][0][3], "gross_profit_m": v("gp"),
           "gross_profit_prior_m": v("gp", 1), "op_income_m": v("oi"), "op_income_prior_m": v("oi", 1), "opex_m": ox(0),
           "opex_prior_m": ox(1), "inventories_m": v("inv"), "inventories_prior_m": s["inv5"][0][0], "cash_m": v("cash"),
           "securities_m": v("sti"), "debt_m": v("ltd"), "pretax_m": v("pti")}
    if qq in TENQ:      # the 10-Q of the same quarter prints the release's figures
        pq = path(TENQ[qq], "10-Q__*.rows.txt")
        for lab, key in (("Net sales", "rev"), ("Income from operations", "oi"), ("Diluted earnings per share", "eps")):
            got = next(vals for vals in [[num(c) for c in ln.split("|")[1:]] for ln in text(pq)[1] if re.match(rf"^{lab} \| [\d.,]+ \| [\d.,]+", ln)])
            assert got[:2] == s[key][0][:2], (qq, lab, got, s[key][0])
    gm, gm0 = raw["gross_profit_m"] / raw["sales_m"] * 100, raw["gross_profit_prior_m"] / raw["sales_prior_m"] * 100
    om, om0 = raw["op_income_m"] / raw["sales_m"] * 100, raw["op_income_prior_m"] / raw["sales_prior_m"] * 100
    g = raw["sales_m"] / raw["sales_prior_m"]
    head = next(ln for ln in text(R[qq])[1] if re.match(rf"^Net sales increased {math.floor((g - 1) * 100 + 0.5)}% to \$", ln))
    quote(R[qq], head)
    fx = re.search(r"Excluding the \$[\d.]+ (?:million|billion) (?:un)?favorable impact from year-over-year changes in foreign exchange "
                   r"rates throughout the quarter, net sales (?:grew|would have grown) (\d+)%", head)
    assert fx and float(fx.group(1)) == s["lc5"][0][4], (qq, head)
    prev_day = max(d for d in TDAYS if d < pubd)
    pr = {"quarter": qq, "fy": fy, "q": q, "published": pubd, "source": sid,
          "release": f"{dt.date.fromisoformat(ROWS[acc][1][:10]):%b %d}",
          "release_time": (f"after the close on {dt.date.fromisoformat(prev_day):%b %d}: 8-K {when.split(',')[0]}; public before the open "
                           f"of the next trading day {pubd}"),
          "period_end": f"{fy}-{dict(zip((1, 2, 3, 4), ('03-31', '06-30', '09-30', '12-31')))[q]}", "raw": raw,
          "rows": {k: s[k][1] for k in ("rev", "gp", "ful", "mkt", "tec", "gna", "oi", "pti", "eps", "shares", "cash", "sti", "inv", "ltd",
                                        "rev5", "inv5", "lc5")}, "header": s["hdr"],
          "sales_b": round(raw["sales_m"] / 1000, 4), "sales_pct": r1((g - 1) * 100), "sales_lc_pct": s["lc5"][0][4],
          "seq_pct": r1((raw["sales_m"] / raw["sales_prev_q_m"] - 1) * 100),
          "gross_margin": round(gm + 0.0, 2), "gross_margin_bp": r1((gm - gm0) * 100),
          "opex_pct": r1((ox(0) / ox(1) - 1) * 100), "opex_gap_pp": r1((ox(0) / ox(1) - g) * 100),
          "inventory_pct": r1((raw["inventories_m"] / raw["inventories_prior_m"] - 1) * 100),
          "inventory_gap_pp": r1((raw["inventories_m"] / raw["inventories_prior_m"] - g) * 100),
          "op_margin": round(om + 0.0, 2), "op_margin_bp": r1((om - om0) * 100), "eps_q": v("eps"), "eps_q_prior": v("eps", 1),
          "diluted_shares_m": v("shares"), "cash_b": round((raw["cash_m"] + raw["securities_m"]) / 1000, 4),
          "debt_b": round(raw["debt_m"] / 1000, 4),
          "sales_note": (f"net sales {usd_m(raw['sales_m'])} vs {usd_m(raw['sales_prior_m'])} a year earlier ({s['lc5'][0][4]:+.0f}% excluding "
                         f"changes in foreign exchange rates, the release), {usd_m(raw['sales_prev_q_m'])} the quarter before"),
          "opex_note": (f"fulfillment, marketing, technology and content, and general and administrative expenses {usd_m(ox(0))} vs "
                        f"{usd_m(ox(1))}; inventories {usd_m(raw['inventories_m'])} vs {usd_m(raw['inventories_prior_m'])} a year earlier; "
                        f"operating income {usd_m(raw['op_income_m'])} vs {usd_m(raw['op_income_prior_m'])}"),
          "eps_note": f"GAAP diluted EPS ${v('eps'):.2f} vs ${v('eps', 1):.2f}",
          "shares_note": f"diluted shares {v('shares'):,.0f}M", "next_print": nxt}
    if q == 4:      # the twelve-month columns: the year's actuals extend the history from the release until the 10-K
        assert s["n"] == 4 and s["hdr"][1] == f"{fy} | {fy - 1} | {fy} | {fy - 1}" and "Twelve Months Ended" in s["hdr"][0]
        a, a0 = (lambda k: s[k][0][2]), (lambda k: s[k][0][3])
        pr["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": a("eps"), "revenue_usd_b": round(a("rev") / 1000, 6),
            "diluted_shares_m": a("shares"),
            "normalization_note": f"FY{fy % 100:02d} ${a('eps'):.2f} from the {qq} release (GAAP diluted EPS, twelve months)",
            "op_margin": round(a("oi") / a("rev") * 100 + 0.0, 2),
            "op_margin_note": f"FY{fy % 100:02d} operating income {usd_m(a('oi'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "pretax_margin": round(a("pti") / a("rev") * 100 + 0.0, 2),
            "pretax_margin_note": f"FY{fy % 100:02d} income before income taxes {usd_m(a('pti'))} / net sales {usd_m(a('rev'))} ({qq} release)",
            "gross_margin": round(a("gp") / a("rev") * 100 + 0.0, 2), "sales_growth": pct1(a0("rev"), a("rev")),
            "tax_rate": round(abs(a("tax")) / a("pti"), 3),
            "tax_note": f"FY{fy % 100:02d} income taxes {usd_m(abs(a('tax')))} / pre-tax {usd_m(a('pti'))}",
            "rows": [s["hdr"][0], s["hdr"][1]] + [s[k][1] for k in ("rev", "gp", "oi", "pti", "tax", "eps", "shares")]}
    PRINTS.append(pr)
BYQ = {p["quarter"]: p for p in PRINTS}
BYQ["Q2 2008"]["note"] = ("'" + quote(R["Q2 2008"], "Included in the second quarter 2008 operating income is a $53 million non-cash gain recognized "
                                      "on the sale of our European DVD rental assets.") + "'")
BYQ["Q3 2008"]["note"] = "'" + quote(R["Q3 2008"], "Net income includes a benefit of $15 million related to net foreign currency remeasurements.") + "'"
BYQ["Q2 2009"]["note"] = ("'" + quote(R["Q2 2009"], "Second quarter 2009 operating income includes the impact of our settlement with Toysrus.com LLC for "
                                      "$51 million, substantially all of which was expensed during the quarter. Additionally, second quarter 2008 operating "
                                      "income included a $53 million non-cash gain") + " ...'")

# ── guides: each release's Financial Guidance (next quarter; to the Q3 2008 release also the full year) ──────────────────────────
QW = {1: "First", 2: "Second", 3: "Third", 4: "Fourth"}


def usd_range(s):
    m = re.search(r"between \$([\d.]+) (million|billion) and \$([\d.]+) (million|billion)", s)
    k = {"million": 1, "billion": 1000}
    return [round(float(m.group(1)) * k[m.group(2)], 3), round(float(m.group(3)) * k[m.group(4)], 3)]


def guidance(p, heading):
    ls = text(p)[1]
    i = next(j for j in range(len(ls)) if ls[j] == heading)
    CHECK.setdefault(p, []).append(heading)
    a, b = ls[i + 1], ls[i + 2]
    assert a.startswith("• | Net sales are expected to be between") and b.startswith("• | Operating income is expected to be between"), (p, heading)
    first = lambda x: quote(p, re.match(r".*?(?:20\d\d)\.(?= |$)", x[4:]).group(0))
    return first(a), first(b)


def prior_sales(qq):
    """The year-ago quarter's net sales from that quarter's own release (the CRM and NVDA level rule)."""
    if qq in BYQ:
        return BYQ[qq]["raw"]["sales_m"], BYQ[qq]["rows"]["rev"], BYQ[qq]["source"]
    p = R[qq]
    _, b = block(p, STMT)
    hd = next(ln for ln in b if re.match(r"^(20\d\d)( \| 20\d\d)+$", ln))
    assert hd.startswith(qq[3:] + " | ")
    vals, rw = row(p, "Net sales", anchor=STMT, n=len(hd.split(" | ")))
    return vals[0], rw, REL[qq][1]


GUIDES = []
for rel in ("Q2 2007", "Q3 2007", "Q4 2007", "Q1 2008", "Q2 2008", "Q3 2008", "Q4 2008", "Q1 2009", "Q2 2009", "Q3 2009"):
    p, sid = R[rel], REL[rel][1]
    q, y = int(rel[1]), int(rel[3:])
    nq, ny = q % 4 + 1, y + (q == 4)
    gq, ya = f"Q{nq} {ny}", f"Q{nq} {ny - 1}"
    pubd = SOURCES[sid]["published"]
    a, b = guidance(p, f"{QW[nq]} Quarter {ny} Guidance")
    lv, (prior, prow, psrc) = usd_range(a), prior_sales(ya)
    yoy = [round((x / prior - 1) * 100 + 0.0, 1) for x in lv]
    said = [int(x) for x in re.search(r"grow between (\d+)% and (\d+)%", a).groups()]
    assert [math.floor(x + 0.5) for x in yoy] == said, (rel, yoy, said)      # the release's own whole percentages
    GUIDES.append({"fy": ny, "published": pubd, "source": sid, "doc": f"{rel} release", "quarter": gq, "level_stated": True, "level_m": lv,
                   "prior_label": ya, "prior_sales_m": prior, "prior_source": psrc, "prior_row": prow, "yoy_pct": yoy, "quote": a,
                   "op_income_m": usd_range(b), "op_income_quote": b})
    if f"Full Year {ny} Expectations" in text(p)[1]:
        a, b = guidance(p, f"Full Year {ny} Expectations")
        GUIDES.append({"fy": ny, "published": pubd, "source": sid, "doc": f"{rel} release",
                       "rev_guide_usd_b": [round(x / 1000, 4) for x in usd_range(a)], "rev_quote": a,
                       "op_income_m": usd_range(b), "op_income_quote": b})
    else:
        assert not re.search(r"^Full Year \d{4} (Expectations|Guidance)", "\n".join(text(p)[1]), re.M) and y >= 2008, rel
fixg = next(g for g in GUIDES if g["doc"] == "Q2 2008 release" and not g.get("quarter"))
assert fixg["published"] == SOURCES[FIX[1]]["published"]
fixg["note"] = "'" + quote(R["FIX"], "These amounts exclude the impact of the $53 million non-cash gain recognized in the second quarter 2008 on the "
                                    "sale of the Company’s European DVD rental assets.") + "' (8-K/A of the same evening)"
fixg["note_source"] = FIX[1]

# ── history vintages: each 10-K's selected data and statements ────────────────────────────────────────────────────────────────
F03, F04 = D["F2003"], D["F2004"]
FY03 = {
    "net_income_m": 35.282, "gain_m": 36.0, "redemption_charges_m": [9.0, 15.0], "swap_loss_m": 6.0,
    "gain_quote": quote(F03, "The effect for the fourth quarter of 2003 and the year ended December 31, 2003 was to increase net income by $36 million."),
    "loss_quote": quote(F03, "Had we not changed our intent as to the settlement of these intercompany balances, we would have had a net loss for 2003 and "
                             "our net income for the fourth quarter of 2003 would have been reduced by almost 50%."),
    "charge_quotes": [quote(F03, "We recorded a charge in the fourth quarter of 2003, classified in “Remeasurement of 6.875% PEACS and other,” of "
                                 "approximately $9 million related to the redemption"),
                      quote(F03, "Included in our results for the year ended December 31, 2003 is a charge of $15 million to “Remeasurement of 6.875% PEACS "
                                 "and other” representing the 5% premium"),
                      quote(F03, "we recorded a non-cash loss of $6 million to “Remeasurement of 6.875% PEACS and other” representing the remaining basis in "
                                 "our swap asset")],
    "net_income_row": row(F03, r"Net income \(loss\)", anchor=ITEM6.replace(r"\|? *", r" *"), n=5)[1]}
assert FY03["net_income_row"].startswith("Net income (loss) | 35,282 | (149,132) | (567,277)")
assert FY03["net_income_m"] - FY03["gain_m"] < 0 and FY03["net_income_m"] - FY03["gain_m"] + sum(FY03["redemption_charges_m"]) + 6.0 < FY03["gain_m"]
FY04 = {
    "net_income_m": 588.451, "benefit_m": 244.0,
    "quote": quote(F04, "For example, in 2004 we had a primarily non-cash net benefit from income taxes of $233 million resulting primarily from changes in "
                        "valuation of deferred tax assets associated with our net operating loss carryforwards attributable to continuing operations."),
    "no_benefit_quote": quote(F04, "the amount recorded to “Provision (benefit) for income taxes” would have been an expense of $12 million (rather than a "
                                   "benefit of $233 million) for 2004")}
FY04["benefit_m"] = 233.0 + 12.0
assert FY04["net_income_m"] - FY04["benefit_m"] > FY04["benefit_m"]          # the mirror test is not met
FIRST_EXCL = {"2003": (
    "excluded, a year distorted by a one-off benefit (method r2's mirror of the AAPL FY2002 test): a change of intent in the fourth quarter on "
    "intercompany balances put a currency gain into the income statement ('The effect for the fourth quarter of 2003 and the year ended December 31, "
    "2003 was to increase net income by $36 million.', the FY2003 10-K) against $35.3M of net income, and 'Had we not changed our intent ... we would have had "
    "a net loss for 2003'; the year's one-off charges added back ($24M on redeemed notes, $6M on a terminated swap) leave $29.3M without its items, still under "
    "the gain; no filing publishes a figure excluding only them (the pro forma figures also exclude stock-based compensation, which recurs). 1997-2002 are "
    "losses, so FY2003 is the first year with income and leaves with them: the history and the P/E window start with FY2004 (2004-01-01)")}
NORM = ("GAAP diluted EPS before the cumulative effect of a change in accounting principle, each year from the latest 10-K that reports it ({}); FY04's "
        "$1.39 holds a net income tax benefit of $233M, mostly a change in the valuation of deferred tax assets, where the FY2004 10-K gives an expense of $12M "
        "without it: $245M of benefit against $343M of income without it, so the mirror test is not met and, with no GAAP figure without it published, it stays "
        "in; FY05 is $0.78 before a $0.06 cumulative effect")


def one(p, s):
    return "'" + quote(p, s) + "'"


def vintage(f, y0, why, business, doc, cash_return, note_extra=""):
    p, last = D[f], SPAN[f]
    sid = SID[f]
    years5 = [last - i for i in range(5)]
    hdr = " | ".join(map(str, years5))
    _, b = block(p, r"^Item 6\.( \|)? Selected Consolidated Financial Data$", 40)
    assert hdr in b, (f, hdr)
    CHECK.setdefault(p, []).append(hdr)
    an = r"^Item 6\.( \|)? Selected Consolidated Financial Data$"
    rev, rr = row(p, "Net sales", anchor=an, n=5)
    eps, er = row(p, "Prior to cumulative effect of change in accounting principle", anchor=an, after=r"^Diluted earnings (\(loss\) )?per share", n=5)
    sh, shr = row(p, "Diluted", anchor=an, after=r"^Weighted average shares", n=5)
    fcf, fr = row(p, r"Free cash flow (\(2\)|\(2\)\(3\))", anchor=an, n=5)
    st = r"^CONSOLIDATED STATEMENTS OF OPERATIONS$"
    get = lambda lab: row(p, lab, anchor=st, n=3)
    srev, s1 = get("Net sales")
    sgp, s2 = get("Gross profit")
    soi, s3 = get("Income from operations")
    spt, s4 = get("Income before income taxes")
    stx, s5 = get(r"Provision (\(benefit\) )?for income taxes")
    assert srev[0] == rev[0]
    ix = {y: years5.index(y) for y in range(y0, last + 1)}
    k = lambda d: {str(y): d[ix[y]] for y in ix}
    ls = text(p)[1]
    segs = []
    na = [j for j in range(len(ls)) if ls[j] == "North America" and ls[j + 1].startswith("Net sales |")][-1]
    it = next(j for j in range(na, len(ls)) if ls[j] == "International")
    for name, j in (("North America", na), ("International", it)):
        vals = [num(c) for c in ls[j + 1].split("|")[1:]]
        assert ls[j + 1].startswith("Net sales |") and len(vals) == 3
        CHECK[p].append(ls[j + 1])
        segs.append([name, round(vals[0] / 1000, 4), pct1(vals[1], vals[0])])
    assert abs(sum(x[1] for x in segs) - rev[0] / 1000) < 1e-9
    fl = f"FY{last % 100:02d}"
    assert "cyclical" not in text(p)[0].lower(), f       # the 10-K does not call the business cyclical: DURABLE (the MU rule)
    return {"published": SOURCES[sid]["published"], "sources": [sid, SID["F2003"], SID["F2004"]], "fy_label": fl, "company": "Amazon.com, Inc.",
            "exchange": "Nasdaq", "fiscal_year": "ends December 31", "kind": "DURABLE", "why": why,
            "eps_normalized": k(eps), "eps_sources": {str(y): sid for y in ix}, "eps_excluded": {}, "eps_first_excluded": FIRST_EXCL, "eps_rows": [er],
            "revenue_usd_b": {y: round(x / 1000, 6) for y, x in k(rev).items()}, "revenue_sources": {str(y): sid for y in ix},
            "diluted_shares_m": k(sh), "shares_sources": {str(y): sid for y in ix}, "pe_window_start": "2004-01-01",
            "normalization": NORM.format(doc + f" for 2004-{last}") + note_extra, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round(soi[0] / srev[0] * 100 + 0.0, 2),
            "prev_fy_op_margin_note": f"{fl} operating income {usd_m(soi[0])} / net sales {usd_m(srev[0])} ({doc})",
            "prev_fy_pretax_margin": round(spt[0] / srev[0] * 100 + 0.0, 2),
            "prev_fy_pretax_margin_note": f"{fl} income before income taxes {usd_m(spt[0])} / net sales {usd_m(srev[0])} ({doc})",
            "prev_fy_gross_margin": round(sgp[0] / srev[0] * 100 + 0.0, 2), "prev_fy_sales_growth": pct1(rev[1], rev[0]),
            "tax_rate": round(abs(stx[0]) / spt[0], 3),
            "tax_note": f"{fl} provision for income taxes {usd_m(abs(stx[0]))} / pre-tax {usd_m(spt[0])} ({doc})",
            "fcf_b": round(fcf[0] / 1000, 4), "fcf_label": fl,
            "fcf_note": "operating cash flow less purchases of fixed assets, the company's definition",
            "dividend_annual": 0.0, "dividend_note": "none: " + one(p, "We have never declared or paid cash dividends on our common stock.") + f" ({doc})",
            "business_line": business, "groups": segs, "groups_basis": f"{fl} net sales by segment ({doc}), growth on the year before",
            "cash_return_text": cash_return, "published_note": doc, "rows": [hdr, rr, er, shr, fr, s1, s2, s3, s4, s5]}


F06, F07, F08 = D["F2006"], D["F2007"], D["F2008"]
COMP = "Increased competition may reduce our sales and profits."
WHY = {
    "F2006": (one(F06, "Amazon.com, a Fortune 500 company, opened its virtual doors on the World Wide Web in July 1995 and today offers Earth’s Biggest Selection.")
              + " " + one(F06, "Our market segments are rapidly evolving and intensely competitive.") + " " + one(F06, COMP) + " (FY2006 10-K)"),
    "F2007": (one(F07, "Amazon.com, a Fortune 500 company, opened its virtual doors on the World Wide Web in July 1995.") + " "
              + one(F07, "We offer Earth’s Biggest Selection and seek to be Earth’s most customer-centric company for three primary customer sets: consumer "
                         "customers, seller customers and developer customers.") + " "
              + one(F07, "Our market segments are rapidly evolving and intensely competitive.") + " " + one(F07, COMP) + " (FY2007 10-K)"),
    "F2008": (one(F08, "Amazon.com opened its virtual doors on the World Wide Web in July 1995 and we offer Earth’s Biggest Selection.") + " "
              + one(F08, "We seek to be Earth’s most customer-centric company for three primary customer sets: consumer customers, seller customers and developer "
                         "customers.") + " "
              + one(F08, "Our businesses are rapidly evolving and intensely competitive.") + " " + one(F08, COMP) + " (FY2008 10-K)")}
LINE = "online retail: media, electronics and other general merchandise, own sales and other sellers'"
LINE2 = LINE + "; web services for developers"
V = [vintage("F2006", 2004, WHY["F2006"], LINE2, "FY2006 10-K",
             one(F06, "In August 2006, our Board of Directors authorized a 24-month program to repurchase up to an aggregate of $500 million of our common stock.")
             + " " + one(F06, "We repurchased 8.2 million shares of our common stock for $252 million in 2006 under this program.") + " (FY2006 10-K); no dividend"),
     vintage("F2007", 2004, WHY["F2007"], LINE2, "FY2007 10-K",
             one(F07, "In April 2007, our Board authorized a new 24-month program to repurchase up to $500 million of our common stock, which was replaced in "
                      "February 2008 by a 24-month program to repurchase up to $1 billion of our common stock.") + " (FY2007 10-K); no dividend"),
     vintage("F2008", 2004, WHY["F2008"], LINE2, "FY2008 10-K",
             one(F08, "We repurchased 2.2 million shares of common stock for $100 million in 2008 under the $1 billion repurchase program authorized by our Board of "
                      "Directors in February 2008.") + " (FY2008 10-K); no dividend",
             "; FY08 holds a $53M gain on the sale of the European DVD rental assets, a fraction of its $901M pre-tax income, and stays in")]
SQ = ("On June 1, 1998, the Company effected a 2-for-1 stock split in the form of a stock dividend to stockholders of record on May 20, 1998. On January 4, 1999, "
      "the Company effected a 3-for-1 stock split in the form of a stock dividend to the stockholders of record on December 18, 1998. On September 1, 1999, the "
      "Company effected a 2-for-1 stock split in the form of a stock dividend to stockholders of record on August 12, 1999.")
quote(D["F2000"], SQ)
SPLITS = [{"published": SOURCES[SID["F2000"]]["published"], "source": SID["F2000"], "effective": e, "ratio": n, "label": lab,
           "note": "effective on Yahoo's split date, the first trading day on the new basis; it precedes the P/E window and every per-share fact a model reads"}
          for e, n, lab in (("1998-06-02", 2, "two-for-one"), ("1999-01-05", 3, "three-for-one"), ("1999-09-02", 2, "two-for-one"))]
SPLITS[0]["quote"] = SQ

# ── price check: the 10-Ks' tables of quarterly high and low closing prices, against the price data as traded ─────────────────────
PRICE = {}
closes = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c
          for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None}
for f in ("F2006", "F2007", "F2008"):
    ls = text(D[f])[1]
    i = ls.index("High | Low")
    yr = None
    for ln in ls[i + 1:i + 11]:
        m = re.match(r"Year ended December 31, (\d{4})", ln)
        if m:
            yr = int(m.group(1))
            continue
        w, hi, lo = [c.strip() for c in ln.split("|")]
        q = ["First Quarter", "Second Quarter", "Third Quarter", "Fourth Quarter"].index(w)
        CHECK[D[f]].append(ln)
        days = [d for d in closes if d[:4] == str(yr) and (int(d[5:7]) - 1) // 3 == q]
        fx = retro_tool.split_factor(chart, max(days))
        got = [round(max(closes[d] for d in days) * fx, 2), round(min(closes[d] for d in days) * fx, 2)]
        PRICE[f"{yr} Q{q + 1}"] = {"high": float(hi), "low": float(lo), "source": SID[f]}
        if (yr, q) == (2005, 1):        # the one figure that differs: the 10-K's $36.64 high, the price data's highest close $36.50
            assert got == [36.5, float(lo)] and hi == "36.64"
            PRICE["2005 Q2"]["note"] = "the price data's highest close of the quarter is $36.50 (2005-06-01); every other high and low agrees to the cent"
        else:
            assert max(abs(got[0] - float(hi)), abs(got[1] - float(lo))) < 0.0051, (f, yr, w, got, hi, lo)

FACTS = {
    "_doc": ("Amazon.com, Inc. (Nasdaq: AMZN, CIK 1018724): the dated fact sheet for the retrospective series (retro/README.md, 'AMZN'). Generated by "
             "retro/generators/amzn/gen_amzn.py from the filings themselves (a full-data batch); every source's date is EDGAR's acceptance time by the "
             "acceptance-time rule. $ millions unless a key says otherwise. Prices are as traded, checked against the 10-Ks' closing-price tables."),
    "ticker": "AMZN", "cik": CIK, "sources": SOURCES, "fiscal_calendar": "calendar year (fiscal year ends December 31)", "price_basis": "as traded",
    "price_check_usd": PRICE, "history_vintages": V, "prints": PRINTS, "guides": GUIDES, "dividends": [], "events": [], "company_names": [],
    "splits": SPLITS, "fy2003_mirror_test": FY03, "fy2004_mirror_test": FY04, "rule_t": RT}
out = A.out or os.path.join(REPO, "retro", "facts", "AMZN.json")
new = json.dumps(FACTS, ensure_ascii=False, indent=1) + "\n"
if A.check:
    same = open(out, encoding="utf-8").read() == new
    print("the sheet on disk", "matches the filings byte for byte" if same else "DIFFERS from what the filings give")
    sys.exit(0 if same else 1)
with open(out, "w", encoding="utf-8") as fh:
    fh.write(new)
ck = A.checklist or os.path.join(SP, "checklist_amzn.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({p: list(dict.fromkeys(v)) for p, v in CHECK.items()}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PRINTS)} prints, {len(GUIDES)} guides, {len(SOURCES)} sources; "
      f"{sum(len(set(v)) for v in CHECK.values())} checklist strings -> {ck}")
for k in ("sales", "gross_margin", "opex_gap", "inventory_gap", "op_margin"):
    print(k, RT[k]["values"], RT[k]["thresholds"])
