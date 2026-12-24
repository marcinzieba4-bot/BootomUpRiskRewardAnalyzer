#!/usr/bin/env python3
"""Extend retro/facts/VRTX.json with 2014-2021 (retro/README.md, "VRTX 2014-2021"), from Vertex Pharmaceuticals Incorporated's own filings.

Reads the sheet gen_vrtx.py wrote (the 2008-2013 set-up), asserts every earlier fact unchanged and only appends, from the filings accepted
to 2021-12-31 (and, for rule T, the FY2009-FY2016 10-Ks):
  - the gate: the FY2013-FY2020 10-K vintages (Item 6), the Q4 2013-Q4 2020 releases' years, the interims of 2014-2017, and the one-off
    tests of every positive year: 2011 and 2012 on continuing operations (as the FY2014 10-K recasts them), 2017, 2018, 2019 and 2020;
  - the model fields of the FY2017-FY2020 vintages (history from FY2017: 2013-2016 are losses, the MU and NEM rule; FY2018 distorted);
  - the releases of Q3 2017 to Q3 2021 as prints; the fiscal-year product revenue guides; the capital events (text only);
  - rule T: the 2009-2017 annual changes, each from the latest filing public on the first built date (2018-02-02) that reports both years.

    edgar.py fetch 875320 <dir> --from 2010-02-01 --to 2021-12-31 --forms 10-K
    edgar.py fetch 875320 <dir> --from 2014-01-01 --to 2021-12-31 --forms 8-K 8-K/A 10-Q
    edgar.py fetch 875320 <dir> --from 2013-01-25 --to 2013-02-04 --forms 8-K
    python3 -I retro/generators/vrtx/gen_vrtx_1421.py --filings <dir> [--sheet retro/facts/VRTX.json]
    python3 -I retro/tools/verbatim.py <dir>/checklist_vrtx_1421.json

To extend it (2022 on): a gen_vrtx_2226.py that reads this sheet the same way. The FY2021 10-K reports in millions and has no Item 6 table.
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
_ap.add_argument("--sheet", default=os.path.join(REPO, "retro", "facts", "VRTX.json"))
_ap.add_argument("--checklist")
A = _ap.parse_args()
SP = os.path.abspath(A.filings)
sys.path.insert(0, os.path.join(REPO, "retro"))
import retro_tool  # noqa: E402

ET = ZoneInfo("America/New_York")
CUT, CIK, ISSUER = "2021-12-31", 875320, "Vertex Pharmaceuticals Incorporated"
FILINGS = {r[3]: r for r in json.load(open(os.path.join(SP, "allrows.json")))}
chart = retro_tool.chart("^GSPC")
off = chart["meta"]["gmtoffset"]
TDAYS = sorted({dt.datetime.fromtimestamp(t + off, dt.timezone.utc).date().isoformat()
                for t, c in zip(chart["timestamp"], chart["indicators"]["quote"][0]["close"]) if c is not None})
CHECK, TEXT = {}, {}


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def path(acc, pattern):
    hits = [p for sub in ("tenk", "eightk") for p in glob.glob(os.path.join(SP, sub, acc, pattern))]
    assert len(hits) == 1, (acc, pattern, hits)
    return hits[0]


def lines(p):
    if p not in TEXT:
        with open(p, encoding="utf-8", errors="replace") as fh:
            TEXT[p] = [norm(x) for x in fh.read().split("\n")]
    return TEXT[p]


def quote(p, s):
    assert norm(s) in norm(" ".join(lines(p))), (p, s[:120])
    CHECK.setdefault(p, []).append(s)
    return s


def num(c):
    c = c.strip().replace(",", "").replace("$", "")
    if c in ("--", "—", "-"):
        return 0.0
    return -float(c.strip("()")) if c.startswith("(") else float(c)


NOTE = re.compile(r"\s*\((?:Note \d+|\d+)\)")       # footnote marks after a label


def row(p, labels, start, cols):
    """The first row from line `start` whose first cell (its footnote marks apart) is one of `labels` (or
    matches the pattern), as `cols` numbers."""
    for x in lines(p)[start:]:
        cells = [c.strip() for c in x.split("|")]
        lab = NOTE.sub("", cells[0]).rstrip(":")
        if (labels.fullmatch(lab) if isinstance(labels, re.Pattern) else lab in labels) and len(cells) > 1:
            try:
                vals = [num(c) for c in cells[1:] if c]
            except ValueError:
                continue
            if len(vals) != cols:
                continue
            CHECK.setdefault(p, []).append(x)
            return vals
    raise AssertionError((p, labels, start))


def published(acc):
    r = FILINGS[acc]
    t = dt.datetime.fromisoformat(r[1].replace("Z", "+00:00")).astimezone(ET)
    day = t.date().isoformat()
    if t.hour >= 16 or day not in TDAYS:
        day = next(d for d in TDAYS if d > day)
    assert day <= CUT, acc
    when = "after the close" if t.hour >= 16 else ("before the open" if (t.hour, t.minute) < (9, 30) else "during the session")
    return day, f"{t:%Y-%m-%d %H:%M} ET ({when})"


with open(A.sheet, encoding="utf-8") as fh:
    facts = json.load(fh)
EARLIER = json.loads(json.dumps(facts))
SOURCES = facts["sources"]
assert "VRT40" not in SOURCES, "the sheet already holds the 2014-2021 facts: regenerate the 2008-2013 sheet first (gen_vrtx.py)"
_n = [40]


def source(acc, p, title, supports):
    sid = f"VRT{_n[0]}"
    _n[0] += 1
    day, filed = published(acc)
    u = f"https://www.sec.gov/Archives/edgar/data/{CIK}/{acc.replace('-', '')}/{os.path.basename(p).split('__', 1)[1].replace('.rows.txt', '.htm')}"
    SOURCES[sid] = {"published": day, "filed": filed, "accession": acc, "title": title, "url": u, "supports": supports}
    return sid, day


def period(y, rev, ni, eps, sh, src):
    return {"issuer": ISSUER, "start": f"{y}-01-01", "end": f"{y}-12-31", "months": 12, "revenue_m": round(rev / 1e3, 3),
            "net_income_m": round(ni / 1e3, 3), "eps_diluted": eps, "diluted_shares_m": round(sh / 1e3, 3), "source": src}


REV = ("Total revenues",)
PROD = ("Product revenues, net", "Total product revenues, net")
RD = ("Research and development expenses", "Research and development expenses (R&D)")
SGA = ("Sales, general and administrative expenses", "Sales, general and administrative expenses (SG&A)",
       "Selling, general and administrative expenses")
PTI = re.compile(r"\(?(Loss|Income)\)? (?!attributable)[^|]*before [^|]*(provision|benefit)[^|]*income taxes")
NI = ("Net income (loss) attributable to Vertex", "Net (loss) income attributable to Vertex", "Net income attributable to Vertex",
      "Net loss attributable to Vertex", "Net income")
NI_CONT = ("(Loss) income from continuing operations attributable to Vertex", "Income (loss) from continuing operations attributable to Vertex")
EPS6 = ("Net income (loss) per diluted share attributable to Vertex common shareholders",
        "Diluted (loss) income from continuing operations attributable to Vertex per common share",
        "Diluted income (loss) from continuing operations per share attributable to Vertex common shareholders",
        "Diluted income (loss) per share attributable to Vertex common shareholders")
SH6 = ("Shares used in per diluted share calculations",)
Q4SRC = {}

# ── the releases' statements of operations ──────────────────────────────────────────────────────────────────────────────────
REL = [(2013, 4, "0000875320-14-000007"), (2014, 1, "0000875320-14-000024"), (2014, 2, "0000875320-14-000053"), (2014, 3, "0000875320-14-000061"),
       (2014, 4, "0000875320-15-000009"), (2015, 1, "0000875320-15-000023"), (2015, 2, "0000875320-15-000042"), (2015, 3, "0000875320-15-000053"),
       (2015, 4, "0000875320-16-000063"), (2016, 1, "0000875320-16-000070"), (2016, 2, "0000875320-16-000088"), (2016, 3, "0000875320-16-000104"),
       (2016, 4, "0000875320-17-000009"), (2017, 1, "0000875320-17-000027"), (2017, 2, "0000875320-17-000043"), (2017, 3, "0000875320-17-000054"),
       (2017, 4, "0000875320-18-000002"), (2018, 1, "0000875320-18-000011"), (2018, 2, "0000875320-18-000019"), (2018, 3, "0000875320-18-000026"),
       (2018, 4, "0000875320-19-000003"), (2019, 1, "0000875320-19-000017"), (2019, 2, "0000875320-19-000031"), (2019, 3, "0000875320-19-000053"),
       (2019, 4, "0000875320-20-000003"), (2020, 1, "0000875320-20-000014"), (2020, 2, "0000875320-20-000027"), (2020, 3, "0000875320-20-000041"),
       (2020, 4, "0000875320-21-000003"), (2021, 1, "0000875320-21-000012"), (2021, 2, "0000875320-21-000024"), (2021, 3, "0000875320-21-000031")]
QE = {1: "March 31", 2: "June 30", 3: "September 30", 4: "December 31"}
WANT = {  # quarter: its diluted EPS and its year-ago column, then the year to date and its year-ago column (Q1: the quarter alone)
    (2013, 4): (0.19, -0.35, -1.98, -0.50), (2014, 4): (-0.74, 0.19, -3.14, -1.98), (2015, 4): (-0.31, -0.74, -2.31, -3.14),
    (2016, 4): (0.13, -0.30, -0.46, -2.31), (2017, 4): (0.39, 0.13, 1.04, -0.46), (2018, 4): (5.97, 0.39, 8.09, 1.04),
    (2019, 4): (2.23, 5.97, 4.51, 8.09), (2020, 4): (2.30, 2.23, 10.29, 4.51)}


def statement(p, fy, q):
    """The release's statement of operations: its column header, then every row the sheet needs, in thousands."""
    nc = 2 if q == 1 else 4
    hdr = " | ".join([str(fy), str(fy - 1)] * (nc // 2))
    L = lines(p)
    s = next(i for i, x in enumerate(L) if x == hdr and any(y.startswith("Total revenues |") and y.count("|") == nc for y in L[i:i + 9])
             and any(y.startswith("Research and development expenses") for y in L[i:i + 16]))
    CHECK.setdefault(p, []).append(hdr)
    ni_at = next(i for i, x in enumerate(L) if i > s and NOTE.sub("", x.split(" | ")[0]) in NI and x.count("|") == nc
                 and not (NOTE.sub("", x.split(" | ")[0]) == "Net income" and any("noncontrolling" in y for y in L[i:i + 3])))
    per = next(i for i, x in enumerate(L) if i > ni_at and re.match(r"(Amounts per share attributable to Vertex|Net (income|loss|income \(loss\)|"
                                                                    r"\(loss\) income) per (common )?share)", x))
    dil = ("Diluted", "Basic and diluted", "Basic and Diluted")
    sh_at = next(i for i, x in enumerate(L) if i > per and x.startswith("Shares used in per share calculations"))
    # to 2015 the block may give continuing and discontinued operations first: its last diluted row is net income or loss
    last = max(i for i in range(per, sh_at) if L[i].split(" | ")[0] in dil)
    out = dict(rev=row(p, REV, s, nc), prod=row(p, PROD, s, nc), rd=row(p, RD, s, nc), sga=row(p, SGA, s, nc), pti=row(p, PTI, s, nc),
               ni=row(p, NI, ni_at, nc), eps=row(p, dil, last, nc), sh=row(p, dil, sh_at, nc))
    assert all(-20 < e < 20 for e in out["eps"]) and all(v > 1e5 for v in out["sh"]), (p, out)
    for i in range(nc):                                # the EPS is net income over the diluted shares (one cent of rounding and participation)
        assert abs(out["ni"][i] / out["sh"][i] - out["eps"][i]) < 0.03, (fy, q, i, out)
    return out


ST, RSRC = {}, {}
for fy, q, acc in REL:
    p = path(acc, "EX-99.1__*.rows.txt")
    ST[fy, q] = statement(p, fy, q)
    if (fy, q) in WANT:
        assert tuple(ST[fy, q]["eps"]) == WANT[fy, q], ((fy, q), ST[fy, q]["eps"])
    sid, day = source(acc, p, f"Vertex Q{q} {fy} release (8-K, exhibit 99.1)", "the consolidated statement of operations for the quarter"
                      + ("" if q == 1 else " and the year" if q == 4 else " and the year to date") + " and the year-ago columns"
                      + ("; the reconciliation of GAAP to non-GAAP net income for the year" if q == 4 and fy >= 2017 else "")
                      + ("; the cash position; the financial guidance" if (fy, q) >= (2017, 3) else ""))
    RSRC[fy, q] = (sid, day, p)

q4_actuals, interims = [], []
for (fy, q), s in ST.items():
    sid, day, _ = RSRC[fy, q]
    if q == 4:
        q4_actuals.append({"published": day, "source": sid, "fy": fy, "period": period(fy, s["rev"][2], s["ni"][2], s["eps"][2], s["sh"][2], sid),
                           "quarter_eps_diluted": s["eps"][0], "prior_quarter_eps_diluted": s["eps"][1]})
    elif fy <= 2017:
        k = 0 if q == 1 else 2
        interims.append({"published": day, "source": sid, "fy": fy, "q": q, "months": 3 * q, "quarter_eps_diluted": s["eps"][0],
                         "ytd_eps_diluted": s["eps"][k], "prior_ytd_eps_diluted": s["eps"][k + 1], "ytd_net_income_m": round(s["ni"][k] / 1e3, 3)})

# ── the 10-K vintages (Item 6, five years each; the older years of the ten from the latest earlier vintage) ─────────────────────
TENK = [(2013, "0000875320-14-000015", [-1.98, -0.50, 0.14, -3.77, -3.71]), (2014, "0000875320-15-000012", [-3.14, -2.24, 0.15, 0.52, -3.77]),
        (2015, "0000875320-16-000067", [-2.31, -3.14, -2.24, 0.15, 0.52]), (2016, "0000875320-17-000017", [-0.46, -2.31, -3.14, -2.24, 0.15]),
        (2017, "0000875320-18-000009", [1.04, -0.46, -2.31, -3.14, -2.24]), (2018, "0000875320-19-000006", [8.09, 1.04, -0.46, -2.31, -3.14]),
        (2019, "0000875320-20-000007", [4.51, 8.09, 1.04, -0.46, -2.31]), (2020, "0000875320-21-000006", [10.29, 4.51, 8.09, 1.04, -0.46])]
known = {}                                          # each year's period from the latest 10-K so far that reports it
for v in facts["history_vintages"]:
    known.update(v["periods"])
vintages, KSRC, K6 = [], {}, {}
LISTED = {fy: f"Our common stock is traded on The {'NASDAQ' if fy < 2018 else 'Nasdaq'} Global Select Market under the symbol “VRTX.”"
          for fy in range(2013, 2021)}
NODIV = {fy: ("We have never declared or paid any cash dividends on our common stock, and we currently expect that any future earnings will be "
              "retained for use in our business." if fy < 2018 else "The estimate for annual dividends is $0.00 because the Company has not "
              "historically paid, and does not intend for the foreseeable future to pay, a dividend.") for fy in range(2013, 2021)}
for fy, acc, want in TENK:
    p = path(acc, "10-K__*.rows.txt")
    L = lines(p)
    s0 = next(i for i, x in enumerate(L) if x == " | ".join(str(fy - k) for k in range(5)))
    CHECK.setdefault(p, []).append(L[s0])
    cont = 2014 <= fy <= 2017                       # Alios, deconsolidated at the end of 2013, is a discontinued operation from the FY2014 10-K
    rev, ni = row(p, REV, s0, 5), row(p, NI_CONT if cont else NI, s0, 5)
    eps, sh, prod = row(p, EPS6, s0, 5), row(p, SH6, s0, 5), row(p, PROD, s0, 5)
    assert eps == want, (fy, eps)
    for k in range(5):
        assert abs(ni[k] / sh[k] - eps[k]) < 0.03, (fy, k)
    sid, day = source(acc, p, f"Vertex FY{fy} 10-K", "Item 6, the five-year selected financial data: revenues, net loss or income, its diluted "
                      "per-share figure and shares; Item 5 (the listing); the dividend policy" + ("; the statement of operations" if fy >= 2013 else ""))
    KSRC[fy] = (sid, day, p)
    K6[fy] = {fy - k: dict(rev=rev[k], ni=ni[k], eps=eps[k], sh=sh[k], prod=prod[k], src=sid) for k in range(5)}
    for k in range(5):
        known[str(fy - k)] = period(fy - k, rev[k], ni[k], eps[k], sh[k], sid)
    periods = {str(y): dict(known[str(y)]) for y in range(fy - 9, fy + 1)}
    vintages.append({"published": day, "source": sid, "kind": "10-K", "fy_label": f"FY{fy}", "periods": periods,
                     "carried_from": {y: q["source"] for y, q in periods.items() if q["source"] != sid},
                     "eps_basis": ("GAAP net loss or income per diluted share attributable to Vertex's common shareholders" if not cont and fy < 2017
                                   else "GAAP loss or income from continuing operations per diluted share attributable to Vertex's common shareholders")
                                  + ", as each 10-K prints it"})
    facts["listings"].append({"published": day, "source": sid, "quote": quote(p, LISTED[fy])})
    facts["no_dividend"].append({"published": day, "source": sid, "quote": quote(p, NODIV[fy])})
    low = [x.lower() for x in L]
    for w in ("cyclical", "seasonality", "artificial intelligence", "cryptocurrenc", "electric vehicle", "e-commerce", "streaming", "offshoring"):
        assert fy < 2014 or not any(w in x for x in low), (fy, w, "a durability or theme word needs its reading first")
    assert all("cloud computing arrangement" in x for x in low if "cloud" in x), (fy, "cloud words other than the accounting standard's")

# ── the one-off tests (every listed line summed, recurring lines left out: the 2011 test's encoding) ────────────────────────────
t11 = next(t for t in EARLIER["one_off_tests"] if t["fy"] == 2011)


def test(fy, sid, day, income, eps, sh, L, note, **kw):
    one = round(sum(x["adjustment_m"] for x in L if not x["recurring"]), 3)
    without = round(income + one, 3)
    return {"published": day, "source": sid, "fy": fy, "income_m": income, "eps_diluted": eps, "lines": L, "one_off_adjustment_m": one,
            "income_without_m": without, "eps_without": round(without / sh, 2), "diluted_shares_m": sh,
            "distorted": (one > income) if one >= 0 else (-one > without), "figure_without_published": None, "note": note, **kw}


ln = lambda key, label, v, rec: {"key": key, "label": label, "adjustment_m": round(v / 1e3, 3), "recurring": rec}
sid14, day14, p14 = KSRC[2014]
CONT = ("on income from continuing operations, as the FY2014 10-K recasts the year with Alios a discontinued operation; the Alios line of the "
        "release is therefore left out. Stock-based compensation recurs. ")
k = K6[2014]
tests = [test(2011, sid14, day14, round(k[2011]["ni"] / 1e3, 3), k[2011]["eps"], round(k[2011]["sh"] / 1e3, 3),
              [x for x in t11["lines"] if x["key"] != "alios"], CONT + "The lines are the Q4 2011 release's (VRT17).",
              income_words="income from continuing operations", lines_source="VRT17", company_non_gaap_eps=0.08)]
p12 = path("0001104659-13-005550", "EX-99.1__*.rows.txt")
s = next(i for i, x in enumerate(lines(p12)) if x == "Reconciliation of GAAP to Non-GAAP Financial Information-Twelve Months")
hdr = next(x for x in lines(p12)[s:s + 9] if x.startswith("GAAP | "))
assert hdr.split(" | ") == ["GAAP", "Alios Transaction", "Stock-based Compensation Expense", "Inventory Write-off", "September 2009 Financial Transactions",
                            "Mitsubishi Tanabe Milestone", "Intangible Asset Impairment Charge, Net of Tax", "Restructuring Expense", "Non- GAAP"], hdr
CHECK.setdefault(p12, []).append(hdr)
c = row(p12, ("Net income (loss) attributable to Vertex",), s, 9)
assert round(sum(c[:8]), 3) == c[8] and c[4:7] == [0, 0, 0]
tests.append(test(2012, sid14, day14, round(k[2012]["ni"] / 1e3, 3), k[2012]["eps"], round(k[2012]["sh"] / 1e3, 3),
                  [ln("stock_compensation", "Stock-based Compensation Expense", c[2], True), ln("inventory", "Inventory Write-off", c[3], False),
                   ln("restructuring", "Restructuring Expense", c[7], False)], CONT + "The lines are the Q4 2012 release's (VRT19); its $1.18 a share "
                  "also removes stock-based compensation, so it is not a figure excluding only one-offs.",
                  income_words="income from continuing operations", lines_source="VRT19", company_non_gaap_eps=1.18))
RECON = {  # the year's column (the third of four) of each Q4 release's reconciliation: (key, label, recurring)
    2017: [("stock_compensation", "Stock-based compensation expense", True), ("concert", "Concert upfront and transaction expenses", False),
           ("vie", "Revenues and expenses related to VIEs", True), ("collaborations", "Other collaborative and transaction revenue and expenses", False),
           ("other", "Other adjustments", False)],
    2018: [("stock_compensation", "Stock-based compensation expense", True), ("collaborations", "Collaborative and transaction revenues and expenses", False),
           ("other", "Other adjustments", False), ("tax", "Non-operating tax adjustments", False)],
    2019: [("stock_compensation", "Stock-based compensation expense", True), ("orkambi", "ORKAMBI adjustment", False),
           ("investments", "(Increase) decrease in fair value of strategic investments", False),
           ("contingent", "Increase (decrease) in fair value of contingent consideration", False),
           ("collaborations", "Collaborative revenues and expenses", False), ("acquisitions", "Acquisition-related costs (6) and other adjustments", False),
           ("tax", "Estimated income taxes related to non-GAAP adjustments to pre-tax income", False),
           ("allowance", "Benefit from income taxes due to release of valuation allowance", False)],
    2020: [("stock_compensation", "Stock-based compensation expense", True), ("orkambi", "ORKAMBI Adjustment", False),
           ("investments", "Increase in fair value of strategic investments", False),
           ("contingent", "Increase in fair value of contingent consideration", False),
           ("collaborations", "Collaborative revenues and expenses", False), ("acquisitions", "Acquisition-related costs", False),
           ("tax", "Tax adjustments", False)]}
NG = {2017: 1.95, 2018: 4.08, 2019: 5.33, 2020: 10.32}
TNOTE = {
    2017: "Recurring lines are left out: stock-based compensation (every period) and the consolidated variable interest entities (every period "
          "of 2016 and 2017, as Alios in the 2011 test). The Concert line is the $160.0 million paid for VX-561 and its costs; the other "
          "collaborative line holds the $230 million upfront payment of the oncology collaboration. The release prints no tax effect for any line.",
    2018: "The tax line is the release of the valuation allowance on deferred tax assets, net of the tax effect of stock-based compensation. "
          "The collaborative line includes the consolidated variable interest entities, which this release no longer splits out.",
    2019: "Stock-based compensation is left out; every other line is counted, the tax line whole (it includes stock-based compensation's tax).",
    2020: "Stock-based compensation is left out; every other line is counted, the tax line whole (it includes stock-based compensation's tax)."}
for fy, L in RECON.items():
    sid, day, p = RSRC[fy, 4]
    s = next(i for i, x in enumerate(lines(p)) if re.match(r"GAAP net income( \(loss\))?( attributable to Vertex)? \|", x) and x.count("|") == 4)
    vals = []
    for key, label, rec in L:
        vals.append(ln(key, NOTE.sub("", label), row(p, (NOTE.sub("", label),), s, 4)[2], rec))
    g = row(p, ("GAAP net income", "GAAP net income attributable to Vertex", "GAAP net income (loss) attributable to Vertex"), s, 4)[2]
    ng = row(p, ("Non-GAAP net income", "Non-GAAP net income attributable to Vertex"), s, 4)[2]
    assert abs(g / 1e3 + sum(v["adjustment_m"] for v in vals) - ng / 1e3) < 0.002, (fy, "the listed lines do not add up to non-GAAP net income")
    e = row(p, ("Non-GAAP",), s, 4)[2]
    assert e == NG[fy] and g == ST[fy, 4]["ni"][2]
    tests.append(test(fy, sid, day, round(g / 1e3, 3), ST[fy, 4]["eps"][2], round(ST[fy, 4]["sh"][2] / 1e3, 3), vals,
                      TNOTE[fy] + f" The company's ${e:.2f} also removes stock-based compensation, so it is not a figure excluding only one-offs.",
                      company_non_gaap_eps=e))
assert [(t["fy"], t["distorted"]) for t in tests] == [(2011, True), (2012, True), (2017, False), (2018, True), (2019, False), (2020, False)], tests
p18 = RSRC[2018, 4][2]
next(t for t in tests if t["fy"] == 2018)["quotes"] = [quote(p18, "The one-time release of this valuation allowance resulted in Vertex recording a "
                                                             "GAAP income tax benefit of $1.5 billion in 2018 compared to a benefit of $107.3 million in 2017.")]
p17 = RSRC[2017, 4][2]
next(t for t in tests if t["fy"] == 2017)["quotes"] = [
    quote(p17, "The company paid Concert $160.0 million in cash to acquire VX-561, which was recorded as a research and development expense in the "
               "twelve months ended December 31, 2017."),
    quote(p17, "which include the $230 million upfront payment earned pursuant to the collaboration")]

# ── the model fields: the history from FY2017 ───────────────────────────────────────────────────────────────────────────────
T = {t["fy"]: t for t in tests}


def distorted_note(fy, src):
    t = T[fy]
    return (f"distorted: GAAP ${t['eps_diluted']:.2f} diluted ({src}); the listed one-offs net to a benefit of ${-t['one_off_adjustment_m']:,.1f}M "
            f"after tax (the release of the deferred tax valuation allowance) against ${t['income_m']:,.1f}M of net income, so the benefit exceeds the "
            f"${t['income_without_m']:,.1f}M without them; no filing publishes a figure excluding only them")


def groups(rev, prod, rev0, prod0):
    g = lambda a, b: round((a / b - 1) * 100, 1)
    return [["Product revenues, net", round(prod / 1e6, 3), g(prod, prod0)],
            ["Collaborative and royalty revenues", round((rev - prod) / 1e6, 3), g(rev - prod, rev0 - prod0)]]


START_NOTE = ("2013-2016 are losses per share and 2011 and 2012, positive on continuing operations, are distorted, so FY2016 takes the years "
              "before it and the history and the P/E window start with FY2017 (the MU FY2003, NEM and MRNA rule)")
KST = {}
for v in vintages:
    fy = int(v["fy_label"][2:])
    if fy < 2017:
        continue
    sid, day, p = KSRC[fy]
    L = lines(p)
    hdr = f"{fy} | {fy - 1} | {fy - 2}"
    s = next(i for i, x in enumerate(L) if x == hdr and any(y.startswith("Product revenues, net |") for y in L[i:i + 5])
             and any(y.startswith("Total costs and expenses |") for y in L[i:i + 18]))
    CHECK.setdefault(p, []).append(hdr)
    pti, ni3 = row(p, PTI, s, 3), row(p, NI, s, 3)
    y6 = K6[fy]
    ys = {y: (y6 if y in y6 else K6[fy - 1])[y] for y in range(2017, fy + 1)}
    kept = {str(y): m["eps"] for y, m in ys.items() if not T[y]["distorted"]}
    lk = max(int(y) for y in kept)
    a, b = y6[fy], y6[fy - 1]
    assert ni3[0] == a["ni"]
    v.update({"history_start": 2017, "history_start_note": START_NOTE, "eps_normalized": kept,
              "eps_excluded": {str(y): distorted_note(y, m["src"]) for y, m in ys.items() if T[y]["distorted"]},
              "revenue_usd_b": {str(y): round(m["rev"] / 1e6, 3) for y, m in ys.items()},
              "product_usd_b": {str(y): round(m["prod"] / 1e6, 3) for y, m in ys.items()},
              "diluted_shares_m": {str(y): round(m["sh"] / 1e3, 3) for y, m in ys.items()},
              "prev_fy_pretax_margin": round(pti[0] / a["rev"] * 100, 2), "prev_fy_sales_growth": round((a["rev"] / b["rev"] - 1) * 100, 1),
              "check_year": lk, "check_net_margin": round(ys[lk]["ni"] / ys[lk]["rev"] * 100, 2),
              "groups": groups(a["rev"], a["prod"], b["rev"], b["prod"]),
              "groups_basis": f"FY{fy} revenues (the 10-K's product, and collaborative and royalty, revenues)",
              "no_dividend_quote": NODIV[fy]})

# ── the prints: Q3 2017 (for the first print's comparison) to Q3 2021 ───────────────────────────────────────────────────────────
pct = lambda a, b: round(round((b / a - 1) * 100, 2), 1)
mg = lambda x, y: x / y * 100
prints = []
for (fy, q), s in ST.items():
    if (fy, q) < (2017, 3):
        continue
    sid, day, p = RSRC[fy, q]
    cash = next(row(p, ("Cash, cash equivalents and marketable securities",), i, 2) for i, x in enumerate(lines(p))
                if x in ("Condensed Consolidated Balance Sheets Data", "Condensed Consolidated Balance Sheets", "Consolidated Balance Sheets Data",
                         "Condensed Consolidated Balance Sheet Data", "Consolidated Balance Sheets", "Condensed Consolidated Balance Sheets (unaudited)")
                or x.startswith("Condensed Consolidated Balance Sheet"))[0]
    m = lambda key, i: round(s[key][i] / 1e3, 3)
    r = {"rev_m": m("rev", 0), "rev_prior_m": m("rev", 1), "ps_m": m("prod", 0), "ps_prior_m": m("prod", 1), "rd_m": m("rd", 0),
         "rd_prior_m": m("rd", 1), "sga_m": m("sga", 0), "sga_prior_m": m("sga", 1), "pti_m": m("pti", 0), "pti_prior_m": m("pti", 1),
         "eps_q": s["eps"][0], "eps_q_prior": s["eps"][1], "dil_sh_m": m("sh", 0), "cash_b": round(cash / 1e6, 3)}
    ox, ox0 = r["rd_m"] + r["sga_m"], r["rd_prior_m"] + r["sga_prior_m"]
    _, rtime = published(next(a for y, k_, a in REL if (y, k_) == (fy, q)))
    assert "(after the close)" in rtime, (fy, q, rtime)
    pr = {"quarter": f"Q{q} {fy}", "fy": fy, "q": q, "published": day, "source": sid, "release": rtime[:10], "release_time": rtime, "raw": r,
          "sales_b": round(r["rev_m"] / 1e3, 4), "sales_pct": pct(r["rev_prior_m"], r["rev_m"]), "product_pct": pct(r["ps_prior_m"], r["ps_m"]),
          "rd_pct": pct(r["rd_prior_m"], r["rd_m"]),
          "opex_gap_pp": round(round((ox / ox0 - 1) * 100 - (r["rev_m"] / r["rev_prior_m"] - 1) * 100, 2), 1),
          "pretax_margin": round(mg(r["pti_m"], r["rev_m"]), 2),
          "pretax_margin_bp": round((mg(r["pti_m"], r["rev_m"]) - mg(r["pti_prior_m"], r["rev_prior_m"])) * 100, 1),
          "next_print": f"the Q{q % 4 + 1} {fy + (1 if q == 4 else 0)} release"}
    if q == 4:
        f_ = lambda key, i=2: s[key][i]
        pr["fy_actual"] = {"fy": fy, "eps_gaap": f_("eps"), "revenue_m": m("rev", 2), "product_m": m("prod", 2), "pretax_m": m("pti", 2),
                           "net_income_m": m("ni", 2), "diluted_shares_m": m("sh", 2), "revenue_usd_b": round(f_("rev") / 1e6, 3),
                           "pretax_margin": round(mg(f_("pti"), f_("rev")), 2), "sales_growth": pct(f_("rev", 3), f_("rev")),
                           "groups": groups(f_("rev"), f_("prod"), f_("rev", 3), f_("prod", 3)), "distorted": T[fy]["distorted"],
                           "excluded_note": distorted_note(fy, sid) if T[fy]["distorted"] else None}
    prints.append(pr)

# ── the guides: fiscal-year product revenue, the one line Vertex guides that BASE can use ──────────────────────────────────────────
guides = []
DOC = {}


def doc(acc, title):
    p = path(acc, "8-K__*.rows.txt")
    if acc not in DOC:
        DOC[acc] = (*source(acc, p, title, "the statement quoted"), p)
    return DOC[acc]


def guide(where, fy, q, usd=None, **kw):
    sid, day, p = where
    guides.append({"published": day, "source": sid, "fy": fy, "quote": quote(p, q), "field": usd is not None,
                   **({"kind": "fy", "basis": "product_sales", "usd_b": usd} if usd else {}), **kw})


guide(RSRC[2017, 4], 2018, "Vertex plans to provide total CF product revenue guidance for the full year of 2018 upon the anticipated approval by the "
      "U.S. Food and Drug Administration (FDA) of the tezacaftor/ivacaftor combination", why="no figure yet")
guide(doc("0000875320-18-000005", "Vertex 8-K of 2018-02-12 (Item 7.01, the SYMDEKO approval)"), 2018,
      "We anticipate full-year 2018 total CF net product revenues of $2.65 to $2.80 billion from our three approved medicines", [2.65, 2.80])
guide(RSRC[2018, 1], 2018, "TOTAL CF product revenues | 2.65 - 2.80 billion", [2.65, 2.80])
guide(RSRC[2018, 2], 2018, "TOTAL CF product revenues | 2.9 - 3.0 billion | 2.65 - 2.80 billion", [2.9, 3.0])
guide(RSRC[2018, 3], 2018, "TOTAL CF product revenues | 2.9 - 3.0 billion | Unchanged", [2.9, 3.0])
guide(RSRC[2018, 4], 2019, "TOTAL CF product revenues | 3.45 to 3.55 billion", [3.45, 3.55])
guide(RSRC[2019, 1], 2019, "TOTAL product revenues | 3.45 to 3.55 billion", [3.45, 3.55])
guide(RSRC[2019, 2], 2019, "TOTAL product revenues | 3.60 to 3.70 billion | 3.45 to 3.55 billion", [3.6, 3.7])
guide(doc("0000875320-19-000048", "Vertex 8-K of 2019-10-21 (Item 7.01, the TRIKAFTA approval)"), 2019,
      "we are increasing our guidance for full-year 2019 CF net product revenues to $3.70 billion - $3.75 billion", [3.70, 3.75])
guide(RSRC[2019, 3], 2019, "TOTAL product revenues | Unchanged | 3.70 to 3.75 billion", [3.70, 3.75])
guide(RSRC[2019, 4], 2020, "TOTAL product revenues | $5.1 to $5.3 billion", [5.1, 5.3])
guide(RSRC[2020, 1], 2020, "TOTAL product revenues | 5.3 to 5.6 billion | 5.1 to 5.3 billion", [5.3, 5.6])
guide(RSRC[2020, 2], 2020, "TOTAL product revenues | $5.7 to 5.9 billion | $5.3 to 5.6 billion", [5.7, 5.9])
guide(RSRC[2020, 3], 2020, "TOTAL product revenues | $6.0 to 6.2 billion | $5.7 to 5.9 billion", [6.0, 6.2])
guide(RSRC[2020, 4], 2021, "Product revenues | $6.7 to 6.9 billion", [6.7, 6.9])
guide(RSRC[2021, 1], 2021, "Product revenues | Unchanged | $6.7 to 6.9 billion", [6.7, 6.9])
guide(RSRC[2021, 2], 2021, "Product revenues | $7.2 to 7.4 billion | $6.7 to 6.9 billion", [7.2, 7.4])
guide(RSRC[2021, 3], 2021, "Product revenues | $7.4 to 7.5 billion | $7.2 to 7.4 billion", [7.4, 7.5])
assert [g["published"] for g in guides] == sorted(g["published"] for g in guides)

# ── capital events (text only) ─────────────────────────────────────────────────────────────────────────────────────────────
events = []


def event(where, kind, q):
    sid, day, p = where
    events.append({"published": day, "source": sid, "kind": kind, "quote": quote(p, q), "note": "text only: repurchases reach BASE through the "
                   "diluted share count" if kind == "buyback" else "balance text only"})


event(RSRC[2017, 4], "buyback", "its Board of Directors has authorized a share repurchase program of up to $500 million of common stock through December 31, 2019")
event(RSRC[2019, 2], "buyback", "the Board of Directors has authorized a share repurchase program of up to $500 million of common stock through December 31, 2020")
event(doc("0000875320-19-000046", "Vertex 8-K of 2019-09-17 (Items 1.01 and 2.03, the credit agreement)"), "credit",
      "The Credit Agreement provides for a $500 million senior unsecured revolving facility")
event(doc("0000875320-20-000037", "Vertex 8-K of 2020-09-21 (Items 1.01 and 2.03, the credit agreement)"), "credit",
      "The Credit Agreement provides for a $2.0 billion senior unsecured revolving facility.")
event(doc("0000875320-20-000045", "Vertex 8-K of 2020-11-20 (Item 8.01)"), "buyback",
      "has authorized a program to repurchase up to $500.0 million of the Company’s common stock through December 31, 2022")
event(doc("0000875320-21-000020", "Vertex 8-K of 2021-06-24 (Item 8.01)"), "buyback",
      "has authorized a program to repurchase up to $1.5 billion of the Company’s common stock through December 31, 2022")
events.sort(key=lambda e: e["published"])

# ── rule T: the annual changes of the ten fiscal years to 2017, each from the latest filing public on 2018-02-02 that reports both years ────
RT_DOCS = {  # year: (accession, source of the earlier sheet or None, the 10-K's fiscal year)
    2009: ("0001047469-11-001025", "VRT16", 2010), 2010: ("0001047469-12-001298", "VRT18", 2011), 2011: ("0000875320-13-000009", "VRT20", 2012),
    2012: ("0000875320-14-000015", None, 2013), 2013: ("0000875320-15-000012", None, 2014), 2014: ("0000875320-16-000067", None, 2015),
    2015: ("0000875320-17-000017", None, 2016), 2016: ("0000875320-17-000017", None, 2016)}
pairs = {}
for y, (acc, sid, kfy) in RT_DOCS.items():
    p = path(acc, "10-K__*.rows.txt")
    L = lines(p)
    hdr = f"{kfy} | {kfy - 1} | {kfy - 2}"
    s = next(i for i, x in enumerate(L) if x == hdr and any(x2.startswith("Total revenues |") for x2 in L[i:i + 8])
             and any(x2.startswith("Total costs and expenses |") for x2 in L[i:i + 18]))
    CHECK.setdefault(p, []).append(hdr)
    rev, rd, sga = row(p, REV, s, 3), row(p, RD, s, 3), row(p, SGA, s, 3)
    prod = row(p, PROD, s, 3) if kfy >= 2011 else [0.0] * 3
    # to FY2010 the statement goes from its other lines to the net loss (no provision): the tax note's own row gives the same figure
    pti = row(p, PTI, s, 3)
    if kfy <= 2010:
        assert pti == row(p, ("Net loss",), s, 3)
    val = lambda i: {"revenue_m": round(rev[i] / 1e3, 3), "product_m": round(prod[i] / 1e3, 3), "rd_m": round(rd[i] / 1e3, 3),
                     "sga_m": round(sga[i] / 1e3, 3), "pretax_m": round(pti[i] / 1e3, 3)}
    i = kfy - y
    pairs[str(y)] = {"source": sid or KSRC[kfy][0], "prior": val(i + 1), "year": val(i)}
f17 = lambda i: {"revenue_m": round(ST[2017, 4]["rev"][i] / 1e3, 3), "product_m": round(ST[2017, 4]["prod"][i] / 1e3, 3),
                 "rd_m": round(ST[2017, 4]["rd"][i] / 1e3, 3), "sga_m": round(ST[2017, 4]["sga"][i] / 1e3, 3), "pretax_m": round(ST[2017, 4]["pti"][i] / 1e3, 3)}
pairs["2017"] = {"source": RSRC[2017, 4][0], "prior": f17(3), "year": f17(2)}
pairs = dict(sorted(pairs.items()))
first_built = "2018-02-02"
for y, d in pairs.items():
    assert SOURCES[d["source"]]["published"] <= first_built, y
RT = {"revenue": (1, False, "total revenue growth"), "product": (1, False, "net product revenue growth (from 2012: the first product year is 2011)"),
      "rd": (1, True, "research and development expense growth (lower is better)"),
      "opex_gap": (1, True, "research and development plus sales, general and administrative expense growth less total revenue growth, in points (lower is better)"),
      "pretax_margin": (10, False, "the change in income or loss before income taxes on total revenue, in basis points")}
vals = {key: {} for key in RT}
for y, d in pairs.items():
    a, b = d["prior"], d["year"]
    g = lambda key: round((b[key] / a[key] - 1) * 100, 2)
    vals["revenue"][y] = g("revenue_m")
    if a["product_m"]:
        vals["product"][y] = g("product_m")
    vals["rd"][y] = g("rd_m")
    vals["opex_gap"][y] = round(((b["rd_m"] + b["sga_m"]) / (a["rd_m"] + a["sga_m"]) - 1) * 100 - (b["revenue_m"] / a["revenue_m"] - 1) * 100, 2)
    vals["pretax_margin"][y] = round((b["pretax_m"] / b["revenue_m"] - a["pretax_m"] / a["revenue_m"]) * 1e4, 1)
rule_t = {}
for key, (unit, lower, what) in RT.items():
    v = sorted(vals[key].values())
    n = len(v)
    med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
    worst, best = (v[-1], v[0]) if lower else (v[0], v[-1])
    r = lambda x: math.floor(x / unit + 0.5) * unit
    rule_t[key] = {"unit": unit, "lower_is_better": lower, "what": what, "values": vals[key],
                   "thresholds": {"BEAR": r(worst + (worst - med)), "BASE": r(worst), "BULL": r(med), "XBULL": r(best)}}

# ── assemble; every earlier fact unchanged ───────────────────────────────────────────────────────────────────────────────────
for key, new in (("history_vintages", vintages), ("q4_actuals", q4_actuals), ("one_off_tests", tests), ("interims", interims), ("prints", prints),
                 ("guides", guides), ("events", events)):
    facts[key] = facts[key] + new
facts["rule_t"] = rule_t
facts["rule_t_years"] = {"pairs": pairs, "note": "each annual change from the latest filing public on 2018-02-02 (the first built date) that reports "
                         "both of its years, as reported; the years before the first product (2011) included; from 2013 without Alios, a discontinued "
                         "operation from the FY2014 10-K"}
facts["_doc_1421"] = ("Appended by retro/generators/vrtx/gen_vrtx_1421.py (retro/README.md, \"VRTX 2014-2021\"): the FY2013-FY2020 vintages (model fields "
                      "from FY2017), the Q4 releases' years, the 2014-2017 interims, the one-off tests of 2011 and 2012 (continuing operations), 2017, "
                      "2018, 2019 and 2020, the prints of Q3 2017 to Q3 2021, the product revenue guides, the capital events and rule T. Every "
                      "earlier fact is unchanged (asserted).")
for key, v in EARLIER.items():
    if isinstance(v, list):
        assert facts[key][:len(v)] == v, (key, "an earlier fact changed")
    elif key == "sources":
        assert all(facts[key][x] == s for x, s in v.items())
    else:
        assert facts[key] == v, key
for key in ("history_vintages", "q4_actuals", "one_off_tests", "interims", "prints", "guides", "events", "listings", "no_dividend"):
    assert all(x["published"] >= "2014-01-01" for x in facts[key][len(EARLIER[key]):]), key
with open(A.sheet, "w", encoding="utf-8") as fh:
    json.dump(facts, fh, indent=1, ensure_ascii=False)
    fh.write("\n")
cl = A.checklist or os.path.join(SP, "checklist_vrtx_1421.json")
with open(cl, "w", encoding="utf-8") as fh:
    json.dump(CHECK, fh, indent=1, ensure_ascii=False)
print(f"{A.sheet}: +{_n[0] - 40} sources, +{len(vintages)} vintages, +{len(q4_actuals)} Q4 years, +{len(interims)} interims, +{len(tests)} tests, "
      f"{len(prints)} prints, {len(guides)} guides, {len(events)} events; rule T " + ", ".join(f"{a} {tuple(b['thresholds'].values())}" for a, b in rule_t.items())
      + f"; checklist {cl}: {sum(len(v) for v in CHECK.values())} strings")
