#!/usr/bin/env python3
"""Generate retro/facts/CVS.json (2008-2009) from CVS's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual reports of FY1997 to FY2000: from a typed snippet
asserted in the filing, whitespace, '$' and dot leaders flattened); every rate, margin, change and rule-T value is computed, never typed;
every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py).
Only filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 64803 <dir>
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 1997-01-01 --to 2009-12-31 --forms 10-K 10-K405 10-K/A 10-K405/A
    python3 retro/tools/edgar.py fetch 64803 <dir> --from 2006-08-01 --to 2009-12-31 --forms 10-Q 8-K 8-K/A

    python3 -I retro/generators/cvs/gen_cvs.py --filings <dir> [--out retro/facts/CVS.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cvs.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "CVS.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 64803
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("CVS")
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
OLD, NAME = "CVS Corporation", "CVS Caremark Corporation"
F97 = src("CV1", "0001047469-98-012979", f"{OLD} FY1997 10-K405, Exhibit 13 (annual report)", "rule T: year-end 1996 and 1997 inventories and that report's own net sales")
F98 = src("CV2", "0000912057-99-006590", f"{OLD} FY1998 10-K/A (restated financial statements)", "rule T: 1997 same-store sales; year-end 1997 and 1998 inventories; the comparable 1996 and 1997 "
          "margins")
F99 = src("CV3", "0000950135-00-001935", f"{OLD} FY1999 10-K", "1997 EPS before nonrecurring items and diluted shares; rule T: year-end 1998 and 1999 inventories; 1998 and 1999 quarterly closing prices")
F00 = src("CV4", "0000912057-01-007764", f"{OLD} FY2000 10-K, with Exhibit 13 (annual report)", "1998 EPS before nonrecurring items and diluted shares; rule T: 1997 against 1996, 1998 same-store sales; "
          "year-end 1999 and 2000 inventories")
F01 = src("CV5", "0001104659-02-000809", f"{OLD} FY2001 10-K405, with Exhibit 13 (annual report)", "1997 net sales; 1999 diluted shares; rule T: 1998 against 1997, 1999 same-store sales, 1999 and 2000 net sales "
          "growth without the 53rd week; year-end 2000 and 2001 inventories")
F02 = src("CV6", "0001104659-03-004471", f"{OLD} FY2002 10-K, with Exhibit 13 (annual report)", "1998 net sales; 2000 EPS before nonrecurring items; rule T: 1999 against 1998, 2000 same-store sales; "
          "year-end 2001 and 2002 inventories")
F03 = src("CV7", "0001193125-04-040575", f"{OLD} FY2003 10-K, with Exhibit 13 (annual report)", "1999 net sales and EPS; 2001 EPS before nonrecurring items; rule T: 2000 against 1999, 2001 same-store sales, 2003 "
          "net sales growth without the 53rd week; year-end 2002 and 2003 inventories")
F04 = src("CV8", "0001193125-05-052880", f"{OLD} FY2004 10-K, with Exhibit 13 (annual report)", "2000 net sales; rule T: 2001 against 2000, 2002 same-store sales; year-end 2003 and 2004 inventories")
F05 = src("CV9", "0001193125-06-053756", f"{OLD} FY2005 10-K, with Exhibit 13 (annual report)", "2001 net sales; the two-for-one stock split of June 2005; rule T: 2002 against 2001, 2003 same-store sales; "
          "year-end 2004 and 2005 inventories")
F06 = src("CV10", "0001104659-07-014431", f"{OLD} FY2006 10-K, with Exhibit 13 (annual report)", "history vintage FY2006 (2002-2006); rule T: 2003-2006; the 'why'")
F07 = src("CV11", "0001193125-08-040019", f"{NAME} FY2007 10-K, with Exhibit 13 (annual report)", "history vintage FY2007 (2003-2007); the 'why'")
F08 = src("CV12", "0001193125-09-041089", f"{NAME} FY2008 10-K, with Exhibit 13 (annual report)", "history vintage FY2008 (2004-2008); the dividend of January 2009; the 'why'")
ACC = {F97: "0001047469-98-012979", F98: "0000912057-99-006590", F99: "0000950135-00-001935", F00: "0000912057-01-007764", F01: "0001104659-02-000809", F02: "0001104659-03-004471",
       F03: "0001193125-04-040575", F04: "0001193125-05-052880", F05: "0001193125-06-053756", F06: "0001104659-07-014431", F07: "0001193125-08-040019", F08: "0001193125-09-041089"}
YR = {F97: 1997, F98: 1998, F99: 1999, F00: 2000, F01: 2001, F02: 2002, F03: 2003, F04: 2004, F05: 2005, F06: 2006, F07: 2007, F08: 2008}
# P: the annual report (statements, balance sheet, discussion); K: the 10-K's own document (selected data, prices)
P = {F97: path(ACC[F97], "EX-13__9"), F98: path(ACC[F98], "10-K_A__1"), F99: path(ACC[F99], "10-K__1"), F00: path(ACC[F00], "EX-13.__*.txt")}
K = {F99: P[F99], F00: path(ACC[F00], "10-K__*10-k.txt")}
for s in (F01, F02, F03, F04, F05, F06, F07, F08):
    P[s], K[s] = path(ACC[s], "EX-13__*.rows.txt"), path(ACC[s], "10-K*.rows.txt")
ORDER = [F99, F00, F01, F02, F03, F04, F05, F06, F07, F08]
seq = lambda last, n: [str(last - k) for k in range(n)]

# ── the five-year selected data: net revenues ('net sales' to FY2005), gross profit, operating profit, and EPS on the split basis ──
TAB, INV = {}, {}
TAB[F00] = {"rev": dict(zip(seq(2000, 5), S(K[F00], "Net sales $ 20,087.5 $ 18,098.3 $ 15,273.6 $ 13,749.6 $ 11,831.6"))),
            "gp": dict(zip(seq(2000, 5), S(K[F00], "Gross margin(1) 5,361.7 4,861.4 4,129.2 3,718.3 3,300.9")[-5:])),
            "op": dict(zip(seq(2000, 5), S(K[F00], "Operating profit(2) 1,322.7 1,135.5 751.9 281.7 591.9")[-5:]))}
TAB[F99] = {"rev": dict(zip(seq(1999, 5), S(K[F99], "Net sales $ 18,098.3 $ 15,273.6 $ 13,749.6 $ 11,831.6 $ 10,513.1")))}
DATA = r"^Statement of operations data:"
for s in (F01, F02, F03, F04, F05, F06, F07, F08):
    y5 = seq(YR[s], 5)
    g = lambda lab, **kw: dict(zip(y5, row(K[s], lab, 5, after=DATA, **kw)))
    TAB[s] = {"rev": g(r"Net (sales|revenues)"), "gp": g(r"Gross (margin|profit)(\(1\))?"), "op": g(r"Operating profit(\(\d\))?")}
    if s in (F03, F05, F06, F07):
        TAB[s]["eps"] = g("Diluted")
TAB[F08]["eps"] = dict(zip(seq(2008, 5), row(K[F08], "Earnings from continuing operations", 5, after=r"^Diluted earnings per common share:")))
for s, snip in ((F97, "Inventories 2,709.5 2,328.2"), (F98, "Inventories 3,190.2 2,882.4"), (F99, "Inventories 3,445.5 3,190.2"), (F00, "Inventories 3,557.6 3,445.5")):
    INV[s] = dict(zip(seq(YR[s], 2), S(P[s], snip)))
for s in (F01, F02, F03, F04, F05, F06):
    INV[s] = dict(zip(seq(YR[s], 2), row(P[s], "Inventories", 2, after=r"^Cash and cash equivalents \|")))
r97 = S(P[F97], "Net sales $12,738.2 $10,944.8 $ 9,763.4")

# ── the company's own 'comparable' figures: the nonrecurring items it removes from gross profit and operating profit, $ millions ──
EXG = {1997: 75.0, 1998: 10.0, 2001: 5.7}
EXO = {1996: 12.8, 1997: 75.0 + 422.4, 1998: 10.0 + 178.6, 2000: -19.2, 2001: 5.7 + 343.3, 2004: 65.9, 2006: -40.2}
quote(P[F98], "our comparable operating profit increased $161.4 million (or 20.7%) to $940.5 million in 1998. This compares to $779.1 million in 1997 and $604.7 million in 1996.")
quote(P[F98], "our comparable gross margin as a percentage of net sales was 27.1% in 1998, 27.6% in 1997 and 27.9% in 1996.")
quote(P[F02], "Excluding the above nonrecurring items, operating profit as a percentage of net sales was 5.0% in 2002, 5.0% in 2001, and 6.5% in 2000.")
quote(P[F02], "This compares to $1,119.6 million in 2001 and $1,303.5 million in 2000.")
quote(P[F06], "excluding the SAB 108 Adjustments, which results in comparable 2006 total operating expenses as a percentage of net revenues of 21.8%.")
quote(P[F06], "excluding the Lease Adjustment, which results in comparable 2004 total operating expenses as a percentage of net revenues of 21.3%.")
quote(P[F06], "we recorded a $65.9 million non-cash pre-tax adjustment to total operating expenses")
quote(P[F06], "we recorded adjustments, which collectively reduced total operating expenses by $40.2 million")
quote(K[F03], "$5.7 million ($3.6 million after-tax) related to the markdown of certain inventory contained in the stores closing as part of the strategic restructuring")
for y, v, s in ((1996, 604.7, F00), (1997, 779.1, F00), (1998, 940.5, F00), (2000, 1303.5, F02), (2001, 1119.6, F02)):
    assert abs(TAB[s]["op"][str(y)] + EXO[y] - v) < 0.051, (y, TAB[s]["op"][str(y)], EXO[y], v)
for y, v, s in ((1996, 27.9, F00), (1997, 27.6, F00), (1998, 27.1, F00)):
    assert abs((TAB[s]["gp"][str(y)] + EXG.get(y, 0)) / TAB[s]["rev"][str(y)] * 100 - v) < 0.051, y

# ── same-store sales, each year's figure from the latest 10-K published by 2008-01-04 that prints it ──
COMPS = {}
quote(P[F98], "Same store sales, consisting of sales from stores that have been open for more than one year, rose 10.8% in 1998, 9.7% in 1997 and 8.9% in 1996.")
quote(P[F00], "Same store sales, consisting of sales from stores that have been open for more than one year, rose 10.9% in 2000, 12.5% in 1999 and 10.8% in 1998.")


def samestore(p, n):
    """the 'Total' row under the 'Same store sales increase' header"""
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[2]]
    i = next(i for i, x in enumerate(lines) if re.match(r"Same[ -]store (sales|revenue) increase", x))
    assert lines[i + 1].startswith("Total |"), lines[i:i + 3]
    v = [float(x.strip("()%")) * (-1 if x.startswith("(") else 1) for x in re.findall(r"\(?[\d.]+%?\)?%", lines[i + 1])]
    assert len(v) == n, (p, lines[i + 1])
    CHECK.setdefault(p, []).append(lines[i + 1])
    LAST_ROW.append("Same store sales: " + lines[i + 1])
    return v


r99 = quote(P[F99], "rose 12.5% in 1999, 10.8% in 1998 and 9.7% in 1997") if "rose 12.5% in 1999, 10.8% in 1998 and 9.7% in 1997" in text(P[F99])[0] else None
COMPS["1997"], COMPS["1998"] = (9.7, F99 if r99 else F98), (10.8, F00)
SAME = {s: dict(zip(seq(YR[s], 3), samestore(P[s], 3))) for s in (F01, F02, F03, F04, F05, F06, F07, F08)}
for y in range(1999, 2007):
    s = [s for s in (F01, F02, F03, F04, F05, F06) if str(y) in SAME[s]][-1]
    COMPS[str(y)] = (SAME[s][str(y)], s)

# ── growth without the 53rd week, the company's own figure (1999 and 2003 had 53 weeks) ──
W52 = {1999: (16.0, F01), 2000: (13.4, F01), 2003: (7.8, F03)}
quote(P[F01], "Excluding the 53rd week in 1999, comparable net sales increased 13.4% in 2000 and 16.0% in 1999.")
quote(P[F03], "net sales on a comparable 52-week basis, increased 7.8% in 2003 when compared to 2002.")

# ── rule T over fiscal 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# that reports both years ──
RT = {"_doc": "Rule T values behind the engine's signal thresholds (retro/README.md, 'CVS'): fiscal 1997-2006, the decade of the FY2006 10-K, the vintage public on 2008-01-04. "
              "Each year-on-year change comes from the latest 10-K published by then that reports both years: net revenues, gross profit and operating profit from the five-year selected "
              "data, inventories from the balance sheets. Margins are on the company's own comparable basis: the nonrecurring items it removes itself are added back ('excluded_m'). "
              "1999, 2000 and 2003 take the company's growth without the 53rd week; 2004 stays as reported, no filing gives its rate without it. Acquisitions stay in, as published: "
              "the drugstores bought in 2004 and 2006.",
      "comps": {"unit": 1, "lower_is_better": False, "values": {y: v for y, (v, _) in COMPS.items()}, "raw": {y: {"source": s} for y, (_, s) in COMPS.items()}},
      "gross_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}, "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "inventory_gap": {"unit": 1, "lower_is_better": True, "values": {}, "raw": {}}, "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}
r2 = lambda x: round(x + 1e-12, 2) + 0.0
UP06 = [F00, F01, F02, F03, F04, F05, F06]
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    s = [s for s in UP06 if a in TAB[s]["rev"] and b in TAB[s]["rev"]][-1]
    t = TAB[s]
    RT["revenue"]["raw"][b] = {"source": s, "net_revenues_m": [t["rev"][a], t["rev"][b]]}
    g = r2((t["rev"][b] / t["rev"][a] - 1) * 100)
    w = {}
    if y in W52:
        w = {"company_52_week_pct": W52[y][0], "company_source": W52[y][1]}
        RT["revenue"]["raw"][b].update(reported_pct=g, **w)
        g = W52[y][0]
    RT["revenue"]["values"][b] = g
    for k, lab, ex in (("gp", "gross_margin", EXG), ("op", "op_margin", EXO)):
        x = [round(ex.get(y - 1, 0.0), 1), round(ex.get(y, 0.0), 1)]
        RT[lab]["raw"][b] = {"source": s, "profit_m": [t[k][a], t[k][b]], "excluded_m": x, "net_revenues_m": [t["rev"][a], t["rev"][b]]}
        RT[lab]["values"][b] = r2(((t[k][b] + x[1]) / t["rev"][b] - (t[k][a] + x[0]) / t["rev"][a]) * 1e4)
    s2 = [s for s in [F97, F98, F99] + UP06 if a in INV[s] and b in INV[s]][-1]
    x, y0 = (r97[0], r97[1]) if s2 == F97 else (t["rev"][b], t["rev"][a])     # 1997: that report's own net sales, before the Arbor pooling
    ig = (INV[s2][b] / INV[s2][a] - 1) * 100
    rg = W52[y][0] if y in W52 else (x / y0 - 1) * 100
    RT["inventory_gap"]["raw"][b] = {"source": s2, "inventory_m": [INV[s2][a], INV[s2][b]], "net_revenues_m": [y0, x], **w}
    RT["inventory_gap"]["values"][b] = r2(ig - rg)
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

# ── history vintages: each year from the latest filing that reports it ───────────────────────────────────────────────────────
# the company's own comparable EPS where it publishes one (year: figure, filing); GAAP elsewhere
SPLIT = "2005-06-07"
CE = {F99: {1997: 1.05}, F00: {1998: 1.26}, F02: {2000: 1.80}, F03: {2001: 1.56}, F06: {2004: 1.08, 2005: 1.39, 2006: 1.56}, F07: {2005: 1.39, 2006: 1.56}, F08: {2006: 1.56}}
quote(P[F99], "This compares to $510.1 million (or $1.26 per diluted share) in 1998 and $419.2 million (or $1.05 per diluted share) in 1997.")
quote(P[F00], "This compares to $635.1 million (or $1.55 per diluted share) in 1999 and $510.1 million (or $1.26 per diluted share) in 1998.")
quote(P[F02], "This compares to $641.6 million (or $1.56 per diluted share) in 2001 and $734.5 million (or $1.80 per diluted share) in 2000.")
quote(P[F03], "uses $641.6 million (or $1.56 per diluted share) for comparable net earnings results in 2001.")
quote(P[F06], "uses $1.3 billion (or $1.56 per diluted share) for comparable net earnings in 2006")
quote(P[F06], "uses $1.2 billion (or $1.39 per diluted share) for comparable net earnings in 2005")
quote(P[F06], "uses $899.3 million (or $1.08 per diluted share) for its internal comparisons in 2004")
quote(P[F07], "we consider $1.3 billion (or $1.56 per diluted share) to be our comparable net earnings in 2006")
quote(P[F07], "we consider $1.2 billion (or $1.39 per diluted share) to be our comparable net earnings in 2005")
quote(P[F08], "we consider $1.3 billion (or $1.56 per diluted share) to be our comparable net earnings in 2006.")
GAAP = {1997: (0.19, F01), 1998: (0.95, F02), 2000: (1.83, F04), 2001: (1.00, F04)}
quote(K[F01], "Diluted | 1.00 | 1.83 | 1.55 | 0.95 | 0.19")
quote(K[F02], "Diluted | 1.75 | 1.00 | 1.83 | 1.55 | 0.95")
quote(K[F04], "Diluted | 2.20 | 2.06 | 1.75 | 1.00 | 1.83")
S(P[F99], "Weighted average common shares, diluted 408.9 405.2 385.1")
S(P[F00], "Weighted average common shares, diluted 408.0 408.9 405.2")
sh01 = row(P[F01], "Weighted average common shares, diluted", 3)
assert sh01 == [408.3, 408.0, 408.9]
SH = {1997: (385.1, F99), 1998: (405.2, F00), 1999: (408.9, F01)}


def norm(last):
    t = ("diluted EPS from continuing operations, each year from the latest 10-K that reports it, at the company's own comparable figure where it publishes one: "
         + ("$1.05 for 1997 (reported $0.19), " if last == 2006 else "") + ("$1.26 for 1998 (reported $0.95), " if last <= 2007 else "")
         + "$1.80 for 2000 (reported $1.83), $1.56 for 2001 (reported $1.00), these before the 2005 split; $1.08 for 2004 (reported $1.10), $1.39 for 2005 (reported $1.45), "
         "$1.56 for 2006 (reported $1.60)")
    return t + ("" if last == 2006 else "; 2007 as reported: the company estimates merger and integration costs at about $0.05 but publishes no EPS without them alone") + "; no year is excluded"


def hist(last):
    order = [s for s in ORDER if YR[s] <= last]
    o = {k: {} for k in ("eps_gaap", "eps_normalized", "eps_sources", "eps_published", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources", "shares_published")}
    day = lambda s: SOURCES[s]["published"]
    for y in range(last - 9, last + 1):
        k = str(y)
        rep = [s for s in order if k in TAB.get(s, {}).get("eps", {})]
        cmp_ = [s for s in order if y in CE.get(s, {})]
        if cmp_:
            o["eps_normalized"][k], s = CE[cmp_[-1]][y], cmp_[-1]
        else:
            o["eps_normalized"][k], s = TAB[rep[-1]]["eps"][k], rep[-1]
        o["eps_gaap"][k] = GAAP[y][0] if y in GAAP else TAB[rep[-1]]["eps"][k]
        o["eps_sources"][k] = s
        if day(s) < SPLIT:                        # a figure printed before the split of June 2005: the builder divides it
            o["eps_published"][k] = day(s)
        s = [s for s in order if k in TAB.get(s, {}).get("rev", {})][-1]
        o["revenue_usd_b"][k], o["revenue_sources"][k] = round(TAB[s]["rev"][k] / 1000, 4), s
    k = str(last - 9)
    o["diluted_shares_m"][k], o["shares_sources"][k] = SH[last - 9]
    o["shares_published"][k] = day(SH[last - 9][1])
    return o


ENDS = {F06: {"2004": "2005-01-01", "2005": "2005-12-31", "2006": "2006-12-30"}, F07: {"2005": "2005-12-31", "2006": "2006-12-30", "2007": "2007-12-29"}, F08: {"2008": "2008-12-31"}}
END99 = {"1997": "1997-12-27", "1998": "1998-12-26", "1999": "2000-01-01"}
quote(P[F99], "which ended on December 26, 1998 and December 27, 1997")
quote(P[F01], "Fiscal 1999, which ended on January 1, 2000, included 53 weeks.")
RULE = "The Company’s fiscal year is a 52 or 53 week period ending on the Saturday closest to December 31."


def vint(sid, whyq, stores, capital, repo, repo_sid, seg, op_note, division):
    p, last = P[sid], YR[sid]
    y, y0, fl = str(last), str(last - 1), f"FY{last % 100:02d}"
    k10 = f"FY{last} 10-K"
    o = hist(last)
    lines = text(p)[2]
    x = [re.sub(r"\s+", " ", z).strip() for z in lines if re.match(r"Weighted average (diluted common shares outstanding|common shares, diluted) \|", re.sub(r"\s+", " ", z).strip())]
    if not x:                                     # the statement of operations names basic and diluted shares by section
        i = next(i for i, z in enumerate(lines) if re.match(r"Diluted earnings per common share", z) and i > 100)
        x = [re.sub(r"\s+", " ", z).strip() for z in lines[i:i + 12] if z.startswith("Weighted average")]
    CHECK.setdefault(p, []).append(x[0])
    sh = num([c.strip() for c in x[0].split("|")[1:]][0])
    o["diluted_shares_m"][y], o["shares_sources"][y] = sh, sid
    ebt = row(p, r"Earnings (from continuing operations )?before income tax provision", 3)[0]
    tax = row(p, r"Income tax provision", 3)[0]
    ni = row(p, r"Interest expense, net", 3)[0]
    t = TAB[sid]
    ex = {2006: -40.2}.get(last, 0.0)
    assert abs(t["op"][y] - ni - ebt) < 0.15, sid
    cf = row(p, "Net cash provided by operating activities", 3)[0]
    cx = -row(p, "Additions to property and equipment", 3)[0]
    ca = row(p, "Cash and cash equivalents", 2)[0]
    quote(p, stores[1])
    if sid != F08:
        quote(p, RULE)
        for k, d in ENDS[sid].items():
            z = f"{dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}"
            quote(p, f"iscal {k}, which ended on {z}")
    else:
        quote(p, "approved a change in the Company’s fiscal year end from the Saturday nearest December 31 of each year to December 31 of each year")
    i = next(i for i, z in enumerate(lines) if re.sub(r"\s+", " ", z).strip() == seg)
    CHECK[p].append(seg)
    a = [num(c.strip()) for c in seg.split("|")[1:]]
    pr = next(re.sub(r"\s+", " ", z).strip() for z in lines[i + 1:] if re.match(r"Net revenues \|", z))     # the year before, the next such row
    CHECK[p].append(pr)
    b = [num(c.strip()) for c in pr.split("|")[1:]]
    assert abs(a[0] + a[1] + a[2] - a[3]) < 0.15 and abs(a[3] - t["rev"][y]) < 0.15 and abs(b[3] - t["rev"][y0]) < 0.15, (seg, pr)
    ph = 0 if sid == F08 else 1                    # the FY2008 10-K names the pharmacy services segment first
    quote(K[sid], "generally not seasonal in nature")
    whytxt = "; ".join(f"'{quote(K[sid], s)}'" for s in whyq)
    return {"published": SOURCES[sid]["published"], "sources": list(dict.fromkeys([sid] + [s for s in reversed(ORDER) if s in {*o["eps_sources"].values(), *o["revenue_sources"].values(),
                                                                                                         *o["shares_sources"].values()}])),
            "company": OLD if last == 2006 else NAME, "exchange": "NYSE", "fy_label": fl,
            "why": f"CVS: {whytxt} (the {k10}'s own words): drugstores {'with a pharmacy benefit manager' if last == 2006 else 'and a pharmacy benefit manager'}, whose sales are mostly "
                   "prescriptions paid by third parties and, by its own account, 'generally not seasonal in nature'; the pressure is on reimbursement; no disruption theme is live for it",
            "fiscal_year_ends": {**(END99 if sid != F08 else {"1999": "2000-01-01"}), **ENDS[sid]}, **o, "normalization": norm(last), "pe_window_start": None, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round((t["op"][y] + ex) / t["rev"][y] * 100, 2), "prev_fy_op_margin_note": f"{fl} operating profit {op_note.format(op=t['op'][y])} / net revenues ${t['rev'][y]:,.1f}M ({k10})",
            "prev_fy_gross_margin": round(t["gp"][y] / t["rev"][y] * 100, 2), "prev_fy_sales_growth": pct1(t["rev"][y0], t["rev"][y]), "prev_fy_comps": SAME[sid][y],
            "prev_fy_stores": stores[0], "tax_rate": round(tax / ebt, 4), "tax_note": f"{fl} effective rate: provision ${tax:,.1f}M / pre-tax earnings ${ebt:,.1f}M ({k10})",
            "net_interest_b": round(ni / 1000, 4), "net_interest_note": f"{fl} interest expense, net ({k10})",
            "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl, "fcf_note": f"net cash provided by operating activities ${cf:,.1f}M less additions to property and equipment ${cx:,.1f}M, "
                                                                             "before sale-leaseback proceeds",
            "cash_b": round(ca / 1000, 3), "cash_return_text": capital, "capital_quote": quote(P[repo_sid], repo), "business_line": division,
            "groups": [["Retail pharmacy", round(a[1 - ph] / 1000, 4), pct1(b[1 - ph], a[1 - ph])], ["Pharmacy services", round(a[ph] / 1000, 4), pct1(b[ph], a[ph])]],
            "groups_basis": f"{fl} segment net revenues before intersegment eliminations ({k10})"}


COMP = "The retail drugstore business is highly competitive."
BL = "CVS/pharmacy drugstores and the Caremark pharmacy benefit management business"
V = [vint(F06, ["CVS Corporation (“CVS” or the “Company”) is a leader in the retail drugstore industry in the United States with net revenues of $43.8 billion in 2006.", COMP],
          ("6,202 stores", "Total stores (end of year) | 6,202 | 5,471 | 5,375"), "no share repurchase in the FY06 cash flow statement", "Dividends paid | (140.9) | (131.6) | (119.8)", F06,
          "Net revenues | 40,285.6 | 3,683.7 | (155.5) | 43,813.8", "${op:,.1f}M less the $40.2M the company removes as the SAB 108 adjustments", BL),
     vint(F07, ["is the largest provider of prescriptions and related healthcare services in the United States", COMP],
          ("6,245 drugstores", "our retail pharmacy business included 6,245 retail drugstores"), "$5.4 billion of shares repurchased in 2007 under the $5.0 billion program of May 2007 and a tender offer",
          "Repurchase of common stock | (5,370.4) | — | —", F07, "Net revenues | 45,086.5 | 34,938.4 | (3,695.4) | 76,329.5", "${op:,.1f}M", BL),
     vint(F08, ["is the largest provider of prescriptions and related health care services in the United States", COMP],
          ("6,923 drugstores", "our retail pharmacy business included 6,923 retail drugstores"), "$23 million of shares repurchased in 2008; the $2.0 billion program of May 2008 delayed for the Longs acquisition",
          "Repurchase of common stock | (23.0) | (5,370.4) | —", F08, "Net revenues | 43,769.2 | 48,989.9 | (5,287.2) | 87,471.9", "${op:,.1f}M",
          "CVS/pharmacy and Longs drugstores and the Caremark pharmacy benefit management business")]
quote(P[F07], "On May 9, 2007, our Board of Directors authorized a share repurchase program for up to $5.0 billion of our outstanding common stock.")

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the same release shows it;
# the year-ago inventory from the release of a year earlier (a release's balance sheet compares with the year's start) ──
PR = []
NEXT = {1: "Q2 FY{f} print (around the start of August)", 2: "Q3 FY{f} print (around the start of November)", 3: "Q4 FY{f} print (late January to February)", 4: "Q1 FY{g} print (around the start of May)"}
MON = "January February March April May June July August September October November December".split()


def first(p, label, after=None, nth=0):
    """the figures of the row; the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    x = [re.sub(r"\s+", " ", z).strip() for z in lines[i0:] if "|" in z and re.fullmatch(label, z.split("|")[0].strip())][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]


REL = {}
for sid, acc, q, fy in (("CV13", "0001193125-06-160179", 2, 2006), ("CV14", "0001193125-06-220642", 3, 2006), ("CV15", "0001193125-07-105260", 1, 2007)):
    nm = OLD if fy == 2006 else "CVS/Caremark Corporation"
    src(sid, acc, f"{nm} Q{q} FY{fy % 100:02d} results (8-K exhibit 99.1)", f"the Q{q} FY{fy % 100:02d} quarter-end inventory, the year-ago base of Q{q} FY{(fy + 1) % 100:02d}")
    p = path(acc, "EX-99.1__*.rows.txt")
    REL[f"Q{q} FY{fy % 100:02d}"] = (first(p, "Inventories")[0], sid)


def prt(sid, acc, q, fy, end, capital, capital_quotes, notes=None, quotes=()):
    p = path(acc, "EX-99.1__*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99.1)", f"{quarter}: net revenues, gross profit, operating profit, same-store sales, inventories, diluted EPS from continuing operations, "
        "the dividend" + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    ops = r"^(Condensed )?Consolidated (Condensed )?Statements of Operations"
    rv, cg, gp, op = (first(p, x, after=ops) for x in ("Net revenues", "Cost of revenues", "Gross profit", "Operating profit"))
    assert all(abs(rv[i] - cg[i] - gp[i]) < 0.15 for i in (0, 1)), quarter
    dil = r"^Diluted earnings per common share"
    e = first(p, r"(Net earnings|(Earnings|Income) from continuing operations)", after=dil)
    sh, dv = first(p, "Weighted average diluted common shares outstanding", after=dil), first(p, "Dividends declared per common share", after=dil)
    iv, ca = first(p, "Inventories"), first(p, "Cash and cash equivalents")
    if q == 4:
        ip0, isrc = iv[1], sid
    else:
        ip0, isrc = REL[f"Q{q} FY{(fy - 1) % 100:02d}"]
    REL[quarter] = (iv[0], sid)
    comps = samestore(p, 2 if q == 1 else 4)
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(p)[2]]
    # the segment reconciliation: the first row whose cells add up to the quarter's net revenues, and the next (the year-ago quarter)
    seg = [x for x in lines if re.match(r"Net revenues \|", x)]
    val = lambda x: [num(c.strip()) for c in x.split("|")[1:]]
    k = next(k for k, x in enumerate(seg) if len(val(x)) in (4, 5) and abs(sum(val(x)[:-1]) - rv[0]) < 0.15 and abs(val(x)[-1] - rv[0]) < 0.15)
    a, b = val(seg[k]), val(seg[k + 1])
    assert abs(b[-1] - rv[1]) < 0.15, (quarter, seg[k + 1])
    CHECK[p] += [seg[k], seg[k + 1]]
    hd = next(x for x in reversed(lines[:lines.index(seg[k])]) if "Retail Pharmacy" in x and "Pharmacy Services" in x)
    r_ = 0 if hd.index("Retail Pharmacy") < hd.index("Pharmacy Services") else 1
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "gp_m": gp[0], "gp_prior_m": gp[1], "op_m": op[0], "op_prior_m": op[1], "inv_m": iv[0], "inv_prior_m": ip0, "diluted_shares_m": sh[0]}
    g = pct1(rv[1], rv[0])
    m, m0, o, o0 = (100 * x / y for x, y in ((gp[0], rv[0]), (gp[1], rv[1]), (op[0], rv[0]), (op[1], rv[1])))
    ip = pct1(ip0, iv[0])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "inv_prior_source": isrc, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when,
         "period_end": end, "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": g, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - g, 1) + 0.0, "comps_pct": comps[0],
         "segments": [["retail pharmacy", round(a[r_] / 1000, 3), pct1(b[r_], a[r_])], ["pharmacy services", round(a[1 - r_] / 1000, 3), pct1(b[1 - r_], a[1 - r_])]],
         "eps_q": e[0], "eps_q_prior": e[1], "dividend_q": dv[0], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:], "quotes": [quote(p, s) for s in (*capital_quotes, *quotes)]}
    d.update(notes or {})
    if q == 4:
        ebt, tax, ni = (first(p, z, after=ops) for z in (r"Earnings (from continuing operations )?before income tax provision", "Income tax provision", "Interest expense, net"))
        cf, cx = first(p, "Net cash provided by operating activities")[0], -first(p, "Additions to property and equipment")[0]
        st = re.search(r"operated ([\d,]+) retail pharmacy stores", text(p)[0])
        quote(p, st.group(0))
        fl = f"FY{f2}"
        assert abs(op[2] - ni[2] - ebt[2]) < 0.15, quarter
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": e[2], "revenue_usd_b": round(rv[2] / 1000, 4), "diluted_shares_m": sh[2],
                          "normalization_note": f"{fl} diluted EPS from continuing operations ${e[2]:.2f} from the {quarter} release", "op_margin": round(op[2] / rv[2] * 100, 2),
                          "op_margin_note": f"{fl} operating profit ${op[2]:,.1f}M / net revenues ${rv[2]:,.1f}M ({quarter} release)", "gross_margin": round(gp[2] / rv[2] * 100, 2),
                          "sales_growth": pct1(rv[3], rv[2]), "comps_pct": comps[2], "stores": f"{st.group(1)} drugstores", "tax_rate": round(tax[2] / ebt[2], 4),
                          "tax_note": f"{fl} effective rate: provision ${tax[2]:,.1f}M / pre-tax ${ebt[2]:,.1f}M", "net_interest_b": round(ni[2] / 1000, 4),
                          "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"net cash provided by operating activities ${cf:,.1f}M less additions to property and equipment ${cx:,.1f}M, before "
                                                                           "sale-leaseback proceeds"}
    PR.append(d)


MERGER = "Caremark in from March 22, 2007, so the year-ago quarter has none of it"
prt("CV16", "0001193125-07-168845", 2, 2007, "2007-06-30", "$2.9 billion of shares repurchased in the first half", ["Repurchase of common stock | (2,866.2) | —"], {"growth_note": MERGER})
prt("CV17", "0001193125-07-231875", 3, 2007, "2007-09-29", "$2.9 billion of shares repurchased in the first nine months", ["Repurchase of common stock | (2,866.9) | —"], {"growth_note": MERGER})
prt("CV18", "0001193125-08-016248", 4, 2007, "2007-12-29", "$5.4 billion of shares repurchased in 2007", ["Repurchase of common stock | (5,370.4) | —"],
    {"growth_note": MERGER, "eps_note": "$0.55 GAAP ($0.58 on the company's adjusted basis, which adds back amortization and is not used)"},
    ["Adjusted diluted earnings per share for the fourth quarter ended December 29, 2007 were $0.58, compared with $0.52 per share in the comparable 2006 period."])
prt("CV19", "0001193125-08-098173", 1, 2008, "2008-03-29", "no share repurchase in the quarter's cash flow statement", ["Dividends paid | (85.9) | (40.3)"],
    {"growth_note": "the year-ago quarter has 10 days of Caremark"}, ["the results of operations for the thirteen weeks ended March 31, 2007 include 10 days of results of the operations of Caremark"])
prt("CV20", "0001193125-08-162068", 2, 2008, "2008-06-28", "$23 million of shares repurchased in the first half", ["Repurchase of common stock | (23.0) | (2,866.2)"],
    {"eps_note": "from continuing operations; $0.53 with the loss on former subsidiaries' store leases"}, ["Net earnings | 0.53 | 0.47 | 1.04 | 0.91"])
prt("CV21", "0001193125-08-219891", 3, 2008, "2008-09-27", "$23 million of shares repurchased in the first nine months; Longs Drug Stores bought in a cash tender offer", ["Repurchase of common stock | (23.0) | (2,866.9)"],
    {"eps_note": "from continuing operations; $0.50 with the loss on former subsidiaries' store leases"},
    ["we expect to close the acquisition of Longs Drug Stores today, having successfully completed the tender offer", "Net earnings | 0.50 | 0.45 | 1.54 | 1.36"])
prt("CV22", "0001193125-09-032608", 4, 2008, "2008-12-31", "$23 million of shares repurchased in 2008; $2.7 billion spent on acquisitions and other investments", ["Repurchase of common stock | (23.0) | (5,370.4)",
    "Acquisitions (net of cash acquired) and other investments | (2,650.7) | (1,983.3)"],
    {"growth_note": "95 days against 91 after the change to a calendar year end; Longs Drug Stores in from October 20, 2008"},
    ["the fourth quarters of fiscal 2008 and 2007 include 368 days, 364 days, 95 days and 91 days, respectively", "acquired 529 Longs Drugs retail stores"])
LONGS = "Longs Drug Stores in, bought October 20, 2008"
prt("CV23", "0001193125-09-098874", 1, 2009, "2009-03-31", "no share repurchase in the quarter's cash flow statement", ["Dividends paid | (109.7) | (85.9)"], {"growth_note": f"{LONGS}; 90 days against 91"},
    ["Please note that the first quarter of 2009 and 2008 include 90 days and 91 days, respectively."])
prt("CV24", "0001193125-09-163007", 2, 2009, "2009-06-30", "no shares repurchased in the first half", ["Repurchases of common stock | — | (23.0)"], {"growth_note": LONGS})
prt("CV25", "0001193125-09-224705", 3, 2009, "2009-09-30", "$1.5 billion of shares repurchased in the first nine months; a new $2.0 billion program announced the same day", ["Repurchase of common stock | (1,538.9) | (23.0)"],
    {"growth_note": LONGS, "eps_note": "with $0.11 of previously unrecognized tax benefits", "more_sources": ["CV26"]},
    ["GAAP earnings per diluted share from continuing operations for the third quarter of 2009 were $0.71 (including the $0.11 per diluted share income tax benefit)"])
src("CV26", "0001193125-09-224940", f"{NAME} share repurchase program of November 5, 2009 (8-K exhibit 99.1)", "a new repurchase program of up to $2.0 billion")
quote(path("0001193125-09-224940", "EX-99.1__*.rows.txt"), "has approved a new share repurchase program for up to $2.0 billion of its outstanding common stock")

# ── guides: one per filing that states or changes what the company says of the year. The GAAP range counts, 'adjusted EPS' does not ──
GUIDES = []


def guide(sid, fy, doc, acc, pat, quotes, new=None, **kw):
    if new:
        src(sid, acc, new[0], new[1])
    p = path(acc, pat)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


guide("CV27", 2007, "October 1, 2007 release", "0001193125-07-211056", "EX-99.1__*.rows.txt",
      ["The Company continues to expect to achieve GAAP diluted earnings per share of no less than $0.42 to $0.44 in the third quarter of 2007, and $1.86 to $1.91 for fiscal year 2007."],
      new=(f"{NAME} earnings guidance of October 1, 2007 (8-K exhibit 99.1)", "fiscal 2007 GAAP diluted EPS of $1.86 to $1.91"), eps_guide=[1.86, 1.91], eps_guide_note="GAAP")
guide("CV28", 2007, "December 2007 sales release", "0001193125-08-000670", "EX-99.1__*.rows.txt",
      ["we expect to report diluted earnings per share on a GAAP basis for the fourth quarter 2007 in the range of $0.54 to $0.55, and for the full year 2007 in the range of $1.91 to $1.92, "
       "at the high end of our previous guidance of $1.89 to $1.92."],
      new=(f"{NAME} December 2007 sales release (8-K exhibit 99.1)", "fiscal 2007 GAAP diluted EPS of $1.91 to $1.92"), eps_guide=[1.91, 1.92], eps_guide_note="GAAP, 'at the high end of our previous "
      "guidance of $1.89 to $1.92'")
guide("CV29", 2009, "January 8, 2009 release", "0001193125-09-003316", "EX-99.1__*.rows.txt", ["announced today it will hold a conference call to discuss its 2009 earnings guidance tomorrow, Friday, January 9, 2009"],
      new=(f"{NAME} announcement of a 2009 guidance call (8-K exhibit 99.1)", "a conference call on 2009 earnings guidance, no figure"),
      fy_words="'a conference call to discuss its 2009 earnings guidance' on January 9, 2009, with no figure in the filing")
guide("CV24", 2009, "Q2 FY09 release", "0001193125-09-163007", "EX-99.1__*.rows.txt",
      ["We now expect to deliver Adjusted EPS from continuing operations of $2.59 - $2.64 for the year, up from our previous guidance of $2.55 - $2.63. GAAP EPS from continuing operations is projected at "
       "$2.41 - $2.46, up from our previous guidance of $2.37 - $2.45."],
      eps_guide=[2.41, 2.46], eps_guide_note="GAAP, continuing operations, raised from $2.37-2.45; the adjusted $2.59-2.64 adds back amortization and is not used")
guide("CV25", 2009, "Q3 FY09 release", "0001193125-09-224705", "EX-99.1__*.rows.txt",
      ["We expect to deliver adjusted earnings per share from continuing operations, excluding the effect of the tax benefit, of $2.61 to $2.64, up from our previous guidance of $2.59 to $2.64."],
      fy_words="adjusted EPS 'excluding the effect of the tax benefit, of $2.61 to $2.64', no GAAP range")
GUIDES.sort(key=lambda g: g["published"])

# ── dividends, each from the first filing read that states the rate ──
DIV = []
for pr in PR:
    r = pr["dividend_q"]
    if not DIV or r != DIV[-1]["quarterly"]:
        DIV.append({"published": pr["published"], "source": pr["source"], "quarterly": r, "note": f"${r * 4:g} a year: ${r:g} declared for the quarter ({pr['quarter']} release)"})
q09 = quote(P[F08], "On January 12, 2009, the Company’s Board of Directors approved a 10.5% increase in the quarterly dividend on the common stock of the Company to 7.625 cents per share.")
assert [d["quarterly"] for d in DIV] == [0.06, 0.069, 0.07625]
DIV[-1].update(published=SOURCES[F08]["published"], source=F08, note="$0.305 a year: $0.07625 a quarter from January 2009 (FY2008 10-K)", quote=q09)
quote(P[F06], "In January 2007, the Board of Directors authorized a 26% increase") if "In January 2007, the Board of Directors authorized a 26% increase" in text(P[F06])[0] else quote(
    K[F06], "In January 2007, the Board of Directors authorized a 26% increase in the common stock dividend to $0.04875 per share for the first quarter of 2007")
for v, r, n in ((V[0], 0.04875, "authorized in January 2007 (FY2006 10-K)"), (V[1], 0.06, "declared in the last quarter of FY07 (FY2007 10-K)"), (V[2], 0.07625, "from January 2009 (FY2008 10-K)")):
    v.update(dividend_annual=round(r * 4, 4), dividend_note=f"${r * 4:g} a year: ${r:g} a quarter {n}")

# ── the split of June 2005 and the change of name ──
quote(P[F05], "On May 12, 2005, the Company’s Board of Directors authorized a two-for-one stock split")
quote(P[F05], "These shares were distributed on June 6, 2005 to shareholders of record as of May 23, 2005.")
SPLITS = [{"published": SOURCES[F05]["published"], "effective": SPLIT, "ratio": 2, "source": F05, "note": "two-for-one, distributed on June 6, 2005; the first post-split trading day follows it"}]
src("CV30", "0000950103-07-000726", "CVS/Caremark Corporation completion of the Caremark merger (8-K)", "the merger of March 22, 2007 and the new company name")
quote(path("0000950103-07-000726", "8-K__*.rows.txt"), "Effective March 22, 2007, pursuant to the Agreement and Plan of Merger")
quote(path("0000950103-07-000726", "8-K__*.rows.txt"), "to change the name of the Corporation to “CVS/Caremark Corporation”")
src("CV31", "0000950103-07-001178", f"{NAME} change of name (8-K)", "the company name without the slash")
quote(path("0000950103-07-001178", "8-K__*.rows.txt"), "“FIRST: The name of the Corporation is CVS Caremark Corporation”")
NAMES = [{"published": SOURCES["CV30"]["published"], "name": "CVS/Caremark Corporation", "source": "CV30"},
         {"published": SOURCES["CV31"]["published"], "name": NAME, "source": "CV31"}]

# ── Yahoo's prices against the 10-Ks' tables of quarterly high and low prices, FY1998-FY2008: the tables to FY2004 hold closing prices, the
# later ones the day's extremes ──
_h = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c) for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if c is not None}
# the FY1999 10-K dates the ends of 1997 and 1998 itself: the last Saturdays of December, not the nearest to the 31st
END9 = {1997: dt.date(1997, 12, 27), 1998: dt.date(1998, 12, 26)}
sat = lambda y: END9.get(y) or min((dt.date(y, 12, 31) + dt.timedelta(days=k) for k in range(-3, 4)), key=lambda x: x.weekday() != 5)
PT = {1998: ([37.44, 39.63, 46.50, 55.69], [31.06, 33.38, 36.38, 42.06], F99), 1999: ([56.44, 52.06, 53.00, 45.75], [45.50, 40.50, 37.75, 30.31], F99)}
for y, (hi, lo, s) in PT.items():
    for lab, v in (("High", hi), ("Low", lo)):
        S(K[s], lab + " " + " ".join(f"{x:.2f}" for x in v))
for s in (F01, F02, F03, F04, F05, F06, F07, F08):
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(K[s])[2]]
    hs, ls = [x for x in lines if re.match(r"(\d{4}: ?(\| ?)?)?High \|", x) or re.match(r"\d{4} \| High \|", x)], [x for x in lines if re.match(r"Low \|", x)]
    for x, z, y in ((hs[0], ls[0], YR[s]), (hs[1], ls[1], YR[s] - 1)):
        CHECK.setdefault(K[s], []).extend((x, z))
        f_ = lambda w: [num(c.strip()) for c in w.split("High" if "High" in w else "Low")[1].split("|")[1:5]]
        PT.setdefault(y, (f_(x), f_(z), s))           # each year from its own 10-K
PC = {}
for y, (hi, lo, s) in sorted(PT.items()):
    k = 1 if SOURCES[s]["published"] >= SPLIT else 2
    s0 = sat(y - 1)
    cal = y == 1998                                # the 10-Ks to FY1998 used calendar quarters
    b = ["1997-12-31", "1998-03-31", "1998-06-30", "1998-09-30", "1998-12-31"] if cal else [(s0 + dt.timedelta(days=91 * i)).isoformat() for i in range(4)] + ["2008-12-31" if y == 2008 else sat(y).isoformat()]
    gap = {"close": 0.0, "day": 0.0}
    for i in range(4):
        d = [x for x in _h if b[i] < x <= b[i + 1]]
        for m, a_, z_ in (("close", max(_h[x][2] for x in d), min(_h[x][2] for x in d)), ("day", max(_h[x][0] for x in d), min(_h[x][1] for x in d))):
            gap[m] = max(gap[m], abs(a_ - hi[i] / k), abs(z_ - lo[i] / k))
    m = min(gap, key=gap.get)
    PC[str(y)] = {"basis": "closing prices" if m == "close" else "the day's high and low", "largest_gap_usd": round(gap[m], 3), "source": s}
print("Yahoo against the 10-Ks' quarterly high and low prices:", {y: (v["basis"], v["largest_gap_usd"]) for y, v in PC.items()})

OUT = {"_doc": "Dated facts for the CVS retrospectives (retro/README.md, 'CVS'). Generated by retro/generators/cvs/gen_cvs.py from the company's filings; do not edit by hand.",
       "ticker": "CVS", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V, "prints": PR,
       "guides": GUIDES, "dividends": DIV, "events": [], "splits": SPLITS, "company_names": NAMES, "price_check_usd": PC}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_cvs.json"), "w"), ensure_ascii=False, indent=1)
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
          p["op_margin_bp"], "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["segments"], p["dividend_q"])
    if "fy_actual" in p:
        print("   ", p["fy_actual"])
for v in V:
    print({k: x for k, x in v.items() if k not in ("why", "normalization", "revenue_sources")})
