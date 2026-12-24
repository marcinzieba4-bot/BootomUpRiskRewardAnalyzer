#!/usr/bin/env python3
"""Generate retro/facts/ORLY.json (2008-2009) from O'Reilly Automotive's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing; every rate, margin, change and rule-T value is computed, never typed;
every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist (retro/tools/verbatim.py).
Only filings public by 2009-12-31 are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 898173 <dir>
    python3 retro/tools/edgar.py fetch 898173 <dir> --from 1998-01-01 --to 2009-12-31 --forms 10-K 10-K/A
    python3 retro/tools/edgar.py fetch 898173 <dir> --from 2005-02-01 --to 2009-12-31 --forms 8-K 10-Q
    python3 retro/tools/edgar.py fetch 898173 <dir> --from 2009-03-01 --to 2009-05-30 --forms S-8

    python3 -I retro/generators/orly/gen_orly.py --filings <dir> [--out retro/facts/ORLY.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_orly.json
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "ORLY.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 898173
NAME = "O'Reilly Automotive, Inc."
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("ORLY")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l, c)
      for t, h, l, c in zip(chart["timestamp"], _q["high"], _q["low"], _q["close"]) if None not in (h, l, c)}
TDAYS = sorted(PX)
CHECK, TEXT, LAST_ROW, SOURCES, ACC = {}, {}, [], {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8" if p.endswith(".rows.txt") else "latin-1", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[p]


def quote(p, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(p)[0], (p, s[:160])
    CHECK.setdefault(p, []).append(s)
    return s


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?%?$|^(—|–|-|--)$")


def num(t):
    t = t.replace(",", "").replace("$", "").replace("%", "").strip()
    if t in ("—", "--", "–", "-"):
        return 0.0
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


def row(p, label, n=None, after=None, nth=0, big=False):
    """The figures of the nth row whose first cell matches `label` (a regular expression) after the line matching `after`; asserts that
    there are n of them (n None: any), keeps the row for the checklist. big: only rows of n figures above 1,000 (the statements in thousands,
    not the percent-of-sales or ten-year tables)."""
    lines = text(p)[1]
    i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1 if after else 0
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, re.sub(r"\s+", " ", x.split("|")[0]).strip())]
    if big:
        fig_ = lambda x: [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
        hits = [x for x in hits if len(fig_(x)) == n and abs(fig_(x)[0]) > 1000]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
    assert n is None or len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def S(p, pattern):
    """The figures of the first line of a plain-text filing that matches the pattern (fixed-width tables of 1998-2005)."""
    x = next(x for x in text(p)[1] if re.search(pattern, x))
    CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", x).strip())
    return [num(t) for t in re.findall(r"\$?\s?\(?[\d,]*\.?\d+\)?%?", re.sub(pattern, "", x, count=1)) if re.search(r"\d", t)]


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


def src(sid, acc, title, supports):
    day, when = pub(acc)
    assert sid not in SOURCES, sid
    ACC[sid] = acc
    SOURCES[sid] = {"published": day, "filed": when, "title": f"{NAME} {title}",
                    "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
r2 = lambda x: round(x + 1e-12, 2) + 0.0
fl = lambda y: f"FY{int(y) % 100:02d}"
MON = "January February March April May June July August September October November December".split()

# ── sources: the annual reports ──────────────────────────────────────────────────────────────────────────────────────────────
F97 = src("OR1", "0000898173-98-000005", "FY1997 10-K, Exhibit 13.1 (annual report)", "rule T: year-end 1996 and 1997 inventories")
F98 = src("OR2", "0000950172-99-000309", "FY1998 10-K", "rule T: year-end 1997 and 1998 inventories")
F99 = src("OR3", "0000898173-00-000026", "FY1999 10-K", "rule T: year-end 1998 and 1999 inventories")
F00 = src("OR4", "0000898173-01-000023", "FY2000 10-K", "rule T: year-end 1999 and 2000 inventories")
F01 = src("OR5", "0000898173-02-000023", "FY2001 10-K", "rule T: year-end 2000 and 2001 inventories")
F02 = src("OR6", "0000898173-03-000017", "FY2002 10-K", "rule T: year-end 2001 and 2002 inventories")
F03 = src("OR7", "0000898173-04-000027", "FY2003 10-K", "rule T: year-end 2002 and 2003 inventories")
F04 = src("OR8", "0000898173-05-000019", "FY2004 10-K", "rule T: year-end 2003 and 2004 inventories")
F05 = src("OR9", "0000898173-06-000027", "FY2005 10-K", "rule T: 1997 against 1996 (sales and margins); year-end 2004 and 2005 inventories")
R05 = src("OR10", "0000898173-06-000018", "Q4 2005 results (8-K exhibit 99.1)", "diluted EPS excluding one-off items, 2004 $1.09 and 2005 $1.41")
F06 = src("OR11", "0000898173-07-000024", "FY2006 10-K", "history vintage FY2006 (1997-2006); rule T: 1998-2006; the 'why'")
F07 = src("OR12", "0000898173-08-000015", "FY2007 10-K", "history vintage FY2007 (1998-2007); the 'why'")
F08 = src("OR13", "0001193125-09-041373", "FY2008 10-K", "history vintage FY2008 (1999-2008); sales of the CSK stores; the 'why'")
P = {F97: path(ACC[F97], "EX-13.1__3"), F98: path(ACC[F98], "10-K__1"), F99: path(ACC[F99], "10-K__1"), F00: path(ACC[F00], "10-K__*.txt"),
     F01: path(ACC[F01], "10-K__*.txt"), F02: path(ACC[F02], "10-K__*.txt"), F03: path(ACC[F03], "10-K__form10k2003.txt"), F04: path(ACC[F04], "10-K__*.txt"),
     **{s: path(ACC[s], "10-K__*.rows.txt") for s in (F05, F06, F07, F08)}, R05: path(ACC[R05], "8-K__*.rows.txt")}
YR = {F97: 1997, F98: 1998, F99: 1999, F00: 2000, F01: 2001, F02: 2002, F03: 2003, F04: 2004, F05: 2005, F06: 2006, F07: 2007, F08: 2008}

# ── the ten-year tables ("Selected Consolidated Financial Data"), every per-share figure on the basis after the June 2005 split ──
TAB = {}
for sid in (F05, F06, F07, F08):
    p, last = P[sid], YR[sid]
    ys = [str(last - k) for k in range(10)]
    quote(p, " | ".join(["Years endedDecember 31," if sid == F08 else "Years ended December 31,"] + ys))
    a = r"^\(In thousands, except per share data\)"
    ten = lambda lab, nth=0: dict(zip(ys, row(p, lab, 10, after=a, nth=nth)))
    before = "Income before cumulative effect of accounting change"
    TAB[sid] = {"sales": ten("(Product sales|Sales)"), "gross": ten("Gross profit"), "opinc": ten("Operating income"), "eps_basic": ten(before, nth=1), "eps": ten(before, nth=2),
                "eps_net": ten("Net income per share", nth=1), "shares": ten("Weighted-average common shares outstanding – adjusted"),
                "comps": ten(r"Percentage increase in same store( product)? sales \(c\)(\(d\))?"), "stores": ten(r"Number of stores at year-end \(a\)")}
    n = 2003 - (last - 9) + 1                       # the pro forma table: 2003 back to the first year, inventory costs capitalized as from 2004
    pf = lambda lab, k: dict(zip([str(2003 - i) for i in range(n)], row(p, lab, n, after=a, nth=k)))
    TAB[sid]["pf"] = {"sales": pf("(Product sales|Sales)", 1), "gross": pf("Gross profit", 1), "opinc": pf("Operating income", 1)}
for a_, b_ in ((F05, F06), (F06, F07), (F07, F08)):  # no year is restated from one 10-K to the next
    for k in ("sales", "gross", "opinc", "eps", "shares", "comps", "stores"):
        assert all(TAB[a_][k][y] == TAB[b_][k][y] for y in TAB[a_][k] if y in TAB[b_][k]), (a_, b_, k)
quote(P[F06], "The pro forma income statement reflects the retroactive application of the cumulative effect of the accounting change to historical periods.")

# ── year-end inventories, both years of each change from one filing ──
INV = {F97: S(P[F97], r"^\s*Inventory\s{4,}"), F98: S(P[F98], r"^\s*Inventory\s{4,}"), F99: S(P[F99], r"^\s*Inventory\.{4,}"), F00: S(P[F00], r"^\s*Inventory\s{4,}"),
       F01: S(P[F01], r"^\s*Inventory\.{4,}"), F02: S(P[F02], r"^\s*Inventory\.{4,}"), F03: S(P[F03], r"^\s*Inventory\.{4,}"), F04: S(P[F04], r"^\s*Inventory\.{4,}"),
       F05: row(P[F05], "Inventory", 2), F06: row(P[F06], "Inventory", 2), F07: row(P[F07], "Inventory", 2), F08: row(P[F08], "Inventory", 2)}
assert all(len(v) == 2 and v[0] > v[1] > 80000 for v in INV.values()), INV

# ── rule T over 1997-2006 (the decade of the vintage public on 2008-01-04) ──
RT = {"_doc": "Rule T values behind the engine's signal thresholds (retro/README.md, 'ORLY'): 1997-2006, the decade of the FY2006 10-K, the vintage public on 2008-01-04. Comparable "
              "store sales are the 10-K's own figures; sales, gross and operating margins come from its ten-year table (1997's changes from the FY2005 10-K's, the last with 1996). "
              "2004's margin changes are measured against 2003 on the inventory method adopted in 2004, the table's pro forma lines. Each inventory change comes from one balance sheet.",
      "comps": {"unit": 1, "lower_is_better": False, "values": {str(y): TAB[F06]["comps"][str(y)] for y in range(1997, 2007)}, "raw": {str(y): {"source": F06} for y in range(1997, 2007)}},
      **{k: {"unit": u, "lower_is_better": k == "inventory_gap", "values": {}, "raw": {}} for k, u in (("gross_margin", 10), ("sales", 1), ("inventory_gap", 1), ("op_margin", 10))}}
BYYR = {YR[s]: s for s in INV}
for y in range(1997, 2007):
    a, b = str(y - 1), str(y)
    sid = F05 if y == 1997 else F06
    t = TAB[sid]
    RT["sales"]["raw"][b] = {"source": sid, "sales_k": [t["sales"][a], t["sales"][b]]}
    g = (t["sales"][b] / t["sales"][a] - 1) * 100
    RT["sales"]["values"][b] = r2(g)
    base = t["pf"] if y == 2004 else t              # 2003 on the method of 2004
    for k, line in (("gross_margin", "gross"), ("op_margin", "opinc")):
        RT[k]["raw"][b] = {"source": sid, "profit_k": [base[line][a], t[line][b]], "sales_k": [base["sales"][a], t["sales"][b]], **({"prior_year": "pro forma, the method of 2004"} if y == 2004 else {})}
        RT[k]["values"][b] = r2((t[line][b] / t["sales"][b] - base[line][a] / base["sales"][a]) * 1e4)
    i = INV[BYYR[y]]
    RT["inventory_gap"]["raw"][b] = {"source": BYYR[y], "inventory_k": [i[1], i[0]], "sales_source": sid, "sales_k": [t["sales"][a], t["sales"][b]]}
    RT["inventory_gap"]["values"][b] = r2((i[0] / i[1] - 1) * 100 - g)
for k, r in RT.items():
    if k == "_doc":
        continue
    v = sorted(r["values"].values())
    assert len(v) == 10, k
    med = (v[4] + v[5]) / 2
    worst, best = (v[-1], v[0]) if r["lower_is_better"] else (v[0], v[-1])
    f = lambda x: math.floor(x / r["unit"] + 0.5) * r["unit"]
    r["thresholds"] = {"BEAR": f(worst + (worst - med)), "BASE": f(worst), "BULL": f(med), "XBULL": f(best)}

# ── history vintages ─────────────────────────────────────────────────────────────────────────────────────────────────────────
quote(P[R05], "to $1.41 for the year ended December 31, 2005")
quote(P[R05], "increased 29.4% from $1.09 for the year ended December 31, 2004")
ONE = {"2004": (1.09, R05), "2005": (1.41, R05)}     # the company's figures without one-off items
NORM = {2006: "diluted EPS before the cumulative effect of an accounting change (2004), from the 10-K's ten-year table; 2004 and 2005 at the company's figures without one-off items ($1.09 and "
              "$1.41, reported $1.05 and $1.45: a lease accounting correction, a tax resolution, a stock option charge; Q4 2005 release); no year is excluded"}
NORM[2007] = NORM[2006]
NORM[2008] = NORM[2006].replace("; no year is excluded", "; 2008 at the company's figure without the charges of the CSK acquisition ($1.64, reported $1.48; Q4 FY08 release); no year is excluded")


def vint(sid, whyq, capital, cap_quotes, groups, groups_basis, line):
    p, last = P[sid], YR[sid]
    y, y0, t = str(last), str(last - 1), TAB[sid]
    k10 = f"FY{last} 10-K"
    ys = [str(k) for k in range(last - 9, last + 1)]
    one = {k: v for k, v in ONE.items() if k in ys}
    pre = row(p, r"Income before income taxes( and cumulative effect of accounting change)?", 3, big=True)
    tax = row(p, "Provision for income taxes", 3, big=True)
    cf, cx = row(p, "Net cash provided by operating activities", 3, big=True)[0], -row(p, "Purchases of property and equipment", 3, big=True)[0]
    ca = row(p, "Cash and cash equivalents", 2, big=True)[0]
    other = t["opinc"][y] - pre[0]
    whytxt = "; ".join(f"'{quote(p, s)}'" for s in whyq)
    return {"published": SOURCES[sid]["published"], "sources": [sid] + sorted({s for _, s in one.values()}), "company": NAME, "exchange": "Nasdaq", "fy_label": fl(last),
            "why": f"O'Reilly: {whytxt} (the {k10}'s own words): {line}; no disruption theme is live for it",
            "eps_gaap": {k: t["eps"][k] for k in ys}, "eps_normalized": {k: one[k][0] if k in one else t["eps"][k] for k in ys},
            "eps_sources": {k: one[k][1] if k in one else sid for k in ys}, "revenue_usd_b": {k: round(t["sales"][k] / 1e6, 6) for k in ys},
            "diluted_shares_m": {k: round(t["shares"][k] / 1000, 3) for k in ys}, "normalization": NORM[last], "pe_window_start": None,
            "prev_fy_op_margin": round(t["opinc"][y] / t["sales"][y] * 100, 2),
            "prev_fy_op_margin_note": f"{fl(last)} operating income ${t['opinc'][y] / 1000:,.1f}M / sales ${t['sales'][y] / 1000:,.1f}M ({k10})",
            "prev_fy_gross_margin": round(t["gross"][y] / t["sales"][y] * 100, 2), "prev_fy_sales_growth": pct1(t["sales"][y0], t["sales"][y]), "prev_fy_comps": t["comps"][y],
            "prev_fy_stores": f"{int(t['stores'][y]):,} stores", "tax_rate": round(tax[0] / pre[0], 4),
            "tax_note": f"{fl(last)} effective rate: provision ${tax[0] / 1000:,.1f}M / income before income taxes ${pre[0] / 1000:,.1f}M ({k10})",
            "other_expense_b": round(other / 1e6, 5), "other_expense_note": f"{fl(last)} operating income less income before income taxes: interest and other items, net ({k10})",
            "fcf_b": round((cf - cx) / 1e6, 3), "fcf_label": fl(last), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M",
            "cash_b": round(ca / 1e6, 4), "cash_return_text": capital, "capital_quotes": [quote(p, s) for s in cap_quotes],
            "business_line": "specialty retailer of automotive aftermarket parts, tools, supplies, equipment and accessories", "groups": groups(t["sales"][y]), "groups_basis": f"{fl(last)} {groups_basis} ({k10})"}


NODIV = "No cash dividends have been declared since 1992, and the Company does not anticipate paying any cash dividends in the foreseeable future."
ONEOF = ("O'Reilly Automotive, Inc. is one of the largest specialty retailers of automotive aftermarket parts, tools, supplies, equipment and accessories in the United States, "
         "selling our products to both do-it-yourself (DIY) customers and professional installers.")
HC = "Both the DIY and professional installer portions of our business are highly competitive, particularly in the more densely populated areas that we serve."
split = lambda s: [["Do-it-yourself customers", round(s * .52 / 1e6, 3), "approximately 52% of the year's sales"],
                   ["Professional installers", round(s * .48 / 1e6, 3), "approximately 48% of the year's sales"]]
for sid, y in ((F06, 2006), (F07, 2007)):
    quote(P[sid], f"In {y}, we derived approximately 52% of our sales from our DIY customers and approximately 48% from our professional installer customers.")
CSK = row(P[F08], "CSK stores:", 1)[0]
quote(P[F08], "The following table presents the components of the increase in sales for the year ended December 31, 2008")


def brands(s):
    rest = s / 1000 - CSK
    return [["O'Reilly stores and other sales", round(rest / 1000, 3), f"{pct1(TAB[F08]['sales']['2007'] / 1000, rest):+.1f}% in FY08"],
            ["CSK stores", round(CSK / 1000, 3), "acquired on July 11, 2008, under half a year"]]


SENS = "We are sensitive to regional economic and weather conditions that could reduce our sales."
RET = "an auto parts chain that sells to vehicle owners and to repair shops"
V = [vint(F06, [ONEOF, HC], "no dividend and no share repurchase; cash goes into new stores (1,640 at the end of 2006)", ["During fiscal 2006, we made no purchases or repurchases of our common stock.", NODIV], split, "sales by type of customer", RET),
     vint(F07, [ONEOF, HC, SENS], "no dividend and no share repurchase; cash goes into new stores (1,830 at the end of 2007)", ["During fiscal 2007, we made no purchases or repurchases of our common stock.", NODIV], split, "sales by type of customer", RET),
     vint(F08, [HC, "Although demand for many of our products is non-discretionary in nature and tend to be purchased by consumers out of necessity, rather than on an impulse basis, "
                "our sales are impacted by constraints on discretionary spending by our customers."],
          "no dividend and no share repurchase; cash goes into new stores and the conversion of the CSK stores (3,285 stores at the end of 2008)",
          ["During fiscal 2008, we made no purchases or repurchases of our common stock.",
           "No cash dividends have been declared since 1992, and we do not anticipate paying any cash dividends in the foreseeable future."], brands, "sales, the CSK stores apart", RET)]
# ── the quarterly prints: the earnings releases (8-K item 2.02), each figure against the year-ago quarter as the same release shows it ──
PR = []
NEXT = {1: "Q2 FY{f} print (late July)", 2: "Q3 FY{f} print (late October)", 3: "Q4 FY{f} print (mid-to-late February)", 4: "Q1 FY{g} print (late April)"}


def prt(sid, acc, q, fy, comps, comps_q, capital, cap_q, notes=None, adj=None):
    pats = glob.glob(os.path.join(SP, "*", acc, "EX-99*.rows.txt")) or glob.glob(os.path.join(SP, "*", acc, "8-K__*.rows.txt"))
    assert len(pats) == 1, acc
    p = pats[0]
    f2 = f"{fy % 100:02d}"
    quarter = f"Q{q} FY{f2}"
    src(sid, acc, f"{quarter} results (8-K item 2.02)", f"{quarter}: sales, gross profit, operating income, comparable store sales, inventory, diluted EPS"
        + (", the full year" if q == 4 else "") + (", the earnings guide" if (fy, q) >= (2008, 1) else ""))
    day, when = SOURCES[sid]["published"], SOURCES[sid]["filed"]
    k0 = len(LAST_ROW)
    lab = lambda x, nth=0: row(p, x, nth=nth)
    sa = lab("Sales")
    lines = text(p)[1]
    cost = "Cost of goods sold, including warehouse and distribution expenses" if any(x.startswith("Cost of goods sold, including warehouse and distribution expenses") for x in lines) else "expenses"
    cg, gp, oi = lab(cost), lab("Gross profit"), lab("Operating income")
    e = lab(r"Net income per common share\s?[-–—]\s?assuming dilution")
    sh = lab(r"(Adjusted weighted-average common shares )?outstanding [-–—] assuming dilution")
    iv, ca = lab("Inventory"), lab("Cash and cash equivalents")
    for z in range(2):
        assert abs(sa[z] - cg[z] - gp[z]) < 1.5, (quarter, "gross profit")
    debt = lab("Current portion of long-term debt")[0] + lab("Long-term debt, less current portion")[0]
    quote(p, comps_q)
    raw = {"sales_k": sa[0], "sales_prior_k": sa[1], "gross_k": gp[0], "gross_prior_k": gp[1], "opinc_k": oi[0], "opinc_prior_k": oi[1], "inv_k": iv[0], "inv_prior_k": iv[1], "diluted_shares_k": sh[0]}
    g = pct1(sa[1], sa[0])
    m, m0, o, o0 = gp[0] / sa[0] * 100, gp[1] / sa[1] * 100, oi[0] / sa[0] * 100, oi[1] / sa[1] * 100
    ip = pct1(iv[1], iv[0])
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "source": sid, "release": f"{MON[int(day[5:7]) - 1]} {int(day[8:])}", "release_time": when,
         "period_end": f"{fy}-{('03-31', '06-30', '09-30', '12-31')[q - 1]}", "raw": raw, "sales_b": round(sa[0] / 1e6, 3), "sales_pct": g, "gross_margin": round(m, 2),
         "gross_margin_bp": round((m - m0) * 100, 1) + 0.0, "op_margin": round(o, 2), "op_margin_bp": round((o - o0) * 100, 1) + 0.0, "inventory_pct": ip,
         "inventory_gap_pp": round(ip - g, 1) + 0.0, "comps_pct": comps, "eps_q": e[0], "eps_q_prior": e[1], "diluted_shares_m": round(sh[0] / 1000, 3), "cash_b": round(ca[0] / 1e6, 4), "debt_b": round(debt / 1e6, 4),
         "cash_return_text": capital, "next_print": NEXT[q].format(f=f2, g=f"{(fy + 1) % 100:02d}"), "rows": LAST_ROW[k0:], "quotes": [comps_q] + [quote(p, s) for s in cap_q]}
    if adj:                                       # the company's EPS without the charges of the CSK acquisition (the release's own table)
        r = lab(adj[0])
        assert adj[1] in r, (quarter, r)
        d["eps_note"] = f"${adj[1]:.2f} excluding acquisition-related charges"
    d.update(notes or {})
    if q == 4:
        pre, tax = lab("Income before income taxes"), lab("Provision for income taxes")
        flow = {}
        if any(x.startswith("Net cash provided by operating activities") for x in lines):      # the Q4 FY07 release has no cash flow statement: the vintage's figure stands
            cf, cx = lab("Net cash provided by operating activities")[0], -lab("Purchases of property and equipment")[0]
            flow = {"fcf_b": round((cf - cx) / 1e6, 3), "fcf_note": f"net cash provided by operating activities ${cf / 1000:,.1f}M less purchases of property and equipment ${cx / 1000:,.1f}M"}
        assert all(len(z) == 4 for z in (sa, gp, oi, e, sh, pre, tax)), quarter
        a = d.pop("adj_fy", None)
        y = fl(fy)
        d["fy_actual"] = {"fy": fy, "fy_label": y, "eps_normalized": a["eps"] if a else e[2], "eps_gaap": e[2], "revenue_usd_b": round(sa[2] / 1e6, 6), "diluted_shares_m": round(sh[2] / 1000, 3),
                          "normalization_note": a["note"] if a else f"{y} diluted EPS ${e[2]:.2f} from the {quarter} release", "op_margin": round(oi[2] / sa[2] * 100, 2),
                          "op_margin_note": f"{y} operating income ${oi[2] / 1000:,.1f}M / sales ${sa[2] / 1000:,.1f}M ({quarter} release)", "gross_margin": round(gp[2] / sa[2] * 100, 2),
                          "sales_growth": pct1(sa[3], sa[2]), "comps_pct": d.pop("comps_fy"), "stores": d.pop("stores_fy"), "tax_rate": round(tax[2] / pre[2], 4),
                          "tax_note": f"{y} effective rate: provision ${tax[2] / 1000:,.1f}M / income before income taxes ${pre[2] / 1000:,.1f}M", "other_expense_b": round((oi[2] - pre[2]) / 1e6, 5),
                          **flow}
    PR.append(d)
    return p


NOC = "CSK, acquired on July 11, 2008, is in the quarter and not in the year-ago quarter"
nd = "no dividend and no share repurchase; "
GP = {}
GP["OR14"] = prt("OR14", "0000898173-07-000047", 1, 2007, 6.8, "Comparable store sales for stores open at least one year increased 6.8%", nd + "new stores (1,687 at the quarter's end)", ["Total stores | 1,687 | 1,506"])
GP["OR15"] = prt("OR15", "0000898173-07-000066", 2, 2007, 2.0, "Comparable store sales for stores open at least one year increased 2.0% and 4.3% for the second quarter and first six months of 2007, respectively.",
                 nd + "44 net new stores in the quarter (1,731 at its end)", ["with the opening of 44 net new stores in the second quarter"])
GP["OR16"] = prt("OR16", "0000898173-07-000078", 3, 2007, 4.3, "Comparable store sales for stores open at least one year increased 4.3% for both the third quarter and first nine months of 2007.",
                 nd + "43 new stores in the quarter (1,774 at its end)", ["We opened 43 new stores during the quarter bringing our net new store total to 134 for the year."])
GP["OR17"] = prt("OR17", "0000898173-08-000011", 4, 2007, 2.1, "Comparable store sales for stores open at least one year increased 2.1% and 3.7% for the fourth quarter and year ended December 31, 2007, respectively",
                 nd + "190 new stores in 2007 (1,830 at its end)", ["We added 56 new stores in the fourth quarter bringing us to a total of 190 for the year."], notes={"comps_fy": 3.7, "stores_fy": "1,830 stores"})
GP["OR18"] = prt("OR18", "0001104659-08-025949", 1, 2008, -0.4, "Comparable store sales for stores open at least one year decreased 0.4% for the first quarter of 2008",
                 nd + "37 new stores in the quarter (1,867 at its end)", ["We opened 37 new stores during the first quarter and are on track to hit our revised target of 140 to 150 new stores in 2008"])
GP["OR19"] = prt("OR19", "0001104659-08-047516", 2, 2008, 3.4, "Comparable store sales for stores open at least one year increased 3.4% and 1.5% for the second quarter and first six months of 2008, respectively.",
                 nd + "51 new stores in the quarter (1,918 at its end, before the CSK stores)", ["In addition to opening 51 stores during the second quarter"])
ADJ = "Net income excluding acquisition[- ]related charges"
GP["OR20"] = prt("OR20", "0001104659-08-067181", 3, 2008, -0.8, "Consolidated comparable store sales for stores open at least one year decreased 0.8% for the third quarter of 2008",
                 nd + "37 new stores in the quarter and 1,342 acquired with CSK (3,277 at its end)", ["We opened 37 new stores and merged 16 CSK with O’Reilly stores during the third quarter."],
                 adj=(ADJ, 0.40), notes={"growth_note": NOC, "comps_note": "O'Reilly stores +1.5%, CSK stores -4.3% since July 11"})
quote(GP["OR20"], "Comparable store sales for O’Reilly stores open at least one year increased 1.5% for both the third quarter and first nine months of 2008. Comparable store sales for CSK stores open at least one year decreased 4.3%")
GP["OR21"] = prt("OR21", "0001193125-09-033757", 4, 2008, 4.0, "Consolidated comparable store sales for stores open at least one year increased 4.0% and 1.5% for the fourth quarter and year ended December 31, 2008, respectively.",
                 nd + "27 net new stores in the quarter, 51 CSK stores converted (3,285 stores at its end)", ["We opened 27 net, new stores, converted 51 CSK stores to the O’Reilly brand and merged 19 CSK stores with O’Reilly stores during the fourth quarter."],
                 adj=(ADJ, 0.37), notes={"growth_note": NOC, "comps_note": "O'Reilly stores +6.2%, CSK stores +0.8%", "comps_fy": 1.5, "stores_fy": "3,285 stores",
                                         "op_margin_note": "after a one-time charge of $9.6 million to conform the CSK vacation policy",
                                         "adj_fy": {"eps": 1.64, "note": "FY08 at the company's $1.64 excluding the charges of the CSK acquisition (reported $1.48; Q4 FY08 release)"}})
quote(GP["OR21"], "include a one-time charge of $9.6 million to conform the CSK team member vacation policy with the O’Reilly policy")
quote(GP["OR21"], "adjusted diluted earnings per share, excluding the impact of acquisition related charges in the third and fourth quarters of 2008, decreased 1.8% to $1.64")
quote(GP["OR21"], "Comparable store sales for O’Reilly stores open at least one year increased 6.2% and 2.6%")
assert row(GP["OR21"], ADJ)[-1] == 1.64 and TAB[F08]["eps"]["2008"] == 1.48
assert V[2]["eps_normalized"]["2008"] == 1.48       # the FY2008 10-K prints no adjusted EPS: the release's $1.64 stays (published before it)
V[2]["eps_normalized"]["2008"], V[2]["eps_sources"]["2008"] = 1.64, "OR21"
V[2]["sources"].append("OR21")
GP["OR22"] = prt("OR22", "0001193125-09-095529", 1, 2009, 5.7, "Consolidated comparable store sales for stores open at least one year increased 5.7% for the first quarter ended March 31, 2009.",
                 nd + "52 net new stores in the quarter, 93 CSK stores converted (3,337 stores at its end)", ["With the opening of 52 net new stores during the quarter, our total store count at March 31 grew to 3,337 stores",
                 "converted 93 CSK branded stores to the O’Reilly brand over the quarter"], adj=(ADJ, 0.47), notes={"growth_note": NOC, "comps_note": "O'Reilly stores +8.2%, CSK stores +1.5%"})
quote(GP["OR22"], "Comparable store sales for O’Reilly branded stores open at least one year increased 8.2% for the first quarter ended March 31, 2009. Comparable store sales for CSK branded stores open at least one year increased 1.5%")
GP["OR23"] = prt("OR23", "0001206774-09-001476", 2, 2009, 4.8, "we are pleased to report a solid consolidated comparable store sales increase of 4.8% for the quarter".replace("we are", "We are"),
                 nd + "50 new stores in the quarter, 41 CSK stores converted", ["We opened 50 new stores during the second quarter", "our conversion teams converted 41 other CSK branded stores to the O’Reilly Brand during the quarter"],
                 notes={"growth_note": NOC, "comps_note": "stores on the O'Reilly systems +6.1%, on the legacy CSK systems +2.1%", "eps_note": "$0.63 excluding the amortization of the CSK trade names"})
quote(GP["OR23"], "excluding the impact of the acquisition related charge during the second quarter, increased 31% to $0.63")
quote(GP["OR23"], "generated a comparable store sales increase of 6.1%")
quote(GP["OR23"], "achieved a third consecutive quarter of positive comparable store sales with a 2.1% increase")
GP["OR24"] = prt("OR24", "0001193125-09-217561", 3, 2009, 5.3, "These results were driven by a solid consolidated comparable store sales increase of 5.3%",
                 nd + "32 new stores in the quarter (3,415 at its end)", ["With the opening of 32 new stores in 16 states during the third quarter, our total store count grew to 3,415 stores"], adj=(ADJ, 0.63),
                 notes={"growth_note": "CSK is in the year-ago quarter from July 11, 2008", "comps_note": "stores on the O'Reilly systems +5.3%, on the CSK system +5.2%"})
quote(GP["OR24"], "Our comparable store sales increase for stores on the O’Reilly system of 5.3%")
quote(GP["OR24"], "The comparable store sales increase at the nonconverted stores still on the CSK system improved to 5.2%")
quote(GP["OR19"], "over 3,200 stores in 38 states")

# ── guides: EPS ranges are the field; comparable-store ranges and the next quarter's EPS are shown and drive nothing (no filing guides total sales or a margin) ──
GUIDES = []


def guide(sid, fy, doc, quotes, p=None, **kw):
    p = p or GP[sid]
    for k in ("eps_guide", "eps_guide_gaap"):
        if k in kw:                                # both ends of a range are printed together in one of the quoted sentences
            lo, hi = kw[k]
            assert any(f"${lo:.2f} to ${hi:.2f}" in q for q in quotes), (sid, k)
    GUIDES.append({"fy": fy, "published": SOURCES[sid]["published"], "source": sid, "doc": doc, "quotes": [quote(p, s) for s in quotes], **kw})


src("OR25", "0000898173-08-000001", "Q4 2007 comparable store sales (8-K item 7.01)", "fourth-quarter 2007 comparable store sales against the earlier guide")
guide("OR25", 2007, "comparable store sales release of January 9, 2008", ["Comparable store sales for stores open at least one year increased 2.1% and 3.7% for the fourth quarter and year ended December 31, 2007, respectively",
      "This compares to previously issued comparable store sales guidance of 4% to 6% for the fourth quarter and 4% to 4.5% for the year ended December 31, 2007.",
      "fell below expectations during the holiday shopping season"], p=path("0000898173-08-000001", "EX-99.1__*.rows.txt"),
      fy_words="fourth-quarter comparable store sales +2.1%, against a guide of 4% to 6%: sales 'fell below expectations during the holiday shopping season'")
guide("OR18", 2008, "Q1 FY08 release", ["The Company projects full-year earnings to range from $1.81 to $1.85 per share, which has been adjusted slightly downward from the original guidance provided on February 20, 2008 of $1.84 to $1.88 "
      "per share, with an expected comparable store sales increase of 3% to 5%.", "diluted earnings per share for the second quarter of 2008 will be approximately $0.47 to $0.51 with an expected comparable store sales increase of 3% to 5%"],
      eps_guide=[1.81, 1.85], eps_guide_note="lowered from $1.84-1.88; Q2 $0.47-0.51; comparable store sales +3% to +5% for the quarter and the year")
guide("OR19", 2008, "Q2 FY08 release", ["The Company estimates diluted earnings per share for the year ending December 31, 2008, to range from $1.50 to $1.54. Excluding the expected impact of one-time charges relating to the CSK acquisition of $0.07 per "
      "diluted share, adjusted earnings per share are expected to range from $1.57 to $1.61.", "is expected to dilute 2008 earnings by approximately $0.15 per diluted share", "for a combined Company range of 0% to 2%"],
      eps_guide=[1.57, 1.61], eps_guide_gaap=[1.50, 1.54],
      eps_guide_note="excluding one-time charges of the CSK acquisition, $1.50-1.54 with them; CSK dilutes the year by about $0.15; second-half comparable store sales 0% to +2% combined")
guide("OR20", 2008, "Q3 FY08 release", ["The Company estimates diluted earnings per share for the year ending December 31, 2008, to range from $1.45 to $1.49. Excluding the expected impact of acquisition charges related to CSK of $0.11 per diluted share, "
      "adjusted earnings per share are expected to range from $1.56 to $1.60.", "for a combined Company range of flat to 2%"], eps_guide=[1.56, 1.60], eps_guide_gaap=[1.45, 1.49],
      eps_guide_note="excluding acquisition charges, $1.45-1.49 with them; Q4 comparable store sales flat to +2% combined")
guide("OR21", 2009, "Q4 FY08 release", ["The Company estimates diluted earnings per share for the first quarter of 2009 to range from $0.35 to $0.39 and estimates diluted earnings per share for the year ended December 31, 2009, to range from $1.80 to $1.84.",
      "Excluding the expected impact of acquisition charges for trade names and trademarks related to CSK of $0.03 for the year ended December 31, 2009, adjusted earnings per share is expected to range from $1.83 to $1.87.",
      "Consolidated | 2.0% to 4.0% | 2.0% to 4.0%"], eps_guide=[1.83, 1.87], eps_guide_gaap=[1.80, 1.84],
      eps_guide_note="excluding the amortization of the CSK trade names, $1.80-1.84 with it; comparable store sales +2% to +4% for the first quarter and the year")
guide("OR22", 2009, "Q1 FY09 release", ["The Company estimates diluted earnings per share for the second quarter of 2009 to range from $0.50 to $0.54 and estimates diluted earnings per share for the year ended December 31, 2009, to range from $1.89 to $1.93.",
      "Excluding the expected impact of acquisition charges for trade names and trademarks related to CSK of $0.03 for the year ended December 31, 2009, adjusted earnings per share is expected to range from $1.92 to $1.96.",
      "Consolidated | 2.0% to 4.0% | 2.0% to 4.0%"], eps_guide=[1.92, 1.96], eps_guide_gaap=[1.89, 1.93],
      eps_guide_note="excluding the amortization of the CSK trade names, $1.89-1.93 with it; comparable store sales +2% to +4% for the second quarter and the year")
guide("OR23", 2009, "Q2 FY09 release", ["The Company estimates diluted earnings per share for the third quarter of 2009 to range from $0.53 to $0.57 and estimates diluted earnings per share for the year ended December 31, 2009, to range from $2.06 to $2.10.",
      "Excluding the expected impact of acquisition charges for trade names and trademarks related to the acquisition of CSK of $0.03 for the year ended December 31, 2009, adjusted diluted earnings per share is expected to range from $2.09 to $2.13.",
      "Consolidated | 3.0% to 5.0% | 3.0% to 5.0%"], eps_guide=[2.09, 2.13], eps_guide_gaap=[2.06, 2.10],
      eps_guide_note="excluding the amortization of the CSK trade names, $2.06-2.10 with it; comparable store sales +3% to +5% for the third quarter and the year")
guide("OR24", 2009, "Q3 FY09 release", ["The Company estimates diluted earnings per share for the fourth quarter of 2009 to range from $0.47 to $0.51 and estimates diluted earnings per share for the year ended December 31, 2009, to range from $2.18 to $2.22.",
      "Excluding the expected impact of acquisition charges for trade names and trademarks related to the acquisition of CSK of $0.03 for the year ended December 31, 2009, adjusted diluted earnings per share is expected to range from $2.21 to $2.25.",
      "Consolidated | 2.0% to 4.0%"], eps_guide=[2.21, 2.25], eps_guide_gaap=[2.18, 2.22],
      eps_guide_note="excluding the amortization of the CSK trade names, $2.18-2.22 with it; fourth-quarter comparable store sales +2% to +4%")
GUIDES.sort(key=lambda g: g["published"])

# ── the purchase of CSK Auto Corporation, each step from the first 8-K that states it: text only ──
DEAL = []


def deal(sid, acc, title, pat, txt, quotes):
    src(sid, acc, title, "the purchase of CSK Auto Corporation (text only)")
    DEAL.append({"published": SOURCES[sid]["published"], "source": sid, "text": txt, "quotes": [quote(path(acc, pat), s) for s in quotes]})


deal("OR26", "0000898173-08-000002", "proposal to acquire CSK Auto (8-K)", "EX-99.1__*.rows.txt", "a proposal to buy CSK Auto for $8.00 a share in cash, about $845 million with its debt, made on February 1, 2008",
     ["proposing to acquire all of the outstanding shares of CSK Auto Corporation (NYSE:CAO) common stock for $8.00 per share in cash", "The total transaction is valued at approximately $845 million, including the assumption of approximately $490 million of CSK debt."])
deal("OR27", "0000898173-08-000003", "standstill agreement with CSK Auto (8-K)", "EX-99.1__*.rows.txt", "a proposal to buy CSK Auto for $8.00 a share in cash; since February 7, 2008 a standstill agreement, and a place in CSK's sale process",
     ["it has entered into a Standstill Agreement with CSK Auto Corporation (NYSE: CAO) and will participate in CSK's previously announced process"])
deal("OR28", "0000898173-08-000022", "merger agreement with CSK Auto (8-K)", "EX-99.1__*.rows.txt",
     "an agreement of April 1, 2008 to buy CSK Auto for $11.00 of O'Reilly stock, subject to a collar, and $1.00 in cash a share, about $1.0 billion with its debt; 'modestly accretive' to 2009 EPS, savings of about $100 million a year from 2010",
     ["in a transaction valued at approximately $1.0 billion, including approximately $500 million of debt", "CSK shareholders will receive $11.00 of O’Reilly common stock, subject to a collar, plus $1.00 in cash for each share of CSK common stock",
      "the transaction will be modestly accretive to O’Reilly’s earnings per share in fiscal year 2009. Cost savings are expected to be approximately $100 million annually beginning in fiscal year 2010"])
deal("OR29", "0001104659-08-025324", "antitrust clearance for CSK Auto (8-K)", "EX-99.1__*.rows.txt", "an agreement of April 1, 2008 to buy CSK Auto for $11.00 of O'Reilly stock, subject to a collar, and $1.00 in cash a share; "
     "the antitrust waiting period ended early, completion expected in the summer of 2008",
     ["the Federal Trade Commission has granted early termination of the waiting period", "Completion of the acquisition, which is expected in the summer of 2008"])
deal("OR30", "0001193125-08-131985", "exchange offer for CSK Auto (8-K)", "EX-99.1__*.rows.txt", "an exchange offer for CSK Auto since June 11, 2008, 0.3673 to 0.4285 O'Reilly shares and $1.00 in cash a share, open to July 10, 2008",
     ["CSK stockholders will receive between 0.3673 and 0.4285 shares of O’Reilly common stock plus $1.00 in cash", "The exchange offer is scheduled to expire at 12:00 midnight, New York City time, on Thursday, July 10, 2008"])
deal("OR31", "0001193125-08-149844", "completion of the CSK Auto acquisition (8-K)", "8-K__*.rows.txt", "CSK Auto acquired on July 11, 2008",
     ["whereupon the merger of Purchaser with and into CSK became effective, with CSK continuing as the surviving corporation and as an indirect wholly owned subsidiary of O’Reilly"])
deal("OR32", "0001193125-08-152112", "credit agreement (8-K)", "8-K__*.rows.txt", "CSK Auto acquired on July 11, 2008; a new asset-based credit facility of $1.2 billion the same day",
     ["On July 11, 2008, O’Reilly Automotive, Inc. (“O’Reilly”) entered into a Credit Agreement"])
assert re.search(r"\$1\.2 billion|\$1,200,000,000", text(path("0001193125-08-152112", "8-K__*.rows.txt"))[0])

# ── Yahoo's prices, its one factor after the range undone, against the 10-Ks' tables of quarterly high and low sale prices and the S-8s of 2009 ──
FX = retro_tool.split_factor(chart, "2009-12-31")
EFF = {"1999-11-30": 2.0, "2005-06-15": 2.0}         # the two-for-one splits inside the window: the older tables print the shares of their own time
CHK, WORST = {}, []
TABLES = {F98: (4, [1998, 1997]), F00: (2, [2000, 1999]), F02: (2, [2002, 2001]), F04: (2, [2004, 2003]), F06: (1, [2006, 2005]), F08: (1, [2008, 2007])}


def fig(t):
    """'26-3/8', '30 1/2', '22-3/5' or '27.19'"""
    m = re.fullmatch(r"(\d+)(?:[- ](\d+)/(\d+))?(\.\d+)?", t.strip())
    return int(m[1]) + (int(m[2]) / int(m[3]) if m[2] else 0) + (float(m[4]) if m[4] else 0)


for sid, (div, ys) in TABLES.items():
    p = P[sid]
    ln = text(p)[1]
    hd = max(i for i, x in enumerate(ln) if re.sub(r"[\s|]+", " ", x).strip() == "High Low High Low")
    for k, name in enumerate(("First Quarter", "Second Quarter", "Third Quarter", "Fourth Quarter")):
        x = next(x for x in ln[hd:hd + 12] if x.strip().startswith(name))
        CHECK.setdefault(p, []).append(re.sub(r"\s+", " ", x).strip())
        c = [fig(t) for t in re.findall(r"\d+(?:[- ]\d+/\d+)?(?:\.\d+)?", x.replace(name, ""))]
        assert len(c) == 4, (sid, x)
        for j, y in enumerate(ys):
            q = [PX[d] for d in TDAYS if d[:4] == str(y) and (int(d[5:7]) - 1) // 3 == k]
            for lab_, got, want in (("high", max(z[0] for z in q) * FX, c[2 * j] / div), ("low", min(z[1] for z in q) * FX, c[2 * j + 1] / div)):
                WORST.append((round(abs(got - want), 3), f"{y} Q{k + 1} {lab_}", round(got, 2), round(want, 4)))
off_ = [w for w in WORST if w[0] > 0.011]
print(len(WORST), "quarterly highs and lows, 1997-2008; off by more than a cent:", off_)
assert len(WORST) == 96 and len(off_) == 2
CHK["quarterly high and low sale prices, 1997-2008 (10-Ks)"] = f"{len(WORST) - len(off_)} of {len(WORST)} within a cent; exceptions: " + "; ".join(f"{b} {c} against {d}" for _, b, c, d in off_)
for acc, day, want, k in (("0001193125-09-050961", "2009-03-10", 33.75, "close"), ("0001193125-09-115404", "2009-05-18", 36.54, "mid")):
    p = path(acc, "S-8__*.rows.txt")
    quote(p, f"on {MON[int(day[5:7]) - 1]} {int(day[8:])}, 2009, as reported by the Nasdaq Global Select Market")
    assert f"${want:.2f}" in text(p)[0]
    h, l, c = (z * FX for z in PX[day])
    got = c if k == "close" else (h + l) / 2
    assert abs(got - want) < 0.011, (day, got)
    CHK[f"S-8 price for {day}"] = f"${want:.2f} printed, {'close' if k == 'close' else 'average of high and low'} {got:.2f}"

OUT = {"_doc": "Dated facts for the ORLY retrospectives (retro/README.md, 'ORLY'). Generated by retro/generators/orly/gen_orly.py from the company's filings; do not edit by hand.",
       "ticker": "ORLY", "cik": f"{CIK:010d}", "sources": dict(sorted(SOURCES.items(), key=lambda x: int(x[0][2:]))), "rule_t": RT, "history_vintages": V, "prints": PR,
       "guides": GUIDES, "deal": DEAL, "dividends": [], "events": [], "company_names": [], "price_check_usd": CHK}
js = json.dumps(OUT, ensure_ascii=False, indent=1) + "\n"
json.dump(CHECK, open(os.path.join(SP, "checklist_orly.json"), "w"), ensure_ascii=False, indent=1)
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
    print(p["quarter"], p["published"], p["release_time"][:28], p["sales_b"], p["sales_pct"], "comp", p["comps_pct"], "gm", p["gross_margin"], p["gross_margin_bp"], "om", p["op_margin"], p["op_margin_bp"],
          "inv", p["inventory_pct"], p["inventory_gap_pp"], "eps", p["eps_q"], p["eps_q_prior"], p["diluted_shares_m"], p["cash_b"])
    if "fy_actual" in p:
        print("   ", p["fy_actual"])
for v in V:
    print({k: x for k, x in v.items() if k not in ("normalization", "eps_sources")})
for g in GUIDES + DEAL:
    print(g["published"], g.get("eps_guide") or g.get("text") or g.get("fy_words"))
