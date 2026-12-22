#!/usr/bin/env python3
"""Extend retro/facts/FCX.json with 2014-2017 (filings accepted 2014-01-01 to 2017-12-31), asserting that every earlier fact is
unchanged. Same discipline as gen_fcx_2010.py: each raw figure is read from its own row by label (the row text is kept in the fact),
every rate, margin and change is computed, every quote is asserted present in its own filing word for word, and a verbatim checklist is
written. No filing accepted after 2017-12-31 is read. The downloads (keep them outside the repository):

    python3 retro/tools/edgar.py index 831259 <dir>
    python3 retro/tools/edgar.py fetch 831259 <dir> --from 2014-01-01 --to 2017-12-31 --forms 8-K 8-K/A 10-K 10-K/A 10-Q

    python3 -I retro/generators/fcx/gen_fcx_2014.py --filings <dir> [--facts-in <2008-2013 sheet>] [--out retro/facts/FCX.json] [--check]
    python3 -I retro/tools/verbatim.py <dir>/checklist_fcx_2014.json

--facts-in is the 2008-2013 sheet gen_fcx_2010.py writes; without it the sheet on disk is cut back to its facts of 2008-2013. Either way
its SHA-256 must be the committed 2008-2013 sheet's.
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
START, CUT, OLD_END = "2014-01-01", "2017-12-31", "2013-12-31"
OLD_SHA = "3aa3f0a7cb8b3d7dda0111d96353e71c93537e090fa6ef99dd15fdbb70f3ff71"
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
    for k in ("history_vintages", "prints", "guides", "dividends", "listings", "events", "splits", "distributions", "company_names", "deals"):
        f[k] = [x for x in f[k] if x["published"] <= OLD_END]
    f["price_check_pct"] = {k: v for k, v in f["price_check_pct"].items() if int(k[2:6]) <= 2012}
    return f


old = cut_back(json.load(open(A.facts_in or A.out, encoding="utf-8")))
assert hashlib.sha256(dump(old).encode()).hexdigest() == OLD_SHA, "the 2008-2013 facts differ from the committed 2008-2013 sheet"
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
NAME, NAME2 = "Freeport-McMoRan Copper & Gold Inc.", "Freeport-McMoRan Inc."
money = lambda v: f"${v:,.0f}M" if v >= 0 else f"$({-v:,.0f})M"

# ── the quarterly prints: the earnings releases (8-K exhibit 99.1), each figure against the year-ago quarter as the release shows it ──
PR, GUIDES = [], []
NEXT = {1: "Q2 print (late July)", 2: "Q3 print (late October)", 3: "Q4 and full-year print (late January)", 4: "Q1 print (late April)"}
UNUSED = "a volume outlook, no input of method r2 (the XOM production rule)"
SAL = r"Sales, excluding purchases[a-z]?"
INCST = r"^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)"
PTX = r"(.*before income taxes and equity in affiliated )?companies[’'] net .*(earnings|losses).*"
ADJ = r"adjusted net (?:income|loss)(?: attributable to common stock)? totaled \$[\d.]+ (?:million|billion), \$[\d.]+ per share"
GOIL = "the gap is the price of metals, the other metals' volumes and the oil and gas business acquired in June 2013"
GAP = "the gap is the price of metals and oil and the volumes of the other metals and of oil"
GCAN = GAP + "; the Candelaria and Ojos del Salado mines, sold on 2014-11-03, are in the year-ago quarter"
GTEN = GAP + "; copper sold includes the Tenke Fungurume mine, revenue does not (a discontinued operation)"
G17 = "the gap is the price of metals, the gold volumes and the oil and gas properties sold in 2016, still in the year-ago revenue"


def prt(acc, q, fy, n, gap=GAP, rn=None, cn=None, one_off=None, loss=None):
    """n: figures per row (2 for a first quarter, 4 with the year to date or the year); rn, cn: notes on the revenue and copper basis."""
    p = glob.glob(os.path.join(SP, "eightk", acc, "EX-99.1__*991.rows.txt"))
    assert len(p) == 1, (acc, p)
    p, quarter = p[0], f"Q{q} {fy}"
    sid = src(acc, f"Freeport-McMoRan {quarter} results (8-K exhibit 99.1)", f"{quarter}: revenues, copper and gold sold, unit net cash costs, "
              "pre-tax income, diluted EPS, cash and debt; the year's sales outlook")
    day, when = f["sources"][sid]["published"], f["sources"][sid]["filed"]
    m_ = re.search(r"PHOENIX, AZ, (\w+) (\d+), (\d{4})", text(p)[0])
    assert m_, (acc, "release date")
    k0 = len(LAST_ROW)
    SOD = r"^SUMMARY OPERATING DATA"
    rev = row(p, "Revenues[a-c,]*", n)
    cont = (fy, q) >= (2016, 2)                 # from Q2 2016 Tenke Fungurume is a discontinued operation: EPS from continuing operations
    e = (row(p, "Continuing operations", n, after=r"^Diluted net .*per share of common stock:") if cont else
         row(p, r"Diluted net .*per share of common stock[a-z,]*", n))
    pt = row(p, PTX, n, after=INCST)
    cu = row(p, SAL, n, after=r"^Copper \(millions of recoverable pounds\)")
    au = row(p, SAL, n, after=r"^Gold \(thousands of recoverable ounces\)")
    uc = row(p, r"Unit net cash costs per pound[a-z]?", n, after=SOD)
    sh = row(p, r"Diluted weighted-average common shares outstanding", n)
    cash = row(p, "Cash and cash equivalents", 2, after=r"BALANCE SHEETS")
    debt = quote(p, re.search(r"consolidated debt totaled \$[\d.]+ billion", text(p)[0]).group(0))
    m, m0 = pt[0] / rev[0] * 100, pt[1] / rev[1] * 100
    uc0, uc1 = round(uc[1] * 100, 1), round(uc[0] * 100, 1)
    g = pct1(e[1], e[0]) if e[1] > 0 else round((e[0] - e[1]) / abs(e[1]) * 100 + 0.0, 1)
    d = {"quarter": quarter, "fy": fy, "q": q, "published": day, "release": f"{m_[1][:3]} {m_[2]}", "release_time": when, "source": sid,
         "raw": {"rev_m": rev[0], "rev_prior_m": rev[1], "pretax_m": pt[0], "pretax_prior_m": pt[1], "cu_mlb": cu[0], "cu_prior_mlb": cu[1],
                 "cost_c": uc1, "cost_prior_c": uc0}, "rows": LAST_ROW[k0:],
         "sales_b": round(rev[0] / 1000, 3), "sales_pct": pct1(rev[1], rev[0]), "cu_pct": pct1(cu[1], cu[0]), "cost_chg": round(uc1 - uc0 + 0.0, 1),
         "pretax_margin": round(m + 0.0, 2), "pretax_margin_prior": round(m0 + 0.0, 2), "margin_bp": round((m - m0) * 100 + 0.0, 1),
         "eps_q": e[0], "eps_q_prior": e[1], "eps_pct": g, "diluted_shares_m": sh[0], "cash_b": round(cash[0] / 1000, 3), "debt_note": debt,
         "rev_note": f"revenues ${rev[0]:,.0f}M vs ${rev[1]:,.0f}M a year earlier" + (f" ({rn})" if rn else ""),
         "cu_note": f"copper sold from the mines {cu[0]:,.0f}M pounds vs {cu[1]:,.0f}M" + (f" ({cn})" if cn else "") +
                    f", gold {au[0]:,.0f}K ounces vs {au[1]:,.0f}K",
         "cost_note": f"consolidated unit net cash cost ${uc[0]:.2f} a pound of copper vs ${uc[1]:.2f}",
         "eps_note": f"GAAP diluted EPS {'from continuing operations ' if cont else ''}{usd(e[0])} vs {usd(e[1])}", "next_print": NEXT[q], "gap_text": gap}
    adj = re.search(ADJ, text(p)[0])
    if (fy, q) >= (2014, 4):
        d["adj_note"] = "the company says '" + quote(p, adj.group(0)) + "' for the quarter"
        if q == 4 and fy < 2016:             # the release's sentence gives the year after the quarter
            yr = re.search(r"\$[\d.]+ (?:million|billion), \$[\d.]+ per share, for the year " + str(fy) + r"\.", text(p)[0][adj.end():]).group(0)
            d["adj_note"] += " and '" + quote(p, yr[:-1]) + "'"
    if q == 4:                               # the full year, ahead of the 10-K
        tx = row(p, r"(Provision for|\(Provision for\) benefit from|Benefit from \(provision for\)) income taxes[a-z]?", 4, after=INCST)
        cf, cx = row(p, "Operating cash flows[a-z]?", 4), row(p, "Capital expenditures[a-z]?", 4)
        d["rows"] = LAST_ROW[k0:]
        y2 = f"FY{fy % 100:02d}"
        if loss:
            assert e[2] < 0, quarter
            note = f"GAAP diluted EPS {'from continuing operations ' if cont else ''}{usd(e[2])}, a loss: excluded"
        else:
            items, net, quotes = one_off
            for s in quotes:
                quote(p, s)
            without = net - sum(items)       # the AAPL FY2002 test and its AVGO mirror on the release's own listed after-tax items
            assert 0.5 < net / without < 2, (quarter, net, without)
            note = (f"GAAP diluted EPS {usd(e[2])}; the after-tax items the release lists net to ${sum(items):+,.0f}M against ${net:,.0f}M of net "
                    "income attributable to common stock, far from the AAPL FY2002 test and its mirror")
        d["fy_actual"] = {
            "fy": fy, "fy_label": y2, "eps": e[2], "revenue_usd_b": round(rev[2] / 1000, 6), "diluted_shares_m": sh[2],
            "margin": round(pt[2] / rev[2] * 100, 2), "margin_note": f"{y2} income before income taxes and equity in affiliates {money(pt[2])} / "
            f"revenues ${rev[2]:,.0f}M ({quarter} release)", "tax_rate": round(-tx[2] / pt[2], 4),
            "tax_note": f"{y2} income taxes {money(-tx[2])} / pre-tax {money(pt[2])} ({quarter} release)", "sales_growth": pct1(rev[3], rev[2]),
            "cu_mlb": cu[2], "cu_pct": pct1(cu[3], cu[2]), "cost": round(uc[2] * 100, 1), "cost_chg": round((uc[2] - uc[3]) * 100, 1),
            "cost_basis": cn or "both years as the release shows them", "cash_b": d["cash_b"], "fcf_b": round((cf[2] - cx[2]) / 1000, 3),
            "fcf_note": f"operating cash flow ${cf[2]:,.0f}M less capital expenditures ${cx[2]:,.0f}M ({quarter} release)", "note": note}
        if loss:
            d["fy_actual"]["eps_excluded"] = loss(p, e[2], f"{quarter} release")
    PR.append(d)
    line = next(m2.group(0) for x in text(p)[1] for m2 in [re.search(r"Consolidated sales for the year \d{4} .*are expected to approximate .*", x)] if m2)
    line = re.sub(r"\s+", " ", line).replace(" (*)", "").strip()
    gfy = int(re.search(r"year (\d{4})", line).group(1))
    assert gfy == fy + (q == 4), (quarter, line)
    GUIDES.append({"fy": gfy, "published": day, "source": sid, "doc": f"{quarter} release", "display": quote(p, line), "unused": UNUSED})
    return p, d


NOIL = "oil and gas in, not in the year-ago quarter: as published"
TK = "Tenke Fungurume in both years, though a discontinued operation"
TK4 = "Tenke Fungurume in to its sale on 2016-11-16, though a discontinued operation"
NOTK = "without Tenke Fungurume in both years"


# what the loss years' reasons say: each speaks for its own release or 10-K only
def loss14(p, e, doc):
    return (f"a loss: {usd(e)} a diluted share in the {doc}, after impairments of oil and gas properties and goodwill; the Q4 2014 release's "
            "'adjusted net income' ($1.96 a share) also removes items it lists in both years (marks on derivative contracts, environmental obligations, "
            "debt extinguishment), so no figure excludes only the one-offs")


def loss15(p, e, doc):
    return (f"a loss: {usd(e)} a diluted share in the {doc}, after impairments of oil and gas properties; the company's adjusted figure in the "
            "Q4 2015 release is itself a loss ($(0.08) a share)")


def loss16(p, e, doc):
    return (f"a loss: {usd(e)} a diluted share from continuing operations in the {doc}, after impairments of oil and gas properties and "
            "drillship settlements; the Q4 2016 release's 'Adjusted net income' also removes items it lists in both years (marks on derivative "
            "contracts, inventory adjustments, environmental obligations), so no figure excludes only the one-offs")


P413, q413 = prt("0000831259-14-000002", 4, 2013, 4, GOIL, NOIL, None, ([-194, -49, -23, -13, -17, -50, 199, 128, -28], 2658, [
    "$312 million ($194 million to net income attributable to common stock or $0.19 per share) for the year 2013",
    "$76 million ($49 million to net income attributable to common stock or $0.05 per share) associated with updated mine plans at Morenci",
    "$37 million ($23 million to net income attributable to common stock or $0.02 per share) for restructuring an executive employment arrangement",
    "$36 million ($13 million to net income attributable to common stock or $0.01 per share) at Cerro Verde for the 2013 periods",
    "$19 million ($17 million to net income attributable to common stock or $0.02 per share) for the year 2013",
    "$80 million ($50 million to net income attributable to common stock or $0.05 per share) for the year 2013",
    "$199 million to net income attributable to common stock ($0.20 per share) for the year 2013",
    "$128 million to net income attributable to common stock ($0.13 per share) for the year 2013",
    "$28 million to net income attributable to common stock ($0.03 per share) for the year 2013"]))
quote(P413, "Reflects the operating results of FM O&G beginning June 1, 2013.")
prt("0000831259-14-000014", 1, 2014, 2, GOIL, NOIL)
prt("0000831259-14-000037", 2, 2014, 4, GOIL, "oil and gas in the year-ago quarter from 2013-06-01 only: as published")
prt("0000831259-14-000048", 3, 2014, 4)
P414, q414 = prt("0000831259-15-000004", 4, 2014, 4, GCAN, None, None, None, loss14)
quote(P414, "adjusted net income attributable to common stock totaled $257 million, $0.25 per share, for fourth-quarter 2014 and $2.0 billion, $1.96 per share, "
      "for the year 2014")
quote(P414, "Includes net gains (losses) on early extinguishment of debt totaling")
quote(P414, "Includes net (charges) credits for adjustments to environmental obligations and related litigation reserves")
P115, _ = prt("0000831259-15-000024", 1, 2015, 2, GCAN)
P215, _ = prt("0000831259-15-000037", 2, 2015, 4, GCAN)
P315, _ = prt("0000831259-15-000053", 3, 2015, 4, GCAN)
quote(P315, "The 2014 periods include the results of the Candelaria and Ojos del Salado mines (Candelaria/Ojos) that were sold in November 2014.")
P415, q415 = prt("0000831259-16-000057", 4, 2015, 4, GAP, None, None, None, loss15)
quote(P415, "$89 million, $0.08 per share, for the year 2015")
prt("0000831259-16-000067", 1, 2016, 2)
NOTENKE = "without Tenke Fungurume in both years, a discontinued operation from this release"
P216, _ = prt("0000831259-16-000086", 2, 2016, 4, GTEN, NOTENKE, TK)
quote(P216, "Consolidated sales (including volumes from Tenke Fungurume (Tenke), which is being reported as a discontinued operation)")
P316, _ = prt("0000831259-16-000099", 3, 2016, 4, GTEN, NOTK, TK)
quote(P316, "Consolidated sales (including volumes from Tenke Fungurume (Tenke), which is being reported as discontinued operations)")
P416, q416 = prt("0000831259-17-000004", 4, 2016, 4, GTEN, NOTK, TK4, None, loss16)
quote(P416, "Includes production and sales volumes from the Tenke mine through November 16, 2016.")
quote(P416, "Metals inventory adjustments | (36) | (36) | (0.03) | (338) | (217) | (0.20)")          # listed in both years
quote(P416, "Net noncash mark-to-market losses on oil derivative contracts | (41) | a | (41) | (0.03) | (319) | (198) | (0.18)")
for a_, q_, n_ in (("0000831259-17-000016", 1, 2), ("0000831259-17-000023", 2, 4), ("0000831259-17-000030", 3, 4)):
    P17, _ = prt(a_, q_, 2017, n_, G17, NOTK, NOTK)
    quote(P17, "Excludes the results of the Tenke Fungurume (Tenke) mine, which was sold in November 2016")

# ── history vintages: the FY2013-FY2016 10-Ks and the 8-K of 2016-11-09 that recasts the FY2015 10-K's Items 6-8, ten fiscal years each ──
OILW = ("e-commerce", "ecommerce", "amazon", "streaming", "cloud")      # words none of these 10-Ks contains (asserted)
prev = f["history_vintages"][-1]
Q4 = {2013: q413, 2014: q414, 2015: q415, 2016: q416}
T10 = {     # each 10-K's own sentences: lead, cyclical markets, price risk, climate heading, proved reserves (or their sale)
    2013: ("With these acquisitions, we are a premier U.S.-based natural resource company with an industry leading global portfolio of mineral assets, "
           "significant oil and natural gas resources and a growing production profile.",
           "The metals markets are cyclical and our ability to maintain our competitive position over the long term is based on our ability to acquire "
           "and develop quality deposits",
           "Declines in the market prices of copper, gold and/or oil could adversely affect our earnings, cash flows and asset values and, if sustained, "
           "could adversely affect our ability to repay debt.",
           "Regulation of greenhouse gas emissions and climate change issues may increase our costs and adversely affect our operations and markets.",
           "our estimated proved oil and natural gas reserves totaled 464 million barrels of oil equivalents (MMBOE)"),
    2014: ("We are a premier U.S.-based natural resource company with an industry leading global portfolio of mineral assets, significant oil and natural "
           "gas resources and a growing production profile.",
           "The metals markets are cyclical and our ability to maintain our competitive position over the long term is based on our ability to acquire "
           "and develop quality deposits",
           "Declines in the market prices of copper, gold and/or oil could adversely affect our earnings, cash flows and asset values and, if sustained, "
           "could adversely affect our ability to repay debt.",
           "Regulation of greenhouse gas emissions and climate change issues may increase our costs and adversely affect our operations.",
           "our estimated proved oil and natural gas reserves totaled 390 million barrels of oil equivalents (MMBOE)"),
    2015: ("We are a premier U.S.-based natural resources company with an industry-leading global portfolio of mineral assets and significant oil and "
           "natural gas resources.",
           "The metals markets are cyclical, and our ability to maintain our competitive position over the long term is based on our ability to acquire "
           "and develop quality deposits",
           "Declines in the market prices of copper, gold and oil have adversely affected our earnings, cash flows and asset values and, if sustained or "
           "intensified, may adversely affect our ability to repay debt.",
           "Regulation of greenhouse gas emissions and climate change issues may increase our costs and adversely affect our operations.",
           "our estimated proved oil and natural gas reserves (all of which are located in the U.S.) totaled 252 million barrels of oil equivalents (MMBOE)"),
    2016: ("We operate large, long-lived geographically diverse assets with significant proven and probable reserves of copper, gold and molybdenum, and "
           "we are the world’s largest publicly traded copper producer.",
           "The metals markets are cyclical, and our ability to maintain our competitive position over the long term is based on our ability to acquire "
           "and develop quality deposits",
           "Declines in the market prices of copper and molybdenum have adversely affected our earnings, cash flows and asset values and, if sustained, "
           "may adversely affect our ability to repay debt.",
           None, None)}
SOLD16 = ("during 2016, we completed the sales of our Deepwater GOM, onshore California and Haynesville oil and gas properties, which represented 90 percent "
          "of our total proved reserves as of December 31, 2015")
LEFT16 = "our estimated proved developed oil and natural gas reserves (all of which are located in the U.S.) totaled 18 million barrels of oil equivalents (MMBOE)"
CAPX = "Capital expenditures"


def vintage(acc, fy, words_from=None):
    """words_from: (path, source, vintage) of the 10-K whose words stand, for the 8-K that re-files its Items 6-8 without Item 1."""
    global prev
    recast = words_from is not None
    p, k = path(acc, "EX-99.1__*.rows.txt" if recast else "10-K__*.rows.txt"), f"FY{fy}"
    doc = f"8-K of 2016-11-09 recasting the {k} 10-K" if recast else f"{k} 10-K"
    sid = src(acc, f"{NAME if fy == 2013 else NAME2} {doc}" + (" for the discontinued Tenke Fungurume mine (exhibit 99.1)" if recast else ""),
              f"history vintage {k} ({fy - 4}-{fy})" + ("" if recast else "; the 'why' and the kind"))
    yrs = [str(fy - i) for i in range(5)]
    SEL = r"^SELECTED FINANCIAL AND OPERATING DATA$"
    cont = recast or fy == 2016              # Tenke Fungurume discontinued: EPS from continuing operations
    lines = text(p)[1]
    rev = dict(zip(yrs, row(p, "Revenues", 5, after=SEL)))
    if cont:
        i0 = next(i for i, x in enumerate(lines) if re.search(SEL, x))
        i1 = next(i for i in range(i0, len(lines)) if re.search(r"^Diluted net .*per share attributable to common stock:", lines[i]))
        x = next(re.sub(r"\s+", " ", x).strip() for x in lines[i1:] if x.split("|")[0].strip() == "Continuing operations")
        v = [num(c.strip()) for c in x.split("|")[1:] if NUM.match(c.strip())]
        CHECK.setdefault(p, []).append(x)
        assert len(v) == 5, x
    else:
        v = row(p, r"Diluted net .*per share attributable to (FCX )?common stockholders", 5, after=SEL)
    eps = dict(zip(yrs, v))
    sh = dict(zip(yrs, row(p, "Diluted weighted-average common shares outstanding", 5, after=SEL)))
    gone = {str(y) for y in (2014, 2015, 2016) if y <= fy}
    assert {y for y, e in eps.items() if e < 0} == {y for y in gone if y in eps}, (fy, eps)
    o = {}
    for name, new, was in (("eps_normalized", eps, "eps_sources"), ("revenue_usd_b", {y: round(x / 1e3, 6) for y, x in rev.items()}, "revenue_sources"),
                           ("diluted_shares_m", sh, "shares_sources")):
        o[name], o[was] = {}, {}
        for y in range(fy - 9, fy + 1):
            y = str(y)
            if name == "eps_normalized" and y in gone:
                continue
            if y in new:
                o[name][y], o[was][y] = new[y], sid
            elif y in prev[name]:
                o[name][y], o[was][y] = prev[name][y], prev[was][y]
    assert set(o["eps_normalized"]) == {str(y) for y in range(fy - 9, fy + 1)} - {"2008"} - gone, fy
    a = Q4[fy]["fy_actual"]
    if not recast:                           # the 10-K's year equals the Q4 release's
        assert (eps[str(fy)], rev[str(fy)], sh[str(fy)]) == (a["eps"], round(a["revenue_usd_b"] * 1e3, 3), a["diluted_shares_m"]), fy
    st = r"^CONSOLIDATED STATEMENTS OF (INCOME|OPERATIONS)"
    pt = row(p, r".*before income taxes and equity in affiliated companies[’'] net .*(earnings|losses).*", 3, after=st)
    tx = row(p, r"(\(Provision for\) benefit from|Provision for|Benefit from \(provision for\)) income taxes", 3, after=st)
    cf, cx = row(p, "Operating cash flows[a-z]?", 5, after=SEL), row(p, CAPX, 5, after=SEL)
    ca = row(p, "Cash and cash equivalents", 5, after=SEL)
    cu = (row(p, "Sales, excluding purchases", 5, after=r"^Copper \(millions of recoverable pounds\)") if fy == 2016 else
          row(p, r"Sales, excluding purchases \(millions of (recoverable )?pounds\)", 5, after=SEL))
    groups = []
    for name, lab in (("Refined copper products", None), ("Copper in concentrates", "Copper in concentrates?a?"), ("Gold", None), ("Molybdenum", None),
                      ("Oil and gas", "Oil"), ("Other", None)):
        g = row(p, lab or name, 3, after=r"revenues attributable to the products it produce")
        groups.append([name, round(g[0] / 1e3, 6), pct1(g[1], g[0]) if g[1] else None])
    assert abs(sum(g[1] for g in groups) - rev[str(fy)] / 1e3) < 0.0015, (fy, groups)     # the parts sum to revenues
    y2, first = f"FY{fy % 100:02d}", fy - 9
    wp, wsid, wv = words_from or (p, sid, None)
    if recast:
        w = {x: wv[x] for x in ("why", "cloud_words", "theme_reads", "transition_quote", "reserves_quote")}
    else:
        low = text(p)[0].lower()
        assert not [x for x in OILW if x in low] and "offshore" in low, fy
        lead, cyc, risk, climate, reserves = T10[fy]
        w = {"why": f"'{quote(p, lead)}' '{quote(p, cyc)}' '{quote(p, risk)}' (the {k} 10-K's own words; it calls its own markets cyclical, so CYCLICAL, "
             "the CB rule)", "cloud_words": f"the {k} 10-K does not contain the word 'cloud'",
             "theme_reads": {"OFFSHORE": "out of scope, an IT services theme (the 10-K's 'offshore' is oil and gas property)",
                             "CLOUD": "out of scope, an IT theme (the 10-K does not contain the word)",
                             "ECOMMERCE": "out of scope, a retail theme (the 10-K does not contain the word)",
                             "STREAMING": "out of scope, a television theme (the 10-K does not contain the word)"}}
        if reserves:
            w["transition_quote"], w["reserves_quote"] = quote(p, climate), quote(p, reserves)
            w["theme_reads"]["ENERGY_TRANSITION"] = f"in scope for the oil and gas business: '{reserves}'"
        else:
            w["theme_reads"]["ENERGY_TRANSITION"] = f"out of scope from this 10-K: '{quote(p, SOLD16)}'; '{quote(p, LEFT16)}'"
    exc = {"2008": f["history_vintages"][6]["eps_excluded"]["2008"]}
    assert "FY2012 10-K" in exc["2008"]
    for y, fn, q4 in ((2014, loss14, q414), (2015, loss15, q415), (2016, loss16, q416)):
        if y <= fy:
            exc[str(y)] = (fn(p, eps[str(y)], doc) + (" (from continuing operations)" if cont and y < 2016 else "") +
                           ("" if y == fy else "; a gap in the history, its own days leave the P/E window"))
    order = [sid] + ([wsid] if recast else [])
    for m_ in ("eps_sources", "revenue_sources"):
        order += [s for s in dict.fromkeys(o[m_][y] for y in sorted(o[m_], reverse=True)) if s not in order]
    ex_txt = " and ".join([", ".join(["2008"] + sorted(gone)[:-1]), sorted(gone)[-1]]) if gone else "2008"
    cu_t = cont and " (without Tenke Fungurume, a discontinued operation)" or ""
    vv = {"company": NAME if fy == 2013 else NAME2, "exchange": "NYSE",
          "business_line": "copper, gold and molybdenum mining" + ("" if fy == 2016 else ", with an oil and gas business"), "eps_excluded": exc,
          "eps_first_excluded": {}, "margin_signal_name": "Pre-tax margin change", **o, "published": f["sources"][sid]["published"], "sources": order,
          "fy_label": y2, "note_sources": ["FC19"] + [q["source"] for y, q in ((2014, q414), (2015, q415), (2016, q416)) if y <= fy],
          "normalization": f"GAAP diluted EPS{' from continuing operations' if cont else ''}, each year from the latest filing that reports it: "
          f"{fy - 4}-{fy} from the {doc}{cu_t}, {first}-{fy - 5} from the earlier {'filings' if fy == 2016 else '10-Ks'}; {ex_txt} excluded (loss{'es' if gone else ''}); "
          + ("2007 with Phelps Dodge from 2007-03-20, " if first <= 2007 else "") + "2013 with the oil and gas acquisitions from 2013-06-01; no year kept has "
          "listed after-tax items near the AAPL FY2002 test or its mirror (each year from 2009 tested on its own Q4 release)",
          "pe_window_start": None, "prev_fy_margin": round(pt[0] / rev[str(fy)] * 100, 2),
          "prev_fy_margin_note": f"{y2} income {'from continuing operations ' if cont else ''}before income taxes and equity in affiliated companies’ net "
                                 f"earnings {money(pt[0])} / revenues ${rev[str(fy)]:,.0f}M ({doc})",
          "tax_rate": round(-tx[0] / pt[0], 4), "tax_note": f"{y2} provision for income taxes {money(-tx[0])} / pre-tax {money(pt[0])} ({doc})",
          "prev_fy_sales_growth": pct1(rev[str(fy - 1)], rev[str(fy)]), "prev_fy_cu_mlb": cu[0], "prev_fy_cu_pct": pct1(cu[1], cu[0]),
          "prev_fy_cost": a["cost"], "prev_fy_cost_chg": a["cost_chg"],
          "franchise_source": f"{doc}{cu_t}; the unit cost from the Q4 {fy} release" + (", with it" if cont else ""),
          "cash_b": round(ca[0] / 1e3, 3), "fcf_b": round((cf[0] - cx[0]) / 1e3, 3), "fcf_label": y2,
          "fcf_note": f"operating cash flow ${cf[0]:,.0f}M less capital expenditures ${cx[0]:,.0f}M ({doc})", "groups": groups,
          "groups_basis": f"{y2} revenues by product ({doc}, net of treatment and refining charges)", "kind": "CYCLICAL", **w}
    f["history_vintages"].append(vv)
    prev = vv
    return p, sid, vv


K13, S13, _ = vintage("0000831259-14-000006", 2013)
K14, S14, _ = vintage("0000831259-15-000016", 2014)
W15 = vintage("0000831259-16-000062", 2015)
R15, SR15, _ = vintage("0000831259-16-000104", 2015, W15)
quote(path("0000831259-16-000104", "8-K__*.rows.txt"), "to reflect the presentation of TF Holdings Limited (TFHL) as discontinued operations")
K16, S16, _ = vintage("0000831259-17-000012", 2016)

# ── the name change, the dividend, the share sales, the disposals: each from the filing that makes it public ──
s_ = lambda quarter: next(p["source"] for p in PR if p["quarter"] == quarter)
sp = lambda s: f["sources"][s]["published"]


def ek(acc, title, supports, doc="EX-99.1"):
    return src(acc, "Freeport-McMoRan 8-K: " + title, supports), path(acc, doc + "__*.rows.txt")


SN, B = ek("0000831259-14-000034", "the change of name to Freeport-McMoRan Inc. (item 5.03)", "the company's name from 2014-07-14", "8-K")
f["company_names"] = [{"published": sp(SN), "effective": "2014-07-14", "company": NAME2, "source": SN, "quote": quote(
    B, "effective as of 12:01 a.m. Eastern Time on July 14, 2014, Freeport-McMoRan Copper & Gold Inc. (the “Company”) will change its name to Freeport-McMoRan Inc.")}]


def div(sid, quarterly, note, capital):
    f["dividends"].append({"published": sp(sid), "source": sid, "quarterly": quarterly, "note": note, "capital": capital})


div(s_("Q4 2013"), 0.3125, "$1.25 a year: '" + quote(P413, "FCX's current annual dividend rate for its common stock is $1.25 per share.") + "'",
    "dividend $1.25 a year")
div(s_("Q1 2015"), 0.05, "$0.20 a year: '" + quote(P115, "in March 2015, the annual dividend rate for FCX's common stock was reduced to $0.20 per share from the "
    "previous rate of $1.25 per share.") + "'", "dividend cut to $0.20 a year")
SPEC = quote(P215, "a regular quarterly dividend of $0.05 per share and a one-time special dividend of $0.1105 per share in accordance with the approved settlement "
             "terms of shareholder derivative litigation")
div(s_("Q2 2015"), 0.05, "$0.20 a year; the special dividend of a lawsuit's settlement is not a rate", f"dividend $0.20 a year, '{SPEC}'")
SA1, B = ek("0001193125-15-283796", "distribution agreement for sales of common stock (item 1.01)", "sales of common stock", "8-K")
OFF = "the Company may offer and sell shares of common stock, par value $0.10 per share (the “Shares”) having aggregate gross proceeds of up to $%s from time to time"
div(SA1, 0.05, "$0.20 a year", "dividend $0.20 a year; share sales begun: '" + quote(B, OFF % "1,000,000,000") + "'")
SA2, B = ek("0001193125-15-322870", "second distribution agreement for sales of common stock (item 1.01)", "sales of common stock", "8-K")
div(SA2, 0.05, "$0.20 a year", "dividend $0.20 a year; a second program of share sales: '" + quote(B, OFF % "1,000,000,000") + "'")
SSU, B = ek("0001193125-15-398325", "further capital spending cuts, the dividend suspended (exhibit 99.1)", "the dividend suspended; share sales")
div(SSU, 0.0, "suspended: '" + quote(B, "its Board has suspended its annual common stock dividend of $0.20 per share.") + "'",
    "dividend suspended; '" + quote(B, "Since commencing its $2 billion at-the-market equity programs in August 2015, FCX has sold a total of 154.6 million shares of "
                                    "common stock, generating gross proceeds of $1.6 billion through December 4, 2015.") + "'")
SA3, B = ek("0001193125-16-660143", "distribution agreement for sales of common stock (item 1.01)", "sales of common stock", "8-K")
div(SA3, 0.0, "suspended since 2015-12-09", "dividend suspended; new share sales: '" + quote(B, OFF % "1,500,000,000") + "'")
div(s_("Q4 2016"), 0.0, "suspended since 2015-12-09", "dividend suspended; '" + quote(P416, "In November 2016, FCX completed its registered at-the-market (ATM) offering "
    "of common stock announced in July 2016, which raised $1.5 billion in gross proceeds through the sale of 116.5 million shares of FCX common stock.") + "'")


def deal(acc, title, status, label, s, note, doc="EX-99.1"):
    sid, b = ek(acc, title, "text only: " + note, doc)
    f["deals"].append({"published": sp(sid), "source": sid, "status": status, "label": label, "text": f"{status}, {note}: '{quote(b, s)}'"})


PEND = "in no figure"
deal("0000831259-14-000017", "agreement to sell the Eagle Ford interests (exhibit 99.1)", "pending", "disposal", "has entered into a definitive purchase and sale "
     "agreement to sell its Eagle Ford Shale assets for $3.1 billion to a subsidiary of Encana Corporation", PEND)
deal("0000831259-14-000019", "agreement to acquire Deepwater Gulf of Mexico interests (exhibit 99.1)", "pending", "acquisition and disposal", "The Deepwater GOM "
     "acquisition will be funded with proceeds from the previously reported sale of FM O&G’s Eagle Ford Shale assets for $3.1 billion.", PEND)
deal("0001193125-14-243866", "the Eagle Ford interests sold (exhibit 99.1)", "completed", "disposal", "has completed its previously announced sale of its Eagle Ford "
     "Shale assets to a subsidiary of Encana Corporation (Encana) (TSX, NYSE: ECA) for cash consideration of $3.1 billion", "in the figures as published")
deal("0000831259-14-000046", "agreement to sell the Candelaria and Ojos del Salado mines (exhibit 99.1)", "pending", "disposal", "has entered into a definitive agreement "
     "to sell its 80 percent ownership interest in the Candelaria/Ojos del Salado copper mining operations and supporting infrastructure to Lundin Mining "
     "Corporation (TSX:LUN)(OMX:LUMI) for $1.8 billion in cash and contingent consideration", PEND)
f["deals"].append({"published": sp(s_("Q4 2014")), "source": s_("Q4 2014"), "status": "completed", "label": "disposal", "text": "completed, in the figures as published: '" +
                   quote(P414, "On November 3, 2014, FCX completed the sale of its 80 percent ownership interests in the Candelaria and Ojos del Salado copper mining "
                         "operations for $1.8 billion in cash.") + "'"})
deal("0000831259-16-000059", "agreement to sell 13 percent of Morenci (exhibit 99.1)", "pending", "disposal", "has entered into a definitive agreement to sell a 13 percent "
     "ownership interest in its Morenci unincorporated joint venture to Sumitomo Metal Mining Co., Ltd. (SMM) for $1.0 billion in cash.", PEND)
deal("0000831259-16-000069", "agreement to sell the interest in Tenke Fungurume (exhibit 99.1)", "pending", "disposal", "has entered into a definitive agreement to sell its "
     "interests in TF Holdings Limited (TF Holdings) to China Molybdenum Co., Ltd. (CMOC) for $2.65 billion in cash and contingent consideration of up to $120 "
     "million", PEND + " (the Tenke Fungurume mine)")
deal("0000831259-16-000091", "agreement to sell the Deepwater Gulf of Mexico properties (exhibit 99.1)", "pending", "disposal", "has entered into a purchase and sale "
     "agreement with Anadarko Petroleum Corporation (NYSE: APC) for the sale of its Deepwater Gulf of Mexico (GOM) properties for total cash consideration of $2.0 "
     "billion", PEND)
deal("0000831259-16-000097", "agreement to sell the onshore California properties (exhibit 99.1)", "pending", "disposal", "a purchase and sale agreement to sell its onshore "
     "California oil and gas properties to Sentinel Peak Resources California LLC for total consideration of $742 million, including contingent consideration.", PEND)
deal("0000831259-16-000107", "the interest in Tenke Fungurume sold (exhibit 99.1)", "completed", "disposal", "has completed the indirect sale of its 70 percent interest in TF "
     "Holdings Limited (“TFHL”) to China Molybdenum Co., Ltd. for $2.65 billion in cash.", "a discontinued operation (the Tenke Fungurume mine)")
deal("0000831259-16-000111", "the Deepwater Gulf of Mexico properties sold (exhibit 99.1)", "completed", "disposal", "has completed the previously announced sale of its "
     "Deepwater Gulf of Mexico (GOM) properties to Anadarko Petroleum Corporation (NYSE: APC) for $2.0 billion in cash", "in the figures as published")
deal("0000831259-17-000002", "the onshore California properties sold (exhibit 99.1)", "completed", "disposal", "has completed the previously announced sale of its onshore "
     "California properties to Sentinel Peak Resources California LLC for $592 million in cash", "in the figures as published")
deal("0000831259-17-000028", "PT Freeport Indonesia's negotiations with the government (exhibit 99.1)", "under negotiation", "possible disposal", "divest its ownership in PT-FI at "
     "fair market value so that Indonesia interests own 51 percent of PT-FI's shares. The timing and process of divestment is being discussed with the Government.", PEND)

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


f["price_check_pct"].update({"FY2014 10-K, 2013-2014": price_check(K14, 2014, 1), "FY2016 10-K, 2015-2016": price_check(K16, 2016, 1)})
print("largest gap between Yahoo's quarterly highs and lows and the 10-Ks', %:", f["price_check_pct"])
for k_ in ("dividends", "deals"):
    f[k_].sort(key=lambda x: x["published"])
f["prints"] += PR
f["guides"] += GUIDES
f["_doc"] = old["_doc"]
assert dump(cut_back(f)) == dump(old), "an earlier fact changed"
js = dump(f)
json.dump(CHECK, open(os.path.join(SP, "checklist_fcx_2014.json"), "w"), ensure_ascii=False, indent=1)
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
for v in f["history_vintages"][7:]:
    print(v["published"], v["sources"], v["eps_normalized"], v["revenue_usd_b"], v["diluted_shares_m"], v["groups"], v["prev_fy_margin"], v["tax_rate"], v["fcf_b"],
          v["prev_fy_cu_mlb"], v["prev_fy_cu_pct"], v["prev_fy_cost"], v["prev_fy_cost_chg"])
