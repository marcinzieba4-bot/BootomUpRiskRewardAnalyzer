#!/usr/bin/env python3
"""Generate retro/facts/MDT.json (2008-2009) from Medtronic, Inc.'s own filings (edgar.py's downloads).

Every raw figure is read from its labelled row of a named table, or from a quoted sentence, of its own filing; the row or sentence goes to
the verbatim checklist. Every rate, margin, change and rule-T value is computed. Only filings accepted on or before 2009-12-31 are read.
The downloads (keep them outside the repo):

    python3 retro/tools/edgar.py index 64670 <dir>
    python3 retro/tools/edgar.py fetch 64670 <dir> --from 1996-01-01 --to 2006-05-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 64670 <dir> --from 2002-05-01 --to 2010-03-31 --forms 8-K 8-K/A 10-K 10-Q 10-Q/A

    python3 -I retro/generators/mdt/gen_mdt.py <dir> [--check]       # -> retro/facts/MDT.json, <dir>/checklist_mdt.json
    python3 -I retro/tools/verbatim.py <dir>/checklist_mdt.json

(The fetch reaches March 2010 so the listing is complete; nothing accepted after 2009-12-31 is read.) --check compares with the sheet on
disk instead of writing it. A later range extends the sheet from a sibling generator that loads this one's JSON and asserts every earlier
fact unchanged. Medtronic's fiscal year n ends on the last Friday of April of year n (on 30 April to fiscal 2000).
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
CUT, CIK = "2009-12-31", 64670
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("MDT")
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
    SOURCES[sid] = {"published": day, "filed": when, "title": f"Medtronic, Inc. {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100 + 0.0, 1)
pct2 = lambda a, b: round((b / a - 1) * 100 + 0.0, 2)
margin = lambda cost, s: round((s - cost) / s * 100, 2)
F = lambda y: f"FY{y % 100:02d}"
pub_of = lambda sid: SOURCES[sid]["published"]

# ── the 10-Ks: the annual report is exhibit 13 ───────────────────────────────────────────────────────────────────────────────
TK = {1998: "0000897101-98-000729", 1999: "0000897101-99-000722", 2000: "0000897101-00-000720", 2001: "0000897101-01-500449",
      2002: "0000912057-02-027975", 2003: "0001047469-03-024039", 2004: "0001047469-04-022170", 2005: "0000897101-05-001490",
      2006: "0000897101-06-001326", 2007: "0000897101-07-001326", 2008: "0000897101-08-001392", 2009: "0000897101-09-001266"}
SUP = {1998: "rule T: fiscal 1998 EPS growth without the non-recurring charges",
       1999: "rule T: fiscal 1997-1998 cardiac rhythm net sales",
       2000: "fiscal 1998 diluted shares; rule T: the currency effect of fiscal 1998, cardiac rhythm net sales of fiscal 1998-1999; the 1999 split",
       2001: "fiscal 1999 diluted shares; rule T: fiscal 1997-1998 net sales and cost, the currency effects of fiscal 1999-2000, cardiac rhythm net sales of fiscal 1999-2000",
       2002: "diluted EPS excluding non-recurring charges, fiscal 1998-2002; fiscal 1998 net sales; fiscal 2000 diluted shares; rule T",
       2003: "fiscal 1999 net sales; fiscal 2001 diluted shares; rule T", 2004: "fiscal 2000 net sales; fiscal 2002 diluted shares; rule T",
       2005: "fiscal 2001 net sales; fiscal 2003 diluted shares; rule T", 2006: "fiscal 2002 net sales; fiscal 2004 diluted shares; rule T",
       2007: "history vintage fiscal 2007 (net sales, cost, shares, segments, cash flows)", 2008: "history vintage fiscal 2008",
       2009: "history vintage fiscal 2009"}
D, K10, SID = {}, {}, {}
for i, (y, acc) in enumerate(TK.items(), 1):
    D[y] = path(acc, "EX-13__")
    SID[y] = src(f"MD{i}", acc, f"FY{y} 10-K, exhibit 13 (annual report)", SUP[y])
for y in (2007, 2008, 2009):
    K10[y] = path(TK[y], "10-K__")

# ── the Q4 releases that publish a year's EPS without charges, and the quarters' releases ────────────────────────────────────
REL = {"Q4 FY03": ("MD13", "0001104659-03-010717"), "Q4 FY04": ("MD14", "0001104659-04-015389"), "Q4 FY06": ("MD15", "0000950134-06-010470"),
       "Q4 FY07": ("MD16", "0000950137-07-007862"), "Q1 FY08": ("MD17", "0000950137-07-012752"), "Q2 FY08": ("MD18", "0000950137-07-017477"),
       "Q3 FY08": ("MD19", "0000950134-08-002985"), "Q4 FY08": ("MD20", "0000950134-08-009916"), "Q1 FY09": ("MD21", "0000950134-08-015457"),
       "Q2 FY09": ("MD22", "0000950152-08-009399"), "Q3 FY09": ("MD23", "0000950152-09-001449"), "Q4 FY09": ("MD24", "0000950152-09-005423"),
       "Q1 FY10": ("MD25", "0000950123-09-037702"), "Q2 FY10": ("MD26", "0000950123-09-065420")}
RP = {}
for q, (sid, acc) in REL.items():
    RP[q] = path(acc, "EX-99")
    src(sid, acc, f"8-K (Item {'12' if ROWS[acc][0] < '2004-08-23' else '2.02'}): {q} earnings release, exhibit 99",
        "the year's net earnings per diluted share without the charges it lists" if int(sid[2:]) <= 16 else
        f"{q} print: net sales, cost, currency effect, cardiac rhythm revenue, diluted EPS as reported and without the listed charges" +
        ("; the FY10 EPS range and constant currency revenue outlook" if q == "Q2 FY10" else "") +
        ("; the dividend declared" if q == "Q1 FY10" else ""))
QD = {"MD27": ("0000897101-07-001892", "10-Q of the quarter ended July 27, 2007"),
      "MD28": ("0000897101-08-001858", "10-Q of the quarter ended July 25, 2008")}
QP = {}
for sid, (acc, title) in QD.items():
    QP[sid] = path(acc, "10-Q__")
    src(sid, acc, title, "the quarterly dividend declared")

# ── the split inside the window (every per-share figure of the history was published after it, so it restates none) ───────────
splits = [{"effective": "1999-09-27", "ratio": 2, "source": SID[2000],
           "quote": quote(D[2000], "the Board of Directors approved a two-for-one split of the Company's common stock effective September 24, "
                                   "1999, in the form of a 100% stock dividend"),
           "note": "Yahoo's split date, the first trading day after the filing's effective date"}]
listings = [{"published": pub_of(SID[2007]), "exchange": "NYSE", "symbol": "MDT", "source": SID[2007],
             "quote": quote(K10[2007], "Common stock, par value $0.10 per share | New York Stock Exchange, Inc.")}]


# ── five-year tables ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def five(y):
    """{fiscal year: {sales, cost, pretax, tax, ...}} from the 'Selected Financial Data' of the FY y 10-K."""
    out = {y - k: {} for k in range(5)}
    a = r"^\s*Operating Results for the (Fiscal )?Year|^OPERATING RESULTS FOR THE YEAR"
    for key, lab in (("sales", r"Net sales"), ("cost", r"Cost of products sold"), ("pretax", r"Earnings before income taxes"),
                     ("tax", r"Provision for income taxes")):
        v, _ = row(D[y], lab, a)
        assert len(v) == 5, (y, key, v)
        for k, x in enumerate(v):
            out[y - k][key] = x
    return out


I6 = {y: five(y) for y in range(2001, 2010)}
latest5 = lambda y, fy: max(k for k in I6 if k <= fy and y in I6[k])     # the latest 10-K, to the vintage's, that tabulates year y
SH = {}                                                                   # {filing year: {fiscal year: diluted shares, m}}
for y in range(2000, 2010):
    if y == 2000:
        v, _ = row(D[y], r"Diluted", r"Weighted average shares outstanding|WEIGHTED AVERAGE SHARES", n=3)
    elif y == 2001:
        v, _ = row(D[y], r"Diluted", r"(?i)weighted average shares outstanding", n=3)
    else:
        v, _ = row(D[y], r"Diluted", r"(?i)^weighted average shares outstanding", n=3)
    assert len(v) == 3 and all(1100 < x < 1250 for x in v), (y, v)
    SH[y] = {y - k: x for k, x in enumerate(v)}
latestsh = lambda y, fy: max(k for k in SH if k <= fy and y in SH[k])

# ── the company's diluted EPS without the charges each filing lists ─────────────────────────────────────────────────────────
v02, r02 = row(D[2002], r"Diluted earnings per share", r"Operating results for the year, excluding non-recurring charges")
g02, _ = row(D[2002], r"Diluted earnings per share", r"^Per share of common stock")
E = {2002 - k: (x, g, SID[2002]) for k, (x, g) in enumerate(zip(v02, g02))}
assert [E[y][0] for y in range(1998, 2003)] == [0.61, 0.75, 0.90, 1.05, 1.21], E
quote(RP["Q4 FY03"], "net earnings and net earnings per diluted share were $1.721 billion and $1.40, respectively")
quote(RP["Q4 FY03"], "or $1.30 per diluted share")
E[2003] = (1.40, 1.30, "MD13")
quote(RP["Q4 FY04"], "net earnings and net earnings per diluted share were $1.997 billion and $1.63, respectively")
E[2004] = (1.63, 1.60, "MD14")
YR = r"^(Twelve months|Fiscal year|Year) ended"


def year_eps(q):
    """The (fiscal year, year before) diluted EPS, as reported and without the listed charges, from a Q4 release's own reconciliation."""
    p, L = RP[q], text(RP[q])[1]
    i = [k for k, l in enumerate(L) if re.match(r"Diluted EPS, as reported", l)][-1]
    j = next(k for k in range(i, len(L)) if re.match(r"(Adjusted|Non-GAAP) diluted EPS", L[k]))
    a, b = ([num(c) for c in cells(L[k], False)[1:3]] for k in (i, j))
    CHECK.setdefault(p, []).extend([L[i], L[j]])
    return a, b, [re.sub(r"\s+", " ", x) for x in L[i:j + 1]]


g06, a06, rows06 = year_eps("Q4 FY06")
assert (g06, a06) == ([2.10, 1.48], [2.21, 1.86]), (g06, a06)
g07, a07, rows07 = year_eps("Q4 FY07")
assert (g07, a07) == ([2.41, 2.09], [2.41, 2.10]), (g07, a07)          # 2006 here also carries option expense not booked in that year
g08, a08, rows08 = year_eps("Q4 FY08")
assert (g08, a08) == ([1.95, 2.41], [2.60, 2.41]), (g08, a08)
g09, a09, rows09 = year_eps("Q4 FY09")
assert (g09, a09) == ([2.04, 1.95], [2.92, 2.60]), (g09, a09)
E[2005], E[2006], E[2007] = (1.86, 1.48, "MD15"), (2.21, 2.09, "MD15"), (2.41, 2.41, "MD16")
E8 = {2007: (2.41, 2.41, "MD20"), 2008: (2.60, 1.95, "MD20")}
E9 = {2007: (2.41, 2.41, "MD20"), 2008: (2.60, 1.95, "MD24"), 2009: (2.92, 1.93, "MD24")}
for y, x in ((2007, 2.41), (2008, 1.95), (2009, 1.93)):
    v, _ = row(D[y], r"Diluted earnings", r"^Per Share of Common Stock")
    assert v[0] == x, (y, v)
quote(D[2009], "Diluted earnings per share were $1.93 and $1.95")

# ── the three history vintages ───────────────────────────────────────────────────────────────────────────────────────────────
WHY = {2007: "Medtronic is the global leader in medical technology, alleviating pain, restoring health, and extending life for millions of people around the world.",
       2008: "Medtronic is the global leader in medical technology — alleviating pain, restoring health, and extending life for millions of people around the world."}
WHY[2009] = WHY[2008]
RISK = "We may experience decreasing prices for the goods and services we offer due to pricing pressure experienced by our customers from managed care organizations and other third-party payors"
SEGS = {2007: ["CRDM", "Spinal and Navigation", "Vascular", "Neurological", "Diabetes", "Cardiac Surgery", "ENT", "Physio-Control"],
        2008: ["Cardiac Rhythm Disease Management", "Spinal", "CardioVascular", "Neuromodulation", "Diabetes", "Surgical Technologies", "Physio-Control"]}
SEGS[2009] = SEGS[2008]
DIVQ = {2007: ("11 cents", 0.11), 2008: ("12.5 cents", 0.125), 2009: ("18.75 cents", 0.1875)}
BUY = {2007: "During fiscal years 2007 and 2006, we repurchased approximately 21.7 million shares and 68.9 million shares",
       2008: "During fiscal years 2008 and 2007, we repurchased approximately 30.7 million shares and 21.7 million shares",
       2009: "On June 18, 2009, our Board of Directors authorized the repurchase of an additional 60 million shares of our common stock."}
BUYTXT = {2007: "21.7 million shares repurchased in fiscal 2007", 2008: "30.7 million shares repurchased in fiscal 2008",
          2009: "16.5 million shares repurchased in fiscal 2009 and 60 million more authorized on June 18, 2009"}
quote(D[2009], "During fiscal years 2009 and 2008, we repurchased approximately 16.5 million shares and 30.7 million shares")
FXQ = {2007: ("Foreign currency translation had a favorable impact on net sales of $166 million when compared to fiscal year 2006.", 166),
       2008: ("Foreign currency translation had a favorable impact of $400 million on net sales when compared to fiscal year 2007.", 400),
       2009: ("Foreign currency translation had an unfavorable impact of $100 million on net sales when compared to the prior fiscal year.", -100)}
ENDS = {**{y: f"{y}-04-30" for y in (1997, 1998, 1999, 2000)}, 2001: "2001-04-27", 2002: "2002-04-26", 2003: "2003-04-25", 2004: "2004-04-30",
        2005: "2005-04-29", 2006: "2006-04-28", 2007: "2007-04-27", 2008: "2008-04-25", 2009: "2009-04-24"}
quote(D[2002], "During fiscal 2001, the Company changed its fiscal year end from April 30 to the last Friday in April.")
EARLY_NOTE = ("FY98 $0.61, FY99 $0.75, FY00 $0.90, FY01 $1.05 and FY02 $1.21 the FY2002 10-K's diluted EPS excluding non-recurring charges "
              "(as reported $0.50, $0.39, $0.89, $0.85, $0.80)")
MID_NOTE = ("FY03 $1.40 and FY04 $1.63 the Q4 releases' figures without unusual, special and in-process research and development charges ($1.30, "
            "$1.60 as reported); FY05 $1.86 and FY06 $2.21 the Q4 FY06 release's adjusted diluted EPS ($1.48, $2.10 as reported there; the FY2007 10-K "
            "has FY06 at $2.09)")
LATE = {2007: "FY07 $2.41 the Q4 FY07 release's non-GAAP diluted EPS (equal to the reported $2.41: its charges and tax benefits net to nothing), the first "
              "year with option expense booked",
        2008: "FY07 $2.41 and FY08 $2.60 the Q4 FY08 release's non-GAAP diluted EPS ($2.41, $1.95 as reported), without special, restructuring, "
              "certain litigation and in-process research and development charges",
        2009: "FY07 $2.41 from the Q4 FY08 release; FY08 $2.60 and FY09 $2.92 the Q4 FY09 release's non-GAAP diluted EPS (as reported $1.95 and, in the "
              "FY2009 10-K, $1.93), without special, restructuring, certain litigation and in-process research and development charges and "
              "discrete tax adjustments"}
quote(RP["Q4 FY04"], "or $1.60 per diluted share")


def cash(y):
    ocf, _ = row(D[y], r"Net cash provided by operating activities")
    cap, _ = row(D[y], r"Additions to property, plant and equipment", r"^Net cash provided by operating activities")
    return ocf[0], -cap[0]


VINT = []
for fy in (2007, 2008, 2009):
    yrs = range(fy - 9, fy + 1)
    eps = {y: {2007: E, 2008: {**E, **E8}, 2009: {**E, **E9}}[fy][y] for y in yrs}
    f5 = {y: latest5(y, fy) for y in yrs}
    fs = {y: latestsh(y, fy) for y in yrs}
    cur, prev = I6[fy][fy], I6[fy][fy - 1]
    groups = []
    for s in SEGS[fy]:
        v, _ = row(D[fy], re.escape(s), r"^Net Sales$")
        groups.append(["Cardiac Rhythm" if s == "CRDM" or s.startswith("Cardiac Rhythm") else s, round(v[0] / 1000, 4), pct1(v[1], v[0])])
    assert abs(sum(g[1] for g in groups) - cur["sales"] / 1000) < 0.0025, (fy, groups)
    quote(K10[fy], WHY[fy]), quote(K10[fy], RISK), quote(D[fy], BUY[fy]), quote(D[fy], FXQ[fy][0])
    for t in (text(K10[fy])[0], text(D[fy])[0]):
        assert "cyclical" not in t.lower(), fy
    dq = quote(D[fy], f"The regular quarterly cash dividend was {DIVQ[fy][0]} per share for fiscal year {fy}")
    ocf, cap = cash(fy)
    own = {SID[fy], SID[2000]} | {e[2] for e in eps.values()} | {SID[k] for k in f5.values()} | {SID[k] for k in fs.values()}
    VINT.append({
        "fy_label": F(fy), "published": pub_of(SID[fy]), "source": SID[fy], "sources": sorted(own, key=lambda s: int(s[2:])),
        "company": "Medtronic, Inc.", "exchange": "NYSE",
        "business_line": "Medical devices: cardiac rhythm disease management, spinal, cardiovascular, neurological, diabetes and ear, nose and throat products",
        "eps_normalized": {str(y): eps[y][0] for y in yrs}, "eps_reported": {str(y): eps[y][1] for y in yrs},
        "eps_published": {str(y): pub_of(eps[y][2]) for y in yrs}, "eps_sources": {str(y): eps[y][2] for y in yrs},
        "revenue_usd_b": {str(y): round(I6[f5[y]][y]["sales"] / 1000, 4) for y in yrs},
        "diluted_shares_m": {str(y): SH[fs[y]][y] for y in yrs}, "shares_published": {str(y): pub_of(SID[fs[y]]) for y in yrs},
        "fiscal_year_ends": {str(y): ENDS[y] for y in yrs},
        "normalization": "diluted EPS at the company's figure without the one-off charges each filing lists: " +
                         "; ".join([EARLY_NOTE if fy == 2007 else EARLY_NOTE.replace("FY98 $0.61, ", "").replace("$0.50, ", "") if fy == 2008 else
                                    EARLY_NOTE.replace("FY98 $0.61, FY99 $0.75, ", "").replace("$0.50, $0.39, ", ""), MID_NOTE, LATE[fy]]),
        "prev_fy_gross_margin": margin(cur["cost"], cur["sales"]),
        "prev_fy_gross_margin_note": f"{F(fy)} net sales less cost of products sold, on net sales, as reported ({SID[fy]})",
        "prev_fy_pretax_margin": round(cur["pretax"] / cur["sales"] * 100, 2),
        "prev_fy_pretax_margin_note": f"{F(fy)} earnings before income taxes on net sales, as reported (charges in)",
        "tax_rate": round(cur["tax"] / cur["pretax"], 4), "tax_note": f"{F(fy)} provision on earnings before income taxes ({SID[fy]})",
        "prev_fy_sales_growth": pct1(prev["sales"], cur["sales"]),
        "prev_fy_cc_growth": pct1(prev["sales"], cur["sales"] - FXQ[fy][1]),
        "prev_fy_cc_note": f"{F(fy)} net sales less the currency effect the 10-K states: '{FXQ[fy][0]}'",
        "dividend_annual": round(DIVQ[fy][1] * 4, 4), "dividend_note": f"four times the quarterly rate of fiscal {fy}: '{dq}' ({SID[fy]})",
        "ocf_b": round(ocf / 1000, 4), "capex_b": round(cap / 1000, 4), "fcf_b": round((ocf - cap) / 1000, 4), "fcf_label": F(fy),
        "cash_return_text": BUYTXT[fy], "groups": groups, "groups_basis": f"FY{fy} net sales by operating segment",
        "why": f"'{WHY[fy]}' ({SID[fy]}); the risk factors name pricing: '{RISK}'; the word cyclical does not occur in the FY{fy} 10-K.",
        "pe_window_start": None})

# ── the prints ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
NOTE = {
    "Q1 FY08": ("Three months", "non-GAAP diluted EPS, without restructuring and in-process research and development charges ($0.59 as reported)"),
    "Q2 FY08": (None, "diluted EPS as reported (the release lists no charge in either quarter)"),
    "Q3 FY08": ("Three months", "non-GAAP diluted EPS, without special, certain litigation and in-process research and development charges ($0.07 as "
                                "reported)"),
    "Q4 FY08": ("Three months", "non-GAAP diluted EPS, without restructuring and in-process research and development charges ($0.72 as reported)"),
    "Q1 FY09": ("Three months", "non-GAAP diluted EPS, without restructuring charges ($0.66 as reported)"),
    "Q2 FY09": ("Three months", "non-GAAP diluted EPS, without certain litigation and in-process research and development charges ($0.51 as reported)"),
    "Q3 FY09": ("Three months", "non-GAAP diluted EPS, without in-process research and development charges ($0.65 as reported)"),
    "Q4 FY09": ("Three months", "non-GAAP diluted EPS, without special, restructuring, certain litigation and in-process research and development charges and discrete tax "
                                "adjustments ($0.22 as reported)"),
    "Q1 FY10": ("Three months", "non-GAAP diluted EPS, without restructuring and certain litigation charges and the non-cash interest that a new "
                                "standard adds on convertible debt ($0.40 as reported); a quarter of 14 weeks against 13"),
    "Q2 FY10": ("Three months", "non-GAAP diluted EPS, without a litigation gain and the non-cash interest that a new standard adds on convertible "
                                "debt ($0.78 as reported)"),
}
quote(RP["Q1 FY10"], "This quarter contained 14 weeks, one more week than the first quarter of fiscal year 2009.")
QS = list(NOTE)
nxt = lambda q: f"Q{int(q[1]) % 4 + 1} FY{int(q[5:]) + (q[1] == '4'):02d}"
PRINTS = []
for q in QS:
    sid, acc = REL[q]
    p, L = RP[q], text(RP[q])[1]
    qn, fy = int(q[1]), 2000 + int(q[5:])
    ST = r"CONSOLIDATED STATEMENTS? OF EARNINGS"
    s, rs = row(p, r"Net sales", ST)
    if q == "Q4 FY08":                                      # this release splits the cost line: before restructuring charges, and those
        c1, r1 = row(p, r"Cost of products sold before restructuring charges", ST)
        c2, r2 = row(p, r"Restructuring charges", ST)
        c, rc = [a + b for a, b in zip(c1, c2)], f"{r1}; {r2}"
    else:
        c, rc = row(p, r"Cost of products sold", ST)
    comp, rcomp = row(p, r"COMPARABLE OPERATIONS ?(\(1\))?", r"^TOTAL")
    crdm, rcrdm = row(p, r"CARDIAC RHYTHM DISEASE MANAGEMENT", r"^REPORTED REVENUE|^\(\$ millions\)|REVENUE BY OPERATING SEGMENT")
    tot, rtot = row(p, r"TOTAL")
    assert len(comp) == len(crdm) == len(tot) == 10, (q, comp, crdm, tot)
    assert (tot[4 + qn], tot[qn - 1]) == (s[0], s[1]), (q, tot, s)
    sh, rsh = row(p, r"Diluted( weighted average shares outstanding)?", ST, r"(?i)weighted average shares outstanding")
    rep, rrep = row(p, r"Diluted( earnings per share)?", ST)
    if NOTE[q][0]:
        i = next(k for k, l in enumerate(L) if re.match(r"Diluted EPS, as reported", l))
        j = next(k for k in range(i, len(L)) if re.match(r"Non-GAAP diluted EPS", L[k]))
        assert re.search(r"Three months", " ".join(L[i - 6:i])), (q, L[i - 6:i])
        vals = [num(x) for x in re.findall(r"(?<![\d.(])\d+\.\d\d", L[j])[:2]]
        CHECK.setdefault(p, []).append(L[j])
        e, reps = vals, re.sub(r"\s+", " ", L[j])
    else:
        e, reps = rep[:2], rrep
    assert f"${rep[0]:.2f}" in NOTE[q][1] or e == rep[:2], (q, rep, NOTE[q])
    day, when = pub(acc)
    released = re.search(r"MINNEAPOLIS\s*[—–-]+\s*([A-Z][a-z]+\.? \d{1,2}, \d{4})", text(p)[0]).group(1)
    call = re.search(r"(?:at (\d(?::\d\d)? [ap]\.m\.) (?:E[SD]T|Eastern Time))", text(p)[0]).group(1)
    after = "after the close" in when
    pr = {"quarter": q, "fy": fy, "q": qn, "source": sid, "published": day, "release_time": when,
          "release": f"released {released} {'after the close' if after else 'before the open'} (webcast {call} ET)",
          "raw": {"rev_m": s[0], "rev_prior_m": s[1], "cost_m": c[0], "cost_prior_m": c[1], "comparable_m": comp[4 + qn], "crdm_m": crdm[4 + qn],
                  "crdm_prior_m": crdm[qn - 1], "eps_q": e[0], "eps_q_prior": e[1], "eps_reported": rep[0], "eps_reported_prior": rep[1],
                  "dil_sh_m": sh[0]},
          "rows": [rs, rc, rcomp, rcrdm, reps, rsh], "next_print": f"{nxt(q)} print", "note": NOTE[q][1]}
    if qn == 4:
        pt, rpt = row(p, r"Earnings before income taxes", ST)
        tx, rtx = row(p, r"Provision for income taxes", ST)
        ann = {2008: a08, 2009: a09}[fy]
        pr["fy_actual"] = {
            "fy": fy, "fy_label": F(fy), "eps_normalized": ann[0], "revenue_usd_b": round(s[2] / 1000, 4), "diluted_shares_m": sh[2],
            "gross_margin": margin(c[2], s[2]), "pretax_margin": round(pt[2] / s[2] * 100, 2),
            "pretax_margin_note": f"{F(fy)} earnings before income taxes on net sales, as reported (charges in)",
            "tax_rate": round(tx[2] / pt[2], 4), "tax_note": f"{F(fy)} provision on earnings before income taxes",
            "sales_growth": pct1(s[3], s[2]), "cc_growth": pct1(s[3], comp[9]),
            "normalization_note": f"{F(fy)} the {q} release's non-GAAP diluted EPS ${ann[0]:.2f}, without the charges it lists "
                                  f"(${rep[2]:.2f} as reported)", "rows": [rpt, rtx] + {2008: rows08, 2009: rows09}[fy]}
    PRINTS.append(pr)
for i, p in enumerate(PRINTS):
    r = p["raw"]
    m, m0 = margin(r["cost_m"], r["rev_m"]), margin(r["cost_prior_m"], r["rev_prior_m"])
    p.update(sales_b=round(r["rev_m"] / 1000, 4), sales_pct=pct1(r["rev_prior_m"], r["rev_m"]), cc_pct=pct1(r["rev_prior_m"], r["comparable_m"]),
             crdm_pct=pct1(r["crdm_prior_m"], r["crdm_m"]), gross_margin=m, gross_margin_bp=round((m - m0) * 100, 1), eps_q=r["eps_q"],
             eps_q_prior=r["eps_q_prior"], eps_pct=pct1(r["eps_q_prior"], r["eps_q"]), diluted_shares_m=r["dil_sh_m"])
    if i >= 4:                                             # each year-ago column is that quarter's own release
        o = PRINTS[i - 4]["raw"]
        for a, b in (("rev_prior_m", "rev_m"), ("cost_prior_m", "cost_m"), ("crdm_prior_m", "crdm_m"), ("eps_q_prior", "eps_q")):
            assert r[a] == o[b], (p["quarter"], a, r[a], o[b])
for q, fxm in (("Q1 FY08", 49), ("Q2 FY08", 73), ("Q3 FY08", 117), ("Q4 FY08", 160), ("Q1 FY09", 157), ("Q2 FY09", 65), ("Q3 FY09", -110),
               ("Q4 FY09", -211), ("Q1 FY10", -145), ("Q2 FY10", -16)):    # the currency effect each release states
    r = next(p for p in PRINTS if p["quarter"] == q)["raw"]
    assert abs(r["rev_m"] - r["comparable_m"] - fxm) <= 1, (q, r)
for q, y in (("Q4 FY08", 2008), ("Q4 FY09", 2009)):       # each Q4 release's year and the 10-K that follows it
    a = next(p for p in PRINTS if p["quarter"] == q)["fy_actual"]
    assert a["revenue_usd_b"] == round(I6[y][y]["sales"] / 1000, 4) and a["diluted_shares_m"] == SH[y][y], (q, a)

# ── the one guide in numbers: the Q2 FY10 release ────────────────────────────────────────────────────────────────────────────
p = RP["Q2 FY10"]
guides = [{
    "fy": 2010, "published": pub_of("MD26"), "source": "MD26", "doc": "Q2 FY10 release", "eps_guide": [3.17, 3.22],
    "eps_guide_note": "diluted EPS without unusual charges or gains and the non-cash interest that a new standard adds on convertible debt",
    "eps_quote": quote(p, "The company raised fiscal year 2010 EPS guidance to a range of $3.17 to $3.22, which compares to the previous guidance of $3.10 to $3.20."),
    "eps_basis_quote": quote(p, "As in the past, all earnings per share ranges exclude any unusual charges or gains that might occur during the fiscal year and the "
                                "impact of the non-cash charge to interest expense due to the change in accounting rules governing convertible debt"),
    "rev_guide_cc": [5, 8],
    "rev_quote": quote(p, "the 5 percent to 8 percent constant currency growth rate remains reasonable for the second half of fiscal year 2010"),
    "rev_period": "second half of FY10"}]

# ── dividends: each new quarterly rate from the first filing that states it as declared ──────────────────────────────────────
dividends = []
for sid, p, rate in (("MD27", QP["MD27"], 0.125), ("MD28", QP["MD28"], 0.188), ("MD25", RP["Q1 FY10"], 0.205)):
    v, r = row(p, r"Cash dividends declared per common share")
    assert v[0] == rate, (sid, v)
    dividends.append({"published": pub_of(sid), "source": sid, "quarterly": rate, "quote": r, "note": "the quarter's dividend, as printed"})

# ── rule T: the annual changes of fiscal 1998-2007 (the decade of the vintage public on 2008-01-04) ──────────────────────────
Y10 = range(1998, 2008)
FX = {1998: (2000, "-", r"net sales of $33.5 million, $11.7 million, and $119.7 million in fiscal years 2000, 1999 and 1998, respectively", 119.7),
      1999: (2001, "-", r"revenues of $149.2 million in 2001, $33.5 million in 2000, and $11.7 million in 1999", 11.7),
      2000: (2001, "-", r"revenues of $149.2 million in 2001, $33.5 million in 2000, and $11.7 million in 1999", 33.5),
      2001: (2002, "-", "Foreign exchange translation had an unfavorable impact on net sales of $149.2 million when compared to fiscal 2000", 149.2),
      2002: (2003, "-", "Foreign exchange translation had an unfavorable impact on net sales of $90.5 million when compared to fiscal year 2001.", 90.5),
      2003: (2004, "+", "Foreign currency translation had a favorable impact on net sales of $169.1 million when compared to fiscal year 2002.", 169.1),
      2004: (2005, "+", "Foreign currency translation had a favorable impact on net sales of $344.2 million when compared to the prior fiscal year.", 344.2),
      2005: (2005, "+", "Foreign currency translation had a favorable impact on net sales of $166.2 million when compared to the prior fiscal year.", 166.2),
      2006: ("Q4 FY06", "-", "On a constant currency basis, growth was 13 percent with a negative currency translation impact of $118 million.", 118.0),
      2007: (2007, "+", FXQ[2007][0], 166.0)}
STATED = {1998: 17.6, 1999: 24.0, 2000: 19.3, 2001: 13.7, 2006: 13.0}      # the growth the filings state in their own words, a check
quote(D[2000], "increased 19.3% compared to increases of 24.0% in fiscal 1999 and 17.6% in fiscal 1998")
CRM = {1998: (1999, r"Cardiac rhythm management"), 1999: (2000, r"Cardiac Rhythm Management"), 2000: (2001, r"Cardiac Rhythm Management"),
       2001: (2002, r"Cardiac Rhythm Management"), 2002: (2003, r"Cardiac Rhythm Management"), 2003: (2004, r"Cardiac Rhythm Management"),
       2004: (2005, r"Cardiac Rhythm Management"), 2005: (2006, r"Cardiac Rhythm Disease Management"),
       2006: (2007, r"Cardiac Rhythm Disease Management"), 2007: (2007, r"Cardiac Rhythm Disease Management")}
q98 = quote(D[1998], "earnings per share would have been $1.25 (diluted), representing an increase of 14.7%")
q97 = quote(D[1998], "compared to $530.0 million and $1.09, respectively, for fiscal 1997")
T = {k: {"raw": {}, "values": {}} for k in ("cc", "eps", "sales", "gross_margin", "crdm")}


def put(k, y, raw, val):
    T[k]["raw"][str(y)], T[k]["values"][str(y)] = raw, val


for y in Y10:
    f = max(k for k in I6 if k <= 2007 and y in I6[k] and y - 1 in I6[k])
    a0, a1 = I6[f][y - 1], I6[f][y]
    put("sales", y, {"net_sales_m": [a0["sales"], a1["sales"]], "source": SID[f]}, pct2(a0["sales"], a1["sales"]))
    m = [margin(x["cost"], x["sales"]) for x in (a0, a1)]
    put("gross_margin", y, {"margin_pct": m, "cost_m": [a0["cost"], a1["cost"]], "net_sales_m": [a0["sales"], a1["sales"]], "source": SID[f]},
        round((m[1] - m[0]) * 100 + 0.0, 1))
    fk, sg, qt, usd = FX[y]
    quote(D[fk] if isinstance(fk, int) else RP[fk], qt)
    fx = usd if sg == "+" else -usd
    val = pct2(a0["sales"], a1["sales"] - fx)
    assert y not in STATED or abs(val - STATED[y]) < 0.65, (y, val)
    put("cc", y, {"net_sales_m": [a0["sales"], a1["sales"]], "fx_m": fx, "sources": [SID[f], SID[fk] if isinstance(fk, int) else REL[fk][0]],
                  "quote": qt}, val)
    ck, lab = CRM[y]
    v, r = row(D[ck], lab, None if ck < 2002 else r"(?i)segment", n=3, pct=False)
    k = ck - y
    put("crdm", y, {"net_sales_m": [v[k + 1], v[k]], "source": SID[ck]}, pct2(v[k + 1], v[k]))
    if y == 1998:
        put("eps", y, {"eps": [1.09, 1.25], "sources": [SID[1998], SID[1998]], "quote": f"{q97} ... {q98}"}, pct2(1.09, 1.25))
    else:
        put("eps", y, {"eps": [E[y - 1][0], E[y][0]], "sources": [E[y - 1][2], E[y][2]]}, pct2(E[y - 1][0], E[y][0]))


def thresholds(vals, unit):
    v = sorted(vals.values())
    med = (v[4] + v[5]) / 2
    assert len(v) == 10
    r = lambda x: math.floor(x / unit + 0.5) * unit
    return dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(v[0] - (med - v[0])), r(v[0]), r(med), r(v[-1]))))


TN = {"cc": "net sales growth without the currency effect in dollars the filing states; acquisitions and poolings in, as published",
      "eps": "between consecutive years of the FY2007 vintage (the company's figures without charges); fiscal 1998 from the FY1998 10-K, both years on its own "
             "share basis and scope",
      "sales": "net sales, each change from the latest 10-K that tabulates both years",
      "gross_margin": "net sales less cost of products sold, on net sales, each change from the latest 10-K that tabulates both years",
      "crdm": "Cardiac Rhythm (Disease) Management net sales as reported, each change from the latest 10-K read that prints both years; "
              "Physio-Control inside to fiscal 2005 and outside from fiscal 2006, each change on one basis"}
for k in T:
    unit = 10 if k == "gross_margin" else 1
    T[k] = {"unit": unit, "lower_is_better": False, **T[k], "thresholds": thresholds(T[k]["values"], unit), "note": TN[k]}
rule_t = {"_doc": "Rule T over the annual changes of fiscal 1998-2007 (the decade of the FY2007 vintage, public on 2008-01-04): XBULL the best "
                  "year, BULL the median, BASE the worst, BEAR one median-to-worst step beyond the worst; whole percent and 10 bp. "
                  "retro/build_mdt.py re-derives every value.", **T}

facts = {"_doc": "Medtronic, Inc. (NYSE: MDT, CIK 64670): dated facts for the 2008-2009 retrospective, generated by retro/generators/mdt/gen_mdt.py from the "
                 "company's own filings; every value carries its source and the source's publication date (EDGAR acceptance time). Read by "
                 "retro/build_mdt.py.",
         "ticker": "MDT", "sources": SOURCES, "splits": splits, "listings": listings, "company_names": [], "history_vintages": VINT,
         "prints": PRINTS, "guides": guides, "dividends": dividends, "events": [], "rule_t": rule_t}
new = json.dumps(facts, indent=1, ensure_ascii=False) + "\n"
out = os.path.join(REPO, "retro", "facts", "MDT.json")
if A.check:
    same = open(out, encoding="utf-8").read() == new
    print("fact sheet regenerates byte for byte" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(out, "w", encoding="utf-8") as fh:
    fh.write(new)
with open(os.path.join(SP, "checklist_mdt.json"), "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{out}: {len(SOURCES)} sources, {len(VINT)} vintages, {len(PRINTS)} prints; checklist {sum(map(len, CHECK.values()))} strings")
for k in T:
    print(k, T[k]["values"], T[k]["thresholds"])
for p in PRINTS:
    print({k: p[k] for k in ("quarter", "published", "sales_pct", "cc_pct", "crdm_pct", "gross_margin", "gross_margin_bp", "eps_q", "eps_pct", "release")})
