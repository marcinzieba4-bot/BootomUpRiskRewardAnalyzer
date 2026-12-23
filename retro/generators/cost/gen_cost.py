#!/usr/bin/env python3
"""Generate retro/facts/COST.json (2008-2009) from Costco Wholesale Corporation's own filings (edgar.py's converted documents).

Every figure is read from its own labelled row of a named filing; every rate, margin, change and rule-T value is computed, never
typed; every quoted sentence is asserted present in its own filing word for word and written to the verbatim checklist
(retro/tools/verbatim.py). Only filings public by CUT are cited. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 909832 <dir>
    python3 retro/tools/edgar.py fetch 909832 <dir> --from 1996-01-01 --to 2006-08-31 --forms 10-K 10-K405 10-K/A
    python3 retro/tools/edgar.py fetch 909832 <dir> --from 2006-09-01 --to 2010-01-31 --forms 8-K 10-K 10-Q 10-K/A

    python3 -I retro/generators/cost/gen_cost.py --filings <dir> [--out retro/facts/COST.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_cost.json

To extend the sheet: add the new filings to SRC, a vintage() per 10-K and a prt() per release, and move CUT.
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
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "COST.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT = "2009-12-31"
CIK = 909832
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("COST")
_off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
CLOSE = {dt.datetime.fromtimestamp(t + _off, dt.timezone.utc).date().isoformat(): c for t, c in zip(chart["timestamp"], _q["close"])
         if c is not None}
TDAYS = sorted(CLOSE)
CHECK, TEXT = {}, {}

# ── sources: id -> (accession, document pattern, title, what it supports) ──
SRC = {
    "CO1": ("0000912057-01-540243", "10-K405__*.rows.txt", "Costco FY2001 10-K405",
            "fiscal 1999 net income without the two charges ($1.18 per diluted share)"),
    "CO2": ("0001193125-05-223245", "10-K__*.rows.txt", "Costco FY2005 10-K",
            "ten-year selected data, fiscal 1996-2005: net sales, membership fees, merchandise costs, operating income, diluted EPS and shares"),
    "CO3": ("0001193125-06-238399", "10-K__*.rows.txt", "Costco FY2006 10-K",
            "five-year selected data, fiscal 2002-2006; fiscal 2005 EPS without its non-recurring items ($2.04)"),
    "CO4": ("0001193125-07-070474", "10-Q__*.rows.txt", "Costco Q2 FY2007 10-Q", "the unusual items of the second quarter of fiscal 2007, line by line"),
    "CO5": ("0001193125-07-136818", "10-Q__*.rows.txt", "Costco Q3 FY2007 10-Q", "the unusual items of the third quarter of fiscal 2007, line by line"),
    "CO6": ("0001193125-07-078788", "EX-99.1__*.rows.txt", "Costco 8-K, dividend of April 10, 2007", "the quarterly dividend raised to $.145"),
    "CO7": ("0001193125-07-215721", "EX-99.1__*.rows.txt", "Costco Q4 FY2007 results (8-K earnings release)",
            "Q4 FY07 and fiscal 2007 results; fiscal 2007 EPS without its non-recurring items ($2.63)"),
    "CO8": ("0001193125-07-225805", "10-K__*.rows.txt", "Costco FY2007 10-K",
            "five-year selected data, fiscal 2003-2007; the unusual items of fiscal 2007; segments, balance sheet, cash flow, business and risk text"),
    "CO9": ("0001193125-07-264245", "EX-99.1__*.rows.txt", "Costco Q1 FY2008 results (8-K earnings release)", "Q1 FY08 results"),
    "CO10": ("0001193125-08-046951", "EX-99.1__*.rows.txt", "Costco Q2 FY2008 results (8-K earnings release)", "Q2 FY08 results"),
    "CO11": ("0001193125-08-095934", "EX-99.1__*.rows.txt", "Costco 8-K, dividend of April 29, 2008", "the quarterly dividend raised to $.16"),
    "CO12": ("0001193125-08-124049", "EX-99.1__*.rows.txt", "Costco Q3 FY2008 results (8-K earnings release)", "Q3 FY08 results"),
    "CO13": ("0001193125-08-155601", "EX-99.1__*.rows.txt", "Costco 8-K, earnings outlook of July 23, 2008",
             "Q4 FY08 EPS expected 'well below' $1.00 (words); an additional $1 billion repurchase authorization"),
    "CO14": ("0001193125-08-207856", "EX-99.1__*.rows.txt", "Costco Q4 FY2008 results (8-K earnings release)", "Q4 FY08 and fiscal 2008 results"),
    "CO15": ("0001193125-08-211709", "10-K__*.rows.txt", "Costco FY2008 10-K",
             "five-year selected data, fiscal 2004-2008; segments, balance sheet, cash flow, business and risk text"),
    "CO16": ("0001193125-08-251614", "EX-99.1__*.rows.txt", "Costco Q1 FY2009 results (8-K earnings release)", "Q1 FY09 results"),
    "CO17": ("0001193125-09-044230", "EX-99.1__*.rows.txt", "Costco Q2 FY2009 results (8-K earnings release)", "Q2 FY09 results"),
    "CO18": ("0001193125-09-092329", "EX-99.1__*.rows.txt", "Costco 8-K, dividend of April 28, 2009", "the quarterly dividend raised to $.18"),
    "CO19": ("0001193125-09-119763", "EX-99.1__*.rows.txt", "Costco Q3 FY2009 results (8-K earnings release)", "Q3 FY09 results"),
    "CO20": ("0001193125-09-208963", "10-K__*.rows.txt", "Costco Q4 FY2009 results and FY2009 10-K",
             "five-year selected data, fiscal 2005-2009; the fourth quarter in the quarterly table; segments, balance sheet, cash flow, "
             "business and risk text"),
    "CO21": ("0001193125-09-250281", "EX-99.1__*.rows.txt", "Costco Q1 FY2010 results (8-K earnings release)", "Q1 FY10 results"),
}


def path(sid):
    acc, pat = SRC[sid][:2]
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (sid, hits)
    return hits[0]


def text(sid):
    if sid not in TEXT:
        with open(path(sid), encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[sid] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
    return TEXT[sid]


def quote(sid, s):
    """A sentence or fragment, word for word in its filing (whitespace collapsed); added to the checklist."""
    assert re.sub(r"\s+", " ", s) in text(sid)[0], (sid, s[:160])
    CHECK.setdefault(path(sid), []).append(s)
    return s


def when(sid):
    """(published, words) by the acceptance-time rule (retro/tools/edgar.py's)."""
    t = dt.datetime.fromisoformat(ROWS[SRC[sid][0]][1].replace("Z", "+00:00")).astimezone(ET)
    d = t.date().isoformat()
    if t.strftime("%H:%M:%S") == "00:00:00":
        return d, f"accepted {d} (EDGAR gives the date only; treated as before the open)"
    hm = t.strftime("%H:%M")
    if hm >= "16:00":
        return min(x for x in TDAYS if x > d), f"accepted {d} {hm} ET (after the close), so dated the next trading day"
    return d, f"accepted {d} {hm} ET ({'before the open' if hm < '09:30' else 'during market hours'})"


PUB = {s: when(s)[0] for s in SRC}
assert all(p <= CUT for p in PUB.values())


def num(t):
    t = t.replace(",", "").replace("$", "").strip()
    if t in ("—", "–", "-"):
        return 0
    neg = t.startswith("(")
    v = float(t.strip("()% ").rstrip(")"))
    v = -v if neg else v
    return int(v) if v == int(v) and "." not in t else v


def row(sid, label, start=None, nth=0, n=None):
    """The figures of the nth row whose first cell is label, after the line containing start; footnote marks dropped."""
    lines = text(sid)[1]
    i0 = 0
    if start:
        i0 = next(i for i, l in enumerate(lines) if start in l)
    hits = [l for l in lines[i0:] if l.split(" | ")[0].strip() == label and " | " in l]
    assert len(hits) > nth, (sid, label, start, nth)
    CHECK.setdefault(path(sid), []).append(hits[nth])
    cells = [c for c in (x.strip() for x in hits[nth].split(" | ")[1:]) if c and not re.fullmatch(r"\([a-z]\)|\)%|\)", c) and not re.fullmatch(r"\)\([a-z]\)", c)]
    out = [num(c) for c in cells]
    assert n is None or len(out) == n, (sid, label, out)
    return out


pct = lambda a, b: (b / a - 1) * 100
r1, r2 = lambda x: round(x + 0.0, 1), lambda x: round(x + 0.0, 2)
sources = {}
for s, (acc, _, title, sup) in SRC.items():
    d, words = when(s)
    sources[s] = {"published": d, "title": title, "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}-index.htm",
                  "supports": sup, "filed": words}

# ── annual data of each 10-K ──
def annual(sid, years, start, unit, shares_label=None):
    k = len(years)
    get = lambda lab: dict(zip(years, row(sid, lab, start, n=k)))
    return {"ns": {y: v * unit for y, v in get("Net sales").items()}, "mf": {y: v * unit for y, v in get("Membership fees").items()},
            "cogs": {y: v * unit for y, v in get("Merchandise costs").items()}, "op": {y: v * unit for y, v in get("Operating income").items()}}


Y = {"CO2": list(range(2005, 1995, -1)), "CO3": list(range(2006, 2001, -1)), "CO8": list(range(2007, 2002, -1)),
     "CO15": list(range(2008, 2003, -1)), "CO20": list(range(2009, 2004, -1))}
AN = {s: annual(s, Y[s], "SELECTED CONSOLIDATED FINANCIAL DATA" if s == "CO2" else "SELECTED FINANCIAL DATA", 1000 if s == "CO20" else 1) for s in Y}
EPS = {"CO2": dict(zip(Y["CO2"], row("CO2", "Income before cumulative effect of accounting change", "Per Share Data—Diluted", n=10))),
       "CO3": dict(zip(Y["CO3"], row("CO3", "Net income per diluted share", "SELECTED FINANCIAL DATA", n=5))),
       "CO8": dict(zip(Y["CO8"], row("CO8", "Net income per diluted share", "SELECTED FINANCIAL DATA", n=5))),
       "CO15": dict(zip(Y["CO15"], row("CO15", "Net income per diluted common share", "SELECTED FINANCIAL DATA", n=5))),
       "CO20": dict(zip(Y["CO20"], row("CO20", "Net income per diluted common share", "SELECTED FINANCIAL DATA", n=5)))}
SHARES = {"CO2": dict(zip(Y["CO2"], row("CO2", "Shares used in calculation (in thousands)", "Per Share Data—Diluted", n=10)))}
STMT = {"CO8": "CONSOLIDATED STATEMENTS OF INCOME", "CO15": "CONSOLIDATED STATEMENTS OF INCOME", "CO20": "CONSOLIDATED STATEMENTS OF INCOME"}


def stmt_start(sid):
    """the first line of the annual statement of income (the title followed by the REVENUE rows)."""
    lines = text(sid)[1]
    i = next(i for i, l in enumerate(lines) if l.strip().upper() == "CONSOLIDATED STATEMENTS OF INCOME" and any(x.strip() == "REVENUE" for x in lines[i:i + 8]))
    return i


def stmt(sid, label, nth=0, n=3):
    lines = text(sid)[1][stmt_start(sid):]
    hits = [l for l in lines if l.split(" | ")[0].strip() == label and " | " in l]
    CHECK.setdefault(path(sid), []).append(hits[nth])
    v = [num(c) for c in hits[nth].split(" | ")[1:]]
    assert len(v) == n, (sid, label, v)
    return v


for sid, yy in (("CO8", [2007, 2006, 2005]), ("CO15", [2008, 2007, 2006]), ("CO20", [2009, 2008, 2007])):
    u = 1000 if sid == "CO20" else 1
    assert [v * u for v in stmt(sid, "Net sales")] == [AN[sid]["ns"][y] for y in yy], sid
    assert [v * u for v in stmt(sid, "Operating income")] == [AN[sid]["op"][y] for y in yy], sid
    # the first "Diluted" row is EPS, the second the shares (thousands)
    assert stmt(sid, "Diluted") == [EPS[sid][y] for y in yy], sid
    SHARES[sid] = dict(zip(yy, stmt(sid, "Diluted", nth=1)))

# ── the company's figures without listed one-offs (the ACN rule), each from the latest filing that publishes it by the vintage ──
q99 = quote("CO1", "Excluding the impact of these two charges, net income in fiscal 1999 would have been $545,321, or $1.18 per diluted share")
q05 = quote("CO3", "Exclusive of these items, fiscal 2005 earnings were $2.04 per diluted share")
q07 = quote("CO7", "net income for the 2007 fiscal year would have been $1.20 billion, or $2.63 per diluted share")
q07b = quote("CO15", "Exclusive of these items, earnings in 2007 were $2.63 per diluted share")
q07c = quote("CO20", "Exclusive of these items, earnings in 2007 were $2.63 per diluted share")

# the unusual items of fiscal 2007 on their lines (FY2007 10-K), and of its second and third quarters (the 10-Qs of the year)
UN = {k: row("CO8", k, "Fiscal 2007 (amounts in thousands)", n=5)[-1] for k in ("Net sales", "Membership fees", "Merchandise costs", "Operating income", "Income before income taxes")}
adj07 = {"ns": AN["CO8"]["ns"][2007] - UN["Net sales"], "mf": AN["CO8"]["mf"][2007] - UN["Membership fees"],
         "cogs": AN["CO8"]["cogs"][2007] + UN["Merchandise costs"], "op": AN["CO8"]["op"][2007] - UN["Operating income"]}
assert row("CO8", "Net sales, as adjusted", "Net Sales", n=3)[0] == adj07["ns"]


def q_items(sid, k):
    st = "Sales returnReserve"          # the quarter's own table (the first of the two in the Q3 10-Q)
    ns, mc, sg = (row(sid, lab, st, n=k)[-1] for lab in ("Net sales", "Merchandise costs", "SG&A"))
    return {"ns": -ns, "mf": 0, "cogs": mc, "op": -(ns + mc + sg)}      # added to the reported figures


IT2, IT3 = q_items("CO4", 4), q_items("CO5", 3)
IT4 = {"ns": 0, "mf": -UN["Membership fees"], "cogs": 0, "op": -UN["Membership fees"]}
assert IT2["ns"] + IT3["ns"] == -UN["Net sales"] and IT2["cogs"] + IT3["cogs"] == UN["Merchandise costs"]
assert IT2["op"] + IT3["op"] + IT4["op"] == -UN["Operating income"], "the quarters' items add up to the year's"

# ── rule T over fiscal 1998-2007: each change from the latest 10-K published by 2008-01-04 that reports both years ──
rt_src = {y: ("CO2" if y <= 2002 else "CO3" if y == 2003 else "CO8") for y in range(1998, 2008)}
comps = {}
for y, v in zip(Y["CO8"], row("CO8", "Total", "Increase in comparable warehouse sales(2)", n=5)):
    comps[y] = (v, "CO8")
comps[2002] = (row("CO3", "Total", "Increase in comparable warehouse sales", n=5)[-1], "CO3")
quote("CO1", "increased at a 4% annual rate in fiscal 2001 compared to an 11% annual rate during fiscal 2000")
quote("CO1", "increased at an 11% annual rate in fiscal 2000 compared to a 10% annual rate during fiscal 1999")
comps[2001], comps[2000], comps[1999] = (4, "CO1"), (11, "CO1"), (10, "CO1")
SRC["CO22"] = ("0000912057-99-007381", "10-K__1", "Costco FY1999 10-K", "comparable sales of fiscal 1999 and 1998")
d, words = when("CO22")
sources["CO22"] = {"published": d, "title": SRC["CO22"][2], "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/000091205799007381/0000912057-99-007381-index.htm",
                   "supports": SRC["CO22"][3], "filed": words}
PUB["CO22"] = d
quote("CO22", "increased at a 10% annual rate in fiscal 1999 compared to an 8% annual rate during fiscal 1998")
comps[1998] = (8, "CO22")
rt = {k: {"unit": u, "lower_is_better": False, "values": {}, "raw": {}} for k, u in
      (("comps", 1), ("gross_margin", 10), ("sales", 1), ("membership", 1), ("op_margin", 10))}
for y in range(1998, 2008):
    s = rt_src[y]
    a, b = {k: AN[s][k][y - 1] for k in ("ns", "mf", "cogs", "op")}, {k: AN[s][k][y] for k in ("ns", "mf", "cogs", "op")}
    if y == 2007:
        b = adj07                 # the company's figures without the unusual items (the LOW rule for the threshold history)
    k = str(y)
    rt["comps"]["values"][k], rt["comps"]["raw"][k] = float(comps[y][0]), {"comps": comps[y][0], "source": comps[y][1]}
    for name in ("gross_margin", "sales", "membership", "op_margin"):
        rt[name]["raw"][k] = {"prior": a, "year": b, "source": s}
    rt["sales"]["values"][k] = r2(pct(a["ns"], b["ns"]))
    rt["membership"]["values"][k] = r2(pct(a["mf"], b["mf"]))
    rt["gross_margin"]["values"][k] = r1(((b["ns"] - b["cogs"]) / b["ns"] - (a["ns"] - a["cogs"]) / a["ns"]) * 1e4)
    rt["op_margin"]["values"][k] = r1((b["op"] / b["ns"] - a["op"] / a["ns"]) * 1e4)
for k, t in rt.items():
    v = sorted(t["values"].values())
    med, worst, best, u = (v[4] + v[5]) / 2, v[0], v[-1], t["unit"]
    r = lambda x: math.floor(x / u + 0.5) * u
    t["thresholds"] = dict(zip(("BEAR", "BASE", "BULL", "XBULL"), (r(worst - (med - worst)), r(worst), r(med), r(best))))

# ── history vintages ──
GN = {"us": "United States", "ca": "Canada", "oi": "Other International"}


def vintage(sid, fy, src_of, norm, extra_eps, company_eps, why_bits, cash, unit, prior_total):
    yrs = [str(y) for y in range(fy - 9, fy + 1)]
    eps = {y: EPS[src_of[int(y)]][int(y)] for y in yrs}
    eps.update({str(y): v for y, (v, _) in company_eps.items() if str(y) in eps})
    ish = {y: ("CO2" if int(y) <= 2004 else sid if int(y) in SHARES[sid] else {2005: "CO8", 2006: "CO15"}[int(y)]) for y in yrs}
    rev = {y: round(AN[src_of[int(y)]]["ns"][int(y)] / 1e6, 6) for y in yrs}
    u = unit
    seg = row(sid, "Total revenue", f"Year Ended {year_end_words(fy)}", n=4)
    seg0 = row(sid, "Total revenue", f"Year Ended {year_end_words(fy - 1)}", n=4)
    assert sum(seg[:3]) == seg[3]
    a = AN[sid]
    base = adj07 if fy == 2007 else {k: a[k][fy] for k in ("ns", "mf", "cogs", "op")}
    pt, tax = stmt(sid, "INCOME BEFORE INCOME TAXES")[0] * u, stmt(sid, "Provision for income taxes")[0] * u
    pt_adj = pt - (UN["Income before income taxes"] if fy == 2007 else 0)
    cfo = row(sid, "Net cash provided by operating activities", n=3)[0] * u
    capline = next(l for l in text(sid)[1] if l.startswith("Additions to property and equipment"))
    CHECK.setdefault(path(sid), []).append(capline)
    capex = -num(capline.split(" | ")[1]) * u
    c1, c2 = (row(sid, lab, n=2)[0] * u for lab in ("Cash and cash equivalents", "Short-term investments"))
    debt = row(sid, "Long-term debt, excluding current portion", n=5)[0] * u
    end = row(sid, "End of Year", n=5)
    exc = " without the fiscal 2007 unusual items (the 10-K's 'as adjusted')" if fy == 2007 else ""
    return {
        "published": PUB[sid], "published_note": f"FY{fy} 10-K", "fiscal_year": "ends on the Sunday nearest August 31",
        "fy_label": f"FY{fy % 100:02d}", "sources": sorted({sid, *[src_of[int(y)] for y in yrs], *[ish[y] for y in yrs], *[s for y, (_, s) in company_eps.items() if str(y) in eps]},
                                                          key=lambda s: int(s[2:])),
        "company": "Costco Wholesale Corporation", "exchange": "Nasdaq", "business_line": "membership warehouses",
        "eps_normalized": eps, "eps_sources": {y: (company_eps[int(y)][1] if int(y) in company_eps else src_of[int(y)]) for y in yrs},
        "eps_gaap": {y: EPS[src_of[int(y)]][int(y)] for y in yrs},
        "revenue_usd_b": rev, "diluted_shares_m": {y: round(SHARES[ish[y]][int(y)] / 1000, 3) for y in yrs}, "shares_sources": ish,
        "normalization": norm,
        "fiscal_year_ends": {str(fy): FYE[fy], str(fy - 1): FYE[fy - 1]},
        "prev_fy_op_margin": r2(base["op"] / base["ns"] * 100),
        "prev_fy_op_margin_note": f"FY{fy % 100:02d} operating income over net sales ({sid})" + exc,
        "prev_fy_pretax_margin": r2(pt_adj / base["ns"] * 100), "prev_fy_pretax_margin_note": f"FY{fy % 100:02d} income before income taxes over net sales ({sid})" + exc,
        "prev_fy_sales_growth": r1(pct(a["ns"][fy - 1], base["ns"])), "prev_fy_comps": prior_total,
        "prev_fy_warehouses": end[0],
        "tax_rate": round(tax / pt, 4), "tax_note": f"FY{fy % 100:02d} provision over income before income taxes ({sid})",
        "groups": [[n, round(x * u / 1e6, 3), r1(pct(x0, x))] for n, x, x0 in zip(GN.values(), seg[:3], seg0[:3])],
        "groups_basis": f"FY{fy % 100:02d} total revenue by segment (net sales and membership fees)",
        "cash_b": round((c1 + c2) / 1e6, 3), "debt_b": round(debt / 1e6, 3), "fcf_b": round((cfo - capex) / 1e6, 3),
        "fcf_note": "operating cash flow less additions to property and equipment",
        "why": why_bits, "cash_return_text": cash, "margin_signal_name": "Operating margin change",
        "raw": {"year": base, "pretax": pt, "pretax_as_used": pt_adj, "tax": tax, "cfo": cfo, "capex": capex, "warehouses": end},
    }


def year_end_words(fy):
    d = dt.date.fromisoformat(FYE[fy])
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def fye(n):
    """the Sunday nearest August 31 of calendar year n"""
    a = dt.date(n, 8, 31)
    return min((a + dt.timedelta(days=k) for k in range(-3, 4)), key=lambda d: d.weekday() != 6).isoformat()


FYE = {n: fye(n) for n in range(1997, 2010)}
quote("CO8", "Our fiscal year ends on the Sunday closest to the end of August.")
quote("CO15", "Our fiscal year ends on the Sunday closest to August 31.")
quote("CO20", "Our fiscal year ends on the Sunday closest to August 31.")
for n in range(1996, 2006):          # every year end the ten-year table prints
    d = dt.date.fromisoformat(fye(n))
    quote("CO2", f"Ended{d.strftime('%B')} {d.day},{d.year}")
for sid, yy in (("CO8", (2007, 2006)), ("CO15", (2008,)), ("CO20", (2009,))):
    for n in yy:
        quote(sid, f"Year Ended {year_end_words(n)}")


def why(sid, low, comp, clubs):
    a = quote(sid, f"We operate membership warehouses based on the concept that offering our members {low}low prices on a limited selection of nationally "
              "branded and selected private-label products in a wide range of merchandise categories will produce high sales volumes and rapid inventory turnover")
    b = quote(sid, "Our industry is highly competitive, based on factors such as price, merchandise quality and selection, warehouse location and member service")
    c = quote(sid, "such as Wal-Mart’s Sam’s Club and BJ’s Wholesale Club, we compete with a wide range of national and regional retailers and wholesalers")
    e = quote(sid, comp)
    y = SRC[sid][2].split()[-2] + " 10-K"
    return (f"A membership warehouse operator (the {y}: '{a}'). '{b}'; next to other membership warehouse operators '{c}', '{e}'. "
            f"Its risk factors: '{quote(sid, clubs)}'")


ecom = "including supermarkets, supercenters, general merchandise chains, specialty chains, gasoline stations, as well as electronic commerce businesses"
S07 = {**{y: "CO2" for y in range(1998, 2002)}, 2002: "CO3", **{y: "CO8" for y in range(2003, 2008)}}
S08 = {**{y: "CO2" for y in range(1999, 2002)}, 2002: "CO3", 2003: "CO8", **{y: "CO15" for y in range(2004, 2009)}}
S09 = {2000: "CO2", 2001: "CO2", 2002: "CO3", 2003: "CO8", 2004: "CO15", **{y: "CO20" for y in range(2005, 2010)}}
n99 = f"FY99 $1.18, the company's figure without that year's asset provision and accounting change ('{q99}', CO1; $0.86 reported)"
n05 = f"FY05 $2.04, without its non-recurring items ('{q05}', CO3; $2.18 reported)"
n07 = "FY07 $2.63, without its {w} items ('{q}', {s}; $2.37 reported)"
base_note = "diluted EPS, each year from the latest 10-K that reports it; "
vintages = [
    vintage("CO8", 2007, S07, base_note + "; ".join([n99, n05, n07.format(w="non-recurring", q=q07, s="CO7")]), None,
            {1999: (1.18, "CO1"), 2005: (2.04, "CO3"), 2007: (2.63, "CO7")},
            why("CO8", "very ", ecom, "Higher interest rates, energy costs, inflation, levels of unemployment, healthcare costs, fluctuations of certain commodity prices, consumer debt levels, and other economic factors could adversely affect demand for our products and services"),
            f"'{quote('CO8', 'We repurchased 36.4 million shares of our common stock, expending approximately $1.98 billion at an average cost of $54.39 per share')}' (FY2007 10-K)",
            1, comps[2007][0]),
    vintage("CO15", 2008, S08, base_note + "; ".join([n99, n05, n07.format(w="unusual", q=q07b, s="CO15")]) +
            "; FY08 as reported ($2.89, a LIFO charge and a litigation settlement left in)", None,
            {1999: (1.18, "CO1"), 2005: (2.04, "CO3"), 2007: (2.63, "CO15")},
            why("CO15", "", ecom, "Higher interest rates, energy costs, inflation, levels of unemployment, healthcare costs, consumer debt levels, unsettled financial markets, and other economic factors could adversely affect demand for our products and services"),
            f"'{quote('CO15', 'We repurchased 13.8 million shares of our common stock, at an average cost of $64.22 per share, totaling approximately $886.9 million')}' (FY2008 10-K)",
            1, row("CO15", "Total", "Increase in comparable warehouse sales(2)", n=5)[0]),
    vintage("CO20", 2009, S09, base_note + "; ".join([n05, n07.format(w="unusual", q=q07c, s="CO20")]) +
            "; FY08 and FY09 as reported ($2.89 and $2.47)", None,
            {2005: (2.04, "CO3"), 2007: (2.63, "CO20")},
            why("CO20", "", ecom + ", such as Amazon", "Higher interest rates, energy costs, inflation, levels of unemployment, healthcare costs, consumer debt levels, unsettled financial markets, weaknesses in housing and real estate markets, reduced consumer confidence, changes related to government fiscal and tax policies and other economic factors could adversely affect demand for our products and services"),
            f"'{quote('CO20', 'We repurchased 895,000 shares of our common stock, at an average cost of $63.84 per share, totaling approximately $57')}' million (FY2009 10-K)",
            1000, -4),
]
quote("CO20", "attributable to a 4% decrease in comparable sales")

# ── prints ──
def prt(sid, q, fy, weeks, cols, cur, prior, comps_v, comps_ex, wh, plan, nxt, eps, note, unit=1, adj0=None, adj1=None, why_adj="", extra=(), start=None, mf_note=""):
    """cur/prior: column indexes of the quarter and its year-ago quarter in the statement of income."""
    g = lambda lab, nth=0: row(sid, lab, start, nth=nth, n=cols)
    raw = {}
    for k, lab in (("ns", "Net sales"), ("mf", "Membership fees"), ("cogs", "Merchandise costs"), ("op", "Operating income")):
        v = g(lab)
        raw[k], raw[k + "0"] = v[cur] * unit, v[prior] * unit
    e, sh = g("Diluted"), g("Diluted", 1)
    raw.update(eps=e[cur], eps0=e[prior], shares=sh[cur])
    A0 = adj0 or {"ns": 0, "mf": 0, "cogs": 0, "op": 0}
    A1 = adj1 or {"ns": 0, "mf": 0, "cogs": 0, "op": 0}
    return finish(sid, q, fy, weeks, raw, A0, A1, comps_v, comps_ex, wh, plan, nxt, eps, note, why_adj, extra, mf_note)


def finish(sid, q, fy, weeks, raw, A0, A1, comps_v, comps_ex, wh, plan, nxt, eps, note, why_adj, extra, mf_note):
    u, v = ({k: raw[k] + A1[k] for k in ("ns", "mf", "cogs", "op")},
            {k: raw[k + "0"] + A0[k] for k in ("ns", "mf", "cogs", "op")})
    gm, gm0 = (u["ns"] - u["cogs"]) / u["ns"] * 100, (v["ns"] - v["cogs"]) / v["ns"] * 100
    om, om0 = u["op"] / u["ns"] * 100, v["op"] / v["ns"] * 100
    p = {"quarter": f"Q{q} FY{fy % 100:02d}", "q": q, "fy": fy, "published": PUB[sid], "source": sid, "extra_sources": list(extra),
         "release_time": when(sid)[1], "weeks": weeks, "raw": raw, "adjust_prior": A0, "adjust": A1, "adjust_note": why_adj,
         "sales_b": round(raw["ns"] / 1e6, 3), "sales_pct": r1(pct(v["ns"], u["ns"])), "sales_pct_reported": r1(pct(raw["ns0"], raw["ns"])),
         "membership_m": round(raw["mf"] / 1000, 1), "membership_pct": r1(pct(v["mf"], u["mf"])),
         "gross_margin": r2(gm), "gross_margin_bp": r1((gm - gm0) * 100), "op_margin": r2(om), "op_margin_bp": r1((om - om0) * 100),
         "comps_pct": comps_v[0] if comps_v else None, "comps_us": comps_v[1] if comps_v else None, "comps_intl": comps_v[2] if comps_v else None,
         "comps_ex": comps_ex, "warehouses": wh, "warehouse_plan": plan, "eps_q": eps[0], "eps_q_prior": eps[1], "eps_note": eps[2],
         "diluted_shares_m": round(raw["shares"] / 1000, 3), "note": note, "membership_note": mf_note, "next_print": nxt}
    return p


def comp_rows(sid, us="US", tot="Total Company", k=2, start=None):
    """total company, U.S. and international comparable sales of the quarter (first figure of each row)"""
    t = [row(sid, lab, start, n=k)[0] for lab in (tot, us, "International")]
    return t


def warehouses(sid, n, plan=None):
    quote(sid, f"Costco currently operates {n} warehouses")
    return n, (quote(sid, plan) if plan else None)


prints = []
w, pl = warehouses("CO7", 520, "The Company plans to open an additional ten to eleven new warehouses (including the relocation of two warehouses to larger and better-located facilities) prior to the end of calendar year 2007.")
prints.append(prt("CO7", 4, 2007, "16 weeks (against 17)", 4, 0, 1, comp_rows("CO7"), None, w, pl, "Q1 FY08 results",
                  [0.91, 0.75, f"without the membership fee charge ('{quote('CO7', 'fourth quarter net income would have been $408.2 million, or $.91 per share')}'; $.83 reported)"],
                  "the quarter has 16 weeks against 17 the year before", adj1=IT4,
                  why_adj=f"'{quote('CO7', 'a non-recurring, non-cash pre-tax charge of $56.2 million ($35.8 million, or $.08 per share, after-tax) to increase the Company’s deferred membership revenue liability (and reduce membership fee revenue)')}' taken out of the quarter",
                  extra=["CO8"]))
w, pl = warehouses("CO9", 529)
prints.append(prt("CO9", 1, 2008, "12 weeks", 2, 0, 1, comp_rows("CO9", k=1),
                  "'" + quote("CO9", "Excluding gasoline price inflation, U.S. comparable sales in the first quarter would have been 4%.") + "' '" +
                  quote("CO9", "On a local currency basis, international comparable sales increased 5% in the first quarter.") + "'",
                  w, pl, "Q2 FY08 results", [0.59, 0.51, "as reported"], ""))
w, pl = warehouses("CO10", 534, "The Company plans to open an additional 16 to 18 new warehouses (including the relocation of four to five warehouses to larger and better-located facilities) prior to the end of its 2008 fiscal year on August 31, 2008.")
prints.append(prt("CO10", 2, 2008, "12 weeks", 4, 0, 1, comp_rows("CO10"),
                  "'" + quote("CO10", "Excluding this, U.S. comparable sales in the second quarter would have been 3%.") + "' '" +
                  quote("CO10", "On a local currency basis, international comparable sales increased 6% in the second quarter.") + "'",
                  w, pl, "Q3 FY08 results",
                  [0.74, 0.66, f"the year-ago quarter without its non-recurring items ('{quote('CO10', 'second quarter fiscal 2007 net income would have been $302.9 million, or $.66 per diluted share')}'; $.54 reported)"],
                  "", adj0=IT2,
                  why_adj=f"the year-ago quarter without its three non-recurring items ('{quote('CO10', 'Excluding the sales returns reserve increase, net sales for the second quarter of fiscal 2007 were $15.03 billion.')}'; the lines from the Q2 FY2007 10-Q)",
                  extra=["CO4"]))
w, pl = warehouses("CO12", 538, "The Company plans to open an additional nine to ten new warehouses (including the relocation of four warehouses to larger and better-located facilities) prior to the end of its 2008 fiscal year on August 31, 2008.")
prints.append(prt("CO12", 3, 2008, "12 weeks", 4, 0, 1, comp_rows("CO12"),
                  "'" + quote("CO12", "Excluding this, U.S. comparable sales in the third quarter would have been 4%.") + "' '" +
                  quote("CO12", "On a local currency basis, international comparable sales increased 6% in the third quarter.") + "'",
                  w, pl, "Q4 FY08 results",
                  [0.67, 0.56, f"the year-ago quarter without the sales returns adjustment ('{quote('CO12', 'last year’s third quarter net income would have been $254.3 million, or $.56 per diluted share')}'; $.49 reported)"],
                  "", adj0=IT3,
                  why_adj=f"the year-ago quarter without its sales returns adjustment ('{quote('CO12', 'Excluding the sales returns reserve increase, the net sales increase would have been 12%.')}'; the lines from the Q3 FY2007 10-Q)",
                  extra=["CO5"]))
w, pl = warehouses("CO14", 544, "The Company plans to open an additional seven new warehouses prior to the end of calendar year 2008.")
prints.append(prt("CO14", 4, 2008, "16 weeks", 4, 0, 1, comp_rows("CO14"),
                  "'" + quote("CO14", "Excluding gasoline price inflation, U.S. comparable sales would have been up 6 percent for the 16-week fourth quarter and up 4 percent for the 52-week fiscal year") + "'",
                  w, pl, "Q1 FY09 results",
                  [0.90, 0.91, f"the year-ago quarter without the membership fee charge ('{quote('CO14', 'the fourth quarter fiscal 2007 net income per diluted share of $.83 would have been $.08 higher')}'); the quarter as reported, "
                               f"with its LIFO charge and litigation settlement ('{quote('CO14', 'fourth quarter fiscal 2008 net income per diluted share of $.90 would have been $.07 higher')}' without them)"],
                  "", adj0=IT4, why_adj="the year-ago quarter without its $56.2 million membership fee charge", extra=["CO8"]))
q4 = prints[-1]
v4 = lambda lab, nth=0: row("CO14", lab, nth=nth, n=4)[2]
fy08 = {"ns": v4("Net sales"), "mf": v4("Membership fees"), "cogs": v4("Merchandise costs"), "op": v4("Operating income")}
pt, tax = v4("INCOME BEFORE INCOME TAXES"), v4("Provision for income taxes")
assert all(fy08[k] == AN["CO15"][k][2008] for k in fy08), "the release's year equals the 10-K's"
q4["fy_actual"] = {
    "fy": 2008, "fy_label": "FY08", "eps_normalized": v4("Diluted"), "revenue_usd_b": round(fy08["ns"] / 1e6, 6),
    "diluted_shares_m": round(v4("Diluted", 1) / 1000, 3),
    "normalization_note": "FY08 $2.89 as reported (CO14; '" + quote("CO14", "Excluding the fourth quarter LIFO charge and litigation settlement, outlined above, net income per diluted share for fiscal 2008 would have been $.07 higher.") + "': LIFO is the company's own inventory method, so the charge stays in)",
    "op_margin": r2(fy08["op"] / fy08["ns"] * 100), "op_margin_note": "FY08 operating income over net sales (CO14)",
    "pretax_margin": r2(pt / fy08["ns"] * 100), "pretax_margin_note": "FY08 income before income taxes over net sales (CO14)",
    "sales_growth": r1(pct(row("CO14", "Net sales", n=4)[3], fy08["ns"])), "comps": row("CO14", "Total Company", n=2)[1], "warehouses": None,
    "tax_rate": round(tax / pt, 4), "tax_note": "FY08 provision over income before income taxes"}
assert q4["fy_actual"]["diluted_shares_m"] == round(SHARES["CO15"][2008] / 1000, 3)
w, pl = warehouses("CO16", 550)
quote("CO16", "Total Company | +1% | +4%")
quote("CO16", "U.S. | +3% | +3%")
quote("CO16", "International | -7% | +7%")
prints.append(prt("CO16", 1, 2009, "12 weeks", 2, 0, 1, [1, 3, -7], "in local currencies, total company +4% and international +7%",
                  w, pl, "Q2 FY09 results", [0.60, 0.59, "as reported"],
                  "'" + quote("CO16", "First quarter 2009 results benefited from very strong gasoline profitability when compared to last year.") + "' '" +
                  quote("CO16", "we incurred certain pretax charges of $34.2 million, or $.05 per share") + "' (left in)"))
w, pl = warehouses("CO17", 553, "The Company plans to open an additional 10 to 11 new warehouses prior to the end of its 2009 fiscal year on August 30, 2009.")
quote("CO17", "U.S. | -1% | +1%"), quote("CO17", "International | -11% | -9%"), quote("CO17", "Total | -3% | -1%"), quote("CO17", "Total | +5% | +4%")
prints.append(prt("CO17", 2, 2009, "12 weeks", 4, 0, 1, [-3, -1, -11], "excluding gasoline deflation and foreign exchange, total +5%",
                  w, pl, "Q3 FY09 results", [0.55, 0.74, "as reported"],
                  "'" + quote("CO17", "Second quarter 2009 earnings results were negatively impacted by a variety of factors, primarily centered around overall weak economic conditions.") + "'"))
w, pl = warehouses("CO19", 555, "The Company plans to open an additional six new warehouses prior to the end of its 2009 fiscal year on August 30, 2009.")
quote("CO19", "U.S. | -5% | -1%"), quote("CO19", "International | -12% | -10%"), quote("CO19", "Total | -7% | -3%"), quote("CO19", "Total | +2% | +4%")
prints.append(prt("CO19", 3, 2009, "12 weeks", 4, 0, 1, [-7, -5, -12], "excluding gasoline deflation and foreign exchange, total +2%",
                  w, pl, "Q4 FY09 results", [0.48, 0.67, "as reported"], ""))
# Q4 FY09: no earnings 8-K is on EDGAR; the FY2009 10-K's quarterly table is the first filing with the quarter
l0 = next(i for i, l in enumerate(text("CO20")[1]) if l.startswith("FirstQuarter12 Weeks") and "Total52 Weeks" in l)


def qt(lab, tbl, nth=0):
    lines = text("CO20")[1][l0:]
    hits = [l for l in lines if l.split(" | ")[0].strip() == lab and " | " in l]
    l = hits[nth + tbl * (2 if lab == "Diluted" else 1)]
    CHECK.setdefault(path("CO20"), []).append(l)
    v = [num(c) for c in l.split(" | ")[1:] if not re.fullmatch(r"\([a-z]\)", c.strip())]
    assert len(v) == 5, (lab, v)
    return v[3]


raw = {}
for k, lab in (("ns", "Net sales"), ("mf", "Membership fees"), ("cogs", "Merchandise costs"), ("op", "Operating income")):
    raw[k], raw[k + "0"] = qt(lab, 0) * 1000, qt(lab, 1) * 1000
raw.update(eps=qt("Diluted", 0), eps0=qt("Diluted", 1), shares=qt("Diluted", 0, 1))
assert raw["ns0"] == round(q4["raw"]["ns"] / 1000) * 1000 and raw["eps0"] == q4["raw"]["eps"]
Z = {"ns": 0, "mf": 0, "cogs": 0, "op": 0}
prints.append(finish("CO20", 4, 2009, "16 weeks", raw, Z, Z, None, None, None,
                     quote("CO20", "We plan to open approximately 16 to 18 new warehouses in 2010, including one to two relocations of existing warehouses to larger and better located facilities."),
                     "Q1 FY10 results", [raw["eps"], raw["eps0"], "as reported"],
                     "read from the quarterly table of the FY2009 10-K, the first filing with the quarter; it states no comparable sales for the quarter", "", (), ""))
w, pl = warehouses("CO21", 566)
prints.append(prt("CO21", 1, 2010, "12 weeks", 2, 0, 1, [row("CO21", "Total Company", n=1)[0], row("CO21", "U.S.", n=1)[0], row("CO21", "International", n=1)[0]],
                  f"excluding foreign exchange and gasoline deflation, total company {row('CO21', 'Total Company', nth=1, n=1)[0]:+d}%", w, pl, "Q2 FY10 results", [0.60, 0.60, "as reported"], "", unit=1000))
for p in prints:            # every growth and EPS figure typed above against the filing's own column
    assert p["eps_q"] in (p["raw"]["eps"], 0.91) and p["eps_q_prior"] in (p["raw"]["eps0"], 0.66, 0.56, 0.91), p["quarter"]
by = {p["quarter"]: p for p in prints}
for a, b in (("Q4 FY07", "Q4 FY08"), ("Q1 FY08", "Q1 FY09"), ("Q2 FY08", "Q2 FY09"), ("Q3 FY08", "Q3 FY09")):
    for k in ("ns", "mf", "cogs", "op", "eps"):
        assert by[a]["raw"][k] == by[b]["raw"][k + "0"], (a, b, k, "a year-ago column differs from its own release")

# the price table of the FY2007 10-K against Yahoo's closes (the share basis)
for (hi, lo), a, b in ((row("CO8", "Fourth Quarter", "Fiscal 2007:", n=3)[:2], "2007-05-14", FYE[2007]), (row("CO8", "First Quarter", "Fiscal 2006:", n=3)[:2], "2005-08-29", "2005-11-20")):
    v = [CLOSE[x] for x in TDAYS if a <= x <= b]
    assert abs(max(v) - hi) < 0.011 and abs(min(v) - lo) < 0.011, (a, max(v), hi, min(v), lo)

facts = {
    "_doc": "Costco Wholesale Corporation (Nasdaq: COST, CIK 909832): dated facts for the retrospective models. Generated by retro/generators/cost/gen_cost.py from "
            "the filings; do not edit by hand. Method notes: retro/README.md, 'COST'.",
    "ticker": "COST", "sources": sources, "rule_t": rt, "history_vintages": vintages, "prints": prints,
    "guides": [{"fy": 2008, "published": PUB["CO13"], "source": "CO13", "doc": "8-K of 2008-07-23",
                "eps_words": quote("CO13", "Currently, earnings per share for the fourth quarter are expected to be well below the current First Call consensus earnings per share estimate of $1.00."),
                "note": "a one-sided bound on one quarter, so no field"}],
    "dividends": [
        {"published": PUB["CO6"], "source": "CO6", "quarterly": 0.145, "annual": 0.58, "quote": quote("CO6", "approved an increase from $.13 to $.145 per share each quarter, or $.58 per share on an annualized basis")},
        {"published": PUB["CO11"], "source": "CO11", "quarterly": 0.16, "annual": 0.64, "quote": quote("CO11", "approved an increase from $.145 to $.16 per share each quarter, or $.64 per share on an annualized basis")},
        {"published": PUB["CO18"], "source": "CO18", "quarterly": 0.18, "annual": 0.72, "quote": quote("CO18", "approved a quarterly increase from $.16 to $.18 per share, or $.72 per share on an annualized basis")}],
    "splits": [], "events": [],
}
out = json.dumps(facts, ensure_ascii=False, indent=1) + "\n"
if A.check:
    same = open(A.out, encoding="utf-8").read() == out
    print("identical to the sheet on disk" if same else "DIFFERS from the sheet on disk")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(out)
ck = {f: sorted(set(s)) for f, s in CHECK.items()}
with open(os.path.join(SP, "checklist_cost.json"), "w", encoding="utf-8") as fh:
    json.dump(ck, fh, ensure_ascii=False, indent=1)
print(f"{A.out}: {len(vintages)} vintages, {len(prints)} prints; {sum(map(len, ck.values()))} strings to check")
for k, t in rt.items():
    print(k, list(t["values"].values()), t["thresholds"])
