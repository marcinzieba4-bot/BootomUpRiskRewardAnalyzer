#!/usr/bin/env python3
"""Extend retro/facts/FCX.json with 2010-2013 (filings accepted 2010-01-01 to 2013-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fcx.py: each raw figure is read from its own row by label (the row text is kept in the fact), every
rate, margin and change is computed, every quote is asserted present in its own filing word for word, and a verbatim checklist is
written. No filing accepted after 2013-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 831259 <dir>
    python3 retro/tools/edgar.py fetch 831259 <dir> --from 2010-01-01 --to 2013-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/fcx/gen_fcx_2010.py --filings <dir> [--facts-in <2008-2009 sheet>] [--out retro/facts/FCX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fcx_2010.json

--facts-in is the 2008-2009 sheet gen_fcx.py writes; without it the sheet on disk is cut back to its facts of 2008-2009. Either way
its SHA-256 must be the committed 2008-2009 sheet's.
"""
import argparse
import copy
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
_ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
_ap.add_argument("--filings", required=True)
_ap.add_argument("--facts-in")
_ap.add_argument("--out", default=os.path.join(REPO, "retro", "facts", "FCX.json"))
_ap.add_argument("--check", action="store_true", help="compare with the sheet on disk, write nothing")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
START, CUT, OLD_END = "2010-01-01", "2013-12-31", "2009-12-31"
OLD_SHA = "88d3f652cafa8a04ffc475937a610b490b575615b8c306399d9ebee33e4a3b76"
CIK = 831259
ROWS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("FCX")
off = chart["meta"]["gmtoffset"]
_q = chart["indicators"]["quote"][0]
PX = {dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat(): (h, l) for t, h, l in zip(chart["timestamp"], _q["high"], _q["low"])
      if h is not None}
TDAYS = sorted(PX)
dump = lambda o: json.dumps(o, ensure_ascii=False, indent=1) + "\n"


def cut_back(f):
    """The sheet with the facts published by OLD_END only."""
    f = copy.deepcopy(f)
    f["sources"] = {k: s for k, s in f["sources"].items() if s["published"] <= OLD_END}
    for k in ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names"):
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f.pop("deals", None)
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if k[:6] in ("FY2002", "FY2006", "FY2008")}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2009 facts differ from the committed 2008-2009 sheet"
f = copy.deepcopy(old)
CHECK, TEXT = {}, {}


def path(acc, pat):
    hits = glob.glob(os.path.join(SP, "*", acc, pat))
    assert len(hits) == 1, (acc, pat, hits)
    return hits[0]


def text(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            raw = fh.read()
        TEXT[p] = (re.sub(r"\s+", " ", raw), raw.split("\n"))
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
    v = float(t.strip("()"))
    return -v if t.startswith("(") else v


NUM = re.compile(r"^\$?\s*\(?\$?[\d,]*\.?\d+\)?$|^[—–-]$")
LAST_ROW = []


def row(p, label, n, after=None, nth=0):
    """The n figures of the nth row whose first cell matches `label` after the line matching `after` (footnote letters dropped)."""
    lines, i0 = text(p)[1], 0
    if after:
        i0 = next(i for i, x in enumerate(lines) if re.search(after, x)) + 1
    hits = [x for x in lines[i0:] if "|" in x and re.fullmatch(label, x.split("|")[0].strip())]
    assert len(hits) > nth, (os.path.basename(p), label, after)
    x = re.sub(r"\s+", " ", hits[nth]).strip()
    v = [num(c) for c in (c.strip() for c in x.split("|")[1:]) if NUM.match(c)]
    assert len(v) == n, (os.path.basename(p), x, v, n)
    CHECK.setdefault(p, []).append(x)
    LAST_ROW.append(x)
    return v


def pub(acc):
    """The date a filing counts from (the acceptance-time rule): at or after 16:00 ET, the next trading day."""
    r = ROWS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if (t.hour, t.minute) >= (16, 0):
        day = min(d for d in TDAYS if d > day)
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, after the close: counts from {day}"
    else:
        when = f"accepted {t:%Y-%m-%d %H:%M} ET, " + ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    assert START <= day <= CUT, acc
    return day, when


def src(acc, title, supports):
    sid = f"FC{max(int(k[2:]) for k in f['sources']) + 1}"
    day, when = pub(acc)
    f["sources"][sid] = {"published": day, "filed": when, "title": title,
                         "url": f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{acc}.txt", "supports": supports}
    return sid


pct1 = lambda a, b: round((b / a - 1) * 100, 1) + 0.0          # + 0.0: no "-0.0"
usd = lambda v: f"${v:.2f}" if v >= 0 else f"$({-v:.2f})"
NAME = "Freeport-McMoRan Copper & Gold Inc."

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
UNUSED = "a volume outlook, no input of method r2 (the XOM production rule)"
SAL = r"Sales, excluding purchase(d metal|s)"
FOD = r"^(FCX|Mining) Operating Data|^SUMMARY OPERATING DATA"
INCST = r"^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)"
PTX = r"(Income (\(loss\) )?before income taxes and equity in )?(affiliated )?companies[’'] net [()a-z ]*earnings[()a-z ]*"
GAP = "the gap is the price of copper, gold and molybdenum and the other metals' volumes"


def prt(acc, q, fy, n, basis=None, one_off=None, gap=GAP):
    """n: figures per row (2 for a first quarter, 4 with the year to date or the year); basis: (revenue note, unit cost note)."""
    p = glob.glob(os.path.join(SP, "*", acc, "EX-99.1__*991.rows.txt")) + glob.glob(os.path.join(SP, "*", acc, "EX-99.1__ex99-1.rows.txt"))
    assert len(p) == 1, (acc, p)
    p, quarter = p[0], f"Q{q} {fy}"
    sid = src(acc, f"Freeport-McMoRan {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, copper and gold sold, unit net cash costs, "
              "pre-tax income, diluted EPS, cash and debt; the year's sales outlook")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"PHOENIX, AZ, (\w+) (\d+), (\d{4})", text(p)[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    rev = row(p, "Revenues[a-c]?", n)
    e = row(p, r"Diluted net income (\(loss\) )?per share (of|attributable to) common stock", n)
    pt = row(p, PTX, n, after=INCST)
    cu = row(p, SAL, n, after=r"^Copper \(millions of recoverable pounds\)")
    au = row(p, SAL, n, after=r"^Gold \(thousands of recoverable ounces\)")
    uc = row(p, r"Unit net cash costs per pound[a-z]?", n, after=FOD)
    sh = row(p, r"(Diluted weighted-average common )?shares outstanding", n)
    cash = row(p, "Cash and cash equivalents", 2, after=r"BALANCE SHEETS")
    debt = quote(p, re.search(r"(total|consolidated) debt (approximated|totaled) \$[\d.]+ billion", text(p)[0]).group(0))
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    uc0, uc1 = round(uc[1] * 100, 1), round(uc[0] * 100, 1)
    assert e[1] > 0 or quarter == "Q4 2009"
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    rn, cn = basis or (None, None)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "cu_mlb": cu[0], "cu_prior_mlb": cu[1],
                 "cost_c": uc1, "cost_prior_c": uc0}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "cu_pct": pct1(cu[1], cu[0]), "cost_chg": round(uc1 - uc0 + 0.0, 1),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0], "cash_b": round(cash[0] / 1000, 3), "debt_note": debt,
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier" + (f" ({rn})" if rn else ""),
         "cu_note": f"copper sold from the mines {cu[0]:,.0f}M pounds vs {cu[1]:,.0f}M, gold {au[0]:,.0f}K ounces vs {au[1]:,.0f}K",
         "cost_note": f"consolidated unit net cash cost ${uc[0]:.2f} a pound of copper vs ${uc[1]:.2f}" + (f" ({cn})" if cn else ""),
         "eps_note": f"GAAP diluted EPS {usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q], "gap_text": gap}
    if q == 4:                               # the full year, ahead of the 10-K
        items, net, quotes = one_off
        for s in quotes:
            quote(p, s)
        without = net - sum(items)           # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax items
        assert 0.5 < net / without < 2, (quarter, net, without)
        tx = row(p, r"(Provision for|\(Provision for\) benefit from|Benefit from \(provision for\)) income taxes", 4, after=INCST)
        cf, cx = row(p, "Operating cash flows[a-z]?", 4), row(p, "Capital expenditures", 4)
        d["rows"] = LAST_ROW[k0:]
        y2 = f"FY{fy % 100:02d}"
        d["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps": e[2], "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
            "margin": round(pt[2] / rev[2] * 100, 2), "margin_note": f"{y2} income before income taxes and equity in affiliates ${pt[2]:,.0f}M / "
            f"revenues ${rev[2]:,.0f}M ({quarter} release)", "tax_rate": round(-tx[2] / pt[2], 4),
            "tax_note": f"{y2} income taxes ${-tx[2]:,.0f}M / pre-tax ${pt[2]:,.0f}M ({quarter} release)", "sales_growth": pct1(rev[3], rev[2]),
            "cu_mlb": cu[2], "cu_pct": pct1(cu[3], cu[2]), "cost": round(uc[2] * 100, 1), "cost_chg": round((uc[2] - uc[3]) * 100, 1),
            "cost_basis": cn or "both years as the release shows them", "cash_b": d["cash_b"], "fcf_b": round((cf[2] - cx[2]) / 1000, 3),
            "fcf_note": f"operating cash flow ${cf[2]:,.0f}M less capital expenditures ${cx[2]:,.0f}M ({quarter} release)",
            "note": f"GAAP diluted EPS {usd(e[2])}; the after-tax items the release lists net to ${sum(items):+,.0f}M against ${net:,.0f}M of net "
                    "income attributable to common stock, far from the AAPL FY2002 test and its mirror"}
    PR.append(d)
    pats = [r"Consolidated sales from mines for the year \d{4} are expected to approximate .*", r"For the year 2013, sales are expected to approximate .*"]
    line = next(m2.group(0) for x in text(p)[1] for pt_ in pats for m2 in [re.search(pt_, x)] if m2)
    line = re.sub(r"\s+", " ", line).strip()
    gfy = int(re.search(r"year (\d{4})", line).group(1))
    assert gfy == fy + (q == 4), (quarter, line)
    GUIDES.append({"fy": gfy, "published": day, "source": sid, "doc": f"{quarter} release", "display": quote(p, line), "unused": UNUSED})
    return p, d


NOTF = "both years without Tenke Fungurume, in start-up"
P09, q409 = prt("0000831259-10-000004", 4, 2009, 4, (None, NOTF), ([-43, 43, -43, -15, -18], 2527, [
    "$43 million to net income attributable to common stock or $0.09 per share) in fourth-quarter 2009 and for the year 2009 for a loss contingency",
    "a favorable adjustment to income tax expense totaling $43 million ($0.09 per share) in fourth-quarter 2009 and for the year 2009",
    "$48 million ($43 million to net income attributable to common stock or $0.09 per share) for the year 2009",
    "$19 million ($15 million to net income attributable to common stock or $0.03 per share) for the year 2009",
    "associated with FCX’s revised operating plans totaling $23 million ($18 million to net i"]))
quote(P09, "net of by-product credits and excluding Tenke Fungurume, which is currently in start up")
P, _ = prt("0000831259-10-000026", 1, 2010, 2, (None, NOTF))
quote(P, "net of by-product credits and excluding Tenke Fungurume, where ramp-up activities in the cobalt circuit are still under way")
P, _ = prt("0000831259-10-000046", 2, 2010, 4, (None, "the year-ago figure without Tenke Fungurume, then in start-up"))
quote(P, "Excludes results from Tenke Fungurume, where start-up activities were still under way during the 2009 periods.")
NOAF = "the year-ago figure without Africa, then in start-up"
P310, _ = prt("0000831259-10-000065", 3, 2010, 4, (None, NOAF))
quote(P310, "The 2009 periods exclude the results of Africa as start-up activities were still under way.")
P410, q410 = prt("0000831259-11-000008", 4, 2010, 4, (None, NOAF), ([-71], 4273, [
    "Includes net losses on early extinguishment of debt totaling $4 million or $0.01 per share in fourth-quarter 2010, $15 million or $0.03 per "
    "share in fourth-quarter 2009, $71 million or $0.15 per share for the year 2010"]))
quote(P410, "The share and per share data included in this release do not reflect the stock split, which will be effected on February 1, 2011.")
P111, _ = prt("0000831259-11-000027", 1, 2011, 2)
quote(P111, "Adjusted to reflect the February 1, 2011, two-for-one stock split.")
prt("0000831259-11-000047", 2, 2011, 4)
prt("0000831259-11-000057", 3, 2011, 4)
_, q411 = prt("0000831259-12-000005", 4, 2011, 4, None, ([-50, -60, -49], 4560, [
    "Includes charges totaling $116 million ($50 million to net income attributable to common stock or $0.05 per share) for fourth-quarter 2011 and the year 2011",
    "$60 million ($0.06 per share) for the year 2011", "Includes additional taxes of $49 million ($0.05 per share) for the year 2011"]))
prt("0000831259-12-000021", 1, 2012, 2)
prt("0000831259-12-000030", 2, 2012, 4)
prt("0000831259-12-000038", 3, 2012, 4)
_, q412 = prt("0000831259-13-000004", 4, 2012, 4, None, ([40, 31, -8, -7, -149, 98], 3041, [
    "$(62) million ($(40) million to net income attributable to common stockholders or $(0.04) per share) for the year 2012",
    "The 2012 periods include a gain of $59 million ($31 million to net income attributable to common stockholders or $0.03 per share)",
    "The 2012 periods include a charge of $16 million ($8 million to net income attributable to common stockholders or $0.01 per share)",
    "The 2012 periods include charges of $9 million ($7 million to net income attributable to common stockholders or $0.01 per share) for costs "
    "associated with the PXP and MMR transactions.",
    "$149 million ($0.16 per share) for the year 2012", "The year 2012 includes a net credit of $98 million, net of noncontrolling interests"]))
prt("0000831259-13-000031", 1, 2013, 2)
GOIL = "the gap is the price of metals, the other metals' volumes and the oil and gas business acquired in June 2013"
P213, _ = prt("0000831259-13-000055", 2, 2013, 4, ("oil and gas in from 2013-06-01, not in the year-ago quarter: as published", None), gap=GOIL)
quote(P213, "reflecting results from Freeport-McMoRan Oil & Gas (FM O&G) beginning June 1, 2013")
quote(P213, "gains associated with the acquisitions of PXP and MMR, including (i) $128 million to net income attributable to common stock, $0.13 per share")
PR[-1]["eps_note"] += " (with $0.32 of gains on the oil and gas acquisitions, as published)"
quote(P213, "(ii) $183 million to net income attributable to common stock, $0.19 per share")
prt("0000831259-13-000066", 3, 2013, 4, ("oil and gas in, not in the year-ago quarter: as published", None), gap=GOIL)

# two 8-Ks that revise a quarter's sales estimate in numbers (display only)
for acc, fy, doc, s in (("0000831259-11-000065", 2011, "8-K of 2011-12-14", "FCX estimates consolidated sales for the fourth quarter of 2011 to approximate "
                         "800 million pounds of copper and 105,000 ounces of gold compared with the October 19, 2011 estimate of 915 million pounds of "
                         "copper and 305,000 ounces of gold."),
                        ("0000831259-12-000018", 2012, "8-K of 2012-03-15", "FCX is revising its consolidated first quarter sales volumes to 795 million "
                         "pounds of copper and 300,000 ounces of gold to reflect the production disruptions at Grasberg.")):
    sid = src(acc, f"Freeport-McMoRan {doc}: Grasberg operations and the quarter's sales estimate (exhibit 99.1)", f"a quarter's sales outlook in FY{fy}")
    GUIDES.append({"fy": fy, "published": f["sources"][sid]["published"], "source": sid, "doc": doc,
                   "display": quote(path(acc, "EX-99.1__*.rows.txt"), s), "unused": UNUSED})
GUIDES.sort(key=lambda g: g["published"])

# ── history vintages: the FY2009-FY2012 10-Ks, the ten fiscal years to the latest one, each year from the latest filing that reports it ──
EPS_L = {2009: ("Continuing operations", "^Diluted net income"), 2010: ("Continuing operationsh", "^Diluted net income"),
         2011: ("Continuing operations", "^Diluted net income"), 2012: (r"Diluted net income \(loss\) per share attributable to FCX common stockholders", None)}
LEAD = "We are one of the world’s largest copper, gold and molybdenum mining companies in terms of reserves and production."
CYC = ("The metals markets are cyclical and our ability to maintain our competitive position over the long term is based on our ability to acquire "
       "and develop quality deposits")
RISK = ("Extended declines in the market prices of copper, gold and/or molybdenum could adversely affect our earnings and cash flows and, if "
        "sustained, could adversely affect our ability to repay debt.")
prev = f["history_vintages"][-1]
Q4 = {2009: q409, 2010: q410, 2011: q411, 2012: q412}


def vintage(acc, fy, cap_labels):
    global prev
    p, k = path(acc, "10-K__*.rows.txt"), f"FY{fy}"
    sid = src(acc, f"{NAME} {k} 10-K", f"history vintage {k} ({fy - 4}-{fy}); the 'why' and the kind")
    yrs = [str(fy - i) for i in range(5)]
    SEL = r"^SELECTED FINANCIAL AND OPERATING DATA$"
    rev = dict(zip(yrs, row(p, "Revenues", 5, after=SEL)))
    if EPS_L[fy][1]:
        lines = text(p)[1]
        i0 = next(i for i, x in enumerate(lines) if re.search(SEL, x))
        i1 = next(i for i in range(i0, len(lines)) if re.search(EPS_L[fy][1], lines[i]))
        x = next(re.sub(r"\s+", " ", x).strip() for x in lines[i1:] if x.split("|")[0].strip() == EPS_L[fy][0])
        v = [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
        CHECK.setdefault(p, []).append(x)
        assert len(v) == 5, x
    else:
        v = row(p, EPS_L[fy][0], 5, after=SEL)
    eps = dict(zip(yrs, v))
    sh = dict(zip(yrs, row(p, r"Diluted weighted-average common shares outstandingh?", 5, after=SEL)))
    o = {}
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {y: round(x / 1e3, 6) for y, x in rev.items()}, "revenue_sources"),
                           ("diluted_shares_m", sh, "shares_sources")):
        o[name], o[was] = {}, {}
        for y in range(fy - 9, fy + 1):
            y = str(y)
            if y in new:
                o[name][y], o[was][y] = new[y], sid
            elif y in prev[name]:
                o[name][y], o[was][y] = prev[name][y], prev[was][y]
    e08 = o["eps_normalized"].pop("2008")
    o["eps_sources"].pop("2008")
    assert e08 == (-29.72 if fy == 2009 else -14.86) and set(o["eps_normalized"]) == {str(y) for y in range(fy - 9, fy + 1)} - {"2008"}
    a = Q4[fy]["fy_actual"]                  # the 10-K's year equals the Q4 release's (EPS before the split in the FY2010 release)
    r = 2 if fy == 2010 else 1
    assert (eps[str(fy)], rev[str(fy)], sh[str(fy)]) == (round(a["eps"] / r, 2), round(a["revenue_usd_b"] * 1e3, 3), sh[str(fy)]), fy
    assert abs(sh[str(fy)] - a["diluted_shares_m"] * r) <= 1
    st = r"^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)"
    pt = row(p, r"(and equity in affiliated )?companies[’'] net earnings", 3, after=st)
    tx = row(p, r"(\(Provision for\) benefit from|Provision for) income taxes", 3, after=st)
    cf = row(p, "Net cash provided by operating activities", 3)
    capex = -sum(row(p, x, 3, after=r"^Cash flow from investing activities")[0] for x in cap_labels)
    ca = row(p, "Cash and cash equivalents", 5, after=SEL)
    cu = row(p, r"Sales, excluding purchases \(millions of pounds\)", 5, after=SEL)
    groups = []
    for name, lab in (("Refined copper products", None), ("Copper in concentrates", "Copper in concentratesa"), ("Gold", None), ("Molybdenum", None), ("Other", None)):
        g = row(p, lab or name, 3, after=r"revenues attributable to the products it produce")
        groups.append([name, round(g[0] / 1e3, 6), pct1(g[1], g[0])])
    # the parts sum to revenues
    assert abs(sum(g[1] for g in groups) - rev[str(fy)] / 1e3) < 0.0015, (fy, groups)
    y2, first = f"FY{fy % 100:02d}", fy - 9
    cum = ("; 2002 and 2003 before the cumulative effect of accounting changes ($0.89 and $1.07 before any split)" if first <= 2002 else
           "; 2003 before the cumulative effect of accounting changes ($1.07 before any split)")
    cloud = None
    if fy >= 2011:
        assert "cloud" not in text(p)[0].lower(), p
        cloud = f"the {k} 10-K does not contain the word 'cloud'"
    assert "cyclical" in text(p)[0]
    ex = ("a loss: " + usd(e08) + f" a diluted share in the {k} 10-K" + (" (after the 2-for-1 split of February 2011)" if fy > 2009 else "") +
          ", after impairments of long-lived assets and goodwill and inventory write-downs; the Q4 2008 release's 'Adjusted net income' also removes "
          "items it lists in both years, so no figure excludes only the one-offs; a gap in the history, its own days leave the P/E window")
    order = [sid] + [s for s in dict.fromkeys(o["eps_sources"][y] for y in sorted(o["eps_sources"], reverse=True)) if s != sid]
    order += [s for s in dict.fromkeys(o["revenue_sources"][y] for y in sorted(o["revenue_sources"], reverse=True)) if s not in order]
    vv = {"company": NAME, "exchange": "NYSE", "business_line": "copper, gold and molybdenum mining", "eps_excluded": {"2008": ex}, "eps_first_excluded": {},
          "margin_signal_name": "Pre-tax margin change", **o, "published": f["sources"][sid]["published"], "sources": order, "fy_label": y2,
          "note_sources": ["FC19"],
          "normalization": f"GAAP diluted EPS from continuing operations, each year from the latest filing that reports it: {fy - 4}-{fy} from the {k} 10-K "
          f"(2008 excluded), {first}-{fy - 5} from the earlier ones{cum}; 2007 with Phelps Dodge from 2007-03-20; no year kept has listed after-tax "
          "items near the AAPL FY2002 test or its mirror (each year from 2009 tested on its own Q4 release)",
          "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[str(fy)] * 100, 2),
          "prev_fy_margin_note": f"{y2} income before income taxes and equity in affiliated companies’ net earnings ${pt[0]:,.0f}M / revenues "
                                 f"${rev[str(fy)]:,.0f}M ({k} 10-K)",
          "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": f"{y2} provision for income taxes ${-tx[0]:,.0f}M / pre-tax ${pt[0]:,.0f}M ({k} 10-K)",
          "prev_fy_sales_growth": pct1(rev[str(fy - 1)], rev[str(fy)]), "prev_fy_cu_mlb": cu[0], "prev_fy_cu_pct": pct1(cu[1], cu[0]),
          "prev_fy_cost": a["cost"], "prev_fy_cost_chg": a["cost_chg"], "franchise_source": f"{k} 10-K; the unit cost from the Q4 {fy} release"
          + (f", {a['cost_basis']}" if fy <= 2010 else ""),
          "cash_b": round(ca[0] / 1e3, 3), "fcf_b": round((cf[0] - capex) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf[0]:,.0f}M less capital expenditures ${capex:,.0f}M ({k} 10-K)", "groups": groups,
          "groups_basis": f"{y2} revenues by product ({k} 10-K, net of treatment and refining charges)", "kind": "CYCLICAL",
          "why": f"'{quote(p, LEAD)}' '{quote(p, CYC)}' '{quote(p, RISK)}' (the {k} 10-K's own words; it calls its own markets cyclical, so CYCLICAL, the CB rule)"}
    if cloud:
        vv["cloud_words"] = cloud
    assert (cu[0], cf[0]) == (a["cu_mlb"], round((a["fcf_b"] * 1e3) + capex, 0)), (fy, cu[0], a["cu_mlb"], cf[0], a["fcf_b"], capex)
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid


K09, S09 = vintage("0000831259-10-000010", 2009, ["North America copper mines", "South America copper mines", "Indonesia", "Africa", "Other"])
K10, S10 = vintage("0000831259-11-000014", 2010, ["North America copper mines", "South America", "Indonesia", "Africa", "Other"])
K11, S11 = vintage("0000831259-12-000014", 2011, ["North America copper mines", "South America", "Indonesia", "Africa", "Molybdenum", "Other"])
K12, S12 = vintage("0000831259-13-000014", 2012, ["North America copper mines", "South America", "Indonesia", "Africa", "Molybdenum", "Other"])
quote(K10, "Amounts have been adjusted to reflect the February 1, 2011, two-for-one stock split.")

# ── the split, the dividend changes, the oil and gas acquisitions: each from the filing that makes it public ──
A1210, A212, A1212, A613 = "0000831259-10-000078", "0000831259-12-000007", "0001193125-12-491693", "0001193125-13-245147"
s1 = next(p["source"] for p in PR if p["quarter"] == "Q1 2010")
s3 = next(p["source"] for p in PR if p["quarter"] == "Q3 2010")
s5 = next(p["source"] for p in PR if p["quarter"] == "Q1 2011")
P110 = path("0000831259-10-000026", "EX-99.1__ex99-1.rows.txt")
S1210 = src(A1210, "Freeport-McMoRan 8-K: supplemental dividend and two-for-one stock split (exhibit 99.1)", "the split of February 2011; a supplemental dividend")
S212 = src(A212, "Freeport-McMoRan 8-K: dividend increase (exhibit 99.1)", "dividend rate")
S1212 = src(A1212, "Freeport-McMoRan 8-K: agreements to acquire Plains Exploration & Production and McMoRan Exploration (exhibit 99.1)", "the pending acquisitions")
S613 = src(A613, "Freeport-McMoRan 8-K: the acquisitions completed, supplemental dividend (item 2.01, item 8.01)", "the completed acquisitions; a supplemental dividend")
E1210, E212, E1212 = (path(a, "EX-99.1__*.rows.txt") for a in (A1210, A212, A1212))
B613 = path(A613, "8-K__*.rows.txt")
sp = lambda s: f["sources"][s]["published"]
f["splits"].append({"published": sp(S1210), "effective": "2011-02-02", "ratio": 2, "source": S1210,
                    "note": "'" + quote(E1210, "FCX will begin trading on the NYSE on a split adjusted basis on February 2, 2011.") + "'"})
f["dividends"] += [
    {"published": sp(s1), "source": s1, "quarterly": 0.30, "note": "$1.20 a year: '" + quote(P110, "FCX’s Board of Directors authorized an increase in the "
     "common stock dividend from an annual rate of $0.60 per share to $1.20 per share ($0.30 per share quarterly).") + "'",
     "capital": "dividend raised to $1.20 a year"},
    {"published": sp(s3), "source": s3, "quarterly": 0.50, "note": "$2.00 a year: '" + quote(P310, "FCX’s Board of Directors authorized an increase in the "
     "common stock dividend from an annual rate of $1.20 per share to $2.00 per share ($0.50 per share quarterly).") + "'",
     "capital": "dividend raised to $2.00 a year"},
    {"published": sp(S1210), "source": S1210, "quarterly": 0.50, "note": "$2.00 a year before the split; the supplemental dividend of $1.00 is not a rate",
     "capital": "dividend $2.00 a year, and '" + quote(E1210, "a supplemental common stock dividend of $1.00 per share to be paid on December 30, 2010") +
     "'; '" + quote(E1210, "a two-for-one split of its common stock") + "' declared"},
    {"published": sp(s5), "source": s5, "quarterly": 0.25, "note": "$1.00 a year: '" + quote(P111, "After taking the stock split into account, the annual "
     "dividend rate is $1.00 per share ($0.25 per share quarterly).") + "'; the supplemental dividend is not a rate",
     "capital": "dividend $1.00 a year, and '" + quote(P111, "a $0.50 per share supplemental common stock dividend to be paid on June 1, 2011") + "'"},
    {"published": sp(S212), "source": S212, "quarterly": 0.3125, "note": "$1.25 a year: '" + quote(E212, "its Board of Directors has authorized an increase in "
     "its annual common stock dividend from $1.00 per share to $1.25 per share.") + "'", "capital": "dividend raised to $1.25 a year"},
    {"published": sp(S613), "source": S613, "quarterly": 0.3125, "note": "$1.25 a year; the supplemental dividend is not a rate",
     "capital": "dividend $1.25 a year, and '" + quote(B613, "a supplemental dividend of $1.00 per share of FCX common stock to be paid on July 1, 2013") + "'"}]
f["deals"] = [
    {"published": sp(S1212), "source": S1212, "status": "pending", "text": "pending, in no figure: '" + quote(E1212, "FCX will acquire PXP for approximately "
     "$6.9 billion in cash and stock and FCX will acquire MMR for approximately $3.4 billion in cash") + "' (two oil and gas companies; 8-K of 2012-12-05)"},
    {"published": sp(S613), "source": S613, "status": "completed", "text": "completed: '" + quote(B613, "On May 31, 2013, FCX and PXP Merger Sub completed the "
     "acquisition of PXP pursuant to the PXP Merger Agreement.") + "' and '" + quote(B613, "On June 3, 2013, pursuant to the terms and conditions of the MMR "
     "Merger Agreement, MMR Merger Sub merged with and into MMR") + "' (two oil and gas companies, in the figures as published from June 2013)"}]

# ── the price series against the 10-Ks' own NYSE tables, on the split basis (Yahoo's prices x1) ──
QM = {"First": (1, 3), "Second": (4, 6), "Third": (7, 9), "Fourth": (10, 12)}


def price_check(p, y, k):
    worst = 0
    for name, (a, b) in QM.items():
        v = row(p, f"{name} Quarter", 4, after=r"NYSE composite tape|New York Stock Exchange \(NYSE\) under")
        for yy, (hi, lo) in ((y, v[:2]), (y - 1, v[2:])):
            ds = [d for d in TDAYS if d[:4] == str(yy) and a <= int(d[5:7]) <= b]
            worst = max(worst, abs(max(PX[d][0] for d in ds) * k / hi - 1), abs(min(PX[d][1] for d in ds) * k / lo - 1))
    return round(worst * 100, 2)


f["price_check_pct"].update({"FY2009 10-K, 2008-2009, before the split": price_check(K09, 2009, 2), "FY2010 10-K, 2009-2010, after the split": price_check(K10, 2010, 1),
                             "FY2012 10-K, 2011-2012": price_check(K12, 2012, 1)})
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])
f["prints"] += PR
f["guides"] += GUIDES
f["_doc"] = old["_doc"]
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_fcx_2010.json"), "w"), ensure_ascii=False, indent=1)
if A.check:
    same = open(A.out, encoding="utf-8").read() == js
    print("identical" if same else "DIFFERS")
    sys.exit(0 if same else 1)
with open(A.out, "w", encoding="utf-8") as fh:
    fh.write(js)
for p in PR:
    print(p["quarter"], p["release"], p["published"], p["sales_b"], p["sales_pct"], "cu", p["cu_pct"], "cost", p["raw"]["cost_c"], p["cost_chg"], "m", p["pretax_margin"],
          p["margin_bp"], "eps", p["eps_q"], p["eps_q_prior"], p["eps_pct"], p["diluted_shares_m"], p["cash_b"], p["debt_note"])
    if p.get("fy_actual"):
        print("    ", {k: v for k, v in p["fy_actual"].items() if "note" not in k})
for v in f["history_vintages"][3:]:
    print(v["published"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"],
          v["prev_fy_cu_mlb"], v["prev_fy_cu_pct"], v["prev_fy_cost"], v["prev_fy_cost_chg"])
