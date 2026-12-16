#!/usr/bin/env python3
"""Generate retro/facts/WEC.json (2008-2009) from Wisconsin Energy Corporation's own filings (edgar.py's converted documents).

Wisconsin Energy Corporation (NYSE: WEC, CIK 783325) is the holding company of Wisconsin Electric Power Company and Wisconsin Gas LLC
(both doing business as We Energies), Edison Sault Electric and We Power. Its consolidated figures and per-share data are read; the
subsidiaries' own securities are never priced. Every raw figure is read from its own filing: in the HTML filings from its labelled row
(the row text is kept in the fact and written to the verbatim checklist); in the plain-text filings (the FY1999 and FY2000 10-Ks) it
is typed once with the snippet of the filing that holds it, and the script asserts the snippet is there (whitespace, table rules, '|',
'$' and dot leaders flattened on both sides) and that the typed figures are consecutive numbers in it. Every rate, margin, change and
rule-T value is computed, never typed; every quoted sentence is asserted present in its own filing word for word and written to the
verbatim checklist (retro/tools/verbatim.py). Only filings accepted on or before 2009-12-31 are read. The downloads (keep them outside
the repo, e.g. in the session scratchpad):

    python3 retro/tools/edgar.py index 783325 <dir>
    python3 retro/tools/edgar.py fetch 783325 <dir> --from 1996-01-01 --to 2006-09-30 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 783325 <dir> --from 2006-10-01 --to 2010-03-31 --forms 8-K 8-K/A 10-Q 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 783325 <dir> --acc 0000107815-06-000071 0000107815-04-000086 0000107815-05-000109 0000107815-04-000230

    python3 -I retro/generators/wec/gen_wec.py --filings <dir> [--out retro/facts/WEC.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_wec.json

Later ranges append to the sheet: keep every source id and fact of this script as it is and add new ones after them (the WMB, OKE,
EIX, ETR and AEP pattern), so that each earlier model rebuilds byte for byte.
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
CIK = 783325
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("WEC")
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
    return " ".join(t for t in s.split() if not re.fullmatch(r"[-=_]{3,}", t))


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), flat(raw), raw.splitlines())
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (os.path.basename(p), s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(t):
    t = t.replace(",", "").replace("$", "").replace(" ", "").replace("%", "").strip()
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


NUMCELL = re.compile(r"^\(?-?\$?\s*(\d[\d,]*(\.\d+)?|\.\d+)\)?%?$|^[—–-]$")
NOTE = re.compile(r"^(\([a-z]\))+$")


def cells_of(line):
    line = re.sub(r"\(\$ \| ([\d.,]+)\)", r"(\1)", line)
    line = re.sub(r"\$ \| ", "", line)
    line = re.sub(r"\$ (?=[\d(])", "", line)
    return [c.strip() for c in line.split("|")]


def row(p, label, anchor=None, after=None, n=None, start=0):
    """The first row of a converted HTML filing whose label matches `label` (a regex on the first cell), at or after the first line
    matching `anchor` (and then `after`), whose other cells are numbers (footnote markers like '(a)' dropped); returns (numbers, the
    row's text, its line index). The row goes to the checklist."""
    lines = text(p)[2]
    i = start
    for a in [x for x in (anchor, after) if x]:
        i = next(k for k in range(i, len(lines)) if re.search(a, lines[k]))
    for k in range(i, len(lines)):
        cells = cells_of(lines[k])
        rest = [c for c in cells[1:] if c and not NOTE.match(c)]
        if re.fullmatch(label, cells[0]) and rest and all(NUMCELL.match(c) for c in rest):
            vals = [num(c) for c in rest]
            if n is None or len(vals) == n:
                CHECK.setdefault(p, []).append(lines[k])
                return vals, lines[k], k
    raise AssertionError((os.path.basename(p), label, anchor, after))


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
    if date_only:                      # before 2003 EDGAR records the filing date only
        day, when = ROWS[acc][0], f"filed {ROWS[acc][0]} (EDGAR gives the filing date only)"
    SOURCES[sid] = {"published": day, "filed": when, "title": title,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
g1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1) if a > 0 else round((b - a) / abs(a) * 100 + 0.0, 1)   # over a loss's |value| (CAT)
bp = lambda x0, r0, x1, r1: round((x1 / r1 - x0 / r0) * 10000 + 0.0, 1)
mg = lambda x, rev: round(x / rev * 100 + 0.0, 2)

# ── sources: the 10-Ks and the two releases that print earlier years' adjusted EPS ─────────────────────────────────────────────────
F1999 = src("WE1", "0000107815-00-000004", "Wisconsin Energy Corporation FY1999 10-K",
            "rule T: the operating margin of 1998 against 1997 (the consolidated income statement: 1997-1999); 1997's diluted shares", True)
F2000 = src("WE2", "0000107815-01-000007", "Wisconsin Energy Corporation FY2000 10-K",
            "rule T: revenue and MWh of 1997 against 1996 (selected data: 1996-2000), the operating and pre-tax margins of 1999 against "
            "1998 (the income statement: 1998-2000); 1998's diluted shares; the listed one-offs of 1997, 1999 and 2000 (selected data's "
            "notes)", True)
F2001 = src("WE3", "0000107815-02-000008", "Wisconsin Energy Corporation FY2001 10-K",
            "1997's EPS and revenue (the latest filing reporting the year); rule T: revenue and MWh of 1998 against 1997 (selected data: "
            "1997-2001), the margins of 2000 against 1999 (the income statement: 1999-2001); 1999's diluted shares", True)
F2002 = src("WE4", "0000107815-03-000006", "Wisconsin Energy Corporation FY2002 10-K",
            "1998's EPS and revenue (the latest filing reporting the year); rule T: revenue and MWh of 1999 against 1998 (selected data "
            "and Item 1's sales table: 1998-2002), the margins of 2001 against 2000; 2000's diluted shares")
F2003 = src("WE5", "0000107815-04-000107", "Wisconsin Energy Corporation FY2003 10-K",
            "1999's EPS and revenue (the latest filing reporting the year); rule T: revenue and MWh of 2000 against 1999 (selected data: "
            "1999-2003), the margins of 2002 against 2001; 2001's diluted shares")
F2004 = src("WE6", "0001193125-05-042628", "Wisconsin Energy Corporation FY2004 10-K",
            "2000's EPS and revenue (the latest filing reporting the year); rule T: revenue and MWh of 2001 against 2000 (selected data: "
            "2000-2004), the margins of 2003 against 2002 (the income statement, continuing operations: 2002-2004); 2002's and 2003's "
            "diluted shares")
F2005 = src("WE7", "0000107815-06-000089", "Wisconsin Energy Corporation FY2005 10-K",
            "2001's EPS from continuing operations and revenue (the latest filing reporting the year); rule T: revenue and MWh of 2002 "
            "against 2001 (selected data: 2001-2005), the margins of 2004 against 2003")
F2006 = src("WE8", "0001193125-07-041253", "Wisconsin Energy Corporation FY2006 10-K",
            "history vintage FY2006; rule T: revenue, MWh and the margins of 2003-2006 (selected data, Item 1's electric operating data "
            "and the income statement); the 'why'")
F2007 = src("WE9", "0000107815-08-000059", "Wisconsin Energy Corporation FY2007 10-K",
            "history vintage FY2007; the Q4 2007 quarter's electric MWh (the year's electric utility table less the nine months); the 'why'")
F2008 = src("WE10", "0000107815-09-000025", "Wisconsin Energy Corporation FY2008 10-K",
            "history vintage FY2008; the Q4 2008 quarter's electric MWh (the year's electric utility table less the nine months); the 'why'")
R2005 = src("WE11", "0000107815-06-000071", "Wisconsin Energy posts fourth quarter and full-year results for 2005 (8-K exhibit 99)",
            "the company's adjusted EPS from continuing operations for 2004")
R2006 = src("WE12", "0000107815-07-000035", "Wisconsin Energy posts fourth quarter and full-year results for 2006 (8-K exhibit 99)",
            "the company's adjusted EPS from continuing operations for 2005 and 2006")
D = {k: path(a, p) for k, a, p in [
    ("F1999", "0000107815-00-000004", "10-K__1.rows.txt"), ("F2000", "0000107815-01-000007", "10-K__0001.rows.txt"),
    ("F2001", "0000107815-02-000008", "10-K__wec10-k123101.rows.txt"), ("F2002", "0000107815-03-000006", "10-K__wec10-k02.rows.txt"),
    ("F2003", "0000107815-04-000107", "10-K__wec10-k03.rows.txt"), ("F2004", "0001193125-05-042628", "10-K__d10k.rows.txt"),
    ("F2005", "0000107815-06-000089", "10-K__wec200510k.rows.txt"), ("F2006", "0001193125-07-041253", "10-K__d10k.rows.txt"),
    ("F2007", "0000107815-08-000059", "10-K__wec12310710k.rows.txt"), ("F2008", "0000107815-09-000025", "10-K__wec12310810k.rows.txt"),
    ("R2005", "0000107815-06-000071", "EX-99__*.rows.txt"), ("R2006", "0000107815-07-000035", "EX-99__*.rows.txt")]}
SID = {"F1999": F1999, "F2000": F2000, "F2001": F2001, "F2002": F2002, "F2003": F2003, "F2004": F2004, "F2005": F2005,
       "F2006": F2006, "F2007": F2007, "F2008": F2008, "R2005": R2005, "R2006": R2006}
SELHEAD = r"^CONSOLIDATED SELECTED FINANCIAL AND STATISTICAL DATA$"
STMHEAD = r"^CONSOLIDATED INCOME STATEMENTS?$"

# ── rule T over 1997-2006 (the decade of the FY2006 10-K, the vintage public on 2008-01-04): each change from the latest filing published
# by then that tabulates both years, as tabulated (seams in, as published: the WICOR acquisition of 2000, the manufacturing business in
# and then out, the restatements for discontinued operations) ──
RT = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}}
      for k, u in (("mwh", 1), ("revenue", 1), ("op_margin", 10), ("ptm", 10), ("eps", 1))}


def rt_put(k, y, f, raw, rows):
    RT[k]["raw"][str(y)] = {"source": SID[f], **raw, "rows": rows}


# revenue and MWh: the selected data (five years) of the FY2000-FY2006 10-Ks; the FY2002 and FY2006 10-Ks' MWh from Item 1's sales table
_r = S(D["F2000"], "Total operating revenues $3,354.7 $2,272.6 $2,039.4 $1,806.9 $1,787.5", "3,354.7", "2,272.6", "2,039.4", "1,806.9",
       "1,787.5")
_m = S(D["F2000"], "Megawatt-hours sold (Thousands) 32,042.4 31,257.1 29,940.4 27,671.8 27,560.4", "32,042.4", "31,257.1", "29,940.4",
       "27,671.8", "27,560.4")
rt_put("revenue", 1997, "F2000", {"revenue_m": [_r[4], _r[3]]}, ["Total operating revenues $3,354.7 $2,272.6 $2,039.4 $1,806.9 $1,787.5"])
rt_put("mwh", 1997, "F2000", {"mwh_k": [_m[4], _m[3]]}, ["Megawatt-hours sold (Thousands) 32,042.4 31,257.1 29,940.4 27,671.8 27,560.4"])
for y, f in ((1998, "F2001"), (1999, "F2002"), (2000, "F2003"), (2001, "F2004"), (2002, "F2005")):
    k0 = next(k for k, l in enumerate(text(D[f])[2]) if re.search(SELHEAD, l))
    rv, rr, _ = row(D[f], r"Total (operating revenues|Operating Revenues)", start=k0)
    mv, rm, _ = row(D[f], r"Megawatt-hours sold \(Thousands\)", start=k0)
    assert len(rv) == len(mv) == 5, (f, rv, mv)
    rt_put("revenue", y, f, {"revenue_m": [rv[4], rv[3]]}, [rr])
    rt_put("mwh", y, f, {"mwh_k": [mv[4], mv[3]]}, [rm])
k0 = next(k for k, l in enumerate(text(D["F2006"])[2]) if re.search(SELHEAD, l))
rv06, rr06, _ = row(D["F2006"], "Total operating revenues", start=k0)
mv06, rm06, _ = row(D["F2006"], "Total Sales", anchor=r"^SELECTED CONSOLIDATED ELECTRIC UTILITY OPERATING DATA$")
for i, y in enumerate((2006, 2005, 2004, 2003)):
    rt_put("revenue", y, "F2006", {"revenue_m": [rv06[i + 1], rv06[i]]}, [rr06])
    rt_put("mwh", y, "F2006", {"mwh_k": [mv06[i + 1], mv06[i]]}, [rm06])

# the operating and pre-tax margins: each change from the consolidated income statement (three years) of the latest 10-K tabulating both
# years. 1998 from the FY1999 10-K's 'Pretax Operating Income' (the statement prints no pre-tax income line); 1999 from the FY2000 10-K;
# 2000-2006 from the FY2001-FY2006 10-Ks. 1997 has neither: the FY1998 10-K's operating income is after income taxes (the utility format)
# and no filing prints 1996 on the later presentation (the bounds rule: rule T takes the values the filings report)
_r = S(D["F1999"], "Total Operating Revenues 2,272,639 2,039,433 1,806,929", "2,272,639", "2,039,433", "1,806,929")
_o = S(D["F1999"], "Pretax Operating Income 456,394 374,754 258,047", "456,394", "374,754", "258,047")
rt_put("op_margin", 1998, "F1999", {"oi_m": [_o[2] / 1000, _o[1] / 1000], "revenue_m": [_r[2] / 1000, _r[1] / 1000]},
       ["Total Operating Revenues 2,272,639 2,039,433 1,806,929 (thousands: 1999 1998 1997)",
        "Pretax Operating Income 456,394 374,754 258,047"])
_r = S(D["F2000"], "Total Operating Revenues 3,354.7 2,272.6 2,039.4", "3,354.7", "2,272.6", "2,039.4")
_o = S(D["F2000"], "Operating Income 444.9 476.1 390.7", "444.9", "476.1", "390.7")
_p = S(D["F2000"], "Income Before Income Taxes 280.1 320.1 280.3", "280.1", "320.1", "280.3")
_rows = ["Total Operating Revenues 3,354.7 2,272.6 2,039.4 (2000 1999 1998)", "Operating Income 444.9 476.1 390.7",
         "Income Before Income Taxes 280.1 320.1 280.3"]
rt_put("op_margin", 1999, "F2000", {"oi_m": [_o[2], _o[1]], "revenue_m": [_r[2], _r[1]]}, _rows)
rt_put("ptm", 1999, "F2000", {"pti_m": [_p[2], _p[1]], "revenue_m": [_r[2], _r[1]]}, _rows)


def statement(f):
    """The consolidated income statement's three years (latest first): revenues, operating income, pre-tax income (continuing
    operations where reported), diluted shares; with the rows."""
    p = D[f]
    lines = text(p)[2]
    ks = next(k for k, l in enumerate(lines) if re.search(STMHEAD, l) and any(re.match(r"^Year Ended December 31", x)
                                                                              for x in lines[k + 1:k + 4]))
    rv, rr, _ = row(p, r"(Total )?Operating Revenues", start=ks)
    oi, ro, _ = row(p, "Operating Income", start=ks)
    pt, rp, kp = row(p, r"(Income (from|From) Continuing Operations Before Income Taxes|Operations Before Income Taxes|Cumulative Effect of "
                        r"Change in Accounting Principle)", start=ks)
    assert not rp.startswith("Cumulative") or lines[kp - 1] == "Income Before Income Taxes and the", (f, "the pre-tax row")
    assert not rp.startswith("Operations") or lines[kp - 1] == "Income from Continuing", (f, "the pre-tax row")
    try:
        sh, rs, _ = row(p, "Diluted", start=ks, after=r"^Weighted Average Common Shares Outstanding \(Millions\)", n=3)
    except (AssertionError, StopIteration):
        sh, rs = None, None
    assert len(rv) == len(oi) == len(pt) == 3, f
    return rv, oi, pt, sh, [rr, ro, rp] + ([rs] if rs else [])


ST = {f: statement(f) for f in ("F2001", "F2002", "F2003", "F2004", "F2005", "F2006", "F2007", "F2008")}
for y, f in ((2000, "F2001"), (2001, "F2002"), (2002, "F2003"), (2003, "F2004"), (2004, "F2005"), (2005, "F2006"), (2006, "F2006")):
    rv, oi, pt, _, rows = ST[f]
    i = {"F2006": 2006}.get(f, int(f[1:])) - y        # the column of year y (latest first)
    rt_put("op_margin", y, f, {"oi_m": [oi[i + 1], oi[i]], "revenue_m": [rv[i + 1], rv[i]]}, rows[:2])
    rt_put("ptm", y, f, {"pti_m": [pt[i + 1], pt[i]], "revenue_m": [rv[i + 1], rv[i]]}, [rows[0], rows[2]])
for y, r_ in RT["revenue"]["raw"].items():
    RT["revenue"]["values"][y] = pct(*r_["revenue_m"])
for y, r_ in RT["mwh"]["raw"].items():
    RT["mwh"]["values"][y] = pct(*r_["mwh_k"])
for y, r_ in RT["op_margin"]["raw"].items():
    RT["op_margin"]["values"][y] = bp(r_["oi_m"][0], r_["revenue_m"][0], r_["oi_m"][1], r_["revenue_m"][1])
for y, r_ in RT["ptm"]["raw"].items():
    RT["ptm"]["values"][y] = bp(r_["pti_m"][0], r_["revenue_m"][0], r_["pti_m"][1], r_["revenue_m"][1])


def rule_t(rt):
    out = {}
    for k, r_ in rt.items():
        v = sorted(r_["values"].values())
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        worst, best = v[0], v[-1]
        u = r_["unit"]
        rd = lambda x: int(math.floor(x / u + 0.5) * u)
        r_["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (rd(worst + (worst - med)), rd(worst), rd(med), rd(best))))
        out[k] = r_["thresholds"]
    return out


# ── the EPS history: each year from the latest filing that reports it; the company's adjusted EPS from continuing operations (excluding
# the items its Q4 releases list: debt redemption and severance costs, the reversals of state tax operating losses, the Guardian
# Pipeline gain; every one a one-off) where a release on the same basis prints it (2004-2006), GAAP otherwise ──
def sel(f, label, after=None):
    k0 = next(k for k, l in enumerate(text(D[f])[2]) if re.search(SELHEAD, l))
    return row(D[f], label, start=k0, after=after)


e01, re01, _ = sel("F2001", "Diluted", after=r"^Earnings per share of common stock")              # 2001 ... 1997 (net income)
e02, re02, _ = sel("F2002", "Diluted", after=r"^Earnings per share of common stock")              # 2002 ... 1998
e03, re03, _ = sel("F2003", "Diluted", after=r"^Earnings per share of common stock")              # 2003 ... 1999
e04, re04, _ = sel("F2004", "Diluted", after=r"^Earnings per share of common stock")              # 2004 ... 2000
e05, re05, _ = sel("F2005", "Diluted", after=r"^Earnings per share of common stock-Continuing operations")   # 2005 ... 2001
e06, re06, _ = sel("F2006", "Diluted", after=r"^Earnings per share - Continuing Operations")      # 2006 ... 2002
r01, rr01, _ = sel("F2001", "Total operating revenues")
r02, rr02, _ = sel("F2002", "Total operating revenues")
r03, rr03, _ = sel("F2003", "Total operating revenues")
r04, rr04, _ = sel("F2004", "Total operating revenues")
r05, rr05, _ = sel("F2005", "Total operating revenues")
GAAP_EPS = {1997: (e01[4], F2001, re01), 1998: (e02[4], F2002, re02), 1999: (e03[4], F2003, re03), 2000: (e04[4], F2004, re04),
            2001: (e05[4], F2005, re05), 2002: (e06[4], F2006, re06), 2003: (e06[3], F2006, re06), 2004: (e06[2], F2006, re06),
            2005: (e06[1], F2006, re06), 2006: (e06[0], F2006, re06)}
REV0 = {1997: (r01[4], F2001), 1998: (r02[4], F2002), 1999: (r03[4], F2003), 2000: (r04[4], F2004), 2001: (r05[4], F2005)}
assert [GAAP_EPS[y][0] for y in range(1997, 2007)] == [0.54, 1.65, 1.79, 1.27, 1.61, 1.17, 1.70, 1.84, 2.56, 2.64]

q04 = quote(D["R2005"], "Excluding the effects of these items, adjusted earnings from continuing operations were $2.42 per share in 2005 as "
            "compared to $2.13 per share on the same basis in 2004.")
q04i = quote(D["R2005"], "In 2005, the company recorded a gain of 14 cents per share from the reversal of state tax operating losses. In "
             "2004, the company recorded debt redemption costs of 13 cents per share and severance costs of 16 cents per share.")
q04c = quote(D["R2005"], "In 2004, comparable results were $220 million or $1.84 per share.")
q06 = quote(D["R2006"], "Excluding the effects of these items, adjusted earnings from continuing operations were $2.58 per share in 2006 as "
            "compared with $2.42 per share on the same basis in 2005.")
q06i = quote(D["R2006"], "In 2006, the company recorded a gain of 5 cents per share from the reversal of state tax operating losses, as "
             "well as a 1 cent per share gain on the sale of its interest in the Guardian Pipeline. In 2005, the company also recorded a "
             "gain of 14 cents per share from the reversal of state tax operating losses.")
ADJ = {2004: (2.13, R2005, q04, q04i), 2005: (2.42, R2006, q06, q06i), 2006: (2.58, R2006, q06, q06i)}
assert round(GAAP_EPS[2004][0] + 0.13 + 0.16, 2) == 2.13 and round(GAAP_EPS[2005][0] - 0.14, 2) == 2.42
assert round(GAAP_EPS[2006][0] - 0.05 - 0.01, 2) == 2.58

# the one-off tests on the years kept at GAAP: the FY2000 10-K's notes give each year's listed items after tax (none near the AAPL FY2002
# test: each under half the year's net income), and the FY2002 10-K's 2002 charge
q97 = quote(D["F2000"], "Includes non-recurring charges, after tax, of $36.8 million or $0.33 per diluted share")
q99 = quote(D["F2000"], "Includes non-recurring charges, after tax, of $10.8 million or $0.09 per diluted share for the settlement of "
            "litigation.")
q00 = quote(D["F2000"], "Includes net non-recurring costs, after tax, of $28.7 million or $0.24 per diluted share")
S(D["F2000"], "Net income (Millions) $154.2 (b) $209.0 (c) $188.1 $60.7 (d) $218.1", "154.2")
S(D["F2000"], "$209.0 (c) $188.1 $60.7 (d) $218.1", "209.0")
S(D["F2000"], "$188.1 $60.7 (d) $218.1", "188.1", "60.7")
assert 36.8 < 60.7 and 10.8 < 209.0 and 28.7 < 154.2       # every listed one-off under the year's net income (kept at GAAP)
q02 = quote(D["F2002"], "In the first quarter of 2002, Wisconsin Energy recorded a non-cash charge of $141.5 million related primarily to "
            "non-utility investments")
ONE_OFF_TESTS = {
    "1997": f"'{q97}' against $60.7 million of net income (the FY2000 10-K's selected data): kept at GAAP",
    "1999": f"'{q99}' against $209.0 million: kept at GAAP",
    "2000": f"'{q00}' against $154.2 million: kept at GAAP",
    "2002": (f"'{q02}' (before tax) against $135.9 million of income from continuing operations (the FY2006 10-K): even in full it "
             "is under the year's income plus itself, so kept at GAAP"),
}

# EPS rule T on the FY2006 history (1997-2006: 1997-2003 GAAP, 2004-2006 adjusted)
H06 = {y: (ADJ[y][0] if y in ADJ else GAAP_EPS[y][0]) for y in range(1997, 2007)}
for y in range(1998, 2007):
    RT["eps"]["raw"][str(y)] = {"source": (ADJ[y][1] if y in ADJ else GAAP_EPS[y][1]), "eps": [H06[y - 1], H06[y]],
                                "rows": [(ADJ[y - 1][2] if y - 1 in ADJ else GAAP_EPS[y - 1][2]),
                                         (ADJ[y][2] if y in ADJ else GAAP_EPS[y][2])]}
    RT["eps"]["values"][str(y)] = pct(H06[y - 1], H06[y])

# diluted shares by year, from the latest income statement that prints a clean diluted row
SH = {1997: (S(D["F1999"], "Average Number of Shares of Common Stock Outstanding (Thousands) 117,019 114,315 112,570", "117,019",
               "114,315", "112,570")[2] / 1000, F1999,
             "Average Number of Shares of Common Stock Outstanding (Thousands) 117,019 114,315 112,570 (basic and diluted)"),
      1998: (S(D["F2000"], "Diluted Shares (Millions) 121.2 117.0 114.3", "121.2", "117.0", "114.3")[2], F2000,
             "Diluted Shares (Millions) 121.2 117.0 114.3")}
SHS = {}            # (year, 10-K) -> the diluted shares that 10-K's income statement prints for the year (a clean diluted row)
for f in ("F2001", "F2002", "F2003", "F2004", "F2006", "F2007", "F2008"):     # the FY2005 10-K merges its basic and diluted rows
    for i in range(3):
        SHS[(int(f[1:]) - i, f)] = (ST[f][3][i], SID[f], ST[f][4][3])


def shares_for(y, f):
    """Year y's diluted shares from the latest income statement published by the vintage f's 10-K."""
    if y in SH:
        return SH[y]
    cands = [k for k in SHS if k[0] == y and int(k[1][1:]) <= int(f[1:])]
    return SHS[max(cands, key=lambda k: int(k[1][1:]))]

# ── the history vintages ───────────────────────────────────────────────────────────────────────────────────────────────────────
WHY_HOLD = ("Wisconsin Energy Corporation is a diversified holding company with subsidiaries primarily in a utility energy segment and a "
            "non-utility energy segment.")
WHY_SEASON = "Electric energy sales are impacted by seasonal factors and varying weather conditions from year-to-year."
WHY_GAS = "Our gas utility business is highly seasonal due to the heating requirements of residential and commercial customers."
WHY_CYC = {"F2006": ("the cyclical nature of property values that could affect real estate investments"),
           "F2007": "The cyclical nature of property values that could affect our real estate investments.",
           "F2008": "The cyclical nature of property values that could affect our real estate investments."}
LISTING = {"F2006": "Our common stock is listed on the New York Stock Exchange.",
           "F2007": 'Our common stock is listed on the New York Stock Exchange under the ticker symbol "WEC."',
           "F2008": 'Our common stock is listed on the New York Stock Exchange under the ticker symbol "WEC."'}
BUSINESS = ("an electric and gas utility holding company: Wisconsin Electric and Wisconsin Gas (both doing business as We Energies) and "
            "Edison Sault in Wisconsin and Michigan's Upper Peninsula, and We Power, which builds the Power the Future generating units "
            "and leases them to Wisconsin Electric")


def vintage(f, fy, eps_n, eps_s, carried):
    """One 10-K vintage: the five-year selected data, the income statement and the statement of cash flows, and Item 1's words."""
    p = D[f]
    k0 = next(k for k, l in enumerate(text(p)[2]) if re.search(SELHEAD, l))
    rev, rrev, _ = row(p, "Total operating revenues", start=k0)
    ut, rut, _ = row(p, "Utility energy", start=k0)
    eps, reps, _ = row(p, "Diluted", start=k0, after=r"^Earnings per share - Continuing Operations")
    dps, rdps, _ = row(p, "Dividends per share of common stock", start=k0)
    assert len(rev) == len(ut) == len(eps) == len(dps) == 5
    rv, oi, pt, sh, srows = ST[f]
    assert rv[0] == rev[0], (fy, "the statement's revenue equals the selected data's")
    lines = text(p)[2]
    ks = next(k for k, l in enumerate(lines) if re.search(STMHEAD, l) and any(re.match(r"^Year Ended December 31", x)
                                                                              for x in lines[k + 1:k + 4]))
    tax, rtax, _ = row(p, "Income Taxes", start=ks)
    kc = next(k for k, l in enumerate(lines) if re.search(r"^CONSOLIDATED STATEMENTS OF CASH FLOWS$", l) and k > ks)
    ocf, rocf, _ = row(p, "Cash Provided by Operating Activities", start=kc)
    capex, rcapex, _ = row(p, "Capital expenditures", start=kc)
    divp, rdivp, _ = row(p, "Dividends paid on common stock", start=kc)
    for s_ in (WHY_HOLD, WHY_SEASON, WHY_GAS, WHY_CYC[f], LISTING[f]):
        quote(p, s_)
    low = text(p)[0].lower()
    assert low.count("cyclical") == 1, (fy, "a 10-K that says cyclical beyond the real estate sentence")
    yrs = list(range(fy, fy - 5, -1))
    gaap, revs, shs, rsrc, ssrc = (dict(carried[x]) for x in ("eps_gaap", "revenue", "shares", "revenue_sources", "shares_sources"))
    for i, y in enumerate(yrs):
        gaap[str(y)] = eps[i]
        revs[str(y)] = round(rev[i] / 1000, 6)
        rsrc[str(y)] = SID[f]
    for y in range(fy - 9, fy + 1):
        shs[str(y)], ssrc[str(y)] = shares_for(y, f)[:2]
    keep = [str(y) for y in range(fy - 9, fy + 1)]
    other = rev[0] - ut[0]
    other_prev = rev[1] - ut[1]
    v = {"published": SOURCES[SID[f]]["published"],
         "sources": [SID[f]] + sorted({s_ for y in keep for s_ in (eps_s[y], rsrc[y], ssrc[y]) if s_ != SID[f]}, key=lambda x: int(x[2:])),
         "company": "Wisconsin Energy Corporation", "exchange": "NYSE", "symbol": "WEC", "business_line": BUSINESS,
         "fy_label": f"FY{fy % 100:02d}", "fiscal_year_ends": {y: f"{y}-12-31" for y in keep},
         "eps_normalized": {y: eps_n[y] for y in keep}, "eps_gaap": {y: gaap[y] for y in keep}, "eps_sources": {y: eps_s[y] for y in keep},
         "eps_first_excluded": {},
         "one_off_tests": {y: t for y, t in ONE_OFF_TESTS.items() if y in keep},
         "revenue_usd_b": {y: revs[y] for y in keep}, "revenue_sources": {y: rsrc[y] for y in keep},
         "diluted_shares_m": {y: shs[y] for y in keep}, "shares_sources": {y: ssrc[y] for y in keep},
         "shares_note": ("weighted average diluted shares, millions (each year from the latest income statement that prints a clean "
                         "diluted row; 1997 basic and diluted alike)"),
         "normalization": ("diluted EPS (from continuing operations where the filing reports it; 1997-2000 as the latest filing reports "
                           "the year, on net income with the manufacturing business), each year from the latest filing that reports it; "
                           "the company's adjusted EPS from continuing operations for 2004-2006 (excluding the debt redemption and "
                           "severance costs, the reversals of state tax operating losses and the Guardian Pipeline gain its Q4 releases "
                           "list: the ACN rule); no other year's listed one-offs come near the one-off tests"),
         "pe_window_start": "1990-01-01",
         "prev_fy_op_margin": mg(oi[0], rv[0]),
         "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income ${oi[0]:,.1f}M / operating revenues ${rv[0]:,.1f}M (the income statement)",
         "check_pretax_margin": mg(pt[0], rv[0]),
         "check_pretax_note": (f"FY{fy % 100:02d} income from continuing operations before income taxes ${pt[0]:,.1f}M / operating revenues "
                               f"${rv[0]:,.1f}M"),
         "tax_rate": round(tax[0] / pt[0], 4),
         "tax_note": f"FY{fy % 100:02d} income taxes ${tax[0]:,.1f}M / pre-tax income ${pt[0]:,.1f}M",
         "prev_fy_sales_growth": round((rev[0] / rev[1] - 1) * 100, 1),
         "fcf_label": f"FY{fy % 100:02d}", "fcf_b": round((ocf[0] + capex[0]) / 1000, 2),
         "fcf_note": (f"cash provided by operating activities ${ocf[0]:,.1f}M less capital expenditures ${-capex[0]:,.1f}M (the Power the "
                      "Future build-out)"),
         "cash_return_text": (f"dividends paid on common stock ${-divp[0]:,.1f}M in {fy} (${dps[0]:.2f} a share)"),
         "dividend_annual": dps[0],
         "dividend_note": f"${dps[0]:.2f} a share in {fy} (the FY{fy % 100:02d} 10-K's selected data)",
         "groups": [["Utility energy", round(ut[0] / 1000, 4), round((ut[0] / ut[1] - 1) * 100, 1)],
                    ["Non-utility energy and other, with eliminations", round(other / 1000, 4),
                     round((other / other_prev - 1) * 100, 1) if other_prev > 0 else None]],
         "groups_basis": f"FY{fy % 100:02d} operating revenues by segment (the selected data)",
         "margin_signal_name": "EPS growth (continuing)",
         "kind": "DURABLE",
         "kind_text": "An electric and gas utility holding company (rate-regulated utilities in Wisconsin and Michigan)",
         "why": (f"'{WHY_HOLD}' '{WHY_SEASON}' '{WHY_GAS}' (the FY{fy} 10-K's own words; its one use of the word cyclical is a risk to "
                 f"real estate investments, '{WHY_CYC[f]}', not the utility business, so DURABLE)"),
         "rows": [rrev, rut, reps, rdps] + srows + [rtax, rocf, rcapex, rdivp]}
    if other_prev <= 0:
        v["groups"][1][2] = None
    return v, {"eps_gaap": gaap, "revenue": revs, "shares": shs, "revenue_sources": rsrc, "shares_sources": ssrc}


V = []
carry0 = {"eps_gaap": {str(y): GAAP_EPS[y][0] for y in range(1997, 2002)},
          "revenue": {str(y): round(REV0[y][0] / 1000, 6) for y in range(1997, 2002)},
          "shares": {}, "revenue_sources": {str(y): REV0[y][1] for y in range(1997, 2002)}, "shares_sources": {}}
EN = {str(y): H06[y] for y in range(1997, 2007)}
ES = {str(y): (ADJ[y][1] if y in ADJ else GAAP_EPS[y][1]) for y in range(1997, 2007)}
v06, carry = vintage("F2006", 2006, EN, ES, carry0)
V.append(v06)

# ── the earnings releases (the prints): the release's consolidated condensed income statement; the quarter's electric MWh from the 10-Q
# (or for a Q4 the 10-K's year less the third quarter 10-Q's nine months), from its own date ──
PRINTS = []
REL = [("WE13", "0000107815-07-000075", "Q2 2007", 2007, 2, "Jul 31", "Q3 print (late October)", "0000107815-07-000076"),
       ("WE14", "0000107815-07-000095", "Q3 2007", 2007, 3, "Oct 30", "Q4 print (early February)", "0000107815-07-000096"),
       ("WE15", "0000107815-08-000042", "Q4 2007", 2007, 4, "Feb 5", "Q1 print (late April)", "0000107815-08-000059"),
       ("WE16", "0000107815-08-000078", "Q1 2008", 2008, 1, "Apr 29", "Q2 print (late July)", "0000107815-08-000082"),
       ("WE17", "0000107815-08-000109", "Q2 2008", 2008, 2, "Jul 31", "Q3 print (late October)", "0000107815-08-000112"),
       ("WE18", "0000107815-08-000128", "Q3 2008", 2008, 3, "Oct 29", "Q4 print (early February)", "0000950144-08-007906"),
       ("WE19", "0000107815-09-000021", "Q4 2008", 2008, 4, "Feb 3", "Q1 print (early May)", "0000107815-09-000025"),
       ("WE20", "0000107815-09-000034", "Q1 2009", 2009, 1, "May 5", "Q2 print (late July)", "0000107815-09-000035"),
       ("WE21", "0000107815-09-000043", "Q2 2009", 2009, 2, "Jul 30", "Q3 print (late October)", "0000107815-09-000047"),
       ("WE22", "0000107815-09-000059", "Q3 2009", 2009, 3, "Oct 29", "Q4 print (early February)", "0000107815-09-000062")]
QSID = {"0000107815-07-000076": "WE23", "0000107815-07-000096": "WE24", "0000107815-08-000082": "WE25", "0000107815-08-000112": "WE26",
        "0000950144-08-007906": "WE27", "0000107815-09-000035": "WE28", "0000107815-09-000047": "WE29", "0000107815-09-000062": "WE30",
        "0000107815-08-000059": F2007, "0000107815-09-000025": F2008}
QTITLE = {"WE23": "Q2 2007", "WE24": "Q3 2007", "WE25": "Q1 2008", "WE26": "Q2 2008", "WE27": "Q3 2008", "WE28": "Q1 2009",
          "WE29": "Q2 2009", "WE30": "Q3 2009"}
for sid, acc, qtr, fy, qn, rel, nxt, qacc in REL:
    src(sid, acc, f"Wisconsin Energy {qtr} earnings (8-K exhibit 99)", f"the {qtr} print")
for qacc, s_ in QSID.items():
    if s_ in QTITLE:
        src(s_, qacc, f"Wisconsin Energy Corporation {QTITLE[s_]} 10-Q (electric utility operations: MWh sales)",
            f"the {QTITLE[s_]} quarter's electric MWh sales")
# the company's EPS excluding a listed one-off, where a release prints it for the quarter (the ACN rule)
QADJ = {"Q4 2007": ("prior", 0.60, "Excluding the effect of this item, adjusted earnings per share from continuing operations in the fourth "
                                   "quarter of 2006 were 60 cents per share."),
        "Q2 2009": ("current", 0.49, "Without this benefit, earnings from continuing operations for this year's second quarter totaled 49 "
                                     "cents a share - flat compared to last year's second quarter results.")}
QADJ_WHY = {"Q4 2007": ("In the fourth quarter of 2006, the company recorded a 5 cent per share gain associated with the ability to "
                        "recognize state tax operating losses at the parent company level."),
            "Q2 2009": ("In this year's second quarter, the company reversed a charge of 5 cents a share that was taken earlier this year in "
                        "anticipation of a true up of costs from the Midwest wholesale power market.")}


def mwh_table(p, period):
    """The electric utility operations table's 'Total' row for the period (current, year-ago MWh in thousands): the table whose
    introducing sentence (within four lines above it) names the period."""
    lines = text(p)[2]
    k = next(i for i, l in enumerate(lines) if l.startswith("Electric Revenues | MWh Sales") and
             any(re.search(period, x) for x in lines[max(0, i - 4):i]))
    v, r, _ = row(p, "Total", start=k)
    assert len(v) == 6, (p, v)
    return v[3], v[5], r


def mwh_year(p, fy):
    lines = text(p)[2]
    k = next(i for i, l in enumerate(lines) if l.startswith("Electric Revenues and Gross Margin | MWh Sales"))
    v, r, _ = row(p, "Total", start=k)
    assert len(v) == 6
    return v[3], v[4], r


DIV = []
for sid, acc, qtr, fy, qn, rel, nxt, qacc in REL:
    p = path(acc, "EX-99__*.rows.txt")
    lines = text(p)[2]
    ks = next(k for k, l in enumerate(lines) if l.startswith("CONSOLIDATED CONDENSED INCOME STATEMENTS"))
    rv, rrv, _ = row(p, "Operating Revenues", start=ks)
    oi, roi, _ = row(p, "Operating Income", start=ks)
    pt, rpt, _ = row(p, "Operations Before Income Taxes", start=ks)
    eg, reg, _ = row(p, "Continuing operations", start=ks, after=r"^Earnings Per Share \(Diluted\)")
    sh, rsh, _ = row(p, "Diluted", start=ks, after=r"^Weighted Average Common")
    dv, rdv, _ = row(p, "Dividends Per Share of Common Stock", start=ks)
    eo = list(eg)
    adj_note = ""
    if qtr in QADJ:
        which, val, q_ = QADJ[qtr]
        quote(p, q_)
        quote(p, QADJ_WHY[qtr])
        eo[0 if which == "current" else 1] = val
        adj_note = f" ({q_} {QADJ_WHY[qtr]})"
    qp = QSID[qacc]
    if qn != 4:
        m1, m0, rm = mwh_table(path(qacc, "10-Q__*.rows.txt"), r"during the (first|second|third) quarter|during the three months ended")
        mnote = f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the {QTITLE[qp]} 10-Q)"
        mrows = [rm]
    else:
        y1, y0, ry = mwh_year(D["F2007" if fy == 2007 else "F2008"], fy)
        q3 = [x for x in REL if x[3] == fy and x[4] == 3][0][7]
        n1, n0, rn = mwh_table(path(q3, "10-Q__*.rows.txt"), r"during the first nine months")
        m1, m0 = round(y1 - n1, 1), round(y0 - n0, 1)
        mnote = (f"electric MWh sales {m1:,.1f} vs {m0:,.1f} thousand (the FY{fy} 10-K's year, {y1:,.1f} vs {y0:,.1f}, less the Q3 "
                 f"{fy} 10-Q's nine months, {n1:,.1f} vs {n0:,.1f})")
        mrows = [ry, rn]
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "oi_m": oi[0], "oi_prior_m": oi[1], "pti_m": pt[0], "pti_prior_m": pt[1],
           "eps_q": eo[0], "eps_q_prior": eo[1], "eps_gaap_q": eg[0], "eps_gaap_q_prior": eg[1], "dil_sh_m": sh[0], "dps_q": dv[0]}
    usd = lambda x: f"${x:.2f}" if x >= 0 else f"$({-x:.2f})"
    pr = {
        "quarter": qtr, "fy": fy, "q": qn, "published": SOURCES[sid]["published"], "source": sid, "release": rel,
        "release_time": SOURCES[sid]["filed"], "raw": raw,
        "rows": {"revenue": rrv, "op_income": roi, "pretax": rpt, "eps": reg, "shares": rsh, "dividend": rdv},
        "sales_b": round(rv[0] / 1000, 4), "sales_pct": g1(rv[1], rv[0]),
        "opm": mg(oi[0], rv[0]), "opm_bp": round((mg(oi[0], rv[0]) - mg(oi[1], rv[1])) * 100, 1),
        "ptm": mg(pt[0], rv[0]), "ptm_bp": round((mg(pt[0], rv[0]) - mg(pt[1], rv[1])) * 100, 1),
        "eps_q": eo[0], "eps_q_prior": eo[1], "eps_pct": g1(eo[1], eo[0]), "diluted_shares_m": sh[0],
        "sales_note": (f"operating revenues ${rv[0]:,.1f}M vs ${rv[1]:,.1f}M, operating income ${oi[0]:,.1f}M vs ${oi[1]:,.1f}M, pre-tax "
                       f"income from continuing operations ${pt[0]:,.1f}M vs ${pt[1]:,.1f}M (the release's income statement)"),
        "eps_note": (f"{usd(eo[0])} vs {usd(eo[1])} from continuing operations, diluted" +
                     (f" (GAAP {usd(eg[0])} vs {usd(eg[1])}{adj_note})" if adj_note else "")),
        "next_print": nxt, "source_title": SOURCES[sid]["title"],
        "mwh": {"published": SOURCES[qp]["published"], "source": qp, "mwh_k": m1, "mwh_prior_k": m0, "mwh_pct": g1(m0, m1),
                "note": mnote, "rows": mrows}}
    assert pr["mwh"]["published"] >= pr["published"], (qtr, "the MWh table follows the release")
    if qn == 4:      # the release's full year, until the 10-K (accepted weeks later)
        yrv, _, _ = row(p, "Operating Revenues", start=ks)
        yeg = eg
        ysh = sh
        fyadj = {2007: (2.84, "Excluding the effects of these items, adjusted earnings from continuing operations were $2.84 per share in "
                              "2007 as compared with $2.58 per share on the same basis in 2006."),
                 2008: (None, None)}[fy]
        rv4 = row(p, "Operating Revenues", start=ks, n=4)[0]
        eg4 = row(p, "Continuing operations", start=ks, after=r"^Earnings Per Share \(Diluted\)", n=4)[0]
        sh4 = row(p, "Diluted", start=ks, after=r"^Weighted Average Common", n=4)[0]
        en = eg4[2]
        nn = f"FY{fy % 100:02d} ${en:.2f} from continuing operations, diluted"
        if fyadj[0] is not None:
            quote(p, fyadj[1])
            assert fyadj[0] == en
            nn += " (the release's adjusted figure is the same: 'adjusted earnings from continuing operations were $2.84 per share in 2007')"
        pr["fy_actual"] = {"fy": fy, "fy_label": f"FY{fy % 100:02d}", "eps_normalized": en, "eps_gaap": eg4[2],
                           "revenue_usd_b": round(rv4[2] / 1000, 6), "diluted_shares_m": sh4[2],
                           "sales_growth": round((rv4[2] / rv4[3] - 1) * 100, 1),
                           "normalization_note": (f"{nn}, operating revenues ${rv4[2]:,.1f}M and {sh4[2]} million diluted shares from the "
                                                  f"{qtr} release until the 10-K")}
    PRINTS.append(pr)
    DIV.append({"published": SOURCES[sid]["published"], "quarterly": dv[0], "source": sid,
                "note": f"${dv[0]:.4g} a quarter, ${dv[0] * 4:.2f} a year: the {qtr} release's dividends per share for the quarter"})

# the FY2007 and FY2008 vintages: FY2007 at the company's adjusted $2.84 (GAAP alike), FY2008 GAAP (the Q4 2008 release lists no item)
q07 = quote(path("0000107815-08-000042", "EX-99__*.rows.txt"), "Excluding the effects of these items, adjusted earnings from continuing "
            "operations were $2.84 per share in 2007 as compared with $2.58 per share on the same basis in 2006.")
EN07 = {**EN, "2007": 2.84}
ES07 = {**ES, "2006": "WE15", "2007": F2007}
v07, carry = vintage("F2007", 2007, EN07, ES07, carry)
V.append(v07)
q08 = quote(path("0000107815-09-000021", "EX-99__*.rows.txt"), "Wisconsin Energy's 2008 earnings from continuing operations totaled $359 "
            "million or $3.03 per share.")
EN08 = {**EN07, "2008": 3.03}
ES08 = {**ES07, "2008": F2008}
v08, carry = vintage("F2008", 2008, EN08, ES08, carry)
V.append(v08)
for v_, f in zip(V, ("F2006", "F2007", "F2008")):
    yr = int(f[1:])
    assert v_["eps_gaap"][str(yr)] == {2006: 2.64, 2007: 2.84, 2008: 3.03}[yr]
    for d_ in ("eps_gaap", "revenue_usd_b", "diluted_shares_m", "revenue_sources", "shares_sources"):
        v_[d_] = dict(sorted(v_[d_].items()))

# ── EPS guides: the company's EPS ranges (GAAP, from continuing operations; no adjusted range is given) ──
G = []
GUIDE = [("WE31", "0000107815-08-000040", "8-K__*.rows.txt", "8-K of 2008-01-18 (Item 7.01)", 2008, [2.80, 2.90],
          "Taking into consideration the rate increases described in Item 8.01 below, we anticipate that our earnings per share of common "
          "stock for 2008 will be between $2.80 and $2.90."),
         ("WE21", "0000107815-09-000043", "EX-99__*.rows.txt", "Q2 2009 release", 2009, [3.05, 3.15],
          "\"Our earnings guidance for this year remains in the range of $3.05 to $3.15 a share. This outlook assumes that our retail "
          "electric sales will decline by approximately 8.5 percent in 2009 as compared to 2008,\" Klappa said."),
         ("WE22", "0000107815-09-000059", "EX-99__*.rows.txt", "Q3 2009 release", 2009, [3.05, 3.15],
          "\"The company's earnings guidance for this year remains in the range of $3.05 to $3.15 a share,\" Klappa added."),
         ("WE32", "0000107815-09-000072", "8-K__*.rows.txt", "8-K of 2009-12-22 (Items 7.01 and 8.01)", 2009, [3.12, 3.17],
          "Based upon actual results to date, we anticipate that our earnings from continuing operations for the year ending December 31, "
          "2009 will now be in the range of $3.12 to $3.17 per share."),
         ("WE32", "0000107815-09-000072", "8-K__*.rows.txt", "8-K of 2009-12-22 (Items 7.01 and 8.01)", 2010, [3.65, 3.75],
          "Assuming Unit 1 at the Oak Creek expansion goes in-service by mid-January 2010 and Unit 2 goes in-service by the end of August "
          "2010, we anticipate that our earnings from continuing operations for 2010 will be between $3.65 and $3.75 per share of common "
          "stock.")]
for gsid, gacc, gpat, doc, gfy, rng, q_ in GUIDE:
    if gsid not in SOURCES:
        src(gsid, gacc, f"Wisconsin Energy Corporation {doc}", f"FY{gfy} EPS guidance ${rng[0]:.2f}-{rng[1]:.2f}")
    G.append({"fy": gfy, "published": SOURCES[gsid]["published"], "source": gsid, "doc": doc, "eps_guide": rng,
              "quote": quote(path(gacc, gpat), q_)})
G.sort(key=lambda g: (g["published"], g["fy"]))
SOURCES["WE32"]["supports"] = "FY2009 EPS guidance $3.12-3.17 (and FY2010 $3.65-3.75, never current in the 2008-2009 range)"

facts = {
    "_doc": ("Point-in-time fact sheet for WEC retrospectives (retro/build_wec.py): Wisconsin Energy Corporation (NYSE: WEC). "
             "Generated by retro/generators/wec/gen_wec.py (2008-2009) from the company's filings; do not edit by hand. Every value "
             "carries its source and the source's publication date (EDGAR's acceptance time, ET)."),
    "ticker": "WEC",
    "sources": SOURCES,
    "history_vintages": V,
    "prints": PRINTS,
    "guides": [],
    "eps_guides": G,
    "eps_guide_basis": ("EPS from continuing operations, diluted, as the company states it ('earnings per share of common stock', "
                        "'earnings from continuing operations'); the guides are given in 8-Ks and releases, and no filing gives an "
                        "adjusted range"),
    "dividends": DIV,
    "events": [],
    "company_names": [],
    "listings": [{"symbol": "WEC", "exchange": "NYSE", "published": SOURCES[F2006]["published"], "effective": SOURCES[F2006]["published"],
                  "source": F2006, "note": LISTING["F2006"] + " (the FY2006 10-K's Item 5)"}],
    "rule_t": {},
    "price_basis": ("Yahoo WEC, whose close is adjusted for the 2-for-1 split of 2011-03-02 (after every date of the range): the builder "
                    "multiplies by that later factor, so the close is the price as traded; the 1992 3-for-2 split precedes every window"),
    "splits": [],
    "distributions": [],
}
th = rule_t(RT)
facts["rule_t"] = RT
for k, t in th.items():
    print(k, t, RT[k]["values"])
out = A.out or os.path.join(REPO, "retro", "facts", "WEC.json")
with open(out, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, ensure_ascii=False, indent=1)
    fh.write("\n")
ck = A.checklist or os.path.join(SP, "checklist_wec.json")
with open(ck, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, ensure_ascii=False, indent=1)
print(f"wrote {out}: {len(SOURCES)} sources, {len(V)} vintages, {len(PRINTS)} prints, {len(G)} guides, {len(DIV)} dividends; "
      f"checklist {ck} ({sum(len(s) for s in CHECK.values())} strings)")
