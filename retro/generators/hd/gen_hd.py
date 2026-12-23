#!/usr/bin/env python3
"""Generate retro/facts/HD.json (2008-2009) from The Home Depot's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual reports of FY1998-FY2002: from a typed snippet
asserted in the filing, whitespace, '$' and dot leaders flattened); every rate, margin, change and rule-T value is computed, never typed; every
quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only
filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 354950 <dir>
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 1997-01-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 2006-08-01 --to 2009-12-31 --forms 10-Q 8-K 8-K/A
    python3 retro/tools/edgar.py fetch 354950 <dir> --from 2007-07-01 --to 2007-08-31 --forms "SC TO-I" "SC TO-I/A"

    python3 -I retro/generators/hd/gen_hd.py --filings <dir> [--out retro/facts/HD.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hd.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "HD.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 354950
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HD")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def flat(s):
    s = s.replace("|", " ").replace("$", " ")
    s = re.sub(r"\.{3,}", " ", s)
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:140])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    neg = t.startswith("(")
    v = float(t.strip("()"))
    return -v if neg else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–-]$")


def row(p, label, n, after=None, nth=0):
    """The n figures of the row whose first cell matches `label` (a regular expression), the nth such row after the line matching
    `after`: cells that are not figures (percent changes, footnotes) are dropped, a dash is zero. Returns the figures and keeps the row."""
    lines = text(p)[2]
    i0 = 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    cells = [c.strip() for c in x.split("|")[1:]]
    v = [num(c) for c in cells if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


LAST_ROW = []


def S(p, snippet):
    """The snippet is in the plain-text filing p (flattened); returns its figures in order (labels, footnotes, percent changes out)."""
    f = flat(snippet)
    assert f in text(p)[1], (os.path.basename(p), snippet[:140])
    LAST_ROW.append(f)
    return [num(t) for t in f.split() if re.fullmatch(r"\(?[\d,]*\.?\d+\)?", t)]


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
    assert day <= CUT, acc
    return day, when


SOURCES = {}


def src(sid, acc, title, supports):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100, 2) + 0.0          # + 0.0: no "-0.0"
pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
mil = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── sources: the annual reports (rule T and the history), the vintages ───────────────────────────────────────────────────────
NAME = "The Home Depot, Inc."
F98 = src("HD1", "0000950144-99-004643", f"{NAME} FY1998 10-K, Exhibit 13 (annual report)", "rule T: 1997 against 1996")
F99 = src("HD2", "0000950144-00-005338", f"{NAME} FY1999 10-K, Exhibit 13 (annual report)", "rule T: year-end 1998 and 1999 inventories")
F00 = src("HD3", "0000950144-01-005194", f"{NAME} FY2000 10-K, Exhibit 13 (annual report)", "rule T: 1998 against 1997 and 1999 against 1998; year-end 1999 and 2000 inventories")
F01 = src("HD4", "0000950144-02-004155", f"{NAME} FY2001 10-K, Exhibit 13 (annual report)", "rule T: year-end 2000 and 2001 inventories")
F02 = src("HD5", "0000950144-03-005180", f"{NAME} FY2002 10-K, Exhibit 13 (annual report)", "rule T: 2001 against 2000; the sales of fiscal 2001's extra week; year-end 2001 and 2002 inventories")
F03 = src("HD6", "0001047469-04-011651", f"{NAME} FY2003 10-K, Exhibit 13 (annual report)", "rule T: 2002 against 2001; year-end 2002 and 2003 inventories")
F04 = src("HD7", "0001047469-05-009783", f"{NAME} FY2004 10-K, Exhibit 13 (annual report)", "rule T: 2003 and 2004 on the pro forma EITF 02-16 basis; year-end 2003 and 2004 inventories")
F05 = src("HD8", "0001047469-06-004211", f"{NAME} FY2005 10-K", "rule T: year-end 2004 and 2005 inventories")
F06 = src("HD9", "0001047469-07-002295", f"{NAME} FY2006 10-K", "history vintage FY2006 (1997-2006, HD Supply included); rule T: 2005 and 2006, comparable store sales 1997-2006; the 'why'; the dividend")
F07 = src("HD10", "0001047469-08-004077", f"{NAME} FY2007 10-K", "history vintage FY2007 (1998-2007, continuing operations from 2003); the 'why'; the dividend")
F08 = src("HD11", "0000950144-09-002875", f"{NAME} FY2008 10-K", "history vintage FY2008 (1999-2008); fiscal 2008 excluding the charges; the 'why'; the dividend")
P = {F98: path("0000950144-99-004643", "EX-13__8"), F99: path("0000950144-00-005338", "EX-13__5"), F00: path("0000950144-01-005194", "EX-13__*ex13.txt"),
     F01: path("0000950144-02-004155", "EX-13__*ex13.txt"), F02: path("0000950144-03-005180", "EX-13__*exv13.txt"),
     F03: path("0001047469-04-011651", "EX-13__*.rows.txt"), F04: path("0001047469-05-009783", "EX-13__*.rows.txt"), F05: path("0001047469-06-004211", "10-K__*.rows.txt"),
     F06: path("0001047469-07-002295", "10-K__*.rows.txt"), F07: path("0001047469-08-004077", "10-K__*.rows.txt"), F08: path("0000950144-09-002875", "10-K__*.rows.txt")}
YR = {F98: 1998, F99: 1999, F00: 2000, F01: 2001, F02: 2002, F03: 2003, F04: 2004, F05: 2005, F06: 2006, F07: 2007, F08: 2008}
seq = lambda last, n: [str(last - k) for k in range(n)]

# ── the statements of earnings (net sales, gross profit, operating income) and the year-end inventories ──
ST, INV = {}, {}
TYPED = {F98: ("NET SALES $ 30,219 $ 24,156 $ 19,535", "Gross Profit 8,605 6,781 5,434", "OPERATING INCOME 2,661 1,896 1,526", "Merchandise Inventories 4,293 3,602"),
         F99: ("Net Sales $ 38,434 $ 30,219 $ 24,156", "Gross Profit 11,411 8,605 6,781", "Operating Income 3,795 2,661 1,896", "Merchandise Inventories 5,489 4,293"),
         F00: ("Net Sales $45,738 $38,434 $30,219", "Gross Profit 13,681 11,411 8,605", "Operating Income 4,191 3,808 2,670", "Merchandise Inventories 6,556 5,489"),
         F01: ("NET SALES $ 53,553 $ 45,738 $ 38,434", "Gross Profit 16,147 13,681 11,411", "OPERATING INCOME 4,932 4,191 3,808", "Merchandise Inventories 6,725 6,556"),
         F02: ("NET SALES $ 58,247 $ 53,553 $ 45,738", "GROSS PROFIT 18,108 16,147 13,681", "OPERATING INCOME 5,830 4,932 4,191", "Merchandise Inventories 8,338 6,725")}
for sid, sn in TYPED.items():
    ST[sid] = {k: dict(zip(seq(YR[sid], 3), S(P[sid], s))) for k, s in zip(("rev", "gp", "op"), sn)}
    INV[sid] = dict(zip(seq(YR[sid], 2), S(P[sid], sn[3])))


def dollars(p, label, n):
    """the first row of the filing with this label and exactly n figures, all of them dollars (the percent-of-sales table comes first)"""
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[2]]
    for x in lines:
        c = [z.strip() for z in x.split("|")]
        if re.fullmatch(label, c[0]) and "%" not in x and len(c) == n + 1 and all(NUM.match(z) for z in c[1:]) and max(abs(num(z)) for z in c[1:]) > 100:
            CHECK.setdefault(p, []).append(x)
            return [num(z) for z in c[1:]]
    raise AssertionError((os.path.basename(p), label, n))


for sid in (F03, F04, F05, F06, F07, F08):
    ST[sid] = {k: dict(zip(seq(YR[sid], 3), dollars(P[sid], lab, 3))) for k, lab in (("rev", "NET SALES"), ("gp", "GROSS PROFIT"), ("op", "OPERATING INCOME"))}
    INV[sid] = dict(zip(seq(YR[sid], 2), dollars(P[sid], "Merchandise Inventories", 2)))

# ── the 10-year summaries: sales, diluted EPS, shares, comparable store sales; the older years are in the table's second half ──
SUMM = {}


def summ(sid, label, n1, n2):
    p, lines = P[sid], [re.sub(r"\s+", " ", x).strip() for x in text(P[sid])[2]]
    i0 = [i for i, x in enumerate(lines) if x == "10-Year Summary of Financial and Operating Results"][-1]
    hits = [x for x in lines[i0:] if re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) == 2, (sid, label, hits)
    out = []
    for x, n in zip(hits, (n1, n2)):
        CHECK.setdefault(p, []).append(x)
        out += [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())][-n:]
    assert len(out) == 10, (sid, label, out)
    return dict(zip(seq(YR[sid], 10), out))


for sid, n1, n2 in ((F06, 2, 8), (F07, 3, 7), (F08, 3, 7)):
    SUMM[sid] = {"rev": summ(sid, "Net sales", n1, n2), "eps": summ(sid, r"Diluted earnings per share \(\$\)(\(2\))?", n1, n2),
                 "sh": summ(sid, "Diluted weighted average number of common shares", n1, n2),
                 "comps": summ(sid, r"Comparable store sales increase \(decrease\) \(%\)[()\d]*", n1, n2)}
    for y in seq(YR[sid], 3):
        assert SUMM[sid]["rev"][y] == ST[sid]["rev"][y], (sid, y)

# ── rule T over fiscal 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# that reports both years ──
X53 = 880.0
quote(P[F02], "Approximately $880 million of the increase in sales was attributable to the additional week in fiscal 2001.")
NR97 = 104.0
quote(P[F98], "the Company recorded a pre-tax non-recurring charge of $104 million in fiscal 1997")
p4 = P[F04]
quote(p4, "as if advertising co-op allowances had always been treated as a reduction of Cost of Merchandise Sold in accordance with EITF 02-16")
i4 = next(i for i, x in enumerate(text(p4)[2]) if x.startswith("GROSS PROFIT As Reported"))
pf = lambda k: [num(c.strip()) for c in text(p4)[2][i4 + k].split("|")[1:]]
for k in (1, 5):
    CHECK[p4].append(re.sub(r"\s+", " ", text(p4)[2][i4 + k]).strip())
assert text(p4)[2][i4 + 4].startswith("OPERATING INCOME As Reported")
PF = {"gp": dict(zip(seq(2004, 3), pf(1))), "op": dict(zip(seq(2004, 3), pf(5)))}
RT = {"_doc": "Rule T values behind the engine's signal thresholds (retro/README.md, 'HD'): fiscal 1997-2006, the decade of the FY2006 10-K, the vintage public on 2008-01-04. "
              "Each year-on-year change comes from the latest 10-K published by then that reports both years, HD Supply's businesses included. Company-published figures without an item replace "
              "the reported ones: sales growth of 2001 and 2002 and their inventory gaps leave out the $880 million of fiscal 2001's extra week; 1997's operating margin leaves out the "
              "$104 million non-recurring charge; the margins of 2003 and 2004 are the FY2004 10-K's pro forma figures, as if EITF 02-16 had always applied. Fiscal 1996 also had 53 "
              "weeks, but no filing gives that week's sales, so 1997's growth is as reported.",
      "comps": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}, "gross_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}},
      "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}}, "inventory_gap": {"unit": 1, "lower_is_better": True, "values": {}, "raw": {}},
      "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}
UP06 = [F98, F99, F00, F01, F02, F03, F04, F05, F06]
r2 = lambda x: round(x + 1e-12, 2) + 0.0
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    RT["comps"]["values"][b], RT["comps"]["raw"][b] = SUMM[F06]["comps"][b], {"source": F06}
    s3 = [s for s in UP06 if a in ST[s]["rev"] and b in ST[s]["rev"]][-1]
    q = ST[s3]
    r0, r1 = q["rev"][a], q["rev"][b]
    g0, g1 = r0 - (X53 if y == 2002 else 0), r1 - (X53 if y == 2001 else 0)
    wk = {"extra_week_m": X53, "extra_week_source": F02} if y in (2001, 2002) else {}
    RT["revenue"]["raw"][b] = {"source": s3, "net_sales_m": [r0, r1], **wk}
    RT["revenue"]["values"][b] = r2((g1 / g0 - 1) * 100)
    gp, op, sg, so = [q["gp"][a], q["gp"][b]], [q["op"][a], q["op"][b]], s3, s3
    if y in (2003, 2004):
        gp, op, sg, so = [PF["gp"][a], PF["gp"][b]], [PF["op"][a], PF["op"][b]], F04, F04
        r0, r1 = ST[F04]["rev"][a], ST[F04]["rev"][b]
    note = {}
    if y in (1997, 1998):                          # 1997 without its non-recurring charge, on either side of the change
        op[0 if y == 1998 else 1] += NR97
        note = {"non_recurring_charge_added_back_m": NR97}
    RT["gross_margin"]["raw"][b] = {"source": sg, "net_sales_m": [r0, r1], "gross_profit_m": gp}
    RT["gross_margin"]["values"][b] = r2((gp[1] / r1 - gp[0] / r0) * 1e4)
    RT["op_margin"]["raw"][b] = {"source": so, "net_sales_m": [r0, r1], "operating_income_m": op, **note}
    RT["op_margin"]["values"][b] = r2((op[1] / r1 - op[0] / r0) * 1e4)
    s2 = [s for s in UP06 if a in INV[s] and b in INV[s]]
    if s2:
        s2, iv = s2[-1], None
        iv = [INV[s2][a], INV[s2][b]]
    else:                                         # year-end 1996: the FY1997 10-K's balance sheet
        s2 = src("HD0", "0000950144-98-005045", f"{NAME} FY1997 10-K, Exhibit 13 (annual report)", "rule T: year-end 1996 and 1997 inventories")
        iv = S(path("0000950144-98-005045", "EX-13__6"), "Merchandise Inventories 3,602 2,708")[::-1]
    x0, x1 = q["rev"][a], q["rev"][b]
    RT["inventory_gap"]["raw"][b] = {"source": s2, "inventory_m": iv, "net_sales_m": [x0, x1], **wk}
    RT["inventory_gap"]["values"][b] = r2((iv[1] / iv[0] - 1) * 100 - (g1 / g0 - 1) * 100)
for k, r in RT.items():
    if k == "_doc":
        continue
    v = sorted(r["values"].values())
    n = len(v)
    assert n == 10, k
    med = (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if r["lower_is_better"] else (v[0], v[-1])
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(worst + (worst - med)), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}

# ── the recast of August 31, 2007: fiscal 2006 and the April 2007 balance sheet without HD Supply ──
RC = src("HD12", "0000950144-07-008356", f"{NAME} 8-K of August 31, 2007 (exhibit 99.1)", "fiscal 2006 without HD Supply: net sales, operating income, income from continuing operations, diluted "
         "shares (the base of the fiscal 2007 guides); April 29, 2007 inventories without HD Supply")
prc = path("0000950144-07-008356", "EX-99.1__*.rows.txt")
quote(prc, "HD Supply has been treated as a discontinued operation")
fy6 = r"^For the Year Ended January 29, 2007"
rc_rev, rc_op, rc_ni = (row(prc, lab, n, after=fy6)[k] for lab, n, k in (("Net sales", 4, 3), ("Operating income", 3, 2), ("Income from continuing operations", 4, 1)))
rc_ni = row(prc, "Income from continuing operations", 4, after=fy6)[0] + rc_ni          # historical less HD Supply, before the tender offer's own adjustment
rc_sh = row(prc, r"Diluted weighted average common shares\(5\)", 2, after=fy6)[0]
RC_EPS, RC_OM = round(rc_ni / rc_sh, 2), round(rc_op / rc_rev * 100, 2)
rc_inv = row(prc, "Merchandise inventories", 3)[2]

# ── history vintages: each a 10-K's own 10-year summary, so one filing per vintage ───────────────────────────────────────────
quote(P[F06], "(2) Diluted earnings per share for fiscal 1997, excluding a $104 million non-recurring charge, were $0.55.")
x8 = quote(P[F08], "Excluding the Rationalization Charges and the write-down of our investment in HD Supply, Diluted Earnings per Share from Continuing Operations for fiscal 2008 were $1.78")
NORM = {F06: "reported diluted EPS from the FY2006 10-K's 10-year summary, HD Supply's businesses included; 1997 is the company's $0.55 excluding a $104 million non-recurring charge ($0.52 reported)",
        F07: "diluted EPS from the FY2007 10-K's 10-year summary, continuing operations from 2003 (the company: discontinued operations before 2003 were not material); as reported, no year has a "
             "company figure excluding a one-off",
        F08: "diluted EPS from the FY2008 10-K's 10-year summary, continuing operations from 2003 (the company: discontinued operations before 2003 were not material); 2008 is the company's $1.78 "
             "excluding the rationalization charges and the write-down of its HD Supply investment ($1.37 reported)"}
quote(P[F07], "The discontinued operations prior to 2003 were not material.")
quote(P[F08], "The discontinued operations in fiscal years prior to 2003 were not material.")


def vint(sid, whyq, capital, repo, stores_q, ends):
    p, last = P[sid], YR[sid]
    y, y0, fl, k10 = str(last), str(last - 1), f"FY{last % 100:02d}", f"FY{last} 10-K"
    t, q = SUMM[sid], ST[sid]
    ys = [str(k) for k in range(last - 9, last + 1)]
    gaap = {k: t["eps"][k] for k in ys}
    norm = dict(gaap)
    if last == 2006:
        norm["1997"] = 0.55
    ebt = dollars(p, r"EARNINGS (FROM CONTINUING OPERATIONS )?BEFORE PROVISION FOR INCOME TAXES", 3)[0]
    tax = dollars(p, "Provision for Income Taxes", 3)[0]
    ni = abs(dollars(p, "Interest( and Other)?, net", 3)[0])
    op, opn, tn, nn = q["op"][y], "operating income", f"provision ${tax:,.0f}M / pre-tax earnings ${ebt:,.0f}M", "net interest"
    gp = q["gp"][y]
    assert abs(op - ni - ebt) < 1.5, sid
    if last == 2008:                              # the 10-K's own table without the charges
        norm["2008"] = 1.78
        a5 = r"^Net Sales \| 71,288"
        op = row(p, "Operating Income", 4, after=a5)[2]
        ni = row(p, "Interest and Other, net", 4, after=a5)[2]
        ebt, tax = row(p, "Earnings [Ff]rom Continuing Operations Before Provision for Income Taxes", 4, after=a5)[2], row(p, "Provision for Income Taxes", 4, after=a5)[2]
        gp = row(p, "Gross Profit", 4, after=a5)[2]
        assert abs(op - ni - ebt) < 1.5
        opn, tn, nn = "operating income excluding the rationalization charges", f"provision ${tax:,.0f}M / pre-tax earnings ${ebt:,.0f}M, both excluding the charges", "interest and other, net, excluding the write-down"
    cf = dollars(p, "Net Cash Provided by Operating Activities", 3)[0]
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[2]]
    cxr = next(x for x in lines if x.startswith("Capital Expenditures, net of"))
    CHECK[p].append(cxr)
    cx = -num(cxr.split("|")[1].strip())
    quote(p, "The Company's fiscal year is a 52- or 53-week period ending on the Sunday nearest to January 31." if last < 2008 else
          "The Company’s fiscal year is a 52- or 53-week period ending on the Sunday nearest to January 31.")
    for d in ends.values():
        assert f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" in text(p)[0], (sid, d)
    grp = [(z.split("|")[0].strip(), [float(c.strip().rstrip("%")) for c in z.split("|")[1:3]]) for z in lines
           if re.match(r"(Building materials, lumber and millwork|Plumbing, electrical and kitchen|Hardware and seasonal|Paint(,| and) flooring( and wall covering)?) \| [\d.]+%? \| [\d.]+%? \| [\d.]+%?$", z)]
    assert len(grp) == 4 and all(abs(sum(g[1][k] for g in grp) - 100) < 0.11 for k in (0, 1)), (sid, grp)
    CHECK[p] += [z for z in lines if z.split("|")[0].strip() in {g[0] for g in grp} and len(z.split("|")) == 4]
    if last == 2006:                              # the product groups are shares of the Retail segment's sales
        rs = [num(next(x for x in lines[i:] if x.startswith("Net Sales |")).split("|")[1].strip()) for i in [i for i, x in enumerate(lines) if "Net Sales | 79,027" in x or "Net Sales | 77,022" in x][:2]]
        assert rs == [79027, 77022], rs
        basis = "FY06 Retail segment product groups (FY2006 10-K)"
    else:
        rs = [q["rev"][y], q["rev"][y0]]
        basis = f"{fl} product groups ({k10})"
    groups = [[n, round(rs[0] * s[0] / 1e5, 3), pct1(rs[1] * s[1], rs[0] * s[0])] for n, s in grp]
    quote(p, stores_q)
    st = re.search(r"operating (\d,\d{3}) stores|fiscal 2008 to (\d,\d{3})", stores_q)
    st = st.group(1) or st.group(2)
    div = row(p, r"Fourth Quarter Ended .*", 3)[2]
    return {"published": SOURCES[sid]["published"], "sources": [sid], "company": NAME, "exchange": "NYSE", "fy_label": fl,
            "why": "Home Depot: " + "; ".join(f"'{quote(p, s)}'" for s in whyq) + f" (the {k10}'s own words): a home improvement retailer whose demand follows housing and home improvement spending by its own "
                   "account; no disruption theme is live for it",
            "fiscal_year_ends": ends, "eps_gaap": gaap, "eps_normalized": norm, "eps_sources": {k: sid for k in ys}, "revenue_usd_b": {k: round(t["rev"][k] / 1000, 3) for k in ys},
            "diluted_shares_m": {k: t["sh"][k] for k in ys}, "normalization": NORM[sid], "pe_window_start": None, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round(op / q["rev"][y] * 100, 2), "prev_fy_op_margin_note": f"{fl} {opn} ${op:,.0f}M / net sales ${q['rev'][y]:,.0f}M ({k10})",
            "prev_fy_gross_margin": round(gp / q["rev"][y] * 100, 2), "prev_fy_sales_growth": pct1(q["rev"][y0], q["rev"][y]), "prev_fy_comps": t["comps"][y],
            "prev_fy_stores": f"{st} stores", "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: {tn} ({k10})",
            "net_interest_b": round(ni / 1000, 3), "net_interest_note": f"{fl} {nn} ({k10})", "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl,
            "fcf_note": f"net cash provided by operating activities ${cf:,.0f}M less capital expenditures ${cx:,.0f}M", "cash_return_text": capital, "capital_quote": quote(p, repo),
            "business_line": "home improvement stores", "groups": groups, "groups_basis": basis,
            "dividend_annual": round(div * 4, 2), "dividend_note": f"${div * 4:.2f} a year: ${div:.3f} declared in the last quarter of {fl} ({k10})"}


V = [vint(F06, ["The Home Depot, Inc. is the world's largest home improvement retailer and the second largest retailer in the United States", "Our business is highly competitive, based in part on price, store "
                "location, customer service and depth of merchandise.", "In the face of a slowdown in the housing market, our retail comparable store sales declined 2.8% in fiscal 2006"],
          "$8.1 billion of share repurchases and dividends in 2006", "to fund $8.1 billion of share repurchases and dividends", "As of the end of fiscal 2006, we were operating 2,147 stores",
          {"2004": "2005-01-30", "2005": "2006-01-29", "2006": "2007-01-28"}),
     vint(F07, ["The Home Depot, Inc. is the world's largest home improvement retailer and the second largest retailer in the United States",
                "In recent months, the housing, residential construction and home improvement markets have deteriorated dramatically."],
          "$10.8 billion of shares repurchased in 2007, $10.7 billion of it in the tender offer", "We repurchased 293 million shares for $10.8 billion in fiscal 2007",
          "As of the end of fiscal 2007, we were operating 2,234 stores", {"2005": "2006-01-29", "2006": "2007-01-28", "2007": "2008-02-03"}),
     vint(F08, ["The Home Depot, Inc. is the world’s largest home improvement retailer",
                "In 2008, the housing, residential construction and home improvement markets have deteriorated dramatically and more severely than was previously anticipated."],
          "$70 million of shares repurchased in 2008", "We repurchased 2.4 million shares for $70 million in fiscal 2008", "bringing our total store count at the end of fiscal 2008 to 2,274", {"2006": "2007-01-28", "2007": "2008-02-03", "2008": "2009-02-01"})]

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (mid-August)", 2: "Q3 FY{f} print (mid-November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (mid-to-late May)"}
MON = "January February March April May June July August September October November December".split()


def first2(p, label, after=None, nth=0):
    """the first figures of the row (this quarter, the year-ago quarter, ...); the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    x = [re.sub(r"\s+", " ", z).strip() for z in lines[i0:] if "|" in z and re.fullmatch(label, z.split("|")[0].strip())][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]


def prt(sid, acc, q, fy, end, capital, capital_quotes, comps, growth=None, inv=None, adj=None, stores=None, restates=None, **notes):
    """comps: (figure, the release's sentence). growth: the release's growth without the extra week. inv: how the year-ago inventory is read (None: as shown;
    'nr': it includes HD Supply, no comparable figure; or a figure without HD Supply and its source). adj: the results without the charges."""
    p = path(acc, "EX-99.1__*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net sales, gross profit, operating income, comparable store sales, transactions, ticket, inventories, diluted EPS" + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    rv, gp, op = first2(p, "NET SALES"), first2(p, "GROSS PROFIT"), first2(p, "OPERATING INCOME")
    e = first2(p, r"DILUTED EARNINGS PER SHARE( FROM CONTINUING OPERATIONS)?")
    sh = first2(p, "Diluted Weighted Average Common Shares")
    iv, ca = first2(p, "Merchandise Inventories"), first2(p, "Cash and Short-Term Investments")
    tr, tk = first2(p, "Number of Customer Transactions"), first2(p, r"Average Ticket( \(actual\))?")
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "margin_rev_m": rv[0], "margin_rev_prior_m": rv[1],
           "inv_m": iv[0], "inv_prior_m": iv[1], "diluted_shares_m": sh[0], "transactions_m": [tr[0], tr[1]], "ticket_usd": [tk[0], tk[1]]}
    d = {}
    if inv == "nr":
        raw["inv_prior_m"] = None
        d["inventory_note"] = f"the year-ago ${iv[1] / 1000:.2f}B includes HD Supply, so no growth rate"
    elif inv:
        assert inv[0] != iv[1]
        raw["inv_prior_m"] = inv[0]
        d["inventory_note"] = f"against ${inv[0] / 1000:.2f}B a year earlier without HD Supply (8-K of August 31, 2007; the release shows ${iv[1] / 1000:.2f}B with it)"
        d["inventory_source"] = inv[1]
    eps, eps0, extra = e[0], e[1], {}
    if adj:
        extra = adj(p, raw)
        eps, eps0 = extra.pop("eps", eps), extra.pop("eps0", eps0)
    if growth:                                    # a release's own growth without the extra week replaces the reported one (LOW rule T, PEP)
        raw["company_growth_pct"] = growth[0]
        d.update(growth_note=growth[1], growth_quote=quote(p, growth[2]))
    g = raw.get("company_growth_pct", pct1(rv[1], rv[0]))
    m, m0 = raw["gp_m"] / raw["margin_rev_m"] * 100, raw["gp_prior_m"] / raw["margin_rev_prior_m"] * 100
    o, o0 = raw["op_m"] / raw["margin_rev_m"] * 100, raw["op_prior_m"] / raw["margin_rev_prior_m"] * 100
    ip = pct1(raw["inv_prior_m"], iv[0]) if raw["inv_prior_m"] else None
    quote(p, comps[1])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": g, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": None if ip is None else round(ip - g, 1) + 0.0,
         "comps_pct": comps[0], "comps_note": f"comparable store sales {comps[0]:+.1f}%" + (f" ({comps[2]})" if len(comps) > 2 else ""),
         "volumes": f"customer transactions {tr[0]:,.0f}M ({pct1(tr[1], tr[0]):+.1f}%), average ticket ${tk[0]:.2f} ({pct1(tk[1], tk[0]):+.1f}%)",
         "eps_q": eps, "eps_q_prior": eps0, "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), **d, "rows": LAST_ROW[k0:], "quotes": [quote(p, s) for s in capital_quotes]}
    d.update(extra)
    d.update(notes)
    if q == 4:
        four = {k: first2(p, lab, after=None if k == "rev" else r"^NET SALES") for k, lab in (("rev", "NET SALES"), ("gp", "GROSS PROFIT"), ("op", "OPERATING INCOME"), ("ni", "Interest( and Other)?, net"), ("ebt", r"EARNINGS (\(LOSS\) )?FROM CONTINUING "
                r"OPERATIONS BEFORE PROVISION (\(CREDIT\) )?FOR INCOME TAXES"), ("tax", r"Provision (\(Credit\) )?for Income Taxes"), ("eps", "DILUTED EARNINGS PER SHARE FROM CONTINUING OPERATIONS"),
                ("sh", "Diluted Weighted Average Common Shares"))}
        full = {}
        for k, lab in four.items():               # quarter, year-ago, change, year, prior year, change
            x = [c.strip() for c in LAST_ROW[-len(four) + list(four).index(k)].split("|")[1:]]
            x = [c for c in x if NUM.match(c) or re.fullmatch(r"\([\d.,]+", c) or re.match(r"\(?[\d.,]+\)?%$", c)]
            assert len(x) == 6, (quarter, k, x)
            full[k] = (num(x[3]), num(x[4]))
        fl = f"FY{f2}"
        Y = {k: v[0] for k, v in full.items()}
        what = "from continuing operations"
        if fy == 2008:                            # the release's own full-year table without the charges
            aft = r"^Year Ended 2-1-09"
            third = lambda lab: first2(p, lab, after=aft)[2]
            Y["gp"], Y["op"], Y["ni"], Y["eps"] = third("Gross Profit"), third("Operating Income"), third("Interest and Other, net"), third("Diluted Earnings Per Share from Continuing Operations")
            Y["ebt"] = Y["op"] - Y["ni"]
            Y["tax"] = Y["ebt"] - third("Earnings from Continuing Operations")
            what += " excluding the charges ($1.37 reported)"
        assert abs(Y["op"] - Y["ni"] - Y["ebt"]) < 1.5, quarter
        quote(p, stores[1])
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["eps"], "revenue_usd_b": round(Y["rev"] / 1000, 3), "diluted_shares_m": Y["sh"],
                          "normalization_note": f"{fl} diluted EPS ${Y['eps']:.2f} {what}, from the {quarter} release", "op_margin": round(Y["op"] / Y["rev"] * 100, 2),
                          "op_margin_note": f"{fl} operating income{' excluding the charges' if fy == 2008 else ''} ${Y['op']:,.0f}M / net sales ${Y['rev']:,.0f}M ({quarter} release)",
                          "gross_margin": round(Y["gp"] / Y["rev"] * 100, 2), "sales_growth": pct1(full["rev"][1], full["rev"][0]), "comps_pct": stores[2], "stores": f"{stores[0]} stores",
                          "tax_rate": round(Y["tax"] / Y["ebt"], 4), "tax_note": f"{fl} effective rate: provision ${Y['tax']:,.0f}M / pre-tax ${Y['ebt']:,.0f}M" + (", both excluding the charges" if fy == 2008 else ""),
                          "net_interest_b": round(Y["ni"] / 1000, 3)}
        if restates:
            d["restates"] = {str(fy - 1): {"eps_normalized": full["eps"][1], "revenue_usd_b": round(full["rev"][1] / 1000, 3)}}
            d["restates_note"] = restates
    PR.append(d)


def adjusted(aft_now, aft_prior, col, op_only=False):
    """the release's table without the charges: this quarter's and the year-ago quarter's columns"""
    def f(p, raw):
        now = lambda lab: first2(p, lab, after=aft_now)[col]
        pri = lambda lab: first2(p, lab, after=aft_prior)[col]
        raw["reported_m"] = {k: raw[k] for k in ("gp_m", "gp_prior_m", "op_m", "op_prior_m")}
        raw.update(gp_m=now("Gross Profit"), op_m=now("Operating Income"), margin_rev_m=now("Net Sales"), gp_prior_m=pri("Gross Profit"), op_prior_m=pri("Operating Income"), margin_rev_prior_m=pri("Net Sales"))
        return {"eps": now("Diluted Earnings Per Share"), "eps0": pri("Diluted Earnings Per Share"), "margin_note": "margins and EPS are the company's adjusted figures, both years",
                "eps_note": f"reported ${first2(p, 'DILUTED EARNINGS PER SHARE')[0]:.2f}"}
    return f


def adj_q4(p, raw):
    a = r"^Three Months Ended 2-1-09\(1\)"
    raw["reported_m"] = {k: raw[k] for k in ("gp_m", "op_m")}
    raw.update(gp_m=first2(p, "Gross Profit", after=a)[2], op_m=first2(p, "Operating Income", after=a)[2])
    return {"eps": first2(p, "Diluted Earnings Per Share from Continuing Operations", after=a)[2], "margin_note": "margins and EPS exclude the business rationalization charge and the write-down of the HD Supply investment",
            "eps_note": "reported $0.00 from continuing operations"}


def adj_q1(p, raw):
    quote(p, "These results reflect a nonrecurring charge of $543 million due to the recently announced closing of 15 stores and removal of 50 stores from the future growth pipeline.")
    quote(p, "Excluding this nonrecurring charge, the Company reported consolidated net earnings of $697 million, or $0.41 per diluted share.")
    raw["reported_m"] = {"op_m": raw["op_m"]}
    raw["op_m"] += 543
    return {"eps": 0.41, "margin_note": "operating margin and EPS exclude the $543 million store rationalization charge", "eps_note": "reported $0.21"}


NOBUY = "no share repurchase mentioned in the release"
prt("HD13", "0000950144-07-007860", 2, 2007, "2007-07-29", "a tender offer for 250 million shares under way, part of a $22.5 billion recapitalization plan", ["The tender offer is part of the Company’s overall $22.5 billion "
    "recapitalization strategy"], (-5.2, "reflecting negative comparable store sales of 5.2 percent"), inv="nr")
prt("HD14", "0001104659-07-082081", 3, 2007, "2007-10-28", "$10.7 billion of the $22.5 billion recapitalization plan completed, 'a cautious stance' on the rest",
    ["the Company has completed almost half, or $10.7 billion, of the recapitalization plan", "the Company believes it is prudent to take a cautious stance regarding the completion of the recapitalization until a more "
     "positive environment develops"], (-6.2, "reflecting negative comparable store sales of 6.2 percent"), inv="nr")
prt("HD15", "0001104659-08-012748", 4, 2007, "2008-02-03", NOBUY, [], (-8.3, "Comparable store sales for the quarter declined 8.3 percent."), inv="nr",
    growth=(-4.7, "13 weeks against 13; +1.5% as reported with the 14th week", "Excluding the 14th week, fourth quarter sales declined by 4.7 percent compared to the fourth quarter of 2006."),
    stores=("2,234", "At the end of the fourth quarter, the Company operated a total of 2,234 retail stores", -6.7),
    restates="FY06 restated by the Q4 FY07 release to continuing operations, without HD Supply ($2.55; $2.79 with it)")
quote(path("0001104659-08-012748", "EX-99.1__*.rows.txt"), "Comparable store sales for the year declined 6.7 percent.")
prt("HD16", "0001104659-08-034468", 1, 2008, "2008-05-04", NOBUY, [], (-6.5, "reflecting negative comparable store sales of 6.5 percent"), inv=(rc_inv, RC), adj=adj_q1)
prt("HD17", "0001104659-08-053707", 2, 2008, "2008-08-03", NOBUY, [], (-7.9, "Excluding the calendar shift, on a like for like basis, comparable store sales for the quarter were negative 7.2 percent.",
    "-7.2% without the calendar shift"))
prt("HD18", "0001104659-08-071388", 3, 2008, "2008-11-02", NOBUY, [], (-8.3, "Excluding the calendar shift, the Company’s like for like comp for the quarter was negative 7.1 percent.", "-7.1% without the calendar shift"))
prt("HD19", "0000950144-09-001555", 4, 2008, "2009-02-01", "'no further share repurchases' assumed for 2009", ["Assumes no further share repurchases in 2009."],
    (-13.0, "Comparable store sales for the fourth quarter were negative 13.0 percent and were negatively impacted by the calendar shift in 2008. Excluding the calendar shift, comparable store sales were negative 11.5 "
     "percent.", "-11.5% without the calendar shift"), adj=adj_q4,
    growth=(-12.0, "13 weeks against 13; -17.3% as reported against the 14 weeks of the year-ago quarter", "Excluding the additional week in 2007, sales declined by 12.0 percent from the fourth quarter of fiscal 2007."),
    stores=("2,274", "At the end of the fourth quarter, the Company operated a total of 2,274 retail stores", -8.7))
quote(path("0000950144-09-001555", "EX-99.1__*.rows.txt"), "Comparable store sales for the year declined 8.7 percent")
NB9 = "'no further share repurchases' assumed for 2009 (Q4 FY08 release)"
prt("HD20", "0000950144-09-004419", 1, 2009, "2009-05-03", NB9, [], (-10.2, "Comparable store sales for the first quarter were negative 10.2 percent"), adj=adjusted(r"^Three Months Ended 5-3-09", r"^Three Months Ended 5-4-08", 2))
prt("HD21", "0001193125-09-177142", 2, 2009, "2009-08-02", NB9, [], (-8.5, "Comparable store sales for the second quarter were negative 8.5 percent"), adj=adjusted(r"^Three Months Ended 8-2-09", r"^Three Months Ended 8-3-08", 2))
prt("HD22", "0001193125-09-236204", 3, 2009, "2009-11-01", NB9, [], (-6.9, "Comparable store sales for the third quarter were negative 6.9 percent"), adj=adjusted(r"^Three Months Ended 11-1-09", r"^Three Months Ended 11-2-08", 2))

# ── guides: one per filing that changes a number or the words of the year. A percent change is turned into dollars on the prior-year figure
# it is measured from; one-sided bounds and words give no figure ──
GUIDES = []
eps_of = lambda base, *chg: [round(base * (1 + c / 100) + 1e-9, 2) for c in chg]


def guide(sid, fy, doc, quotes, pat="EX-99.1__*.rows.txt", new=None, **kw):
    if new:
        src(sid, new[0], new[1], new[2])
    p = path(next(a for a in ROWS if SOURCES[sid]["url"].split("/")[-1][:-4] == a), pat)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


RCN = f"fiscal 2006's ${RC_EPS:.2f} from continuing operations (${rc_ni:,.0f}M / {rc_sh:,.0f}M shares, 8-K of August 31, 2007)"
guide("HD23", 2007, "July 10, 2007 release", ["with total retail sales down 1-2% and comparable store sales down mid-single digit",
      "Finally, the Company expects its operating margin to contract by 120-150 basis points due to negative same store sales and its continued investment in its core retail operations."],
      pat="EX-99.(A)(5)(A)__*.rows.txt", new=("0000950144-07-006473", f"{NAME} release of July 10, 2007 (exhibit to Schedule TO-I)", "fiscal 2007 guides without HD Supply: sales down 1-2%, operating margin down 120-150 basis points"),
      rev_guide=[-2, -1], rev_guide_note="retail sales on 52 weeks, comparable store sales down mid-single digit", rev_guide_base_b=round(rc_rev / 1000, 3), rev_guide_base_note="FY06 without HD Supply", base_source=RC,
      op_margin_guide_bp=[-150, -120], fy_margin_guide_base=RC_OM, fy_margin_guide_note=f"FY06 operating margin without HD Supply: ${rc_op:,.0f}M / ${rc_rev:,.0f}M (8-K of August 31, 2007)", margin_note="year-on-year change")
guide("HD13", 2007, "Q2 FY07 release", ["it expects its earnings per share from continuing operations to decline by 12—15 percent for fiscal 2007", "the 53rd week will add approximately three cents to its earnings per share outlook "
      "for fiscal 2007"], eps_guide=[round(v + 0.03, 2) for v in eps_of(RC_EPS, -15, -12)], eps_guide_pct=[-15, -12], eps_guide_base=RC_EPS, base_source=RC, eps_guide_note=f"-12% to -15% from {RCN}, plus three cents for the 53rd week")
guide("HD24", 2007, "Q3 FY07 10-Q", ["We expect our Diluted Earnings per Share from Continuing Operations to decline by approximately 11%, on a 52-week basis, for fiscal 2007.",
      "We expect that the 53rd week will add approximately five cents to our Earnings per Share outlook for fiscal 2007."], pat="10-Q__*.rows.txt",
      new=("0001104659-07-085623", f"{NAME} Q3 FY07 10-Q", "fiscal 2007 EPS from continuing operations down approximately 11% on 52 weeks, plus five cents for the 53rd week"),
      eps_guide=[round(v + 0.05, 2) for v in eps_of(RC_EPS, -11, -11)], eps_guide_pct=[-11, -11], eps_guide_base=RC_EPS, base_source=RC, eps_guide_note=f"about -11% from {RCN}, plus five cents for the 53rd week")
guide("HD15", 2008, "Q4 FY07 release", ["Total sales decline of 4 to 5 percent", "Operating margin decline of 170 to 210 basis points", "Continuing operations earnings per share decline of 19 to 24 percent"],
      eps_guide=eps_of(2.27, -24, -19), eps_guide_pct=[-24, -19], eps_guide_base=2.27, eps_guide_note="-19% to -24% from fiscal 2007's $2.27 from continuing operations",
      rev_guide=[-5, -4], rev_guide_note="comparable store sales down in the mid to high single digits", op_margin_guide_bp=[-210, -170], fy_margin_guide_base=PR[2]["fy_actual"]["op_margin"],
      fy_margin_guide_note=PR[2]["fy_actual"]["op_margin_note"], margin_note="year-on-year change")
guide("HD17", 2008, "Q2 FY08 release", ["the Company believes fiscal 2008 sales will decline by approximately five percent and diluted earnings per share from continuing operations will decline by approximately 24 percent",
      "earnings per share guidance does not include its store rationalization charge"], eps_guide=eps_of(2.27, -24, -24), eps_guide_pct=[-24, -24], eps_guide_base=2.27,
      eps_guide_note="about -24% from fiscal 2007's $2.27, without the store rationalization charge", rev_guide=[-5, -5], rev_guide_note="'approximately five percent'")
guide("HD18", 2008, "Q3 FY08 release", ["the Company now believes that fiscal 2008 sales could be down as much as 8 percent for the year",
      "earnings per share from continuing operations will decline by approximately 24 percent, consistent with previous guidance"], eps_guide=eps_of(2.27, -24, -24), eps_guide_pct=[-24, -24], eps_guide_base=2.27,
      eps_guide_note="about -24% from fiscal 2007's $2.27, without the store rationalization charge", rev_words="'could be down as much as 8 percent for the year'")
guide("HD19", 2009, "Q4 FY08 release", ["Total sales: decline of approximately 9 percent", "Operating Margin: flat to slightly up", "EPS from continuing operations: decline of approximately 7 percent"], eps_guide=eps_of(1.37, -7, -7),
      eps_guide_pct=[-7, -7], eps_guide_base=1.37, eps_guide_note="about -7% from fiscal 2008's reported $1.37, on GAAP", rev_guide=[-9, -9], rev_guide_note="comparable store sales down in the high single digits",
      margin_words="'flat to slightly up'")
guide("HD20", 2009, "Q1 FY09 release", ["The Company reaffirmed its guidance for fiscal 2009 of sales down 9 percent with negative comparable store sales in the high single digit area and earnings per share from continuing operations down 7 percent."],
      eps_guide=eps_of(1.37, -7, -7), eps_guide_pct=[-7, -7], eps_guide_base=1.37, eps_guide_note="-7% from fiscal 2008's reported $1.37, reaffirmed", rev_guide=[-9, -9], rev_guide_note="reaffirmed")
guide("HD21", 2009, "Q2 FY09 release", ["now expects earnings per share from continuing operations to be flat to up 7 percent from last year", "On an adjusted basis, the Company now expects earnings per share from continuing operations "
      "to decline by 15 to 20 percent.", "it believes that fiscal 2009 sales will be down approximately 9 percent from fiscal 2008"], eps_guide=eps_of(1.78, -20, -15), eps_guide_pct=[-20, -15], eps_guide_base=1.78,
      eps_guide_note="adjusted: -15% to -20% from fiscal 2008's $1.78; reported: flat to +7% from $1.37", rev_guide=[-9, -9], rev_guide_note="'approximately 9 percent'")
guide("HD22", 2009, "Q3 FY09 release", ["On an adjusted basis, the Company now expects diluted earnings per share from continuing operations of approximately $1.55 for the year", "of approximately $1.50, up 9.5 percent from fiscal 2008",
      "the Company continues to expect sales to be down approximately 9 percent for the year"], eps_guide=[1.55, 1.55], eps_guide_note="adjusted, 'approximately'; reported: about $1.50", rev_guide=[-9, -9],
      rev_guide_note="'approximately 9 percent'")
GUIDES.sort(key=lambda g: g["published"])

# ── dividends: the first filing of the range's reach that states the rate; no filing to 2009-12-31 states another ──
src("HD25", "0001104659-06-079835", f"{NAME} Q3 FY06 10-Q", "the dividend of $0.225 a quarter")
DIV = [{"published": SOURCES["HD25"]["published"], "source": "HD25", "quarterly": 0.225, "note": "$0.90 a year: $0.225 declared for the quarter (Q3 FY06 10-Q)",
        "quote": quote(path("0001104659-06-079835", "10-Q__*.rows.txt"), "Dividends Declared Per Share | 0.225 | 0.100 | 0.525 | 0.300")}]
for acc, s in (("0001104659-08-074677", "Dividends Declared Per Share | 0.225 | 0.225 | 0.675 | 0.675"), ("0001193125-09-246720", "Dividends Declared Per Share | 0.225 | 0.225 | 0.675 | 0.675")):
    quote(path(acc, "10-Q__*.rows.txt"), s)

# ── Yahoo against the 10-Ks' tables of quarterly high and low sales prices: intraday highs and lows to fiscal 2006, closing prices from fiscal 2007 ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
FQ = {2005: ("2005-01-31", "2005-05-02", "2005-08-01", "2005-10-31", "2006-01-30"), 2006: ("2006-01-30", "2006-05-01", "2006-07-31", "2006-10-30", "2007-01-29"),
      2007: ("2007-01-29", "2007-04-30", "2007-07-30", "2007-10-29", "2008-02-04"), 2008: ("2008-02-04", "2008-05-05", "2008-08-04", "2008-11-03", "2009-02-02")}
CHK = {}
for sid in (F06, F07, F08):
    for j, y in enumerate((YR[sid], YR[sid] - 1)):
        w = []
        for k, qn in enumerate(("First", "Second", "Third", "Fourth")):
            hi, lo, _ = row(P[sid], f"{qn} Quarter Ended .*", 3, nth=j)
            c = [(CL[d], CL[d]) if FQ[y][k] >= "2007-01-29" else PX[d] for d in PX if FQ[y][k] <= d < FQ[y][k + 1]]
            w += [round(max(z[0] for z in c) - hi, 3), round(min(z[1] for z in c) - lo, 3)]
        CHK[f"FY{YR[sid]} 10-K, FY{y}"] = max(w, key=abs)
print("largest gap between Yahoo's quarterly highs and lows (closes from fiscal 2007) and the 10-Ks', $:", CHK)
assert max(map(abs, CHK.values())) < 0.011

OUT = {"_doc": "Dated facts for the HD retrospectives (retro/README.md, 'HD'). Generated by retro/generators/hd/gen_hd.py from the company's filings; do not edit by hand.",
       "ticker": "HD", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V, "prints": PR,
       "guides": GUIDES, "dividends": DIV, "events": [], "company_names": [], "price_check_usd": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_hd.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for k, r in RT.items():
    if k != "_doc":
        print(k, list(r["values"].values()), r["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["release_time"], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"],
          p["op_margin_bp"], "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["volumes"])
    if "fy_actual" in p:
        print("   ", p["fy_actual"], p.get("restates"))
for g in GUIDES:
    print(g["fy"], g["published"], g["doc"], {k: x for k, x in g.items() if "guide" in k and "note" not in k})
for v in V:
    print({k: x for k, x in v.items() if k not in ("why", "normalization", "eps_sources")})
