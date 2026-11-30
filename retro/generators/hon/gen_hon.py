#!/usr/bin/env python3
"""Generate retro/facts/HON.json (2008-2009) from Honeywell International Inc.'s own filings (edgar.py's converted documents).

Every raw figure is read from its own filing: in the HTML filings (the FY2004 10-K on) from its labelled row of a named table (the row
text is kept in the fact and written to the verbatim checklist); in the plain-text filings (the FY1999-FY2003 10-Ks) it is typed once
with the snippet of the filing that holds it, and the script asserts the snippet is there (whitespace, dot leaders, table rules, '|' and
'$' flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate, margin, change and rule-T value is
computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside the repo, e.g. in the
session scratchpad):

    python3 retro/tools/edgar.py index 773840 <dir>
    python3 retro/tools/edgar.py fetch 773840 <dir> --from 1999-01-01 --to 2006-12-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 773840 <dir> --from 2007-01-01 --to 2010-01-28 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/hon/gen_hon.py --filings <dir> [--out retro/facts/HON.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_hon.json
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
CIK = 773840
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("HON")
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
    s = " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}|-", t))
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
    return re.sub(r"\s+", " ", s)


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


NUMCELL = re.compile(r"^\(?-?(?=[\d.])(\d[\d,]*)?(\.\d+)?\)?$|^[—–-]$")   # '.25' as Note 26 prints it


def row(p, label, anchor=None, after=None, n=None):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers; returns (numbers, the row's text). The row goes to the
    checklist."""
    lines = text(p)[2]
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
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
mbp = lambda x0, s0, x1, s1: round((x1 / s1 - x0 / s0) * 10000 + 0.0, 1)

# ── sources: the decade's 10-Ks (rule T and the history), the releases, the 10-Qs that state the dividend rate ──────────────────────
F1999 = src("HN1", "0000950117-00-000401", "Honeywell International FY1999 10-K405 (annual report, Exhibit 13)",
            "rule T: 1998 against 1997 (net sales, the Aerospace Solutions and Automation & Asset Management segments' net sales, total "
            "segment profit, income before taxes on income), the first statements of the combined company (the 1999 AlliedSignal-Honeywell "
            "merger, a pooling of interests)", True)
F2000 = src("HN2", "0000950117-01-000640", "Honeywell International FY2000 10-K", "rule T: 1999 against 1998 (the segment table and "
            "the statement of operations)", True)
F2001 = src("HN3", "0000950117-02-000539", "Honeywell International FY2001 10-K", "rule T: 2000 against 1999 (the segment table and "
            "the statement of operations); 2001's charges, as a per-share effect only")
F2002 = src("HN4", "0000950117-03-000910", "Honeywell International FY2002 10-K (annual report, Exhibit 13)", "rule T: 2001 against "
            "2000; the 2002 net loss and its charges")
F2003 = src("HN5", "0000950117-04-000868", "Honeywell International FY2003 10-K (annual report, Exhibit 13)", "rule T: 2002 against "
            "2001")
F2004 = src("HN6", "0000950117-05-000756", "Honeywell International FY2004 10-K", "rule T: 2003 against 2002")
F2005 = src("HN7", "0000950117-06-000980", "Honeywell International FY2005 10-K", "rule T: 2004 against 2003; FY2001 EPS from "
            "continuing operations (a loss) and FY2003 diluted shares")
F2006 = src("HN8", "0000930413-07-001369", "Honeywell International FY2006 10-K", "history vintage FY2006; rule T: 2005 and 2006 "
            "against the year before; FY2002 EPS from continuing operations (a loss); the 'why'")
F2007 = src("HN9", "0000930413-08-001037", "Honeywell International FY2007 10-K", "history vintage FY2007; the 'why'")
F2008 = src("HN10", "0000930413-09-000801", "Honeywell International FY2008 10-K", "history vintage FY2008; the 'why'")
D = {k: path(a, p) for k, a, p in [
    ("F1999", "0000950117-00-000401", "EX-13__5"), ("F2000", "0000950117-01-000640", "10-K__0001.txt"),
    ("F2001", "0000950117-02-000539", "10-K__a31661.txt"), ("F2002", "0000950117-03-000910", "EX-13__ex13.txt"),
    ("F2003", "0000950117-04-000868", "EX-13__ex13.txt"), ("F2004", "0000950117-05-000756", "10-K__a38747.rows.txt"),
    ("F2005", "0000950117-06-000980", "10-K__a41243.rows.txt"), ("F2006", "0000930413-07-001369", "10-K__c44492_10k.rows.txt"),
    ("F2007", "0000930413-08-001037", "10-K__c51271_10k.rows.txt"), ("F2008", "0000930413-09-000801", "10-K__c56028_10k.rows.txt")]}
SID = {"F1999": F1999, "F2000": F2000, "F2001": F2001, "F2002": F2002, "F2003": F2003, "F2004": F2004, "F2005": F2005,
       "F2006": F2006, "F2007": F2007, "F2008": F2008}

# ── rule T over 1998-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then whose
# segment table and statement of operations tabulate both years, as tabulated (segment names, the segment profit definition, the
# discontinued operations and the acquisitions as each filing prints them). The combined company's statements begin with the FY1999
# 10-K, which tabulates 1997-1999 (the merger was a pooling of interests); no statement tabulates 1996 on that basis (the FY1998
# 10-K is AlliedSignal's alone), so rule T has nine annual values, 1998-2006 (the bounds rule) ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("aero", 1), ("acs", 1), ("revenue", 1), ("seg_margin", 10), ("pretax_margin", 10))}


def rt_year(y, f, sales, aero, acs, sp, pti, names, rows):
    """One year's rule-T values from (prior, current) pairs in millions of dollars."""
    base = {"source": SID[f], "rows": rows}
    RT["revenue"]["raw"][str(y)] = {**base, "sales_m": sales}
    RT["revenue"]["values"][str(y)] = pct(*sales)
    RT["aero"]["raw"][str(y)] = {**base, "aero_m": aero, "segment": names[0]}
    RT["aero"]["values"][str(y)] = pct(*aero)
    RT["acs"]["raw"][str(y)] = {**base, "acs_m": acs, "segment": names[1]}
    RT["acs"]["values"][str(y)] = pct(*acs)
    RT["seg_margin"]["raw"][str(y)] = {**base, "seg_profit_m": sp, "sales_m": sales}
    RT["seg_margin"]["values"][str(y)] = mbp(sp[0], sales[0], sp[1], sales[1])
    RT["pretax_margin"]["raw"][str(y)] = {**base, "pti_m": pti, "sales_m": sales}
    RT["pretax_margin"]["values"][str(y)] = mbp(pti[0], sales[0], pti[1], sales[1])


def rt_text(y, f, snips, cols, names):
    """Year y against y-1 from a plain-text 10-K: snips maps each line to (snippet, figures); cols = (prior, current) indexes."""
    v = {k: S(D[f], s, *t) for k, (s, t) in snips.items()}
    a, b = cols
    rt_year(y, f, [v["sales"][a], v["sales"][b]], [v["aero"][a], v["aero"][b]], [v["acs"][a], v["acs"][b]],
            [v["sp"][a], v["sp"][b]], [v["pti"][a], v["pti"][b]], names, [flat(s) for s, _ in snips.values()])


# 1998 against 1997 (FY1999 10-K's annual report: segment table 1999, 1998, 1997)
rt_text(1998, "F1999", {
    "aero": ("Aerospace Solutions $ 9,908 $ 9,890 $ 8,398", ("9,908", "9,890", "8,398")),
    "acs": ("Automation & Asset\n  Management 6,115 5,957 5,934", ("6,115", "5,957", "5,934")),
    "sales": ("Corporate 124 152 150\n- -------------------------------------------------------------\n $ 23,735 $ 23,555 $ 22,499",
              ("23,735", "23,555", "22,499")),
    "sp": ("Corporate (175) (248) (167)\n- -------------------------------------------------------------\n $ 3,271 $ 2,912 $ 2,443",
           ("3,271", "2,912", "2,443")),
    "pti": ("Income before taxes on income 2,248 2,772 2,419", ("2,248", "2,772", "2,419"))},
    (2, 1), ("Aerospace Solutions", "Automation & Asset Management"))
# 1999 against 1998 (FY2000 10-K: segment table 2000, 1999, 1998)
rt_text(1999, "F2000", {
    "aero": ("Aerospace Solutions............................ $ 9,988 $ 9,908 $ 9,890", ("9,988", "9,908", "9,890")),
    "acs": ("Automation & Control........................... 7,384 6,115 5,957", ("7,384", "6,115", "5,957")),
    "sales": ("Corporate...................................... 69 124 152\n -------   -------   -------\n $25,023 $23,735 $23,555",
              ("25,023", "23,735", "23,555")),
    "sp": ("Corporate...................................... (160) (175) (248)\n -------   -------   -------\n $ 3,629 $ 3,271 $ 2,912",
           ("3,629", "3,271", "2,912")),
    "pti": ("Income before taxes on income............................... 2,398 2,248 2,772", ("2,398", "2,248", "2,772"))},
    (2, 1), ("Aerospace Solutions", "Automation & Control"))
# 2000 against 1999 (FY2001 10-K: 2001, 2000, 1999)
rt_text(2000, "F2001", {
    "aero": ("Aerospace...................................... $ 9,653 $ 9,988 $ 9,908", ("9,653", "9,988", "9,908")),
    "acs": ("Automation and Control Solutions............... 7,185 7,384 6,115", ("7,185", "7,384", "6,115")),
    "sales": ("Corporate...................................... 44 69 124\n -------   -------   -------\n $23,652 $25,023 $23,735",
              ("23,652", "25,023", "23,735")),
    "sp": ("Corporate...................................... (153) (160) (175)\n -------   -------   -------\n $ 2,748 $ 3,629 $ 3,271",
           ("2,748", "3,629", "3,271")),
    "pti": ("Income (loss) before taxes..................... $ (422) $ 2,398 $ 2,248", ("(422)", "2,398", "2,248"))},
    (2, 1), ("Aerospace", "Automation and Control Solutions"))
# 2001 against 2000 (FY2002 10-K's annual report: 2002, 2001, 2000)
rt_text(2001, "F2002", {
    "aero": ("Aerospace.............................. $ 8,855 $ 9,653 $ 9,988", ("8,855", "9,653", "9,988")),
    "acs": ("Automation and Control Solutions....... 6,978 7,185 7,384", ("6,978", "7,185", "7,384")),
    "sales": ("Corporate.............................. 52 44 69\n- ---------------------------------------------------------------------\n"
              " $22,274 $23,652 $25,023", ("22,274", "23,652", "25,023")),
    "sp": ("Corporate.............................. (154) (153) (160)\n- ---------------------------------------------------------------------\n"
           " $ 2,508 $ 2,748 $ 3,629", ("2,508", "2,748", "3,629")),
    "pti": ("Income (loss) before taxes............. $ (945) $ (422) $2,398", ("(945)", "(422)", "2,398"))},
    (2, 1), ("Aerospace", "Automation and Control Solutions"))
# 2002 against 2001 (FY2003 10-K's annual report: 2003, 2002, 2001; segment profit restated for 2001-2002)
rt_text(2002, "F2003", {
    "aero": ("Aerospace .................................... $ 8,813 $ 8,855 $ 9,653", ("8,813", "8,855", "9,653")),
    "acs": ("Automation and Control Solutions ............. 7,464 6,978 7,185", ("7,464", "6,978", "7,185")),
    "sales": ("Corporate .................................... 7 52 44\n- -------------------------------------------------------------------------------\n"
              " $ 23,103 $ 22,274 $ 23,652", ("23,103", "22,274", "23,652")),
    "sp": ("Corporate .................................... (142) (154) (153)\n- -------------------------------------------------------------------------------\n"
           " $ 2,519 $ 2,497 $ 2,583", ("2,519", "2,497", "2,583")),
    "pti": ("Income (loss) before taxes and cumulative effect of accounting change ... 1,640 (945) (422)",
            ("1,640", "(945)", "(422)"))},
    (2, 1), ("Aerospace", "Automation and Control Solutions"))

SEGNOTE = r"^Note \d+\s*[—-]+\s*Segment Financial Data"
RECON = r"(?i)^A reconciliation of segment profit to"


def rt_html(y, f, cols, pti_label):
    """Year y against y-1 from an HTML 10-K's segment note (net sales by segment, the reconciliation's segment profit) and its
    statement of operations (net sales, income before taxes)."""
    p = D[f]
    aero, t1 = row(p, r"Aerospace", SEGNOTE, n=3)
    acs, t2 = row(p, r"Automation and Control Solutions", SEGNOTE, n=3)
    sp, t3 = row(p, r"Segment profit", SEGNOTE, RECON, n=3)
    ps, t4a = row(p, r"Product sales", r"(?i)^CONSOLIDATED STATEMENT OF OPERATIONS$", n=3)
    ss, t4b = row(p, r"Service sales", r"(?i)^CONSOLIDATED STATEMENT OF OPERATIONS$", n=3)
    sales, t4 = [a + b for a, b in zip(ps, ss)], f"{t4a}; {t4b}"   # net sales: the two sales lines (the FY2004 statement labels no total)
    pti, t5 = row(p, pti_label, r"(?i)^CONSOLIDATED STATEMENT OF OPERATIONS$", n=3)
    a, b = cols
    rt_year(y, f, [sales[a], sales[b]], [aero[a], aero[b]], [acs[a], acs[b]], [sp[a], sp[b]], [pti[a], pti[b]],
            ("Aerospace", "Automation and Control Solutions"), [t1, t2, t3, t4, t5])
    return sales


rt_html(2003, "F2004", (2, 1), r"Income \(loss\) before taxes and cumulative effect of accounting change")
rt_html(2004, "F2005", (2, 1), r"Income from continuing operations before taxes")
for y, cols in ((2005, (2, 1)), (2006, (1, 0))):
    rt_html(y, "F2006", cols, r"Income from continuing operations before taxes")
assert sorted(RT["revenue"]["values"]) == [str(y) for y in range(1998, 2007)]

# ── history vintages: each year from the latest filing that reports it ───────────────────────────────────────────────────────
I6 = r"^Item 6\. Selected Financial Data$"


def item6(f):
    eps, te = row(D[f], r"Assuming dilution", I6, n=5)
    rev, tr = row(D[f], r"Net sales", I6, n=5)
    return eps, rev, te, tr


# FY2002 and FY2001: losses from continuing operations, with no filing publishing a figure excluding only one-offs on that basis
e06, r06i, _, _ = item6("F2006")
assert e06 == [2.51, 1.84, 1.45, 1.52, -0.31], e06
e05 = row(D["F2005"], r"Assuming dilution", I6, n=5)[0]
assert e05[-1] == -0.12, e05
L02 = quote(D["F2002"], "The net losses in 2002 and 2001 were due to the repositioning,\nlitigation, business impairment and other charges "
            "recognized in 2002 and 2001.")
L01 = quote(D["F2001"], "Adjusted for repositioning and other charges, net income in 2001 was $1,771 million, or $2.17 per share higher "
            "than reported.")
FIRST_EXCL = {
    "2002": ("a loss: $(0.31) a diluted share from continuing operations (FY2006 10-K, Item 6, the latest filing that reports the year), "
             "and no filing publishes the year's EPS excluding only its one-offs on that basis ('" + L02 + "', the FY2002 10-K); a loss has "
             "no P/E, and a loss that is not the latest year takes the years before it (the MU FY2003 and NEM FY2001 rule), so the history "
             "starts with FY2003 and the P/E window on 2003-01-01"),
    "2001": ("a loss as well: $(0.12) a diluted share from continuing operations (FY2005 10-K, Item 6, the latest filing that reports the "
             "year); the FY2001 10-K gives only the per-share effect of its charges ('" + L01 + "'), never an EPS without them (the SCHW "
             "and LYB per-share-effect rule); it falls before FY2002 in any case"),
}
CHG = {}          # total net repositioning and other charges, pre-tax, each year from the latest 10-K that reports it


def norm(fy, inc):
    """The vintage's normalization note: only the years it holds (no later year's charges or gains)."""
    ys = [y for y in range(2003, fy + 1)]
    lo, hi = min(inc[y] for y in ys), max(inc[y] for y in ys)
    tail = ("; 2008's charges are offset by the $623M pre-tax gain on the Consumables Solutions sale" if fy >= 2008 else "")
    return ("diluted EPS from continuing operations (before the 2005 cumulative effect of the accounting change), each year from the "
            "latest filing that reports it, GAAP: no year from 2003 has listed one-off items near its income (the total net repositioning "
            f"and other charges, pre-tax, are {', '.join(f'${CHG[y]:,.0f}M' for y in ys)} in 2003-{fy} against income from continuing "
            f"operations of ${lo:,.0f}M to ${hi:,.0f}M{tail}), and Honeywell publishes no annual EPS excluding them")


def charges(f, n):
    v, t = row(D[f], r"Total net repositioning and other charges\.?", r"(?i)^Note \d+\s*[—-]+\s*Repositioning and Other Charges", n=n)
    return v


assert charges("F2005", 3) == [412, 775, 278] and charges("F2006", 3) == [483, 412, 775] and charges("F2008", 3) == [1012, 543, 483]
assert charges("F2007", 3) == [543, 483, 412]
CHG.update({2003: 278, 2004: 775, 2005: 412, 2006: 483, 2007: 543, 2008: 1012})
quote(D["F2008"], "The pre-tax gain of $623 million is classified as Other (Income)/Expense in our Statement of Operations.")
# income from continuing operations, each vintage's Item 6 (five years)
INC = {}
for f, fy in (("F2006", 2006), ("F2007", 2007), ("F2008", 2008)):
    v = row(D[f], r"Income (\(loss\) )?from continuing operations", I6, n=5)[0]
    INC[fy] = dict(zip(range(fy, fy - 5, -1), v))
INC[2008][2003] = INC[2007][2003]


def eps_note_shares(f):
    v, t = row(D[f], r"Total average shares", r"(?i)^Note \d+\s*[—-]+\s*Earnings \(Loss\) Per Share", n=6)
    return [v[1] / 1e6, v[3] / 1e6, v[5] / 1e6]       # the assuming-dilution columns, millions


sh05, sh06, sh07, sh08 = (eps_note_shares(f) for f in ("F2005", "F2006", "F2007", "F2008"))
assert round(sh06[1], 3) == round(sh05[0], 3) and round(sh07[1], 3) == round(sh06[0], 3), "a restated share count"


def segnote(f):
    """The last year's and the year before's segment net sales (the segment note's first block)."""
    out = []
    for lab in ("Aerospace", "Automation and Control Solutions", "Specialty Materials", "Transportation Systems"):
        v, t = row(D[f], lab, SEGNOTE, n=3)
        out.append([lab, round(v[0] / 1000, 3), round((v[0] / v[1] - 1) * 100 + 0.0, 1)])
    return out


def stmt(f, label):
    return row(D[f], label, r"(?i)^CONSOLIDATED STATEMENT OF OPERATIONS$", n=3)[0]


def why(f, lead, cyc):
    q = [quote(D[f], lead), quote(D[f], cyc)]
    label = {"F2006": "FY2006", "F2007": "FY2007", "F2008": "FY2008"}[f]
    return (" ".join(f"'{x}'" for x in q) + f" (the {label} 10-K's own words: the Aerospace segment's results are 'directly tied to "
            "cyclical industry and economic conditions', so CYCLICAL, the CAT, CB and NEM rule; the kind changes the class label only)")


def vintage(f, fy, eps, eps_src, rev, rev_src, sh, sh_src, lead, cyc, div_q, div_note):
    rv, sp = stmt(f, r"Net sales"), row(D[f], r"Segment profit", SEGNOTE, RECON, n=3)[0]
    pti, tax = stmt(f, r"Income from continuing operations before taxes"), stmt(f, r"Tax expense")
    cfo = row(D[f], r"Net cash provided by operating activities", r"(?i)^CONSOLIDATED STATEMENT OF CASH FLOWS$", n=3)[0]
    cx = row(D[f], r"Expenditures for property, plant and equipment", r"(?i)^CONSOLIDATED STATEMENT OF CASH FLOWS$", n=3)[0]
    rp = row(D[f], r"Repurchases of common stock", r"(?i)^CONSOLIDATED STATEMENT OF CASH FLOWS$", n=3)[0]
    m = lambda a, b: round(a / b * 100 + 0.0, 2)
    return {
        "published": SOURCES[SID[f]]["published"], "sources": sorted({SID[f]} | set(eps_src.values()) | set(rev_src.values())
                                                                  | set(sh_src.values()), key=lambda s: -int(s[2:])),
        "company": "Honeywell International Inc.", "exchange": "NYSE", "symbol": "HON",
        "business_line": "aerospace; automation and control solutions; specialty materials; transportation systems",
        "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {str(y): f"{y}-12-31" for y in eps},
        "eps_normalized": {str(y): v for y, v in sorted(eps.items())}, "eps_sources": {str(y): s for y, s in sorted(eps_src.items())},
        "eps_excluded": {}, "eps_first_excluded": FIRST_EXCL,
        "revenue_usd_b": {str(y): round(v / 1000, 6) for y, v in sorted(rev.items())},
        "revenue_sources": {str(y): s for y, s in sorted(rev_src.items())},
        "diluted_shares_m": {str(y): round(v, 3) for y, v in sorted(sh.items())},
        "shares_sources": {str(y): s for y, s in sorted(sh_src.items())},
        "shares_note": "diluted average shares, millions (each 10-K's earnings per share note, 'Total average shares' assuming dilution)",
        "normalization": norm(fy, INC[fy]), "pe_window_start": "2003-01-01",
        "prev_fy_op_margin": m(sp[0], rv[0]),
        "prev_fy_op_margin_note": (f"FY{fy % 100:02d} total segment profit ${sp[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K), the "
                                   "segment margin, Honeywell's own measure"),
        "check_pretax_margin": m(pti[0], rv[0]),
        "check_pretax_note": f"FY{fy % 100:02d} income from continuing operations before taxes ${pti[0]:,.0f}M / net sales ${rv[0]:,.0f}M (FY{fy} 10-K)",
        "tax_rate": round(tax[0] / pti[0], 4),
        "tax_note": f"FY{fy % 100:02d} tax expense ${tax[0]:,.0f}M / income from continuing operations before taxes ${pti[0]:,.0f}M (FY{fy} 10-K)",
        "prev_fy_sales_growth": round((rv[0] / rv[1] - 1) * 100 + 0.0, 1),
        "dividend_annual": round(div_q * 4, 4), "dividend_note": div_note,
        "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((cfo[0] + cx[0]) / 1000, 3),
        "fcf_note": f"net cash provided by operating activities ${cfo[0]:,.0f}M less expenditures for property, plant and equipment ${-cx[0]:,.0f}M (FY{fy} 10-K)",
        "cash_return_text": f"repurchases of common stock ${-rp[0]:,.0f}M in {fy} (FY{fy} 10-K's statement of cash flows)",
        "groups": segnote(f), "groups_basis": f"FY{fy % 100:02d} segment net sales (FY{fy} 10-K segment note)",
        "margin_signal_name": "Pre-tax margin change",
        "kind": "CYCLICAL", "kind_text": "A diversified industrial whose Aerospace segment is tied to cyclical conditions",
        "why": why(f, lead, cyc),
    }


LEAD = ("Honeywell International Inc. (Honeywell) is a diversified technology and manufacturing company, serving customers worldwide "
        "with aerospace products and services, control, sensing and security technologies for buildings, homes and industry, "
        "turbochargers, automotive products, specialty chemicals, electronic and advanced materials, and process technology for refining "
        "and petrochemicals")
CYC = ("The operating results of our Aerospace segment, which generated 35 percent of our consolidated revenues in {y}, are directly tied "
       "to cyclical industry and economic conditions")
DIVQ = lambda f, y, q: (f"${q:g} a quarter (FY{y} 10-K, Note 26, 'Dividends paid' each quarter of {y}: '"
                        + row(D[f], r"Dividends paid", r"(?i)^Note 26\s*[—-]+\s*Unaudited Quarterly Financial Information", n=10)[1]
                        + "'; the 10-K's 10 percent increase in the rate for the next year is in words, so its rate counts from the first "
                          "10-Q that states it)")
V = []
r06s = stmt("F2006", r"Net sales")
V.append(vintage("F2006", 2006,
                 {2003: e06[3], 2004: e06[2], 2005: e06[1], 2006: e06[0]}, {y: F2006 for y in range(2003, 2007)},
                 {2003: r06i[3], 2004: r06i[2], 2005: r06i[1], 2006: r06i[0]}, {y: F2006 for y in range(2003, 2007)},
                 {2003: sh05[2], 2004: sh06[2], 2005: sh06[1], 2006: sh06[0]}, {2003: F2005, 2004: F2006, 2005: F2006, 2006: F2006},
                 LEAD + ".", CYC.format(y=2006), 0.226875, DIVQ("F2006", 2006, 0.226875)))
e07, r07i, _, _ = item6("F2007")
assert e07 == [3.16, 2.51, 1.84, 1.45, 1.52], e07
V.append(vintage("F2007", 2007,
                 {2003: e07[4], 2004: e07[3], 2005: e07[2], 2006: e07[1], 2007: e07[0]}, {y: F2007 for y in range(2003, 2008)},
                 {2003: r07i[4], 2004: r07i[3], 2005: r07i[2], 2006: r07i[1], 2007: r07i[0]}, {y: F2007 for y in range(2003, 2008)},
                 {2003: sh05[2], 2004: sh06[2], 2005: sh07[2], 2006: sh07[1], 2007: sh07[0]},
                 {2003: F2005, 2004: F2006, 2005: F2007, 2006: F2007, 2007: F2007},
                 LEAD + ".", CYC.format(y=2007), 0.25, DIVQ("F2007", 2007, 0.25)))
e08, r08i, _, _ = item6("F2008")
assert e08 == [3.76, 3.16, 2.51, 1.84, 1.45], e08
V.append(vintage("F2008", 2008,
                 {2003: e07[4], 2004: e08[4], 2005: e08[3], 2006: e08[2], 2007: e08[1], 2008: e08[0]},
                 {2003: F2007, **{y: F2008 for y in range(2004, 2009)}},
                 {2003: r07i[4], 2004: r08i[4], 2005: r08i[3], 2006: r08i[2], 2007: r08i[1], 2008: r08i[0]},
                 {2003: F2007, **{y: F2008 for y in range(2004, 2009)}},
                 {2003: sh05[2], 2004: sh06[2], 2005: sh07[2], 2006: sh08[2], 2007: sh08[1], 2008: sh08[0]},
                 {2003: F2005, 2004: F2006, 2005: F2007, 2006: F2008, 2007: F2008, 2008: F2008},
                 LEAD + " and energy efficient products and solutions for homes, business and transportation.", CYC.format(y=2008),
                 0.275, DIVQ("F2008", 2008, 0.275)))
for v in V:
    assert min(v["eps_normalized"]) == "2003" and all(x > 0 for x in v["eps_normalized"].values())

# ── the quarterly prints: the earnings releases (8-K exhibit 99), each figure against the year-ago quarter as the release shows it ──
PR = []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)",
        4: "Q1 print (late April)"}
RST = r"Consolidated Statement of Operations"
SEG = r"^(Honeywell International Inc\. )?Segment Data"


def prt(sid, acc, quarter, fy, q, release):
    p = path(acc, "EX-99*.rows.txt")
    day, when = pub(acc)
    assert "before the open" in when, (quarter, when)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} results (8-K exhibit 99)",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": f"{quarter}: net sales, the Aerospace and Automation and Control Solutions segments' net sales, total "
                                "segment profit, income before taxes, diluted EPS and diluted shares, against the year-ago quarter"}
    rv, t_rv = row(p, r"Net sales", RST)
    pti, t_pt = row(p, r"Income (from continuing operations )?before taxes", RST)
    ep, t_e = row(p, r"Earnings per share of common stock - assuming dilution|Income from continuing operations", RST,
                  r"Earnings per share of common stock - assuming dilution")
    sh, t_s = row(p, r"assuming dilution", RST, r"^Weighted average number of shares outstanding ?-$")
    ae, t_a = row(p, r"Aerospace", SEG)
    ac, t_c = row(p, r"Automation and Control Solutions", SEG)
    sp, t_p = row(p, r"Total Segment Profit", SEG)
    tot, t_t = row(p, r"Total", SEG)
    assert tot[:2] == rv[:2], (quarter, "segment total against net sales")
    cash, t_k = row(p, r"Cash and cash equivalents", r"Consolidated Balance Sheet")
    fm = lambda x: f"${x:,.0f}M"
    fmt = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": release, "release_time": when,
         "raw": {"rev_m": rv[0], "rev_prior_m": rv[1], "aero_m": ae[0], "aero_prior_m": ae[1], "acs_m": ac[0], "acs_prior_m": ac[1],
                 "sp_m": sp[0], "sp_prior_m": sp[1], "pti_m": pti[0], "pti_prior_m": pti[1], "eps_q": ep[0], "eps_q_prior": ep[1],
                 "dil_sh_m": sh[0]},
         "rows": {"net_sales": t_rv, "pretax": t_pt, "eps": t_e, "shares": t_s, "aerospace": t_a, "acs": t_c, "segment_profit": t_p,
                  "segment_total": t_t, "cash": t_k}}
    r = d["raw"]
    mg = lambda x, s: round(x / s * 100 + 0.0, 2)
    d.update({"sales_b": round(r["rev_m"] / 1000, 3), "sales_pct": g1(r["rev_prior_m"], r["rev_m"]),
              "aero_pct": g1(r["aero_prior_m"], r["aero_m"]), "acs_pct": g1(r["acs_prior_m"], r["acs_m"]),
              "segm": mg(r["sp_m"], r["rev_m"]), "segm_bp": round((mg(r["sp_m"], r["rev_m"]) - mg(r["sp_prior_m"], r["rev_prior_m"])) * 100, 1),
              "ptm": mg(r["pti_m"], r["rev_m"]), "ptm_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
              "eps_q": r["eps_q"], "eps_q_prior": r["eps_q_prior"], "diluted_shares_m": r["dil_sh_m"],
              "sales_note": f"net sales {fm(r['rev_m'])} vs {fm(r['rev_prior_m'])} a year earlier",
              "seg_note": (f"Aerospace {fm(r['aero_m'])} vs {fm(r['aero_prior_m'])}, Automation and Control Solutions {fm(r['acs_m'])} vs "
                           f"{fm(r['acs_prior_m'])}"),
              "margin_note": (f"total segment profit {fm(r['sp_m'])} vs {fm(r['sp_prior_m'])}, income before taxes {fm(r['pti_m'])} vs "
                              f"{fm(r['pti_prior_m'])}"),
              "eps_note": f"diluted {fmt(r['eps_q'])} vs {fmt(r['eps_q_prior'])}",
              "cash_note": f"cash and cash equivalents {fm(cash[0])} at the quarter's end",
              "next_print": NEXT[q], "source_title": SOURCES[sid]["title"]})
    if q == 4:                         # the Q4 release's twelve-month columns: the full year, until the 10-K (the UNH and CB builders)
        assert len(rv) == 4
        tax, _ = row(p, r"Tax expense", RST)
        yr = lambda v: v[2]
        d["fy_actual"] = {
            "fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": ep[2], "revenue_usd_b": round(rv[2] / 1000, 6),
            "diluted_shares_m": sh[2], "op_margin": mg(sp[2], rv[2]),
            "op_margin_note": f"FY{fy % 100:02d} total segment profit {fm(sp[2])} / net sales {fm(rv[2])} ({quarter} release), the segment margin",
            "pretax_margin": mg(pti[2], rv[2]),
            "pretax_margin_note": f"FY{fy % 100:02d} income before taxes {fm(pti[2])} / net sales {fm(rv[2])} ({quarter} release)",
            "tax_rate": round(tax[2] / pti[2], 4),
            "tax_note": f"FY{fy % 100:02d} tax expense {fm(tax[2])} / income before taxes {fm(pti[2])}",
            "sales_growth": round((rv[2] / rv[3] - 1) * 100 + 0.0, 1),
            "normalization_note": (f"FY{fy % 100:02d} ${ep[2]:.2f} from the {quarter} release's twelve months (GAAP diluted EPS, no item "
                                   "excluded), until the 10-K")}
    PR.append(d)


prt("HN11", "0000930413-07-006089", "Q2 2007", 2007, 2, "Jul 19")
prt("HN12", "0000930413-07-008060", "Q3 2007", 2007, 3, "Oct 19")
prt("HN13", "0000930413-08-000478", "Q4 2007", 2007, 4, "Jan 25")
prt("HN14", "0000930413-08-002450", "Q1 2008", 2008, 1, "Apr 18")
prt("HN15", "0000930413-08-004329", "Q2 2008", 2008, 2, "Jul 18")
prt("HN16", "0000930413-08-006046", "Q3 2008", 2008, 3, "Oct 17")
prt("HN17", "0000930413-09-000585", "Q4 2008", 2008, 4, "Jan 30")
prt("HN18", "0000930413-09-002172", "Q1 2009", 2009, 1, "Apr 24")
prt("HN19", "0000930413-09-003829", "Q2 2009", 2009, 2, "Jul 27")
prt("HN20", "0000930413-09-005309", "Q3 2009", 2009, 3, "Oct 23")
# a Q4 release's full year agrees with the 10-K that follows it
for q, v in (("Q4 2007", V[1]), ("Q4 2008", V[2])):
    a = next(x for x in PR if x["quarter"] == q)["fy_actual"]
    y = str(a["fy"])
    assert (a["eps_normalized"], a["revenue_usd_b"]) == (v["eps_normalized"][y], v["revenue_usd_b"][y]), q
    assert abs(a["diluted_shares_m"] - v["diluted_shares_m"][y]) < 0.6, (q, a["diluted_shares_m"], v["diluted_shares_m"][y])
    assert PR[[x["quarter"] for x in PR].index(q)]["published"] < v["published"]

# ── guides: Honeywell's fiscal-year EPS range and net sales guide in dollars, from the releases (the December outlook meetings the
# releases call 'previously stated' were not filed; a guide in words gives no field) ──
GD = []


def guide(fy, sid, doc, s, eps=None, rev=None, note=None):
    p = path(next(a for a, r in ROWS.items() if SOURCES[sid]["url"].endswith(f"{a}.txt")), "EX-99*.rows.txt")
    qt = quote(p, s)
    GD.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quote": qt,
               "eps_guide": eps, "eps_guide_note": note or ("GAAP diluted EPS range, as published" if eps else None),
               "rev_guide_usd_b": rev})


guide(2007, "HN11", "Q2 2007 release", "Honeywell increased its previously stated 2007 sales guidance to $33.9 billion, its earnings per "
      "share range to $3.10 - 3.16", eps=[3.10, 3.16], rev=[33.9, 33.9])
guide(2007, "HN12", "Q3 2007 release", "Honeywell raised its 2007 sales guidance by $300 million to $34.2 billion, an increase of "
      "approximately 9% from 2006.", rev=[34.2, 34.2])
GD[-1]["eps_guide"], GD[-1]["eps_guide_note"] = [3.14, 3.16], "GAAP diluted EPS range: '" + quote(
    path("0000930413-07-008060", "EX-99*.rows.txt"), "Honeywell is forecasting 2007 earnings per share of $3.14 - 3.16, an increase of "
    "approximately 25% over the prior year") + "'"
guide(2008, "HN13", "Q4 2007 release", "We will continue to invest in innovation, expand globally, and execute on productivity "
      "initiatives to drive double digit earnings per share growth and higher free cash flow in 2008.")
GD[-1]["note"] = "a 2008 guide in words only (no range or level in numbers): no field, so FY07's EPS and the latest quarter's sales growth stand"
guide(2008, "HN14", "Q1 2008 release", "Honeywell is increasing its previously stated 2008 sales guidance by $700 million to $36.8 - 37.4 "
      "billion and is moving its earnings per share guidance to $3.70 – 3.80, the high end of its previously stated range.",
      eps=[3.70, 3.80], rev=[36.8, 37.4])
guide(2008, "HN15", "Q2 2008 release", "Honeywell is increasing its previously stated 2008 sales guidance to $37.6 – 38.2 billion and "
      "full-year earnings per share to $3.75 - 3.85. EPS guidance does not include the expected gain on the sale of the Consumables "
      "Solutions (CS) business.", eps=[3.75, 3.85], rev=[37.6, 38.2],
      note="the company's range without the expected gain on the Consumables Solutions sale (no range with it is published; the ACN rule)")
guide(2008, "HN16", "Q3 2008 release", "Honeywell forecasts 2008 sales of approximately $37.2 billion, up 8% and narrowed its earnings per "
      "share range to $3.76 - 3.80, up 19% - 20% versus the prior year.", eps=[3.76, 3.80], rev=[37.2, 37.2])
guide(2009, "HN17", "Q4 2008 release", "Honeywell also reaffirmed its previously stated 2009 earnings per share guidance of $3.20 -3.55.",
      eps=[3.20, 3.55])
guide(2009, "HN18", "Q1 2009 release", "Honeywell expects full-year sales of $32.3 - 33.2 billion, earnings per share of $2.85 - 3.20, and "
      "free cash flow conversion greater than 100% of net income.", eps=[2.85, 3.20], rev=[32.3, 33.2])
guide(2009, "HN19", "Q2 2009 release", "Honeywell expects full-year 2009 sales of approximately $31.5 billion and earnings of approximately "
      "$2.85 per share, which is at the low end of the company’s previously stated earnings range.", eps=[2.85, 2.85], rev=[31.5, 31.5])
guide(2009, "HN20", "Q3 2009 release", "Honeywell forecasts 2009 sales of approximately $31 billion, earnings per share of $2.85 and free "
      "cash flow of $3 billion.", eps=[2.85, 2.85], rev=[31.0, 31.0])
for g in GD:
    g.setdefault("note", None)

# ── dividends: each quarterly rate from the first filing that states it in numbers (the Q1 10-Qs' 'Cash dividends per share of
# common stock'; the 10-Ks give the rate paid and the next year's increase in words) ──
DV = []


def div(sid, acc, quarter, quarterly):
    day, when = pub(acc)
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Honeywell {quarter} 10-Q",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt",
                    "supports": f"the quarterly dividend rate, ${quarterly:g} a share ('Cash dividends per share of common stock')"}
    v, t = row(path(acc, "10-Q__*.rows.txt"), r"Cash dividends per share of common stock", RST)
    assert v[0] == quarterly, (quarter, v)
    DV.append({"published": day, "quarterly": quarterly, "source": sid,
               "note": f"${quarterly:g} a quarter, ${quarterly * 4:g} a year: '{t}' (the {quarter} 10-Q's statement of operations, {day})"})


div("HN21", "0000930413-07-003650", "Q1 2007", 0.25)
div("HN22", "0000930413-08-002454", "Q1 2008", 0.275)
div("HN23", "0000930413-09-002177", "Q1 2009", 0.3025)
for f, s in (("F2007", "reflecting the 10 percent increase in the dividend rate announced by Honeywell’s Board of Directors in December 2007"),
             ("F2008", "reflecting a 10 percent increase in the 2009 dividend rate")):
    quote(D[f], s)

# ── the listing (display): NYSE: HON on every date ──
LST = [{"symbol": "HON", "exchange": "NYSE", "published": SOURCES["HN11"]["published"], "effective": "1999-12-02", "source": "HN11",
        "note": quote(path("0000930413-07-006089", "EX-99*.rows.txt"), "Honeywell (NYSE: HON)")}]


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
    "_doc": "Point-in-time fact sheet for HON retrospectives (retro/build_hon.py): Honeywell International Inc. (NYSE: HON). Generated "
            "by retro/generators/hon/gen_hon.py from the filings; every value carries a source and its publication date (the "
            "acceptance-time rule). Read retro/README.md, 'HON', before editing.",
    "ticker": "HON", "sources": dict(sorted(SOURCES.items(), key=lambda kv: int(kv[0][2:]))), "history_vintages": V, "prints": PR,
    "guides": GD, "dividends": DV, "events": [], "company_names": [], "listings": LST, "rule_t": RT, "splits": [], "distributions": [],
    "price_basis": ("Yahoo HON, adjusted for factors it books after every built date: 10000:9947 (2016-10-03), 1011:1000 (2018-10-01), "
                    "1032:1000 (2018-10-29), 1061:1000 (2025-10-30) and 1907:2000 (2026-06-29); the builder multiplies Yahoo's close by "
                    "all five, which gives the close as traded, and refuses dates from 2016-10-03 until they are encoded; its 2:1 of "
                    "1997-09-16 precedes the P/E window (2003-01-01 on)"),
}
assert all(s["published"] <= CUT for s in SOURCES.values())
out = A.out or os.path.join(REPO, "retro", "facts", "HON.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_hon.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump({k: v for k, v in CHECK.items() if v}, fh, ensure_ascii=False, indent=1)
print(f"{out}: {len(V)} vintages, {len(PR)} prints, {len(GD)} guides, {len(DV)} dividends, {len(SOURCES)} sources; "
      f"{sum(len(v) for v in CHECK.values())} quotes in {ck}")
for k in RT:
    print(k, RT[k]["values"], RT[k]["thresholds"])
for p in PR:
    print(p["quarter"], p["published"], p["sales_pct"], p["aero_pct"], p["acs_pct"], p["segm_bp"], p["ptm_bp"], p["eps_q"], p["eps_q_prior"],
          p["diluted_shares_m"])
for v in V:
    print(v["fy_label"], v["published"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["prev_fy_op_margin"],
          v["check_pretax_margin"], v["tax_rate"], v["fcf_b"], v["groups"])
