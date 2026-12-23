#!/usr/bin/env python3
"""Generate retro/facts/TGT.json (2008-2009) from Target Corporation's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing (the plain-text annual report of FY1998: from a typed snippet asserted in
the filing, whitespace, '$' and dot leaders flattened); every rate, margin, change and rule-T value is computed, never typed; every quoted
sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py). Only filings
public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 27419 <dir>
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 1997-01-01 --to 2009-12-31 --forms 10-K 10-K405
    python3 retro/tools/edgar.py fetch 27419 <dir> --from 2006-08-01 --to 2009-12-31 --forms 10-Q 8-K 8-K/A

    python3 -I retro/generators/tgt/gen_tgt.py --filings <dir> [--out retro/facts/TGT.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_tgt.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "TGT.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 27419
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("TGT")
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
DH, NAME = "Dayton Hudson Corporation", "Target Corporation"
F98 = src("TG1", "0001047469-99-014435", f"{DH} FY1998 10-K, Exhibit 13 (annual report)", "rule T: 1997 comparable-store sales; year-end 1997 and 1998 inventories")
F97 = src("TG2", "0001047469-98-015191", f"{DH} FY1997 10-K, Exhibit 13 (annual report)", "rule T: year-end 1996 and 1997 inventories")
F99 = src("TG3", "0000912057-00-017053", f"{NAME} FY1999 10-K, Exhibit 13 (annual report)", "rule T: 1998 against 1997; year-end 1998 and 1999 inventories")
F00 = src("TG4", "0000912057-01-508754", f"{NAME} FY2000 10-K, Exhibit 13 (annual report)", "diluted EPS before unusual items, 1997-1999; rule T: 1999 against 1998; "
          "year-end 1999 and 2000 inventories")
F01 = src("TG5", "0000912057-02-015068", f"{NAME} FY2001 10-K, Exhibit 13 (annual report)", "rule T: 1997 against 1996 (total revenues), 2000 against 1999 (margins); "
          "year-end 2000 and 2001 inventories")
F02 = src("TG6", "0001047469-03-013199", f"{NAME} FY2002 10-K, Exhibit 13 (annual report)", "1997 total revenues, 1997-1999 diluted shares; rule T: 1998 against 1997 (total "
          "revenues), 2000 on 52 weeks, 2001 against 2000 (margins); year-end 2001 and 2002 inventories")
F03 = src("TG7", "0001047469-04-010838", f"{NAME} FY2003 10-K, Exhibit 13 (annual report)", "1998 and 1999 total revenues; rule T: 1999 against 1998 (total revenues), 2002 against "
          "2001 (margins), 2001 and 2002 comparable-store sales; year-end 2002 and 2003 inventories")
F04 = src("TG8", "0001104659-05-015954", f"{NAME} FY2004 10-K, Exhibit 13 (annual report)", "Marshall Field's and Mervyn's as discontinued operations; rule T: 2003 against 2002 "
          "(margins); year-end 2003 and 2004 inventories")
F05 = src("TG9", "0001104659-06-024036", f"{NAME} FY2005 10-K, Exhibit 13 (annual report)", "2000 total revenues and diluted EPS from continuing operations; rule T: 2001 against 2000 "
          "(total revenues), 2004 against 2003 (margins), 2003 comparable-store sales; year-end 2004 and 2005 inventories")
F06 = src("TG10", "0001047469-07-001800", f"{NAME} FY2006 10-K", "history vintage FY2006 (2001-2006); rule T: 2002-2006; the 'why'")
F07 = src("TG11", "0001047469-08-002681", f"{NAME} FY2007 10-K", "history vintage FY2007 (2002-2007); the fiscal 2008 sales growth outlook; the dividend; the 'why'")
F08 = src("TG12", "0001047469-09-002623", f"{NAME} FY2008 10-K", "history vintage FY2008 (2003-2008); the fiscal 2009 outlook in words; the dividend; the 'why'")
P = {F97: path("0001047469-98-015191", "EX-13__3"), F98: path("0001047469-99-014435", "EX-13__6"), F99: path("0000912057-00-017053", "EX-13__*.rows.txt"),
     F00: path("0000912057-01-508754", "EX-13__*.rows.txt"), F01: path("0000912057-02-015068", "EX-13__*.rows.txt"),
     F02: path("0001047469-03-013199", "EX-13__*.rows.txt"), F03: path("0001047469-04-010838", "EX-13__*.rows.txt"),
     F04: path("0001104659-05-015954", "EX-13__*.rows.txt"), F05: path("0001104659-06-024036", "EX-13__*.rows.txt"),
     F06: path("0001047469-07-001800", "10-K__*.rows.txt"), F07: path("0001047469-08-002681", "10-K__*.rows.txt"),
     F08: path("0001047469-09-002623", "10-K__*.rows.txt")}
YR = {F98: 1998, F99: 1999, F00: 2000, F01: 2001, F02: 2002, F03: 2003, F04: 2004, F05: 2005, F06: 2006, F07: 2007, F08: 2008}
ORDER = [F99, F00, F01, F02, F03, F04, F05, F06, F07, F08]
seq = lambda last, n: [str(last - k) for k in range(n)]

# ── the tables: selected data (total revenues; from the FY2004 10-K also diluted EPS from continuing operations), the statements of
# operations (sales, total revenues, cost of sales, EBIT) and the year-end inventories ──
SUM, ST, INV = {}, {}, {}
for sid, n in ((F01, 6), (F02, 6), (F03, 5), (F04, 5), (F05, 6), (F06, 6), (F07, 6), (F08, 6)):
    p, ys = P[sid], seq(YR[sid], n)
    lines = text(p)[2]
    k = next(i for i, x in enumerate(lines) if re.match(r"Total revenues \|", x) and len([c for c in x.split("|")[1:] if NUM.match(c.strip())]) == n)
    nth = sum(1 for x in lines[:k] if re.fullmatch("Total revenues", x.split("|")[0].strip()) and "|" in x)
    SUM[sid] = {"rev": dict(zip(ys, row(p, "Total revenues", n, nth=nth)))}
    if sid in (F04, F05, F06, F07, F08):          # EPS from continuing operations, the basis of these tables
        nth = sum(1 for x in lines[:k] if re.fullmatch("Diluted earnings per share", x.split("|")[0].strip()) and "|" in x)
        SUM[sid]["eps"] = dict(zip(ys, row(p, "Diluted earnings per share", n, nth=nth)))
SUM[F03]["rev"] = dict(zip(seq(2003, 6), row(P[F03], "Total revenues", 6, after=r"^Business Segment Comparisons")))     # six years; the highlights have five
INT = r"(Interest expense|Net interest expense)"
EBT = r"Earnings before income taxes( and extraordinary (charges|items))?"
EBITL = r"Earnings (from continuing operations )?before interest expense and income taxes"
for sid in ORDER:
    p, ys = P[sid], seq(YR[sid], 3)
    lines = text(p)[2]
    k = next(i for i, x in enumerate(lines) if re.match(r"Sales \| \$?[\d,]{5,}", x) and i > 200 and "%" not in x)
    sub_ = lambda lab: next(j for j in range(k, len(lines)) if re.fullmatch(lab, lines[j].split("|")[0].strip()) and "|" in lines[j])

    def at(lab):
        j = sub_(lab)
        x = re.sub(r"\s+", " ", lines[j]).strip()
        v = [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
        assert len(v) == 3 and j - k < 30, (sid, lab, x)
        CHECK.setdefault(p, []).append(x)
        return v

    s, rv, cg = at("Sales"), at("Total revenues"), at("Cost of sales")
    if sid in (F99, F00, F01, F02, F03):          # no EBIT line: earnings before income taxes plus interest expense
        eb = [a + b for a, b in zip(at(EBT), at(INT))]
    else:
        eb = at(EBITL)
    ST[sid] = {"sales": dict(zip(ys, s)), "rev": dict(zip(ys, rv)), "cogs": dict(zip(ys, cg)), "ebit": dict(zip(ys, eb))}
    j = next(i for i in range(k, len(lines)) if re.match(r"Inventory \| ", lines[i]))
    x = re.sub(r"\s+", " ", lines[j]).strip()
    v = [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
    assert len(v) == 2, (sid, x)
    CHECK.setdefault(p, []).append(x)
    INV[sid] = dict(zip(ys[:2], v))
# the FY1997 and FY1998 annual reports are plain text; the FY1998 statement has one revenue line (retail sales and credit revenues together)
r98 = S(P[F98], "REVENUES $30,951 $27,757 $25,371")
c98 = S(P[F98], "COST OF RETAIL SALES, BUYING AND OCCUPANCY 22,634 20,320 18,628")
i98 = S(P[F98], "INTEREST EXPENSE 398 416 442")
t98 = S(P[F98], "EARNINGS BEFORE INCOME TAXES AND EXTRAORDINARY CHARGES 1,556 1,326 783")
ys = seq(1998, 3)
ST[F98] = {"sales": dict(zip(ys, r98)), "rev": dict(zip(ys, r98)), "cogs": dict(zip(ys, c98)), "ebit": dict(zip(ys, [a + b for a, b in zip(t98, i98)]))}
INV[F98] = dict(zip(ys[:2], S(P[F98], "MERCHANDISE INVENTORIES 3,475 3,251")))
INV[F97] = dict(zip(seq(1997, 2), S(P[F97], "Merchandise inventories 3,251 3,031")))

# ── comparable-store sales, each year's figure for the whole company from the latest 10-K published by 2008-01-04 that prints it ──
COMPS = {}


def comp(y, sid, pattern, k):
    """the figure of the row (its k-th percentage) that prints year y's comparable-store sales growth"""
    lines = [re.sub(r"\s+", " ", x).strip() for x in text(P[sid])[2]]
    x = next(x for x in lines if re.search(pattern, x))
    v = [float(a.strip("()%")) * (-1 if a.startswith("(") else 1) for a in re.findall(r"\(?[\d.]+\)?%", x)]
    CHECK.setdefault(P[sid], []).append(x)
    COMPS[str(y)] = (v[k], sid)


comp(1997, F98, r"^TOTAL 11\.5% 5\.2% 9\.4% 4\.5%", 3)
comp(1998, F99, r"^Total \| 9\.9% \| 5\.1% \| 11\.6% \| 5\.2%", 3)
comp(1999, F00, r"^Total \| 9\.5% \| 7\.9% \| 2\.4% \| 9\.9% \| 5\.1%", 4)
comp(2000, F02, r"^Total \| 10\.3% \| 1\.1% \| 9\.7% \| 2\.7% \| 7\.8% \| 2\.4%", 5)
R52 = 7.8                                         # 2000's total revenue growth on 52 weeks, the same row (the header reads '(52-week basis)')
quote(P[F02], "(52-week basis)")
comp(2001, F03, r"^Total \| 9\.7% \| 2\.9% \| 10\.3% \| 1\.1% \| 9\.7% \| 2\.7%", 5)
comp(2002, F03, r"^Total \| 9\.7% \| 2\.9% \| 10\.3% \| 1\.1% \| 9\.7% \| 2\.7%", 3)
comp(2003, F05, r"^Comparable-store sales \| 5\.6% \| 5\.3% \| 4\.4%", 2)
for y, k in ((2004, 2), (2005, 1), (2006, 0)):
    comp(y, F06, r"^Comparable-store sales \| 4\.8% \| 5\.6% \| 5\.3%", k)

# ── rule T over fiscal 1997-2006 (the decade of the vintage public on 2008-01-04): each change from the latest filing published by then
# that reports both years ──
RT = {"_doc": "Rule T values behind the engine's signal thresholds (retro/README.md, 'TGT'): fiscal 1997-2006, the decade of the FY2006 10-K, the vintage public on 2008-01-04. "
              "Each year-on-year change comes from the latest 10-K published by then that reports both years: total revenues from the summaries and statements, margins from the "
              "statements of operations (gross margin on sales, the company's own rate; earnings before interest and taxes on total revenues), inventories from the balance sheets. "
              "2000's growth is the company's 52-week figure. Seams stay in, as published: Mervyn's and Marshall Field's are in every figure to 2000 and in the changes of 2001 and "
              "2002 the older 10-Ks report; the FY1998 10-K has one revenue line.",
      "comps": {"unit": 1, "lower_is_better": False, "values": {y: v for y, (v, _) in COMPS.items()}, "raw": {y: {"source": s} for y, (_, s) in COMPS.items()}},
      "gross_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}, "revenue": {"unit": 1, "lower_is_better": False, "values": {}, "raw": {}},
      "inventory_gap": {"unit": 1, "lower_is_better": True, "values": {}, "raw": {}}, "op_margin": {"unit": 10, "lower_is_better": False, "values": {}, "raw": {}}}
UP06 = [F98, F99, F00, F01, F02, F03, F04, F05, F06]
r2 = lambda x: round(x + 1e-12, 2) + 0.0
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    sid = [s for s in UP06 if any(a in t and b in t for t in (SUM.get(s, {}).get("rev", {}), ST[s]["rev"]))][-1]
    t = SUM[sid]["rev"] if sid in SUM and a in SUM[sid]["rev"] and b in SUM[sid]["rev"] else ST[sid]["rev"]
    RT["revenue"]["raw"][b] = {"source": sid, "total_revenues_m": [t[a], t[b]]}
    g = r2((t[b] / t[a] - 1) * 100)
    if y == 2000:
        RT["revenue"]["raw"][b] = {**RT["revenue"]["raw"][b], "weeks": 53, "reported_pct": g, "company_52_week_pct": R52, "company_source": F02}
        g = R52
    RT["revenue"]["values"][b] = g
    s3 = [s for s in UP06 if a in ST[s]["rev"] and b in ST[s]["rev"]][-1]
    q = ST[s3]
    gm = lambda z: (q["sales"][z] - q["cogs"][z]) / q["sales"][z] * 100
    om = lambda z: q["ebit"][z] / q["rev"][z] * 100
    RT["gross_margin"]["raw"][b] = {"source": s3, "sales_m": [q["sales"][a], q["sales"][b]], "cost_of_sales_m": [q["cogs"][a], q["cogs"][b]]}
    RT["gross_margin"]["values"][b] = r2((gm(b) - gm(a)) * 100)
    RT["op_margin"]["raw"][b] = {"source": s3, "ebit_m": [q["ebit"][a], q["ebit"][b]], "total_revenues_m": [q["rev"][a], q["rev"][b]]}
    RT["op_margin"]["values"][b] = r2((om(b) - om(a)) * 100)
    s2 = [s for s in [F97] + UP06 if a in INV[s] and b in INV[s]][-1]
    ig = (INV[s2][b] / INV[s2][a] - 1) * 100
    if s2 == F97:                                 # the FY1997 10-K's own revenue line (the FY1998 10-K prints the same two figures)
        x, y0 = r98[1], r98[2]
        S(P[F97], "Revenues $ 27,757 $ 25,371 $ 23,516")
    else:                                         # that filing's own total revenues
        x, y0 = ST[s2]["rev"][b], ST[s2]["rev"][a]
    rg = R52 if y == 2000 else (x / y0 - 1) * 100
    RT["inventory_gap"]["raw"][b] = {"source": s2, "inventory_m": [INV[s2][a], INV[s2][b]], "total_revenues_m": [y0, x], **({"company_52_week_pct": R52} if y == 2000 else {})}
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
u0 = next(re.sub(r"\s+", " ", x).strip() for x in text(P[F00])[2] if x.startswith("before unusual items |"))
CHECK.setdefault(P[F00], []).append(u0)
CHECK[P[F00]].append("'96 | '97 | '98 | '99 | '00")
UNU = dict(zip(("1996", "1997", "1998", "1999", "2000"), [num(c.strip()) for c in u0.split("|")[1:]]))
assert UNU["1999"] == 1.27
quote(P[F00], "Net earnings before unusual items | 1,264 | 1,188 | 970 | 1.38 | 1.27 | 1.03")
gaap9 = dict(zip(seq(2002, 6), row(P[F02], r"Diluted earnings per share\(c\)\(d\)", 6)))
sh9 = dict(zip(seq(2002, 6), row(P[F02], r"Diluted average common shares outstanding\(b\)", 6)))
quote(P[F04], "In 2004, we completed the disposition of two segments of our business, Marshall Field’s and Mervyn’s")
NORM = ("diluted EPS from continuing operations, each year from the latest 10-K that reports it: 2000 on from the company's selected data (Target alone; Marshall Field's and "
        "Mervyn's, sold in 2004, are discontinued operations), 1999 and earlier at the company's figures before unusual items (FY2000 10-K), which include both chains; "
        "2001's company figure before unusual items also includes them, so the reported figure stands; no year's one-offs come near half its income, so no year is excluded")


def hist(last):
    order = [s for s in ORDER if YR[s] <= last]
    o = {k: {} for k in ("eps_gaap", "eps_normalized", "eps_sources", "revenue_usd_b", "revenue_sources", "diluted_shares_m", "shares_sources")}
    for y in range(last - 9, last + 1):
        k = str(y)
        if y < 2000:
            o["eps_gaap"][k], o["eps_normalized"][k], o["eps_sources"][k] = gaap9[k], UNU[k], F00
        else:
            s = [s for s in order if k in SUM.get(s, {}).get("eps", {})][-1]
            o["eps_gaap"][k] = o["eps_normalized"][k] = SUM[s]["eps"][k]
            o["eps_sources"][k] = s
        s = [s for s in order if k in SUM.get(s, {}).get("rev", {})][-1]
        o["revenue_usd_b"][k], o["revenue_sources"][k] = round(SUM[s]["rev"][k] / 1000, 3), s
    o["diluted_shares_m"][str(last - 9)], o["shares_sources"][str(last - 9)] = sh9[str(last - 9)], F02
    return o


def vint(sid, whyq, x99, capital, repo):
    p, last = P[sid], YR[sid]
    y, y0, fl = str(last), str(last - 1), f"FY{last % 100:02d}"
    k10 = f"FY{last} 10-K"
    o = hist(last)
    lines = text(p)[2]
    dil = [x for x in lines if re.match(r"Diluted \| [\d.]+ \| [\d.]+ \| [\d.]+$", re.sub(r"\s+", " ", x).strip())]
    d3 = [num(c.strip()) for c in dil[0].split("|")[1:]]
    CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", dil[0]).strip())
    o["diluted_shares_m"][y], o["shares_sources"][y] = d3[0], sid
    q = ST[sid]
    card = [q["rev"][z] - q["sales"][z] for z in (y, y0)]
    ebt = [x for x in lines if re.match(r"Earnings (from continuing operations )?before income taxes \| \$?[\d,]+ \| \$?[\d,]+ \| \$?[\d,]+$", re.sub(r"\s+", " ", x).strip())]
    tax = [x for x in lines if re.match(r"Provision for income taxes \| \$?[\d,]+ \| \$?[\d,]+ \| \$?[\d,]+$", re.sub(r"\s+", " ", x).strip())]
    ni = [x for x in lines if re.match(r"Net interest expense \| \$?[\d,]+ \| \$?[\d,]+ \| \$?[\d,]+$", re.sub(r"\s+", " ", x).strip())]
    one = lambda z: num(z[0].split("|")[1].strip())
    for z in (ebt, tax, ni):
        CHECK[p].append(re.sub(r"\s+", " ", z[0]).strip())
    assert abs(q["ebit"][y] - one(ni) - one(ebt)) < 1.5, sid
    cf = row(p, "Cash flow provided by operations", 3)[0]
    cx = -row(p, "Expenditures for property and equipment", 3)[0]
    ca = row(p, r"Cash and cash equivalents", 2)[0]
    sr = next(re.sub(r"\s+", " ", x).strip() for x in lines if re.match(r"Total \| 1,\d{3} \| \d{3},\d{3}$", re.sub(r"\s+", " ", x).strip()))
    CHECK[p].append(sr)
    st = int(num(sr.split("|")[1]))                   # stores and retail square feet at the year's end
    cm = next(re.sub(r"\s+", " ", x).strip() for x in lines if re.match(r"Comparable-store sales \| ", x) and "%" in x)
    CHECK[p].append(cm)
    c0 = re.findall(r"\(?[\d.]+\)?%", cm.split("|")[1])[0]
    comps = float(c0.strip("()%")) * (-1 if c0.startswith("(") else 1)
    gmr = (q["sales"][y] - q["cogs"][y]) / q["sales"][y] * 100
    quote(p, "Our fiscal year ends on the Saturday nearest January 31.")
    ends = {F06: {"2004": "2005-01-29", "2005": "2006-01-28", "2006": "2007-02-03"}, F07: {"2005": "2006-01-28", "2006": "2007-02-03", "2007": "2008-02-02"},
            F08: {"2006": "2007-02-03", "2007": "2008-02-02", "2008": "2009-01-31"}}[sid]
    for k, d in ends.items():
        quote(p, f"iscal year {k} ({k}) ended {dt.date.fromisoformat(d):%B} {int(d[8:])}, {d[:4]}" if k != "2004" else "fiscal year 2004 (2004) ended January 29, 2005")
    whytxt = "; ".join(f"'{quote(p, s)}'" for s in whyq) + (f"; {' '.join(chr(39) + quote(path(x99[0], x99[1]), s) + chr(39) for s in x99[2])}" if x99 else "")
    return {"published": SOURCES[sid]["published"], "sources": list(dict.fromkeys([sid] + [s for s in reversed(ORDER) if s in {*o["eps_sources"].values(), *o["revenue_sources"].values(),
                                                                                                         *o["shares_sources"].values()}])),
            "company": NAME, "exchange": "NYSE", "fy_label": fl,
            "why": f"Target: {whytxt} (the {k10}'s own words): a discount-store chain with a credit card business, whose demand follows consumer spending by its own account; "
                   "no disruption theme is live for it",
            "fiscal_year_ends": ends, **o, "normalization": NORM, "pe_window_start": None, "margin_signal_name": "Operating margin change",
            "prev_fy_op_margin": round(q["ebit"][y] / q["rev"][y] * 100, 2),
            "prev_fy_op_margin_note": f"{fl} earnings before interest and taxes ${q['ebit'][y]:,.0f}M / total revenues ${q['rev'][y]:,.0f}M ({k10})",
            "prev_fy_gross_margin": round(gmr, 2), "prev_fy_sales_growth": pct1(q["rev"][y0], q["rev"][y]), "prev_fy_comps": comps,
            "prev_fy_stores": f"{st:,} stores", "tax_rate": round(one(tax) / one(ebt), 4),
            "tax_note": f"{fl} effective rate: provision ${one(tax):,.0f}M / pre-tax earnings ${one(ebt):,.0f}M ({k10})",
            "net_interest_b": round(one(ni) / 1000, 3), "net_interest_note": f"{fl} net interest expense ({k10})",
            "fcf_b": round((cf - cx) / 1000, 3), "fcf_label": fl, "fcf_note": f"cash flow provided by operations ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M",
            "cash_b": round(ca / 1000, 3), "cash_return_text": capital, "capital_quote": quote(p, repo),
            "business_line": "Target and SuperTarget discount stores, Target.com and the Target credit cards",
            "groups": [["Retail sales", round(q["sales"][y] / 1000, 3), pct1(q["sales"][y0], q["sales"][y])], ["Credit card revenues", round(card[0] / 1000, 3), pct1(card[1], card[0])]],
            "groups_basis": f"{fl} revenue lines ({k10})"}


X99 = ["The retail business is highly competitive.",
       "General economic factors that are beyond our control impact our forecasts and actual performance."]
V = [vint(F06, ["We operate large-format general merchandise and food discount stores in the United States, which include Target and SuperTarget stores.",
                "We offer both everyday essentials and fashionable, differentiated merchandise at exceptional prices."],
          ("0001047469-07-001800", "EX-99.A__*.rows.txt", X99), "$977 million of shares repurchased in 2006 under a $5 billion program",
          "In 2006, we repurchased 19.5 million shares of our common stock for a total investment of $977 million ($50.16 per share)"),
     vint(F07, ["Our business is conducted under highly competitive conditions."],
          ("0001047469-08-002681", "EX-99.A__*.rows.txt", X99), "$2.6 billion of shares repurchased in 2007; a $10 billion program authorized in November 2007",
          "During 2007, we repurchased 46.2 million shares of our common stock for a total cash investment of $2,642 million ($57.24 per share)."),
     vint(F08, ["We offer both everyday essentials and fashionable, differentiated merchandise at exceptional prices.", "The retail business is highly competitive.",
                "All of our stores are located within the United States, making our results highly dependent on U.S. consumer confidence and the health of the U.S. economy."],
          None, "$3.4 billion of shares repurchased in 2008; the open-market program temporarily suspended in November 2008",
          "In November 2008 we announced that, in light of our business outlook, we were temporarily suspending our open-market share repurchase program.")]

# ── the quarterly prints: the earnings releases (8-K exhibit 99), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (mid-to-late August)", 2: "Q3 FY{f} print (mid-to-late November)", 3: "Q4 FY{f} print (late February)", 4: "Q1 FY{g} print (late May)"}
MON = "January February March April May June July August September October November December".split()


def first2(p, label, after=None, nth=0):
    """the first two figures of the row (this quarter, the year-ago quarter); the row goes to the checklist"""
    lines = text(p)[2]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    x = [re.sub(r"\s+", " ", z).strip() for z in lines[i0:] if "|" in z and re.fullmatch(label, z.split("|")[0].strip())][nth]
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]


def prt(sid, acc, q, fy, end, capital, capital_quotes, growth=None, notes=None, fya=None):
    p = path(acc, "EX-99__*.rows.txt")
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{NAME} {quarter} results (8-K exhibit 99)", f"{quarter}: total revenues, retail sales, cost of sales, earnings before interest and taxes, comparable-store sales, inventory, "
        "diluted EPS" + (", the full year" if q == 4 else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    ops = r"^Consolidated Statements of Operations"
    sa, rv, cg = (first2(p, x, after=ops) for x in ("Sales", "Total revenues", "Cost of sales"))
    cd = first2(p, r"(Net credit|Credit) card revenues", after=ops)
    eb = first2(p, "Earnings before interest expense and income taxes", after=ops)
    e, sh = first2(p, "Diluted earnings per share", after=ops), first2(p, "Diluted", after=ops)
    iv = first2(p, "Inventory", after=r"^Consolidated Statements of Financial Position")
    ca = first2(p, r"Cash and cash equivalents(, including marketable securities of [$\d, and]+)?", after=r"^Consolidated Statements of Financial Position")
    assert abs(sa[0] + cd[0] - rv[0]) < 1.5 and abs(sa[1] + cd[1] - rv[1]) < 1.5, quarter
    cr = next(re.sub(r"\s+", " ", x).strip() for x in text(p)[2] if re.match(r"Comparable-store sales( \(b\))? \| \(?\d", x))
    CHECK[p].append(cr)
    c0 = cr.split("|")[1].strip()
    comps = float(c0.strip("()%")) * (-1 if c0.startswith("(") else 1)
    raw = {"rev_m": rv[0], "rev_prior_m": rv[1], "sales_m": sa[0], "sales_prior_m": sa[1], "card_m": cd[0], "card_prior_m": cd[1], "cogs_m": cg[0], "cogs_prior_m": cg[1],
           "ebit_m": eb[0], "ebit_prior_m": eb[1], "inv_m": iv[0], "inv_prior_m": iv[-1], "diluted_shares_m": sh[0]}
    if growth:                                    # a release's own growth on equal weeks replaces the reported one (LOW rule T, PEP)
        raw["company_growth_pct"] = growth[0]
        growth = {"growth_note": growth[1], "growth_quote": quote(p, growth[2])}
    g = raw.get("company_growth_pct", pct1(rv[1], rv[0]))
    m, m0 = (sa[0] - cg[0]) / sa[0] * 100, (sa[1] - cg[1]) / sa[1] * 100
    o, o0 = eb[0] / rv[0] * 100, eb[1] / rv[1] * 100
    ip = pct1(iv[-1], iv[0])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when, "period_end": end,
         "raw": raw, "sales_b": round(rv[0] / 1000, 3), "sales_pct": g, "gross_margin": round(m, 2), "gross_margin_bp": round((m - m0) * 100, 1) + 0.0,
         "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip, "inventory_gap_pp": round(ip - g, 1) + 0.0, "comps_pct": comps,
         "comps_note": f"comparable-store sales {comps:+.1f}%",
         "segments": [["retail sales", round(sa[0] / 1000, 3), pct1(sa[1], sa[0])], ["credit card revenues", round(cd[0] / 1000, 3), pct1(cd[1], cd[0])]],
         "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": sh[0], "cash_b": round(ca[0] / 1000, 3), "cash_return_text": capital,
         "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:] + [cr], "quotes": [quote(p, s) for s in capital_quotes]}
    d.update(growth or {})
    d.update(notes or {})
    if d.get("note_quote"):
        quote(p, d["note_quote"])
    if q == 4:
        four = lambda lab: first2(p, lab, after=ops)
        T4 = {k: four(lab) for k, lab in (("sales", "Sales"), ("rev", "Total revenues"), ("cogs", "Cost of sales"), ("ebit", "Earnings before interest expense and income taxes"),
                                          ("ebt", "Earnings before income taxes"), ("tax", "Provision for income taxes"), ("ni", r"(Net interest expense|Interest expense, net)"),
                                          ("eps", "Diluted earnings per share"), ("sh", "Diluted"))}

        def full(v):                              # quarter, year-ago quarter, (change), year, prior year, (change): unsigned changes parse as figures
            return (v[2], v[3]) if len(v) == 4 else (v[3], v[4])

        Y = {k: full(v) for k, v in T4.items()}
        assert abs(Y["ebit"][0] - Y["ni"][0] - Y["ebt"][0]) < 1.5, quarter
        cf, cx = first2(p, "Cash flow provided by operations")[0], -first2(p, "Expenditures for property and equipment")[0]
        cy = cr.split("|")[3].strip()
        st = int(first2(p, "Total")[0])
        fl = f"FY{f2}"
        d["fy_actual"] = {"fy": fy, "fy_label": fl, "eps_normalized": Y["eps"][0], "revenue_usd_b": round(Y["rev"][0] / 1000, 3), "diluted_shares_m": Y["sh"][0],
                          "normalization_note": f"{fl} diluted EPS ${Y['eps'][0]:.2f} from the {quarter} release", "op_margin": round(Y["ebit"][0] / Y["rev"][0] * 100, 2),
                          "op_margin_note": f"{fl} earnings before interest and taxes ${Y['ebit'][0]:,.0f}M / total revenues ${Y['rev'][0]:,.0f}M ({quarter} release)",
                          "gross_margin": round((Y["sales"][0] - Y["cogs"][0]) / Y["sales"][0] * 100, 2), "sales_growth": pct1(Y["rev"][1], Y["rev"][0]),
                          "comps_pct": float(cy.strip("()%")) * (-1 if cy.startswith("(") else 1), "stores": f"{st:,} stores", "tax_rate": round(Y["tax"][0] / Y["ebt"][0], 4),
                          "tax_note": f"{fl} effective rate: provision ${Y['tax'][0]:,.0f}M / pre-tax ${Y['ebt'][0]:,.0f}M", "net_interest_b": round(Y["ni"][0] / 1000, 3),
                          "fcf_b": round((cf - cx) / 1000, 3), "fcf_note": f"cash flow provided by operations ${cf:,.0f}M less expenditures for property and equipment ${cx:,.0f}M"}
    PR.append(d)


prt("TG13", "0001104659-07-042293", 1, 2007, "2007-05-05", "$549 million of shares repurchased in the quarter",
    ["the company repurchased $549 million of its common stock during the first quarter of 2007"])
prt("TG14", "0001104659-07-063836", 2, 2007, "2007-08-04", "$476 million of shares repurchased in the quarter; authorization raised to $8 billion in June 2007",
    ["was increased by the Board to an $8 billion authorization in June 2007, the company repurchased $476 million of its common stock during the second quarter of 2007"])
prt("TG15", "0001104659-07-084262", 3, 2007, "2007-11-03", "$172 million of shares repurchased in the quarter; a new $10 billion program announced with the release",
    ["the company repurchased $172 million of its common stock during the third quarter of 2007", "its board has authorized a new $10 billion share repurchase program that replaces the prior authorization"])
prt("TG16", "0001104659-08-012780", 4, 2007, "2008-02-02", "$1.45 billion of shares repurchased in the quarter under the $10 billion program of November 2007",
    ["the company repurchased approximately 26.5 million shares of its common stock at an average price of $54.64, for a total investment of $1.45 billion"],
    growth=(6.3, "13 weeks against 13; +0.8% as reported against the 14 weeks of the year-ago quarter", "On a 13-week over 13-week basis, total revenues in fourth-quarter 2007 increased 6.3 percent."))
prt("TG17", "0001104659-08-034503", 1, 2008, "2008-05-03", "$1.6 billion of shares repurchased in the quarter; about 47 percent of the card receivables sold to JPMorgan Chase for about $3.6 billion",
    ["the company repurchased approximately 30.5 million shares of its common stock at an average price of $51.55, for a total investment of approximately $1.6 billion",
     "the transaction to sell an undivided interest in approximately 47 percent of its credit card receivables to JPMorgan Chase for cash proceeds of about $3.6 billion was completed on Monday, May 19, 2008"],
    notes={"op_margin_note": "and gross margin after distribution and supply chain costs moved into cost of sales, both years",
           "note_quote": "the reclassification of distribution and other supply chain costs from SG&A expense into cost of sales within the retail segment"})
prt("TG18", "0001104659-08-053741", 2, 2008, "2008-08-02", "$1.7 billion of shares repurchased in the quarter",
    ["the company repurchased approximately 33.8 million shares of its common stock at an average price of $49.30, for a total investment of $1.7 billion"])
prt("TG19", "0001104659-08-071222", 3, 2008, "2008-11-01", "substantially all share repurchases temporarily suspended; 2009 capital spending cut by about $1 billion",
    ["we have also temporarily suspended substantially all of our share repurchase activity. At this time, we have reduced our expected 2009 capital expenditures by about $1 billion."])
prt("TG20", "0001104659-09-011643", 4, 2008, "2009-01-31", "share repurchases suspended since November 2008; $3.4 billion repurchased over the past four quarters",
    ["Over the past four quarters, the company has invested $3.5 billion in capital expenditures, repurchased shares valued at $3.4 billion and grown its gross accounts receivable by $0.5 billion."])
prt("TG21", "0001104659-09-033743", 1, 2009, "2009-05-02", "no shares repurchased in the quarter", ["Repurchase of stock | — | (1,403)"])
prt("TG22", "0001104659-09-050263", 2, 2009, "2009-08-01", "no shares repurchased in the first half", ["Repurchase of stock | — | (2,815)"])
prt("TG23", "0001104659-09-065394", 3, 2009, "2009-10-31", "no shares repurchased in the first nine months", ["Repurchase of stock | - | (2,815)"])

# ── guides: one per filing that changes what the company says of the year. Only a figure or a range is a field; words and one-sided bounds
# are shown and give none ──
GUIDES = []


def guide(sid, fy, doc, quotes, new=None, pat=None, **kw):
    if new:
        src(sid, new[0], new[1], new[2])
        p = path(new[0], pat)
    else:
        p = P.get(sid) or path(next(a for a in ROWS if SOURCES[sid]["url"].split("/")[-1][:-4] == a), pat)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


guide("TG14", 2007, "Q2 FY07 release", ["We also continue to believe that $3.60 remains within the range of likely outcomes for our full-year 2007 earnings per share."],
      pat="EX-99__*.rows.txt", eps_guide=[3.60, 3.60], eps_guide_note="'within the range of likely outcomes'")
guide("TG24", 2007, "September 2007 sales release", ["As a result, we now believe that our full year EPS will be below $3.60.",
      "our prior guidance envisioned roughly equal likelihood of earning slightly more or slightly less than $3.60 for the full year 2007"],
      new=("0001104659-07-074417", f"{NAME} September 2007 sales release (8-K exhibit 99)", "fiscal 2007 EPS 'below $3.60'"), pat="EX-99__*.rows.txt",
      fy_words="full-year EPS 'below $3.60'")
guide("TG25", 2007, "November 2007 sales release", ["These sales trends would need to meaningfully improve in December in order to achieve fourth quarter EPS growth."],
      new=("0001104659-07-087351", f"{NAME} November 2007 sales release (8-K exhibit 99)", "fourth-quarter EPS in words"), pat="EX-99__*.rows.txt",
      fy_words="full-year EPS 'below $3.60' (October 11, 2007); sales trends 'would need to meaningfully improve in December in order to achieve fourth quarter EPS growth'")
guide("TG26", 2007, "sales message of December 24, 2007", ["we now expect calendar - adjusted comparable store sales for the month of December to lie in the range of minus 1 to plus 1 percent"],
      new=("0001104659-07-090776", f"{NAME} recorded sales message of December 24, 2007 (8-K)", "December 2007 comparable-store sales expected at minus 1 to plus 1 percent"), pat="8-K__*.rows.txt",
      fy_words="full-year EPS 'below $3.60' (October 11, 2007); December comparable-store sales now expected at minus 1 to plus 1 percent")
guide("TG27", 2007, "December 2007 sales release", ["As a result, we continue to believe that fourth quarter earnings per share will not meet last year’s performance.",
      "earnings per share in the fourth quarter of 2006, a 14-week period, were $1.29 including the benefit of the additional fiscal week"],
      new=("0001104659-08-001813", f"{NAME} December 2007 sales release (8-K exhibit 99.B)", "fourth-quarter EPS below the year-ago $1.29, in words"), pat="EX-99.B__*.rows.txt",
      fy_words="full-year EPS 'below $3.60' (October 11, 2007); fourth-quarter EPS 'will not meet last year’s performance' of $1.29")
guide(F07, 2008, "FY2007 10-K", ["In 2008, we expect sales growth to increase in the 8 to 9 percent range, reflecting the continued contribution from new stores and an expected comparable store sales "
      "increase in the range of 2 to 3 percent."], rev_guide=[8, 9], rev_guide_note="comparable-store sales +2-3%")
guide("TG28", 2008, "Q1 FY08 10-Q", ["our softer-than-expected first quarter sales performance has caused us to adopt a more conservative approach to our near-term sales outlook",
      "We continue to expect a slight to modest operating margin rate decline in our Retail Segment for the full-year 2008"],
      new=("0001104659-08-037310", f"{NAME} Q1 FY08 10-Q", "the fiscal 2008 outlook in words"), pat="10-Q__*.rows.txt",
      rev_words="'a more conservative approach to our near-term sales outlook'", fy_words="'a slight to modest operating margin rate decline in our Retail Segment'")
guide("TG29", 2008, "Q2 FY08 10-Q", ["we continue to maintain a cautious outlook regarding sales", "we expect our full year EBIT margin rate to decline modestly from that achieved in 2007"],
      new=("0001104659-08-056091", f"{NAME} Q2 FY08 10-Q", "the fiscal 2008 outlook in words; the dividend of $0.16 a quarter"), pat="10-Q__*.rows.txt",
      rev_words="'a cautious outlook regarding sales'", fy_words="retail EBIT margin rate 'to decline modestly from that achieved in 2007'")
guide("TG30", 2008, "September 2008 sales release", ["we currently expect 2008 full year earnings per share to meet or exceed last year’s full-year EPS of $3.33",
      "assumes essentially flat year-over-year same store sales in the fourth quarter"],
      new=("0001104659-08-062868", f"{NAME} September 2008 sales release (8-K exhibit 99)", "fiscal 2008 EPS 'to meet or exceed' $3.33"), pat="EX-99__*.rows.txt",
      fy_words="full-year EPS 'to meet or exceed last year’s full-year EPS of $3.33'")
guide("TG31", 2008, "Q3 FY08 10-Q", ["this weak sales outlook is expected to pressure fourth quarter gross margin and expense rates",
      "comparable-store sales in the fourth quarter will be lower than the third quarter, and the range of possible outcomes is broad"],
      new=("0001104659-08-074987", f"{NAME} Q3 FY08 10-Q", "the fourth-quarter outlook in words"), pat="10-Q__*.rows.txt",
      rev_words="'this weak sales outlook'", fy_words="fourth-quarter comparable-store sales 'will be lower than the third quarter, and the range of possible outcomes is broad'")
guide("TG32", 2008, "January 2009 sales release", ["will lead our fourth quarter earnings per share to be somewhat lower than the current median First Call estimate of 86 cents"],
      new=("0001104659-09-006705", f"{NAME} January 2009 sales release (8-K exhibit 99)", "fourth-quarter EPS below 86 cents, in words"), pat="EX-99__*.rows.txt",
      fy_words="fourth-quarter EPS 'somewhat lower than the current median First Call estimate of 86 cents'")
guide(F08, 2009, "FY2008 10-K", ["Our expectation is for earnings per share (diluted) in the first two quarters of 2009 to be well below 2008 levels"],
      fy_words="EPS 'in the first two quarters of 2009 to be well below 2008 levels'")
guide("TG33", 2009, "April 2009 sales release", ["we expect first quarter earnings per share results to be well above the current median First Call estimate of 52 cents"],
      new=("0001104659-09-030281", f"{NAME} April 2009 sales release (8-K exhibit 99)", "first-quarter EPS above 52 cents, in words"), pat="EX-99__*.rows.txt",
      fy_words="first-quarter EPS 'well above the current median First Call estimate of 52 cents'")
guide("TG34", 2009, "Q1 FY09 10-Q", ["we expect comparable store sales to decline in the low-to-mid single digit range, consistent with recent trends",
      "By the fourth quarter, we expect to surpass last year’s performance in comparable store sales and in the generation of EBIT and EBITDA."],
      new=("0001104659-09-036787", f"{NAME} Q1 FY09 10-Q", "the fiscal 2009 outlook in words"), pat="10-Q__*.rows.txt",
      fy_words="comparable-store sales 'to decline in the low-to-mid single digit range'")
guide("TG35", 2009, "June 2009 sales release", ["we expect our second quarter EPS performance to meet or exceed the current median FirstCall estimate of 64 cents"],
      new=("0001104659-09-042560", f"{NAME} June 2009 sales release (8-K exhibit 99)", "second-quarter EPS at or above 64 cents, in words"), pat="EX-99__*.rows.txt",
      fy_words="second-quarter EPS 'to meet or exceed the current median FirstCall estimate of 64 cents'")
guide("TG36", 2009, "Q2 FY09 10-Q", ["we continue to be cautious in our outlook"],
      new=("0001104659-09-052321", f"{NAME} Q2 FY09 10-Q", "the outlook in words; the dividend of $0.17 a quarter"), pat="10-Q__*.rows.txt", fy_words="'we continue to be cautious in our outlook'")
guide("TG37", 2009, "September 2009 sales release", ["we expect our third quarter EPS performance to exceed the current median FirstCall estimate of 43 cents",
      "we remain cautious in our expectations for fourth quarter results in both of our business segments"],
      new=("0001104659-09-058232", f"{NAME} September 2009 sales release (8-K exhibit 99)", "third-quarter EPS above 43 cents, in words"), pat="EX-99__*.rows.txt",
      fy_words="third-quarter EPS 'to exceed the current median FirstCall estimate of 43 cents'; 'cautious' on the fourth quarter")
guide("TG23", 2009, "Q3 FY09 release", ["Target remains cautious about fourth quarter performance and is planning conservatively in both business segments"], pat="EX-99__*.rows.txt",
      fy_words="'cautious about fourth quarter performance'")
guide("TG38", 2009, "Q3 FY09 10-Q", ["We expect strong profit growth in the fourth quarter, as both our retail segment EBIT and our credit card segment profit are annualizing on much weaker prior-year performances.",
      "our outlook envisions modest negative comparable-store sales"],
      new=("0001104659-09-068572", f"{NAME} Q3 FY09 10-Q", "the fourth-quarter outlook in words"), pat="10-Q__*.rows.txt",
      fy_words="'strong profit growth in the fourth quarter' on 'modest negative comparable-store sales'")
GUIDES.sort(key=lambda g: g["published"])

# ── dividends, each from the first filing that states the rate ──
src("TG39", "0001104659-07-066514", f"{NAME} Q2 FY07 10-Q", "the dividend of $0.14 a quarter")
DIV = []
for sid, acc, pat, r, s in (("TG39", "0001104659-07-066514", "10-Q__*.rows.txt", 0.14, "Dividends declared per share were $.14 and $.12 for the three months ended August 4, 2007 and July 29, 2006, respectively"),
                            ("TG29", "0001104659-08-056091", "10-Q__*.rows.txt", 0.16, "Dividends declared per share were $0.16 and $0.14 for the three months ended August 2, 2008 and August 4, 2007, respectively"),
                            ("TG36", "0001104659-09-052321", "10-Q__*.rows.txt", 0.17, "Dividends declared per share were $0.17 and $0.16 for the three months ended August 1, 2009 and August 2, 2008, respectively")):
    DIV.append({"published": SOURCES[sid]["published"], "source": sid, "quarterly": r, "note": f"${r * 4:.2f} a year: ${r:.2f} declared for the quarter ({SOURCES[sid]['title'][len(NAME) + 1:]})",
                "quote": quote(path(acc, pat), s)})
for v, sid, r, s in ((V[0], F06, 0.12, "Dividends declared per share | $.10 | $.08 | $.12 | $.10 | $.12 | $.10 | $.12 | $.10 | $.46 | $.38"),
                     (V[1], F07, 0.14, "Dividends declared per share | .12 | .10 | .14 | .12 | .14 | .12 | .14 | .12 | .54 | .46"),
                     (V[2], F08, 0.16, "Dividends declared per share | 0.14 | 0.12 | 0.16 | 0.14 | 0.16 | 0.14 | 0.16 | 0.14 | 0.62 | 0.54")):
    quote(P[sid], s)
    v.update(dividend_annual=round(r * 4, 2), dividend_note=f"${r * 4:.2f} a year: ${r:.2f} declared in the last quarter of {v['fy_label']} (FY{YR[sid]} 10-K)")

# ── Yahoo's closes against the 10-Ks' tables of quarterly high and low closing prices ──
CL = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"]) if c is not None}
FQ = {2005: ("2005-01-30", "2005-05-01", "2005-07-31", "2005-10-30", "2006-01-29"), 2006: ("2006-01-29", "2006-04-30", "2006-07-30", "2006-10-29", "2007-02-04"),
      2007: ("2007-02-04", "2007-05-06", "2007-08-05", "2007-11-04", "2008-02-03"), 2008: ("2008-02-03", "2008-05-04", "2008-08-03", "2008-11-02", "2009-02-01")}
CHK = {}
for sid in (F06, F07, F08):
    aft = r"^Closing common stock price"
    hi, lo = row(P[sid], "High", 10, after=aft), row(P[sid], "Low", 10, after=aft)
    w = 0
    for k in range(4):
        for j, y in ((0, YR[sid]), (1, YR[sid] - 1)):
            c = [CL[d] for d in CL if FQ[y][k] <= d < FQ[y][k + 1]]
            w = max(w, abs(max(c) - hi[2 * k + j]), abs(min(c) - lo[2 * k + j]))
    CHK[f"FY{YR[sid]} 10-K, FY{YR[sid] - 1}-FY{YR[sid]}"] = round(w, 3)
print("largest gap between Yahoo's quarterly high and low closes and the 10-Ks', $:", CHK)
assert max(CHK.values()) < 0.011

OUT = {"_doc": "Dated facts for the TGT retrospectives (retro/README.md, 'TGT'). Generated by retro/generators/tgt/gen_tgt.py from the company's filings; do not edit by hand.",
       "ticker": "TGT", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V, "prints": PR,
       "guides": GUIDES, "dividends": DIV, "events": [], "company_names": [], "price_check_usd": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_tgt.json"), "w"), ensure_ascii=False, indent=1)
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
          p["op_margin_bp"], "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"], p["segments"])
    if "fy_actual" in p:
        print("   ", p["fy_actual"])
for v in V:
    print({k: x for k, x in v.items() if k not in ("why", "normalization", "eps_sources")})
